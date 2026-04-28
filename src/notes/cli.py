import click
from notes import store


@click.group()
def cli():
    """Terminal-based markdown notes."""


@cli.command()
@click.argument("title")
@click.option("--tags", "-t", default="", help="Comma-separated tags")
def new(title, tags):
    """Create a new note."""
    from notes import index

    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    path = store.create_note(title, tag_list)
    meta, body = store._parse_frontmatter(path.read_text())
    index.index_note(path.stem, title, body)
    click.echo("Created {}".format(path))


@cli.command("list")
@click.option("--tag", help="Filter by tag")
def list_notes(tag):
    """List all notes."""
    from rich.console import Console
    from rich.table import Table

    notes = store.list_notes()
    if tag:
        notes = [n for n in notes if tag in n.get("tags", [])]
    table = Table(title="Notes")
    table.add_column("Slug", style="cyan")
    table.add_column("Title")
    table.add_column("Date")
    table.add_column("Tags", style="green")
    for n in notes:
        table.add_row(n.get("slug", ""), n.get("title", ""), n.get("date", ""), ", ".join(n.get("tags", [])))
    Console().print(table)


@cli.command()
@click.argument("slug")
def show(slug):
    """Render a note in the terminal."""
    from rich.console import Console
    from rich.markdown import Markdown

    result = store.get_note(slug)
    if not result:
        click.echo("Note not found.", err=True)
        raise SystemExit(1)
    _, body = result
    Console().print(Markdown(body))


@cli.command()
@click.argument("slug")
def edit(slug):
    """Open a note in $EDITOR."""
    path = store.NOTES_DIR / "{}.md".format(slug)
    if not path.exists():
        click.echo("Note not found.", err=True)
        raise SystemExit(1)
    click.edit(filename=str(path))


@cli.command()
@click.argument("slug")
@click.confirmation_option(prompt="Delete this note?")
def delete(slug):
    """Delete a note."""
    from notes import index

    if store.delete_note(slug):
        index.remove_note(slug)
        click.echo("Deleted.")
    else:
        click.echo("Note not found.", err=True)


@cli.command()
@click.argument("query")
def search(query):
    """Search notes by title and content."""
    from rich.console import Console
    from rich.table import Table
    from notes import index

    index.rebuild()
    results = index.search(query)
    if not results:
        click.echo("No results.")
        return
    table = Table(title="Search: {}".format(query))
    table.add_column("Slug", style="cyan")
    table.add_column("Title")
    table.add_column("Snippet")
    for slug, title, snippet in results:
        table.add_row(slug, title, snippet)
    Console().print(table)


@cli.group()
def tag():
    """Manage tags on notes."""


@tag.command("add")
@click.argument("slug")
@click.argument("tag_name")
def tag_add(slug, tag_name):
    """Add a tag to a note."""
    result = store.get_note(slug)
    if not result:
        click.echo("Note not found.", err=True)
        raise SystemExit(1)
    meta, body = result
    tags = meta.get("tags", [])
    if tag_name not in tags:
        tags.append(tag_name)
        meta["tags"] = tags
        store.update_note_meta(slug, meta, body)
    click.echo("Tags: {}".format(", ".join(tags)))


@tag.command("remove")
@click.argument("slug")
@click.argument("tag_name")
def tag_remove(slug, tag_name):
    """Remove a tag from a note."""
    result = store.get_note(slug)
    if not result:
        click.echo("Note not found.", err=True)
        raise SystemExit(1)
    meta, body = result
    tags = meta.get("tags", [])
    if tag_name in tags:
        tags.remove(tag_name)
        meta["tags"] = tags
        store.update_note_meta(slug, meta, body)
    click.echo("Tags: {}".format(", ".join(tags)))


@tag.command("list")
@click.argument("slug")
def tag_list(slug):
    """List tags on a note."""
    result = store.get_note(slug)
    if not result:
        click.echo("Note not found.", err=True)
        raise SystemExit(1)
    meta, _ = result
    click.echo(", ".join(meta.get("tags", [])))


@cli.command()
@click.option("--git", "use_git", is_flag=True, help="Initialize notes dir as git repo")
def init(use_git):
    """Initialize the notes directory."""
    store.ensure_dir()
    click.echo("Notes dir: {}".format(store.NOTES_DIR))
    if use_git:
        from notes import git
        git.init_repo()
        click.echo("Initialized git repo.")


@cli.command()
def sync():
    """Git commit and push all notes."""
    from notes import git
    ok, msg = git.sync()
    if not ok:
        click.echo(msg, err=True)
        raise SystemExit(1)
    click.echo(msg)

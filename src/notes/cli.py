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
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    path = store.create_note(title, tag_list)
    click.echo(f"Created {path}")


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
    import os
    path = store.NOTES_DIR / f"{slug}.md"
    if not path.exists():
        click.echo("Note not found.", err=True)
        raise SystemExit(1)
    click.edit(filename=str(path))


@cli.command()
@click.argument("slug")
@click.confirmation_option(prompt="Delete this note?")
def delete(slug):
    """Delete a note."""
    if store.delete_note(slug):
        click.echo("Deleted.")
    else:
        click.echo("Note not found.", err=True)


@cli.command()
@click.argument("query")
def search(query):
    """Search notes by title and content."""
    click.echo("Search not yet implemented (Step 3).")


@cli.group()
def tag():
    """Manage tags on notes."""


@tag.command("add")
@click.argument("slug")
@click.argument("tag_name")
def tag_add(slug, tag_name):
    """Add a tag to a note."""
    click.echo("Tag management not yet implemented (Step 3).")


@tag.command("remove")
@click.argument("slug")
@click.argument("tag_name")
def tag_remove(slug, tag_name):
    """Remove a tag from a note."""
    click.echo("Tag management not yet implemented (Step 3).")


@tag.command("list")
@click.argument("slug")
def tag_list(slug):
    """List tags on a note."""
    click.echo("Tag management not yet implemented (Step 3).")

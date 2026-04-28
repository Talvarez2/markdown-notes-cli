# AGENTS.md

## Project: markdown-notes-cli

Terminal-based markdown notes CLI built with Python, Click, Rich, and SQLite.

### Structure

- `src/notes/cli.py` — Click CLI commands (new, list, show, edit, delete, search, tag, init, sync)
- `src/notes/store.py` — File-based storage with frontmatter parsing (~/.notes/)
- `src/notes/index.py` — SQLite FTS4 full-text search index
- `src/notes/git.py` — Git init and sync helpers
- `tests/test_cli.py` — Pytest tests using Click's CliRunner

### Conventions

- Notes stored as `.md` files with JSON-encoded frontmatter tags
- Slugs derived from title: lowercase, spaces to hyphens, max 60 chars
- `NOTES_DIR` env var overrides default `~/.notes/` path
- SQLite index stored as `.index.db` inside notes dir
- Python 3.7+ compatible (no modern type hints like `X | Y`)

### Testing

```bash
python -m pytest tests/ -v
```

Tests use temp directories via `monkeypatch` — no cleanup needed.

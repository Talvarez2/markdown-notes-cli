# markdown-notes-cli

Terminal-based note system with search, tags, and git sync.

## Install

```bash
pip install -e ".[dev]"
```

## Usage

```bash
# Create a note
notes new "My Note" --tags "python,til"

# List notes (optionally filter by tag)
notes list
notes list --tag python

# Show a note rendered in the terminal
notes show my-note

# Edit in $EDITOR
notes edit my-note

# Delete a note
notes delete my-note

# Search notes (full-text via SQLite FTS)
notes search "python"

# Manage tags
notes tag add my-note important
notes tag remove my-note important
notes tag list my-note

# Git sync
notes init --git
notes sync
```

## Storage

Notes are stored as markdown files with YAML-style frontmatter in `~/.notes/` (override with `NOTES_DIR` env var).

```markdown
---
title: My Note
date: 2026-04-28
tags: ["python", "til"]
---
# My Note

Content here...
```

## Tests

```bash
python -m pytest tests/ -v
```

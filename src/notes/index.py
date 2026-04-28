import sqlite3
from pathlib import Path
from notes import store


def _db_path():
    return store.NOTES_DIR / ".index.db"


def _connect():
    store.ensure_dir()
    conn = sqlite3.connect(str(_db_path()))
    conn.execute(
        "CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts4(slug, title, content)"
    )
    return conn


def rebuild():
    """Rebuild the full-text index from all notes on disk."""
    conn = _connect()
    conn.execute("DELETE FROM notes_fts")
    for f in store.NOTES_DIR.glob("*.md"):
        meta, body = store._parse_frontmatter(f.read_text())
        conn.execute(
            "INSERT INTO notes_fts(slug, title, content) VALUES (?, ?, ?)",
            (f.stem, meta.get("title", ""), body),
        )
    conn.commit()
    conn.close()


def index_note(slug, title, content):
    conn = _connect()
    conn.execute("DELETE FROM notes_fts WHERE slug = ?", (slug,))
    conn.execute(
        "INSERT INTO notes_fts(slug, title, content) VALUES (?, ?, ?)",
        (slug, title, content),
    )
    conn.commit()
    conn.close()


def remove_note(slug):
    conn = _connect()
    conn.execute("DELETE FROM notes_fts WHERE slug = ?", (slug,))
    conn.commit()
    conn.close()


def search(query):
    conn = _connect()
    rows = conn.execute(
        "SELECT slug, title, snippet(notes_fts, '>>>', '<<<', '...') "
        "FROM notes_fts WHERE notes_fts MATCH ?",
        (query,),
    ).fetchall()
    conn.close()
    return rows

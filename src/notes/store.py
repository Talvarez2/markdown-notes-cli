import os
import json
from pathlib import Path
from datetime import datetime, timezone

NOTES_DIR = Path(os.environ.get("NOTES_DIR", Path.home() / ".notes"))


def ensure_dir():
    NOTES_DIR.mkdir(parents=True, exist_ok=True)


def _slug(title: str) -> str:
    return title.lower().replace(" ", "-")[:60]


def _note_path(slug: str) -> Path:
    return NOTES_DIR / f"{slug}.md"


def _parse_frontmatter(text: str):
    if text.startswith("---\n"):
        end = text.index("---\n", 4)
        raw = text[4:end]
        meta = {}
        for line in raw.strip().splitlines():
            k, _, v = line.partition(": ")
            meta[k.strip()] = v.strip()
        if "tags" in meta:
            meta["tags"] = json.loads(meta["tags"])
        return meta, text[end + 4:]
    return {}, text


def _write_frontmatter(meta: dict, body: str) -> str:
    lines = ["---"]
    for k, v in meta.items():
        lines.append(f"{k}: {json.dumps(v) if isinstance(v, list) else v}")
    lines.append("---\n")
    return "\n".join(lines) + body


def create_note(title: str, tags=None) -> Path:
    ensure_dir()
    slug = _slug(title)
    path = _note_path(slug)
    meta = {
        "title": title,
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "tags": tags or [],
    }
    path.write_text(_write_frontmatter(meta, f"# {title}\n\n"))
    return path


def list_notes():
    ensure_dir()
    results = []
    for f in sorted(NOTES_DIR.glob("*.md")):
        meta, _ = _parse_frontmatter(f.read_text())
        meta["slug"] = f.stem
        results.append(meta)
    return results


def get_note(slug: str):
    path = _note_path(slug)
    if not path.exists():
        return None
    return _parse_frontmatter(path.read_text())


def delete_note(slug: str) -> bool:
    path = _note_path(slug)
    if path.exists():
        path.unlink()
        return True
    return False


def update_note_meta(slug: str, meta: dict, body: str):
    _note_path(slug).write_text(_write_frontmatter(meta, body))

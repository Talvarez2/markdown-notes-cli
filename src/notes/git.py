import subprocess
from notes import store


def _run(args, cwd=None):
    return subprocess.run(args, cwd=str(cwd or store.NOTES_DIR), capture_output=True, text=True)


def init_repo():
    store.ensure_dir()
    result = _run(["git", "init"])
    return result.returncode == 0


def sync():
    d = store.NOTES_DIR
    if not (d / ".git").exists():
        return False, "Not a git repo. Run: notes init --git"
    _run(["git", "add", "-A"], d)
    result = _run(["git", "commit", "-m", "notes sync"], d)
    push = _run(["git", "push"], d)
    if push.returncode != 0 and "no upstream" in push.stderr.lower():
        push = _run(["git", "push", "-u", "origin", "HEAD"], d)
    committed = "nothing to commit" not in result.stdout
    return True, "Synced." if committed else "Nothing to sync."

import os
import shutil
import tempfile
import pytest
from click.testing import CliRunner
from notes.cli import cli


@pytest.fixture(autouse=True)
def tmp_notes(monkeypatch):
    d = tempfile.mkdtemp()
    monkeypatch.setenv("NOTES_DIR", d)
    import notes.store as s
    monkeypatch.setattr(s, "NOTES_DIR", __import__("pathlib").Path(d))
    yield d
    shutil.rmtree(d)


@pytest.fixture
def runner():
    return CliRunner()


def test_new_and_list(runner, tmp_notes):
    result = runner.invoke(cli, ["new", "Hello World", "-t", "test"])
    assert result.exit_code == 0
    assert "Created" in result.output
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Hello World" in result.output


def test_show(runner, tmp_notes):
    runner.invoke(cli, ["new", "Show Me"])
    result = runner.invoke(cli, ["show", "show-me"])
    assert result.exit_code == 0
    assert "Show Me" in result.output


def test_show_not_found(runner, tmp_notes):
    result = runner.invoke(cli, ["show", "nope"])
    assert result.exit_code != 0


def test_delete(runner, tmp_notes):
    runner.invoke(cli, ["new", "To Delete"])
    result = runner.invoke(cli, ["delete", "to-delete", "--yes"])
    assert result.exit_code == 0
    assert "Deleted" in result.output
    result = runner.invoke(cli, ["list"])
    assert "To Delete" not in result.output


def test_search(runner, tmp_notes):
    runner.invoke(cli, ["new", "Searchable Note"])
    result = runner.invoke(cli, ["search", "searchable"])
    assert result.exit_code == 0
    assert "searchable-note" in result.output


def test_tag_add_remove(runner, tmp_notes):
    runner.invoke(cli, ["new", "Tagged"])
    result = runner.invoke(cli, ["tag", "add", "tagged", "important"])
    assert result.exit_code == 0
    assert "important" in result.output
    result = runner.invoke(cli, ["tag", "remove", "tagged", "important"])
    assert "important" not in result.output


def test_tag_list(runner, tmp_notes):
    runner.invoke(cli, ["new", "Tags Test", "-t", "a,b"])
    result = runner.invoke(cli, ["tag", "list", "tags-test"])
    assert "a" in result.output
    assert "b" in result.output


def test_list_filter_by_tag(runner, tmp_notes):
    runner.invoke(cli, ["new", "Note A", "-t", "alpha"])
    runner.invoke(cli, ["new", "Note B", "-t", "beta"])
    result = runner.invoke(cli, ["list", "--tag", "alpha"])
    assert "Note A" in result.output
    assert "Note B" not in result.output


def test_init_git(runner, tmp_notes):
    result = runner.invoke(cli, ["init", "--git"])
    assert result.exit_code == 0
    assert "git repo" in result.output.lower()


def test_sync(runner, tmp_notes):
    runner.invoke(cli, ["init", "--git"])
    runner.invoke(cli, ["new", "Sync Test"])
    result = runner.invoke(cli, ["sync"])
    assert result.exit_code == 0

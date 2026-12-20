"""Unit tests for the four edit operations.

Each test gets a fresh empty directory via pytest's `tmp_path` fixture,
so tests never touch real files or interfere with each other.
"""

from main import do_append, do_create, do_delete, do_replace


def test_replace(tmp_path):
    (tmp_path / "LICENSE").write_text("Copyright (c) 2025\n")
    do_replace(tmp_path, {"file": "LICENSE", "old": "2025", "new": "2026"})
    assert (tmp_path / "LICENSE").read_text() == "Copyright (c) 2026\n"


def test_append(tmp_path):
    (tmp_path / "LICENSE").write_text("line one\n")
    do_append(tmp_path, {"file": "LICENSE", "content": "line two\n"})
    assert (tmp_path / "LICENSE").read_text() == "line one\nline two\n"


def test_append_is_idempotent(tmp_path):
    (tmp_path / "LICENSE").write_text("line one\n")
    params = {"file": "LICENSE", "content": "line two\n"}
    do_append(tmp_path, params)
    do_append(tmp_path, params)  # running twice must not duplicate the line
    assert (tmp_path / "LICENSE").read_text() == "line one\nline two\n"


def test_create_copies_sample_file(tmp_path):
    sample = tmp_path / "sample.txt"
    sample.write_text("sample content\n")
    repo = tmp_path / "repo"
    repo.mkdir()
    do_create(repo, {"file": "NOTICE", "source": str(sample)})
    assert (repo / "NOTICE").read_text() == "sample content\n"


def test_create_makes_missing_directories(tmp_path):
    sample = tmp_path / "sample.txt"
    sample.write_text("x")
    do_create(tmp_path, {"file": "overlays/test.yml", "source": str(sample)})
    assert (tmp_path / "overlays" / "test.yml").exists()


def test_delete(tmp_path):
    victim = tmp_path / "old.txt"
    victim.write_text("gone soon")
    do_delete(tmp_path, {"file": "old.txt"})
    assert not victim.exists()

"""End-to-end test: fake remote -> clone -> steps -> review -> push.

Builds its own bare "remote" in a temp dir: no network, no /tmp junk,
nothing left behind. `monkeypatch` answers the review prompt for us.
"""

import git

from main import main

ACTOR = git.Actor("Test Bot", "test@example.com")


def make_remote(tmp_path, name):
    """Create a bare repo with one LICENSE commit, return its path."""
    seed = tmp_path / f"{name}-seed"
    seed.mkdir()
    repo = git.Repo.init(seed)
    (seed / "LICENSE").write_text("Copyright (c) 2025\n")
    repo.index.add(["LICENSE"])
    # explicit author: the test must not depend on the machine's git config
    repo.index.commit("initial commit", author=ACTOR, committer=ACTOR)
    remote = tmp_path / f"{name}.git"
    git.Repo.clone_from(str(seed), str(remote), bare=True)
    return remote


def test_full_run_push(tmp_path, monkeypatch):
    remote = make_remote(tmp_path, "repo-x")

    (tmp_path / "samples").mkdir()
    (tmp_path / "samples/NOTICE").write_text("Made by the bot\n")
    (tmp_path / "repo.yml").write_text(f"""\
branch: chore/update-license
commit_message: "chore: update license year"
work_dir: ./work
repos:
  - {remote}
steps:
  - replace:
      file: LICENSE
      old: "2025"
      new: "2026"
  - create:
      file: NOTICE
      source: samples/NOTICE
""")

    monkeypatch.chdir(tmp_path)                           # main() reads ./repo.yml
    monkeypatch.setattr("builtins.input", lambda prompt: "p")  # auto-approve

    main()

    remote_repo = git.Repo(remote)
    assert "chore/update-license" in remote_repo.git.branch()
    assert "2026" in remote_repo.git.show("chore/update-license:LICENSE")
    assert "Made by the bot" in remote_repo.git.show("chore/update-license:NOTICE")

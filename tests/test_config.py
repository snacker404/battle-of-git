"""Tests for loading repo.yml into a Config."""

from main import load_config

REPO_YML = """\
branch: chore/demo
commit_message: "chore: demo"
work_dir: ./work
repos:
  - /fake/one.git
  - /fake/two.git
steps:
  - replace:
      file: LICENSE
      old: "2025"
      new: "2026"
"""


def test_load_config(tmp_path):
    cfg_file = tmp_path / "repo.yml"
    cfg_file.write_text(REPO_YML)

    config = load_config(cfg_file)

    assert config.branch == "chore/demo"
    assert config.repos == ["/fake/one.git", "/fake/two.git"]
    assert config.steps[0]["replace"]["new"] == "2026"

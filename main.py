from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class Config:
    branch: str
    commit_message: str
    work_dir: str
    repos: list[str]
    steps: list[dict]


def load_config(path):
    data = yaml.safe_load(Path(path).read_text())
    return Config(branch=data["branch"], commit_message=data["commit_message"], work_dir=data["work_dir"], repos=data["repos"], steps=data["steps"])


def do_replace(repo_path, params):
    file_path = repo_path / params["file"]
    text = file_path.read_text()
    file_path.write_text(text.replace(params["old"], params["new"]))


def do_append(repo_path, params):
    file_path = repo_path / params["file"]
    text = file_path.read_text()
    file_path.write_text(text + params["content"])


def do_create(repo_path, params):
    (repo_path / params["file"]).write_text(params["content"])


def do_delete(repo_path, params):
    (repo_path / params["file"]).unlink()


OPERATIONS = {
    "replace": do_replace,
    "append": do_append,
    "create": do_create,
    "delete": do_delete
}


def apply_step(repo_path, step):
    op = next(iter(step))
    OPERATIONS[op](repo_path, step[op])


def main():
    config = load_config("repo.yml")

    print("Plan:")
    print(f"  branch: {config.branch}")
    print(f"  commit_message: {config.commit_message}")
    print(f"  work_dir: {config.work_dir}")

    print("  repos:")
    for repo in config.repos:
        print(f"    - {repo}")

    print("  steps:")
    for number, step in enumerate(config.steps, start=1):
        op = next(iter(step))
        print(f"    {number}. {op} -> {step[op]['file']}")

    # --- temporary v0.2 test: run the steps on a dummy folder ---
    test_dir = Path("/tmp/step-test")
    test_dir.mkdir(exist_ok=True)
    (test_dir / "LICENSE").write_text("Copyright (c) 2025\n")
    for step in config.steps:
        apply_step(test_dir, step)
    print("After steps:", (test_dir / "LICENSE").read_text())


if __name__ == "__main__":
    main()

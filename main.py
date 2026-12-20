import shutil
from dataclasses import dataclass
from pathlib import Path

import git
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
    if params["content"] not in text:
        file_path.write_text(text + params["content"])


def do_create(repo_path, params):
    dest = repo_path / params["file"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(params["source"], dest)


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


def clone_repo(url, work_dir):
    dest = work_dir / Path(url).stem
    if dest.exists():
        return git.Repo(dest)
    return git.Repo.clone_from(url, dest)


def review_repo(repo):
    """Show the staged diff and ask what to do. Returns 'push', 'skip' or 'abort'."""
    repo.git.add("-A")  # stage everything, so new (untracked) files appear in the diff too
    diff = repo.git.diff("--cached")
    if not diff:
        print("no changes")
        return "skip"
    print(diff)
    while True:
        choice = input("[p]ush / [s]kip / [a]bort? ").strip().lower()
        if choice in ("p", "push"):
            return "push"
        if choice in ("s", "skip"):
            return "skip"
        if choice in ("a", "abort"):
            return "abort"
        print("please type p, s or a")


def push_repo(repo, branch, commit_message):
    repo.git.checkout("-b", branch)   # create + switch to the new branch
    repo.index.commit(commit_message)  # everything is already staged by review_repo
    repo.git.push("origin", branch)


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

    # --- v0.4: clone, apply steps, review diff per repo ---
    work_dir = Path(config.work_dir)
    work_dir.mkdir(exist_ok=True)

    results = {"push": [], "skip": [], "failed": []}

    for url in config.repos:
        try:
            repo = clone_repo(url, work_dir)
            repo_path = Path(repo.working_dir)

            for step in config.steps:
                apply_step(repo_path, step)

            print(f"\n=== {repo_path.name} ===")
            decision = review_repo(repo)
            if decision == "abort":
                print("aborted by user")
                break
            results[decision].append(repo_path.name)
            if decision == "push":
                push_repo(repo, config.branch, config.commit_message)
                print(f"pushed {config.branch} -> origin")
        except Exception as e:
            print(f"{url}: FAILED ({e})")
            results["failed"].append(url)

    print("\nSummary:")
    for key, names in results.items():
        print(f"  {key}: {len(names)} {names}")


if __name__ == "__main__":
    main()

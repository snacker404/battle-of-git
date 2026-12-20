#!/usr/bin/env bash
# Recreate the fake local remotes that repo.yml points at, for manual runs.
# (The automated tests build their own fixtures and don't need this.)
set -e

rm -rf /tmp/seed /tmp/git-remotes

mkdir -p /tmp/seed && cd /tmp/seed
git init -q -b main
echo "Copyright (c) 2025" > LICENSE
git add . && git commit -q -m "initial commit"

mkdir -p /tmp/git-remotes
git clone -q --bare /tmp/seed /tmp/git-remotes/repo-a.git
git clone -q --bare /tmp/seed /tmp/git-remotes/repo-b.git

echo "Playground ready: /tmp/git-remotes/{repo-a,repo-b}.git"

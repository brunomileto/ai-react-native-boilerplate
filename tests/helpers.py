"""Shared test helpers for git-backed script tests."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

_GIT_HOOK_VARS = {"GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_OBJECT_DIRECTORY"}


def _clean_env() -> dict[str, str]:
    """Strip git hook vars so subprocess git calls target the temp repo."""
    return {k: v for k, v in os.environ.items() if k not in _GIT_HOOK_VARS}


def make_git_repo(path: Path, pyproject_text: str | None = None) -> Path:
    env = _clean_env()
    subprocess.run(["git", "init"], cwd=path, check=True, capture_output=True, env=env)
    subprocess.run(
        ["git", "config", "user.email", "test@test.com"],
        cwd=path,
        check=True,
        capture_output=True,
        env=env,
    )
    subprocess.run(
        ["git", "config", "user.name", "Test"],
        cwd=path,
        check=True,
        capture_output=True,
        env=env,
    )
    if pyproject_text is None:
        pyproject_text = "[tool.refactor-check]\nthreshold = 10\n"
    (path / "pyproject.toml").write_text(pyproject_text)
    subprocess.run(
        ["git", "add", "."], cwd=path, check=True, capture_output=True, env=env
    )
    subprocess.run(
        ["git", "commit", "-m", "init"],
        cwd=path,
        check=True,
        capture_output=True,
        env=env,
    )
    return path


def repo_git_dir(repo: Path) -> Path:
    env = _clean_env()
    result = subprocess.run(
        ["git", "rev-parse", "--git-dir"],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )
    git_dir = Path(result.stdout.strip())
    if not git_dir.is_absolute():
        git_dir = repo / git_dir
    return git_dir.resolve()

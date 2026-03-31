"""Tests for scripts/refactor_check.py"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from .helpers import _GIT_HOOK_VARS, _clean_env, make_git_repo, repo_git_dir

# Add scripts/ to path so we can import directly
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import refactor_check as rc


def make_commit(
    repo: Path, filename: str, content: str, message: str = "add file"
) -> None:
    env = _clean_env()
    (repo / filename).write_text(content)
    subprocess.run(
        ["git", "add", filename], cwd=repo, check=True, capture_output=True, env=env
    )
    subprocess.run(
        ["git", "commit", "-m", message],
        cwd=repo,
        check=True,
        capture_output=True,
        env=env,
    )


def fake_claude_bin(tmp_path: Path, response: str) -> str:
    """Create a fake claude script returning a fixed response. Returns bin dir path."""
    bin_dir = tmp_path / "fake-bin"
    bin_dir.mkdir(exist_ok=True)
    script = bin_dir / "claude"
    script.write_text(f"#!/bin/bash\necho '{response}'\n")
    script.chmod(0o755)
    return str(bin_dir)


# ---------------------------------------------------------------------------
# Unit tests — pure functions, no git needed
# ---------------------------------------------------------------------------


def test_read_threshold(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[tool.refactor-check]\nthreshold = 42\n")
    assert rc.read_threshold(tmp_path) == 42


def test_read_state_defaults(tmp_path):
    state = rc.read_state(tmp_path / "nonexistent")
    assert state["accumulated_lines"] == 0
    assert state["pending_refactor"] is False
    assert state["last_checked_commit"] == ""


def test_read_state_existing(tmp_path):
    state_file = tmp_path / "refactor-state"
    state_file.write_text(
        "accumulated_lines=50\nlast_checked_commit=abc123\npending_refactor=true\n"
    )
    state = rc.read_state(state_file)
    assert state["accumulated_lines"] == 50
    assert state["last_checked_commit"] == "abc123"
    assert state["pending_refactor"] is True


def test_write_read_roundtrip(tmp_path):
    state_file = tmp_path / "refactor-state"
    original = {
        "accumulated_lines": 77,
        "last_checked_commit": "deadbeef",
        "pending_refactor": True,
    }
    rc.write_state(state_file, original)
    assert rc.read_state(state_file) == original


def test_build_prompt_normal():
    prompt = rc.build_prompt("some diff", pending_message=None)
    assert prompt == "some diff"


def test_build_prompt_pending():
    prompt = rc.build_prompt("some diff", pending_message="too much duplication")
    assert "too much duplication" in prompt
    assert "Previous concern flagged:" in prompt
    assert "New diff since then:" in prompt
    assert "some diff" in prompt


# ---------------------------------------------------------------------------
# Integration tests — real git repo + fake claude
# ---------------------------------------------------------------------------


@pytest.fixture
def repo(tmp_path, monkeypatch):
    for var in _GIT_HOOK_VARS:
        monkeypatch.delenv(var, raising=False)
    return make_git_repo(tmp_path)


def test_below_threshold(repo, monkeypatch):
    monkeypatch.chdir(repo)
    monkeypatch.setenv("PATH", "/usr/bin:/bin")  # no claude
    make_commit(repo, "small.py", "x = 1\n")

    monkeypatch.setattr(
        rc,
        "run_claude",
        lambda prompt: (_ for _ in ()).throw(
            AssertionError("claude should not be called")
        ),
    )

    rc.main()

    state = rc.read_state(repo_git_dir(repo) / "refactor-state")
    assert state["accumulated_lines"] == 1
    assert state["pending_refactor"] is False


def test_threshold_hit_ok(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    make_commit(repo, "big.py", "\n".join(f"x{i} = {i}" for i in range(15)))
    monkeypatch.setattr(rc, "run_claude", lambda prompt: "OK")

    rc.main()

    state = rc.read_state(repo_git_dir(repo) / "refactor-state")
    assert state["accumulated_lines"] == 0
    assert state["pending_refactor"] is False
    assert "counter reset" in capsys.readouterr().out


def test_threshold_hit_refactor_needed(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    make_commit(repo, "big.py", "\n".join(f"x{i} = {i}" for i in range(15)))
    monkeypatch.setattr(
        rc, "run_claude", lambda prompt: "REFACTOR_NEEDED: too much duplication"
    )

    rc.main()

    state = rc.read_state(repo_git_dir(repo) / "refactor-state")
    assert state["pending_refactor"] is True
    assert (repo_git_dir(repo) / "refactor-pending-message").read_text() == (
        "too much duplication"
    )
    assert "Refactor recommended" in capsys.readouterr().out


def test_pending_runs_regardless_of_threshold(repo, monkeypatch):
    monkeypatch.chdir(repo)
    # Set up pending state
    state_file = repo_git_dir(repo) / "refactor-state"
    rc.write_state(
        state_file,
        {"accumulated_lines": 0, "last_checked_commit": "", "pending_refactor": True},
    )
    (repo_git_dir(repo) / "refactor-pending-message").write_text("some prior concern")

    make_commit(repo, "small.py", "x = 1\n")  # only 1 line — below threshold

    claude_called = []
    monkeypatch.setattr(
        rc, "run_claude", lambda prompt: claude_called.append(prompt) or "OK"
    )

    rc.main()

    assert claude_called, "claude should have been called due to pending refactor"
    assert "some prior concern" in claude_called[0]
    state = rc.read_state(state_file)
    assert state["pending_refactor"] is False


def test_skip_does_not_clear_pending(repo, monkeypatch):
    monkeypatch.chdir(repo)
    state_file = repo_git_dir(repo) / "refactor-state"
    rc.write_state(
        state_file,
        {"accumulated_lines": 5, "last_checked_commit": "", "pending_refactor": True},
    )
    monkeypatch.setenv("SKIP_REFACTOR_CHECK", "1")

    make_commit(repo, "small.py", "x = 1\n")

    rc.main()

    state = rc.read_state(state_file)
    assert state["pending_refactor"] is True
    assert state["accumulated_lines"] == 6


def test_claude_not_found(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    make_commit(repo, "big.py", "\n".join(f"x{i} = {i}" for i in range(15)))
    monkeypatch.setattr(rc, "run_claude", lambda prompt: None)  # None = not found

    rc.main()

    assert "claude not found" in capsys.readouterr().out
    state = rc.read_state(repo_git_dir(repo) / "refactor-state")
    assert state["accumulated_lines"] == 15


def test_first_commit_no_parent(tmp_path, monkeypatch):
    for var in _GIT_HOOK_VARS:
        monkeypatch.delenv(var, raising=False)
    make_git_repo(tmp_path)

    monkeypatch.chdir(tmp_path)

    rc.main()  # should not raise

    state = rc.read_state(repo_git_dir(tmp_path) / "refactor-state")
    assert state["accumulated_lines"] == 0


def test_worktree_uses_real_git_dir(tmp_path, monkeypatch):
    for var in _GIT_HOOK_VARS:
        monkeypatch.delenv(var, raising=False)

    env = _clean_env()
    main_repo = tmp_path / "main"
    main_repo.mkdir()
    make_git_repo(main_repo)
    worktree = tmp_path / "worktree"
    subprocess.run(
        ["git", "worktree", "add", str(worktree), "-b", "worktree-branch"],
        cwd=main_repo,
        check=True,
        capture_output=True,
        env=env,
    )

    monkeypatch.chdir(worktree)
    make_commit(worktree, "small.py", "x = 1\n")
    monkeypatch.setattr(
        rc,
        "run_claude",
        lambda prompt: (_ for _ in ()).throw(
            AssertionError("claude should not be called")
        ),
    )

    rc.main()

    assert (worktree / ".git").is_file()
    state = rc.read_state(repo_git_dir(worktree) / "refactor-state")
    assert state["accumulated_lines"] == 1
    assert state["pending_refactor"] is False

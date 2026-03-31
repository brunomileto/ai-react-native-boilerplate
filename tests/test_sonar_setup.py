"""Tests for scripts/sonar_setup.py"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from .helpers import make_git_repo

# Add scripts/ to path so we can import directly
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import sonar_setup as ss


def fake_result(stdout: str):
    return type("R", (), {"stdout": stdout, "returncode": 0})()


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def git_repo(tmp_path):
    make_git_repo(tmp_path)
    return tmp_path


# ---------------------------------------------------------------------------
# Unit tests — token_already_set
# ---------------------------------------------------------------------------


def test_token_already_set_returns_true_when_present(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("SONAR_TOKEN=abc123\n")
    assert ss.token_already_set(env_file) is True


def test_token_already_set_returns_false_when_empty_value(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("SONAR_TOKEN=\n")
    assert ss.token_already_set(env_file) is False


def test_token_already_set_returns_false_when_file_missing(tmp_path):
    assert ss.token_already_set(tmp_path / ".env") is False


def test_token_already_set_finds_token_in_middle_of_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("OTHER=val\nSONAR_TOKEN=mytoken\nANOTHER=bar\n")
    assert ss.token_already_set(env_file) is True


# ---------------------------------------------------------------------------
# Unit tests — read_global_token
# ---------------------------------------------------------------------------


def test_read_global_token_returns_content_when_file_exists(tmp_path, monkeypatch):
    token_file = tmp_path / "token"
    token_file.write_text("squ_abc123\n")
    monkeypatch.setattr(ss, "GLOBAL_TOKEN_FILE", token_file)
    assert ss.read_global_token() == "squ_abc123"


def test_read_global_token_returns_empty_string_when_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(ss, "GLOBAL_TOKEN_FILE", tmp_path / "nonexistent")
    assert ss.read_global_token() == ""


# ---------------------------------------------------------------------------
# Unit tests — save_global_token
# ---------------------------------------------------------------------------


def test_save_global_token_creates_file_and_dirs(tmp_path, monkeypatch):
    target = tmp_path / "deep" / "nested" / "token"
    monkeypatch.setattr(ss, "GLOBAL_TOKEN_FILE", target)
    ss.save_global_token("mytoken")
    assert target.read_text() == "mytoken"


def test_save_global_token_overwrites_existing(tmp_path, monkeypatch):
    target = tmp_path / "token"
    target.write_text("oldtoken")
    monkeypatch.setattr(ss, "GLOBAL_TOKEN_FILE", target)
    ss.save_global_token("newtoken")
    assert target.read_text() == "newtoken"


# ---------------------------------------------------------------------------
# Unit tests — generate_token
# ---------------------------------------------------------------------------


def test_generate_token_returns_token_on_success(monkeypatch):
    monkeypatch.setattr(
        ss.subprocess,
        "run",
        lambda *a, **kw: fake_result('{"token":"squ_generated","name":"local-dev"}'),
    )
    assert ss.generate_token("http://localhost:9000") == "squ_generated"


def test_generate_token_returns_empty_on_api_error(monkeypatch):
    monkeypatch.setattr(
        ss.subprocess,
        "run",
        lambda *a, **kw: fake_result('{"errors":[{"msg":"Name already exists"}]}'),
    )
    assert ss.generate_token("http://localhost:9000") == ""


def test_generate_token_returns_empty_on_invalid_json(monkeypatch):
    monkeypatch.setattr(ss.subprocess, "run", lambda *a, **kw: fake_result(""))
    assert ss.generate_token("http://localhost:9000") == ""


# ---------------------------------------------------------------------------
# Unit tests — write_token_to_env
# ---------------------------------------------------------------------------


def test_write_token_replaces_existing_sonar_token_line(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("OTHER=val\nSONAR_TOKEN=old\nMORE=stuff\n")
    env_example = tmp_path / ".env.example"
    env_example.write_text("SONAR_TOKEN=\n")

    ss.write_token_to_env(env_file, env_example, "newtoken")

    content = env_file.read_text()
    assert "SONAR_TOKEN=newtoken" in content
    assert "SONAR_TOKEN=old" not in content
    assert "OTHER=val" in content
    assert "MORE=stuff" in content


def test_write_token_appends_when_no_sonar_token_line(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("OTHER=val\n")
    env_example = tmp_path / ".env.example"
    env_example.write_text("SONAR_TOKEN=\n")

    ss.write_token_to_env(env_file, env_example, "newtoken")

    content = env_file.read_text()
    assert "SONAR_TOKEN=newtoken" in content
    assert "OTHER=val" in content


def test_write_token_creates_env_from_example_when_missing(tmp_path):
    env_file = tmp_path / ".env"
    env_example = tmp_path / ".env.example"
    env_example.write_text("SONAR_TOKEN=\n# example comment\n")

    ss.write_token_to_env(env_file, env_example, "newtoken")

    assert env_file.exists()
    content = env_file.read_text()
    assert "SONAR_TOKEN=newtoken" in content
    assert "# example comment" in content


# ---------------------------------------------------------------------------
# Integration tests — main()
# ---------------------------------------------------------------------------


def test_main_skips_when_token_already_in_env(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    monkeypatch.setattr(ss, "GLOBAL_TOKEN_FILE", git_repo / "globaltoken")
    (git_repo / ".env").write_text("SONAR_TOKEN=existing123\n")

    server_calls = []
    monkeypatch.setattr(
        ss, "server_ready", lambda host: server_calls.append(host) or True
    )

    ss.main()

    out = capsys.readouterr().out
    assert "already set" in out or "skipping" in out
    assert server_calls == []


def test_main_exits_1_when_server_not_running(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    monkeypatch.setattr(ss, "GLOBAL_TOKEN_FILE", git_repo / "globaltoken")
    (git_repo / ".env").write_text("SONAR_TOKEN=\n")
    (git_repo / ".env.example").write_text("SONAR_TOKEN=\n")
    monkeypatch.setattr(ss, "server_ready", lambda host: False)

    with pytest.raises(SystemExit) as exc:
        ss.main()

    assert exc.value.code == 1
    assert "not running" in capsys.readouterr().out


def test_main_uses_global_token_without_api_call(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    global_file = git_repo / "globaltoken"
    global_file.write_text("globaltoken")
    monkeypatch.setattr(ss, "GLOBAL_TOKEN_FILE", global_file)
    (git_repo / ".env").write_text("SONAR_TOKEN=\n")
    (git_repo / ".env.example").write_text("SONAR_TOKEN=\n")
    monkeypatch.setattr(ss, "server_ready", lambda host: True)

    generate_calls = []
    monkeypatch.setattr(
        ss, "generate_token", lambda host: generate_calls.append(host) or ""
    )

    ss.main()

    assert "SONAR_TOKEN=globaltoken" in (git_repo / ".env").read_text()
    assert generate_calls == []
    out = capsys.readouterr().out
    assert "globaltoken" in out or "existing token" in out


def test_main_generates_and_saves_token_when_none_exists(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    global_file = git_repo / "globaltoken"
    monkeypatch.setattr(ss, "GLOBAL_TOKEN_FILE", global_file)
    (git_repo / ".env").write_text("SONAR_TOKEN=\n")
    (git_repo / ".env.example").write_text("SONAR_TOKEN=\n")
    monkeypatch.setattr(ss, "server_ready", lambda host: True)
    monkeypatch.setattr(ss, "generate_token", lambda host: "freshtoken")

    ss.main()

    assert "SONAR_TOKEN=freshtoken" in (git_repo / ".env").read_text()
    assert global_file.read_text() == "freshtoken"


def test_main_exits_1_when_generate_fails(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    global_file = git_repo / "globaltoken"
    monkeypatch.setattr(ss, "GLOBAL_TOKEN_FILE", global_file)
    (git_repo / ".env").write_text("SONAR_TOKEN=\n")
    (git_repo / ".env.example").write_text("SONAR_TOKEN=\n")
    monkeypatch.setattr(ss, "server_ready", lambda host: True)
    monkeypatch.setattr(ss, "generate_token", lambda host: "")

    with pytest.raises(SystemExit) as exc:
        ss.main()

    assert exc.value.code == 1
    out = capsys.readouterr().out
    assert "ERROR" in out
    assert "account/security" in out


def test_main_second_project_uses_global_token(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    global_file = git_repo / "globaltoken"
    global_file.write_text("sharedtoken")
    monkeypatch.setattr(ss, "GLOBAL_TOKEN_FILE", global_file)
    # no .env yet — fresh project
    (git_repo / ".env.example").write_text("SONAR_TOKEN=\n")
    monkeypatch.setattr(ss, "server_ready", lambda host: True)

    generate_calls = []
    monkeypatch.setattr(
        ss, "generate_token", lambda host: generate_calls.append(host) or ""
    )

    ss.main()

    assert (git_repo / ".env").exists()
    assert "SONAR_TOKEN=sharedtoken" in (git_repo / ".env").read_text()
    assert generate_calls == []

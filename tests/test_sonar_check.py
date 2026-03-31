"""Tests for scripts/sonar_check.py"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import pytest

from .helpers import make_git_repo

# Add scripts/ to path so we can import directly
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import sonar_check as sc


def fake_result(stdout: str):
    return type("R", (), {"stdout": stdout, "returncode": 0})()


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def env_repo(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "myproject"\nversion = "1.2.3"\n'
    )
    (tmp_path / "src").mkdir()
    return tmp_path


@pytest.fixture
def git_repo(tmp_path):
    make_git_repo(
        tmp_path,
        pyproject_text='[project]\nname = "myproject"\nversion = "1.2.3"\n'
        "\n[tool.refactor-check]\nthreshold = 10\n",
    )
    (tmp_path / "src").mkdir(exist_ok=True)
    return tmp_path


# ---------------------------------------------------------------------------
# Unit tests — load_env
# ---------------------------------------------------------------------------


def test_load_env_sets_variables(env_repo, monkeypatch):
    (env_repo / ".env").write_text("FOO=bar\nBAZ=qux\n")
    monkeypatch.delenv("FOO", raising=False)
    monkeypatch.delenv("BAZ", raising=False)
    sc.load_env(env_repo)
    assert os.environ["FOO"] == "bar"
    assert os.environ["BAZ"] == "qux"


def test_load_env_does_not_overwrite_existing_var(env_repo, monkeypatch):
    monkeypatch.setenv("PRE_SET", "original")
    (env_repo / ".env").write_text("PRE_SET=fromfile\n")
    sc.load_env(env_repo)
    assert os.environ["PRE_SET"] == "original"


def test_load_env_missing_file_is_noop(env_repo):
    result = sc.load_env(env_repo)
    assert result is None


def test_load_env_ignores_comment_lines(env_repo, monkeypatch):
    (env_repo / ".env").write_text("# this is a comment\nREAL=val\n")
    monkeypatch.delenv("REAL", raising=False)
    sc.load_env(env_repo)
    assert os.environ.get("REAL") == "val"
    assert "# this is a comment" not in os.environ


def test_load_env_ignores_blank_lines(env_repo, monkeypatch):
    (env_repo / ".env").write_text("\n\nVAR=hello\n\n")
    monkeypatch.delenv("VAR", raising=False)
    sc.load_env(env_repo)
    assert os.environ.get("VAR") == "hello"


def test_load_env_ignores_lines_without_equals(env_repo, monkeypatch):
    (env_repo / ".env").write_text("NOTAKEYVALUE\nGOOD=yes\n")
    monkeypatch.delenv("GOOD", raising=False)
    sc.load_env(env_repo)
    assert os.environ.get("GOOD") == "yes"
    assert "NOTAKEYVALUE" not in os.environ


# ---------------------------------------------------------------------------
# Unit tests — read_project_meta
# ---------------------------------------------------------------------------


def test_read_project_meta_returns_name_and_version(env_repo):
    name, version = sc.read_project_meta(env_repo)
    assert name == "myproject"
    assert version == "1.2.3"


def test_read_project_meta_version_defaults_when_absent(env_repo):
    (env_repo / "pyproject.toml").write_text('[project]\nname = "noversion"\n')
    name, version = sc.read_project_meta(env_repo)
    assert name == "noversion"
    assert version == "0.1.0"


def test_read_project_meta_raises_when_file_missing(tmp_path):
    with pytest.raises(FileNotFoundError):
        sc.read_project_meta(tmp_path)


# ---------------------------------------------------------------------------
# Unit tests — read_sonar_sources
# ---------------------------------------------------------------------------


def test_read_sonar_sources_returns_configured_list(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[tool.sonar]\nsources = ["src", "scripts"]\n'
    )
    assert sc.read_sonar_sources(tmp_path) == ["src", "scripts"]


def test_read_sonar_sources_defaults_to_src_when_section_missing(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "x"\n')
    assert sc.read_sonar_sources(tmp_path) == ["src"]


def test_read_sonar_sources_defaults_to_src_when_file_missing(tmp_path):
    assert sc.read_sonar_sources(tmp_path) == ["src"]


# ---------------------------------------------------------------------------
# Unit tests — server_ready
# ---------------------------------------------------------------------------


def test_server_ready_returns_true_when_up(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess, "run", lambda *a, **kw: fake_result('{"status":"UP"}')
    )
    assert sc.server_ready("http://localhost:9000") is True


def test_server_ready_returns_false_when_starting(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess, "run", lambda *a, **kw: fake_result('{"status":"STARTING"}')
    )
    assert sc.server_ready("http://localhost:9000") is False


def test_server_ready_returns_false_when_unreachable(monkeypatch):
    monkeypatch.setattr(sc.subprocess, "run", lambda *a, **kw: fake_result(""))
    assert sc.server_ready("http://localhost:9000") is False


# ---------------------------------------------------------------------------
# Unit tests — coverage_stale
# ---------------------------------------------------------------------------


def test_coverage_stale_when_xml_missing(env_repo):
    assert sc.coverage_stale(env_repo, ["src"]) is True


def test_coverage_stale_when_xml_newer_than_src(env_repo):
    xml = env_repo / "coverage.xml"
    xml.write_text("")
    old = time.time() - 100
    os.utime(env_repo / "src", (old, old))
    os.utime(xml, (time.time(), time.time()))
    assert sc.coverage_stale(env_repo, ["src"]) is False


def test_coverage_stale_when_xml_older_than_src(env_repo):
    xml = env_repo / "coverage.xml"
    xml.write_text("")
    old = time.time() - 100
    os.utime(xml, (old, old))
    os.utime(env_repo / "src", (time.time(), time.time()))
    assert sc.coverage_stale(env_repo, ["src"]) is True


def test_coverage_stale_checks_all_source_dirs(env_repo):
    (env_repo / "scripts").mkdir()
    xml = env_repo / "coverage.xml"
    xml.write_text("")
    old = time.time() - 100
    os.utime(env_repo / "src", (old, old))
    os.utime(xml, (old - 10, old - 10))
    os.utime(env_repo / "scripts", (time.time(), time.time()))
    assert sc.coverage_stale(env_repo, ["src", "scripts"]) is True


def test_coverage_stale_ignores_missing_source_dirs(env_repo):
    xml = env_repo / "coverage.xml"
    xml.write_text("")
    old = time.time() - 100
    os.utime(env_repo / "src", (old, old))
    os.utime(xml, (time.time(), time.time()))
    assert sc.coverage_stale(env_repo, ["src", "nonexistent"]) is False


# ---------------------------------------------------------------------------
# Unit tests — read_ce_task_id
# ---------------------------------------------------------------------------


def test_read_ce_task_id_returns_id_from_report_file(tmp_path):
    sw = tmp_path / ".scannerwork"
    sw.mkdir()
    (sw / "report-task.txt").write_text(
        "projectKey=myproject\nceTaskId=AY1234abcd\nceTaskUrl=http://localhost:9000/api/ce/task?id=AY1234abcd\n"
    )
    assert sc.read_ce_task_id(tmp_path) == "AY1234abcd"


def test_read_ce_task_id_returns_empty_when_file_missing(tmp_path):
    assert sc.read_ce_task_id(tmp_path) == ""


def test_read_ce_task_id_returns_empty_when_key_absent(tmp_path):
    sw = tmp_path / ".scannerwork"
    sw.mkdir()
    (sw / "report-task.txt").write_text(
        "projectKey=myproject\nserverUrl=http://localhost:9000\n"
    )
    assert sc.read_ce_task_id(tmp_path) == ""


# ---------------------------------------------------------------------------
# Unit tests — wait_for_analysis
# ---------------------------------------------------------------------------


def test_wait_for_analysis_returns_true_on_success(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess,
        "run",
        lambda *a, **kw: fake_result('{"task":{"status":"SUCCESS"}}'),
    )
    monkeypatch.setattr(sc.time, "sleep", lambda n: None)
    assert sc.wait_for_analysis("http://localhost:9000", "tok", "AY123") is True


def test_wait_for_analysis_returns_false_on_failed(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess,
        "run",
        lambda *a, **kw: fake_result('{"task":{"status":"FAILED"}}'),
    )
    monkeypatch.setattr(sc.time, "sleep", lambda n: None)
    assert sc.wait_for_analysis("http://localhost:9000", "tok", "AY123") is False


def test_wait_for_analysis_returns_false_on_cancelled(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess,
        "run",
        lambda *a, **kw: fake_result('{"task":{"status":"CANCELLED"}}'),
    )
    monkeypatch.setattr(sc.time, "sleep", lambda n: None)
    assert sc.wait_for_analysis("http://localhost:9000", "tok", "AY123") is False


def test_wait_for_analysis_returns_false_on_invalid_json(monkeypatch):
    monkeypatch.setattr(sc.subprocess, "run", lambda *a, **kw: fake_result(""))
    monkeypatch.setattr(sc.time, "sleep", lambda n: None)
    assert sc.wait_for_analysis("http://localhost:9000", "tok", "AY123") is False


def test_wait_for_analysis_polls_until_success(monkeypatch):
    statuses = iter(
        [
            '{"task":{"status":"PENDING"}}',
            '{"task":{"status":"IN_PROGRESS"}}',
            '{"task":{"status":"SUCCESS"}}',
        ]
    )
    sleep_calls = []
    monkeypatch.setattr(
        sc.subprocess, "run", lambda *a, **kw: fake_result(next(statuses))
    )
    monkeypatch.setattr(sc.time, "sleep", lambda n: sleep_calls.append(n))
    assert sc.wait_for_analysis("http://localhost:9000", "tok", "AY123") is True
    assert len(sleep_calls) == 2  # slept twice before SUCCESS


# ---------------------------------------------------------------------------
# Unit tests — quality_gate_status
# ---------------------------------------------------------------------------


def test_quality_gate_status_ok(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess,
        "run",
        lambda *a, **kw: fake_result('{"projectStatus":{"status":"OK"}}'),
    )
    assert sc.quality_gate_status("http://localhost:9000", "tok", "proj") == "OK"


def test_quality_gate_status_none(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess,
        "run",
        lambda *a, **kw: fake_result('{"projectStatus":{"status":"NONE"}}'),
    )
    assert sc.quality_gate_status("http://localhost:9000", "tok", "proj") == "NONE"


def test_quality_gate_status_error(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess,
        "run",
        lambda *a, **kw: fake_result('{"projectStatus":{"status":"ERROR"}}'),
    )
    assert sc.quality_gate_status("http://localhost:9000", "tok", "proj") == "ERROR"


def test_quality_gate_status_invalid_json(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess, "run", lambda *a, **kw: fake_result("not-json-at-all")
    )
    assert sc.quality_gate_status("http://localhost:9000", "tok", "proj") == "ERROR"


def test_quality_gate_status_missing_keys(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess, "run", lambda *a, **kw: fake_result('{"something":"else"}')
    )
    assert sc.quality_gate_status("http://localhost:9000", "tok", "proj") == "ERROR"


def test_quality_gate_status_empty_response(monkeypatch):
    monkeypatch.setattr(sc.subprocess, "run", lambda *a, **kw: fake_result(""))
    assert sc.quality_gate_status("http://localhost:9000", "tok", "proj") == "ERROR"


# ---------------------------------------------------------------------------
# Unit tests — get_issues
# ---------------------------------------------------------------------------


def test_get_issues_returns_list(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess,
        "run",
        lambda *a, **kw: fake_result(
            '{"issues":[{"component":"proj:src/foo.py","line":10,"severity":"MAJOR","message":"some issue"}]}'
        ),
    )
    issues = sc.get_issues("http://localhost:9000", "tok", "proj")
    assert len(issues) == 1
    assert issues[0]["message"] == "some issue"


def test_get_issues_returns_empty_on_invalid_json(monkeypatch):
    monkeypatch.setattr(sc.subprocess, "run", lambda *a, **kw: fake_result(""))
    assert sc.get_issues("http://localhost:9000", "tok", "proj") == []


def test_get_issues_returns_empty_when_no_issues(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess, "run", lambda *a, **kw: fake_result('{"issues":[]}')
    )
    assert sc.get_issues("http://localhost:9000", "tok", "proj") == []


# ---------------------------------------------------------------------------
# Unit tests — get_default_gate_id
# ---------------------------------------------------------------------------


def test_get_default_gate_id_returns_id_of_default_gate(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess,
        "run",
        lambda *a, **kw: fake_result(
            '{"qualitygates":[{"id":1,"name":"Other"},{"id":42,"name":"Sonar way","isDefault":true}]}'
        ),
    )
    assert sc.get_default_gate_id("http://localhost:9000", "tok") == "42"


def test_get_default_gate_id_returns_empty_when_no_default(monkeypatch):
    monkeypatch.setattr(
        sc.subprocess,
        "run",
        lambda *a, **kw: fake_result('{"qualitygates":[{"id":1,"name":"Custom"}]}'),
    )
    assert sc.get_default_gate_id("http://localhost:9000", "tok") == ""


def test_get_default_gate_id_returns_empty_on_invalid_json(monkeypatch):
    monkeypatch.setattr(sc.subprocess, "run", lambda *a, **kw: fake_result(""))
    assert sc.get_default_gate_id("http://localhost:9000", "tok") == ""


# ---------------------------------------------------------------------------
# Unit tests — ensure_gate_assigned
# ---------------------------------------------------------------------------


def test_ensure_gate_assigned_passthrough_when_ok(monkeypatch):
    monkeypatch.setattr(
        sc,
        "get_default_gate_id",
        lambda *a: (_ for _ in ()).throw(AssertionError("should not call")),
    )
    assert sc.ensure_gate_assigned("http://localhost:9000", "tok", "proj", "OK") == "OK"


def test_ensure_gate_assigned_passthrough_when_error(monkeypatch):
    monkeypatch.setattr(
        sc,
        "get_default_gate_id",
        lambda *a: (_ for _ in ()).throw(AssertionError("should not call")),
    )
    assert (
        sc.ensure_gate_assigned("http://localhost:9000", "tok", "proj", "ERROR")
        == "ERROR"
    )


def test_ensure_gate_assigned_assigns_and_returns_refreshed_status(monkeypatch):
    assigned = []
    monkeypatch.setattr(sc, "get_default_gate_id", lambda *a: "42")
    monkeypatch.setattr(sc, "assign_quality_gate", lambda *a: assigned.append(a))
    monkeypatch.setattr(sc, "quality_gate_status", lambda *a: "OK")
    result = sc.ensure_gate_assigned("http://localhost:9000", "tok", "proj", "NONE")
    assert result == "OK"
    assert len(assigned) == 1


def test_ensure_gate_assigned_returns_none_when_no_default_gate(monkeypatch, capsys):
    monkeypatch.setattr(sc, "get_default_gate_id", lambda *a: "")
    result = sc.ensure_gate_assigned("http://localhost:9000", "tok", "proj", "NONE")
    assert result == "NONE"
    assert "no default quality gate" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# Integration tests — main()
# ---------------------------------------------------------------------------


def _patch_main_defaults(
    monkeypatch, *, server=True, token="faketoken", stale=False, gate="OK"
):
    """Patch all external calls with safe defaults. Override per test as needed."""
    monkeypatch.setattr(sc, "server_ready", lambda host: server)
    monkeypatch.setattr(sc, "coverage_stale", lambda root, dirs: stale)
    monkeypatch.setattr(sc, "generate_coverage", lambda root: None)
    monkeypatch.setattr(sc, "run_scanner", lambda *a, **kw: None)
    monkeypatch.setattr(sc, "read_ce_task_id", lambda root: "fake-task-id")
    monkeypatch.setattr(sc, "wait_for_analysis", lambda host, tok, task_id: True)
    monkeypatch.setattr(sc, "quality_gate_status", lambda *a: gate)
    monkeypatch.setattr(sc, "get_issues", lambda *a: [])
    monkeypatch.setattr(sc, "ensure_gate_assigned", lambda host, tok, key, s: s)
    monkeypatch.setattr(sc, "get_default_gate_id", lambda *a: "")
    monkeypatch.setattr(sc, "assign_quality_gate", lambda *a: None)
    monkeypatch.setattr(sc.time, "sleep", lambda n: None)
    if token:
        monkeypatch.setenv("SONAR_TOKEN", token)
    else:
        monkeypatch.delenv("SONAR_TOKEN", raising=False)


def test_main_skips_when_server_not_running(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    scanner_calls = []
    _patch_main_defaults(monkeypatch, server=False)
    monkeypatch.setattr(sc, "run_scanner", lambda *a, **kw: scanner_calls.append(a))

    sc.main()

    out = capsys.readouterr().out
    assert "not running" in out or "skipping" in out
    assert scanner_calls == []


def test_main_does_not_call_scanner_when_server_down(git_repo, monkeypatch):
    monkeypatch.chdir(git_repo)
    scanner_calls = []
    _patch_main_defaults(monkeypatch, server=False)
    monkeypatch.setattr(sc, "run_scanner", lambda *a, **kw: scanner_calls.append(a))

    sc.main()

    assert scanner_calls == []


def test_main_exits_1_when_token_missing(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _patch_main_defaults(monkeypatch, token=None)
    monkeypatch.delenv("SONAR_TOKEN", raising=False)

    with pytest.raises(SystemExit) as exc:
        sc.main()

    assert exc.value.code == 1
    out = capsys.readouterr().out
    assert "SONAR_TOKEN" in out
    assert "sonar-setup" in out


def test_main_exits_1_when_ce_task_id_missing(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _patch_main_defaults(monkeypatch)
    monkeypatch.setattr(sc, "read_ce_task_id", lambda root: "")

    with pytest.raises(SystemExit) as exc:
        sc.main()

    assert exc.value.code == 1
    assert "report-task.txt" in capsys.readouterr().out


def test_main_exits_1_when_analysis_task_fails(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _patch_main_defaults(monkeypatch)
    monkeypatch.setattr(sc, "wait_for_analysis", lambda host, tok, task_id: False)

    with pytest.raises(SystemExit) as exc:
        sc.main()

    assert exc.value.code == 1
    assert "analysis task failed" in capsys.readouterr().out


def test_main_waits_for_analysis_before_checking_gate(git_repo, monkeypatch):
    monkeypatch.chdir(git_repo)
    call_order = []
    _patch_main_defaults(monkeypatch)
    monkeypatch.setattr(
        sc,
        "wait_for_analysis",
        lambda host, tok, task_id: call_order.append("wait") or True,
    )
    monkeypatch.setattr(
        sc, "quality_gate_status", lambda *a: call_order.append("gate") or "OK"
    )

    sc.main()

    assert call_order == ["wait", "gate"]


def test_main_passes_gate_ok(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _patch_main_defaults(monkeypatch, gate="OK")

    sc.main()

    out = capsys.readouterr().out
    assert "PASSED" in out
    assert "OK" in out


def test_main_generates_coverage_when_stale(git_repo, monkeypatch):
    monkeypatch.chdir(git_repo)
    calls = []
    _patch_main_defaults(monkeypatch, stale=True)
    monkeypatch.setattr(sc, "generate_coverage", lambda root: calls.append(root))

    sc.main()

    assert len(calls) == 1


def test_main_does_not_generate_coverage_when_fresh(git_repo, monkeypatch):
    monkeypatch.chdir(git_repo)
    calls = []
    _patch_main_defaults(monkeypatch, stale=False)
    monkeypatch.setattr(sc, "generate_coverage", lambda root: calls.append(root))

    sc.main()

    assert calls == []


def test_main_exits_1_when_gate_fails(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _patch_main_defaults(monkeypatch, gate="ERROR")
    monkeypatch.setattr(
        sc,
        "get_issues",
        lambda *a: [
            {
                "component": "proj:src/foo.py",
                "line": 10,
                "severity": "MAJOR",
                "message": "bad code",
            },
        ],
    )

    with pytest.raises(SystemExit) as exc:
        sc.main()

    assert exc.value.code == 1
    out = capsys.readouterr().out
    assert "FAILED" in out
    assert "dashboard" in out
    assert "bad code" in out
    assert "MAJOR" in out


def test_main_uses_custom_host_from_env(git_repo, monkeypatch):
    monkeypatch.chdir(git_repo)
    monkeypatch.setenv("SONAR_HOST_URL", "http://custom:9001")
    received_hosts = []
    _patch_main_defaults(monkeypatch)
    monkeypatch.setattr(
        sc, "server_ready", lambda host: received_hosts.append(host) or True
    )

    sc.main()

    assert received_hosts == ["http://custom:9001"]


def test_main_loads_token_from_env_file(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    monkeypatch.delenv("SONAR_TOKEN", raising=False)
    (git_repo / ".env").write_text("SONAR_TOKEN=loadedtoken\n")
    _patch_main_defaults(monkeypatch, token=None)

    sc.main()

    out = capsys.readouterr().out
    assert "PASSED" in out


def test_main_delegates_gate_none_to_ensure_gate_assigned(
    git_repo, monkeypatch, capsys
):
    monkeypatch.chdir(git_repo)
    _patch_main_defaults(monkeypatch, gate="NONE")
    monkeypatch.setattr(sc, "ensure_gate_assigned", lambda host, tok, key, s: "OK")

    sc.main()

    assert "PASSED" in capsys.readouterr().out


def test_main_passes_sources_to_scanner(git_repo, monkeypatch):
    monkeypatch.chdir(git_repo)
    (git_repo / "pyproject.toml").write_text(
        '[project]\nname = "myproject"\nversion = "1.2.3"\n'
        '\n[tool.sonar]\nsources = ["src", "scripts"]\n'
    )
    scanner_calls = []
    _patch_main_defaults(monkeypatch)
    monkeypatch.setattr(
        sc,
        "run_scanner",
        lambda root, tok, host, key, ver, sources: scanner_calls.append(sources),
    )

    sc.main()

    assert scanner_calls == [["src", "scripts"]]

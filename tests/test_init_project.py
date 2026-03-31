"""Tests for the install-repo workflow."""

from __future__ import annotations

import importlib
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
ip = importlib.import_module("init_project")


REPO_ROOT = Path(__file__).resolve().parent.parent


def run_make(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["make", *args],
        cwd=REPO_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def test_install_repo_help_prints_approved_usage_examples():
    result = run_make("install-repo-help")

    assert result.returncode == 0
    assert "make install-repo TARGET=/path/to/new-repo" in result.stdout
    assert (
        "make install-repo TARGET=/path/to/new-repo "
        "PROJECT_NAME=my-app PACKAGE_NAME=my_app"
    ) in result.stdout
    assert "make install-repo TARGET=/path/to/new-repo DRY_RUN=1" in result.stdout
    assert "make install-repo TARGET=/path/to/new-repo FORCE=1" in result.stdout
    assert "TARGET        Required target repository path" in result.stdout
    assert "PROJECT_NAME  Optional project metadata name override" in result.stdout
    assert "PACKAGE_NAME  Optional Python package name override" in result.stdout
    assert "DRY_RUN=1     Preview actions without writing files" in result.stdout
    assert "FORCE=1       Allow overwriting generated target paths" in result.stdout


def test_parse_args_parses_required_target_only():
    args = ip.parse_args(["/tmp/new-repo"])

    assert args.target == "/tmp/new-repo"
    assert args.project_name is None
    assert args.package_name is None
    assert args.dry_run is False
    assert args.force is False


def test_parse_args_parses_all_supported_flags():
    args = ip.parse_args(
        [
            "/tmp/new-repo",
            "--project-name",
            "my-app",
            "--package-name",
            "my_app",
            "--dry-run",
            "--force",
        ]
    )

    assert args.target == "/tmp/new-repo"
    assert args.project_name == "my-app"
    assert args.package_name == "my_app"
    assert args.dry_run is True
    assert args.force is True


@pytest.mark.parametrize(
    ("name", "for_package", "expected"),
    [
        ("My---App  name", False, "my_app_name"),
        ("123-report", True, "pkg_123_report"),
        ("My-App", False, "my_app"),
    ],
)
def test_sanitize_name_normalizes_supported_inputs(
    name: str,
    for_package: bool,
    expected: str,
):
    assert ip.sanitize_name(name, for_package=for_package) == expected


@pytest.mark.parametrize(
    ("name", "for_package"),
    [
        ("!!!", True),
        ("   ", False),
    ],
)
def test_sanitize_name_raises_for_empty_sanitized_result(
    name: str,
    for_package: bool,
):
    with pytest.raises(ValueError, match="empty after sanitization"):
        ip.sanitize_name(name, for_package=for_package)


def test_derive_names_uses_target_folder_by_default():
    project_name, package_name = ip.derive_names(Path("/tmp/my-app"), None, None)

    assert project_name == "my_app"
    assert package_name == "my_app"


def test_derive_names_applies_project_and_package_overrides_independently():
    project_name, package_name = ip.derive_names(
        Path("/tmp/base-name"),
        "display-name",
        "pkg_name",
    )

    assert project_name == "display_name"
    assert package_name == "pkg_name"


@pytest.mark.parametrize(
    ("project_name", "package_name"),
    [
        ("   ", None),
        (None, "   "),
        (None, "!!!"),
    ],
)
def test_derive_names_raises_for_invalid_override_values(
    project_name: str | None,
    package_name: str | None,
):
    with pytest.raises(ValueError):
        ip.derive_names(Path("/tmp/repo"), project_name, package_name)


def test_tracked_files_returns_git_listed_paths_and_ignores_blank_lines(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    expected = [Path("src/boilerplate/__init__.py"), Path("tests/test_sample.py")]

    def fake_run(*args: object, **kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(
            args=["git", "ls-files"],
            returncode=0,
            stdout="src/boilerplate/__init__.py\ntests/test_sample.py\n\n",
            stderr="",
        )

    monkeypatch.setattr(ip.subprocess, "run", fake_run)

    assert ip.tracked_files(Path("/tmp/source")) == expected


@pytest.mark.parametrize(
    ("relative_path", "expected"),
    [
        (Path("docs/x.md"), True),
        (Path("AI.md"), True),
        (Path("CLAUDE.md"), True),
        (Path("AGENTS.md"), True),
        (Path(".ai/prompt.md"), False),
        (Path("src/docs_helper.py"), False),
        (Path("nested/AI.md"), False),
    ],
)
def test_is_explicitly_excluded_only_excludes_the_approved_paths(
    relative_path: Path,
    expected: bool,
):
    assert ip.is_explicitly_excluded(relative_path) is expected


def test_collect_conflicts_includes_copied_ai_and_renamed_package_targets(
    tmp_path: Path,
) -> None:
    target_root = tmp_path / "target"
    write_file(target_root / "pyproject.toml", "existing\n")
    write_file(target_root / "AI.md", "existing ai\n")
    write_file(target_root / "src" / "custom_pkg" / "__init__.py", "existing pkg\n")

    conflicts = ip.collect_conflicts(
        target_root,
        [Path("pyproject.toml"), Path("src/boilerplate/__init__.py")],
        "custom_pkg",
    )

    assert conflicts == [
        target_root / "pyproject.toml",
        target_root / "AI.md",
        target_root / "src" / "custom_pkg",
    ]


@pytest.mark.parametrize("path_kind", ["file", "directory"])
def test_maybe_remove_rejects_existing_paths_when_force_is_disabled(
    tmp_path: Path,
    path_kind: str,
) -> None:
    path = tmp_path / "existing"
    if path_kind == "file":
        write_file(path, "content\n")
    else:
        write_file(path / "nested.txt", "content\n")

    with pytest.raises(ValueError, match="target path already exists"):
        ip.maybe_remove(path, force=False, dry_run=False)

    assert path.exists()


def test_rename_package_dir_raises_when_placeholder_directory_is_missing(
    tmp_path: Path,
) -> None:
    target_root = tmp_path / "target"
    target_root.mkdir()

    with pytest.raises(ValueError, match="expected scaffold path is missing"):
        ip.rename_package_dir(
            target_root,
            "custom_pkg",
            force=False,
            dry_run=False,
        )


def test_install_repo_make_target_requires_target_variable():
    result = run_make("install-repo")

    assert result.returncode != 0
    assert "ERROR: TARGET is required" in result.stdout
    assert "Run 'make install-repo-help' for usage." in result.stdout


def test_ensure_safe_target_raises_for_boilerplate_repo():
    with pytest.raises(ValueError, match="target path cannot be the boilerplate"):
        ip.ensure_safe_target(REPO_ROOT, REPO_ROOT)


def test_main_returns_error_for_self_target(capsys: pytest.CaptureFixture[str]):
    exit_code = ip.main([str(REPO_ROOT)])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert captured.out == ""
    assert (
        captured.err.strip()
        == "ERROR: target path cannot be the boilerplate repository itself"
    )


def test_make_install_repo_forwards_name_override_flags(tmp_path: Path):
    target_root = tmp_path / "repo-name"

    result = run_make(
        "install-repo",
        f"TARGET={target_root}",
        "PROJECT_NAME=my-app",
        "PACKAGE_NAME=my_app",
        "DRY_RUN=1",
    )

    assert result.returncode == 0
    assert f"target {target_root}" in result.stdout
    assert "project_name my_app" in result.stdout
    assert "package_name my_app" in result.stdout
    assert "dry_run true" in result.stdout


def test_make_install_repo_forwards_dry_run_and_force_flags(tmp_path: Path):
    target_root = tmp_path / "repo-name"

    result = run_make(
        "install-repo",
        f"TARGET={target_root}",
        "DRY_RUN=1",
        "FORCE=1",
    )

    assert result.returncode == 0
    assert "dry_run true" in result.stdout
    assert "force true" in result.stdout


def test_make_install_repo_surfaces_self_target_error():
    result = run_make("install-repo", f"TARGET={REPO_ROOT}")

    assert result.returncode != 0
    assert (
        "ERROR: target path cannot be the boilerplate repository itself"
        in result.stderr
    )

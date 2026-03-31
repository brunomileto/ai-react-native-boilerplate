#!/usr/bin/env python3
"""Install this boilerplate into a target repository."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parent.parent
SOURCE_TEMPLATE = SOURCE_ROOT / "templates" / "CLAUDE.md.template"
PLACEHOLDER_PACKAGE = "boilerplate"
AI_FILENAME = "AI.md"
EXCLUDED_ROOT_PATHS = {
    Path(AI_FILENAME),
    Path("CLAUDE.md"),
    Path("AGENTS.md"),
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Install this boilerplate into a target repository."
    )
    parser.add_argument("target", help="Path to the target repository")
    parser.add_argument("--project-name", help="Override the project metadata name")
    parser.add_argument("--package-name", help="Override the Python package name")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview actions without writing files",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow overwriting generated target paths",
    )
    return parser.parse_args(argv)


def sanitize_name(name: str, *, for_package: bool) -> str:
    sanitized = re.sub(r"\W+", "_", name.strip().lower())
    sanitized = re.sub(r"_+", "_", sanitized).strip("_")
    if not sanitized:
        raise ValueError("name is empty after sanitization")
    if sanitized[0].isdigit():
        sanitized = f"pkg_{sanitized}"
    if for_package and not sanitized.isidentifier():
        raise ValueError(f"invalid package name after sanitization: {sanitized}")
    return sanitized


def derive_names(
    target_root: Path,
    project_name: str | None,
    package_name: str | None,
) -> tuple[str, str]:
    base_name = target_root.name
    resolved_project_name = sanitize_name(project_name or base_name, for_package=False)
    resolved_package_name = sanitize_name(package_name or base_name, for_package=True)
    return resolved_project_name, resolved_package_name


def ensure_safe_target(source_root: Path, target_root: Path) -> None:
    if source_root.resolve() == target_root.resolve():
        raise ValueError("target path cannot be the boilerplate repository itself")


def tracked_files(source_root: Path) -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=source_root,
        check=True,
        capture_output=True,
        text=True,
    )
    return [
        Path(line)
        for line in result.stdout.splitlines()
        if line
    ]


def is_explicitly_excluded(relative_path: Path) -> bool:
    if relative_path.parts and relative_path.parts[0] == "docs":
        return True
    return relative_path in EXCLUDED_ROOT_PATHS


def iter_copy_paths(source_root: Path) -> list[Path]:
    return [
        relative_path
        for relative_path in tracked_files(source_root)
        if not is_explicitly_excluded(relative_path)
    ]


def collect_conflicts(
    target_root: Path,
    relative_paths: list[Path],
    package_name: str,
) -> list[Path]:
    conflicts = [
        target_root / relative_path
        for relative_path in relative_paths
        if (target_root / relative_path).exists()
    ]

    ai_target = target_root / AI_FILENAME
    if ai_target.exists():
        conflicts.append(ai_target)

    if package_name != PLACEHOLDER_PACKAGE:
        package_target = target_root / "src" / package_name
        if package_target.exists():
            conflicts.append(package_target)

    return conflicts


def maybe_remove(path: Path, *, force: bool, dry_run: bool) -> None:
    if not path.exists():
        return
    if not force:
        raise ValueError(f"target path already exists: {path}")
    if dry_run:
        return
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
        return
    path.unlink()


def copy_tracked_files(
    source_root: Path,
    target_root: Path,
    relative_paths: list[Path],
    *,
    force: bool,
    dry_run: bool,
) -> list[str]:
    actions: list[str] = []
    for relative_path in relative_paths:
        source_path = source_root / relative_path
        target_path = target_root / relative_path
        maybe_remove(target_path, force=force, dry_run=dry_run)
        actions.append(f"copy {relative_path}")
        if dry_run:
            continue
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_path, target_path)
    return actions


def copy_ai_template(target_root: Path, *, force: bool, dry_run: bool) -> str:
    target_path = target_root / AI_FILENAME
    maybe_remove(target_path, force=force, dry_run=dry_run)
    if not dry_run:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SOURCE_TEMPLATE, target_path)
    return "copy templates/CLAUDE.md.template -> AI.md"


def rename_package_dir(
    target_root: Path,
    package_name: str,
    *,
    force: bool,
    dry_run: bool,
) -> str:
    if package_name == PLACEHOLDER_PACKAGE:
        return f"keep src/{PLACEHOLDER_PACKAGE}"

    source_dir = target_root / "src" / PLACEHOLDER_PACKAGE
    target_dir = target_root / "src" / package_name
    if not dry_run and not source_dir.exists():
        raise ValueError(f"expected scaffold path is missing: {source_dir}")
    maybe_remove(target_dir, force=force, dry_run=dry_run)
    if not dry_run:
        target_dir.parent.mkdir(parents=True, exist_ok=True)
        source_dir.rename(target_dir)
    return f"rename src/{PLACEHOLDER_PACKAGE} -> src/{package_name}"


def install_repo(
    target_root: Path,
    project_name: str | None = None,
    package_name: str | None = None,
    force: bool = False,
    dry_run: bool = False,
) -> list[str]:
    ensure_safe_target(SOURCE_ROOT, target_root)
    resolved_project_name, resolved_package_name = derive_names(
        target_root,
        project_name,
        package_name,
    )
    placeholder_source = SOURCE_ROOT / "src" / PLACEHOLDER_PACKAGE
    if not placeholder_source.exists():
        raise ValueError(f"expected scaffold path is missing: {placeholder_source}")

    relative_paths = iter_copy_paths(SOURCE_ROOT)
    conflicts = collect_conflicts(
        target_root,
        relative_paths,
        resolved_package_name,
    )
    if conflicts and not force:
        conflict_list = ", ".join(str(path) for path in conflicts)
        raise ValueError(f"generated target paths already exist: {conflict_list}")

    actions = [f"target {target_root}"]
    actions.append(f"project_name {resolved_project_name}")
    actions.append(f"package_name {resolved_package_name}")
    if dry_run:
        actions.append("dry_run true")
    if force:
        actions.append("force true")
    actions.extend(
        copy_tracked_files(
            SOURCE_ROOT,
            target_root,
            relative_paths,
            force=force,
            dry_run=dry_run,
        )
    )
    actions.append(copy_ai_template(target_root, force=force, dry_run=dry_run))
    actions.append(
        rename_package_dir(
            target_root,
            resolved_package_name,
            force=force,
            dry_run=dry_run,
        )
    )
    return actions


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        actions = install_repo(
            Path(args.target).resolve(),
            project_name=args.project_name,
            package_name=args.package_name,
            force=args.force,
            dry_run=args.dry_run,
        )
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    for action in actions:
        print(action)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

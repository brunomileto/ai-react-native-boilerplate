## Project Overview

A Python project scaffold that encodes AI-assisted development discipline as infrastructure — so the process is automatic, not something you have to remember. Provides a pre-commit CI pipeline, post-commit refactor detector, git hook management, and a CLAUDE.md template for new projects. Built to reflect the philosophy in `docs/ai-dev-workflow-reference.md`.

---

## Architecture

Single-purpose scaffold repo. No runtime application — only tooling, hooks, scripts, and templates.

The pre-commit hook runs the full quality check on every commit. The post-commit hook tracks accumulated changes and calls Claude Code when a refactor review is warranted.

```
commit → pre-commit hook  → make check (ruff, xenon, pylint, bandit, pip-audit, pytest)
                          → sonar_check.py (scanner → quality gate) [skipped if server down]
       → post-commit hook → accumulate diff → threshold hit → claude --print refactor review
```

**Refactor detector runs post-commit, not pre-commit** — so a needed refactor becomes the *next* atomic commit rather than blocking work that was already done correctly. Pre-commit would conflate two concerns: "is this code correct?" and "has enough accumulated to warrant a structural review?"

**Refactor counter resets only on a clean Claude pass** — skipping with `SKIP_REFACTOR_CHECK=1` keeps the counter accumulating. A pending refactor is not cleared by bypassing the check. Debt isn't forgiven by skipping.

---

## Stack

| Layer | Technology | Why |
|-------|------------|-----|
| Package management | uv | Fast, lockfile-based, manages Python version |
| Lint + format | ruff | Replaces black + isort + flake8 in one tool |
| Tests | pytest + pytest-cov | Standard, coverage built in |
| Complexity | xenon | Threshold enforcement on top of radon |
| Duplication | pylint (duplicate-code only) | Copy-paste detection without full pylint noise |
| Security scan | bandit | Static analysis for common Python security issues |
| Dep audit | pip-audit | Checks installed deps against OSV vulnerability database |
| Refactor review | Claude Code (`claude --print`) | Architectural smell detection above accumulated diff threshold |
| Static analysis (deep) | SonarQube (Docker) + SonarLint (IDE) | Catches hand-rolled parsers, `sys.path` hacks, expression-level cognitive complexity, contextual duplication — things ruff/xenon/pylint miss |

---

## Directory Structure

```
/
├── src/boilerplate/     # Package placeholder — rename to your project name
├── tests/               # Test suite mirroring src/ structure
├── templates/           # CLAUDE.md template for new projects
└── docs/                # Philosophy doc, overall plan, implementation steps
```

---

## Commands

| Command | What it does |
|---------|-------------|
| `make setup` | Full project setup: `uv sync` → install hooks → start SonarQube → configure quality gate |
| `make check` | Full CI pipeline: ruff, xenon, pylint, bandit, pip-audit, pytest |
| `make fmt` | Auto-format code (ruff format + ruff check --fix) |
| `make test` | Run pytest |
| `make lint` | Lint + format check only (no tests) |
| `make audit` | Dependency vulnerability scan |
| `make security` | Bandit static security scan |
| `make sonar-up` | Start SonarQube via Docker (waits until ready) |
| `make sonar-down` | Stop SonarQube |
| `make sonar` | Run sonar-scanner + check quality gate |
| `make sonar-setup` | Configure project and quality gate on a fresh SonarQube instance |
| `make refactor-check` | Run refactor detector manually |
| `make install-hooks` | Symlink hooks into the git hooks directory (worktree-safe) |

---

## Never Do

- Never add features beyond what the current implementation step requires

---

## Known Hurdles

- **CVE-2026-4539 in pygments (no fix available):** `pygments` is a transitive dep (via `rich`). CVE-2026-4539 has no fix version as of 2026-03-26 — `pip-audit --fix` confirms no upgrade path. `pip-audit` runs with `--ignore-vuln CVE-2026-4539` until pygments releases a fix. Remove the ignore flag when a patched version is available.

- **feat before test, always — even with TDD:** Tests are always written after the feature, never before. Classic TDD (failing test first) is not the practice here — the feature is implemented first, then tests are written for it. The commit order is always `feat:` then `test:`, never the reverse.

- **SonarQube requires `SONAR_ES_BOOTSTRAP_CHECKS_DISABLE` on local Docker:** SonarQube's embedded Elasticsearch requires the kernel parameter `vm.max_map_count=262144`. Local Docker environments typically do not have this set. `docker-compose.yml` sets `SONAR_ES_BOOTSTRAP_CHECKS_DISABLE: "true"` to bypass this for local dev. Do not use this flag on a shared or production SonarQube server.

- **`--network host` in sonar_check.py is Linux-only:** The containerized sonar-scanner uses `--network host` to reach `localhost:9000`. On macOS/Windows Docker Desktop this flag is silently ignored — set `SONAR_HOST_URL=http://host.docker.internal:9000` in `.env` instead.

- **Quality gate is `NONE` on a fresh SonarQube install:** Until a quality gate is explicitly assigned to the project, the API returns `"status":"NONE"`. `scripts/sonar_check.py` auto-assigns the default gate on first scan and re-polls. No manual setup needed.


# React Native AI Workflow Boilerplate Design

## What Is Being Built

This repo should be converted from a Python-oriented AI workflow scaffold into an Expo-first React Native + TypeScript boilerplate whose primary value is an AI-disciplined development workflow for real downstream projects, not product-specific application architecture.

The repo must be usable directly as a GitHub template or plain clone. It should ship a minimal but runnable Expo app shell at the repo root, then wrap that shell in the same style of workflow infrastructure the Python boilerplate uses today: `make` commands, local git hooks, quality gates, AI project-memory docs, and post-commit refactor review.

The boilerplate must not prescribe product-level app structure such as navigation, auth, API layers, state management, or design systems. Those decisions belong to each downstream app.

## Why

The goal is to reproduce the level of rigor described in [docs/ai-dev-workflow-reference.md](/home/mileto/dev/ai-react-native-boilerplate/docs/ai-dev-workflow-reference.md) for an Expo-first TypeScript React Native stack, while preserving the operational model of the Python version described in [AI-python.md](/home/mileto/dev/ai-react-native-boilerplate/AI-python.md).

That means:

- discipline encoded as repo infrastructure rather than personal memory
- local enforcement through hooks and scripts rather than GitHub Actions
- small, production-quality commits
- AI-assisted implementation with explicit human review points
- durable project memory through `CLAUDE.md`/`AI.md`-style docs

## Scope

This design covers one coherent product:

- an Expo-first, TypeScript-based workflow boilerplate repo

This design does not cover:

- a generator that injects tooling into arbitrary existing apps
- opinionated product architecture for downstream apps
- GitHub Actions as the primary enforcement mechanism
- autonomous implementation without user review gates

## Architecture

The repo should be organized around four layers:

1. `Expo app shell`
   A minimal runnable Expo application in TypeScript that lives at the repo root. Its only responsibility is proving the template boots, typechecks, lints, and tests correctly.

2. `Quality pipeline`
   A Make-driven command surface that exposes stable top-level commands such as `make setup`, `make check`, `make lint`, `make fmt`, `make test`, `make audit`, `make security`, `make refactor-check`, and `make install-hooks`. These commands wrap the underlying JS/TS toolchain so the workflow remains easy to remember and consistent with the Python boilerplate.

3. `Workflow enforcement`
   Local git hooks and repo-local scripts that enforce pre-commit quality gates and post-commit accumulated-diff refactor review.

4. `Project memory and templates`
   `CLAUDE.md.template`, `AI.md`, and supporting docs that tell future AI sessions how the project is meant to be worked on and where the constraints live.

High-level flow:

```text
developer change
→ pre-commit hook
→ make check
→ format/lint
→ typecheck
→ tests
→ dependency audit
→ security/static analysis
→ optional deep analysis
→ commit allowed

after commit
→ post-commit hook
→ accumulated diff tracking
→ AI refactor review when threshold is hit
```

The core architectural rule is that this repo is a quality-enforced Expo starter for real downstream projects, not a monorepo scaffold or an app starter kit with product opinions.

## Component Breakdown

### 1. Expo Runtime Shell

The boilerplate should include the smallest viable Expo + TypeScript app surface:

- Expo app entrypoint
- strict TypeScript configuration
- minimal testable component or screen
- minimal Expo configuration files

This app shell exists to anchor the workflow in a real Expo app package that downstream teams can use directly. It should not establish project-specific conventions beyond basic TypeScript and Expo correctness.

### 2. pnpm Package Management Layer

The JavaScript package manager should be `pnpm`.

This affects:

- install/setup flows
- lockfile choice
- Make targets
- script documentation
- any setup or initialization scripts

The command interface should keep `make` as the outer UX, but `pnpm` is the underlying package manager.

The repo should start as a single-package project, not a `pnpm` workspace. The root `package.json` is the actual Expo app package and the authoritative owner of runtime and tooling dependencies. Repo-local workflow scripts live inside the project as infrastructure files, not as separate workspace packages.

### 3. Make-Driven Command Surface

The Python boilerplate’s command ergonomics should be preserved, translated to the Expo/TypeScript toolchain.

Expected commands:

- `make setup`
- `make check`
- `make lint`
- `make fmt`
- `make test`
- `make audit`
- `make security`
- `make refactor-check`
- `make install-hooks`

Additional commands may be added if they serve the workflow and remain coherent.

### 4. Pre-Commit Quality Gate

The pre-commit hook should run the full repo quality gate, not just formatting.

Its purpose is to ensure a commit only lands if it already satisfies the local project standard. The exact commands may evolve, but the gate should include the React Native/TypeScript equivalents of the Python checks:

- formatting/lint validation
- TypeScript typecheck
- unit/component tests
- dependency audit
- security/static analysis
- optional deeper analysis when locally available

### 5. Post-Commit Refactor Detector

The post-commit workflow should preserve the Python system’s intent:

- track accumulated changes across commits
- trigger an AI refactor review when a threshold is hit
- treat refactoring as the next atomic task instead of blocking the current correct commit
- reset the accumulator only after a clean AI review
- keep accumulation intact when the review is skipped

The exact implementation can differ from the Python script, but the behavior must remain equivalent.

### 6. Project Initialization / Validation Script

The repo should provide setup logic that:

- validates required local tools
- runs `pnpm install`
- installs or symlinks hooks
- resolves template placeholders where needed
- prepares optional heavy tooling if supported

This script exists to reduce setup mistakes and make the boilerplate reproducible.

The setup flow should preserve normal Expo ergonomics for downstream projects. Commands such as `expo install` and ordinary root-level `pnpm add` usage should work without workspace-root special cases.

### 7. AI Context Package

The repo should include:

- an adapted `CLAUDE.md.template`
- an updated `AI.md`
- supporting documentation for the workflow and known hurdles

These files must be written for Expo + TypeScript rather than copied as Python leftovers.

### 8. Deep Analysis Slot

The Python boilerplate uses SonarQube for issues normal linters miss. The React Native version should preserve the architectural slot for deep analysis without assuming the exact same tool must be used.

The rule is not “use SonarQube no matter what.” The rule is “preserve an optional deeper analysis layer if it adds real signal for TS/RN.”

## Tooling Direction

The workflow should remain strict, but equivalent discipline matters more than superficial feature parity.

The baseline toolchain should be explicit rather than left as broad categories. This repo's value depends on a concrete, local-first quality stack that can be enforced consistently through `make`, hooks, and AI-readable documentation.

Required baseline tools:

- formatting/lint: `Biome`
- type safety: `tsc --noEmit`
- tests: `Jest` plus React Native Testing Library
- Expo/project health: `expo-doctor`
- dependency audit: `pnpm audit`
- security/static analysis: `Semgrep`
- dead code / unused dependencies: `Knip`
- cycle detection / structural hygiene: `Madge`
- deep analysis: `SonarQube`

Tool selection should prefer:

- local execution
- predictable CLI behavior
- stable integration into `make check`
- low false-positive rates relative to maintenance cost
- clear separation of responsibility so tools complement rather than duplicate each other

`SonarQube` is required in this design, not optional. Its purpose is to preserve the deeper structural-analysis layer present in the Python workflow and catch maintainability, duplication, and complexity issues that faster local tools may miss.

## Configuration Intent

The boilerplate must include repo-owned configuration for every required quality tool. The design does not need to define every flag in advance, but it must define what each tool's configuration is intended to enforce so the implementation does not drift into vague defaults.

Configuration intent by tool:

- `Biome`
  Must be the primary formatter and first-line linter for the repo. Its configuration should enforce consistent formatting, catch common correctness issues, and minimize stylistic drift without requiring overlapping formatter/linter combinations.

- `TypeScript` via `tsc --noEmit`
  Must be the authoritative type-safety gate. Its configuration should be strict enough to discourage weak typing patterns and fail the quality pipeline on real type regressions.

- `Jest` plus React Native Testing Library
  Must provide the baseline test harness for the Expo shell and related TypeScript code. Configuration should favor deterministic behavioral tests over brittle implementation-coupled tests.

- `expo-doctor`
  Must validate Expo-specific project health. Its role is to catch package mismatches, configuration drift, and environment issues that generic JavaScript tooling will not detect.

- `pnpm audit`
  Must provide dependency vulnerability scanning aligned with the chosen package manager. Configuration should define which severity levels are blocking and require explicit handling for any temporary exceptions.

- `Semgrep`
  Must provide local security and static-analysis coverage beyond formatting and typing. Its configuration should focus on high-signal rules relevant to TypeScript, JavaScript, shell scripts, and common integration risks while avoiding excessive noise.

- `Knip`
  Must detect unused files, exports, and dependencies. Its configuration should help keep the boilerplate lean and make dead-code accumulation visible early.

- `Madge`
  Must detect circular dependencies. Its configuration should support the repo's maintainability goals by treating dependency cycles as structural defects, even if introduced first as advisory.

- `SonarQube`
  Must provide deeper structural analysis that complements the faster local tools. Its configuration should emphasize maintainability, complexity, duplication, and issues that simpler linters do not reliably surface.

General configuration rules:

- each required tool must have committed repo-owned configuration where the tool supports it
- each tool must be executable locally through documented commands
- each tool must be wired into `make` targets and hooks where appropriate
- each tool must clearly indicate whether failures are blocking or advisory
- each tool's purpose should be documented briefly so future AI sessions understand why it exists

## Data Flow

### Setup Flow

1. Developer creates a project from the repo using GitHub template or clone.
2. Developer runs `make setup`.
3. Setup validates prerequisites, runs `pnpm install`, installs hooks, fills placeholders if needed, and prepares optional analysis tooling.
4. The repo becomes immediately runnable through Expo and immediately enforceable through `make check`.

### Daily Development Flow

1. Developer and AI make a small change.
2. Before commit, the pre-commit hook runs `make check`.
3. `make check` runs the full local quality pipeline:
   - formatting/lint
   - typecheck
   - tests
   - dependency audit
   - security/static analysis
   - optional deep analysis
4. If any blocking step fails, the commit is rejected.
5. If all blocking steps pass, the commit is allowed.

### Post-Commit Refactor Flow

1. After commit, the post-commit hook measures accumulated diff since the last clean refactor review.
2. If the threshold is not met, it records the new accumulated state and exits.
3. If the threshold is met, it invokes the AI refactor detector on the accumulated change set.
4. If the review says refactor is needed, that becomes the next atomic task and the counter does not reset.
5. The counter resets only after a clean review.

### AI Context Flow

1. A new AI session begins.
2. The AI reads `CLAUDE.md`, `AI.md`, and relevant docs.
3. Those docs define constraints, known hurdles, naming conventions, workflow expectations, and post-implementation discipline.
4. When new hurdles appear, they are added so future sessions inherit the lesson.

## Interfaces and Boundaries

The design depends on strict boundaries:

- the Expo app shell proves the workflow works but does not define downstream app architecture
- the repo root is the downstream Expo app package, not a placeholder workspace container
- workflow scripts enforce discipline but do not exempt themselves from quality gates
- `make` is the stable user-facing interface; underlying JS tools can change behind it if needed
- deep analysis is part of the architecture, but can be advisory if the infrastructure cost is high

Each unit should be understandable in isolation:

- app shell: “is the template runnable?”
- check pipeline: “is the repo compliant right now?”
- hook layer: “when are checks and reviews enforced?”
- AI docs: “how should this repo be worked on?”

## Error Handling

The workflow should fail closed by default. Required quality gates should block commits unless they have been explicitly designated advisory.

### Hard Blocking Failures

These should block the commit:

- lint or format failures
- TypeScript type errors
- failing tests
- dependency audit findings above the configured threshold
- security/static-analysis findings from rules designated as blocking

Failure messages should identify:

- which tool failed
- whether the failure is blocking
- the minimum next action to resolve it

### Soft Infrastructure Failures

These happen when the tooling environment fails rather than the code itself:

- deep-analysis server unavailable
- optional scanner not installed
- local environment incomplete for optional tooling

Recommended handling:

- core local gates must be self-contained and blocking
- optional deep analysis may be advisory/skippable if it depends on heavier infrastructure
- any skipped step must report clearly that it was skipped and why

Silent skipping is not acceptable.

### Workflow-State Failures

These are failures in the enforcement machinery itself:

- hooks not installed
- corrupted refactor state
- unresolved template placeholders
- scripts invoked in an invalid repo state

These should fail with repair-oriented output such as:

- run `make install-hooks`
- rerun `make setup`
- fix unresolved template metadata

Broken enforcement is itself a workflow defect and should not be silently tolerated.

### Refactor Detector Rules

- skipping a refactor review does not reset accumulated debt
- a pending structural issue remains pending until reviewed cleanly
- bypass is never treated as resolution

## Testing Strategy

This design concerns what must be tested, not how tests will be written.

The implementation should include tests that prove:

- setup scripts behave correctly for the supported repo states
- Make targets call the intended underlying toolchain
- hook installation logic works reliably
- pre-commit gating blocks on failures and passes on clean states
- post-commit accumulation and threshold behavior work as designed
- refactor state reset behavior matches the rules
- AI-context/template files are generated or copied into the right locations

The app shell itself should have just enough test coverage to prove the template is executable and testable. It should not grow into a demo app.

For the workflow scripts, tests should focus on behavior and contract boundaries rather than implementation details. The main question is not whether an internal helper was called; it is whether the workflow correctly enforces the development process.

## Constraints and Known Hurdles

Known constraints for this design:

- the current repo still contains Python-oriented structure and scripts, so the migration must intentionally replace or retire Python-specific workflow assumptions rather than layering TypeScript on top of them
- the repo is not currently a git repository in this workspace snapshot, so any commit-oriented automation should be designed for git use but cannot be validated through local commit history during design
- Expo is required as the development center and default downstream runtime
- `pnpm` is required as the package manager
- the default generated project should remain a single-package Expo repo unless a real multi-package need appears later
- GitHub Actions are out of scope as the primary enforcement path
- the repo must stay tooling-focused and avoid embedding product-level app architecture

## Success Criteria

This design succeeds if the resulting repo:

- is cloneable or usable as a GitHub template
- starts as a minimal runnable Expo + TypeScript project at the repo root
- exposes a Python-like Make-based workflow surface
- enforces local quality gates through hooks and scripts
- preserves the accumulated-diff AI refactor-review model
- provides AI-readable project memory tailored to Expo/TypeScript
- preserves normal Expo package-management ergonomics for downstream teams
- remains intentionally unopinionated about downstream app architecture

## Non-Goals

- shipping navigation, auth, API client, state management, or design system defaults
- supporting arbitrary pre-existing React Native projects as the initial product
- replacing human review with autonomous AI loops
- adding tools only to mimic the Python version without clear value in the TS/RN context

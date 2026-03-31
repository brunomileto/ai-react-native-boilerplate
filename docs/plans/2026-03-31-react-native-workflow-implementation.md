# React Native Workflow Boilerplate Implementation Plan

**Goal:** Convert the Python-oriented scaffold into a single-package Expo-first React Native + TypeScript boilerplate that ships the approved AI development workflow by default.

**Architecture:** The repo root is the actual Expo app package used by downstream projects. `make` remains the stable command surface, while `pnpm` scripts, repo-local TypeScript utilities, committed tool configuration, and hook entrypoints implement setup, quality gates, SonarQube analysis, and accumulated-diff refactor review without introducing workspace-root friction.

**Tech Stack:** Expo, React Native, TypeScript, pnpm, Biome, Jest, React Native Testing Library, Expo Doctor, pnpm audit, Semgrep, Knip, Madge, SonarQube, Node.js TypeScript scripts, shell git hooks, Docker Compose

**Files:**
- Create: `package.json` — define the root Expo app package, pnpm scripts, and tool dependencies
- Create: `app.json` — define minimal Expo metadata for the root app package
- Create: `tsconfig.json` — define strict TypeScript settings for Expo app code
- Create: `tsconfig.scripts.json` — define Node-oriented TypeScript settings for repo-local workflow scripts
- Create: `babel.config.js` — configure Expo Babel integration
- Create: `App.tsx` — provide the smallest runnable Expo application shell
- Create: `biome.json` — define repo-owned formatting and linting policy
- Create: `jest.config.ts` — configure Jest for Expo/React Native
- Create: `jest.setup.ts` — load shared React Native test setup
- Create: `.semgrep.yml` — define the local security/static-analysis ruleset
- Create: `knip.json` — define unused-file and unused-dependency detection boundaries
- Create: `madge.config.cjs` — define circular-dependency analysis inputs and exclusions
- Create: `scripts/types.ts` — define shared script-layer types for command execution, checks, and refactor state
- Create: `scripts/lib/exec.ts` — provide child-process execution helpers for repo-local TypeScript scripts
- Create: `scripts/lib/fs-state.ts` — provide file-system helpers for JSON state and template replacement
- Create: `scripts/lib/git.ts` — provide git command helpers for hook scripts and refactor-state logic
- Create: `scripts/check-env.ts` — validate required local tools and environment assumptions for setup
- Create: `scripts/init-project.ts` — initialize project metadata and sync AI context template files
- Create: `scripts/run-audit.ts` — execute `pnpm audit` with explicit blocking rules
- Create: `scripts/run-security.ts` — execute Semgrep with repo-owned configuration
- Create: `scripts/run-structure.ts` — execute Knip and Madge with clear blocking/advisory behavior
- Create: `scripts/run-sonar.ts` — execute SonarQube analysis and quality-gate polling
- Create: `scripts/refactor-check.ts` — implement accumulated-diff AI refactor review for the post-commit hook
- Modify: `Makefile` — replace Python/uv commands with the approved pnpm/Expo workflow surface
- Modify: `hooks/pre-commit` — run the new `make check` flow for the Expo/TypeScript stack
- Modify: `hooks/post-commit` — invoke the new Node/TypeScript refactor detector
- Modify: `scripts/install-hooks.sh` — keep worktree-safe hook installation for the React Native workflow repo
- Modify: `docker-compose.yml` — define the required local SonarQube service for deep analysis
- Modify: `sonar-project.properties` — define repo-owned SonarQube analysis targets and exclusions
- Modify: `AI.md` — rewrite the project memory file for Expo + TypeScript workflow expectations
- Modify: `templates/CLAUDE.md.template` — rewrite the project template for Expo + TypeScript projects
- Delete: `pnpm-workspace.yaml` — remove premature workspace structure so the root Expo app keeps normal package-manager ergonomics
- Delete: `pyproject.toml` — remove Python package-management and quality-tool entrypoints
- Delete: `uv.lock` — remove the Python lockfile
- Delete: `src/ai_react_native_boilerplate/__init__.py` — remove the Python package placeholder
- Delete: `scripts/init_project.py` — replace with the TypeScript implementation
- Delete: `scripts/refactor_check.py` — replace with the TypeScript implementation
- Delete: `scripts/sonar_check.py` — replace with the TypeScript implementation
- Delete: `scripts/sonar_setup.py` — retire the Python-specific SonarQube setup entrypoint
- Delete: `tests/test_placeholder.py` — remove Python placeholder tests
- Delete: `tests/test_init_project.py` — replace with JavaScript/TypeScript test coverage later
- Delete: `tests/test_refactor_check.py` — replace with JavaScript/TypeScript test coverage later
- Delete: `tests/test_sonar_check.py` — replace with JavaScript/TypeScript test coverage later
- Delete: `tests/test_sonar_setup.py` — replace with JavaScript/TypeScript test coverage later
- Delete: `tests/helpers.py` — replace with JavaScript/TypeScript test utilities later if needed
- Delete: `tests/__init__.py` — remove the Python package marker from the test tree
- Delete: `src/` — remove the Python source tree once the Expo shell is in place

---

### Task 1: Establish the root Expo runtime shell

**Files:**
- `package.json` — create
- `app.json` — create
- `tsconfig.json` — create

**What to build:**

`package.json`:
- Add scripts:
  - `setup: () => pnpm install` — install project dependencies in the root app package
  - `dev: () => expo start` — start the Expo development server from the repo root
  - `typecheck: () => tsc --noEmit` — run TypeScript type checking for app code
  - `check: () => pnpm run typecheck` — run the bootstrap gate while the full toolchain is still being wired
- Declare the Expo-compatible runtime dependencies needed for the root app package:
  - `expo`
  - `react`
  - `react-native`
  - `expo-status-bar`
- Declare the minimum development dependencies needed for Task 1:
  - `typescript`
  - `@types/react`
  - `@babel/core`
  - `babel-preset-expo`
- Add `"main": "expo/AppEntry"` so Expo resolves the root app entry correctly.
- Do not declare workspace metadata or workspace-only install instructions.

`app.json`:
- Define the minimal Expo metadata for a template app hosted at the repo root.

`tsconfig.json`:
- Extend Expo’s base TypeScript config.
- Enable strict type checking for app code.
- Keep the config focused on Expo app files and generated Expo types.

Non-obvious behavior:
> The root `package.json` is the downstream app package, not a tooling wrapper. The file must support ordinary Expo usage such as `pnpm expo start`, `expo install`, and root-level dependency ownership without workspace special cases.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 2: Add the root Expo entry files and remove workspace mode

**Files:**
- `babel.config.js` — create
- `App.tsx` — create
- `pnpm-workspace.yaml` — delete

**What to build:**

`babel.config.js`:
- Export `module.exports = function (api: { cache(value: boolean): void }): { presets: string[] }` in CommonJS form — configure Expo Babel preset resolution for the root app package.

`App.tsx`:
- Add `export default function App(): React.JSX.Element` — render the smallest possible Expo screen that proves the shell runs and is testable.
- Keep the component dependency surface minimal: root container, one title, one short explanatory message, and Expo status-bar integration.

Deletion:
- Remove `pnpm-workspace.yaml` so the repo behaves as a normal single-package Expo project and avoids workspace-root install friction.

Non-obvious behavior:
> Deleting `pnpm-workspace.yaml` is part of the product design, not cleanup. The repo must preserve normal Expo dependency-management ergonomics for downstream teams.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 3: Replace the bootstrap command surface with pnpm-backed Expo targets

**Files:**
- `Makefile` — modify
- `package.json` — modify
- `scripts/install-hooks.sh` — modify

**What to build:**

`Makefile`:
- Replace Python/uv bootstrap entrypoints with these targets:
  - `setup` — delegate to the named `pnpm` setup flow
  - `check` — delegate to the named `pnpm` check flow
  - `dev` — delegate to Expo development startup
  - `install-hooks` — delegate to the hook installation script
- Preserve target names as the stable outer interface.

`package.json`:
- Add script:
  - `install-hooks: () => bash scripts/install-hooks.sh` — install repo-owned git hooks

`scripts/install-hooks.sh`:
- Ensure the script remains worktree-safe and can be called from the root package workflow.
- Keep installation logic rooted at the repository root detected by git rather than the caller’s current directory.

Non-obvious behavior:
> At the end of this task, `make check` may still be narrower than the final quality gate, but it must already be valid for the new Expo/TypeScript repo state and must no longer depend on `uv` or Python package metadata.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 4: Commit the core local quality-tool policy

**Files:**
- `package.json` — modify
- `biome.json` — create
- `tsconfig.scripts.json` — create

**What to build:**

`package.json`:
- Add scripts:
  - `lint: () => biome lint .` — run the primary linter
  - `fmt: () => biome format . --write` — apply repository formatting
  - `fmt:check: () => biome format . --check` — validate repository formatting
- Add development dependencies for Biome and Node-oriented TypeScript execution used by later script tasks.

`biome.json`:
- Commit the repo-owned formatting and linting policy.
- Configure Biome as both the primary formatter and the first-line linter for app code, config files, and repo-local scripts where supported.

`tsconfig.scripts.json`:
- Add compiler options appropriate for Node-executed workflow scripts.
- Keep app settings and script settings separate so Node utilities do not weaken Expo app strictness.

Non-obvious behavior:
> This task defines what “formatted” and “lint-clean” mean locally before tests and deeper tooling arrive. The script TypeScript config exists because workflow utilities are part of the product and must be typed without polluting Expo settings.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 5: Add the Expo app test and doctor layer

**Files:**
- `package.json` — modify
- `jest.config.ts` — create
- `jest.setup.ts` — create

**What to build:**

`package.json`:
- Add scripts:
  - `test: () => jest` — run the Expo app and workflow-script test suite
  - `doctor: () => expo-doctor` — validate Expo-specific project health
  - `check: () => pnpm run fmt:check && pnpm run lint && pnpm run typecheck && pnpm run test && pnpm run doctor` — expand the quality gate to include the core local checks
- Add development dependencies required for Jest, React Native Testing Library, Expo-aware Jest presets, and any TypeScript/Jest bridge packages they require.

`jest.config.ts`:
- Add `const config: Config = { ... }` and `export default config` — configure Jest for Expo/React Native.
- Exclude repo-local workflow scripts from the app-shell test discovery where they would require different runtime assumptions.

`jest.setup.ts`:
- Register shared test setup for React Native Testing Library and any required Jest environment shims.

Non-obvious behavior:
> The app shell should stay tiny, but it must already be testable as an Expo app. `expo-doctor` belongs in the core gate because generic JS tooling cannot catch Expo-specific dependency drift.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 6: Build the shared workflow-script foundation and setup flow

**Files:**
- `scripts/types.ts` — create
- `scripts/lib/exec.ts` — create
- `scripts/lib/fs-state.ts` — create

**What to build:**

`scripts/types.ts`:
- Add `export type CheckName = 'format' | 'lint' | 'typecheck' | 'test' | 'doctor' | 'audit' | 'security' | 'structure' | 'sonar'`
- Add `export interface ExecOptions` — define `cwd?: string`, `env?: NodeJS.ProcessEnv`, and `stdio?: 'inherit' | 'pipe'`
- Add `export interface RefactorState` — define persisted accumulated-diff state with threshold bookkeeping and review status
- Add `export interface CheckResult` — define step name, blocking status, and human-readable outcome

`scripts/lib/exec.ts`:
- Add `runCommand(command: string, args: string[], options?: ExecOptions): Promise<void>` — execute a child process and reject on non-zero exit
- Add `runCommandCapture(command: string, args: string[], options?: ExecOptions): Promise<string>` — execute a child process and return stdout as text

`scripts/lib/fs-state.ts`:
- Add `ensureDirectory(path: string): Promise<void>` — create directories idempotently
- Add `readJsonFile<T>(path: string): Promise<T | null>` — read JSON state if it exists
- Add `writeJsonFile(path: string, value: unknown): Promise<void>` — persist formatted JSON state atomically
- Add `replaceTemplateTokens(path: string, replacements: Record<string, string>): Promise<void>` — replace required placeholders in template files

Non-obvious behavior:
> These files are the shared contract for later workflow tasks. They must stay generic enough to support audits, Sonar, hook logic, and initialization without growing into an ad hoc framework.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 7: Add environment validation and project initialization

**Files:**
- `scripts/check-env.ts` — create
- `scripts/init-project.ts` — create
- `package.json` — modify

**What to build:**

`scripts/check-env.ts`:
- Add `main(argv: string[]): Promise<void>` — validate required commands such as `node`, `pnpm`, `git`, `docker`, and Expo-capable tooling
- Add `validateCommands(commands: readonly string[]): Promise<void>` — fail with explicit guidance when a required command is missing

`scripts/init-project.ts`:
- Add `main(argv: string[]): Promise<void>` — initialize project metadata and sync AI project-memory templates
- Add `buildTemplateReplacements(argv: string[]): Record<string, string>` — derive replacement values from CLI args or current directory name
- Add `assertNoUnresolvedPlaceholders(paths: readonly string[]): Promise<void>` — fail if required template tokens remain after replacement

`package.json`:
- Add scripts:
  - `check-env: () => tsx scripts/check-env.ts`
  - `init-project: () => tsx scripts/init-project.ts`
  - `setup: () => pnpm run check-env && pnpm install && pnpm run init-project && pnpm run install-hooks` — wire the full setup flow in the approved order
- Add the runtime dependency needed to execute TypeScript workflow scripts directly from package scripts.

Non-obvious behavior:
> `init-project` must fail if required template placeholders remain unresolved after replacement. The setup flow should not silently leave a half-initialized downstream repo.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 8: Add audit, security, and structure analysis

**Files:**
- `.semgrep.yml` — create
- `knip.json` — create
- `madge.config.cjs` — create

**What to build:**

`.semgrep.yml`:
- Commit the repo-owned Semgrep ruleset with an intentionally high-signal baseline for TypeScript, JavaScript, and shell-script risks.

`knip.json`:
- Commit the repo-owned Knip configuration for unused files, exports, and dependencies within the single-package Expo repo layout.

`madge.config.cjs`:
- Export the Madge configuration for circular-dependency analysis, including entry roots and exclusions aligned with the root Expo app and repo-local scripts.

Non-obvious behavior:
> These configs are part of the product contract. They define what kinds of structural and security regressions the downstream project will surface locally by default.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 9: Wire audit, security, and structural checks into the gate

**Files:**
- `scripts/run-audit.ts` — create
- `scripts/run-security.ts` — create
- `scripts/run-structure.ts` — create

**What to build:**

`scripts/run-audit.ts`:
- Add `main(argv: string[]): Promise<void>` — execute the `pnpm audit` step
- Add `classifyAuditFailure(output: string): 'blocking' | 'advisory'` — determine whether findings should fail the gate based on the configured threshold

`scripts/run-security.ts`:
- Add `main(argv: string[]): Promise<void>` — execute Semgrep with the committed ruleset
- Add `formatSecurityFailure(output: string): string` — produce concise, actionable terminal output

`scripts/run-structure.ts`:
- Add `main(argv: string[]): Promise<void>` — execute Knip and Madge in deterministic order
- Add `runKnip(): Promise<void>` — execute unused-code analysis
- Add `runMadge(): Promise<void>` — execute circular-dependency analysis

Non-obvious behavior:
> Knip and Madge are part of the local quality story, not optional cleanup tools. If either step is advisory during rollout, the script output must still say that clearly.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 10: Expand package scripts and Make targets for the full local gate

**Files:**
- `package.json` — modify
- `Makefile` — modify

**What to build:**

`package.json`:
- Add scripts:
  - `audit: () => tsx scripts/run-audit.ts`
  - `security: () => tsx scripts/run-security.ts`
  - `structure: () => tsx scripts/run-structure.ts`
  - `check: () => pnpm run fmt:check && pnpm run lint && pnpm run typecheck && pnpm run test && pnpm run doctor && pnpm run audit && pnpm run security && pnpm run structure` — expand the gate to the full local non-Sonar pipeline

`Makefile`:
- Add or update:
  - `lint` — delegate to `pnpm run lint`
  - `fmt` — delegate to `pnpm run fmt`
  - `test` — delegate to `pnpm run test`
  - `audit` — delegate to `pnpm run audit`
  - `security` — delegate to `pnpm run security`
- Keep all targets as thin wrappers around named `pnpm` scripts rather than embedded command chains.

Non-obvious behavior:
> `make check` remains the stable external gate even as the underlying pnpm script expands. The order of checks should stay deterministic so failures are easy to interpret locally.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 11: Make SonarQube a repo-owned deep-analysis layer

**Files:**
- `docker-compose.yml` — modify
- `sonar-project.properties` — modify
- `scripts/run-sonar.ts` — create

**What to build:**

`docker-compose.yml`:
- Define the local SonarQube service required by the workflow.
- Preserve the local-development bootstrap handling needed to run SonarQube reliably in Docker.

`sonar-project.properties`:
- Commit the repo-owned SonarQube project configuration, including analysis roots, exclusions, and metadata consistent with the root Expo app and workflow-script layout.

`scripts/run-sonar.ts`:
- Add `main(argv: string[]): Promise<void>` — run the local SonarQube scan and quality-gate polling flow
- Add `ensureSonarAvailable(): Promise<void>` — fail clearly when the required SonarQube service is unavailable
- Add `waitForQualityGate(): Promise<void>` — poll until the analysis result is available and fail on a red gate

Non-obvious behavior:
> The spec reserves a deep-analysis slot but allows heavier infrastructure to be handled distinctly. This script must make the service contract explicit instead of silently assuming SonarQube is already healthy.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 12: Add SonarQube commands to package scripts and Make

**Files:**
- `package.json` — modify
- `Makefile` — modify

**What to build:**

`package.json`:
- Add scripts:
  - `sonar: () => tsx scripts/run-sonar.ts`
  - `sonar:up: () => docker compose up -d sonarqube`
  - `sonar:down: () => docker compose down sonarqube`
- Update `check` to include `pnpm run sonar` in the approved gate order once the SonarQube service contract exists.

`Makefile`:
- Add or update:
  - `sonar` — delegate to `pnpm run sonar`
  - `sonar-up` — delegate to `pnpm run sonar:up`
  - `sonar-down` — delegate to `pnpm run sonar:down`

Non-obvious behavior:
> SonarQube should be reachable through the same stable `make` surface as every other workflow tool so downstream developers do not have to memorize separate service commands.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 13: Port hook enforcement and accumulated-diff refactor review

**Files:**
- `scripts/lib/git.ts` — create
- `scripts/refactor-check.ts` — create
- `hooks/pre-commit` — modify

**What to build:**

`scripts/lib/git.ts`:
- Add `getGitRoot(): Promise<string>` — resolve the repository root or fail clearly outside a git repo
- Add `getHeadCommit(): Promise<string | null>` — read the current `HEAD` commit if present
- Add `getDiffStat(baseRef: string | null): Promise<number>` — return accumulated changed-line count for the refactor threshold
- Add `isGitRepository(): Promise<boolean>` — detect whether the current directory is a git repository

`scripts/refactor-check.ts`:
- Add `main(argv: string[]): Promise<void>` — load state, compute accumulated diff, and invoke AI review when needed
- Add `loadState(): Promise<RefactorState>` — read persisted refactor accumulator state
- Add `saveState(state: RefactorState): Promise<void>` — persist refactor accumulator state
- Add `shouldTriggerRefactorReview(diffCount: number, threshold: number): boolean` — decide when the threshold is met
- Add `runAiRefactorReview(diffCount: number): Promise<'clean' | 'needs-refactor' | 'skipped'>` — invoke the AI review command and classify the result
- Add `updateStateAfterReview(result: 'clean' | 'needs-refactor' | 'skipped', current: RefactorState, diffCount: number): RefactorState` — enforce reset and accumulation rules

`hooks/pre-commit`:
- Execute `make check` and exit non-zero on failure.

Non-obvious behavior:
> The refactor state resets only after a clean AI review. A skipped review preserves accumulated debt. A review that requests refactoring records the pending state and exits successfully so the next atomic commit can address it.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 14: Finish hook integration and expose refactor commands

**Files:**
- `hooks/post-commit` — modify
- `scripts/install-hooks.sh` — modify
- `package.json` — modify

**What to build:**

`hooks/post-commit`:
- Execute the refactor-check entrypoint without blocking the just-finished commit.

`scripts/install-hooks.sh`:
- Keep symlink-based, worktree-safe hook installation and target the updated hook files.

`package.json`:
- Add script:
  - `refactor-check: () => tsx scripts/refactor-check.ts`

Non-obvious behavior:
> The post-commit hook should report refactor-review outcomes clearly, but it must not retroactively fail the commit that already passed the pre-commit quality gate.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 15: Rewrite project memory and remove Python-only scaffolding

**Files:**
- `AI.md` — modify
- `templates/CLAUDE.md.template` — modify
- `pyproject.toml` — delete

**What to build:**

`AI.md`:
- Rewrite the project memory file so it describes:
  - the Expo + TypeScript stack
  - the approved toolchain and why each tool exists
  - `make` and `pnpm` commands
  - local hook-based enforcement
  - SonarQube deep analysis
  - refactor-review expectations
  - known-hurdle recording for Expo projects

`templates/CLAUDE.md.template`:
- Rewrite the starter template for Expo/TypeScript projects created from this repo.

Deletion:
- Remove `pyproject.toml` so the repo no longer advertises Python package management as an active workflow path.

Non-obvious behavior:
> The docs are part of the product. If the toolchain exists but the AI memory files still describe the Python workflow, the boilerplate is internally inconsistent.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 16: Remove the remaining Python implementation leftovers

**Files:**
- `uv.lock` — delete
- `src/` — delete
- `tests/` — delete

**What to build:**

Deletions:
- Remove `uv.lock` to eliminate the obsolete Python lockfile.
- Remove `src/` to eliminate the old Python package tree.
- Remove Python-only tests and helpers under `tests/`:
  - `tests/test_placeholder.py`
  - `tests/test_init_project.py`
  - `tests/test_refactor_check.py`
  - `tests/test_sonar_check.py`
  - `tests/test_sonar_setup.py`
  - `tests/helpers.py`
  - `tests/__init__.py`
- Remove obsolete Python workflow scripts once their TypeScript replacements exist:
  - `scripts/init_project.py`
  - `scripts/refactor_check.py`
  - `scripts/sonar_check.py`
  - `scripts/sonar_setup.py`

Non-obvious behavior:
> These deletions belong at the end so the repo does not lose behavior before the TypeScript replacements and updated docs are in place. The finished boilerplate must not present a split Python/Expo identity.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

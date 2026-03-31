# React Native Workflow Boilerplate Implementation Plan

**Goal:** Convert the current Python-oriented scaffold into an Expo-first React Native + TypeScript boilerplate that enforces the approved local AI workflow through `make`, `pnpm`, git hooks, repo-owned quality-tool configuration, and AI-aware project docs.

**Architecture:** The implementation replaces the Python runtime and Python tooling with a minimal Expo app shell plus a Node/TypeScript workflow layer. `make` remains the stable outer command surface. `pnpm` scripts, committed tool configs, hook entrypoints, and repo-local TypeScript utilities implement setup, quality gates, SonarQube integration, and accumulated-diff refactor review.

**Tech Stack:** Expo, React Native, TypeScript, pnpm, Biome, Jest, React Native Testing Library, Expo Doctor, pnpm audit, Semgrep, Knip, Madge, SonarQube, Node.js TypeScript scripts, shell git hooks, Docker Compose for local SonarQube

**Files:**
- Create: `package.json` — define the Expo app, pnpm scripts, and all approved quality-tool dependencies
- Create: `pnpm-workspace.yaml` — reserve workspace structure for repo-local tooling without imposing downstream app architecture
- Create: `app.json` — define minimal Expo metadata for the boilerplate shell
- Create: `tsconfig.json` — define strict TypeScript settings for Expo app code
- Create: `tsconfig.scripts.json` — define Node-oriented TypeScript settings for repo-local workflow scripts
- Create: `babel.config.js` — configure Expo Babel integration
- Create: `App.tsx` — provide the smallest runnable Expo application shell
- Create: `biome.json` — define repo-owned formatting and linting policy
- Create: `jest.config.ts` — configure Jest for Expo/React Native
- Create: `jest.setup.ts` — load React Native test helpers and shared test setup
- Create: `.semgrep.yml` — define the local security/static-analysis ruleset
- Create: `knip.json` — define unused-file and unused-dependency detection boundaries
- Create: `madge.config.cjs` — define circular-dependency analysis inputs and exclusions
- Create: `scripts/types.ts` — define shared script-layer types for process results, check steps, and refactor state
- Create: `scripts/lib/exec.ts` — provide shared process execution helpers for repo-local TypeScript scripts
- Create: `scripts/lib/fs-state.ts` — provide file-system helpers for state files and template replacement
- Create: `scripts/lib/git.ts` — provide git command helpers for hook scripts and refactor-state logic
- Create: `scripts/check-env.ts` — validate required local tools and environment assumptions for `make setup`
- Create: `scripts/init-project.ts` — initialize project metadata and sync AI context template files
- Create: `scripts/run-audit.ts` — execute `pnpm audit` with explicit blocking rules
- Create: `scripts/run-security.ts` — execute Semgrep with repo-owned configuration
- Create: `scripts/run-structure.ts` — execute Knip and Madge with clear blocking/advisory behavior
- Create: `scripts/run-sonar.ts` — execute SonarQube analysis and quality-gate polling
- Create: `scripts/refactor-check.ts` — implement accumulated-diff AI refactor review for the post-commit hook
- Modify: `Makefile` — replace Python/uv commands with the approved pnpm/Expo workflow surface
- Modify: `hooks/pre-commit` — run the new `make check` flow for the TypeScript/Expo stack
- Modify: `hooks/post-commit` — invoke the new Node/TypeScript refactor detector
- Modify: `scripts/install-hooks.sh` — keep worktree-safe hook installation for the React Native workflow repo
- Modify: `docker-compose.yml` — define the required local SonarQube service for deep analysis
- Modify: `sonar-project.properties` — define repo-owned SonarQube analysis targets and exclusions
- Modify: `AI.md` — rewrite the project memory file for Expo + TypeScript workflow expectations
- Modify: `templates/CLAUDE.md.template` — rewrite the project template for Expo + TypeScript projects
- Delete: `pyproject.toml` — remove the Python package-management and lint/test entrypoint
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
- Delete: `tests/__init__.py` — remove Python package marker from the test tree
- Delete: `src/` — remove the Python source tree once the Expo shell is in place

---

### Task 1: Establish the Expo + pnpm runtime shell

**Files:**
- `package.json` — create
- `pnpm-workspace.yaml` — create
- `app.json` — create
- `tsconfig.json` — create
- `babel.config.js` — create
- `App.tsx` — create
- `Makefile` — modify

**What to build:**

`package.json`:
- Add scripts:
  - `setup`: `pnpm install`
  - `dev`: start Expo
  - `typecheck`: run `tsc --noEmit`
  - `check`: run the bootstrap shell gate while the full toolchain is still being wired
- Declare the Expo, React, React Native, and TypeScript dependencies needed for the runtime shell and typecheck step.

`pnpm-workspace.yaml`:
- Define a minimal workspace layout that supports repo-local tooling without adding product-level app structure.

`app.json`:
- Define minimal Expo metadata for a template app.

`tsconfig.json`:
- Configure strict TypeScript compilation for Expo app code.

`babel.config.js`:
- Export `module.exports = function(api) { ... }` — configure Expo Babel preset resolution.

`App.tsx`:
- Add `export default function App(): React.JSX.Element` — render the smallest possible Expo screen that proves the shell runs and is testable.

`Makefile`:
- Replace the Python bootstrap entrypoints with:
  - `setup`
  - `check`
  - `dev`
- Delegate those targets to `pnpm` scripts so the repo immediately stops depending on `uv` and Python package metadata.

Non-obvious behavior:
> At the end of this task, `make check` may still be narrower than the final gate, but it must already be valid for the new Expo/TypeScript repo state. Later tasks expand the gate without changing the requirement that every commit ends in a passing `make check`.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 2: Commit the core local quality-tool configuration

**Files:**
- `package.json` — modify
- `biome.json` — create
- `tsconfig.scripts.json` — create
- `jest.config.ts` — create
- `jest.setup.ts` — create
- `Makefile` — modify

**What to build:**

`package.json`:
- Add scripts:
  - `lint`
  - `fmt`
  - `fmt:check`
  - `test`
  - `doctor`
- Add the Biome, Jest, React Native Testing Library, and any required TypeScript/Jest support dependencies.
- Update `check` so it runs:
  - format check
  - lint
  - typecheck
  - test
  - Expo Doctor

`biome.json`:
- Commit the repo-owned formatting and linting policy.
- Encode the design intent that Biome is both the primary formatter and the first-line linter.

`tsconfig.scripts.json`:
- Define Node-oriented compiler settings for repo-local workflow scripts without weakening the Expo app settings.

`jest.config.ts`:
- Add `export default config` — configure Jest for Expo/React Native and exclude non-runtime workflow scripts from app-shell test discovery where appropriate.

`jest.setup.ts`:
- Register shared test setup for React Native Testing Library and any required environment shims.

`Makefile`:
- Add or update:
  - `lint`
  - `fmt`
  - `test`
- Ensure each target delegates to named `pnpm` scripts rather than embedding long command chains inline.

Non-obvious behavior:
> This task commits the first repo-owned policy layer. The important outcome is not just that tools exist, but that the repo now defines what “formatted,” “lint-clean,” “typed,” and “testable” mean locally.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 3: Build the shared Node/TypeScript script layer and setup flow

**Files:**
- `scripts/types.ts` — create
- `scripts/lib/exec.ts` — create
- `scripts/lib/fs-state.ts` — create
- `scripts/check-env.ts` — create
- `scripts/init-project.ts` — create
- `package.json` — modify
- `Makefile` — modify

**What to build:**

`scripts/types.ts`:
- Add `export type CheckName = 'format' | 'lint' | 'typecheck' | 'test' | 'doctor' | 'audit' | 'security' | 'structure' | 'sonar'`
- Add `export interface ExecOptions` — define cwd, env overrides, and stdio policy
- Add `export interface RefactorState` — define persisted accumulated-diff state
- Add `export interface CheckResult` — define step name, blocking status, and human-readable outcome

`scripts/lib/exec.ts`:
- Add `runCommand(command: string, args: string[], options?: ExecOptions): Promise<void>` — execute a child process and reject on non-zero exit
- Add `runCommandCapture(command: string, args: string[], options?: ExecOptions): Promise<string>` — execute a child process and return stdout as text

`scripts/lib/fs-state.ts`:
- Add `ensureDirectory(path: string): Promise<void>` — create directories idempotently
- Add `readJsonFile<T>(path: string): Promise<T | null>` — read JSON state if it exists
- Add `writeJsonFile(path: string, value: unknown): Promise<void>` — persist formatted JSON state atomically
- Add `replaceTemplateTokens(path: string, replacements: Record<string, string>): Promise<void>` — replace required placeholders in template files

`scripts/check-env.ts`:
- Add `main(argv: string[]): Promise<void>` — validate required commands such as `node`, `pnpm`, `git`, `docker`, and Expo-capable tooling
- Add `validateCommands(commands: readonly string[]): Promise<void>` — fail with explicit guidance when a required command is missing

`scripts/init-project.ts`:
- Add `main(argv: string[]): Promise<void>` — initialize project metadata and sync AI project-memory templates
- Add `buildTemplateReplacements(argv: string[]): Record<string, string>` — derive replacement values from CLI args or current directory name
- Add `assertNoUnresolvedPlaceholders(paths: readonly string[]): Promise<void>` — fail if required template tokens remain after initialization

`package.json`:
- Add scripts:
  - `check-env`
  - `init-project`

`Makefile`:
- Make `setup` run:
  - environment validation
  - `pnpm install`
  - project initialization
  - hook installation

Non-obvious behavior:
> `init-project` must fail if required template placeholders remain unresolved after replacement. The setup flow should not silently leave a half-initialized repo.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 4: Add repo-owned audit, security, and structure-analysis tooling

**Files:**
- `.semgrep.yml` — create
- `knip.json` — create
- `madge.config.cjs` — create
- `scripts/run-audit.ts` — create
- `scripts/run-security.ts` — create
- `scripts/run-structure.ts` — create
- `package.json` — modify
- `Makefile` — modify

**What to build:**

`.semgrep.yml`:
- Commit the repo-owned Semgrep ruleset with an intentionally high-signal baseline for TypeScript, JavaScript, and shell script risks.

`knip.json`:
- Commit the repo-owned Knip configuration for unused files, exports, and dependencies.

`madge.config.cjs`:
- Export the Madge configuration for circular-dependency analysis, including entry roots and exclusions.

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

`package.json`:
- Add scripts:
  - `audit`
  - `security`
  - `structure`

`Makefile`:
- Add or update:
  - `audit`
  - `security`
- Ensure `make check` now runs audit, security, and structure through named scripts rather than hard-coded inline CLI.

Non-obvious behavior:
> Knip and Madge are part of the quality story, not optional cleanup toys. The plan should treat them as first-class structural hygiene tools even if one of them begins life as advisory for rollout reasons.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 5: Make SonarQube a required, repo-owned deep-analysis layer

**Files:**
- `docker-compose.yml` — modify
- `sonar-project.properties` — modify
- `scripts/run-sonar.ts` — create
- `package.json` — modify
- `Makefile` — modify

**What to build:**

`docker-compose.yml`:
- Define the local SonarQube service required by the workflow.
- Preserve the local-development bootstrap handling needed to run SonarQube reliably in Docker.

`sonar-project.properties`:
- Commit the repo-owned SonarQube project configuration, including analysis roots, exclusions, and metadata consistent with the new TypeScript/Expo repo layout.

`scripts/run-sonar.ts`:
- Add `main(argv: string[]): Promise<void>` — run the local SonarQube scan and quality-gate polling flow
- Add `ensureSonarAvailable(): Promise<void>` — fail clearly when the required SonarQube service is unavailable
- Add `waitForQualityGate(): Promise<void>` — poll until the analysis result is available and fail on a red gate

`package.json`:
- Add scripts:
  - `sonar`
  - `sonar:up`
  - `sonar:down`

`Makefile`:
- Add or update:
  - `sonar-up`
  - `sonar-down`
  - `sonar`
- Ensure `make check` includes SonarQube in the approved gate order once the service contract exists.

Non-obvious behavior:
> The spec now makes SonarQube required. That means the repo must own the service startup path, analysis configuration, and failure behavior. SonarQube should not be a loose “if you happen to have it” tool anymore.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 6: Port hook enforcement and accumulated-diff refactor review

**Files:**
- `scripts/lib/git.ts` — create
- `scripts/refactor-check.ts` — create
- `hooks/pre-commit` — modify
- `hooks/post-commit` — modify
- `scripts/install-hooks.sh` — modify
- `package.json` — modify
- `Makefile` — modify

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

`hooks/post-commit`:
- Execute the refactor-check entrypoint without blocking the just-finished commit.

`scripts/install-hooks.sh`:
- Keep symlink-based, worktree-safe hook installation and target the updated hook files.

`package.json`:
- Add script:
  - `refactor-check`

`Makefile`:
- Add or update:
  - `refactor-check`
  - `install-hooks`

Non-obvious behavior:
> The refactor state resets only after a clean AI review. A skipped review preserves accumulated debt. A review that requests refactoring records the pending state and exits successfully so the next atomic commit can address it.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

### Task 7: Rewrite project-memory docs and remove Python-only scaffolding

**Files:**
- `AI.md` — modify
- `templates/CLAUDE.md.template` — modify
- `pyproject.toml` — delete
- `uv.lock` — delete
- `src/ai_react_native_boilerplate/__init__.py` — delete
- `scripts/init_project.py` — delete
- `scripts/refactor_check.py` — delete
- `scripts/sonar_check.py` — delete
- `scripts/sonar_setup.py` — delete
- `tests/test_placeholder.py` — delete
- `tests/test_init_project.py` — delete
- `tests/test_refactor_check.py` — delete
- `tests/test_sonar_check.py` — delete
- `tests/test_sonar_setup.py` — delete
- `tests/helpers.py` — delete
- `tests/__init__.py` — delete
- `src/` — delete

**What to build:**

`AI.md`:
- Rewrite the project memory file so it describes:
  - Expo + TypeScript stack
  - the approved toolchain and why each tool exists
  - `make` and `pnpm` commands
  - local hook-based enforcement
  - SonarQube as a required deep-analysis layer
  - refactor-review expectations
  - known-hurdle recording for React Native projects

`templates/CLAUDE.md.template`:
- Rewrite the starter template for Expo/TypeScript projects created from this repo.

Deletions:
- Remove Python package metadata, Python workflow scripts, and Python test placeholders so the repo no longer presents a split identity.

Non-obvious behavior:
> The docs are part of the product. This task is not polish. If the toolchain exists but the AI memory files still describe the Python workflow, the boilerplate is internally inconsistent.

- [ ] **Verify:** `make check` — all checks must pass before committing
- [ ] **Commit:** Invoke the atomic-committer agent — it will inspect staged changes, propose a commit message, and execute the commit with your approval.
- [ ] **Trigger test-writer:** Start a fresh session, invoke test-writer with the spec path (`docs/specs/2026-03-30-react-native-workflow-design.md`) and this commit hash. It reads requirements, not source code.

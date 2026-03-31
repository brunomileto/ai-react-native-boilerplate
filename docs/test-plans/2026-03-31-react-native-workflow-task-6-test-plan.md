# Test Plan: React Native Workflow Task 6

**Spec:** `docs/specs/2026-03-30-react-native-workflow-design.md`
**Implementation Plan:** `docs/plans/2026-03-31-react-native-workflow-implementation.md` (Task 6)
**Date:** 2026-03-31

---

## Surface under test

Note: `git diff HEAD` was empty when this plan was prepared, so the surface below is derived from the current untracked Task 6 files and their exported interfaces rather than a tracked diff.

- `CheckName` type export in `scripts/types.ts`
- `ExecOptions` interface export in `scripts/types.ts`
- `RefactorState` interface export in `scripts/types.ts`
- `CheckResult` interface export in `scripts/types.ts`
- `runCommand(command: string, args: string[], options?: ExecOptions): Promise<void>` in `scripts/lib/exec.ts`
- `runCommandCapture(command: string, args: string[], options?: ExecOptions): Promise<string>` in `scripts/lib/exec.ts`
- `ensureDirectory(path: string): Promise<void>` in `scripts/lib/fs-state.ts`
- `readJsonFile<T>(path: string): Promise<T | null>` in `scripts/lib/fs-state.ts`
- `writeJsonFile(path: string, value: unknown): Promise<void>` in `scripts/lib/fs-state.ts`
- `replaceTemplateTokens(path: string, replacements: Record<string, string>): Promise<void>` in `scripts/lib/fs-state.ts`

---

## Test cases

### Happy path

| # | Scenario | Input / Setup | Expected behavior | Spec requirement |
|---|----------|---------------|-------------------|-----------------|
| 1 | Shared type contract exposes all workflow check names needed by later pipeline tasks | Typecheck a fixture that assigns each supported check name to `CheckName` | The exported union accepts `format`, `lint`, `typecheck`, `test`, `doctor`, `audit`, `security`, `structure`, and `sonar` so later workflow tasks can share one consistent contract | Design: Make-Driven Command Surface; Tooling Direction -> required baseline tools and deep analysis slot must be representable in shared workflow infrastructure |
| 2 | Execution options support repo-local script use cases | Typecheck a fixture using `ExecOptions` with `cwd`, `env`, and `stdio` values | The shared options interface accepts the fields needed for child-process execution in setup, checks, hooks, and analysis tasks | Design: Project Initialization / Validation Script; Workflow enforcement and quality pipeline need shared execution infrastructure |
| 3 | Refactor-state contract can represent accumulated-diff tracking lifecycle | Typecheck a fixture that populates `RefactorState` for an active review cycle | The exported interface can represent base/latest commit tracking, changed files, line counts, threshold, review-required state, and review timestamp | Design: Post-Commit Refactor Detector -> track accumulated changes, threshold bookkeeping, and review/reset state |
| 4 | `runCommand` resolves when a child process exits successfully | Invoke `runCommand` against a harmless command that exits `0` | The promise resolves without throwing and supports later workflow scripts that only need success/failure execution | Implementation Plan Task 6 -> execute a child process and reject on non-zero exit; Design: setup/check/hook scripts require local command execution |
| 5 | `runCommandCapture` returns stdout text for successful commands | Invoke `runCommandCapture` against a harmless command that writes to stdout and exits `0` | The promise resolves with captured stdout text so later scripts can inspect command output for environment/setup workflows | Implementation Plan Task 6 -> execute a child process and return stdout as text |
| 6 | `ensureDirectory` creates nested directories idempotently | Call `ensureDirectory` on a missing nested temp path, then call it again | The directory exists after the first call and the second call does not fail, matching setup-script expectations for repeatable initialization | Design: Project Initialization / Validation Script -> setup must reduce mistakes and remain reproducible |
| 7 | `writeJsonFile` persists formatted JSON state that `readJsonFile` can load back | Write a representative JSON object, then read it back through `readJsonFile` | The value round-trips correctly and the file is stored as repo-readable formatted JSON suitable for persisted workflow state | Design: Post-Commit Refactor Detector -> persisted accumulated-diff state; Implementation Plan Task 6 -> persist formatted JSON state |
| 8 | `replaceTemplateTokens` substitutes required placeholders in a template file | Prepare a temp template file with multiple known placeholder tokens and replacements | All provided tokens are replaced in the saved file so later project initialization can materialize AI/project-memory templates | Design: Project Initialization / Validation Script; AI Context Package |

### Edge cases

| # | Scenario | Input / Setup | Expected behavior | Spec requirement |
|---|----------|---------------|-------------------|-----------------|
| 1 | `runCommandCapture` trims trailing newline-oriented command output | Invoke `runCommandCapture` on a command that prints a line ending with `\n` | The returned string is the meaningful stdout text without surrounding trailing whitespace, giving later scripts stable parsing behavior | Implementation Plan Task 6 -> return stdout as text for repo-local workflow scripts |
| 2 | `runCommand` supports explicit pipe mode without requiring output capture | Invoke `runCommand` with `stdio: "pipe"` on a successful command | The command still resolves successfully, allowing later scripts to suppress inherited terminal output when needed | Design: quality pipeline and setup flow should have predictable local CLI behavior |
| 3 | `readJsonFile` treats a missing state file as an empty persisted state | Read from a temp path that does not exist | The helper returns `null` rather than throwing, allowing first-run workflow scripts to bootstrap cleanly | Design: Post-Commit Refactor Detector and setup flow must be reproducible on a fresh repo |
| 4 | `writeJsonFile` creates parent directories before persisting state | Write JSON to a file inside a missing nested directory tree | The helper creates the directory path automatically and the write succeeds | Design: Project Initialization / Validation Script -> reduce setup mistakes and support clean first-run initialization |
| 5 | `replaceTemplateTokens` replaces repeated occurrences of the same token | Use a template containing the same placeholder more than once | Every occurrence is replaced so generated docs/config files are internally consistent | Design: AI Context Package and setup flow placeholder resolution |
| 6 | `replaceTemplateTokens` leaves unrelated text unchanged | Use a template that mixes placeholders with ordinary content | Only specified tokens are replaced; non-placeholder content is preserved exactly | Design: Project Initialization / Validation Script -> resolve template placeholders where needed without damaging repo-owned templates |

### Error conditions

| # | Scenario | Input / Setup | Expected behavior | Spec requirement |
|---|----------|---------------|-------------------|-----------------|
| 1 | `runCommand` rejects on non-zero child-process exit with actionable context | Invoke `runCommand` on a command that exits non-zero and emits stderr | The promise rejects with an error that includes the command and exit status so setup/check scripts fail clearly instead of silently | Implementation Plan Task 6 -> reject on non-zero exit; Design: local execution should have predictable CLI behavior |
| 2 | `runCommandCapture` rejects on non-zero child-process exit with captured stderr | Invoke `runCommandCapture` on a command that exits non-zero and writes stderr | The promise rejects with an error that surfaces the failure details needed to diagnose broken setup or validation steps | Implementation Plan Task 6 -> reject on failure while capturing output |
| 3 | `runCommandCapture` rejects when called with `stdio: "inherit"` | Invoke `runCommandCapture` with `options.stdio` explicitly set to `inherit` | The helper throws immediately because capture mode requires piped stdio, preventing silent misuse by later scripts | Implementation Plan Task 6 -> `runCommandCapture` must return stdout as text, which requires piped execution |
| 4 | `readJsonFile` does not swallow malformed JSON or unrelated filesystem errors | Read a temp file containing invalid JSON and separately provoke a non-`ENOENT` read failure where feasible | The helper throws the underlying error instead of returning `null`, so corrupted workflow state is surfaced as a real problem | Implementation Plan Task 6 -> read JSON state if it exists, not ignore invalid state |
| 5 | `replaceTemplateTokens` surfaces filesystem failures | Invoke `replaceTemplateTokens` on a missing or unreadable file | The helper rejects so project initialization cannot silently succeed with unresolved templates | Design: Project Initialization / Validation Script -> setup must not leave a half-initialized repo state |

### Integration points

| # | Scenario | Input / Setup | Expected behavior | Spec requirement |
|---|----------|---------------|-------------------|-----------------|
| 1 | Shared script helpers are sufficient to support later setup and validation scripts | Typecheck or exercise a thin fixture script that uses `ExecOptions`, `runCommand`, `runCommandCapture`, and `replaceTemplateTokens` together | The Task 6 foundation supports command execution plus template/state management without requiring task-specific helper rewrites | Design: Project Initialization / Validation Script; Non-obvious behavior in Task 6 -> shared contract for later workflow tasks |
| 2 | Refactor detector state can be persisted and restored through the file helpers | Write a representative `RefactorState` object with `writeJsonFile`, then read it back with `readJsonFile` | The persisted data round-trips in a shape suitable for accumulated-diff review logic in later tasks | Design: Post-Commit Refactor Detector |
| 3 | Shared check-result typing can represent blocking and advisory workflow outcomes | Typecheck fixtures that model both blocking and non-blocking tool results via `CheckResult` | Later quality-pipeline tasks can report outcomes consistently while distinguishing blocking failures from advisory checks | Design: Configuration Intent -> each tool must clearly indicate whether failures are blocking or advisory |
| 4 | Template replacement helpers support AI/project-memory initialization paths | Use a temp file shaped like a project-memory template and apply replacements | The helper behavior is compatible with downstream initialization of `CLAUDE.md.template`-style assets described by the spec | Design: AI Context Package; Project Initialization / Validation Script |

---

## Gaps flagged

- The design requires project initialization to resolve template placeholders and preserve reproducible setup, but Task 6 only introduces the low-level replacement helper. The spec does not define whether tests at this stage should assert behavior for unresolved placeholders, or leave that entirely to Task 7 where placeholder validation is added.
- The spec says the shared script foundation must remain generic enough for audits, Sonar, hook logic, and initialization. That requirement supports contract-level tests around exported types and helpers, but it does not specify whether those contracts should be protected mainly by runtime tests, compile-time type tests, or both. Human confirmation is needed on the expected mix.
- The spec requires atomic JSON persistence suitable for workflow state, but it does not explicitly state how write failures during the temporary-file rename should be handled or cleaned up. Tests can assert failure propagation, but cleanup policy is not specified.

## Cases requiring domain knowledge

- None identified beyond the policy decisions above about how much of this infrastructure contract should be enforced through compile-time type tests versus runtime tests.

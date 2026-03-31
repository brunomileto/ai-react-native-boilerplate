# Test Plan: React Native Workflow Task 5

**Spec:** `docs/specs/2026-03-30-react-native-workflow-design.md`
**Implementation Plan:** `docs/plans/2026-03-31-react-native-workflow-implementation.md` (Task 5)
**Date:** 2026-03-31

---

## Surface under test

Note: `git diff HEAD` was empty when this plan was prepared, so the surface below is derived from the committed Task 5 files and command interfaces rather than an uncommitted diff.

- `App(): React.JSX.Element` in `App.tsx`
- `package.json` script interface:
  - `test`
  - `doctor`
  - `check`
- `config: Config` default export in `jest.config.ts`
- `jest.setup.ts` global Jest setup registration

---

## Test cases

### Happy path

| # | Scenario | Input / Setup | Expected behavior | Spec requirement |
|---|----------|---------------|-------------------|-----------------|
| 1 | Expo app shell renders the minimal root UI | Render `App` with React Native Testing Library | The screen renders a root shell with the boilerplate title text and the short explanatory message intended for the minimal Expo shell | Design: Component Breakdown -> `Expo Runtime Shell`; Tooling Direction -> `Jest plus React Native Testing Library` must provide baseline harness for the Expo shell |
| 2 | App shell remains testable under the configured Expo/Jest preset | Run the app-shell test through the repo Jest config | The test executes successfully in the Expo-aware Jest environment without extra per-test environment setup | Design: Tooling Direction -> required baseline tools include `Jest` plus React Native Testing Library; Configuration Intent -> test harness for the Expo shell |
| 3 | `check` command includes the full core local gate for this stage | Read `package.json` scripts | `check` composes formatting, lint, typecheck, tests, and Expo doctor in one blocking command surface | Design: Make-Driven Command Surface; Pre-Commit Quality Gate; Configuration Intent -> each tool executable locally and wired into `make` targets/hooks |
| 4 | Expo doctor is exposed as a first-class script | Read `package.json` scripts | `doctor` is present and invokes Expo project-health validation through the package-manager command surface | Design: Tooling Direction -> `expo-doctor` required baseline tool; Configuration Intent -> `expo-doctor` validates Expo-specific project health |

### Edge cases

| # | Scenario | Input / Setup | Expected behavior | Spec requirement |
|---|----------|---------------|-------------------|-----------------|
| 1 | Workflow scripts are not treated as app-shell Jest tests | Inspect `jest.config.ts` test discovery settings | Repo-local workflow scripts under `scripts/` are excluded from app-shell test discovery so app tests do not inherit the wrong runtime assumptions | Task 5 non-obvious behavior in implementation plan; Design: Configuration Intent -> Jest config should provide the baseline harness for the Expo shell and related TS code |
| 2 | Jest setup is safe across repeated test runs in one process | Create multiple app-shell tests that each render `App` | Cleanup runs between tests so prior renders do not leak UI state into later assertions | Design: Configuration Intent -> tests should favor deterministic behavioral tests |
| 3 | Empty app-test inventory does not fail Jest bootstrap during initial wiring | Execute Jest with no matching app test files in a controlled fixture or assert config flag presence | The configured Jest layer tolerates zero matching tests during bootstrap instead of failing the command surface immediately | Inference from Task 5 implementation surface: current config intentionally enables bootstrap tolerance while the test layer is being introduced; requires human confirmation if this tolerance is meant to persist |

### Error conditions

| # | Scenario | Input / Setup | Expected behavior | Spec requirement |
|---|----------|---------------|-------------------|-----------------|
| 1 | Missing Expo-aware Jest preset is treated as a broken test harness configuration | Validate exported Jest config structure | The config must reference the Expo-aware preset; if changed or removed, the harness no longer satisfies the Expo-shell requirement and the test should fail | Design: Tooling Direction -> required baseline tools include Expo-aware Jest harness for the Expo shell |
| 2 | Missing Jest setup registration is treated as a broken shared test environment | Validate exported Jest config structure | `setupFilesAfterEnv` must include the shared setup module so global test cleanup/shims are not silently skipped | Task 5 -> `jest.setup.ts` must register shared test setup |
| 3 | Missing `doctor` or `test` from `check` is treated as a quality-gate regression | Read `package.json` scripts | If `check` omits either `test` or `doctor`, the regression is caught because the core local gate no longer matches the required baseline | Design: Pre-Commit Quality Gate; Tooling Direction -> tests and `expo-doctor` are part of the required baseline |

### Integration points

| # | Scenario | Input / Setup | Expected behavior | Spec requirement |
|---|----------|---------------|-------------------|-----------------|
| 1 | `make check` continues to delegate to the expanded package-level gate | Read `Makefile` and `package.json` together | `make check` still routes to `pnpm run check`, and that package script now includes format, lint, typecheck, test, and doctor | Design: Make-Driven Command Surface; Pre-Commit Quality Gate |
| 2 | Shared Jest setup integrates with React Native Testing Library cleanup | Run multiple component tests in one suite | The global setup cleans rendered trees after each test without each test file needing to register cleanup manually | Task 5 -> shared test setup for React Native Testing Library |
| 3 | App-shell test coverage and Expo doctor together cover both behavioral and Expo-specific health concerns | Review command/config surface and execute representative checks where feasible | The repo has one layer for app behavior (`jest`) and a separate layer for Expo dependency/config drift (`expo-doctor`), matching the intended tool separation | Design: Tooling Direction; Configuration Intent for Jest and `expo-doctor` |

---

## Gaps flagged

- The spec requires `Jest` plus React Native Testing Library as the baseline test harness and requires `expo-doctor` in the core gate. That clearly justifies tests for Task 5.
- The spec does not explicitly say whether command-surface checks for `package.json` and `jest.config.ts` should be implemented as automated tests, or whether some of that wiring is covered only by `make check`. This plan includes config assertions because Task 5 is primarily infrastructure, but the human reviewer should confirm that level of test coverage is desired.
- The current committed Jest config allows `passWithNoTests`. The design emphasizes having a baseline harness for the Expo shell, but it does not state whether zero-test tolerance is acceptable only during bootstrap or as a durable repo policy.

## Cases requiring domain knowledge

- None identified beyond the policy decision on whether infrastructure wiring assertions should live in automated tests versus relying solely on command execution in verification.

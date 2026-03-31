# Project: [Name]

## Project Overview
[One tight paragraph. What is this, what problem does it solve, who is it for, and how is it deployed.]

---

## Commands

```bash
# Run full CI pipeline
make ci

# Run tests
make test

# Run linter
make lint

# Format code
make fmt

# Security scan
make security

# Dependency audit
make audit

# Run refactor detector manually
make refactor-check

# [Add project-specific commands below — dev server, deploy, migrations, etc.]
```

---

## Architecture (Optional if makes sense for the project)
[How the system is structured, main components, and why. Include job flow, data flow, or pipeline if relevant. ASCII diagrams welcome.]

### Models *(optional — delete if not applicable)*
- `[ModelName]` — [what it represents, key relationships]

### Services *(optional — delete if not applicable)*
- `[ServiceName]` — [what it does, when it's called]

### Background Jobs *(optional — delete if not applicable)*
- `[JobName]` — [what it does, frequency or trigger]

---

## Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| Backend | | |
| Frontend | | |
| Database | | |
| Background Jobs | | |
| Auth | | |
| Hosting / Infra | | |
| CI | | |

*Only fill the "Why" column if you have a specific, project-specific reason. A generic answer ("it's fast", "industry standard") wastes context — delete the column entirely if you can't be specific.*

---

## Directory Structure
[Only document what isn't obvious from the name alone.]

```
/
├── [dir]/       # [what lives here and why it's not obvious]
├── [dir]/       # [what lives here and why it's not obvious]
└── [dir]/       # [what lives here and why it's not obvious]
```

---

## Environment Variables

```
[VAR_NAME]        # [what it's for]
[VAR_NAME]        # [what it's for — mark optional if it has a default]
SONAR_TOKEN       # SonarQube auth token — generate at http://localhost:9000/account/security
# SONAR_HOST_URL  # Optional — defaults to http://localhost:9000
#                 # macOS/Windows Docker Desktop: set to http://host.docker.internal:9000
```

---

## Coding Conventions

### Structure
[How files and classes are organized internally. E.g. ordering of methods inside a class, where validation lives, how modules are split.]

### Patterns
[The recurring patterns used in this project. AI must follow these — not invent new ones.]

- [e.g., "All external API calls go through a service object, never directly from a controller"]
- [e.g., "Business logic lives in service objects, not models"]
- [e.g., "All background jobs are idempotent"]

### Naming
[How things are named. Be explicit — AI will follow whatever it sees.]

- Files: [e.g., snake_case]
- Classes: [e.g., PascalCase]
- [Anything non-obvious or project-specific]

---

## Never Do

Hard constraints — things AI must never do regardless of what it's asked. Examples:

- [Never catch bare exceptions — always catch specific exception types]
- [Never add scope beyond what the current task requires]
- Never [add your project-specific constraints here]

---

## Known Hurdles
[Institutional memory of the project. Add anything that took effort to figure out and would be costly to re-discover:
technical problems and their fixes, non-obvious decisions and why they were made, external API quirks,
behavioral corrections after Claude did something wrong. Updated continuously — never a one-time setup.]

- **Biome format validation command:** The installed Biome CLI does not support `biome format --check`. Use `biome check . --formatter-enabled=true --linter-enabled=false --organize-imports-enabled=false` when the workflow needs formatter-only validation.
- **Expo local state must be untracked, not just ignored:** `expo-doctor` continues to fail the common setup check if files inside `.expo/` are still tracked in Git. Add `.expo/` to `.gitignore` and remove any tracked `.expo` files from the index.
- **Expo SDK 53 Jest with pnpm needs extra config:** The default `jest-expo` preset does not fully account for `pnpm` virtual-store paths. Keep a pnpm-aware `transformIgnorePatterns` override in `jest.config.ts`, and map `@react-native/js-polyfills/error-guard` to a local CommonJS shim so the Expo preset can boot and app tests can run.
- **[Problem / Decision / Quirk]:** [What happened, what was decided, and why]

---

## Post-Implementation Checklist

- [ ] CLAUDE.md updated if a new hurdle was hit or a new pattern emerged
- [ ] Atomic commit with a clear, descriptive message

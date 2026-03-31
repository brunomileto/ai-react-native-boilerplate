# AI-Assisted Development Workflow — Personal Reference

> A living document capturing practices, tools, and techniques to improve how I work with AI today.
> Built from first principles over a long conversation — not copied from anywhere.

---

## The Core Philosophy

The goal is not autonomous AI. It is **man in the loop**, with AI handling execution while I retain judgment, architectural decisions, and quality control. The bottleneck to eliminate is not thinking time — it is the mechanical work around thinking.

Key insight from Akita: *"A IA é seu espelho. Se for incompetente, vai produzir coisas ruins mais rápido. Se for competente, vai produzir coisas boas mais rápido."* The process amplifies who you already are. The AI is not the variable. The process is.

---

## What I Want to Avoid

- Vibe coding: describing something vaguely and accepting whatever comes back
- Circular testing: AI writes code, then writes tests that validate what it did rather than what was required
- Autonomous agents without oversight: Ralph Wiggum loop philosophy is powerful but requires clear success criteria and my involvement at key decisions
- Building complex tooling before validating simple practices manually

---

## Section 1: Git Strategy — Trunk-Based Development

**What it is:** Commit directly to `main`. No long-lived feature branches. No git flow.

**Why:** Every commit must be production-ready. Forces small releases. Eliminates big-bang merge risk. Matches how Akita worked — 274 commits in 8 days, each passing CI.

**The rules:**
- Every commit passes CI before merge. No exceptions.
- Each commit is a complete, deployable unit of work
- Features that aren't done yet are hidden behind feature flags, not living in a branch
- If something goes wrong, you revert a commit — not untangle a branch

**What this forces:**
- Smaller, more focused commits
- CI discipline from day one
- No "I'll fix it in the next commit" culture

**This is the single cheapest practice to start today. No tooling required.**

---

## Section 2: The XP Practices (Akita's Process)

Akita's results weren't from a better AI. They were from Extreme Programming applied with an AI pair. These practices emerged naturally from fast feedback loops — he didn't plan them, they're just what works.

### Pair Programming with AI

The AI is not a code generator. It is a pair programming partner. The dynamic:

- **I navigate:** define direction, question decisions, correct course, bring context the AI doesn't have, interrupt over-engineering
- **AI pilots:** writes code, runs tests, proposes solutions

When this inverts — when I dictate exact code and AI just types — the result always gets worse.

The AI brings the **how**. I bring the **what** and **why**. The how without the what produces correct code solving the wrong problem.

### Small Releases

Every commit passes CI. Every commit is production-ready. The "explosion of features" in day 2 of Akita's project wasn't chaos — it was small releases stacked. Each one complete.

### TDD — Test-Driven Development

More lines of test than code (1.52x ratio in Akita's project). Not vanity — it's the infrastructure that enables velocity. Tests are what allow the AI to modify code confidently without breaking things silently.

**Critical:** TDD with AI is multiplicative. AI generates tests well — knows patterns, edge cases, structure. Those tests become the safety net for every change the AI makes afterward. Virtuous cycle: tests enable velocity, velocity generates more tests.

### Continuous Refactoring

Never let debt accumulate. The moment you see duplication — extract a concern. The AI does the mechanical work (move code, rename, restructure). I identify what needs extracting and what the interface should be.

The AI alone does not refactor — it stacks new code on existing code. Without continuous refactoring, files grow unboundedly (FrankMD: one file reached 4,990 lines).

### Continuous Integration

CI runs on every commit: linting → dependency audit → security scanning (Brakeman equivalent) → full tests. ~22 seconds. Catches real bugs before production. Akita's CI caught 50+ real bugs across 274 commits that would otherwise have gone to production.

---

## Section 3: The CLAUDE.md — Living Project Specification

A document that evolves with the project and is read by the AI at the start of every session. Not written once — updated continuously.

**What it contains:**
- Architecture overview
- Full tech stack
- Environment variables
- Directory structure
- Services, jobs, and models
- Known hurdles with documented solutions (e.g., "Yahoo Finance does TLS fingerprinting, use headless Chromium not HTTParty")
- Design patterns of the project
- Naming conventions
- Post-implementation checklist

**Why it works:** AI agents actually read it. Every session. The investment in documentation returns exponentially. This is the closest available solution to the persistent context problem — not solved technically, but sidestepped through discipline.

**Template starter for new projects:**
```markdown
# Project: [Name]

## Vision
[One paragraph describing what this is and why]

## Architecture
[How the system is structured, main components, why]

## Stack
[Languages, frameworks, key libraries, and why each was chosen]

## Patterns
[Naming conventions, structural patterns, what "done" looks like here]

## Known Hurdles
[Things that bit us, with solutions. Add here whenever you hit something unexpected]

## Post-Implementation Checklist
- [ ] Tests written (plan-first approach)
- [ ] CI passing (lint, security, tests)
- [ ] CLAUDE.md updated with any new hurdles
- [ ] Atomic commit with clear message
```

---

## Section 4: TDD with AI — The Right Approach

### The Core Problem

AI writes code, then writes tests that validate what it did rather than what was required. Tests pass. Code is wrong. This is the circular testing problem.

### Technique 1: Plan-First Testing (Post-Implementation)

After implementation is done, start a **new session** and tell the AI:

> "Plan the test cases for this feature. Do not follow the implementation — plan based on what is EXPECTED of this function given these requirements: [requirements]. Give me a test plan with cases, not the tests themselves."

Review and approve the plan. Only then ask the AI to implement the tests from the plan.

**Why it works:** The new session breaks the AI's context anchor on its own implementation. Forcing it to reason from requirements first — before it even looks at the code — means the test plan is derived from what the feature should do, not what was built. The circularity is broken even though the code already exists.

### Technique 2: The Junior Engineer Frame

Start a fresh session. Give the AI the requirements and the existing code, but frame it:

> "This code was written by a junior engineer. Your job is to write tests that verify the REQUIREMENTS are met — not that the code does what it does. Be skeptical. Look for gaps, missing edge cases, wrong assumptions."

**Why it works:** Removes implicit trust in the existing implementation. AI approaches the code with skepticism instead of validation.

### Technique 3: True TDD (Ideal)

Write the test plan BEFORE any implementation. AI cannot anchor on code that doesn't exist yet.

Workflow:
1. Describe the feature requirements
2. AI plans test cases from requirements only
3. You review and approve the plan
4. AI implements the feature
5. AI implements tests from the approved plan
6. CI validates — tests must pass

**Note:** Implementation can change during the pair programming session. If it drifts significantly from the plan, document the changes and revisit the test plan. The plan is a contract, not a prison.

### What AI Does Well vs Badly in Testing

**Does well:** Boilerplate, scaffolding, identifying common edge cases, following established test structure, generating comprehensive happy path coverage

**Does badly:** Knowing your domain-specific edge cases, catching its own logical errors, testing security implications you didn't explicitly ask for, prioritizing what actually matters to test

**The rule:** You decide WHAT to test and WHY. AI decides HOW to structure and implement the tests.

---

## Section 5: Ralph Orchestrator

**What it is:** An orchestration layer that runs AI coding loops until a task is done. Supports multiple "hats" — specialized personas with distinct behaviors that coordinate through typed events.

**GitHub:** https://mikeyobrien.github.io/ralph-orchestrator

**Why it's interesting for this workflow:**
- Enforces quality gates (tests must pass, lint must pass) before moving forward — backpressure by design
- Parallel loops via git worktrees — each task isolated, no mixed commits, shared memories
- Supports Claude Code, OpenCode, and other backends
- Built-in TUI for monitoring

### Two Modes

**Traditional mode:** Simple loop until completion. Good for well-defined tasks with clear success criteria.

**Hat-based mode:** Specialized personas coordinating through events. More powerful for complex workflows.

### Relevant Hats to Design

For this workflow, custom hats worth creating:

- `planner` — takes requirements, produces implementation plan before any code
- `implementer` — executes the plan, atomic commits only
- `test-planner` — given requirements (NOT implementation), produces test case plan
- `test-writer` — given approved test plan, implements tests
- `security-reviewer` — reviews for SSRF, injection, path traversal, rate limiting gaps
- `refactor-detector` — identifies duplication, over-engineering, and suggests extractions

### The Man in the Loop Constraint

Ralph's `needs-review` state is where I get called in. The workflow should pause at:
- End of planning phase (I review and approve the plan before implementation)
- Test plan creation (I review test cases before tests are written)
- Security review findings (I decide what to fix and how)
- Merge conflicts that require architectural judgment

**What I explicitly do NOT want:** Fully autonomous loops running without checkpoints on anything non-trivial.

---

## Section 6: Project Scaffolding Automation

The idea: automate the project setup so the discipline is infrastructure, not memory.

**What gets automated (once, per new project):**

CI pipeline — preconfigured for the stack, running on every commit:
- Linting (RuboCop, ESLint, etc.)
- Dependency audit (bundler-audit, npm audit)
- Security scanning (Brakeman, equivalent)
- Full test suite

Test infrastructure — directories, configuration, test helpers — ready before the first feature.

CLAUDE.md template — pre-populated with organization patterns, conventions, known hurdles, post-implementation checklist. Evolves per project from a solid base.

Git hooks or branch protection — enforcing CI before any commit lands on main.

Ralph configuration — hats pre-defined for the standard workflow.

**Why this matters beyond personal use:** If another engineer starts a project in this organization, they get all of this for free. The discipline isn't something they have to remember — it's just there. One engineer sets it up right once, everyone benefits indefinitely.

**The limitation:** Value is modest per project. Value compounds across projects and people.

---

## Section 7: Observability — The Metrics That Matter

Akita tracked these automatically. I currently don't track any of them. Having them visible would tell me things about my own work I can't currently see.

| Metric | What it tells you |
|--------|------------------|
| Commits per day | Throughput rhythm (not a quality metric — don't optimize for this) |
| Test-to-code ratio | Discipline signal. Akita's: 1.52x |
| Line coverage | Aim for organic ~85%, not retroactive 100% |
| Branch coverage | More meaningful than line coverage for logic quality |
| CI pass rate | How often you're committing production-ready work |
| Security warnings (Brakeman) | Should be zero in active development |
| Commits with failing tests | Should be zero |
| Refactor commits vs feature commits | Ratio tells you about debt accumulation |

**Tools:** SimpleCov (Ruby), whatever your stack equivalent is. CI dashboard. Git log analysis script.

---

## Section 8: What AI Does Well vs Badly (Summary)

### Does well
- Boilerplate and scaffolding (jobs, services, migrations, tests)
- Mechanical refactoring (rename, extract, move)
- Contextual research ("how does RFC 8058 work?")
- Following established patterns consistently
- Generating comprehensive test coverage for happy paths

### Does badly
- Architectural decisions (tends to over-engineer — needs constant human brake)
- Domain-specific knowledge (doesn't know your API's quirks, your business rules)
- Opinions (suavizes everything without explicit instructions)
- Proactive security (implements what you ask, rarely suggests protections you didn't ask for)
- Prioritization (executes anything with equal enthusiasm, never says "this is a waste of time")
- Saying no (this is a bug, not a feature — YOU are the brake)

**The rule:** You are the code reviewer. You are the adult in the room. The AI never tires, never argues from ego, reads 700 lines of documentation before each interaction without complaining — but it will implement something insecure or over-engineered with equal enthusiasm if you don't catch it.

---

## Section 9: What NOT to Build (for now)

**The "JARVIS" conversational layer on top of Ralph:** Tempting, but adds complex indirection. When something breaks the debugging path becomes: your request → routing AI → Ralph orchestration → hat → underlying session. Too deep a stack before validating simpler things.

**Fully autonomous parallel workstreams:** The value of parallelism is real but more limited than it seems when you need to understand and approve decisions deeply. The queue just moves from "AI waiting for you" to "you waiting to review multiple things simultaneously."

**Morning briefing / context aggregation tool:** Genuinely valuable, but a separate problem from the core workflow quality improvements. Do this later.

These aren't bad ideas. They're ideas for after the fundamentals are solid.

---

## Section 10: Recommended Sequence

**This week — no tooling required:**
1. Switch to trunk-based development on your next ticket
2. Write a CLAUDE.md for your current project — even 50 lines is better than nothing
3. Try the plan-first test technique on one feature

**Next few weeks — light tooling:**
1. Set up CI on every commit for your main project
2. Add Brakeman (or stack equivalent) to CI
3. Try Ralph Orchestrator in traditional mode on one well-defined task
4. Start tracking the metrics manually — even in a markdown file

**After that — based on what you learned:**
1. Design the custom hats based on where the manual process broke down
2. Build the project scaffolding automation — encoding what works as infrastructure
3. Revisit the parallel workstreams idea with concrete experience behind it

**The principle:** Build automation for processes you've already validated manually. Never automate something you haven't done by hand enough times to know where it breaks.

---

## Section 11: Key Insights Worth Remembering

"The system correct emerges from iteration, not specification." — Akita. No spec predicts that Morningstar will block your HTTP client or that Gmail silently penalizes domains without List-Unsubscribe headers.

The FrankMD lesson: same developer, same AI, no discipline = one file reaching 4,990 lines, 6 emergency refactoring surgeries, 11 commits per day. With discipline = 34 commits per day, zero forced stops, 1,323 organic tests. The variable was the process.

The circular test problem is solved by separating when the test plan is created from when the code is written. The "junior engineer" frame is a practical workaround when code already exists.

CLAUDE.md only works because the AI actually reads it. The investment in documentation with AI tools returns exponentially — not because it's documentation, but because AI agents read every word every session without complaining.

The most important variable in any of this is your judgment. Thirty years of experience is doing enormous amounts of work that no process can replicate. The process amplifies the person.

---

*Last updated: March 2026*
*This document should evolve. Add hurdles when you hit them. Add techniques when you discover them.*

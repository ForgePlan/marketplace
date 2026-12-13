# Smith Bootstrap Template

> Output template for `/smith-bootstrap`. Greenfield onboarding checklist for fresh repos. A full bootstrap includes the first Brief and PRD; a narrowly requested setup runs only the requested steps and does not imply full bootstrap completion.
> **Hard limit**: ≤300 lines. Run top-to-bottom; mark `[x]` as each step lands.

---

# Smith Bootstrap: <project name>

| Field | Value |
|---|---|
| Status | Draft |
| Date | YYYY-MM-DD |
| Repo path | <absolute path, e.g., /Users/you/Work/MyNewProject> |
| Target stack | <if known: e.g., "Node.js + TypeScript + React", "Python + FastAPI", "Go service"; else "TBD"> |
| Full-profile ForgePlan health | <target workspace + MCP forgeplan_health verdict, recorded after reload for full bootstrap or operations requiring full access; not for authorized read-profile queries> |

## Pre-flight checks

For a full bootstrap or requested work that requires a greenfield decision, verify the repo is genuinely greenfield. For a narrow setup, inspect only relevant files and avoid unrelated discovery. If full-bootstrap pre-flight shows brownfield, switch to `forgeplan-brownfield-pack` discover agent instead.

- [ ] Git initialized (`git status` returns clean tree or "no commits yet")
- [ ] No `CLAUDE.md` present (or detected — decide: extend existing vs scaffold fresh)
- [ ] No `AGENTS.md` present
- [ ] No `.mcp.json` present
- [ ] Forgeplan not initialised (no `.forgeplan/` directory)
- [ ] No `package.json` / `pyproject.toml` / `go.mod` already declaring a stack (if present, capture and adapt below)

If ≥3 checks fail → **STOP**. This is brownfield, not greenfield. Dispatch `forgeplan-brownfield-pack:discover` instead of continuing this template.

## Step 0e: verify full-profile ForgePlan MCP

For full bootstrap and operations requiring full access, after reload call `forgeplan_health` through the intended full-profile MCP connection from this project. Confirm it reports the intended target workspace; record the returned workspace and verdict in the header above. Tool discovery or local CLI health does not prove which workspace MCP reaches. Stop full-access operations if the check fails. Do not require this gate for an authorized read-profile query.

## Step 1: forgeplan init

Run the exact command:

```bash
cd <repo path>
forgeplan init -y
```

Verify:

- [ ] `.forgeplan/` directory created
- [ ] `forgeplan health` returns healthy (zero artifacts is expected for fresh init)

## Step 2: AGENTS.md scaffold

Cross-CLI manifest at repo root. Acts as a shim pointing Claude Code, Gemini CLI, Codex, and other MCP-aware clients to the same context.

Write `AGENTS.md` with at minimum:
If `AGENTS.md` already exists, do not overwrite it. Prepare a focused, reviewable diff against its current content and apply a merge only after the user approves; otherwise leave it unchanged.

```markdown
# Agents Manifest

Cross-CLI context shim. Source of truth: `CLAUDE.md`.

## Active agents
- (none yet — populate after first plugin install)

## MCP servers
- forgeplan — project artifacts, when configured; verify the intended full connection for full bootstrap and operations requiring full access, not for authorized read-profile queries
- hindsight — optional project memory; absent project config is inactive and causes no request. Use the canonical resolver. Explicit opt-out is `HINDSIGHT_DISABLED=1|true|yes|on` (case-insensitive) or `.hindsight-disabled` in the working directory or beside the nearest project config. `autoRecall: false` / `autoRetain: false` are normal defaults, not opt-outs.

## Smith pointer
**Project scope:** this guidance applies to this project, not every request merely because the shell is in its directory. Unrelated maintenance must change neither the project tracker nor changelog. Status inspection is read-only; a scoped tracker update is not task execution. Reuse existing local tasks where applicable; external tracker writes require user request or applicable authority. Report real blockers promptly, using a native blocked state when available or `in_progress` plus a blocker note only as fallback.
Use `/smith` for project-relevant work that needs routing or coordination. Direct answers and authorized policy-permitted bounded corrections OUTSIDE Row 5 use focused checks. Row 5 ALWAYS requires coder then independent code-reviewer with review EVID. Reuse accepted decisions and ready slices. The full methodology remains available when explicitly requested.

This guidance applies to work on this project, not every request merely because the shell is in this directory. Keep unrelated maintenance and general questions out of this project's tracker; unrelated maintenance must change neither the project tracker nor changelog. Distinguish read-only tracker inspection/reporting, a requested scoped update, and execution; creating or inspecting an issue does not mean work has started. Reuse an existing local task when applicable; external tracker writes need user request or applicable authority. Report real blockers promptly, using a native blocked state when available or `in_progress` with a blocker note only as fallback.

## Task discipline
For project-relevant work, track meaningful outcomes, ownership, real blockers, handoffs and verified completion in the project's chosen task system. Do not create a task for every read, tool call or small edit. Reuse an existing local task when applicable; external tracker writes need user request or applicable authority. Report real blockers promptly, using a native blocked state when available or `in_progress` with a blocker note only as fallback. A task references an artifact by ID rather than copying its body. Keep unrelated maintenance and general questions out of this project's tracker; unrelated maintenance must change neither the project tracker nor changelog. Full applicable rules and the ForgePlan layer table live in `CLAUDE.md`.

## Conventions
See `CLAUDE.md` for full project conventions.
```

Verify:

- [ ] `AGENTS.md` written at repo root, contains the `## Task discipline` block

## Step 3: CLAUDE.md scaffold

Minimal version for fresh project. Will be extended as the project matures.

Write `CLAUDE.md` with at minimum:
If `CLAUDE.md` already exists, do not overwrite it. Prepare a focused, reviewable diff against its current content and apply a merge only after the user approves; otherwise leave it unchanged.

```markdown
# <Project Name> — Claude Code Configuration

**Purpose**: <one-sentence purpose>
**Stack**: <target stack from header>
**Status**: Greenfield bootstrap

## Quick Start
(populate after first commands land)

## Conventions
- Commits: conventional-commit prefixes (`feat`, `fix`, `docs`, `chore`)
- Branches: `feat/*`, `fix/*`, `docs/*`, `chore/*`
- PRs required for `main` (configure branch protection after first push)

## Forgeplan
This project uses forgeplan for structured artifacts (PRD/RFC/ADR/Evidence).
For full bootstrap and operations requiring full access, verify that the intended full ForgePlan connection reaches this project workspace; authorized read-profile queries do not require this gate.
Run `forgeplan health` to see current state.

## Smith orchestrator

Use `/smith <description>` for project-relevant work that needs routing or coordination. Direct answers and authorized policy-permitted bounded corrections OUTSIDE Row 5 use focused checks. Row 5 ALWAYS requires coder then independent code-reviewer with review EVID. Reuse accepted decisions and ready slices. The full methodology remains available when explicitly requested.

## Task discipline
For project-relevant work, use the project's chosen tracker for meaningful outcomes, ownership, blockers, handoffs and verified completion. Keep unrelated maintenance and general questions out of this project's tracker; unrelated maintenance must change neither the project tracker nor changelog. Read-only status requests stay read-only; a requested scoped tracker update is not execution. Use an existing local task when applicable; external tracker writes require user request or applicable authority. Report real blockers promptly, using a native blocked state when available or `in_progress` with a blocker note only as fallback. A unit of work under an existing task does not require a duplicate task merely to begin.

- Each tracked task carries an **owner**; `in_progress` is set on start; use the tracker's native blocked state when available, and only fall back to `in_progress` with a blocker note when unavailable; `completed` means relevant verification was rerun, not self-reported.
- Record findings as separate tasks only when they need separate ownership or follow-up. Deferred work needs an explicit trigger.
- Parallel agents declare strict file ownership; in a shared file make **line-matched edits only, never whole-file rewrites**.

**Layer separation** — each fact lives in one layer; a task references an artifact by ID, never copies its body:

| Layer | Where |
|---|---|
| Work in flight | task list |
| Decisions | `.forgeplan/{epics,prds,rfcs,adrs,specs}/` |
| Defects found | `.forgeplan/problems/` |
| Evidence | `.forgeplan/evidence/` |
| Conversational knowledge | Hindsight (only with valid project opt-in and no explicit opt-out) |
| Process rules | `CLAUDE.md`, `AGENTS.md` |

## Plugin recommendations
See "Plugin install recommendations" below.
```

Verify:

- [ ] `CLAUDE.md` written at repo root
- [ ] First line is `# <Project Name> — Claude Code Configuration`
- [ ] `## Task discipline` section present with the owner / re-verify / nothing-lost rules + forgeplan layer table

## Step 4: Plugin install recommendations

Install the canonical baseline via `/plugin install` in a Claude Code session:

- [ ] `/plugin install fpl-skills@ForgePlan-marketplace` — core skills (smith, decision, decay-watch, methodology-check, …)
- [ ] `/plugin install structurizr-c4@ForgePlan-marketplace` — primary native C4 skill
- [ ] `/plugin install forgeplan-workflow@ForgePlan-marketplace` — `/forge-cycle`, `/forge-audit`, guardian agent
- [ ] `/plugin install agents-pro@ForgePlan-marketplace` — smith, adr-architect, architect-reviewer, guardian, security-expert, brief-intake, evidence-recorder, …
- [ ] `/plugin install agents-sparc@ForgePlan-marketplace` — specification for the first PRD; architecture and specification are Profile A
- [ ] `/plugin install agents-core@ForgePlan-marketplace` — coder, code-reviewer, tester, planner, debugger

SHOULD: install `fpf` for Standard+ FPF ADI requirements.

Optional Hindsight integration (only if this project opts in):

- `fpl-hsmem` — plugin installation alone does not opt the project in; a valid project-local `.hindsight.json` is still required.

Other optional plugins, independent of Hindsight:

- `agents-github` — PR/issue/release automation
- `forgeplan-brownfield-pack` — only if you later import legacy code

Verify:

- [ ] All 6 required baseline plugins installed (`/plugin list` shows them enabled); `fpf` is SHOULD and `fpl-hsmem` is OPTIONAL

## Step 5: First Brief (full bootstrap or explicit request only)

Only for a full bootstrap or when the user explicitly requests a Brief, dispatch `agents-pro:brief-intake` (Profile A) to capture the project idea into a structured Brief artifact.

```text
Task(subagent_type="agents-pro:brief-intake",
     prompt="Capture the project idea for <project name>. Stack: <target stack>. Goal: <one-line goal>. Constraints: <known constraints>. Output: Brief artifact in forgeplan.")
```

Verify:

- [ ] Brief artifact created in forgeplan (`forgeplan list --type note`)
- [ ] Brief has problem statement, target users, success criteria, non-goals

## Step 6: First PRD

For a full bootstrap, dispatch `agents-sparc:specification` (Profile A) to convert the Brief into a Standard-depth PRD. Do not force this step for a narrowly requested setup.

```text
Task(subagent_type="agents-sparc:specification",
     prompt="Read Brief BRIEF-001. Produce PRD with FR/NFR, AC (SMART), out-of-scope. Depth: Standard. Output: PRD artifact in forgeplan.")
```

Verify:

- [ ] PRD artifact created in draft status (`forgeplan list --type prd`)
- [ ] PRD links to BRIEF-001 via `informs` relation
- [ ] PRD body has the 6 canonical sections required by `forgeplan validate`: `## Problem statement`, `## Target audience`, `## Goals` (or `## Success Criteria`), `## Functional Requirements` (literal capitalisation), `## Out of scope`, `## Related Artifacts`. See `smith-bootstrap/SKILL.md` Step 6 for the rule names each section satisfies.
- [ ] `forgeplan validate PRD-NNN` returns `Result: PASS` (warnings tolerable; zero MUST errors).

## Acceptance criteria

Bootstrap is complete when ALL of the following are true:

- [ ] `CLAUDE.md` present at repo root with project header
- [ ] `AGENTS.md` present at repo root with MCP servers section
- [ ] `forgeplan init` done (`.forgeplan/` exists, local `forgeplan health` is healthy)
- [ ] Successful full-profile MCP `forgeplan_health` verdict and intended workspace recorded in the header before full-bootstrap readiness claims or operations requiring full access
- [ ] At least one Brief artifact captured (`forgeplan list --type note` shows ≥1)
- [ ] At least one PRD in draft (`forgeplan list --type prd --status draft` shows ≥1); `forgeplan validate PRD-NNN` → PASS
- [ ] All 6 required baseline plugins installed (fpl-skills, structurizr-c4, forgeplan-workflow, agents-pro, agents-sparc, agents-core); `fpf` is SHOULD and `fpl-hsmem` is OPTIONAL

When all full-bootstrap `[x]` items are complete—including the first Brief and draft PRD—bootstrap is done. Next dispatch: `/forge-cycle PRD-NNN` to start the FPF → BMAD → OpenSpec → Forgeplan pipeline on the first PRD. For a narrowly requested setup, do not claim full bootstrap completion or force the Brief/PRD steps.

---

## How to use this template

1. Run `/smith-bootstrap` — smith fills this template with project-specific values from your prompt.
2. For a full bootstrap, work top-to-bottom through the Brief and PRD. For a narrowly requested setup, complete only the requested scope. Mark `[x]` only for completed checks.
3. If a pre-flight check fails, STOP and route to `forgeplan-brownfield-pack:discover` instead.
4. After full-bootstrap acceptance is met, hand off to `/forge-cycle` on the first PRD.
5. Do not write a filled checklist directly into `.forgeplan/`. If persistence is requested or required by an applicable project rule, create a NOTE using the supported ForgePlan operation; otherwise leave the checklist as working context.

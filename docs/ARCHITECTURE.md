[English](ARCHITECTURE.md) | [Русский](ARCHITECTURE-RU.md)

# ForgePlan Architecture: 4 Systems, 4 Layers

## Overview

ForgePlan ecosystem consists of 4 complementary systems, each operating at its own level:

```
Orchestra    — WHERE is the task?  (tracking, sync, inbox)
Forgeplan    — WHAT to do?         (PRD, evidence, lifecycle)
FPF          — HOW to think?       (decompose, evaluate, reason)
SPARC        — HOW to code?        (spec -> pseudo -> arch -> refine -> complete)
```

No overlaps. Each system does one thing well.

---

## Layer 1: Orchestra (Task Tracking)

**Purpose**: Track WHERE tasks are in the pipeline.

| Field | Values |
|-------|--------|
| Status | Backlog -> To Do -> Doing -> Review -> Done |
| Phase | Shape -> Validate -> Code -> Evidence -> Done |

**Tools**: `/sync`, `/session`, Orchestra MCP server

---

## Layer 2: Forgeplan (Project Lifecycle)

**Purpose**: Define WHAT to build and track progress through the methodology.

**Cycle**: Route -> Shape -> Build -> Audit -> Evidence -> Activate

| Stage | What happens | Artifact |
|-------|-------------|----------|
| Route | Determine task depth (Tactical/Standard/Deep) | - |
| Shape | Describe what we're building | PRD |
| Build | Implement the code | Code |
| Audit | Review quality | Findings |
| Evidence | Document what was built/verified | Evidence |
| Activate | Mark PRD as complete | - |

**Tools**: `forgeplan health`, `forgeplan route`, `forgeplan new prd`, `/forge-cycle`, `/forge-audit`

---

## Layer 3: FPF (Structured Thinking)

**Purpose**: HOW to think through complex problems.

| Mode | When to use | Output |
|------|------------|--------|
| `/fpf decompose` | Break system into bounded parts | Context table + Mermaid diagram |
| `/fpf evaluate` | Compare alternatives with evidence | F-G-R scores + decision matrix |
| `/fpf reason` | Debug or analyze a problem | 3+ hypotheses -> test -> conclude |
| `/fpf lookup` | Find an FPF concept | Definition + examples |

**Knowledge base**: 224 FPF specification sections + 4 applied patterns

---

## Layer 4: SPARC (Structured Coding)

**Purpose**: HOW to code a feature through 5 sequential phases.

### SPARC Phases

```
S — Specification    -> What to build? Requirements, constraints, acceptance criteria
P — Pseudocode       -> How to build? Algorithms, data structures, complexity
A — Architecture     -> Where to build? System design, components, Mermaid diagrams
R — Refinement       -> How to improve? TDD red-green-refactor, performance tuning
C — Completion       -> Record checks and acceptance coverage
```

### Independent phase gates

SPARC runs in order with three independent gates: Specification, Architecture, and Refinement. The independent Specification reviewer checks S; the independent Architecture reviewer checks the RFC and certifies Pseudocode absorption (there is no separate Pseudocode gate); after the coder's Refinement work, `tester` and then `code-reviewer` independently check R. Completion records evidence through `evidence-recorder`; it is not a separate gate. MICRO skips Pseudocode. The main session dispatches by default; the coordinator returns handoffs between phases. Nested dispatch is used only when explicitly authorized, scoped, and supported by the host.

### Agents

The `agents-sparc` plugin provides 5 agents:
- `sparc-orchestrator` — coordinates all phases, enforces quality gates
- `specification` — requirements analysis specialist
- `pseudocode` — algorithm design specialist
- `architecture` — system design specialist
- `refinement` — TDD and code optimization specialist

---

## How They Work Together

### SPARC vs Forgeplan

No conflict. Different levels:

| | Forgeplan | SPARC |
|--|----------|-------|
| Level | Project management (WHAT) | Code development (HOW) |
| Cycle | Route->Shape->Build->Audit->Evidence | Spec->Pseudo->Arch->Refine->Complete |
| Artifacts | PRD, RFC, ADR, Evidence | Code, tests, diagrams |
| Scope | Entire project lifecycle | One sprint/feature |

### Integration Flow

```
Forgeplan:  Route -> Shape (PRD) -> BUILD <- SPARC lives here -> Audit -> Evidence
                                      |
SPARC:                    Spec -> Pseudo -> Arch -> Refine -> Complete
                                      |
Agents:              specification  pseudocode  architecture  refinement
                       agent         agent        agent        agent
```

### Concrete Example

```
1. Scope one feature in an existing active system; route and shape it first.
2. Run /sparc. Main dispatches each phase and check. A coordinator hands
   the next assignment back unless explicitly granted that scope with
   confirmed nested dispatch support.
3. S: independently review the requirements. After specification activation,
   P sketches the algorithm (except MICRO), then A creates the RFC.
4. The independent reviewer checks the RFC and its use of P when P ran.
   Only main activates each draft after required checks and separate explicit
   consent, then confirms active status before dependent work.
5. R: with an active RFC, the dispatcher assigns coder then refinement in
   one checkout, or selects /tdd instead. Independent checks: tester then
   code-reviewer. C: evidence-recorder records results.
   /sprint does not start SPARC automatically.
```

### SPARC + Orchestra

Orchestra tracks tasks. SPARC is HOW the task gets done:

```
Orchestra: Task "OAuth" Status=Doing, Phase=Code
                |
Forgeplan: PRD-010 active, Build phase
                |
SPARC:     Specification -> Pseudocode -> Architecture -> Refinement
                |
Orchestra: Task "OAuth" Status=Review, Phase=Evidence
```

---

## Plugin Map

| System | Plugin(s) | Notes |
|--------|----------|-------|
| **Glue layer** | **fpl-skills** | **Flagship**: 44 skills composing Forgeplan + FPF + SPARC + (optional) UX. Includes `/fpl-init` for one-shot project bootstrap. Replaces dev-toolkit for forgeplan users. |
| Orchestra | forgeplan-orchestra | `/sync` and `/session` for multi-session coordination. |
| Forgeplan | forgeplan-workflow | `/forge-cycle` and `/forge-audit` — tighter forgeplan-only loop (alternative to fpl-skills' broader bundle). |
| FPF | fpf | Structured reasoning: decompose / evaluate / reason / lookup. Pairs with fpl-skills' `/refine` and `/diagnose`. |
| SPARC | agents-sparc | Five-phase `/sparc` workflow for one feature in an existing active system; invoke explicitly. |
| TDD | agents-tdd | Enforced-TDD methodology pack: tdd-orchestrator + RED/GREEN agents + fail-closed PreToolUse gate. |
| BMAD | agents-bmad | BMAD greenfield methodology pack: bmad-orchestrator persona-walk (Analyst → PM → Architect → SM → Dev → QA) + no-code-before-plan gate. |
| CANVAS | agents-canvas | Design-system to code methodology pack (instance #5): canvas-coordinator (Profile B-orchestrator) master + tokens-before-code hook-gate + role agents. v1.0.0 stack-AGNOSTIC — generates natively in the ONE framework the project declares via a Step-0 stack detect (Lit/Web-Components + Spread wrappers = optional out-of-default multi-framework path, ADR-016). Routing = smith Row 14. |
| UX | laws-of-ux | `ux-reviewer` agent + `/ux-review` + auto-hint hook on frontend file edits. |
| Agents | agents-core / agents-domain / agents-pro / agents-github | Specialised subagents that `/audit`, `/sprint`, etc. compose when relevant. |
| Universal toolkit (legacy) | dev-toolkit | Soft-deprecated, superseded by fpl-skills. Use only if forgeplan CLI is unavailable. |
| Brownfield ingest | forgeplan-brownfield-pack | 5 mappings (c4, ddd, madr, obsidian, autoresearch) + 12 extraction skills + 2 playbooks for migrating legacy code + docs into a forgeplan graph. |
| Memory | fpl-hsmem | Hindsight >=0.10.2,<0.11 client: project-only opt-in, explicit multi-bank gate, 28 MCP tools + 3 default-off hooks + 10 skills. |
| Reference (cookbook) | fp-cookbook | Practical forgeplan CLI recipes — getting-started, troubleshooting, reference. |
| Reference (skill authoring) | agentic-rag | Methodology skill for writing skills in agentic-RAG format (router + sections + content files). |
| Reference (Claude Code) | cc-best | Opinionated agentic-RAG guide for CLAUDE.md, plugins, agents, hooks, MCP, and anti-patterns. |

Install command: `/plugin install <plugin-name>@ForgePlan-marketplace`.

---

## Recommended Stacks

| Role | Plugins |
|------|---------|
| 🟢 Forgeplan user / solo dev | `fpl-skills` |
| 🎨 Frontend | `fpl-skills` + `laws-of-ux` + `agents-domain` |
| 🏛 Architect / tech lead | `fpl-skills` + `fpf` + `agents-sparc` + `agents-pro` |
| 👥 Multi-session / team | `fpl-skills` + `forgeplan-orchestra` |
| 🏚 Brownfield migration | `fpl-skills` + `forgeplan-brownfield-pack` |
| 🔧 Any developer (no forgeplan) | `dev-toolkit` + `agents-core` (legacy) |
| Full stack (all systems) | all 23 plugins |

For per-persona Day 0 walkthroughs see [DEVELOPER-JOURNEY.md](DEVELOPER-JOURNEY.md).

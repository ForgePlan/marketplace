# agents-sparc

SPARC development methodology agents: orchestrator with quality gates, plus 4 phase specialists (specification, pseudocode, architecture, refinement/TDD). **The `sparc-orchestrator`, `specification`, and `architecture` agents are forgeplan-aware** — the orchestrator is a Profile B-orchestrator (RFC-016, the third instance of the AD/AID-PDLC sub-cycle contract), the two phase agents are Profile A creators (PRD-026 canonical profiles).

For the five phases in context, see the [Process Reference (EN)](../../docs/process-from-idea-to-delivery-EN.md) / [(RU)](../../docs/process-from-idea-to-delivery-RU.md).

## Installation

```bash
/plugin install agents-sparc@ForgePlan-marketplace
```

## SPARC Methodology

```
S -> Specification  -> Requirements, constraints, acceptance criteria
P -> Pseudocode     -> Algorithms, data structures, complexity analysis
A -> Architecture   -> System design, components, infrastructure
R -> Refinement     -> Active RFC: coder then refinement, or enforced /tdd
                       Independent tester, then code-reviewer
C -> Completion     -> evidence-recorder records the results; no deployment
```

## Agents (5)

Legend: ⚙ = forgeplan-aware (B2 paradigm — see [AGENT-AUTHORING-GUIDE.md](../fpl-skills/AGENT-AUTHORING-GUIDE.md)).

| Agent | Profile | Description |
|-------|:-------:|-------------|
| `sparc-orchestrator` ⚙ | B-orchestrator | Codifies phase/gate order. Main session dispatches by default; as a subagent it returns a handoff unless explicitly authorized and confirmed capable. Never writes source/artifacts or activates. |
| `specification` ⚙ | A (Creator) | SPARC Specification phase — produces PRD or SPEC artifacts via forgeplan MCP with SMART acceptance criteria, requirements, constraints, out-of-scope |
| `pseudocode` | C-coder | Local algorithm notes, data structures, complexity analysis; no ForgePlan artifact |
| `architecture` ⚙ | A (Creator) | SPARC Architecture phase — transforms PRD/SPEC into concrete RFC artifact (module breakdown, component contracts, data flow, function signatures, trade-offs) via forgeplan MCP |
| `refinement` | C-coder | Source-code refinement and tests under the assigned RFC; no ForgePlan artifact |

## Forgeplan-aware agents (3, PRD-026 + RFC-016 canonical)

- **`sparc-orchestrator`** (Profile B-orchestrator, RFC-016) — codifies phase order and independent gates. The main session dispatches by default. A subagent returns a handoff unless explicitly authorized and confirmed capable to own delegated dispatch. It never writes artifacts/source or activates. Phase authors/reviewers keep their assigned create/claim/release rights; only main-session activation follows the required gates and explicit consent. Preserve reviewer activation sentinels and identities unchanged.
- **`specification`** (Profile A) — converts user requirements to forgeplan PRD or SPEC kind via `forgeplan_generate` (primary) or `forgeplan_new` + manual body fill (fallback). Calls `forgeplan_reason` before finalising acceptance criteria.
- **`architecture`** (Profile A) — converts parent PRD/SPEC to concrete RFC via the same dual-path approach. Calls FPF ADI reasoning before picking a design option, weighs at least two alternatives.

Both Profile A agents' `disallowedTools` denylist forbids `Write/Edit/NotebookEdit` and `forgeplan_activate`, but allows all other forgeplan mutations needed to create + link + validate the artifact.

## Usage

Use the SPARC skill through the host's supported skill interface (for example, `/agents-sparc:sparc` in Claude Code; invocation syntax varies by host). The main session dispatches each phase and independent gate once by default.

The following `Task` examples are **Claude Code-specific**. They assume that this host exposes `Task`; they do not establish support or deployment in another runtime:

```text
Task({ subagent_type: "agents-sparc:sparc-orchestrator", prompt: "Return the next SPARC handoff for the supplied active context. Do not launch workers." })
```

A delegated dispatch owner requires explicit authorization and confirmed nested-dispatch capability for the current session. Each attempt has one owner; corrected retries are allowed. On ownership transfer or recovery, reconcile launched/in-flight task IDs and blockers before relaunching, with scope and owner stated. Phase execution approval, independent review PASS, and activation consent are separate. Only the main session activates; preserve the original reviewer activation sentinel and identity unchanged for `/forge-cycle` Step 7.5.

## Version history

- **v1.2.0** (current, 2026-05-19) — Sprint B canonical-lint compliance
  - All 3 legacy agents (`sparc-orchestrator`, `pseudocode`, `refinement`) migrated to canonical pattern: `model: opus/sonnet`, hex colors, bilingual EN/RU/Triggers descriptions
  - Forgeplan-aware agents (`specification`, `architecture`) include methodology citation as first line of description (SPARC-Specification / SPARC-Architecture profile labels)
  - 100% of agents-sparc pack passes LR-1..LR-3; lint warnings eliminated
- **v1.2.1** (Sprint E) — Profile A agents patched with methodology citation convention; Step 9b N/A (no Profile B producer agents in this pack)
- **v1.3.2** (current, RFC-016) — SPARC instance #3 of the AD/AID-PDLC sub-cycle contract: `sparc-orchestrator` promoted to Profile B-orchestrator (forgeplan-aware, coordinates-only denylist) + the `/sparc` skill added as the end-to-end entry point.

For complete change history, see [`forgeplan-marketplace/CLAUDE.md`](../../CLAUDE.md) § Sprint A-E session.

## Profile B sentinel emission (Sprint E)

The `sparc-orchestrator` does not create EVIDENCE or activation sentinels. It forwards the assigned reviewer's original `<<NEEDS_ACTIVATION: ID>>` line and identity unchanged to the main session; it never manufactures or edits the sentinel. Assigned Profile B reviewers in `agents-core` and `agents-pro` produce the review EVIDENCE and sentinel.

Full spec: `plugins/fpl-skills/AGENT-AUTHORING-GUIDE.md` → "Profile B Step 9b — Surface NEEDS_ACTIVATION sentinel".

## License

MIT

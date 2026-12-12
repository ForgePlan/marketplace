[English](METHODOLOGIES.md) | [Русский](METHODOLOGIES-RU.md)

# Methodologies — what's built in vs external

Reference for users who ask: "Does ForgePlan support BMAD? What about OpenSpec? RIPER?". Short answer: **most of what you've heard about is already built into the forgeplan CLI** — you don't need separate plugins for them. This doc maps each methodology to where it lives.

---

## Built into `forgeplan` CLI (already working)

These methodologies are part of the forgeplan core. You don't install them separately — they activate when you run `forgeplan validate`, `forgeplan reason`, `forgeplan score`, etc.

### BMAD — PRD workflow validation

**What it is**: a 13-step workflow for writing PRDs with built-in validation rules and adversarial review (a reviewer MUST find at least one problem; zero findings means the review wasn't thorough enough).

**Where in forgeplan**:
- `forgeplan validate <id>` — checks BMAD completeness rules per artifact kind
- Quick Flow vs Full Path — depth-adaptive validation
- Agent specialisation — different reviewer roles (security, architecture, etc.)

**You see it when**: you run `/forge-cycle` (Step 4 — Shape includes BMAD validation), or call `forgeplan validate PRD-NNN` directly.

### OpenSpec — artifact pipeline

**What it is**: a way to organise artifacts as a directed acyclic graph (Proposal → Specs → Design → Tasks) with **delta-specs** (changes only: ADDED / MODIFIED / REMOVED) instead of full rewrites for every iteration. Comes from the upstream OpenSpec project.

**Where in forgeplan**:
- Artifact DAG — every artifact knows its parents and children
- Delta-specs — `forgeplan supersede` / `forgeplan deprecate` use this model
- Custom schemas per artifact kind

**You see it when**: you run `forgeplan graph` (mermaid DAG output), or when you supersede an old artifact with a new one.

### FPF — First Principles Framework

**What it is**: a structured reasoning framework by Anatoly Levenchuk. 224 spec sections covering decomposition, evaluation, reasoning. Includes **F-G-R Trust Calculus** (Formality / Granularity / Reliability) and the **ADI cycle** (Abduction → Deduction → Induction).

**Where in forgeplan**:
- `forgeplan reason <id>` — wraps ADI for any artifact (Deep+ depth requires it before activation)
- `fpf` plugin in this marketplace — interactive `/fpf-decompose`, `/fpf-evaluate`, `/fpf-reason`, `/fpf-lookup`

**You see it when**: route detects Deep depth → `/forge-cycle` calls `forgeplan reason` → 3+ hypotheses generated, each with predictions, then evidence checked.

### ADI — Abduction → Deduction → Induction

**What it is**: a hypothesis-generation cycle from FPF. Given an observation, generate ≥3 candidate explanations (abduction), derive testable predictions (deduction), check evidence (induction). Avoids tunnel vision.

**Where in forgeplan**:
- Built into `forgeplan reason` (mandatory for Deep+ activation)
- `/fpf-reason` for ad-hoc invocation
- Used by `/diagnose` to generate root-cause hypotheses

### DDR — Detailed Decision Record

**What it is**: an extended ADR with invariants, rollback plan, valid_until, pre/post-conditions. From the Quint-code methodology. Four-component structure: Problem Frame → Decision → Rationale → Consequences.

**Where in forgeplan**:
- ADRs created with `forgeplan new adr` follow the DDR template for Deep+ depth
- Verification Gate (5-point check) is part of DDR closure

**You see it when**: an ADR has Invariants and Rollback Plan sections — that's DDR-style.

### R_eff — Effective Reliability scoring

**What it is**: trust-of-decision = **min(evidence_scores)** with CL penalties. Weakest-link, never average. The least-trustworthy piece of evidence determines the artifact's reliability.

**Formula**: `R_eff = min(evidence_score - CL_penalty)` where CL is congruence level (CL3 = 0.0, CL2 = 0.1, CL1 = 0.4, CL0 = 0.9).

**Where in forgeplan**:
- `forgeplan score <id>` calculates R_eff
- Activation gate: requires R_eff > 0 (else stops)
- Visible in `forgeplan health` reports

### Evidence Decay

**What it is**: every Evidence has a `valid_until` TTL. Expired Evidence gets a score of 0.1 (weak but not zero) — graduated epistemic debt. The longer it's expired, the less you should trust it.

**Where in forgeplan**:
- Set per-evidence at creation
- `forgeplan health` flags artifacts with stale evidence
- `forgeplan renew <id> --until <date>` extends TTL with reason

### Verification Gate

**What it is**: a 5-point check before closing a decision:

1. **Deductive consequences** — what follows from this decision?
2. **Counter-argument** — what's the strongest objection?
3. **Self-evidence** — is this a tautology?
4. **Tail failures** — what unlikely-but-catastrophic scenarios?
5. **WLNK challenge** — what's the weakest link?

**Where in forgeplan**:
- Required before activating Deep+ ADRs
- `forgeplan reason <id>` includes the WLNK question

### Pareto Front + Stepping Stone

**What they are** (from FPF):
- **Pareto Front**: a set of non-dominated options — none is strictly worse across **all** dimensions simultaneously. Used in SolutionPortfolio (`forgeplan new solution`).
- **Stepping Stone**: a flag for an option that opens future possibilities even if not optimal now. Considered alongside R_eff when picking from a portfolio.

**Where in forgeplan**:
- `solution` artifact kind has Pareto Front + Stepping Stone fields in its frontmatter
- `forgeplan score <solution-id>` factors them in

### Two-tier extraction (Factum vs Intent) — for brownfield

**What it is** (from `docs/brownfield-extraction-package/02-METHODOLOGY.md`):
- **Tier 1 — Factum**: what code does, provable by reading. 100% confidence, verifiable via re-grep. Examples: ENUM values, conditional branches, return shapes.
- **Tier 2 — Intent**: why the business chose this implementation. Variable confidence — every claim tagged: `verified` ✅ / `strong-inferred` 🟢 / `inferred` 🟡 / `speculation` 🟠 / `unknown` ⬜.

**Where in forgeplan**:
- Built into `forgeplan-brownfield-pack` (when fully ported — see roadmap)
- Confidence tags enforced by extraction skills (`03-intent-inferrer.md`)

---

## Available as separate plugins (install on demand)

These are extensions to the core. They're packaged as marketplace plugins.

### SPARC — Specification → Pseudocode → Architecture → Refinement → Completion

**Plugin**: `agents-sparc` (5 agents — orchestrator + 4 phase specialists).

**How to invoke it**: Run `/sparc` explicitly for one feature in an existing active system. It walks Specification → Pseudocode → Architecture → Refinement → Completion in order; MICRO skips Pseudocode. There are three independent gates: S, A (including Pseudocode absorption in the RFC), and R. Architecture creates the RFC, which must be active before implementation. For R, the dispatcher chooses `coder` then `refinement` in one checkout or `/tdd` instead; `tester`, then `code-reviewer`, independently check R. Completion evidence is recorded by `evidence-recorder`, not a separate gate. The main session dispatches by default; otherwise the coordinator hands off. Nested dispatch requires explicit scoped authorization and confirmed host support. `/sprint` does not automatically invoke SPARC.

**Use case**: complex feature implementation where you want enforced phasing rather than ad-hoc coding.

### FPF interactive commands

**Plugin**: `fpf` (1 agent + 224-section knowledge base).

Provides `/fpf`, `/fpf-decompose`, `/fpf-evaluate`, `/fpf-reason`, `/fpf-lookup` for interactive structured thinking. Independent of the lifecycle — useful any time you need explicit reasoning.

### Laws of UX

**Plugin**: `laws-of-ux` (UX reviewer agent + auto-hint hook + 30-law knowledge base).

Activates `ux-reviewer` automatically inside `/audit` when the changeset includes frontend files. Independent of forgeplan; ships its own knowledge base.

---

## Recommended companion (separate marketplace, plays well with us)

### Autoresearch — metric-driven iterative loop

**What it is**: a Claude Code (and OpenCode / Codex) skill plugin by Udit Goenka, based on [Karpathy's autoresearch](https://github.com/karpathy/autoresearch). Turns any task with a measurable metric into a goal-directed loop: **Modify → Verify → Keep/Discard → Repeat**. Five commands in v2.0.03: `plan`, `debug`, `security`, `predict`, `reason`.

**Source**: [github.com/uditgoenka/autoresearch](https://github.com/uditgoenka/autoresearch) — separate marketplace, MIT licence.

**How it composes with us**:
- `/forge-cycle` Build phase can delegate to `/autoresearch:plan` when the task has a clear mechanical metric (perf, test rate, bundle size, security findings)
- Autoresearch results captured as `forgeplan new evidence` with `congruence_level: 3` + `evidence_type: measurement` — high-quality CL3 input to R_eff
- Brownfield extraction skills (intent-inferrer, hypothesis-triangulator, canonical-reproducer) can use autoresearch primitives as their loop engine

**Integration guide**: [`docs/AUTORESEARCH-INTEGRATION.md`](AUTORESEARCH-INTEGRATION.md) — three integration patterns, decision matrix, anti-patterns, setup.

**Install**:
```
/plugin marketplace add uditgoenka/autoresearch
/plugin install autoresearch@uditgoenka-autoresearch
```

---

## Additional methodologies and integrations

### DDD (Domain-Driven Design)

**What it is**: a software-design methodology for complex domains. Bounded contexts, aggregates, ubiquitous language.

**Status**: not implemented as a methodology engine. We have:
- `ddd-domain-expert` agent in `agents-pro` — for advisory work
- `ddd-to-forge.yaml` mapping in `forgeplan-brownfield-pack` — converts DDD bounded-context maps into forgeplan Epic + PRDs + Spec
- DDD references in the brownfield extraction skills

If you want full DDD modelling — combine the agent + brownfield pack + your own discipline.

### C4 (Context / Container / Component / Code)

**What it is**: an architecture-diagram methodology by Simon Brown.

**Primary implementation**: [`structurizr-c4`](../plugins/structurizr-c4/) provides the portable modelling skill, the Claude Code subagent `structurizr-c4:structurizr-architect` and `/structurizr-c4:c4-build` / `/structurizr-c4:c4-review`. New or amended C4 follows the [native delivery contract](../plugins/structurizr-c4/skills/structurizr-c4/references/forgeplan.md): model, saved layout, provenance and checked native export, with independent Profile B acceptance rather than producer self-approval. Mermaid is not a fallback. See [Cross-CLI setup](CROSS-CLI.md#primary-c4-in-each-runtime) for portable skill installation; Claude agents are not automatically registered elsewhere.

**Legacy ingest**: `forgeplan-brownfield-pack/mappings/c4-to-forge.yaml` reads historical `C4-Documentation/c4-*.md` Markdown, not Structurizr DSL. Profile A links native model/report references into existing ADR/RFC bodies; no DSL importer is implied.

### MADR (Markdown Architectural Decision Records)

**What it is**: a markdown ADR template format ([adr.github.io/madr](https://adr.github.io/madr/)).

**Status**: ingest-only. `madr-to-forge.yaml` mapping in `forgeplan-brownfield-pack` converts MADR 3.x/4.x ADR files (in `docs/adr/`, `docs/decisions/`, etc.) into forgeplan `adr` artifacts, with status normalization (proposed → draft, accepted → active, rejected → deprecated, superseded → superseded) and supersession-link extraction.

For new ADRs, use `forgeplan new adr` (DDR template for Deep+).

### Obsidian (vault import)

**What it is**: a markdown-first knowledge management tool ([obsidian.md](https://obsidian.md/)). Vaults use `[[wikilinks]]`, `#tags`, frontmatter, and folder hierarchies (PARA, Johnny.Decimal, Zettelkasten).

**Status**: ingest-only. `obsidian-to-forge.yaml` mapping in `forgeplan-brownfield-pack` walks an Obsidian vault (detected by `.obsidian/` directory marker) and ingests notes as Note/Epic/PRD/ADR/Hypothesis based on a 4-tier signal priority: frontmatter `kind:` → tag (`#prd`, `#adr`, ...) → folder pattern → default to Note. MOC files map to Epic; Project notes to PRD; tagged decision notes to ADR (delegating to `madr-to-forge` if MADR-shaped).

---

## Often-asked methodologies (where each one actually lives)

### RIPER — Research / Innovate / Plan / Execute / Review

**Status**: ships in the `fpl-skills` plugin as the `/riper` orchestrator command — the **fourth instance** of the AD/AID-PDLC sub-cycle contract (ADR-010 / RFC-018), alongside `/tdd` (RFC-012), `/bmad` (RFC-013), and `/sparc` (RFC-016).

**What it does**: walks a bug / scoped change / investigation in an existing active system through the five RIPER phases — **Research → Innovate → Plan → Execute → Review** — delegating to existing fpl-skills at each phase with explicit progress tracking:
- Research → `/research`
- Innovate → `/refine` or `/fpf-decompose`
- Plan → `/rfc create`
- Execute → `/sprint` or `/forge-cycle`
- Review → `/audit`

Beyond the vocabulary overlay, the contract-conformant path adds a mandatory independent C4 verifier at every mode gate plus a dedicated non-freezable Research C4+C6 + Plan-gate pin-freshness re-check — discipline `/forge-cycle` does not have. smith Row 4 (production bug, non-trivial) routes to RIPER as the full-method option. When project policy permits and a decisive reproduction already supports a bounded diagnosis and fix, use that proportionate path instead; do not combine this recipe with a second bug workflow. An explicitly requested full `/riper` run retains all its phase gates and checks. Note: `/riper` is `hook-gate=No` (no fail-closed hook); its "no code before the Plan is approved" guarantee rests on a human at the Plan→Execute transition, so do not run RIPER work fully autonomously (see ADR-010 / NOTE-013 DEFER-016).

### CANVAS — design-system → code

**Status**: ships in the `agents-canvas` plugin (v1.0.0) as the `/canvas` orchestrator command — the **fifth instance** of the AD/AID-PDLC sub-cycle contract (ADR-010 / RFC-021; stack-agnostic native-single-framework default per RFC-022 / ADR-015), alongside `/tdd` (RFC-012), `/bmad` (RFC-013), `/sparc` (RFC-016), and `/riper` (RFC-018).

**What it does**: turns a design system into code — a Pencil design (Figma is a future seam) ported to a Storybook component library, generated natively in the project's own framework — walking five phases — **Capture → Audit → Norm-check → Vectorize → Assemble** (the initials spell CANVAS — a proper name for the pipeline, not a description of its output format) — each a fresh-context dispatch with a blocking generator≠verifier gate between stages:
- Capture → `canvas-designer` (Pencil snapshot + Design NOTE; **Step 0** resolves the project's framework as an input — detected from `AGENTS.md` / `CLAUDE.md` / `package.json`, then announced or force-asked when ambiguous — before any code is generated; context7 stays mandatory for whichever framework is resolved)
- Audit → `canvas-guardian` (design-system conventions)
- Norm-check → `canvas-tester` (traceability vs the forgeplan PRD/ADR/EVID chain)
- Vectorize → `canvas-porter-storybook` (tool-agnostic single-source `tokens.json` → CSS-custom-properties contract + Storybook story specs, using the project's own token tool — Style-Dictionary is one selectable option, not the mandate)
- Assemble → `canvas-coder` (native code in the Step-0-resolved framework + stories + visual-regression tests; Lit / Web Components is one selectable target, used only when the project's declared stack IS Web Components — not the default canon)

Beyond the vocabulary overlay, CANVAS is **`hook-gate=Yes`**: a fail-closed `canvas-gate` PreToolUse hook denies writes to `packages/design-system/**` + the resolved-framework package until the tokens RFC is active — a tokens-before-code stop in the same shape as BMAD's no-code-before-plan, enforced structurally rather than by prose (so it binds human edits too, not just dispatched agents). That gate warrants a dedicated master, `canvas-coordinator` (the fourth narrow B-orchestrator), which dispatches every phase + verifier and owns the gate's state file. It ships seven new role agents — including the independent `canvas-storybook-validator`, which checks the built Storybook against the Pencil source only (generator≠verifier vs `canvas-coder`). It reuses RIPER's conditional-freeze pin pattern for its non-freezable Pencil products (the Design NOTE, the DS snapshot, and the port manifest each get a `## Pinned revision` re-checked for freshness at the next gate). smith Row 14 (design-system → code) routes here. CANVAS is **not** a NOTE-027 reopen — it introduces no new ADR-010 contract dimension; it occupies the previously-empty `{hook-gate=Yes, conditional-freeze}` cell and is admitted as a post-closure hook-gate methodology per the ADR-012 hook-gate test (NOTE-027 amendment 2026-06-26).

**Optional / out-of-default — Spread (multi-framework wrapper fan-out)**: a sixth phase, **Spread**, fans a component out to additional framework wrappers (React / Vue / Svelte / Angular / Solid) beyond the Step-0-resolved native framework, via `canvas-porter-framework` — parallel dispatch, one agent per wrapper. This is **not** part of the default C-A-N-V-A pipeline; the default is native single-framework generation with no wrapper layer. When Spread is invoked, the `canvas-gate` hook's write-scope extends to the additional wrapper packages. Multi-framework distribution is tracked as a future seam (ADR-016).

### AI-SDLC

**Status**: not named as such in our ecosystem. The closest thing we have is `/autorun` (autopilot orchestrator) which approximates an end-to-end AI-driven dev cycle, but isn't branded as AI-SDLC.

### BMAD-METHOD external repo

**What it is**: the upstream BMAD repository with full method documentation. Forgeplan integrates the validation rules and 13-step workflow (see "Built into forgeplan CLI" above), but the upstream repo has additional context and templates not exposed through `forgeplan`.

If you want to read the original BMAD spec → see `sources/BMAD-METHOD/` in the forgeplan repo.

---

## Quick lookup table

This table lists **20 methodologies — the ones with a standalone command or plugin**. It is
a curated summary, not the catalogue. The catalogue is
[`smith/routing-map.md`](../plugins/fpl-skills/skills/smith/routing-map.md), which carries
**33 cards** with per-row dispatch chains and evidence bars; the remaining 13 are
architecture lenses and ingest mappings that have no command of their own.

> The count used to read 37, which was a miscount rather than drift: `grep -c '^### '` over
> `routing-map.md` returns 37, but six of those headings belong to the "Parallel dispatch &
> orchestration discipline" section and are not methodology cards. Count the cards section itself:
> `awk '/^## Methodology cards/{f=1;next} /^## /{if(f)exit} f&&/^### /{c++} END{print c+0}'`.
> The "remaining N" arithmetic below inherits from that number, so it moved too (marketplace#229).

When the two disagree, `routing-map.md` wins — it is the file the router reads.

| Methodology | Where it lives | How to use |
|---|---|---|
| BMAD | forgeplan CLI | `forgeplan validate <id>` |
| OpenSpec | forgeplan CLI | `forgeplan graph`, `forgeplan supersede`, delta-specs |
| FPF (full) | `fpf` plugin | `/fpf-decompose`, `/fpf-evaluate`, `/fpf-reason`, `/fpf-lookup` |
| ADI cycle | forgeplan CLI + fpf plugin | `forgeplan reason <id>` (mandatory for Deep+); `/fpf-reason` (interactive) |
| DDR | forgeplan CLI | `forgeplan new adr` (Deep+ uses DDR template) |
| R_eff | forgeplan CLI | `forgeplan score <id>` |
| Evidence Decay | forgeplan CLI | `forgeplan health` flags expired evidence; `forgeplan renew <id>` |
| Verification Gate | forgeplan CLI + manual | Required for Deep+ ADR closure |
| Pareto Front + Stepping Stone | forgeplan CLI | Within `solution` artifact kind |
| SPARC | `agents-sparc` plugin | Explicit `/sparc` for one feature in an existing active system; S/A/R gates, main-session dispatch by default; not automatic from `/sprint` |
| Two-tier (Factum/Intent) | `forgeplan-brownfield-pack` (when ported) | `/extract intent --confidence-tagged` |
| Laws of UX | `laws-of-ux` plugin | `/ux-review`, `/ux-law <name>` |
| DDD | `agents-pro` + brownfield pack | Advisory only — no engine |
| C4 | `structurizr-c4` plugin / portable skill | Native modelling via `/structurizr-c4:c4-build`; independent review under the canonical contract |
| MADR | brownfield pack mapping | `madr-to-forge.yaml` ingest only |
| Obsidian | brownfield pack mapping | `obsidian-to-forge.yaml` ingest only |
| Autoresearch | external companion (`uditgoenka/autoresearch`) | Install separately; ingest via `autoresearch-to-forge.yaml`. See [AUTORESEARCH-INTEGRATION.md](AUTORESEARCH-INTEGRATION.md). |
| RIPER | `/riper` (fpl-skills) | Research → Innovate → Plan → Execute → Review |
| CANVAS | `/canvas` (agents-canvas) | Capture → Audit → Norm-check → Vectorize → Assemble (native, single-framework) — Spread (multi-framework wrappers) optional, out-of-default |
| AI-SDLC | NOT named, approximated by `/autorun` | `/autorun "<task>"` |

---

## See also

- [`smith/routing-map.md`](../plugins/fpl-skills/skills/smith/routing-map.md) — **the routing matrix smith actually reads**: 14 contexts and 33 methodology cards, each with a dispatch chain and an evidence bar. The table above is a curated summary of it; that file is what the router executes. Start there when a methodology is not listed here, or when you need the dispatch sequence rather than the name.
- [DEVELOPER-JOURNEY.md](DEVELOPER-JOURNEY.md) — narrative onboarding with 4 personas
- [PLAYBOOK.md](PLAYBOOK.md) — use-case matrix (which command for which scenario)
- [USAGE-GUIDE.md](USAGE-GUIDE.md) — reference manual for the marketplace
- [ARCHITECTURE.md](ARCHITECTURE.md) — 4-layer mental model
- [`fpf` plugin](../plugins/fpf/README.md) — FPF interactive commands
- [`agents-sparc` plugin](../plugins/agents-sparc/README.md) — SPARC phase agents
- [`forgeplan-brownfield-pack`](../plugins/forgeplan-brownfield-pack/README.md) — brownfield extraction
- ForgePlan repo: [`docs/methodology/GLOSSARY.md`](https://github.com/ForgePlan/forgeplan/blob/dev/docs/methodology/GLOSSARY.md) for the full term reference

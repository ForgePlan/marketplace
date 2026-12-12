# ADR Full Template (MADR 3.0)

> **Use this template for a new decision** touching ≥3 modules, with ≥3 unresolved ADI trade-offs, or when requested as a full ADR. For replacements use `/supersede` and `adr-supersede.md` instead, preserving applicable architecture checks.
> For routine choices (lib X vs Y, single-config decision) — use `adr-light.md` instead. Keep this one for the big stuff.
> **No hard line limit**, but typical full ADR is 800-2000 lines. ADR-006 is a real-world example (~3000 lines, multi-sprint context).
> **9 sections, Context / Drivers / Options / Outcome / Consequences / Compliance MUST. Invariants / Open Questions / References SHOULD.**

---

# ADR-NNN: <one-sentence decision title>

| Field | Value |
|---|---|
| Status | Draft |
| Date | YYYY-MM-DD |
| Depth | Standard or Deep |
| Decision drivers | <comma-separated keywords — risk, compliance, performance, cost> |
| Decision-makers | <human or agent — autonomous orchestrator + named user> |
| Superseded-by | (open) |

## Context

<2-4 paragraphs. Full situation: what changed upstream, what's the constraint, what's currently in production, why is this decision being raised NOW. Reference the trigger event (issue, sprint, incident).>

## Decision drivers

Numbered list of constraints / forces shaping this decision. Cite source.

- **DD-1 (RISK)**: <constraint + source>
- **DD-2 (EMPIRICAL CONSTRAINT)**: <constraint + source>
- **DD-3 (UPSTREAM DEPENDENCY)**: <constraint + source>
- **DD-4 (SEPARATION OF DUTY)**: <constraint + source>
- **DD-5 (DEFENSE IN DEPTH)**: <constraint + source>

## Considered options

Minimum three. Each with its own subsection.

### Option 1 — <name>

Pattern / approach in 2-5 lines or a code block.

**Pro**:
- <concrete pro 1>
- <concrete pro 2>

**Con**:
- <concrete con 1 — cite evidence if quantified>
- <concrete con 2>

**Verdict**: SUPPORTED / REFUTED / NEEDS MORE DATA — with rationale.

### Option 2 — <name>

(same shape)

### Option 3 — <name>

(same shape)

## Decision outcome

**Chosen option**: **Option N — <name>.**

Rationale referencing DD-1..DD-N:

1. **DD-1 + <evidence>** — <one sentence>
2. **DD-2 + <evidence>** — <one sentence>
3. (continue for each DD that drives the choice)

The decision is **reversible / irreversible** by design (one-liner: how to back out).

## Consequences

### Positive

- <one-line concrete benefit>
- <another>

### Negative

- <one-line concrete cost>
- <another>

### Neutral

- <one-line — no impact, just noting>

## Compliance / Revisit Trigger — MUST

Re-open this ADR when ANY of the triggers below fires.

- [ ] **Type**: date — <YYYY-MM-DD> <clear date-trigger condition>
- [ ] **Type**: metric — <clear measurable condition and context>
- [ ] **Type**: event — <clear event condition>

Replace every angle-bracket placeholder before using the template. Each trigger must be a separate checkbox line with exactly one supported type (`date`, `metric`, or `event`) and a nonempty single-line description. The separator may be an em dash (`—`), en dash (`–`), or hyphen (`-`). For `date`, begin the description with a valid ISO calendar date (`YYYY-MM-DD`); a due date on or before the scan date is fired. Use `metric` or `event` for conditions that are not calendar dates. Trigger tables, prose-only conditions, missing descriptions, and invalid dates are not parseable.

Full ADRs may add verification steps or next actions on separate lines, but keep the checkbox trigger itself in the required shape. Mark `[x]` only when a trigger has fired. A genuinely fired trigger blocks reliance under this ANY policy until the decision is revisited; unchecking does not resolve it, and elapsed dates remain fired. Correct a checkbox only when it was marked by mistake, documenting the correction and its basis.

**Operational support**:

- `scripts/<monitor-name>.sh` — one-shot status check (if applicable)
- `docs/POST-<TRIGGER>-ACTIONS.md` — ready-to-run checklist (if applicable)

Sprint Z2 (PRD-053) wires `/decay-watch` skill + `decay-reminder.sh` SessionStart hook + guardian Step 4b enforcement.

## Invariants — SHOULD

What this decision MUST NEVER allow to be violated:

- **INV-1**: <one-line invariant>
- **INV-2**: <another>

## Open questions — SHOULD

What this decision INTENTIONALLY does not answer:

- <question deferred to ADR-N+1>
- <question deferred to evidence collection>

## References

- PRD-NNN — parent product spec
- EVID-NNN — supporting verification
- ADR-XXX — superseded ancestors
- forgeplan#NNN — upstream issue
- Sprint X retrospective — historical context
- mm-<model-name> — relevant mental model

---

## How to use this template

1. Default to `adr-light.md`. Only switch here when the "When to use" criteria above are met.
2. Create the ADR artifact: `forgeplan_new kind=adr title="..."` then `forgeplan_update body=<this filled template>`.
3. Apply FPF ADI (Abduction → Deduction → Induction) BEFORE filling the Considered options section. Use `forgeplan_reason` or `/fpf-reason`.
4. For each option, score F+G+R per the underlying evidence. If chosen option's sum <14 (full ADR bar higher than light), dispatch `evidence-gatherer` agent (Sprint Z4 PRD-055) for more rigorous evidence.
5. Compliance section is MUST — not optional. New ADRs use ANY trigger-combination semantics. Do not silently change an existing ADR's explicit ALL policy; route missing or ambiguous legacy semantics to manual review.
6. Link verification evidence with `informs`. Leave artifacts in draft until validation, applicable independent reviews and explicit current-run approvals succeed. Only the orchestrator activates, evidence first, then the ADR after its own gates and approval.

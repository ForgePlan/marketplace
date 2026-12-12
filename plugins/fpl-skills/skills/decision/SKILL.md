---
name: decision
description: |
  Fast path for recording a routine decision as a light ADR (200-400 words, 6-section DDR shape). Use when you just chose one approach over another and want to capture the why before it slips out of memory. NOT for big architecture — that's `adr-architect` agent territory.

  Triggers: "record decision", "/decision", "запиши решение", "quick adr", "light adr", "ddr"
origin: forgeplan
---

# /decision — quick decision record

You are helping the user capture a routine decision they JUST made (lib choice, config tweak, small refactor approach) as a **light ADR** (200-400 words, 6 sections including Revisit Trigger).

## When to use this skill (vs `adr-architect` agent)

| Use `/decision` (this skill) | Use `adr-architect` agent |
|---|---|
| Decision touches 1-2 modules | Decision touches ≥3 modules |
| User says "let's record this", "quick ADR" | User says "full ADR", "major architectural decision" |
| Routine choice (lib, config, small refactor) | System-level decision (supersedes ADR, multi-sprint scope) |
| ADI surfaces ≤2 trade-offs | ADI surfaces ≥3 unresolved trade-offs |
| You're mid-session and don't want to break flow | You can spend 30+ min on the decision |

If in doubt — start with `/decision` (light). Easier to escalate from light to full than to compress full into light.

## Routing existing ADR requests

`/decision` creates new light ADRs only. Before reading a template or creating anything, distinguish the request:
- **Syntax-only repair of an existing ADR** (including a checkbox correction) — stop and route to the authorized `artifact-maintainer`. Require it to preserve the existing explicit ANY/ALL policy and lifecycle status, edit only the intended trigger section, and verify status before and after. If status, policy, or mutation outcome is uncertain or status changes, fail closed: stop without creating, activating, or trying to restore the ADR.
- **Replacement of an existing decision** — route to `/supersede`; do not create a light ADR here.
- **New routine decision** — continue below.

Do not use this creation workflow to update or migrate an existing ADR.

## Procedure

### Step 1 — Read the template

```
Read ${CLAUDE_PLUGIN_ROOT}/templates/adr-light.md
```

Use it as your structure — 6 named sections. Fill its Revisit Trigger section verbatim in structure: new ADRs use **ANY** semantics, with each trigger as a checkbox line using a supported type, dash, and nonempty single-line description. A `date` description begins with a valid ISO calendar date (`YYYY-MM-DD`); metric/event descriptions state a clear condition.

### Step 2 — Gather facts from the live session

Don't ask the user for things you can already see. From the current chat context:

- **Context**: what was discussed in the last 1-3 turns leading to the choice.
- **Hypotheses considered**: options actually discussed in the session. Do not invent extra alternatives to meet a count; ask only for a missing distinction that materially affects the decision.

Ask the user ONLY for what's missing:
- Revisit Trigger (the key MUST field — usually not in chat history); explain that new ADRs use ANY and ask for an actual ISO date when the trigger type is `date`
- Reasons for rejecting alternatives (if not already stated)


### Step 3 — Score F+G+R per hypothesis

For each hypothesis, score by the rubric in the template:

- **F** (Formality): use the template's full 0–9 scale, from unsupported impressions to formal specification/proof.
- **G** (Granularity): use the template's full 0–9 scale, from vague claims to reproducible results with workload and configuration.
- **R** (Reliability): use the template's full 0–9 scale; 0 for an unverified assertion, 1–2 for a traceable isolated anecdote or self-interested vendor claim, 3–4 for credible but indirect reporting, 5–6 for neutral or independently corroborated evidence, 7–8 for peer-reviewed work, official conference evidence, or a well-documented benchmark, and 9 only for reproducible measurements in the relevant environment. Peer review alone is not R=9.

If the chosen hypothesis's F+G+R sum is below 12, OFFER (do not require) the user optional evidence-gatherer research. If accepted, dispatch it in synthesis-only mode because the ADR parent does not exist yet; request analysis only, not a persisted EVIDENCE artifact.

```
Task(
  subagent_type = "agents-pro:evidence-gatherer",
  prompt = "Assess evidence for hypothesis '<H>'. Current F+G+R sum is <N> (below 12). No parent ADR exists yet: run synthesis-only, do not claim/create/update/link/validate/release any ForgePlan artifact, and return source-scored synthesis, provenance, aggregate, contradictions, and limits only. State that a real parent is required to persist an EVIDENCE artifact. No source count or category quota; never claim an unchecked gate passed."
)
```

Use optional synthesis-only research to reassess the hypothesis. No research EVIDENCE artifact is expected before the ADR exists; the synthesis is not persisted, and must not be reported as a created/linked/validated EVID. Its absence does not block ADR drafting. Activation still requires a separate verification EVID based on actual application, linked to the ADR, plus all project-required checks passing.

### Step 4 — Create the ADR

```python
adr = forgeplan_new(kind="adr", title="<one-sentence decision>")
forgeplan_update(id=adr.id, body=<filled adr-light.md template>)
```

If creating or updating either artifact fails, report the exact failure and do not claim that artifact exists.


### Step 5 — Create verification evidence; activate only after required checks and approval

Create the verification EVID only after verifying that the decision was actually applied. Cite real evidence (for example, the relevant configuration change and commit); do not claim application without verifying it. If the decision has not been applied, do not create a verification EVID or activate the ADR; leave it in draft.

```python
evid = forgeplan_new(kind="evidence", title="Verification — decision <NNN> applied")
forgeplan_update(id=evid.id, body=<evidence-supported body with applicable verdict and metadata>)
forgeplan_link(source=evid.id, target=adr.id, relation="informs")
```

Run the project's required validation for the verification EVID and ADR. Resolve MUST findings and re-validate where possible. If EVID creation, linking, or a mandatory check fails or is unavailable, leave affected artifacts in draft and report the exact blocker; never report the gate as passed. After all checks pass, ask for explicit user approval in this current run. Do not call either activation operation until approval to activate both artifacts is received; earlier or blanket approval does not count. Without current-run approval, leave both in draft.

```python
forgeplan_validate(id=evid.id)
forgeplan_validate(id=adr.id)
forgeplan_activate(id=evid.id)  # only after explicit approval in this run
forgeplan_activate(id=adr.id)   # same current-run approval; stop if the first activation fails
```
### Step 6 — Confirm to user
Tell the user:
- ADR-NNN's actual status (active only if it was activated; otherwise draft)
- Revisit Trigger summary, if available
- Any mandatory check that is pending or blocked, and the missing evidence/enrichment
- If F+G+R was low, whether the user wants optional evidence-gatherer follow-up; distinguish it from required verification evidence.

## Hard rules

1. **Creation only.** New ADRs use ANY semantics and must have a Revisit Trigger. Existing explicit ALL policies, syntax repair, and replacements follow the routing rules above; absent or ambiguous policy requires manual review.
2. **Never artificially inflate F+G+R.** Score each dimension by the template rubric. An unsupported gut feeling is F=0; use G=0 when it provides no specific detail, and R=0 when its basis is unverified. Do not assign a canned score where the actual evidence warrants another value.
3. **If you exceed 400 lines, STOP and switch to `adr-architect` full template.** This is a light record; if it needs more, the decision is bigger than light scope.
4. **Never wait on the user for >2 follow-up questions.** Make reasonable defaults, note what's assumed, let the user correct after the ADR is created.
5. **Default Depth = Tactical.** Light ADR is by definition tactical scope.

## References

- Template: `plugins/fpl-skills/templates/adr-light.md`
- Full ADR alternative: `plugins/fpl-skills/templates/adr-full.md` (via `adr-architect` agent)
- DDR methodology (user-provided 2026-05-24): 6 sections, 200-400 words, mandatory Revisit Trigger
- Sprint Z2 (PRD-053): Revisit Trigger enforcement via guardian + decay-watch
- Sprint Z4 (PRD-055): evidence-gatherer agent for rigorous F+G+R scoring

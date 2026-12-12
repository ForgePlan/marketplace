# ADR Supersede Template (OpenSpec S12)

> **Use this template** when creating a new ADR that supersedes (replaces) an existing active ADR.
> For routine new decisions — use `adr-light.md` or `adr-full.md` instead.
> **This template enforces the S12 OpenSpec delta-spec discipline** — every supersede MUST document
> exactly what changed from the predecessor: ADDED / MODIFIED / REMOVED / UNCHANGED.
> Sprint Z8 PRD-058 — EPIC-001 S12 layer.

---

# ADR-NNN: <one-sentence decision title>

| Field | Value |
|---|---|
| Status | Draft |
| Date | YYYY-MM-DD |
| Supersedes | ADR-XXX — <predecessor title> |
| Reason | <one-line trigger: what changed externally that makes the old decision obsolete> |

## Why supersede

<1-2 sentences: what changed upstream (event, sprint, empirical finding, upstream issue) that
makes ADR-XXX's decision no longer accurate or safe. This is NOT a critique of ADR-XXX — it
was the right call at the time. Name the trigger explicitly.>

Example: «The upstream API v2 retirement exposed a compatibility constraint ADR-XXX did not
cover. ADR-XXX's revisit trigger has fired.»

## Delta-spec (OpenSpec format) — MUST

> This section is the reason supersede exists as a distinct operation.
> Every bullet MUST be concrete (path, field name, version, behaviour before/after).
> Leaving a sub-section blank is NOT acceptable — write «no items» explicitly.
> If REMOVED covers more than half the predecessor, confirm the scope with the user. For a replacement on the same subject, keep this template and all four delta sections.

### ADDED — what's new in this version

Items that did NOT exist in ADR-XXX and are being introduced:

- `<Feature / rule / constraint>` — <one line explaining why it's being added>
- <...>

If nothing new: «no items»

### MODIFIED — what changed from predecessor

Items that existed in ADR-XXX but are being changed. Use **before** / **after** format:

- `<Field / rule / behaviour>`
  - **Before (ADR-XXX)**: <exact wording or value>
  - **After (this ADR)**: <new wording or value>
  - **Why**: <trigger — upstream change, empirical finding, sprint X decision>
- <...>

If nothing changed (only additions/removals): «no items»

### REMOVED — what no longer applies

Items from ADR-XXX that are being explicitly retired:

- `<Rule / constraint / workaround>` — <why it's being retired; what makes it unnecessary>
- <...>

If nothing removed: «no items»

### UNCHANGED — what carries over verbatim

<One concise sentence summarising what from ADR-XXX remains fully valid in this version.
If everything changed, write «no items». If most carries over, a phrase like
«All other constraints from ADR-XXX carry over (sections Context / Evidence / Rejected alternatives)»
is sufficient.>

---

## Predecessor reference

> Cite the exact decision text being superseded so it's clear what we are evolving.

**ADR-XXX decision**: «<copy the ## Decision section verbatim from ADR-XXX>»

Link: `forgeplan_get(id="ADR-XXX")` — review before filling delta-spec above.

---

## Context (for this version)

<2-4 sentences: what situation NOW that led to superseding. Focus on what's different from
ADR-XXX's context, not the full background (that's in the predecessor). The delta drives this.>

## Decision

<One sentence. What we are deciding in THIS version.>

## Consequences

- **Positive**: <what improves>
- **Negative / trade-offs**: <what we accept>
- **Neutral**: <what stays the same>

## Revisit Trigger (Evidence Decay) — MUST

Re-open this ADR when ANY of the triggers below fires.

- [ ] **Type**: date — <YYYY-MM-DD> <clear date-trigger condition>
- [ ] **Type**: metric — <clear measurable condition and context>
- [ ] **Type**: event — <clear event condition>

Replace every angle-bracket placeholder before using the template. Each trigger must be a separate checkbox line with exactly one supported type (`date`, `metric`, or `event`) and a nonempty single-line description. The separator may be an em dash (`—`), en dash (`–`), or hyphen (`-`). For `date`, begin the description with a valid ISO calendar date (`YYYY-MM-DD`); a due date on or before the scan date is fired. Use `metric` or `event` for conditions that are not calendar dates. Trigger tables, prose-only conditions, missing descriptions, and invalid dates are not parseable.

Mark `[x]` only when a trigger has fired. A genuinely fired trigger blocks reliance under this ANY policy until the decision is revisited; unchecking does not resolve it, and elapsed dates remain fired. Correct a checkbox only when it was marked by mistake, documenting the correction and its basis. `/decay-watch` Step 2e separately verifies delta-spec presence; follow its severity classification.

---

## References

- OpenSpec methodology — EPIC-001 S12 (structure layer)
- Sprint Z8 PRD-058 — delta-spec mandatory at supersede
- ADR-XXX — predecessor (superseded by this ADR)
- `/supersede` skill — workflow for creating this artifact correctly
- `templates/adr-light.md` / `templates/adr-full.md` — use for non-supersede decisions

---

## How to use this template

Follow `/supersede OLD-ADR-NNN` for the complete replacement procedure. Before creating a successor to an explicit ALL decision, obtain consent for the change to ANY and record it under MODIFIED. Stop for manual review if the original policy is unclear. Never retire the predecessor while the successor is still a draft.

### Hard rules

- **Never leave a delta sub-section blank.** Write «no items» explicitly if applicable.
- **Cannot supersede a non-active ADR.** Verify `status=active` before proceeding.
- **No concrete delta?** Stop and clarify the change. Only unrelated decisions go to a standalone template; they leave this ADR in force.

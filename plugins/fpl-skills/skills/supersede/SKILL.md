---
name: supersede
description: |
  Walk the complete supersede-ADR workflow with mandatory OpenSpec delta-spec discipline.
  Reads the old ADR, verifies it is active, computes the user's intended delta, creates the
  new ADR using the adr-supersede.md template (all four delta sections: ADDED / MODIFIED /
  REMOVED / UNCHANGED), links supersedes, and marks the predecessor superseded.

  Triggers: "supersede", "supersede ADR", "замени ADR", "обнови решение", "supersede decision",
  "evolve ADR", "replace ADR", "/supersede"

  Sprint Z8 PRD-058 — EPIC-001 S12 OpenSpec layer.
origin: forgeplan
---

# /supersede — Supersede ADR with OpenSpec delta-spec

This skill walks the mandatory 8-step procedure for superseding an active ADR. It enforces the
**S12 OpenSpec delta-spec discipline** (Sprint Z8 PRD-058): every supersede MUST document what
is ADDED, MODIFIED, REMOVED, and UNCHANGED relative to the predecessor.

## When to invoke

- User wants to replace an existing ADR with an updated decision.
- A Revisit Trigger condition was reported FIRED / DATE-FIRED; investigate the applicable ANY/ALL policy. An individual fired observation under ALL does not by itself establish that the policy is satisfied or authorize replacement.
- Upstream event (issue closed, sprint decision, empirical finding) makes the predecessor obsolete.
- User says: «supersede ADR-XXX», «replace ADR-XXX with new decision», «update ADR-XXX».

## Core principle

> Use `/supersede` when a new conclusion replaces the governing decision on the same subject.
> An unrelated decision stands alone and leaves the existing ADR in force.

---

## Routing existing ADR requests

`/supersede` is for replacing an existing decision, not repairing its trigger syntax. For a syntax-only repair or correction of a mistaken checkbox, stop before reading for supersede and route the request to the authorized `artifact-maintainer`. Require preservation of the original explicit ANY/ALL policy and lifecycle status, a narrowly scoped trigger-section edit, and status verification before and after. If status, policy, or mutation outcome is uncertain or status changes, fail closed; do not create, activate, or attempt to restore the ADR.

A new standalone decision belongs in `/decision` or `adr-architect`, not this workflow. Never use a light/full template as fallback for a supersede.

## Procedure

### Step 1 — Read the predecessor ADR

```python
old_adr = forgeplan_get(id="ADR-NNN")
```

Print title, status, and decision section to the user so you both share the same baseline.

### Step 2 — Verify predecessor is active

```python
if old_adr.status != "active":
    raise Error(f"Cannot supersede ADR-{N}: status is '{old_adr.status}'. "
                "Only active ADRs can be superseded. Stop; do not activate it or create a replacement.")
```

Halt if not active. Report status and stop — do NOT proceed with a non-active predecessor.

### Step 3 — Compute delta in working memory

Before creating anything, identify the predecessor's trigger-combination policy and enumerate the delta between what the user wants to decide and what ADR-NNN currently says. New ADRs use ANY semantics. If the predecessor explicitly says ALL, this replacement changes it to ANY: obtain the user's explicit consent to that semantic change before creating the new ADR, and record the ALL → ANY change under MODIFIED with exact before/after wording. A request to supersede alone is not consent to change ALL to ANY. If consent is absent, stop before creation. If the predecessor has no clear policy or contains conflicting wording, stop for manual review; do not infer a policy or treat format repair as authorization to change semantics. Answer all four delta questions explicitly:

| Question | Answer |
|---|---|
| What's ADDED that didn't exist in the predecessor? | <list or «none»> |
| What's MODIFIED (same topic, different conclusion)? | <list with before/after or «none»> |
| What's REMOVED (no longer applies at all)? | <list or «none»> |
| What's UNCHANGED (carries over exactly)? | <summary or «everything else»> |

**Hard rule**: If you cannot answer these four questions with at least one non-«none» answer
across ADDED + MODIFIED + REMOVED, this is not a supersede — it's either a new decision or a
correction. Stop and clarify with the user.

If REMOVED covers more than half the predecessor's substance, confirm the scope with the user before proceeding. Size alone does not determine the route. A replacement on the same subject still needs the full delta and `/supersede`; only an unrelated decision takes the standalone route.

### Step 4 — Read the adr-supersede template

```python
template = read_file("${CLAUDE_PLUGIN_ROOT}/templates/adr-supersede.md")
```

Use `adr-supersede.md` as the required body template; never fall back to `adr-light.md` or
`adr-full.md`. Fill all sections including the four delta sub-sections. Never leave any delta
sub-section blank — write «no items» explicitly if a category genuinely has nothing.

Preserve all other applicable ADR creation gates. If the replacement affects three or more
modules, obtain or reuse and verify the required native C4 delivery before creating the ADR
body, following `adr-architect` Step 5b.1 and its canonical `structurizr-c4` contract. The
supersede template does not waive C4 requirements.

### Step 5 — Create the new ADR artifact

Proceed only after the predecessor is confirmed active, the delta is complete, any required
C4 delivery is verified, and explicit consent has been obtained for an ALL → ANY change.
```python
new_adr = forgeplan_new(
    kind="adr",
    title="<descriptive title reflecting the evolved decision>",
)
```

Then fill the body using `forgeplan_update(id=NEW-ADR, body=<filled template>)`.

The body MUST contain:
- `## Why supersede` section
- `## Delta-spec (OpenSpec format) — MUST` with all four sub-sections
- `## Predecessor reference` citing the old ADR's exact decision text
- `## Revisit Trigger (Evidence Decay) — MUST` with parseable syntax and the new ADR's ANY semantics

### Step 6 — Fill body with delta-spec — never empty

For each delta sub-section:
- **ADDED**: list every new rule, constraint, or feature introduced in this version.
- **MODIFIED**: for each changed item, show **before (ADR-XXX):** and **after (this ADR):** lines.
- **REMOVED**: list every rule, constraint, or workaround being retired, with reason.
- **UNCHANGED**: one sentence summarising what carries over verbatim.

If any sub-section genuinely has nothing: write «no items» — NOT a blank line, NOT omitted.

```python
# Validate before saving
for section in ["### ADDED", "### MODIFIED", "### REMOVED", "### UNCHANGED"]:
    assert section in body, f"Missing required delta sub-section: {section}"
    idx = body.index(section)
    next_section = body.find("###", idx + len(section))
    content = body[idx:next_section if next_section != -1 else len(body)]
    assert content[len(section):].strip(), \
        f"Delta sub-section {section} appears empty — write 'no items' if none"
```

### Step 7 — Link: new supersedes old

```python
forgeplan_link(
    source=new_adr.id,    # new ADR
    target=old_adr.id,    # old ADR
    relation="supersedes"
)
```

Direction: **source (newer) → target (older)**. This is the canonical direction per
Anomaly #15 (Sprint L) — inversion is silently accepted by forgeplan but semantically wrong.

Verify with `forgeplan_get(id=new_adr.id)` that `supersedes` link appears in dependency_links.

### Step 8 — Verify the replacement before retiring the predecessor

Record verified evidence of the change and its justification, linked `informs` to the successor. Validate both the evidence and the successor. Keep the predecessor active if evidence is missing, validation fails, or any required review or approval is outstanding. Activation is a separate orchestrator action subject to the applicable independent gates and explicit current-run approval. Consent to a policy change is not activation approval.

Only after confirming the approved successor is active, re-read both decisions and verify their identities, the new → old link and the predecessor's unchanged active state. If anything differs, stop and report the discrepancy. With authorization to retire that predecessor:

```python
forgeplan_update(
    id=old_adr.id,
    status="superseded"
)
```

Confirm the FSM transition succeeded (active → superseded is a valid path). If forgeplan
rejects the transition, surface the error — do NOT silently proceed.

---

Confirm both final statuses and the link from the selected workspace. Report incomplete transitions explicitly. If requested, use `/decay-watch` Step 2e to check the delta without editing either ADR.

---

## Existing-ADR format repair and migration

A syntax-only repair is routed to `artifact-maintainer` before this workflow; it does not create an ADR or change lifecycle status. For a replacement, a clear explicit ALL policy may change to the new ADR's canonical ANY policy only after the user explicitly consents before creation and the transition is recorded in MODIFIED. Missing or ambiguous policy requires manual review.

## Hard rules

1. **Verify status=active before proceeding.** Cannot supersede draft / superseded / deprecated.
2. **Delta-spec is non-negotiable.** Supersede without delta-spec = implicit empty delta =
   history loss. `/decay-watch` Step 2e will flag it as MISSING-DELTA or NO-DELTA-WHEN-REQUIRED.
3. **Write «no items» — never blank.** Implicit empty is the violation; explicit «no items» is fine.
4. **Large removals require scope confirmation** per Step 3, not an exemption from the replacement procedure.
5. **Link direction: new → old.** `forgeplan_link(source=NEW, target=OLD, relation="supersedes")`.
   Inversion is silently accepted upstream but semantically wrong (Anomaly #15).
6. **Cite Sprint Z8 PRD-058 + EPIC-001 S12** in the new ADR's References section so reviewers
   can trace the enforcement lineage.

---

## What this skill does NOT do

- Does NOT make the supersede decision for you. It scaffolds the artifact; the decision is yours.
- Does NOT write the predecessor's EVID or archive it. That's the user's responsibility.
- Does NOT run decay-watch automatically post-supersede. Call it explicitly if you want confirmation.

---

## Integration points

- **`templates/adr-supersede.md`** — structural template used in Step 4 / Step 6.
- **`/decay-watch` Step 2e** — scans every active artifact with `supersedes` link to verify
  delta-spec presence (HAS-DELTA / MISSING-DELTA / NO-DELTA-WHEN-REQUIRED).
- **`guardian` agent** — missing delta-spec is BLOCKER for replacements created on or after
  2026-05-25 and CONCERNS for earlier ones.
- **EPIC-001 S12 OpenSpec layer** — authority for this discipline.

---

## References

- PRD-058 (Sprint Z8) — mandate for OpenSpec delta-spec at supersede
- EPIC-001 S12 — OpenSpec structure layer
- `templates/adr-supersede.md` — the structural template
- `skills/decay-watch/SKILL.md` Step 2e — decay verification of supersede chains
- Anomaly #15 (Sprint L) — supersedes link direction (new→old canonical)
- `templates/adr-light.md`, `templates/adr-full.md` — for non-supersede decisions

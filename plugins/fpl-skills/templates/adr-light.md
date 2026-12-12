# ADR Light Template

> **HARD LIMIT**: keep the final ADR ≤400 lines. If it grows past that, switch to `adr-full.md`.
> **Purpose**: a single-screen decision record for routine choices (lib X vs Y, config Z, small refactor). One person reads it, gets the why in 30 seconds, knows when to re-open.
> **6 sections, all MUST. Revisit Trigger is NOT optional.**

---

# ADR-NNN: <one-sentence decision title>

| Field | Value |
|---|---|
| Status | Draft |
| Date | YYYY-MM-DD |
| Depth | Tactical |

## Context

<1-2 sentences. What situation, what constraint, what needs deciding.>

## Hypotheses considered

Minimum three. One-line each.

- **H1**: <option A — what it is>
- **H2**: <option B — what it is>
- **H3**: <option C — the wild card, often "do nothing" or "in-process alternative">

## Evidence

For each hypothesis: predicted observation if true + one piece of evidence (link / measurement / quote).

| H | Predicted observation | Evidence | F+G+R |
|---|---|---|---|
| H1 | <if true, expect X> | <link / number / quote> | F? G? R? |
| H2 | <if true, expect Y> | <link / number / quote> | F? G? R? |
| H3 | <if true, expect Z> | <link / number / quote> | F? G? R? |

F+G+R scoring (0–9 each; the score describes evidence strength, not permission to commit or activate):
- **F** (Formality) — 0: unsupported impression; 5: explicit conditional claim; 9: formal specification or proof
- **G** (Granularity) — 0: vague claim; 5: quantified result without complete workload context; 9: specific, reproducible result with workload and configuration (e.g. p99 latency at a stated request rate and payload)
- **R** (Reliability) — 0: unverified assertion (including an unsupported Slack anecdote); 1–2: traceable but isolated anecdote or self-interested vendor claim; 3–4: credible but indirect reporting; 5–6: neutral documentation or practitioner evidence corroborated by independent evidence; 7–8: peer-reviewed work, official conference evidence, or a well-documented benchmark; 9: reproducible measurement in the relevant environment. Peer review alone is not R=9.

## Decision

<One sentence. Which hypothesis is accepted.>

## Rejected alternatives

- **H?** rejected because <one concrete reason — not "didn't fit">
- **H?** rejected because <one concrete reason>

## Revisit Trigger (Evidence Decay) — MUST

Re-open this ADR when ANY of the triggers below fires. **Use parseable syntax** so `/decay-watch` skill and `decay-reminder.sh` hook can detect fired triggers:

- [ ] **Type**: date — <e.g., "2027-01-01" or "+6 months from creation">
- [ ] **Type**: metric — <e.g., "p99 latency drops below 50ms", "records > 100k">
- [ ] **Type**: event — <e.g., "upstream forgeplan#XXX closes", "production incident X happens">

**Mark `[x]` to flag a trigger as fired.** Guardian agent will BLOCKER any artifact relying on an ADR with `[x]` triggers until either the ADR is superseded OR the trigger is unchecked with justification.

Sprint Z2 enforcement (PRD-053): `/decay-watch` enumerates, `decay-reminder.sh` reminds at SessionStart, guardian agent blocks.

---

## How to use this template

1. Copy → fill in placeholders → keep ≤400 lines.
2. Create the ADR artifact: `forgeplan_new kind=adr title="..."` then `forgeplan_update body=<this filled template>`.
3. Score F+G+R per hypothesis using the rubric above. A sum below 12 indicates a weak foundation; offer the optional evidence-gatherer research and proceed according to the user's choice. Missing optional research does not block the ADR draft and does not replace required verification evidence.
4. For activation, create a separate verification EVID only when the decision was actually applied, link it with `informs`, run required validation, and obtain explicit user approval in the current run. Without actual verification or current-run approval, leave artifacts in `draft`.

## When to switch to adr-full.md

- Decision touches ≥3 modules
- ADI surfaces ≥3 unresolved trade-offs that need own subsections
- Decision is supersedes/refines an existing active ADR
- User explicitly says "full ADR" / "major decision"

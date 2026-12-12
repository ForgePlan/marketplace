# Sprint output formats

The sprint workflow emits one combined wave handoff and one final report. Section 2 names fields already included in the handoff; it is not a second output.

---

## 1. Combined wave handoff (between waves)

```markdown
## 📊 Sprint Progress: {title}

**Gate**: READY | BLOCKED — {integration, check, evidence, approval, or blocker state}

### Completed
- Wave 1: {summary} — {LOC} LOC, {N} files
- Wave 2: ...

### Current and Remaining
- Current: Wave {N} — {description, agents, expected output}
- Remaining: Wave {N+1} — {description}

### Cumulative Wave Status
| Wave | Status | Agents | LOC | Output |
|---|---|---|---|---|
| 1 | {status} | {N} | {LOC} | {summary} |

### Files Modified
- NEW: {list}
- MODIFIED: {list}

### Decisions, Evidence, and Issues
- Decisions: {observed decisions}
- Evidence / checks: {artifacts, source revision, checks and outcomes}
- Approvals / retries / blockers: {status and details}

### Next-step decision
{If all gates pass: ask whether to continue to Wave {N+1}. Otherwise state that dependent waves remain blocked and offer review, resolution, or pause options.}
```

### Token budget awareness (paired with handoff)

Before each new wave:

```
IF tokens remaining < 30%:
  WARN user:
    "⚠️ Context ~{X}% full. Before Wave {N}:
     A. /compact — compact (fast, loses detail)
     B. New chat with continuation prompt:

     ## Continuation: {title} — Wave {N}
     Branch: {branch}
     Completed: Wave 1-{N-1} ({summary})
     Remaining: Wave {N}-{total}

     ### Wave {N} Prompt: {full description}
     ### Files Modified So Far: {list}

     C. Continue as is (risky)"

IF tokens remaining < 15%:
  → FORCE save continuation prompt, suggest new chat.
```

---

## 2. Cumulative status fields (part of §1; not a separate report)

The combined handoff in §1 already contains the cumulative wave table, files changed, decisions, evidence, issues, and next-step decision. Do not emit a second task overlay.

---

## 3. Sprint complete report (final)

After all waves and the Step 6 insight review and red-line reconciliation:

```markdown
## ✅ Sprint Complete: {title}

**Waves**: {N}/{N} | **Agents**: {total} | **LOC**: ~{total} | **Tests**: {count}

### Deliverables
{what we built}

### Files Created/Modified
{cumulative list}

### Insights & Tech Debt
{Actual novel findings, or "None observed"; include any required red-line reconciliation.}

### Possible Next Steps
- [ ] Run full test suite
- [ ] Type-check
- [ ] Commit
- [ ] Audit (see [`audit`](../../audit/SKILL.md))
```

---

## When to deviate from these formats

Don't deviate without a reason. The columns and emoji are not decoration —
they let humans skim multi-wave progress in seconds. If you change a column,
change it consistently for every wave in the same sprint.

If you genuinely need a different shape (e.g. a refactor sprint where "LOC"
is misleading because most work is moves rather than additions), state the
substitution at the top of the wave-1 handoff and keep it consistent for the
rest of the sprint.

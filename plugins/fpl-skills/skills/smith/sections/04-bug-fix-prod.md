# Bug fix — production, non-trivial

## When this applies

There is a confirmed production bug that is **not** trivial — race
conditions, intermittent failures, data corruption, regressions whose root
cause is not obvious from a single stack trace. Triggers include
"production bug", "race condition", "data corruption", "intermittent
failure", "продовый баг", "плавающий баг". Route only genuinely trivial, low-risk corrections to section 05, regardless of patch length. For an active outage, route to section 12
(incident) first; come back here for the post-incident fix.

## Methodology chain

1. **Primary**: RIPER-5 — Research → Innovate → Plan → Execute → Review. Row 4 always retains the Research NOTE C4+C6 pin and fresh pin check required by methodology-check Step 10. When the user requests full RIPER or policy requires it, complete all five phases and every mandatory independent gate. A narrower route is available only when policy explicitly permits it and the user has not requested the full method; it is not a full RIPER run and cannot waive pinned Research. For a bounded diagnosis with a reproduced symptom, discriminating evidence, an identified bounded fix, and relevant verification, reuse that evidence instead of adding research only to fill an alternatives quota. A one-line or small patch is not evidence of triviality; classify by actual production impact and risk.
2. **Secondary**: 5 Whys — trace the evidence-supported cause toward its systemic context where useful; do not manufacture five explanations when the evidence supports a shorter causal chain.
3. **Tertiary**: Blameless incident post-mortem only when incident policy or the user requires it; ADR only for an architectural decision. Keep both separate from the bounded fix unless one is a necessary prerequisite. Do not create a post-mortem NOTE or other extra document by default.

## Dispatch sequence

The sequence follows the applicable RIPER contract and project policy; listed agents are available roles, not a requirement to dispatch every one when a bounded answer is already supported. The main session preserves the requested result and observable completion condition in the plan or hand-off.

1. **Research** — investigate the reported symptom and relevant code/config/logs using the smallest useful set of sources. Reproduce the original symptom when feasible, reuse valid evidence, and identify whether evidence discriminates the cause. The authorized orchestrator records the Research NOTE. Research sufficiency is not a requirement to produce three hypotheses unless an architectural decision invokes FPF ADI.
2. **Independent Research C4+C6** — for every Row 4 route, `artifact-reviewer` reviews the Research NOTE for coverage, unbiasedness, evidence sufficiency and relevant omissions; the gate records a SUFFICIENT verdict and pinned body revision. Before Plan or code, check pin freshness as specified in RIPER. These mandatory gates are not removed by a bounded route.
3. **Innovate and Plan** — explore alternatives appropriate to the evidence and scope, then create or reuse the applicable approved plan/RFC. An architectural choice retains its applicable ADI, ADR and architecture-review requirements. Do not create a PRD, ADR or additional research task unless policy requires it or a named blocker makes it necessary to the requested result.
4. **Execute** — implement the bounded approved fix and regression check. Ordinary implementation details do not restart the phases. Return to Plan for changed requirements, authorization, significant risk or shared contract; identify the observed blocker and completion criterion before adding a prerequisite.
5. **Independent verification and Review** — retain all applicable mandatory RIPER C4 gates, including the independent tester and code review where required by the contract. Apply any additional project-required gate (including guardian) when applicable. Check completion against the user's acceptance condition.

## Evidence requirements

Every non-trivial Row 4 production bug retains the Research NOTE C4+C6 pinned-revision gate and fresh pin check before code, as required by methodology-check Step 10. If full RIPER is requested or required by policy, complete all five phases and mandatory independent gates, including Plan fitness C4, human approval and an active Plan RFC before code dispatch. Keep applicable Standard+ S10 ADI (including ≥3 genuine hypotheses), S11/ADR-013, regression verification, and architecture/security gates. Do not make unrelated docs, a poor test seam, or an example artifact a prerequisite unless an observed blocker shows how it enables the requested result. Reuse valid evidence and applicable active artifacts; record unrelated findings as follow-ups. A separate post-mortem NOTE is not required by default.

### Scope and continuity

Keep the user's requested result and observable completion condition visible in the plan and hand-off. A new user instruction may revise the goal. Do not widen diagnosis, add a neighboring task, or create an artifact as a prerequisite unless an observed blocker shows how it enables that result; otherwise record it as a follow-up. If a hypothesis is disproved, reassess or remove the speculative change rather than adding fallback machinery without evidence. Reuse still-applicable research and decisions if the bug recurs; create additional artifacts only when policy, user request, or an observed prerequisite requires them. Agent completion and completed process documents do not establish that the user's acceptance condition was met.

## Failure modes

1. **Skipping evidence-based cause analysis and patching only a symptom.** The defect may recur in a different shape. **Recovery**: reassess the evidence and cause; reuse still-applicable Research and decisions, and create any new PRD/ADR only when the policy, user request, or observed prerequisite requires it.
2. **The repro is flaky and its uncertainty is hidden.** Fix is treated as verified without enough evidence; the bug may return or the fix may break something else. **Recovery**: use the most relevant available reproduction or telemetry, state what remains uncertain, and do not claim a cause or fix is verified unless evidence supports it. If the evidence cannot discriminate the cause or support relevant verification, stop and report that blocker; do not require a new test seam when existing evidence suffices.
3. **The fix has no regression test.** Assign the test to `coder` or the designated test author. Have `tester` independently run it and record the result before activation.
4. **Root cause is architectural but no ADR is filed.** Team treats it as a one-off; same root cause produces a different bug six months later. **Recovery**: file the retroactive ADR; if the bug recurs, the ADR makes it visible.
5. **The team blames an individual instead of the system.** Postmortem becomes a witch-hunt; future incidents are hidden. **Recovery**: invoke blameless post-mortem norms explicitly; reframe findings in system terms.

## Example invocation

```
User: "We have a race condition in our billing reconciliation job.
      About 1 in 5000 invoices is double-counted. It began after Tuesday's deploy."

Row 4 keeps the requested result: stop duplicate billing reconciliation, with
the original concurrency reproduction passing after the fix. Reuse the
discriminating staging reproduction and relevant deploy evidence; do not add
research just to generate extra hypotheses.

For the Row 4 pinned Research gate, the orchestrator records the Research NOTE;
an independent artifact-reviewer returns C4 SUFFICIENT and pins its body hash. The
main session verifies the pin is fresh before Plan. If full RIPER is requested
or required, the Plan RFC passes independent fitness review, receives human
approval, and is active before code dispatch. Execute fixes the demonstrated
cause and adds/checks the regression. Required independent review gates follow.
Create an ADR, post-mortem, or additional NOTE only when the architecture,
incident policy, user request, or an observed prerequisite requires it; do not
make them default deliverables.
```

## References

- `../routing-map.md` — table row #4
- RIPER-5: https://github.com/johnpeterman72/CursorRIPER
- 5 Whys: https://en.wikipedia.org/wiki/Five_whys
- Blameless post-mortem: https://www.etsy.com/codeascraft/blameless-postmortems/
- This repo's CLAUDE.md — Sprint Z6 (BMAD adversarial findings)

# New feature in existing service

## When this applies

There is a healthy existing service (not legacy) and the user wants to add
a feature inside it. Triggers include "add a feature", "build a new
endpoint", "новая фича", "добавить функционал". If the feature crosses ≥3
modules or implies a new bounded context, route to ADR decision (section
07) first to ratify the architectural impact, then come back here.

## Methodology chain

1. **Primary**: SPARC — Specification → Pseudocode → Architecture → Refinement → Completion. Right-sized for a feature scope; no full ADR-bath needed unless ≥3 modules.
2. **Secondary**: Hexagonal Architecture (Ports & Adapters) — keeps the feature port-shaped so it composes into the existing service without leaking.
3. **Tertiary**: Jobs-To-Be-Done (JTBD) framing in the PRD — forces the feature description into outcome language ("the user hires this feature for X"), not implementation language.

## Optional preflight (separate from SPARC)

`brief-intake` (Profile A) may be dispatched before SPARC when the request needs clarification into a Brief NOTE. This is a separate, optional preflight, not a SPARC phase or gate; it does not replace Precondition C1 or any independent review.

## Dispatch sequence — RFC-016 / `/sparc`

Recommend `/sparc`. The main session dispatches each phase and independent gate once per attempt. A child `sparc-orchestrator` returns the next actionable handoff unless explicitly assigned sole dispatch for that scope with confirmed nested dispatch in this session. Reconcile in-flight work before changing owners. Preserve assigned artifact creation and claim/release rights.

Start with an active existing system and parent. Respect the approved phase selection; “run all” covers phase execution only. A failed gate blocks advancement. Only the main session activates after the required gates and explicit activation consent, then verifies active status.

| Phase | Deliverable and independent checks |
|---|---|
| Specification | `specification` authors the PRD/SPEC. `artifact-reviewer` or `architect-reviewer` verifies it. Require active input before advancing. |
| Pseudocode | `pseudocode` writes only local algorithm notes. Carry the exact notes and digest to Architecture; only MICRO may omit this phase. |
| Architecture | `adr-architect` records required decisions; `architecture` authors the RFC. `architect-reviewer` checks RFC fitness and records `## Pseudocode-absorption` when P ran. Add `system-dev` for SYSTEM. No source or test dispatch before the RFC is active. |
| Refinement | `coder` and `refinement` implement and test, or use `/tdd` for enforced test immutability. Require a non-empty source diff and independent PASS from `tester`, then `code-reviewer`, in separate contexts. |
| Completion | `evidence-recorder` records terminal EVIDENCE with reviewer identities, verdicts and acceptance coverage. |

## Evidence requirements

Retain the phase evidence above and applicable outer gates. For Standard+, include FPF ADI with at least three hypotheses (including doing nothing) and adversarial review under ADR-013, including its documented honest-zero path. For ≥3 modules include the architectural ADR and C4 L1+L2 diagrams.

## Failure modes

1. **The PRD is written in implementation language** ("add a `/users/notify` endpoint with POST + JWT auth") **instead of JTBD outcome language** ("notify users when X happens so they can Y"). The team builds the endpoint; the user need is met in a clumsier way than necessary. **Recovery**: rewrite PRD Goals section with JTBD; re-run `artifact-reviewer`.
2. **The architecture phase is skipped because "it's a small feature".** Coder lands code that breaks the hexagonal boundary; existing tests pass but the codebase now has a worse layering. **Recovery**: dispatch `architecture` retroactively, identify the boundary violations, refactor in a follow-up PRD.
3. **No tester EVID because "the existing tests pass".** Means the feature is untested; coverage drops silently. **Recovery**: have `refinement`/`coder` add tests under the active RFC, then dispatch `tester` to run them and report the coverage delta; tester is the independent verifier, not the test author.
4. **Feature crosses ≥3 modules but no ADR is filed.** Sprint Z9 rule violated; the architecture gate flags CONCERNS. **Recovery**: dispatch `adr-architect`; reuse a suitable native C4 delivery or obtain one via `structurizr-c4:structurizr-architect` under the [canonical contract](../../../../structurizr-c4/skills/structurizr-c4/references/forgeplan.md), then obtain fresh independent architectural review before advancing.

## Example invocation

```
User: "Add a webhook-replay feature to our existing billing service.
      Admins should be able to re-fire a failed Stripe webhook from
      the dashboard."

Smith: Context=feature (row 3). Methodology=SPARC + Hexagonal.
       Dispatch:
       Optional preflight: brief-intake → Brief NOTE (support team,
       not end customer; non-goal: bulk replay).

       SPARC (main dispatch owner; RFC-016):
       1. specification → PRD-NNN (JTBD outcome, requirements, acceptance criteria)
       2. artifact-reviewer → independent Validate-spec EVID (PASS); main session verifies authorized activation
       3. pseudocode → algorithm notes + digest (non-freezable)
       4. adr-architect (if a decision is needed) → ADR; architecture → RFC-NNN
       5. architect-reviewer → independent RFC-fitness + Pseudocode-absorption EVID (PASS);
          main session verifies authorized RFC activation
       6. coder then refinement → implementation and tests (or /tdd if test-critical)
       7. tester → independent Refine EVID (PASS)
       8. code-reviewer → independent diff-review EVID (PASS)
       9. evidence-recorder → terminal Completion EVID (C6); main orchestrator handles activation

       Evidence required: active parent + PRD/SPEC + Validate-spec EVID + pseudocode
       notes/absorption (unless MICRO) + active RFC + RFC-fitness EVID + non-empty
       implementation diff + tester EVID + code-reviewer EVID + Completion EVID.
       Methodology refs: SPARC  https://github.com/ruvnet/sparc
                         Hexagonal Architecture (Cockburn 2005)
                         JTBD   https://hbr.org/2016/09/know-your-customers-jobs-to-be-done
```

## References

- `../routing-map.md` — table row #3
- SPARC: https://github.com/ruvnet/sparc
- Hexagonal Architecture: https://alistair.cockburn.us/hexagonal-architecture/
- JTBD: https://hbr.org/2016/09/know-your-customers-jobs-to-be-done
- This repo's CLAUDE.md — Sprint Z9 (C4 trigger ≥3 modules)

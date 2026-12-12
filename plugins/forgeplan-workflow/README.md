[English](README.md) | [Русский](README-RU.md)

# forgeplan-workflow

> From idea to production through structured artifacts. Route -> Shape -> Build -> Evidence -> Activate.

A Claude Code plugin that provides structured engineering workflow automation for [forgeplan](https://github.com/ForgePlan/forgeplan) users.

> **Note:** Requires **forgeplan CLI** -- private ForgePlan application, access through project admin. After receiving the binary: place it in PATH and run `forgeplan init -y` in your project.
>
> **Tip:** Works great with the global `/forge` skill for quick methodology reference. This plugin adds automation (commands, hooks, agent) on top of it.

## Quick Start

```bash
/plugin install forgeplan-workflow@ForgePlan-marketplace
```

## Usage

### `/forge-cycle` -- Full Engineering Cycle

```
> /forge-cycle

Step 1: Health check and confirm workspace

Step 2: Task and route
  > "Add PDF export for artifacts"
  forgeplan route --level 0 -> Tactical (default risk signal, not a scope verdict)
  After confirming this is a Standard feature, proceed with the PRD path

Step 3: Shape
  Create PRD; fill MUST sections, validate, and run required ADI
  Record ADI EVIDENCE linked to PRD with `informs`

Step 4: Pre-Build gate
  Run applicable gate; stop and resolve failures before Build

Step 5: Build and verify
  Implement against the PRD; run relevant tests

Step 6: Independent reviews
  Run required Profile B artifact review and independent code/security/architecture/test reviews;
  resolve findings before proceeding

Step 7: Implementation evidence
  Record actual implementation EVIDENCE linked to the PRD

Step 8: Guardian and activation
  Guardian reads the full linked chain and returns PASS; separately obtain user approval,
  activate guardian EVIDENCE without force, and verify it is active
  Run rooted target review; activate the PRD only after review PASS and explicit approval

Step 9: Commit
  Follow the executor contract for authorization and remaining cycle stages
```

If Guardian returns `CONCERNS`, pause activation. Identify the missing evidence, manual check or correction. Repeat the affected review only when its inputs change. `BLOCKER` stops the cycle.

**See also**: [Process Reference (EN)](../../docs/process-from-idea-to-delivery-EN.md) / [(RU)](../../docs/process-from-idea-to-delivery-RU.md) — how `/forge-cycle` integrates into the complete idea-to-delivery workflow with methodology routing and adversarial review.

## What's Included

| Type | Name | Description |
|------|------|-------------|
| Command | `/forge-cycle` | Full engineering cycle: health check, route, shape, build, evidence, activate, commit |
| Command | `/forge-audit` | Multi-expert code audit: logic, architecture, security, tests, performance, docs |
| Agent | `forge-advisor` | Background advisor: suggests routing, evidence, and health checks (non-blocking) |
| Hook | Safety hook | Blocks dangerous Bash commands (force push, hard reset, rm -rf /, DROP TABLE) |
| Hook | PRD check | Warns when editing code without an active PRD |
| KB | `forgeplan-methodology` | Agentic RAG skill covering the full forgeplan methodology |

## Methodology KB Sections

| Section | Content |
|---------|---------|
| Workflow | Route -> Shape -> Build -> Evidence -> Activate pipeline |
| Artifacts | PRD, RFC, ADR, Evidence -- types and templates |
| Depth | Tactical / Standard / Deep / Critical calibration |
| R_eff | Evidence scoring and quality gates |
| Memory | Cross-session memory via CLAUDE.md and Hindsight |

### Hint Protocol

CLI/MCP outputs can suggest next steps with `Next:`, `Or:`, `Wait:`, `Done.`, or `Fix:`. Hints
are proposals, not commands: verify workspace, target, arguments, role, consent, and workflow
gates; never force-release or activate early based on a hint. `Done.` ends only the operation
described. JSON uses `_next_action`, except `list --json` and `tree --json`, whose hints are on
stderr. See `skills/forgeplan-methodology/sections/06-output-hints/agent-protocol.md`.

## License

MIT

---
name: report
description: "Generate a structured report for the recent work — pick template (build/audit/decision/incident/migration), apply forge-report skill conventions, output scannable summary with TL;DR, what's done, not-done, reversibility, drift risks, and next steps."
---

# /report — Structured Summary of Recent Work

You are generating a **structured report** for the user about recent multi-step work in this conversation.

## Step 1 — Load the forge-report skill

Read `${CLAUDE_PLUGIN_ROOT}/skills/forge-report/SKILL.md` from this plugin's installation. If the host does not expand the plugin path, load `dev-toolkit:forge-report` through the host's skill loader and use the skill location it reports.

Resolve every resource in Steps 3–5 relative to the directory containing that `SKILL.md`, not the current project. If the installed skill or a required resource cannot be opened, say what is missing and give a brief prose summary instead of claiming to use the template.

## Step 2 — Pick the right template

Scan the conversation for the dominant task type. Use this decision tree:

1. **Created/built something new** (PR, files, feature, plugin) → `build-summary`
2. **Reviewed/audited existing code** (security, architecture, quality) → `audit-summary`
3. **Made a product/architecture decision** (chose between alternatives, recorded ADR) → `decision-summary`
4. **Debugged or fixed an incident** (broken pipeline, prod issue, mysterious bug) → `incident-summary`
5. **Refactored or migrated** (framework upgrade, restructure, schema change) → `migration-summary`

If multiple apply, pick the one whose **next step** is most actionable for the user.

If none apply (just Q&A, explanation, single edit) — say so:
> "Recent work doesn't meet structured-report criteria. Here's a brief summary instead: ..."

## Step 3 — Read the template + required sections

For the chosen template:
- `sections/01-templates/<template>.md` — type-specific structure
- `sections/02-required-sections/_index.md` — read the required-section guides listed there
- `sections/00-anchors/_index.md` — read the status-icon, TL;DR, and confidence conventions listed there

## Step 4 — Generate the report

Apply the selected template and the router's conventions. Use the plain-prose TL;DR, required sections, section icons, and confidence labels defined by the installed skill. Include cycle metadata from observed facts only.

## Step 5 — Self-check against anti-patterns

Before sending, scan the report against:
- `sections/03-anti-patterns/wall-of-text.md` — break prose into structure
- `sections/03-anti-patterns/over-reporting.md` — if task was tiny, downscale to inline summary
- `sections/03-anti-patterns/duplicate-info.md` — collapse repeated facts

## Step 6 — Output

Send the report. Don't add "Here's your report:" preamble — the structure is self-evident.

## Notes

- This command is **explicit** — user invoked `/report`, so always generate (don't skip even if task was small; user asked).
- For automatic generation (without explicit `/report`), the global CLAUDE.md rule decides — see `~/.claude/CLAUDE.md` "Structured Reports" section.
- If the conversation has no multi-step work to report on, say so honestly — do not fabricate content.

# Applying AI to Vulnerability Triage

Assisted development of a vulnerability-triage tool with collaborator Sneh Bavara.

## Summary

I extended the triage tool with duplicate checks and stricter false-positive filtering. No vulnerabilities found. The surrounding work is source-to-sink reasoning, evidence capture, and false-positive filtering so a reviewer can see why a candidate was dropped.

## The problem

Automated security analysis can produce many plausible patterns and very few reportable issues. The scarce resource is expert review time. A useful AI-assisted process must therefore be good at ruling weak candidates out, preserving evidence, and showing why any surviving hypothesis deserves deeper human attention.

## My contribution

- Refined the analysis workflow around attacker control, trust boundaries, sensitive sinks, intended behavior, and realistic impact.
- Added a repeatable candidate lifecycle from broad survey through trace, filtering, validation, and human review.
- Applied duplicate and known-issue checks before promoting a lead.
- Used negative controls and local proof harnesses where authorized to challenge the workflow's own conclusions.
- Recorded clean outcomes and calibration lessons instead of treating a non-finding as failed work.
- Designed a separate AI red-team workflow with authorization, reproducibility, baseline, negative-control, and pre-submission gates. That track remains a design and plan, not a shipped implementation claim.

## Method

1. Survey broadly for code paths where untrusted input may reach a sensitive operation.
2. Require an explicit source-to-sink trace and realistic attacker model.
3. Check intended behavior, documentation, advisories, historical fixes, and likely duplicates.
4. Try to disprove the candidate with guards, negative controls, and evidence-backed tests.
5. Promote only the small set that survives human review and the applicable disclosure rules.

The AI helps allocate expert attention. It does not replace final security judgment.

## Honest outcome

The work produced a calibrated operating process and documented both candidate hypotheses and clean outcomes. No vulnerabilities found.

Specific targets, vulnerability mechanisms, reproduction steps, raw proof material, and disclosure correspondence are intentionally withheld.

## Skills demonstrated

- AI workflow design and evaluation
- Source-to-sink security analysis
- False-positive calibration and negative testing
- Evidence ledgers and technical writing
- Duplicate awareness and research prioritization
- Responsible-disclosure hygiene

This work applies only to authorized programs and systems with explicit testing permission.

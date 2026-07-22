# Applying AI to Vulnerability Triage at Scale

*An AI-engineering case study in automated security research*

## Summary

I extended an AI-assisted vulnerability-research pipeline and applied it to triage open-source software at scale. The base tooling was built by a collaborator; my contribution was improving and operationalizing it — hardening its methodology, tightening its signal-to-noise behavior, and running it as a repeatable triage process across a broad set of widely-used open-source projects. The work surfaced multiple candidate vulnerabilities, which are currently in coordinated disclosure and pending maintainer review. No findings are confirmed, credited, or assigned identifiers at this time; this writeup describes the engineering, not any specific issue.

## 1. The problem

Vulnerability triage does not scale well. The traditional pipeline — read a codebase, model its trust boundaries, trace untrusted input toward dangerous operations, and decide whether a given pattern is actually exploitable — is slow, manual, and expert-bound. The bottleneck is rarely raw analysis capacity; it's **prioritization**. An auditor can only deeply review a handful of code paths per day, and most of that effort is spent ruling candidates *out*. Across a large corpus of open-source projects, the number of plausible-but-ultimately-benign patterns vastly exceeds the number of real, reportable issues.

The practical consequence is that high-value bugs hide in the long tail of projects and code paths that no human has had time to review carefully — while reviewers who *do* engage often drown in low-signal candidates. The expensive, scarce resource is expert attention. The interesting engineering question is whether AI can be used to **spend that attention well** — to push the slow, judgment-heavy filtering earlier and cheaper in the pipeline.

## 2. My contribution

I did not build the base tool from scratch — a collaborator did. My role was to **improve it and apply it as a working triage system** against open-source software at scale. Concretely, my contributions fell into three areas:

- **Methodology hardening.** I refined the analysis workflow the tool uses to reason about code — sharpening how it identifies trust boundaries, how it traces untrusted input toward sensitive operations, and how it distinguishes an exploitable path from a merely suspicious one. The goal was to make the AI's reasoning follow the same disciplined source-to-sink structure a strong human auditor would, rather than pattern-matching on surface features.

- **Signal-to-noise engineering.** The dominant failure mode of automated security tooling is false positives, which destroy reviewer trust and waste the very expert time the tool is meant to conserve. I invested heavily in **calibration**: adding validation gates that a candidate must survive before it's ever surfaced, building in duplicate-awareness so previously-known issues are filtered out, and tuning the system to favor a small number of high-confidence leads over a large volume of speculative ones. The operating principle was that a confidently-wrong finding is more costly than a missed one.

- **Operationalization at scale.** I turned the tool from a single-shot analyzer into a repeatable triage process I could run across many projects — with consistent evidence capture, a clear candidate lifecycle (surfaced → under analysis → filtered → validated), and a disciplined hand-off into responsible disclosure for anything that survived.

## 3. High-level methodology

*(Conceptual only — described at the level of how AI assists prioritization, not how any specific issue is found or exploited.)*

The system treats triage as a **funnel that progressively spends more analysis on fewer candidates**:

1. **Broad, cheap survey.** AI is used first as a wide net — reading across far more code than a human reviewer could, and flagging regions where untrusted input appears to reach sensitive operations. Recall matters more than precision at this stage; the aim is coverage.

2. **Structured reasoning on each candidate.** Promising regions are escalated to deeper, more expensive analysis. Here the AI is steered to reason explicitly about the security question — *who controls this input, what boundary does it cross, what could it reach, and under what realistic conditions* — rather than to assert a verdict. Forcing the model to articulate a concrete chain of reasoning is what makes its output reviewable.

3. **Adversarial self-filtering.** Most candidates are eliminated here, deliberately. The system is biased toward disproving its own leads: a candidate must pass explicit validation checks — realistic attacker model, genuine security-boundary crossing, not intended behavior, not a known/duplicate issue — before it advances. This is where AI buys the most leverage, because it automates the *ruling-out* work that consumes the bulk of human triage time.

4. **Human-reviewable evidence.** Only the survivors are promoted, each accompanied by the structured reasoning that justified it. A human makes the final call before anything moves toward disclosure.

The throughline: AI is used to **reallocate expert attention**, not to replace expert judgment. The machine does the broad reading and the ruthless first-pass filtering; the human spends their scarce time only on candidates that have already survived a skeptical, automated gauntlet.

## 4. Results

The pipeline surfaced **multiple candidate vulnerabilities** across widely-used open-source software. These are currently **in coordinated disclosure and pending review** by the relevant maintainers.

To be precise about status, and to avoid overstating outcomes:

- The findings are **candidates pending review** — not confirmed, not yet validated by maintainers.
- **No CVEs, credits, bounties, or other recognition have been received** for this work to date.
- Targets are described **only in general terms** here, and specific issues are withheld, in keeping with responsible-disclosure norms while review is ongoing.

The result I'm comfortable claiming is an **engineering** one: a working, calibrated triage process that converts broad automated analysis into a small number of human-reviewable, responsibly-disclosed leads — with the noise filtered out before a human spends time on it.

## 5. What this demonstrates

- **Applying AI to a genuinely hard real-world problem.** Vulnerability triage is open-ended, judgment-heavy, and unforgiving of false positives — exactly the kind of task where naïve automation fails. Getting useful signal out of it required treating the AI as a reasoning component inside a disciplined pipeline, not as an oracle.

- **AI-engineering judgment, not just usage.** The hard part wasn't running a model — it was the surrounding system: calibration against false positives, validation gates, duplicate-awareness, and an evidence trail that makes machine output trustworthy enough to act on. That's the difference between a demo and a process that survives contact with real codebases.

- **Defensive security depth.** Doing this credibly required real security fundamentals — trust-boundary analysis, attacker modeling, source-to-sink reasoning, and the discipline of responsible disclosure. The AI engineering and the security expertise reinforced each other; neither alone would have produced reviewable results.

- **Responsible operation.** The work was conducted within program scope and disclosed coordinately, with a deliberate bias toward *not* reporting when confidence was low — reflecting the reality that, in security, a wrong claim is more expensive than a missed one.

---

*Specific targets, vulnerability details, and reproduction information are intentionally omitted. Findings are pending coordinated review; this document describes the engineering approach and is not a disclosure of any individual issue.*

# Business Systems and Technical Operations at Harborcoat

## Role

**Inside Sales Lead | Business Systems & Technical Operations**

I lead inside sales while owning the technical administration and integration of Harborcoat's internal sales, accounting, and workplace systems. My work spans enterprise migration, web engineering, internal tools, data quality, access and vendor coordination, and governed automation.

This public case study is intentionally sanitized. It does not include customer, contact, campaign, partner, financial, credential, or proprietary operating data.

## The systems layer

The work connects three related surfaces:

1. A Salesforce-to-ConnectWise PSA migration and its QuickBooks Online integration controls.
2. A public Next.js and Netlify website for service education, resources, forms, and inbound requests.
3. A separately packaged internal operations Hub for evidence-backed research, workflow state, draft review, and human follow-up.

Each surface has a clear source-of-truth and authority boundary. The public site cannot depend on private operating records. The Hub is not the CRM. AI drafting cannot send a message. Future CRM writes remain gated behind identity reconciliation, explicit logging, and reviewed canaries.

## Public website engineering

The public application includes structured content, responsive and accessibility-oriented UI, forms, attribution, event-registration support, machine-readable discovery surfaces, and deployment-aware security and cache controls.

Forms are treated as the beginning of a reviewable process rather than a promise of automatic action. The implementation validates input, handles failure explicitly, captures controlled context, and preserves human ownership of high-intent requests.

## Internal Hub engineering

The Hub organizes reviewed facts, source provenance, freshness, workflow signals, interactions, reusable target lists, campaign eligibility, and draft state. Its controls include:

- Human approval and manual-send behavior
- Suppression and do-not-contact checks
- Customer-safe evidence selection
- Structured model-output validation and deterministic fallback
- Merge-preserving updates so background refreshes do not erase human triage
- Stable identifiers, append-oriented interactions, and optimistic concurrency
- Match-before-create and command-ledger requirements for any future CRM integration

The Hub neither auto-sends outreach nor performs automatic CRM writes.

## What this demonstrates

- Technical ownership across sales, accounting, and workplace systems
- Next.js/TypeScript web and internal-tool engineering
- Migration, reconciliation, and integration control design
- Human-in-the-loop AI and workflow automation
- Evidence provenance, freshness, suppression, and state reliability
- Inside-sales operations connected to accountable technical systems

Git and source evidence support the implementation and control design. This page does not claim current deployment, adoption, conversion, message delivery, CRM writes, pipeline, revenue, uptime, or other production metrics.

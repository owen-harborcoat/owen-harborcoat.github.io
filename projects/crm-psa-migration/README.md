# CRM to PSA Migration with Integrated Accounting

## Role and status

**Inside Sales Lead | Business Systems & Technical Operations**

I am the internal migration lead and integration owner for a cybersecurity-focused technology reseller moving from Salesforce to ConnectWise PSA, with ConnectWise CPQ and a supported QuickBooks Online integration path.

The engagement is in progress. This case study does not claim a completed import, cutover, production tax automation, integrated payments, broad API writes, or source-system decommission.

## Why this became a reconciliation project

The source CRM was not a complete picture of the customer base. I reconciled CRM records against accounting-backed revenue history and found that a CRM-only export would omit a substantial share of real customers.

That changed the migration strategy from a simple export/import into a controlled union of CRM and accounting evidence. It also led to a conservative decision not to carry stale pipeline records forward without human review.

## Work completed

- Audited source CRM data and the target platform's relevant configuration surface.
- Reconciled company and opportunity records against accounting history and quarantined duplicate, orphaned, malformed, and self-referential records.
- Prepared and quality-checked a tax and billing-ready consultant handoff file.
- Reconstructed renewal information from invoice history and helped establish agreement templates and a 40-day renewal-notice workflow.
- Reviewed the finance foundation across QuickBooks Online, the supported sync connector, GL mapping, and controlled invoice tests.
- Built read-only Python tooling for authentication checks, paginated CRM discovery, and configuration snapshots.
- Completed tightly scoped operational canaries under explicit authorization while keeping broad automation blocked.

## Current controls

The migration is intentionally staged:

1. Clean and map the source data.
2. Capture a pre-import baseline.
3. Let the platform consultant execute the GUI configuration and data load.
4. Capture a post-import baseline.
5. Reconcile reviewed source rows to returned system identifiers.
6. Freeze configuration before considering limited write automation.

Production tax and invoice automation remain gated on accountant approval, complete address data, exact mapping, configuration correction, and a reconciled canary. Integrated payments remain vendor-onboarding dependent.

## API safety

The discovery tooling uses read-only endpoints, approved-host and HTTPS checks, route allowlists, pagination, bounded retry behavior, integrity checks, and value-redacted summaries. Raw exports remain private and are not part of this portfolio.

Any future write path requires named identity, separate least-privilege access, durable command logging, exact match-before-create behavior, and a small reviewed canary.

## What this demonstrates

- Business-systems administration across CRM, PSA, accounting, quoting, and workplace operations
- Data reconciliation and migration control design
- Vendor and consultant coordination
- Least-privilege API integration
- Renewal and quote-to-cash workflow design
- Financial and operational judgment
- Technical documentation and durable knowledge operations

Customer identities, contacts, amounts, margins, supplier terms, credentials, and internal operating records are omitted by design.

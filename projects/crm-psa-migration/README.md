# CRM to PSA Migration with Integrated Accounting

## Role and status

**Business Systems Engineer, Lead Developer (Internal Tooling)** at Harborcoat, Jun 2024 - Present. The role includes part-time sales and account work.

The Salesforce to ConnectWise PSA migration is complete. About 270 companies, 340 contacts, and 400 rows were cleaned and mapped for import. The team now runs on ConnectWise.

This page omits customer identities, contacts, amounts, margins, supplier terms, credentials, and internal operating records.

## What shipped

- Migrated the CRM from Salesforce to ConnectWise PSA.
- Wrote read-only Python tooling that snapshots 7 CRM endpoint areas.
- Reconciled CRM history against QuickBooks Online revenue and chose a conservative opportunity carry-over.
- Set up a 40-day renewal-notice workflow and agreement templates in ConnectWise, mapped GL accounts, and ran a controlled invoice-sync test with Wise-Sync.

## API safety

The snapshot tooling is read-only: HTTPS only, approved hosts and paths, bounded retries, redacted output, and credentials kept out of the repo. Raw exports stay private and are not part of this portfolio.

## What this demonstrates

- CRM, PSA, and accounting administration
- Data cleanup and field mapping
- Renewal workflow setup
- Least-privilege read-only API access

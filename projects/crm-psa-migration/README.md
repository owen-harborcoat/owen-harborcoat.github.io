# Case Study: CRM → PSA Platform Migration with Integrated Accounting

**Client profile:** A cybersecurity-focused value-added reseller (VAR)
**My role:** Inside Sales Operations & Development — migration lead and integration owner
**Status:** In progress
**Scope:** CRM migration (Salesforce → ConnectWise PSA), renewal-tracking design,
and QuickBooks Online finance integration

> This is a live engagement. Everything below is described in the present tense;
> nothing here claims a completed cutover or a final outcome.

---

## 1. Context & Problem

A small cybersecurity-focused VAR was running its commercial operation — quoting,
CRM, procurement, and distributor relationships — on a CRM that no longer fit how
the business actually worked. The CRM had drifted out of sync with reality: the
sales team had largely stopped maintaining the opportunity pipeline, the source of
truth for "who is actually a customer" had quietly migrated into the accounting
system, and the platform's renewal and quoting capabilities were never a strong
fit for a reseller's procurement-driven workflow.

The trigger for the migration was concrete: the existing CRM subscription is set
to expire, which forces a hard cutover deadline rather than an open-ended
"someday" project. The business chose to consolidate onto a Professional Services
Automation (PSA) platform — ConnectWise PSA, with its companion quoting (CPQ) and
a connector-based sync to QuickBooks Online — because it natively models the parts
of the business the old CRM handled poorly: distributor procurement, quote import
from distributor catalogs, subscription/renewal agreements, and invoice sync to
the accounting system.

A key scoping decision shaped the entire engagement: this is a **VAR-only build,
not a managed-services build.** PSA platforms are heavily marketed around
managed-service-provider (MSP) workflows — service desks, SLAs, ticketing,
time-and-expense. None of that applies here. A large part of the work was
deliberately *rejecting* the platform's default MSP-centric configuration and
keeping the build narrowly scoped to quoting, CRM, renewals, procurement, and
accounting sync.

---

## 2. Constraints

The migration is bounded by four hard constraints, each of which drove specific
design decisions:

**Data integrity — no silent customer loss.** The single most important
constraint: the migration cannot drop real, paying customers. This sounds obvious,
but it was the hardest constraint to satisfy, because the CRM's own records were an
unreliable picture of the customer base (see Approach). A naive "export the CRM,
import the CRM" migration would have looked clean and silently lost a large share
of the real book of business.

**Renewal tracking — currently nonexistent.** The business runs a set of live
subscription/renewal arrangements, and *nothing in the current system tracks them.*
There is no tickler, no renewal calendar, no early-warning window. Renewals were
being remembered by hand. A core requirement of the new platform is a reliable
~60-day renewal warning driven off structured agreement records.

**Finance integration — preserve history, fix readability.** The accounting system
(QuickBooks Online) is the de facto historical book of record and must stay
intact and accessible. At the same time, per-deal margin is effectively
*unreadable* in the current accounting structure (diagnosed in detail below), so
the integration design has to move margin tracking into the new platform without
disturbing the historical accounting books.

**Timeline — externally fixed.** Because the deadline is set by the old CRM's
contract expiration, the migration must complete by a target date comfortably
*ahead* of that expiration, with verification time built in before any
decommission. There is no option to slip past the hard date without losing access
to the source data.

---

## 3. Approach

### 3.1 Discovery & platform reconnaissance

Before configuring anything, I ran a **read-only reconnaissance pass** on both the
source and target systems so that no design decision was made blind:

- **Target platform inventory.** I catalogued the PSA's full configuration surface
  — well over a hundred setup tables — and tagged each for relevance. Only roughly
  a quarter of them are relevant to a VAR; the majority are MSP/service-desk
  constructs that we explicitly skip. This produced a focused build checklist
  instead of an open-ended "configure everything" effort, and it confirmed the
  target instance was effectively greenfield (only seed/test data present), so
  there was no risk of colliding with existing live configuration.
- **Licensing & module verification.** I confirmed which modules were actually
  licensed and accessible (CRM, Sales, Procurement, Finance) before committing the
  plan to depend on them — closing an open risk early rather than discovering a
  gap mid-build.
- **Source-system audit.** I inventoried and verified the CRM export — on the order
  of ~200 company records, ~250 contacts, and ~60 opportunities — and separately
  audited the live accounting books (catalog structure, sales-by-item, and the
  full profit-and-loss).

### 3.2 Data reconciliation & modeling — the core insight

The discovery work surfaced the finding that reshaped the whole migration:
**the CRM was not the source of truth for the customer base.** When I reconciled
the CRM's records against the accounting system's actual revenue history, a large
share of lifetime revenue — close to half — traced to customers that had **no
corresponding opportunity record in the CRM at all.** Several genuinely paying
customers existed only in the accounting system and would have been invisible to a
CRM-only export.

This converted the migration from a mechanical export/import into a
**reconciliation problem**: the new platform had to be seeded from the *union* of
CRM records and accounting-system records, not from the CRM alone. To make that
reconciliation trustworthy, I:

- **Built an explicit crosswalk** between CRM accounts/opportunities and
  accounting-system customers, classifying every revenue stream as VAR business
  (migrate), or non-VAR/pass-through (keep in accounting only, off the new
  platform).
- **Ran the reconciliation through an adversarial verification pass** — an
  independent re-derivation that reproduced the same coverage gap and the same
  duplicate clusters without seeing the first pass's conclusions, which gave high
  confidence the gap was real and not an analysis artifact.
- **Surfaced and quarantined the data-quality issues** a clean import depends on:
  duplicate company pairs that had to be merged *before* revenue matching, contacts
  with no parent company, a person record mis-filed as a company, the business's
  own record appearing as a customer, and blank/!malformed name fields.

I also made a deliberate **data-modeling decision about the pipeline**: rather than
importing the stale opportunity pipeline (the vast majority of open opportunities
were untouched for many months and past their own close dates), we migrate
**people and companies as clean reference data** and **rebuild the live pipeline
fresh** from a short human triage plus the known renewals. Migrating stale pipeline
data would have imported noise and seeded the new system with phantom revenue; one
batch of "won" records with no corresponding income was hard-filtered out for
exactly that reason.

### 3.3 Renewal-tracking design

Because nothing currently tracks renewals, I **reconstructed the renewal calendar
from accounting invoice history** — the only place the renewal cadence is actually
recorded. That produced a reviewable renewal schedule (live/recurring streams with
their cadence and next-renewal timing), which the team validates before it becomes
system configuration. The validated renewals then map onto the PSA's **Agreements**
construct, which provides the structured ~60-day renewal tickler the business has
never had. The same exercise flagged at-risk items immediately — renewals with no
current-year invoice on file, and one that had effectively lapsed — turning a
migration task into actionable revenue protection.

### 3.4 Chart-of-accounts mapping & finance integration design

The accounting integration required the most careful design, because the books
contained a result that *looks* like a problem but isn't:

- **Diagnosis before action.** On paper the trailing-twelve-month gross profit was
  slightly negative — which, for a markup reseller, should be impossible. Rather
  than "fixing" it, I traced it to its cause: cost of goods is booked in a few
  large lumps when inventory is purchased from distributors up front, while the
  matching resale revenue is recognized over the contract term or billed annually.
  The negative gross profit is a **period-matching timing artifact, not a mapping
  error and not a real loss.** Confirming this prevented a costly and unnecessary
  rework of the general ledger.
- **The real limitation.** The structural issue is that costs land in a **single
  cost-of-goods bucket**, so there is no way to tie a specific distributor purchase
  to the specific resale it funded. That makes **per-deal margin unreadable in the
  accounting GL** — which directly undercuts the requirement to preserve
  cost/price history for margin lookups.
- **The mapping decision.** Rather than restructure historical accounting, the
  design **moves margin out of the GL and into the PSA**, where item-level
  cost/price and purchase-order-to-sale linkage make margin readable per item and
  per deal. The accounting system **remains the historical book of record**
  (all prior invoices stay accessible), and the new platform becomes the
  go-forward system for margin. A clean product catalog is built fresh in the PSA
  from the *active* set of items (a focused set of live SKUs across a handful of
  vendor families), not the full historical item list, the majority of which was
  duplicate, deleted, or never-sold. An open option preserved for the accountant is
  splitting cost-of-goods into sub-accounts by distributor to give the go-forward
  books the per-vendor granularity the single bucket lacks.
- **Tax-treatment constraint carried into the mapping.** A specific
  jurisdiction's SaaS tax rules require that line items be classified as
  service/SaaS rather than as tangible product. This rule is baked into both the
  catalog item types and the invoice/tax-code configuration, so the new system
  doesn't reintroduce a mis-taxation error the business had already been bitten by
  once.

### 3.5 Connector & API architecture

The integration architecture follows a strict **sequencing principle** to keep risk
out of a live financial system:

1. **Configuration and migration first, in the GUI.** Setup tables, roles, catalog,
   vendor records, agreement types, and the data migration itself are not
   API-drivable and are done first.
2. **A read-only API layer in parallel.** I stood up the access scaffolding for the
   platform's REST API — an API service account with an inquiry-only security role
   and a scoped key pair — specifically to *read* companies, contacts,
   opportunities, products, and purchase orders and learn the data model with
   **zero write risk** against configuration that is still changing.
3. **Write operations only after configuration freeze.** Quote and purchase-order
   automation is deliberately deferred until the configuration is finalized, so no
   automation is ever built against a moving target.

On the **accounting connector**, the design relies on a dedicated
QuickBooks-Online-to-PSA sync connector to move invoices and payments between the
two systems, with GL/geo mapping and invoice batching configured as part of the
finance setup — rather than building custom sync code where a supported connector
already exists. The same "use the native path first" principle governs the
**quoting/procurement connectors**: distributor catalogs that offer a native quote
import are wired directly into the CPQ tool (quote-number import to pull line
items), while non-integrated distributors use a saved Excel-import field-mapping
template per vendor. The goal throughout is that **quotes are never re-keyed by
hand** — they arrive by connector or structured import.

---

## 4. Execution & Current State

The engagement is mid-execution. Current state, honestly framed:

**Done / verified:**
- Source CRM export inventoried and verified; target platform reconnaissance and
  module licensing confirmed; build checklist scoped to VAR-relevant configuration.
- CRM-to-accounting **revenue reconciliation complete and independently verified**,
  including the crosswalk, the duplicate/clean-up list, and the migrate /
  keep-in-accounting-only classification.
- Field mappings (source CRM → target PSA) drafted and adversarially reviewed
  against the real export.
- Renewal schedule reconstructed from invoice history and circulated for team
  validation; at-risk renewals flagged for immediate action.
- Accounting-books audit complete, with the negative-gross-margin question
  diagnosed and the margin-tracking strategy decided.
- Read-only API access provisioned (service account, inquiry-only role, key pair).

**In progress / pending:**
- Platform GUI configuration is underway as a consultant-led buildout across a
  scheduled series of working sessions (CRM setup tables, agreements, finance/QBO
  sync, procurement, and quoting connectors).
- The actual data load is staged but not yet executed. Duplicate/company-less
  contact cleanup and structural QA are complete; the cleaned consultant file is
  with Sarah for review while the CRM setup tables that gate import are finalized.
- The accounting connector and distributor quoting integrations are scheduled for
  their respective configuration sessions.
- The developer-platform dependency cleared 2026-07-15: a private Manage clientId
  was created and stored locally, and the staged read-only smoke test passed both
  authentication and Companies/CRM access. API discovery can now proceed in
  parallel with configuration and migration.

**Not started (by design, gated):**
- Write-operation automation (quote/PO creation) remains intentionally blocked
  until configuration freeze.
- Source CRM decommission, which happens only after the migrated data is
  spot-checked and verified against the deadline.

---

## 5. What It Demonstrates

This engagement is a representative example of owning a complex, multi-system
integration end to end — not just executing a tool migration, but defining what the
migration actually needed to be:

- **Reframing the problem from the data up.** The defining decision — that the CRM
  was *not* the source of truth and the migration had to reconcile CRM against
  accounting — came from auditing the real data, not from the project brief. That
  single insight is the difference between a clean-looking migration and one that
  silently loses half the customer base.
- **Verification built into the method.** Critical findings (the revenue-coverage
  gap, the duplicate clusters, the field mappings) were re-derived through
  independent adversarial passes rather than trusted on the first result — the
  habit that keeps a high-stakes, irreversible migration honest.
- **Financial fluency, not just data movement.** Diagnosing a scary-looking
  negative gross margin as a benign timing artifact — and choosing *not* to rework
  the general ledger because of it — required reading the books like an operator,
  and it prevented a large, unnecessary, and risky piece of work.
- **Architectural discipline.** A strict sequence (GUI config → read-only API →
  write operations only after freeze), least-privilege API access, and a
  "native connector before custom code" bias keep risk away from live financial
  systems while still moving fast.
- **Scope judgment.** Continuously rejecting the platform's default
  managed-services configuration to keep a VAR build lean is, in practice, as much
  work as the configuration itself — and it is what keeps the result usable.

---

*Prepared as a sanitized portfolio case study. Client, customer, distributor, and
individual names; internal identifiers; and specific financial figures have been
omitted by design.*

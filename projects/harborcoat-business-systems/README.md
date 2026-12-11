# Business Systems and Technical Operations at Harborcoat

## Role

**Business Systems Engineer, Lead Developer (Internal Tooling)**, Jun 2024 - Present, remote.

The role includes part-time sales and account work (inside sales for the Mountain West) and administration of the CRM, accounting, and workspace tools.

This page is sanitized. It does not include customer, contact, campaign, partner, financial, credential, or operating records.

## Company website

Next.js 16, React 19, Tailwind 4, Netlify: 27 pages, 12 API route handlers, and 2 Netlify Functions for webinar and workshop registration, plus newsletter email flows on Resend.

Security headers on the site: HSTS preload, a strict CSP with frame-ancestors none, X-Frame-Options DENY, nosniff, Referrer-Policy, and Permissions-Policy. The password-gated team area uses HMAC-SHA-256 signed session cookies. Forms use honeypot spam traps.

Wrote 151 of 168 commits on main from Feb to Dec 2026.

## Internal Hub

The Hub is for public-sector RFP triage and sales outreach (Next.js, Netlify Blobs): 16 pages, 7 route handlers, 7 server-action files, with Resend and Calendly integrations. Exa enrichment and LLM outreach drafts must pass a schema check and cite evidence IDs. Drafts are for human review only. Nothing is sent or written to the CRM automatically.

## CRM migration

Read-only Python tooling snapshots 7 CRM endpoint areas for the Salesforce to ConnectWise PSA migration, which is complete (about 270 companies, 340 contacts). Detail is in [crm-psa-migration](../crm-psa-migration/README.md).

## What this demonstrates

- Internal tooling across the public site and the sales Hub
- Human review before any outreach draft is used
- CRM migration and accounting reconciliation
- Signed sessions and security headers

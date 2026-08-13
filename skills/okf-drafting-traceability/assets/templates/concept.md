---
type: Procedure
okf_version: "0.2"
profile_version: "2.0.0"
concept_id: concept:order-authorization-workflow
title: Order authorization workflow
description: Current implemented authorization sequence for card-not-present checkout.
resource: https://git.example.com/payments-core
tags: [payments, authorization, partner-api]
generated: { by: okf-drafting-traceability/1.0, at: "2026-07-17T00:00:00Z" }
status: draft
review_status: needs_review
stale_after: "2027-01-15"
review_due: "2027-01-15"
authority_scope: implemented_behavior
confidence: medium
owners: [team-payments-runtime]
reviewers: []
smes: [human:jane.doe]
product_scope: [payments-core, partner-api]
version_scope: { from_release: "2026.2" }
security_classification: internal
sources:
  - id: payments-core-9d0132f-com-acme-auth-authorizeorderservice-authorize
    resource: repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
    title: AuthorizeOrderService.authorize
    author: team:payments-runtime
  - id: partner-api-2026-06-01-paths-1orders-1authorize-post
    resource: spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post
    title: POST /orders/authorize
related_symbols:
  - repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
related_operations:
  - spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post
related_tests:
  - repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderServiceTest.rejectsIneligibleMerchant
related_models: []
citations:
  - claim_id: claim:auth-seq-001
    source_ref: repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
  - claim_id: claim:auth-contract-002
    source_ref: spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post
  - claim_id: claim:auth-eligibility-first-003
    source_ref: repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
    derived_from:
      - repo:payments-core@9d0132f#com.acme.auth.AuthorizeOrderService.authorize
      - spec:partner-api@2026-06-01#/paths/~1orders~1authorize/post
    confidence: medium
correction_history: []
generated_content: ai-assisted-reviewed
---

# Overview

This concept describes the currently implemented authorization path for partner-originated orders. It
implements [the partner API orders contract](/concepts/partner-api-orders), which the behavior below
must satisfy.

# Claims

- claim:auth-seq-001 — The service validates merchant eligibility before acquirer
  selection.[^payments-core-9d0132f-com-acme-auth-authorizeorderservice-authorize]
- claim:auth-contract-002 — The partner API exposes authorization as `POST
  /orders/authorize`.[^partner-api-2026-06-01-paths-1orders-1authorize-post]
- claim:auth-eligibility-first-003 — Because eligibility is validated before acquirer selection and the
  contract returns 403 for ineligible merchants, an ineligible merchant is rejected without reaching an
  acquirer. (derived — see `derived_from`; confidence:
  medium.)[^payments-core-9d0132f-com-acme-auth-authorizeorderservice-authorize]

# Open questions

- Retry policy for secondary acquirer fallback remains under review.

[^payments-core-9d0132f-com-acme-auth-authorizeorderservice-authorize]: AuthorizeOrderService.authorize
[^partner-api-2026-06-01-paths-1orders-1authorize-post]: POST /orders/authorize

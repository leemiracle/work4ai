<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · page 6 Billing & Subscriptions · fetched 2026-11-16 -->

# Billing & Subscriptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/service/plugins/billing/src/stripe/helpers/common_metadata_keys.rs](crates/service/plugins/billing/src/stripe/helpers/common_metadata_keys.rs)
- [crates/service/plugins/billing/src/stripe/helpers/enums/subscription_status_to_reusable_type.rs](crates/service/plugins/billing/src/stripe/helpers/enums/subscription_status_to_reusable_type.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_redirect_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_redirect_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs](crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_json_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_json_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_redirect_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/customer_portal/stripe_create_customer_portal_session_redirect_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/checkout_session/checkout_session_completed_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/checkout_session/checkout_session_completed_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_created_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_created_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_deleted_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_deleted_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_updated_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_updated_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer_subscription/common.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer_subscription/common.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_failed.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_failed.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_succeeded_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_payment_succeeded_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_updated_handler.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/invoice/invoice_updated_handler.rs)
- [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/stripe_webhook_error.rs](crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/stripe_webhook_error.rs)
- [crates/service/plugins/billing/src/stripe/traits/mod.rs](crates/service/plugins/billing/src/stripe/traits/mod.rs)
- [crates/service/web/storyteller_web/src/billing/internal_session_cache_purge_impl.rs](crates/service/web/storyteller_web/src/billing/internal_session_cache_purge_impl.rs)

</details>



This page provides a high-level overview of the billing and subscription subsystem within `artcraft-services`. The billing infrastructure integrates with Stripe to handle checkout sessions, customer portal redirections, subscription management, and asynchronous webhooks, while tracking user credits and spend analytics across both the Actix-web backend and the Nx/Vite frontend.

As a parent page, this document outlines the core architecture and connects the high-level workflows to their respective child pages. For deep technical details, implementation specifics, and endpoint lists, consult the child pages:
- **[Stripe Checkout & Webhooks](#6.1)**: Detailed coverage of billing plugin crates, checkout session creation (JSON and redirect flows), the customer portal, webhook event handlers, and the signup-with-checkout pipeline.
- **[Plans, Pricing UI & Spend Analytics](#6.2)**: Comprehensive guide to plan list configurations, subscription state libraries, pricing and credit modals, user spend summaries, and re-engagement scoring.

---

## 1. Billing Architecture & Stripe Integration Overview

The backend billing features are primarily housed within dedicated plugin crates under `crates/service/plugins/billing/` [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs:1-14](). These modules abstract Stripe's API contracts and bridge internal user tokens with Stripe customers, subscriptions, and checkout sessions.

When a user initiates a plan purchase or credit top-up, the service resolves internal product keys to Stripe product identifiers using lookup traits [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:42-48](). Metadata such as `user_token`, `username`, `email`, and `tolt_referral` are securely attached to Stripe checkout sessions and subscriptions to maintain traceability between external payments and internal user accounts [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:114-128]().

```mermaid
graph TD
  sub5[""ClientFrontendRequest""] -->|"/v1/billing/stripe/checkout/create_redirect"| sub1[""stripe_create_checkout_session_json_handler""]
  sub1 --> sub2[""stripe_create_checkout_session_shared""]
  sub2 -->|Lookup| sub3[""InternalProductToStripeLookup""]
  sub2 -->|Create Session| sub4[""stripe::Client""]
  sub4 -->|Stripe API| Stripe[""Stripe Checkout Service""]

  sub-wh[""Stripe Webhook""] -->|POST /v1/billing/stripe/webhook| sub6[""stripe_webhook_handler""]
  sub6 -->|Verify IP & Signature| sub7[""Webhook Event Handlers""]
  sub7 -->|Database Log| DB[""MySqlPool""]
```
*Figure 1: High-level architectural flow mapping external client requests and Stripe webhooks to backend handler routines.*

**Sources:**
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs:1-90`
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:33-147`
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs:36-141`

---

## 2. Stripe Checkout & Webhooks

The checkout and webhook subsystem handles the end-to-end financial transaction lifecycle. Users can trigger checkouts via JSON response endpoints returning a redirect URL (`stripe_create_checkout_session_json_handler`) or direct query redirect handlers (`stripe_create_checkout_session_redirect_handler`) [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs:35-90](), [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_redirect_handler.rs:25-57](). The shared logic for creating these sessions is encapsulated in `stripe_create_checkout_session_shared` [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:33-36](). This function handles product key lookups, user metadata retrieval, and constructs the Stripe `CreateCheckoutSession` object, including success and cancel URLs, and attaches relevant metadata like `METADATA_USER_TOKEN`, `METADATA_USERNAME`, `METADATA_EMAIL`, and `METADATA_TOLT_REFERRAL` [crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:114-128]().

Inbound webhooks are received by `stripe_webhook_handler`, which validates client IP addresses against Stripe's known ranges, verifies signatures using secret signing keys, and logs events idempotently to prevent duplicate processing [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs:44-110](). Once validated, events are dispatched to specific handlers such as `checkout_session_completed_handler`, `customer_created_handler`, and `invoice_updated_handler` [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs:125-141](). Each handler processes the specific Stripe event type and updates the internal system accordingly. For example, `customer_created_handler` extracts the `user_token` from metadata to link the Stripe customer to an internal user [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_created_handler.rs:13-17](). Errors during webhook processing are handled by `StripeWebhookError` [crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/stripe_webhook_error.rs:11-14]().

```mermaid
graph TD
    A[User Initiates Checkout] --> B{Is JSON or Redirect?}
    B -- JSON --> C["stripe_create_checkout_session_json_handler"]
    B -- Redirect --> D["stripe_create_checkout_session_redirect_handler"]
    C --> E["stripe_create_checkout_session_shared"]
    D --> E
    E --> F{Lookup Internal Product}
    F --> G["InternalProductToStripeLookup::lookup_stripe_product_from_internal_product_key"]
    G --> H{Lookup User Metadata}
    H --> I["InternalUserLookup::lookup_user_from_http_request"]
    I --> J{Check Existing Subscriptions}
    J -- No Existing --> K["CreateCheckoutSession (Stripe API)"]
    J -- Existing --> L["CreateCheckoutSessionError::UserAlreadyHasPlan"]
    K --> M["Stripe Checkout URL"]
    M --> N[User Redirected to Stripe]
    N --> O[Stripe Processes Payment]
    O --> P["Stripe Webhook Event"]
    P --> Q["stripe_webhook_handler"]
    Q --> R{Verify IP & Signature}
    R -- Valid --> S{Log Event Idempotently}
    S --> T["get_stripe_webhook_event_log_by_id"]
    T -- New Event --> U{Dispatch to Specific Handler}
    U -- "checkout.session.completed" --> V["checkout_session_completed_handler"]
    U -- "customer.created" --> W["customer_created_handler"]
    U -- "invoice.payment_succeeded" --> X["invoice_payment_succeeded_handler"]
    U -- Other Events --> Y["Other Webhook Handlers"]
    V --> Z[Update Internal State]
    W --> Z
    X --> Z
    Y --> Z
    Z --> AA["internal_session_cache_purge::best_effort_purge_session_cache"]
    AA --> BB[Session Cache Purged]
```
*Figure 2: Detailed flow of Stripe checkout session creation and webhook processing, showing key functions and data flows.*

For further details on checkout creation parameters, error management, customer portal integrations, and specific webhook event handlers, see **[Stripe Checkout & Webhooks](#6.1)**.

**Sources:**
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_json_handler.rs:36-90`
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_redirect_handler.rs:25-57`
- `crates/service/plugins/billing/src/stripe/http_endpoints/checkout/create/stripe_create_checkout_session_shared.rs:33-147`
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/stripe_webhook_handler.rs:36-141`
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/customer/customer_created_handler.rs:8-26`
- `crates/service/plugins/billing/src/stripe/http_endpoints/webhook/webhook_event_handlers/stripe_webhook_error.rs:11-14`

---

## 3. Plans, Pricing UI & Spend Analytics

Subscription tiers, pricing models, and user credit ledgers are managed in coordination with frontend UI components and backend analytics jobs. The platform maps internal plan identifiers to feature tiers, governing access to generation resources (such as OmniGen video and image pipelines).

User spend metrics and credit balances are continuously tracked to support usage analytics and re-engagement campaigns. When purchases complete, session caches are purged on a best-effort basis to ensure immediate reflection of updated plan states across user sessions [crates/service/web/storyteller_web/src/billing/internal_session_cache_purge_impl.rs:22-40](). This is achieved by the `InternalSessionCachePurgeImpl` which deletes relevant Redis cache keys associated with the user's session token [crates/service/web/storyteller_web/src/billing/internal_session_cache_purge_impl.rs:31-36]().

For comprehensive documentation on plan list configurations, pricing modals, credit management widgets, and spend analytics summaries, see **[Plans, Pricing UI & Spend Analytics](#6.2)**.

**Sources:**
- `crates/service/web/storyteller_web/src/billing/internal_session_cache_purge_impl.rs:22-40`

---


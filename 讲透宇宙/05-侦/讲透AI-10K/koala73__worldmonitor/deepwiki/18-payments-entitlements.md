<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 18 Payments & Entitlements · fetched 2026-11-19 -->

# Payments & Entitlements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [api/create-checkout.ts](api/create-checkout.ts)
- [convex/__tests__/apiPlanLimitUsage.test.ts](convex/__tests__/apiPlanLimitUsage.test.ts)
- [convex/__tests__/billing.test.ts](convex/__tests__/billing.test.ts)
- [convex/__tests__/checkout.test.ts](convex/__tests__/checkout.test.ts)
- [convex/__tests__/comp-entitlement.test.ts](convex/__tests__/comp-entitlement.test.ts)
- [convex/__tests__/dunningEmails.test.ts](convex/__tests__/dunningEmails.test.ts)
- [convex/__tests__/subscription-updated.test.ts](convex/__tests__/subscription-updated.test.ts)
- [convex/__tests__/webhook.test.ts](convex/__tests__/webhook.test.ts)
- [convex/_generated/api.d.ts](convex/_generated/api.d.ts)
- [convex/apiPlanLimitUsage.ts](convex/apiPlanLimitUsage.ts)
- [convex/broadcast/_resendContacts.ts](convex/broadcast/_resendContacts.ts)
- [convex/broadcast/audienceExport.ts](convex/broadcast/audienceExport.ts)
- [convex/broadcast/audienceWaveExport.ts](convex/broadcast/audienceWaveExport.ts)
- [convex/broadcast/backfillCanaryWaveStamps.ts](convex/broadcast/backfillCanaryWaveStamps.ts)
- [convex/crons.ts](convex/crons.ts)
- [convex/lib/identitySigning.ts](convex/lib/identitySigning.ts)
- [convex/payments/billing.ts](convex/payments/billing.ts)
- [convex/payments/checkout.ts](convex/payments/checkout.ts)
- [convex/payments/subscriptionEmails.ts](convex/payments/subscriptionEmails.ts)
- [convex/payments/subscriptionHelpers.ts](convex/payments/subscriptionHelpers.ts)
- [convex/payments/webhookMutations.ts](convex/payments/webhookMutations.ts)
- [convex/schema.ts](convex/schema.ts)
- [docs/generated/stats.json](docs/generated/stats.json)
- [pro-test/src/services/checkout-transport.ts](pro-test/src/services/checkout-transport.ts)
- [pro-test/src/services/checkout.ts](pro-test/src/services/checkout.ts)
- [public/pro/assets/index-CE6BFSlb.js](public/pro/assets/index-CE6BFSlb.js)
- [scripts/docs-stats.mjs](scripts/docs-stats.mjs)
- [server/auth-session.ts](server/auth-session.ts)
- [src/components/LatestBriefPanel.ts](src/components/LatestBriefPanel.ts)
- [src/components/checkout-failure-banner.ts](src/components/checkout-failure-banner.ts)
- [src/components/payment-failure-banner.ts](src/components/payment-failure-banner.ts)
- [src/services/_billing-error.ts](src/services/_billing-error.ts)
- [src/services/anonymous-identity-storage.ts](src/services/anonymous-identity-storage.ts)
- [src/services/auth-state.ts](src/services/auth-state.ts)
- [src/services/billing.ts](src/services/billing.ts)
- [src/services/checkout-duplicate-dialog.ts](src/services/checkout-duplicate-dialog.ts)
- [src/services/checkout-sentry-policy.ts](src/services/checkout-sentry-policy.ts)
- [src/services/checkout-transport.ts](src/services/checkout-transport.ts)
- [src/services/checkout.ts](src/services/checkout.ts)
- [src/services/clerk.ts](src/services/clerk.ts)
- [src/services/entitlements.ts](src/services/entitlements.ts)
- [src/services/user-identity.ts](src/services/user-identity.ts)
- [tests/auth-session.test.mts](tests/auth-session.test.mts)
- [tests/billing-convex-error.test.mts](tests/billing-convex-error.test.mts)
- [tests/checkout-overlay-lifecycle.test.mts](tests/checkout-overlay-lifecycle.test.mts)
- [tests/checkout-report-error.test.mts](tests/checkout-report-error.test.mts)
- [tests/checkout-transport.test.mts](tests/checkout-transport.test.mts)
- [tests/clerk-surface-open.test.mts](tests/clerk-surface-open.test.mts)
- [tests/create-checkout-active-subscription.test.mts](tests/create-checkout-active-subscription.test.mts)
- [tests/entitlement-transition.test.mts](tests/entitlement-transition.test.mts)
- [tests/helpers/minimal-panel-harness.mjs](tests/helpers/minimal-panel-harness.mjs)
- [tests/panel-attached-fetch-guard.test.mts](tests/panel-attached-fetch-guard.test.mts)
- [tests/panel-run-when-connected.test.mts](tests/panel-run-when-connected.test.mts)
- [tests/panel-unlock-restore.test.mts](tests/panel-unlock-restore.test.mts)

</details>



The World Monitor Pro subscription system provides a multi-tiered intelligence platform, transitioning from a free public dashboard to a premium suite featuring equity research, macro analytics, and AI-powered briefings. The system integrates **Clerk** for authentication, **Dodo Payments** for subscription management, and **Convex** for entitlement resolution and webhook processing.

### System Overview

The payment architecture bridges the marketing site (`/pro`), the main dashboard application, and a secure backend gateway.

```mermaid
graph TD
  subgraph "ClientSpace"
    DASH["src/App.ts"]
    PRO["pro-test/src/App.tsx"]
    CH_SVC["src/services/checkout.ts"]
  end

  subgraph "IdentitySpace"
    CLERK["src/services/clerk.ts"]
    AUTH_SES["server/auth-session.ts"]
  end

  subgraph "BusinessLogicSpace"
    CVX_PAY["convex/payments/checkout.ts"]
    CVX_BILL["convex/payments/billing.ts"]
    CVX_SUB["convex/payments/subscriptionHelpers.ts"]
    DB[("convex/schema.ts")]
  end

  subgraph "ExternalSpace"
    DODO["Dodo Payments API"]
  end

  PRO -- "startCheckout" --> CH_SVC
  CH_SVC -- "createCheckout" --> CVX_PAY
  CVX_PAY -- "REST SDK" --> DODO
  DODO -- "Webhook" --> CVX_SUB
  CVX_SUB -- "upsertEntitlements" --> DB
  DASH -- "JWT" --> AUTH_SES
  AUTH_SES -- "validate" --> CLERK
```

**Sources:**
- [src/services/checkout.ts:4-16]()
- [convex/payments/checkout.ts:1-10]()
- [server/auth-session.ts:1-10]()
- [convex/payments/subscriptionHelpers.ts:1-7]()

---

### Core Components

#### 1. Product Catalog & Pricing
The system maintains a single source of truth for all tiers (Free, Pro, API, Enterprise). 
- **Catalog Definition:** The `PRODUCT_CATALOG` defines plan keys, Dodo product IDs, and feature tiers [convex/config/productCatalog.ts:21-27]().
- **Live Pricing:** The system resolves product IDs to internal plan keys using `resolveProductToPlan` to ensure consistent gating [convex/payments/billing.ts:21-27]().
- **Fallback Mechanism:** The `pro-test` environment uses generated tiers to provide UI rendering if live data is unavailable [pro-test/src/services/checkout.ts:33-34]().

#### 2. Subscription Lifecycle
Subscriptions are handled via Dodo Payments. The checkout flow is orchestrated by `startCheckout`, which utilizes a hosted redirect mode to handle 3DS and fraud checks securely [src/services/checkout.ts:4-9]().
- **Metadata Sync:** User IDs are HMAC-signed and passed as `wm_user_id` and `wm_user_id_sig` to Dodo to prevent identity spoofing during webhook processing [convex/payments/checkout.ts:192-194]().
- **States:** Convex tracks subscription states including `active`, `on_hold`, `cancelled`, and `expired` [convex/schema.ts:6-11]().
- **Reconciliation:** A background process in `billing.ts` reconciles stale subscriptions by polling the Dodo API [convex/payments/billing.ts:73-85]().

#### 3. Entitlement Resolution
Feature gating is enforced through a combination of authenticated queries and backend checks.
- **Entitlement Storage:** Entitlements are persisted in a dedicated table, mapping `userId` to a `planKey` and `features` list [convex/schema.ts:208-216]().
- **Upsert Logic:** The `upsertEntitlements` helper ensures that only one entitlement record exists per user, recalculating feature sets based on the active plan [convex/payments/subscriptionHelpers.ts:136-156]().
- **Anonymous Claims:** Users who subscribe before signing up can claim their entitlements using a signed `wm_anon_claim` token [convex/payments/billing.ts:18-21]().

**Sources:**
- [convex/schema.ts:5-58]()
- [convex/payments/checkout.ts:156-200]()
- [convex/payments/billing.ts:1-10]()
- [src/services/checkout.ts:80-107]()

---

### Code Entity Mapping

This diagram maps natural language payment concepts to specific code identifiers.

```mermaid
classDiagram
    class CheckoutOrchestrator {
        +startCheckout(productId)
        +consumePostCheckoutFlag()
    }
    class SubscriptionManager {
        +upsertEntitlements()
        +recomputeEntitlementFromAllSubs()
    }
    class WebhookProcessor {
        +derivePaymentEventStatus()
        +isNewerEvent()
    }
    class BillingService {
        +claimSubscription()
        +getCustomerPortalUrl()
    }

    CheckoutOrchestrator --|> src_services_checkout_ts
    SubscriptionManager --|> convex_payments_subscriptionHelpers_ts
    WebhookProcessor --|> convex_payments_subscriptionHelpers_ts
    BillingService --|> convex_payments_billing_ts
```

| Concept | Code Entity | Path |
|:---|:---|:---|
| **Checkout Entry** | `startCheckout` | [src/services/checkout.ts:220]() |
| **Subscription Record** | `subscriptions` table | [convex/schema.ts:246]() |
| **Entitlement Record** | `entitlements` table | [convex/schema.ts:208]() |
| **Payment Event** | `paymentEvents` table | [convex/schema.ts:276]() |
| **Webhook Identity** | `signUserId` | [convex/lib/identitySigning.ts:1-10]() |
| **Dodo Client** | `getDodoClient` | [convex/payments/billing.ts:43]() |

---

### Subscription & Checkout Flow
This section details the transition from the marketing site to an active subscription, including the "Resume Checkout" logic for users who sign up mid-flow, and the pending-payment guards that prevent duplicate charges.

For details, see [Subscription & Checkout Flow](#18.1).

### Entitlements & Panel Gating
This section details how the application resolves user roles, handles anonymous-to-authenticated subscription claims, and enforces feature restrictions across the dashboard panels.

For details, see [Entitlements & Panel Gating](#18.2).

**Sources:**
- [src/services/checkout.ts:109-133]()
- [convex/payments/checkout.ts:95-127]()
- [convex/payments/billing.ts:154-179]()
- [convex/schema.ts:59-139]()

---


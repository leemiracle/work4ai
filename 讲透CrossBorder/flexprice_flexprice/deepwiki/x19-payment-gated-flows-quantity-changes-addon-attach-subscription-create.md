<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Payment-Gated Flows (Quantity Changes, Addon Attach, Subscription Create) · fetched 2026-11-17 -->

# Payment-Gated Flows (Quantity Changes, Addon Attach, Subscription Create)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/coding-style.mdc](.cursor/rules/coding-style.mdc)
- [docs/design/2026-07-17-payment-gated-quantity-change.md](docs/design/2026-07-17-payment-gated-quantity-change.md)
- [docs/design/2026-07-22-proration-charge-invoice-idempotency.md](docs/design/2026-07-22-proration-charge-invoice-idempotency.md)
- [internal/api/dto/addon_change.go](internal/api/dto/addon_change.go)
- [internal/api/dto/checkout_session.go](internal/api/dto/checkout_session.go)
- [internal/api/dto/subscription_modification.go](internal/api/dto/subscription_modification.go)
- [internal/api/v1/checkout_session.go](internal/api/v1/checkout_session.go)
- [internal/ee/service/checkout_session.go](internal/ee/service/checkout_session.go)
- [internal/ee/service/checkout_session_actions.go](internal/ee/service/checkout_session_actions.go)
- [internal/ee/service/checkout_session_poll.go](internal/ee/service/checkout_session_poll.go)
- [internal/ee/service/checkout_session_poll_test.go](internal/ee/service/checkout_session_poll_test.go)
- [internal/ee/service/customer_portal_checkout.go](internal/ee/service/customer_portal_checkout.go)
- [internal/ee/service/customer_portal_wallet.go](internal/ee/service/customer_portal_wallet.go)
- [internal/ee/service/customer_portal_wallet_test.go](internal/ee/service/customer_portal_wallet_test.go)
- [internal/ee/service/subscription_addon_params.go](internal/ee/service/subscription_addon_params.go)
- [internal/ee/service/subscription_modification.go](internal/ee/service/subscription_modification.go)
- [internal/ee/service/subscription_modification_addon.go](internal/ee/service/subscription_modification_addon.go)
- [internal/ee/service/subscription_modification_quantity.go](internal/ee/service/subscription_modification_quantity.go)
- [internal/ee/service/subscription_modification_test.go](internal/ee/service/subscription_modification_test.go)
- [internal/ee/service/wallet.go](internal/ee/service/wallet.go)
- [internal/ee/service/wallet_test.go](internal/ee/service/wallet_test.go)
- [internal/idempotency/generator.go](internal/idempotency/generator.go)
- [internal/integration/razorpay/checkout_adapter.go](internal/integration/razorpay/checkout_adapter.go)
- [internal/integration/razorpay/mandate.go](internal/integration/razorpay/mandate.go)
- [internal/integration/razorpay/mandate_test.go](internal/integration/razorpay/mandate_test.go)
- [internal/interfaces/checkout_provider.go](internal/interfaces/checkout_provider.go)
- [internal/testutil/inmemory_checkout_session_store.go](internal/testutil/inmemory_checkout_session_store.go)
- [internal/types/checkout.go](internal/types/checkout.go)
- [internal/types/checkout_configuration.go](internal/types/checkout_configuration.go)
- [internal/types/checkout_configuration_test.go](internal/types/checkout_configuration_test.go)
- [internal/types/triggering_actor.go](internal/types/triggering_actor.go)

</details>



This page documents the family of pay-first flows designed for B2B2C scenarios where billing actions (such as quantity modifications, addon attachments, or new subscriptions) are gated by successful payment confirmation. Rather than employing default "pay-later" behavior (which applies changes immediately and invoices at the next billing cycle), these flows ensure entities are only activated or modified once a `CheckoutSession` completes successfully.

---

## 1. Payment-Gated Quantity Change

The payment-gated quantity change flow ensures that net-positive proration charges (upgrades) gate the application of line-item changes until payment is confirmed via a checkout session.

### Implementation Details
- **Opt-In Mechanism**: Triggered by including a `checkout` parameter in a modification request via `POST /subscriptions/{id}/modify/execute` [internal/api/dto/subscription_modification.go:76-80]().
- **Net-Positive Gating**: Only modifications resulting in a net charge (amount due > 0) are gated. Net-negative changes (downgrades) or zero-cost adjustments are applied immediately [internal/ee/service/subscription_modification_quantity.go:542-552]().
- **Atomic Application**: Line items are not mutated until the payment webhook arrives and is processed via `executeCheckoutAction` and fulfillment handlers [internal/ee/service/checkout_session_actions.go:17-58]().
- **Idempotency**: Proration charge invoices use operation-scoped keys to prevent duplicate billing during retries [internal/idempotency/generator.go:36-37]().

### Data Flow: Modification Branching Logic
```mermaid
graph TD
    Start["POST /subscriptions/:id/modify/execute"] --> Validate["ExecuteSubscriptionModifyRequest.Validate()"]
    Validate --> Dispatch["subscriptionModificationService.Execute()"]
    Dispatch --> BuildReq["quantityChangeRequest"]
    BuildReq --> Calc["calculateProrationForRequest"]
    
    Calc --> CheckNet{"Net Amount > 0?"}
    CheckNet -- "No" --> ApplyNow["applyQuantityChangeRequest"]
    CheckNet -- "Yes" --> CheckOptIn{"Checkout Param Present?"}
    
    CheckOptIn -- "No" --> ApplyNow
    CheckOptIn -- "Yes" --> SettleFirst["settlePayFirst"]
    
    ApplyNow --> SettleLater["settlePayLater"]
    SettleFirst --> CreateDraft["Create DRAFT Invoice"]
    CreateDraft --> CreateSession["Create CheckoutSession"]
    CreateSession --> ReturnSession["Return SubscriptionModifyResponse"]
```
Sources: [internal/ee/service/subscription_modification.go:43-68](), [internal/ee/service/subscription_modification_quantity.go:542-570](), [internal/idempotency/generator.go:36-38](), [internal/api/dto/subscription_modification.go:76-80]()

---

## 2. Payment-Gated Addon Attach

Attaching an addon to an existing subscription can be gated by payment using the `checkout` parameter. This architecture leverages the **Pending Association Pattern**.

### Implementation and Decision Logic
- **Pending Association**: The system creates an `AddonAssociation` with `status = PENDING`. This association does not yet grant entitlements or credit grants until payment clears [internal/ee/service/subscription_addon.go:140-180]().
- **Decision Table**: The system evaluates three paths:
  1. **Pay-Later**: Apply immediately with status `ACTIVE`, invoice later.
  2. **Pay-First**: Create a `PENDING` association and gate via a `CheckoutSession`.
  3. **Immediate Zero-Charge**: If the addon is free or fully discounted, apply immediately even if `checkout` was requested.

### Fulfillment
Upon successful payment callback or webhook processing, the fulfillment loop iterates through `AddAddonParams.Addons` in the session configuration, flips the association status to `ACTIVE`, and materializes line items and credit grants [internal/ee/service/checkout_session_actions.go:209-245](), [internal/types/checkout_configuration.go:170-176]().

Sources: [internal/ee/service/subscription_addon.go:140-180](), [internal/ee/service/checkout_session_actions.go:209-245](), [internal/types/checkout_configuration.go:170-176]()

---

## 3. Payment-Gated Subscription Create

This flow allows creating a subscription that only transitions from `DRAFT` to `ACTIVE` after its initial invoice is paid. It is invoked via subscription creation endpoints combined with a checkout payload [internal/api/dto/checkout_session.go:106-110]().

### Full-Surface Support
The `CreateSubscriptionParams` struct embedded in the `CheckoutSession` configuration supports comprehensive initialization options:
- **Plan and Billing**: `PlanID`, `Currency`, `BillingPeriod`, `StartDate`, `EndDate` [internal/types/checkout_configuration.go:63-73]().
- **Customizations**: Initial addons, coupons, credit grants, and inline price overrides [internal/types/checkout_configuration.go:11-17]().

### Lifecycle and Cleanup
1. **Draft Creation**: The service creates a `DRAFT` subscription and a corresponding `DRAFT` invoice.
2. **Checkout Gating**: A `CheckoutSession` is initialized with `Action: create_subscription` [internal/types/checkout.go:62]().
3. **Activation**: Upon webhook confirmation, the subscription status is updated to `ACTIVE` (or `TRIALING`) and the invoice is finalized [internal/ee/service/checkout_session_actions.go:19-30]().
4. **Cleanup**: If a checkout session expires or fails, draft cleanup routines safely archive the pending entities to prevent orphaned records [internal/ee/service/checkout_session.go:68-79]().

Sources: [internal/ee/service/checkout_session_actions.go:19-58](), [internal/ee/service/checkout_session.go:68-79](), [internal/types/checkout_configuration.go:11-73](), [internal/types/checkout.go:59-67]()

---

## 4. Proration Charge Invoice Idempotency

When calculating proration charges for mid-cycle changes (such as quantity increases or addon attachments), duplicate requests could potentially trigger multiple invoices. FlexPrice enforces robust idempotency guarantees:

- **Idempotency Keys**: Requests specify or derive operation-scoped idempotency keys via `idempotency.ScopeProrationCharge` [internal/idempotency/generator.go:36-37]().
- **Conflict Handling**: If a checkout session or draft invoice with the same idempotency key is requested while active, the repository returns an `ierr.ErrAlreadyExists` error or returns the existing session transparently [internal/testutil/inmemory_checkout_session_store.go:29-43]().

Sources: [internal/idempotency/generator.go:36-38](), [internal/testutil/inmemory_checkout_session_store.go:29-43]()

---

## 5. Unified Modification Endpoint and Checkout Actions

The `SubscriptionModificationService` provides a centralized `modify/execute` and `modify/preview` entry point [internal/ee/service/subscription_modification.go:23-29]() routing various subscription modification types.

### Supported Modification Types
| Modification Type | Request DTO | Description |
| :--- | :--- | :--- |
| `quantity_change` | `SubModifyQuantityChangeRequest` | Mid-cycle seat or quantity adjustments [internal/api/dto/subscription_modification.go:77-80]() |
| `addon` | `SubModifyAddonParams` | Attaching or detaching subscription addons [internal/api/dto/subscription_modification.go:148-150]() |
| `trial_end` | `SubModifyTrialEndRequest` | Ending trials immediately or rescheduling trial end dates [internal/api/dto/subscription_modification.go:113-118]() |
| `coupon` | `SubModifyCouponParams` | Adding or removing discount coupons mid-cycle [internal/api/dto/subscription_modification.go:158-164]() |
| `tax` | `SubModifyTaxParams` | Updating tax associations [internal/api/dto/subscription_modification.go:167-172]() |

Sources: [internal/ee/service/subscription_modification.go:43-96](), [internal/api/dto/subscription_modification.go:76-172]()

---

## 6. System Entity Mapping

The following diagram bridges the API request DTOs and service layer handlers to domain entities and persistence repositories for payment-gated flows using code identifiers.

```mermaid
graph LR
    subgraph "APILayerDTOs"
        CS_REQ["dto.CreateCheckoutSessionRequest"]
        SM_REQ["dto.ExecuteSubscriptionModifyRequest"]
        AD_REQ["dto.AddAddonParams"]
    end

    subgraph "ServiceLayer"
        CS_SVC["service.checkoutSessionService"]
        MOD_SVC["service.subscriptionModificationService"]
        ADDON_SVC["service.SubscriptionAddonService"]
    end

    subgraph "DomainAndRepositories"
        CS_ENT["domainCheckout.CheckoutSession"]
        SUB_ENT["subscription.Subscription"]
        INV_ENT["invoice.Invoice"]
        AA_ENT["AddonAssociation"]
    end

    CS_REQ --> CS_SVC
    SM_REQ --> MOD_SVC
    AD_REQ --> ADDON_SVC

    CS_SVC --> CS_ENT
    MOD_SVC --> SUB_ENT
    MOD_SVC --> INV_ENT
    ADDON_SVC --> AA_ENT

    CS_ENT -- "Fulfillment" --> INV_ENT
    CS_ENT -- "Fulfillment" --> SUB_ENT
```

Sources: [internal/ee/service/checkout_session.go:20-26](), [internal/ee/service/subscription_modification.go:31-40](), [internal/types/checkout_configuration.go:11-18](), [internal/api/dto/checkout_session.go:61-67]()

---


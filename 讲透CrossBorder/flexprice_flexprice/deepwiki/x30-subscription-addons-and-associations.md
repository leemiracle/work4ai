<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · extra page Subscription Addons and Associations · fetched 2026-11-17 -->

# Subscription Addons and Associations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/dto/addon.go](internal/api/dto/addon.go)
- [internal/api/dto/subscription.go](internal/api/dto/subscription.go)
- [internal/api/dto/subscription_test.go](internal/api/dto/subscription_test.go)
- [internal/api/v1/subscription.go](internal/api/v1/subscription.go)
- [internal/domain/addonassociation/model.go](internal/domain/addonassociation/model.go)
- [internal/domain/addonassociation/repository.go](internal/domain/addonassociation/repository.go)
- [internal/ee/service/addon.go](internal/ee/service/addon.go)
- [internal/ee/service/subscription.go](internal/ee/service/subscription.go)
- [internal/ee/service/subscription_addon.go](internal/ee/service/subscription_addon.go)
- [internal/ee/service/subscription_change_test.go](internal/ee/service/subscription_change_test.go)
- [internal/ee/service/subscription_line_item.go](internal/ee/service/subscription_line_item.go)
- [internal/ee/service/subscription_line_item_test.go](internal/ee/service/subscription_line_item_test.go)
- [internal/ee/service/subscription_test.go](internal/ee/service/subscription_test.go)
- [internal/ee/service/subscription_threshold_billing_test.go](internal/ee/service/subscription_threshold_billing_test.go)
- [internal/ee/service/subscription_timezone_test.go](internal/ee/service/subscription_timezone_test.go)
- [internal/interfaces/service.go](internal/interfaces/service.go)
- [internal/repository/ent/addon.go](internal/repository/ent/addon.go)
- [internal/repository/ent/addonassociation.go](internal/repository/ent/addonassociation.go)
- [internal/testutil/inmemory_addon_association_store.go](internal/testutil/inmemory_addon_association_store.go)
- [internal/testutil/inmemory_addon_store.go](internal/testutil/inmemory_addon_store.go)
- [internal/types/addonassociation.go](internal/types/addonassociation.go)
- [internal/types/subscription.go](internal/types/subscription.go)

</details>



## Purpose and Scope

Subscription addons are supplementary products or services that can be attached to a base subscription, each with their own pricing configuration, entitlements, and lifecycle. This document explains the technical implementation of union/addon systems, how addons bundle entitlements and credit grants, their association with subscriptions and customers via `AddonAssociation`, temporal addon management, and the payment-gated addon attach flow.

---

## Overview

Addons enable customers to extend their base subscription with additional features, capacity, or services. Unlike plan prices which apply to all subscribers of a plan, addons are optional and can be selectively added or removed from individual subscriptions. Each addon carries its own set of prices, entitlements, and credit grants.

**Key Characteristics:**
- **Independent Catalog Entities**: Addons have their own prices and lookup keys [internal/api/dto/addon.go:14-21]().
- **Entitlement Bundling**: Addons can bundle features (metered or static) through the entitlement system [internal/api/dto/addon.go:64]().
- **Credit Grant Bundling**: Addons can define credit grants that are issued when the addon is attached [internal/ee/service/subscription_test.go:197-208]().
- **Flexible Associations**: Addons can be associated with any entity (primarily subscriptions) via `AddonAssociation` [internal/domain/addonassociation/model.go:12-28]().
- **Temporal Management**: Associations track `StartDate` and `EndDate` to manage when an addon's benefits and costs are active [internal/domain/addonassociation/model.go:18-19]().

Sources: [internal/api/dto/addon.go:14-21](), [internal/api/dto/addon.go:64](), [internal/ee/service/subscription_test.go:197-208](), [internal/domain/addonassociation/model.go:12-28](), [internal/domain/addonassociation/model.go:18-19]()

---

## Addon Architecture and Code Entities

The following diagram bridges the natural language concepts of the addon system to the specific code entities and repositories used in the implementation.

Title: "Addon System Entity Mapping"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        AddonConcept["Addon Concept"]
        PriceConcept["Pricing"]
        EntitlementConcept["Features/Limits"]
        CreditConcept["Credit Grants"]
        AssocConcept["Subscription Link"]
    end

    subgraph "Code_Entity_Space"
        Addon["addon.Addon"]
        Price["price.Price"]
        Entitlement["entitlement.Entitlement"]
        CreditGrant["creditgrant.CreditGrant"]
        AddonAssoc["addonassociation.AddonAssociation"]
        
        AddonRepo["addon.Repository"]
        PriceRepo["price.Repository"]
        EntitlementRepo["entitlement.Repository"]
        CreditGrantRepo["creditgrant.Repository"]
        AddonAssocRepo["addonassociation.Repository"]
    end

    AddonConcept --> Addon
    PriceConcept --> Price
    EntitlementConcept --> Entitlement
    CreditConcept --> CreditGrant
    AssocConcept --> AddonAssoc

    Addon -->|"GetByID"| AddonRepo
    Price -->|"GetPricesByAddonID"| PriceRepo
    Entitlement -->|"GetAddonEntitlements"| EntitlementRepo
    CreditGrant -->|"GetCreditGrantsByAddon"| CreditGrantRepo
    AddonAssoc -->|"List"| AddonAssocRepo
    
    Addon -->|"has many"| Price
    Addon -->|"has many"| Entitlement
    Addon -->|"has many"| CreditGrant
    AddonAssoc -->|"links"| Addon
```

Sources: [internal/domain/addonassociation/model.go:12-28](), [internal/api/dto/addon.go:58-66](), [internal/ee/service/subscription_test.go:159-167](), [internal/repository/ent/addonassociation.go:21-35]()

---

## Addon Entitlements and Credit Grants

Addons serve as containers for both entitlements (usage limits/features) and credit grants (prepaid value).

### ADDON Scope for Credit Grants
The credit grant system includes a specific `ADDON` scope [internal/types/entitlement_grant.go:42](). This allows developers to define credit grants that are logically tied to an addon.
- **Validation**: For `ADDON`-scoped grants, the `addon_id` is mandatory [internal/ee/service/subscription_test.go:201]().
- **Onetime vs Recurring**: Recurring credit grants sourced from a `ONETIME` addon must be capped at the addon association's end date, not the subscription end date [internal/ee/service/subscription_test.go:152-154]().
- **Credit Deposit**: When an addon is attached, the system materializes their line items and credit grants [internal/types/checkout_configuration.go:158-160]().
- **Entitlement Grant Windows**: Entitlement grants are time-boxed usage buckets. When an entitlement changes (e.g., via addon), the `EntitlementGrantService` handles closing old windows and opening new successor windows [internal/ee/service/entitlement_grant.go:58-118]().

Sources: [internal/ee/service/subscription_test.go:152-183](), [internal/ee/service/entitlement_grant.go:58-118](), [internal/types/checkout_configuration.go:158-160]()

---

## Addon Associations and Line Items

### Payment-Gated Addon Attach Flow
When an addon is attached mid-cycle via `POST /subscriptions/addon`, the system evaluates whether immediate payment is required based on the `checkout` parameter and the resulting proration charge.

**The Three-Branch Decision Table:**
| Scenario | Condition | Action | Result |
| :--- | :--- | :--- | :--- |
| **Pay-Later** | `checkout` is `nil` | Attach addon immediately, create proration entries for next invoice [internal/ee/service/subscription_addon.go:81-90](). | `Association` (Active) |
| **Immediate Zero-Charge** | `checkout` present, but net charge `≤ 0` | Attach addon immediately without gating [internal/ee/service/subscription_addon.go:78-81](). | `Association` (Active) |
| **Pay-First** | `checkout` present, net charge `> 0` | Create `PENDING` association and gate behind `CheckoutSession` [internal/ee/service/subscription_addon.go:66-77](). | `Association` (Pending), `CheckoutSession` (Active) |

**Code Implementation:**
The `AttachAddon` function in `subscriptionService` implements this logic [internal/ee/service/subscription_addon.go:19-91](). It returns an `AddonChangeResult` containing the association and optionally a `CheckoutSession` or `Invoice` [internal/api/dto/addon.go:162-166]().

The following diagram bridges the addon attach flow concepts to specific service methods and route handlers.

Title: "Addon Attach Flow Code Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        RouteConcept["API Request Endpoint"]
        AttachLogic["Addon Attachment Routing"]
        ProrationCalc["Proration Calculation"]
        PaymentGating["Payment Gating"]
    end

    subgraph "Code_Entity_Space"
        Handler["SubscriptionHandler"]
        AttachAddon["subscriptionService.AttachAddon"]
        PreviewAttach["subscriptionService.previewAttachAddon"]
        CalcProration["subscriptionService.calculateAddonProration"]
        SettlePayFirst["subscriptionService.settleAddAddonPayFirst"]
        PersistAttach["subscriptionService.persistAddonAttach"]
    end

    RouteConcept --> Handler
    AttachLogic --> AttachAddon
    ProrationCalc --> CalcProration
    PaymentGating --> SettlePayFirst

    AttachAddon -->|"checks PreviewOnly"| PreviewAttach
    AttachAddon -->|"computes proration"| CalcProration
    AttachAddon -->|"gate with checkout"| SettlePayFirst
    AttachAddon -->|"direct attach"| PersistAttach
```

Sources: [internal/ee/service/subscription_addon.go:19-91](), [internal/ee/service/subscription_addon.go:195-221](), [internal/api/dto/addon.go:162-167]()

---

## Temporal Management

The system supports point-in-time management through `StartDate` and `EndDate` fields in the `AddonAssociation` model [internal/domain/addonassociation/model.go:18-19]().

### Pending Association Pattern
For payment-gated flows, associations are created with `AddonStatusPending` [internal/types/checkout_configuration.go:158-160]().
- **Fulfillment**: Upon successful payment, the `CheckoutSessionService` calls `completeAddonAttach` (via `completeCheckoutAction`) to flip the status to active [internal/ee/service/checkout_session_actions.go:209-211]().
- **Cleanup**: If a checkout session fails or expires, `cleanupCheckoutSession` archives the pending associations to prevent them from ever becoming active [internal/ee/service/checkout_session.go:190-206]().

Sources: [internal/ee/service/checkout_session.go:190-206](), [internal/ee/service/checkout_session_actions.go:209-211](), [internal/domain/addonassociation/model.go:18-19]()

---

## Technical Implementation Details

### Code Entities and Functions
| Entity/Function | Role | Location |
| :--- | :--- | :--- |
| `AddonAssociation` | Links an addon to a subscription/customer with temporal bounds. | [internal/domain/addonassociation/model.go:12-28]() |
| `AttachAddon` | Service method orchestrating the attachment flow. | [internal/ee/service/subscription_addon.go:19]() |
| `AddAddonParams` | Configuration persisted on `CheckoutSession` for gated attach. | [internal/types/checkout_configuration.go:162-176]() |
| `settleAddAddonPayFirst` | Handles the creation of gated checkout sessions for addons. | [internal/ee/service/subscription_addon.go:195]() |
| `CloseEntitlementGrants` | Manages windowing for usage-based entitlements during changes. | [internal/ee/service/entitlement_grant.go:58]() |

### Razorpay Mandate Integration
For B2B2C scenarios using Razorpay, the `CreateAuthorizationLink` registers a UPI Autopay or card mandate during the first addon payment [internal/integration/razorpay/mandate.go:102-105](). The system can also attempt `TryAutoChargingSavedMethod` if a confirmed token exists, potentially bypassing the hosted checkout UI [internal/integration/razorpay/mandate.go:176-179]().

Sources: [internal/ee/service/subscription_addon.go:19-91](), [internal/integration/razorpay/mandate.go:100-179](), [internal/ee/service/checkout_session.go:190-206]()

---


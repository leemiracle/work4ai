<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · page 3 Core Payment Processing · fetched 2026-11-17 -->

# Core Payment Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-reference/v1/openapi_spec_v1.json](api-reference/v1/openapi_spec_v1.json)
- [api-reference/v2/openapi_spec_v2.json](api-reference/v2/openapi_spec_v2.json)
- [crates/api_models/src/payments.rs](crates/api_models/src/payments.rs)
- [crates/common_enums/src/enums.rs](crates/common_enums/src/enums.rs)
- [crates/hyperswitch_domain_models/src/payment_method_data.rs](crates/hyperswitch_domain_models/src/payment_method_data.rs)
- [crates/openapi/src/openapi.rs](crates/openapi/src/openapi.rs)
- [crates/openapi/src/openapi_v2.rs](crates/openapi/src/openapi_v2.rs)
- [crates/router/src/core/payments.rs](crates/router/src/core/payments.rs)
- [crates/router/src/core/payments/helpers.rs](crates/router/src/core/payments/helpers.rs)
- [crates/router/src/core/payments/operations/payment_response.rs](crates/router/src/core/payments/operations/payment_response.rs)
- [crates/router/src/core/payments/transformers.rs](crates/router/src/core/payments/transformers.rs)
- [crates/router/src/types/transformers.rs](crates/router/src/types/transformers.rs)

</details>



## Purpose and Scope

This document provides a high-level overview of the core payment processing engine within Hyperswitch. It covers the orchestration of payment flows starting from payment intent creation, through various operations such as confirmation, capture, and post-processing like tokenization and mandate handling. The engine integrates tightly with storage layers, connector services, and business logic subsystems.

This page serves as a hub linking to detailed child pages that dive deeper into each major payment subsystem. Technical details and code-level explanations are deferred to those child documents.

For detailed information on specific subsystems, see the following child pages:
- [Payment Intent & Attempt Lifecycle](#3.1) — Explores `PaymentIntent` and `PaymentAttempt` models, their lifecycle, status transitions, and state management.
- [Payment Operations & Operation Traits](#3.2) — Documents the operation trait pattern (`PaymentCreate`, `PaymentConfirm`, `PaymentCapture`, etc.) for payment lifecycle handling.
- [Payment Flow Implementation & Feature Trait](#3.3) — Explains the `Feature` trait, flow-specific processing, and gateway dispatch.
- [RouterData & Connector Request Construction](#3.4) — Details `RouterData` structure, construction, and flow through the pipeline.
- [Payment Methods & Tokenization](#3.5) — Covers payment method management, vaulting, tokenization, and the standalone `payment_methods` crate.
- [Refunds Processing](#3.6) — Documents refund creation, execution, synchronization, and split refund handling.
- [Disputes Management](#3.7) — Explains dispute lifecycle, evidence submission, file management, and status synchronization.
- [Mandates & Recurring Payments](#3.8) — Covers mandate creation, storage, and usage for recurring payments.
- [Payouts](#3.9) — Covers payout creation, execution, payout links, and payout-specific payment method handling.
- [Customer Management](#3.10) — Details customer record management, customer-payment method associations, and ephemeral keys.
- [Split Payments & Platform Charges](#3.11) — Documents split payment flows (`core/split_payments.rs`), platform charge models, and distribution across recipients.
- [Revenue Recovery](#3.12) — Explains the revenue recovery system for retrying failed payments and process tracker integration.
- [Retries, Surcharge & Offer Engine](#3.13) — Document automatic/manual retry logic, surcharge processing, and the offer engine subsystem.
- [Account Updater & Card Refresh](#3.14) — Document the `account_updater` subsystem that refreshes stored card credentials.

---

## Architecture Overview

Hyperswitch implements a structured payment processing engine built around a trait-based operation framework. Payment API requests are transformed into domain models like `PaymentIntent` and `PaymentAttempt`, then routed through flow-specific operations implementing defined lifecycle stages.

Key architectural aspects include:
- **Trait-based operations** defining semantic payment lifecycle stages with well-defined contracts.
- **Decision management** applying business rules, fraud checks, and conditional features.
- **Dynamic routing** to select appropriate payment connectors based on merchant and payment criteria.
- **Asynchronous connector invocation** encapsulated within an internal `RouterData` abstraction that maps to connector APIs.
- **Persistence layers** maintaining payment state across intents, attempts, and related entities.

### High-Level Payment Processing Flow Diagram

```mermaid
graph TB
    subgraph "API Request Handling"
        Request["API_Request"]
    end

    subgraph "Core Payment Engine"
        OperationCore["payments_operation_core<F, Req, Op, FData, D>"]
        OperationTrait["Operation Trait Implementation"]
    end

    subgraph "Domain Logic & Validation"
        Validation["Validate_Request"]
        Trackers["Get_Trackers"]
        DomainTrait["Domain Trait Logic"]
        DecisionMgmt["Decision Management"]
    end

    subgraph "Connector Integration"
        ConnectorChoice["Choose_Connector"]
        ConnectorCall["call_connector_service"]
    end

    subgraph "Persistence & Response"
        TrackerUpdate["Update_Trackers"]
        PostUpdateTracker["PostUpdateTracker"]
        ResponseSend["Send RouterResponse"]
    end

    Request --> OperationCore
    OperationCore --> OperationTrait
    OperationTrait --> Validation
    Validation --> Trackers
    Trackers --> DomainTrait
    DomainTrait --> DecisionMgmt
    DecisionMgmt --> ConnectorChoice
    ConnectorChoice --> ConnectorCall
    ConnectorCall --> TrackerUpdate
    TrackerUpdate --> PostUpdateTracker
    PostUpdateTracker --> ResponseSend
```

Sources:
- [crates/router/src/core/payments.rs:95-101]()
- [crates/router/src/core/payments.rs:184-187]()

---

## Core Data Structures

### `PaymentData<F>` Overview

The `PaymentData` struct is a foundational structure passed through payment flows capturing all pertinent payment state within one operation context. For detailed information on state models, see [Payment Intent & Attempt Lifecycle](#3.1).

```mermaid
classDiagram
    class PaymentData~F~ {
        +PhantomData~F~ flow
        +PaymentIntent payment_intent
        +PaymentAttempt payment_attempt
        +Currency currency
        +MinorUnit amount
        +Option~MandateIds~ mandate_ids
        +PaymentAddress address
        +Option~PaymentMethodData~ payment_method_data
        +Option~PaymentMethod~ payment_method_info
    }

    class PaymentIntent {
        +PaymentId payment_id
        +MerchantId merchant_id
        +IntentStatus status
        +MinorUnit amount
        +Currency currency
        +Option~ProfileId~ profile_id
    }

    class PaymentAttempt {
        +AttemptId attempt_id
        +AttemptStatus status
        +Option~String~ connector
        +Option~PaymentMethod~ payment_method
    }

    PaymentData --> PaymentIntent
    PaymentData --> PaymentAttempt
```

Sources:
- [crates/router/src/core/payments/helpers.rs:77-78]()

---

## Operations Framework

Payment processing uses a trait-based operation abstraction with an enum `PaymentOp` representing different operation types encountered in the payment lifecycle. For detailed documentation on operations and traits, see [Payment Operations & Operation Traits](#3.2).

```rust
pub enum PaymentOp {
    Create,
    Update,
    Confirm,
}
```

| Payment Operation | Rust Struct        | Flow Annotation           | Location                                        |
|-------------------|--------------------|---------------------------|------------------------------------------------|
| Create            | `PaymentCreate`    | `flow = "authorize"`      | [crates/router/src/core/payments.rs:92-98]() |
| Confirm           | `PaymentConfirm`   | `flow = "authorize"`      | [crates/router/src/core/payments.rs:92-98]() |
| Update            | `PaymentUpdate`    | `flow = "update_post_confirm"` | [crates/router/src/core/payments.rs:92-98]() |
| Status Check      | `PaymentStatus`    | `flow = "sync"`           | [crates/router/src/core/payments.rs:92-98]() |
| Session           | `PaymentSession`   | `flow = "session"`        | [crates/router/src/core/payments.rs:92-98]() |

Sources:
- [crates/api_models/src/payments.rs:103-108]()
- [crates/router/src/core/payments.rs:92-98]()

---

## Payment Processing Pipeline

The asynchronous function `payments_operation_core<F, Req, Op, FData, D>` coordinates the entire execution flow:
- Validates requests and loads trackers (`PaymentIntent`, `PaymentAttempt`).
- Executes decision rules and routing.
- Dispatches requests via `RouterData`.
- Updates trackers and invokes post-processing handlers.

For detailed flow-specific implementations, see [Payment Flow Implementation & Feature Trait](#3.3).

Sources:
- [crates/router/src/core/payments.rs:184-187]()

---

## RouterData and Connector Request Construction

`RouterData<F, T, Res>` encapsulates all data required to make a connector API call. For details on its construction and mapping, see [RouterData & Connector Request Construction](#3.4).

```mermaid
graph TB
    PaymentData["PaymentData<F>"] --> constructRouterData["construct_router_data<F, T>"]
    constructRouterData --> RouterData["RouterData<F, T, PaymentsResponseData>"]
    RouterData --> ConnectorRequest["Connector::build_request()"]

    subgraph Transformers
        constructRouterData
        constructRouterDataToUpdateTax["construct_router_data_to_update_calculated_tax<F, T>"]
    end
```

Sources:
- [crates/router/src/core/payments/transformers.rs:101-115]()

---

## Status Mapping and Post-Processing

External connector statuses are translated into internal `AttemptStatus` values. Post-processing handlers execute asynchronous tasks such as tokenization, mandate updates, and fraud check logging. For specific child domains, consult the relevant child pages like [Refunds Processing](#3.6), [Disputes Management](#3.7), and [Mandates & Recurring Payments](#3.8).

Sources:
- [crates/common_enums/src/enums.rs:146-177]()
- [crates/router/src/core/payments/operations/payment_response.rs:169-178]()

---

# Links to Child Pages

- [Payment Intent & Attempt Lifecycle](#3.1)
- [Payment Operations & Operation Traits](#3.2)
- [Payment Flow Implementation & Feature Trait](#3.3)
- [RouterData & Connector Request Construction](#3.4)
- [Payment Methods & Tokenization](#3.5)
- [Refunds Processing](#3.6)
- [Disputes Management](#3.7)
- [Mandates & Recurring Payments](#3.8)
- [Payouts](#3.9)
- [Customer Management](#3.10)
- [Split Payments & Platform Charges](#3.11)
- [Revenue Recovery](#3.12)
- [Retries, Surcharge & Offer Engine](#3.13)
- [Account Updater & Card Refresh](#3.14)

---


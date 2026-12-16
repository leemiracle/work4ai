<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · page 7 Routing & Payment Orchestration · fetched 2026-11-17 -->

# Routing & Payment Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_models/src/events/routing.rs](crates/api_models/src/events/routing.rs)
- [crates/api_models/src/open_router.rs](crates/api_models/src/open_router.rs)
- [crates/api_models/src/routing.rs](crates/api_models/src/routing.rs)
- [crates/router/src/core/debit_routing.rs](crates/router/src/core/debit_routing.rs)
- [crates/router/src/core/payments/routing.rs](crates/router/src/core/payments/routing.rs)
- [crates/router/src/core/payments/routing/utils.rs](crates/router/src/core/payments/routing/utils.rs)
- [crates/router/src/core/routing.rs](crates/router/src/core/routing.rs)
- [crates/router/src/core/routing/helpers.rs](crates/router/src/core/routing/helpers.rs)
- [crates/router/src/core/routing/transformers.rs](crates/router/src/core/routing/transformers.rs)
- [crates/router/src/routes/routing.rs](crates/router/src/routes/routing.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of Hyperswitch's routing and payment orchestration system, which determines how transactions are intelligently routed to the most appropriate payment connector (PSP). Routing decisions account for transaction attributes, connector availability, cost optimization, conversion rates, and merchant-defined rules.

As a **PARENT** page, this document outlines the architecture and core concepts at a high level. For deep technical implementations, refer to the child pages linked throughout.

**Sources**: [crates/router/src/core/payments/routing.rs:1-81](), [crates/router/src/core/routing.rs:1-71]()

---

## Routing Architecture & Code Entities

The orchestration layer bridges natural language routing requirements with internal data structures such as `CachedAlgorithm`, `SessionFlowRoutingInput`, and `ConnectorSelection`.

### Routing Logic Mapping
```mermaid
graph TD
    subgraph "Routing_Logic_Space"
        MA_Algo["MerchantAccountRoutingAlgorithm"]
        CachedAlgo["CachedAlgorithm"]
        RoutingInput["SessionFlowRoutingInput"]
        DslInput["BackendInput"]
    end

    subgraph "Decision_Output_Space"
        Choice["RoutableConnectorChoice"]
        Selection["ConnectorSelection"]
        CallType["ConnectorCallType"]
    end

    MA_Algo -->| "Parsed_into" | CachedAlgo
    CachedAlgo -->| "Evaluated_with" | RoutingInput
    DslInput -->| "Used_by" | Selection
    Selection -->| "Contains" | Choice
    Selection -->| "Wrapped_in" | CallType
```
**Sources**: [crates/router/src/core/payments/routing.rs:91-96](), [crates/router/src/core/payments/routing.rs:144-154](), [crates/api_models/src/routing.rs:33-36](), [crates/router/src/core/payments/routing.rs:101-109]()

### Routing Request Lifecycle
```mermaid
graph LR
    subgraph "API_&_State"
        Req["RoutingConfigRequest"]
        State["SessionState"]
    end

    subgraph "Core_Orchestration"
        Core["core/routing.rs"]
        Handler["DecisionEngineApiHandler"]
        Euclid["EuclidBackend"]
    end

    subgraph "External_Services"
        OR["OpenRouterDecideGatewayRequest"]
        GRPC["SuccessBasedDynamicRouting"]
    end

    Req --> Core
    Core --> Handler
    Handler --> Euclid
    Euclid --> OR
    Core --> GRPC
```
**Sources**: [crates/router/src/core/payments/routing.rs:101-109](), [crates/router/src/core/routing.rs:166-176](), [crates/router/src/core/payments/routing/utils.rs:47-59]()

---

## 7.1 Routing Algorithms & ConnectorChoice

Hyperswitch supports multiple static and dynamic routing strategies wrapped under `ConnectorSelection` and `CachedAlgorithm`. These include priority lists, percentage-based volume splits, and advanced rule interpreters. The `RoutableConnectorChoice` enum represents a single connector or a merchant connector account that can be routed to.

For comprehensive details on routing algorithm types, the `ConnectorChoice` enum, and decision evaluation logic, see [Routing Algorithms & ConnectorChoice](#7.1).

**Sources**: [crates/api_models/src/routing.rs:33-36](), [crates/router/src/core/payments/routing.rs:28-32](), [crates/router/src/core/routing/helpers.rs:62-67]()

---

## 7.2 Payment Method Filtering & Eligibility

Prior to applying routing rules, the system filters available connectors based on payment method compatibility, currency support, merchant profile settings, and constraint graphs. This ensures only viable merchant connector accounts (`MCA`) are evaluated. The `kgraph_utils` crate is used for filtering based on country and currency.

For a deep dive into filtering logic, session routing, and constraint-graph eligibility, see [Payment Method Filtering & Eligibility](#7.2).

**Sources**: [crates/router/src/core/payments/routing.rs:165-190](), [crates/api_models/src/routing.rs:10-17](), [crates/router/src/core/payments/routing.rs:49-53]()

---

## 7.3 Euclid & Superposition Integration

The **Euclid** engine provides a programmable DSL and runtime for advanced routing rules. Hyperswitch communicates with Euclid via the `DecisionEngineApiHandler` trait and `EuclidApiClient`, while Superposition manages configuration rollouts and A/B testing. The `euclid` crate defines the backend and frontend for this engine.

For detailed architecture and API integrations, see [Euclid & Superposition Integration](#7.3).

**Sources**: [crates/router/src/core/payments/routing.rs:28-32](), [crates/router/src/core/payments/routing/utils.rs:47-62]()

---

## 7.4 Debit Routing & Dynamic Routing

Specialized routing mechanisms optimize conversions by evaluating real-time success rates, latencies, or local debit processing rules. Dynamic routing clients (`SuccessBasedDynamicRouting`, `EliminationBasedRouting`, `ContractBasedDynamicRouting`) communicate via gRPC protos and OpenRouter payloads. The `OpenRouterDecideGatewayRequest` is a key structure for these requests.

For comprehensive information on debit routing, stats tracking, and gRPC clients, see [Debit Routing & Dynamic Routing](#7.4).

**Sources**: [crates/router/src/core/payments/routing.rs:30-34](), [crates/router/src/core/routing/helpers.rs:22-29](), [crates/router/src/core/debit_routing.rs:33-46](), [crates/api_models/src/open_router.rs:21-38]()

---

## 7.5 3DS Decision Rule Engine

The Euclid-based 3DS Decision Rule Engine evaluates transaction attributes and merchant policies to determine whether 3D Secure authentication challenges are required, integrating directly into the payment confirmation workflow. The `ThreeDSDecisionRule` and `ThreeDSDecision` types are central to this functionality.

For more details about the rule predicates and confirm-flow hooks, see [3DS Decision Rule Engine](#7.5).

**Sources**: [crates/api_models/src/routing.rs:3-9]()

---


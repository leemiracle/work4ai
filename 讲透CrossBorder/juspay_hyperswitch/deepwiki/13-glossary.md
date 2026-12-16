<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · page 13 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/superposition_seed.toml](config/superposition_seed.toml)
- [crates/api_models/src/enums.rs](crates/api_models/src/enums.rs)
- [crates/api_models/src/superposition_proxy.rs](crates/api_models/src/superposition_proxy.rs)
- [crates/common_enums/src/transformers.rs](crates/common_enums/src/transformers.rs)
- [crates/external_services/src/superposition.rs](crates/external_services/src/superposition.rs)
- [crates/router/src/connector.rs](crates/router/src/connector.rs)
- [crates/router/src/consts.rs](crates/router/src/consts.rs)
- [crates/router/src/core/configs.rs](crates/router/src/core/configs.rs)
- [crates/router/src/core/configs/dimension_config.rs](crates/router/src/core/configs/dimension_config.rs)
- [crates/router/src/core/configs/dimension_state.rs](crates/router/src/core/configs/dimension_state.rs)
- [crates/router/src/core/payment_methods/client.rs](crates/router/src/core/payment_methods/client.rs)
- [crates/router/src/core/payment_methods/utils.rs](crates/router/src/core/payment_methods/utils.rs)
- [crates/router/src/core/payments/flows.rs](crates/router/src/core/payments/flows.rs)
- [crates/router/src/core/superposition_proxy.rs](crates/router/src/core/superposition_proxy.rs)
- [crates/router/src/routes/superposition_proxy.rs](crates/router/src/routes/superposition_proxy.rs)
- [crates/router/src/types/api.rs](crates/router/src/types/api.rs)
- [crates/router/tests/connectors/main.rs](crates/router/tests/connectors/main.rs)
- [crates/router/tests/connectors/sample_auth.toml](crates/router/tests/connectors/sample_auth.toml)
- [crates/test_utils/src/connector_auth.rs](crates/test_utils/src/connector_auth.rs)
- [scripts/add_connector.sh](scripts/add_connector.sh)

</details>





This page provides definitions and technical context for codebase-specific terms, jargon, and abbreviations used throughout the HyperSwitch ecosystem.

## Purpose and Scope

The HyperSwitch codebase utilizes a specific domain language to describe the lifecycle of a payment, the multi-tenant hierarchy, and the connector integration framework. This glossary serves as a technical reference for onboarding engineers to map natural language concepts to specific code entities and data structures.

---

## Core Domain Entities

### Payment Intent vs. Payment Attempt
A **Payment Intent** represents the high-level "intent" of a customer to pay (e.g., a shopping cart). A **Payment Attempt** represents a specific try to fulfill that intent via a chosen connector or payment method. One Intent can have multiple Attempts if the first one fails or is retried.

*   **RoutingAlgorithm**: Controls the routing strategy for incoming requests [crates/api_models/src/enums.rs:25-30]().
*   **UpdateActiveAttempt**: Manages active attempt state transitions [crates/api_models/src/enums.rs:75-83]().

### RouterData
The universal data container used to pass information between the core routing logic and the connector integration layer. It is generic over the flow type (e.g., `Authorize`, `Session`) and the specific request/response types.

*   **Implementation**: Defined via flow-specific traits such as `ConstructFlowSpecificData` [crates/router/src/core/payments/flows.rs:47-60]() and `Feature` [crates/router/src/core/payments/flows.rs:96-111]().

### Merchant Hierarchy
HyperSwitch uses a hierarchy for multi-tenancy and configuration scope:
1.  **Tenant**: The top-level instance owner, configured via headers or default settings (`TENANT_HEADER` / `DEFAULT_TENANT`) [crates/common_utils/src/consts.rs:103-106]().
2.  **Organization**: Logical grouping of business entities.
3.  **Merchant Account**: The entity representing the business.
4.  **Business Profile**: Specific configurations for a line of business.

### Entity Relationship Diagram
This diagram bridges the natural language hierarchy to code structures across configuration and routing modules.

```mermaid
erDiagram
    "Tenant" ||--o{ "Organization" : "contains"
    "Organization" ||--o{ "MerchantAccount" : "groups"
    "MerchantAccount" ||--o{ "BusinessProfile" : "has_profiles"
    "BusinessProfile" ||--o{ "MerchantConnectorAccount" : "configures_connectors"
    
    "Tenant" {
        string tenant_id
    }
    "MerchantAccount" {
        string merchant_id
        string storage_scheme
    }
    "BusinessProfile" {
        string profile_id
        string merchant_id
    }
    "MerchantConnectorAccount" {
        string merchant_connector_id
        string connector_name
    }
```

**Sources:**
*   `TENANT_HEADER` & `DEFAULT_TENANT`: [crates/common_utils/src/consts.rs:103-106]()
*   `RoutingAlgorithm`: [crates/api_models/src/enums.rs:25-30]()
*   `UpdateActiveAttempt`: [crates/api_models/src/enums.rs:75-83]()

---

## Connector Integration Terms

### MCA (Merchant Connector Account)
The credentials and configuration required to communicate with a specific payment processor for a specific merchant profile, defined across environment configuration files and connector auth structures [crates/router/tests/connectors/sample_auth.toml:4-12]().

### UCS (Unified Connector Service)
A gRPC-based service layer that allows HyperSwitch to interact with connectors using a standardized interface (e.g., `payments_grpc` integration in authorization flows) [crates/router/src/core/payments/flows/authorize_flow.rs:26-26]().

### Connector Traits
The interface that every connector must implement.
*   **Connector**: The core trait implemented by payment connectors.
*   **ConstructFlowSpecificData**: Trait responsible for constructing flow-specific router data [crates/router/src/core/payments/flows.rs:47-60]().

### Connector Data Flow
The following diagram maps the transition from flow execution to connector integration.

```mermaid
sequenceDiagram
    participant Core as "router::core::payments::flows"
    participant Construct as "ConstructFlowSpecificData"
    participant Feat as "Feature"
    participant Vendor as "External_Connector_API"

    Core->>Construct: "construct_router_data()"
    Construct-->>Core: "RouterData<F, Req, Res>"
    Core->>Feat: "decide_flows()"
    Feat->>Vendor: "Execute Gateway Request"
    Vendor-->>Feat: "PaymentsResponseData"
    Feat-->>Core: "Updated RouterData"
```

**Sources:**
*   `ConstructFlowSpecificData`: [crates/router/src/core/payments/flows.rs:47-60]()
*   `Feature`: [crates/router/src/core/payments/flows.rs:96-111]()
*   `authorize_flow`: [crates/router/src/core/payments/flows/authorize_flow.rs:63-90]()

---

## Technical Abbreviations & Jargon

| Term | Full Form / Definition | Code Pointer |
| :--- | :--- | :--- |
| **OLAP** | Online Analytical Processing. Database operations for analytics. | `#[cfg(feature = "olap")]` in [crates/router/src/types/api.rs:5-6]() |
| **PM** | Payment Method. | `common_enums::PaymentMethod` in [crates/router/src/core/payments/flows.rs:58-58]() |
| **MCA** | Merchant Connector Account. | `MerchantConnectorAccountType` in [crates/router/src/core/payments/flows.rs:55-55]() |
| **FRM** | Fraud Risk Management. | `#[cfg(feature = "frm")]` in [crates/router/src/types/api.rs:12-13]() |
| **V1/V2** | Refers to the API and data model versions. | `#[cfg(feature = "v2")]` in [crates/api_models/src/enums.rs:72-72]() |
| **UCS** | Unified Connector Service. | `payments_grpc` in [crates/router/src/core/payments/flows/authorize_flow.rs:26-26]() |
| **KV** | Key-Value storage scheme using Redis. | `SessionConnectorData` in [crates/router/src/types/api.rs:120-126]() |
| **Mandate** | An authorization given by a customer for recurring payments. | `SetupMandate` in [crates/router/src/core/payments/flows/setup_mandate_flow.rs:37-40]() |
| **GSM** | Global Status Mapping. A system for standardizing payment statuses across different connectors. | `DEFAULT_UNIFIED_ERROR_CODE` [crates/router/src/consts.rs:151-151]() |
| **PAR/NTID** | Payment Account Reference / Network Token ID. Used in network tokenization. | `NetworkTokenization` [crates/router/src/core/payment_methods/utils.rs:10-10]() |
| **CalVer** | Calendar Versioning. A versioning scheme based on the release date. | `release_process` [crates/router/src/release_management/release_process.rs:1-1]() |
| **Euclid** | The routing engine used for intelligent payment routing. | `euclid::enums::RoutableConnectors` [crates/api_models/src/enums.rs:4-4]() |
| **kgraph** | Constraint Graph. Used by Euclid for payment method eligibility and routing. | `kgraph` [crates/router/src/core/routing/kgraph.rs:1-1]() |
| **drainer** | A service responsible for moving data from Redis KV store to PostgreSQL. | `drainer` [crates/router/src/drainer.rs:1-1]() |
| **locker** | A service for securely storing sensitive payment information, such as card details. | `LOCKER_REDIS_PREFIX` [crates/router/src/consts.rs:61-61]() |
| **process tracker** | A system for tracking the state and progress of long-running asynchronous processes. | `process_tracker` [crates/router/src/scheduler/process_tracker.rs:1-1]() |

**Sources:**
*   `olap` feature: [crates/router/src/types/api.rs:5-6]()
*   `frm` feature: [crates/router/src/types/api.rs:12-13]()
*   `v2` feature: [crates/api_models/src/enums.rs:72-72]()
*   `SessionConnectorData`: [crates/router/src/types/api.rs:120-126]()
*   `DEFAULT_UNIFIED_ERROR_CODE`: [crates/router/src/consts.rs:151-151]()
*   `NetworkTokenization`: [crates/router/src/core/payment_methods/utils.rs:10-10]()
*   `release_process`: [crates/router/src/release_management/release_process.rs:1-1]()
*   `euclid::enums::RoutableConnectors`: [crates/api_models/src/enums.rs:4-4]()
*   `kgraph`: [crates/router/src/core/routing/kgraph.rs:1-1]()
*   `drainer`: [crates/router/src/drainer.rs:1-1]()
*   `LOCKER_REDIS_PREFIX`: [crates/router/src/consts.rs:61-61]()
*   `process_tracker`: [crates/router/src/scheduler/process_tracker.rs:1-1]()

---

## Configuration Jargon

### Connector Auth Type
The method used to authenticate with a connector API (e.g., `BodyKey`, `HeaderKey`, `SignatureKey`).
*   **Configuration**: Defined in test auth structs [crates/test_utils/src/connector_auth.rs:7-12]() and sample configuration files [crates/router/tests/connectors/sample_auth.toml:4-12]().

### Routing Algorithm
The strategy used to select a connector for a payment.
*   **Implementation**: `RoutingAlgorithm` enum [crates/api_models/src/enums.rs:25-30]() defines algorithms like `RoundRobin`, `MaxConversion`, `MinCost`, and `Custom`.

### Connector Call Type
Defines how connectors are called during a payment flow, supporting predetermined routes, retries, and multiple session connectors.
*   **Implementation**: `ConnectorCallType` enum [crates/router/src/types/api.rs:102-108]().

### Payment Flow Feature Trait
The `Feature` trait defines core payment processing steps (such as `decide_flows`, `balance_check_flow`, and `add_access_token`) implemented across different flows.
*   **Implementation**: `Feature<F, T>` trait [crates/router/src/core/payments/flows.rs:96-148]().

#### Payment Flow Diagram
This diagram illustrates how the `Feature` trait and helper traits coordinate execution flows.

```mermaid
graph TD
    A["Payment Request"] --> B["ConstructFlowSpecificData::construct_router_data()"];
    B --> C["Feature::decide_flows()"];
    C --> D["Feature::balance_check_flow()"];
    D --> E["Feature::add_access_token()"];
    E --> F["Gateway Execution"];
    F --> G["RouterResponseData"];

    style A fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
```

**Sources:**
*   `ConnectorAuthType`: [crates/test_utils/src/connector_auth.rs:7-12]()
*   `RoutingAlgorithm`: [crates/api_models/src/enums.rs:25-30]()
*   `ConnectorCallType`: [crates/router/src/types/api.rs:102-108]()
*   `Feature` trait: [crates/router/src/core/payments/flows.rs:96-148]()
*   `ConstructFlowSpecificData`: [crates/router/src/core/payments/flows.rs:47-60]()
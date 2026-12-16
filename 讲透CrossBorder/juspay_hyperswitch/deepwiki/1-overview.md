<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [api-reference/docs.json](api-reference/docs.json)
- [api-reference/v1/openapi_spec_v1.json](api-reference/v1/openapi_spec_v1.json)
- [api-reference/v2/openapi_spec_v2.json](api-reference/v2/openapi_spec_v2.json)
- [api-reference/v2/revenue-recovery/revenue-recovery--create.mdx](api-reference/v2/revenue-recovery/revenue-recovery--create.mdx)
- [crates/api_models/Cargo.toml](crates/api_models/Cargo.toml)
- [crates/api_models/src/lib.rs](crates/api_models/src/lib.rs)
- [crates/api_models/src/payments.rs](crates/api_models/src/payments.rs)
- [crates/common_enums/src/enums.rs](crates/common_enums/src/enums.rs)
- [crates/common_utils/src/events.rs](crates/common_utils/src/events.rs)
- [crates/common_utils/src/id_type.rs](crates/common_utils/src/id_type.rs)
- [crates/common_utils/src/id_type/global_id.rs](crates/common_utils/src/id_type/global_id.rs)
- [crates/common_utils/src/id_type/global_id/customer.rs](crates/common_utils/src/id_type/global_id/customer.rs)
- [crates/common_utils/src/id_type/global_id/payment.rs](crates/common_utils/src/id_type/global_id/payment.rs)
- [crates/common_utils/src/id_type/global_id/payment_methods.rs](crates/common_utils/src/id_type/global_id/payment_methods.rs)
- [crates/common_utils/src/id_type/global_id/refunds.rs](crates/common_utils/src/id_type/global_id/refunds.rs)
- [crates/hyperswitch_domain_models/src/payment_method_data.rs](crates/hyperswitch_domain_models/src/payment_method_data.rs)
- [crates/openapi/src/openapi.rs](crates/openapi/src/openapi.rs)
- [crates/openapi/src/openapi_v2.rs](crates/openapi/src/openapi_v2.rs)
- [crates/openapi/src/routes/revenue_recovery.rs](crates/openapi/src/routes/revenue_recovery.rs)
- [crates/router/src/core.rs](crates/router/src/core.rs)
- [crates/router/src/core/payments.rs](crates/router/src/core/payments.rs)
- [crates/router/src/core/payments/helpers.rs](crates/router/src/core/payments/helpers.rs)
- [crates/router/src/core/payments/operations/payment_response.rs](crates/router/src/core/payments/operations/payment_response.rs)
- [crates/router/src/core/payments/transformers.rs](crates/router/src/core/payments/transformers.rs)
- [crates/router/src/core/revenue_recovery/api.rs](crates/router/src/core/revenue_recovery/api.rs)
- [crates/router/src/core/revenue_recovery/transformers.rs](crates/router/src/core/revenue_recovery/transformers.rs)
- [crates/router/src/lib.rs](crates/router/src/lib.rs)
- [crates/router/src/routes.rs](crates/router/src/routes.rs)
- [crates/router/src/types/transformers.rs](crates/router/src/types/transformers.rs)
- [docker-compose-development.yml](docker-compose-development.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/migration-runner.Dockerfile](docker/migration-runner.Dockerfile)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/building_docker_images.md](docs/building_docker_images.md)
- [docs/one_click_setup.md](docs/one_click_setup.md)
- [docs/try_local_system.md](docs/try_local_system.md)
- [scripts/create_default_user.sh](scripts/create_default_user.sh)
- [scripts/migration_runner_entrypoint.sh](scripts/migration_runner_entrypoint.sh)
- [scripts/notify_scarf.sh](scripts/notify_scarf.sh)
- [scripts/poststart_hook.sh](scripts/poststart_hook.sh)
- [scripts/prestart_hook.sh](scripts/prestart_hook.sh)
- [scripts/seed_superposition.sh](scripts/seed_superposition.sh)
- [scripts/setup.sh](scripts/setup.sh)

</details>



HyperSwitch is a unified payment processing platform that provides a single API to integrate with 120+ payment service providers (PSPs) [[README.md:80-82]](). It serves as a payment router and orchestration layer, enabling merchants to manage multiple payment connectors, handle complex routing logic, and process payments across various payment methods and geographies. This modular infrastructure facilitates building flexible payment solutions without vendor lock-in.

This page presents a high-level system architecture overview and introduces core components. For detailed information about specific subsystems and internal constructs, please refer to the linked child pages:

- For project organization, see [Project Structure & Crate Organization](#1.1)
- For data model details, see [Core Data Models & Domain Types](#1.2)
- For detailed architecture diagrams and interactions, see [System Architecture Overview](#1.3)

---

## System Purpose and Scope

HyperSwitch functions as a **composable payments infrastructure** sitting between client applications and multiple payment service providers. Its main capabilities include:

- **Unified API:** A single, standardized API supporting payment operations such as create, confirm, capture, refund, dispute handling, and payouts — implemented primarily via the `router` crate with OpenAPI compliance [[crates/openapi/src/openapi.rs:76-86]]().
- **Multi-Connector Support:** Integration with 120+ PSPs including Stripe, Adyen, Checkout.com, and others, enabling unified access and routing across them [[README.md:80-82]]().
- **Intelligent Routing:** Algorithms that select the optimal PSP for each transaction based on predicted authorization success, latency, and cost-efficiency to maximize first-attempt success rates.
- **Revenue Recovery:** Advanced retry strategies designed to reduce failed payments and passive customer churn due to card declines [[README.md:72-74]]().
- **PCI-Compliant Vaulting:** Secure storage of payment methods (cards, tokens, wallets, bank credentials) providing unified vault functionality and ability to connect third-party vaults (bring-your-own-vault) [[README.md:76-78]]().
- **Multi-Tenancy & Hierarchy:** A hierarchical entity model supporting tenants, organizations, merchant accounts, and business profiles for scalable management of customers and accounts [[api-reference/v2/openapi_spec_v2.json:1-30]]().

HyperSwitch is designed as a modular platform where each component addresses a core payment domain need, offering flexibility and extensibility to enterprises.

Sources: [[crates/openapi/src/openapi.rs:76-86]](), [[README.md:59-92]]()

---

## High-Level System Architecture

Title: HyperSwitch Layered Architecture and Code Entity Mapping

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        SDK["SDKs & Mobile Apps"]
        Dashboard["Control Center"]
    end

    subgraph APILayer["API Gateway Layer"]
        OpenAPI["crates/openapi\n(openapi.rs / openapi_v2.rs)"]
        RouterState["crates/router/src/routes/app.rs\n(SessionState)"]
    end

    subgraph CoreLogic["Core Business Logic (crates/router/src/core)"]
        Payments["core::payments"]
        Refunds["core::refunds"]
        Payouts["core::payouts"]
        Admin["core::admin"]
    end

    subgraph IntegrationLayer["Integration Layer"]
        Connectors["crates/hyperswitch_connectors\n(Connector Traits)"]
        UCS["Unified Connector Service (UCS)\ncrates/router/src/routes/unified_connector_service.rs"]
    end

    subgraph DataLayer["Data & Persistence Layer"]
        StorageInt["crates/router/src/db/mod.rs\n(StorageInterface trait)"]
        KafkaStore["crates/router/src/db/kafka_store.rs\n(KafkaStore event streaming)"]
        PG["PostgreSQL (Diesel)\ncrates/diesel_models/src/schema.rs"]
        Redis["Redis (Caching & KV store)"]
    end

    SDK --> OpenAPI
    Dashboard --> OpenAPI
    OpenAPI --> RouterState
    RouterState --> Payments
    RouterState --> Admin

    Payments --> Connectors
    Payments --> UCS

    Payments --> StorageInt
    StorageInt --> PG
    StorageInt --> Redis
    StorageInt --> KafkaStore
```

This layered approach shows HyperSwitch’s separation of concerns:

- Clients interact with a unified API exposed via OpenAPI and routed through `SessionState` in `routes/app.rs` [[crates/router/src/routes/app.rs:127-152]]().
- Core business logic modules residing in `crates/router/src/core` implement payment processing, refunds, payouts, and administrative operations.
- Integration with external payment providers is abstracted via connector traits and the Unified Connector Service (UCS).
- Data persistence is handled by storage traits with PostgreSQL and Redis as primary storage backends, augmented by Kafka event streaming to support analytics and asynchronous processing [[crates/router/src/db/kafka_store.rs:117-124]](), [[crates/router/src/db/mod.rs:109-109]]().

Sources: [[crates/router/src/routes/app.rs:127-152]](), [[crates/openapi/src/openapi.rs:76-86]](), [[crates/router/src/db/kafka_store.rs:117-124]](), [[crates/router/src/db/mod.rs:109-109]]()

---

## Core Components and Their Responsibilities

### API Definitions and Routing

HyperSwitch's API is implemented following OpenAPI specifications with support for multiple versions (notably v1 and v2). The routes and handlers for these APIs are programmatically defined in the `openapi` crate, which generates and serves OpenAPI specs used for SDKs and client integration.

Key elements include:

| Component           | Code Entity / Location                                    | Purpose                                    |
|---------------------|----------------------------------------------------------|--------------------------------------------|
| **OpenAPI v1 Spec** | `api-reference/v1/openapi_spec_v1.json`                   | Static JSON OpenAPI 3.0.3 spec for API v1  |
| **OpenAPI v2 Spec** | `api-reference/v2/openapi_spec_v2.json`                   | Static JSON OpenAPI 3.0.3 spec for API v2  |
| **API Routes**      | `crates/openapi/src/openapi.rs`                           | Route definitions and handler implementations|
| **Session State**   | `crates/router/src/routes/app.rs` (`SessionState` struct) | Central shared state with DB, stores, clients |

The `SessionState` struct consolidates database connections, storage interfaces, caches, and connector clients to efficiently process API requests.

Sources: [[api-reference/v1/openapi_spec_v1.json:1-33]](), [[api-reference/v2/openapi_spec_v2.json:1-30]](), [[crates/openapi/src/openapi.rs:3-72]](), [[crates/router/src/routes/app.rs:127-154]]()

---

### Payment Domain Model

The payment domain comprises several fundamental domain types that represent core concepts in the system: payment intents, attempts, and the various states and transitions they undergo during the payment lifecycle.

Title: Domain Model Mapping from Natural Language Space to Code Entity Space

```mermaid
graph LR
    subgraph NL_Space["Natural Language Concepts"]
        P1["Attempt Status"]
        P2["Data Transformation"]
        P3["API Flow"]
        P4["API Identifier"]
        P5["Payment Operation"]
        P6["Customer Details"]
    end

    subgraph Code_Space["Code Entity Space"]
        AS["AttemptStatus\n(common_enums::AttemptStatus)"]
        TR["ForeignTryFrom / ForeignFrom\n(crates/router/src/types/transformers.rs)"]
        FL["Feature Trait\n(crates/router/src/core/payments/flows.rs)"]
        AI["ApiIdentifier\n(crates/router/src/routes/lock_utils.rs)"]
        PO["PaymentOp Enum\n(crates/api_models/src/payments.rs)"]
        CD["CustomerDetails Struct\n(crates/api_models/src/payments.rs)"]
    end

    P1 --> AS
    P2 --> TR
    P3 --> FL
    P4 --> AI
    P5 --> PO
    P6 --> CD
```

- **AttemptStatus** (`common_enums::AttemptStatus`): Enumerates states of a payment attempt, such as Started, Authorized, CaptureFailed, etc., encoding the attempt lifecycle [[crates/common_enums/src/enums.rs:145-176]]().
- **Transformers**: Traits like `ForeignTryFrom` and `ForeignFrom` implement conversion logic between API request/response models, core domain models, and storage types [[crates/router/src/types/transformers.rs:40-58]]().
- **Feature Trait** (`core/payments/flows.rs`): Represents the payment operation context (e.g., PaymentCreate, RefundConfirm) and drives flow-specific processing [[crates/router/src/core/payments/flows.rs:1-1]]().
- **ApiIdentifier** (`routes/lock_utils.rs`): Distinguishes payment, refund, dispute API domains and is used for distributed locking in concurrent request processing [[crates/router/src/routes/lock_utils.rs:5-56]]().
- **PaymentOp** (`api_models/src/payments.rs`): Defines the set of possible payment operations (Create, Update, Confirm, Capture, etc.) [[crates/api_models/src/payments.rs:103-107]]().
- **CustomerDetails** (`api_models/src/payments.rs`): Encapsulates customer-related fields like ID, email, and phone for payment requests [[crates/api_models/src/payments.rs:136-179]]().

For an in-depth explanation of these models and their relationships, see [Core Data Models & Domain Types](#1.2).

Sources: [[crates/common_enums/src/enums.rs:145-176]](), [[crates/router/src/routes/lock_utils.rs:5-56]](), [[crates/router/src/types/transformers.rs:40-58]](), [[crates/api_models/src/payments.rs:103-107]](), [[crates/api_models/src/payments.rs:136-179]](), [[crates/router/src/core/payments/flows.rs:1-1]]()

---

### Data Persistence and Storage

HyperSwitch employs a trait-based storage abstraction to support multiple backend implementations and separation of concerns between data types.

Key aspects include:

- **StorageInterface Trait:** The foundational trait in `crates/router/src/db/mod.rs` that defines the necessary database operations for payments, refunds, customers, connectors, and other entities [[crates/router/src/db/mod.rs:109-109]]().
- **KafkaStore Decorator:** Wraps a storage implementation to emit asynchronous events to Kafka for streaming analytics and event processing [[crates/router/src/db/kafka_store.rs:117-124]]().
- **SessionState Storage Handles:** The application state holds separate storage handles grouped by account scope, global data, and general storage to isolate responsibilities [[crates/router/src/routes/app.rs:128-131]]().
- **Drainer Service:** A background service in the separate `drainer` crate that consumes Redis streams and persists events asynchronously into PostgreSQL, enabling the key-value model with strong eventual consistency [[crates/drainer/Cargo.toml:2-3]]().

This layered design supports extensibility, asynchronous processing, and efficient event-driven data workflows.

Sources: [[crates/router/src/routes/app.rs:128-132]](), [[crates/router/src/db/kafka_store.rs:117-124]](), [[crates/drainer/Cargo.toml:2-3]]()

---

## Infrastructure and Deployment

HyperSwitch is designed for cloud-native deployments and comes with comprehensive support for local development and production operation:

- **One-Click Local Setup:** The `scripts/setup.sh` script detects Docker or Podman presence and offers deployment profiles like Standard (app server + control center), Full (including schedulers and monitoring), or Minimal (standalone server), streamlining local testing [[README.md:94-120]]().
- **Dockerized Architecture:** Using `docker-compose.yml` and `docker-compose-development.yml`, the system orchestrates core services such as PostgreSQL, Redis, migrations runner, the payment router server, schedulers (producers/consumers), drainer, control center, and web client [[docker-compose.yml:1-50]](), [[docker-compose-development.yml:1-150]]().
- **Observability Stack:** Integration with OpenSearch, Grafana, Loki, and Tempo provides logging, tracing, and monitoring for production readiness.
- **Utility Crates:** `common_utils` provides shared utilities, `router_env` manages environment config and logging, and `redis_interface` offers an idiomatic Redis client wrapper.

The modular containerized deployment supports horizontal scaling and infrastructure flexibility.

Sources: [[README.md:94-120]](), [[docker-compose.yml:1-50]](), [[crates/router/src/routes/app.rs:143-153]](), [[crates/common_utils/Cargo.toml:2-3]](), [[crates/router_env/Cargo.toml:2-3]](), [[crates/redis_interface/Cargo.toml:2-3]]()

---

## Summary and Next Steps

This overview introduces HyperSwitch’s main purpose as a modular, unified payment processing and routing platform, detailing the high-level architecture, core API/domain models, and the deployment infrastructure.

To delve deeper into HyperSwitch internals and design:

- Explore [Project Structure & Crate Organization](#1.1) to understand the code layout and module organization.
- Study [Core Data Models & Domain Types](#1.2) for domain-driven design details.
- Review [System Architecture Overview](#1.3) for comprehensive component interactions and detailed system diagrams.

---

# Child Pages

## 1.1 Project Structure & Crate Organization

Document the crate layout, key modules, and how core functionality is organized across packages, including `router`, `api_models`, `common_utils`, and `drainer`.

## 1.2 Core Data Models & Domain Types

Explain essential domain types like `PaymentIntent`, `PaymentAttempt`, `RouterData`, status enums, API models, and their lifecycle relationships.

## 1.3 System Architecture Overview

Deep dive into architecture diagrams representing API flow, data flow, connector integrations, storage layers, background jobs, and observability components.

Sources:  
- [README.md:59-92]()  
- [crates/openapi/src/openapi.rs:76-86]()  
- [crates/router/src/routes/app.rs:127-154]()  
- [crates/router/src/db/kafka_store.rs:117-124]()  
- [crates/router/src/db/mod.rs:109-109]()  
- [api-reference/v1/openapi_spec_v1.json:1-33]()  
- [api-reference/v2/openapi_spec_v2.json:1-30]()  
- [crates/common_enums/src/enums.rs:145-176]()  
- [crates/router/src/routes/lock_utils.rs:5-56]()  
- [crates/router/src/types/transformers.rs:40-58]()  
- [crates/api_models/src/payments.rs:103-107]()  
- [crates/api_models/src/payments.rs:136-179]()  
- [crates/router/src/core/payments/flows.rs:1-1]()  
- [crates/drainer/Cargo.toml:2-3]()  
- [docker-compose.yml:1-50]()  
- [docker-compose-development.yml:1-150]()

---


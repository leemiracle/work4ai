<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · extra page API Reference Site (Mint) & OpenAPI Artifacts · fetched 2026-11-17 -->

# API Reference Site (Mint) & OpenAPI Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



This page documents the architecture, structure, and maintenance workflow of the HyperSwitch API reference site powered by Mintlify (Mint), alongside the mechanisms for generating and updating the OpenAPI specifications that power the interactive API explorers. HyperSwitch maintains two parallel API versions (v1 and v2), which is reflected in both the documentation sources and the generated OpenAPI artifacts.

---

## Overview of Documentation Architecture

The API reference site is built using **Mintlify**, a documentation framework that processes the following inputs:

- **MDX Files**: Narrative documentation content organized by API version.
- **OpenAPI JSON Files**: Interactive, machine-readable API specifications consumed to generate the API explorer UI.

The content is partitioned into two main versioned documentation tracks:

| Artifact Type | v1 Location | v2 Location |
|---|---|---|
| **OpenAPI Specification** | `api-reference/v1/openapi_spec_v1.json` | `api-reference/v2/openapi_spec_v2.json` |
| **Mint Configuration** | `api-reference/docs.json` (versioned config) | Same as v1 with versioning info |
| **MDX Content** | `api-reference/v1/**/*.mdx` | `api-reference/v2/**/*.mdx` |

The root `api-reference/docs.json` configures site-wide metadata, page hierarchy, navigation, theming, and versioned content grouping into tabs [api-reference/docs.json:1-157]().

---

## Data Flow: Code to Documentation

This section explains how Rust source code artifacts translate into the API reference site and OpenAPI specification JSON files.

```mermaid
graph TD
    subgraph "Rust Source"
        DomainModels["Domain Models\n(crates/hyperswitch_domain_models/src/payment_method_data.rs,\ncrates/common_enums/src/enums.rs,\ncrates/api_models/src/payments.rs)"]
        OpenApiV1File["OpenAPI v1 Paths & Metadata\n(crates/openapi/src/openapi.rs)"]
        OpenApiV2File["OpenAPI v2 Paths & Metadata\n(crates/openapi/src/openapi_v2.rs)"]
    end

    subgraph "OpenAPI Artifact Generation"
        UtoipaMacros["utoipa proc-macros: derive ToSchema trait"]
        SchemaDerivation["Schema & Path Metadata Derivation"]
        OpenapiBinary["openapi binary (cargo run -p openapi)"]
    end

    subgraph "Mint Documentation"
        OpenapiSpecV1["openapi_spec_v1.json\n(api-reference/v1)"]
        OpenapiSpecV2["openapi_spec_v2.json\n(api-reference/v2)"]
        MintConfig["docs.json (api-reference)"]
    end

    DomainModels -->|Implements ToSchema| UtoipaMacros
    OpenApiV1File -->|Defines endpoints & schema references| UtoipaMacros
    OpenApiV2File -->|Defines endpoints & schema references| UtoipaMacros

    UtoipaMacros --> SchemaDerivation
    SchemaDerivation --> OpenapiBinary
    OpenapiBinary --> OpenapiSpecV1
    OpenapiBinary --> OpenapiSpecV2

    OpenapiSpecV1 --> MintConfig
    OpenapiSpecV2 --> MintConfig
```

### Explanation

- Core domain crates such as `hyperswitch_domain_models`, `common_enums`, and `api_models` define data structures annotated with the `utoipa::ToSchema` trait to automatically derive OpenAPI schema fragments.
- `crates/openapi/src/openapi.rs` and `openapi_v2.rs` modules declare the public HTTP API routes for v1 and v2 respectively, using Rust procedural macros to embed path metadata, request/response types, security schemes, and example payloads.
- The `openapi` binary crate, when run, emits the OpenAPI JSON files for v1 and v2 into `api-reference/v1/` and `api-reference/v2/`.
- The Mint documentation site consumes these JSON specs along with narrative MDX content to render an interactive API explorer and reference site.
- The site-wide configuration file `api-reference/docs.json` governs versioning, theming, navigation, and groups the API by categories such as Payments, Customers, and Refunds.

Sources:
- [crates/openapi/src/openapi.rs:3-50]()
- [crates/openapi/src/openapi_v2.rs:5-52]()
- [crates/hyperswitch_domain_models/src/payment_method_data.rs]()
- [crates/common_enums/src/enums.rs:126-176]()
- [crates/api_models/src/payments.rs:138-179]()
- [api-reference/docs.json:1-157]()
- [api-reference/v1/openapi_spec_v1.json:1-18]()
- [api-reference/v2/openapi_spec_v2.json:1-15]()

---

## OpenAPI Specification Structure

OpenAPI specs are generated directly from Rust source code using the `utoipa` crate, which derives JSON schema components, path operations, and metadata.

### Key Components

- **Paths and Operations:**
  Declared primarily in `crates/openapi/src/openapi.rs` for v1 and `openapi_v2.rs` for v2. Each route corresponds to an HTTP endpoint and is described using attributes that embed request and response types, HTTP methods, tags, and example request bodies for interactive docs [crates/openapi/src/openapi.rs:74-149]() [crates/openapi/src/openapi_v2.rs:73-150]().

- **Schemas (Data Models):**
  Domain entities such as `PaymentMethodData` (with variants like Card, Wallet, Upi), enums like `AttemptStatus`, and structs like `CustomerDetails` implement `ToSchema` to generate consistent API data contract specifications [crates/hyperswitch_domain_models/src/payment_method_data.rs]() [crates/common_enums/src/enums.rs:126-176]() [crates/api_models/src/payments.rs:138-179]().

- **Tags & Grouping:**
  Endpoints are grouped by logical areas (e.g., "Payments", "Customers", "Refunds") which are expressed as tags in the OpenAPI specs. Mint uses these tags to organize the UI and navigation [crates/openapi/src/openapi.rs:54-72]() [crates/openapi/src/openapi_v2.rs:56-71]().

### Mapping API Concepts to Code Entities

```mermaid
classDiagram
    class OpenApiV1 {
        <<File: crates/openapi/src/openapi.rs>>
        +payments_create()
        +payments_confirm()
        +refunds_create()
        +customers_create()
        +tags: Payments, Customers, Refunds, Authentication
    }
    class OpenApiV2 {
        <<File: crates/openapi/src/openapi_v2.rs>>
        +payments_create_intent()
        +payments_get_intent()
        +organization_create()
        +customers_create()
        +tags: Payments, Customers, Organizations, Proxy
    }
    class PaymentMethodData {
        <<Enum: crates/hyperswitch_domain_models/src/payment_method_data.rs>>
        +Card
        +Wallet
        +BankTransfer
        +Upi
    }
    class AttemptStatus {
        <<Enum: crates/common_enums/src/enums.rs>>
        +Started
        +Authorized
        +Charged
        +Failure
    }
    class CustomerDetails {
        <<Struct: crates/api_models/src/payments.rs>>
        +id: Option<CustomerId>
        +name: Option<Secret<String>>
        +email: Option<Email>
    }
    OpenApiV1 ..> PaymentMethodData : "uses ToSchema from"
    OpenApiV1 ..> AttemptStatus : "uses ToSchema from"
    OpenApiV1 ..> CustomerDetails : "uses ToSchema from"
    OpenApiV2 ..> PaymentMethodData : "uses ToSchema from"
    OpenApiV2 ..> AttemptStatus : "uses ToSchema from"
    OpenApiV2 ..> CustomerDetails : "uses ToSchema from"
```

Sources:
- [crates/openapi/src/openapi.rs:74-149]()
- [crates/openapi/src/openapi_v2.rs:73-150]()
- [crates/hyperswitch_domain_models/src/payment_method_data.rs]()
- [crates/common_enums/src/enums.rs:126-176]()
- [crates/api_models/src/payments.rs:138-179]()

---

## Maintenance & Workflow

### Generation & Updating

- The OpenAPI specifications are regenerated on changes to API endpoints or domain models affecting the public API contract.
- Domain models implement `utoipa::ToSchema` to generate JSON schema fragments automatically, reducing discrepancies between code and docs [crates/hyperswitch_domain_models/src/payment_method_data.rs]() [crates/api_models/src/payments.rs:138-179]().
- Route definitions embed example requests in attribute macros, enabling mint-powered API explorers to show realistic usage examples (e.g., create payment with 3DS, manual capture) [crates/openapi/src/openapi.rs:148-149]().

### Versioning & Separation

Two distinct Rust modules handle OpenAPI spec generation reflecting the API versioning:

| Aspect | v1 (Legacy) | v2 (Domain-Driven) |
|---|---|---|
| Rust Module | `openapi.rs` | `openapi_v2.rs` |
| Spec JSON File | `api-reference/v1/openapi_spec_v1.json` | `api-reference/v2/openapi_spec_v2.json` |
| API URL Prefix | `/` (implicit v1 base) | `/v2/` (explicit prefix) |
| Payment Create Op | `payments_create` | `payments_create_intent` |

This approach ensures backward compatibility for legacy users while allowing v2 to evolve with enhanced API design.

### Consistency Enforcement via CI/CD

- Changes to domain models or API routes (e.g., in `crates/router/src/core/payments.rs` or `crates/api_models/src/payments.rs`) trigger validation checks to ensure OpenAPI specs are regenerated.
- The OpenAPI specs in the `api-reference/` directories are integral to continuous integration to detect drift between code and documentation.

Sources:
- [crates/openapi/src/openapi.rs:74-149]()
- [crates/openapi/src/openapi_v2.rs:73-150]()
- [api-reference/v1/openapi_spec_v1.json:1-18]()
- [api-reference/v2/openapi_spec_v2.json:1-25]()
- [crates/router/src/core/payments.rs:185-187]()
- [crates/api_models/src/payments.rs:133-179]()

---

## Documentation Content & Examples (MDX)

The Mint reference site integrates narrative documentation and code examples authored in MDX files, organized per API version:

- `api-reference/v1/**/*.mdx` contains v1 API guides, tutorials, reference pages, and example walkthroughs.
- `api-reference/v2/**/*.mdx` contains parallel content for the v2 API set.

The main site config (`api-reference/docs.json`) specifies:

- Sidebar tabs for version selection.
- API grouping into intuitive categories (Payments, Customers, Refunds, Proxy, etc.).
- Thematic color and branding.
- Navigation grouping and page ordering.

The OpenAPI specs embed example request bodies, authentication details, and response schemas that Mint uses to generate interactive documentation and API explorers:

- Support for environment URLs (sandbox and production).
- Authentication header descriptions for API keys.
- Tags grouping endpoints by functionality.
- Inlined example JSON for operations such as "Create Payment," "Update Payment," and "Create Organization".

Sources:
- [api-reference/v1/openapi_spec_v1.json:8-140]()
- [api-reference/v2/openapi_spec_v2.json:5-15]()
- [crates/openapi/src/openapi.rs:148-149]()
- [api-reference/docs.json:1-157]()

---

This document captures the comprehensive linkage between the HyperSwitch Rust codebase and the technical infrastructure powering the API reference site and OpenAPI artifacts. This understanding enables developers and maintainers to confidently generate, update, and extend API documentation while keeping all representations consistent and accurate.

---


# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.mintlify/Assistant.md](docs/.mintlify/Assistant.md)
- [docs/api-reference/store-api/localization.mdx](docs/api-reference/store-api/localization.mdx)
- [docs/api-reference/store-api/migrating-from-storefront-api-v2.mdx](docs/api-reference/store-api/migrating-from-storefront-api-v2.mdx)
- [docs/api-reference/store-api/relations.mdx](docs/api-reference/store-api/relations.mdx)
- [docs/api-reference/v2/introduction.mdx](docs/api-reference/v2/introduction.mdx)
- [docs/developer/dashboard/customization/theming.mdx](docs/developer/dashboard/customization/theming.mdx)
- [docs/developer/deployment/aws.mdx](docs/developer/deployment/aws.mdx)
- [docs/developer/deployment/aws_ecs.mdx](docs/developer/deployment/aws_ecs.mdx)
- [docs/developer/deployment/background_jobs.mdx](docs/developer/deployment/background_jobs.mdx)
- [docs/developer/deployment/caching.mdx](docs/developer/deployment/caching.mdx)
- [docs/developer/deployment/cdn.mdx](docs/developer/deployment/cdn.mdx)
- [docs/developer/deployment/database.mdx](docs/developer/deployment/database.mdx)
- [docs/developer/deployment/docker.mdx](docs/developer/deployment/docker.mdx)
- [docs/developer/deployment/emails.mdx](docs/developer/deployment/emails.mdx)
- [docs/developer/deployment/environment_variables.mdx](docs/developer/deployment/environment_variables.mdx)
- [docs/developer/deployment/quickstart.mdx](docs/developer/deployment/quickstart.mdx)
- [docs/developer/deployment/render.mdx](docs/developer/deployment/render.mdx)
- [docs/developer/storefront/nextjs/deployment.mdx](docs/developer/storefront/nextjs/deployment.mdx)
- [docs/developer/storefront/nextjs/emails.mdx](docs/developer/storefront/nextjs/emails.mdx)
- [docs/developer/storefront/nextjs/quickstart.mdx](docs/developer/storefront/nextjs/quickstart.mdx)
- [docs/developer/storefront/nextjs/testing.mdx](docs/developer/storefront/nextjs/testing.mdx)
- [docs/developer/storefront/nextjs/wallet-payments.mdx](docs/developer/storefront/nextjs/wallet-payments.mdx)
- [docs/plans/6.0-6.1-loyalty-gift-cards-store-credits.md](docs/plans/6.0-6.1-loyalty-gift-cards-store-credits.md)
- [docs/user/settings/zones.mdx](docs/user/settings/zones.mdx)
- [docs/user/using-spree.mdx](docs/user/using-spree.mdx)
- [docs/user/what-is-spree-commerce.mdx](docs/user/what-is-spree-commerce.mdx)
- [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb](spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/http_caching_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/http_caching_spec.rb)
- [spree/core/lib/spree/core/version.rb](spree/core/lib/spree/core/version.rb)

</details>



This page provides a high-level introduction to Spree Commerce, an API-first, headless, open-source commerce platform [docs/user/what-is-spree-commerce.mdx:10-10](). It outlines the repository layout (`spree/` Ruby engines, `packages/` TypeScript packages, and `docs/` documentation), summarizes supported business models, and links to detailed child pages for architecture [Architecture](#1.1), installation [Installation and Setup](#1.2), and monorepo structure [Monorepo and Package Layout](#1.3).

Sources: [README.md:23-26](), [docs/user/what-is-spree-commerce.mdx:8-12]()

## Platform Organization & Layout

Spree is structured as a modern monorepo separating Ruby on Rails commerce backend engines (`spree/`), TypeScript SDKs and admin/storefront packages (`packages/`), and Mintlify documentation (`docs/`).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace" [Business Domains]
        Catalog["Catalog & Products"]
        CartsOrders["Carts & Orders"]
        Marketplace["Multi-Vendor Marketplace"]
        B2B["B2B & Wholesale"]
    end

    subgraph "CodeEntitySpace" [Codebase Structure]
        CoreEngine["spree/core<br/>Spree::Product, Spree::Order"]
        ApiEngine["spree/api<br/>Spree::Api::V3::StoreController"]
        Packages["packages/<br/>@spree/sdk, @spree/admin-sdk"]
        Docs["docs/<br/>Mintlify Guides"]
    end

    Catalog --> CoreEngine
    CartsOrders --> CoreEngine
    Marketplace --> ApiEngine
    B2B --> Packages
    Catalog --> Docs
```
**Diagram 1: Natural Language to Code Entity Mapping for Spree Layout**

| Directory / Package Space | Description | Key Components / Gems |
|---------------------------|-------------|-----------------------|
| `spree/` | Ruby on Rails engines powering backend logic, APIs, and dashboard | `spree_core`, `spree_api`, `spree_dashboard`, `spree_mcp` |
| `packages/` | TypeScript packages for SDKs, admin dashboard UI, and starters | `@spree/sdk`, `@spree/admin-sdk`, `@spree/dashboard-ui` |
| `docs/` | Comprehensive technical and user documentation | Mintlify documentation source trees |

For detailed code organization and workspace configuration, see [Monorepo and Package Layout](#1.3).

Sources: [README.md:23-28](), [spree/core/lib/spree/core/version.rb:1-7]()

## Supported Business Models

Spree provides unified commerce primitives that support multiple business models out of the box from a single backend installation:

```mermaid
graph LR
    subgraph "BusinessModels [Natural Language]"
        DTC["Direct-to-Consumer DTC"]
        B2B["B2B & Wholesale"]
        Marketplace["Multi-Vendor Marketplace"]
        MultiTenant["Multi-Tenant SaaS"]
    end

    subgraph "SpreePrimitives [Code Entity Space]"
        Store["Spree::Store"]
        Customer["Spree::Customer"]
        Order["Spree::Order"]
        Catalog["Spree::Catalog"]
        Seller["Spree::Seller"]
    end

    DTC --> Store
    DTC --> Customer
    B2B --> Catalog
    B2B --> Order
    Marketplace --> Seller
    MultiTenant --> Store
```
**Diagram 2: Business Models to Core Primitives Mapping**

- **Direct-to-Consumer (DTC):** Headless storefronts powered by REST APIs, localized markets, and multi-currency support [README.md:25]().
- **B2B & Wholesale:** Customer groups, price lists with volume tiers, company structures, and gated channels [README.md:39-41]().
- **Multi-Vendor Marketplace:** Vendor onboarding, automated order splitting by seller, commission rules, and Stripe Connect payouts [README.md:33-36]().
- **Multi-Tenant SaaS:** Isolated store scoping, tenant-specific configurations, and multi-tenant SaaS capabilities [README.md:65-68]().

Sources: [README.md:25-68](), [docs/user/what-is-spree-commerce.mdx:10-13]()

## Child Pages Overview

For deeper technical explorations, consult the dedicated child pages:

- [Architecture](#1.1) — Covers the modular engine architecture (`spree_core`, `spree_api`, `spree_emails`, `spree_dashboard`, `spree_mcp`, `spree_opentelemetry`, `spree/providers/*`), module registries, dependency injection via `Spree::Dependencies`, workflows and services layering, and v3 API consumption.
- [Installation and Setup](#1.2) — Documents `create-spree-app` scaffolding, the `spree` CLI (`init`, `dev`, `build`, `eject`, `migrate`, `api`), local Docker stacks, and integrating Spree into an existing Rails application.
- [Monorepo and Package Layout](#1.3) — Explores the pnpm/Turborepo workspace, package boundaries (`sdk`, `sdk-core`, `admin-sdk`, `seller-sdk`, `dashboard`, `dashboard-core`, `dashboard-ui`, `starters`, `cli`), and changesets versioning.

Sources: [README.md:73-83](), [docs/user/using-spree.mdx:20-34]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/oauth.yml](docs/api-reference/oauth.yml)
- [docs/api-reference/store-api/authentication.mdx](docs/api-reference/store-api/authentication.mdx)
- [docs/api-reference/store-api/metadata.mdx](docs/api-reference/store-api/metadata.mdx)
- [docs/api-reference/store-api/monetary-amounts.mdx](docs/api-reference/store-api/monetary-amounts.mdx)
- [docs/developer/core-concepts/architecture.mdx](docs/developer/core-concepts/architecture.mdx)
- [docs/developer/core-concepts/calculators.mdx](docs/developer/core-concepts/calculators.mdx)
- [docs/developer/core-concepts/channels.mdx](docs/developer/core-concepts/channels.mdx)
- [docs/developer/core-concepts/inventory.mdx](docs/developer/core-concepts/inventory.mdx)
- [docs/developer/core-concepts/markets.mdx](docs/developer/core-concepts/markets.mdx)
- [docs/developer/core-concepts/media.mdx](docs/developer/core-concepts/media.mdx)
- [docs/developer/core-concepts/metafields.mdx](docs/developer/core-concepts/metafields.mdx)
- [docs/developer/core-concepts/pricing.mdx](docs/developer/core-concepts/pricing.mdx)
- [docs/developer/core-concepts/products.mdx](docs/developer/core-concepts/products.mdx)
- [docs/developer/core-concepts/staff-roles.mdx](docs/developer/core-concepts/staff-roles.mdx)
- [docs/developer/core-concepts/stores.mdx](docs/developer/core-concepts/stores.mdx)
- [docs/developer/core-concepts/taxes.mdx](docs/developer/core-concepts/taxes.mdx)
- [docs/developer/core-concepts/translations.mdx](docs/developer/core-concepts/translations.mdx)
- [docs/developer/customization/metadata.mdx](docs/developer/customization/metadata.mdx)
- [docs/developer/deployment/usage-data.mdx](docs/developer/deployment/usage-data.mdx)
- [docs/developer/how-to/build-a-b2b-store.mdx](docs/developer/how-to/build-a-b2b-store.mdx)
- [docs/snippets/store-api/auth-jwt-example.mdx](docs/snippets/store-api/auth-jwt-example.mdx)
- [packages/admin-sdk/examples/updates/get.ts](packages/admin-sdk/examples/updates/get.ts)
- [packages/admin-sdk/src/types/generated/UpdateStatus.ts](packages/admin-sdk/src/types/generated/UpdateStatus.ts)
- [packages/admin-sdk/tests/mocks/handlers.ts](packages/admin-sdk/tests/mocks/handlers.ts)
- [spree/api/app/controllers/spree/api/v3/admin/countries_controller.rb](spree/api/app/controllers/spree/api/v3/admin/countries_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/orders/fulfillments_controller.rb](spree/api/app/controllers/spree/api/v3/admin/orders/fulfillments_controller.rb)
- [spree/api/app/controllers/spree/api/v3/seller/countries_controller.rb](spree/api/app/controllers/spree/api/v3/seller/countries_controller.rb)
- [spree/api/app/serializers/spree/api/v3/base_serializer.rb](spree/api/app/serializers/spree/api/v3/base_serializer.rb)
- [spree/api/config/initializers/pagy.rb](spree/api/config/initializers/pagy.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/custom_field_definitions_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/custom_field_definitions_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/orders/fulfillments_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/orders/fulfillments_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/custom_field_definitions_spec.rb](spree/api/spec/integration/spree/api/v3/admin/custom_field_definitions_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/orders/fulfillments_spec.rb](spree/api/spec/integration/spree/api/v3/admin/orders/fulfillments_spec.rb)
- [spree/api/spree_api.gemspec](spree/api/spree_api.gemspec)
- [spree/core/app/helpers/spree/images_helper.rb](spree/core/app/helpers/spree/images_helper.rb)
- [spree/core/app/models/spree/fulfillment_changer.rb](spree/core/app/models/spree/fulfillment_changer.rb)
- [spree/core/app/models/spree/line_item.rb](spree/core/app/models/spree/line_item.rb)
- [spree/core/app/models/spree/oauth_access_grant.rb](spree/core/app/models/spree/oauth_access_grant.rb)
- [spree/core/app/models/spree/oauth_access_token.rb](spree/core/app/models/spree/oauth_access_token.rb)
- [spree/core/app/models/spree/order_inventory.rb](spree/core/app/models/spree/order_inventory.rb)
- [spree/core/app/services/spree/update_check.rb](spree/core/app/services/spree/update_check.rb)
- [spree/core/app/workflows/spree/fulfillments/cancel.rb](spree/core/app/workflows/spree/fulfillments/cancel.rb)
- [spree/core/app/workflows/spree/fulfillments/create.rb](spree/core/app/workflows/spree/fulfillments/create.rb)
- [spree/core/app/workflows/spree/fulfillments/fulfill.rb](spree/core/app/workflows/spree/fulfillments/fulfill.rb)
- [spree/core/lib/spree/core.rb](spree/core/lib/spree/core.rb)
- [spree/core/lib/spree/core/configuration.rb](spree/core/lib/spree/core/configuration.rb)
- [spree/core/lib/spree/core/dependencies.rb](spree/core/lib/spree/core/dependencies.rb)
- [spree/core/lib/spree/core/engine.rb](spree/core/lib/spree/core/engine.rb)
- [spree/core/spec/helpers/images_helper_spec.rb](spree/core/spec/helpers/images_helper_spec.rb)
- [spree/core/spec/lib/spree/core_spec.rb](spree/core/spec/lib/spree/core_spec.rb)
- [spree/core/spec/models/spree/fulfilment_changer_spec.rb](spree/core/spec/models/spree/fulfilment_changer_spec.rb)
- [spree/core/spec/models/spree/inventory_unit_spec.rb](spree/core/spec/models/spree/inventory_unit_spec.rb)
- [spree/core/spec/models/spree/line_item_spec.rb](spree/core/spec/models/spree/line_item_spec.rb)
- [spree/core/spec/models/spree/order_inventory_spec.rb](spree/core/spec/models/spree/order_inventory_spec.rb)
- [spree/core/spec/models/spree/product_preorder_spec.rb](spree/core/spec/models/spree/product_preorder_spec.rb)
- [spree/core/spec/services/spree/update_check_spec.rb](spree/core/spec/services/spree/update_check_spec.rb)
- [spree/core/spec/workflows/spree/fulfillments/cancel_spec.rb](spree/core/spec/workflows/spree/fulfillments/cancel_spec.rb)
- [spree/core/spec/workflows/spree/fulfillments/create_spec.rb](spree/core/spec/workflows/spree/fulfillments/create_spec.rb)
- [spree/core/spec/workflows/spree/fulfillments/fulfill_spec.rb](spree/core/spec/workflows/spree/fulfillments/fulfill_spec.rb)
- [spree/core/spree_core.gemspec](spree/core/spree_core.gemspec)
- [spree/emails/spree_emails.gemspec](spree/emails/spree_emails.gemspec)
- [spree/spree.gemspec](spree/spree.gemspec)

</details>



The purpose and scope of this page is to detail the internal architecture of Spree Commerce. It covers the modular Rails engine layout (`spree_core`, `spree_api`, `spree_emails`, `spree_dashboard`, `spree_mcp`, `spree_opentelemetry`, and `spree/providers/*`), the global configuration and module registries (`Spree::Core::Engine::Environment`), dependency injection via `Spree::Dependencies`, workflow and service layering, and how TypeScript SDKs and the React dashboard consume the v3 API surface.

---

## Modular Engine Architecture

Spree is structured as a collection of modular Ruby on Rails engines and decoupled workspace packages. This modular layout allows applications to mount only the components required for their specific business model (headless store, multi-vendor marketplace, B2B wholesale, or SaaS).

```mermaid
graph TD
    subgraph "Rails Engines (Ruby)"
        Core["Spree::Core<br/>(spree/core/lib/spree/core/engine.rb)"]
        API["Spree::Api<br/>(spree/api)"]
        Emails["Spree::Emails<br/>(spree/emails)"]
        Dashboard["Spree::Dashboard<br/>(spree/dashboard)"]
        MCP["Spree::Mcp<br/>(spree/mcp)"]
        Telemetry["Spree::OpenTelemetry<br/>(spree/opentelemetry)"]
        Providers["Spree::Providers::*<br/>(spree/providers/*)"]
    end

    subgraph "Frontend Packages (TypeScript)"
        SDK["@spree/sdk"]
        AdminSDK["@spree/admin-sdk"]
        SellerSDK["@spree/seller-sdk"]
        ReactDashboard["@spree/dashboard"]
    end

    Core --> API
    Core --> Emails
    API --> MCP
    Providers --> Core
    
    ReactDashboard --> AdminSDK
    AdminSDK --> API
    SDK --> API
    SellerSDK --> API
```

### Engine Responsibilities

| Engine / Component | Primary Responsibilities & Code Pointer |
| :--- | :--- |
| `spree_core` | Foundational domain models (`Spree::Product`, `Spree::Order`, `Spree::Cart`, `Spree::LineItem`), database migrations, configurations, dependencies, and workflows [spree/core/lib/spree/core.rb:47-51](), [spree/core/lib/spree/core/engine.rb:6-61](). |
| `spree_api` | RESTful v3 API endpoints (Store, Admin, Seller), request parameter contracts, Alba serializers, and Typelizer definitions [spree/api/app/controllers/spree/api/v3/admin/orders/fulfillments_controller.rb:1-13](), [spree/api/app/serializers/spree/api/v3/base_serializer.rb:1-7](). |
| `spree_emails` | Transactional email delivery logic, mailer previews, and Liquid/MRML templates. |
| `spree_dashboard` | React and TanStack Router based administrative dashboard and UI primitive components. |
| `spree_mcp` | Model Context Protocol server exposing AI agent tools via JSON-RPC (`POST /api/v3/admin/mcp`). |
| `spree_opentelemetry` | Observability, distributed tracing, and metrics instrumentation across database queries and workflow executions. |
| `spree/providers/*` | Gateway integrations for payments, taxes, fulfillment, and search (Stripe, Adyen, PayPal, Avalara, EasyPost, Meilisearch) [spree/core/lib/spree/core.rb:168-170](). |

Sources: [spree/core/lib/spree/core.rb:47-51](), [spree/core/lib/spree/core/engine.rb:6-61](), [spree/core/spree_core.gemspec:7-12](), [spree/api/app/controllers/spree/api/v3/admin/orders/fulfillments_controller.rb:1-15](), [spree/api/app/serializers/spree/api/v3/base_serializer.rb:1-7]()

---

## Spree Module Registries and Environment

The core engine boots by initializing `Spree::Core::Engine::Environment` and registering global registries before application initializers load [spree/core/lib/spree/core/engine.rb:7-85](). 

Host applications and extensions can register custom calculators, validators, delivery rate providers, pricing providers, inventory providers, payout providers, subscribers, and agent tools by appending to these arrays in initializers [spree/core/lib/spree/core/engine.rb:71-85]().

Global preferences are managed through `Spree::Config`, which inherits from `Spree::Core::Configuration` and supports environment variable mappings (e.g., `SPREE_DASHBOARD_URL` maps to `dashboard_url`) [spree/core/lib/spree/core/engine.rb:91](), [spree/core/lib/spree/core/configuration.rb:24-34]().

Sources: [spree/core/lib/spree/core/engine.rb:7-95](), [spree/core/lib/spree/core/configuration.rb:24-41]()

---

## Dependency Injection (`Spree::Dependencies`)

To allow extensions and host applications to swap out business logic classes without monkey-patching, Spree provides a dependency injection container under `Spree::Dependencies` [spree/core/lib/spree/core/engine.rb:92](), [spree/core/lib/spree/core/dependencies.rb:5-6]().

Key injection points include workflows, services, and authorization policies:
- **Cart & Order Workflows**: `cart_add_item_workflow` (`Spree::Carts::AddItem`), `carts_complete_workflow` (`Spree::Carts::Complete`), `order_create_workflow` (`Spree::Orders::Create`) [spree/core/lib/spree/core/dependencies.rb:22-77]().
- **Fulfillment Operations**: `fulfillment_create_workflow` (`Spree::Fulfillments::Create`), `fulfillment_fulfill_workflow` (`Spree::Fulfillments::Fulfill`) [spree/core/lib/spree/core/dependencies.rb:85-87]().
- **Stock Operations**: `stock_level_bulk_upsert_workflow` (`Spree::StockLevels::BulkUpsert`) [spree/core/lib/spree/core/dependencies.rb:109]().
- **Authorization**: `ability_class` (`Spree::Ability`), `storefront_access_policy_class` (`Spree::Storefront::AccessPolicy`) [spree/core/lib/spree/core/dependencies.rb:8-15]().

Sources: [spree/core/lib/spree/core/engine.rb:92](), [spree/core/lib/spree/core/dependencies.rb:5-123]()

---

## Workflows and Services Layering

Spree separates low-level transactional data manipulation from high-level multi-step business logic by utilizing **Workflows** (`Spree::Workflow`) alongside modular services (`Spree::ServiceModule`).

```mermaid
graph TD
    subgraph "API Controller Layer"
        FulfillmentsController["Spree::Api::V3::Admin::Orders::FulfillmentsController<br/>(spree/api/app/controllers/spree/api/v3/admin/orders/fulfillments_controller.rb)"]
    end

    subgraph "Workflow Layer"
        FulfillWorkflow["Spree::Fulfillments::Fulfill<br/>(spree/core/app/workflows/spree/fulfillments/fulfill.rb)"]
    end

    subgraph "Data & Persistence Layer"
        FulfillmentModel["Spree::Fulfillment<br/>(spree/core/app/models/spree/fulfillment.rb)"]
        LineItem["Spree::LineItem<br/>(spree/core/app/models/spree/line_item.rb)"]
        StockLevel["Spree::StockLevel"]
    end

    FulfillmentsController -->|"calls workflow"| FulfillWorkflow
    FulfillWorkflow -->|"validates & splits"| FulfillmentModel
    FulfillWorkflow -->|"adjusts quantities"| LineItem
    FulfillWorkflow -->|"verifies shelf"| StockLevel
```

### Execution Flow: `Spree::Fulfillments::Fulfill`

The `Spree::Fulfillments::Fulfill` workflow demonstrates the workflow pattern [spree/core/app/workflows/spree/fulfillments/fulfill.rb:21-91]():
1. **Validation Hook**: Runs pre-flight validation checks (`run_hooks :validate`) to ensure cut-off windows and location policies permit dispatch [spree/core/app/workflows/spree/fulfillments/fulfill.rb:53-55]().
2. **Atomic Splitting**: If a partial quantity is shipped, units are split into a new fulfillment record within an isolated transaction (`ApplicationRecord.transaction(requires_new: true)`) [spree/core/app/workflows/spree/fulfillments/fulfill.rb:58-66]().
3. **External Network Steps**: Communicates with external shipping providers (`external_step :purchase_label`, `external_step :tell_provider_it_shipped`) outside database transactions [spree/core/app/workflows/spree/fulfillments/fulfill.rb:68-79]().
4. **Finalization**: Marks the fulfillment as shipped, updates inventory units, rolls up order statuses, and triggers post-fulfillment hooks [spree/core/app/workflows/spree/fulfillments/fulfill.rb:81-90]().

Sources: [spree/api/app/controllers/spree/api/v3/admin/orders/fulfillments_controller.rb:94-111](), [spree/core/app/workflows/spree/fulfillments/fulfill.rb:21-91](), [spree/core/app/models/spree/line_item.rb:1-12](), [spree/api/spec/controllers/spree/api/v3/admin/orders/fulfillments_controller_spec.rb:66-80]()

---

## React Dashboard, SDKs, and v3 API Consumption

The Spree v3 API architecture powers both the React administrative dashboard and external SDK packages (`@spree/sdk`, `@spree/admin-sdk`, `@spree/seller-sdk`).

### Serialization and Type Generation
- **Alba Serializers**: Controllers render JSON responses using Alba serializers inheriting from `Spree::Api::V3::BaseSerializer` [spree/api/app/serializers/spree/api/v3/base_serializer.rb:4-5]().
- **Prefixed Identifiers**: All resources use Stripe-style prefixed identifiers (e.g., `prod_...` for products, `or_...` for orders, `ful_...` for fulfillments, `li_...` for line items) [spree/core/app/models/spree/line_item.rb:3](), [spree/api/app/serializers/spree/api/v3/base_serializer.rb:11-17]().
- **Typelizer Contracts**: Combined with `Typelizer::DSL`, serializers automatically generate TypeScript interfaces and Zod validation schemas for client SDK packages [spree/api/app/serializers/spree/api/v3/base_serializer.rb:6]().

Sources: [spree/core/app/models/spree/line_item.rb:3](), [spree/api/app/serializers/spree/api/v3/base_serializer.rb:1-17]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/docker-network-pool-hint.md](.changeset/docker-network-pool-hint.md)
- [.changeset/mailpit-port-hint.md](.changeset/mailpit-port-hint.md)
- [.claude/settings.local.json](.claude/settings.local.json)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [docs/api-reference/storefront.yaml](docs/api-reference/storefront.yaml)
- [docs/api-reference/tutorials/adyen-integration-guide-for-android.mdx](docs/api-reference/tutorials/adyen-integration-guide-for-android.mdx)
- [docs/api-reference/tutorials/adyen-integration-guide-for-ios.mdx](docs/api-reference/tutorials/adyen-integration-guide-for-ios.mdx)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/developer/agentic/agent-skills.mdx](docs/developer/agentic/agent-skills.mdx)
- [docs/developer/agentic/llm-docs.mdx](docs/developer/agentic/llm-docs.mdx)
- [docs/developer/agentic/overview.mdx](docs/developer/agentic/overview.mdx)
- [docs/developer/cli/quickstart.mdx](docs/developer/cli/quickstart.mdx)
- [docs/developer/contributing/developing-spree.mdx](docs/developer/contributing/developing-spree.mdx)
- [docs/developer/create-spree-app/quickstart.mdx](docs/developer/create-spree-app/quickstart.mdx)
- [docs/developer/getting-started/quickstart.mdx](docs/developer/getting-started/quickstart.mdx)
- [docs/developer/sdk/quickstart.mdx](docs/developer/sdk/quickstart.mdx)
- [docs/developer/tutorial/introduction.mdx](docs/developer/tutorial/introduction.mdx)
- [docs/developer/upgrades/quickstart.mdx](docs/developer/upgrades/quickstart.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/style.css](docs/style.css)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/commands/api-key.ts](packages/cli/src/commands/api-key.ts)
- [packages/cli/src/commands/build.ts](packages/cli/src/commands/build.ts)
- [packages/cli/src/commands/bundle.ts](packages/cli/src/commands/bundle.ts)
- [packages/cli/src/commands/console.ts](packages/cli/src/commands/console.ts)
- [packages/cli/src/commands/db.ts](packages/cli/src/commands/db.ts)
- [packages/cli/src/commands/dev.ts](packages/cli/src/commands/dev.ts)
- [packages/cli/src/commands/eject.ts](packages/cli/src/commands/eject.ts)
- [packages/cli/src/commands/generate.ts](packages/cli/src/commands/generate.ts)
- [packages/cli/src/commands/init.ts](packages/cli/src/commands/init.ts)
- [packages/cli/src/commands/migrate.ts](packages/cli/src/commands/migrate.ts)
- [packages/cli/src/commands/rails.ts](packages/cli/src/commands/rails.ts)
- [packages/cli/src/commands/rake.ts](packages/cli/src/commands/rake.ts)
- [packages/cli/src/commands/routes.ts](packages/cli/src/commands/routes.ts)
- [packages/cli/src/commands/sample-data.ts](packages/cli/src/commands/sample-data.ts)
- [packages/cli/src/commands/seed.ts](packages/cli/src/commands/seed.ts)
- [packages/cli/src/commands/task.ts](packages/cli/src/commands/task.ts)
- [packages/cli/src/commands/upgrade.ts](packages/cli/src/commands/upgrade.ts)
- [packages/cli/src/commands/user.ts](packages/cli/src/commands/user.ts)
- [packages/cli/src/dashboard-server.ts](packages/cli/src/dashboard-server.ts)
- [packages/cli/src/docker.ts](packages/cli/src/docker.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/tests/db.test.ts](packages/cli/tests/db.test.ts)
- [packages/cli/tests/docker.test.ts](packages/cli/tests/docker.test.ts)
- [packages/cli/tests/eject.test.ts](packages/cli/tests/eject.test.ts)
- [packages/cli/tests/migrate.test.ts](packages/cli/tests/migrate.test.ts)
- [packages/cli/tests/upgrade.test.ts](packages/cli/tests/upgrade.test.ts)
- [packages/create-spree-app/src/constants.ts](packages/create-spree-app/src/constants.ts)
- [packages/create-spree-app/src/index.ts](packages/create-spree-app/src/index.ts)
- [packages/create-spree-app/src/prompts.ts](packages/create-spree-app/src/prompts.ts)
- [packages/create-spree-app/src/scaffold.ts](packages/create-spree-app/src/scaffold.ts)
- [packages/create-spree-app/src/storefront.ts](packages/create-spree-app/src/storefront.ts)
- [packages/create-spree-app/src/templates/env.ts](packages/create-spree-app/src/templates/env.ts)
- [packages/create-spree-app/src/templates/package-json.ts](packages/create-spree-app/src/templates/package-json.ts)
- [packages/create-spree-app/src/templates/readme.ts](packages/create-spree-app/src/templates/readme.ts)
- [packages/create-spree-app/src/types.ts](packages/create-spree-app/src/types.ts)
- [packages/create-spree-app/src/utils.ts](packages/create-spree-app/src/utils.ts)
- [packages/create-spree-app/tests/scaffold.test.ts](packages/create-spree-app/tests/scaffold.test.ts)
- [packages/create-spree-app/tests/templates.test.ts](packages/create-spree-app/tests/templates.test.ts)
- [scripts/docker-compose.edge.yml](scripts/docker-compose.edge.yml)
- [scripts/server-setup.sh](scripts/server-setup.sh)

</details>



This document covers the installation and initial configuration of Spree Commerce. It describes system requirements, project scaffolding via `create-spree-app`, the `@spree/cli` management commands (`init`, `dev`, `build`, `eject`, `migrate`, `api`), the Docker-based local stack, and adding Spree to an existing Rails application.

---

## System Requirements

Spree requires the following system-level dependencies for local development and production deployments:

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| Ruby | 3.3.0 | Application runtime [`spree/core/lib/spree/core/version.rb:1-8`]() |
| Node.js | 24+ | Workspace scripts and TypeScript packages [`packages/create-spree-app/package.json:60-62`]() |
| Docker | Latest | Containerized services (PostgreSQL, Meilisearch) [`docs/developer/getting-started/quickstart.mdx:32-32`]() |
| PostgreSQL | 15+ | Primary relational database (`packages/create-spree-app/CHANGELOG.md`) |

Sources: `[spree/core/lib/spree/core/version.rb:1-7]()`, `[docs/developer/getting-started/quickstart.mdx:32-32]()`

---

## Scaffolding with `create-spree-app`

The fastest way to initialize a Spree project is using the official scaffolding package. It provisions a full backend API, React admin dashboard, optional marketplace seller panel, Next.js storefront, and Docker configuration [`docs/developer/getting-started/quickstart.mdx:7-23]()`.

```bash
npx create-spree-app@latest my-store
```

### Generated Project Layout

`create-spree-app` generates the following directory structure:

```text
my-store/
├── server/                   # The Spree API (Rails app from spree-starter)
├── apps/
│   ├── dashboard/            # React/Vite Admin Dashboard
│   ├── seller-dashboard/     # Marketplace Seller Panel
│   └── storefront/           # Next.js Storefront
├── .env                      # Environment variables, ports, and secrets
├── .spree/                   # CLI credentials (gitignored, created on first run)
├── docker-compose.yml        # Prebuilt Docker container stack
├── docker-compose.dev.yml    # Alternative local build configuration
└── package.json              # Workspace scripts and pinned @spree/cli
```

Sources: `[docs/developer/getting-started/quickstart.mdx:25-43]()`, `[docs/developer/create-spree-app/quickstart.mdx:61-91]()`

---

## Natural Language to Code Entity Space: Installation & Scaffolding

```mermaid
graph TD
    subgraph "Scaffolding Space"
        CSA["create-spree-app"]
        Scaffold["scaffold.ts"]
        Templates["src/templates/"]
    end

    subgraph "CLI & Initialization Space"
        CLI["@spree/cli"]
        InitCmd["commands/init.ts"]
        Docker["docker.ts"]
    end

    CSA -- "1. Run Scaffolding" --> Scaffold
    Scaffold -- "2. Generate Files" --> Templates
    CLI -- "3. Execute Init" --> InitCmd
    InitCmd -- "4. Manage Services" --> Docker
```

Sources: `[packages/create-spree-app/src/index.ts]()`, `[packages/cli/src/commands/init.ts:31-52]()`

---

## The Spree CLI (`@spree/cli`)

Projects scaffolded with `create-spree-app` include `@spree/cli` as a dependency (`[packages/cli/src/index.ts:37-133]()`). The CLI manages container lifecycles, database migrations, and direct Admin API queries.

| Command | Description |
|---------|-------------|
| `spree init` | First-run setup: starts Docker containers, runs database seeds, and configures API keys (`[packages/cli/src/commands/init.ts:31-52]()`) |
| `spree dev` | Boots the Docker stack in the foreground and starts the dashboard dev server (`[docs/developer/cli/quickstart.mdx:53-60]()`) |
| `spree stop` | Stops all Docker services while preserving database volumes (`[docs/developer/cli/quickstart.mdx:62-68]()`) |
| `spree build` | Rebuilds the development image after `Dockerfile` modifications (`[docs/developer/cli/quickstart.mdx:80-88]()`) |
| `spree eject` | Switches from prebuilt Docker images to local building from `server/` (`[docs/developer/cli/quickstart.mdx:121-127]()`) |
| `spree migrate` | Executes pending ActiveRecord database migrations (`[packages/cli/src/commands/migrate.ts]()`) |
| `spree api` | Queries the Admin API directly from the command line (`[packages/cli/src/commands/api.ts]()`) |
| `spree upgrade` | Upgrades Spree gems, packages, migrations, and data backfills (`[packages/cli/src/commands/upgrade.ts:43-60]()`) |

Sources: `[packages/cli/src/index.ts:37-133]()`, `[docs/developer/cli/quickstart.mdx:41-153]()`

---

## Natural Language to Code Entity Space: CLI Execution Architecture

```mermaid
graph LR
    subgraph "CLI Command Registry"
        Index["packages/cli/src/index.ts"]
        Init["commands/init.ts"]
        Upgrade["commands/upgrade.ts"]
        Api["commands/api.ts"]
    end

    subgraph "Docker & Backend Operations"
        DockerOps["packages/cli/src/docker.ts"]
        Backend["server/ (Rails API)"]
    end

    Index -- "Registers" --> Init
    Index -- "Registers" --> Upgrade
    Index -- "Registers" --> Api
    Init -- "Calls" --> DockerOps
    Upgrade -- "Calls" --> DockerOps
    DockerOps -- "Manages" --> Backend
```

Sources: `[packages/cli/src/index.ts:37-133]`, `[packages/cli/src/docker.ts:7-16]()`

---

## Docker-based Local Stack

The default `docker-compose.yml` orchestrates the local development environment (`[docs/developer/create-spree-app/quickstart.mdx:78-101]()`):

- **Spree Backend (`web`)**: Runs the Rails API container (`ghcr.io/spree/spree:latest` or local build), handling background jobs in-process via Solid Queue.
- **PostgreSQL**: Primary database service with persistent named volumes.
- **Meilisearch**: Full-text search engine for catalog indexing.

### First-Run Initialization Logic (`runFirstRunSetup`)

When executing `spree init` or `spree dev` on a fresh project, `[packages/cli/src/commands/init.ts:61-164]()` executes:
1. Pulls the latest container images (`[packages/cli/src/commands/init.ts:81-82]()`).
2. Primes the shared `bundle_cache` volume to avoid race conditions (`[packages/cli/src/commands/init.ts:98]()`).
3. Boots services via `docker compose up -d` (`[packages/cli/src/commands/init.ts:99]()`).
4. Waits for health checks to pass (`[packages/cli/src/commands/init.ts:102-104]()`).
5. Seeds the database and generates initial credentials (`[packages/cli/src/commands/init.ts:106-121]()`).
6. Mints API keys and writes environment configurations (`[packages/cli/src/commands/init.ts:127-135]()`).

Sources: `[docs/developer/create-spree-app/quickstart.mdx:78-101]()`, `[packages/cli/src/commands/init.ts:61-164]()`

---

## Adding Spree to an Existing Rails App

For existing Rails applications, Spree can be integrated manually via its installation template:

```bash
rails new my_store -d postgresql
# Inside the Rails app root, or via template:
rails app:template LOCATION=https://raw.githubusercontent.com/spree/spree/main/spree/template.rb
```

This template adds Spree engine dependencies (`spree_core`, `spree_api`, `spree_dashboard`), mounts the routing engines in `config/routes.rb`, creates required initializers under `config/initializers/spree.rb`, and executes database migrations.

Sources: `[docs/developer/getting-started/quickstart.mdx:33-45]()`

---

# Page: Monorepo and Package Layout

# Monorepo and Package Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [packages/admin-sdk/CHANGELOG.md](packages/admin-sdk/CHANGELOG.md)
- [packages/admin-sdk/package.json](packages/admin-sdk/package.json)
- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/create-spree-app/CHANGELOG.md](packages/create-spree-app/CHANGELOG.md)
- [packages/create-spree-app/package.json](packages/create-spree-app/package.json)
- [packages/dashboard-core/CHANGELOG.md](packages/dashboard-core/CHANGELOG.md)
- [packages/dashboard-core/package.json](packages/dashboard-core/package.json)
- [packages/dashboard-plugin-example/package.json](packages/dashboard-plugin-example/package.json)
- [packages/dashboard-starter/package.json](packages/dashboard-starter/package.json)
- [packages/dashboard-ui/CHANGELOG.md](packages/dashboard-ui/CHANGELOG.md)
- [packages/dashboard-ui/package.json](packages/dashboard-ui/package.json)
- [packages/dashboard/CHANGELOG.md](packages/dashboard/CHANGELOG.md)
- [packages/dashboard/package.json](packages/dashboard/package.json)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/seller-dashboard-starter/package.json](packages/seller-dashboard-starter/package.json)
- [packages/seller-dashboard/CHANGELOG.md](packages/seller-dashboard/CHANGELOG.md)
- [packages/seller-dashboard/package.json](packages/seller-dashboard/package.json)
- [packages/seller-sdk/CHANGELOG.md](packages/seller-sdk/CHANGELOG.md)
- [packages/seller-sdk/package.json](packages/seller-sdk/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



## Purpose and Scope
This document describes the architectural layout, package boundaries, dependency management via pnpm catalogs and Turborepo task orchestration, and the versioning/changeset workflow utilized across the TypeScript packages within the Spree Commerce codebase (`https://github.com/spree/spree`).

Sources: [package.json:1-67](), [pnpm-lock.yaml:7-171]()

---

## Workspace Topology & Turborepo Pipeline
Spree uses a pnpm workspace combined with Turborepo (`turbo`) to manage its multi-package TypeScript environment. The root `package.json` defines global scripts that delegate workspace-wide tasks—such as building, type-checking, linting, and testing—to individual packages based on their dependency graphs.

```mermaid
graph TD
    subgraph "Root Workspace [package.json]"
        Root[RootWorkspace] -->|"turbo dev"| TurboDev[TurboDevTask]
        Root -->|"turbo build"| TurboBuild[TurboBuildTask]
        Root -->|"turbo test"| TurboTest[TurboTestTask]
    end

    subgraph "Workspace Packages"
        TurboDev --> CLI["@spree/cli [packages/cli]"]
        TurboDev --> Dashboard["@spree/dashboard [packages/dashboard]"]
        TurboBuild --> SDK["@spree/sdk [packages/sdk]"]
        TurboBuild --> AdminSDK["@spree/admin-sdk [packages/admin-sdk]"]
        TurboTest --> Core["@spree/dashboard-core [packages/dashboard-core]"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Root,TurboDev,TurboBuild,TurboTest,CLI,Dashboard,SDK,AdminSDK,Core default;
```
*Figure 1: Root workspace pipeline orchestration mapping Turborepo task runners to concrete workspace packages.*

Sources: [package.json:1-67](), [packages/cli/package.json:1-69]()

---

## pnpm Catalogs & Dependency Management
Dependency versions across the repository are governed by pnpm catalogs specified in `pnpm-lock.yaml`. This guarantees consistent versions for shared libraries (such as React, TanStack query/router, Biome, and Zod) across all packages without requiring manual version synchronization in every sub-package `package.json`.

```mermaid
graph TD
    subgraph "Catalog Definition"
        Lock["pnpm-lock.yaml [catalogs.default]"]
    end

    subgraph "Workspace Consumers"
        Lock -->|"catalog:"| SDKPkg["@spree/sdk [packages/sdk/package.json]"]
        Lock -->|"catalog:"| CliPkg["@spree/cli [packages/cli/package.json]"]
        Lock -->|"catalog:"| DashPkg["@spree/dashboard [packages/dashboard/package.json]"]
        Lock -->|"catalog:"| CorePkg["@spree/dashboard-core [packages/dashboard-core/package.json]"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Lock,SDKPkg,CliPkg,DashPkg,CorePkg default;
```
*Figure 2: Dependency distribution model using pnpm catalogs for centralized version control.*

Sources: [pnpm-lock.yaml:7-171](), [packages/sdk/package.json:95-106]()

---

## Package Boundaries and Architecture
The repository segregates functionality into specialized functional packages under `packages/`:

| Package Name | Directory | Role & Description |
| :--- | :--- | :--- |
| `@spree/sdk` | `packages/sdk` | Store API v3 client, generated types, Zod schemas, and money/webhook helpers. |
| `@spree/sdk-core` | `packages/sdk-core` | Low-level HTTP client primitives and code-generation scripts shared by SDKs. |
| `@spree/admin-sdk` | `packages/admin-sdk` | Admin API v3 client used by the dashboard and admin tooling. |
| `@spree/seller-sdk` | `packages/seller-sdk` | Seller API v3 client used by the marketplace seller panel. |
| `@spree/dashboard` | `packages/dashboard` | React admin app shell, routes, resource hooks, and locale dictionaries. |
| `@spree/dashboard-core` | `packages/dashboard-core` | Dashboard framework registries, providers, and extension APIs (`defineDashboardPlugin`). |
| `@spree/dashboard-ui` | `packages/dashboard-ui` | Design system primitives based on shadcn/ui and Tailwind tokens. |
| `@spree/cli` | `packages/cli` | Command-line utility (`spree`) for project management, testing, and extensions. |
| `create-spree-app` | `packages/create-spree-app` | Scaffolding tool for generating new Spree Commerce projects. |

Sources: [packages/sdk/package.json:1-122](), [packages/dashboard/package.json:1-130](), [packages/dashboard-core/package.json:1-101](), [packages/dashboard-ui/package.json:1-110](), [packages/cli/package.json:1-69]()

---

## Versioning and Changesets
Spree uses `@changesets/cli` to manage package versioning, generate changelogs, and publish `@spree/*` packages. 

From Spree version 6.0 onward, the frontend packages (`@spree/sdk`, `@spree/admin-sdk`, `@spree/seller-sdk`, `@spree/dashboard`, etc.) synchronize their major and minor versions directly with the underlying Ruby Spree gems. Changesets are added via `pnpm changeset` during PR creation, and release scripts coordinate version bumps via `node scripts/version-packages.mjs`.

Sources: [package.json:46-48](), [packages/sdk/CHANGELOG.md:1-48](), [packages/cli/CHANGELOG.md:1-56]()

---

# Page: API Layer

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/admin.yaml](docs/api-reference/admin.yaml)
- [docs/api-reference/store-api/rate-limitting.mdx](docs/api-reference/store-api/rate-limitting.mdx)
- [docs/api-reference/store.yaml](docs/api-reference/store.yaml)
- [docs/developer/customization/permissions.mdx](docs/developer/customization/permissions.mdx)
- [packages/admin-sdk/src/admin-client.ts](packages/admin-sdk/src/admin-client.ts)
- [packages/admin-sdk/src/params.ts](packages/admin-sdk/src/params.ts)
- [packages/admin-sdk/src/types/generated/index.ts](packages/admin-sdk/src/types/generated/index.ts)
- [packages/admin-sdk/src/types/index.ts](packages/admin-sdk/src/types/index.ts)
- [packages/dashboard/src/locales/ar.json](packages/dashboard/src/locales/ar.json)
- [packages/dashboard/src/locales/de.json](packages/dashboard/src/locales/de.json)
- [packages/dashboard/src/locales/en.json](packages/dashboard/src/locales/en.json)
- [packages/dashboard/src/locales/es.json](packages/dashboard/src/locales/es.json)
- [packages/dashboard/src/locales/fr.json](packages/dashboard/src/locales/fr.json)
- [packages/dashboard/src/locales/pl.json](packages/dashboard/src/locales/pl.json)
- [packages/dashboard/src/locales/zh-CN.json](packages/dashboard/src/locales/zh-CN.json)
- [spree/api/app/controllers/concerns/spree/api/v3/api_key_authentication.rb](spree/api/app/controllers/concerns/spree/api/v3/api_key_authentication.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/channel_resolution.rb](spree/api/app/controllers/concerns/spree/api/v3/channel_resolution.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/rate_limit_headers.rb](spree/api/app/controllers/concerns/spree/api/v3/rate_limit_headers.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/security_headers.rb](spree/api/app/controllers/concerns/spree/api/v3/security_headers.rb)
- [spree/api/app/controllers/spree/api/v3/base_controller.rb](spree/api/app/controllers/spree/api/v3/base_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/auth_controller.rb](spree/api/app/controllers/spree/api/v3/store/auth_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/base_controller.rb](spree/api/app/controllers/spree/api/v3/store/base_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/resource_controller.rb](spree/api/app/controllers/spree/api/v3/store/resource_controller.rb)
- [spree/api/config/routes.rb](spree/api/config/routes.rb)
- [spree/api/lib/spree/api/dependencies.rb](spree/api/lib/spree/api/dependencies.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/admin_authentication_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/admin_authentication_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/channel_resolution_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/channel_resolution_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/rate_limiting_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/rate_limiting_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/security_headers_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/security_headers_spec.rb)
- [spree/api/spec/requests/spree/api/v3/deleted_store_api_keys_spec.rb](spree/api/spec/requests/spree/api/v3/deleted_store_api_keys_spec.rb)
- [spree/core/config/locales/en.yml](spree/core/config/locales/en.yml)

</details>



The API Layer provides a comprehensive suite of high-performance, version 3 interfaces for interacting with Spree Commerce. Designed around an API-first and headless architecture, Spree separates customer-facing storefront operations, administrative controls, and multi-vendor seller management into distinct, dedicated API surfaces backed by shared controller infrastructure, comprehensive OpenAPI specifications, and type-safe TypeScript SDKs.

For detailed documentation on each specific surface, refer to the child pages:
- [Storefront API](#2.1) — Customer API v3 (`/api/v3/store`), catalogs, carts, checkout, and legacy v2.
- [Admin API](#2.2) — Administrative API v3 (`/api/v3/admin`), resource controllers, Ransack filters, and reporting.
- [Seller API](#2.3) — Vendor-facing API v3 (`/api/v3/seller`), listings, fulfillments, and permissions.
- [TypeScript SDKs](#2.4) — Client libraries (`@spree/sdk`, `@spree/admin-sdk`, `@spree/seller-sdk`, `@spree/sdk-core`).
- [Authentication and Authorization](#2.5) — JWT auth, cookies, API keys, scopes, and CanCanCan permissions.

---

## 1. API Surfaces Architecture

Spree v3 organizes its endpoints into three primary namespaces under `spree_api`, each optimized for a distinct actor in the commerce ecosystem.

```mermaid
graph TD
    subgraph "API Surfaces v3"
        Store["Store API v3 (/api/v3/store)"]
        Admin["Admin API v3 (/api/v3/admin)"]
        Seller["Seller API v3 (/api/v3/seller)"]
    end

    subgraph "Routing and Controllers"
        StoreRoutes["spree/api/config/routes.rb"]
        BaseController["Spree::Api::V3::BaseController"]
    end

    Store --> StoreRoutes
    Admin --> StoreRoutes
    Seller --> StoreRoutes
    StoreRoutes --> BaseController
```
Sources: [spree/api/config/routes.rb:1-143]()

- **Store API v3**: Tailored for shoppers and frontend applications, handling product browsing, disjunctive faceting, cart management, checkout execution, and customer self-service [spree/api/config/routes.rb:5-125]().
- **Admin API v3**: Powers the React admin dashboard and server-to-server operations, offering robust resource controllers, bulk imports/exports, reporting metrics, and custom field handling.
- **Seller API v3**: Enables multi-vendor workflows, allowing external sellers to manage their own catalogs, digital assets, fulfillment methods, and orders.

For deep dives into each API, see [Storefront API](#2.1), [Admin API](#2.2), and [Seller API](#2.3).

---

## 2. Shared Controller Infrastructure & OpenAPI Specs

All v3 API endpoints inherit from a unified controller foundation within `spree_api`. This infrastructure standardizes error handling, request parameter transformations, rate limiting, channel/market resolution, and security headers.

- **OpenAPI Specifications**: Automated specs are maintained under `docs/api-reference/` for both store and admin surfaces, defining request bodies, headers, and consistent JSON error formats [docs/api-reference/admin.yaml:1-40](), [docs/api-reference/store.yaml:1-40]().
- **Error Consistency**: Errors adhere to a strict structure containing error codes, messages, and validation details [docs/api-reference/admin.yaml:28-39]().

Sources: [docs/api-reference/admin.yaml:1-40](), [docs/api-reference/store.yaml:1-40]()

---

## 3. TypeScript SDKs Ecosystem

To ensure end-to-end type safety when interacting with Spree APIs, the monorepo provides a modular suite of TypeScript packages under `packages/`.

```mermaid
graph LR
    subgraph "TypeScript SDK Packages"
        Core["@spree/sdk-core"]
        StoreSDK["@spree/sdk"]
        AdminSDK["@spree/admin-sdk"]
        SellerSDK["@spree/seller-sdk"]
    end

    subgraph "API Endpoints"
        StoreV3["/api/v3/store"]
        AdminV3["/api/v3/admin"]
        SellerV3["/api/v3/seller"]
    end

    StoreSDK --> StoreV3
    AdminSDK --> AdminV3
    SellerSDK --> SellerV3
    StoreSDK --> Core
    AdminSDK --> Core
    SellerSDK --> Core
```
Sources: [packages/admin-sdk/src/admin-client.ts:1-25]()

- **`@spree/sdk-core`**: Provides shared utilities, list parameters transformation, pagination metadata, and preference schemas [packages/admin-sdk/src/params.ts:1-15]().
- **`@spree/sdk` & `@spree/admin-sdk`**: Offer tailored client constructors, generated filter/sort types, and helper methods for authentication, carts, and resource querying [packages/admin-sdk/src/admin-client.ts:1-50]().

For implementation details, code samples, and type extension mechanisms, see [TypeScript SDKs](#2.4).

---

## 4. Authentication and Authorization

Spree supports hybrid authentication strategies tailored to the actor type and security requirements:

- **Customers**: Authenticate via email/password or third-party providers (e.g., Auth0, Okta, Firebase) against `/api/v3/store/auth/login`, receiving JWT access tokens and secure HttpOnly refresh tokens [docs/api-reference/store.yaml:43-110]().
- **Administrators**: Authenticate via secret API keys (`x-spree-api-key` header) or admin user sessions with scoped RBAC and CanCanCan authorization rules [docs/api-reference/admin.yaml:12-27]().

For full details on token rotation, OAuth discovery, scoping, and staff permissions, see [Authentication and Authorization](#2.5).

---

# Page: Storefront API

# Storefront API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/admin-api/querying.mdx](docs/api-reference/admin-api/querying.mdx)
- [docs/api-reference/store-api/querying.mdx](docs/api-reference/store-api/querying.mdx)
- [docs/api-reference/store-api/rate-limitting.mdx](docs/api-reference/store-api/rate-limitting.mdx)
- [docs/developer/core-concepts/search-filtering.mdx](docs/developer/core-concepts/search-filtering.mdx)
- [docs/developer/customization/permissions.mdx](docs/developer/customization/permissions.mdx)
- [docs/plans/6.0-typed-filters.md](docs/plans/6.0-typed-filters.md)
- [packages/dashboard/src/components/spree/setup-tasks/store-address-task.tsx](packages/dashboard/src/components/spree/setup-tasks/store-address-task.tsx)
- [packages/seller-dashboard/src/components/seller-address-card.tsx](packages/seller-dashboard/src/components/seller-address-card.tsx)
- [packages/seller-dashboard/src/components/seller-business-card.tsx](packages/seller-dashboard/src/components/seller-business-card.tsx)
- [packages/seller-dashboard/src/components/seller-returns-location-card.tsx](packages/seller-dashboard/src/components/seller-returns-location-card.tsx)
- [packages/seller-dashboard/src/pages/profile.tsx](packages/seller-dashboard/src/pages/profile.tsx)
- [packages/seller-dashboard/src/pages/team.tsx](packages/seller-dashboard/src/pages/team.tsx)
- [packages/seller-dashboard/src/routes/__root.tsx](packages/seller-dashboard/src/routes/__root.tsx)
- [spree/api/app/controllers/concerns/spree/api/v3/api_key_authentication.rb](spree/api/app/controllers/concerns/spree/api/v3/api_key_authentication.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/channel_resolution.rb](spree/api/app/controllers/concerns/spree/api/v3/channel_resolution.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/current_password_confirmation.rb](spree/api/app/controllers/concerns/spree/api/v3/current_password_confirmation.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/rate_limit_headers.rb](spree/api/app/controllers/concerns/spree/api/v3/rate_limit_headers.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/security_headers.rb](spree/api/app/controllers/concerns/spree/api/v3/security_headers.rb)
- [spree/api/app/controllers/spree/api/v3/admin/products/variants_controller.rb](spree/api/app/controllers/spree/api/v3/admin/products/variants_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/products_controller.rb](spree/api/app/controllers/spree/api/v3/admin/products_controller.rb)
- [spree/api/app/controllers/spree/api/v3/base_controller.rb](spree/api/app/controllers/spree/api/v3/base_controller.rb)
- [spree/api/app/controllers/spree/api/v3/resource_controller.rb](spree/api/app/controllers/spree/api/v3/resource_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/auth_controller.rb](spree/api/app/controllers/spree/api/v3/store/auth_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/base_controller.rb](spree/api/app/controllers/spree/api/v3/store/base_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/customers_controller.rb](spree/api/app/controllers/spree/api/v3/store/customers_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/newsletter_subscribers_controller.rb](spree/api/app/controllers/spree/api/v3/store/newsletter_subscribers_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/products/filters_controller.rb](spree/api/app/controllers/spree/api/v3/store/products/filters_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/products_controller.rb](spree/api/app/controllers/spree/api/v3/store/products_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/resource_controller.rb](spree/api/app/controllers/spree/api/v3/store/resource_controller.rb)
- [spree/api/app/serializers/spree/api/v3/product_filters_serializer.rb](spree/api/app/serializers/spree/api/v3/product_filters_serializer.rb)
- [spree/api/app/services/spree/api/v3/filters_aggregator.rb](spree/api/app/services/spree/api/v3/filters_aggregator.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/admin_authentication_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/admin_authentication_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/channel_resolution_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/channel_resolution_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/rate_limiting_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/rate_limiting_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/security_headers_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/security_headers_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/products_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/products_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/seller/invitation_acceptances_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/seller/invitation_acceptances_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/customers_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/customers_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/products/filters_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/products/filters_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/products_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/products_controller_spec.rb)
- [spree/api/spec/requests/spree/api/v3/deleted_store_api_keys_spec.rb](spree/api/spec/requests/spree/api/v3/deleted_store_api_keys_spec.rb)
- [spree/api/spec/services/spree/api/v3/filters_aggregator_spec.rb](spree/api/spec/services/spree/api/v3/filters_aggregator_spec.rb)
- [spree/core/app/models/concerns/spree/account_lockout.rb](spree/core/app/models/concerns/spree/account_lockout.rb)
- [spree/core/app/models/concerns/spree/product_scopes.rb](spree/core/app/models/concerns/spree/product_scopes.rb)
- [spree/core/app/models/spree/authentication/lockout.rb](spree/core/app/models/spree/authentication/lockout.rb)
- [spree/core/app/models/spree/authentication/strategies/email_password_strategy.rb](spree/core/app/models/spree/authentication/strategies/email_password_strategy.rb)
- [spree/core/app/models/spree/product.rb](spree/core/app/models/spree/product.rb)
- [spree/core/app/models/spree/variant.rb](spree/core/app/models/spree/variant.rb)
- [spree/core/db/migrate/20260728000000_create_spree_customers_and_admin_users.rb](spree/core/db/migrate/20260728000000_create_spree_customers_and_admin_users.rb)
- [spree/core/lib/spree/testing_support/factories/user_factory.rb](spree/core/lib/spree/testing_support/factories/user_factory.rb)
- [spree/core/spec/models/spree/authentication/strategies/email_password_strategy_spec.rb](spree/core/spec/models/spree/authentication/strategies/email_password_strategy_spec.rb)
- [spree/core/spec/models/spree/product/scopes_spec.rb](spree/core/spec/models/spree/product/scopes_spec.rb)
- [spree/core/spec/models/spree/product_spec.rb](spree/core/spec/models/spree/product_spec.rb)
- [spree/core/spec/models/spree/variant_spec.rb](spree/core/spec/models/spree/variant_spec.rb)
- [spree/core/spec/support/shared_examples/account_lockout.rb](spree/core/spec/support/shared_examples/account_lockout.rb)

</details>



The Storefront API provides customer-facing endpoints for headless commerce applications. It enables client integrations to browse catalogs, filter products, manage shopping carts, complete checkouts, handle customer accounts, access digital download links, and manage newsletter subscriptions. Spree maintains two generations of this surface: the modern **Store API v3** (`/api/v3/store`), optimized for the TypeScript SDKs with a flattened REST structure, and the legacy **Storefront API v2** (`/api/v2/storefront`), which follows the JSON:API specification.

---

## 1. Architecture Overview

The Store API v3 controllers inherit from `Spree::Api::V3::Store::ResourceController` and `Spree::Api::V3::Store::BaseController`, leveraging shared routing, tenant scoping, search providers, and caching layers [spree/api/app/controllers/spree/api/v3/store/products_controller.rb:1-10](), [spree/api/app/controllers/spree/api/v3/store/resource_controller.rb:1-5]().

```mermaid
graph TD
    Client["ClientApplication"] -->|REST| StoreV3["StoreAPIV3"]
    Client -->|JSON:API| StoreV2["StorefrontAPIV2"]
    
    subgraph "API Layer"
        StoreV3 --> BaseCtrl["Spree::Api::V3::Store::BaseController"]
        BaseCtrl --> ResCtrl["Spree::Api::V3::Store::ResourceController"]
    end

    subgraph "Domain & Search"
        ResCtrl --> Search["Spree::SearchProvider::Base"]
        ResCtrl --> CartSvc["Cart & Checkout Services"]
    end

    Search --> DB[("PostgreSQL Database")]
    CartSvc --> DB
```
Sources: [spree/api/app/controllers/spree/api/v3/store/products_controller.rb:1-10](), [spree/api/app/controllers/spree/api/v3/store/resource_controller.rb:1-5]()

---

## 2. Store API v3 (`/api/v3/store`)

The Store API v3 exposes standardized RESTful endpoints under `/api/v3/store`. All responses utilize prefixed IDs (`prod_...`, `cart_...`, `cust_...`) and a flattened data payload structure [spree/core/app/models/spree/product.rb:19-20]().

### Products, Filters, Categories, and Collections
- **Products**: Endpoint `GET /api/v3/store/products` and `GET /api/v3/store/products/:id` resolves products by slug or prefixed ID, applying localized storefront scopes, channel publication checks, and catalog narrowing [spree/api/app/controllers/spree/api/v3/store/products_controller.rb:28-46]().
- **Filters**: Endpoint `GET /api/v3/store/products/filters` powers faceted search by aggregating available price ranges, stock availability, category trees, and option types [docs/developer/core-concepts/search-filtering.mdx:184-220]().
- **Categories & Collections**: Replaces legacy taxons with hierarchical `Spree::Category` models and flat `Spree::Collection` groupings [spree/core/app/models/concerns/spree/product_scopes.rb:112-151]().

```mermaid
sequenceDiagram
    participant SDK as "@spree/sdk"
    participant Ctrl as "ProductsController"
    participant Svc as "SearchProvider"
    participant DB as "PostgreSQL"

    SDK->>Ctrl: GET /api/v3/store/products?q[in_category]=ctg_123
    Ctrl->>Svc: search_and_filter(scope, query, filters)
    Svc->>DB: SELECT * FROM spree_products JOIN spree_product_categories ...
    DB-->>Svc: Product Records
    Svc-->>Ctrl: Paginated Results & Pagy
    Ctrl-->>SDK: { data: [...], meta: {...} }
```
Sources: [spree/api/app/controllers/spree/api/v3/store/products_controller.rb:68-83](), [docs/developer/core-concepts/search-filtering.mdx:1-30]()

### Carts, Checkout, Customers, Digital Links, and Newsletter
- **Carts & Checkout**: Endpoints manage the split between mutable shopping carts (`Spree::Cart`) and immutable finalized orders (`Spree::Order`), handling line item additions, quantity updates, and checkout workflow progression [spree/api/config/routes.rb:33-49]().
- **Customers**: Endpoints under `/api/v3/store/customers/me` manage authenticated customer profiles, address books, order histories, and store credit balances [spree/api/app/controllers/spree/api/v3/store/customers_controller.rb:1-15]().
- **Digital Links**: Exposes download tokens and asset verification rules for digital product variants.
- **Newsletter**: Endpoint `POST /api/v3/store/newsletter_subscribers` handles visitor email opt-ins [spree/api/app/controllers/spree/api/v3/store/newsletter_subscribers_controller.rb:1-10]().

Sources: [spree/api/app/controllers/spree/api/v3/store/customers_controller.rb:1-15](), [spree/api/app/controllers/spree/api/v3/store/newsletter_subscribers_controller.rb:1-10]()

---

## 3. Key Storefront Mechanisms

### Publishable Keys and Authentication
Client applications authenticate store requests using a publishable API key passed via the `x-spree-api-key` header. Authenticated customer flows use JSON Web Tokens (JWT) in the `Authorization: Bearer <token>` header, while guest cart operations rely on session tokens (`x-spree-token`) [docs/api-reference/store.yaml:16-24]().

### Rate Limiting and HTTP Caching
- **Rate Limiting**: Applied to sensitive endpoints (such as `/auth/login` and password resets) to mitigate abuse, returning standard rate limit headers [spree/api/app/controllers/concerns/spree/api/v3/rate_limit_headers.rb:1-10]().
- **HTTP Caching**: Guest GET requests utilize conditional HTTP caching (`ETag` and `Last-Modified`) built into `Spree::Api::V3::HttpCaching` and integrated into `Spree::Api::V3::ResourceController` [spree/api/app/controllers/spree/api/v3/resource_controller.rb:17-29]().

### Monetary Amounts and Error Handling
- **Monetary Amounts**: Prices are stored as high-precision decimals (`decimal(19,4)`) and associated with specific currencies (e.g., `USD`, `EUR`) via `Spree::Price` records [spree/core/app/models/concerns/spree/product_scopes.rb:17-25]().
- **Error Handling**: Standardized error responses return JSON payloads containing machine-readable error codes and descriptive messages [docs/api-reference/store.yaml:32-40]().

Sources: [spree/api/app/controllers/spree/api/v3/resource_controller.rb:17-29](), [spree/api/app/controllers/concerns/spree/api/v3/rate_limit_headers.rb:1-10]()

---

## 4. TypeScript SDK & Legacy v2

### TypeScript SDK Integration
The `@spree/sdk` package provides a fully typed client wrapper around the Store API v3, managing authentication headers, request serialization, and automated TypeScript definitions [packages/sdk/src/store-client.ts:51-67]().

### Legacy Storefront API v2
The legacy v2 API (`/api/v2/storefront`) remains available for backward compatibility, adhering strictly to the JSON:API specification and requiring `application/vnd.api+json` content-type headers [docs/api-reference/storefront.yaml:11-13]().

Sources: [packages/sdk/src/store-client.ts:51-67](), [docs/api-reference/storefront.yaml:1-21]()

---

# Page: Admin API

# Admin API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/admin-api/endpoints.mdx](docs/api-reference/admin-api/endpoints.mdx)
- [docs/developer/core-concepts/orders.mdx](docs/developer/core-concepts/orders.mdx)
- [packages/admin-sdk/examples/orders/cancel.ts](packages/admin-sdk/examples/orders/cancel.ts)
- [packages/admin-sdk/src/types/filters.generated.ts](packages/admin-sdk/src/types/filters.generated.ts)
- [packages/admin-sdk/src/types/generated/Cart.ts](packages/admin-sdk/src/types/generated/Cart.ts)
- [packages/admin-sdk/src/types/generated/Order.ts](packages/admin-sdk/src/types/generated/Order.ts)
- [packages/admin-sdk/src/types/generated/ProductType.ts](packages/admin-sdk/src/types/generated/ProductType.ts)
- [packages/admin-sdk/src/types/generated/ProductTypeCustomFieldDefinition.ts](packages/admin-sdk/src/types/generated/ProductTypeCustomFieldDefinition.ts)
- [packages/sdk-core/scripts/generate-filters.ts](packages/sdk-core/scripts/generate-filters.ts)
- [packages/sdk/src/types/filters.generated.ts](packages/sdk/src/types/filters.generated.ts)
- [packages/sdk/src/types/generated/Cart.ts](packages/sdk/src/types/generated/Cart.ts)
- [packages/sdk/src/types/generated/Order.ts](packages/sdk/src/types/generated/Order.ts)
- [packages/sdk/src/zod/generated/Cart.ts](packages/sdk/src/zod/generated/Cart.ts)
- [packages/sdk/src/zod/generated/Order.ts](packages/sdk/src/zod/generated/Order.ts)
- [packages/seller-sdk/src/types/filters.generated.ts](packages/seller-sdk/src/types/filters.generated.ts)
- [spree/api/app/controllers/concerns/spree/api/v3/admin/refund_authorization.rb](spree/api/app/controllers/concerns/spree/api/v3/admin/refund_authorization.rb)
- [spree/api/app/controllers/spree/api/v3/admin/allowed_origins_controller.rb](spree/api/app/controllers/spree/api/v3/admin/allowed_origins_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/orders/claims_controller.rb](spree/api/app/controllers/spree/api/v3/admin/orders/claims_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/orders/exchanges_controller.rb](spree/api/app/controllers/spree/api/v3/admin/orders/exchanges_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/orders/returns_controller.rb](spree/api/app/controllers/spree/api/v3/admin/orders/returns_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb](spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/product_types_controller.rb](spree/api/app/controllers/spree/api/v3/admin/product_types_controller.rb)
- [spree/api/app/serializers/spree/api/v3/admin/cart_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/cart_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/order_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/order_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/product_type_custom_field_definition_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/product_type_custom_field_definition_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/product_type_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/product_type_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/cart_serializer.rb](spree/api/app/serializers/spree/api/v3/cart_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/order_serializer.rb](spree/api/app/serializers/spree/api/v3/order_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/product_type_serializer.rb](spree/api/app/serializers/spree/api/v3/product_type_serializer.rb)
- [spree/api/app/services/spree/api/v3/filter_table.rb](spree/api/app/services/spree/api/v3/filter_table.rb)
- [spree/api/lib/spree/api/openapi/filter_documentation.rb](spree/api/lib/spree/api/openapi/filter_documentation.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/allowed_origins_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/allowed_origins_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/orders/claims_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/orders/claims_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/orders/exchanges_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/orders/exchanges_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/orders/returns_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/orders/returns_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/orders_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/orders_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/product_types_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/product_types_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/allowed_origins_spec.rb](spree/api/spec/integration/spree/api/v3/admin/allowed_origins_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/claims_spec.rb](spree/api/spec/integration/spree/api/v3/admin/claims_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/exchanges_spec.rb](spree/api/spec/integration/spree/api/v3/admin/exchanges_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/orders_spec.rb](spree/api/spec/integration/spree/api/v3/admin/orders_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/returns_spec.rb](spree/api/spec/integration/spree/api/v3/admin/returns_spec.rb)
- [spree/api/spec/services/spree/api/v3/filter_table_spec.rb](spree/api/spec/services/spree/api/v3/filter_table_spec.rb)
- [spree/core/app/services/spree/orders/build_fulfillments.rb](spree/core/app/services/spree/orders/build_fulfillments.rb)
- [spree/core/app/services/spree/orders/update.rb](spree/core/app/services/spree/orders/update.rb)
- [spree/core/app/workflows/spree/orders/cancel.rb](spree/core/app/workflows/spree/orders/cancel.rb)
- [spree/core/spec/models/spree/order/shipments_spec.rb](spree/core/spec/models/spree/order/shipments_spec.rb)
- [spree/core/spec/services/spree/orders/update_spec.rb](spree/core/spec/services/spree/orders/update_spec.rb)
- [spree/core/spec/workflows/spree/orders/cancel_spec.rb](spree/core/spec/workflows/spree/orders/cancel_spec.rb)

</details>



The Admin API v3 (`/api/v3/admin`) is Spree's administrative REST API, providing full CRUD operations, advanced transactional workflows, imports/exports, stock management, and reporting capabilities for back-office operators and the React admin dashboard. It is secured via bearer tokens and API keys, leveraging JSON serialization and generated TypeScript definitions (`@spree/admin-sdk`).

## Overview and Architecture

The Admin API v3 layer builds upon shared API infrastructure, routing administrative requests through namespaced resource controllers inheriting from `Spree::Api::V3::Admin::ResourceController`. Requests undergo authentication, scope enforcement (`admin_scope`), request validation via typed schemas (`Spree::Api::V3::RequestSchema`), execution via domain workflows or services, and serialization using V3 serializers.

```mermaid
graph TB
    subgraph "AdminClientSpace"
        ReactDashboard["Spree Admin Dashboard<br>@spree/admin-sdk"]
        ExternalTools["External ERP & Integrations"]
    end

    subgraph "AuthenticationLayer"
        ApiKeyHeader["x-spree-api-key<br>Secret Key Check"]
        BearerToken["Authorization: Bearer<br>Admin JWT Token"]
    end

    subgraph "CodeEntitySpace"
        Router["Rails Router<br>config/routes.rb"]
        BaseAdminController["Spree::Api::V3::Admin::BaseController"]
        ResourceController["Spree::Api::V3::Admin::ResourceController"]
        OrdersController["Spree::Api::V3::Admin::OrdersController"]
        CancelWorkflow["Spree::Orders::Cancel"]
        OrderSerializer["Spree::Api::V3::Admin::OrderSerializer"]
    end

    ReactDashboard --> ApiKeyHeader
    ReactDashboard --> BearerToken
    ExternalTools --> ApiKeyHeader
    ExternalTools --> BearerToken

    ApiKeyHeader --> Router
    BearerToken --> Router

    Router --> BaseAdminController
    BaseAdminController --> ResourceController
    ResourceController --> OrdersController
    OrdersController --> CancelWorkflow
    OrdersController --> OrderSerializer
```

Sources:
- [spree/api/spec/integration/spree/api/v3/admin/orders_spec.rb:1-35]()
- [spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb:1-10]()
- [spree/core/app/workflows/spree/orders/cancel.rb:1-12]()

---

## Resource Controllers and CRUD Operations

Administrative controllers under `Spree::Api::V3::Admin` inherit from `Spree::Api::V3::Admin::ResourceController`. This base controller establishes standard behaviors for resource scoping, pagination, Ransack filtering, and error rendering.

### Scoped Resources and Actions
Controllers declare their target model scoping using `scoped_resource` [spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb:9](). Standard REST actions (`index`, `show`, `create`, `update`, `destroy`) automatically apply store constraints, permission checks via CanCanCan (`authorize!`), and database locking where required [spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb:93-125]().

```mermaid
graph LR
    subgraph "ControllerExecution"
        Req["HTTP Request"] --> Auth["authorize! action, model"]
        Auth --> Scoped["scoped_resource :orders"]
        Scoped --> Service["Domain Service / Workflow"]
        Service --> Render["Serialize & Render JSON"]
    end
```

Sources:
- [spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb:5-10]()
- [spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb:92-125]()

---

## Orders, Line Items, and Workflows

The `Spree::Api::V3::Admin::OrdersController` manages draft creation, item updates, completion, cancellation, and returns authorization [spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb:5-90]().

### Order Lifecycle and Cancellation Workflow
When an order is canceled via `PATCH /api/v3/admin/orders/:id/cancel`, `Spree::Orders::Cancel` orchestrates the transaction:
1. Validates cancellability and verifies that cancellation reasons belong to the store [spree/core/app/workflows/spree/orders/cancel.rb:39-42]().
2. Updates order status and canceler metadata inside an Active Record transaction [spree/core/app/workflows/spree/orders/cancel.rb:55-59]().
3. Cancels fulfillments and restores allocated stock [spree/core/app/workflows/spree/orders/cancel.rb:57]().
4. Settles payments externally via gateway calls and voids tax documents [spree/core/app/workflows/spree/orders/cancel.rb:61-63]().
5. Publishes the `order.canceled` event [spree/core/app/workflows/spree/orders/cancel.rb:66]().

```mermaid
sequenceDiagram
    participant AdminCtrl as "Spree::Api::V3::Admin::OrdersController"
    participant CancelFlow as "Spree::Orders::Cancel"
    participant DB as "ActiveRecord Transaction"
    participant Gateway as "Payment Gateway / Tax Provider"

    AdminCtrl->>CancelFlow: call(order: @resource, params: cancel_params)
    CancelFlow->>CancelFlow: ensure_cancellable & ensure_reason_belongs_to_store
    CancelFlow->>DB: mark_canceled & cancel_fulfillments
    DB-->>CancelFlow: transaction committed
    CancelFlow->>Gateway: notify_fulfillment_providers & settle_payments & void_tax
    CancelFlow->>CancelFlow: publish_event('order.canceled')
    CancelFlow-->>AdminCtrl: success(order.reload)
```

Sources:
- [spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb:76-86]()
- [spree/core/app/workflows/spree/orders/cancel.rb:10-70]()
- [spree/api/spec/controllers/spree/api/v3/admin/orders_controller_spec.rb:10-46]()

---

## Products, Variants, Custom Fields, and Catalog Management

Products and variant management endpoints support nested option types, variant generation, media attachments, and flexible custom fields (metafields). Custom field definitions dictate validation, namespace scoping, and storefront visibility.

Sources:
- [packages/admin-sdk/src/types/generated/Order.ts:1-110]()
- [packages/admin-sdk/src/types/filters.generated.ts:102-109]()

---

## Imports, Exports, and Stock Levels

The Admin API provides endpoints for bulk CSV imports and exports, stock location adjustments, and stock level tracking across multiple inventory locations. Import jobs progress through typed statuses (`pending`, `mapping`, `processing`, `completed`, `failed`) [packages/seller-sdk/src/types/filters.generated.ts:46-50]().

Sources:
- [packages/seller-sdk/src/types/filters.generated.ts:46-54]()

---

## Dashboard, Reporting, and Analytics Endpoints

Dashboard reporting endpoints aggregate order totals, sales metrics, and fulfillment statuses for consumption by the React admin dashboard. Saved reports and metrics are accessible under administrative namespaces with strict `admin` token scope requirements.

Sources:
- [spree/api/spec/integration/spree/api/v3/admin/orders_spec.rb:10-35]()

---

## Ransack Filters, Typed Filters, and Pagination

Listing endpoints accept Ransack query parameters under the `q[...]` namespace. The Admin SDK types these filters using generated TypeScript definitions (`@spree/admin-sdk/src/types/filters.generated.ts`), supporting text matching, range filters, enum filters, and prefixed ID filters [packages/admin-sdk/src/types/filters.generated.ts:1-110]().

### Filter Types Example
- **Text Filters**: `email_cont`, `number_eq` [spree/api/spec/controllers/spree/api/v3/admin/orders_controller_spec.rb:93-128]()
- **Range Filters**: `created_at_gteq`, `total_lteq` [packages/seller-sdk/src/types/filters.generated.ts:57]()
- **Id/Enum Filters**: `channel_id_eq`, `payment_status_eq`, `market_id_in` [spree/api/spec/controllers/spree/api/v3/admin/orders_controller_spec.rb:48-90]()

Sources:
- [spree/api/spec/controllers/spree/api/v3/admin/orders_controller_spec.rb:37-91]()
- [packages/admin-sdk/src/types/filters.generated.ts:1-60]()

---

## Serializers and Admin SDK Integration

Responses are formatted using fast JSON serializers (`Spree::Api::V3::Admin::OrderSerializer`, etc.) that include admin-only fields (e.g., `considered_risky`, `internal_note`, `commission_amount_total`) [spree/api/spec/controllers/spree/api/v3/admin/orders_controller_spec.rb:24-29](). These are mirrored by TypeScript interfaces in `@spree/admin-sdk` generated by Typelizer [packages/admin-sdk/src/types/generated/Order.ts:1-110]().

Sources:
- [spree/api/spec/controllers/spree/api/v3/admin/orders_controller_spec.rb:24-29]()
- [packages/admin-sdk/src/types/generated/Order.ts:1-112]()

---

# Page: Seller API

# Seller API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/seller.yaml](docs/api-reference/seller.yaml)
- [docs/developer/how-to/sell-digital-products.mdx](docs/developer/how-to/sell-digital-products.mdx)
- [docs/plans/6.0-seller-ledger-ui.md](docs/plans/6.0-seller-ledger-ui.md)
- [docs/plans/6.0-seller-order-management.md](docs/plans/6.0-seller-order-management.md)
- [packages/admin-sdk/src/index.ts](packages/admin-sdk/src/index.ts)
- [packages/admin-sdk/src/types/params/DigitalAssetCreateParams.ts](packages/admin-sdk/src/types/params/DigitalAssetCreateParams.ts)
- [packages/admin-sdk/src/types/params/DigitalAssetUpdateParams.ts](packages/admin-sdk/src/types/params/DigitalAssetUpdateParams.ts)
- [packages/dashboard-core/src/products/assignable-variants.ts](packages/dashboard-core/src/products/assignable-variants.ts)
- [packages/dashboard-core/src/products/digital-asset-edit-sheet.tsx](packages/dashboard-core/src/products/digital-asset-edit-sheet.tsx)
- [packages/dashboard-core/src/products/digital-assets-card.tsx](packages/dashboard-core/src/products/digital-assets-card.tsx)
- [packages/dashboard-core/src/products/media-edit-sheet.tsx](packages/dashboard-core/src/products/media-edit-sheet.tsx)
- [packages/dashboard-core/src/products/use-digital-assets.ts](packages/dashboard-core/src/products/use-digital-assets.ts)
- [packages/dashboard/e2e/digital-assets.spec.ts](packages/dashboard/e2e/digital-assets.spec.ts)
- [packages/dashboard/e2e/seller-panel-products.spec.ts](packages/dashboard/e2e/seller-panel-products.spec.ts)
- [packages/dashboard/src/hooks/use-sellers.ts](packages/dashboard/src/hooks/use-sellers.ts)
- [packages/sdk-core/src/filter-types.ts](packages/sdk-core/src/filter-types.ts)
- [packages/sdk-core/src/index.ts](packages/sdk-core/src/index.ts)
- [packages/seller-dashboard/src/api-client.ts](packages/seller-dashboard/src/api-client.ts)
- [packages/seller-dashboard/src/components/orders/fulfillments-card.tsx](packages/seller-dashboard/src/components/orders/fulfillments-card.tsx)
- [packages/seller-dashboard/src/components/seller-tax-identifiers-card.tsx](packages/seller-dashboard/src/components/seller-tax-identifiers-card.tsx)
- [packages/seller-dashboard/src/hooks/use-fulfillments.ts](packages/seller-dashboard/src/hooks/use-fulfillments.ts)
- [packages/seller-dashboard/src/locales/en.json](packages/seller-dashboard/src/locales/en.json)
- [packages/seller-dashboard/src/pages/product.tsx](packages/seller-dashboard/src/pages/product.tsx)
- [packages/seller-sdk/src/index.ts](packages/seller-sdk/src/index.ts)
- [packages/seller-sdk/src/seller-client.ts](packages/seller-sdk/src/seller-client.ts)
- [packages/seller-sdk/src/types/generated/Fulfillment.ts](packages/seller-sdk/src/types/generated/Fulfillment.ts)
- [packages/seller-sdk/src/types/generated/Order.ts](packages/seller-sdk/src/types/generated/Order.ts)
- [packages/seller-sdk/src/types/generated/OrderLineItem.ts](packages/seller-sdk/src/types/generated/OrderLineItem.ts)
- [packages/seller-sdk/src/types/generated/index.ts](packages/seller-sdk/src/types/generated/index.ts)
- [packages/seller-sdk/src/types/index.ts](packages/seller-sdk/src/types/index.ts)
- [packages/seller-sdk/src/types/params/DigitalAssetCreateParams.ts](packages/seller-sdk/src/types/params/DigitalAssetCreateParams.ts)
- [packages/seller-sdk/src/types/params/DigitalAssetUpdateParams.ts](packages/seller-sdk/src/types/params/DigitalAssetUpdateParams.ts)
- [spree/api/app/controllers/concerns/spree/api/v3/orders/fulfillment_actions.rb](spree/api/app/controllers/concerns/spree/api/v3/orders/fulfillment_actions.rb)
- [spree/api/app/controllers/spree/api/v3/admin/customer_groups_controller.rb](spree/api/app/controllers/spree/api/v3/admin/customer_groups_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/delivery_profiles/origin_groups_controller.rb](spree/api/app/controllers/spree/api/v3/admin/delivery_profiles/origin_groups_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/delivery_profiles_controller.rb](spree/api/app/controllers/spree/api/v3/admin/delivery_profiles_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/products/digital_assets_controller.rb](spree/api/app/controllers/spree/api/v3/admin/products/digital_assets_controller.rb)
- [spree/api/app/controllers/spree/api/v3/seller/orders/fulfillments_controller.rb](spree/api/app/controllers/spree/api/v3/seller/orders/fulfillments_controller.rb)
- [spree/api/app/controllers/spree/api/v3/seller/orders_controller.rb](spree/api/app/controllers/spree/api/v3/seller/orders_controller.rb)
- [spree/api/app/controllers/spree/api/v3/seller/products/digital_assets_controller.rb](spree/api/app/controllers/spree/api/v3/seller/products/digital_assets_controller.rb)
- [spree/api/app/controllers/spree/api/v3/seller/products_controller.rb](spree/api/app/controllers/spree/api/v3/seller/products_controller.rb)
- [spree/api/app/request_schemas/spree/api/v3/digital_asset_request_schema.rb](spree/api/app/request_schemas/spree/api/v3/digital_asset_request_schema.rb)
- [spree/api/app/serializers/concerns/spree/api/v3/digital_asset_details.rb](spree/api/app/serializers/concerns/spree/api/v3/digital_asset_details.rb)
- [spree/api/app/serializers/spree/api/v3/admin/delivery_profile_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/delivery_profile_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/price_history_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/price_history_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/price_list_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/price_list_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/price_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/price_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/seller/fulfillment_serializer.rb](spree/api/app/serializers/spree/api/v3/seller/fulfillment_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/seller/order_line_item_serializer.rb](spree/api/app/serializers/spree/api/v3/seller/order_line_item_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/seller/order_serializer.rb](spree/api/app/serializers/spree/api/v3/seller/order_serializer.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/price_lists_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/price_lists_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/products/digital_assets_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/products/digital_assets_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/seller/orders/fulfillments_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/seller/orders/fulfillments_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/seller/orders_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/seller/orders_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/seller/products/digital_assets_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/seller/products/digital_assets_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/seller/products_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/seller/products_controller_spec.rb)
- [spree/core/spec/workflows/spree/grouped_order_refunds_spec.rb](spree/core/spec/workflows/spree/grouped_order_refunds_spec.rb)

</details>



The Seller API (`/api/v3/seller`) powers the multi-vendor marketplace seller panel in Spree Commerce. It enables independent sellers to manage their product catalogs, digital assets, orders, fulfillments, delivery methods, team invitations, and store permissions within a marketplace. 

Unlike the Admin API, the Seller API is branch-isolated and automatically scoped server-side to the specific seller identified by the request context, eliminating cross-seller data access by construction [`docs/api-reference/seller.yaml:10-17`]().

---

## 1. Authentication and Tenant Scoping

Authentication relies on JSON Web Tokens (JWT) minted with a strict `seller_api` audience [`docs/api-reference/seller.yaml:18-24`](). Credentials issued for the storefront or Admin back-office are rejected.

- **Login**: `POST /api/v3/seller/auth/login` verifies user credentials and returns an access token along with a list of authorized seller profiles (`sellers`) [`docs/api-reference/seller.yaml:56-114`]().
- **Refresh**: `POST /api/v3/seller/auth/refresh` exchanges an HttpOnly refresh-token cookie for a rotated access token [`docs/api-reference/seller.yaml:131-144`]().
- **Tenant Header**: Every authenticated API request must include the `X-Spree-Seller-Id` header designating the active seller profile [`docs/api-reference/seller.yaml:29-36`](). The associated store context is derived entirely server-side from the selected seller record [`docs/api-reference/seller.yaml:33-35`]().

```mermaid
title "Seller API Authentication and Request Flow"
graph TD
  Client["SellerApiClient (@spree/seller-sdk)"] -->|"POST /api/v3/seller/auth/login"| AuthCtrl["Spree::Api::V3::Seller::AuthController"]
  AuthCtrl -->|"Validates credentials & issues JWT"| JWT["JWT (Audience: seller_api)"]
  Client -->|"GET /api/v3/seller/products + X-Spree-Seller-Id: sel_xxx"| ProdCtrl["Spree::Api::V3::Seller::ProductsController"]
  ProdCtrl -->|"Scopes queries by current_seller"| DB[(Spree::Product)]
```
*Sources: `docs/api-reference/seller.yaml`, `packages/seller-sdk/src/seller-client.ts`, `packages/seller-dashboard/src/api-client.ts`*

---

## 2. Seller Products and Submissions

Sellers manage their product catalogs through endpoints exposed under `/api/v3/seller/products`. 

### Product Lifecycle & Review Workflow
Sellers create, update, and submit products for marketplace review. Modifications to active products can trigger automated re-submission workflows depending on store configuration [`packages/seller-dashboard/src/pages/product.tsx:52-63`]().
- **Payload mapping**: The client maps form values into strict `ProductCreateParams` or `ProductUpdateParams` payloads containing variants, prices, inventory levels, and media references [`packages/seller-dashboard/src/pages/product.tsx:124-165`]().
- **Scope limitation**: Sellers cannot configure global publishing channels or platform-level tax categories directly; these are managed during operator review [`packages/seller-dashboard/src/pages/product.tsx:56-63`]().

```mermaid
title "Product Submission Data Flow"
graph LR
  UI["ProductPage (seller-dashboard)"] -->|"ProductCreateParams"| SDK["SellerClient.products.update()"]
  SDK -->|"PATCH /api/v3/seller/products/:id"| Controller["Spree::Api::V3::Seller::ProductsController"]
  Controller -->|"Updates attributes & triggers review workflow"| Model["Spree::Product"]
```
*Sources: `packages/seller-dashboard/src/pages/product.tsx`, `packages/seller-sdk/src/seller-client.ts`*

*Sources: `docs/api-reference/seller.yaml`, `packages/seller-dashboard/src/pages/product.tsx`, `packages/seller-sdk/src/seller-client.ts`*

---

## 3. Digital Assets and Secure Storage

Sellers can attach downloadable digital files to their product variants [`docs/developer/how-to/sell-digital-products.mdx:60-64`](). 

### Digital Asset Mechanics
- **Private Storage**: Files must be uploaded to private Active Storage buckets (`visibility: 'private'`) using file upload flows [`packages/dashboard-core/src/products/digital-assets-card.tsx:94-96`]().
- **Request Validation**: The `DigitalAssetRequestSchema` ensures that requests provide a valid `signed_id`, associate assets correctly with variant IDs, and honor configured download limits (`authorized_clicks`, `authorized_days`) [`spree/api/app/request_schemas/spree/api/v3/digital_asset_request_schema.rb:6-22`]().
- **Content Type Enforcement**: Uploaded files are checked against allowed marketplace MIME-type policies to prevent unauthorized file distributions [`docs/developer/how-to/sell-digital-products.mdx:67-70`]().

```mermaid
title "Digital Asset Attachment Pipeline"
graph TD
  Upload["DigitalAssetsCard.uploadThen()"] -->|"visibility: private"| ActiveStorage["ActiveStorage::Blob"]
  ActiveStorage -->|"signed_id"| API["Spree::Api::V3::Seller::Products::DigitalAssetsController"]
  API -->|"Validates schema & MIME type"| Schema["Spree::Api::V3::DigitalAssetRequestSchema"]
  Schema -->|"Persists record"| Asset["Spree::DigitalAsset"]
```
*Sources: `packages/dashboard-core/src/products/digital-assets-card.tsx`, `spree/api/app/request_schemas/spree/api/v3/digital_asset_request_schema.rb`, `docs/developer/how-to/sell-digital-products.mdx`*

*Sources: `packages/dashboard-core/src/products/digital-assets-card.tsx`, `spree/api/app/request_schemas/spree/api/v3/digital_asset_request_schema.rb`, `docs/developer/how-to/sell-digital-products.mdx`*

---

## 4. Orders, Fulfillments, and Post-Sale Operations

Marketplace orders containing multiple vendors are automatically partitioned by seller [`.cursorrules:1`](). Sellers interact exclusively with line items and fulfillments allocated to their organization via `/api/v3/seller/orders` and associated nested controllers.

### Fulfillments & Shipping
- **Fulfillment Actions**: Sellers can fulfill line items partially or completely, record tracking carriers and numbers, and generate shipping labels [`packages/seller-dashboard/src/locales/en.json:63-96`]().
- **Returns & Claims**: Post-sale workflows allow sellers to receive returned goods, evaluate item resellability, process refunds, and resolve claims [`packages/seller-dashboard/src/locales/en.json:139-170`]().

*Sources: `packages/seller-dashboard/src/locales/en.json`, `packages/seller-sdk/src/seller-client.ts`*

---

## 5. Delivery Methods and Stock Locations

Sellers manage their logistical footprint independently to ensure accurate shipping calculations.
- **Stock Locations**: Warehouses and fulfillment centers managed via `/api/v3/seller/stock_locations` define where inventory levels are tracked [`packages/seller-dashboard/src/api-client.ts:121-125`]().
- **Delivery Profiles & Methods**: Delivery options configure rates and packaging rules for items originating from seller-specific stock locations.

*Sources: `packages/seller-dashboard/src/api-client.ts`, `packages/seller-sdk/src/seller-client.ts`*

---

## 6. Invitations and Permissions

Collaboration within a seller organization is controlled via staff memberships and role-based access control (RBAC).
- **Invitations**: Store administrators or seller owners invite team members via endpoints under `/api/v3/seller/auth/invitations` [`packages/seller-sdk/src/seller-client.ts:172-196`]().
- **Token Lookup & Acceptance**: Invited users inspect invitation tokens prior to authentication and complete acceptance to establish active panel sessions [`packages/seller-sdk/src/seller-client.ts:172-196`]().
- **Abilities & Rules**: Permissions return both CanCanCan authorization rules and explicit action keys evaluated dynamically by the UI framework [`packages/seller-dashboard/src/api-client.ts:58-66`]().

*Sources: `packages/seller-sdk/src/seller-client.ts`, `packages/seller-dashboard/src/api-client.ts`*

---

# Page: TypeScript SDKs

# TypeScript SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/admin-sdk/CHANGELOG.md](packages/admin-sdk/CHANGELOG.md)
- [packages/admin-sdk/package.json](packages/admin-sdk/package.json)
- [packages/admin-sdk/src/index.ts](packages/admin-sdk/src/index.ts)
- [packages/admin-sdk/src/types/filters.generated.ts](packages/admin-sdk/src/types/filters.generated.ts)
- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/create-spree-app/CHANGELOG.md](packages/create-spree-app/CHANGELOG.md)
- [packages/create-spree-app/package.json](packages/create-spree-app/package.json)
- [packages/dashboard-core/CHANGELOG.md](packages/dashboard-core/CHANGELOG.md)
- [packages/dashboard-core/package.json](packages/dashboard-core/package.json)
- [packages/dashboard-core/src/products/assignable-variants.ts](packages/dashboard-core/src/products/assignable-variants.ts)
- [packages/dashboard-core/src/products/digital-asset-edit-sheet.tsx](packages/dashboard-core/src/products/digital-asset-edit-sheet.tsx)
- [packages/dashboard-core/src/products/digital-assets-card.tsx](packages/dashboard-core/src/products/digital-assets-card.tsx)
- [packages/dashboard-core/src/products/media-edit-sheet.tsx](packages/dashboard-core/src/products/media-edit-sheet.tsx)
- [packages/dashboard-core/src/products/use-digital-assets.ts](packages/dashboard-core/src/products/use-digital-assets.ts)
- [packages/dashboard-ui/CHANGELOG.md](packages/dashboard-ui/CHANGELOG.md)
- [packages/dashboard-ui/package.json](packages/dashboard-ui/package.json)
- [packages/dashboard/CHANGELOG.md](packages/dashboard/CHANGELOG.md)
- [packages/dashboard/e2e/digital-assets.spec.ts](packages/dashboard/e2e/digital-assets.spec.ts)
- [packages/dashboard/e2e/seller-panel-products.spec.ts](packages/dashboard/e2e/seller-panel-products.spec.ts)
- [packages/dashboard/package.json](packages/dashboard/package.json)
- [packages/dashboard/src/hooks/use-sellers.ts](packages/dashboard/src/hooks/use-sellers.ts)
- [packages/sdk-core/scripts/generate-filters.ts](packages/sdk-core/scripts/generate-filters.ts)
- [packages/sdk-core/src/filter-types.ts](packages/sdk-core/src/filter-types.ts)
- [packages/sdk-core/src/index.ts](packages/sdk-core/src/index.ts)
- [packages/sdk-core/src/params.ts](packages/sdk-core/src/params.ts)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/README.md](packages/sdk/README.md)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/sdk/src/store-client.ts](packages/sdk/src/store-client.ts)
- [packages/sdk/src/types/filters.generated.ts](packages/sdk/src/types/filters.generated.ts)
- [packages/sdk/src/types/generated/index.ts](packages/sdk/src/types/generated/index.ts)
- [packages/sdk/src/types/index.ts](packages/sdk/src/types/index.ts)
- [packages/sdk/src/zod/generated/index.ts](packages/sdk/src/zod/generated/index.ts)
- [packages/sdk/tests/mocks/handlers.ts](packages/sdk/tests/mocks/handlers.ts)
- [packages/sdk/tests/params.test.ts](packages/sdk/tests/params.test.ts)
- [packages/sdk/tests/products.test.ts](packages/sdk/tests/products.test.ts)
- [packages/seller-dashboard/CHANGELOG.md](packages/seller-dashboard/CHANGELOG.md)
- [packages/seller-dashboard/package.json](packages/seller-dashboard/package.json)
- [packages/seller-dashboard/src/api-client.ts](packages/seller-dashboard/src/api-client.ts)
- [packages/seller-dashboard/src/components/seller-tax-identifiers-card.tsx](packages/seller-dashboard/src/components/seller-tax-identifiers-card.tsx)
- [packages/seller-dashboard/src/locales/en.json](packages/seller-dashboard/src/locales/en.json)
- [packages/seller-dashboard/src/pages/product.tsx](packages/seller-dashboard/src/pages/product.tsx)
- [packages/seller-sdk/CHANGELOG.md](packages/seller-sdk/CHANGELOG.md)
- [packages/seller-sdk/package.json](packages/seller-sdk/package.json)
- [packages/seller-sdk/src/index.ts](packages/seller-sdk/src/index.ts)
- [packages/seller-sdk/src/seller-client.ts](packages/seller-sdk/src/seller-client.ts)
- [packages/seller-sdk/src/types/filters.generated.ts](packages/seller-sdk/src/types/filters.generated.ts)
- [packages/seller-sdk/src/types/generated/index.ts](packages/seller-sdk/src/types/generated/index.ts)
- [packages/seller-sdk/src/types/index.ts](packages/seller-sdk/src/types/index.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [spree/api/app/controllers/spree/api/v3/admin/products/digital_assets_controller.rb](spree/api/app/controllers/spree/api/v3/admin/products/digital_assets_controller.rb)
- [spree/api/app/controllers/spree/api/v3/seller/products_controller.rb](spree/api/app/controllers/spree/api/v3/seller/products_controller.rb)
- [spree/api/app/services/spree/api/v3/filter_table.rb](spree/api/app/services/spree/api/v3/filter_table.rb)
- [spree/api/lib/spree/api/openapi/filter_documentation.rb](spree/api/lib/spree/api/openapi/filter_documentation.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/products/digital_assets_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/products/digital_assets_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/seller/products_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/seller/products_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/store/products_spec.rb](spree/api/spec/integration/spree/api/v3/store/products_spec.rb)
- [spree/api/spec/services/spree/api/v3/filter_table_spec.rb](spree/api/spec/services/spree/api/v3/filter_table_spec.rb)

</details>



## Purpose and Scope

The Spree TypeScript SDK ecosystem (`@spree/sdk`, `@spree/admin-sdk`, `@spree/seller-sdk`, and `@spree/sdk-core`) provides type-safe, developer-friendly clients for interacting with Spree Commerce v3 APIs (`/api/v3/store`, `/api/v3/admin`, and `/api/v3/seller`). This page details client construction, shared core utilities in `@spree/sdk-core`, generated types and Zod schemas, filter and parameter generation scripts, money calculation helpers, webhook verification, and SDK extension via TypeScript declaration merging.

---

## 1. Overview of SDK Packages

The Spree TypeScript SDK codebase is organized as a monorepo workspace under `packages/` sharing common transport, parameter transformation, and code generation utilities provided by `@spree/sdk-core`.

| Package | Target API Surface | Primary Use Case |
| :--- | :--- | :--- |
| **`@spree/sdk-core`** | N/A (Core Library) | Shared request runner, parameter transformers, money helpers, and base types [packages/seller-sdk/src/seller-client.ts:1-10]() |
| **`@spree/sdk`** | Store API v3 (`/api/v3/store`) | Headless storefronts, carts, checkout, customer accounts [packages/sdk/package.json:1-4]() |
| **`@spree/admin-sdk`** | Admin API v3 (`/api/v3/admin`) | Spree Dashboard and backend administrative tooling [packages/dashboard-core/package.json:28-30]() |
| **`@spree/seller-sdk`** | Seller API v3 (`/api/v3/seller`) | Multi-vendor marketplace seller panel [packages/seller-sdk/src/seller-client.ts:137-143]() |

### SDK Package Layout Diagram

Title: SDK Package Architecture and Core Dependencies
```mermaid
graph TB
    subgraph "Shared Core"
        Core["@spree/sdk-core<br/>(RequestFn, transformListParams, Money)"]
    end
    
    subgraph "Storefront SDK"
        Sdk["@spree/sdk<br/>(StoreClient)"]
    end
    
    subgraph "Admin SDK"
        AdminSdk["@spree/admin-sdk<br/>(AdminClient)"]
    end
    
    subgraph "Seller SDK"
        SellerSdk["@spree/seller-sdk<br/>(SellerClient)"]
    end
    
    Sdk --> Core
    AdminSdk --> Core
    SellerSdk --> Core
```

Sources: [packages/sdk/package.json:96-105](), [packages/seller-sdk/src/seller-client.ts:1-10]()

---

## 2. Client Construction and Core Architecture

All three SDK clients (`StoreClient`, `AdminClient`, and `SellerClient`) share a uniform construction pattern. They accept a `RequestFn` callback responsible for executing HTTP requests, handling authentication tokens, applying headers (such as `X-Spree-Store-Code` or `X-Spree-Seller-Id`), and managing errors.

### Request Flow and Parameter Transformation

When fetching lists of resources, complex filter and sort objects are processed by `transformListParams` from `@spree/sdk-core` [packages/seller-sdk/src/seller-client.ts:1-10](). This utility serializes parameters into standard Ransack and pagination query parameters expected by Spree API controllers.

```mermaid
graph LR
    Params["Client List Params<br/>(ProductListParams)"] --> Trans["transformListParams()"]
    Trans --> Query["Serialized Query String<br/>(q[name_cont]=..., page=1)"]
    Query --> ReqFn["RequestFn<br/>(HTTP Method & Headers)"]
    ReqFn --> Backend["Spree API v3 Endpoint"]
```

**Key Implementation Mechanics:**
- **`RequestFn` Signature**: Defined in `@spree/sdk-core`, allowing custom fetch implementations or middleware injection [packages/seller-sdk/src/seller-client.ts:1-10]().
- **Scoped Seller Context**: `SellerClient` methods automatically inherit the seller ID via the `X-Spree-Seller-Id` request context, omitting explicit seller IDs from resource calls [packages/seller-sdk/src/seller-client.ts:137-143]().

Sources: [packages/seller-sdk/src/seller-client.ts:1-10](), [packages/seller-sdk/src/seller-client.ts:137-145]()

---

## 3. Generated Types, Zod Schemas, and Generation Scripts

To maintain strict parity between the Ruby backend models and the TypeScript SDKs, Spree utilizes automated code generation pipelines based on Typelizer and custom generation scripts located in `@spree/sdk-core`.

### Generation Scripts and Data Flow

| Script | Purpose | Output Path |
| :--- | :--- | :--- |
| `generate-zod.ts` | Builds Zod runtime validation schemas from TypeScript/Typelizer types | `src/zod/generated/index.ts` [packages/sdk/package.json:57-59]() |
| `generate-filters.ts` | Introspects backend filter tables to generate type-safe filter unions | `src/types/filters.generated.ts` [packages/sdk/package.json:58]() |
| `generate-params.ts` | Generates create/update parameter types for API payloads | `src/types/params.ts` [packages/sdk/package.json:59]() |

```mermaid
graph TB
    RubyBackend["Spree Backend API / Serializers"] --> Typelizer["Typelizer / Rake Tasks"]
    Typelizer --> CoreGen["SDK Generation Scripts<br/>(generate-zod.ts, generate-filters.ts)"]
    CoreGen --> Types["Generated Types & Zod Schemas<br/>(@spree/sdk, @spree/admin-sdk, @spree/seller-sdk)"]
```

Sources: [packages/sdk/package.json:57-59](), [packages/sdk/src/types/index.ts:170-185]()

---

## 4. Money Helpers and Data Transformations

Handling monetary amounts safely across disparate currencies and locales is critical in e-commerce. The SDK provides robust helper functions (`sumMoney`, `subtractMoney`, `multiplyMoney`, `negateMoney`, and `formatMoney`) within `@spree/sdk-core`.

**Behavioral Guarantees:**
- **Precision Preservation**: Calculations maintain input decimal formatting and enforce currency-specific decimal places (e.g., ensuring amounts like `"4.00"` rather than `"4"` are returned) [packages/sdk/CHANGELOG.md:45]().
- **Localization**: `formatMoney` leverages `Intl` to format amounts according to the reader's locale while handling unknown currencies gracefully [packages/sdk/CHANGELOG.md:45]().

Sources: [packages/sdk/CHANGELOG.md:45]()

---

## 5. Webhook Verification

The `@spree/sdk` package exposes a dedicated subpath module (`@spree/sdk/webhooks`) for verifying incoming webhook signatures dispatched by Spree's Webhooks 2.0 system [packages/sdk/package.json:40-49]().

### Webhook Verification Workflow

```mermaid
sequenceDiagram
    participant Spree as "Spree Backend"
    participant App as "Consumer App / Server"
    participant SDK as "@spree/sdk/webhooks"
    
    Spree->>App: POST /webhook (Headers: X-Spree-Signature, X-Spree-Timestamp)
    App->>SDK: verifyWebhookSignature(payload, signatureHeader, secret)
    SDK->>SDK: Compute HMAC-SHA256 & check timestamp (Replay Protection)
    alt Valid Signature & Within Window
        SDK-->>App: Returns verified typed payload (WebhookEvent<T>)
    else Invalid
        SDK-->>App: Throws SignatureVerificationError
    end
```

**Key Features:**
- **HMAC-SHA256 Validation**: Validates the `X-Spree-Signature` header against the shared webhook secret [packages/sdk/CHANGELOG.md:77-83]().
- **Replay Protection**: Verifies timestamp thresholds to prevent request replay attacks [packages/sdk/CHANGELOG.md:77-83]().
- **Typed Payloads**: Automatically wraps events in a generic `WebhookEvent<T>` envelope supporting domain models like `Order` or `Payment` [packages/sdk/CHANGELOG.md:77-83]().

Sources: [packages/sdk/package.json:40-49](), [packages/sdk/CHANGELOG.md:77-83]()

---

## 6. Extension and Declaration Merging

When custom fields, metafields, or proprietary resource attributes are added to the Spree backend via extensions, standard SDK types can be augmented without forking the SDK packages.

Using TypeScript **declaration merging**, developers can extend generated namespaces and interfaces (such as `Product`, `Order`, or custom filter lists):

```typescript
// Example: Extending SDK types via declaration merging in an application
declare module '@spree/sdk' {
  interface Product {
    custom_fabric_spec?: string;
  }
}
```

This ensures that compiler checks and autocomplete fully recognize backend schema extensions across all API interactions.

Sources: [packages/sdk/src/types/index.ts:170-185]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/5.4-6.0-eu-legal-compliance.md](docs/plans/5.4-6.0-eu-legal-compliance.md)
- [docs/plans/5.4-6.0-product-media-system.md](docs/plans/5.4-6.0-product-media-system.md)
- [docs/plans/5.4-disjunctive-option-faceting.md](docs/plans/5.4-disjunctive-option-faceting.md)
- [docs/plans/5.4-search-provider.md](docs/plans/5.4-search-provider.md)
- [docs/plans/5.4-store-api-naming-standardization.md](docs/plans/5.4-store-api-naming-standardization.md)
- [docs/plans/5.5-6.0-order-cancellation-and-approval.md](docs/plans/5.5-6.0-order-cancellation-and-approval.md)
- [docs/plans/5.5-admin-api-key-scopes.md](docs/plans/5.5-admin-api-key-scopes.md)
- [docs/plans/5.5-admin-auth-cookie-refresh.md](docs/plans/5.5-admin-auth-cookie-refresh.md)
- [docs/plans/5.5-admin-customers-api.md](docs/plans/5.5-admin-customers-api.md)
- [docs/plans/5.5-admin-spa-csv-export.md](docs/plans/5.5-admin-spa-csv-export.md)
- [docs/plans/5.6-solid-queue-single-container.md](docs/plans/5.6-solid-queue-single-container.md)
- [docs/plans/6.0-admin-rbac.md](docs/plans/6.0-admin-rbac.md)
- [docs/plans/6.0-platform-auth.md](docs/plans/6.0-platform-auth.md)
- [docs/plans/6.0-rich-text-descriptions.md](docs/plans/6.0-rich-text-descriptions.md)
- [docs/plans/6.0-seller-product-submission.md](docs/plans/6.0-seller-product-submission.md)
- [docs/plans/6.0-stock-reservations.md](docs/plans/6.0-stock-reservations.md)
- [docs/plans/6.0-typed-stock-movements.md](docs/plans/6.0-typed-stock-movements.md)
- [packages/admin-sdk/src/types/generated/AdminUser.ts](packages/admin-sdk/src/types/generated/AdminUser.ts)
- [packages/admin-sdk/src/types/generated/OauthApplication.ts](packages/admin-sdk/src/types/generated/OauthApplication.ts)
- [packages/admin-sdk/src/zod/generated/OauthApplication.ts](packages/admin-sdk/src/zod/generated/OauthApplication.ts)
- [packages/dashboard-core/src/api-client.ts](packages/dashboard-core/src/api-client.ts)
- [packages/dashboard-core/src/components/money.tsx](packages/dashboard-core/src/components/money.tsx)
- [packages/dashboard-core/src/components/tag-combobox.tsx](packages/dashboard-core/src/components/tag-combobox.tsx)
- [packages/dashboard-core/src/hooks/use-money-locale.ts](packages/dashboard-core/src/hooks/use-money-locale.ts)
- [packages/dashboard-core/src/lib/currency-parts.ts](packages/dashboard-core/src/lib/currency-parts.ts)
- [packages/dashboard-core/src/lib/normalize-money.ts](packages/dashboard-core/src/lib/normalize-money.ts)
- [packages/dashboard-core/src/products/product-bulk-price-editor.tsx](packages/dashboard-core/src/products/product-bulk-price-editor.tsx)
- [packages/dashboard-core/src/products/use-product-form-data.ts](packages/dashboard-core/src/products/use-product-form-data.ts)
- [packages/dashboard-core/tests/settings-nav-permissions.test.ts](packages/dashboard-core/tests/settings-nav-permissions.test.ts)
- [packages/dashboard-core/vitest.config.ts](packages/dashboard-core/vitest.config.ts)
- [packages/dashboard/src/api-client-setup.ts](packages/dashboard/src/api-client-setup.ts)
- [packages/dashboard/src/components/spree/customers/customer-last-order-card.tsx](packages/dashboard/src/components/spree/customers/customer-last-order-card.tsx)
- [packages/dashboard/src/components/spree/role-sheet.tsx](packages/dashboard/src/components/spree/role-sheet.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/oauth/authorize.tsx](packages/dashboard/src/routes/_authenticated/$storeId/oauth/authorize.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/roles.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/roles.tsx)
- [scripts/test/rspec](scripts/test/rspec)
- [spree/api/app/controllers/concerns/spree/api/v3/admin/auth_cookies.rb](spree/api/app/controllers/concerns/spree/api/v3/admin/auth_cookies.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/admin/role_grant_guard.rb](spree/api/app/controllers/concerns/spree/api/v3/admin/role_grant_guard.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/params_normalizer.rb](spree/api/app/controllers/concerns/spree/api/v3/params_normalizer.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/scoped_authorization.rb](spree/api/app/controllers/concerns/spree/api/v3/scoped_authorization.rb)
- [spree/api/app/controllers/spree/api/v3/admin/admin_users_controller.rb](spree/api/app/controllers/spree/api/v3/admin/admin_users_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/api_keys_controller.rb](spree/api/app/controllers/spree/api/v3/admin/api_keys_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/auth_controller.rb](spree/api/app/controllers/spree/api/v3/admin/auth_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/invitations_controller.rb](spree/api/app/controllers/spree/api/v3/admin/invitations_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/me_controller.rb](spree/api/app/controllers/spree/api/v3/admin/me_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/oauth/applications_controller.rb](spree/api/app/controllers/spree/api/v3/admin/oauth/applications_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/oauth/authorizations_controller.rb](spree/api/app/controllers/spree/api/v3/admin/oauth/authorizations_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/roles_controller.rb](spree/api/app/controllers/spree/api/v3/admin/roles_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/tags_controller.rb](spree/api/app/controllers/spree/api/v3/admin/tags_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/carts/fulfillments_controller.rb](spree/api/app/controllers/spree/api/v3/store/carts/fulfillments_controller.rb)
- [spree/api/app/serializers/spree/api/v3/admin/admin_user_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/admin_user_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/oauth_application_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/oauth_application_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/role_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/role_serializer.rb)
- [spree/api/lib/spree/api/oauth.rb](spree/api/lib/spree/api/oauth.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/admin/store_context_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/admin/store_context_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/admin_users_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/admin_users_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/api_keys_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/api_keys_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/auth_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/auth_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/invitations_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/invitations_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/me_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/me_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/permissions_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/permissions_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/roles_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/roles_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/tags_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/tags_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/params_normalizer_spec.rb](spree/api/spec/controllers/spree/api/v3/params_normalizer_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/scoped_authorization_spec.rb](spree/api/spec/controllers/spree/api/v3/scoped_authorization_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/carts/fulfillments_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/carts/fulfillments_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/admin_users_spec.rb](spree/api/spec/integration/spree/api/v3/admin/admin_users_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/auth_spec.rb](spree/api/spec/integration/spree/api/v3/admin/auth_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/roles_spec.rb](spree/api/spec/integration/spree/api/v3/admin/roles_spec.rb)
- [spree/api/spec/integration/spree/api/v3/store/fulfillments_spec.rb](spree/api/spec/integration/spree/api/v3/store/fulfillments_spec.rb)
- [spree/api/spec/requests/spree/api/v3/admin/oauth/authorizations_spec.rb](spree/api/spec/requests/spree/api/v3/admin/oauth/authorizations_spec.rb)
- [spree/api/spec/requests/spree/api/v3/admin/oauth_access_spec.rb](spree/api/spec/requests/spree/api/v3/admin/oauth_access_spec.rb)
- [spree/api/spec/serializers/spree/api/v3/admin/admin_user_serializer_spec.rb](spree/api/spec/serializers/spree/api/v3/admin/admin_user_serializer_spec.rb)
- [spree/api/spec/tools/spree/agent_tools/reporting_tools_spec.rb](spree/api/spec/tools/spree/agent_tools/reporting_tools_spec.rb)
- [spree/core/app/models/spree/ability.rb](spree/core/app/models/spree/ability.rb)
- [spree/core/app/models/spree/authentication/strategies/base_strategy.rb](spree/core/app/models/spree/authentication/strategies/base_strategy.rb)
- [spree/core/app/models/spree/authentication/strategies/oidc_strategy.rb](spree/core/app/models/spree/authentication/strategies/oidc_strategy.rb)
- [spree/core/app/models/spree/oauth_application.rb](spree/core/app/models/spree/oauth_application.rb)
- [spree/core/app/services/spree/tags/bulk_add.rb](spree/core/app/services/spree/tags/bulk_add.rb)
- [spree/core/app/workflows/spree/sellers/invite.rb](spree/core/app/workflows/spree/sellers/invite.rb)
- [spree/core/lib/spree/core/permission_configuration.rb](spree/core/lib/spree/core/permission_configuration.rb)
- [spree/core/lib/spree/testing_support/factories/invitation_factory.rb](spree/core/lib/spree/testing_support/factories/invitation_factory.rb)
- [spree/core/lib/tasks/backfill_tagging_tenants.rake](spree/core/lib/tasks/backfill_tagging_tenants.rake)
- [spree/core/lib/tasks/product_tag_tenants.rake](spree/core/lib/tasks/product_tag_tenants.rake)
- [spree/core/spec/lib/spree/agent_tools/context_spec.rb](spree/core/spec/lib/spree/agent_tools/context_spec.rb)
- [spree/core/spec/lib/spree/core/permission_configuration_spec.rb](spree/core/spec/lib/spree/core/permission_configuration_spec.rb)
- [spree/core/spec/lib/tasks/backfill_tagging_tenants_spec.rb](spree/core/spec/lib/tasks/backfill_tagging_tenants_spec.rb)
- [spree/core/spec/lib/tasks/product_tag_tenants_spec.rb](spree/core/spec/lib/tasks/product_tag_tenants_spec.rb)
- [spree/core/spec/models/spree/ability_spec.rb](spree/core/spec/models/spree/ability_spec.rb)
- [spree/core/spec/models/spree/authentication/strategies/base_strategy_spec.rb](spree/core/spec/models/spree/authentication/strategies/base_strategy_spec.rb)
- [spree/core/spec/models/spree/authentication/strategies/oidc_strategy_spec.rb](spree/core/spec/models/spree/authentication/strategies/oidc_strategy_spec.rb)
- [spree/core/spec/services/spree/tags/bulk_add_spec.rb](spree/core/spec/services/spree/tags/bulk_add_spec.rb)
- [spree/lib/generators/spree/install/templates/config/initializers/spree.rb](spree/lib/generators/spree/install/templates/config/initializers/spree.rb)
- [spree/mcp/Gemfile](spree/mcp/Gemfile)
- [spree/mcp/LICENSE](spree/mcp/LICENSE)
- [spree/mcp/Rakefile](spree/mcp/Rakefile)
- [spree/mcp/app/controllers/spree/api/v3/admin/mcp_controller.rb](spree/mcp/app/controllers/spree/api/v3/admin/mcp_controller.rb)
- [spree/mcp/config/routes.rb](spree/mcp/config/routes.rb)
- [spree/mcp/lib/spree/mcp/engine.rb](spree/mcp/lib/spree/mcp/engine.rb)
- [spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb](spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb)

</details>



This page covers Spree's authentication and authorization architecture, including JSON Web Token (JWT) admin and customer authentication, secure HttpOnly auth cookies, API keys and scopes, OAuth 2.1 applications, authorizations, and discovery, the scoped authorization concern, CanCanCan abilities, permission configuration, and staff role-based access control (RBAC).

## Overview and Core Concepts

Spree provides a multi-faceted authentication and authorization engine built around distinct actors and token types:
- **Admin Users (`Spree::AdminUser`)**: Authenticated via password or custom authentication strategies (such as OIDC/SSO), issuing JWT access tokens and secure HttpOnly refresh token cookies [spree/api/app/controllers/spree/api/v3/admin/auth_controller.rb:31-42]().
- **Customer Users (`Spree::User` / `Spree::Customer`)**: Authenticated against storefront endpoints.
- **OAuth 2.1 Clients and Agents**: Governed by Doorkeeper-backed OAuth models (`Spree::OauthApplication`, `Spree::OauthAccessGrant`, `Spree::OauthAccessToken`) for third-party tools like the Admin MCP server [spree/api/lib/spree/api/oauth.rb:1-17](), [spree/core/app/models/spree/oauth_application.rb:1-8]().
- **API Keys (`Spree::ApiKey`)**: Categorized into publishable keys (`pk_`) for public Store API consumption and secret keys (`sk_`) for administrative/platform operations.

---

## JWT Admin Authentication and Auth Cookies

Admin authentication is managed by `Spree::Api::V3::Admin::AuthController` [spree/api/app/controllers/spree/api/v3/admin/auth_controller.rb:5-7](). It relies on authentication strategies and issues short-lived JWT access tokens alongside secure, HttpOnly refresh cookies (`spree_admin_refresh_token`) scoped to `/api/v3/admin/auth` [spree/api/app/controllers/spree/api/v3/admin/auth_controller.rb:41-43](), [spree/api/spec/controllers/spree/api/v3/admin/auth_controller_spec.rb:42-48]().

### Authentication Flow and Token Issuance

```mermaid
sequenceDiagram
    participant Admin as "Admin Dashboard / SPA"
    participant Auth as "Spree::Api::V3::Admin::AuthController"
    participant Strategy as "AuthenticationStrategy"
    participant DB as "Database / RefreshToken"

    Admin->>Auth: POST /api/v3/admin/auth/login (email, password)
    Auth->>Strategy: authenticate
    Strategy-->>Auth: Success (admin user)
    Auth->>DB: Spree::RefreshToken.create_for(user, audience: admin)
    DB-->>Auth: RefreshToken record
    Auth->>Admin: Set-Cookie: spree_admin_refresh_token (HttpOnly)
    Auth->>Admin: JSON response { token: JWT, user: ... }
```

**Sources:** [spree/api/app/controllers/spree/api/v3/admin/auth_controller.rb:30-51](), [spree/api/spec/controllers/spree/api/v3/admin/auth_controller_spec.rb:29-83]()

---

## API Keys and Scopes

Spree separates public storefront access from private platform access using `Spree::ApiKey`:
- **Publishable Keys (`pk_`)**: Exposed safely to client-side apps and SDKs for the Storefront API.
- **Secret Keys (`sk_`)**: Stored as an HMAC-SHA256 digest in `token_digest`, never exposed in plaintext after creation, and used to authenticate server-to-server or CLI requests.

API keys hold an array of `scopes` defining what operations they are permitted to perform (e.g., `read_products`, `write_orders`).

---

## OAuth 2.1 Applications, Authorizations, and Discovery

Spree operates as an OAuth 2.1 authorization server (utilizing Doorkeeper models mapped under `Spree::OauthApplication`, `Spree::OauthAccessGrant`, and `Spree::OauthAccessToken`) [spree/api/lib/spree/api/oauth.rb:3-17](), [spree/core/app/models/spree/oauth_application.rb:1-7]().

### Connected Applications and Consent
Merchants can connect third-party agents and applications (such as the Admin MCP server) via `Spree::Api::V3::Admin::Oauth::ApplicationsController` and `Spree::Api::V3::Admin::Oauth::AuthorizationsController` [spree/api/app/controllers/spree/api/v3/admin/oauth/applications_controller.rb:13-17](), [spree/api/app/controllers/spree/api/v3/admin/oauth/authorizations_controller.rb:15-23]().

```mermaid
graph TB
    subgraph "OAuth Flow Entities"
        Client["Spree::OauthApplication<br/>(Client ID / Redirect URI)"]
        Grant["Spree::OauthAccessGrant<br/>(Authorization Code)"]
        Token["Spree::OauthAccessToken<br/>(Bearer Token & Scopes)"]
        Owner["Spree::AdminUser<br/>(Resource Owner)"]
    end
    
    subgraph "Controllers"
        AppsCtrl["ApplicationsController<br/>(Revocation / Listing)"]
        AuthCtrl["AuthorizationsController<br/>(Consent / Granting)"]
        MCPCtrl["McpController<br/>(JSON-RPC Tool Dispatch)"]
    end

    Client --> Grant
    Grant --> Token
    Owner -->|Approves via| AuthCtrl
    AuthCtrl --> Grant
    AppsCtrl --> Client
    Token --> MCPCtrl
```

**Sources:** [spree/api/lib/spree/api/oauth.rb:1-25](), [spree/core/app/models/spree/oauth_application.rb:1-23](), [spree/api/app/controllers/spree/api/v3/admin/oauth/authorizations_controller.rb:15-59]()

---

## Scoped Authorization Concern

Controllers in the Admin API inherit scope-checking behavior via `Spree::Api::V3::ScopedAuthorization` [spree/api/app/controllers/concerns/spree/api/v3/scoped_authorization.rb:4-18]().

### Scope Enforcement Logic
1. **Controller Declaration**: Controllers declare the resource they govern using `scoped_resource :name` (e.g., `scoped_resource :orders`) [spree/api/app/controllers/concerns/spree/api/v3/scoped_authorization.rb:7-12]().
2. **Action Mapping**: HTTP actions map to permission kinds: `index` and `show` resolve to `read_*`, while mutating actions resolve to `write_*` [spree/api/app/controllers/concerns/spree/api/v3/scoped_authorization.rb:13-15]().
3. **Principal Dispatch**:
   - Requests authenticated via **Secret API Key** verify that `current_api_key.has_scope?(required)` holds true [spree/api/app/controllers/concerns/spree/api/v3/scoped_authorization.rb:125-133]().
   - Requests authenticated via **JWT Admin** delegate authorization to CanCanCan abilities and role permission keys (`current_ability.permission_keys`) [spree/api/app/controllers/concerns/spree/api/v3/scoped_authorization.rb:5-6, 136-152]().

**Sources:** [spree/api/app/controllers/concerns/spree/api/v3/scoped_authorization.rb:1-152]()

---

## CanCanCan Abilities and Permission Configuration

Authorization rules for signed-in staff and roles are managed by `Spree::Ability` and configured via `Spree::PermissionConfiguration` [spree/core/lib/spree/core/permission_configuration.rb:1-10](), [spree/core/app/models/spree/ability.rb:1-20]().

### Permission Catalog and Scopes
Extensions and core modules register scopes via `Spree.permissions.register_scope`:
- Each registration generates `read_<name>` and `write_<name>` keys [spree/core/lib/spree/core/permission_configuration.rb:43-57]().
- Roles store these permission keys on `Spree::Role#permissions` [spree/core/lib/spree/core/permission_configuration.rb:6-8]().
- `Spree::PermissionConfiguration#activate_key` maps read keys to `[:read, :admin]` CanCanCan rules and write keys to `:manage` [spree/core/lib/spree/core/permission_configuration.rb:159-177]().

**Sources:** [spree/core/lib/spree/core/permission_configuration.rb:1-180](), [spree/core/app/models/spree/ability.rb:1-45]()

---

# Page: Core Commerce Domain

# Core Commerce Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/store-api/metadata.mdx](docs/api-reference/store-api/metadata.mdx)
- [docs/developer/core-concepts/architecture.mdx](docs/developer/core-concepts/architecture.mdx)
- [docs/developer/core-concepts/calculators.mdx](docs/developer/core-concepts/calculators.mdx)
- [docs/developer/core-concepts/channels.mdx](docs/developer/core-concepts/channels.mdx)
- [docs/developer/core-concepts/inventory.mdx](docs/developer/core-concepts/inventory.mdx)
- [docs/developer/core-concepts/markets.mdx](docs/developer/core-concepts/markets.mdx)
- [docs/developer/core-concepts/media.mdx](docs/developer/core-concepts/media.mdx)
- [docs/developer/core-concepts/metafields.mdx](docs/developer/core-concepts/metafields.mdx)
- [docs/developer/core-concepts/pricing.mdx](docs/developer/core-concepts/pricing.mdx)
- [docs/developer/core-concepts/products.mdx](docs/developer/core-concepts/products.mdx)
- [docs/developer/core-concepts/staff-roles.mdx](docs/developer/core-concepts/staff-roles.mdx)
- [docs/developer/core-concepts/stores.mdx](docs/developer/core-concepts/stores.mdx)
- [docs/developer/core-concepts/taxes.mdx](docs/developer/core-concepts/taxes.mdx)
- [docs/developer/core-concepts/translations.mdx](docs/developer/core-concepts/translations.mdx)
- [docs/developer/customization/metadata.mdx](docs/developer/customization/metadata.mdx)
- [docs/developer/how-to/build-a-b2b-store.mdx](docs/developer/how-to/build-a-b2b-store.mdx)
- [packages/admin-sdk/tests/mocks/handlers.ts](packages/admin-sdk/tests/mocks/handlers.ts)
- [spree/api/app/controllers/spree/api/v3/admin/orders/fulfillments_controller.rb](spree/api/app/controllers/spree/api/v3/admin/orders/fulfillments_controller.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/custom_field_definitions_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/custom_field_definitions_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/orders/fulfillments_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/orders/fulfillments_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/custom_field_definitions_spec.rb](spree/api/spec/integration/spree/api/v3/admin/custom_field_definitions_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/orders/fulfillments_spec.rb](spree/api/spec/integration/spree/api/v3/admin/orders/fulfillments_spec.rb)
- [spree/core/app/models/spree/fulfillment_changer.rb](spree/core/app/models/spree/fulfillment_changer.rb)
- [spree/core/app/models/spree/line_item.rb](spree/core/app/models/spree/line_item.rb)
- [spree/core/app/models/spree/order_inventory.rb](spree/core/app/models/spree/order_inventory.rb)
- [spree/core/app/workflows/spree/fulfillments/cancel.rb](spree/core/app/workflows/spree/fulfillments/cancel.rb)
- [spree/core/app/workflows/spree/fulfillments/create.rb](spree/core/app/workflows/spree/fulfillments/create.rb)
- [spree/core/app/workflows/spree/fulfillments/fulfill.rb](spree/core/app/workflows/spree/fulfillments/fulfill.rb)
- [spree/core/lib/spree/core/dependencies.rb](spree/core/lib/spree/core/dependencies.rb)
- [spree/core/spec/models/spree/fulfilment_changer_spec.rb](spree/core/spec/models/spree/fulfilment_changer_spec.rb)
- [spree/core/spec/models/spree/inventory_unit_spec.rb](spree/core/spec/models/spree/inventory_unit_spec.rb)
- [spree/core/spec/models/spree/line_item_spec.rb](spree/core/spec/models/spree/line_item_spec.rb)
- [spree/core/spec/models/spree/order_inventory_spec.rb](spree/core/spec/models/spree/order_inventory_spec.rb)
- [spree/core/spec/models/spree/product_preorder_spec.rb](spree/core/spec/models/spree/product_preorder_spec.rb)
- [spree/core/spec/workflows/spree/fulfillments/cancel_spec.rb](spree/core/spec/workflows/spree/fulfillments/cancel_spec.rb)
- [spree/core/spec/workflows/spree/fulfillments/create_spec.rb](spree/core/spec/workflows/spree/fulfillments/create_spec.rb)
- [spree/core/spec/workflows/spree/fulfillments/fulfill_spec.rb](spree/core/spec/workflows/spree/fulfillments/fulfill_spec.rb)

</details>



This page provides an architectural overview of the commerce domain models and workflows implemented in `spree_core`. Spree Commerce organizes its business logic around a centralized set of interconnected domain models and workflow engines that support various business models including DTC, B2B, and multi-vendor marketplaces [docs/developer/core-concepts/architecture.mdx:14-30]().

## Commerce Domain Architecture

The core commerce domain bridges natural language business requirements to concrete Ruby classes within the Spree namespace.

**Diagram: Natural Language to Code Entity Space**

```mermaid
graph TB
    subgraph "Business Domain"
        Catalog["Catalog & Products"]
        Carts["Shopping Cart"]
        Orders["Placed Order"]
        Fulfillment["Parcel Fulfillment"]
    end

    subgraph "Spree Code Entity Space"
        Product["Spree::Product"]
        Variant["Spree::Variant"]
        Cart["Spree::Cart"]
        Order["Spree::Order"]
        LineItem["Spree::LineItem"]
        FulfillmentModel["Spree::Fulfillment"]
        StockLevel["Spree::StockLevel"]
    end

    Catalog -.-> Product
    Catalog -.-> Variant
    Carts -.-> Cart
    Carts -.-> LineItem
    Orders -.-> Order
    Fulfillment -.-> FulfillmentModel

    Product -- "has_many" --> Variant
    Cart -- "has_many" --> LineItem
    Order -- "has_many" --> LineItem
    LineItem -- "belongs_to" --> Variant
    Variant -- "has_many" --> StockLevel
    Order -- "has_many" --> FulfillmentModel
```

Sources: [docs/developer/core-concepts/architecture.mdx:18-76](), [spree/core/app/models/spree/line_item.rb:15-42]()

## Product and Catalog Management

Products are structured around a two-tier model where `Spree::Product` acts as the shared container for merchandising data (names, descriptions, metafields, and media), while `Spree::Variant` represents individual purchasable units with unique SKUs, pricing, and inventory tracking [docs/developer/core-concepts/products.mdx:8-12](). Categories and collections supersede legacy taxons, and custom fields allow schema-defined metadata.

For details, see [Product and Catalog Management](#3.1).

Sources: [docs/developer/core-concepts/products.mdx:6-85](), [docs/developer/core-concepts/metafields.mdx:13-44]()

## Carts, Checkout and Orders

Spree 6.0 introduces a strict cart/order split. A `Spree::Cart` is mutable and handles active shopper session modifications, whereas an immutable `Spree::Order` represents a confirmed financial contract [docs/developer/core-concepts/architecture.mdx:44-46](). Line items point dynamically to either a cart or an order via `#owner` [spree/core/app/models/spree/line_item.rb:15-17](). Workflows handle items addition, bulk upserts, and completion.

For details, see [Carts, Checkout and Orders](#3.2).

Sources: [spree/core/lib/spree/core/dependencies.rb:17-51](), [spree/core/app/models/spree/line_item.rb:128-134]()

## Pricing, Catalogs and Promotions

Pricing is multi-currency and extensible via `Spree::Price` records attached to variants, supporting price lists, volume tiers, customer groups, and B2B catalog agreements. The promotion engine applies rule-based discounts and price adjustments directly to order line items and totals.

For details, see [Pricing, Catalogs and Promotions](#3.3).

Sources: [docs/developer/core-concepts/architecture.mdx:57-70](), [docs/developer/core-concepts/pricing.mdx:1-30]()

## Payments and Payouts

Payment workflows abstract integrations with gateways like Stripe, Adyen, and PayPal using `Spree::Payment` and `Spree::PaymentMethod`. Payout providers and Stripe Connect support ledger transfers for multi-vendor marketplaces alongside robust webhook processing and money correctness enforcement.

For details, see [Payments and Payouts](#3.4).

Sources: [docs/developer/core-concepts/architecture.mdx:67-76](), [spree/core/lib/spree/core/dependencies.rb:52-62]()

## Inventory, Delivery and Fulfillment

Inventory is tracked per `Spree::StockLocation` using `Spree::StockLevel` records and typed stock movements. Fulfillments (`Spree::Fulfillment`) organize items into parcels with delivery methods, tracking numbers, and fulfillment workflows [spree/core/app/workflows/spree/fulfillments/fulfill.rb:21-45]().

For details, see [Inventory, Delivery and Fulfillment](#3.5).

Sources: [docs/developer/core-concepts/architecture.mdx:82-85](), [spree/core/app/workflows/spree/fulfillments/fulfill.rb:21-45]()

## Taxes and Compliance

Tax calculations are handled either internally via tax rates and categories or externally through providers like Avalara. The domain manages tax identifiers, exemption certificates, duties, customs fees, and inclusive vs. added-on tax rules to satisfy legal compliance across global jurisdictions.

For details, see [Taxes and Compliance](#3.6).

Sources: [spree/core/app/models/spree/line_item.rb:20-20](), [docs/developer/core-concepts/taxes.mdx:1-30]()

## Returns, Exchanges and Claims

The post-sale domain orchestrates return merchandise authorizations (RMAs), exchanges, claims, and refund lifecycles. Workflows tie returned inventory units back to stock locations and manage refund authorisations via admin and seller API endpoints.

For details, see [Returns, Exchanges and Claims](#3.7).

Sources: [spree/core/lib/spree/core/dependencies.rb:112-123]()

## Stores, Markets and Channels

`Spree::Store` acts as the root multi-tenant scoping boundary [docs/developer/core-concepts/stores.mdx:8-20](). Stores own channels (selling surfaces) and markets (currency, locale, and country bundles) to segment regional storefronts and B2B portals [docs/developer/core-concepts/stores.mdx:97-105]().

For details, see [Stores, Markets and Channels](#3.8).

Sources: [docs/developer/core-concepts/stores.mdx:6-30](), [docs/developer/core-concepts/channels.mdx:1-25]()

## Customers, Users and Addresses

Customer management differentiates between `Spree::Customer` (shoppers), `Spree::AdminUser` (back-office staff), and address management services. Customers maintain address books, store credits, and scoped associations.

For details, see [Customers, Users and Addresses](#3.9).

Sources: [docs/developer/core-concepts/architecture.mdx:71-71]()

## Model Preferences and Typed Configuration

Spree utilizes the `Preferable` system to provide typed preference schemas, JSON schema generation, and secret masking across models and engines. Calculated adjustments and associations leverage these typed configurations for extensible behavior.

For details, see [Model Preferences and Typed Configuration](#3.10).

Sources: [spree/core/lib/spree/core/dependencies.rb:5-123]()

---

# Page: Product and Catalog Management

# Product and Catalog Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/6.0-admin-spa.md](docs/plans/6.0-admin-spa.md)
- [docs/plans/6.0-channels-catalogs-b2b.md](docs/plans/6.0-channels-catalogs-b2b.md)
- [docs/plans/6.0-digital-assets.md](docs/plans/6.0-digital-assets.md)
- [docs/plans/6.0-remove-master-variant.md](docs/plans/6.0-remove-master-variant.md)
- [docs/plans/6.0-replace-taxons-with-categories.md](docs/plans/6.0-replace-taxons-with-categories.md)
- [packages/admin-sdk/src/types/generated/Category.ts](packages/admin-sdk/src/types/generated/Category.ts)
- [packages/admin-sdk/src/types/generated/Import.ts](packages/admin-sdk/src/types/generated/Import.ts)
- [packages/admin-sdk/src/types/generated/OptionType.ts](packages/admin-sdk/src/types/generated/OptionType.ts)
- [packages/admin-sdk/src/types/generated/Price.ts](packages/admin-sdk/src/types/generated/Price.ts)
- [packages/sdk/src/types/generated/CustomField.ts](packages/sdk/src/types/generated/CustomField.ts)
- [spree/api/app/controllers/spree/api/v3/admin/exports_controller.rb](spree/api/app/controllers/spree/api/v3/admin/exports_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/imports_controller.rb](spree/api/app/controllers/spree/api/v3/admin/imports_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/products/variants_controller.rb](spree/api/app/controllers/spree/api/v3/admin/products/variants_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/products_controller.rb](spree/api/app/controllers/spree/api/v3/admin/products_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/translations/batches_controller.rb](spree/api/app/controllers/spree/api/v3/admin/translations/batches_controller.rb)
- [spree/api/app/controllers/spree/api/v3/resource_controller.rb](spree/api/app/controllers/spree/api/v3/resource_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/digital_links_controller.rb](spree/api/app/controllers/spree/api/v3/store/digital_links_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/products/filters_controller.rb](spree/api/app/controllers/spree/api/v3/store/products/filters_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/products_controller.rb](spree/api/app/controllers/spree/api/v3/store/products_controller.rb)
- [spree/api/app/serializers/spree/api/v3/admin/category_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/category_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/import_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/import_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/product_filters_serializer.rb](spree/api/app/serializers/spree/api/v3/product_filters_serializer.rb)
- [spree/api/app/services/spree/api/v3/filters_aggregator.rb](spree/api/app/services/spree/api/v3/filters_aggregator.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/categories_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/categories_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/imports_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/imports_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/products_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/products_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/resource_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/resource_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/digital_links_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/digital_links_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/products/filters_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/products/filters_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/products_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/products_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/imports_spec.rb](spree/api/spec/integration/spree/api/v3/admin/imports_spec.rb)
- [spree/api/spec/services/spree/api/v3/filters_aggregator_spec.rb](spree/api/spec/services/spree/api/v3/filters_aggregator_spec.rb)
- [spree/core/app/jobs/spree/imports/create_rows_job.rb](spree/core/app/jobs/spree/imports/create_rows_job.rb)
- [spree/core/app/jobs/spree/imports/process_group_job.rb](spree/core/app/jobs/spree/imports/process_group_job.rb)
- [spree/core/app/jobs/spree/imports/process_job.rb](spree/core/app/jobs/spree/imports/process_job.rb)
- [spree/core/app/jobs/spree/imports/process_rows_job.rb](spree/core/app/jobs/spree/imports/process_rows_job.rb)
- [spree/core/app/jobs/spree/products/auto_match_taxons_job.rb](spree/core/app/jobs/spree/products/auto_match_taxons_job.rb)
- [spree/core/app/models/concerns/spree/product_scopes.rb](spree/core/app/models/concerns/spree/product_scopes.rb)
- [spree/core/app/models/concerns/spree/translatable_resource.rb](spree/core/app/models/concerns/spree/translatable_resource.rb)
- [spree/core/app/models/spree/classification.rb](spree/core/app/models/spree/classification.rb)
- [spree/core/app/models/spree/digital_asset.rb](spree/core/app/models/spree/digital_asset.rb)
- [spree/core/app/models/spree/digital_asset_provider/base.rb](spree/core/app/models/spree/digital_asset_provider/base.rb)
- [spree/core/app/models/spree/digital_asset_provider/file.rb](spree/core/app/models/spree/digital_asset_provider/file.rb)
- [spree/core/app/models/spree/digital_delivery.rb](spree/core/app/models/spree/digital_delivery.rb)
- [spree/core/app/models/spree/digital_link.rb](spree/core/app/models/spree/digital_link.rb)
- [spree/core/app/models/spree/exports/products.rb](spree/core/app/models/spree/exports/products.rb)
- [spree/core/app/models/spree/import.rb](spree/core/app/models/spree/import.rb)
- [spree/core/app/models/spree/import_mapping.rb](spree/core/app/models/spree/import_mapping.rb)
- [spree/core/app/models/spree/import_row.rb](spree/core/app/models/spree/import_row.rb)
- [spree/core/app/models/spree/import_schemas/products.rb](spree/core/app/models/spree/import_schemas/products.rb)
- [spree/core/app/models/spree/imports/product_translations.rb](spree/core/app/models/spree/imports/product_translations.rb)
- [spree/core/app/models/spree/option_type.rb](spree/core/app/models/spree/option_type.rb)
- [spree/core/app/models/spree/option_value.rb](spree/core/app/models/spree/option_value.rb)
- [spree/core/app/models/spree/policy.rb](spree/core/app/models/spree/policy.rb)
- [spree/core/app/models/spree/product.rb](spree/core/app/models/spree/product.rb)
- [spree/core/app/models/spree/product_option_type.rb](spree/core/app/models/spree/product_option_type.rb)
- [spree/core/app/models/spree/promotion/rules/taxon.rb](spree/core/app/models/spree/promotion/rules/taxon.rb)
- [spree/core/app/models/spree/taxon.rb](spree/core/app/models/spree/taxon.rb)
- [spree/core/app/models/spree/translations/batch.rb](spree/core/app/models/spree/translations/batch.rb)
- [spree/core/app/models/spree/variant.rb](spree/core/app/models/spree/variant.rb)
- [spree/core/app/presenters/spree/csv/product_variant_presenter.rb](spree/core/app/presenters/spree/csv/product_variant_presenter.rb)
- [spree/core/app/services/spree/imports/row_processors/base.rb](spree/core/app/services/spree/imports/row_processors/base.rb)
- [spree/core/app/services/spree/imports/row_processors/product_translation.rb](spree/core/app/services/spree/imports/row_processors/product_translation.rb)
- [spree/core/app/services/spree/imports/row_processors/product_variant.rb](spree/core/app/services/spree/imports/row_processors/product_variant.rb)
- [spree/core/app/services/spree/products/auto_match_taxons.rb](spree/core/app/services/spree/products/auto_match_taxons.rb)
- [spree/core/app/services/spree/sample_data/helper.rb](spree/core/app/services/spree/sample_data/helper.rb)
- [spree/core/app/services/spree/sample_data/import_builder.rb](spree/core/app/services/spree/sample_data/import_builder.rb)
- [spree/core/app/services/spree/sample_data/import_runner.rb](spree/core/app/services/spree/sample_data/import_runner.rb)
- [spree/core/app/services/spree/taxons/add_products.rb](spree/core/app/services/spree/taxons/add_products.rb)
- [spree/core/app/services/spree/taxons/regenerate_products.rb](spree/core/app/services/spree/taxons/regenerate_products.rb)
- [spree/core/app/services/spree/taxons/remove_products.rb](spree/core/app/services/spree/taxons/remove_products.rb)
- [spree/core/app/workflows/spree/gift_cards/cancel.rb](spree/core/app/workflows/spree/gift_cards/cancel.rb)
- [spree/core/db/migrate/20260627000001_add_products_count_to_spree_taxons.rb](spree/core/db/migrate/20260627000001_add_products_count_to_spree_taxons.rb)
- [spree/core/db/migrate/20260630000001_add_default_variant_id_to_spree_products.rb](spree/core/db/migrate/20260630000001_add_default_variant_id_to_spree_products.rb)
- [spree/core/db/migrate/20260710000001_add_import_id_status_index_to_spree_import_rows.rb](spree/core/db/migrate/20260710000001_add_import_id_status_index_to_spree_import_rows.rb)
- [spree/core/db/migrate/20260812000001_add_provider_type_to_spree_digital_assets.rb](spree/core/db/migrate/20260812000001_add_provider_type_to_spree_digital_assets.rb)
- [spree/core/db/migrate/20260812000002_add_metadata_to_spree_digital_assets.rb](spree/core/db/migrate/20260812000002_add_metadata_to_spree_digital_assets.rb)
- [spree/core/lib/tasks/remove_master_variant.rake](spree/core/lib/tasks/remove_master_variant.rake)
- [spree/core/lib/tasks/taxons.rake](spree/core/lib/tasks/taxons.rake)
- [spree/core/spec/jobs/spree/imports/create_rows_job_spec.rb](spree/core/spec/jobs/spree/imports/create_rows_job_spec.rb)
- [spree/core/spec/jobs/spree/imports/process_group_job_spec.rb](spree/core/spec/jobs/spree/imports/process_group_job_spec.rb)
- [spree/core/spec/jobs/spree/imports/process_job_spec.rb](spree/core/spec/jobs/spree/imports/process_job_spec.rb)
- [spree/core/spec/jobs/spree/imports/process_rows_job_spec.rb](spree/core/spec/jobs/spree/imports/process_rows_job_spec.rb)
- [spree/core/spec/lib/tasks/remove_master_variant_spec.rb](spree/core/spec/lib/tasks/remove_master_variant_spec.rb)
- [spree/core/spec/lib/tasks/taxons_spec.rb](spree/core/spec/lib/tasks/taxons_spec.rb)
- [spree/core/spec/models/spree/category_spec.rb](spree/core/spec/models/spree/category_spec.rb)
- [spree/core/spec/models/spree/concerns/translatable_resource_spec.rb](spree/core/spec/models/spree/concerns/translatable_resource_spec.rb)
- [spree/core/spec/models/spree/digital_asset_provider/base_spec.rb](spree/core/spec/models/spree/digital_asset_provider/base_spec.rb)
- [spree/core/spec/models/spree/digital_asset_spec.rb](spree/core/spec/models/spree/digital_asset_spec.rb)
- [spree/core/spec/models/spree/digital_link_spec.rb](spree/core/spec/models/spree/digital_link_spec.rb)
- [spree/core/spec/models/spree/exports/products_spec.rb](spree/core/spec/models/spree/exports/products_spec.rb)
- [spree/core/spec/models/spree/import_row_spec.rb](spree/core/spec/models/spree/import_row_spec.rb)
- [spree/core/spec/models/spree/import_spec.rb](spree/core/spec/models/spree/import_spec.rb)
- [spree/core/spec/models/spree/option_type_spec.rb](spree/core/spec/models/spree/option_type_spec.rb)
- [spree/core/spec/models/spree/option_value_spec.rb](spree/core/spec/models/spree/option_value_spec.rb)
- [spree/core/spec/models/spree/product/scopes_spec.rb](spree/core/spec/models/spree/product/scopes_spec.rb)
- [spree/core/spec/models/spree/product_spec.rb](spree/core/spec/models/spree/product_spec.rb)
- [spree/core/spec/models/spree/taxon_category_aliases_spec.rb](spree/core/spec/models/spree/taxon_category_aliases_spec.rb)
- [spree/core/spec/models/spree/translations/batch_spec.rb](spree/core/spec/models/spree/translations/batch_spec.rb)
- [spree/core/spec/models/spree/variant_spec.rb](spree/core/spec/models/spree/variant_spec.rb)
- [spree/core/spec/presenters/spree/csv/product_variant_presenter_spec.rb](spree/core/spec/presenters/spree/csv/product_variant_presenter_spec.rb)
- [spree/core/spec/services/spree/imports/row_processors/customer_spec.rb](spree/core/spec/services/spree/imports/row_processors/customer_spec.rb)
- [spree/core/spec/services/spree/imports/row_processors/product_translation_spec.rb](spree/core/spec/services/spree/imports/row_processors/product_translation_spec.rb)
- [spree/core/spec/services/spree/imports/row_processors/product_variant_spec.rb](spree/core/spec/services/spree/imports/row_processors/product_variant_spec.rb)
- [spree/core/spec/services/spree/sample_data/import_runner_spec.rb](spree/core/spec/services/spree/sample_data/import_runner_spec.rb)
- [spree/core/spec/workflows/spree/gift_cards/cancel_spec.rb](spree/core/spec/workflows/spree/gift_cards/cancel_spec.rb)

</details>



The Product and Catalog Management domain in Spree (`spree_core` and `spree_api`) handles catalog organization, product definitions, multi-variant configurations, custom fields, categorization, digital assets, and bulk imports. In Spree 6.0, the catalog architecture features streamlined variant delegation, dedicated categories and collections replacing legacy taxons, and expanded API v3 support [docs/plans/6.0-replace-taxons-with-categories.md:1-20]().

---

## 1. Product and Variant Core Architecture

Products represent entities for sale, while variants represent specific purchasable SKUs or variations (such as size, color, or material). In Spree 6.0, every product has a `default_variant` (the legacy "master variant" terminology has been removed) [spree/core/app/models/spree/product.rb:8-12](). All purchasable attributes like pricing, inventory tracking, weight, and dimensions live directly on variants [spree/api/app/controllers/spree/api/v3/admin/products_controller.rb:11-12]().

```mermaid
classDiagram
    direction LR
    class Spree_Product["Spree::Product"] {
        +has_prefix_id :prod
        +String name
        +String slug
        +String status
        +default_variant_id
    }
    class Spree_Variant["Spree::Variant"] {
        +has_prefix_id :variant
        +String sku
        +Decimal cost_price
        +Boolean track_inventory
    }
    class Spree_Category["Spree::Category"] {
        +has_prefix_id :ctg
        +String name
    }
    class Spree_Collection["Spree::Collection"] {
        +has_prefix_id :coll
        +String name
    }

    Spree_Product "1" --> "1" Spree_Variant : default_variant
    Spree_Product "1" --> "*" Spree_Variant : variants
    Spree_Product "*" --> "*" Spree_Category : categories
    Spree_Product "*" --> "*" Spree_Collection : collections
```
Sources: [spree/core/app/models/spree/product.rb:16-20](), [spree/core/app/models/spree/variant.rb:2-4](), [spree/core/app/models/spree/product.rb:83-84](), [spree/core/app/models/spree/product.rb:142-143]()

Products transition through distinct statuses (`STATUSES = %w[draft active archived]`) and marketplace review lifecycles (`REVIEW_STATUSES = %w[proposed rejected]`) [spree/core/app/models/spree/product.rb:51-56]().

### Code Entity Mapping
The mapping between natural language business concepts and Spree's internal Ruby classes is structured as follows:

```mermaid
graph TD
    LP["Catalog Product"] --> CP["Spree::Product"]
    LV["SKU / Item Variation"] --> CV["Spree::Variant"]
    LTYPE["Product Type Definition"] --> CTYPE["Spree::ProductType"]
    LCAT["Hierarchical Category"] --> CCAT["Spree::Category"]
    LCOLL["Curated Collection"] --> CCOLL["Spree::Collection"]
    LFILE["Digital Asset Download"] --> CDIG["Spree::DigitalAsset"]

    classDef default stroke:#333,fill:#fff;
```
Sources: [spree/core/app/models/spree/product.rb:16-37](), [spree/core/app/models/spree/variant.rb:2-15]()

---

## 2. Option Types, Option Values, and Product Types

Products with options (e.g., clothing available in multiple sizes and colors) use option types to build matrix variants.

- **`Spree::OptionType`**: Represents a dimension of variation (e.g., `color`, `size`) with a presentation name.
- **`Spree::OptionValue`**: Specific values under an option type (e.g., `red`, `blue`, `XL`).
- **`Spree::ProductType`**: Templates that seed option types, categories, and custom field definitions onto newly created products without binding them to a rigid inheritance tree.

Sources: [spree/core/app/models/spree/product.rb:81-82](), [spree/core/app/models/spree/variant.rb:74-75](), [spree/api/app/controllers/spree/api/v3/admin/products_controller.rb:24-26]()

---

## 3. Categories and Collections (Replacing Taxons)

Spree 6.0 splits the legacy overloaded `Taxon` model into two distinct paradigms [docs/plans/6.0-replace-taxons-with-categories.md:9-16]():

1. **`Spree::Category`**: Hierarchical product classification (e.g., `Men > Clothing > T-Shirts`). It forms a single nested-set tree per store, managing manual product placements via `Spree::ProductCategory` (`spree_product_categories`) [docs/plans/6.0-replace-taxons-with-categories.md:13-18]().
2. **`Spree::Collection`**: Flat, curated, or rule-based product groupings (e.g., "Summer Sale", "New Arrivals") managed via `Spree::ProductCollection` [docs/plans/6.0-replace-taxons-with-categories.md:13-18]().

```ruby
# Example category lookup and scope traversal
Spree::Product.in_category(category_or_id)
Spree::Product.in_collection(collection_or_id)
```
Sources: [spree/core/app/models/concerns/spree/product_scopes.rb:122-152](), [docs/plans/6.0-replace-taxons-with-categories.md:10-18]()

Sources: [docs/plans/6.0-replace-taxons-with-categories.md:1-20](), [spree/core/app/models/concerns/spree/product_scopes.rb:112-152]()

---

## 4. Tags, Custom Fields, and Metafields

### Tags
Products include support for flat tagging via `acts_as_taggable_on` (tags and labels), scoped by store tenancy (`store_id`) [spree/core/app/models/spree/product.rb:21-23]().

### Custom Fields and Metafields
Custom fields provide schema-driven attributes linked to product types and definitions [spree/api/app/controllers/spree/api/v3/admin/products_controller.rb:40-41](). They support typed queries and sorting prefixes (`cf_custom_...`) in both the Admin and Storefront APIs [spree/api/spec/controllers/spree/api/v3/admin/products_controller_spec.rb:73-117](), [spree/api/spec/controllers/spree/api/v3/store/products_controller_spec.rb:163-186](). General unstructured JSONB metadata is also available via `Spree::Metadata` [spree/core/app/models/spree/product.rb:32]().

Sources: [spree/core/app/models/spree/product.rb:21-34](), [spree/api/app/controllers/spree/api/v3/admin/products_controller.rb:40-41](), [spree/api/spec/controllers/spree/api/v3/admin/products_controller_spec.rb:73-117]()

---

##  5. Media and Digital Assets

### Media Management
Media assets (`Spree::Media`) handle images and videos associated with products and variants, respecting positional ordering and primary media flags [spree/core/app/models/spree/variant.rb:77-88]().

### Digital Assets (`Spree::DigitalAsset`)
Downloadable files or provider-backed entitlements are modeled via `Spree::DigitalAsset` (formerly `Spree::Digital`), linked directly to variants [docs/plans/6.0-digital-assets.md:15-30](). 
- **`Spree::DigitalLink`**: Generates secure, expiring tokens per purchase.
- **Limits**: Supports per-asset download click and day overrides, falling back to store configuration defaults [docs/plans/6.0-digital-assets.md:21]()
- **Transport**: Employs signed storage URLs to redirect downloads securely without proxying raw bytes through Puma workers [docs/plans/6.0-digital-assets.md:22]().

Sources: [spree/core/app/models/spree/variant.rb:106-107](), [docs/plans/6.0-digital-assets.md:15-30]()

---

## 6. Translations and Localization

Products support translatable attributes (such as `name`, `description`, `slug`, `meta_title`) via Mobility (`Spree::TranslatableResource`) [spree/core/app/models/spree/product.rb:27](), [spree/core/app/models/spree/product.rb:60-63](). Rich text fields like descriptions have dedicated sanitization rules applied across locale translation models [spree/core/app/models/spree/product.rb:64-75]().

Sources: [spree/core/app/models/spree/product.rb:27](), [spree/core/app/models/spree/product.rb:60-75]()

---

## 7. CSV Import and Export

Bulk catalog operations are processed using row processors such as `Spree::Imports::RowProcessors::ProductVariant` [spree/core/app/services/spree/imports/row_processors/product_variant.rb:4-10]().

```mermaid
sequenceDiagram
    participant CSV as "CSV File Upload"
    participant Job as "Spree::Imports::ProcessRowsJob"
    participant Processor as "Spree::Imports::RowProcessors::ProductVariant"
    participant Prod as "Spree::Product / Variant"

    CSV->>Job: "Enqueue import batch rows"
    Job->>Processor: "Initialize row processing"
    Processor->>Prod: "Find or initialize product by slug"
    Processor->>Prod: "Upsert variant attributes & pricing"
    Processor->>Prod: "Attach custom fields, categories, media"
    Prod-->>Processor: "Persist record successfully"
```
Sources: [spree/core/app/services/spree/imports/row_processors/product_variant.rb:11-86]()

- **Decimals & Formatting**: Numeric attributes are explicitly parsed and validated via `Spree::Money::Rounding.parse_decimal` [spree/core/app/services/spree/imports/row_processors/product_variant.rb:8-13]().
- **Variant Identification**: Rows without options map to the default variant, while option-bearing rows instantiate specific variant matrix records [spree/core/app/services/spree/imports/row_processors/product_variant.rb:25-33]().

Sources: [spree/core/app/services/spree/imports/row_processors/product_variant.rb:1-86](), [docs/plans/6.0-digital-assets.md:24]()

---

# Page: Carts, Checkout and Orders

# Carts, Checkout and Orders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/core-concepts/carts.mdx](docs/developer/core-concepts/carts.mdx)
- [docs/developer/core-concepts/orders.mdx](docs/developer/core-concepts/orders.mdx)
- [packages/admin-sdk/examples/orders/cancel.ts](packages/admin-sdk/examples/orders/cancel.ts)
- [packages/admin-sdk/src/types/generated/ProductType.ts](packages/admin-sdk/src/types/generated/ProductType.ts)
- [packages/admin-sdk/src/types/generated/ProductTypeCustomFieldDefinition.ts](packages/admin-sdk/src/types/generated/ProductTypeCustomFieldDefinition.ts)
- [spree/api/app/controllers/concerns/spree/api/v3/cart_resolvable.rb](spree/api/app/controllers/concerns/spree/api/v3/cart_resolvable.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/order_lock.rb](spree/api/app/controllers/concerns/spree/api/v3/order_lock.rb)
- [spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb](spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/product_types_controller.rb](spree/api/app/controllers/spree/api/v3/admin/product_types_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/carts/items_controller.rb](spree/api/app/controllers/spree/api/v3/store/carts/items_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/carts_controller.rb](spree/api/app/controllers/spree/api/v3/store/carts_controller.rb)
- [spree/api/app/serializers/spree/api/v3/admin/product_type_custom_field_definition_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/product_type_custom_field_definition_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/product_type_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/product_type_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/product_type_serializer.rb](spree/api/app/serializers/spree/api/v3/product_type_serializer.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/customers/addresses_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/customers/addresses_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/orders_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/orders_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/product_types_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/product_types_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/carts/items_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/carts/items_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/carts_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/carts_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/customer/addresses_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/customer/addresses_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/orders_spec.rb](spree/api/spec/integration/spree/api/v3/admin/orders_spec.rb)
- [spree/core/app/models/concerns/spree/purchase/addresses.rb](spree/core/app/models/concerns/spree/purchase/addresses.rb)
- [spree/core/app/models/concerns/spree/purchase/channel.rb](spree/core/app/models/concerns/spree/purchase/channel.rb)
- [spree/core/app/models/concerns/spree/purchase/currency.rb](spree/core/app/models/concerns/spree/purchase/currency.rb)
- [spree/core/app/models/concerns/spree/purchase/locale.rb](spree/core/app/models/concerns/spree/purchase/locale.rb)
- [spree/core/app/models/concerns/spree/purchase/market.rb](spree/core/app/models/concerns/spree/purchase/market.rb)
- [spree/core/app/models/concerns/spree/user_address.rb](spree/core/app/models/concerns/spree/user_address.rb)
- [spree/core/app/models/spree/address.rb](spree/core/app/models/spree/address.rb)
- [spree/core/app/models/spree/cart.rb](spree/core/app/models/spree/cart.rb)
- [spree/core/app/models/spree/fulfillment.rb](spree/core/app/models/spree/fulfillment.rb)
- [spree/core/app/models/spree/order.rb](spree/core/app/models/spree/order.rb)
- [spree/core/app/models/spree/payment_split.rb](spree/core/app/models/spree/payment_split.rb)
- [spree/core/app/models/spree/shipment.rb](spree/core/app/models/spree/shipment.rb)
- [spree/core/app/services/spree/addresses/create.rb](spree/core/app/services/spree/addresses/create.rb)
- [spree/core/app/services/spree/addresses/update.rb](spree/core/app/services/spree/addresses/update.rb)
- [spree/core/app/services/spree/carts/create.rb](spree/core/app/services/spree/carts/create.rb)
- [spree/core/app/services/spree/carts/split_by_seller.rb](spree/core/app/services/spree/carts/split_by_seller.rb)
- [spree/core/app/services/spree/carts/update.rb](spree/core/app/services/spree/carts/update.rb)
- [spree/core/app/services/spree/checkout/advance.rb](spree/core/app/services/spree/checkout/advance.rb)
- [spree/core/app/services/spree/order_groups/allocate_payments.rb](spree/core/app/services/spree/order_groups/allocate_payments.rb)
- [spree/core/app/services/spree/orders/build_fulfillments.rb](spree/core/app/services/spree/orders/build_fulfillments.rb)
- [spree/core/app/services/spree/orders/create_from_cart.rb](spree/core/app/services/spree/orders/create_from_cart.rb)
- [spree/core/app/services/spree/orders/update.rb](spree/core/app/services/spree/orders/update.rb)
- [spree/core/app/subscribers/spree/seller_onboarding_subscriber.rb](spree/core/app/subscribers/spree/seller_onboarding_subscriber.rb)
- [spree/core/app/workflows/spree/carts/add_item.rb](spree/core/app/workflows/spree/carts/add_item.rb)
- [spree/core/app/workflows/spree/carts/complete.rb](spree/core/app/workflows/spree/carts/complete.rb)
- [spree/core/app/workflows/spree/carts/recalculate.rb](spree/core/app/workflows/spree/carts/recalculate.rb)
- [spree/core/app/workflows/spree/carts/recalculate_totals.rb](spree/core/app/workflows/spree/carts/recalculate_totals.rb)
- [spree/core/app/workflows/spree/carts/upsert_items.rb](spree/core/app/workflows/spree/carts/upsert_items.rb)
- [spree/core/app/workflows/spree/orders/cancel.rb](spree/core/app/workflows/spree/orders/cancel.rb)
- [spree/core/db/migrate/20261009000001_change_money_columns_to_decimal_19_4.rb](spree/core/db/migrate/20261009000001_change_money_columns_to_decimal_19_4.rb)
- [spree/core/lib/spree/checkout/default_requirements.rb](spree/core/lib/spree/checkout/default_requirements.rb)
- [spree/core/lib/spree/hooks.rb](spree/core/lib/spree/hooks.rb)
- [spree/core/lib/spree/testing_support/factories/order_factory.rb](spree/core/lib/spree/testing_support/factories/order_factory.rb)
- [spree/core/lib/spree/workflow.rb](spree/core/lib/spree/workflow.rb)
- [spree/core/spec/lib/spree/checkout/requirements_spec.rb](spree/core/spec/lib/spree/checkout/requirements_spec.rb)
- [spree/core/spec/lib/spree/workflow_spec.rb](spree/core/spec/lib/spree/workflow_spec.rb)
- [spree/core/spec/models/concerns/spree/purchase/addresses_spec.rb](spree/core/spec/models/concerns/spree/purchase/addresses_spec.rb)
- [spree/core/spec/models/spree/address_spec.rb](spree/core/spec/models/spree/address_spec.rb)
- [spree/core/spec/models/spree/cart_spec.rb](spree/core/spec/models/spree/cart_spec.rb)
- [spree/core/spec/models/spree/fulfillment/grouped_capture_spec.rb](spree/core/spec/models/spree/fulfillment/grouped_capture_spec.rb)
- [spree/core/spec/models/spree/order/shipments_spec.rb](spree/core/spec/models/spree/order/shipments_spec.rb)
- [spree/core/spec/models/spree/order_spec.rb](spree/core/spec/models/spree/order_spec.rb)
- [spree/core/spec/models/spree/shipment_spec.rb](spree/core/spec/models/spree/shipment_spec.rb)
- [spree/core/spec/services/spree/addresses/update_spec.rb](spree/core/spec/services/spree/addresses/update_spec.rb)
- [spree/core/spec/services/spree/carts/create_spec.rb](spree/core/spec/services/spree/carts/create_spec.rb)
- [spree/core/spec/services/spree/carts/update_spec.rb](spree/core/spec/services/spree/carts/update_spec.rb)
- [spree/core/spec/services/spree/orders/create_spec.rb](spree/core/spec/services/spree/orders/create_spec.rb)
- [spree/core/spec/services/spree/orders/update_spec.rb](spree/core/spec/services/spree/orders/update_spec.rb)
- [spree/core/spec/subscribers/spree/payment_split_subscriber_spec.rb](spree/core/spec/subscribers/spree/payment_split_subscriber_spec.rb)
- [spree/core/spec/workflows/spree/carts/add_item_spec.rb](spree/core/spec/workflows/spree/carts/add_item_spec.rb)
- [spree/core/spec/workflows/spree/carts/complete_spec.rb](spree/core/spec/workflows/spree/carts/complete_spec.rb)
- [spree/core/spec/workflows/spree/carts/complete_split_spec.rb](spree/core/spec/workflows/spree/carts/complete_split_spec.rb)
- [spree/core/spec/workflows/spree/carts/recalculate_totals_spec.rb](spree/core/spec/workflows/spree/carts/recalculate_totals_spec.rb)
- [spree/core/spec/workflows/spree/orders/cancel_spec.rb](spree/core/spec/workflows/spree/orders/cancel_spec.rb)
- [spree/core/spec/workflows/spree/sellers/onboarding_lifecycle_spec.rb](spree/core/spec/workflows/spree/sellers/onboarding_lifecycle_spec.rb)

</details>



## Purpose and Scope

This document explains Spree's 6.0 cart/order split architecture, detailing the division between pre-completion shopping and checkout sessions (`Spree::Cart`) and immutable post-completion fulfillment records (`Spree::Order`). It covers cart workflows (`add_item`, `upsert_items`, `recalculate_totals`, `complete`, `split_by_seller`), checkout step requirements, line items, order locking, cancellation lifecycles, and the API controllers exposing these domains in Store and Admin surfaces.

For payment processing mechanisms, see [Payments and Payouts](#3.4). For inventory allocation and fulfillment, see [Inventory, Delivery and Fulfillment](#3.5). For admin order screens, see [Order, Fulfillment and Customer Admin Screens](#4.3).

**Sources:** [spree/core/app/models/spree/order.rb:1-11](), [spree/core/app/models/spree/cart.rb:1-15](), [spree/api/app/controllers/spree/api/v3/store/carts_controller.rb:1-15]()

## Architecture Overview

The order system handles the entire purchasing lifecycle. In Spree 6.0, carts and orders are separated into distinct models (`Spree::Cart` and `Spree::Order`), allowing active checkout modifications to occur independently from immutable financial and fulfillment ledgers.

### Code Entity Mapping

The following diagram bridges natural language commerce concepts to the specific Ruby classes and workflows implementing them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        CartConcept["Shopping Cart & Checkout Session"]
        WorkflowConcept["Completion & Split Workflow"]
        FinalOrderConcept["Immutable Placed Order"]
    end

    subgraph "Code Entity Space"
        CartModel["Spree::Cart<br/>(spree/core/app/models/spree/cart.rb)"]
        OrderModel["Spree::Order<br/>(spree/core/app/models/spree/order.rb)"]
        CompleteWorkflow["Spree::Carts::Complete<br/>(spree/core/app/workflows/spree/carts/complete.rb)"]
        SplitService["Spree::Carts::SplitBySeller<br/>(spree/core/app/services/spree/carts/split_by_seller.rb)"]
        StoreCartsCtrl["Spree::Api::V3::Store::CartsController<br/>(spree/api/app/controllers/spree/api/v3/store/carts_controller.rb)"]
        AdminOrdersCtrl["Spree::Api::V3::Admin::OrdersController<br/>(spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb)"]
    end

    CartConcept --- StoreCartsCtrl
    WorkflowConcept --- CompleteWorkflow
    FinalOrderConcept --- AdminOrdersCtrl
    
    StoreCartsCtrl -. manages .-> CartModel
    CompleteWorkflow -. converts .-> CartModel
    CompleteWorkflow -. generates .-> OrderModel
    SplitService -. partitions .-> OrderModel
    AdminOrdersCtrl -. queries .-> OrderModel
```

**Sources:** [spree/core/app/models/spree/cart.rb:1-10](), [spree/core/app/models/spree/order.rb:1-6](), [spree/core/app/workflows/spree/carts/complete.rb:1-20]()

## The 6.0 Cart vs Order Split

Spree 6.0 introduces a fundamental structural split between active purchasing sessions and completed transactions:

- **`Spree::Cart`**: Represents the pre-completion (shopping and checkout) phase [spree/core/app/models/spree/cart.rb:2-6](). Carts carry line items, fulfillment proposals, payment sessions, tax identifiers, and metadata [spree/core/app/models/spree/cart.rb:68-88](). They have no state machine status column; `completed_at` is the sole lifecycle marker [spree/core/app/models/spree/cart.rb:4-5](). Once completed, a cart becomes read-only (`readonly?`) [spree/core/app/models/spree/cart.rb:125-131]().
- **`Spree::Order`**: Represents the immutable post-purchase audit record and fulfillment container [spree/core/app/models/spree/order.rb:3-10]() with a unique `cart_id` pointer. Orders track fulfillment statuses (`FULFILLMENT_STATUSES`) and payment statuses (`PAYMENT_STATUSES`) [spree/core/app/models/spree/order.rb:13-19]().

**Sources:** [spree/core/app/models/spree/cart.rb:1-131](), [spree/core/app/models/spree/order.rb:1-66]()

## Cart Workflows and Services

Modifications to carts are coordinated by dedicated workflow and service objects rather than heavy model callbacks.

### Core Workflows and Services
1. **`Spree::Carts::AddItem` & `Spree::Carts::UpsertItems`**: Handles adding, updating quantities, or removing variant line items based on inventory availability and catalog rules.
2. **`Spree::Carts::RecalculateTotals`**: Evaluates item totals, promotions, delivery rates, taxes, and fees [spree/core/app/workflows/spree/carts/recalculate_totals.rb]() via pricing and taxation providers.
3. **`Spree::Carts::Complete`**: Executes a robust three-phase pipeline (`PREPARE`, `PAYMENT`, `FINALIZE`) with explicit transaction boundaries to transform a cart into a `Spree::Order` (or `Spree::OrderGroup` in a multi-vendor marketplace split) [spree/core/app/workflows/spree/carts/complete.rb:3-18]().
4. **`Spree::Carts::SplitBySeller`**: Partitions line items across multiple vendor boundaries when an order contains items from independent marketplace sellers [spree/core/app/services/spree/carts/split_by_seller.rb]().

```mermaid
sequenceDiagram
    participant Client as "Storefront API Client"
    participant CartsCtrl as "Spree::Api::V3::Store::CartsController"
    participant CompleteWf as "Spree::Carts::Complete"
    participant Cart as "Spree::Cart"
    participant Order as "Spree::Order"

    Client->>CartsCtrl: POST /api/v3/store/carts/:id/complete
    CartsCtrl->>CompleteWf: .call(cart: @cart, expected_total: ...)
    CompleteWf->>Cart: with_lock { guard & recalculate }
    CompleteWf->>Order: create draft order & copy items/fulfillments
    CompleteWf->>CompleteWf: process_payments (if required)
    CompleteWf->>Cart: update!(completed_at: Time.current)
    CompleteWf-->>CartsCtrl: Success(order / order_group)
    CartsCtrl-->>Client: 200 OK (Serialized Order)
```

**Sources:** [spree/core/app/workflows/spree/carts/complete.rb:1-71](), [spree/api/app/controllers/spree/api/v3/store/carts_controller.rb:1-146]()

## Checkout Flow and Requirements

Checkout progression is evaluated dynamically through `Spree::Checkout::Requirements` rather than rigid state-machine transitions. 

### Checkout Requirements & Steps
- **Dynamic Steps**: Depending on the cart contents, standard steps include `address`, `delivery`, `payment`, `confirm`, and `complete` [spree/core/spec/models/spree/cart_spec.rb:40-52]().
- **Digital vs Physical**: If a cart contains only digital items, `delivery_step_required?` evaluates to false, skipping the shipping selection step [spree/core/spec/models/spree/cart_spec.rb:55-60]().
- **Auto-Advance**: When a client updates cart parameters via the Store API, Spree automatically advances checkout validation requirements as far as possible [spree/api/app/controllers/spree/api/v3/store/carts_controller.rb:71-80]().

**Sources:** [spree/core/app/models/spree/cart.rb:27](), [spree/core/spec/models/spree/cart_spec.rb:28-70]()

## Order Locking and Concurrency

To prevent race conditions during high-concurrency checkouts and concurrent API updates, Spree implements explicit locking mechanisms.

- **`Spree::Api::V3::OrderLock`**: A controller concern that enforces version checking or database-level locking (`with_order_lock`), returning HTTP `409 Conflict` if version headers or locks mismatch [spree/api/app/controllers/concerns/spree/api/v3/order_lock.rb]().
- **Completion Claims**: `Spree::Cart` implements `completing_at` timestamps with a `COMPLETING_CLAIM_TTL` of 5 minutes to prevent double-click submissions from bricking carts while ensuring crashed processes release their lock [spree/core/app/models/spree/cart.rb:134-149]().

**Sources:** [spree/core/app/models/spree/cart.rb:41-45](), [spree/core/app/models/spree/cart.rb:134-149](), [spree/api/app/controllers/concerns/spree/api/v3/order_lock.rb:1-25]()

## Cancellation and Post-Completion State

Once an order is completed, mutations must go through dedicated service workflows.

- **`Spree::Orders::Cancel`**: Handles order cancellation, reason tracking (`cancel_reason_id`), restoking of inventory items, and optional downstream payment refunds [spree/core/app/workflows/spree/orders/cancel.rb]().
- **Fulfillment Alignment**: Fulfillments (`Spree::Fulfillment`) mirror order milestones, tracking shipment statuses (`unfulfilled`, `fulfilled`, `delivered`, `canceled`) and linking to carrier tracking data [spree/core/app/models/spree/fulfillment.rb:1-85]().

**Sources:** [spree/core/app/models/spree/fulfillment.rb:1-86](), [spree/core/app/workflows/spree/orders/cancel.rb:1-30]()

## Carts and Orders API Controllers

Spree exposes carts and orders through distinct API namespaces under v3:

1. **Store API (`Spree::Api::V3::Store::CartsController`)**: Manages shopping cart creation, item upserts, address assignments, requirement evaluation, and cart completion (`/api/v3/store/carts`) [spree/api/app/controllers/spree/api/v3/store/carts_controller.rb:1-120](). Guest carts are secured via tokens (`X-Spree-Token`), while authenticated users associate carts via JWT [spree/api/spec/controllers/spree/api/v3/store/carts_controller_spec.rb:21-35]().
2. **Admin API (`Spree::Api::V3::Admin::OrdersController`)**: Provides full operator control over draft and completed orders, supporting Ransack-typed filters, metadata, custom fields, order completion, cancellation, and refund authorizations (`/api/v3/admin/orders`) [spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb:1-125]().

**Sources:** [spree/api/app/controllers/spree/api/v3/store/carts_controller.rb:1-146](), [spree/api/app/controllers/spree/api/v3/admin/orders_controller.rb:1-128]()

---

# Page: Pricing, Catalogs and Promotions

# Pricing, Catalogs and Promotions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/core-concepts/promotions.mdx](docs/developer/core-concepts/promotions.mdx)
- [docs/plans/6.0-6.1-split-adjustments.md](docs/plans/6.0-6.1-split-adjustments.md)
- [docs/plans/6.0-catalog-agreement-rework.md](docs/plans/6.0-catalog-agreement-rework.md)
- [docs/plans/6.0-volume-pricing.md](docs/plans/6.0-volume-pricing.md)
- [docs/user/how-to/volume-pricing.mdx](docs/user/how-to/volume-pricing.mdx)
- [docs/user/promotions/create-a-promotion.mdx](docs/user/promotions/create-a-promotion.mdx)
- [docs/user/promotions/promotion-actions.mdx](docs/user/promotions/promotion-actions.mdx)
- [docs/user/promotions/promotion-rules.mdx](docs/user/promotions/promotion-rules.mdx)
- [packages/dashboard-ui/src/spree/bulk-price-table.tsx](packages/dashboard-ui/src/spree/bulk-price-table.tsx)
- [packages/dashboard-ui/src/spree/bulk-variants-table.tsx](packages/dashboard-ui/src/spree/bulk-variants-table.tsx)
- [packages/dashboard-ui/src/spree/data-grid/cells.tsx](packages/dashboard-ui/src/spree/data-grid/cells.tsx)
- [packages/dashboard-ui/src/spree/data-grid/context.ts](packages/dashboard-ui/src/spree/data-grid/context.ts)
- [packages/dashboard-ui/src/spree/data-grid/data-grid.tsx](packages/dashboard-ui/src/spree/data-grid/data-grid.tsx)
- [packages/dashboard-ui/src/spree/data-grid/use-data-grid-keyboard.ts](packages/dashboard-ui/src/spree/data-grid/use-data-grid-keyboard.ts)
- [packages/dashboard-ui/src/spree/product-membership-list.tsx](packages/dashboard-ui/src/spree/product-membership-list.tsx)
- [packages/dashboard-ui/src/ui/pagination.tsx](packages/dashboard-ui/src/ui/pagination.tsx)
- [packages/dashboard/e2e/price-lists.spec.ts](packages/dashboard/e2e/price-lists.spec.ts)
- [packages/dashboard/e2e/products-new.spec.ts](packages/dashboard/e2e/products-new.spec.ts)
- [packages/dashboard/e2e/products-prices-inventory.spec.ts](packages/dashboard/e2e/products-prices-inventory.spec.ts)
- [packages/dashboard/e2e/products-variants.spec.ts](packages/dashboard/e2e/products-variants.spec.ts)
- [packages/dashboard/e2e/store-credits.spec.ts](packages/dashboard/e2e/store-credits.spec.ts)
- [packages/dashboard/src/components/spree/bulk-price-editor/bulk-price-editor-dialog.tsx](packages/dashboard/src/components/spree/bulk-price-editor/bulk-price-editor-dialog.tsx)
- [packages/dashboard/src/components/spree/bulk-price-editor/bulk-price-editor.tsx](packages/dashboard/src/components/spree/bulk-price-editor/bulk-price-editor.tsx)
- [packages/dashboard/src/components/spree/catalog-price-columns.tsx](packages/dashboard/src/components/spree/catalog-price-columns.tsx)
- [packages/dashboard/src/components/spree/catalog-pricing-fields.tsx](packages/dashboard/src/components/spree/catalog-pricing-fields.tsx)
- [packages/dashboard/src/components/spree/customers/customer-store-credits-card.tsx](packages/dashboard/src/components/spree/customers/customer-store-credits-card.tsx)
- [packages/dashboard/src/components/spree/price-list-editors/price-list-form.tsx](packages/dashboard/src/components/spree/price-list-editors/price-list-form.tsx)
- [packages/dashboard/src/components/spree/store-credits/edit-store-credit-dialog.tsx](packages/dashboard/src/components/spree/store-credits/edit-store-credit-dialog.tsx)
- [packages/dashboard/src/hooks/use-catalogs.ts](packages/dashboard/src/hooks/use-catalogs.ts)
- [packages/dashboard/src/hooks/use-customer-store-credits.ts](packages/dashboard/src/hooks/use-customer-store-credits.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/loyalty/store-credits.tsx](packages/dashboard/src/routes/_authenticated/$storeId/loyalty/store-credits.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/products/catalogs/$catalogId.tsx](packages/dashboard/src/routes/_authenticated/$storeId/products/catalogs/$catalogId.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/api-keys.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/api-keys.tsx)
- [packages/dashboard/src/schemas/catalog.test.ts](packages/dashboard/src/schemas/catalog.test.ts)
- [packages/dashboard/src/schemas/catalog.ts](packages/dashboard/src/schemas/catalog.ts)
- [packages/dashboard/vitest.config.ts](packages/dashboard/vitest.config.ts)
- [spree/api/app/controllers/spree/api/v3/admin/catalogs_controller.rb](spree/api/app/controllers/spree/api/v3/admin/catalogs_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/custom_fields_controller.rb](spree/api/app/controllers/spree/api/v3/admin/custom_fields_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/customers/store_credits_controller.rb](spree/api/app/controllers/spree/api/v3/admin/customers/store_credits_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/price_lists_controller.rb](spree/api/app/controllers/spree/api/v3/admin/price_lists_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/prices_controller.rb](spree/api/app/controllers/spree/api/v3/admin/prices_controller.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/catalogs_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/catalogs_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/custom_fields_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/custom_fields_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/custom_fields_polymorphic_parent_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/custom_fields_polymorphic_parent_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/customers/store_credits_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/customers/store_credits_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/prices_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/prices_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/catalogs_spec.rb](spree/api/spec/integration/spree/api/v3/admin/catalogs_spec.rb)
- [spree/core/app/models/concerns/spree/purchase/totals.rb](spree/core/app/models/concerns/spree/purchase/totals.rb)
- [spree/core/app/models/spree/adjusters/promotion.rb](spree/core/app/models/spree/adjusters/promotion.rb)
- [spree/core/app/models/spree/api_key.rb](spree/core/app/models/spree/api_key.rb)
- [spree/core/app/models/spree/catalog.rb](spree/core/app/models/spree/catalog.rb)
- [spree/core/app/models/spree/catalog_assignment.rb](spree/core/app/models/spree/catalog_assignment.rb)
- [spree/core/app/models/spree/catalog_price.rb](spree/core/app/models/spree/catalog_price.rb)
- [spree/core/app/models/spree/price.rb](spree/core/app/models/spree/price.rb)
- [spree/core/app/models/spree/price_adjustment_tier.rb](spree/core/app/models/spree/price_adjustment_tier.rb)
- [spree/core/app/models/spree/price_list.rb](spree/core/app/models/spree/price_list.rb)
- [spree/core/app/models/spree/pricing_provider/internal.rb](spree/core/app/models/spree/pricing_provider/internal.rb)
- [spree/core/app/models/spree/promotion.rb](spree/core/app/models/spree/promotion.rb)
- [spree/core/app/models/spree/promotion/actions/create_line_items.rb](spree/core/app/models/spree/promotion/actions/create_line_items.rb)
- [spree/core/app/models/spree/promotion/rules/item_total.rb](spree/core/app/models/spree/promotion/rules/item_total.rb)
- [spree/core/app/services/spree/catalogs/resolve_prices.rb](spree/core/app/services/spree/catalogs/resolve_prices.rb)
- [spree/core/app/services/spree/prices/bulk_upsert.rb](spree/core/app/services/spree/prices/bulk_upsert.rb)
- [spree/core/app/services/spree/products/for_context.rb](spree/core/app/services/spree/products/for_context.rb)
- [spree/core/app/workflows/spree/price_lists/create.rb](spree/core/app/workflows/spree/price_lists/create.rb)
- [spree/core/app/workflows/spree/price_lists/update.rb](spree/core/app/workflows/spree/price_lists/update.rb)
- [spree/core/spec/lib/spree/core/pricing/catalog_pricing_spec.rb](spree/core/spec/lib/spree/core/pricing/catalog_pricing_spec.rb)
- [spree/core/spec/models/spree/api_key_spec.rb](spree/core/spec/models/spree/api_key_spec.rb)
- [spree/core/spec/models/spree/catalog_spec.rb](spree/core/spec/models/spree/catalog_spec.rb)
- [spree/core/spec/models/spree/price_adjustment_tier_spec.rb](spree/core/spec/models/spree/price_adjustment_tier_spec.rb)
- [spree/core/spec/models/spree/price_list_spec.rb](spree/core/spec/models/spree/price_list_spec.rb)
- [spree/core/spec/models/spree/price_spec.rb](spree/core/spec/models/spree/price_spec.rb)
- [spree/core/spec/models/spree/promotion/actions/create_line_items_spec.rb](spree/core/spec/models/spree/promotion/actions/create_line_items_spec.rb)
- [spree/core/spec/models/spree/promotion/actions/free_shipping_spec.rb](spree/core/spec/models/spree/promotion/actions/free_shipping_spec.rb)
- [spree/core/spec/models/spree/promotion_spec.rb](spree/core/spec/models/spree/promotion_spec.rb)
- [spree/core/spec/services/spree/catalogs/resolve_prices_spec.rb](spree/core/spec/services/spree/catalogs/resolve_prices_spec.rb)
- [spree/core/spec/services/spree/prices/bulk_upsert_spec.rb](spree/core/spec/services/spree/prices/bulk_upsert_spec.rb)
- [spree/core/spec/workflows/spree/price_lists/write_spec.rb](spree/core/spec/workflows/spree/price_lists/write_spec.rb)

</details>



Spree Commerce provides a multi-dimensional pricing engine, catalog agreement structures for B2B assortments, and a rule-based promotion engine. This page documents the underlying classes, workflows, data storage mechanisms, and API interfaces for pricing, price lists, volume tiers, catalogs, customer groups, pricing providers, promotions, gift cards, and store credits.

---

## Pricing Engine and Multi-Currency

The pricing layer revolves around `Spree::Price` records [spree/core/app/models/spree/price.rb:2](), which store base prices and price list overrides. Prices support multi-currency, monetary precision via `Spree::CanonicalDecimals` [spree/core/app/models/spree/price.rb:13](), and history tracking via `Spree::PriceHistory` [spree/core/app/models/spree/price.rb:33]().

Bulk pricing modifications and updates are processed via `Spree::Prices::BulkUpsert` [spree/core/app/services/spree/prices/bulk_upsert.rb:18](), which partitions records between base prices and overrides to target distinct partial unique database indexes.

Title: "Pricing Engine Code Space Architecture"
```mermaid
graph TD
    A["Spree::Price"] -->|belongs_to| B["Spree::Variant"]
    A -->|belongs_to| C["Spree::PriceList"]
    D["Spree::Prices::BulkUpsert"] -->|upsert_all| E["spree_prices"]
    F["Spree::PriceList"] -->|has_many| G["Spree::PriceAdjustmentTier"]
    
    classDef code font-family:monospace;
    class A,B,C,D,E,F,G code;
```
Sources: [spree/core/app/models/spree/price.rb:2-32](), [spree/core/app/services/spree/prices/bulk_upsert.rb:18-30](), [spree/core/app/models/spree/price_list.rb:21-29]()

---

## Price Lists, Volume Tiers, and Automatic Pricing

`Spree::PriceList` models manage price overrides and automatic percentage adjustments per store [spree/core/app/models/spree/price_list.rb:2](). Price lists can be standalone or owned by a `Spree::Catalog` [spree/core/app/models/spree/price_list.rb:21]().

Volume pricing is handled via quantity bands (`Spree::PriceAdjustmentTier`), allowing merchants to define tiered percentage discounts or fixed volume prices [spree/core/app/models/spree/price_list.rb:26-29](). Updates to price lists and associated prices are driven by the `Spree::PriceLists::Update` workflow [spree/core/app/workflows/spree/price_lists/update.rb:7]().

Title: "Price List and Workflow Entity Mapping"
```mermaid
classDiagram
    class Sp_PriceList["Spree::PriceList"] {
        +belongs_to catalog
        +has_many price_rules
        +has_many prices
        +has_many price_adjustment_tiers
        +adjustment_percentage_for(quantity)
    }
    class Sp_PriceAdjustmentTier["Spree::PriceAdjustmentTier"] {
        +integer min_quantity
        +decimal percentage
    }
    class Sp_PriceListsUpdate["Spree::PriceLists::Update"] {
        +perform(price_list:, attributes:)
        -assign_attributes()
        -apply_prices()
    }
    class Sp_PricesBulkUpsert["Spree::Prices::BulkUpsert"] {
        +call(rows:)
    }

    Sp_PriceList --> Sp_PriceAdjustmentTier : "has_many"
    Sp_PriceListsUpdate --> Sp_PriceList : "updates"
    Sp_PriceListsUpdate --> Sp_PricesBulkUpsert : "invokes"
```
Sources: [spree/core/app/models/spree/price_list.rb:21-30](), [spree/core/app/workflows/spree/price_lists/update.rb:7-27](), [spree/core/app/services/spree/prices/bulk_upsert.rb:18-45]()

---

## Catalogs, Agreements and B2B Assortments

`Spree::Catalog` represents a product assortment combined with an optional pricing override, targeted to a specific audience such as a B2B company subtree or customer group [spree/core/app/models/spree/catalog.rb:2-19](). 

Catalogs manage commercial terms including `Spree::CatalogQuantityRule` and `Spree::CatalogOrderMinimum` [spree/core/app/models/spree/catalog.rb:56-60](). In the React admin dashboard, catalogs are configured via `catalogFormSchema` and managed in views like `CatalogDetailPage` [packages/dashboard/src/routes/_authenticated/$storeId/products/catalogs/$catalogId.tsx:90](), [packages/dashboard/src/schemas/catalog.ts:49]().

Title: "Catalog and Agreement Resolution"
```mermaid
erDiagram
    Spree_Store ||--o{ Spree_Catalog : "has_many"
    Spree_Catalog ||--o{ Spree_CatalogProduct : "has_many"
    Spree_Catalog ||--o{ Spree_CatalogAssignment : "has_many"
    Spree_Catalog ||--o1 Spree_PriceList : "has_one"
    Spree_Catalog ||--o{ Spree_CatalogQuantityRule : "has_many"
    Spree_Catalog ||--o{ Spree_CatalogOrderMinimum : "has_many"
```
Sources: [spree/core/app/models/spree/catalog.rb:37-60](), [packages/dashboard/src/schemas/catalog.ts:49-116]()

---

## Promotions, Rules and Actions

The promotions architecture in `Spree::Promotion` evaluates eligibility through rules and executes side effects via actions [spree/core/app/models/spree/promotion.rb:2-36]().

### Core Promotion Architecture

```mermaid
classDiagram
    class Spree_Promotion {
        +string name
        +string code
        +integer usage_limit
        +string match_policy
        +eligible?()
        +activate(payload)
    }
    class Spree_PromotionRule {
        +belongs_to promotion
        +eligible?(promotable)
    }
    class Spree_PromotionAction {
        +belongs_to promotion
        +perform(payload)
    }
    class Spree_Adjustment {
        +references adjustable
        +decimal amount
        +boolean eligible
    }

    Spree_Promotion --> Spree_PromotionRule : "has many"
    Spree_Promotion --> Spree_PromotionAction : "has many"
    Spree_PromotionAction --> Spree_Adjustment : "creates"
```
Sources: [spree/core/app/models/spree/promotion.rb:11-40](), [spree/core/spec/models/spree/promotion_spec.rb:3-10]()

---

## Gift Cards and Store Credits

Spree models Gift Cards as a specialized form of Store Credit. When applied to an order, the system validates currency consistency, creates a `Spree::StoreCredit` record, and attaches a `Spree::Payment` using the store credit payment method [spree/core/app/services/spree/gift_cards/apply.rb]().

### Key Constraints and Data Flow
- **Currency Validation**: Gift cards are strictly checked against the order's currency [spree/core/app/services/spree/gift_cards/apply.rb]()
- **User Ownership**: Validates user association when restricted to specific customers.
- **Store Credit Ledger**: Tracks remaining balances and transaction logs across order completions.

---

## Technical Summary Table

| Feature | Implementation Class | Data Storage |
| :--- | :--- | :--- |
| **Pricing & Overrides** | `Spree::Price` | `spree_prices` table |
| **Price Lists & Tiers** | `Spree::PriceList` / `Spree::PriceAdjustmentTier` | `spree_price_lists`, `spree_price_adjustment_tiers` |
| **Catalogs & Assortments** | `Spree::Catalog` | `spree_catalogs`, `spree_catalog_products` |
| **Promotions** | `Spree::Promotion` | `spree_promotions` table |
| **Adjustments** | `Spree::Adjustment` | `spree_adjustments` table |
| **Store Credits** | `Spree::StoreCredit` | `spree_store_credits` table |

Sources: [spree/core/app/models/spree/price.rb:2-35](), [spree/core/app/models/spree/price_list.rb:2-32](), [spree/core/app/models/spree/catalog.rb:20-60](), [spree/core/app/models/spree/promotion.rb:2-40]()

---

# Page: Payments and Payouts

# Payments and Payouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/core-concepts/payments.mdx](docs/developer/core-concepts/payments.mdx)
- [docs/developer/how-to/custom-payment-method.mdx](docs/developer/how-to/custom-payment-method.mdx)
- [docs/plans/6.0-payment-gateways-monorepo.md](docs/plans/6.0-payment-gateways-monorepo.md)
- [packages/admin-sdk/src/types/generated/PaymentMethod.ts](packages/admin-sdk/src/types/generated/PaymentMethod.ts)
- [packages/admin-sdk/src/types/generated/TaxCategory.ts](packages/admin-sdk/src/types/generated/TaxCategory.ts)
- [packages/dashboard/src/schemas/gift-card.ts](packages/dashboard/src/schemas/gift-card.ts)
- [packages/seller-dashboard/src/pages/accept-invitation.tsx](packages/seller-dashboard/src/pages/accept-invitation.tsx)
- [spree/api/app/controllers/spree/api/v3/admin/orders/payments_controller.rb](spree/api/app/controllers/spree/api/v3/admin/orders/payments_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/sellers/payouts_controller.rb](spree/api/app/controllers/spree/api/v3/admin/sellers/payouts_controller.rb)
- [spree/api/app/serializers/spree/api/v3/admin/payment_method_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/payment_method_serializer.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/delivery_zones_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/delivery_zones_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/orders/payments_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/orders/payments_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/payment_methods_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/payment_methods_controller_spec.rb)
- [spree/api/spec/serializers/spree/api/v3/admin/payment_method_serializer_spec.rb](spree/api/spec/serializers/spree/api/v3/admin/payment_method_serializer_spec.rb)
- [spree/api/spec/serializers/spree/api/v3/admin/promotion_action_serializer_spec.rb](spree/api/spec/serializers/spree/api/v3/admin/promotion_action_serializer_spec.rb)
- [spree/api/spec/serializers/spree/api/v3/admin/promotion_rule_serializer_spec.rb](spree/api/spec/serializers/spree/api/v3/admin/promotion_rule_serializer_spec.rb)
- [spree/core/app/jobs/spree/payments/cancel_unused_sessions_job.rb](spree/core/app/jobs/spree/payments/cancel_unused_sessions_job.rb)
- [spree/core/app/models/concerns/spree/payment_session_transitions.rb](spree/core/app/models/concerns/spree/payment_session_transitions.rb)
- [spree/core/app/models/concerns/spree/purchase/digital_items.rb](spree/core/app/models/concerns/spree/purchase/digital_items.rb)
- [spree/core/app/models/concerns/spree/purchase/payment_processing.rb](spree/core/app/models/concerns/spree/purchase/payment_processing.rb)
- [spree/core/app/models/spree/delivery_zone.rb](spree/core/app/models/spree/delivery_zone.rb)
- [spree/core/app/models/spree/gateway/bogus.rb](spree/core/app/models/spree/gateway/bogus.rb)
- [spree/core/app/models/spree/payment.rb](spree/core/app/models/spree/payment.rb)
- [spree/core/app/models/spree/payment/processing.rb](spree/core/app/models/spree/payment/processing.rb)
- [spree/core/app/models/spree/payment_method.rb](spree/core/app/models/spree/payment_method.rb)
- [spree/core/app/models/spree/payment_method/check.rb](spree/core/app/models/spree/payment_method/check.rb)
- [spree/core/app/models/spree/payment_method/session_instrumentation.rb](spree/core/app/models/spree/payment_method/session_instrumentation.rb)
- [spree/core/app/models/spree/payment_method/store_credit.rb](spree/core/app/models/spree/payment_method/store_credit.rb)
- [spree/core/app/models/spree/payment_session.rb](spree/core/app/models/spree/payment_session.rb)
- [spree/core/app/models/spree/payment_setup_sessions/bogus.rb](spree/core/app/models/spree/payment_setup_sessions/bogus.rb)
- [spree/core/app/models/spree/payout_provider/base.rb](spree/core/app/models/spree/payout_provider/base.rb)
- [spree/core/app/models/spree/payout_provider/system.rb](spree/core/app/models/spree/payout_provider/system.rb)
- [spree/core/app/models/spree/role.rb](spree/core/app/models/spree/role.rb)
- [spree/core/app/models/spree/seller.rb](spree/core/app/models/spree/seller.rb)
- [spree/core/app/models/spree/seller_balance.rb](spree/core/app/models/spree/seller_balance.rb)
- [spree/core/app/models/spree/seller_payout.rb](spree/core/app/models/spree/seller_payout.rb)
- [spree/core/app/models/spree/seller_transfer.rb](spree/core/app/models/spree/seller_transfer.rb)
- [spree/core/app/subscribers/spree/seller_transfer_reversal_subscriber.rb](spree/core/app/subscribers/spree/seller_transfer_reversal_subscriber.rb)
- [spree/core/app/subscribers/spree/seller_transfer_subscriber.rb](spree/core/app/subscribers/spree/seller_transfer_subscriber.rb)
- [spree/core/app/workflows/spree/payments/capture.rb](spree/core/app/workflows/spree/payments/capture.rb)
- [spree/core/app/workflows/spree/payments/handle_webhook.rb](spree/core/app/workflows/spree/payments/handle_webhook.rb)
- [spree/core/app/workflows/spree/payments/void.rb](spree/core/app/workflows/spree/payments/void.rb)
- [spree/core/app/workflows/spree/seller_payouts/complete.rb](spree/core/app/workflows/spree/seller_payouts/complete.rb)
- [spree/core/app/workflows/spree/seller_payouts/sweep.rb](spree/core/app/workflows/spree/seller_payouts/sweep.rb)
- [spree/core/app/workflows/spree/seller_transfers/reverse.rb](spree/core/app/workflows/spree/seller_transfers/reverse.rb)
- [spree/core/db/migrate/20260504103113_add_type_to_spree_payment_setup_sessions.rb](spree/core/db/migrate/20260504103113_add_type_to_spree_payment_setup_sessions.rb)
- [spree/core/db/migrate/20260822000001_create_spree_seller_transfers.rb](spree/core/db/migrate/20260822000001_create_spree_seller_transfers.rb)
- [spree/core/db/migrate/20260822000002_create_spree_seller_payouts.rb](spree/core/db/migrate/20260822000002_create_spree_seller_payouts.rb)
- [spree/core/db/migrate/20260822000003_add_payout_account_to_spree_sellers.rb](spree/core/db/migrate/20260822000003_add_payout_account_to_spree_sellers.rb)
- [spree/core/lib/spree/money.rb](spree/core/lib/spree/money.rb)
- [spree/core/lib/spree/testing_support/factories/seller_payout_factory.rb](spree/core/lib/spree/testing_support/factories/seller_payout_factory.rb)
- [spree/core/lib/spree/testing_support/factories/seller_transfer_factory.rb](spree/core/lib/spree/testing_support/factories/seller_transfer_factory.rb)
- [spree/core/spec/lib/spree/money_spec.rb](spree/core/spec/lib/spree/money_spec.rb)
- [spree/core/spec/models/concerns/spree/purchase/payment_processing_spec.rb](spree/core/spec/models/concerns/spree/purchase/payment_processing_spec.rb)
- [spree/core/spec/models/spree/delivery_zone_spec.rb](spree/core/spec/models/spree/delivery_zone_spec.rb)
- [spree/core/spec/models/spree/order/payment_spec.rb](spree/core/spec/models/spree/order/payment_spec.rb)
- [spree/core/spec/models/spree/payment/custom_events_spec.rb](spree/core/spec/models/spree/payment/custom_events_spec.rb)
- [spree/core/spec/models/spree/payment/store_credit_spec.rb](spree/core/spec/models/spree/payment/store_credit_spec.rb)
- [spree/core/spec/models/spree/payment_method_spec.rb](spree/core/spec/models/spree/payment_method_spec.rb)
- [spree/core/spec/models/spree/payment_session_spec.rb](spree/core/spec/models/spree/payment_session_spec.rb)
- [spree/core/spec/models/spree/payment_spec.rb](spree/core/spec/models/spree/payment_spec.rb)
- [spree/core/spec/models/spree/role_spec.rb](spree/core/spec/models/spree/role_spec.rb)
- [spree/core/spec/models/spree/seller_balance_spec.rb](spree/core/spec/models/spree/seller_balance_spec.rb)
- [spree/core/spec/models/spree/seller_payout_spec.rb](spree/core/spec/models/spree/seller_payout_spec.rb)
- [spree/core/spec/models/spree/seller_spec.rb](spree/core/spec/models/spree/seller_spec.rb)
- [spree/core/spec/models/spree/seller_transfer_spec.rb](spree/core/spec/models/spree/seller_transfer_spec.rb)
- [spree/core/spec/subscribers/spree/seller_transfer_subscriber_spec.rb](spree/core/spec/subscribers/spree/seller_transfer_subscriber_spec.rb)
- [spree/core/spec/workflows/spree/payments/capture_spec.rb](spree/core/spec/workflows/spree/payments/capture_spec.rb)
- [spree/core/spec/workflows/spree/payments/handle_webhook_spec.rb](spree/core/spec/workflows/spree/payments/handle_webhook_spec.rb)
- [spree/core/spec/workflows/spree/seller_payouts/complete_spec.rb](spree/core/spec/workflows/spree/seller_payouts/complete_spec.rb)
- [spree/core/spec/workflows/spree/seller_payouts/sweep_spec.rb](spree/core/spec/workflows/spree/seller_payouts/sweep_spec.rb)
- [spree/core/spec/workflows/spree/seller_transfers/reverse_spec.rb](spree/core/spec/workflows/spree/seller_transfers/reverse_spec.rb)
- [spree/emails/config/locales/en.yml](spree/emails/config/locales/en.yml)
- [spree/providers/stripe/app/jobs/spree_stripe/create_webhook_endpoint_job.rb](spree/providers/stripe/app/jobs/spree_stripe/create_webhook_endpoint_job.rb)
- [spree/providers/stripe/app/models/spree/payment_sessions/stripe.rb](spree/providers/stripe/app/models/spree/payment_sessions/stripe.rb)
- [spree/providers/stripe/app/models/spree_stripe/gateway.rb](spree/providers/stripe/app/models/spree_stripe/gateway.rb)
- [spree/providers/stripe/app/models/spree_stripe/gateway/connect.rb](spree/providers/stripe/app/models/spree_stripe/gateway/connect.rb)
- [spree/providers/stripe/app/models/spree_stripe/gateway/payment_sessions.rb](spree/providers/stripe/app/models/spree_stripe/gateway/payment_sessions.rb)
- [spree/providers/stripe/app/models/spree_stripe/gateway/webhooks.rb](spree/providers/stripe/app/models/spree_stripe/gateway/webhooks.rb)
- [spree/providers/stripe/app/models/spree_stripe/payout_provider.rb](spree/providers/stripe/app/models/spree_stripe/payout_provider.rb)
- [spree/providers/stripe/app/presenters/spree_stripe/customer_presenter.rb](spree/providers/stripe/app/presenters/spree_stripe/customer_presenter.rb)
- [spree/providers/stripe/app/services/spree_stripe/create_gateway_webhooks.rb](spree/providers/stripe/app/services/spree_stripe/create_gateway_webhooks.rb)
- [spree/providers/stripe/app/services/spree_stripe/create_payment.rb](spree/providers/stripe/app/services/spree_stripe/create_payment.rb)
- [spree/providers/stripe/config/locales/en.yml](spree/providers/stripe/config/locales/en.yml)
- [spree/providers/stripe/lib/spree_stripe/engine.rb](spree/providers/stripe/lib/spree_stripe/engine.rb)
- [spree/providers/stripe/spec/models/spree/payment_sessions/stripe_spec.rb](spree/providers/stripe/spec/models/spree/payment_sessions/stripe_spec.rb)
- [spree/providers/stripe/spec/models/spree_stripe/gateway/connect_spec.rb](spree/providers/stripe/spec/models/spree_stripe/gateway/connect_spec.rb)
- [spree/providers/stripe/spec/models/spree_stripe/gateway/payment_sessions_spec.rb](spree/providers/stripe/spec/models/spree_stripe/gateway/payment_sessions_spec.rb)
- [spree/providers/stripe/spec/models/spree_stripe/gateway_spec.rb](spree/providers/stripe/spec/models/spree_stripe/gateway_spec.rb)
- [spree/providers/stripe/spec/models/spree_stripe/payout_provider_spec.rb](spree/providers/stripe/spec/models/spree_stripe/payout_provider_spec.rb)
- [spree/providers/stripe/spec/presenters/spree_stripe/customer_presenter_spec.rb](spree/providers/stripe/spec/presenters/spree_stripe/customer_presenter_spec.rb)
- [spree/providers/stripe/spec/services/spree_stripe/create_gateway_webhooks_spec.rb](spree/providers/stripe/spec/services/spree_stripe/create_gateway_webhooks_spec.rb)
- [spree/providers/stripe/spec/services/spree_stripe/create_payment_spec.rb](spree/providers/stripe/spec/services/spree_stripe/create_payment_spec.rb)
- [spree/providers/stripe/spec/vcr/create_another_gateway_webhooks.yml](spree/providers/stripe/spec/vcr/create_another_gateway_webhooks.yml)
- [spree/providers/stripe/spec/vcr/create_gateway_webhooks.yml](spree/providers/stripe/spec/vcr/create_gateway_webhooks.yml)
- [spree/providers/stripe/spec/vcr/existing_gateway_webhooks.yml](spree/providers/stripe/spec/vcr/existing_gateway_webhooks.yml)

</details>



## Purpose and Scope

This document describes Spree Commerce's payment processing and payout infrastructure. It details payment methods, session-based payment lifecycles, capture/void workflows, webhook handling, third-party payment gateway integrations under `spree/providers` (Stripe, Adyen, PayPal), Stripe Connect marketplace seller transfers, payout providers, and monetary correctness via `Spree::Money::Rounding`.

For checkout flows leading to payments, see [Carts, Checkout and Orders](#3.2). For marketplace seller structures, see [Multi-Vendor Marketplace](#5.1).

Sources: [docs/developer/core-concepts/payments.mdx:5-13](), [spree/core/app/models/spree/payment.rb:1-50]()

---

## 1. Payment Architecture and Methods

Spree's payment system is a multi-gateway architecture that decouples payment processing from orders [docs/developer/core-concepts/payments.mdx:7-11](). Each `Spree::Payment` tracks a transaction against an `Spree::Order`, linked to a `Spree::PaymentMethod` and an optional polymorphic source (`Spree::CreditCard`, `Spree::StoreCredit`, or provider payment source) [docs/developer/core-concepts/payments.mdx:11-13]().

### Payment Entity Relationships

```mermaid
erDiagram
    "Spree::Order" ||--o{ "Spree::Payment" : "has_many"
    "Spree::Order" ||--o{ "Spree::PaymentSession" : "has_many"
    "Spree::Payment" }o--|| "Spree::PaymentMethod" : "belongs_to"
    "Spree::Payment" }o--o| "Spree::CreditCard" : "source"
    "Spree::Payment" ||--o| "Spree::PaymentSession" : "linked_via_response_code"
    "Spree::PaymentMethod" ||--o{ "Spree::PaymentSession" : "has_many"
    "Spree::PaymentMethod" ||--o{ "Spree::PaymentSetupSession" : "has_many"

    classDef code fill:none,stroke:#000,stroke-width:1px;
    class "Spree::Payment","Spree::PaymentMethod","Spree::PaymentSession","Spree::Order","Spree::CreditCard" code;
```
*(Diagram 1: Natural Language to Code Entity Space for Payments)*  
Sources: [docs/developer/core-concepts/payments.mdx:17-107](), [spree/core/app/models/spree/payment_method.rb:71-76]()

`Spree::PaymentMethod` subclasses (such as `Spree::PaymentMethod::Check` or provider gateways) define whether they require a session (`session_required?`) [spree/core/app/models/spree/payment_method.rb:1-35](). Preferences stored on payment methods use `Spree::SecretPreferences` and `Spree::StorePreferences` to ensure secrets (like API keys) are masked in API responses [spree/api/spec/controllers/spree/api/v3/admin/payment_methods_controller_spec.rb:93-124]().

Sources: [docs/developer/core-concepts/payments.mdx:114-149](), [spree/core/app/models/spree/payment_method.rb:1-35]()

---

## 2. Capture/Void Workflows and Session Lifecycles

Modern gateways manage checkouts through `Spree::PaymentSession` instances (e.g., Stripe PaymentIntents) [spree/providers/stripe/app/models/spree_stripe/gateway/payment_sessions.rb:3-6]().

### Session Processing Flow

```mermaid
sequenceDiagram
    participant Storefront as "Spree::Api::V3::Store"
    participant Gateway as "SpreeStripe::Gateway"
    participant StripeAPI as "Stripe::PaymentIntent"
    participant Session as "Spree::PaymentSessions::Stripe"

    Storefront->>Gateway: create_payment_session(order:, amount:)
    Gateway->>StripeAPI: Stripe::PaymentIntent.create()
    StripeAPI-->>Gateway: intent_id, client_secret
    Gateway->>Session: create!()
    Session-->>Storefront: return prefixed_id (ps_...)
    
    Note over Storefront,StripeAPI: Customer confirms payment on client
    
    Storefront->>Gateway: complete_payment_session(payment_session:)
    Gateway->>StripeAPI: retrieve_payment_intent()
    StripeAPI-->>Gateway: status: succeeded
    Gateway->>Session: settle_payment!() & complete()
```
*(Diagram 2: Payment Session Completion Sequence)*  
Sources: [spree/providers/stripe/app/models/spree_stripe/gateway/payment_sessions.rb:49-135]()

Capture and void operations are managed via workflow classes such as `Spree::Payments::Capture` and handled asynchronously or synchronously against gateways supporting manual vs. automatic capture modes [spree/providers/stripe/spec/models/spree_stripe/gateway_spec.rb:198-233]().

Sources: [spree/providers/stripe/app/models/spree_stripe/gateway/payment_sessions.rb:1-154](), [spree/providers/stripe/spec/models/spree_stripe/gateway_spec.rb:198-233]()

---

## 3. Gateway Integrations under `spree/providers`

Gateway integrations reside under `spree/providers/*` (e.g., `spree/providers/stripe`). They implement gateway-specific subclasses of `Spree::Gateway`.

- **Stripe Gateway (`SpreeStripe::Gateway`)**: Implements `PaymentSessions`, `Webhooks`, and `Connect` modules. It maps Spree monetary amounts to minor units via `SpreeStripe::Units.to_stripe` [spree/providers/stripe/app/models/spree_stripe/gateway/payment_sessions.rb:50-51]().
- **Webhook Handling**: Webhook controllers verify webhook signatures and enqueue background jobs (`Spree::Payments::HandleWebhook`) to update payment sessions and finalize orders safely without blocking the HTTP request thread [docs/developer/core-concepts/payments.mdx:1-15]().

Sources: [docs/developer/core-concepts/payments.mdx:1-15](), [spree/providers/stripe/app/models/spree_stripe/gateway/payment_sessions.rb:1-85]()

---

## 4. Stripe Connect, Seller Transfers, and Payout Providers

For multi-vendor marketplaces, Spree provides a structured payout architecture supporting Stripe Connect (`SpreeStripe::PayoutProvider`) [spree/providers/stripe/app/models/spree_stripe/payout_provider.rb:1-24]().

### Seller Transfer & Payout Architecture

```mermaid
erDiagram
    "Spree::Seller" ||--o{ "Spree::SellerTransfer" : "earns_on_fulfillment"
    "Spree::Order" ||--o{ "Spree::SellerTransfer" : "traces"
    "Spree::SellerTransfer" }o--o| "Spree::SellerPayout" : "swept_into"
    "SpreeStripe::PayoutProvider" ||--o{ "Spree::Seller" : "onboards_via_express"

    classDef code fill:none,stroke:#000,stroke-width:1px;
    class "Spree::Seller","Spree::SellerTransfer","Spree::SellerPayout","SpreeStripe::PayoutProvider" code;
```
*(Diagram 3: Marketplace Seller Earnings and Payouts)*  
Sources: [spree/core/app/models/spree/seller.rb:1-30](), [spree/core/app/models/spree/seller_transfer.rb:1-45](), [spree/providers/stripe/app/models/spree_stripe/payout_provider.rb:1-24]()

- **Seller Earnings (`Spree::SellerTransfer`)**: Credited upon fulfillment rather than payment, tracking the net amount owed to a vendor [spree/core/app/models/spree/seller_transfer.rb:4-15](). Reversals are handled via dedicated transfer rows linked to refunds [spree/core/app/models/spree/seller_transfer.rb:41-47]().
- **Payout Provider (`SpreeStripe::PayoutProvider`)**: Interacts with Stripe Connect to transfer seller shares using `source_transaction` references tied to original customer charges, maintaining idempotency keys derived from ledger rows [spree/providers/stripe/app/models/spree_stripe/payout_provider.rb:8-23]().

Sources: [spree/core/app/models/spree/seller.rb:1-30](), [spree/core/app/models/spree/seller_transfer.rb:1-50](), [spree/providers/stripe/app/models/spree_stripe/payout_provider.rb:1-75]()

---

## 5. Money Correctness and Precision

Spree handles financial calculations using `BigDecimal` and standard rounding rules defined in `Spree::Money` and `Spree::Money::Rounding` [spree/core/lib/spree/money.rb:1-40]().

- **Precision & Exponents**: Currency exponents are loaded from `currency_exponents.json` to handle zero-decimal currencies (like JPY) and three-decimal currencies correctly [spree/core/lib/spree/money.rb:30-37]().
- **Rounding Modes**: Uses `BigDecimal::ROUND_HALF_UP` by default, ensuring all financial aggregations, taxes, and split payments reconcile precisely to minor units [spree/core/lib/spree/money.rb:1-10]().
- **Canonical Parsing**: API requests validate amounts against strict canonical decimal strings (`Spree::Money::Rounding.parse_canonical`) to prevent floating-point precision degradation [spree/core/lib/spree/money.rb:86-108]().

Sources: [spree/core/lib/spree/money.rb:1-110]()

---

# Page: Inventory, Delivery and Fulfillment

# Inventory, Delivery and Fulfillment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/reviews-plans.md](.claude/commands/reviews-plans.md)
- [.claude/commands/update-plan.md](.claude/commands/update-plan.md)
- [docs/developer/how-to/custom-delivery-rate-provider.mdx](docs/developer/how-to/custom-delivery-rate-provider.mdx)
- [docs/plans/6.0-6.1-b2b-payment-terms.md](docs/plans/6.0-6.1-b2b-payment-terms.md)
- [docs/plans/6.0-b2b-company-self-registration.md](docs/plans/6.0-b2b-company-self-registration.md)
- [docs/plans/6.0-b2b-customer-po-numbers.md](docs/plans/6.0-b2b-customer-po-numbers.md)
- [docs/plans/6.0-b2b-quantity-rules.md](docs/plans/6.0-b2b-quantity-rules.md)
- [docs/plans/6.0-b2b-wholesale-shipping.md](docs/plans/6.0-b2b-wholesale-shipping.md)
- [docs/plans/6.0-draft-order-negotiation-mechanics.md](docs/plans/6.0-draft-order-negotiation-mechanics.md)
- [docs/plans/6.0-duties-and-custom-fees.md](docs/plans/6.0-duties-and-custom-fees.md)
- [docs/plans/6.0-inventory-operations.md](docs/plans/6.0-inventory-operations.md)
- [docs/plans/6.0-shipping-labels-and-deliveries.md](docs/plans/6.0-shipping-labels-and-deliveries.md)
- [docs/plans/6.0-third-party-pricing-inventory.md](docs/plans/6.0-third-party-pricing-inventory.md)
- [docs/plans/6.1-b2b-order-documents.md](docs/plans/6.1-b2b-order-documents.md)
- [docs/plans/6.1-exchange-rates.md](docs/plans/6.1-exchange-rates.md)
- [docs/plans/6.1-marketplace-message-relay.md](docs/plans/6.1-marketplace-message-relay.md)
- [docs/plans/6.1-order-change-substrate.md](docs/plans/6.1-order-change-substrate.md)
- [docs/plans/6.1-order-stages.md](docs/plans/6.1-order-stages.md)
- [docs/plans/6.1-product-market-availability.md](docs/plans/6.1-product-market-availability.md)
- [docs/plans/6.1-vies-vat-validation.md](docs/plans/6.1-vies-vat-validation.md)
- [docs/plans/_template.md](docs/plans/_template.md)
- [packages/admin-sdk/examples/stock-levels/bulk-upsert.ts](packages/admin-sdk/examples/stock-levels/bulk-upsert.ts)
- [packages/admin-sdk/src/types/params/PurchaseOrderItemParams.ts](packages/admin-sdk/src/types/params/PurchaseOrderItemParams.ts)
- [packages/dashboard-core/src/components/country-combobox.tsx](packages/dashboard-core/src/components/country-combobox.tsx)
- [packages/dashboard-core/src/components/media-picker-sheet.tsx](packages/dashboard-core/src/components/media-picker-sheet.tsx)
- [packages/dashboard-core/src/components/resource-picker-sheet.tsx](packages/dashboard-core/src/components/resource-picker-sheet.tsx)
- [packages/dashboard-ui/src/spree/form-actions.tsx](packages/dashboard-ui/src/spree/form-actions.tsx)
- [packages/dashboard/e2e/inventory-line-picker.spec.ts](packages/dashboard/e2e/inventory-line-picker.spec.ts)
- [packages/dashboard/e2e/purchase-orders.spec.ts](packages/dashboard/e2e/purchase-orders.spec.ts)
- [packages/dashboard/e2e/stock-transfers.spec.ts](packages/dashboard/e2e/stock-transfers.spec.ts)
- [packages/dashboard/src/components/spree/custom-fields/definition-form.tsx](packages/dashboard/src/components/spree/custom-fields/definition-form.tsx)
- [packages/dashboard/src/components/spree/inventory-cells.tsx](packages/dashboard/src/components/spree/inventory-cells.tsx)
- [packages/dashboard/src/components/spree/purchase-order-form.tsx](packages/dashboard/src/components/spree/purchase-order-form.tsx)
- [packages/dashboard/src/components/spree/shipping/delivery-method-form.tsx](packages/dashboard/src/components/spree/shipping/delivery-method-form.tsx)
- [packages/dashboard/src/components/spree/shipping/delivery-method-list.tsx](packages/dashboard/src/components/spree/shipping/delivery-method-list.tsx)
- [packages/dashboard/src/components/spree/stock-transfer-form.tsx](packages/dashboard/src/components/spree/stock-transfer-form.tsx)
- [packages/dashboard/src/components/spree/variant-line-editor.test.ts](packages/dashboard/src/components/spree/variant-line-editor.test.ts)
- [packages/dashboard/src/components/spree/variant-line-editor.tsx](packages/dashboard/src/components/spree/variant-line-editor.tsx)
- [packages/dashboard/src/hooks/use-delivery-methods.ts](packages/dashboard/src/hooks/use-delivery-methods.ts)
- [packages/dashboard/src/lib/delivery-method-summary.test.ts](packages/dashboard/src/lib/delivery-method-summary.test.ts)
- [packages/dashboard/src/lib/delivery-method-summary.ts](packages/dashboard/src/lib/delivery-method-summary.ts)
- [packages/dashboard/src/lib/prefilled-variant.ts](packages/dashboard/src/lib/prefilled-variant.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/products/media.tsx](packages/dashboard/src/routes/_authenticated/$storeId/products/media.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/products/options.tsx](packages/dashboard/src/routes/_authenticated/$storeId/products/options.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/purchase-orders/$purchaseOrderId/edit.tsx](packages/dashboard/src/routes/_authenticated/$storeId/purchase-orders/$purchaseOrderId/edit.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/purchase-orders/$purchaseOrderId/index.tsx](packages/dashboard/src/routes/_authenticated/$storeId/purchase-orders/$purchaseOrderId/index.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/purchase-orders/new.tsx](packages/dashboard/src/routes/_authenticated/$storeId/purchase-orders/new.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/taxes/rates.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/taxes/rates.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/transfers/$transferId/index.tsx](packages/dashboard/src/routes/_authenticated/$storeId/transfers/$transferId/index.tsx)
- [packages/dashboard/src/schemas/delivery-method.ts](packages/dashboard/src/schemas/delivery-method.ts)
- [packages/seller-dashboard/src/pages/delivery-methods.tsx](packages/seller-dashboard/src/pages/delivery-methods.tsx)
- [spree/api/app/controllers/spree/api/v3/admin/stock_levels_controller.rb](spree/api/app/controllers/spree/api/v3/admin/stock_levels_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/delivery_methods_controller.rb](spree/api/app/controllers/spree/api/v3/store/delivery_methods_controller.rb)
- [spree/api/app/serializers/spree/api/v3/admin/channel_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/channel_serializer.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/stock_levels_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/stock_levels_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/delivery_methods_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/delivery_methods_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/stock_levels_spec.rb](spree/api/spec/integration/spree/api/v3/admin/stock_levels_spec.rb)
- [spree/core/app/models/spree/delivery_method.rb](spree/core/app/models/spree/delivery_method.rb)
- [spree/core/app/models/spree/delivery_rate.rb](spree/core/app/models/spree/delivery_rate.rb)
- [spree/core/app/models/spree/delivery_rate_provider/estimate.rb](spree/core/app/models/spree/delivery_rate_provider/estimate.rb)
- [spree/core/app/models/spree/fulfillment_provider/base.rb](spree/core/app/models/spree/fulfillment_provider/base.rb)
- [spree/core/app/models/spree/stock/estimator.rb](spree/core/app/models/spree/stock/estimator.rb)
- [spree/core/app/models/spree/stock/package.rb](spree/core/app/models/spree/stock/package.rb)
- [spree/core/app/models/spree/stock_level.rb](spree/core/app/models/spree/stock_level.rb)
- [spree/core/app/models/spree/stock_location.rb](spree/core/app/models/spree/stock_location.rb)
- [spree/core/app/models/spree/stock_movement.rb](spree/core/app/models/spree/stock_movement.rb)
- [spree/core/app/models/spree/stock_reservation.rb](spree/core/app/models/spree/stock_reservation.rb)
- [spree/core/app/models/spree/stock_transfer.rb](spree/core/app/models/spree/stock_transfer.rb)
- [spree/core/app/workflows/spree/orders/create.rb](spree/core/app/workflows/spree/orders/create.rb)
- [spree/core/app/workflows/spree/shipping_labels/purchase.rb](spree/core/app/workflows/spree/shipping_labels/purchase.rb)
- [spree/core/app/workflows/spree/stock_levels/bulk_upsert.rb](spree/core/app/workflows/spree/stock_levels/bulk_upsert.rb)
- [spree/core/spec/models/spree/delivery_method_spec.rb](spree/core/spec/models/spree/delivery_method_spec.rb)
- [spree/core/spec/models/spree/delivery_rate_spec.rb](spree/core/spec/models/spree/delivery_rate_spec.rb)
- [spree/core/spec/models/spree/stock/estimator_spec.rb](spree/core/spec/models/spree/stock/estimator_spec.rb)
- [spree/core/spec/models/spree/stock/package_spec.rb](spree/core/spec/models/spree/stock/package_spec.rb)
- [spree/core/spec/models/spree/stock_level_spec.rb](spree/core/spec/models/spree/stock_level_spec.rb)
- [spree/core/spec/models/spree/stock_location_spec.rb](spree/core/spec/models/spree/stock_location_spec.rb)
- [spree/core/spec/models/spree/stock_movement_spec.rb](spree/core/spec/models/spree/stock_movement_spec.rb)
- [spree/core/spec/models/spree/stock_reservation_spec.rb](spree/core/spec/models/spree/stock_reservation_spec.rb)
- [spree/core/spec/models/spree/stock_transfer_spec.rb](spree/core/spec/models/spree/stock_transfer_spec.rb)
- [spree/core/spec/workflows/spree/shipping_labels/purchase_spec.rb](spree/core/spec/workflows/spree/shipping_labels/purchase_spec.rb)
- [spree/core/spec/workflows/spree/stock_levels/bulk_upsert_spec.rb](spree/core/spec/workflows/spree/stock_levels/bulk_upsert_spec.rb)
- [spree/providers/easypost/app/models/spree_easypost/delivery_rate_provider.rb](spree/providers/easypost/app/models/spree_easypost/delivery_rate_provider.rb)
- [spree/providers/easypost/app/models/spree_easypost/fulfillment_provider.rb](spree/providers/easypost/app/models/spree_easypost/fulfillment_provider.rb)
- [spree/providers/easypost/app/models/spree_easypost/integration.rb](spree/providers/easypost/app/models/spree_easypost/integration.rb)
- [spree/providers/easypost/config/locales/en.yml](spree/providers/easypost/config/locales/en.yml)
- [spree/providers/easypost/lib/spree_easypost.rb](spree/providers/easypost/lib/spree_easypost.rb)
- [spree/providers/easypost/spec/models/spree_easypost/customs_params_spec.rb](spree/providers/easypost/spec/models/spree_easypost/customs_params_spec.rb)
- [spree/providers/easypost/spec/models/spree_easypost/delivery_rate_provider_spec.rb](spree/providers/easypost/spec/models/spree_easypost/delivery_rate_provider_spec.rb)
- [spree/providers/easypost/spec/models/spree_easypost/fulfillment_provider_spec.rb](spree/providers/easypost/spec/models/spree_easypost/fulfillment_provider_spec.rb)
- [spree/providers/easypost/spec/vcr/end_shipper_bad_address.yml](spree/providers/easypost/spec/vcr/end_shipper_bad_address.yml)
- [spree/providers/easypost/spec/vcr/end_shipper_missing_phone.yml](spree/providers/easypost/spec/vcr/end_shipper_missing_phone.yml)

</details>



## Purpose and Scope

This document details Spree Commerce's inventory tracking, warehouse management, transfer logistics, purchase orders, fulfillment mechanics, and the pluggable delivery/rate provider architecture (including EasyPost). It explains how Spree handles stock locations, typed stock movements, reservations, multi-phase stock transfers, supplier purchase orders, fulfillment packages, delivery methods, zones, profiles, and delivery rate estimators.

Sources: `[spree/core/app/models/spree/stock_location.rb:1-12](), [docs/plans/6.0-inventory-operations.md:1-25]()`

---

## Stock Locations and Stock Levels

`Spree::StockLocation` represents physical or logical warehouses, retail stores, or fulfillment centers [spree/core/app/models/spree/stock_location.rb:1-8](). Multi-location support is native, allowing inventory allocation across distributed fulfillment networks.

### Stock Location Configuration

- **Kinds (`KINDS`):** `warehouse`, `store`, `fulfillment_center` [spree/core/app/models/spree/stock_location.rb:7]()
- **Pickup Stock Policy (`PICKUP_STOCK_POLICIES`):** `'local'` (items physically present are collectable) or `'any'` (ship-to-store transfers permitted) [spree/core/app/models/spree/stock_location.rb:9-12]()
- **Seller Ownership:** `seller_id` scopes locations to marketplace vendors or first-party operator stock [spree/core/app/models/spree/stock_location.rb:30-33]()

### Stock Levels and Bulk Operations

`Spree::StockLevel` links a `Spree::Variant` to a `Spree::StockLocation`, tracking physical inventory counts (`count_on_hand`) and backorder permissions (`backorderable`) [spree/core/app/models/spree/stock_location.rb:24]().

The Admin API exposes bulk upsert endpoints (`Spree::Api::V3::Admin::StockLevelsController`) allowing external ERP or WMS systems to synchronize inventory feeds [spree/api/app/controllers/spree/api/v3/admin/stock_levels_controller.rb:31-50]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        StockLocation["Spree::StockLocation"]
        StockLevel["Spree::StockLevel"]
        Variant["Spree::Variant"]
        StockMovement["Spree::StockMovement"]
        StockLevelsController["Spree::Api::V3::Admin::StockLevelsController"]
    end

    StockLocation -- "has_many" --> StockLevel
    Variant -- "tracked_by" --> StockLevel
    StockLevel -- "has_many" --> StockMovement
    StockLevelsController -- "calls bulk_upsert workflow" --> StockLevel
```

Sources: `[spree/core/app/models/spree/stock_location.rb:1-47](), [spree/api/app/controllers/spree/api/v3/admin/stock_levels_controller.rb:1-77]()`

---

## Typed Stock Movements

`Spree::StockMovement` provides an immutable audit ledger for every change to inventory [spree/core/app/models/spree/stock_movement.rb:1-10](). 

### Movement Kinds (`KINDS`)
- `received`: Goods arriving from purchase orders, transfer receipts, or returns (signed quantity) [spree/core/app/models/spree/stock_movement.rb:8]()
- `allocated`: Units reserved for an order item [spree/core/app/models/spree/stock_movement.rb:8]()
- `shipped`: Units dispatched from the facility [spree/core/app/models/spree/stock_movement.rb:8]()
- `released`: Allocation released due to cancellation or edit [spree/core/app/models/spree/stock_movement.rb:8]()
- `adjusted`: Manual corrections or audit adjustments (signed quantity, requires a reason) [spree/core/app/models/spree/stock_movement.rb:8,60]()

Movements carry concrete foreign keys (`order_id`, `fulfillment_id`, `return_id`, `exchange_id`, `stock_transfer_id`, `purchase_order_id`, `stock_receipt_id`) rather than polymorphic association hacks, ensuring strict referential integrity [spree/core/app/models/spree/stock_movement.rb:29-35](). All movement rows become immutable once persisted (`readonly?`) [spree/core/app/models/spree/stock_movement.rb:126-128]().

Sources: `[spree/core/app/models/spree/stock_movement.rb:1-86]()`

---

## Transfers and Purchase Orders

Spree models warehouse logistics through first-class workflows for internal transfers and supplier purchase orders [docs/plans/6.0-inventory-operations.md:1-25]().

### Stock Transfers (`Spree::StockTransfer`)
Transfers move inventory between locations across a structured lifecycle: `draft → ready_to_ship → in_transit → received` (with partial receive support and terminal states like `canceled`) [docs/plans/6.0-inventory-operations.md:16,65](). 
- **Two-phase movement:** Source stock decrements upon `mark_in_transit`, while destination inventory increments upon receiving stock receipts [docs/plans/6.0-inventory-operations.md:66]().

### Purchase Orders (`Spree::PurchaseOrder`)
Supplier receipts are managed via `Spree::PurchaseOrder`, tracking `supplier`, `expected_at`, line items with `unit_cost`, and receiving workflows separate from internal warehouse transfers [docs/plans/6.0-inventory-operations.md:17-46]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        StockTransfer["Spree::StockTransfer"]
        PurchaseOrder["Spree::PurchaseOrder"]
        StockReceipt["Spree::StockReceipt"]
        StockMovement["Spree::StockMovement"]
    end

    StockTransfer -- "generates" --> StockReceipt
    PurchaseOrder -- "receives via" --> StockReceipt
    StockReceipt -- "writes" --> StockMovement
```

Sources: `[docs/plans/6.0-inventory-operations.md:1-66](), [packages/dashboard/e2e/stock-transfers.spec.ts:1-92](), [packages/dashboard/e2e/purchase-orders.spec.ts:1-76]()`

---

## Fulfillments, Delivery Methods, Zones and Profiles

Fulfillment and delivery group order line items into physical or virtual parcels.

### Key Entities
- **`Spree::Fulfillment`:** Represents a package of items dispatched from a specific `Spree::StockLocation` (replacing legacy `Shipment`).
- **`Spree::DeliveryMethod`:** Configures shipping courier options, pricing strategies, origin groups, zones, and tax categories [spree/core/app/models/spree/delivery_method.rb:35-65]().
- **`Spree::DeliveryZone`:** Geographic zones restricting delivery method availability [spree/core/app/models/spree/delivery_method.rb:52]().
- **`Spree::DeliveryProfile`:** Groups products sharing fulfillment and handling constraints.

### Rate Estimation (`Spree::Stock::Estimator`)
The estimator evaluates packages against available delivery methods, filtering for eligibility, calculating markups (flat or percentage fees), applying delivery taxes, and sorting by cost [spree/core/app/models/spree/stock/estimator.rb:15-64]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Order["Spree::Order"]
        Estimator["Spree::Stock::Estimator"]
        Package["Spree::Stock::Package"]
        DeliveryMethod["Spree::DeliveryMethod"]
        DeliveryRate["Spree::DeliveryRate"]
    end

    Order -- "passed to" --> Estimator
    Estimator -- "evaluates" --> Package
    Package -- "matches" --> DeliveryMethod
    DeliveryMethod -- "generates" --> DeliveryRate
```

Sources: `[spree/core/app/models/spree/delivery_method.rb:1-82](), [spree/core/app/models/spree/stock/estimator.rb:1-33]()`

---

## Delivery Rate and Fulfillment Providers (EasyPost)

Spree abstracts shipping rate quoting and label purchasing into provider interfaces under `spree/providers/` [spree/providers/easypost/app/models/spree_easypost/fulfillment_provider.rb:1-11]().

### EasyPost Provider (`SpreeEasyPost::FulfillmentProvider`)
The EasyPost integration handles carrier rate shopping, live rate execution, outbound parcel label purchasing, return label generation, refund requests, and customs document retrieval [spree/providers/easypost/app/models/spree_easypost/fulfillment_provider.rb:1-146]().
- **Label Purchasing:** Buys rates quoted at checkout or re-quotes valid shipment rates directly through the EasyPost API [spree/providers/easypost/app/models/spree_easypost/fulfillment_provider.rb:47-72]().
- **Tracking & Documents:** Retrieves carrier tracking URLs, tracking metadata, and commercial customs forms [spree/providers/easypost/app/models/spree_easypost/fulfillment_provider.rb:122-146]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Fulfillment["Spree::Fulfillment"]
        EasyPostProvider["SpreeEasyPost::FulfillmentProvider"]
        EasyPostIntegration["SpreeEasyPost::Integration"]
        ShippingLabel["Spree::ShippingLabel"]
    end

    Fulfillment -- "passed to" --> EasyPostProvider
    EasyPostProvider -- "uses" --> EasyPostIntegration
    EasyPostProvider -- "persists" --> ShippingLabel
```

Sources: `[spree/providers/easypost/app/models/spree_easypost/fulfillment_provider.rb:1-115]()`

---

# Page: Taxes and Compliance

# Taxes and Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/6.0-admin-api.md](docs/plans/6.0-admin-api.md)
- [docs/plans/6.0-cart-order-split.md](docs/plans/6.0-cart-order-split.md)
- [docs/plans/6.0-core-rewrite-tasks.md](docs/plans/6.0-core-rewrite-tasks.md)
- [docs/plans/6.0-delivery-rate-provider.md](docs/plans/6.0-delivery-rate-provider.md)
- [docs/plans/6.0-delivery-zones.md](docs/plans/6.0-delivery-zones.md)
- [docs/plans/6.0-fulfillment-and-delivery.md](docs/plans/6.0-fulfillment-and-delivery.md)
- [docs/plans/6.0-multi-vendor-marketplace.md](docs/plans/6.0-multi-vendor-marketplace.md)
- [docs/plans/6.0-product-types.md](docs/plans/6.0-product-types.md)
- [docs/plans/6.0-tax-provider.md](docs/plans/6.0-tax-provider.md)
- [spree/api/spec/controllers/spree/api/v3/admin/customers/tax_identifiers_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/customers/tax_identifiers_controller_spec.rb)
- [spree/core/app/models/concerns/spree/purchase/taxation.rb](spree/core/app/models/concerns/spree/purchase/taxation.rb)
- [spree/core/app/models/spree/tax_exemption.rb](spree/core/app/models/spree/tax_exemption.rb)
- [spree/core/app/models/spree/tax_exemption/item_override.rb](spree/core/app/models/spree/tax_exemption/item_override.rb)
- [spree/core/app/models/spree/tax_exemption_certificate.rb](spree/core/app/models/spree/tax_exemption_certificate.rb)
- [spree/core/app/models/spree/tax_identifier.rb](spree/core/app/models/spree/tax_identifier.rb)
- [spree/core/app/models/spree/tax_identifiers/validator/base.rb](spree/core/app/models/spree/tax_identifiers/validator/base.rb)
- [spree/core/app/models/spree/tax_provider/internal.rb](spree/core/app/models/spree/tax_provider/internal.rb)
- [spree/core/app/models/spree/tax_rate.rb](spree/core/app/models/spree/tax_rate.rb)
- [spree/core/app/services/spree/tax/resolve_exemptions.rb](spree/core/app/services/spree/tax/resolve_exemptions.rb)
- [spree/core/app/services/spree/tax/unusable_exemption_error.rb](spree/core/app/services/spree/tax/unusable_exemption_error.rb)
- [spree/core/app/services/spree/tax_identifiers/validate.rb](spree/core/app/services/spree/tax_identifiers/validate.rb)
- [spree/core/app/workflows/spree/tax_exemption_certificates/verify.rb](spree/core/app/workflows/spree/tax_exemption_certificates/verify.rb)
- [spree/core/db/migrate/20260807000003_create_spree_tax_exemption_certificates.rb](spree/core/db/migrate/20260807000003_create_spree_tax_exemption_certificates.rb)
- [spree/core/db/sample_data/product_type_categories.rb](spree/core/db/sample_data/product_type_categories.rb)
- [spree/core/db/sample_data/product_types.rb](spree/core/db/sample_data/product_types.rb)
- [spree/core/lib/spree/testing_support/factories/return_factory.rb](spree/core/lib/spree/testing_support/factories/return_factory.rb)
- [spree/core/spec/jobs/spree/tax_identifiers/validate_job_spec.rb](spree/core/spec/jobs/spree/tax_identifiers/validate_job_spec.rb)
- [spree/core/spec/models/concerns/spree/purchase/taxation_spec.rb](spree/core/spec/models/concerns/spree/purchase/taxation_spec.rb)
- [spree/core/spec/models/spree/promotion_tax_recalculation_spec.rb](spree/core/spec/models/spree/promotion_tax_recalculation_spec.rb)
- [spree/core/spec/models/spree/tax_exemption_certificate_spec.rb](spree/core/spec/models/spree/tax_exemption_certificate_spec.rb)
- [spree/core/spec/models/spree/tax_exemption_spec.rb](spree/core/spec/models/spree/tax_exemption_spec.rb)
- [spree/core/spec/models/spree/tax_identifier_spec.rb](spree/core/spec/models/spree/tax_identifier_spec.rb)
- [spree/core/spec/models/spree/tax_provider/internal_spec.rb](spree/core/spec/models/spree/tax_provider/internal_spec.rb)
- [spree/core/spec/models/spree/tax_rate_spec.rb](spree/core/spec/models/spree/tax_rate_spec.rb)
- [spree/core/spec/services/spree/tax/resolve_exemptions_spec.rb](spree/core/spec/services/spree/tax/resolve_exemptions_spec.rb)
- [spree/core/spec/services/spree/tax_identifiers/validate_spec.rb](spree/core/spec/services/spree/tax_identifiers/validate_spec.rb)

</details>



The taxes and compliance domain in Spree Commerce (architected for Spree 6.0) provides a modular, pluggable engine for calculating taxes, handling buyer tax registrations, managing exemption certificates, enforcing cross-border tax rules, and maintaining legal compliance across different regional jurisdictions such as the EU and US. This document details the implementation of tax providers, rate structures, tax line items, identity verification, and post-sale tax adjustments.

---

## 1. Pluggable Tax Provider Architecture

Spree abstracts tax calculations behind the `Spree::TaxProvider::Base` interface [docs/plans/6.0-tax-provider.md:24](). External tax services (such as Avalara AvaTax) and the built-in OSS engine implement this uniform contract, ensuring that checkout workflows, typed-adjustment storage, and totals recalculation remain decoupled from specific tax calculation logic.

The default open-source tax engine is `Spree::TaxProvider::Internal`, which computes tax amounts directly from database-configured `Spree::TaxRate` records [docs/spree/core/app/models/spree/tax_provider/internal.rb:3-10](). Enterprise or third-party integrations like Avalara implement the same contract to handle complex multi-jurisdiction lookups, zip-code-level rules, and real-time calculation via external APIs [docs/plans/6.0-tax-provider.md:7]().

```mermaid
graph TD
    A[""Carts::RecalculateTotals""] -->|"calls #estimate"| B["Spree::TaxProvider::Base"]
    B --> C["Spree::TaxProvider::Internal"]
    B --> D["Spree::Integrations::Avalara"]
    C --> E["Spree::TaxRate"]
    C --> F["Spree::TaxLine"]
    D --> G["External Tax API"]
    G --> F
```
*Sources: [docs/plans/6.0-tax-provider.md:7](), [spree/core/app/models/spree/tax_provider/internal.rb:3-10]()*

The tax provider is the exclusive writer of `Spree::TaxLine` rows [docs/plans/6.0-tax-provider.md:26](). During recalculation, stale tax lines are purged, and new lines are persisted with snapshots of the tax amount, rate, treatment, and jurisdiction codes [spree/core/spec/models/spree/tax_provider/internal_spec.rb:41-48]().

Sources: [docs/plans/6.0-tax-provider.md:7](), [docs/plans/6.0-tax-provider.md:24-26](), [spree/core/app/models/spree/tax_provider/internal.rb:3-10](), [spree/core/spec/models/spree/tax_provider/internal_spec.rb:41-48]()

---

## 2. Tax Rates and Configuration

Tax configuration within the internal provider is managed by `Spree::TaxRate` [spree/core/app/models/spree/tax_rate.rb:2-5](). Rates are bound to a specific store via `Spree::SingleStoreResource` and categorized through `Spree::TaxCategory` [docs/plans/6.0-tax-provider.md:5](), [spree/core/app/models/spree/tax_rate.rb:21-30]().

Key attributes and scopes on `Spree::TaxRate`:
* **`amount`**: Stored as a canonical decimal holding fractional rates (e.g., `0.07125` for 7.125%) [spree/core/app/models/spree/tax_rate.rb:22-25]().
* **`rate_percent` / `rate_percent=`**: Helper methods to read and write percentage values (e.g., `23` for 23%) [spree/core/app/models/spree/tax_rate.rb:72-80]().
* **`has_iso_geography`**: Maps `country_code` and `state_code` directly onto the rate model for geographic matching [spree/core/app/models/spree/tax_rate.rb:44]().
* **`.for_jurisdiction(country_code, state_code)`**: Scopes rates by matching exact country/state pairs or wildcard global rates (where `country_code` is `nil`) [spree/core/app/models/spree/tax_rate.rb:54-56]().

```mermaid
graph TD
    A["Spree::TaxRate"] --> B["Spree::TaxCategory"]
    A --> C["Spree::SingleStoreResource"]
    A --> D["Spree::TaxLine"]
    E["Spree::TaxProvider::Internal"] -->|"reads via #rates_for"| A
    E -->|"writes snapshot"| D
```
*Sources: [spree/core/app/models/spree/tax_rate.rb:2-32](), [spree/core/app/models/spree/tax_provider/internal.rb:118-120]*

Sources: [docs/plans/6.0-tax-provider.md:5](), [spree/core/app/models/spree/tax_rate.rb:2-118](), [spree/core/app/models/spree/tax_provider/internal.rb:118-120]()

---

## 3. Buyer Tax Identifiers and Exemption Certificates

To support B2B transactions, tax exemptions, and reverse-charge regimes, Spree implements `Spree::TaxIdentifier` [spree/core/app/models/spree/tax_identifier.rb:2-38]() and `Spree::TaxExemptionCertificate`.

### Tax Identifiers (`Spree::TaxIdentifier`)
A buyer's tax registration (such as an EU VAT number, UK VAT number, or Australian ABN) is tracked via `Spree::TaxIdentifier` [spree/core/app/models/spree/tax_identifier.rb:2-4](). 
* **Polymorphic Ownership**: Can be owned by a `Spree::Customer`, a `Spree::Company`, a `Spree::Cart`, or snapshotted onto an immutable `Spree::Order` [spree/core/app/models/spree/tax_identifier.rb:6-11,55]().
* **Normalization**: Values are automatically stripped of whitespace and upcased via `normalizes :value` while preserving essential punctuation (e.g., dashes in `CHE-123.456.789MWST`) [spree/core/app/models/spree/tax_identifier.rb:58-62]().
* **Validation Statuses**: Tracks verification via `VALIDATION_STATUSES` (`pending`, `verified`, `unverified`, `unavailable`, `unsupported`) [spree/core/app/models/spree/tax_identifier.rb:46]().
* **Order Snapshot Immutability**: Once an order is completed, its associated tax identifier becomes read-only (`readonly?`), ensuring historical invoice audits remain valid even if the customer's registration changes later [spree/core/app/models/spree/tax_identifier.rb:9-11,94-96]().

```mermaid
graph TD
    A["Spree::TaxIdentifier"] -->|"belongs_to :owner (polymorphic)"| B["Spree::Customer"]
    A -->|"belongs_to :owner"| C["Spree::Company"]
    A -->|"belongs_to :owner"| D["Spree::Cart"]
    A -->|"belongs_to :owner (immutable snapshot)"| E["Spree::Order"]
    F["Spree::TaxIdentifiers::Validator::Base"] -->|"validates format"| A
```
*Sources: [spree/core/app/models/spree/tax_identifier.rb:2-55]()*

Sources: [docs/plans/6.0-tax-provider.md:36](), [spree/core/app/models/spree/tax_identifier.rb:2-211]()

---

## 4. Inclusive vs Added-on Tax (Market-Driven Tax)

Whether prices include tax is determined entirely by market configuration via `Market#tax_inclusive` [docs/plans/6.0-tax-provider.md:13](). 

* **Retirement of Legacy Flags**: Legacy column flags such as `TaxRate#included_in_price` are deprecated and retired [docs/plans/6.0-tax-provider.md:13](), [spree/core/app/models/spree/tax_rate.rb:13-15]().
* **Provider Integration**: The tax provider receives `tax_inclusive:` as an explicit option or queries it directly from the order's market context [docs/plans/6.0-tax-provider.md:13](), [spree/core/app/models/spree/tax_provider/internal.rb:31]().
* **Gross Price Back-out**: When `tax_inclusive` is `true`, the internal tax provider backs the tax amount out of the gross line-item total, recording both the net pre-tax amount (`line_item.pre_tax_amount`) and the calculated tax line [spree/core/spec/models/spree/tax_provider/internal_spec.rb:71-79]().

Sources: [docs/plans/6.0-tax-provider.md:13](), [spree/core/app/models/spree/tax_rate.rb:13-15](), [spree/core/app/models/spree/tax_provider/internal.rb:31](), [spree/core/spec/models/spree/tax_provider/internal_spec.rb:71-79]()

---

## 5. Duties, Customs Fees, and Post-Sale Taxation

Cross-border orders involve landed costs, customs duties, and post-sale adjustments (returns, exchanges, and claims).

* **Customs Duties**: Fees classified with `kind: 'duty'` are handled separately from standard product tax categories. `Spree::TaxProvider::Internal#estimate` explicitly sweeps internal duty tax lines to prevent duplication [spree/core/app/models/spree/tax_provider/internal.rb:34-38,111-116]().
* **Post-Sale Tax (`estimate_refund` / `estimate_replacement`)**: When an order undergoes a return, claim, or exchange, the tax provider calculates the exact tax credit to return to the customer [docs/plans/6.0-tax-provider.md:16](). 
* **Recorded Shares**: `Spree::TaxProvider::RecordedShare` calculates credited units' proportional shares based on historical `Spree::TaxLine` records [spree/core/app/models/spree/tax_provider/internal.rb:53-59](). Replacements are taxed as new sales under the exchange line item context [spree/core/app/models/spree/tax_provider/internal.rb:68-80]().

Sources: [docs/plans/6.0-tax-provider.md:16](), [spree/core/app/models/spree/tax_provider/internal.rb:34-80,111-116]()

---

## 6. EU Legal Compliance & B2B Reverse Charge

Spree includes built-in mechanisms to address EU legal compliance concerns, particularly for cross-border B2B sales and electronic invoicing:

1. **Taxability Reasons**: Tax results do not just return amounts; they return structured treatment reasons (`taxability_reason`), such as `standard_rated`, `zero_rated`, `customer_exempt`, or reverse-charge classifications [docs/plans/6.0-tax-provider.md:11,34](), [spree/core/spec/models/spree/tax_provider/internal_spec.rb:31](). These ensure that zero-rated lines are correctly reported for tax returns and e-invoices.
2. **EU VAT Format Validation**: Core provides a built-in format validator (`Spree::TaxIdentifiers::Validator::Base`) registered for the `eu_vat` kind [spree/core/app/models/spree/tax_identifier.rb:22-23](), [spree/core/spec/models/spree/tax_identifier.rb:48-68](). It verifies that input strings match expected structural formats before saving.
3. **VIES & Registry Decoupling**: While structural format checks run locally during validation, registry verification (such as checking against the EU's VIES service) is handled asynchronously via event subscribers (`Spree::TaxIdentifierValidationSubscriber`) and background jobs (`Spree::TaxIdentifiers::ValidateJob`) [spree/core/spec/models/spree/tax_identifier_spec.rb:108-167](). This avoids blocking checkout flows when external validation registries experience downtime.

Sources: [docs/plans/6.0-tax-provider.md:11,34,38](), [spree/core/app/models/spree/tax_identifier.rb:22-23](), [spree/core/spec/models/spree/tax_identifier_spec.rb:48-167]()

---

# Page: Returns, Exchanges and Claims

# Returns, Exchanges and Claims

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/admin-api/endpoints.mdx](docs/api-reference/admin-api/endpoints.mdx)
- [docs/developer/core-concepts/returns-exchanges-claims.mdx](docs/developer/core-concepts/returns-exchanges-claims.mdx)
- [docs/plans/6.0-returns-exchanges-claims.md](docs/plans/6.0-returns-exchanges-claims.md)
- [packages/dashboard/src/components/spree/order-post-sale-cards.tsx](packages/dashboard/src/components/spree/order-post-sale-cards.tsx)
- [packages/dashboard/src/components/spree/order-returns-card.tsx](packages/dashboard/src/components/spree/order-returns-card.tsx)
- [packages/dashboard/src/components/spree/orders/fulfillments-card.tsx](packages/dashboard/src/components/spree/orders/fulfillments-card.tsx)
- [packages/dashboard/src/components/spree/post-sale-create-dialogs.tsx](packages/dashboard/src/components/spree/post-sale-create-dialogs.tsx)
- [packages/dashboard/src/hooks/use-fulfillments.ts](packages/dashboard/src/hooks/use-fulfillments.ts)
- [packages/dashboard/src/hooks/use-post-sale.ts](packages/dashboard/src/hooks/use-post-sale.ts)
- [packages/dashboard/src/hooks/use-returns.ts](packages/dashboard/src/hooks/use-returns.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/reasons.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/reasons.tsx)
- [spree/api/app/controllers/concerns/spree/api/v3/admin/refund_authorization.rb](spree/api/app/controllers/concerns/spree/api/v3/admin/refund_authorization.rb)
- [spree/api/app/controllers/spree/api/v3/admin/allowed_origins_controller.rb](spree/api/app/controllers/spree/api/v3/admin/allowed_origins_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/orders/claims_controller.rb](spree/api/app/controllers/spree/api/v3/admin/orders/claims_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/orders/exchanges_controller.rb](spree/api/app/controllers/spree/api/v3/admin/orders/exchanges_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/orders/returns_controller.rb](spree/api/app/controllers/spree/api/v3/admin/orders/returns_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/tax_providers_controller.rb](spree/api/app/controllers/spree/api/v3/admin/tax_providers_controller.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/allowed_origins_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/allowed_origins_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/orders/claims_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/orders/claims_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/orders/exchanges_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/orders/exchanges_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/orders/returns_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/orders/returns_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/tax_providers_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/tax_providers_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/allowed_origins_spec.rb](spree/api/spec/integration/spree/api/v3/admin/allowed_origins_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/claims_spec.rb](spree/api/spec/integration/spree/api/v3/admin/claims_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/exchanges_spec.rb](spree/api/spec/integration/spree/api/v3/admin/exchanges_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/returns_spec.rb](spree/api/spec/integration/spree/api/v3/admin/returns_spec.rb)
- [spree/core/app/models/spree/claim_reason.rb](spree/core/app/models/spree/claim_reason.rb)
- [spree/core/app/models/spree/refund_reason.rb](spree/core/app/models/spree/refund_reason.rb)
- [spree/core/app/models/spree/return_reason.rb](spree/core/app/models/spree/return_reason.rb)
- [spree/core/app/models/spree/tax_provider/base.rb](spree/core/app/models/spree/tax_provider/base.rb)
- [spree/core/app/services/spree/seeds/returns_environment.rb](spree/core/app/services/spree/seeds/returns_environment.rb)
- [spree/core/app/workflows/spree/claims/create.rb](spree/core/app/workflows/spree/claims/create.rb)
- [spree/core/app/workflows/spree/claims/resolve.rb](spree/core/app/workflows/spree/claims/resolve.rb)
- [spree/core/app/workflows/spree/exchanges/create.rb](spree/core/app/workflows/spree/exchanges/create.rb)
- [spree/core/app/workflows/spree/exchanges/fulfill.rb](spree/core/app/workflows/spree/exchanges/fulfill.rb)
- [spree/core/app/workflows/spree/refunds/order_payments.rb](spree/core/app/workflows/spree/refunds/order_payments.rb)
- [spree/core/app/workflows/spree/returns/create.rb](spree/core/app/workflows/spree/returns/create.rb)
- [spree/core/app/workflows/spree/returns/refund.rb](spree/core/app/workflows/spree/returns/refund.rb)
- [spree/core/db/migrate/20260805100001_rename_return_authorization_reasons_to_return_reasons.rb](spree/core/db/migrate/20260805100001_rename_return_authorization_reasons_to_return_reasons.rb)
- [spree/core/db/migrate/20260806000003_create_spree_tax_identifiers.rb](spree/core/db/migrate/20260806000003_create_spree_tax_identifiers.rb)
- [spree/core/lib/spree/testing_support/factories/tax_identifier_factory.rb](spree/core/lib/spree/testing_support/factories/tax_identifier_factory.rb)
- [spree/core/spec/models/spree/tax_provider/base_spec.rb](spree/core/spec/models/spree/tax_provider/base_spec.rb)
- [spree/core/spec/workflows/spree/claims/lifecycle_spec.rb](spree/core/spec/workflows/spree/claims/lifecycle_spec.rb)
- [spree/core/spec/workflows/spree/exchanges/lifecycle_spec.rb](spree/core/spec/workflows/spree/exchanges/lifecycle_spec.rb)
- [spree/core/spec/workflows/spree/returns/lifecycle_spec.rb](spree/core/spec/workflows/spree/returns/lifecycle_spec.rb)

</details>



Spree Commerce implements a first-class post-sale domain that models returns, exchanges, and claims directly as top-level resources on orders (`docs/plans/6.0-returns-exchanges-claims.md:1-19`). In Spree 6.0, the legacy, deeply nested reimbursement machinery (`ReturnAuthorization`, `CustomerReturn`, `Reimbursement`, and reimbursement types) has been replaced by discrete entities and service workflows (`docs/plans/6.0-returns-exchanges-claims.md:10-18`). 

---

## 1. Post-Sale Domain Models and Architecture

The post-sale architecture centers around three independent resources tied to a completed `Spree::Order`:
- **`Spree::Return`**: Customer sends items back and receives a refund (`docs/plans/6.0-returns-exchanges-claims.md:14`). Associated with `Spree::ReturnLineItem` (`docs/plans/6.0-returns-exchanges-claims.md:28-30`).
- **`Spree::Exchange`**: Customer sends items back in exchange for different variants (`docs/plans/6.0-returns-exchanges-claims.md:15`). Associated with `Spree::ExchangeLineItem` (`docs/plans/6.0-returns-exchanges-claims.md:28-30`).
- **`Spree::Claim`**: Customer reports a discrepancy or damage (e.g., missing, wrong, or broken items) and may keep the original units (`docs/plans/6.0-returns-exchanges-claims.md:16`). Associated with `Spree::ClaimLineItem` (`docs/plans/6.0-returns-exchanges-claims.md:28-30`).

All three models include a polymorphic `Spree::Refund#originator` association, transition timestamp columns (e.g., `approved_at`, `received_at`), partial receipt tracking via `received_quantity` on line items, and multi-tenant store scoping (`docs/plans/6.0-returns-exchanges-claims.md:35-37`).

```mermaid
graph TD
    Order["Spree::Order"] --> Return["Spree::Return"]
    Order --> Exchange["Spree::Exchange"]
    Order --> Claim["Spree::Claim"]

    Return --> RLI["Spree::ReturnLineItem"]
    Exchange --> ELI["Spree::ExchangeLineItem"]
    Claim --> CLI["Spree::ClaimLineItem"]

    Return --> Ref["Spree::Refund (originator)"]
    Exchange --> Ref
    Claim --> Ref

    subgraph "Workflows"
        RC["Spree::Returns::Create / Approve / Receive / Refund"]
        EC["Spree::Exchanges::Create / Approve / Receive / Fulfill"]
        CC["Spree::Claims::Create / Approve / Resolve"]
    end

    Return -.-> RC
    Exchange -.-> EC
    Claim -.-> CC
```
*Sources: `docs/plans/6.0-returns-exchanges-claims.md:28-37`*

---

## 2. Return Lifecycles and Workflows

Return lifecycles are governed by discrete service workflows located under `spree/core/app/workflows/spree/returns/` (`docs/plans/6.0-returns-exchanges-claims.md:31-34`). Each transition is a standalone workflow object that handles validation, state mutation, inventory restocking, tax crediting, and event publishing (`spree/core/spec/workflows/spree/returns/lifecycle_spec.rb:3-176`).

### Return Creation and Routing (`Spree::Returns::Create`)
When a return is created, items are validated against fulfilled quantities (`spree/core/spec/workflows/spree/returns/lifecycle_spec.rb:77-82`). Stock locations default to the warehouse that originally shipped the goods, unless that location has returns disabled (`returns_enabled: false`), in which case Spree routes parcels to a designated returns processing center while preventing routing into third-party seller depots (`spree/core/spec/workflows/spree/returns/lifecycle_spec.rb:28-66`).

### Receiving and Restocking (`Spree::Returns::Receive`)
Receiving processes physical goods arriving at the warehouse (`spree/core/spec/workflows/spree/returns/lifecycle_spec.rb:125-144`). Line items support partial receipts (`received_quantity`) and resellability flags (`resellable: boolean`) (`spree/core/app/workflows/spree/returns/refund.rb:72-77`, `spree/core/spec/workflows/spree/returns/lifecycle_spec.rb:146-160`). Resellable items automatically increment `count_on_hand` at the target `Spree::StockLocation` (`spree/core/spec/workflows/spree/returns/lifecycle_spec.rb:137-143`).

### Refunding (`Spree::Returns::Refund`)
The `Spree::Returns::Refund` workflow calculates refunds, handles tax adjustments, and dispatches funds (`spree/core/app/workflows/spree/returns/refund.rb:10-54`).

```mermaid
sequenceDiagram
    participant Admin as Admin / API Client
    participant Workflow as Spree::Returns::Refund
    participant Tax as Tax Provider
    participant Gateway as Payment Gateway / Ledger

    Admin->>Workflow: perform(return_record, amount, refund_method)
    Workflow->>Workflow: ensure_refundable() & resolve_amount()
    Workflow->>Tax: settle_tax(amounts)
    alt internal_refund? (store_credit)
        Workflow->>Gateway: issue_refund_store_credit()
    else gateway refund
        Workflow->>Gateway: refund_order_payments()
    end
    Workflow->>Tax: file_tax_credit()
    Workflow->>Workflow: mark_refunded() & publish('return.refunded')
    Workflow-->>Admin: success(return_record)
```
*Sources: `spree/core/app/workflows/spree/returns/refund.rb:10-54`, `docs/plans/6.0-returns-exchanges-claims.md:85-90`*

---

## 3. Exchange and Claim Workflows

### Exchanges (`Spree::Exchanges::Fulfill`)
Exchanges handle sending replacement variants for returned items (`spree/core/app/workflows/spree/exchanges/fulfill.rb:3-14`). Both incoming and outgoing lines are taxed, and the price difference (`settled_difference`) determines the financial settlement (`spree/core/app/workflows/spree/exchanges/fulfill.rb:64-81`):
- **Credit Due (`settled_difference.negative?`)**: Issued via `store_credit` internally or refunded through the payment gateway (`spree/core/app/workflows/spree/exchanges/fulfill.rb:64-66, 121-139`).
- **Balance Owed (`settled_difference.positive?`)**: Created as an order fee (`Spree::OrderFee`) for the merchant to collect (`spree/core/app/workflows/spree/exchanges/fulfill.rb:68-70, 143-155`).

### Claims (`Spree::Claims::Resolve`)
Claims allow customers to report damages or discrepancies without necessarily returning items immediately (`docs/plans/6.0-returns-exchanges-claims.md:16`). Resolving a claim (`Spree::Claims::Resolve`) supports resolutions such as refunds (via store credit or original payment) or sending replacements (`spree/core/spec/workflows/spree/claims/lifecycle_spec.rb:72-170`).

---

## 4. Admin and Seller API Endpoints

Post-sale resources are exposed under the Admin API v3 order namespace (`docs/plans/6.0-returns-exchanges-claims.md:38`). Each status transition is exposed via member actions requiring appropriate permissions (`spree/api/app/controllers/spree/api/v3/admin/orders/returns_controller.rb:6-61`, `spree/api/app/controllers/spree/api/v3/admin/orders/exchanges_controller.rb:6-60`).

| Resource Path | HTTP Method | Action / Purpose | Required Scope / Permission |
|---|---|---|---|
| `/api/v3/admin/orders/{order_id}/returns` | `GET`, `POST` | List or create returns | `read_orders` / `write_orders` |
| `/api/v3/admin/orders/{order_id}/returns/{id}` | `GET`, `PATCH` | Show or update return details | `read_orders` / `write_orders` |
| `/api/v3/admin/orders/{order_id}/returns/{id}/approve` | `PATCH` | Approve requested return | `read_orders` / `write_orders` |
| `/api/v3/admin/orders/{order_id}/returns/{id}/receive` | `PATCH` | Record physical receipt & condition | `read_orders` / `write_orders` |
| `/api/v3/admin/orders/{order_id}/returns/{id}/refund` | `PATCH` | Issue refund (requires refund auth) | `write_refunds` (`write_orders` insufficient) |
| `/api/v3/admin/orders/{order_id}/exchanges` | `GET`, `POST` | List or create exchanges | `read_orders` / `write_orders` |
| `/api/v3/admin/orders/{order_id}/exchanges/{id}/fulfill` | `PATCH` | Ship replacements & settle balance | `write_refunds` (`write_orders` insufficient) |
| `/api/v3/admin/orders/{order_id}/claims` | `GET`, `POST` | List or create claims | `read_orders` / `write_orders` |
| `/api/v3/admin/orders/{order_id}/claims/{id}/resolve` | `PATCH` | Resolve claim (refund/replacement) | `write_refunds` / `write_orders` |

*Sources: `docs/api-reference/admin-api/endpoints.mdx`, `spree/api/app/controllers/spree/api/v3/admin/orders/returns_controller.rb:6-61`, `spree/api/app/controllers/spree/api/v3/admin/orders/exchanges_controller.rb:6-60`, `packages/dashboard/src/components/spree/order-returns-card.tsx:74-78`*

---

## 5. Dashboard Cards and UI Integration

The React dashboard renders post-sale workflows directly on order detail screens via specialized cards (`packages/dashboard/src/components/spree/order-returns-card.tsx:67-87`, `packages/dashboard/src/components/spree/order-post-sale-cards.tsx:63-79`):
- **`OrderReturnsCard`**: Manages returns creation, approval, item receiving, and refunds (`packages/dashboard/src/components/spree/order-returns-card.tsx:67-166`). Refunding actions check for the `write_refunds` permission (`packages/dashboard/src/components/spree/order-returns-card.tsx:74-78`).
- **`OrderExchangesCard`**: Manages exchange requests, approvals, receipt, and fulfillment steps (`packages/dashboard/src/components/spree/order-post-sale-cards.tsx:63-169`).
- **`OrderClaimsCard`**: Manages claim intake and resolution dialogs (`docs/plans/6.0-returns-exchanges-claims.md:41-42`).

```mermaid
graph TD
    UI["Order Detail View"] --> ORC["OrderReturnsCard"]
    UI --> OEC["OrderExchangesCard"]
    UI --> OCC["OrderClaimsCard"]

    ORC --> UseReturns["useOrderReturns & useReturnActions"]
    OEC --> UseExchanges["useOrderExchanges & useExchangeActions"]
    OCC --> UseClaims["useOrderClaims & useClaimActions"]

    UseReturns --> API["Admin API v3 (/api/v3/admin/orders/:id/returns)"]
    UseExchanges --> API
    UseClaims --> API
```
*Sources: `packages/dashboard/src/components/spree/order-returns-card.tsx:67-87`, `packages/dashboard/src/components/spree/order-post-sale-cards.tsx:42-79`, `packages/dashboard/src/hooks/use-returns.ts`*

---

# Page: Stores, Markets and Channels

# Stores, Markets and Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/core-concepts/delivery-setup.mdx](docs/developer/core-concepts/delivery-setup.mdx)
- [docs/developer/core-concepts/freight.mdx](docs/developer/core-concepts/freight.mdx)
- [docs/developer/core-concepts/fulfillments.mdx](docs/developer/core-concepts/fulfillments.mdx)
- [docs/developer/how-to/custom-document-numbers.mdx](docs/developer/how-to/custom-document-numbers.mdx)
- [docs/developer/how-to/custom-stock-splitter.mdx](docs/developer/how-to/custom-stock-splitter.mdx)
- [docs/developer/multi-tenant/configuration.mdx](docs/developer/multi-tenant/configuration.mdx)
- [docs/developer/multi-tenant/quickstart.mdx](docs/developer/multi-tenant/quickstart.mdx)
- [docs/integrations/shipping/easypost.mdx](docs/integrations/shipping/easypost.mdx)
- [docs/user/settings/metafields.mdx](docs/user/settings/metafields.mdx)
- [packages/admin-sdk/src/types/generated/NewsletterSubscriber.ts](packages/admin-sdk/src/types/generated/NewsletterSubscriber.ts)
- [packages/admin-sdk/src/types/generated/PackageType.ts](packages/admin-sdk/src/types/generated/PackageType.ts)
- [packages/admin-sdk/src/types/generated/Store.ts](packages/admin-sdk/src/types/generated/Store.ts)
- [packages/admin-sdk/src/types/params/StoreUpdateParams.ts](packages/admin-sdk/src/types/params/StoreUpdateParams.ts)
- [packages/dashboard-core/src/pages/package-types.tsx](packages/dashboard-core/src/pages/package-types.tsx)
- [packages/dashboard-core/src/schemas/package-type.ts](packages/dashboard-core/src/schemas/package-type.ts)
- [packages/dashboard/e2e/customers.spec.ts](packages/dashboard/e2e/customers.spec.ts)
- [packages/dashboard/e2e/store-settings.spec.ts](packages/dashboard/e2e/store-settings.spec.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/customers/$customerId.tsx](packages/dashboard/src/routes/_authenticated/$storeId/customers/$customerId.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/store.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/store.tsx)
- [packages/dashboard/src/schemas/store.ts](packages/dashboard/src/schemas/store.ts)
- [packages/sdk/examples/newsletter-subscribers/create.ts](packages/sdk/examples/newsletter-subscribers/create.ts)
- [packages/seller-sdk/src/types/generated/PackageType.ts](packages/seller-sdk/src/types/generated/PackageType.ts)
- [spree/api/app/controllers/concerns/spree/api/v3/admin/store_context.rb](spree/api/app/controllers/concerns/spree/api/v3/admin/store_context.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/admin_authentication.rb](spree/api/app/controllers/concerns/spree/api/v3/admin_authentication.rb)
- [spree/api/app/controllers/spree/api/v3/admin/custom_field_definitions_controller.rb](spree/api/app/controllers/spree/api/v3/admin/custom_field_definitions_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/package_types_controller.rb](spree/api/app/controllers/spree/api/v3/admin/package_types_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/setup_controller.rb](spree/api/app/controllers/spree/api/v3/admin/setup_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/store_controller.rb](spree/api/app/controllers/spree/api/v3/admin/store_controller.rb)
- [spree/api/app/serializers/spree/api/v3/admin/newsletter_subscriber_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/newsletter_subscriber_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/package_type_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/package_type_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/store_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/store_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/newsletter_subscriber_serializer.rb](spree/api/app/serializers/spree/api/v3/newsletter_subscriber_serializer.rb)
- [spree/api/app/services/spree/api/v3/filter_predicates.rb](spree/api/app/services/spree/api/v3/filter_predicates.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/setup_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/setup_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/store_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/store_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/newsletter_subscribers_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/newsletter_subscribers_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/store/newsletter_subscribers_spec.rb](spree/api/spec/integration/spree/api/v3/store/newsletter_subscribers_spec.rb)
- [spree/api/spec/serializers/spree/api/v3/admin/order_serializer_spec.rb](spree/api/spec/serializers/spree/api/v3/admin/order_serializer_spec.rb)
- [spree/core/app/jobs/spree/price_lists/sync_currencies_job.rb](spree/core/app/jobs/spree/price_lists/sync_currencies_job.rb)
- [spree/core/app/models/concerns/spree/publishable.rb](spree/core/app/models/concerns/spree/publishable.rb)
- [spree/core/app/models/concerns/spree/purchase/checkout_steps.rb](spree/core/app/models/concerns/spree/purchase/checkout_steps.rb)
- [spree/core/app/models/concerns/spree/stores/channels.rb](spree/core/app/models/concerns/spree/stores/channels.rb)
- [spree/core/app/models/concerns/spree/stores/setup.rb](spree/core/app/models/concerns/spree/stores/setup.rb)
- [spree/core/app/models/spree/allowed_origin.rb](spree/core/app/models/spree/allowed_origin.rb)
- [spree/core/app/models/spree/channel/gating.rb](spree/core/app/models/spree/channel/gating.rb)
- [spree/core/app/models/spree/custom_field_definition.rb](spree/core/app/models/spree/custom_field_definition.rb)
- [spree/core/app/models/spree/gift_card.rb](spree/core/app/models/spree/gift_card.rb)
- [spree/core/app/models/spree/market.rb](spree/core/app/models/spree/market.rb)
- [spree/core/app/models/spree/newsletter_subscriber.rb](spree/core/app/models/spree/newsletter_subscriber.rb)
- [spree/core/app/models/spree/package_type.rb](spree/core/app/models/spree/package_type.rb)
- [spree/core/app/models/spree/store.rb](spree/core/app/models/spree/store.rb)
- [spree/core/app/services/spree/newsletter/link_user.rb](spree/core/app/services/spree/newsletter/link_user.rb)
- [spree/core/app/services/spree/newsletter/subscribe.rb](spree/core/app/services/spree/newsletter/subscribe.rb)
- [spree/core/app/services/spree/seeds/admin_user.rb](spree/core/app/services/spree/seeds/admin_user.rb)
- [spree/core/app/services/spree/stores/provision_defaults.rb](spree/core/app/services/spree/stores/provision_defaults.rb)
- [spree/core/db/migrate/20250902143122_fix_policies_store_association.rb](spree/core/db/migrate/20250902143122_fix_policies_store_association.rb)
- [spree/core/db/migrate/20260515000001_add_store_id_to_spree_newsletter_subscribers.rb](spree/core/db/migrate/20260515000001_add_store_id_to_spree_newsletter_subscribers.rb)
- [spree/core/db/migrate/20260831100001_create_spree_package_types.rb](spree/core/db/migrate/20260831100001_create_spree_package_types.rb)
- [spree/core/db/migrate/20260914230000_add_store_to_spree_option_types.rb](spree/core/db/migrate/20260914230000_add_store_to_spree_option_types.rb)
- [spree/core/db/sample_data/fulfillment.rb](spree/core/db/sample_data/fulfillment.rb)
- [spree/core/lib/spree/testing_support/factories/newsletter_subscriber_factory.rb](spree/core/lib/spree/testing_support/factories/newsletter_subscriber_factory.rb)
- [spree/core/lib/spree/testing_support/factories/package_type_factory.rb](spree/core/lib/spree/testing_support/factories/package_type_factory.rb)
- [spree/core/lib/tasks/cli.rake](spree/core/lib/tasks/cli.rake)
- [spree/core/lib/tasks/core.rake](spree/core/lib/tasks/core.rake)
- [spree/core/lib/tasks/package_types.rake](spree/core/lib/tasks/package_types.rake)
- [spree/core/lib/tasks/seller_sample_data.rake](spree/core/lib/tasks/seller_sample_data.rake)
- [spree/core/spec/jobs/spree/price_lists/sync_currencies_job_spec.rb](spree/core/spec/jobs/spree/price_lists/sync_currencies_job_spec.rb)
- [spree/core/spec/lib/tasks/core_spec.rb](spree/core/spec/lib/tasks/core_spec.rb)
- [spree/core/spec/models/concerns/spree/publishable_spec.rb](spree/core/spec/models/concerns/spree/publishable_spec.rb)
- [spree/core/spec/models/spree/allowed_origin_spec.rb](spree/core/spec/models/spree/allowed_origin_spec.rb)
- [spree/core/spec/models/spree/channel/gating_spec.rb](spree/core/spec/models/spree/channel/gating_spec.rb)
- [spree/core/spec/models/spree/customer_group_spec.rb](spree/core/spec/models/spree/customer_group_spec.rb)
- [spree/core/spec/models/spree/import_mapping_spec.rb](spree/core/spec/models/spree/import_mapping_spec.rb)
- [spree/core/spec/models/spree/market_spec.rb](spree/core/spec/models/spree/market_spec.rb)
- [spree/core/spec/models/spree/newsletter_subscriber_spec.rb](spree/core/spec/models/spree/newsletter_subscriber_spec.rb)
- [spree/core/spec/models/spree/order/checkout_spec.rb](spree/core/spec/models/spree/order/checkout_spec.rb)
- [spree/core/spec/models/spree/package_type_spec.rb](spree/core/spec/models/spree/package_type_spec.rb)
- [spree/core/spec/models/spree/store_spec.rb](spree/core/spec/models/spree/store_spec.rb)
- [spree/core/spec/services/spree/imports/row_processors/price_list_price_spec.rb](spree/core/spec/services/spree/imports/row_processors/price_list_price_spec.rb)
- [spree/core/spec/services/spree/newsletter/subscribe_spec.rb](spree/core/spec/services/spree/newsletter/subscribe_spec.rb)
- [spree/core/spec/services/spree/stores/provision_defaults_spec.rb](spree/core/spec/services/spree/stores/provision_defaults_spec.rb)
- [spree/emails/app/subscribers/spree/newsletter_subscriber_email_subscriber.rb](spree/emails/app/subscribers/spree/newsletter_subscriber_email_subscriber.rb)
- [spree/emails/spec/subscribers/spree/newsletter_subscriber_email_subscriber_spec.rb](spree/emails/spec/subscribers/spree/newsletter_subscriber_email_subscriber_spec.rb)

</details>



This page documents `Spree::Store` as the core scoping root for multi-store commerce, store provisioning workflows, regional currency/locale/country bundling via `Spree::Market`, channel gating and access control (`Spree::Channel`), CORS and allowed origins (`Spree::AllowedOrigin`), and multi-tenant SaaS architectural configuration.

---

## 1. `Spree::Store` as the Scoping Root and Provisioning

The `Spree::Store` class [spree/core/app/models/spree/store.rb:6-7] acts as the central tenancy and scoping root for nearly all domain models in Spree (products, orders, taxons, promotions, shipping methods, and user lists). Every store is identified by a prefixed ID (`store_...`) [spree/core/app/models/spree/store.rb:7], a unique slug/code [spree/core/app/models/spree/store.rb:33], and a suite of administrative and operational preferences.

### Provisioning and First-Run Setup

When a new store is initialized, callbacks automatically configure baseline records:
- **Default Store Invariant:** `ensure_default_exists_and_is_unique` ensures that marking a store as `default: true` automatically demotes other stores [spree/core/spec/models/spree/store_spec.rb:61-70]. The first created store defaults to code `'default'` or is derived from its name [spree/core/spec/models/spree/store_spec.rb:83-112].
- **Default Policies:** Four baseline policies (`Spree::Policy`) are created on save: Terms of Service, Privacy Policy, Returns Policy, and Shipping Policy [spree/core/spec/models/spree/store_spec.rb:122-135].
- **Default Channel:** An initial online channel (`Spree::Channel`) is provisioned with code `'online'` [spree/core/spec/models/spree/store_spec.rb:172-182].
- **Provision Defaults Service:** `Spree::Stores::ProvisionDefaults` [spree/core/app/services/spree/stores/provision_defaults.rb:13] coordinates country-specific setup once the merchant specifies their operating jurisdiction (creating the default market, first-party stock location, domestic/international delivery zones, and profile mappings).

```mermaid
graph TD
    subgraph "Code Entity Space [Spree::Store]"
        Store["Spree::Store
        - has_prefix_id :store
        - friendly_id :code
        - acts_as_paranoid"]
    end

    subgraph "Provisioning Services"
        Setup["Spree::Stores::Setup"]
        ProvisionDefaults["Spree::Stores::ProvisionDefaults"]
    end

    subgraph "Associated Root Entities"
        Channel["Spree::Channel (default: 'online')"]
        Market["Spree::Market (default)"]
        StockLoc["Spree::StockLocation (first_party)"]
        Policies["Spree::Policy (Terms, Privacy, Returns, Shipping)"]
    end

    Store --> Setup
    Store --> Channel
    Store --> Market
    ProvisionDefaults --> StockLoc
    ProvisionDefaults --> Policies
```

Sources: [spree/core/app/models/spree/store.rb:6-33](), [spree/core/spec/models/spree/store_spec.rb:61-188](), [spree/core/app/services/spree/stores/provision_defaults.rb:13-48]()

---

## 2. Markets (`Spree::Market`)

Spree uses `Spree::Market` [spree/core/app/models/spree/market.rb:2] to bundle regional configurations—specifically currencies, default/supported locales, and country jurisdictions—enabling a single store to operate cross-border commerce with localized pricing.

### Market Attributes and Resolution

A `Spree::Market` belongs to a `Spree::Store` and associates with countries through `Spree::MarketCountry` join records [spree/core/app/models/spree/market.rb:17-18]. 

- **Country Lookup:** `Spree::Market.for_country(country, store:)` queries the join table to locate the specific market governing a customer's territory [spree/core/app/models/spree/market.rb:107-117].
- **Fallback Resolution:** `Spree::Market.default_for_store(store)` returns the store's designated default market or falls back to the first market ordered by display position [spree/core/app/models/spree/market.rb:123-127].
- **Tax Provider Integration:** Each market instantiates a stateless tax calculator via `#tax_provider_instance`, defaulting to Spree's internal tax engine or external providers such as Avalara [spree/core/app/models/spree/market.rb:142-144].

```mermaid
classDiagram
    class SpreeStore {
        +string code
        +string default_currency
        +string default_locale
    }
    class SpreeMarket {
        +string name
        +string currency
        +string default_locale
        +boolean default
        +tax_provider_instance()
    }
    class SpreeMarketCountry {
        +string country_code
    }
    class SpreeCountry {
        +string iso
        +string name
    }

    SpreeStore "1" --> "many" SpreeMarket : has_many
    SpreeMarket "1" --> "many" SpreeMarketCountry : has_many
    SpreeMarketCountry "1" --> "1" SpreeCountry : references iso
```

Sources: [spree/core/app/models/spree/market.rb:2-144](), [spree/core/app/services/spree/stores/provision_defaults.rb:80-100]()

---

## 3. Channels and Channel Gating (`Spree::Channel`)

Channels (`Spree::Channel`) govern distinct traffic entrypoints into a store (e.g., web storefronts, mobile apps, B2B portals, or POS systems) and control security access postures.

### Channel Gating Postures

Channels and stores share gating preferences (`Spree::Stores::Channels`) determining what unauthenticated visitors can view:
- `storefront_access`: Controls visibility modes such as `public`, `prices_hidden`, or `login_required` [spree/api/app/controllers/spree/api/v3/admin/store_controller.rb:21-23].
- `guest_checkout`: Determines whether orders can be completed without a registered customer account [spree/api/app/controllers/spree/api/v3/admin/store_controller.rb:27-28].
- Channels fall back to store-wide defaults if channel-specific preferences are unassigned [spree/api/app/controllers/spree/api/v3/admin/store_controller.rb:21-28].

Sources: [spree/core/app/models/spree/store.rb:21](), [spree/api/app/controllers/spree/api/v3/admin/store_controller.rb:21-28]()

---

## 4. Allowed Origins and Multi-Tenant Configuration

### Allowed Origins (`Spree::AllowedOrigin`)

To support headless setups where storefronts run on separate domains (e.g., Vercel or Next.js deployments), stores maintain `Spree::AllowedOrigin` associations to validate CORS headers and determine canonical storefront URL presentation in API serializers [spree/api/spec/controllers/spree/api/v3/admin/store_controller_spec.rb:119-128].

### Multi-Tenant SaaS Configuration

When running Spree as a multi-tenant SaaS platform using `spree_enterprise` and `spree_multi_tenant` gems, stores are isolated across subdomains [docs/developer/multi-tenant/quickstart.mdx:11-23]:
1. **Root Domain Configuration:** `Spree.root_domain` must be initialized in `config/initializers/spree.rb` (using `lvh.me` or `localtest.me` for local development to ensure cross-subdomain session and cookie sharing) [docs/developer/multi-tenant/quickstart.mdx:156-175].
2. **Data Isolation:** Tenant isolation scopes customer accounts, staff permissions, catalog listings, orders, and payment configurations securely by store [docs/developer/multi-tenant/quickstart.mdx:12-23].

Sources: [spree/core/app/models/spree/allowed_origin.rb](), [spree/api/spec/controllers/spree/api/v3/admin/store_controller_spec.rb:119-128](), [docs/developer/multi-tenant/quickstart.mdx:11-175]()

---

# Page: Customers, Users and Addresses

# Customers, Users and Addresses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dashboard/src/hooks/use-dashboard-counters.ts](packages/dashboard/src/hooks/use-dashboard-counters.ts)
- [spree/api/app/controllers/concerns/spree/api/v3/current_password_confirmation.rb](spree/api/app/controllers/concerns/spree/api/v3/current_password_confirmation.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/error_handler.rb](spree/api/app/controllers/concerns/spree/api/v3/error_handler.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/jwt_authentication.rb](spree/api/app/controllers/concerns/spree/api/v3/jwt_authentication.rb)
- [spree/api/app/controllers/spree/api/v3/admin/customers_controller.rb](spree/api/app/controllers/spree/api/v3/admin/customers_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/customers_controller.rb](spree/api/app/controllers/spree/api/v3/store/customers_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/newsletter_subscribers_controller.rb](spree/api/app/controllers/spree/api/v3/store/newsletter_subscribers_controller.rb)
- [spree/api/lib/spree/api/testing_support/v3/base.rb](spree/api/lib/spree/api/testing_support/v3/base.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/customers/addresses_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/customers/addresses_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/customers_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/customers_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/seller/invitation_acceptances_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/seller/invitation_acceptances_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/customer/addresses_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/customer/addresses_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/customers_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/customers_controller_spec.rb)
- [spree/core/app/models/concerns/spree/account_lockout.rb](spree/core/app/models/concerns/spree/account_lockout.rb)
- [spree/core/app/models/concerns/spree/admin_user_methods.rb](spree/core/app/models/concerns/spree/admin_user_methods.rb)
- [spree/core/app/models/concerns/spree/customer_methods.rb](spree/core/app/models/concerns/spree/customer_methods.rb)
- [spree/core/app/models/concerns/spree/multi_searchable.rb](spree/core/app/models/concerns/spree/multi_searchable.rb)
- [spree/core/app/models/concerns/spree/password_policy.rb](spree/core/app/models/concerns/spree/password_policy.rb)
- [spree/core/app/models/concerns/spree/purchase/addresses.rb](spree/core/app/models/concerns/spree/purchase/addresses.rb)
- [spree/core/app/models/concerns/spree/purchase/channel.rb](spree/core/app/models/concerns/spree/purchase/channel.rb)
- [spree/core/app/models/concerns/spree/purchase/currency.rb](spree/core/app/models/concerns/spree/purchase/currency.rb)
- [spree/core/app/models/concerns/spree/purchase/locale.rb](spree/core/app/models/concerns/spree/purchase/locale.rb)
- [spree/core/app/models/concerns/spree/purchase/market.rb](spree/core/app/models/concerns/spree/purchase/market.rb)
- [spree/core/app/models/concerns/spree/searchable.rb](spree/core/app/models/concerns/spree/searchable.rb)
- [spree/core/app/models/concerns/spree/user_address.rb](spree/core/app/models/concerns/spree/user_address.rb)
- [spree/core/app/models/concerns/spree/user_methods.rb](spree/core/app/models/concerns/spree/user_methods.rb)
- [spree/core/app/models/spree/address.rb](spree/core/app/models/spree/address.rb)
- [spree/core/app/models/spree/admin_user.rb](spree/core/app/models/spree/admin_user.rb)
- [spree/core/app/models/spree/authentication/lockout.rb](spree/core/app/models/spree/authentication/lockout.rb)
- [spree/core/app/models/spree/authentication/strategies/email_password_strategy.rb](spree/core/app/models/spree/authentication/strategies/email_password_strategy.rb)
- [spree/core/app/models/spree/base.rb](spree/core/app/models/spree/base.rb)
- [spree/core/app/models/spree/customer.rb](spree/core/app/models/spree/customer.rb)
- [spree/core/app/services/spree/addresses/create.rb](spree/core/app/services/spree/addresses/create.rb)
- [spree/core/app/services/spree/addresses/update.rb](spree/core/app/services/spree/addresses/update.rb)
- [spree/core/app/services/spree/checkout/advance.rb](spree/core/app/services/spree/checkout/advance.rb)
- [spree/core/app/services/spree/orders/create_from_cart.rb](spree/core/app/services/spree/orders/create_from_cart.rb)
- [spree/core/app/services/spree/orders/remove_line_item.rb](spree/core/app/services/spree/orders/remove_line_item.rb)
- [spree/core/app/validators/spree/password_length_validator.rb](spree/core/app/validators/spree/password_length_validator.rb)
- [spree/core/db/migrate/20260728000000_create_spree_customers_and_admin_users.rb](spree/core/db/migrate/20260728000000_create_spree_customers_and_admin_users.rb)
- [spree/core/lib/generators/spree/authentication/dummy/templates/create_spree_admin_users.rb.tt](spree/core/lib/generators/spree/authentication/dummy/templates/create_spree_admin_users.rb.tt)
- [spree/core/lib/spree/testing_support/common_rake.rb](spree/core/lib/spree/testing_support/common_rake.rb)
- [spree/core/lib/spree/testing_support/factories/address_factory.rb](spree/core/lib/spree/testing_support/factories/address_factory.rb)
- [spree/core/lib/spree/testing_support/factories/refund_factory.rb](spree/core/lib/spree/testing_support/factories/refund_factory.rb)
- [spree/core/lib/spree/testing_support/factories/user_factory.rb](spree/core/lib/spree/testing_support/factories/user_factory.rb)
- [spree/core/spec/models/concerns/spree/password_policy_spec.rb](spree/core/spec/models/concerns/spree/password_policy_spec.rb)
- [spree/core/spec/models/concerns/spree/purchase/addresses_spec.rb](spree/core/spec/models/concerns/spree/purchase/addresses_spec.rb)
- [spree/core/spec/models/spree/address_spec.rb](spree/core/spec/models/spree/address_spec.rb)
- [spree/core/spec/models/spree/admin_user_spec.rb](spree/core/spec/models/spree/admin_user_spec.rb)
- [spree/core/spec/models/spree/authentication/strategies/email_password_strategy_spec.rb](spree/core/spec/models/spree/authentication/strategies/email_password_strategy_spec.rb)
- [spree/core/spec/models/spree/base_spec.rb](spree/core/spec/models/spree/base_spec.rb)
- [spree/core/spec/models/spree/concerns/admin_user_methods_spec.rb](spree/core/spec/models/spree/concerns/admin_user_methods_spec.rb)
- [spree/core/spec/models/spree/concerns/user_methods_spec.rb](spree/core/spec/models/spree/concerns/user_methods_spec.rb)
- [spree/core/spec/models/spree/customer_spec.rb](spree/core/spec/models/spree/customer_spec.rb)
- [spree/core/spec/models/spree/customer_standing_scope_spec.rb](spree/core/spec/models/spree/customer_standing_scope_spec.rb)
- [spree/core/spec/models/spree/promotion/rules/one_use_per_user_spec.rb](spree/core/spec/models/spree/promotion/rules/one_use_per_user_spec.rb)
- [spree/core/spec/models/spree/user_spec.rb](spree/core/spec/models/spree/user_spec.rb)
- [spree/core/spec/services/spree/addresses/update_spec.rb](spree/core/spec/services/spree/addresses/update_spec.rb)
- [spree/core/spec/services/spree/orders/create_spec.rb](spree/core/spec/services/spree/orders/create_spec.rb)
- [spree/core/spec/support/password_validators.rb](spree/core/spec/support/password_validators.rb)
- [spree/core/spec/support/shared_examples/account_lockout.rb](spree/core/spec/support/shared_examples/account_lockout.rb)

</details>



This section provides comprehensive technical documentation on how Spree Commerce manages customer accounts, administrative staff users, authentication, account security, address books, address services, and store credits. It covers both the data domain models in `spree_core` and the API controllers in `spree_api`.

---

## 1. Customer Models: Spree::Customer, Spree::AdminUser, and Legacy Spree::User

Spree 6.0 clearly separates the commerce customer domain from administrative staff users. The platform defines configurable class names via `Spree.customer_class` and `Spree.admin_user_class`, allowing host applications to map these to custom database tables or models.

* **`Spree::Customer`**: Represents storefront buyers. Prefixed IDs use the `cus_` prefix (`has_prefix_id :cust`) [spree/core/app/models/concerns/spree/customer_methods.rb:18-18](). It aggregates customer orders, open carts, store credits, wishlists, digital downloads, tax identifiers, and company memberships.
* **`Spree::AdminUser`**: Represents internal operators, merchants, and staff members. Prefixed IDs use the `adm` prefix (`has_prefix_id :adm`) [spree/core/app/models/concerns/spree/admin_user_methods.rb:12-12](). It acts as an actor for administrative actions (canceling orders, issuing refunds, creating store credits) and manages staff roles.
* **Legacy `Spree::User`**: In older Spree versions, a single `Spree::User` model handled both storefront shoppers and backoffice operators. Spree 6.0 migrates this data via database migrations [spree/core/db/migrate/20260728000000_create_spree_customers_and_admin_users.rb](), establishing distinct classes while maintaining backward-compatible configuration hooks.

```mermaid
classDiagram
    class SpreeCustomer {
        +string email
        +string first_name
        +string last_name
        +boolean accepts_email_marketing
        +has_many orders
        +has_many carts
        +has_many store_credits
        +has_many wishlists
        +has_many digital_links
    }

    class SpreeAdminUser {
        +string email
        +string first_name
        +string last_name
        +has_many canceled_orders
        +has_many approved_orders
        +has_many exports
    }

    class SpreeAddress {
        +string first_name
        +string last_name
        +string address1
        +string postal_code
        +string country_code
        +belongs_to owner
    }

    SpreeCustomer "1" -- "*" SpreeAddress : "owner (polymorphic)"
    SpreeAdminUser "1" -- "*" SpreeAddress : "optional owner"
```

Sources: [spree/core/app/models/concerns/spree/customer_methods.rb:18-106](), [spree/core/app/models/concerns/spree/admin_user_methods.rb:12-63](), [spree/core/app/models/spree/address.rb:80-80](), [spree/core/db/migrate/20260728000000_create_spree_customers_and_admin_users.rb]()

---

## 2. Customer Methods and Concerns

The core business logic for customers is encapsulated in `Spree::CustomerMethods` [spree/core/app/models/concerns/spree/customer_methods.rb:2-16](). This concern is included into `Spree::Customer` and bundles multiple architectural modules:

* **Identity & Serialization**: Integrates `Spree::PrefixedId`, `Spree::SignedIdAttachments`, and `Spree::HasCustomFields` [spree/core/app/models/concerns/spree/customer_methods.rb:5-7]().
* **Token Generation**: Uses Rails 7.1+ signed tokens via `generates_token_for :password_reset`, expiring based on `Spree::Config.customer_password_reset_expires_in` [spree/core/app/models/concerns/spree/customer_methods.rb:32-38]().
* **Metadata & Marketing**: Implements consolidated `metadata` JSON attributes, GDPR email marketing consent tracking (`acts_as_taggable_on :tags`), and rich text internal notes (`has_spree_rich_text :internal_note`) [spree/core/app/models/concerns/spree/customer_methods.rb:22-58]().
* **Customer Associations**:
  * `has_many :orders` and `has_many :completed_orders` [spree/core/app/models/concerns/spree/customer_methods.rb:69-78]()
  * `has_many :carts` (scoped to incomplete carts) [spree/core/app/models/concerns/spree/customer_methods.rb:77-77]()
  * `has_many :store_credits` [spree/core/app/models/concerns/spree/customer_methods.rb:79-79]()
  * `has_many :digital_links` (through completed order line items) [spree/core/app/models/concerns/spree/customer_methods.rb:80-83]()
  * `has_many :company_memberships` and `has_many :companies` [spree/core/app/models/concerns/spree/customer_methods.rb:102-104]()

Sources: [spree/core/app/models/concerns/spree/customer_methods.rb:2-126]()

---

## 3. Account Lockout, Authentication Strategies, and Token Management

Spree's authentication infrastructure handles secure API access and brute-force protection across storefront and admin boundaries.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant AuthCtrl as "Spree::Api::V3::Store::CustomersController"
    participant Strategy as "Spree::Authentication::Strategies::EmailPasswordStrategy"
    participant Lockout as "Spree::Authentication::Lockout"
    participant Token as "Spree::RefreshToken"

    Client->>AuthCtrl: POST /api/v3/store/auth/login (email, password)
    AuthCtrl->>Strategy: authenticate(email, password)
    Strategy->>Lockout: check_lockout!(customer)
    alt Account Locked
        Lockout-->>AuthCtrl: AccountLockedError
        AuthCtrl-->>Client: 423 Locked (account_locked)
    else Authentication Successful
        Strategy-->>AuthCtrl: customer record
        AuthCtrl->>Token: create_for(customer, audience)
        Token-->>AuthCtrl: refresh_token
        AuthCtrl-->>Client: 201 Created (JWT token + refresh_token)
    end
```

Sources: [spree/core/app/models/spree/authentication/strategies/email_password_strategy.rb](), [spree/core/app/models/spree/authentication/lockout.rb](), [spree/api/app/controllers/spree/api/v3/store/customers_controller.rb:61-75]()

* **Authentication Strategies**: Pluggable strategies such as `Spree::Authentication::Strategies::EmailPasswordStrategy` validate credentials against salted password digests.
* **Account Lockout**: `Spree::Authentication::Lockout` tracks failed login attempts and temporarily locks accounts to mitigate credential stuffing attacks.
* **Refresh Tokens**: `Spree::RefreshToken` manages long-lived refresh tokens tied to client metadata (IP address, user agent) enabling token rotation and revocation on logout or password change [spree/api/app/controllers/spree/api/v3/store/customers_controller.rb:63-70]().

Sources: [spree/core/app/models/spree/authentication/strategies/email_password_strategy.rb](), [spree/core/app/models/spree/authentication/lockout.rb](), [spree/api/app/controllers/spree/api/v3/store/customers_controller.rb:61-94]()

---

## 4. Addresses and Address Services

The `Spree::Address` model (`spree/core/app/models/spree/address.rb`) manages physical location data for customers, company nodes, and order billing/shipping snapshots.

### Address Attributes and Normalization
* **Prefixed IDs**: Uses `has_prefix_id :addr` [spree/core/app/models/spree/address.rb:3-3]().
* **Polymorphic Ownership**: Belongs to an `owner` (polymorphic: `Spree::Customer`, `Spree::Company`, etc.) [spree/core/app/models/spree/address.rb:80-80](). Orders and carts copy addresses as immutable snapshots rather than maintaining direct ownership links [spree/core/app/models/spree/address.rb:78-79]().
* **Postal Code Normalization**: `Spree::Address.normalize_postal_code(value)` strips spaces and dashes and upcases postal codes for reliable delivery-zone matching [spree/core/app/models/spree/address.rb:128-134]().
* **Geocoding**: After commit, addresses trigger asynchronous background geocoding via `Spree::Addresses::GeocodeAddressJob` [spree/core/app/models/spree/address.rb:94-94]().

### Address Services
Services under `Spree::Addresses` (such as `Spree::Addresses::Create` and `Spree::Addresses::Update`) handle business logic for validating, persisting, and assigning default billing or shipping flags within a customer's address book.

Sources: [spree/core/app/models/spree/address.rb:1-145](), [spree/core/app/services/spree/addresses/create.rb](), [spree/core/app/services/spree/addresses/update.rb]()

---

## 5. Store Credits

`Spree::StoreCredit` represents monetary value stored on a customer's account, which can be applied toward order totals during checkout.

* **Associations**: Belongs to `customer` (`has_many :store_credits, foreign_key: :customer_id, class_name: 'Spree::StoreCredit', dependent: :destroy`) [spree/core/app/models/concerns/spree/customer_methods.rb:79-79]() and can be created by administrative staff via `Spree::AdminUser` associations [spree/core/app/models/concerns/spree/admin_user_methods.rb:60-60]().
* **Ledger Mechanics**: Store credits track original amounts, authorized amounts, used amounts, currency, and validity periods, ensuring precise accounting and prevention of double-spending.

Sources: [spree/core/app/models/concerns/spree/customer_methods.rb:79-79](), [spree/core/app/models/concerns/spree/admin_user_methods.rb:60-60]()

---

## 6. Customer Admin and Store API Endpoints

Spree exposes customer management through robust v3 API controllers for both administrative operators and storefront users.

### Storefront API Endpoints (`Spree::Api::V3::Store::CustomersController`)
* `POST /api/v3/store/customers`: Registers a new customer through `Spree.customer_create_workflow`, returning a JWT token, refresh token, and serialized user object [spree/api/app/controllers/spree/api/v3/store/customers_controller.rb:42-75](). Rate-limited via `Spree::Api::Config[:rate_limit_register]` [spree/api/app/controllers/spree/api/v3/store/customers_controller.rb:9-10]().
* `GET /api/v3/store/customer`: Returns the authenticated customer profile with preloaded default billing and shipping addresses [spree/api/app/controllers/spree/api/v3/store/customers_controller.rb:77-81]().
* `PATCH /api/v3/store/customer`: Updates profile attributes. Sensitive updates (email or password changes) require current password confirmation via `Spree::Api::V3::CurrentPasswordConfirmation` [spree/api/app/controllers/spree/api/v3/store/customers_controller.rb:6-85]().

### Admin API Endpoints (`Spree::Api::V3::Admin::CustomersController`)
* `GET /api/v3/admin/customers`: Lists customers with Ransack filtering and pagination [spree/api/spec/controllers/spree/api/v3/admin/customers_controller_spec.rb:12-37]().
* `POST /api/v3/admin/customers`: Creates a customer record (without requiring an initial password; the customer claims the account later via password reset) [spree/api/app/controllers/spree/api/v3/admin/customers_controller.rb:55-67]().
* `POST /api/v3/admin/customers/:id/anonymize`: Triggers `Spree.customer_anonymize_workflow` to scrub PII for GDPR compliance while retaining financial order records [spree/api/app/controllers/spree/api/v3/admin/customers_controller.rb:105-134]().
* `GET /api/v3/admin/customers/:id/export`: Exports customer data JSON for answering Subject Access Requests (SAR) [spree/api/app/controllers/spree/api/v3/admin/customers_controller.rb:136-148]().

### Error Handling
Both controllers integrate `Spree::Api::V3::ErrorHandler`, mapping validation rejections, authentication failures, and tax/gateway errors into standardized Stripe-style error structures [spree/api/app/controllers/concerns/spree/api/v3/error_handler.rb:7-141]().

Sources: [spree/api/app/controllers/spree/api/v3/store/customers_controller.rb:1-140](), [spree/api/app/controllers/spree/api/v3/admin/customers_controller.rb:1-148](), [spree/api/app/controllers/concerns/spree/api/v3/error_handler.rb:7-141]()

---

# Page: Model Preferences and Typed Configuration

# Model Preferences and Typed Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/admin-api/monetary-amounts.mdx](docs/api-reference/admin-api/monetary-amounts.mdx)
- [docs/developer/customization/model-preferences.mdx](docs/developer/customization/model-preferences.mdx)
- [docs/developer/deployment/usage-data.mdx](docs/developer/deployment/usage-data.mdx)
- [docs/plans/5.5-client-side-money-normalization.md](docs/plans/5.5-client-side-money-normalization.md)
- [docs/plans/6.0-money-correctness.md](docs/plans/6.0-money-correctness.md)
- [docs/plans/6.0-typed-preferences.md](docs/plans/6.0-typed-preferences.md)
- [packages/admin-sdk/examples/updates/get.ts](packages/admin-sdk/examples/updates/get.ts)
- [packages/admin-sdk/src/types/generated/UpdateStatus.ts](packages/admin-sdk/src/types/generated/UpdateStatus.ts)
- [packages/dashboard-core/src/components/preferences-form.tsx](packages/dashboard-core/src/components/preferences-form.tsx)
- [spree/api/app/controllers/concerns/spree/api/v3/admin/subclassed_resource.rb](spree/api/app/controllers/concerns/spree/api/v3/admin/subclassed_resource.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/strict_money_params.rb](spree/api/app/controllers/concerns/spree/api/v3/strict_money_params.rb)
- [spree/api/app/controllers/spree/api/v3/admin/delivery_methods_controller.rb](spree/api/app/controllers/spree/api/v3/admin/delivery_methods_controller.rb)
- [spree/api/app/controllers/spree/api/v3/seller/delivery_methods_controller.rb](spree/api/app/controllers/spree/api/v3/seller/delivery_methods_controller.rb)
- [spree/api/lib/spree/api/openapi/schema_helper.rb](spree/api/lib/spree/api/openapi/schema_helper.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/delivery_methods_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/delivery_methods_controller_spec.rb)
- [spree/core/app/helpers/spree/images_helper.rb](spree/core/app/helpers/spree/images_helper.rb)
- [spree/core/app/models/concerns/spree/calculated_adjustments.rb](spree/core/app/models/concerns/spree/calculated_adjustments.rb)
- [spree/core/app/models/concerns/spree/preference_schema.rb](spree/core/app/models/concerns/spree/preference_schema.rb)
- [spree/core/app/models/concerns/spree/preference_schema/json_schema.rb](spree/core/app/models/concerns/spree/preference_schema/json_schema.rb)
- [spree/core/app/models/concerns/spree/typed_associations.rb](spree/core/app/models/concerns/spree/typed_associations.rb)
- [spree/core/app/services/spree/update_check.rb](spree/core/app/services/spree/update_check.rb)
- [spree/core/lib/spree/core/configuration.rb](spree/core/lib/spree/core/configuration.rb)
- [spree/core/lib/spree/core/preferences/masking.rb](spree/core/lib/spree/core/preferences/masking.rb)
- [spree/core/lib/spree/core/preferences/preferable.rb](spree/core/lib/spree/core/preferences/preferable.rb)
- [spree/core/lib/spree/core/preferences/preferable_class_methods.rb](spree/core/lib/spree/core/preferences/preferable_class_methods.rb)
- [spree/core/spec/helpers/images_helper_spec.rb](spree/core/spec/helpers/images_helper_spec.rb)
- [spree/core/spec/models/spree/preference_schema/json_schema_spec.rb](spree/core/spec/models/spree/preference_schema/json_schema_spec.rb)
- [spree/core/spec/models/spree/preferences/masking_spec.rb](spree/core/spec/models/spree/preferences/masking_spec.rb)
- [spree/core/spec/models/spree/preferences/preferable_spec.rb](spree/core/spec/models/spree/preferences/preferable_spec.rb)
- [spree/core/spec/services/spree/update_check_spec.rb](spree/core/spec/services/spree/update_check_spec.rb)

</details>



### Purpose and Scope
This page details Spree Commerce's configuration and preference architecture. It explains how models, calculators, payment methods, and promotion rules store and validate dynamic settings using the `Preferable` module (`Spree::Preferences::Preferable`), how preference declarations are compiled into runtime JSON Schemas (`Spree::PreferenceSchema`), how sensitive secrets are protected via masking (`Spree::Preferences::Masking`), and how polymorphic calculations and typed associations are bound to domain models (`Spree::CalculatedAdjustments` and `Spree::TypedAssociations`).

---

## 1. The Preferable System and Data Flow

The `Preferable` system provides typed model preferences stored within a single JSON/JSONB database column named `preferences` (or `secret_preferences` for encrypted credentials). Any model inheriting from `Spree::Base` can include or consume preference definitions, which automatically configure dynamic readers, writers, and default value handlers.

When a preference is declared, Spree enforces type casting upon assignment and restoration. For instance, decimal and money types are coerced to `BigDecimal`, and datetimes are parsed via ActiveSupport.

```mermaid
graph TD
  A["Client Request / Assignment"] --> B["Spree::Preferences::Preferable"]
  B --> C["ActiveModel::Type / Cast logic"]
  C --> D["preferences JSON Column (Spree::Metadata::HashSerializer)"]
  D --> E["Database Persistence"]
  
  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
```

Sources: `spree/core/lib/spree/core/preferences/preferable.rb:1-31` [spree/core/spec/models/spree/preferences/preferable_spec.rb:1-25]()

---

## 2. Typed Preference Schemas and JSON Schema Generation

To support headless UI rendering and strict API contract validation, Spree compiles preference declarations into formal JSON Schemas. The `Spree::PreferenceSchema` concern [spree/core/app/models/concerns/spree/preference_schema.rb:1-15]() adds class-level introspection helpers that inspect `preference` declarations and generate schema payloads consumed by admin endpoints (e.g., `/api/v3/admin/delivery_methods/calculators`) [spree/api/app/controllers/spree/api/v3/admin/delivery_methods_controller.rb:90-105]().

```mermaid
graph TD
  A["Preference Declarations (preference :amount, :decimal)"] --> B["Spree::PreferenceSchema"]
  B --> C["Spree::PreferenceSchema::JsonSchema"]
  C --> D["JSON Schema Definition"]
  D --> E["JSONSchemer Validation / Admin UI Render"]

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
```

Validation occurs via the `json_schemer` gem against incoming payloads, rejecting malformed types, unknown keys, or violations of declared enumerations (`choices:`).

Sources: `spree/core/app/models/concerns/spree/preference_schema.rb:30-89` [spree/api/app/controllers/spree/api/v3/admin/delivery_methods_controller.rb:90-105]()

---

## 3. Preference Masking of Secrets

Sensitive configuration properties—such as API tokens, private keys, or passwords—are designated with the `:password` preference type. The system guarantees that plaintext secrets never leak across the API boundary.

* **Serialization**: `Spree::Preferences::Masking.serialize` intercepts outgoing records and masks password-typed values (e.g., `"••••1234"`).
* **Round-trip Preservation**: If an API client returns the masked string during an update operation, the backend retains the previously stored secret. Sending `null` or an empty value clears it, while any distinct plaintext string replaces it.

Sources: `spree/core/app/models/concerns/spree/preference_schema.rb:32-41` [docs/plans/6.0-typed-preferences.md:41-41]()

---

## 4. Calculated Adjustments

Domain models that require pluggable pricing logic (such as delivery methods, promotion actions, and tax lines) mix in `Spree::CalculatedAdjustments`. This concern establishes a polymorphic `has_one :calculator` association and exposes methods to safely map API calculators and their underlying preferences.

```mermaid
graph TD
  A["API Payload (calculator: { type, preferences })"] --> B["Spree::CalculatedAdjustments#assign_calculator_attributes"]
  B --> C["Registry Resolution (registered_calculator_class)"]
  C --> D["Instantiate Calculator Subclass (Spree::Calculator)"]
  D --> E["Assign Typed Preferences"]
  E --> F["Attach to Calculable Model"]

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
```

To prevent arbitrary constant injection vulnerabilities, calculators are strictly resolved against registered subclasses via safe API type shorthands (e.g., `'flat_rate'`).

Sources: `spree/core/app/models/concerns/spree/calculated_adjustments.rb:1-71` [spree/api/app/controllers/spree/api/v3/admin/delivery_methods_controller.rb:48-52]()

---

## 5. Typed Associations

Beyond basic primitive preferences, Spree configuration supports typed associations (such as `of: :id` declarations pointing to specific Spree models under designated scopes). These declarations automatically validate foreign key references against tenant store boundaries and map prefixed IDs (e.g., `ch_...`, `dz_...`) transparently without manual parsing hooks.

Sources: `docs/developer/customization/model-preferences.mdx:46-71` [docs/plans/6.0-typed-preferences.md:12-18]()

---

## 6. API Exposure and Client Integration

Exposing preferences cleanly to API clients requires alignment across three architectural layers:

1. **Model Layer**: The model declares preferences using the standard DSL and exposes plain attribute aliases via `exposes_preferences`.
2. **Serializer Layer**: Serializers incorporate preference attributes using `preference_attributes` to emit structured property metadata.
3. **Frontend Integration**: The React admin dashboard consumes these schemas dynamically through packages like `@spree/dashboard-core` and renders configuration inputs via `<PreferencesForm>`.

```mermaid
graph TD
  A["Spree::Base Model (preference definitions)"] --> B["Spree::Api::V3 BaseSerializer (preference_attributes)"]
  B --> C["OpenAPI / Typed SDK Generation"]
  C --> D["@spree/dashboard-core (PreferencesForm)"]

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
```

Sources: `docs/developer/customization/model-preferences.mdx:98-149` [packages/dashboard-core/src/components/preferences-form.tsx:31-105]()

---

# Page: Admin Dashboard

# Admin Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/dashboard-getting-started-widget.md](.changeset/dashboard-getting-started-widget.md)
- [docs/developer/dashboard/concepts.mdx](docs/developer/dashboard/concepts.mdx)
- [docs/developer/dashboard/customization/backend.mdx](docs/developer/dashboard/customization/backend.mdx)
- [docs/developer/dashboard/customization/navigation.mdx](docs/developer/dashboard/customization/navigation.mdx)
- [docs/developer/dashboard/customization/quickstart.mdx](docs/developer/dashboard/customization/quickstart.mdx)
- [docs/developer/dashboard/customization/routes.mdx](docs/developer/dashboard/customization/routes.mdx)
- [docs/developer/dashboard/overview.mdx](docs/developer/dashboard/overview.mdx)
- [docs/developer/dashboard/plugins/distributing.mdx](docs/developer/dashboard/plugins/distributing.mdx)
- [docs/developer/dashboard/plugins/publishing.mdx](docs/developer/dashboard/plugins/publishing.mdx)
- [docs/developer/dashboard/public-api.mdx](docs/developer/dashboard/public-api.mdx)
- [docs/developer/dashboard/recipes/attribute-end-to-end.mdx](docs/developer/dashboard/recipes/attribute-end-to-end.mdx)
- [docs/developer/dashboard/recipes/custom-form-field.mdx](docs/developer/dashboard/recipes/custom-form-field.mdx)
- [docs/developer/dashboard/recipes/page-action-button.mdx](docs/developer/dashboard/recipes/page-action-button.mdx)
- [docs/developer/dashboard/recipes/sidebar-widget.mdx](docs/developer/dashboard/recipes/sidebar-widget.mdx)
- [docs/developer/dashboard/slots-catalog.mdx](docs/developer/dashboard/slots-catalog.mdx)
- [packages/dashboard-core/src/components/app-shell.tsx](packages/dashboard-core/src/components/app-shell.tsx)
- [packages/dashboard-core/src/components/app-sidebar.tsx](packages/dashboard-core/src/components/app-sidebar.tsx)
- [packages/dashboard-core/src/components/nav-main.tsx](packages/dashboard-core/src/components/nav-main.tsx)
- [packages/dashboard-core/src/lib/nav-registry.ts](packages/dashboard-core/src/lib/nav-registry.ts)
- [packages/dashboard-core/src/lib/route-registry.ts](packages/dashboard-core/src/lib/route-registry.ts)
- [packages/dashboard-core/src/plugin.ts](packages/dashboard-core/src/plugin.ts)
- [packages/dashboard-core/tests/plugin-nav.test.ts](packages/dashboard-core/tests/plugin-nav.test.ts)
- [packages/dashboard-core/tests/route-registry.test.ts](packages/dashboard-core/tests/route-registry.test.ts)
- [packages/dashboard-ui/src/spree/step-icon.tsx](packages/dashboard-ui/src/spree/step-icon.tsx)
- [packages/dashboard-ui/src/ui/field.tsx](packages/dashboard-ui/src/ui/field.tsx)
- [packages/dashboard/e2e/getting-started.spec.ts](packages/dashboard/e2e/getting-started.spec.ts)
- [packages/dashboard/e2e/profile.spec.ts](packages/dashboard/e2e/profile.spec.ts)
- [packages/dashboard/src/components/spree/getting-started-widget.tsx](packages/dashboard/src/components/spree/getting-started-widget.tsx)
- [packages/dashboard/src/components/spree/setup-tasks/types.ts](packages/dashboard/src/components/spree/setup-tasks/types.ts)
- [packages/dashboard/src/components/spree/storefront-connect-sheet.tsx](packages/dashboard/src/components/spree/storefront-connect-sheet.tsx)
- [packages/dashboard/src/nav/default.ts](packages/dashboard/src/nav/default.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId.tsx](packages/dashboard/src/routes/_authenticated/$storeId.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/$.tsx](packages/dashboard/src/routes/_authenticated/$storeId/$.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/getting-started.tsx](packages/dashboard/src/routes/_authenticated/$storeId/getting-started.tsx)
- [packages/seller-dashboard/src/pages/onboarding.tsx](packages/seller-dashboard/src/pages/onboarding.tsx)

</details>



The Admin Dashboard is a React single-page application (SPA) communicating with the Spree Admin API [docs/developer/dashboard/overview.mdx:7](). Built on modern frontend architecture, it utilizes **Vite**, **TanStack Router**, **TanStack Query**, and **Tailwind CSS v4**, replacing legacy Rails-based admin views with a type-safe, component-driven framework [docs/developer/dashboard/overview.mdx:7-21]().

## Package Ecosystem and Layout

The dashboard is structured into three primary npm packages, alongside starter applications and plugin structures [docs/developer/dashboard/overview.mdx:22-35]().

| Package | Purpose & Contents | Primary Consumption |
| :--- | :--- | :--- |
| `@spree/dashboard-ui` | Design system: shadcn-style primitives, headless composed components, design tokens [docs/developer/dashboard/overview.mdx:28](). | Building custom UI and primitives [docs/developer/dashboard/overview.mdx:28](). |
| `@spree/dashboard-core` | Framework layer: navigation, route, slot, and settings registries, providers (`AuthProvider`, `PermissionProvider`, `StoreProvider`), admin SDK client, and mutation hooks [docs/developer/dashboard/overview.mdx:29](). | Extending the admin dashboard and writing plugins [docs/developer/dashboard/overview.mdx:29](). |
| `@spree/dashboard` | Deployable SPA container: built-in routes, resource hooks, schemas, locale bundles, and application shell [docs/developer/dashboard/overview.mdx:30](). | Deploying or restyling the main admin interface [docs/developer/dashboard/overview.mdx:30](). |

Starters and host applications integrate the dashboard by importing `<Dashboard />` from `@spree/dashboard` or scaffolding via the Spree CLI [docs/developer/dashboard/overview.mdx:40-45]().

### Dashboard Architecture Diagram

```mermaid
graph TB
    subgraph "Browser Runtime"
        Browser["Browser"] --> SPA["DashboardSPA<br/>@spree/dashboard"]
    end

    subgraph "Application Packages"
        SPA --> Core["DashboardCore<br/>@spree/dashboard-core"]
        Core --> UI["DashboardUI<br/>@spree/dashboard-ui"]
    end

    subgraph "Framework Registries & State"
        Core --> NavRegistry["nav<br/>packages/dashboard-core/src/lib/nav-registry.ts"]
        Core --> RouteRegistry["pluginRoutes<br/>packages/dashboard-core/src/lib/route-registry.ts"]
        Core --> SlotRegistry["registerSlot<br/>packages/dashboard-core/src/lib/slot-registry.ts"]
        Core --> TableRegistry["tables<br/>packages/dashboard-core/src/lib/table-registry.ts"]
    end

    subgraph "Backend API"
        Core --> AdminSDK["adminClient<br/>@spree/admin-sdk"]
        AdminSDK --> AdminAPI["Spree Admin API<br/>/api/v3/admin"]
    end
```
Sources: [docs/developer/dashboard/overview.mdx:22-35](), [packages/dashboard-core/src/plugin.ts:34-48](), [docs/developer/dashboard/public-api.mdx:122-128]()

## Customization and Plugin Architecture

Customizations and extensions are managed through module singletons and the declarative `defineDashboardPlugin` API [packages/dashboard-core/src/plugin.ts:3-6,147-156](). Developers can modify the dashboard either by in-app registration [docs/developer/dashboard/overview.mdx:51-67]() or by publishing redistributable npm plugins [docs/developer/dashboard/overview.mdx:70-87]().

### Plugin Extension Workflow Diagram

```mermaid
graph LR
    Plugin["Plugin Entry Module"] --> Define["defineDashboardPlugin"]
    Define --> NavMutations["nav.add / addChildren"]
    Define --> RouteReg["pluginRoutes / file routes"]
    Define --> SlotReg["registerSlot"]
    Define --> TableMut["tables (add/remove/update)"]
    
    NavMutations --> AppShell["AppSidebar / AppShell"]
    RouteReg --> Router["TanStack Router Tree"]
    SlotReg --> SlotComponent["Slot Injection Points"]
    TableMut --> ResourceTable["ResourceTable Render Layer"]
```
Sources: [docs/developer/dashboard/overview.mdx:51-87](), [packages/dashboard-core/src/plugin.ts:50-145]()

## Seller Panel Overview

In addition to the administrator dashboard, the system provides a specialized **seller-dashboard** application [docs/developer/dashboard/slots-catalog.mdx:40]() powered by `@spree/seller-sdk` [packages/seller-dashboard/src/pages/onboarding.tsx:37](). The seller panel provides onboarding requirement checklists [packages/seller-dashboard/src/pages/onboarding.tsx:47-58](), product management, order and fulfillment tracking, delivery methods, team memberships, and profile administration.

## Child Pages

For detailed documentation on specific dashboard subsystems, refer to the following child pages:
- [Dashboard Architecture and Routing](#4.1) — TanStack Router route tree, Vite plugin and route discovery, navigation registries, app shell, API-client setup, and i18n dictionaries.
- [Product and Catalog Admin Screens](#4.2) — Product/variant forms, bulk editors, media library, categories, collections, and custom field editing.
- [Order, Fulfillment and Customer Admin Screens](#4.3) — Order detail views, fulfillments, returns, claims, payment/line-item dialogs, and customer store credits.
- [UI Components, Tables and Filters](#4.4) — `@spree/dashboard-ui` primitives, data grid, table toolbar, and generated filter types.
- [Dashboard Plugins and Customization](#4.5) — Plugin API, slots catalog, form field recipes, plugin scaffolding, and distribution.
- [Seller Panel](#4.6) — Seller onboarding, product and order management, profile, team pages, and `@spree/seller-sdk`.

---

# Page: Dashboard Architecture and Routing

# Dashboard Architecture and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/dashboard-getting-started-widget.md](.changeset/dashboard-getting-started-widget.md)
- [docs/plans/6.0-seller-product-submission.md](docs/plans/6.0-seller-product-submission.md)
- [packages/dashboard-core/src/api-client.ts](packages/dashboard-core/src/api-client.ts)
- [packages/dashboard-core/src/components/app-shell.tsx](packages/dashboard-core/src/components/app-shell.tsx)
- [packages/dashboard-core/src/components/app-sidebar.tsx](packages/dashboard-core/src/components/app-sidebar.tsx)
- [packages/dashboard-core/src/components/money.tsx](packages/dashboard-core/src/components/money.tsx)
- [packages/dashboard-core/src/components/nav-main.tsx](packages/dashboard-core/src/components/nav-main.tsx)
- [packages/dashboard-core/src/components/tag-combobox.tsx](packages/dashboard-core/src/components/tag-combobox.tsx)
- [packages/dashboard-core/src/hooks/use-money-locale.ts](packages/dashboard-core/src/hooks/use-money-locale.ts)
- [packages/dashboard-core/src/lib/currency-parts.ts](packages/dashboard-core/src/lib/currency-parts.ts)
- [packages/dashboard-core/src/lib/normalize-money.ts](packages/dashboard-core/src/lib/normalize-money.ts)
- [packages/dashboard-core/src/locales/ar.json](packages/dashboard-core/src/locales/ar.json)
- [packages/dashboard-core/src/locales/de.json](packages/dashboard-core/src/locales/de.json)
- [packages/dashboard-core/src/locales/en.json](packages/dashboard-core/src/locales/en.json)
- [packages/dashboard-core/src/locales/es.json](packages/dashboard-core/src/locales/es.json)
- [packages/dashboard-core/src/locales/fr.json](packages/dashboard-core/src/locales/fr.json)
- [packages/dashboard-core/src/locales/pl.json](packages/dashboard-core/src/locales/pl.json)
- [packages/dashboard-core/src/locales/zh-CN.json](packages/dashboard-core/src/locales/zh-CN.json)
- [packages/dashboard-core/src/pages/settings-index.tsx](packages/dashboard-core/src/pages/settings-index.tsx)
- [packages/dashboard-core/src/products/product-bulk-price-editor.tsx](packages/dashboard-core/src/products/product-bulk-price-editor.tsx)
- [packages/dashboard-core/src/products/use-product-form-data.ts](packages/dashboard-core/src/products/use-product-form-data.ts)
- [packages/dashboard-core/src/vite/discover.ts](packages/dashboard-core/src/vite/discover.ts)
- [packages/dashboard-core/tests/discover.test.ts](packages/dashboard-core/tests/discover.test.ts)
- [packages/dashboard-core/vitest.config.ts](packages/dashboard-core/vitest.config.ts)
- [packages/dashboard-starter/src/routeTree.gen.ts](packages/dashboard-starter/src/routeTree.gen.ts)
- [packages/dashboard-ui/src/spree/step-icon.tsx](packages/dashboard-ui/src/spree/step-icon.tsx)
- [packages/dashboard-ui/src/ui/field.tsx](packages/dashboard-ui/src/ui/field.tsx)
- [packages/dashboard/e2e/getting-started.spec.ts](packages/dashboard/e2e/getting-started.spec.ts)
- [packages/dashboard/e2e/profile.spec.ts](packages/dashboard/e2e/profile.spec.ts)
- [packages/dashboard/src/api-client-setup.ts](packages/dashboard/src/api-client-setup.ts)
- [packages/dashboard/src/components/spree/customers/customer-last-order-card.tsx](packages/dashboard/src/components/spree/customers/customer-last-order-card.tsx)
- [packages/dashboard/src/components/spree/getting-started-widget.tsx](packages/dashboard/src/components/spree/getting-started-widget.tsx)
- [packages/dashboard/src/components/spree/setup-tasks/types.ts](packages/dashboard/src/components/spree/setup-tasks/types.ts)
- [packages/dashboard/src/components/spree/storefront-connect-sheet.tsx](packages/dashboard/src/components/spree/storefront-connect-sheet.tsx)
- [packages/dashboard/src/create-router.ts](packages/dashboard/src/create-router.ts)
- [packages/dashboard/src/nav/default.ts](packages/dashboard/src/nav/default.ts)
- [packages/dashboard/src/nav/settings.ts](packages/dashboard/src/nav/settings.ts)
- [packages/dashboard/src/routeTree.gen.ts](packages/dashboard/src/routeTree.gen.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId.tsx](packages/dashboard/src/routes/_authenticated/$storeId.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/getting-started.tsx](packages/dashboard/src/routes/_authenticated/$storeId/getting-started.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/index.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/index.tsx)
- [packages/dashboard/src/vite/index.ts](packages/dashboard/src/vite/index.ts)
- [packages/dashboard/src/vite/route-collisions.test.ts](packages/dashboard/src/vite/route-collisions.test.ts)
- [packages/dashboard/src/vite/route-collisions.ts](packages/dashboard/src/vite/route-collisions.ts)
- [packages/seller-dashboard-starter/src/routeTree.gen.ts](packages/seller-dashboard-starter/src/routeTree.gen.ts)
- [packages/seller-dashboard/src/nav/default.ts](packages/seller-dashboard/src/nav/default.ts)
- [packages/seller-dashboard/src/nav/settings.ts](packages/seller-dashboard/src/nav/settings.ts)
- [packages/seller-dashboard/src/pages/onboarding.tsx](packages/seller-dashboard/src/pages/onboarding.tsx)
- [packages/seller-dashboard/src/routeTree.gen.ts](packages/seller-dashboard/src/routeTree.gen.ts)
- [packages/seller-dashboard/src/routes/_authenticated/$sellerId/settings/index.tsx](packages/seller-dashboard/src/routes/_authenticated/$sellerId/settings/index.tsx)
- [packages/seller-dashboard/src/vite/index.ts](packages/seller-dashboard/src/vite/index.ts)
- [spree/core/lib/spree/core/permission_configuration.rb](spree/core/lib/spree/core/permission_configuration.rb)
- [spree/core/spec/lib/spree/core/permission_configuration_spec.rb](spree/core/spec/lib/spree/core/permission_configuration_spec.rb)

</details>



## Purpose and Scope
This page documents the internal architecture of Spree's React-based administration dashboard (`@spree/dashboard`, `@spree/dashboard-core`, and `@spree/dashboard-ui`). It covers the TanStack Router file-based routing architecture, custom Vite plugins for route discovery and collision detection, runtime navigation registries, app shell components, API client configuration, Ruby-backed permission providers (`Spree::PermissionConfiguration`), and internationalization dictionaries.

---

## 1. TanStack Router Route Tree & Generation
The dashboard leverages TanStack Router for type-safe, file-based routing. Route files are placed inside the directory structure and compiled automatically into a generated route tree artifact (`routeTree.gen.ts`).

*   Root routes and authenticated layout scopes are defined under standard route modules [packages/dashboard/src/routeTree.gen.ts:11-19]().
*   Dynamic path segments, such as store scoping (`$storeId`), are structured to encapsulate multi-tenant administration contexts [packages/dashboard/src/routeTree.gen.ts:18-21]().
*   Sub-resource routes like orders, products, promotions, and settings inherit store-scoped layouts [packages/dashboard/src/routeTree.gen.ts:20-79]().

```mermaid
graph TD
    Root["RootRoute __root.ts"] --> Auth["AuthenticatedLayout _authenticated.ts"]
    Auth --> StoreRoute["StoreScopeRoute $storeId"]
    StoreRoute --> IndexPage["IndexRoute index.tsx"]
    StoreRoute --> OrdersIndex["OrdersIndexRoute orders/index.tsx"]
    StoreRoute --> ProductsIndex["ProductsIndexRoute products/index.tsx"]
    StoreRoute --> SettingsIndex["SettingsIndexRoute settings/index.tsx"]

    sub5["Code Entity Space: TanStack Router Generation"]
    classDef default stroke:#000,fill:none;
```
*Sources:* `packages/dashboard/src/routeTree.gen.ts` [packages/dashboard/src/routeTree.gen.ts:1-79](), `packages/dashboard-starter/src/routeTree.gen.ts` [packages/dashboard-starter/src/routeTree.gen.ts:1-69]()

---

## 2. Vite Plugin, Route Discovery, and Collision Checks
Spree utilizes specialized Vite plugins and discovery mechanisms to aggregate routes from core packages, starter kits, and user-defined dashboard plugins.

*   Route discovery scans registered plugin directories and core packages to merge route trees.
*   Collision checks evaluate overlapping paths to prevent routing ambiguities at build time (`packages/dashboard/src/vite/route-collisions.ts`).

```mermaid
graph TD
    ViteBuild["Vite Build Process packages/dashboard/src/vite/index.ts"] --> Discover["Route Discovery packages/dashboard-core/src/vite/discover.ts"]
    Discover --> CollisionCheck["Collision Detection packages/dashboard/src/vite/route-collisions.ts"]
    CollisionCheck --> GenTree["Generate routeTree.gen.ts"]

    sub6["Code Entity Space: Build & Route Validation"]
    classDef default stroke:#000,fill:none;
```
*Sources:* `packages/dashboard/src/vite/index.ts`, `packages/dashboard-core/src/vite/discover.ts`, `packages/dashboard/src/vite/route-collisions.ts`

---

## 3. Navigation Registries & Sidebars
Dashboard navigation is decoupled from static component trees via mutable runtime registries (`nav` and `settingsNav`) exposed by `@spree/dashboard-core`.

*   Primary navigation groups and items are registered with localization keys (`labelKey`), icons, positions, and permission subjects [packages/dashboard/src/nav/default.ts:19-241]().
*   Settings navigation items are categorized into logical groups such as store configuration, selling parameters, shipping, marketplace management, team RBAC, and developer settings [packages/dashboard/src/nav/settings.ts:37-224]().

```mermaid
graph TD
    DefaultNav["Default Nav Registry packages/dashboard/src/nav/default.ts"] --> AppSidebar["App Sidebar Component packages/dashboard-core/src/components/app-sidebar.tsx"]
    SettingsNav["Settings Nav Registry packages/dashboard/src/nav/settings.ts"] --> SettingsSidebar["Settings Sidebar Component"]
    AppSidebar --> UI["Dashboard UI Primitives @spree/dashboard-ui"]

    sub7["Code Entity Space: Navigation & Sidebar Binding"]
    classDef default stroke:#000,fill:none;
```
*Sources:* `packages/dashboard/src/nav/default.ts` [packages/dashboard/src/nav/default.ts:1-241](), `packages/dashboard/src/nav/settings.ts` [packages/dashboard/src/nav/settings.ts:1-224]()

---

## 4. App Shell and Layout Structure
The dashboard presentation layer wraps authenticated views within an extensible shell layout.
*   `app-shell.tsx` manages global state providers, command palettes, notification toasts, and top-level responsive layout containers.
*   `app-sidebar.tsx` consumes the `nav` registry, applying permission filtering and badge counts dynamically.

*Sources:* `packages/dashboard-core/src/components/app-shell.tsx`, `packages/dashboard-core/src/components/app-sidebar.tsx`

---

## 5. API Client Setup
Communication with the Spree v3 Admin API (`/api/v3/admin`) is standardized through `@spree/sdk` and customized via dashboard-core wrappers.
*   `api-client.ts` initializes the REST and query transport layers, handling authentication cookies/JWT tokens, store scoping headers, and automatic serialization mapping.
*   `api-client-setup.ts` binds environment variables and error interceptors for administrative workflows.

*Sources:* `packages/dashboard-core/src/api-client.ts`, `packages/dashboard/src/api-client-setup.ts`

---

## 6. Permission Providers & RBAC Integration
Authorization in the React dashboard mirrors the backend permission catalog defined in `Spree::PermissionConfiguration`.

*   Scopes are registered with associated CanCanCan resource classes, defining `read_<scope>` and `write_<scope>` capabilities [spree/core/lib/spree/core/permission_configuration.rb:57-67]().
*   The backend evaluates these permissions to grant scopes to staff roles (`Spree::Role#permissions`) and API keys (`Spree::ApiKey#scopes`) [spree/core/lib/spree/core/permission_configuration.rb:1-8]().
*   The dashboard UI uses these permissions to conditionally render navigation items, action buttons, and route boundaries.

```mermaid
graph TD
    RubyConfig["Permission Configuration spree/core/lib/spree/core/permission_configuration.rb"] --> ScopeReg["Register Scope :products, :orders, :settings"]
    ScopeReg --> CanCanCan["CanCanCan Ability Activation activate_key()"]
    CanCanCan --> AdminAPI["Admin API v3 Endpoints"]
    AdminAPI --> ReactDashboard["React Dashboard Permission Enforcement"]

    sub8["Code Entity Space: RBAC & Permission Flow"]
    classDef default stroke:#000,fill:none;
```
*Sources:* `spree/core/lib/spree/core/permission_configuration.rb` [spree/core/lib/spree/core/permission_configuration.rb:1-180](), `spree/core/spec/lib/spree/core/permission_configuration_spec.rb`

---

## 7. i18n Locale Dictionaries
The dashboard features multi-language support driven by JSON locale dictionaries stored in `@spree/dashboard-core`.

*   Supported locales include English (`en.json`) [packages/dashboard-core/src/locales/en.json:1-179](), Arabic (`ar.json`) [packages/dashboard-core/src/locales/ar.json:1-176](), Simplified Chinese (`zh-CN.json`) [packages/dashboard-core/src/locales/zh-CN.json:1-177](), French (`fr.json`) [packages/dashboard-core/src/locales/fr.json:1-161](), German (`de.json`) [packages/dashboard-core/src/locales/de.json:1-162](), Polish (`pl.json`) [packages/dashboard-core/src/locales/pl.json:1-171](), and Spanish (`es.json`) [packages/dashboard-core/src/locales/es.json:1-167]().
*   Dictionaries namespace all administration strings under `admin.*`, covering accessibility attributes, account actions, authentication states, validation messages, and component labels.

*Sources:* `packages/dashboard-core/src/locales/en.json` [packages/dashboard-core/src/locales/en.json:1-179](), `packages/dashboard-core/src/locales/ar.json` [packages/dashboard-core/src/locales/ar.json:1-176](), `packages/dashboard-core/src/locales/zh-CN.json` [packages/dashboard-core/src/locales/zh-CN.json:1-177](), `packages/dashboard-core/src/locales/fr.json` [packages/dashboard-core/src/locales/fr.json:1-161](), `packages/dashboard-core/src/locales/de.json` [packages/dashboard-core/src/locales/de.json:1-162](), `packages/dashboard-core/src/locales/pl.json` [packages/dashboard-core/src/locales/pl.json:1-171](), `packages/dashboard-core/src/locales/es.json` [packages/dashboard-core/src/locales/es.json:1-167]()

---

# Page: Product and Catalog Admin Screens

# Product and Catalog Admin Screens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/custom-fields-open-in-forms.md](.changeset/custom-fields-open-in-forms.md)
- [packages/dashboard-core/src/components/resource-table.tsx](packages/dashboard-core/src/components/resource-table.tsx)
- [packages/dashboard-core/src/components/settings-sidebar.tsx](packages/dashboard-core/src/components/settings-sidebar.tsx)
- [packages/dashboard-core/src/components/store-switcher.tsx](packages/dashboard-core/src/components/store-switcher.tsx)
- [packages/dashboard-core/src/index.ts](packages/dashboard-core/src/index.ts)
- [packages/dashboard-core/src/lib/form-fields-registry.ts](packages/dashboard-core/src/lib/form-fields-registry.ts)
- [packages/dashboard-core/src/lib/settings-nav-registry.ts](packages/dashboard-core/src/lib/settings-nav-registry.ts)
- [packages/dashboard-core/src/products/bulk-variants-dialog.tsx](packages/dashboard-core/src/products/bulk-variants-dialog.tsx)
- [packages/dashboard-core/src/products/product-form-cards.tsx](packages/dashboard-core/src/products/product-form-cards.tsx)
- [packages/dashboard-core/src/products/product-form-mapping.test.ts](packages/dashboard-core/src/products/product-form-mapping.test.ts)
- [packages/dashboard-core/src/products/product-form-mapping.ts](packages/dashboard-core/src/products/product-form-mapping.ts)
- [packages/dashboard-core/src/products/variants-options-builder.tsx](packages/dashboard-core/src/products/variants-options-builder.tsx)
- [packages/dashboard-core/src/products/variants-section.tsx](packages/dashboard-core/src/products/variants-section.tsx)
- [packages/dashboard-core/src/providers/permission-provider.tsx](packages/dashboard-core/src/providers/permission-provider.tsx)
- [packages/dashboard-core/tests/form-fields-registry.test.ts](packages/dashboard-core/tests/form-fields-registry.test.ts)
- [packages/dashboard-ui/src/lib/same-rich-text.ts](packages/dashboard-ui/src/lib/same-rich-text.ts)
- [packages/dashboard-ui/src/styles.css](packages/dashboard-ui/src/styles.css)
- [packages/dashboard-ui/src/ui/badge.tsx](packages/dashboard-ui/src/ui/badge.tsx)
- [packages/dashboard-ui/src/ui/button.tsx](packages/dashboard-ui/src/ui/button.tsx)
- [packages/dashboard-ui/src/ui/card.tsx](packages/dashboard-ui/src/ui/card.tsx)
- [packages/dashboard-ui/src/ui/combobox.tsx](packages/dashboard-ui/src/ui/combobox.tsx)
- [packages/dashboard-ui/src/ui/dialog.tsx](packages/dashboard-ui/src/ui/dialog.tsx)
- [packages/dashboard-ui/src/ui/rich-text-editor.tsx](packages/dashboard-ui/src/ui/rich-text-editor.tsx)
- [packages/dashboard-ui/src/ui/sheet.tsx](packages/dashboard-ui/src/ui/sheet.tsx)
- [packages/dashboard-ui/src/ui/sidebar.tsx](packages/dashboard-ui/src/ui/sidebar.tsx)
- [packages/dashboard/e2e/catalogs.spec.ts](packages/dashboard/e2e/catalogs.spec.ts)
- [packages/dashboard/e2e/categories.spec.ts](packages/dashboard/e2e/categories.spec.ts)
- [packages/dashboard/e2e/collections.spec.ts](packages/dashboard/e2e/collections.spec.ts)
- [packages/dashboard/e2e/custom-field-definitions.spec.ts](packages/dashboard/e2e/custom-field-definitions.spec.ts)
- [packages/dashboard/e2e/product-types.spec.ts](packages/dashboard/e2e/product-types.spec.ts)
- [packages/dashboard/e2e/products-custom-fields.spec.ts](packages/dashboard/e2e/products-custom-fields.spec.ts)
- [packages/dashboard/e2e/products-edit.spec.ts](packages/dashboard/e2e/products-edit.spec.ts)
- [packages/dashboard/e2e/products-helpers.ts](packages/dashboard/e2e/products-helpers.ts)
- [packages/dashboard/e2e/products-media-video.spec.ts](packages/dashboard/e2e/products-media-video.spec.ts)
- [packages/dashboard/e2e/products-publishing.spec.ts](packages/dashboard/e2e/products-publishing.spec.ts)
- [packages/dashboard/e2e/products-translations.spec.ts](packages/dashboard/e2e/products-translations.spec.ts)
- [packages/dashboard/e2e/products-type-categories.spec.ts](packages/dashboard/e2e/products-type-categories.spec.ts)
- [packages/dashboard/e2e/seller-catalog.spec.ts](packages/dashboard/e2e/seller-catalog.spec.ts)
- [packages/dashboard/e2e/seller-delivery-methods.spec.ts](packages/dashboard/e2e/seller-delivery-methods.spec.ts)
- [packages/dashboard/e2e/seller-package-types.spec.ts](packages/dashboard/e2e/seller-package-types.spec.ts)
- [packages/dashboard/e2e/seller-panel-earnings.spec.ts](packages/dashboard/e2e/seller-panel-earnings.spec.ts)
- [packages/dashboard/e2e/seller-panel-home.spec.ts](packages/dashboard/e2e/seller-panel-home.spec.ts)
- [packages/dashboard/e2e/seller-panel-settings.spec.ts](packages/dashboard/e2e/seller-panel-settings.spec.ts)
- [packages/dashboard/src/components/spree/categories/category-form.tsx](packages/dashboard/src/components/spree/categories/category-form.tsx)
- [packages/dashboard/src/components/spree/categories/category-products-card.tsx](packages/dashboard/src/components/spree/categories/category-products-card.tsx)
- [packages/dashboard/src/components/spree/collections/collection-form.tsx](packages/dashboard/src/components/spree/collections/collection-form.tsx)
- [packages/dashboard/src/components/spree/collections/collection-products-card.tsx](packages/dashboard/src/components/spree/collections/collection-products-card.tsx)
- [packages/dashboard/src/components/spree/custom-fields/custom-fields-inline.tsx](packages/dashboard/src/components/spree/custom-fields/custom-fields-inline.tsx)
- [packages/dashboard/src/components/spree/orders/line-item-dialogs.tsx](packages/dashboard/src/components/spree/orders/line-item-dialogs.tsx)
- [packages/dashboard/src/components/spree/payment-method-editors/payment-method-sheets.tsx](packages/dashboard/src/components/spree/payment-method-editors/payment-method-sheets.tsx)
- [packages/dashboard/src/components/spree/price-list-editors/status-badge.tsx](packages/dashboard/src/components/spree/price-list-editors/status-badge.tsx)
- [packages/dashboard/src/components/spree/products/publishing-card.tsx](packages/dashboard/src/components/spree/products/publishing-card.tsx)
- [packages/dashboard/src/components/spree/promotion-editors/promotion-form.tsx](packages/dashboard/src/components/spree/promotion-editors/promotion-form.tsx)
- [packages/dashboard/src/components/spree/sellers/seller-onboarding-card.tsx](packages/dashboard/src/components/spree/sellers/seller-onboarding-card.tsx)
- [packages/dashboard/src/hooks/use-categories.ts](packages/dashboard/src/hooks/use-categories.ts)
- [packages/dashboard/src/hooks/use-collections.ts](packages/dashboard/src/hooks/use-collections.ts)
- [packages/dashboard/src/hooks/use-option-types.ts](packages/dashboard/src/hooks/use-option-types.ts)
- [packages/dashboard/src/lib/same-rich-text.test.ts](packages/dashboard/src/lib/same-rich-text.test.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/customers/groups.tsx](packages/dashboard/src/routes/_authenticated/$storeId/customers/groups.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/products/$productId.tsx](packages/dashboard/src/routes/_authenticated/$storeId/products/$productId.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/products/categories/$categoryId.tsx](packages/dashboard/src/routes/_authenticated/$storeId/products/categories/$categoryId.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/products/categories/new.tsx](packages/dashboard/src/routes/_authenticated/$storeId/products/categories/new.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/products/collections/$collectionId.tsx](packages/dashboard/src/routes/_authenticated/$storeId/products/collections/$collectionId.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/products/collections/new.tsx](packages/dashboard/src/routes/_authenticated/$storeId/products/collections/new.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/products/new.tsx](packages/dashboard/src/routes/_authenticated/$storeId/products/new.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/product-types.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/product-types.tsx)
- [packages/seller-dashboard/src/components/seller-switcher.tsx](packages/seller-dashboard/src/components/seller-switcher.tsx)
- [packages/seller-dashboard/src/pages/policies.tsx](packages/seller-dashboard/src/pages/policies.tsx)
- [packages/seller-dashboard/src/routes/_authenticated/$sellerId.tsx](packages/seller-dashboard/src/routes/_authenticated/$sellerId.tsx)
- [spree/core/app/models/spree/product_type.rb](spree/core/app/models/spree/product_type.rb)
- [spree/core/app/models/spree/product_type_custom_field_definition.rb](spree/core/app/models/spree/product_type_custom_field_definition.rb)
- [spree/core/db/migrate/20260806100001_create_spree_product_type_custom_field_definitions.rb](spree/core/db/migrate/20260806100001_create_spree_product_type_custom_field_definitions.rb)
- [spree/core/lib/spree/testing_support/factories/product_type_custom_field_definition_factory.rb](spree/core/lib/spree/testing_support/factories/product_type_custom_field_definition_factory.rb)
- [spree/core/lib/spree/testing_support/factories/product_type_factory.rb](spree/core/lib/spree/testing_support/factories/product_type_factory.rb)
- [spree/core/spec/models/spree/product_type_custom_field_definition_spec.rb](spree/core/spec/models/spree/product_type_custom_field_definition_spec.rb)
- [spree/core/spec/models/spree/product_type_spec.rb](spree/core/spec/models/spree/product_type_spec.rb)

</details>



## Purpose and Scope

This document details the React and Vite-based admin dashboard architecture for product and catalog management in Spree Commerce 6.0+. It covers the technical implementation of product and variant forms, form mapping and Zod validation, bulk variant and price editors, media libraries and pickers, catalog taxonomies (categories and collections), option types, product types, custom field inline editing, and publishing controls.

---

## 1. Product Route Architecture and Form Lifecycle

The Spree admin dashboard manages products through TanStack Router file-based routes located under `packages/dashboard/src/routes/_authenticated/$storeId/products/` [packages/dashboard/src/routes/_authenticated/$storeId/products/$productId.tsx:60](). The product creation page (`new.tsx`) and detail page (`$productId.tsx`) utilize `react-hook-form` integrated with Zod validation schemas (`productFormSchema`) [packages/dashboard/src/routes/_authenticated/$storeId/products/$productId.tsx:18](), [packages/dashboard/src/routes/_authenticated/$storeId/products/new.tsx:18]().

```mermaid
graph TD
    sub:RouteSpace["TanStack Router Route Space"]
    NewRoute["ProductNewRoute\npackages/dashboard/src/routes/_authenticated/$storeId/products/new.tsx"]
    DetailRoute["ProductDetailRoute\npackages/dashboard/src/routes/_authenticated/$storeId/products/$productId.tsx"]
    
    sub:FormSpace["React Hook Form & Zod Space"]
    FormInstance["useForm<ProductFormValues>\nzodResolver(productFormSchema)"]
    GeneralCard["GeneralCard\npackages/dashboard-core/src/products/product-form-cards.tsx"]
    VariantsCard["VariantsCard\npackages/dashboard-core/src/products/product-form-cards.tsx"]
    PricesCard["PricesCard\npackages/dashboard-core/src/products/product-form-cards.tsx"]
    
    sub:MutationSpace["SDK Mutation Hooks"]
    CreateMutation["useCreateProduct()\npackages/dashboard/src/hooks/use-product.ts"]
    UpdateMutation["useUpdateProduct()\npackages/dashboard/src/hooks/use-product.ts"]
    
    NewRoute --> FormInstance
    DetailRoute --> FormInstance
    FormInstance --> GeneralCard
    FormInstance --> VariantsCard
    FormInstance --> PricesCard
    FormInstance -->|On Submit| CreateMutation
    FormInstance -->|On Submit| UpdateMutation
```

**Sources:** [packages/dashboard/src/routes/_authenticated/$storeId/products/$productId.tsx:18-42](), [packages/dashboard/src/routes/_authenticated/$storeId/products/new.tsx:35-59](), [packages/dashboard-core/src/products/product-form-cards.tsx:139-216]()

---

## 2. Product/Variant Forms and Form Mapping

Purchasable attributes such as SKU, barcodes, pricing matrix, weight, dimensions, stock levels, and `track_inventory` reside on variants in API v3 [packages/dashboard/src/routes/_authenticated/$storeId/products/$productId.tsx:56](). The product form transforms raw API response entities into form-compatible structures using mapping functions defined in `@spree/dashboard-core`.

```mermaid
classDiagram
    class Product {
        +string id
        +string name
        +string slug
        +Variant[] variants
        +Taxon[] categories
    }
    class ProductFormValues {
        +string name
        +string description
        +VariantFormValues[] variants
        +CustomFieldFormValue[] custom_fields
    }
    class FormMappers {
        +productToFormValues(product, mediaItems) ProductFormValues
        +variantToWirePayload(variant) VariantWireParams
        +prepareVariantsTaxForProductSave(variants, taxCategoryId)
    }

    Product --> FormMappers : "Transforms via"
    FormMappers --> ProductFormValues : "Produces"
```

When creating single optionless products, `NewProductPage` evaluates whether a single variant has variant-only data or prices. If optionless and price-only, prices are lifted to the product-level `prices` key for backend handling via `Spree::Product#prices=` [packages/dashboard/src/routes/_authenticated/$storeId/products/new.tsx:112]().

**Sources:** [packages/dashboard/src/routes/_authenticated/$storeId/products/$productId.tsx:56-118](), [packages/dashboard/src/routes/_authenticated/$storeId/products/new.tsx:112-160]()

---

## 3. Bulk Variant and Price Editors

Variants and pricing are managed via modular sections (`VariantsSection`, `ProductBulkPriceEditor`) inside `@spree/dashboard-core` [packages/dashboard-core/src/products/product-form-cards.tsx:88]().

- **Variants Section**: Manages option type combinations, dynamically generating variant permutation matrices. It relies on `useAssignableVariants` to track inventory and selection states [packages/dashboard/src/routes/_authenticated/$storeId/products/$productId.tsx:123]().
- **Prices Card**: Displays currency pricing grids across all active store currencies [packages/dashboard-core/src/products/product-form-cards.tsx:199](). Currency switching is handled client-side because form state retains price points for all currencies simultaneously.

```mermaid
sequenceDiagram
    participant Merchant as "Merchant UI"
    participant Form as "React Hook Form State"
    participant BulkEditor as "ProductBulkPriceEditor"
    participant Payload as "variantToWirePayload()"

    Merchant->>BulkEditor: Enter bulk price / volume tiers
    BulkEditor->>Form: update form values across variants
    Merchant->>Form: Click Save Product
    Form->>Payload: map variant values to wire format
    Payload-->>Backend: PATCH /api/v3/admin/products/:id
```

**Sources:** [packages/dashboard/src/routes/_authenticated/$storeId/products/$productId.tsx:123-125](), [packages/dashboard-core/src/products/product-form-cards.tsx:88-216]()

---

## 4. Media Library, Uploads, and Pickers

Media management for products is centralized in `MediaCard` and supported by `MediaPickerSheet` and file upload hooks (`useFileUpload`) [packages/dashboard-core/src/products/product-form-cards.tsx:20]().

- **Drag and Drop Sorting**: Built using `@dnd-kit/core` and `@dnd-kit/sortable`, allowing merchants to reorder image/video assets by dragging thumbnails [packages/dashboard-core/src/products/product-form-cards.tsx:2-15]().
- **Deferred Attachments**: New product media uploads are stripped of UI-only transient keys (like `previewUrl` or `uploadId`) and submitted via signed IDs (`signed_id`) processed asynchronously via `after_save` callbacks on the backend [packages/dashboard/src/routes/_authenticated/$storeId/products/new.tsx:93]().

```mermaid
graph LR
    Upload["File Upload Field"] -->|signed_id| FormState["Form Media Array"]
    FormState -->|DragDropSort| DndKit["@dnd-kit/sortable"]
    DndKit -->|Position Order| Payload["Product Create/Update Payload"]
    Payload -->|Async Attach| Server["Spree::Product#media="]
```

**Sources:** [packages/dashboard/src/routes/_authenticated/$storeId/products/new.tsx:93-98](), [packages/dashboard-core/src/products/product-form-cards.tsx:1-112]()

---

## 5. Categories, Collections, Option Types, and Product Types Screens

Catalog organization relies on dedicated resource screens and card components:
- **Categories & Collections**: Replaced legacy taxons with explicit hierarchical categories (`Spree::Category`) and rule-based or manual collections (`Spree::Collection`). `CategoryProductsCard` manages manual product memberships and reordering positions [packages/dashboard/src/components/spree/categories/category-products-card.tsx:16]().
- **Option Types & Product Types**: `seedOptionType` utility drives end-to-end option type and value configuration [packages/dashboard/e2e/products-helpers.ts:51](). Product types govern schema templates and option type inheritance.

```mermaid
graph TD
    Categories["Categories Screens\npackages/dashboard/src/routes/_authenticated/$storeId/products/categories/"]
    Collections["Collections Screens\npackages/dashboard/src/routes/_authenticated/$storeId/products/collections/"]
    OptionTypes["Option Types Screens\npackages/dashboard/src/routes/_authenticated/$storeId/products/options/"]
    ProductTypes["Product Types Settings\npackages/dashboard/src/routes/_authenticated/$storeId/settings/product-types.tsx"]
    
    CatCard["CategoryProductsCard\npackages/dashboard/src/components/spree/categories/category-products-card.tsx"]
    
    Categories --> CatCard
    Collections --> CatCard
    OptionTypes --> VariantsSection["Variants Section"]
    ProductTypes --> VariantsSection
```

**Sources:** [packages/dashboard/src/components/spree/categories/category-products-card.tsx:16-32](), [packages/dashboard/e2e/products-helpers.ts:51-82]()

---

## 6. Custom Field Inline Editing and Publishing Cards

Custom fields and publishing statuses are embedded directly into resource edit views.

### Custom Fields Inline Editing
`CustomFieldsInlineCard` provides generic context-driven editing supporting three distinct persistence modes [packages/dashboard/src/components/spree/custom-fields/custom-fields-inline.tsx:1-16]:
1. **Form-backed (`form`)**: Fields persist exclusively when the parent page form's Save is invoked (products, categories).
2. **Draft (`draft`)**: Maintained in local draft state (`useCustomFieldsDraft`) saved during form submission (promotions, settings).
3. **Editable API (`editable`)**: Standalone entities with explicit edit/save actions communicating directly with `/custom_fields` endpoints (orders, customers).

### Publishing Cards
`PublishingCard` controls resource publication workflows and status assignment (`draft`, `active`, `archived`) [packages/dashboard/src/routes/_authenticated/$storeId/products/$productId.tsx:49]().

```mermaid
sequenceDiagram
    participant User as "Admin User"
    participant Card as "CustomFieldsInlineCard"
    participant Provider as "FormBacked / Draft / EditableApi Provider"
    participant API as "Admin API v3"

    User->>Card: Edit custom field value
    Card->>Provider: setValue(definitionId, value)
    alt Form Mode
        Provider->>Form: Store in form.custom_fields[]
        User->>Form: Click Page Save
        Form->>API: PATCH /api/v3/admin/products/:id
    else Editable API Mode
        User->>Card: Click Card Save
        Card->>API: PATCH /api/v3/admin/.../custom_fields
    end
```

**Sources:** [packages/dashboard/src/components/spree/custom-fields/custom-fields-inline.tsx:1-150](), [packages/dashboard/src/routes/_authenticated/$storeId/products/$productId.tsx:43-49]()

---

# Page: Order, Fulfillment and Customer Admin Screens

# Order, Fulfillment and Customer Admin Screens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/dashboard-core/src/products/variant-edit-sheet.tsx](packages/dashboard-core/src/products/variant-edit-sheet.tsx)
- [packages/dashboard/e2e/channels-settings.spec.ts](packages/dashboard/e2e/channels-settings.spec.ts)
- [packages/dashboard/e2e/commission-rates.spec.ts](packages/dashboard/e2e/commission-rates.spec.ts)
- [packages/dashboard/e2e/delivery-settings.spec.ts](packages/dashboard/e2e/delivery-settings.spec.ts)
- [packages/dashboard/e2e/global-setup.ts](packages/dashboard/e2e/global-setup.ts)
- [packages/dashboard/e2e/global-teardown.ts](packages/dashboard/e2e/global-teardown.ts)
- [packages/dashboard/e2e/imports.spec.ts](packages/dashboard/e2e/imports.spec.ts)
- [packages/dashboard/e2e/integrations.spec.ts](packages/dashboard/e2e/integrations.spec.ts)
- [packages/dashboard/e2e/media-library.spec.ts](packages/dashboard/e2e/media-library.spec.ts)
- [packages/dashboard/e2e/option-types.spec.ts](packages/dashboard/e2e/option-types.spec.ts)
- [packages/dashboard/e2e/orders.spec.ts](packages/dashboard/e2e/orders.spec.ts)
- [packages/dashboard/e2e/paths.ts](packages/dashboard/e2e/paths.ts)
- [packages/dashboard/e2e/products-edit-media-variants.spec.ts](packages/dashboard/e2e/products-edit-media-variants.spec.ts)
- [packages/dashboard/e2e/promotions.spec.ts](packages/dashboard/e2e/promotions.spec.ts)
- [packages/dashboard/e2e/seller-requirements.spec.ts](packages/dashboard/e2e/seller-requirements.spec.ts)
- [packages/dashboard/e2e/store-credits.spec.ts](packages/dashboard/e2e/store-credits.spec.ts)
- [packages/dashboard/src/components/spree/customers/customer-store-credits-card.tsx](packages/dashboard/src/components/spree/customers/customer-store-credits-card.tsx)
- [packages/dashboard/src/components/spree/order-post-sale-cards.tsx](packages/dashboard/src/components/spree/order-post-sale-cards.tsx)
- [packages/dashboard/src/components/spree/order-returns-card.tsx](packages/dashboard/src/components/spree/order-returns-card.tsx)
- [packages/dashboard/src/components/spree/orders/fulfillments-card.tsx](packages/dashboard/src/components/spree/orders/fulfillments-card.tsx)
- [packages/dashboard/src/components/spree/post-sale-create-dialogs.tsx](packages/dashboard/src/components/spree/post-sale-create-dialogs.tsx)
- [packages/dashboard/src/components/spree/shipping/delivery-method-sheet.tsx](packages/dashboard/src/components/spree/shipping/delivery-method-sheet.tsx)
- [packages/dashboard/src/components/spree/store-credits/edit-store-credit-dialog.tsx](packages/dashboard/src/components/spree/store-credits/edit-store-credit-dialog.tsx)
- [packages/dashboard/src/hooks/use-customer-store-credits.ts](packages/dashboard/src/hooks/use-customer-store-credits.ts)
- [packages/dashboard/src/hooks/use-fulfillments.ts](packages/dashboard/src/hooks/use-fulfillments.ts)
- [packages/dashboard/src/hooks/use-imports.ts](packages/dashboard/src/hooks/use-imports.ts)
- [packages/dashboard/src/hooks/use-post-sale.ts](packages/dashboard/src/hooks/use-post-sale.ts)
- [packages/dashboard/src/hooks/use-product-media.test.ts](packages/dashboard/src/hooks/use-product-media.test.ts)
- [packages/dashboard/src/hooks/use-product-media.ts](packages/dashboard/src/hooks/use-product-media.ts)
- [packages/dashboard/src/hooks/use-returns.ts](packages/dashboard/src/hooks/use-returns.ts)
- [packages/dashboard/src/lib/import-types.test.ts](packages/dashboard/src/lib/import-types.test.ts)
- [packages/dashboard/src/lib/import-types.ts](packages/dashboard/src/lib/import-types.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/loyalty/store-credits.tsx](packages/dashboard/src/routes/_authenticated/$storeId/loyalty/store-credits.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/api-keys.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/api-keys.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/channels.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/channels.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/delivery-profiles/$profileId/index.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/delivery-profiles/$profileId/index.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/seller-requirements.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/seller-requirements.tsx)
- [packages/dashboard/src/schemas/channel.ts](packages/dashboard/src/schemas/channel.ts)
- [packages/dashboard/src/tables/channels.tsx](packages/dashboard/src/tables/channels.tsx)
- [packages/dashboard/src/tables/imports.tsx](packages/dashboard/src/tables/imports.tsx)
- [packages/sdk/src/zod/generated/Channel.ts](packages/sdk/src/zod/generated/Channel.ts)
- [spree/api/app/controllers/spree/api/v3/admin/channels_controller.rb](spree/api/app/controllers/spree/api/v3/admin/channels_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/custom_fields_controller.rb](spree/api/app/controllers/spree/api/v3/admin/custom_fields_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/customers/store_credits_controller.rb](spree/api/app/controllers/spree/api/v3/admin/customers/store_credits_controller.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/channels_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/channels_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/custom_fields_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/custom_fields_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/custom_fields_polymorphic_parent_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/custom_fields_polymorphic_parent_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/customers/store_credits_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/customers/store_credits_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/channels_spec.rb](spree/api/spec/integration/spree/api/v3/admin/channels_spec.rb)
- [spree/core/app/models/spree/api_key.rb](spree/core/app/models/spree/api_key.rb)
- [spree/core/lib/generators/spree/dummy/templates/rails/database.yml](spree/core/lib/generators/spree/dummy/templates/rails/database.yml)
- [spree/core/spec/models/spree/api_key_spec.rb](spree/core/spec/models/spree/api_key_spec.rb)

</details>



This document details the architecture and implementation of order management, fulfillment, return/exchange post-sale cards and dialogs, payment and line-item dialogs, customer pages, and store credits within Spree's React and Vite-based admin dashboard (`packages/dashboard`).

---

## Order Detail Page and Component Architecture

The order detail view in the Spree admin dashboard provides an aggregated operational workspace for a given `Spree::Order`. It combines line items, pricing sources, shipping information, fulfillment status cards, return/exchange workflows, and payment controls into modular React components.

```mermaid
classDiagram
    direction LR
    class "OrderDetailPage" {
        +order: Order
        +renderCards()
    }
    class "FulfillmentsCard" {
        +fulfillment: Fulfillment
        +split()
        +fulfill()
    }
    class "OrderReturnsCard" {
        +returns: Return[]
        +approve()
        +receive()
        +refund()
    }
    class "OrderExchangesCard" {
        +exchanges: Exchange[]
        +approve()
        +fulfill()
    }
    class "CustomerStoreCreditsCard" {
        +customer: Customer
        +storeCredits: StoreCredit[]
    }

    "OrderDetailPage" --> "FulfillmentsCard" : "renders"
    "OrderDetailPage" --> "OrderReturnsCard" : "renders"
    "OrderDetailPage" --> "OrderExchangesCard" : "renders"
    "OrderDetailPage" --> "CustomerStoreCreditsCard" : "renders"
```

Sources: [packages/dashboard/src/components/spree/orders/fulfillments-card.tsx:1-80](), [packages/dashboard/src/components/spree/order-returns-card.tsx:1-87](), [packages/dashboard/src/components/spree/order-post-sale-cards.tsx:1-63]()

---

## Fulfillments, Splits, and Deliveries

Fulfillments manage how order items are grouped into physical or digital packages. The `FulfillmentsCard` component renders existing fulfillments and offers dialogs for splitting units, creating fulfillment deliveries, and printing packing slips [packages/dashboard/src/components/spree/orders/fulfillments-card.tsx:1-117]().

### Unit Tracking and Splitting
Units are tracked per variant across fulfillments using helper functions like `unitsOf(fulfillment)` and `orderUnits(order)` [packages/dashboard/src/components/spree/orders/fulfillments-card.tsx:100-130](). The `SplitFulfillmentDialog` allows operators to move specific quantities of a variant into a separate fulfillment record using the `useFulfillmentActions` hook [packages/dashboard/src/components/spree/orders/fulfillments-card.tsx:137-197]().

```mermaid
sequenceDiagram
    participant Operator as "Admin Operator"
    participant Dialog as "SplitFulfillmentDialog"
    participant Hook as "useFulfillmentActions"
    participant API as "Admin API v3"

    Operator->>Dialog: "Select variant and quantity to split"
    Dialog->>Hook: "split.mutate({ fulfillmentId, variant_id, quantity })"
    Hook->>API: "POST /api/v3/admin/orders/:id/fulfillments/:id/split"
    API-->>Hook: "201 Created (New Fulfillment)"
    Hook-->>Dialog: "Invalidate queries & close dialog"
    Dialog-->>Operator: "Updated fulfillments card"
```

Sources: [packages/dashboard/src/components/spree/orders/fulfillments-card.tsx:137-197](), [packages/dashboard/src/hooks/use-fulfillments.ts:1-50]()

---

## Returns, Exchanges, and Post-Sale Workflows

Post-sale operations are managed via specialized cards for returns (`OrderReturnsCard`) and exchanges (`OrderExchangesCard`) [packages/dashboard/src/components/spree/order-returns-card.tsx:67-87](), [packages/dashboard/src/components/spree/order-post-sale-cards.tsx:63-78]().

### Return and Exchange Lifecycles
Each return or exchange record progresses through a state machine (e.g., requested, approved, received, refunded, completed) [packages/dashboard/src/components/spree/order-returns-card.tsx:54-60](), [packages/dashboard/src/components/spree/order-post-sale-cards.tsx:58-61](). Action dropdowns expose state-specific transitions backed by mutation hooks (`useReturnActions`, `useExchangeActions`, `useClaimActions`) [packages/dashboard/src/components/spree/order-returns-card.tsx:71-73](), [packages/dashboard/src/components/spree/order-post-sale-cards.tsx:68-68]().

```mermaid
flowchart TD
    A["Requested"] -->|Approve Action| B["Approved"]
    B -->|Receive Action| C["Received"]
    C -->|Refund / Complete Action| D["Refunded / Completed"]
    A -->|Cancel Action| E["Canceled"]
    B -->|Cancel Action| E
```

Sources: [packages/dashboard/src/components/spree/order-returns-card.tsx:54-162](), [packages/dashboard/src/components/spree/order-post-sale-cards.tsx:58-166](), [packages/dashboard/src/components/spree/post-sale-create-dialogs.tsx:1-142]()

---

## Customers and Store Credits

Customer detail views and store credit administration are supported by dedicated components such as `CustomerStoreCreditsCard` and `EditStoreCreditDialog` [packages/dashboard/src/components/spree/customers/customer-store-credits-card.tsx:1-50](), [packages/dashboard/src/components/spree/store-credits/edit-store-credit-dialog.tsx:1-40]().

### Store Credit Management
Store credits represent monetary value held by a customer account. Admins can adjust balances, issue new credits, and view transaction histories via endpoints exposed under `Spree::Api::V3::Admin::Customers::StoreCreditsController`.

Sources: [packages/dashboard/src/components/spree/customers/customer-store-credits-card.tsx:1-50](), [packages/dashboard/src/components/spree/store-credits/edit-store-credit-dialog.tsx:1-40](), [spree/api/app/controllers/spree/api/v3/admin/customers/store_credits_controller.rb:1-30]()

---

## Data Hooks

The dashboard communicates with the Admin API v3 using dedicated TanStack Query hooks located in `packages/dashboard/src/hooks/`:
- `useFulfillmentActions` / `useStockLocations`: Handles fulfillment splitting, creation, and delivery coordination [packages/dashboard/src/components/spree/orders/fulfillments-card.tsx:71-76]().
- `useOrderReturns` / `useReturnActions`: Manages return requests, approvals, receiving, and refunds [packages/dashboard/src/components/spree/order-returns-card.tsx:48-48]().
- `useOrderExchanges` / `useExchangeActions`: Handles exchange lifecycles and balance-due fulfillment [packages/dashboard/src/components/spree/order-post-sale-cards.tsx:42-47]().
- `useCustomerStoreCredits`: Fetches and mutates store credit ledger entries for customer records.

Sources: [packages/dashboard/src/components/spree/orders/fulfillments-card.tsx:71-76](), [packages/dashboard/src/components/spree/order-returns-card.tsx:48-48](), [packages/dashboard/src/components/spree/order-post-sale-cards.tsx:42-47]()

---

## Code Entity Mapping

The following diagram bridges the natural language UI concepts in the React dashboard to their corresponding TypeScript components and API/backend data models.

```mermaid
flowchart LR
    subgraph "Natural Language Space (Admin UI)"
        UI_Fulfill["Fulfillments Card & Split Dialog"]
        UI_Returns["Returns Card & Receive Dialog"]
        UI_Exchanges["Exchanges Card"]
        UI_Credits["Customer Store Credits Card"]
    end

    subgraph "Code Entity Space"
        Comp_Fulfill["FulfillmentsCard / SplitFulfillmentDialog"]
        Comp_Returns["OrderReturnsCard / CreateReturnDialog"]
        Comp_Exchanges["OrderExchangesCard"]
        Comp_Credits["CustomerStoreCreditsCard"]
        Hook_Fulfill["useFulfillmentActions"]
        Hook_Returns["useReturnActions"]
        Model_Order["Spree::Order"]
        Model_Return["Spree::Return"]
    end

    UI_Fulfill --> Comp_Fulfill
    UI_Returns --> Comp_Returns
    UI_Exchanges --> Comp_Exchanges
    UI_Credits --> Comp_Credits
    Comp_Fulfill --> Hook_Fulfill
    Comp_Returns --> Hook_Returns
    Hook_Fulfill --> Model_Order
    Hook_Returns --> Model_Return
```

Sources: [packages/dashboard/src/components/spree/orders/fulfillments-card.tsx:1-197](), [packages/dashboard/src/components/spree/order-returns-card.tsx:67-162](), [packages/dashboard/src/components/spree/order-post-sale-cards.tsx:63-169]()

---

# Page: UI Components, Tables and Filters

# UI Components, Tables and Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/dashboard-filter-checkboxes.md](.changeset/dashboard-filter-checkboxes.md)
- [packages/admin-sdk/src/types/filters.generated.ts](packages/admin-sdk/src/types/filters.generated.ts)
- [packages/dashboard-core/src/components/resource-combobox.tsx](packages/dashboard-core/src/components/resource-combobox.tsx)
- [packages/dashboard-core/src/components/resource-table.tsx](packages/dashboard-core/src/components/resource-table.tsx)
- [packages/dashboard-core/src/components/settings-sidebar.tsx](packages/dashboard-core/src/components/settings-sidebar.tsx)
- [packages/dashboard-core/src/components/store-switcher.tsx](packages/dashboard-core/src/components/store-switcher.tsx)
- [packages/dashboard-core/src/components/table-toolbar.tsx](packages/dashboard-core/src/components/table-toolbar.tsx)
- [packages/dashboard-core/src/lib/settings-nav-registry.ts](packages/dashboard-core/src/lib/settings-nav-registry.ts)
- [packages/dashboard-core/src/products/product-form-cards.tsx](packages/dashboard-core/src/products/product-form-cards.tsx)
- [packages/dashboard-ui/src/lib/same-rich-text.ts](packages/dashboard-ui/src/lib/same-rich-text.ts)
- [packages/dashboard-ui/src/spree/resource-combobox.tsx](packages/dashboard-ui/src/spree/resource-combobox.tsx)
- [packages/dashboard-ui/src/styles.css](packages/dashboard-ui/src/styles.css)
- [packages/dashboard-ui/src/ui/badge.tsx](packages/dashboard-ui/src/ui/badge.tsx)
- [packages/dashboard-ui/src/ui/button.tsx](packages/dashboard-ui/src/ui/button.tsx)
- [packages/dashboard-ui/src/ui/card.tsx](packages/dashboard-ui/src/ui/card.tsx)
- [packages/dashboard-ui/src/ui/combobox.tsx](packages/dashboard-ui/src/ui/combobox.tsx)
- [packages/dashboard-ui/src/ui/dialog.tsx](packages/dashboard-ui/src/ui/dialog.tsx)
- [packages/dashboard-ui/src/ui/dropdown-menu.tsx](packages/dashboard-ui/src/ui/dropdown-menu.tsx)
- [packages/dashboard-ui/src/ui/rich-text-editor.tsx](packages/dashboard-ui/src/ui/rich-text-editor.tsx)
- [packages/dashboard-ui/src/ui/sheet.tsx](packages/dashboard-ui/src/ui/sheet.tsx)
- [packages/dashboard-ui/src/ui/sidebar.tsx](packages/dashboard-ui/src/ui/sidebar.tsx)
- [packages/dashboard-ui/src/ui/toast.tsx](packages/dashboard-ui/src/ui/toast.tsx)
- [packages/dashboard/e2e/customers-list.spec.ts](packages/dashboard/e2e/customers-list.spec.ts)
- [packages/dashboard/e2e/helpers.ts](packages/dashboard/e2e/helpers.ts)
- [packages/dashboard/e2e/list-filters.spec.ts](packages/dashboard/e2e/list-filters.spec.ts)
- [packages/dashboard/e2e/orders-list.spec.ts](packages/dashboard/e2e/orders-list.spec.ts)
- [packages/dashboard/e2e/product-types.spec.ts](packages/dashboard/e2e/product-types.spec.ts)
- [packages/dashboard/e2e/products-edit.spec.ts](packages/dashboard/e2e/products-edit.spec.ts)
- [packages/dashboard/e2e/products-helpers.ts](packages/dashboard/e2e/products-helpers.ts)
- [packages/dashboard/e2e/products-list.spec.ts](packages/dashboard/e2e/products-list.spec.ts)
- [packages/dashboard/e2e/products-media-video.spec.ts](packages/dashboard/e2e/products-media-video.spec.ts)
- [packages/dashboard/e2e/products-type-categories.spec.ts](packages/dashboard/e2e/products-type-categories.spec.ts)
- [packages/dashboard/src/components/spree/price-list-editors/status-badge.tsx](packages/dashboard/src/components/spree/price-list-editors/status-badge.tsx)
- [packages/dashboard/src/components/spree/sellers/seller-onboarding-card.tsx](packages/dashboard/src/components/spree/sellers/seller-onboarding-card.tsx)
- [packages/dashboard/src/lib/same-rich-text.test.ts](packages/dashboard/src/lib/same-rich-text.test.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/product-types.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/product-types.tsx)
- [packages/sdk-core/scripts/generate-filters.ts](packages/sdk-core/scripts/generate-filters.ts)
- [packages/sdk/src/types/filters.generated.ts](packages/sdk/src/types/filters.generated.ts)
- [packages/seller-dashboard/src/components/seller-switcher.tsx](packages/seller-dashboard/src/components/seller-switcher.tsx)
- [packages/seller-dashboard/src/routes/_authenticated/$sellerId.tsx](packages/seller-dashboard/src/routes/_authenticated/$sellerId.tsx)
- [packages/seller-sdk/src/types/filters.generated.ts](packages/seller-sdk/src/types/filters.generated.ts)
- [spree/api/app/services/spree/api/v3/filter_table.rb](spree/api/app/services/spree/api/v3/filter_table.rb)
- [spree/api/lib/spree/api/openapi/filter_documentation.rb](spree/api/lib/spree/api/openapi/filter_documentation.rb)
- [spree/api/spec/services/spree/api/v3/filter_table_spec.rb](spree/api/spec/services/spree/api/v3/filter_table_spec.rb)

</details>



## Purpose and Scope

This document details the UI primitives provided by `@spree/dashboard-ui`, the data grid and table toolbars (`TableToolbar`), resource comboboxes, and the shared list filtering architecture powered by backend Ransack filter tables (`Spree::Api::V3::FilterTable`) and generated TypeScript filter types (`filters.generated.ts`). 

For information on route structure and dashboard navigation, see [Dashboard Architecture and Routing](4.1). For details on specific management screens, see [Product and Catalog Admin Screens](4.2) and [Order, Fulfillment and Customer Admin Screens](4.3).

---

## 1. `@spree/dashboard-ui` Primitives and Styling Foundation

The `@spree/dashboard-ui` package supplies the design system and UI primitive components for Spree's React-based admin dashboard and seller panel. Built on top of Tailwind CSS v4 and shadcn-style component architectures, it defines an OKLCH-based color token system and responsive layout primitives [packages/dashboard-ui/src/styles.css:1-58]().

### Theme and Design Tokens

Color palettes and typography scale are declared using CSS variables in `styles.css`. Light mode uses Tailwind's `stone` scale for a warm neutral background (`--background: oklch(98.5% 0.001 106.423)`) and near-black primary interactive elements (`--primary`), while dark mode utilizes zero-chroma neutral shades [packages/dashboard-ui/src/styles.css:32-84]().

```mermaid
graph TB
    subgraph "CSS Configuration Space"
        StylesCSS["packages/dashboard-ui/src/styles.css"]
        TailwindV4["Tailwind CSS v4 Engine"]
        FontSource["@fontsource-variable/geist"]
    end

    subgraph "Component Primitives Space"
        CardComponent["Card / CardContent / CardHeader"]
        ButtonComponent["Button / DropdownMenu / Popover"]
        InputComponent["Input / SearchInput / Select"]
    end

    subgraph "Consumer Application Space"
        DashboardApp["packages/dashboard"]
        SellerDashboard["packages/seller-dashboard"]
    end

    TailwindV4 -- "imports" --> StylesCSS
    StylesCSS -- "defines oklch tokens & source roots" --> CardComponent
    StylesCSS -- "defines tokens" --> ButtonComponent
    StylesCSS -- "defines tokens" --> InputComponent
    CardComponent -- "consumed by" --> DashboardApp
    ButtonComponent -- "consumed by" --> SellerDashboard
```

**Sources**: [packages/dashboard-ui/src/styles.css:1-120]()

---

## 2. Table Toolbar and List Filtering Architecture

List pages across the dashboard share a unified table header and toolbar (`TableToolbar`) that handles searching, sorting, column visibility, and advanced filter rule building [packages/dashboard-core/src/components/table-toolbar.tsx:62-78]().

### `TableToolbar` Component

The `TableToolbar` component orchestrates user interactions for data grids. It accepts column definitions, active filter rules, search strings, and sort parameters, exposing callbacks for state updates [packages/dashboard-core/src/components/table-toolbar.tsx:62-78]().

```typescript
interface TableToolbarProps {
  columns: ColumnDef[]
  visibleColumns: string[]
  onVisibleColumnsChange: (columns: string[]) => void
  search: string
  onSearchChange: (value: string) => void
  searchPlaceholder?: string
  sort: SortOption
  onSortChange: (sort: SortOption) => void
  filters: FilterRule[]
  onFiltersChange: (filters: FilterRule[]) => void
  allColumns?: ColumnDef[]
  hideSort?: boolean
}
```

### Supported Operators by Data Type

The toolbar dynamically renders filter operators depending on the attribute type (`string`, `enum`, `boolean`, `number`, `date`, `resource`, `tags`, `currency`, `locale`) [packages/dashboard-core/src/components/table-toolbar.tsx:95-142](). For instance, strings support case-insensitive containment (`i_cont`), exact equality (`eq`), prefix/suffix matching, and presence checks [packages/dashboard-core/src/components/table-toolbar.tsx:96-106]().

**Sources**: [packages/dashboard-core/src/components/table-toolbar.tsx:62-146]()

---

## 3. Resource Comboboxes and Pickers

Resource selection across forms and filter popovers utilizes specialized combobox primitives such as `ResourceCombobox` and `ResourceMultiAutocomplete` [packages/dashboard-core/src/products/product-form-cards.tsx:22](). These components perform asynchronous querying against Admin v3 endpoints, manage debounced inputs, and handle pagination for large resource collections (e.g. products, categories, option types, or sellers).

```mermaid
sequenceDiagram
    participant User as Operator / Browser
    participant Combobox as ResourceCombobox
    participant ReactQuery as TanStack Query
    participant API as Spree Admin API v3

    User->>Combobox: Type search query ("Promo")
    Combobox->>ReactQuery: useQuery({ queryKey, queryFn })
    ReactQuery->>API: GET /api/v3/admin/products?q[name_i_cont]=Promo
    API-->>ReactQuery: JSON collection response
    ReactQuery-->>Combobox: Render options listbox
    User->>Combobox: Select item
    Combobox->>User: Trigger onSelect callback
```

**Sources**: [packages/dashboard-core/src/components/resource-combobox.tsx:1-100](), [packages/dashboard-core/src/products/product-form-cards.tsx:18-28]()

---

## 4. Generated Filter Types and Backend Ransack Integration

Spree's API v3 utilizes backend `FilterTable` services to inspect ActiveRecord model columns, associations, and Ransack allowlists, translating them into published OpenAPI specifications and strongly typed TypeScript definitions [spree/api/app/services/spree/api/v3/filter_table.rb:1-118]().

### Backend Filter Table Specification

The `Spree::Api::V3::FilterTable` inspects models per audience (`nil` for admin, `:store` or `:seller`) and outputs attribute types, associated filterable tables, and scopes [spree/api/app/services/spree/api/v3/filter_table.rb:43-171]().

```ruby
class FilterTable
  COLUMN_KINDS = {
    string: 'text', text: 'text', citext: 'text', uuid: 'text',
    integer: 'integer', bigint: 'integer',
    decimal: 'decimal', float: 'decimal',
    date: 'date',
    datetime: 'datetime', timestamp: 'datetime', timestamptz: 'datetime',
    boolean: 'boolean'
  }.freeze
end
```

### Frontend Generated Filter Types

TypeScript filter types are automatically generated from OpenAPI schemas via script execution (`pnpm generate:filters`) into packages like `@spree/admin-sdk`, `@spree/sdk`, and `@spree/seller-sdk` [packages/sdk-core/scripts/generate-filters.ts:1-19]().

For example, `OrderFields` combines range filters, text filters, ID filters, code filters, and enum filters [packages/admin-sdk/src/types/filters.generated.ts:56-67]():

```typescript
export type OrderFields = Filter.IdFilters<'channel_id' | 'customer_id' | 'id' | 'market_id' | 'order_group_id' | 'seller_id'>
  & Filter.RangeFilters<'completed_at' | 'created_at' | 'delivery_total' | 'item_total' | 'total' | 'updated_at'>
  & Filter.TextFilters<'number' | 'po_number'>
  & Filter.RangeFilters<'total_quantity', number>
  & Filter.CodeFilters<'currency', Filter.CurrencyCode>
  & Filter.EnumFilters<'fulfillment_status', ...>
  & Filter.CodeFilters<'locale', Filter.LocaleCode>
  & Filter.EnumFilters<'payment_state', ...>
  & Filter.EnumFilters<'payment_status', ...>
  & Filter.EnumFilters<'shipment_state', ...>
  & Filter.EnumFilters<'status', 'draft' | 'placed' | 'canceled'>
```

**Sources**: [spree/api/app/services/spree/api/v3/filter_table.rb:1-118](), [packages/sdk-core/scripts/generate-filters.ts:1-19](), [packages/admin-sdk/src/types/filters.generated.ts:56-67]()

---

# Page: Dashboard Plugins and Customization

# Dashboard Plugins and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/dashboard/concepts.mdx](docs/developer/dashboard/concepts.mdx)
- [docs/developer/dashboard/customization/backend.mdx](docs/developer/dashboard/customization/backend.mdx)
- [docs/developer/dashboard/customization/navigation.mdx](docs/developer/dashboard/customization/navigation.mdx)
- [docs/developer/dashboard/customization/quickstart.mdx](docs/developer/dashboard/customization/quickstart.mdx)
- [docs/developer/dashboard/customization/routes.mdx](docs/developer/dashboard/customization/routes.mdx)
- [docs/developer/dashboard/deployment.mdx](docs/developer/dashboard/deployment.mdx)
- [docs/developer/dashboard/overview.mdx](docs/developer/dashboard/overview.mdx)
- [docs/developer/dashboard/plugins/distributing.mdx](docs/developer/dashboard/plugins/distributing.mdx)
- [docs/developer/dashboard/plugins/publishing.mdx](docs/developer/dashboard/plugins/publishing.mdx)
- [docs/developer/dashboard/public-api.mdx](docs/developer/dashboard/public-api.mdx)
- [docs/developer/dashboard/recipes/attribute-end-to-end.mdx](docs/developer/dashboard/recipes/attribute-end-to-end.mdx)
- [docs/developer/dashboard/recipes/custom-form-field.mdx](docs/developer/dashboard/recipes/custom-form-field.mdx)
- [docs/developer/dashboard/recipes/page-action-button.mdx](docs/developer/dashboard/recipes/page-action-button.mdx)
- [docs/developer/dashboard/recipes/sidebar-widget.mdx](docs/developer/dashboard/recipes/sidebar-widget.mdx)
- [docs/developer/dashboard/slots-catalog.mdx](docs/developer/dashboard/slots-catalog.mdx)
- [docs/plans/5.6-project-layout-and-dashboard.md](docs/plans/5.6-project-layout-and-dashboard.md)
- [packages/cli/src/commands/add.ts](packages/cli/src/commands/add.ts)
- [packages/cli/src/constants.ts](packages/cli/src/constants.ts)
- [packages/cli/tests/add-dashboard.test.ts](packages/cli/tests/add-dashboard.test.ts)
- [packages/cli/tests/build-production.test.ts](packages/cli/tests/build-production.test.ts)
- [packages/create-spree-app/src/dashboard.ts](packages/create-spree-app/src/dashboard.ts)
- [packages/dashboard-core/LICENSE](packages/dashboard-core/LICENSE)
- [packages/dashboard-core/src/lib/nav-registry.ts](packages/dashboard-core/src/lib/nav-registry.ts)
- [packages/dashboard-core/src/lib/route-registry.ts](packages/dashboard-core/src/lib/route-registry.ts)
- [packages/dashboard-core/src/plugin.ts](packages/dashboard-core/src/plugin.ts)
- [packages/dashboard-core/tests/plugin-nav.test.ts](packages/dashboard-core/tests/plugin-nav.test.ts)
- [packages/dashboard-core/tests/route-registry.test.ts](packages/dashboard-core/tests/route-registry.test.ts)
- [packages/dashboard-plugin-example/package.json](packages/dashboard-plugin-example/package.json)
- [packages/dashboard-starter/.env.example](packages/dashboard-starter/.env.example)
- [packages/dashboard-starter/.gitignore](packages/dashboard-starter/.gitignore)
- [packages/dashboard-starter/biome.json](packages/dashboard-starter/biome.json)
- [packages/dashboard-starter/package.json](packages/dashboard-starter/package.json)
- [packages/dashboard-starter/src/main.tsx](packages/dashboard-starter/src/main.tsx)
- [packages/dashboard-starter/src/plugins.ts](packages/dashboard-starter/src/plugins.ts)
- [packages/dashboard-starter/src/styles.css](packages/dashboard-starter/src/styles.css)
- [packages/dashboard-starter/tsconfig.json](packages/dashboard-starter/tsconfig.json)
- [packages/dashboard-starter/vite.config.ts](packages/dashboard-starter/vite.config.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/$.tsx](packages/dashboard/src/routes/_authenticated/$storeId/$.tsx)
- [packages/seller-dashboard-starter/package.json](packages/seller-dashboard-starter/package.json)

</details>



This section details the plugin API and customization architecture for the Spree React Dashboard. It covers runtime and file-based route registries, navigation registries, the slots catalog, custom form fields, CLI scaffolding, publishing models, dashboard-starters, and production deployment.

---

## 1. Purpose and Scope

The Spree React Dashboard (`@spree/dashboard`, `@spree/dashboard-core`, and `@spree/dashboard-ui`) exposes a modular extensibility system [`docs/developer/dashboard/overview.mdx:7-36`]. Developers can customize the admin experience either via in-app registrations (`src/plugins.ts`) or by packaging redistributable npm plugins [`docs/developer/dashboard/overview.mdx:48-88`]. 

The plugin architecture relies on module singletons inside `@spree/dashboard-core`, synchronizing updates via `useSyncExternalStore`, and leverages Vite and TanStack Router for type-safe build-time composition [`packages/dashboard-core/src/plugin.ts:1-6`, `docs/developer/dashboard/customization/routes.mdx:11-49`].

Sources: `docs/developer/dashboard/overview.mdx:1-105`, `packages/dashboard-core/src/plugin.ts:1-156`.

---

## 2. Registries: Navigation and Routing Infrastructure

The dashboard manages application routes and sidebar navigation through centralized registries defined in `@spree/dashboard-core` [`packages/dashboard-core/src/plugin.ts:39-44`]. 

The primary entry point for extensions is `defineDashboardPlugin`, which accepts configuration objects to add, update, or remove entries from the main sidebar (`nav`), the settings sub-navigation (`settingsNav`), and custom routes [`packages/dashboard-core/src/plugin.ts:88-145`].

```mermaid
graph TD
    Plugin["defineDashboardPlugin"] --> Facade["packages/dashboard-core/src/plugin.ts"]
    Facade --> NavReg["packages/dashboard-core/src/lib/nav-registry.ts"]
    Facade --> RouteReg["packages/dashboard-core/src/lib/route-registry.ts"]
    Facade --> SlotReg["packages/dashboard-core/src/lib/slot-registry.ts"]
    Facade --> FormReg["packages/dashboard-core/src/lib/form-fields-registry.ts"]
```
*Figure 1: Bridging configuration declarations to core module registries (`packages/dashboard-core/src/plugin.ts`).*

### Navigation Registries (`nav` and `settingsNav`)
- **Main Sidebar (`nav`)**: Managed by `nav` in `packages/dashboard-core/src/lib/nav-registry.ts`. Supports inserting items via `nav.add`, nesting under built-in parents via `nav.addChild`, relative positioning (`insertBefore`, `insertAfter`), conditional visibility (`if`), and permission gating (`subject`) [`docs/developer/dashboard/customization/navigation.mdx:13-156`].
- **Settings Sub-Nav (`settingsNav`)**: Managed by `settingsNav` in `packages/dashboard-core/src/lib/settings-nav-registry.ts`. Organizes sub-shell links inside grouped sections [`docs/developer/dashboard/customization/navigation.mdx:157-200`].

### Routing Mechanisms
1. **File Routes (Packaged Plugins)**: Declared via the `routes` property in a plugin's `package.json` manifest (`spree.dashboard.routes`) [`packages/dashboard-plugin-example/package.json:24-29`, `docs/developer/dashboard/customization/routes.mdx:18-23`]. The host build compiles these TanStack Router files into a fully type-safe route tree [`docs/developer/dashboard/customization/routes.mdx:11-48`].
2. **Runtime Route Registry**: Registered dynamically via `defineDashboardPlugin({ routes })` or `pluginRoutes` in `packages/dashboard-core/src/lib/route-registry.ts` [`docs/developer/dashboard/customization/routes.mdx:14-15`, `packages/dashboard-core/src/plugin.ts:41-42`]. These are matched at runtime by a catch-all dispatcher at `/_authenticated/$storeId/$` [`docs/developer/dashboard/customization/routes.mdx:14-15`, `packages/dashboard/src/routes/_authenticated/$storeId/$.tsx`].

Sources: `packages/dashboard-core/src/plugin.ts:39-145`, `packages/dashboard-core/src/lib/nav-registry.ts`, `packages/dashboard-core/src/lib/route-registry.ts`, `docs/developer/dashboard/customization/routes.mdx:1-109`, `docs/developer/dashboard/customization/navigation.mdx:1-201`.

---

## 3. Slots Catalog and Extension Points

The dashboard exposes insertion points (`<Slot name="..." />`) across detail pages, list views, sheet dialogs, and navigation headers [`docs/developer/dashboard/slots-catalog.mdx:1-41`].

Plugins register slot components via `defineDashboardPlugin({ slots })`, which calls `registerSlot` in `packages/dashboard-core/src/lib/slot-registry.ts` [`packages/dashboard-core/src/plugin.ts:21-25`, `packages/dashboard-core/src/plugin.ts:45-46`].

### Key Slots Summary
- **Page Header**: `page.actions`, `page.actions_dropdown`, `page.tabs` [`docs/developer/dashboard/slots-catalog.mdx:15-16`, `docs/developer/dashboard/slots-catalog.mdx:59-88`]
- **Product Screens**: `product.form_main`, `product.form_sidebar`, `product.media.*`, `product.variant.form_fields` [`docs/developer/dashboard/slots-catalog.mdx:17`, `docs/developer/dashboard/slots-catalog.mdx:100-122`]
- **Order & Customer Screens**: `order.form_main`, `order.form_sidebar`, `customer.form_main`, `customer.form_sidebar` [`docs/developer/dashboard/slots-catalog.mdx:23-24`]
- **Settings & Auth**: `store.form_main`, `login.after`, `store_selection` [`docs/developer/dashboard/slots-catalog.mdx:31-38`]

Sources: `docs/developer/dashboard/slots-catalog.mdx:1-561`, `packages/dashboard-core/src/lib/slot-registry.ts`.

---

## 4. Custom Form Fields and Recipes

Custom form fields allow plugins to inject form inputs into built-in resource forms (e.g., product, order, customer) so that they hydrate from fetched data and persist through the host form's submit lifecycle [`packages/dashboard-core/src/plugin.ts:117-122`, `docs/developer/dashboard/public-api.mdx:39-40`].

### Implementation Details
- **`formFields` Registry**: Defined in `packages/dashboard-core/src/lib/form-fields-registry.ts`, this registry tracks field definitions and validation rules attached to form keys [`packages/dashboard-core/src/plugin.ts:37-38`].
- **Host Form Binding**: Slot widgets inside host forms utilize `useHostForm()` to access React Hook Form state, register custom inputs, track dirty state, and participate in form submissions [`docs/developer/dashboard/slots-catalog.mdx:94-98`, `docs/developer/dashboard/public-api.mdx:98`].
- **Error Mapping**: `mapSpreeErrorsToForm()` processes API `422 Unprocessable Entity` error responses and maps field-level validation errors back to `form.setError` [`docs/developer/dashboard/public-api.mdx:108`].

Sources: `packages/dashboard-core/src/lib/form-fields-registry.ts`, `docs/developer/dashboard/public-api.mdx:39-44`, `docs/developer/dashboard/public-api.mdx:98-100`.

---

## 5. Plugin Scaffolding, Distributing, and Publishing

Distributable plugins are published as npm packages that extend the dashboard shell without bundling core framework dependencies [`docs/developer/dashboard/overview.mdx:74-78`, `docs/developer/dashboard/plugins/publishing.mdx:9-28`].

```mermaid
graph TD
    CLI["packages/cli/src/commands/add.ts"] --> Scaffold["packages/dashboard-starter"]
    Scaffold --> Marker["packages/dashboard-plugin-example/package.json"]
    Marker --> VitePlugin["spreeDashboardPlugin packages/dashboard-core/src/vite.ts"]
    VitePlugin --> RouteGen["TanStack Router routeTree.gen.ts"]
```
*Figure 2: Scaffolding, manifest auto-discovery, and build integration pipeline (`packages/cli/src/commands/add.ts`, `packages/dashboard-plugin-example/package.json`).*

### Scaffolding via CLI
The Spree CLI provides commands to scaffold new plugins or add optional dashboard applications to an existing repository [`packages/cli/src/commands/add.ts:29-87`]:
- `npx @spree/cli plugin new <name>` scaffolds a redistributable plugin package [`docs/developer/dashboard/overview.mdx:84`].
- `npx spree add dashboard` provisions the dashboard app inside `apps/dashboard/` [`docs/developer/dashboard/overview.mdx:43`].

### Auto-Discovery and Manifest Configuration
Plugins declare their capabilities in `package.json` under the `spree.dashboard` namespace [`packages/dashboard-plugin-example/package.json:24-29`, `docs/developer/dashboard/plugins/publishing.mdx:83-95`]:
```json
{
  "spree": {
    "dashboard": {
      "plugin": true,
      "routes": "./src/routes"
    }
  }
}
```
The Vite plugin (`spreeDashboardPlugin` in `packages/dashboard-core/src/vite.ts`) scans host dependencies at build time for the `spree.dashboard.plugin: true` marker, enabling automatic plugin discovery and Tailwind CSS source scanning [`docs/developer/dashboard/plugins/publishing.mdx:100-106`].

### Peer Dependencies
To prevent duplicate React instances and singleton registry corruption, plugins must declare core dependencies under `peerDependencies` rather than `dependencies` [`docs/developer/dashboard/plugins/publishing.mdx:9-32`]:
```json
{
  "peerDependencies": {
    "react": "^19",
    "@spree/dashboard-core": "^6.0.0",
    "@spree/dashboard-ui": "^6.0.0",
    "@spree/admin-sdk": "^6.0.0"
  }
}
```

Sources: `packages/cli/src/commands/add.ts:29-165`, `packages/dashboard-plugin-example/package.json:1-58`, `docs/developer/dashboard/plugins/publishing.mdx:1-143`.

---

## 6. Dashboard-Starter and Production Deployment

The dashboard runtime container and starter apps provide the foundation for deploying customized dashboards in production [`docs/plans/5.6-project-layout-and-dashboard.md:1-61`].

### Dashboard Starter Layout
- **`packages/dashboard-starter`**: The canonical Vite application template used by `create-spree-app` and `spree add dashboard` [`packages/dashboard-starter/package.json:1-42`, `docs/plans/5.6-project-layout-and-dashboard.md:30`].
- **Configuration**: Hosts manage environment configuration exclusively via `apps/dashboard/.env.local`, setting `VITE_SPREE_API_URL` to connect to the Rails API backend [`docs/plans/5.6-project-layout-and-dashboard.md:31`, `docs/plans/5.6-project-layout-and-dashboard.md:58`].

### Deployment Workflow
1. Build the static SPA bundle: `pnpm build` (invoking Vite and typechecking via TypeScript) [`packages/dashboard-starter/package.json:7-14`].
2. Distribute the generated static assets (`dist/`) via CDN or serve them directly from a static hosting provider (e.g., Vercel, Render, AWS S3/CloudFront) pointing to the Spree Admin API v3 endpoint.

Sources: `packages/dashboard-starter/package.json:1-42`, `docs/plans/5.6-project-layout-and-dashboard.md:1-61`, `docs/developer/dashboard/overview.mdx:38-46`.

---

# Page: Seller Panel

# Seller Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/admin-api/querying.mdx](docs/api-reference/admin-api/querying.mdx)
- [docs/api-reference/store-api/querying.mdx](docs/api-reference/store-api/querying.mdx)
- [docs/developer/core-concepts/search-filtering.mdx](docs/developer/core-concepts/search-filtering.mdx)
- [docs/plans/6.0-typed-filters.md](docs/plans/6.0-typed-filters.md)
- [packages/admin-sdk/src/index.ts](packages/admin-sdk/src/index.ts)
- [packages/dashboard-core/src/lib/label-upload-form.ts](packages/dashboard-core/src/lib/label-upload-form.ts)
- [packages/dashboard-core/src/products/assignable-variants.ts](packages/dashboard-core/src/products/assignable-variants.ts)
- [packages/dashboard-core/src/products/digital-asset-edit-sheet.tsx](packages/dashboard-core/src/products/digital-asset-edit-sheet.tsx)
- [packages/dashboard-core/src/products/digital-assets-card.tsx](packages/dashboard-core/src/products/digital-assets-card.tsx)
- [packages/dashboard-core/src/products/media-edit-sheet.tsx](packages/dashboard-core/src/products/media-edit-sheet.tsx)
- [packages/dashboard-core/src/products/use-digital-assets.ts](packages/dashboard-core/src/products/use-digital-assets.ts)
- [packages/dashboard-ui/src/spree/claim-resolve-dialog.tsx](packages/dashboard-ui/src/spree/claim-resolve-dialog.tsx)
- [packages/dashboard-ui/src/spree/editable-note-card.tsx](packages/dashboard-ui/src/spree/editable-note-card.tsx)
- [packages/dashboard-ui/src/spree/fulfill-items-form.tsx](packages/dashboard-ui/src/spree/fulfill-items-form.tsx)
- [packages/dashboard-ui/src/spree/post-sale-fields.tsx](packages/dashboard-ui/src/spree/post-sale-fields.tsx)
- [packages/dashboard-ui/src/spree/return-dialogs.tsx](packages/dashboard-ui/src/spree/return-dialogs.tsx)
- [packages/dashboard-ui/src/ui/tabs.tsx](packages/dashboard-ui/src/ui/tabs.tsx)
- [packages/dashboard/e2e/digital-assets.spec.ts](packages/dashboard/e2e/digital-assets.spec.ts)
- [packages/dashboard/e2e/seller-panel-products.spec.ts](packages/dashboard/e2e/seller-panel-products.spec.ts)
- [packages/dashboard/src/components/spree/orders/fulfillment-fulfill-form.tsx](packages/dashboard/src/components/spree/orders/fulfillment-fulfill-form.tsx)
- [packages/dashboard/src/components/spree/setup-tasks/store-address-task.tsx](packages/dashboard/src/components/spree/setup-tasks/store-address-task.tsx)
- [packages/dashboard/src/hooks/use-saved-reports.ts](packages/dashboard/src/hooks/use-saved-reports.ts)
- [packages/dashboard/src/hooks/use-sellers.ts](packages/dashboard/src/hooks/use-sellers.ts)
- [packages/sdk-core/src/filter-types.ts](packages/sdk-core/src/filter-types.ts)
- [packages/sdk-core/src/index.ts](packages/sdk-core/src/index.ts)
- [packages/seller-dashboard/src/api-client.ts](packages/seller-dashboard/src/api-client.ts)
- [packages/seller-dashboard/src/components/orders/fulfillment-deliveries.tsx](packages/seller-dashboard/src/components/orders/fulfillment-deliveries.tsx)
- [packages/seller-dashboard/src/components/orders/fulfillment-delivery-dialog.tsx](packages/seller-dashboard/src/components/orders/fulfillment-delivery-dialog.tsx)
- [packages/seller-dashboard/src/components/orders/fulfillment-fulfill-form.tsx](packages/seller-dashboard/src/components/orders/fulfillment-fulfill-form.tsx)
- [packages/seller-dashboard/src/components/orders/fulfillment-split-dialog.tsx](packages/seller-dashboard/src/components/orders/fulfillment-split-dialog.tsx)
- [packages/seller-dashboard/src/components/orders/order-cancel-dialog.tsx](packages/seller-dashboard/src/components/orders/order-cancel-dialog.tsx)
- [packages/seller-dashboard/src/components/orders/order-cards.tsx](packages/seller-dashboard/src/components/orders/order-cards.tsx)
- [packages/seller-dashboard/src/components/orders/post-sale-cards.tsx](packages/seller-dashboard/src/components/orders/post-sale-cards.tsx)
- [packages/seller-dashboard/src/components/orders/post-sale-create-dialogs.tsx](packages/seller-dashboard/src/components/orders/post-sale-create-dialogs.tsx)
- [packages/seller-dashboard/src/components/orders/returns-card.tsx](packages/seller-dashboard/src/components/orders/returns-card.tsx)
- [packages/seller-dashboard/src/components/orders/shipping-label-row.tsx](packages/seller-dashboard/src/components/orders/shipping-label-row.tsx)
- [packages/seller-dashboard/src/components/seller-address-card.tsx](packages/seller-dashboard/src/components/seller-address-card.tsx)
- [packages/seller-dashboard/src/components/seller-business-card.tsx](packages/seller-dashboard/src/components/seller-business-card.tsx)
- [packages/seller-dashboard/src/components/seller-returns-location-card.tsx](packages/seller-dashboard/src/components/seller-returns-location-card.tsx)
- [packages/seller-dashboard/src/components/seller-tax-identifiers-card.tsx](packages/seller-dashboard/src/components/seller-tax-identifiers-card.tsx)
- [packages/seller-dashboard/src/hooks/use-order.ts](packages/seller-dashboard/src/hooks/use-order.ts)
- [packages/seller-dashboard/src/hooks/use-post-sale.ts](packages/seller-dashboard/src/hooks/use-post-sale.ts)
- [packages/seller-dashboard/src/hooks/use-reasons.ts](packages/seller-dashboard/src/hooks/use-reasons.ts)
- [packages/seller-dashboard/src/hooks/use-stock-locations.ts](packages/seller-dashboard/src/hooks/use-stock-locations.ts)
- [packages/seller-dashboard/src/locales/en.json](packages/seller-dashboard/src/locales/en.json)
- [packages/seller-dashboard/src/pages/order.tsx](packages/seller-dashboard/src/pages/order.tsx)
- [packages/seller-dashboard/src/pages/product.tsx](packages/seller-dashboard/src/pages/product.tsx)
- [packages/seller-dashboard/src/pages/profile.tsx](packages/seller-dashboard/src/pages/profile.tsx)
- [packages/seller-dashboard/src/pages/team.tsx](packages/seller-dashboard/src/pages/team.tsx)
- [packages/seller-dashboard/src/routes/__root.tsx](packages/seller-dashboard/src/routes/__root.tsx)
- [packages/seller-dashboard/src/schemas/fulfillment.ts](packages/seller-dashboard/src/schemas/fulfillment.ts)
- [packages/seller-sdk/src/index.ts](packages/seller-sdk/src/index.ts)
- [packages/seller-sdk/src/seller-client.ts](packages/seller-sdk/src/seller-client.ts)
- [packages/seller-sdk/src/types/generated/index.ts](packages/seller-sdk/src/types/generated/index.ts)
- [packages/seller-sdk/src/types/index.ts](packages/seller-sdk/src/types/index.ts)
- [spree/api/app/controllers/spree/api/v3/admin/products/digital_assets_controller.rb](spree/api/app/controllers/spree/api/v3/admin/products/digital_assets_controller.rb)
- [spree/api/app/controllers/spree/api/v3/seller/order_cancellation_reasons_controller.rb](spree/api/app/controllers/spree/api/v3/seller/order_cancellation_reasons_controller.rb)
- [spree/api/app/controllers/spree/api/v3/seller/products_controller.rb](spree/api/app/controllers/spree/api/v3/seller/products_controller.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/products/digital_assets_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/products/digital_assets_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/seller/order_cancellation_reasons_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/seller/order_cancellation_reasons_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/seller/products_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/seller/products_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/seller/orders_spec.rb](spree/api/spec/integration/spree/api/v3/seller/orders_spec.rb)

</details>



The Seller Panel is a specialized React-based Single Page Application (`@spree/seller-dashboard`) designed for multi-vendor marketplace operators and their external sellers. It interfaces with Spree's Seller API v3 (`/api/v3/seller`) using the `@spree/seller-sdk` TypeScript client package. The panel allows vendors to manage their onboarding status, product catalog, digital assets, customer orders, fulfillments, returns, delivery methods, store policies, team permissions, and profile configurations within a tenant-scoped boundary.

---

## 1. Architecture and API Integration

The seller dashboard establishes its communication layer through `createSellerApiClient` in `packages/seller-dashboard/src/api-client.ts` [packages/seller-dashboard/src/api-client.ts:41-46](). Unlike the Spree Admin panel which manages store-wide resources, every request dispatched by the Seller API client is strictly scoped server-side to the active seller via the `X-Spree-Seller-Id` request header [packages/seller-sdk/src/seller-client.ts:140-143]().

```mermaid
graph TD
  A["SellerPanelApp"] --> B["createSellerApiClient"]
  B --> C["SellerClient"]
  C -->|HTTP Request + X-Spree-Seller-Id| D["Spree::Api::V3::Seller::BaseController"]
  D --> E["Seller Scope & CanCanCan Authorization"]
  E --> F["Spree::Product / Spree::Order"]

  subgraph "Code Entity Space"
    B
    C
    D
  end

  subgraph "Natural Language Space"
    A
    E
    F
  end
```
*Diagram 1: Seller API Client Request Routing and Tenant Scoping.*

**Sources:**
- `packages/seller-dashboard/src/api-client.ts:41-138`
- `packages/seller-sdk/src/seller-client.ts:140-226`

---

## 2. Products and Digital Asset Management

Products created within the seller panel utilize core form components shared with the Spree Admin dashboard (`@spree/dashboard-core`) [packages/seller-dashboard/src/pages/product.tsx:52-63](). The `ProductPage` component coordinates variants, inventory pricing, custom fields, media, and digital assets [packages/seller-dashboard/src/pages/product.tsx:39-50]().

Unlike admin users, sellers cannot directly publish products to live storefront channels or modify global tax categories. Instead, products undergo a submission workflow where sellers create drafts and submit them for operator review (`docs/plans/6.0-seller-product-submission.md`) [packages/seller-dashboard/src/pages/product.tsx:58-63]().

```mermaid
graph TD
  A["ProductPage"] -->|RHF Form Submit| B["ProductCreateParams"]
  B --> C["SellerClient.products.update"]
  C --> D["Spree::Api::V3::Seller::ProductsController"]
  D --> E["Spree::ProductSubmission"]
  E --> F["Operator Review Workflow"]

  subgraph "Code Entity Space"
    A
    B
    C
    D
  end

  subgraph "Natural Language Space"
    E
    F
  end
```
*Diagram 2: Product Submission Data Flow.*

Digital assets attached to product variants are governed by `DigitalAssetsCard` [packages/dashboard-core/src/products/digital-assets-card.tsx:56-79](). Files are uploaded securely to private storage via Active Storage signed IDs (`visibility: 'private'`), ensuring that binary deliverables are only accessible via cryptographically signed download links [packages/dashboard-core/src/products/digital-assets-card.tsx:94-96]().

**Sources:**
- `packages/seller-dashboard/src/pages/product.tsx:39-168`
- `packages/dashboard-core/src/products/digital-assets-card.tsx:56-185`
- `packages/seller-sdk/src/seller-client.ts:1-130`

---

## 3. Orders, Fulfillments, and Post-Sale Operations

The `OrderPage` component renders order details specifically tailored for vendor fulfillment [packages/seller-dashboard/src/pages/order.tsx:28-31](). It surfaces customer shipping addresses, line items assigned to the seller, fulfillment status badges, and tracking insertion forms [packages/seller-dashboard/src/pages/order.tsx:55-90]().

```
+-------------------------------------------------------------------+
| Order Header: R102938475         [Fulfilled] [Paid]               |
+-----------------------------------+-------------------------------+
| Fulfillments Card                 | Customer Information          |
| - Line items breakdown            | Special Instructions          |
| - Carrier & tracking number       | Internal Notes                |
+-----------------------------------+-------------------------------+
| Returns, Exchanges, Claims Cards  | Order Summary & Earnings      |
+-----------------------------------+-------------------------------+
```

Post-sale operations such as returns, refunds, exchanges, and customer claims are mediated through dedicated sub-components (`ReturnsCard`, `ExchangesCard`, `ClaimsCard`) which invoke corresponding endpoints under the seller API namespace [packages/seller-dashboard/src/pages/order.tsx:95-108]().

**Sources:**
- `packages/seller-dashboard/src/pages/order.tsx:28-122`
- `packages/seller-dashboard/src/locales/en.json:50-169`

---

## 4. Onboarding, Profile, Policies, and Team Management

Sellers configure their operational parameters through auxiliary panels backed by the SDK:
- **Profile & Account:** Personal user details, avatar image handling, and preferred locale settings (`packages/seller-dashboard/src/pages/profile.tsx`, `packages/seller-dashboard/src/locales/en.json`) [packages/seller-dashboard/src/locales/en.json:1-15]().
- **Tax Identifiers:** Management of business registration numbers (EU VAT, US EIN, ABM) with automated validation against regional registries (`packages/seller-dashboard/src/components/seller-tax-identifiers-card.tsx`, `packages/seller-dashboard/src/locales/en.json`) [packages/seller-dashboard/src/locales/en.json:98-135]().
- **Team Members:** Invitation management, role assignment, and granular access control for staff operating under the same vendor profile (`packages/seller-sdk/src/seller-client.ts:129-130`) [packages/seller-sdk/src/seller-client.ts:129-130]().
- **Policies:** Definition of store-specific shipping, refund, and terms of service policies exposed to storefront buyers [packages/seller-sdk/src/seller-client.ts:109-110]().

**Sources:**
- `packages/seller-sdk/src/seller-client.ts:109-130`
- `packages/seller-dashboard/src/locales/en.json:1-15`
- `packages/seller-dashboard/src/locales/en.json:98-135`

---

# Page: Marketplace, B2B and Multi-Tenant

# Marketplace, B2B and Multi-Tenant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/plans/6.0-admin-api.md](docs/plans/6.0-admin-api.md)
- [docs/plans/6.0-cart-order-split.md](docs/plans/6.0-cart-order-split.md)
- [docs/plans/6.0-core-rewrite-tasks.md](docs/plans/6.0-core-rewrite-tasks.md)
- [docs/plans/6.0-delivery-rate-provider.md](docs/plans/6.0-delivery-rate-provider.md)
- [docs/plans/6.0-delivery-zones.md](docs/plans/6.0-delivery-zones.md)
- [docs/plans/6.0-fulfillment-and-delivery.md](docs/plans/6.0-fulfillment-and-delivery.md)
- [docs/plans/6.0-multi-vendor-marketplace.md](docs/plans/6.0-multi-vendor-marketplace.md)
- [docs/plans/6.0-product-types.md](docs/plans/6.0-product-types.md)
- [docs/plans/6.0-tax-provider.md](docs/plans/6.0-tax-provider.md)
- [spree/core/db/sample_data/product_type_categories.rb](spree/core/db/sample_data/product_type_categories.rb)
- [spree/core/db/sample_data/product_types.rb](spree/core/db/sample_data/product_types.rb)

</details>



## Purpose and Scope

This document provides an overview of the business-model modules layered on top of Spree's core commerce domain: **multi-vendor marketplace**, **B2B and wholesale**, and **multi-tenant SaaS**. With Spree 6.0, multi-vendor marketplace mechanics and B2B core primitives are part of the open-source codebase, while multi-tenant SaaS operations and advanced enterprise compliance features are supported via modular extensions.

For detailed information, refer to the child pages:
- [Multi-Vendor Marketplace](#5.1) — Sellers, onboarding workflows, order splitting, commission engines, and Stripe Connect payouts.
- [B2B and Wholesale](#5.2) — Companies, memberships, catalogs, negotiated price lists, volume tiers, tax exemptions, and payment terms.
- [Multi-Tenant SaaS](#5.3) — Tenant isolation, store scoping, configuration, backfill tasks, and super-admin operations.

**Sources:** [README.md:25-27](), [docs/plans/6.0-multi-vendor-marketplace.md:9-14]()

---

## Business Models Overview

Spree uses a unified set of commerce primitives to support diverse business models from a single backend. The architecture relies on engines under `spree/core`, API controllers under `spree/api`, and structured domain services.

```mermaid
graph TB
    subgraph "Spree Core Domain Layer"
        Core["Spree::Core<br/>Spree::Cart / Spree::Order"]
        Store["Spree::Store<br/>Scoping Root"]
    end

    subgraph "Business Model Modules"
        Marketplace["Multi-Vendor Marketplace<br/>Spree::Seller, SellerTransfer"]
        B2B["B2B & Wholesale<br/>Spree::Company, PriceList"]
        SaaS["Multi-Tenant SaaS<br/>Tenant Isolation, super-admin"]
    end

    Store --> Core
    Core --> Marketplace
    Core --> B2B
    Core --> SaaS
```
**Sources:** [README.md:33-48](), [docs/plans/6.0-multi-vendor-marketplace.md:11-15]()

---

## 5.1 Multi-Vendor Marketplace

The multi-vendor marketplace module enables third-party sellers to manage their own catalogs, fulfillment flows, and operations while the platform owner orchestrates transactions and takes a commission [docs/plans/6.0-multi-vendor-marketplace.md:11-13]().

Key architectural components include:
- **`Spree::Seller` Identity**: Distinct from procurement suppliers (`Spree::Supplier`), sellers represent onboarded merchants with team access, roles, and invitation lifecycles [docs/plans/6.0-multi-vendor-marketplace.md:37-41]().
- **Order Splitting**: Cart completion splits parent orders into child orders per seller via `Spree::Carts::Complete` and order routing logic [docs/plans/6.0-multi-vendor-marketplace.md:11-16]().
- **Commission Engine**: Configurable seller-, product-, or category-level commission rates [docs/plans/6.0-multi-vendor-marketplace.md:26-30]().
- **Payouts & Ledger**: `SellerTransfer` and `SellerPayout` records track earnings, integrated with `PayoutProvider::StripeConnect` for Express onboarding and automated transfers [docs/plans/6.0-multi-vendor-marketplace.md:25-29]().

For details, see [Multi-Vendor Marketplace](#5.1).

**Sources:** [docs/plans/6.0-multi-vendor-marketplace.md:1-36]()

---

## 5.2 B2B and Wholesale

B2B and wholesale features adapt Spree's catalog and checkout engines for organizational buyers, account hierarchies, and negotiated pricing contracts [README.md:39-43]().

Key architectural components include:
- **Companies and Memberships**: Grouping customers into organizational accounts with distinct locations, roles, and buyer contacts [README.md:41-41]().
- **Catalogs and Agreements**: Segment-specific product assortments and visibility rules [README.md:41-41]().
- **Negotiated Pricing and Volume Tiers**: Price lists and quantity-based pricing rules attached to customer groups [README.md:41-41]().
- **Compliance and Terms**: Tax exemptions, purchase order requirements, and gated storefront channels.

For details, see [B2B and Wholesale](#5.2).

**Sources:** [README.md:39-43](), [docs/plans/6.0-multi-vendor-marketplace.md:21-31]()

---

## 5.3 Multi-Tenant SaaS

Multi-tenant deployments isolate multiple stores or tenant organizations on a single Spree infrastructure instance [README.md:65-68]().

Key architectural components include:
- **Store Scoping**: Every core entity (`Spree::Store`, `Spree::Product`, `Spree::Order`, `Spree::Taxonomy`) binds to a store context [docs/plans/6.0-tax-provider.md:5-5]().
- **Tenant Isolation**: Database-level or schema-level partitioning alongside store-scoped routing and API keys.
- **Super-Admin Operations**: Global management tooling for tenant provisioning, migration backfill tasks, and cross-tenant configuration.

For details, see [Multi-Tenant SaaS](#5.3).

**Sources:** [README.md:65-68](), [docs/plans/6.0-tax-provider.md:5-10]()

---

## Marketplace and Business Model Code Entity Mapping

The following diagram bridges the natural language concepts of business models to concrete code entities, controllers, and service objects within the Spree codebase.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SC["Spree::Carts::Complete<br/>spree/core/app/services/spree/carts/complete.rb"]
        SL["Spree::Seller<br/>spree/core/app/models/spree/seller.rb"]
        ST["Spree::SellerTransfer<br/>spree/core/app/models/spree/seller_transfer.rb"]
        CO["Spree::Company<br/>spree/core/app/models/spree/company.rb"]
        PL["Spree::PriceList<br/>spree/core/app/models/spree/price_list.rb"]
        APIAdmin["Spree::Api::V3::Admin::ResourceController<br/>spree/api/app/controllers/spree/api/v3/admin/resource_controller.rb"]
    end

    subgraph "Business Model"
        MarketplaceModel["Multi-Vendor Marketplace"]
        B2BModel["B2B and Wholesale"]
    end

    MarketplaceModel --> SL
    MarketplaceModel --> SC
    MarketplaceModel --> ST
    MarketplaceModel --> APIAdmin

    B2BModel --> CO
    B2BModel --> PL
    B2BModel --> APIAdmin
```

**Sources:** [docs/plans/6.0-multi-vendor-marketplace.md:1-16](), [docs/plans/6.0-admin-api.md:33-44]()

---

# Page: Multi-Vendor Marketplace

# Multi-Vendor Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/core-concepts/commissions.mdx](docs/developer/core-concepts/commissions.mdx)
- [docs/developer/core-concepts/sellers.mdx](docs/developer/core-concepts/sellers.mdx)
- [docs/developer/how-to/build-a-marketplace.mdx](docs/developer/how-to/build-a-marketplace.mdx)
- [docs/developer/providers/payouts.mdx](docs/developer/providers/payouts.mdx)
- [docs/integrations/payments/stripe-connect.mdx](docs/integrations/payments/stripe-connect.mdx)
- [docs/user/sellers/payouts.mdx](docs/user/sellers/payouts.mdx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/commission-rates.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/commission-rates.tsx)
- [packages/dashboard/src/schemas/commission-rate.ts](packages/dashboard/src/schemas/commission-rate.ts)
- [packages/seller-dashboard/src/pages/accept-invitation.tsx](packages/seller-dashboard/src/pages/accept-invitation.tsx)
- [spree/api/app/controllers/spree/api/v3/admin/commission_rates_controller.rb](spree/api/app/controllers/spree/api/v3/admin/commission_rates_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/sellers/payouts_controller.rb](spree/api/app/controllers/spree/api/v3/admin/sellers/payouts_controller.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/commission_rates_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/commission_rates_controller_spec.rb)
- [spree/core/app/jobs/spree/seller_transfers/execute_pending_due_job.rb](spree/core/app/jobs/spree/seller_transfers/execute_pending_due_job.rb)
- [spree/core/app/jobs/spree/seller_transfers/execute_pending_job.rb](spree/core/app/jobs/spree/seller_transfers/execute_pending_job.rb)
- [spree/core/app/models/concerns/spree/type_labels.rb](spree/core/app/models/concerns/spree/type_labels.rb)
- [spree/core/app/models/spree/collection_rule.rb](spree/core/app/models/spree/collection_rule.rb)
- [spree/core/app/models/spree/commission_rate.rb](spree/core/app/models/spree/commission_rate.rb)
- [spree/core/app/models/spree/commission_rule.rb](spree/core/app/models/spree/commission_rule.rb)
- [spree/core/app/models/spree/delivery_method_rule.rb](spree/core/app/models/spree/delivery_method_rule.rb)
- [spree/core/app/models/spree/order_routing_rule.rb](spree/core/app/models/spree/order_routing_rule.rb)
- [spree/core/app/models/spree/payment_split.rb](spree/core/app/models/spree/payment_split.rb)
- [spree/core/app/models/spree/payout_provider/base.rb](spree/core/app/models/spree/payout_provider/base.rb)
- [spree/core/app/models/spree/payout_provider/system.rb](spree/core/app/models/spree/payout_provider/system.rb)
- [spree/core/app/models/spree/promotion_action.rb](spree/core/app/models/spree/promotion_action.rb)
- [spree/core/app/models/spree/promotion_rule.rb](spree/core/app/models/spree/promotion_rule.rb)
- [spree/core/app/models/spree/role.rb](spree/core/app/models/spree/role.rb)
- [spree/core/app/models/spree/seller.rb](spree/core/app/models/spree/seller.rb)
- [spree/core/app/models/spree/seller_balance.rb](spree/core/app/models/spree/seller_balance.rb)
- [spree/core/app/models/spree/seller_payout.rb](spree/core/app/models/spree/seller_payout.rb)
- [spree/core/app/models/spree/seller_requirement.rb](spree/core/app/models/spree/seller_requirement.rb)
- [spree/core/app/models/spree/seller_transfer.rb](spree/core/app/models/spree/seller_transfer.rb)
- [spree/core/app/services/spree/carts/split_by_seller.rb](spree/core/app/services/spree/carts/split_by_seller.rb)
- [spree/core/app/services/spree/order_groups/allocate_payments.rb](spree/core/app/services/spree/order_groups/allocate_payments.rb)
- [spree/core/app/subscribers/spree/seller_transfer_reversal_subscriber.rb](spree/core/app/subscribers/spree/seller_transfer_reversal_subscriber.rb)
- [spree/core/app/subscribers/spree/seller_transfer_subscriber.rb](spree/core/app/subscribers/spree/seller_transfer_subscriber.rb)
- [spree/core/app/workflows/spree/carts/complete.rb](spree/core/app/workflows/spree/carts/complete.rb)
- [spree/core/app/workflows/spree/seller_payouts/complete.rb](spree/core/app/workflows/spree/seller_payouts/complete.rb)
- [spree/core/app/workflows/spree/seller_payouts/sweep.rb](spree/core/app/workflows/spree/seller_payouts/sweep.rb)
- [spree/core/app/workflows/spree/seller_transfers/reverse.rb](spree/core/app/workflows/spree/seller_transfers/reverse.rb)
- [spree/core/config/i18n-tasks.yml](spree/core/config/i18n-tasks.yml)
- [spree/core/db/migrate/20260822000001_create_spree_seller_transfers.rb](spree/core/db/migrate/20260822000001_create_spree_seller_transfers.rb)
- [spree/core/db/migrate/20260822000002_create_spree_seller_payouts.rb](spree/core/db/migrate/20260822000002_create_spree_seller_payouts.rb)
- [spree/core/db/migrate/20260822000003_add_payout_account_to_spree_sellers.rb](spree/core/db/migrate/20260822000003_add_payout_account_to_spree_sellers.rb)
- [spree/core/lib/spree/testing_support/factories/seller_payout_factory.rb](spree/core/lib/spree/testing_support/factories/seller_payout_factory.rb)
- [spree/core/lib/spree/testing_support/factories/seller_transfer_factory.rb](spree/core/lib/spree/testing_support/factories/seller_transfer_factory.rb)
- [spree/core/spec/jobs/spree/seller_transfers/execute_pending_due_job_spec.rb](spree/core/spec/jobs/spree/seller_transfers/execute_pending_due_job_spec.rb)
- [spree/core/spec/jobs/spree/seller_transfers/execute_pending_job_spec.rb](spree/core/spec/jobs/spree/seller_transfers/execute_pending_job_spec.rb)
- [spree/core/spec/models/spree/collection_rule_spec.rb](spree/core/spec/models/spree/collection_rule_spec.rb)
- [spree/core/spec/models/spree/commission_rate_spec.rb](spree/core/spec/models/spree/commission_rate_spec.rb)
- [spree/core/spec/models/spree/delivery_method_rule_spec.rb](spree/core/spec/models/spree/delivery_method_rule_spec.rb)
- [spree/core/spec/models/spree/fulfillment/grouped_capture_spec.rb](spree/core/spec/models/spree/fulfillment/grouped_capture_spec.rb)
- [spree/core/spec/models/spree/order_routing_rule_spec.rb](spree/core/spec/models/spree/order_routing_rule_spec.rb)
- [spree/core/spec/models/spree/role_spec.rb](spree/core/spec/models/spree/role_spec.rb)
- [spree/core/spec/models/spree/seller_balance_spec.rb](spree/core/spec/models/spree/seller_balance_spec.rb)
- [spree/core/spec/models/spree/seller_payout_spec.rb](spree/core/spec/models/spree/seller_payout_spec.rb)
- [spree/core/spec/models/spree/seller_requirement_spec.rb](spree/core/spec/models/spree/seller_requirement_spec.rb)
- [spree/core/spec/models/spree/seller_spec.rb](spree/core/spec/models/spree/seller_spec.rb)
- [spree/core/spec/models/spree/seller_transfer_spec.rb](spree/core/spec/models/spree/seller_transfer_spec.rb)
- [spree/core/spec/subscribers/spree/payment_split_subscriber_spec.rb](spree/core/spec/subscribers/spree/payment_split_subscriber_spec.rb)
- [spree/core/spec/subscribers/spree/seller_transfer_subscriber_spec.rb](spree/core/spec/subscribers/spree/seller_transfer_subscriber_spec.rb)
- [spree/core/spec/workflows/spree/carts/complete_spec.rb](spree/core/spec/workflows/spree/carts/complete_spec.rb)
- [spree/core/spec/workflows/spree/carts/complete_split_spec.rb](spree/core/spec/workflows/spree/carts/complete_split_spec.rb)
- [spree/core/spec/workflows/spree/seller_payouts/complete_spec.rb](spree/core/spec/workflows/spree/seller_payouts/complete_spec.rb)
- [spree/core/spec/workflows/spree/seller_payouts/sweep_spec.rb](spree/core/spec/workflows/spree/seller_payouts/sweep_spec.rb)
- [spree/core/spec/workflows/spree/seller_transfers/reverse_spec.rb](spree/core/spec/workflows/spree/seller_transfers/reverse_spec.rb)
- [spree/providers/stripe/app/models/spree_stripe/gateway/connect.rb](spree/providers/stripe/app/models/spree_stripe/gateway/connect.rb)
- [spree/providers/stripe/app/models/spree_stripe/payout_provider.rb](spree/providers/stripe/app/models/spree_stripe/payout_provider.rb)
- [spree/providers/stripe/spec/models/spree_stripe/gateway/connect_spec.rb](spree/providers/stripe/spec/models/spree_stripe/gateway/connect_spec.rb)
- [spree/providers/stripe/spec/models/spree_stripe/payout_provider_spec.rb](spree/providers/stripe/spec/models/spree_stripe/payout_provider_spec.rb)

</details>



## Purpose and Scope

Spree Commerce provides built-in multi-vendor marketplace capabilities where independent sellers operate within a single tenant store, managed by a platform operator. Sellers maintain their own product catalogs, fulfill orders independently, and receive automated payouts through pluggable payout providers like Stripe Connect, while the platform operator collects commissions on sales.

This document details the technical implementation of sellers, onboarding lifecycles, order splitting during checkout, commission calculation rules, ledger transfers, reversals, payout sweeps, and the Stripe Connect provider integration.

**Sources:** [docs/developer/how-to/build-a-marketplace.mdx:6-16]()

---

## Sellers, Onboarding Requirements, and Lifecycle Subscribers

Sellers are represented by `Spree::Seller` (`[spree/core/app/models/spree/seller.rb:9]()`), utilizing prefixed IDs (`sel`) and paranoid deletion. A seller manages its own team, billing address (`[spree/core/app/models/spree/seller.rb:78]()`), stock locations (`[spree/core/app/models/spree/seller.rb:112]()`), delivery methods (`[spree/core/app/models/spree/seller.rb:125]()`), and package types (`[spree/core/app/models/spree/seller.rb:136]()`).

### Lifecycle States and Workflows

Sellers transition through a defined set of statuses managed by workflow classes rather than direct state machine callbacks:

```
pending → invited → onboarding → ready_for_review → approved
  │         │          │               │              │
  └─────────┴──────────┴───(rejeted/suspended)─────────┘
```

The supported statuses are defined via `has_status` (`[spree/core/app/models/spree/seller.rb:41-42]()`):
- `:pending`: Initial creation state.
- `:invited`: Invitation sent to seller team.
- `:onboarding`: Seller is completing requirements and Stripe Connect setup.
- `:ready_for_review`: Submission completed, awaiting operator sign-off.
- `:approved`: Active on the marketplace storefront.
- `:rejected`: Application denied.
- `:suspended`: Temporarily halted trading.
- `:canceled`: Permanently closed.

Lifecycle events are published via `publishes_lifecycle_events` and explicit event declarations (`[spree/core/app/models/spree/seller.rb:27-29]()`):
- `approved`
- `invited`
- `onboarding_reopened`
- `onboarding_started`
- `rejected`
- `submitted_for_review`
- `suspended`

```mermaid
graph TD
    A["Spree::Seller"] --> B["Spree::SellerRequirements"]
    A --> C["Spree::StockLocation"]
    A --> D["Spree::DeliveryMethod"]
    A --> E["Spree::PackageType"]
    A --> F["Spree::SellerTransfer"]
    
    subgraph "Lifecycle & Workflows"
        G["Spree::Sellers::Approve"]
        H["Spree::SellerPayouts::Sweep"]
        I["Spree::SellerTransfers::Reverse"]
    end
    
    G --> A
    H --> F
    I --> F
```
**Figure 1:** Seller domain model and associated workflows bridging code entities.

**Sources:** [spree/core/app/models/spree/seller.rb:9-43]()

---

## Order Splitting by Seller

When a customer checks out a cart containing items from multiple sellers (or a mix of first-party and third-party items), the `Spree::Carts::Complete` workflow partitions the cart into per-seller child orders grouped under a single `Spree::OrderGroup` (`[spree/core/app/workflows/spree/carts/complete.rb:24]`, `[spree/core/spec/workflows/spree/carts/complete_split_spec.rb:4-6]()`).

### Three-Phase Completion Pipeline

The completion workflow executes in three distinct phases with explicit transaction boundaries (`[spree/core/app/workflows/spree/carts/complete.rb:7-17]()`):

1. **PREPARE (Locked Transaction)**: Replays completed orders, enforces Time-To-Live (TTL) guards (`Spree::Cart::COMPLETING_CLAIM_TTL`), recalculates totals in-lock, verifies expected totals, validates contract prices and inventory, marks the cart as completing, and creates draft orders/copies linked via `orders.cart_id` (`[spree/core/app/workflows/spree/carts/complete.rb:48-56]()`).
2. **PAYMENT (External Step)**: Processes payment gateways outside of the database transaction (`[spree/core/app/workflows/spree/carts/complete.rb:58]()`). Offline payment methods collapse into finalization.
3. **FINALIZE (Dedicated Transaction)**: Updates inventory levels, increments counters, transitions draft status to placed, stamps `completed_at`, and triggers post-commit event subscribers (`[spree/core/app/workflows/spree/carts/complete.rb:15-16]()`).

```mermaid
sequenceDiagram
    participant C as "Customer"
    participant W as "Spree::Carts::Complete"
    participant L as "Cart Lock"
    participant G as "Spree::OrderGroup"
    participant O as "Spree::Order (Per Seller)"

    C->>W: call(cart: cart)
    W->>L: with_lock do
    L->>L: guard_concurrent_completion & recalculate_in_lock
    L->>L: create_draft_order (split by seller)
    L-->>W: Draft orders / OrderGroup
    W->>G: finalize_completion
    G->>O: instantiate per-seller orders
    O-->>C: Success (OrderGroup or Order)
```
**Figure 2:** Cart completion and order-splitting sequence.

**Sources:** [spree/core/app/workflows/spree/carts/complete.rb:7-71](), [spree/core/spec/workflows/spree/carts/complete_split_spec.rb:4-62]()

---

## Commission Rates and Rules

The platform operator defines commissions deducted from seller earnings. Commissions can be configured globally, per seller, or per product category/variant through `Spree::CommissionRate` and `Spree::CommissionRule`.

- **Tax on Commission**: Managed via store preferences such as `default_commission_tax_rate` (`[docs/developer/how-to/build-a-marketplace.mdx:101]()`).
- **Calculation**: Applied during earnings generation (`Spree::SellerTransfer`), subtracting the platform's commission fee and applicable commission taxes from the seller's gross line item total (`[spree/core/app/workflows/spree/seller_transfers/reverse.rb:130-151]()`).

**Sources:** [docs/developer/how-to/build-a-marketplace.mdx:101-110]()

---

## Seller Transfers, Reversals, and Payout Sweeps

Seller compensation operates on a two-level ledger: **transfers** credited upon fulfillment, and **payouts** sweeping transfers into bank deposits (`[spree/core/app/models/spree/seller_transfer.rb:4-10]()`).

### 1. Seller Transfers (`Spree::SellerTransfer`)
Created when goods ship (or immediately for digital orders). The ledger entry records net earnings, payment-source agnostic of store credits or gift cards (`[spree/core/app/models/spree/seller_transfer.rb:12-16]()`). Statuses include `:pending`, `:processing`, `:completed`, `:failed`, and `:unresolved` (`[spree/core/app/models/spree/seller_transfer.rb:76]()`).

### 2. Refund Reversals (`Spree::SellerTransfers::Reverse`)
When an order is refunded, `Spree::SellerTransfers::Reverse` creates a negative reversal row (`kind: 'refund_reversal'`) tied to the `Spree::Refund` (`[spree/core/app/workflows/spree/seller_transfers/reverse.rb:25-36]()`). It scales the clawback based on attributed line items or order ratios, ensuring commission and platform-remitted tax shares are correctly unwound (`[spree/core/app/workflows/spree/seller_transfers/reverse.rb:85-151]()`).

### 3. Payout Sweeps (`Spree::SellerPayouts::Sweep`)
The sweep workflow gathers confirmed, unsettled transfers (`Spree::SellerTransfer.unsettled`) for a given seller and currency, batches them into a `Spree::SellerPayout`, and invokes the payout provider (`[spree/core/app/workflows/spree/seller_payouts/sweep.rb:5-12, 33-46]()`).

```mermaid
graph TD
    A["Spree::Order (Fulfilled)"] --> B["Spree::SellerTransfer (earning)"]
    C["Spree::Refund"] --> D["Spree::SellerTransfers::Reverse"]
    D --> E["Spree::SellerTransfer (refund_reversal)"]
    B --> F["Spree::SellerPayouts::Sweep"]
    E --> F
    F --> G["Spree::SellerPayout"]
    G --> H["SpreeStripe::PayoutProvider"]
```
**Figure 3:** Ledger lifecycle from transfer creation to payout sweep.

**Sources:** [spree/core/app/models/spree/seller_transfer.rb:4-10](), [spree/core/app/workflows/spree/seller_transfers/reverse.rb:25-36](), [spree/core/app/workflows/spree/seller_payouts/sweep.rb:33-46]()

---

## Stripe Connect Integration

The `SpreeStripe::PayoutProvider` (`[spree/providers/stripe/app/models/spree_stripe/payout_provider.rb:24]()`) and `SpreeStripe::Gateway::Connect` concern (`[spree/providers/stripe/app/models/spree_stripe/gateway/connect.rb:18]()`) implement Stripe Connect Express onboarding and automated transfers.

### Key Architectural Elements

- **Source Transaction Linking**: Transfers reference the customer's actual charge (`source_transaction`) so funds move immediately upon charge settlement without requiring platform float (`[spree/providers/stripe/app/models/spree_stripe/payout_provider.rb:8-11]()`).
- **Express Onboarding**: Sellers complete identity and bank verification through Stripe-hosted onboarding flows initiated via `SpreeStripe::PayoutProvider#onboarding_url` (`[spree/providers/stripe/app/models/spree_stripe/payout_provider.rb:79-84]()`).
- **Connect Webhooks**: Listens to `account.updated`, `payout.paid`, and `payout.failed` events on a dedicated Connect webhook endpoint (`[spree/providers/stripe/app/models/spree_stripe/gateway/connect.rb:25-29, 96]()`).

```mermaid
sequenceDiagram
    participant S as "Spree::Seller"
    participant P as "SpreeStripe::PayoutProvider"
    participant G as "SpreeStripe::Gateway::Connect"
    participant St as "Stripe API"

    S->>P: Request onboarding URL
    P->>G: create_connect_account_link()
    G->>St: Stripe::AccountLink.create(...)
    St-->>G: Hosted onboarding URL
    G-->>S: Redirect to Stripe Express
    St->>G: Webhook: account.updated (payouts_enabled=true)
    G->>S: Update payouts_enabled_at & execute pending transfers
```
**Figure 4:** Stripe Connect onboarding and webhook verification flow.

**Sources:** [spree/providers/stripe/app/models/spree_stripe/payout_provider.rb:24-90](), [spree/providers/stripe/app/models/spree_stripe/gateway/connect.rb:18-53]()

---

# Page: B2B and Wholesale

# B2B and Wholesale

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/reviews-plans.md](.claude/commands/reviews-plans.md)
- [.claude/commands/update-plan.md](.claude/commands/update-plan.md)
- [docs/plans/6.0-6.1-b2b-payment-terms.md](docs/plans/6.0-6.1-b2b-payment-terms.md)
- [docs/plans/6.0-b2b-company-self-registration.md](docs/plans/6.0-b2b-company-self-registration.md)
- [docs/plans/6.0-b2b-customer-po-numbers.md](docs/plans/6.0-b2b-customer-po-numbers.md)
- [docs/plans/6.0-b2b-quantity-rules.md](docs/plans/6.0-b2b-quantity-rules.md)
- [docs/plans/6.0-b2b-wholesale-shipping.md](docs/plans/6.0-b2b-wholesale-shipping.md)
- [docs/plans/6.0-catalog-agreement-rework.md](docs/plans/6.0-catalog-agreement-rework.md)
- [docs/plans/6.0-draft-order-negotiation-mechanics.md](docs/plans/6.0-draft-order-negotiation-mechanics.md)
- [docs/plans/6.0-inventory-operations.md](docs/plans/6.0-inventory-operations.md)
- [docs/plans/6.0-shipping-labels-and-deliveries.md](docs/plans/6.0-shipping-labels-and-deliveries.md)
- [docs/plans/6.1-b2b-order-documents.md](docs/plans/6.1-b2b-order-documents.md)
- [docs/plans/6.1-exchange-rates.md](docs/plans/6.1-exchange-rates.md)
- [docs/plans/6.1-marketplace-message-relay.md](docs/plans/6.1-marketplace-message-relay.md)
- [docs/plans/6.1-order-change-substrate.md](docs/plans/6.1-order-change-substrate.md)
- [docs/plans/6.1-order-stages.md](docs/plans/6.1-order-stages.md)
- [docs/plans/6.1-product-market-availability.md](docs/plans/6.1-product-market-availability.md)
- [docs/plans/6.1-vies-vat-validation.md](docs/plans/6.1-vies-vat-validation.md)
- [docs/plans/_template.md](docs/plans/_template.md)
- [packages/dashboard-ui/src/spree/bulk-price-table.tsx](packages/dashboard-ui/src/spree/bulk-price-table.tsx)
- [packages/dashboard-ui/src/spree/product-membership-list.tsx](packages/dashboard-ui/src/spree/product-membership-list.tsx)
- [packages/dashboard/src/components/spree/bulk-price-editor/bulk-price-editor-dialog.tsx](packages/dashboard/src/components/spree/bulk-price-editor/bulk-price-editor-dialog.tsx)
- [packages/dashboard/src/components/spree/bulk-price-editor/bulk-price-editor.tsx](packages/dashboard/src/components/spree/bulk-price-editor/bulk-price-editor.tsx)
- [packages/dashboard/src/components/spree/catalog-price-columns.tsx](packages/dashboard/src/components/spree/catalog-price-columns.tsx)
- [packages/dashboard/src/components/spree/catalog-pricing-fields.tsx](packages/dashboard/src/components/spree/catalog-pricing-fields.tsx)
- [packages/dashboard/src/components/spree/price-list-editors/price-list-form.tsx](packages/dashboard/src/components/spree/price-list-editors/price-list-form.tsx)
- [packages/dashboard/src/hooks/use-catalogs.ts](packages/dashboard/src/hooks/use-catalogs.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/products/catalogs/$catalogId.tsx](packages/dashboard/src/routes/_authenticated/$storeId/products/catalogs/$catalogId.tsx)
- [packages/dashboard/src/schemas/catalog.test.ts](packages/dashboard/src/schemas/catalog.test.ts)
- [packages/dashboard/src/schemas/catalog.ts](packages/dashboard/src/schemas/catalog.ts)
- [spree/api/app/controllers/spree/api/v3/admin/catalogs_controller.rb](spree/api/app/controllers/spree/api/v3/admin/catalogs_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/price_lists_controller.rb](spree/api/app/controllers/spree/api/v3/admin/price_lists_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/prices_controller.rb](spree/api/app/controllers/spree/api/v3/admin/prices_controller.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/catalogs_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/catalogs_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/prices_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/prices_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/catalogs_spec.rb](spree/api/spec/integration/spree/api/v3/admin/catalogs_spec.rb)
- [spree/core/app/models/spree/catalog.rb](spree/core/app/models/spree/catalog.rb)
- [spree/core/app/models/spree/catalog_assignment.rb](spree/core/app/models/spree/catalog_assignment.rb)
- [spree/core/app/models/spree/catalog_price.rb](spree/core/app/models/spree/catalog_price.rb)
- [spree/core/app/models/spree/price.rb](spree/core/app/models/spree/price.rb)
- [spree/core/app/models/spree/price_adjustment_tier.rb](spree/core/app/models/spree/price_adjustment_tier.rb)
- [spree/core/app/models/spree/price_list.rb](spree/core/app/models/spree/price_list.rb)
- [spree/core/app/models/spree/pricing_provider/internal.rb](spree/core/app/models/spree/pricing_provider/internal.rb)
- [spree/core/app/services/spree/catalogs/resolve_prices.rb](spree/core/app/services/spree/catalogs/resolve_prices.rb)
- [spree/core/app/services/spree/prices/bulk_upsert.rb](spree/core/app/services/spree/prices/bulk_upsert.rb)
- [spree/core/app/services/spree/products/for_context.rb](spree/core/app/services/spree/products/for_context.rb)
- [spree/core/app/workflows/spree/price_lists/create.rb](spree/core/app/workflows/spree/price_lists/create.rb)
- [spree/core/app/workflows/spree/price_lists/update.rb](spree/core/app/workflows/spree/price_lists/update.rb)
- [spree/core/spec/lib/spree/core/pricing/catalog_pricing_spec.rb](spree/core/spec/lib/spree/core/pricing/catalog_pricing_spec.rb)
- [spree/core/spec/models/spree/catalog_spec.rb](spree/core/spec/models/spree/catalog_spec.rb)
- [spree/core/spec/models/spree/price_adjustment_tier_spec.rb](spree/core/spec/models/spree/price_adjustment_tier_spec.rb)
- [spree/core/spec/models/spree/price_list_spec.rb](spree/core/spec/models/spree/price_list_spec.rb)
- [spree/core/spec/models/spree/price_spec.rb](spree/core/spec/models/spree/price_spec.rb)
- [spree/core/spec/services/spree/catalogs/resolve_prices_spec.rb](spree/core/spec/services/spree/catalogs/resolve_prices_spec.rb)
- [spree/core/spec/services/spree/prices/bulk_upsert_spec.rb](spree/core/spec/services/spree/prices/bulk_upsert_spec.rb)
- [spree/core/spec/workflows/spree/price_lists/write_spec.rb](spree/core/spec/workflows/spree/price_lists/write_spec.rb)

</details>



## Purpose and Scope

This document details Spree Commerce's B2B and wholesale architecture, covering companies and organizational hierarchies, catalog agreements, negotiated price lists and volume tiers, customer groups, tax exemptions, quantity rules, payment terms, and gated sales channels. It bridges conceptual domain models with concrete Ruby classes in `spree_core`, API controllers in `spree_api`, and React admin components in `@spree/dashboard`.

**Sources:** [spree/core/app/models/spree/catalog.rb:1-20](), [spree/core/app/models/spree/price_list.rb:1-22]()

---

## Companies, Memberships, and Hierarchies

B2B commerce in Spree models buyers as organizational hierarchies (`Spree::Company` and tree ancestors/descendants). Catalogs and pricing agreements bind to companies or customer groups through `Spree::CatalogAssignment`.

```mermaid
graph TB
    subgraph "Natural Language Space: Company Hierarchy & Assignments"
        CompanyNode["Company / Division Node<br/>Spree::Company"] -->|self_and_ancestors| Ancestors["Ancestor Tree"]
        CompanyNode -->|has_many| Assignments["Catalog Assignments<br/>Spree::CatalogAssignment"]
        Assignments -->|belongs_to| Catalog["Catalog Agreement<br/>Spree::Catalog"]
    end

    subgraph "Code Entity Space: Models & Methods"
        CompanyClass["Spree::Company"] -->|calls| ForCompany["Spree::Catalog.for_company(company)"]
        CatalogClass["Spree::Catalog"] -->|calls| GroupsForCompany["Spree::Catalog.groups_for_company(company)"]
        AssignmentClass["Spree::CatalogAssignment"] -->|validates| StoreMatch["Same-Store Validation"]
    end

    CompanyNode -.-> CompanyClass
    Assignments -.-> AssignmentClass
    Catalog -.-> CatalogClass
```

**Implementation Details:**
- **Company Subtrees:** `Spree::Catalog.groups_for_company` inspects a company's node and its ancestors (`company.self_and_ancestors`) to resolve applicable catalogs nearest-first [spree/core/app/models/spree/catalog.rb:112-135]().
- **Exclusive Audience Resolution:** Company subtrees and customer groups do not combine. Company buyers resolve via organizational assignment; customer group buyers resolve via group membership; channel defaults serve as fallbacks [spree/core/app/models/spree/catalog.rb:5-15]().

**Sources:** [spree/core/app/models/spree/catalog.rb:1-135]()

---

## Catalogs and Catalog Agreements

A `Spree::Catalog` represents a product assortment with optional pricing rules shown to specific audiences (companies or customer groups) [spree/core/app/models/spree/catalog.rb:3-6](). 

```mermaid
graph TB
    subgraph "Natural Language Space: Catalog & Price List Binding"
        CatalogModel["Spree::Catalog"] -->|has_one| PriceListModel["Spree::PriceList"]
        PriceListModel -->|belongs_to| CatalogModel
        CatalogModel -->|has_many| CatalogProducts["Spree::CatalogProduct"]
        CatalogModel -->|has_many| QuantityRules["Spree::CatalogQuantityRule"]
        CatalogModel -->|has_many| OrderMinimums["Spree::CatalogOrderMinimum"]
    end

    subgraph "Code Entity Space: Workflows & Controllers"
        CatalogController["Spree::Api::V3::Admin::CatalogsController"] -->|uses| UpdateWorkflow["Spree::PriceLists::Update"]
        PriceListModel -->|after_save| ApplyPendingPriceList["Spree::Catalog#apply_pending_price_list"]
        PriceListModel -->|validates| ValidateSameStore["price_list_in_same_store"]
    end

    CatalogModel -.-> CatalogController
    PriceListModel -.-> UpdateWorkflow
```

**Catalog Lifecycle and Pricing Modes:**
- **Pricing Modes:** Catalogs can operate in `base` mode (no owned list; standard pricing with gated visibility), `automatic` mode (percentage markup/markdown derived from base prices), or `fixed` mode (merchant-curated explicit prices) [packages/dashboard/src/schemas/catalog.ts:26-32]().
- **Lifecycle Management:** Catalogs start inactive and transition through `Catalogs::Activate` and `Catalogs::Deactivate` service workflows [spree/core/app/models/spree/catalog.rb:32-35]().

**Sources:** [spree/core/app/models/spree/catalog.rb:1-76](), [packages/dashboard/src/schemas/catalog.ts:1-65]()

---

## Negotiated Price Lists and Volume Tiers

Price lists (`Spree::PriceList`) manage explicit or derived pricing rules, percentage adjustments, and volume quantity tiers [spree/core/app/models/spree/price_list.rb:1-35]().

```mermaid
graph TB
    subgraph "Natural Language Space: Volume Pricing & Bulk Upsert"
        PriceList["Spree::PriceList"] -->|has_many| Prices["Spree::Price"]
        PriceList -->|has_many| Tiers["Spree::PriceAdjustmentTier"]
        Prices -->|min_quantity| VolumeBreaks["Quantity Breaks (1, 10, 50...)"]
    end

    subgraph "Code Entity Space: Services & Workflows"
        BulkUpsert["Spree::Prices::BulkUpsert"] -->|upsert_all| PriceTable["spree_prices table"]
        UpdateWorkflow["Spree::PriceLists::Update"] -->|calls| BulkUpsert
        PriceModel["Spree::Price"] -->|validates| LadderValidations["ladder_does_not_rise / breaks_within_cap"]
    end

    PriceList -.-> UpdateWorkflow
    Prices -.-> BulkUpsert
    Tiers -.-> PriceModel
```

**Volume Pricing Implementation:**
- **Bulk Upsert:** `Spree::Prices::BulkUpsert` processes flat arrays of price updates in split batches (base prices vs overrides) to target partial unique indexes without constraint violations [spree/core/app/services/spree/prices/bulk_upsert.rb:1-30]().
- **Break Validation:** `Spree::Price` enforces a maximum break cap (`MAXIMUM_BREAKS_PER_VARIANT = 10`) and ensures that unit prices do not increase with larger order quantities (`ladder_does_not_rise`) [spree/core/app/models/spree/price.rb:24-65]().

**Sources:** [spree/core/app/models/spree/price_list.rb:1-115](), [spree/core/app/services/spree/prices/bulk_upsert.rb:1-114](), [spree/core/app/models/spree/price.rb:1-65]()

---

## Customer Groups and Tax Exemptions

Customer groups (`Spree::CustomerGroup`) segregate buyers into commercial segments (e.g., Wholesale, VIP, Government). Tax exemptions and VAT validation rules integrate with customer accounts and catalog agreements for B2B tax compliance.

- **Segmentation:** Assignments link customers and customer groups to specific catalogs and price lists.
- **Exemptions:** Tax providers (such as internal tax calculators or Avalara integration) check customer exemption flags and VAT identification numbers during checkout order recalculation.

**Sources:** [spree/core/app/models/spree/catalog.rb:5-15]()

---

## Quantity Rules, Order Minimums, and Payment Terms

Catalogs support commercial terms enforced at the cart and checkout boundaries:
- **Quantity Rules:** `Spree::CatalogQuantityRule` enforces minimum order quantities (`minimum_order_quantity`) and order multiples (`order_multiple`) [spree/core/app/models/spree/catalog.rb:53-63]().
- **Order Minimums:** `Spree::CatalogOrderMinimum` enforces currency-specific minimum monetary thresholds per agreement [spree/core/app/models/spree/catalog.rb:58-60]().
- **Payment Terms:** B2B channels support payment terms (Net 30, Net 60, Purchase Order references) configured via store and customer account settings.

**Sources:** [spree/core/app/models/spree/catalog.rb:50-65]()

---

## Gated Channels and Access Control

Gated channels restrict storefront discovery and purchasing capabilities until authentication and authorization succeed [spree/core/app/models/spree/catalog.rb:5-15]().

- **Channel Scoping:** `Spree::Store` and market channels restrict catalog visibility [spree/core/app/models/spree/catalog.rb:96-98]().
- **API Authorization:** API endpoints under `/api/v3/admin/price_lists` and catalogs require proper product scopes and CanCanCan ability checks [spree/api/app/controllers/spree/api/v3/admin/price_lists_controller.rb:15-20]().

**Sources:** [spree/api/app/controllers/spree/api/v3/admin/price_lists_controller.rb:1-85](), [spree/core/app/models/spree/catalog.rb:1-100]()

---

# Page: Multi-Tenant SaaS

# Multi-Tenant SaaS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/core-concepts/delivery-setup.mdx](docs/developer/core-concepts/delivery-setup.mdx)
- [docs/developer/core-concepts/freight.mdx](docs/developer/core-concepts/freight.mdx)
- [docs/developer/core-concepts/fulfillments.mdx](docs/developer/core-concepts/fulfillments.mdx)
- [docs/developer/how-to/custom-document-numbers.mdx](docs/developer/how-to/custom-document-numbers.mdx)
- [docs/developer/how-to/custom-stock-splitter.mdx](docs/developer/how-to/custom-stock-splitter.mdx)
- [docs/developer/multi-tenant/configuration.mdx](docs/developer/multi-tenant/configuration.mdx)
- [docs/developer/multi-tenant/quickstart.mdx](docs/developer/multi-tenant/quickstart.mdx)
- [docs/integrations/shipping/easypost.mdx](docs/integrations/shipping/easypost.mdx)
- [docs/user/settings/metafields.mdx](docs/user/settings/metafields.mdx)
- [packages/admin-sdk/src/types/generated/PackageType.ts](packages/admin-sdk/src/types/generated/PackageType.ts)
- [packages/admin-sdk/src/types/generated/Store.ts](packages/admin-sdk/src/types/generated/Store.ts)
- [packages/admin-sdk/src/types/params/StoreUpdateParams.ts](packages/admin-sdk/src/types/params/StoreUpdateParams.ts)
- [packages/dashboard-core/src/pages/package-types.tsx](packages/dashboard-core/src/pages/package-types.tsx)
- [packages/dashboard-core/src/schemas/package-type.ts](packages/dashboard-core/src/schemas/package-type.ts)
- [packages/dashboard/e2e/customers.spec.ts](packages/dashboard/e2e/customers.spec.ts)
- [packages/dashboard/e2e/store-settings.spec.ts](packages/dashboard/e2e/store-settings.spec.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/customers/$customerId.tsx](packages/dashboard/src/routes/_authenticated/$storeId/customers/$customerId.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/store.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/store.tsx)
- [packages/dashboard/src/schemas/store.ts](packages/dashboard/src/schemas/store.ts)
- [packages/seller-sdk/src/types/generated/PackageType.ts](packages/seller-sdk/src/types/generated/PackageType.ts)
- [spree/api/app/controllers/concerns/spree/api/v3/params_normalizer.rb](spree/api/app/controllers/concerns/spree/api/v3/params_normalizer.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/scoped_authorization.rb](spree/api/app/controllers/concerns/spree/api/v3/scoped_authorization.rb)
- [spree/api/app/controllers/spree/api/v3/admin/me_controller.rb](spree/api/app/controllers/spree/api/v3/admin/me_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/package_types_controller.rb](spree/api/app/controllers/spree/api/v3/admin/package_types_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/store_controller.rb](spree/api/app/controllers/spree/api/v3/admin/store_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/tags_controller.rb](spree/api/app/controllers/spree/api/v3/admin/tags_controller.rb)
- [spree/api/app/serializers/spree/api/v3/admin/package_type_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/package_type_serializer.rb)
- [spree/api/app/serializers/spree/api/v3/admin/store_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/store_serializer.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/admin/store_context_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/admin/store_context_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/me_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/me_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/store_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/store_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/tags_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/tags_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/params_normalizer_spec.rb](spree/api/spec/controllers/spree/api/v3/params_normalizer_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/scoped_authorization_spec.rb](spree/api/spec/controllers/spree/api/v3/scoped_authorization_spec.rb)
- [spree/api/spec/requests/spree/api/v3/admin/oauth_access_spec.rb](spree/api/spec/requests/spree/api/v3/admin/oauth_access_spec.rb)
- [spree/api/spec/tools/spree/agent_tools/reporting_tools_spec.rb](spree/api/spec/tools/spree/agent_tools/reporting_tools_spec.rb)
- [spree/core/app/models/concerns/spree/stores/setup.rb](spree/core/app/models/concerns/spree/stores/setup.rb)
- [spree/core/app/models/spree/channel/gating.rb](spree/core/app/models/spree/channel/gating.rb)
- [spree/core/app/models/spree/store.rb](spree/core/app/models/spree/store.rb)
- [spree/core/app/services/spree/tags/bulk_add.rb](spree/core/app/services/spree/tags/bulk_add.rb)
- [spree/core/lib/tasks/backfill_tagging_tenants.rake](spree/core/lib/tasks/backfill_tagging_tenants.rake)
- [spree/core/lib/tasks/product_tag_tenants.rake](spree/core/lib/tasks/product_tag_tenants.rake)
- [spree/core/spec/lib/spree/agent_tools/context_spec.rb](spree/core/spec/lib/spree/agent_tools/context_spec.rb)
- [spree/core/spec/lib/tasks/backfill_tagging_tenants_spec.rb](spree/core/spec/lib/tasks/backfill_tagging_tenants_spec.rb)
- [spree/core/spec/lib/tasks/product_tag_tenants_spec.rb](spree/core/spec/lib/tasks/product_tag_tenants_spec.rb)
- [spree/core/spec/models/spree/channel/gating_spec.rb](spree/core/spec/models/spree/channel/gating_spec.rb)
- [spree/core/spec/models/spree/store_spec.rb](spree/core/spec/models/spree/store_spec.rb)
- [spree/core/spec/services/spree/tags/bulk_add_spec.rb](spree/core/spec/services/spree/tags/bulk_add_spec.rb)

</details>



This page documents Spree's multi-tenant architecture, which enables building white-label SaaS platforms, franchise networks, and multi-brand eCommerce operations where each tenant operates as an independent store with isolated data, separate domains, and centralized platform management.

**Scope**: This page focuses on the technical implementation of multi-tenant capabilities provided by the `spree_enterprise` and `spree_multi_tenant` Enterprise Edition gems [docs/developer/multi-tenant/quickstart.mdx:8-16](). For multi-store capabilities (multiple brands sharing resources), see [Stores, Markets and Channels](#3.8). For multi-vendor marketplace capabilities, see [Multi-Vendor Marketplace](#5.1).

## Multi-Store vs Multi-Tenant

Spree supports two distinct models for operating multiple storefronts:

| Aspect | Multi-Store | Multi-Tenant |
|--------|-------------|--------------|
| **Use Case** | Multiple brands or locales under one organization | Independent merchants/franchises on shared infrastructure |
| **Product Catalog** | Shared across stores | Isolated per tenant |
| **Admin Users** | Shared admin accounts | Isolated admin accounts per tenant |
| **Customer Accounts** | Can be shared or isolated | Fully isolated per tenant |
| **Database** | Shared tables | Scoped/partitioned data |
| **Licensing** | Open source | Enterprise Edition required [docs/developer/multi-tenant/quickstart.mdx:8-9]() |

**Multi-Store** setup is recommended for running multiple brands or multiple language versions of the same store. **Multi-Tenant** allows for the creation of a SaaS application where each tenant effectively has their own Spree instance within a shared environment [docs/developer/multi-tenant/quickstart.mdx:11-17]().

Sources: [docs/developer/multi-tenant/quickstart.mdx:6-17]()

## Architecture Overview

### Natural Language to Code Entity Space: Request Resolution

```mermaid
graph TB
    subgraph "DNS Layer"
        Wildcard["*.platform.com<br/>(Wildcard DNS)"]
        Custom["brand-x.com<br/>(Custom Domain)"]
    end
    
    subgraph "Middleware Layer"
        MTMiddleware["SpreeMultiTenant::Middleware"]
        Resolver["Tenant Resolver Logic"]
    end
    
    subgraph "Code Entity Space"
        StoreModel["Spree::Store"]
        CurrentTenant["Spree::Current.tenant"]
    end
    
    subgraph "Isolated Scopes"
        TenantA["Tenant A Context<br/>(store_id: 1)"]
        TenantB["Tenant B Context<br/>(store_id: 2)"]
    end
    
    Wildcard --> MTMiddleware
    Custom --> MTMiddleware
    MTMiddleware --> Resolver
    Resolver -->|Queries| StoreModel
    StoreModel -->|Sets| CurrentTenant
    CurrentTenant --> TenantA
    CurrentTenant --> TenantB
```

The multi-tenant architecture uses a single application instance serving multiple isolated tenants. Each HTTP request is routed to the appropriate tenant based on domain/subdomain resolution. `SpreeMultiTenant` logic establishes the current tenant context via `Spree::Current.tenant`, scoping all database queries and operations to that tenant's store record [spree/core/app/models/spree/store.rb:6-28]().

Sources: [docs/developer/multi-tenant/quickstart.mdx:11-23]()

## Tenant Isolation Model

### Natural Language to Code Entity Space: Data Partitioning

```mermaid
graph TB
    subgraph "Tenant-Scoped Models"
        Product["Spree::Product"]
        Order["Spree::Order"]
        Customer["Spree::User"]
    end
    
    subgraph "Global/Shared Models"
        Admin["Spree::AdminUser"]
        Country["Spree::Country"]
    end
    
    subgraph "Logic Layer"
        Concern["SpreeMultiTenant::CustomerUserConcern"]
        Scope["default_scope { where(store_id: Current.store_id) }"]
    end
    
    subgraph "Database Tables"
        DBTable["Table Rows<br/>(store_id column)"]
    end
    
    Product --> Scope
    Order --> Scope
    Customer --> Concern
    Concern --> Scope
    Scope --> DBTable
    Admin -.->|Cross-Tenant Access| DBTable
```

**Tenant Scoping Strategy**

Spree Multi-Tenant uses a **discriminator column approach** where tenant-scoped models include a `store_id` foreign key referencing `Spree::Store` [spree/core/app/models/spree/store.rb:6-7](). All queries for tenant-specific data are automatically scoped using Rails' `default_scope` mechanism [spree/core/spec/models/spree/store_spec.rb:33-42]().

**Key Characteristics**:
- **Single Database**: All tenants share the same database with data partitioned by `store_id`.
- **Customer Isolation**: `Spree::User` accounts are strictly tenant-scoped. The gem injects `SpreeMultiTenant::CustomerUserConcern` to handle tenant-specific email uniqueness [docs/developer/multi-tenant/quickstart.mdx:12-24]().
- **Cross-Tenant Admin**: `Spree::AdminUser` classes are shared across tenants, allowing staff and super-admins to manage multiple tenants from a single panel [docs/developer/multi-tenant/quickstart.mdx:14-23]().

Sources: [docs/developer/multi-tenant/quickstart.mdx:11-24](), [spree/core/app/models/spree/store.rb:6-42]()

## Configuration and Environment Setup

To deploy Spree in a multi-tenant environment, licensing credentials and root domain routing must be configured [docs/developer/multi-tenant/quickstart.mdx:32-36]().

### Prerequisites & Gemfile Configuration

Multi-tenancy requires the Spree Enterprise Edition license [docs/developer/multi-tenant/quickstart.mdx:7-9](). Configure your `server/Gemfile` to fetch licensed gems from Keygen [docs/developer/multi-tenant/quickstart.mdx:53-60]():

```ruby
source "https://license:#{ENV['KEYGEN_LICENSE_KEY']}@rubygems.pkg.keygen.sh/#{ENV['KEYGEN_ACCOUNT_ID']}" do
  gem 'spree_enterprise'
  gem 'spree_multi_tenant'
end
```

### Root Domain and Subdomain Routing

Multi-tenant applications are configured to use subdomains for each tenant (e.g., `tenant1.example.com`, `tenant2.example.com`). Define `Spree.root_domain` in `config/initializers/spree.rb` [docs/developer/multi-tenant/quickstart.mdx:153-167]():

```ruby
Spree.root_domain = ENV.fetch('SPREE_ROOT_DOMAIN', 'lvh.me')
```

<Warning>
`localhost` cannot be used as a cookie domain by browsers. The session cookie set on `store1.localhost` is rejected and never sent back, resulting in dropped sessions across subdomains and CSRF failures. Use `lvh.me` or `localtest.me` for local development, as both resolve to `127.0.0.1` and support cross-subdomain cookies [docs/developer/multi-tenant/quickstart.mdx:171-176]().
</Warning>

Sources: [docs/developer/multi-tenant/quickstart.mdx:1-176]()

## Database Migration and Backfill Tasks

When introducing tenant scoping or adding new tenant-partitioned attributes (such as product tags or metadata configurations), backfill rake tasks ensure legacy data is correctly associated with a default or target store ID [spree/core/lib/tasks/backfill_tagging_tenants.rake:1-15]().

### Backfill Task Architecture

Tasks such as `spree:backfill_tagging_tenants` or `spree:product_tag_tenants` iterate through unassigned resource records and assign them to the default store instance (`Spree::Store.default`) or resolve ownership via associations [spree/core/spec/lib/tasks/backfill_tagging_tenants_spec.rb:1-30]().

```mermaid
graph LR
    Task["Rake Task<br/>spree:backfill_tagging_tenants"] --> Fetch["Find Records where store_id IS NULL"]
    Fetch --> Resolve["Resolve via Parent Association<br/>(e.g., product.store_id)"]
    Resolve --> Fallback["Fallback to Spree::Store.default"]
    Fallback --> Persist["Update store_id in Batches"]
```

Sources: [spree/core/lib/tasks/backfill_tagging_tenants.rake:1-25](), [spree/core/spec/lib/tasks/backfill_tagging_tenants_spec.rb:1-35]()

## Super-Admin Operation and Tenant Management

The super-admin (platform owner) has ultimate oversight and control over the network of tenants and platform-wide configurations [spree/core/app/models/spree/store.rb:12-25]().

| Capability | Description | Control Spectrum |
|------------|-------------|------------------|
| **Tenant Management** | Provision and configure tenant stores with global settings [spree/core/app/models/spree/store.rb:5-28](). | Full Control to Full Freedom |
| **Master Catalog** | Offer a centralized product catalog or allow independent catalogs per store [spree/core/spec/models/spree/store_spec.rb:33-42](). | Centralized curation vs Independent creation |
| **Billing Models** | Implement per-tenant billing via subscriptions or transaction commissions (`default_commission_tax_rate`) [spree/core/app/models/spree/store.rb:74-82](). | Centralized platform fees vs Tenant-managed billing |
| **Payments** | Act as Merchant of Record or allow tenant-specific payment/payout providers (`payout_provider`) [spree/core/app/models/spree/store.rb:106-112](). | Centralized processing vs Individual integrations |
| **API Management** | Issue API keys for tenant-level integrations and control scopes via `Spree::Api::V3::ScopedAuthorization` [spree/api/app/controllers/concerns/spree/api/v3/scoped_authorization.rb:1-18](). | Centralized monitoring vs Tenant autonomy |

Sources: [spree/core/app/models/spree/store.rb:1-127](), [spree/api/app/controllers/concerns/spree/api/v3/scoped_authorization.rb:1-35]()

---

# Page: Integration and Extensibility

# Integration and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/core-concepts/addresses.mdx](docs/developer/core-concepts/addresses.mdx)
- [docs/developer/core-concepts/events.mdx](docs/developer/core-concepts/events.mdx)
- [docs/developer/core-concepts/webhooks.mdx](docs/developer/core-concepts/webhooks.mdx)
- [docs/developer/customization/configuration.mdx](docs/developer/customization/configuration.mdx)
- [docs/developer/customization/quickstart.mdx](docs/developer/customization/quickstart.mdx)
- [docs/developer/dashboard/plugins/scaffolding.mdx](docs/developer/dashboard/plugins/scaffolding.mdx)
- [docs/developer/tutorial/events.mdx](docs/developer/tutorial/events.mdx)
- [docs/images/integrations/google-tag-manager/1.integrations_tab.png](docs/images/integrations/google-tag-manager/1.integrations_tab.png)
- [docs/images/integrations/google-tag-manager/2.gtm_form.png](docs/images/integrations/google-tag-manager/2.gtm_form.png)
- [docs/images/integrations/google-tag-manager/3.gtm_id.png](docs/images/integrations/google-tag-manager/3.gtm_id.png)
- [docs/images/integrations/logos/Spree-Admin-SSO.png](docs/images/integrations/logos/Spree-Admin-SSO.png)
- [docs/images/integrations/logos/Spree-Social-Login.png](docs/images/integrations/logos/Spree-Social-Login.png)
- [docs/images/integrations/logos/google_tag_manager.png](docs/images/integrations/logos/google_tag_manager.png)
- [docs/images/integrations/logos/razorpay.png](docs/images/integrations/logos/razorpay.png)
- [docs/images/integrations/meilisearch/logo.svg](docs/images/integrations/meilisearch/logo.svg)
- [docs/integrations/analytics/google-analytics.mdx](docs/integrations/analytics/google-analytics.mdx)
- [docs/integrations/analytics/google-tag-manager.mdx](docs/integrations/analytics/google-tag-manager.mdx)
- [docs/integrations/integrations.mdx](docs/integrations/integrations.mdx)
- [docs/integrations/marketing/klaviyo.mdx](docs/integrations/marketing/klaviyo.mdx)
- [docs/integrations/payments/adyen.mdx](docs/integrations/payments/adyen.mdx)
- [docs/integrations/payments/paypal.mdx](docs/integrations/payments/paypal.mdx)
- [docs/integrations/payments/razorpay.mdx](docs/integrations/payments/razorpay.mdx)
- [docs/integrations/payments/stripe.mdx](docs/integrations/payments/stripe.mdx)
- [docs/integrations/search/meilisearch.mdx](docs/integrations/search/meilisearch.mdx)
- [docs/integrations/tax/avalara.mdx](docs/integrations/tax/avalara.mdx)
- [packages/cli/src/commands/add-extension.ts](packages/cli/src/commands/add-extension.ts)
- [packages/cli/src/commands/plugin.ts](packages/cli/src/commands/plugin.ts)
- [packages/cli/src/lib/extensions.ts](packages/cli/src/lib/extensions.ts)
- [packages/dashboard/e2e/webhooks.spec.ts](packages/dashboard/e2e/webhooks.spec.ts)
- [packages/dashboard/src/components/spree/webhook-endpoint-form.tsx](packages/dashboard/src/components/spree/webhook-endpoint-form.tsx)
- [packages/dashboard/src/hooks/use-webhook-endpoints.ts](packages/dashboard/src/hooks/use-webhook-endpoints.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/webhooks/$webhookEndpointId.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/webhooks/$webhookEndpointId.tsx)
- [spree/api/app/controllers/spree/api/v3/admin/webhook_endpoints_controller.rb](spree/api/app/controllers/spree/api/v3/admin/webhook_endpoints_controller.rb)
- [spree/api/app/jobs/spree/webhook_delivery_job.rb](spree/api/app/jobs/spree/webhook_delivery_job.rb)
- [spree/api/app/services/spree/webhooks/deliver_webhook.rb](spree/api/app/services/spree/webhooks/deliver_webhook.rb)
- [spree/api/app/subscribers/spree/webhook_event_subscriber.rb](spree/api/app/subscribers/spree/webhook_event_subscriber.rb)
- [spree/api/lib/spree/api/configuration.rb](spree/api/lib/spree/api/configuration.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/webhook_endpoints_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/webhook_endpoints_controller_spec.rb)
- [spree/api/spec/jobs/spree/webhook_delivery_job_spec.rb](spree/api/spec/jobs/spree/webhook_delivery_job_spec.rb)
- [spree/api/spec/lib/spree/api/configuration_spec.rb](spree/api/spec/lib/spree/api/configuration_spec.rb)
- [spree/api/spec/services/spree/webhooks/deliver_webhook_spec.rb](spree/api/spec/services/spree/webhooks/deliver_webhook_spec.rb)
- [spree/api/spec/subscribers/spree/webhook_event_subscriber_spec.rb](spree/api/spec/subscribers/spree/webhook_event_subscriber_spec.rb)
- [spree/core/app/jobs/spree/exports/generate_job.rb](spree/core/app/jobs/spree/exports/generate_job.rb)
- [spree/core/app/jobs/spree/search_provider/index_job.rb](spree/core/app/jobs/spree/search_provider/index_job.rb)
- [spree/core/app/jobs/spree/search_provider/remove_job.rb](spree/core/app/jobs/spree/search_provider/remove_job.rb)
- [spree/core/app/models/spree/webhook_endpoint.rb](spree/core/app/models/spree/webhook_endpoint.rb)
- [spree/core/spec/models/spree/webhook_endpoint_spec.rb](spree/core/spec/models/spree/webhook_endpoint_spec.rb)

</details>



Spree is designed as an API-first, event-driven platform prioritizing modularity, clean integration patterns, and robust extensibility. This page provides a high-level overview of how Spree communicates internally via events and externally via webhooks, connects with native providers, manages search and filtering, handles emails and reporting, and empowers developers to build custom extensions.

For detailed documentation, refer to the child pages linked throughout this overview.

## Events and Webhooks

Spree utilizes a central event system for internal communication and asynchronous notification delivery [docs/developer/core-concepts/events.mdx:6-27](). The internal event bus abstracts `ActiveSupport::Notifications` to handle in-app subscribers (`Spree::Subscriber`), while the Webhooks system (Webhooks 2.0) pushes real-time HTTP POST notifications to external endpoints with HMAC-SHA256 signature verification [docs/developer/core-concepts/webhooks.mdx:6-16]().

```mermaid
flowchart TD
    subgraph "Code Entity Space: Spree::Events & Webhooks"
        Pub["Spree::Event.publish / Spree::Publishable"]
        Sub["Spree::Subscriber"]
        Wp["Spree::WebhookEndpoint"]
        Job["Spree::WebhookDeliveryJob"]
        Deliv["Spree::Webhooks::DeliverWebhook"]
    end

    subgraph "Natural Language Space"
        Action["Domain Action Occurs"]
        Internal["In-App Processing"]
        External["External HTTP Delivery"]
    end

    Action --> Pub
    Pub --> Internal
    Internal --> Sub
    Pub --> Wp
    Wp --> Job
    Job --> Deliv
```

For details, see [Events and Webhooks](#6.1).

Sources: [docs/developer/core-concepts/events.mdx:6-27](), [docs/developer/core-concepts/webhooks.mdx:6-16](), [spree/core/app/models/spree/webhook_endpoint.rb:7-25]()

## Native Integrations and Providers

Spree features a catalog of native integrations and a provider contract pattern under `spree/providers` to handle payments, shipping, tax, search, analytics, and marketing without core code pollution [docs/integrations/integrations.mdx:1-98](). Supported integrations include payment gateways like Stripe, Adyen, PayPal, and Razorpay [docs/integrations/integrations.mdx:7-22](), shipping providers like EasyPost [docs/integrations/integrations.mdx:34-40](), tax engines like Avalara [docs/integrations/integrations.mdx:42-48](), search engines like Meilisearch [docs/integrations/integrations.mdx:50-56](), and marketing tools like Klaviyo [docs/integrations/marketing/klaviyo.mdx:4-10]() and Google Analytics / Tag Manager [docs/integrations/analytics/google-tag-manager.mdx:4-10]().

```mermaid
flowchart LR
    subgraph "Code Entity Space: spree/providers"
        Base["Spree::Provider Contract"]
        Stripe["SpreeStripe::Gateway"]
        EasyPost["SpreeEasyPost::FulfillmentProvider"]
        Avalara["SpreeAvalara::TaxProvider"]
        Meili["SpreeMeilisearch::SearchProvider"]
    end

    subgraph "Natural Language Space"
        Pay["Payment Processing"]
        Ship["Live Shipping Rates"]
        Tax["Real-time Tax Calc"]
        Srch["Fast Catalog Search"]
    end

    Base --> Stripe & EasyPost & Avalara & Meili
    Stripe --> Pay
    EasyPost --> Ship
    Avalara --> Tax
    Meili --> Srch
```

For details, see [Native Integrations and Providers](#6.2).

Sources: [docs/integrations/integrations.mdx:1-98](), [docs/integrations/payments/stripe.mdx:1-12](), [docs/integrations/marketing/klaviyo.mdx:1-12]()

## Search and Filtering

Spree provides a pluggable `SearchProvider` abstraction supporting both relational database queries and high-performance search engines like Meilisearch [docs/developer/customization/quickstart.mdx:140-153](). Product presenters manage indexing, while the `FiltersAggregator` handles disjunctive faceting, typed filters, and custom field schemas across storefronts and the admin dashboard.

For details, see [Search and Filtering](#6.3).

Sources: [docs/developer/customization/quickstart.mdx:140-153]()

## Creating Extensions and Customization

Spree is designed for extensibility without core forking [docs/developer/customization/quickstart.mdx:7-11](). Developers can use decorators (`Module.prepend`), dependency overrides via `Spree::Dependencies`, workflow hooks, extension generators (`spree plugin new`), and template customization to tailor business logic, checkout flows, APIs, permissions, and SDK wrappers [packages/cli/src/commands/plugin.ts:32-66]().

```mermaid
flowchart TD
    subgraph "Code Entity Space: Customization Layers"
        Dec["Decorators (Module.prepend)"]
        Inj["Dependency Injection (Spree::Dependencies)"]
        Hook["Workflow Hooks (Spree.hooks)"]
        Cli["CLI Scaffold (spree plugin new)"]
    end

    subgraph "Natural Language Space"
        Mod["Model & Association Overrides"]
        Srv["Service Replacement"]
        Flow["Checkout & Action Interception"]
        Pkg["Extension Distribution"]
    end

    Dec -.-> Mod
    Inj -.-> Srv
    Hook -.-> Flow
    Cli -.-> Pkg
```

For details, see [Creating Extensions and Customization](#6.4).

Sources: [packages/cli/src/commands/plugin.ts:32-66](), [docs/developer/customization/quickstart.mdx:7-83]()

## Emails and Templates

Transactional communications in Spree are handled by dedicated mailers covering base templates, admin users, invitations, orders, and newsletters. A dedicated email template editor supports drafts, publications, revisions, template resolution, rendering engines, a preview service, and dynamic email variables.

For details, see [Emails and Templates](#6.5).

Sources: [docs/integrations/integrations.mdx:58-78]()

## Reporting and Analytics

Spree features a semantic reporting layer comprising a vocabulary registry, schema definitions, query adapters, saved reports, and dashboard metrics endpoints. This structure allows operators to query commerce data and extend reporting metrics cleanly.

For details, see [Reporting and Analytics](#6.6).

Sources: [docs/integrations/integrations.mdx:80-89]()

---

# Page: Events and Webhooks

# Events and Webhooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/oauth.yml](docs/api-reference/oauth.yml)
- [docs/api-reference/store-api/authentication.mdx](docs/api-reference/store-api/authentication.mdx)
- [docs/api-reference/store-api/monetary-amounts.mdx](docs/api-reference/store-api/monetary-amounts.mdx)
- [docs/developer/core-concepts/addresses.mdx](docs/developer/core-concepts/addresses.mdx)
- [docs/developer/core-concepts/events.mdx](docs/developer/core-concepts/events.mdx)
- [docs/developer/core-concepts/webhooks.mdx](docs/developer/core-concepts/webhooks.mdx)
- [docs/developer/customization/configuration.mdx](docs/developer/customization/configuration.mdx)
- [docs/developer/customization/quickstart.mdx](docs/developer/customization/quickstart.mdx)
- [docs/developer/tutorial/events.mdx](docs/developer/tutorial/events.mdx)
- [docs/snippets/store-api/auth-jwt-example.mdx](docs/snippets/store-api/auth-jwt-example.mdx)
- [packages/dashboard/e2e/webhooks.spec.ts](packages/dashboard/e2e/webhooks.spec.ts)
- [packages/dashboard/src/components/spree/webhook-endpoint-form.tsx](packages/dashboard/src/components/spree/webhook-endpoint-form.tsx)
- [packages/dashboard/src/hooks/use-webhook-endpoints.ts](packages/dashboard/src/hooks/use-webhook-endpoints.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/webhooks/$webhookEndpointId.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/webhooks/$webhookEndpointId.tsx)
- [spree/api/app/controllers/spree/api/v3/admin/countries_controller.rb](spree/api/app/controllers/spree/api/v3/admin/countries_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/webhook_endpoints_controller.rb](spree/api/app/controllers/spree/api/v3/admin/webhook_endpoints_controller.rb)
- [spree/api/app/controllers/spree/api/v3/seller/countries_controller.rb](spree/api/app/controllers/spree/api/v3/seller/countries_controller.rb)
- [spree/api/app/jobs/spree/webhook_delivery_job.rb](spree/api/app/jobs/spree/webhook_delivery_job.rb)
- [spree/api/app/serializers/spree/api/v3/base_serializer.rb](spree/api/app/serializers/spree/api/v3/base_serializer.rb)
- [spree/api/app/services/spree/webhooks/deliver_webhook.rb](spree/api/app/services/spree/webhooks/deliver_webhook.rb)
- [spree/api/app/subscribers/spree/webhook_event_subscriber.rb](spree/api/app/subscribers/spree/webhook_event_subscriber.rb)
- [spree/api/config/initializers/pagy.rb](spree/api/config/initializers/pagy.rb)
- [spree/api/lib/spree/api/configuration.rb](spree/api/lib/spree/api/configuration.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/webhook_endpoints_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/webhook_endpoints_controller_spec.rb)
- [spree/api/spec/jobs/spree/webhook_delivery_job_spec.rb](spree/api/spec/jobs/spree/webhook_delivery_job_spec.rb)
- [spree/api/spec/lib/spree/api/configuration_spec.rb](spree/api/spec/lib/spree/api/configuration_spec.rb)
- [spree/api/spec/services/spree/webhooks/deliver_webhook_spec.rb](spree/api/spec/services/spree/webhooks/deliver_webhook_spec.rb)
- [spree/api/spec/subscribers/spree/webhook_event_subscriber_spec.rb](spree/api/spec/subscribers/spree/webhook_event_subscriber_spec.rb)
- [spree/api/spree_api.gemspec](spree/api/spree_api.gemspec)
- [spree/core/app/jobs/spree/exports/generate_job.rb](spree/core/app/jobs/spree/exports/generate_job.rb)
- [spree/core/app/jobs/spree/search_provider/index_job.rb](spree/core/app/jobs/spree/search_provider/index_job.rb)
- [spree/core/app/jobs/spree/search_provider/remove_job.rb](spree/core/app/jobs/spree/search_provider/remove_job.rb)
- [spree/core/app/models/spree/oauth_access_grant.rb](spree/core/app/models/spree/oauth_access_grant.rb)
- [spree/core/app/models/spree/oauth_access_token.rb](spree/core/app/models/spree/oauth_access_token.rb)
- [spree/core/app/models/spree/webhook_endpoint.rb](spree/core/app/models/spree/webhook_endpoint.rb)
- [spree/core/lib/spree/core.rb](spree/core/lib/spree/core.rb)
- [spree/core/lib/spree/core/engine.rb](spree/core/lib/spree/core/engine.rb)
- [spree/core/spec/lib/spree/core_spec.rb](spree/core/spec/lib/spree/core_spec.rb)
- [spree/core/spec/models/spree/webhook_endpoint_spec.rb](spree/core/spec/models/spree/webhook_endpoint_spec.rb)
- [spree/core/spree_core.gemspec](spree/core/spree_core.gemspec)
- [spree/emails/spree_emails.gemspec](spree/emails/spree_emails.gemspec)
- [spree/spree.gemspec](spree/spree.gemspec)

</details>



## Purpose and Scope

The Events and Webhooks system provides a decoupled, asynchronous pub/sub architecture for tracking domain changes and notifying internal subscribers or external third-party services. This module covers the internal event bus, model-level event publishing via `Spree::Publishable`, webhook endpoints, background delivery jobs with HMAC-SHA256 signature verification, and observability via OpenTelemetry.

---

## 1. Event Bus and Subscribers

Spree's internal pub/sub system allows domain actions (such as order placement, payment capture, or stock depletion) to broadcast notifications without tightly coupling business logic.

### Architecture and Data Flow

```mermaid
flowchart TB
    subgraph "Domain Layer"
        Model["Spree::Publishable Model"]
        Service["Spree Service Class"]
    end

    subgraph "Event Publishing"
        Publish["#publish_event / Spree::Events.fire"]
        Bus["ActiveSupport::Notifications"]
    end

    subgraph "Dispatch"
        Subscribers["Spree::Subscriber Subclasses"]
        Sync["Synchronous Execution<br/>(async: false)"]
        Async["Asynchronous Job<br/>(Spree::SubscriberJob)"]
    end

    Model --> Publish
    Service --> Publish
    Publish --> Bus
    Bus --> Subscribers
    Subscribers -->|async: false| Sync
    Subscribers -->|async: true| Async
```

Sources: [docs/developer/core-concepts/events.mdx:1-58](), [spree/core/lib/spree/core/engine.rb:50-51]()

### The `Spree::Publishable` Concern and Event Emission
Models include lifecycle events automatically or via manual declarations:
```ruby
class Spree::Order < Spree::Base
  include Spree::Publishable
  publishes_event :flagged_for_review
end
```
When an event is fired, it wraps the record in a serialized representation using Store API v3 serializers.

Sources: [docs/developer/core-concepts/events.mdx:139-158]()

### Creating Subscribers
Subscribers inherit from `Spree::Subscriber` [docs/developer/core-concepts/events.mdx:98-107]() and register hooks via `subscribes_to`:
```ruby
class OrderPlacedSubscriber < Spree::Subscriber
  subscribes_to 'order.placed'

  def handle(event)
    order = Spree::Order.find_by_prefix_id(event.payload['id'])
    return unless order
    WarehouseClient.new.submit(order)
  end
end
```
Subscribers run asynchronously by default via background queues (`Spree::queues`) [spree/core/lib/spree/core.rb:115-139](), but can be forced synchronous using `subscribes_to 'order.placed', async: false` [docs/developer/core-concepts/events.mdx:131-133]().

Sources: [docs/developer/core-concepts/events.mdx:79-138](), [spree/core/lib/spree/core.rb:115-139]()

---

## 2. Webhook Endpoints

Webhooks extend the event bus to external HTTP endpoints. Each store maintains its own webhook subscriptions configured through the Admin Panel or Admin API (`Spree::Api::V3::Admin::WebhookEndpointsController`).

### Webhook Endpoint Lifecycle & Model

`Spree::WebhookEndpoint` models individual destination URLs, subscriptions, and cryptographic keys:
- **`url`**: Destination HTTPS endpoint [spree/core/app/models/spree/webhook_endpoint.rb:18-20](). Must not resolve to private or loopback IPs unless explicitly allowed via `Spree::Api::Config.webhooks_allowed_internal_hosts` [spree/core/app/models/spree/webhook_endpoint.rb:22](), [spree/api/lib/spree/api/configuration.rb:30-34]().
- **`subscriptions`**: Array of event patterns (e.g. `['order.*', 'payment.completed']`) [docs/developer/core-concepts/webhooks.mdx:142-148](). Credential-carrying events (like `customer.password_reset_requested`) require explicit naming and are never matched by wildcards [docs/developer/core-concepts/webhooks.mdx:152]().
- **`secret_key`**: Auto-generated 64-character hex secret, encrypted via ActiveRecord encryption when enabled, returned **only once** upon creation via `#secret_key_for_response` [spree/core/app/models/spree/webhook_endpoint.rb:14-16](), [spree/core/app/models/spree/webhook_endpoint.rb:76-85]().

```mermaid
flowchart LR
    Event["Event Published (order.placed)"] --> Sub["Spree::WebhookEventSubscriber"]
    Sub --> Match{Endpoint Subscribed?}
    Match -->|Yes| Delivery["Create Spree::WebhookDelivery"]
    Delivery --> Job["Enqueue Spree::WebhookDeliveryJob"]
```

Sources: [docs/developer/core-concepts/webhooks.mdx:18-48](), [spree/core/app/models/spree/webhook_endpoint.rb:1-120]()

---

## 3. Delivery Jobs and Signature Verification

When an event matches an endpoint subscription, a `Spree::WebhookDelivery` record is generated and queued for background execution via `Spree::WebhookDeliveryJob`.

### Data Flow for Webhook Dispatch

```mermaid
flowchart TB
    Job["Spree::WebhookDeliveryJob"] --> Build["Build JSON Payload + Alba Serializer"]
    Build --> Sign["Generate HMAC-SHA256 Signature<br/>(Digest::HMAC.hexdigest)"]
    Sign --> Post["HTTP POST with headers:<br/>X-Spree-Signature<br/>X-Spree-Event"]
    Post --> Check{HTTP Status 2xx?}
    Check -->|Success| MarkOk["Mark Delivery Successful"]
    Check -->|Failure| Retry["Retry via ActiveJob / Increment Counter"]
    Retry --> Threshold{15 consecutive failures?}
    Threshold -->|Yes| Disable["Spree::WebhookEndpoint#disable!"]
```

Sources: [docs/developer/core-concepts/webhooks.mdx:18-41](), [spree/core/app/models/spree/webhook_endpoint.rb:158-166]()

### Signature Verification Headers
Every webhook HTTP POST includes security headers:
- `X-Spree-Signature`: Computed as `t=TIMESTAMP,v1=HMAC_HEX` using the endpoint's decrypted `secret_key`.
- `X-Spree-Event`: The event name (e.g., `order.placed`).
- `X-Spree-Delivery`: The UUID of the delivery attempt.

### Auto-Disabling Failing Endpoints
If a webhook endpoint accumulates 15 consecutive failures (`AUTO_DISABLE_THRESHOLD`), Spree automatically invokes `Spree::WebhookEndpoint#disable!`, setting `active: false`, recording `disabled_reason`, and dispatching an alert email via `Spree::WebhookMailer` [spree/core/app/models/spree/webhook_endpoint.rb:87-89](), [spree/core/app/models/spree/webhook_endpoint.rb:158-166]().

Sources: [spree/core/app/models/spree/webhook_endpoint.rb:87-172](), [docs/developer/core-concepts/webhooks.mdx:15-39]()

---

## 4. OpenTelemetry Instrumentation

Spree integrates with OpenTelemetry (`spree_opentelemetry` engine) to trace event execution, subscriber handling, and webhook dispatches across distributed systems.

### Traced Spans
- **`spree.event.publish`**: Tracks event publication, recording event name and payload size metadata.
- **`spree.subscriber.handle`**: Measures background/synchronous execution time for individual `Spree::Subscriber` implementations.
- **`spree.webhook.deliver`**: Records outbound HTTP latency, response status codes, and endpoint UUIDs for outgoing webhook deliveries.

Sources: [spree/core/lib/spree/core/engine.rb:48](), [docs/developer/core-concepts/events.mdx:1-25]()

---

# Page: Native Integrations and Providers

# Native Integrations and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/dashboard/plugins/scaffolding.mdx](docs/developer/dashboard/plugins/scaffolding.mdx)
- [docs/developer/how-to/custom-delivery-rate-provider.mdx](docs/developer/how-to/custom-delivery-rate-provider.mdx)
- [docs/images/integrations/google-tag-manager/1.integrations_tab.png](docs/images/integrations/google-tag-manager/1.integrations_tab.png)
- [docs/images/integrations/google-tag-manager/2.gtm_form.png](docs/images/integrations/google-tag-manager/2.gtm_form.png)
- [docs/images/integrations/google-tag-manager/3.gtm_id.png](docs/images/integrations/google-tag-manager/3.gtm_id.png)
- [docs/images/integrations/logos/Spree-Admin-SSO.png](docs/images/integrations/logos/Spree-Admin-SSO.png)
- [docs/images/integrations/logos/Spree-Social-Login.png](docs/images/integrations/logos/Spree-Social-Login.png)
- [docs/images/integrations/logos/google_tag_manager.png](docs/images/integrations/logos/google_tag_manager.png)
- [docs/images/integrations/logos/razorpay.png](docs/images/integrations/logos/razorpay.png)
- [docs/images/integrations/meilisearch/logo.svg](docs/images/integrations/meilisearch/logo.svg)
- [docs/integrations/analytics/google-analytics.mdx](docs/integrations/analytics/google-analytics.mdx)
- [docs/integrations/analytics/google-tag-manager.mdx](docs/integrations/analytics/google-tag-manager.mdx)
- [docs/integrations/integrations.mdx](docs/integrations/integrations.mdx)
- [docs/integrations/marketing/klaviyo.mdx](docs/integrations/marketing/klaviyo.mdx)
- [docs/integrations/payments/adyen.mdx](docs/integrations/payments/adyen.mdx)
- [docs/integrations/payments/paypal.mdx](docs/integrations/payments/paypal.mdx)
- [docs/integrations/payments/razorpay.mdx](docs/integrations/payments/razorpay.mdx)
- [docs/integrations/payments/stripe.mdx](docs/integrations/payments/stripe.mdx)
- [docs/integrations/search/meilisearch.mdx](docs/integrations/search/meilisearch.mdx)
- [docs/integrations/tax/avalara.mdx](docs/integrations/tax/avalara.mdx)
- [docs/plans/6.0-duties-and-custom-fees.md](docs/plans/6.0-duties-and-custom-fees.md)
- [docs/plans/6.0-payment-gateways-monorepo.md](docs/plans/6.0-payment-gateways-monorepo.md)
- [packages/cli/src/commands/add-extension.ts](packages/cli/src/commands/add-extension.ts)
- [packages/cli/src/commands/plugin.ts](packages/cli/src/commands/plugin.ts)
- [packages/cli/src/lib/extensions.ts](packages/cli/src/lib/extensions.ts)
- [packages/dashboard-core/src/components/country-combobox.tsx](packages/dashboard-core/src/components/country-combobox.tsx)
- [spree/core/app/models/spree/fulfillment_provider/base.rb](spree/core/app/models/spree/fulfillment_provider/base.rb)
- [spree/core/app/models/spree/stock/package.rb](spree/core/app/models/spree/stock/package.rb)
- [spree/core/app/workflows/spree/shipping_labels/purchase.rb](spree/core/app/workflows/spree/shipping_labels/purchase.rb)
- [spree/core/spec/models/spree/stock/package_spec.rb](spree/core/spec/models/spree/stock/package_spec.rb)
- [spree/core/spec/workflows/spree/shipping_labels/purchase_spec.rb](spree/core/spec/workflows/spree/shipping_labels/purchase_spec.rb)
- [spree/emails/config/locales/en.yml](spree/emails/config/locales/en.yml)
- [spree/providers/easypost/app/models/spree_easypost/delivery_rate_provider.rb](spree/providers/easypost/app/models/spree_easypost/delivery_rate_provider.rb)
- [spree/providers/easypost/app/models/spree_easypost/fulfillment_provider.rb](spree/providers/easypost/app/models/spree_easypost/fulfillment_provider.rb)
- [spree/providers/easypost/app/models/spree_easypost/integration.rb](spree/providers/easypost/app/models/spree_easypost/integration.rb)
- [spree/providers/easypost/config/locales/en.yml](spree/providers/easypost/config/locales/en.yml)
- [spree/providers/easypost/lib/spree_easypost.rb](spree/providers/easypost/lib/spree_easypost.rb)
- [spree/providers/easypost/spec/models/spree_easypost/customs_params_spec.rb](spree/providers/easypost/spec/models/spree_easypost/customs_params_spec.rb)
- [spree/providers/easypost/spec/models/spree_easypost/delivery_rate_provider_spec.rb](spree/providers/easypost/spec/models/spree_easypost/delivery_rate_provider_spec.rb)
- [spree/providers/easypost/spec/models/spree_easypost/fulfillment_provider_spec.rb](spree/providers/easypost/spec/models/spree_easypost/fulfillment_provider_spec.rb)
- [spree/providers/easypost/spec/vcr/end_shipper_bad_address.yml](spree/providers/easypost/spec/vcr/end_shipper_bad_address.yml)
- [spree/providers/easypost/spec/vcr/end_shipper_missing_phone.yml](spree/providers/easypost/spec/vcr/end_shipper_missing_phone.yml)
- [spree/providers/stripe/app/jobs/spree_stripe/create_webhook_endpoint_job.rb](spree/providers/stripe/app/jobs/spree_stripe/create_webhook_endpoint_job.rb)
- [spree/providers/stripe/app/models/spree/payment_sessions/stripe.rb](spree/providers/stripe/app/models/spree/payment_sessions/stripe.rb)
- [spree/providers/stripe/app/models/spree_stripe/gateway.rb](spree/providers/stripe/app/models/spree_stripe/gateway.rb)
- [spree/providers/stripe/app/models/spree_stripe/gateway/payment_sessions.rb](spree/providers/stripe/app/models/spree_stripe/gateway/payment_sessions.rb)
- [spree/providers/stripe/app/models/spree_stripe/gateway/webhooks.rb](spree/providers/stripe/app/models/spree_stripe/gateway/webhooks.rb)
- [spree/providers/stripe/app/presenters/spree_stripe/customer_presenter.rb](spree/providers/stripe/app/presenters/spree_stripe/customer_presenter.rb)
- [spree/providers/stripe/app/services/spree_stripe/create_gateway_webhooks.rb](spree/providers/stripe/app/services/spree_stripe/create_gateway_webhooks.rb)
- [spree/providers/stripe/app/services/spree_stripe/create_payment.rb](spree/providers/stripe/app/services/spree_stripe/create_payment.rb)
- [spree/providers/stripe/config/locales/en.yml](spree/providers/stripe/config/locales/en.yml)
- [spree/providers/stripe/lib/spree_stripe/engine.rb](spree/providers/stripe/lib/spree_stripe/engine.rb)
- [spree/providers/stripe/spec/models/spree/payment_sessions/stripe_spec.rb](spree/providers/stripe/spec/models/spree/payment_sessions/stripe_spec.rb)
- [spree/providers/stripe/spec/models/spree_stripe/gateway/payment_sessions_spec.rb](spree/providers/stripe/spec/models/spree_stripe/gateway/payment_sessions_spec.rb)
- [spree/providers/stripe/spec/models/spree_stripe/gateway_spec.rb](spree/providers/stripe/spec/models/spree_stripe/gateway_spec.rb)
- [spree/providers/stripe/spec/presenters/spree_stripe/customer_presenter_spec.rb](spree/providers/stripe/spec/presenters/spree_stripe/customer_presenter_spec.rb)
- [spree/providers/stripe/spec/services/spree_stripe/create_gateway_webhooks_spec.rb](spree/providers/stripe/spec/services/spree_stripe/create_gateway_webhooks_spec.rb)
- [spree/providers/stripe/spec/services/spree_stripe/create_payment_spec.rb](spree/providers/stripe/spec/services/spree_stripe/create_payment_spec.rb)
- [spree/providers/stripe/spec/vcr/create_another_gateway_webhooks.yml](spree/providers/stripe/spec/vcr/create_another_gateway_webhooks.yml)
- [spree/providers/stripe/spec/vcr/create_gateway_webhooks.yml](spree/providers/stripe/spec/vcr/create_gateway_webhooks.yml)
- [spree/providers/stripe/spec/vcr/existing_gateway_webhooks.yml](spree/providers/stripe/spec/vcr/existing_gateway_webhooks.yml)

</details>



## Purpose and Scope

This document details Spree's built-in native integrations and provider contract patterns under `spree/providers/*`, encompassing payment gateways (Stripe, Adyen, PayPal, Razorpay), fulfillment and shipping providers (EasyPost), tax services (Avalara), search engines (Meilisearch), marketing platforms (Klaviyo), and analytics (GA4/GTM). It also details the CLI tooling for scaffolding and adding extensions (`spree plugin` and `spree add`).

Native integrations provide pre-built, production-ready adapters conforming to internal Spree domain contracts, configured via `Spree::Integration` or dedicated model preferences.

Sources: [docs/integrations/integrations.mdx:1-5](), [spree/providers/stripe/app/models/spree_stripe/gateway.rb:1-15]()

---

## Integrations Catalog

Spree categorizes native integrations into core functional domains, each mapping to modular provider namespaces within the codebase:

| Category | Integration | Primary Ruby Module / Package | Purpose |
|----------|-------------|-------------------------------|---------|
| **Payments** | Stripe | `SpreeStripe` (`spree_providers`) | Credit cards, wallets, BNPL, PaymentIntents, and Stripe Connect |
| **Payments** | Adyen | `SpreeAdyen` | Global payment platform, 150+ currencies, sessions flow |
| **Payments** | PayPal | `SpreePaypal` | Digital wallet and online payment processing |
| **Payments** | Razorpay | `SpreeRazorpay` | Indian market payment processing (cards, UPI, net banking) |
| **Shipping** | EasyPost | `SpreeEasyPost` (`spree_easypost`) | Multi-carrier live checkout rates, label purchase/refunds, tracking |
| **Tax** | Avalara | `SpreeAvalara` | Real-time sales tax, VAT, address validation, and exemption management |
| **Search** | Meilisearch | `Spree::SearchProvider::Meilisearch` | Typo-tolerant faceted search and AI retrieval |
| **Marketing** | Klaviyo | `SpreeKlaviyo` | Customer segmentation, email automation, lifecycle marketing |
| **Analytics** | GA4 / GTM | `SpreeGoogleAnalytics` | eCommerce dataLayer telemetry and conversion tracking |

Sources: [docs/integrations/integrations.mdx:7-98](), [spree/providers/stripe/app/models/spree_stripe/gateway.rb:1-15]()

---

## Provider Contract Architecture

Spree decouples core domain logic from 3rd-party implementations through the **Provider Contract Pattern**. Providers live under `spree/providers/*` or core abstractions and inherit from base contracts such as `Spree::Gateway`, `Spree::FulfillmentProvider::Base`, or `Spree::DeliveryRateProvider`.

```mermaid
graph TD
    subgraph "Core Domain Layer"
        OrderModel["Spree::Order"]
        PaymentService["Spree::Payments::HandleWebhook"]
        FulfillmentModel["Spree::Fulfillment"]
        RateEngine["Spree::DeliveryMethod"]
    end

    subgraph "Provider Contract Interfaces"
        GatewayBase["Spree::Gateway"]
        FulfillmentBase["Spree::FulfillmentProvider::Base"]
        RateProviderBase["Spree::DeliveryRateProvider"]
    end

    subgraph "Concrete Engines spree/providers/*"
        StripeGateway["SpreeStripe::Gateway"]
        EasyPostFulfillment["SpreeEasyPost::FulfillmentProvider"]
        EasyPostRates["SpreeEasyPost::DeliveryRateProvider"]
    end

    OrderModel --> GatewayBase
    PaymentService --> GatewayBase
    FulfillmentModel --> FulfillmentBase
    RateEngine --> RateProviderBase

    GatewayBase <|-- StripeGateway
    FulfillmentBase <|-- EasyPostFulfillment
    RateProviderBase <|-- EasyPostRates
```

Sources: [spree/core/app/models/spree/fulfillment_provider/base.rb:1-12](), [spree/providers/stripe/app/models/spree_stripe/gateway.rb:1-12](), [spree/providers/easypost/app/models/spree_easypost/fulfillment_provider.rb:1-11]()

---

## Payment Implementation: Stripe Gateway and Payment Sessions

The Stripe integration (`SpreeStripe`) serves as a reference implementation for Spree's payment gateway and session architecture. It utilizes Stripe `PaymentIntent` objects mapped to internal `Spree::PaymentSessions::Stripe` records.

```mermaid
sequenceDiagram
    participant Storefront
    participant CoreAPI as "Spree Core API v3"
    participant StripeGateway as "SpreeStripe::Gateway"
    participant StripeAPI as "Stripe::PaymentIntent"

    Storefront->>CoreAPI: POST /api/v3/storefront/cart/payment_sessions
    CoreAPI->>StripeGateway: create_payment_session(order:)
    StripeGateway->>StripeAPI: Stripe::PaymentIntent.create(...)
    StripeAPI-->>StripeGateway: Return PaymentIntent (pi_123, client_secret)
    StripeGateway->>CoreAPI: Persist Spree::PaymentSessions::Stripe
    CoreAPI-->>Storefront: Return client_secret & session data
    Storefront->>StripeAPI: Confirm Intent Client-Side (3DS / SCA)
    StripeAPI->>StripeGateway: Webhook (payment_intent.succeeded)
    StripeGateway->>CoreAPI: Spree::Payments::HandleWebhook
```

### Key Classes and Modules
- `SpreeStripe::Gateway`: Inherits from `Spree::Gateway`, registering preferences like `:publishable_key` and `:secret_key` [spree/providers/stripe/app/models/spree_stripe/gateway.rb:1-15]().
- `SpreeStripe::Gateway::PaymentSessions`: Manages session lifecycle (`create_payment_session`, `update_payment_session`, `complete_payment_session`, `cancel_payment_session`) [spree/providers/stripe/app/models/spree_stripe/gateway/payment_sessions.rb:30-152]().
- `SpreeStripe::Gateway::Webhooks`: Verifies webhook signatures (`HTTP_STRIPE_SIGNATURE`), maps event actions (`payment_intent.succeeded` -> `:captured`), and coordinates automatic endpoint registration [spree/providers/stripe/app/models/spree_stripe/gateway/webhooks.rb:1-105]().

Sources: [spree/providers/stripe/app/models/spree_stripe/gateway.rb:1-100](), [spree/providers/stripe/app/models/spree_stripe/gateway/payment_sessions.rb:1-152](), [spree/providers/stripe/app/models/spree_stripe/gateway/webhooks.rb:1-105]()

---

## Shipping and Fulfillment: EasyPost Integration

The `spree_easypost` provider integrates live rate calculations and label purchasing/refunding into Spree's delivery domain.

### Fulfillment and Delivery Rate Providers
- `SpreeEasyPost::FulfillmentProvider`: Implements `purchase_label` and `refund_label`, handling carrier rate fallback, stale quote re-quoting, and end-shipper generation from stock locations and store defaults [spree/providers/easypost/app/models/spree_easypost/fulfillment_provider.rb:11-112]().
- `SpreeEasyPost::DeliveryRateProvider`: Implements `estimates(package)` to query EasyPost shipments and translate carrier rates into structured `Spree::ShippingRate` objects [spree/providers/easypost/spec/models/spree_easypost/delivery_rate_provider_spec.rb:19-102]().

```mermaid
sequenceDiagram
    participant Cart as "Spree::Cart / Order"
    participant RateProvider as "SpreeEasyPost::DeliveryRateProvider"
    participant EasyPostClient as "EasyPost::Client"
    participant CarrierAPI as "EasyPost Shipment API"

    Cart->>RateProvider: estimates(package)
    RateProvider->>EasyPostClient: shipment.create(parcel, to_address, from_address)
    EasyPostClient->>CarrierAPI: Request Carrier Rates (USPS, UPS, FedEx)
    CarrierAPI-->>EasyPostClient: Return Rate Array
    EasyPostClient-->>RateProvider: easypost_shipment with rates
    RateProvider->>RateProvider: Map to Spree::ShippingRate (with metadata)
    RateProvider-->>Cart: Return enriched estimates
```

Sources: [spree/providers/easypost/app/models/spree_easypost/fulfillment_provider.rb:11-147](), [spree/providers/easypost/spec/models/spree_easypost/delivery_rate_provider_spec.rb:19-102]()

---

## CLI Tooling: Spree Plugins and Extensions

Spree provides command-line interface utilities via `@spree/cli` to scaffold new plugins (combining dashboard frontends and backend engines) and manage extension dependencies.

### Scaffolding a Plugin
The `spree plugin new` command initializes a monorepo structure containing dashboard plugins and backend packages [packages/cli/src/commands/plugin.ts:32-66]().

```bash
spree plugin new brands --backend-name spree_brands --npm-scope @acme
```

Flags supported by `spree plugin new`:
- `--backend-name <name>`: Defines the Ruby gem backend package name (defaults to `spree_<name>`) [packages/cli/src/commands/plugin.ts:43]().
- `--module-name <name>`: Defines the PascalCase TypeScript/Ruby module namespace [packages/cli/src/commands/plugin.ts:46]().
- `--npm-scope <scope>`: Scopes the generated npm packages under an organization (e.g., `@acme`) [packages/cli/src/commands/plugin.ts:49]().
- `--no-dashboard` / `--no-backend`: Selectively omits the dashboard or backend workspace halves [packages/cli/src/commands/plugin.ts:58-61]().

Sources: [packages/cli/src/commands/plugin.ts:1-121]()

---

# Page: Search and Filtering

# Search and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/admin-api/querying.mdx](docs/api-reference/admin-api/querying.mdx)
- [docs/api-reference/store-api/querying.mdx](docs/api-reference/store-api/querying.mdx)
- [docs/developer/core-concepts/search-filtering.mdx](docs/developer/core-concepts/search-filtering.mdx)
- [docs/plans/6.0-typed-filters.md](docs/plans/6.0-typed-filters.md)
- [packages/dashboard/src/components/spree/setup-tasks/store-address-task.tsx](packages/dashboard/src/components/spree/setup-tasks/store-address-task.tsx)
- [packages/seller-dashboard/src/components/seller-address-card.tsx](packages/seller-dashboard/src/components/seller-address-card.tsx)
- [packages/seller-dashboard/src/components/seller-business-card.tsx](packages/seller-dashboard/src/components/seller-business-card.tsx)
- [packages/seller-dashboard/src/components/seller-returns-location-card.tsx](packages/seller-dashboard/src/components/seller-returns-location-card.tsx)
- [packages/seller-dashboard/src/pages/profile.tsx](packages/seller-dashboard/src/pages/profile.tsx)
- [packages/seller-dashboard/src/pages/team.tsx](packages/seller-dashboard/src/pages/team.tsx)
- [packages/seller-dashboard/src/routes/__root.tsx](packages/seller-dashboard/src/routes/__root.tsx)
- [spree/api/app/controllers/spree/api/v3/admin/products/variants_controller.rb](spree/api/app/controllers/spree/api/v3/admin/products/variants_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/products_controller.rb](spree/api/app/controllers/spree/api/v3/admin/products_controller.rb)
- [spree/api/app/controllers/spree/api/v3/resource_controller.rb](spree/api/app/controllers/spree/api/v3/resource_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/products/filters_controller.rb](spree/api/app/controllers/spree/api/v3/store/products/filters_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/products_controller.rb](spree/api/app/controllers/spree/api/v3/store/products_controller.rb)
- [spree/api/app/serializers/spree/api/v3/product_filters_serializer.rb](spree/api/app/serializers/spree/api/v3/product_filters_serializer.rb)
- [spree/api/app/services/spree/api/v3/filters_aggregator.rb](spree/api/app/services/spree/api/v3/filters_aggregator.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/products_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/products_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/products/filters_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/products/filters_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/products_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/products_controller_spec.rb)
- [spree/api/spec/services/spree/api/v3/filters_aggregator_spec.rb](spree/api/spec/services/spree/api/v3/filters_aggregator_spec.rb)
- [spree/core/app/models/concerns/spree/product_scopes.rb](spree/core/app/models/concerns/spree/product_scopes.rb)
- [spree/core/app/models/spree/product.rb](spree/core/app/models/spree/product.rb)
- [spree/core/app/models/spree/search_provider/base.rb](spree/core/app/models/spree/search_provider/base.rb)
- [spree/core/app/models/spree/search_provider/database.rb](spree/core/app/models/spree/search_provider/database.rb)
- [spree/core/app/models/spree/variant.rb](spree/core/app/models/spree/variant.rb)
- [spree/core/app/services/spree/search_provider/custom_field_schema.rb](spree/core/app/services/spree/search_provider/custom_field_schema.rb)
- [spree/core/spec/models/spree/product/scopes_spec.rb](spree/core/spec/models/spree/product/scopes_spec.rb)
- [spree/core/spec/models/spree/product_spec.rb](spree/core/spec/models/spree/product_spec.rb)
- [spree/core/spec/models/spree/search_provider/database_spec.rb](spree/core/spec/models/spree/search_provider/database_spec.rb)
- [spree/core/spec/models/spree/variant_spec.rb](spree/core/spec/models/spree/variant_spec.rb)
- [spree/core/spec/services/spree/search_provider/custom_field_schema_spec.rb](spree/core/spec/services/spree/search_provider/custom_field_schema_spec.rb)
- [spree/providers/meilisearch/app/models/spree_meilisearch/search_provider.rb](spree/providers/meilisearch/app/models/spree_meilisearch/search_provider.rb)
- [spree/providers/meilisearch/app/presenters/spree_meilisearch/product_presenter.rb](spree/providers/meilisearch/app/presenters/spree_meilisearch/product_presenter.rb)
- [spree/providers/meilisearch/spec/models/spree_meilisearch/search_provider_spec.rb](spree/providers/meilisearch/spec/models/spree_meilisearch/search_provider_spec.rb)
- [spree/providers/meilisearch/spec/presenters/spree_meilisearch/product_presenter_spec.rb](spree/providers/meilisearch/spec/presenters/spree_meilisearch/product_presenter_spec.rb)

</details>



Spree Commerce provides a pluggable **SearchProvider** architecture that allows developers to switch between different search backends. By default, Spree supports a standard Database provider (using Ransack and ActiveRecord) and a high-performance Meilisearch provider. This system handles product discovery, multi-faceted filtering, and sorting across different markets and locales.

## SearchProvider Architecture

The search system is built around a strategy pattern where a `SearchProvider` class implements a common interface for querying products. The active provider is determined by the `Spree::Config.search_provider_class` setting.

### Key Components

| Component | Role |
| :--- | :--- |
| `Spree::SearchProvider::Base` | Abstract base class defining the required interface for all providers [spree/core/app/models/spree/search_provider/base.rb](). |
| `Spree::SearchProvider::Database` | Default provider using SQL queries, Ransack, and the `FiltersAggregator` [spree/core/app/models/spree/search_provider/database.rb:3-63](). |
| `Spree_Meilisearch::SearchProvider` | Integration with the Meilisearch engine for typo-tolerant, fast search [spree/providers/meilisearch/app/models/spree_meilisearch/search_provider.rb](). |
| `Spree_Meilisearch::ProductPresenter` | Transforms Spree models into flat JSON documents for external indexing [spree/providers/meilisearch/app/presenters/spree_meilisearch/product_presenter.rb](). |
| `Spree::Api::V3::FiltersAggregator` | Calculates facet counts and filter options for the Database provider [spree/api/app/services/spree/api/v3/filters_aggregator.rb](). |

### Data Flow: Storefront API Search
The following diagram illustrates how a search request from the Storefront API travels through the system to the active provider.

**Search Request Flow**
```mermaid
sequenceDiagram
    participant API as "Spree::Api::V3::Store::ProductsController"
    participant Support as "Spree::Api::V3::Store::SearchProviderSupport"
    participant Provider as "Spree_Meilisearch::SearchProvider"
    participant Meili as "Meilisearch Instance"
    participant DB as "PostgreSQL"

    API->>Support: search_provider
    Support->>Provider: new(current_store)
    API->>Provider: search_and_filter(scope, query, filters, sort, page, limit)
    Provider->>Meili: execute_search (JSON Query)
    Meili-->>Provider: hits: [prod_abc_en_USD, prod_xyz_en_USD]
    Provider->>DB: scope.where(id: [abc, xyz])
    DB-->>Provider: ActiveRecord::Relation
    Provider-->>API: SearchResult (products, total_count, pagy)
```
**Sources:** [spree/api/app/controllers/spree/api/v3/store/products_controller.rb:68-82](), [spree/providers/meilisearch/app/models/spree_meilisearch/search_provider.rb]()

---

## Product Indexing and Presenter

For search providers that require an external index (like Meilisearch), Spree uses the `ProductPresenter` to serialize products into a format optimized for search.

### ProductPresenter
The `ProductPresenter` generates documents for a store, extracting localized attributes, prices, and categories [spree/providers/meilisearch/app/presenters/spree_meilisearch/product_presenter.rb]().

*   **Localized Fields:** Attributes like `name`, `description`, and `slug` are extracted using the current locale with fallbacks to the store's default locale.
*   **Price Scoping:** Prices are mapped across currencies to ensure products are correctly indexed per market context.
*   **Category Hierarchy:** The presenter flattens categories, including ancestor IDs to support hierarchical filtering.

**Sources:** [spree/providers/meilisearch/app/presenters/spree_meilisearch/product_presenter.rb]()

---

## Database Search Provider

The `Database` provider is the default implementation (`Spree::SearchProvider::Database`). It uses standard Rails patterns to provide search functionality without external dependencies.

*   **Text Search:** Utilizes the `search` scope on `Spree::Product` [spree/core/app/models/spree/search_provider/database.rb:68]().
*   **Ransack Integration:** Standard filters (e.g., `name_cont`, `price_gte`) are passed directly to Ransack [spree/core/app/models/spree/search_provider/database.rb:73-77]().
*   **FiltersAggregator:** Because SQL databases do not natively provide facet distributions, Spree uses `Spree::Api::V3::FiltersAggregator` to calculate available filter options (colors, sizes, price ranges) based on the current product scope [spree/core/app/models/spree/search_provider/database.rb:86-97]().

**Sources:** [spree/core/app/models/spree/search_provider/database.rb:10-63]()

---

## Meilisearch Provider and Disjunctive Faceting

The `Meilisearch` provider offers advanced features like typo tolerance and disjunctive faceting.

### Disjunctive Faceting and Typed Filters
FiltersAggregator and Meilisearch support disjunctive faceting (multi-select), allowing users to select multiple options across distinct option types or attribute groups simultaneously without narrowing available facet counts to zero for unselected options within the same group.

**Sources:** [spree/api/app/services/spree/api/v3/filters_aggregator.rb](), [spree/providers/meilisearch/app/models/spree_meilisearch/search_provider.rb]()

---

## Custom Field Schemas and Typed Filters

Spree supports custom fields and metafields attached to products (`Spree::HasCustomFields`, `Spree::CustomFieldFilterable`) [spree/core/app/models/spree/product.rb:30-31](). The `Spree::SearchProvider::CustomFieldSchema` class parses and validates these custom attributes for filtering and sorting via `cf_{namespace}_{key}` parameters (e.g., `cf_custom_material_cont`, `sort=cf_custom_weight`) [spree/core/app/services/spree/search_provider/custom_field_schema.rb]().

**Sources:** [spree/core/app/models/spree/product.rb:30-31](), [spree/core/app/services/spree/search_provider/custom_field_schema.rb]()

---

## Building a Custom Search Provider

To build a custom provider (e.g., for Elasticsearch or Algolia), you must create a class that inherits from `Spree::SearchProvider::Base` and implement its required interface.

### Implementation Interface

| Method | Expected Return | Purpose |
| :--- | :--- | :--- |
| `search_and_filter` | `SearchResult` | Execute the search and return product records. |
| `filters` | `FiltersResult` | Return available facets and sort options. |
| `index(product)` | `void` | (Optional) Index a single product. |
| `reindex(scope)` | `void` | (Optional) Batch index products. |

### Code Mapping: Search Entities
The following diagram maps the conceptual search flow to specific classes and methods within the codebase.

**Code Entity Map**
```mermaid
graph TD
    subgraph "Request Layer"
        P_CTRL["Spree::Api::V3::Store::ProductsController"]
        F_CTRL["Spree::Api::V3::Store::Products::FiltersController"]
    end

    subgraph "Provider Layer"
        BASE["Spree::SearchProvider::Base"]
        DB_PROV["Spree::SearchProvider::Database"]
        MS_PROV["Spree_Meilisearch::SearchProvider"]
    end

    subgraph "Data Processing"
        PRES["Spree_Meilisearch::ProductPresenter"]
        AGGR["Spree::Api::V3::FiltersAggregator"]
        S_RES["Spree::SearchProvider::SearchResult"]
    end

    P_CTRL -- "calls" --> MS_PROV
    F_CTRL -- "calls" --> MS_PROV
    MS_PROV -- "inherits" --> BASE
    DB_PROV -- "inherits" --> BASE
    
    MS_PROV -- "uses" --> PRES
    DB_PROV -- "uses" --> AGGR
    
    MS_PROV -- "returns" --> S_RES
    DB_PROV -- "returns" --> S_RES
```

**Sources:** [spree/core/app/models/spree/search_provider/base.rb](), [spree/core/app/models/spree/search_provider/database.rb](), [spree/providers/meilisearch/app/models/spree_meilisearch/search_provider.rb]()

### Configuration
After implementing the provider, register it in a Spree initializer:
```ruby
# config/initializers/spree.rb
Spree.config do |config|
  config.search_provider_class = 'MyCustomSearchProvider'
end
```

**Sources:** [spree/api/app/controllers/concerns/spree/api/v3/store/search_provider_support.rb]()

---

# Page: Creating Extensions and Customization

# Creating Extensions and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.nvmrc](docs/.nvmrc)
- [docs/LICENSE.md](docs/LICENSE.md)
- [docs/README.md](docs/README.md)
- [docs/api-reference/admin-api/monetary-amounts.mdx](docs/api-reference/admin-api/monetary-amounts.mdx)
- [docs/api-reference/tutorials/quick-checkout-with-stripe.mdx](docs/api-reference/tutorials/quick-checkout-with-stripe.mdx)
- [docs/developer/contributing/creating-an-extension.mdx](docs/developer/contributing/creating-an-extension.mdx)
- [docs/developer/contributing/quickstart.mdx](docs/developer/contributing/quickstart.mdx)
- [docs/developer/customization/api.mdx](docs/developer/customization/api.mdx)
- [docs/developer/customization/checkout.mdx](docs/developer/customization/checkout.mdx)
- [docs/developer/customization/decorators.mdx](docs/developer/customization/decorators.mdx)
- [docs/developer/customization/model-preferences.mdx](docs/developer/customization/model-preferences.mdx)
- [docs/developer/sdk/extending.mdx](docs/developer/sdk/extending.mdx)
- [docs/plans/5.5-client-side-money-normalization.md](docs/plans/5.5-client-side-money-normalization.md)
- [docs/plans/6.0-money-correctness.md](docs/plans/6.0-money-correctness.md)
- [docs/plans/6.0-typed-preferences.md](docs/plans/6.0-typed-preferences.md)
- [packages/dashboard-core/src/components/preferences-form.tsx](packages/dashboard-core/src/components/preferences-form.tsx)
- [spree/api/app/controllers/concerns/spree/api/v3/admin/subclassed_resource.rb](spree/api/app/controllers/concerns/spree/api/v3/admin/subclassed_resource.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/strict_money_params.rb](spree/api/app/controllers/concerns/spree/api/v3/strict_money_params.rb)
- [spree/api/app/controllers/spree/api/v3/admin/delivery_methods_controller.rb](spree/api/app/controllers/spree/api/v3/admin/delivery_methods_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/orders/fulfillments_controller.rb](spree/api/app/controllers/spree/api/v3/admin/orders/fulfillments_controller.rb)
- [spree/api/app/controllers/spree/api/v3/seller/delivery_methods_controller.rb](spree/api/app/controllers/spree/api/v3/seller/delivery_methods_controller.rb)
- [spree/api/lib/spree/api.rb](spree/api/lib/spree/api.rb)
- [spree/api/lib/spree/api/extension_fields.rb](spree/api/lib/spree/api/extension_fields.rb)
- [spree/api/lib/spree/api/openapi/schema_helper.rb](spree/api/lib/spree/api/openapi/schema_helper.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/delivery_methods_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/delivery_methods_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/orders/fulfillments_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/orders/fulfillments_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/orders/fulfillments_spec.rb](spree/api/spec/integration/spree/api/v3/admin/orders/fulfillments_spec.rb)
- [spree/api/spec/lib/spree/api/extension_fields_spec.rb](spree/api/spec/lib/spree/api/extension_fields_spec.rb)
- [spree/core/app/models/concerns/spree/calculated_adjustments.rb](spree/core/app/models/concerns/spree/calculated_adjustments.rb)
- [spree/core/app/models/concerns/spree/preference_schema.rb](spree/core/app/models/concerns/spree/preference_schema.rb)
- [spree/core/app/models/concerns/spree/preference_schema/json_schema.rb](spree/core/app/models/concerns/spree/preference_schema/json_schema.rb)
- [spree/core/app/models/concerns/spree/typed_associations.rb](spree/core/app/models/concerns/spree/typed_associations.rb)
- [spree/core/app/models/spree/fulfillment_changer.rb](spree/core/app/models/spree/fulfillment_changer.rb)
- [spree/core/app/models/spree/line_item.rb](spree/core/app/models/spree/line_item.rb)
- [spree/core/app/models/spree/order_inventory.rb](spree/core/app/models/spree/order_inventory.rb)
- [spree/core/app/workflows/spree/fulfillments/cancel.rb](spree/core/app/workflows/spree/fulfillments/cancel.rb)
- [spree/core/app/workflows/spree/fulfillments/create.rb](spree/core/app/workflows/spree/fulfillments/create.rb)
- [spree/core/app/workflows/spree/fulfillments/fulfill.rb](spree/core/app/workflows/spree/fulfillments/fulfill.rb)
- [spree/core/lib/spree/core/dependencies.rb](spree/core/lib/spree/core/dependencies.rb)
- [spree/core/lib/spree/core/model_extensions.rb](spree/core/lib/spree/core/model_extensions.rb)
- [spree/core/lib/spree/core/preferences/masking.rb](spree/core/lib/spree/core/preferences/masking.rb)
- [spree/core/lib/spree/core/preferences/preferable.rb](spree/core/lib/spree/core/preferences/preferable.rb)
- [spree/core/lib/spree/core/preferences/preferable_class_methods.rb](spree/core/lib/spree/core/preferences/preferable_class_methods.rb)
- [spree/core/spec/lib/spree/core/model_extensions_spec.rb](spree/core/spec/lib/spree/core/model_extensions_spec.rb)
- [spree/core/spec/models/spree/fulfilment_changer_spec.rb](spree/core/spec/models/spree/fulfilment_changer_spec.rb)
- [spree/core/spec/models/spree/inventory_unit_spec.rb](spree/core/spec/models/spree/inventory_unit_spec.rb)
- [spree/core/spec/models/spree/line_item_spec.rb](spree/core/spec/models/spree/line_item_spec.rb)
- [spree/core/spec/models/spree/order_inventory_spec.rb](spree/core/spec/models/spree/order_inventory_spec.rb)
- [spree/core/spec/models/spree/preference_schema/json_schema_spec.rb](spree/core/spec/models/spree/preference_schema/json_schema_spec.rb)
- [spree/core/spec/models/spree/preferences/masking_spec.rb](spree/core/spec/models/spree/preferences/masking_spec.rb)
- [spree/core/spec/models/spree/preferences/preferable_spec.rb](spree/core/spec/models/spree/preferences/preferable_spec.rb)
- [spree/core/spec/models/spree/product_preorder_spec.rb](spree/core/spec/models/spree/product_preorder_spec.rb)
- [spree/core/spec/workflows/spree/fulfillments/cancel_spec.rb](spree/core/spec/workflows/spree/fulfillments/cancel_spec.rb)
- [spree/core/spec/workflows/spree/fulfillments/create_spec.rb](spree/core/spec/workflows/spree/fulfillments/create_spec.rb)
- [spree/core/spec/workflows/spree/fulfillments/fulfill_spec.rb](spree/core/spec/workflows/spree/fulfillments/fulfill_spec.rb)
- [spree/template.rb](spree/template.rb)

</details>



This guide provides technical specifications for extending Spree Commerce without forking core packages. It covers extension scaffolding, structural modifications via decorators and typed model preferences, service overriding through dependency injection (`Spree::Core::Dependencies`), API schema extensions, permission configurations, and client-side TypeScript type synchronization.

---

## 1. Extension Architecture and Scaffolding

Spree extensions are standalone Ruby gems implemented as Rails Engines. They integrate with Spree's core runtime, models, API controllers, and background event buses without altering the underlying engine source code [docs/developer/contributing/creating-an-extension.mdx:6-8]().

### Scaffolding a New Extension
Extensions are generated using the `spree_extension` CLI generator (`>= 2.0`) [docs/developer/contributing/creating-an-extension.mdx:27-38]():

```bash
gem install spree_extension -v '>= 2.0'
spree-extension create reviews
cd spree_reviews
```

The generated engine separates database models, API controllers, serializers, and test suites (`spec/dummy`) [docs/developer/contributing/creating-an-extension.mdx:40-42]().

```mermaid
graph TD
    subgraph "SpreeExtensionGem[spree_reviews]"
        Engine["lib/spree_reviews/engine.rb"]
        Models["app/models/spree/review.rb"]
        Controllers["app/controllers/spree/api/v3/admin/reviews_controller.rb"]
        Serializers["app/serializers/spree/api/v3/review_serializer.rb"]
        Migration["db/migrate/20260901000000_create_spree_reviews.rb"]
    end

    subgraph "SpreeCore[Spree Core Engine]"
        BaseClass["Spree.base_class"]
        BaseController["Spree::Api::V3::Admin::BaseController"]
        EventBus["Spree::Publishable"]
    end

    Migration --> Models
    Models -->|Inherits| BaseClass
    Models -->|Includes| EventBus
    Controllers -->|Inherits| BaseController
    Engine -->|Loads into| SpreeCore
```

Sources: [docs/developer/contributing/creating-an-extension.mdx:6-92]()

---

## 2. Decorators and Model Extensions

When modifying core Spree models (e.g., `Spree::Variant` or `Spree::Order`), Spree encourages structural extensions using Ruby's `Module#prepend` [docs/developer/contributing/creating-an-extension.mdx:20-21]().

### Model Decorators
A model decorator wraps methods to inject domain logic while preserving super-chain execution [docs/developer/contributing/creating-an-extension.mdx:141-154]():

```ruby
module SpreeSimpleSales
  module VariantDecorator
    def price_in(currency)
      return super unless sale_price.present?
      Spree::Price.new(variant_id: self.id, amount: self.sale_price, currency: currency)
    end
  end
end

Spree::Variant.prepend SpreeSimpleSales::VariantDecorator
```

### Typed Model Preferences
To add extensible configuration or dynamic schema attributes to models without explicit columns, Spree provides `Spree::Preferences::Preferable` and `Spree::PreferenceSchema` [docs/developer/customization/model-preferences.mdx:1-40](), [spree/core/app/models/concerns/spree/preference_schema.rb:1-15]():

```ruby
module Spree
  class Brand < Spree.base_class
    preference :featured, :boolean, default: false
    preference :display_name, :string
    preference :commission_rate, :decimal, default: 0.10

    exposes_preferences :featured, :display_name, :commission_rate
  end
end
```

The `exposes_preferences` macro generates direct attribute readers, writers, and boolean predicates (`brand.featured`, `brand.featured=`, `brand.featured?`) mapped onto the underlying `preferences` JSON/JSONB column [docs/developer/customization/model-preferences.mdx:103-122]().

Sources: [docs/developer/contributing/creating-an-extension.mdx:141-154](), [docs/developer/customization/model-preferences.mdx:1-122](), [spree/core/app/models/concerns/spree/preference_schema.rb:1-40]()

---

## 3. Dependency Injection

Spree uses `Spree::Core::Dependencies` as a centralized registry to inject workflows, services, and policies [spree/core/lib/spree/core/dependencies.rb:3-16](). Host applications and extensions override these injection points inside initializers.

```mermaid
graph LR
    Initializer["config/initializers/spree.rb"] -->|Configures| DependencyRegistry["Spree::Core::Dependencies"]
    DependencyRegistry -->|Resolves| CartWorkflow["Spree::Carts::AddItem"]
    DependencyRegistry -->|Resolves| OrderWorkflow["Spree::Orders::Create"]
    DependencyRegistry -->|Resolves| FulfillmentWorkflow["Spree::Fulfillments::Create"]
    DependencyRegistry -->|Resolves| AbilityClass["Spree::Ability"]
```

### Overriding Services and Workflows
To substitute a core cart workflow or fulfillment handler with a custom implementation:

```ruby
# config/initializers/spree.rb
Spree.dependencies do |dependency|
  dependency.cart_add_item_workflow = 'MyCustomExtension::Carts::AddItem'
  dependency.fulfillment_create_workflow = 'MyCustomExtension::Fulfillments::Create'
end
```

Key injection points configured in `Spree::Core::Dependencies`:

| Injection Point Key | Default Implementation Class | Purpose |
| :--- | :--- | :--- |
| `cart_add_item_workflow` | `Spree::Carts::AddItem` | Validates and adds items to active carts [spree/core/lib/spree/core/dependencies.rb:22]() |
| `order_create_workflow` | `Spree::Orders::Create` | Converts completed carts into immutable orders [spree/core/lib/spree/core/dependencies.rb:77]() |
| `fulfillment_create_workflow` | `Spree::Fulfillments::Create` | Allocates inventory and provisions order parcels [spree/core/lib/spree/core/dependencies.rb:85]() |
| `ability_class` | `Spree::Ability` | Staff and back-office authorization rules [spree/core/lib/spree/core/dependencies.rb:8]() |

Sources: [spree/core/lib/spree/core/dependencies.rb:3-123]()

---

## 4. API and Permission Customization

Extensions expose new resources to the Store API (`Spree::Api::V3::Store`) and Admin API (`Spree::Api::V3::Admin`) by inheriting from `ResourceController` and utilizing `BaseSerializer` [docs/developer/contributing/creating-an-extension.mdx:130-187]().

### Serializers and Request Validation
```ruby
module Spree
  module Api
    module V3
      module Admin
        class ReviewSerializer < V3::BaseSerializer
          typelize approved: :boolean, rating: :number
          attributes :approved, :rating, :body, :created_at
        end
      end
    end
  end
end
```

Controllers define strict parameters using `request_params` blocks that automatically compile to OpenAPI schemas and TypeScript SDK definitions [docs/developer/contributing/creating-an-extension.mdx:158-187]():

```ruby
module Spree
  module Api
    module V3
      module Admin
        class ReviewsController < ResourceController
          scoped_resource :reviews

          request_params :review do |body|
            body.attribute :product_id, :id, required: true, on: :create
            body.attribute :rating, :integer, required: true, on: :create
            body.attribute :body, :string
            body.attribute :approved, :boolean
          end
        end
      end
    end
  end
end
```

Sources: [docs/developer/contributing/creating-an-extension.mdx:94-189](), [spree/api/app/controllers/spree/api/v3/admin/orders/fulfillments_controller.rb:12-49]()

---

## 5. SDK Extension and Type Safety

When API fields or models are added via extensions, TypeScript SDK types are updated in consumer applications using **Declaration Merging** [docs/developer/contributing/creating-an-extension.mdx:17-18]().

```mermaid
sequenceDiagram
    participant Rails as "Ruby Extension API"
    participant Typelizer as "Typelizer Generator"
    participant SDK as "@spree/sdk"
    participant App as "TypeScript Frontend"

    Rails->>Typelizer: Serializer Attributes & Typelize declarations
    Typelizer->>SDK: Emits TypeScript Interfaces & Zod Schemas
    SDK->>App: Provides Type-Safe Client Methods
```

Sources: [docs/developer/contributing/creating-an-extension.mdx:17-19](), [spree/api/lib/spree/api/openapi/schema_helper.rb:1-60]()

---

## 6. Testing Extensions

Extensions rely on a generated Rails dummy application inside `spec/dummy` for integration testing via RSpec and FactoryBot [docs/developer/contributing/creating-an-extension.mdx:40-42]().

### Model and Workflow Spec Example
```ruby
RSpec.describe Spree::Review, type: :model do
  let(:review) { create(:review, rating: 5, approved: false) }

  it 'scopes approved records correctly' do
    expect(Spree::Review.approved).not_to include(review)
    review.update!(approved: true)
    expect(Spree::Review.approved).to include(review)
  end
end
```

Sources: [docs/developer/contributing/creating-an-extension.mdx:40-42](), [spree/core/spec/models/spree/preferences/preferable_spec.rb:1-50]()

---

# Page: Emails and Templates

# Emails and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/admin-api/authentication.mdx](docs/api-reference/admin-api/authentication.mdx)
- [docs/api-reference/admin-api/errors.mdx](docs/api-reference/admin-api/errors.mdx)
- [docs/api-reference/admin-api/introduction.mdx](docs/api-reference/admin-api/introduction.mdx)
- [docs/developer/cli/admin-api.mdx](docs/developer/cli/admin-api.mdx)
- [docs/developer/customization/email-variables.mdx](docs/developer/customization/email-variables.mdx)
- [docs/developer/customization/emails.mdx](docs/developer/customization/emails.mdx)
- [docs/plans/5.5-admin-api-cli.md](docs/plans/5.5-admin-api-cli.md)
- [docs/plans/6.0-email-template-editor.md](docs/plans/6.0-email-template-editor.md)
- [docs/user/settings/emails.mdx](docs/user/settings/emails.mdx)
- [packages/admin-sdk/examples/email-templates/send-test.ts](packages/admin-sdk/examples/email-templates/send-test.ts)
- [packages/cli/scripts/bundle-spec.mjs](packages/cli/scripts/bundle-spec.mjs)
- [packages/cli/scripts/generate-endpoints-doc.mjs](packages/cli/scripts/generate-endpoints-doc.mjs)
- [packages/cli/src/api/body.ts](packages/cli/src/api/body.ts)
- [packages/cli/src/api/output.ts](packages/cli/src/api/output.ts)
- [packages/cli/src/api/params.ts](packages/cli/src/api/params.ts)
- [packages/cli/src/api/ping.ts](packages/cli/src/api/ping.ts)
- [packages/cli/src/api/spec.ts](packages/cli/src/api/spec.ts)
- [packages/cli/src/commands/api.ts](packages/cli/src/commands/api.ts)
- [packages/cli/src/commands/auth.ts](packages/cli/src/commands/auth.ts)
- [packages/cli/src/commands/completion.ts](packages/cli/src/commands/completion.ts)
- [packages/cli/src/config.ts](packages/cli/src/config.ts)
- [packages/cli/tests/api-params.test.ts](packages/cli/tests/api-params.test.ts)
- [packages/cli/tests/completion.test.ts](packages/cli/tests/completion.test.ts)
- [packages/cli/tests/ping.test.ts](packages/cli/tests/ping.test.ts)
- [packages/dashboard-core/src/lib/formatters.ts](packages/dashboard-core/src/lib/formatters.ts)
- [packages/dashboard-ui/src/ui/code-editor.tsx](packages/dashboard-ui/src/ui/code-editor.tsx)
- [packages/dashboard/src/components/spree/email-templates/conflict-dialog.tsx](packages/dashboard/src/components/spree/email-templates/conflict-dialog.tsx)
- [packages/dashboard/src/components/spree/email-templates/email-preview-frame.tsx](packages/dashboard/src/components/spree/email-templates/email-preview-frame.tsx)
- [packages/dashboard/src/components/spree/email-templates/preview-card.tsx](packages/dashboard/src/components/spree/email-templates/preview-card.tsx)
- [packages/dashboard/src/components/spree/email-templates/problems-alert.tsx](packages/dashboard/src/components/spree/email-templates/problems-alert.tsx)
- [packages/dashboard/src/components/spree/email-templates/variables-card.tsx](packages/dashboard/src/components/spree/email-templates/variables-card.tsx)
- [packages/dashboard/src/hooks/use-email-templates.ts](packages/dashboard/src/hooks/use-email-templates.ts)
- [packages/dashboard/src/lib/email-template-variables.test.ts](packages/dashboard/src/lib/email-template-variables.test.ts)
- [packages/dashboard/src/lib/email-template-variables.ts](packages/dashboard/src/lib/email-template-variables.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/emails/templates/$templateId.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/emails/templates/$templateId.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/emails/templates/index.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/emails/templates/index.tsx)
- [spree/api/app/controllers/concerns/spree/api/v3/admin/email_template_lookup.rb](spree/api/app/controllers/concerns/spree/api/v3/admin/email_template_lookup.rb)
- [spree/api/app/controllers/spree/api/v3/admin/email_templates/drafts_controller.rb](spree/api/app/controllers/spree/api/v3/admin/email_templates/drafts_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/email_templates/publications_controller.rb](spree/api/app/controllers/spree/api/v3/admin/email_templates/publications_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/email_templates/restorations_controller.rb](spree/api/app/controllers/spree/api/v3/admin/email_templates/restorations_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/email_templates_controller.rb](spree/api/app/controllers/spree/api/v3/admin/email_templates_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/password_resets_controller.rb](spree/api/app/controllers/spree/api/v3/admin/password_resets_controller.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/email_templates/previews_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/email_templates/previews_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/email_templates/publications_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/email_templates/publications_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/email_templates/restorations_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/email_templates/restorations_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/password_resets_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/password_resets_controller_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/store/customer/password_resets_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/customer/password_resets_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/email_templates_spec.rb](spree/api/spec/integration/spree/api/v3/admin/email_templates_spec.rb)
- [spree/api/spec/support/code_samples_helper.rb](spree/api/spec/support/code_samples_helper.rb)
- [spree/core/app/mailers/spree/admin_user_mailer.rb](spree/core/app/mailers/spree/admin_user_mailer.rb)
- [spree/core/app/mailers/spree/base_mailer.rb](spree/core/app/mailers/spree/base_mailer.rb)
- [spree/core/app/mailers/spree/email_template_mailer.rb](spree/core/app/mailers/spree/email_template_mailer.rb)
- [spree/core/app/mailers/spree/export_mailer.rb](spree/core/app/mailers/spree/export_mailer.rb)
- [spree/core/app/mailers/spree/invitation_mailer.rb](spree/core/app/mailers/spree/invitation_mailer.rb)
- [spree/core/app/mailers/spree/webhook_mailer.rb](spree/core/app/mailers/spree/webhook_mailer.rb)
- [spree/core/app/services/spree/email_templates/check.rb](spree/core/app/services/spree/email_templates/check.rb)
- [spree/core/app/services/spree/email_templates/preview.rb](spree/core/app/services/spree/email_templates/preview.rb)
- [spree/core/app/services/spree/emails/file_system.rb](spree/core/app/services/spree/emails/file_system.rb)
- [spree/core/app/services/spree/emails/renderer.rb](spree/core/app/services/spree/emails/renderer.rb)
- [spree/core/app/services/spree/emails/template_resolver.rb](spree/core/app/services/spree/emails/template_resolver.rb)
- [spree/core/app/workflows/spree/email_templates/discard_draft.rb](spree/core/app/workflows/spree/email_templates/discard_draft.rb)
- [spree/core/app/workflows/spree/email_templates/publish.rb](spree/core/app/workflows/spree/email_templates/publish.rb)
- [spree/core/app/workflows/spree/email_templates/restore_revision.rb](spree/core/app/workflows/spree/email_templates/restore_revision.rb)
- [spree/core/app/workflows/spree/email_templates/revert.rb](spree/core/app/workflows/spree/email_templates/revert.rb)
- [spree/core/app/workflows/spree/email_templates/save_draft.rb](spree/core/app/workflows/spree/email_templates/save_draft.rb)
- [spree/core/config/routes.rb](spree/core/config/routes.rb)
- [spree/core/lib/spree/testing_support/editable_email_templates.rb](spree/core/lib/spree/testing_support/editable_email_templates.rb)
- [spree/core/spec/lib/tasks/cli_spec.rb](spree/core/spec/lib/tasks/cli_spec.rb)
- [spree/core/spec/mailers/spree/admin_user_mailer_spec.rb](spree/core/spec/mailers/spree/admin_user_mailer_spec.rb)
- [spree/core/spec/mailers/spree/base_mailer_spec.rb](spree/core/spec/mailers/spree/base_mailer_spec.rb)
- [spree/core/spec/mailers/spree/invitation_mailer_spec.rb](spree/core/spec/mailers/spree/invitation_mailer_spec.rb)
- [spree/core/spec/services/spree/email_templates/preview_spec.rb](spree/core/spec/services/spree/email_templates/preview_spec.rb)
- [spree/core/spec/workflows/spree/email_templates/restore_revision_spec.rb](spree/core/spec/workflows/spree/email_templates/restore_revision_spec.rb)
- [spree/core/spec/workflows/spree/email_templates/revert_spec.rb](spree/core/spec/workflows/spree/email_templates/revert_spec.rb)
- [spree/core/spec/workflows/spree/email_templates/save_draft_spec.rb](spree/core/spec/workflows/spree/email_templates/save_draft_spec.rb)
- [spree/emails/app/mailers/spree/newsletter_mailer.rb](spree/emails/app/mailers/spree/newsletter_mailer.rb)
- [spree/emails/app/mailers/spree/order_mailer.rb](spree/emails/app/mailers/spree/order_mailer.rb)
- [spree/emails/app/mailers/spree/shipment_mailer.rb](spree/emails/app/mailers/spree/shipment_mailer.rb)
- [spree/emails/app/services/spree/emails/samples/base.rb](spree/emails/app/services/spree/emails/samples/base.rb)
- [spree/emails/spec/mailers/spree/mailer_image_host_spec.rb](spree/emails/spec/mailers/spree/mailer_image_host_spec.rb)
- [spree/emails/spec/mailers/spree/newsletter_mailer_spec.rb](spree/emails/spec/mailers/spree/newsletter_mailer_spec.rb)
- [spree/emails/spec/services/spree/emails/samples_spec.rb](spree/emails/spec/services/spree/emails/samples_spec.rb)

</details>



This leaf page details the implementation of Spree Commerce’s email subsystem, covering ActionMailer subclasses (`Spree::BaseMailer`, `Spree::AdminUserMailer`, `Spree::InvitationMailer`, `Spree::OrderMailer`, `Spree::NewsletterMailer`), the database-backed template resolver, the Liquid/MJML renderer, the Admin API v3 email template editor workflows (drafts, publications, revisions), the server-side preview service, and email serialization variables.

---

## 1. Mailer Architecture and Base Mailer

All transactional and notification emails inherit from `Spree::BaseMailer`, which extends `ActionMailer::Base` [spree/core/app/mailers/spree/base_mailer.rb:1-2](). It handles store-aware locale fallbacks, default header configuration (`from` and `reply_to`), and template rendering via Liquid engines.

### Key Components & Methods

- `Spree::BaseMailer`: Defines global helper methods (`money`, `current_store`, `email_currency`) and implements locale isolation through `with_store_locale` [spree/core/app/mailers/spree/base_mailer.rb:7-37]().
- `mail_template(assigns, template:, **headers)`: Primary rendering entry point for mailer actions. It delegates compilation to `Spree::Emails::Renderer` using a resolved template source and wraps outputs in multipart text and HTML bodies [spree/core/app/mailers/spree/base_mailer.rb:92-101]().
- `Spree::AdminUserMailer`: Manages staff authentication notifications, such as password resets (`password_reset_email`), rendering via `Spree::Emails::UserSerializer` [spree/core/app/mailers/spree/admin_user_mailer.rb:1-27]().
- `Spree::InvitationMailer` & `Spree::NewsletterMailer`: Deliver multi-tenant workspace/store invitations and newsletter subscriptions respectively.

```mermaid
graph TD
  A["Spree::AdminUserMailer"] -->|calls| B["Spree::BaseMailer#mail_template"]
  C["Spree::OrderMailer"] -->|calls| B
  D["Spree::InvitationMailer"] -->|calls| B
  E["Spree::NewsletterMailer"] -->|calls| B
  B -->|invokes| F["Spree::Emails::TemplateResolver"]
  F -->|resolves| G["Spree::Emails::Renderer"]
  G -->|compiles| H["Mail::Message"]
```
Sources: [spree/core/app/mailers/spree/base_mailer.rb:1-185](), [spree/core/app/mailers/spree/admin_user_mailer.rb:1-27]()

---

## 2. Template Resolver and Renderer

Spree decouples email views from hardcoded Ruby ERB files by routing template resolution through a database-first lookup strategy. 

### Implementation Details
- `Spree::Emails::TemplateResolver`: Inherits from `ActionView::FileSystemResolver`. It intercepts template lookups to check whether a store has overridden an editable template in `Spree::EmailTemplate` (or an active draft) before falling back to filesystem or engine defaults [spree/core/app/services/spree/emails/template_resolver.rb]() (see docs/plans).
- `Spree::Emails::Renderer`: Processes raw MJML/Liquid templates, injecting brand configurations (`Spree::Emails::Branding`), localized strings, and sanitized serialization contexts (`Spree::Emails::TemplateData`) [spree/core/app/services/spree/emails/renderer.rb]() [spree/core/app/mailers/spree/base_mailer.rb:118-120]().

```mermaid
graph TD
  subgraph "Template Lookup Flow"
    Req[Spree::BaseMailer#mail_template] --> Res[Spree::Emails::TemplateResolver]
    Res -->|Check DB Override| DB{Spree::EmailTemplate exists?}
    DB -->|Yes| UseDB[Render Stored Template]
    DB -->|No| UseFile[Fallback to Engine File]
    UseDB --> Rend[Spree::Emails::Renderer]
    UseFile --> Rend
    Rend --> Output[Mail::Message]
  end
```
Sources: [spree/core/app/mailers/spree/base_mailer.rb:140-153](), [spree/core/app/services/spree/emails/template_resolver.rb]()

---

## 3. Email Template Editor, Drafts, Publications, and Revisions

Merchants can edit customer-facing templates (confirmations, shipping, layout, and shared partials) directly via the Admin Dashboard UI and Admin API v3 (`/api/v3/admin/email_templates`) [packages/dashboard/src/routes/_authenticated/$storeId/settings/emails/templates/$templateId.tsx:1-79]().

### Core Workflows
- `Spree::EmailTemplates::SaveDraft`: Persists work-in-progress edits to `Spree::EmailTemplateDraft`. Enforces optimistic locking via `lock_version` to prevent concurrent overwrite collisions [spree/core/app/workflows/spree/email_templates/save_draft.rb:1-85]().
- Publications (`Spree::EmailTemplates::Publish`): Validates templates against strict Liquid syntax, variable schemas, and MJML compliance before promoting drafts to published `Spree::EmailTemplate` rows.
- Revisions & Reverting (`Spree::EmailTemplates::RestoreRevision`): Maintains an append-only table (`Spree::EmailTemplateRevision`) tracking each publish event, enabling rollback functionality [spree/core/app/workflows/spree/email_templates/restore_revision.rb:1-33]().

```mermaid
graph TD
  subgraph "Workflow Lifecycle"
    Draft[Spree::EmailTemplates::SaveDraft] -->|Saves uncommitted work| DraftRecord[Spree::EmailTemplateDraft]
    DraftRecord -->|Publish Request| Publish[Spree::EmailTemplates::Publish]
    Publish -->|Validates & Promotes| Published[Spree::EmailTemplate]
    Published -->|Records History| Revision[Spree::EmailTemplateRevision]
    Revision -->|Restores via workflow| Restore[Spree::EmailTemplates::RestoreRevision]
    Restore --> Draft
  end
```
Sources: [spree/core/app/workflows/spree/email_templates/save_draft.rb:1-85](), [spree/core/app/workflows/spree/email_templates/restore_revision.rb:1-33](), [spree/api/spec/integration/spree/api/v3/admin/email_templates_spec.rb:1-141]()

---

## 4. Preview Service and Live Preview

To provide real-time feedback in the React dashboard editor (`packages/dashboard`), Spree implements a server-side preview generation service.

### Execution Flow
- `Spree::EmailTemplates::Preview`: Instantiates sample records (e.g., latest order or company) for the active store, applies unsaved subject/body overrides, processes branding tokens, and executes through `Spree::Emails::Renderer` [spree/core/app/services/spree/email_templates/preview.rb:1-120]().
- `useLivePreview`: A React hook in `@spree/dashboard` that debounces editor input (`PREVIEW_DELAY_MS = 600`), posting payload adjustments to `POST /api/v3/admin/email_templates/{id}/preview` [packages/dashboard/src/components/spree/email-templates/preview-card.tsx:41-135]().

```mermaid
graph TD
  subgraph "Dashboard Live Preview Space"
    Hook["useLivePreview (preview-card.tsx)"] -->|Debounced Payload| API["POST /api/v3/admin/email_templates/{id}/preview"]
    API --> Service["Spree::EmailTemplates::Preview"]
    Service --> Sample["Sample Record Data"]
    Service --> Renderer["Spree::Emails::Renderer"]
    Renderer --> HtmlResult["RenderedHtml / Text"]
    HtmlResult --> Hook
  end
```
Sources: [spree/core/app/services/spree/email_templates/preview.rb:1-120](), [packages/dashboard/src/components/spree/email-templates/preview-card.tsx:41-135]()

---

## 5. Email Variables and Serialization

Templates receive isolated variable contexts derived from API-compatible serializers rather than active database models directly, ensuring payload security and structural stability across versions.

### Serialization Pattern
- `Spree::Emails::TemplateData`: Formats objects into hash maps suitable for Liquid evaluation [spree/core/app/mailers/spree/base_mailer.rb:118-120]().
- `Spree::Emails::UserSerializer`: Prepares customer or admin attributes for mailer contexts [spree/core/app/mailers/spree/admin_user_mailer.rb:12-16]().
- Sample generators (`Spree::Emails::Samples::Base`): Build representative fixture instances for preview rendering when specific record IDs are omitted [spree/emails/app/services/spree/emails/samples/base.rb]().

```mermaid
graph TD
  subgraph "Data Serialization Space"
    Model["ActiveRecord Model (Spree::Order)"] -->|passed to| Serializer["Spree::Emails::TemplateData"]
    Serializer --> HashContext["Safe Hash (Variables Map)"]
    HashContext --> LiquidEngine["Liquid::Template"]
    LiquidEngine --> OutputEmail["Email Body & Subject"]
  end
```
Sources: [spree/core/app/mailers/spree/base_mailer.rb:118-120](), [spree/core/app/mailers/spree/admin_user_mailer.rb:1-27]()

---

# Page: Reporting and Analytics

# Reporting and Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/admin.yaml](docs/api-reference/admin.yaml)
- [docs/api-reference/store.yaml](docs/api-reference/store.yaml)
- [docs/developer/core-concepts/reporting.mdx](docs/developer/core-concepts/reporting.mdx)
- [docs/developer/how-to/extend-reporting.mdx](docs/developer/how-to/extend-reporting.mdx)
- [docs/plans/6.0-analytics-semantic-layer.md](docs/plans/6.0-analytics-semantic-layer.md)
- [packages/admin-sdk/src/admin-client.ts](packages/admin-sdk/src/admin-client.ts)
- [packages/admin-sdk/src/params.ts](packages/admin-sdk/src/params.ts)
- [packages/admin-sdk/src/types/generated/index.ts](packages/admin-sdk/src/types/generated/index.ts)
- [packages/admin-sdk/src/types/index.ts](packages/admin-sdk/src/types/index.ts)
- [packages/dashboard/src/components/spree/nav-counter-badge.tsx](packages/dashboard/src/components/spree/nav-counter-badge.tsx)
- [packages/dashboard/src/locales/ar.json](packages/dashboard/src/locales/ar.json)
- [packages/dashboard/src/locales/de.json](packages/dashboard/src/locales/de.json)
- [packages/dashboard/src/locales/en.json](packages/dashboard/src/locales/en.json)
- [packages/dashboard/src/locales/es.json](packages/dashboard/src/locales/es.json)
- [packages/dashboard/src/locales/fr.json](packages/dashboard/src/locales/fr.json)
- [packages/dashboard/src/locales/pl.json](packages/dashboard/src/locales/pl.json)
- [packages/dashboard/src/locales/zh-CN.json](packages/dashboard/src/locales/zh-CN.json)
- [packages/dashboard/src/routes/_authenticated/$storeId/index.tsx](packages/dashboard/src/routes/_authenticated/$storeId/index.tsx)
- [spree/api/app/controllers/spree/api/v3/admin/dashboard_controller.rb](spree/api/app/controllers/spree/api/v3/admin/dashboard_controller.rb)
- [spree/api/config/routes.rb](spree/api/config/routes.rb)
- [spree/api/lib/spree/api/dependencies.rb](spree/api/lib/spree/api/dependencies.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/dashboard_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/dashboard_controller_spec.rb)
- [spree/core/app/services/spree/seeds/saved_reports.rb](spree/core/app/services/spree/seeds/saved_reports.rb)
- [spree/core/config/locales/en.yml](spree/core/config/locales/en.yml)
- [spree/core/lib/spree/reporting/adapters/live.rb](spree/core/lib/spree/reporting/adapters/live.rb)
- [spree/core/lib/spree/reporting/default_vocabulary.rb](spree/core/lib/spree/reporting/default_vocabulary.rb)
- [spree/core/lib/spree/reporting/query.rb](spree/core/lib/spree/reporting/query.rb)
- [spree/core/lib/spree/reporting/registry.rb](spree/core/lib/spree/reporting/registry.rb)
- [spree/core/lib/spree/reporting/schema.rb](spree/core/lib/spree/reporting/schema.rb)
- [spree/core/spec/lib/spree/reporting/counters_spec.rb](spree/core/spec/lib/spree/reporting/counters_spec.rb)
- [spree/core/spec/lib/spree/reporting/query_spec.rb](spree/core/spec/lib/spree/reporting/query_spec.rb)
- [spree/core/spec/lib/spree/reporting/registry_spec.rb](spree/core/spec/lib/spree/reporting/registry_spec.rb)
- [spree/core/spec/lib/spree/reporting/schema_spec.rb](spree/core/spec/lib/spree/reporting/schema_spec.rb)

</details>



## Purpose and Scope
This page documents Spree's semantic reporting and analytics layer. It covers the vocabulary registry, schema validation, query parsing, the live ActiveRecord adapter, saved reports, dashboard metrics endpoints, and how developers can extend the reporting system with custom metrics and dimensions.

Sources: `[docs/developer/core-concepts/reporting.mdx]()`, `[packages/admin-sdk/src/admin-client.ts:197-253]()`

---

## 1. Semantic Reporting Architecture
Spree provides an abstract semantic layer for analytics that decouples front-end dashboard components and BI consumers from underlying database tables. The reporting subsystem translates high-level analytics specifications—such as metrics, dimensions, time grains, date filters, and `having` conditions—into optimized queries executed through storage adapters.

### Diagram: Reporting Data Flow
```mermaid
graph TD
    Dashboard["Dashboard Client UI"] -->|HTTP POST /api/v3/admin/dashboard/metrics| DashboardController["Spree::Api::V3::Admin::DashboardController"]
    DashboardController -->|Execute Query| ReportingQuery["Spree::Reporting::Query"]
    ReportingQuery -->|Validate against| ReportingSchema["Spree::Reporting::Schema"]
    ReportingSchema -->|Consult Registry| ReportingRegistry["Spree::Reporting::Registry"]
    ReportingQuery -->|Dispatch via Adapter| LiveAdapter["Spree::Reporting::Adapters::Live"]
    LiveAdapter -->|SQL Aggregations| ActiveRecord["ActiveRecord / Database"]
```
Sources: `[packages/admin-sdk/src/admin-client.ts:232-253]()`, `[spree/core/lib/spree/reporting/query.rb]()`

---

## 2. Vocabulary and Registry
The reporting registry (`Spree::Reporting::Registry`) maintains definitions for all available metrics and dimensions. The default vocabulary (`Spree::Reporting::DefaultVocabulary`) defines standard commerce metrics—such as gross merchandise value (GMV), net sales, order counts, average order value (AOV), and units sold—along with dimensions like order dates, customer groups, sales channels, markets, and product categories.

- **Metrics**: Aggregations like `total_sales`, `orders_count`, and `items_sold`.
- **Dimensions**: Grouping keys supporting time grains (`hour`, `day`, `week`, `month`) and optional empty-row inclusion (`include_empty`).

Sources: `[spree/core/lib/spree/reporting/registry.rb]()`, `[spree/core/lib/spree/reporting/default_vocabulary.rb]()`, `[packages/admin-sdk/src/admin-client.ts:226-247]()`

---

## 3. Schema and Validation
The reporting schema (`Spree::Reporting::Schema`) exposes metadata regarding registered metrics and dimensions through the Admin API schema endpoint (`/api/v3/admin/reporting/schema`). This enables clients such as `@spree/admin-sdk` and the React admin dashboard to dynamically build query builders, charts, and filter controls.

Queries are strongly typed in TypeScript:
```typescript
export type ReportingQuery = {
  metrics: string[]
  dimensions?: Array<
    | string
    | {
        name: string
        grain?: ReportingGrain
        include_empty?: boolean
      }
  >
  filters?: Array<{ dimension: string; op: 'eq' | 'in'; value: string | string[] }>
  having?: Array<{ metric: string; op: ReportingMetricFilterOp; value: number }>
  compare?: ReportingCompare
  start_date?: string
  end_date?: string
}
```
Sources: `[packages/admin-sdk/src/admin-client.ts:232-253]()`, `[spree/core/lib/spree/reporting/schema.rb]()`

---

## 4. Query Building and Live Adapters
The query processor (`Spree::Reporting::Query`) parses incoming query hashes, validates requested metrics and dimensions against the schema, applies date ranges, filters, and `having` clauses, and dispatches execution to the configured adapter.

- **Live Adapter (`Spree::Reporting::Adapters::Live`)**: Translates semantic reporting queries directly into SQL executed via Active Record against the primary database (PostgreSQL, MySQL, or SQLite). It manages time-series grouping, period comparisons (`previous_period`, `previous_year`), and aggregate filtering.

### Diagram: Query Execution Flow
```mermaid
graph TD
    Client["Admin SDK Client"] -->|Query Payload| API["Spree::Api::V3::Admin::DashboardController"]
    API -->|Spree::Reporting::Query.new| Query["Spree::Reporting::Query"]
    Query -->|Spree::Reporting::Schema.validate!| Schema["Spree::Reporting::Schema"]
    Query -->|Spree::Reporting::Adapters::Live.call| Adapter["Spree::Reporting::Adapters::Live"]
    Adapter -->|ActiveRecord SQL| DB["ActiveRecord::Base.connection"]
```
Sources: `[spree/core/lib/spree/reporting/query.rb]()`, `[spree/core/lib/spree/reporting/adapters/live.rb]`, `[packages/admin-sdk/src/admin-client.ts:232-253]()`

---

## 5. Saved Reports and Dashboard Metrics Endpoint
Merchants can persist frequently used analytics queries as **Saved Reports** (`Spree::SavedReport`). Seed data populates default reports upon installation (`[spree/core/app/services/spree/seeds/saved_reports.rb]()`).

The dashboard API controller (`[spree/api/app/controllers/spree/api/v3/admin/dashboard_controller.rb]()`) serves endpoints for summary KPI widgets, chart metrics, and schema discovery.

Sources: `[spree/core/app/services/spree/seeds/saved_reports.rb]()`, `[spree/api/app/controllers/spree/api/v3/admin/dashboard_controller.rb]()`

---

## 6. Extending Reporting
Custom metrics and dimensions can be registered during engine initialization or inside custom extension initializers.

To add a custom metric:
```ruby
Spree::Reporting::Registry.register_metric(:custom_metric) do
  # custom aggregation logic
end
```

Refer to `[docs/developer/how-to/extend-reporting.mdx]()` for detailed walkthroughs on implementing custom data adapters or custom metric aggregations.

Sources: `[docs/developer/how-to/extend-reporting.mdx]()`, `[spree/core/lib/spree/reporting/registry.rb]()`

---

# Page: Agentic and MCP Tooling

# Agentic and MCP Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/agentic/docs-mcp.mdx](docs/developer/agentic/docs-mcp.mdx)
- [docs/developer/mcp/custom-tools.mdx](docs/developer/mcp/custom-tools.mdx)
- [docs/developer/mcp/overview.mdx](docs/developer/mcp/overview.mdx)
- [docs/developer/mcp/permissions.mdx](docs/developer/mcp/permissions.mdx)
- [docs/developer/mcp/quick-start.mdx](docs/developer/mcp/quick-start.mdx)
- [docs/developer/mcp/tools.mdx](docs/developer/mcp/tools.mdx)
- [docs/plans/6.0-action-actors.md](docs/plans/6.0-action-actors.md)
- [docs/plans/6.0-mcp-server.md](docs/plans/6.0-mcp-server.md)
- [docs/plans/6.0-telemetry-and-update-check.md](docs/plans/6.0-telemetry-and-update-check.md)
- [docs/plans/decisions.md](docs/plans/decisions.md)
- [packages/admin-sdk/src/types/generated/Actor.ts](packages/admin-sdk/src/types/generated/Actor.ts)
- [spree/api/lib/spree/api/agent_workflow_endpoints.rb](spree/api/lib/spree/api/agent_workflow_endpoints.rb)
- [spree/api/lib/spree/api/agent_write_schemas.rb](spree/api/lib/spree/api/agent_write_schemas.rb)
- [spree/api/lib/spree/api/engine.rb](spree/api/lib/spree/api/engine.rb)
- [spree/api/spec/integration/spree/api/v3/admin/seller_requirement_submissions_spec.rb](spree/api/spec/integration/spree/api/v3/admin/seller_requirement_submissions_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/sellers_spec.rb](spree/api/spec/integration/spree/api/v3/admin/sellers_spec.rb)
- [spree/api/spec/lib/spree/agent_tools/api_dispatch_spec.rb](spree/api/spec/lib/spree/agent_tools/api_dispatch_spec.rb)
- [spree/api/spec/lib/spree/agent_tools/authorization_spec.rb](spree/api/spec/lib/spree/agent_tools/authorization_spec.rb)
- [spree/api/spec/tools/spree/agent_tools/workflow_tool_arguments_spec.rb](spree/api/spec/tools/spree/agent_tools/workflow_tool_arguments_spec.rb)
- [spree/core/app/tools/spree/agent_tools/create_export.rb](spree/core/app/tools/spree/agent_tools/create_export.rb)
- [spree/core/app/tools/spree/agent_tools/delete_resource.rb](spree/core/app/tools/spree/agent_tools/delete_resource.rb)
- [spree/core/app/tools/spree/agent_tools/describe_import_mapping.rb](spree/core/app/tools/spree/agent_tools/describe_import_mapping.rb)
- [spree/core/app/tools/spree/agent_tools/describe_reporting.rb](spree/core/app/tools/spree/agent_tools/describe_reporting.rb)
- [spree/core/app/tools/spree/agent_tools/propose_import_mapping.rb](spree/core/app/tools/spree/agent_tools/propose_import_mapping.rb)
- [spree/core/app/tools/spree/agent_tools/query_report.rb](spree/core/app/tools/spree/agent_tools/query_report.rb)
- [spree/core/lib/spree/agent_tools.rb](spree/core/lib/spree/agent_tools.rb)
- [spree/core/lib/spree/agent_tools/api_dispatch.rb](spree/core/lib/spree/agent_tools/api_dispatch.rb)
- [spree/core/lib/spree/agent_tools/context.rb](spree/core/lib/spree/agent_tools/context.rb)
- [spree/core/lib/spree/agent_tools/default_catalog.rb](spree/core/lib/spree/agent_tools/default_catalog.rb)
- [spree/core/lib/spree/agent_tools/workflow_schema.rb](spree/core/lib/spree/agent_tools/workflow_schema.rb)
- [spree/core/lib/spree/agent_tools/workflow_tool.rb](spree/core/lib/spree/agent_tools/workflow_tool.rb)
- [spree/mcp/lib/spree/mcp/server.rb](spree/mcp/lib/spree/mcp/server.rb)
- [spree/mcp/lib/spree/mcp/tool_adapter.rb](spree/mcp/lib/spree/mcp/tool_adapter.rb)
- [spree/mcp/spec/lib/spree/mcp/server_spec.rb](spree/mcp/spec/lib/spree/mcp/server_spec.rb)

</details>



This wiki page provides an overview of Spree Commerce's AI-facing surfaces, including the Admin Model Context Protocol (MCP) server, the core agent tool registry, and agent skills/LLM documentation structures. 

As a PARENT page, this document outlines the high-level architecture and relationships between Spree's agentic layers. For deeper technical specifics, refer to the child pages:
- [MCP Server](#7.1)
- [Agent Tools Registry](#7.2)
- [Agent Skills and Developer Workflows](#7.3)

---

## Overview of AI Integration Surfaces

Spree exposes its commerce domain logic to AI agents and conversational interfaces through standardized protocols and modular registries. Rather than wrapping individual controllers or endpoints manually, Spree maintains a decoupled tool registry in `spree_core` [docs/plans/6.0-mcp-server.md:37-46]() that translates model requests into authenticated workflow executions and API queries [spree/mcp/lib/spree/mcp/server.rb:12-44]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Prompt: Cancel order R1002""]
        B[""Query revenue by channel""]
    end

    subgraph "Protocol Adapter Space"
        C["Spree::Mcp::Server<br/>spree/mcp/lib/spree/mcp/server.rb"]
        D["Spree::Mcp::ToolAdapter<br/>spree/mcp/lib/spree/mcp/tool_adapter.rb"]
    end

    subgraph "Code Entity Space"
        E["Spree::AgentTools::WorkflowTool<br/>spree/core/lib/spree/agent_tools/workflow_tool.rb"]
        F["Spree::AgentTools::QueryReport<br/>spree/core/app/tools/spree/agent_tools/query_report.rb"]
        G["Spree::Orders::Cancel<br/>Workflow Execution"]
        H["Spree::Reporting::Query<br/>Semantic Engine"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> H
```
*Sources: [spree/mcp/lib/spree/mcp/server.rb:12-61](), [spree/mcp/lib/spree/mcp/tool_adapter.rb:12-25](), [spree/core/lib/spree/agent_tools/workflow_tool.rb:14-46](), [spree/core/app/tools/spree/agent_tools/query_report.rb:7-30]() *

---

## 7.1. MCP Server

The `spree_mcp` engine provides a Model Context Protocol server implementation mounted at `POST /api/v3/admin/mcp` [docs/plans/6.0-mcp-server.md:12-16](). It acts as a protocol adapter over Spree's agent tool registry [docs/plans/6.0-mcp-server.md:16-19](), translating JSON-RPC requests into tool executions, resource listings, and secure data reads.

The server handles authentication via standard secret API keys (`X-Spree-API-Key`) and ties execution to specific security scopes and tenant contexts [spree/mcp/spec/lib/spree/mcp/server_spec.rb:8-19](). For comprehensive documentation on endpoint behavior, tool adapters, OAuth/API-key authentication, permissions, and request specs, see the child page:
- For details, see [MCP Server](#7.1)

```mermaid
graph TD
    subgraph "Transport & Request Layer"
        API["POST /api/v3/admin/mcp<br/>spree_mcp Engine"]
    end

    subgraph "Server & Protocol Adaptation"
        Server["Spree::Mcp::Server.for(context)<br/>spree/mcp/lib/spree/mcp/server.rb"]
        Adapter["Spree::Mcp::ToolAdapter.build(tool)<br/>spree/mcp/lib/spree/mcp/tool_adapter.rb"]
    end

    subgraph "Registry & Execution"
        Registry["Spree.admin_agent_tools<br/>spree/core/lib/spree/agent_tools.rb"]
    end

    API --> Server
    Server --> Registry
    Registry --> Adapter
```
*Sources: [spree/mcp/lib/spree/mcp/server.rb:46-61](), [spree/mcp/lib/spree/mcp/tool_adapter.rb:12-25]() *

---

## 7.2. Agent Tools Registry

The agent tool registry (`Spree.admin_agent_tools`) lives inside `spree_core` and maintains the catalog of generic reads, report query tools, and workflow-backed write tools [docs/plans/6.0-mcp-server.md:37-46](). 

Tools inherit from `Spree::AgentTool` and utilize parameter mapping schemas derived directly from backend service signatures and OpenAPI specifications [docs/plans/6.0-mcp-server.md:54-61](). Workflow-backed tools (such as `Spree::AgentTools::WorkflowTool`) automatically leverage existing transactional workflows and CanCanCan authorization rules [spree/core/lib/spree/agent_tools/workflow_tool.rb:14-147](). For complete details on the default tool catalog, workflow exposure, record summaries, and write schemas, see the child page:
- For details, see [Agent Tools Registry](#7.2)

---

## 7.3. Agent Skills and Developer Workflows

Spree embeds specialized development automation assets directly within the repository structure, including `.agents/skills` and `.claude` configurations (commands, hooks, and agents) [docs/developer/agentic/docs-mcp.mdx](). These components automate documentation querying via dedicated MCP servers, support `llms.txt` generation for external LLMs, and provide plan-driven development and worktree management scripts.

For detailed documentation on custom Claude instructions, AGENTS.md/CLAUDE.md generation, and agent-driven engineering workflows, see the child page:
- For details, see [Agent Skills and Developer Workflows](#7.3)

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/agentic/docs-mcp.mdx](docs/developer/agentic/docs-mcp.mdx)
- [docs/developer/mcp/custom-tools.mdx](docs/developer/mcp/custom-tools.mdx)
- [docs/developer/mcp/overview.mdx](docs/developer/mcp/overview.mdx)
- [docs/developer/mcp/permissions.mdx](docs/developer/mcp/permissions.mdx)
- [docs/developer/mcp/quick-start.mdx](docs/developer/mcp/quick-start.mdx)
- [docs/developer/mcp/tools.mdx](docs/developer/mcp/tools.mdx)
- [docs/plans/6.0-action-actors.md](docs/plans/6.0-action-actors.md)
- [docs/plans/6.0-mcp-server.md](docs/plans/6.0-mcp-server.md)
- [docs/plans/6.0-telemetry-and-update-check.md](docs/plans/6.0-telemetry-and-update-check.md)
- [docs/plans/decisions.md](docs/plans/decisions.md)
- [packages/admin-sdk/src/types/generated/Actor.ts](packages/admin-sdk/src/types/generated/Actor.ts)
- [packages/admin-sdk/src/types/generated/OauthApplication.ts](packages/admin-sdk/src/types/generated/OauthApplication.ts)
- [packages/admin-sdk/src/zod/generated/OauthApplication.ts](packages/admin-sdk/src/zod/generated/OauthApplication.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/oauth/authorize.tsx](packages/dashboard/src/routes/_authenticated/$storeId/oauth/authorize.tsx)
- [scripts/test/rspec](scripts/test/rspec)
- [spree/api/app/controllers/spree/api/v3/admin/oauth/applications_controller.rb](spree/api/app/controllers/spree/api/v3/admin/oauth/applications_controller.rb)
- [spree/api/app/controllers/spree/api/v3/admin/oauth/authorizations_controller.rb](spree/api/app/controllers/spree/api/v3/admin/oauth/authorizations_controller.rb)
- [spree/api/app/serializers/spree/api/v3/admin/oauth_application_serializer.rb](spree/api/app/serializers/spree/api/v3/admin/oauth_application_serializer.rb)
- [spree/api/lib/spree/api/agent_workflow_endpoints.rb](spree/api/lib/spree/api/agent_workflow_endpoints.rb)
- [spree/api/lib/spree/api/agent_write_schemas.rb](spree/api/lib/spree/api/agent_write_schemas.rb)
- [spree/api/lib/spree/api/engine.rb](spree/api/lib/spree/api/engine.rb)
- [spree/api/lib/spree/api/oauth.rb](spree/api/lib/spree/api/oauth.rb)
- [spree/api/spec/integration/spree/api/v3/admin/seller_requirement_submissions_spec.rb](spree/api/spec/integration/spree/api/v3/admin/seller_requirement_submissions_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/sellers_spec.rb](spree/api/spec/integration/spree/api/v3/admin/sellers_spec.rb)
- [spree/api/spec/lib/spree/agent_tools/api_dispatch_spec.rb](spree/api/spec/lib/spree/agent_tools/api_dispatch_spec.rb)
- [spree/api/spec/lib/spree/agent_tools/authorization_spec.rb](spree/api/spec/lib/spree/agent_tools/authorization_spec.rb)
- [spree/api/spec/requests/spree/api/v3/admin/oauth/authorizations_spec.rb](spree/api/spec/requests/spree/api/v3/admin/oauth/authorizations_spec.rb)
- [spree/api/spec/tools/spree/agent_tools/workflow_tool_arguments_spec.rb](spree/api/spec/tools/spree/agent_tools/workflow_tool_arguments_spec.rb)
- [spree/core/app/models/spree/oauth_application.rb](spree/core/app/models/spree/oauth_application.rb)
- [spree/core/app/tools/spree/agent_tools/create_export.rb](spree/core/app/tools/spree/agent_tools/create_export.rb)
- [spree/core/app/tools/spree/agent_tools/delete_resource.rb](spree/core/app/tools/spree/agent_tools/delete_resource.rb)
- [spree/core/app/tools/spree/agent_tools/describe_import_mapping.rb](spree/core/app/tools/spree/agent_tools/describe_import_mapping.rb)
- [spree/core/app/tools/spree/agent_tools/describe_reporting.rb](spree/core/app/tools/spree/agent_tools/describe_reporting.rb)
- [spree/core/app/tools/spree/agent_tools/propose_import_mapping.rb](spree/core/app/tools/spree/agent_tools/propose_import_mapping.rb)
- [spree/core/app/tools/spree/agent_tools/query_report.rb](spree/core/app/tools/spree/agent_tools/query_report.rb)
- [spree/core/lib/spree/agent_tools.rb](spree/core/lib/spree/agent_tools.rb)
- [spree/core/lib/spree/agent_tools/api_dispatch.rb](spree/core/lib/spree/agent_tools/api_dispatch.rb)
- [spree/core/lib/spree/agent_tools/context.rb](spree/core/lib/spree/agent_tools/context.rb)
- [spree/core/lib/spree/agent_tools/default_catalog.rb](spree/core/lib/spree/agent_tools/default_catalog.rb)
- [spree/core/lib/spree/agent_tools/workflow_schema.rb](spree/core/lib/spree/agent_tools/workflow_schema.rb)
- [spree/core/lib/spree/agent_tools/workflow_tool.rb](spree/core/lib/spree/agent_tools/workflow_tool.rb)
- [spree/mcp/Gemfile](spree/mcp/Gemfile)
- [spree/mcp/LICENSE](spree/mcp/LICENSE)
- [spree/mcp/Rakefile](spree/mcp/Rakefile)
- [spree/mcp/app/controllers/spree/api/v3/admin/mcp_controller.rb](spree/mcp/app/controllers/spree/api/v3/admin/mcp_controller.rb)
- [spree/mcp/config/routes.rb](spree/mcp/config/routes.rb)
- [spree/mcp/lib/spree/mcp/engine.rb](spree/mcp/lib/spree/mcp/engine.rb)
- [spree/mcp/lib/spree/mcp/server.rb](spree/mcp/lib/spree/mcp/server.rb)
- [spree/mcp/lib/spree/mcp/tool_adapter.rb](spree/mcp/lib/spree/mcp/tool_adapter.rb)
- [spree/mcp/spec/lib/spree/mcp/server_spec.rb](spree/mcp/spec/lib/spree/mcp/server_spec.rb)
- [spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb](spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb)

</details>



The `spree_mcp` engine provides a Model Context Protocol (MCP) server integration for Spree's back office. It enables AI agent clients (such as Claude Code, Claude Desktop, and in-house agents) to interact with a Spree store's administration interfaces via a standard JSON-RPC endpoint. The engine enforces the same tenant isolation, security boundaries, and permission models as the Spree Admin API.

---

## 1. JSON-RPC Endpoint and Controller Architecture

The MCP server is exposed via an ordinary Admin API controller rather than a standalone Rack application. This allows requests to leverage Spree's standard authentication concerns, store resolution mechanics, and multi-tenant scoping.

The endpoint listens at `POST /api/v3/admin/mcp` and processes stateless JSON-RPC messages [spree/mcp/app/controllers/spree/api/v3/admin/mcp_controller.rb:5-18](). Because tool authorization is handled granularly per-tool based on scopes, the controller skips whole-endpoint scope checks (`skip_scope_check!`) and instead relies on credential validation (`[spree/mcp/app/controllers/spree/api/v3/admin/mcp_controller.rb:24-30]`).

```mermaid
title "MCP Request Processing Flow"

graph TD
    A["MCPClient"] -->|"POST /api/v3/admin/mcp"| B["Spree::Api::V3::Admin::McpController"]
    B -->|"authenticate_admin!"| C["Spree::OauthAccessToken"]
    B -->|"agent_context"| D["Spree::AgentTools::Context"]
    D -->|"Spg::Mcp::Server.for"| E["MCP::Server"]
    E -->|"handle_json"| F["JSON Response"]
    F -->|"Render JSON"| B
```

*Sources: [spree/mcp/app/controllers/spree/api/v3/admin/mcp_controller.rb:1-144](), [docs/plans/6.0-mcp-server.md:10-27]()*

---

## 2. Server Construction and Tool Adapters

`Spree::Mcp::Server` builds an `MCP::Server` instance per request, ensuring that the tool catalog and resource lists match the specific permissions of the authenticated caller [spree/mcp/lib/spree/mcp/server.rb:3-61]().

The server provides built-in discovery instructions (`Spree::Mcp::Server::INSTRUCTIONS`) that guide agents to use discovery tools like `describe_resource` and `search_resources` before executing queries or mutations [spree/mcp/lib/spree/mcp/server.rb:14-44](). 

Tools are filtered per context via `Spree.admin_agent_tools.available_for(context)` and wrapped using `Spree::Mcp::ToolAdapter` [spree/mcp/lib/spree/mcp/server.rb:110-112](). File-based resources (such as finished exports) are registered dynamically using source handlers like `Spree::Mcp::Exports` [spree/mcp/lib/spree/mcp/server.rb:63-84]().

```mermaid
title "Server and Tool Adaptation Architecture"

subgraph NaturalLanguageSpace ["Natural Language Space"]
    AI["AI Agent Client"]
end

subgraph CodeEntitySpace ["Code Entity Space"]
    MC["Spree::Api::V3::Admin::McpController"]
    MS["Spree::Mcp::Server"]
    AT["Spree::AgentTools"]
    TA["Spree::Mcp::ToolAdapter"]
    
    AI -->|JSON-RPC| MC
    MC -->|agent_context| MS
    MS -->|available_for| AT
    AT -->|tools_for| TA
    TA -->|MCP::Tool definitions| MS
end
```

*Sources: [spree/mcp/lib/spree/mcp/server.rb:3-114](), [docs/plans/6.0-mcp-server.md:47-53]()*

---

## 3. Authentication, OAuth, and Credentials

Authentication for the MCP server relies strictly on OAuth 2.1 access tokens issued through Spree's built-in Doorkeeper authorization server [docs/plans/6.0-mcp-server.md:93-99](). 

`Spree::Api::V3::Admin::McpController` prepends an authentication before-action (`require_oauth_token!`) that extracts the bearer token, verifies that the associated OAuth token's audience matches the admin resource identifier, and maps the resource owner to `current_user` [spree/mcp/app/controllers/spree/api/v3/admin/mcp_controller.rb:30-58]().

Unlike the standard Admin API or CLI, **secret API keys (`sk_...`) and raw JWTs are explicitly refused** by the MCP endpoint [spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb:56-131](). This restriction ensures that every agent action is properly attributed to a human administrator via an OAuth grant [docs/plans/6.0-mcp-server.md:44-47]().

If an unauthenticated request is received, the server responds with a `401 Unauthorized` status and includes a `WWW-Authenticate` header pointing to the OAuth protected resource metadata endpoint [spree/mcp/app/controllers/spree/api/v3/admin/mcp_controller.rb:105-111]() [spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb:136-144]().

*Sources: [spree/mcp/app/controllers/spree/api/v3/admin/mcp_controller.rb:1-199](), [spree/api/lib/spree/api/engine.rb:29-38](), [spree/api/lib/spree/api/oauth.rb:1-162](), [spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb:1-154]()*

---

## 4. Permissions and Request Specifications

Each agent request is wrapped in a `Spree::AgentTools::Context` object that encapsulates the active store, user, granted scopes, and request forwarding headers [spree/mcp/app/controllers/spree/api/v3/admin/mcp_controller.rb:81-92]().

Comprehensive request specs in `spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb` validate the integration end-to-end:
* Verification of OAuth token acceptance vs. secret API key refusal [spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb:48-70]().
* Enforcement of account deactivation checks on tokens [spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb:74-97]().
* Scope-based narrowing of tool catalogs [spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb:159-168]().
* Proper generation of `WWW-Authenticate` metadata headers [spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb:136-154]().

*Sources: [spree/mcp/spec/requests/spree/api/v3/admin/mcp_spec.rb:1-387](), [spree/mcp/app/controllers/spree/api/v3/admin/mcp_controller.rb:77-92]*

---

# Page: Agent Tools Registry

# Agent Tools Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spree/api/app/controllers/spree/api/v3/oauth/authorizations_controller.rb](spree/api/app/controllers/spree/api/v3/oauth/authorizations_controller.rb)
- [spree/api/app/controllers/spree/api/v3/oauth/metadata_controller.rb](spree/api/app/controllers/spree/api/v3/oauth/metadata_controller.rb)
- [spree/api/app/controllers/spree/api/v3/oauth/server_metadata_controller.rb](spree/api/app/controllers/spree/api/v3/oauth/server_metadata_controller.rb)
- [spree/api/lib/spree/api/agent_resource_map.rb](spree/api/lib/spree/api/agent_resource_map.rb)
- [spree/api/lib/spree/api/agent_workflow_endpoints.rb](spree/api/lib/spree/api/agent_workflow_endpoints.rb)
- [spree/api/lib/spree/api/agent_write_schemas.rb](spree/api/lib/spree/api/agent_write_schemas.rb)
- [spree/api/lib/spree/api/engine.rb](spree/api/lib/spree/api/engine.rb)
- [spree/api/spec/integration/spree/api/v3/admin/seller_requirement_submissions_spec.rb](spree/api/spec/integration/spree/api/v3/admin/seller_requirement_submissions_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/sellers_spec.rb](spree/api/spec/integration/spree/api/v3/admin/sellers_spec.rb)
- [spree/api/spec/lib/spree/agent_tools/api_dispatch_spec.rb](spree/api/spec/lib/spree/agent_tools/api_dispatch_spec.rb)
- [spree/api/spec/lib/spree/agent_tools/authorization_spec.rb](spree/api/spec/lib/spree/agent_tools/authorization_spec.rb)
- [spree/api/spec/lib/spree/agent_tools/extension_path_spec.rb](spree/api/spec/lib/spree/agent_tools/extension_path_spec.rb)
- [spree/api/spec/lib/spree/agent_tools/resource_map_spec.rb](spree/api/spec/lib/spree/agent_tools/resource_map_spec.rb)
- [spree/api/spec/lib/spree/api/agent_tools_contract_spec.rb](spree/api/spec/lib/spree/api/agent_tools_contract_spec.rb)
- [spree/api/spec/requests/spree/api/v3/oauth/discovery_spec.rb](spree/api/spec/requests/spree/api/v3/oauth/discovery_spec.rb)
- [spree/api/spec/tools/spree/agent_tools/create_export_spec.rb](spree/api/spec/tools/spree/agent_tools/create_export_spec.rb)
- [spree/api/spec/tools/spree/agent_tools/import_tools_spec.rb](spree/api/spec/tools/spree/agent_tools/import_tools_spec.rb)
- [spree/api/spec/tools/spree/agent_tools/resource_write_spec.rb](spree/api/spec/tools/spree/agent_tools/resource_write_spec.rb)
- [spree/api/spec/tools/spree/agent_tools/search_resources_spec.rb](spree/api/spec/tools/spree/agent_tools/search_resources_spec.rb)
- [spree/api/spec/tools/spree/agent_tools/workflow_tool_arguments_spec.rb](spree/api/spec/tools/spree/agent_tools/workflow_tool_arguments_spec.rb)
- [spree/core/app/tools/spree/agent_tools/create_export.rb](spree/core/app/tools/spree/agent_tools/create_export.rb)
- [spree/core/app/tools/spree/agent_tools/create_resource.rb](spree/core/app/tools/spree/agent_tools/create_resource.rb)
- [spree/core/app/tools/spree/agent_tools/delete_resource.rb](spree/core/app/tools/spree/agent_tools/delete_resource.rb)
- [spree/core/app/tools/spree/agent_tools/describe_import_mapping.rb](spree/core/app/tools/spree/agent_tools/describe_import_mapping.rb)
- [spree/core/app/tools/spree/agent_tools/describe_reporting.rb](spree/core/app/tools/spree/agent_tools/describe_reporting.rb)
- [spree/core/app/tools/spree/agent_tools/describe_resource.rb](spree/core/app/tools/spree/agent_tools/describe_resource.rb)
- [spree/core/app/tools/spree/agent_tools/get_import_status.rb](spree/core/app/tools/spree/agent_tools/get_import_status.rb)
- [spree/core/app/tools/spree/agent_tools/get_resource.rb](spree/core/app/tools/spree/agent_tools/get_resource.rb)
- [spree/core/app/tools/spree/agent_tools/import_tool.rb](spree/core/app/tools/spree/agent_tools/import_tool.rb)
- [spree/core/app/tools/spree/agent_tools/propose_import_mapping.rb](spree/core/app/tools/spree/agent_tools/propose_import_mapping.rb)
- [spree/core/app/tools/spree/agent_tools/query_report.rb](spree/core/app/tools/spree/agent_tools/query_report.rb)
- [spree/core/app/tools/spree/agent_tools/resource_write.rb](spree/core/app/tools/spree/agent_tools/resource_write.rb)
- [spree/core/app/tools/spree/agent_tools/search_resources.rb](spree/core/app/tools/spree/agent_tools/search_resources.rb)
- [spree/core/app/tools/spree/agent_tools/update_resource.rb](spree/core/app/tools/spree/agent_tools/update_resource.rb)
- [spree/core/db/migrate/20261005120000_create_spree_oauth_tables.rb](spree/core/db/migrate/20261005120000_create_spree_oauth_tables.rb)
- [spree/core/lib/spree/agent_tool.rb](spree/core/lib/spree/agent_tool.rb)
- [spree/core/lib/spree/agent_tools.rb](spree/core/lib/spree/agent_tools.rb)
- [spree/core/lib/spree/agent_tools/api_dispatch.rb](spree/core/lib/spree/agent_tools/api_dispatch.rb)
- [spree/core/lib/spree/agent_tools/context.rb](spree/core/lib/spree/agent_tools/context.rb)
- [spree/core/lib/spree/agent_tools/default_catalog.rb](spree/core/lib/spree/agent_tools/default_catalog.rb)
- [spree/core/lib/spree/agent_tools/record_summary.rb](spree/core/lib/spree/agent_tools/record_summary.rb)
- [spree/core/lib/spree/agent_tools/resource_map.rb](spree/core/lib/spree/agent_tools/resource_map.rb)
- [spree/core/lib/spree/agent_tools/workflow_schema.rb](spree/core/lib/spree/agent_tools/workflow_schema.rb)
- [spree/core/lib/spree/agent_tools/workflow_tool.rb](spree/core/lib/spree/agent_tools/workflow_tool.rb)
- [spree/core/spec/lib/spree/agent_tools/record_summary_spec.rb](spree/core/spec/lib/spree/agent_tools/record_summary_spec.rb)
- [spree/mcp/lib/spree/mcp/exports.rb](spree/mcp/lib/spree/mcp/exports.rb)
- [spree/mcp/lib/spree/mcp/server.rb](spree/mcp/lib/spree/mcp/server.rb)
- [spree/mcp/lib/spree/mcp/tool_adapter.rb](spree/mcp/lib/spree/mcp/tool_adapter.rb)
- [spree/mcp/lib/spree_mcp.rb](spree/mcp/lib/spree_mcp.rb)
- [spree/mcp/spec/lib/spree/mcp/exports_spec.rb](spree/mcp/spec/lib/spree/mcp/exports_spec.rb)
- [spree/mcp/spec/lib/spree/mcp/server_spec.rb](spree/mcp/spec/lib/spree/mcp/server_spec.rb)

</details>



This page documents Spree's Agent Tools Registry architecture, detailing how back-office actions, generic CRUD operations, reporting queries, and business workflows are exposed as structured tools for Large Language Models via the Model Context Protocol (MCP) and internal agent interfaces.

---

## Purpose and Scope

The Agent Tools Registry bridges natural language requests from AI agents to deterministic Ruby code execution within Spree. Rather than hand-writing separate API wrappers for LLMs, Spree automatically derives tool definitions, input parameter schemas, authorization rules, and execution routing directly from existing Admin API controllers, domain models, and service workflows.

Sources:
- `spree/core/lib/spree/agent_tools/default_catalog.rb:1-33` [spree/core/lib/spree/agent_tools/default_catalog.rb]()
- `spree/mcp/lib/spree/mcp/server.rb:1-44` [spree/mcp/lib/spree/mcp/server.rb]()

---

## 1. Base Class and Tool Registry Architecture

The registry is managed through `Spree.admin_agent_tools`, which coordinates the availability of tools per request context (`Spree::AgentTools::Context`). Each tool inherits from the `Spree::AgentTool` base class.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1[""LLMPromptOrMCPClient""]
    end
    subgraph "CodeEntitySpace"
        C1[""Spree.admin_agent_tools""] --> C2[""Spree::AgentTools::Context""]
        C2 --> C3[""Spree::AgentTool""]
        C3 --> C4[""Spree::AgentTools::SearchResources""]
        C3 --> C5[""Spree::AgentTools::WorkflowTool""]
    end
    NL1 -->|"JSON-RPC Request"| C1
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Association between runtime context, registries, and tool subclasses.*

Sources:
- `spree/core/lib/spree/agent_tools.rb` [spree/core/lib/spree/agent_tools.rb]()
- `spree/core/lib/spree/agent_tool.rb` [spree/core/lib/spree/agent_tool.rb]()

---

## 2. The Default Catalog and Workflow Exposure

Spree ships with a default catalog defined in `Spree::AgentTools::DefaultCatalog`. It categorizes tools into two groups: generic read/write primitives (`TOOLS`) and workflow-backed write tools (`WORKFLOWS`).

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        DC[""Spree::AgentTools::DefaultCatalog""] --> T[""TOOLS (SearchResources, GetResource, QueryReport)""]
        DC --> W[""WORKFLOWS (order_cancel_workflow, product_approve_workflow)""]
        W --> WT[""Spree::AgentTools::WorkflowTool""]
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Catalog mapping from configuration allowlists to execution classes.*

Every write action executes through the same service workflows invoked by the React Admin Dashboard. This guarantees that validations, state machines, and event triggers operate identically regardless of whether the caller is a human administrator or an AI agent.

Sources:
- `spree/core/lib/spree/agent_tools/default_catalog.rb:1-105` [spree/core/lib/spree/agent_tools/default_catalog.rb]()
- `spree/core/lib/spree/agent_tools/workflow_tool.rb:1-30` [spree/core/lib/spree/agent_tools/workflow_tool.rb]()

---

## 3. Resource Mapping and Record Summaries

Generic tool execution relies on `Spree::AgentTools::ResourceMap` and `Spree::Api::AgentResourceMap`. These components inspect Admin API resource controllers to derive accessible endpoints, serializers, dashboard routes, and writable attributes.

Records returned by tools are passed through `Spree::AgentTools::RecordSummary` to generate concise, human-readable representations that fit efficiently within LLM context windows without dumping raw database attributes.

Sources:
- `spree/core/lib/spree/agent_tools/resource_map.rb:1-50` [spree/core/lib/spree/agent_tools/resource_map.rb]()
- `spree/api/lib/spree/api/agent_resource_map.rb:1-45` [spree/api/lib/spree/api/agent_resource_map.rb]()
- `spree/core/lib/spree/agent_tools/record_summary.rb` [spree/core/lib/spree/agent_tools/record_summary.rb]()

---

## 4. Workflow Schemas and Write Validation

When an agent invokes a workflow-backed tool, `Spree::AgentTools::WorkflowSchema` inspects the target workflow class's `#perform` method signature and YARD `@param` documentation at runtime. This reflection extracts parameter names, expected data types, and required flags to build valid JSON Schemas.

Additionally, `Spree::Api::AgentWriteSchemas` defines nested collection shapes (e.g., line items inside an order or variants inside a purchase order), ensuring that payloads match strict type expectations before hitting service boundaries.

Sources:
- `spree/core/lib/spree/agent_tools/workflow_schema.rb` [spree/core/lib/spree/agent_tools/workflow_schema.rb]()
- `spree/api/lib/spree/api/agent_write_schemas.rb` [spree/api/lib/spree/api/agent_write_schemas.rb]()

---

## 5. Authorization and In-Process API Dispatch

Agent tool execution is guarded by two permission layers:
1. **Scope/Permission Check**: Verifies that the authenticated `Spree::ApiKey` or OAuth token grants the required permission key (e.g., `write_orders`, `read_reports`).
2. **CanCanCan Abilities**: Evaluates record-level ability rules (`Spree::Ability`) against the active store context, preventing unauthorized data access or modifications.

When generic actions require controller behavior, `Spree::AgentTools::ApiDispatch` dispatches requests in-process to the corresponding API controller endpoints, reusing existing serialization, routing, and filtering logic.

Sources:
- `spree/api/spec/lib/spree/agent_tools/authorization_spec.rb:1-85` [spree/api/spec/lib/spree/agent_tools/authorization_spec.rb]()
- `spree/core/lib/spree/agent_tools/api_dispatch.rb` [spree/core/lib/spree/agent_tools/api_dispatch.rb]()

---

# Page: Agent Skills and Developer Workflows

# Agent Skills and Developer Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/architect.md](.claude/agents/architect.md)
- [.claude/commands/create-plan.md](.claude/commands/create-plan.md)
- [.claude/commands/implement-plan.md](.claude/commands/implement-plan.md)
- [.claude/hooks/pre-commit-gate.sh](.claude/hooks/pre-commit-gate.sh)
- [.claude/settings.local.json](.claude/settings.local.json)
- [.config/wt.toml](.config/wt.toml)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [AGENTS.md](AGENTS.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/api-reference/storefront.yaml](docs/api-reference/storefront.yaml)
- [docs/api-reference/tutorials/adyen-integration-guide-for-android.mdx](docs/api-reference/tutorials/adyen-integration-guide-for-android.mdx)
- [docs/api-reference/tutorials/adyen-integration-guide-for-ios.mdx](docs/api-reference/tutorials/adyen-integration-guide-for-ios.mdx)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/developer/agentic/agent-skills.mdx](docs/developer/agentic/agent-skills.mdx)
- [docs/developer/agentic/docs-mcp.mdx](docs/developer/agentic/docs-mcp.mdx)
- [docs/developer/agentic/llm-docs.mdx](docs/developer/agentic/llm-docs.mdx)
- [docs/developer/agentic/overview.mdx](docs/developer/agentic/overview.mdx)
- [docs/developer/cli/quickstart.mdx](docs/developer/cli/quickstart.mdx)
- [docs/developer/contributing/developing-spree.mdx](docs/developer/contributing/developing-spree.mdx)
- [docs/developer/create-spree-app/quickstart.mdx](docs/developer/create-spree-app/quickstart.mdx)
- [docs/developer/getting-started/quickstart.mdx](docs/developer/getting-started/quickstart.mdx)
- [docs/developer/mcp/custom-tools.mdx](docs/developer/mcp/custom-tools.mdx)
- [docs/developer/mcp/overview.mdx](docs/developer/mcp/overview.mdx)
- [docs/developer/mcp/permissions.mdx](docs/developer/mcp/permissions.mdx)
- [docs/developer/mcp/quick-start.mdx](docs/developer/mcp/quick-start.mdx)
- [docs/developer/mcp/tools.mdx](docs/developer/mcp/tools.mdx)
- [docs/developer/sdk/quickstart.mdx](docs/developer/sdk/quickstart.mdx)
- [docs/developer/tutorial/introduction.mdx](docs/developer/tutorial/introduction.mdx)
- [docs/developer/upgrades/quickstart.mdx](docs/developer/upgrades/quickstart.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/plans/6.0-action-actors.md](docs/plans/6.0-action-actors.md)
- [docs/plans/6.0-mcp-server.md](docs/plans/6.0-mcp-server.md)
- [docs/plans/6.0-telemetry-and-update-check.md](docs/plans/6.0-telemetry-and-update-check.md)
- [docs/plans/decisions.md](docs/plans/decisions.md)
- [docs/style.css](docs/style.css)
- [packages/AGENTS.md](packages/AGENTS.md)
- [packages/admin-sdk/src/types/generated/Actor.ts](packages/admin-sdk/src/types/generated/Actor.ts)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/commands/upgrade.ts](packages/cli/src/commands/upgrade.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/tests/upgrade.test.ts](packages/cli/tests/upgrade.test.ts)
- [scripts/docker-compose.edge.yml](scripts/docker-compose.edge.yml)
- [scripts/server-setup.sh](scripts/server-setup.sh)
- [scripts/storefront-dev.sh](scripts/storefront-dev.sh)
- [scripts/test/changed](scripts/test/changed)
- [scripts/test/with-slot](scripts/test/with-slot)
- [scripts/worktree/dev-dashboard.sh](scripts/worktree/dev-dashboard.sh)
- [scripts/worktree/dev-storefront.sh](scripts/worktree/dev-storefront.sh)
- [scripts/worktree/dev.sh](scripts/worktree/dev.sh)
- [scripts/worktree/e2e.sh](scripts/worktree/e2e.sh)
- [scripts/worktree/lib.sh](scripts/worktree/lib.sh)
- [scripts/worktree/make-template.sh](scripts/worktree/make-template.sh)
- [scripts/worktree/setup.sh](scripts/worktree/setup.sh)
- [scripts/worktree/teardown.sh](scripts/worktree/teardown.sh)
- [spree/AGENTS.md](spree/AGENTS.md)

</details>



This page documents Spree Commerce's AI-facing developer workflows, including `.agents/skills`, the `.claude` toolchain configuration (commands, hooks, agents), `AGENTS.md` and `CLAUDE.md` generation, the documentation Model Context Protocol (MCP) server, `llms.txt` indices, and Git worktree-based plan-driven development scripts.

---

## 1. Agent Instructions (`AGENTS.md` & `CLAUDE.md`)

Spree projects scaffolded via `create-spree-app` or extended via `spree add ai` generate root-level instruction files that orient AI coding agents (`AGENTS.md` and `CLAUDE.md`) to the repository layout, architectural boundaries, and preferred coding styles [docs/developer/create-spree-app/quickstart.mdx:84-90]().

The `AGENTS.md` file serves as the canonical instruction set consumable by any AI assistant, while `CLAUDE.md` acts as a thin wrapper importing `AGENTS.md` specifically for Claude Code execution [docs/developer/getting-started/quickstart.mdx:40-41](). These files define code conventions, test commands, and restrictions (such as avoiding direct DB writes outside workflow boundaries).

```mermaid
graph TD
    A["create-spree-app / spree add ai"] --> B["AGENTS.md"]
    A --> C["CLAUDE.md"]
    B --> D["General AI Assistants"]
    C --> E["Claude Code CLI"]
    E --> B

    subgraph "Code Entity Space"
        F["packages/cli/src/commands/add.ts"]
        G["packages/cli/templates/AGENTS.md.ejs"]
    end

    F -.->|"Renders template"| G
    G -.->|"Produces"| B
```

Sources: [docs/developer/getting-started/quickstart.mdx:40-43](), [docs/developer/create-spree-app/quickstart.mdx:84-91](), [packages/cli/src/index.ts:3-103]()

---

## 2. Claude Workspace Configuration (`.claude/`)

The `.claude/` directory configures local AI agent behaviors, predefined commands, validation hooks, and specialized sub-agents [docs/developer/agentic/overview.mdx]().

- **Commands (`.claude/commands/`)**: Markdown-driven prompt files such as `create-plan.md` and `implement-plan.md` instruct the agent on executing structured feature delivery [.claude/commands/create-plan.md](), [.claude/commands/implement-plan.md]().
- **Hooks (`.claude/hooks/`)**: Executable scripts like `pre-commit-gate.sh` enforce formatting, linting, and RSpec/Vitest test suites before allowing changes to merge [.claude/hooks/pre-commit-gate.sh]().
- **Agents (`.claude/agents/`)**: Specialized system prompts (e.g., `architect.md`) define sub-agent personas for reviewing architectural decisions [.claude/agents/architect.md]().

```mermaid
graph TD
    NL["Natural Language Prompt"] --> CC["claude cli"]
    CC --> CM[".claude/commands/implement-plan.md"]
    CM --> AG[".claude/agents/architect.md"]
    AG --> HK[".claude/hooks/pre-commit-gate.sh"]
    HK --> TS["git commit / push"]

    subgraph "Code Entity Space"
        CP[".claude/commands/implement-plan.md"]
        AC[".claude/agents/architect.md"]
        PR[".claude/hooks/pre-commit-gate.sh"]
    end

    CM -.-> CP
    AG -.-> AC
    HK -.-> PR
```

Sources: [.claude/commands/create-plan.md](), [.claude/commands/implement-plan.md](), [.claude/hooks/pre-commit-gate.sh](), [.claude/agents/architect.md]()

---

## 3. Spree Agent Skills (`.agents/skills`)

Encapsulated agent skills reside in `.agents/skills/` [docs/developer/agentic/agent-skills.mdx](). These skills instruct AI models on specific Spree domain architectures—such as the cart/order separation, typed adjustments, inventory allocations, and API controller patterns—without requiring the model to guess implementation rules.

Each skill provides precise code references, database schema hints, and common anti-patterns to avoid during code generation.

Sources: [docs/developer/agentic/agent-skills.mdx]()

---

## 4. Documentation MCP Server & AI Search

To prevent hallucinations regarding Spree APIs and core classes, Spree provides a Model Context Protocol (MCP) documentation server [docs/developer/agentic/docs-mcp.mdx](). Configuration files (`.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json`) bind this server to IDE-native AI clients [docs/developer/create-spree-app/quickstart.mdx:85-87]().

```mermaid
graph TD
    Client["AI IDE / Claude Desktop"] -->|JSON-RPC over Stdio| MCP[".mcp.json Configuration"]
    MCP --> Server["Spree Docs MCP Server"]
    Server --> Files["docs/ developer guides & API reference"]

    subgraph "Code Entity Space"
        CFG[".mcp.json"]
        PKG["packages/cli/src/commands/add.ts"]
    end

    PKG -.->|"Generates config"| CFG
```

Sources: [docs/developer/create-spree-app/quickstart.mdx:85-87](), [docs/developer/agentic/docs-mcp.mdx]()

---

## 5. `llms.txt` and LLM-Friendly Documentation

Spree publishes flattened, Markdown-optimized indices (`llms.txt` and `llms-full.txt`) at the documentation root. These files provide LLMs with lightweight structural maps of all developer guides, architectural decisions, and API endpoints, facilitating fast context retrieval without parsing heavy HTML trees [docs/developer/agentic/llm-docs.mdx]().

Sources: [docs/developer/agentic/llm-docs.mdx]()

---

## 6. Worktree and Plan-Driven Development Scripts

Spree utilizes a plan-driven development workflow managed via shell scripts under `scripts/worktree/` [scripts/worktree/setup.sh](). This workflow isolates feature development into dedicated Git worktrees while executing automated environment setups.

```mermaid
graph TD
    Plan["docs/plans/*.md"] --> Script["scripts/worktree/setup.sh"]
    Script --> Worktree["Git Worktree Isolation"]
    Worktree --> Setup["pnpm server:setup"]
    Setup --> Test["scripts/test/with-slot"]

    subgraph "Code Entity Space"
        S1["scripts/worktree/setup.sh"]
        S2["scripts/worktree/make-template.sh"]
        S3["scripts/test/with-slot"]
    end

    Script -.-> S1
    Worktree -.-> S2
    Test -.-> S3
```

Sources: [scripts/worktree/setup.sh](), [scripts/worktree/make-template.sh](), [scripts/test/with-slot]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.mintlify/Assistant.md](docs/.mintlify/Assistant.md)
- [docs/api-reference/store-api/localization.mdx](docs/api-reference/store-api/localization.mdx)
- [docs/api-reference/store-api/migrating-from-storefront-api-v2.mdx](docs/api-reference/store-api/migrating-from-storefront-api-v2.mdx)
- [docs/api-reference/store-api/relations.mdx](docs/api-reference/store-api/relations.mdx)
- [docs/api-reference/v2/introduction.mdx](docs/api-reference/v2/introduction.mdx)
- [docs/developer/dashboard/customization/theming.mdx](docs/developer/dashboard/customization/theming.mdx)
- [docs/developer/deployment/aws.mdx](docs/developer/deployment/aws.mdx)
- [docs/developer/deployment/aws_ecs.mdx](docs/developer/deployment/aws_ecs.mdx)
- [docs/developer/deployment/background_jobs.mdx](docs/developer/deployment/background_jobs.mdx)
- [docs/developer/deployment/caching.mdx](docs/developer/deployment/caching.mdx)
- [docs/developer/deployment/cdn.mdx](docs/developer/deployment/cdn.mdx)
- [docs/developer/deployment/database.mdx](docs/developer/deployment/database.mdx)
- [docs/developer/deployment/docker.mdx](docs/developer/deployment/docker.mdx)
- [docs/developer/deployment/emails.mdx](docs/developer/deployment/emails.mdx)
- [docs/developer/deployment/environment_variables.mdx](docs/developer/deployment/environment_variables.mdx)
- [docs/developer/deployment/quickstart.mdx](docs/developer/deployment/quickstart.mdx)
- [docs/developer/deployment/render.mdx](docs/developer/deployment/render.mdx)
- [docs/developer/storefront/nextjs/deployment.mdx](docs/developer/storefront/nextjs/deployment.mdx)
- [docs/developer/storefront/nextjs/emails.mdx](docs/developer/storefront/nextjs/emails.mdx)
- [docs/developer/storefront/nextjs/quickstart.mdx](docs/developer/storefront/nextjs/quickstart.mdx)
- [docs/developer/storefront/nextjs/testing.mdx](docs/developer/storefront/nextjs/testing.mdx)
- [docs/developer/storefront/nextjs/wallet-payments.mdx](docs/developer/storefront/nextjs/wallet-payments.mdx)
- [docs/plans/6.0-6.1-loyalty-gift-cards-store-credits.md](docs/plans/6.0-6.1-loyalty-gift-cards-store-credits.md)
- [docs/user/settings/zones.mdx](docs/user/settings/zones.mdx)
- [docs/user/using-spree.mdx](docs/user/using-spree.mdx)
- [docs/user/what-is-spree-commerce.mdx](docs/user/what-is-spree-commerce.mdx)
- [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb](spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/http_caching_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/http_caching_spec.rb)

</details>



This document covers the deployment architecture, infrastructure requirements, and operational considerations for running Spree Commerce applications in production. It provides an overview of deployment strategies, required services, configuration management, and performance optimization techniques.

For detailed installation instructions, see [Installation and Setup](#1.2). For development environment setup, see [Development Environment Setup](#9.1).

## Purpose and Scope

This section explains how to deploy and operate Spree Commerce applications in production environments. As a parent page, it provides a high-level overview of deployment targets, environment configuration, database management, and caching. 

Topics include:
- Infrastructure requirements and deployment targets (Docker, Render, AWS).
- Environment configuration and Active Record Encryption.
- Database migrations, seeds, and maintenance tasks.
- HTTP caching, Redis/Solid Cache, and CDN setup.

For detailed technical guides, refer to the child pages:
- [Deployment Options](#8.1) — Document Docker, AWS, Render and other deployment paths, the spree eject/build workflow, dashboard deployment and cloud scripts.
- [Environment Configuration](#8.2) — Document environment variables, `Spree::Configuration` and `Spree::Api::Configuration` options, Active Record Encryption setup, email/CDN settings and telemetry.
- [Database, Seeds and Sample Data](#8.3) — Document migrations under `spree/core/db`, sample data loader and CSV seeds, maintenance rake tasks and CLI db commands.
- [Caching and Performance](#8.4) — Explain HTTP caching concerns (`ETag`/`Last-Modified`), cache keys, background queues, CDN and rate limiting.

Sources: [docs/developer/deployment/environment_variables.mdx:1-110](), [docs/developer/deployment/docker.mdx:1-35]()

## Production Architecture Overview

Spree Commerce applications run as containerized Rails applications with external service dependencies. The following diagram shows the typical production deployment architecture:

```mermaid
graph TB
    subgraph "Load Balancer / CDN"
        LB["Application Load Balancer"]
        CDN["CDN / Cloudflare"]
    end
    
    subgraph "Application Layer"
        Web1["Web Container (Puma)<br/>PORT=3000<br/>RAILS_MAX_THREADS=3"]
        Web2["Web Container (Puma)<br/>PORT=3000<br/>RAILS_MAX_THREADS=3"]
        Worker1["Worker Container (Solid Queue)<br/>bin/jobs"]
    end
    
    subgraph "Data Layer"
        DB[("PostgreSQL Database<br/>DATABASE_URL")]
        Cache[("Solid Cache / Redis<br/>Cache Store")]
    end
    
    subgraph "Storage Layer"
        S3["Active Storage / S3<br/>Product Images<br/>Digital Assets"]
    end
    
    CDN --> LB
    LB --> Web1
    LB --> Web2
    
    Web1 --> DB
    Web2 --> DB
    Web1 --> Cache
    Web2 --> Cache
    Web1 --> S3
    
    Worker1 --> DB
    Worker1 --> Cache
```

Sources: [docs/developer/deployment/docker.mdx:25-88](), [docs/developer/deployment/environment_variables.mdx:7-80]()

## 8.1 Deployment Options

Spree projects built with `create-spree-app` package into a single production Docker image where the web server and background jobs run in a single-node topology by default [docs/developer/deployment/docker.mdx:6-9](). You can eject your app using `spree eject` to customize the generated `server/Dockerfile` and build production images using `spree build --production` [docs/developer/deployment/docker.mdx:10-21]().

Production targets include:
- **Render**: Deploys natively using the included `render.yaml` blueprint [docs/developer/deployment/render.mdx:6-13]().
- **AWS**: Run via EC2 and RDS using Docker Compose with Caddy handling TLS [docs/developer/deployment/aws.mdx:6-10](), or scale out using ECS Fargate.

For details, see [Deployment Options](#8.1).

Sources: [docs/developer/deployment/docker.mdx:6-30](), [docs/developer/deployment/render.mdx:6-15](), [docs/developer/deployment/aws.mdx:6-15]()

## 8.2 Environment Configuration

Spree relies strictly on environment variables for configuration following 12-factor principles [docs/developer/deployment/environment_variables.mdx:6-16](). Essential variables include `DATABASE_URL` and `SECRET_KEY_BASE` [docs/developer/deployment/environment_variables.mdx:10-15](). 

Key configuration areas covered in detail in the child page include:
- **Active Record Encryption**: Securing payment gateway credentials, webhook secrets, and OAuth tokens using `ACTIVE_RECORD_ENCRYPTION_PRIMARY_KEY`, `ACTIVE_RECORD_ENCRYPTION_DETERMINISTIC_KEY`, and `ACTIVE_RECORD_ENCRYPTION_KEY_DERIVATION_SALT` [docs/developer/deployment/environment_variables.mdx:19-28]().
- **Hosts and URLs**: Configuring `SPREE_HOST` and `CDN_HOST` for email links and API asset URLs [docs/developer/deployment/environment_variables.mdx:74-90]().
- **Email & CDN Settings**: Setting up SMTP credentials and CDN rule integration [docs/developer/deployment/emails.mdx:84-100](), [docs/developer/deployment/cdn.mdx:1-53]().

For details, see [Environment Configuration](#8.2).

Sources: [docs/developer/deployment/environment_variables.mdx:1-110](), [docs/developer/deployment/emails.mdx:84-140]()

## 8.3 Database, Seeds and Sample Data

Database schema definitions and migrations reside within `spree/core/db` and are executed automatically upon container boot in official deployment targets [docs/developer/deployment/docker.mdx:29-30](). Spree provides rake tasks and CLI commands to manage database creation, schema migrations, CSV seed data imports, and maintenance routines.

For details, see [Database, Seeds and Sample Data](#8.3).

Sources: [docs/developer/deployment/docker.mdx:25-30]()

## 8.4 Caching and Performance

Spree utilizes multi-layer caching strategies to optimize request handling:
- **Application Cache**: Uses Solid Cache by default (storing cache entries in PostgreSQL), with an easy one-line configuration swap to Redis or Valkey [docs/developer/deployment/caching.mdx:8-25]().
- **HTTP Caching**: `Spree::Api::V3::HttpCaching` manages `ETag`, `Last-Modified`, and `Vary` headers for guest API requests, yielding high-performance CDN edge caching [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:4-60]().
- **Background Processing**: Solid Queue handles asynchronous jobs, with scaling options to separate worker containers [docs/developer/deployment/docker.mdx:88-107]().

For details, see [Caching and Performance](#8.4).

Sources: [docs/developer/deployment/caching.mdx:1-45](), [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:1-60]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/docker-network-pool-hint.md](.changeset/docker-network-pool-hint.md)
- [.changeset/mailpit-port-hint.md](.changeset/mailpit-port-hint.md)
- [docs/.mintlify/Assistant.md](docs/.mintlify/Assistant.md)
- [docs/api-reference/store-api/localization.mdx](docs/api-reference/store-api/localization.mdx)
- [docs/api-reference/store-api/migrating-from-storefront-api-v2.mdx](docs/api-reference/store-api/migrating-from-storefront-api-v2.mdx)
- [docs/api-reference/store-api/relations.mdx](docs/api-reference/store-api/relations.mdx)
- [docs/api-reference/v2/introduction.mdx](docs/api-reference/v2/introduction.mdx)
- [docs/developer/dashboard/customization/theming.mdx](docs/developer/dashboard/customization/theming.mdx)
- [docs/developer/deployment/aws.mdx](docs/developer/deployment/aws.mdx)
- [docs/developer/deployment/aws_ecs.mdx](docs/developer/deployment/aws_ecs.mdx)
- [docs/developer/deployment/background_jobs.mdx](docs/developer/deployment/background_jobs.mdx)
- [docs/developer/deployment/caching.mdx](docs/developer/deployment/caching.mdx)
- [docs/developer/deployment/cdn.mdx](docs/developer/deployment/cdn.mdx)
- [docs/developer/deployment/database.mdx](docs/developer/deployment/database.mdx)
- [docs/developer/deployment/docker.mdx](docs/developer/deployment/docker.mdx)
- [docs/developer/deployment/emails.mdx](docs/developer/deployment/emails.mdx)
- [docs/developer/deployment/environment_variables.mdx](docs/developer/deployment/environment_variables.mdx)
- [docs/developer/deployment/quickstart.mdx](docs/developer/deployment/quickstart.mdx)
- [docs/developer/deployment/render.mdx](docs/developer/deployment/render.mdx)
- [docs/developer/storefront/nextjs/deployment.mdx](docs/developer/storefront/nextjs/deployment.mdx)
- [docs/developer/storefront/nextjs/emails.mdx](docs/developer/storefront/nextjs/emails.mdx)
- [docs/developer/storefront/nextjs/quickstart.mdx](docs/developer/storefront/nextjs/quickstart.mdx)
- [docs/developer/storefront/nextjs/testing.mdx](docs/developer/storefront/nextjs/testing.mdx)
- [docs/developer/storefront/nextjs/wallet-payments.mdx](docs/developer/storefront/nextjs/wallet-payments.mdx)
- [docs/plans/6.0-6.1-loyalty-gift-cards-store-credits.md](docs/plans/6.0-6.1-loyalty-gift-cards-store-credits.md)
- [docs/user/settings/zones.mdx](docs/user/settings/zones.mdx)
- [docs/user/using-spree.mdx](docs/user/using-spree.mdx)
- [docs/user/what-is-spree-commerce.mdx](docs/user/what-is-spree-commerce.mdx)
- [packages/cli/src/commands/api-key.ts](packages/cli/src/commands/api-key.ts)
- [packages/cli/src/commands/build.ts](packages/cli/src/commands/build.ts)
- [packages/cli/src/commands/bundle.ts](packages/cli/src/commands/bundle.ts)
- [packages/cli/src/commands/console.ts](packages/cli/src/commands/console.ts)
- [packages/cli/src/commands/db.ts](packages/cli/src/commands/db.ts)
- [packages/cli/src/commands/eject.ts](packages/cli/src/commands/eject.ts)
- [packages/cli/src/commands/generate.ts](packages/cli/src/commands/generate.ts)
- [packages/cli/src/commands/migrate.ts](packages/cli/src/commands/migrate.ts)
- [packages/cli/src/commands/rails.ts](packages/cli/src/commands/rails.ts)
- [packages/cli/src/commands/rake.ts](packages/cli/src/commands/rake.ts)
- [packages/cli/src/commands/routes.ts](packages/cli/src/commands/routes.ts)
- [packages/cli/src/commands/sample-data.ts](packages/cli/src/commands/sample-data.ts)
- [packages/cli/src/commands/seed.ts](packages/cli/src/commands/seed.ts)
- [packages/cli/src/commands/task.ts](packages/cli/src/commands/task.ts)
- [packages/cli/src/commands/user.ts](packages/cli/src/commands/user.ts)
- [packages/cli/src/docker.ts](packages/cli/src/docker.ts)
- [packages/cli/tests/db.test.ts](packages/cli/tests/db.test.ts)
- [packages/cli/tests/docker.test.ts](packages/cli/tests/docker.test.ts)
- [packages/cli/tests/eject.test.ts](packages/cli/tests/eject.test.ts)
- [packages/cli/tests/migrate.test.ts](packages/cli/tests/migrate.test.ts)
- [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb](spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/http_caching_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/http_caching_spec.rb)

</details>



This document covers the deployment strategies, infrastructure architectures, and operations required for running Spree Commerce applications in production. It details container-based deployments using Docker, cloud orchestration via Render and AWS, the CLI `eject` and build workflows, environment configuration including Active Record encryption, and HTTP/background caching infrastructure.

Sources: [docs/developer/deployment/docker.mdx:1-35](), [docs/developer/deployment/aws.mdx:1-10](), [docs/developer/deployment/render.mdx:6-20]()

---

## Overview & Deployment Architectures

Spree Commerce applications run as standard Ruby on Rails applications backed by a relational database (PostgreSQL). By default, Spree uses a **single-node topology** where the web server (Puma) and background jobs (Solid Queue) execute within a single container image, minimizing infrastructure overhead for small-to-medium stores [docs/developer/deployment/docker.mdx:6-12](). For high-traffic enterprise stores, the workload splits into dedicated web and worker tiers using the same immutable Docker image [docs/developer/deployment/docker.mdx:88-108]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SingleNode[""Single-Node Deployment""]
        SplitMode[""Split Web/Worker Deployment""]
    end

    subgraph "CodeEntitySpace"
        WebContainer[""Web Process (Puma + Solid Queue)""]
        WorkerContainer[""Dedicated Worker Process (bin/jobs)""]
        Database[("PostgreSQL Database (DATABASE_URL)")]
    end

    SingleNode --> WebContainer
    WebContainer --> Database
    SplitMode --> WebContainer
    SplitMode --> WorkerContainer
    WebContainer --> Database
    WorkerContainer --> Database

    style WebContainer stroke-width:2px
    style WorkerContainer stroke-width:2px
    style Database stroke-width:2px
```

Sources: [docs/developer/deployment/docker.mdx:6-12](), [docs/developer/deployment/docker.mdx:88-108]()

---

## Docker Container & The Eject Workflow

Spree publishes multi-arch Docker images (`linux/amd64` and `linux/arm64`) to the GitHub Container Registry (`ghcr.io/spree/spree`) for every release [docs/developer/deployment/docker.mdx:121-127](). 

When customizing backend code, models, or adding extensions, applications use the Spree CLI `eject` workflow (`[packages/cli/src/commands/eject.ts]`). This process replaces prebuilt container bindings with a local bind-mount configuration pointing at the backend API directory (`[packages/cli/src/docker.ts]()`).

```mermaid
graph LR
    subgraph "CLI Command Space"
        EjectCmd[""spree eject<br/>packages/cli/src/commands/eject.ts""]
        DockerUtil[""dockerCompose()<br/>packages/cli/src/docker.ts""]
        PrepDb[""prepareDatabase()<br/>packages/cli/src/docker.ts""]
    end

    subgraph "Filesystem & Runtime Space"
        DevCompose[""docker-compose.dev.yml""]
        ApiDir[""API Directory (/rails)""]
        DbInstance[("spree_development DB")]
    end

    EjectCmd -->|"reads"| DevCompose
    EjectCmd -->|"invokes"| PrepDb
    EjectCmd -->|"invokes"| DockerUtil
    PrepDb -->|"migrates"| DbInstance
    DockerUtil -->|"bind-mounts"| ApiDir

    style EjectCmd stroke-width:2px
    style DockerUtil stroke-width:2px
```

### The Eject Implementation

The `ejectProject` function (`[packages/cli/src/commands/eject.ts:29-93]()`) performs the following operations:
1. Locates the application API directory via `findApiDir` (`[packages/cli/src/context.js]()`).
2. Validates and copies `docker-compose.dev.yml` to `docker-compose.yml`, adapting volume mappings to bind-mount `.:/rails` or `./<api-dir>:/rails`.
3. Invokes `prepareDatabase` (`[packages/cli/src/docker.ts]()`) which ensures PostgreSQL is healthy and executes `bin/rails db:prepare`.
4. Brings up the container stack via `dockerCompose(['up', '-d'], projectDir, { stdio: 'inherit' })` (`[packages/cli/src/commands/eject.ts:75]()`).

Sources: [packages/cli/src/commands/eject.ts:1-93](), [packages/cli/src/docker.ts:1-160](), [docs/developer/deployment/docker.mdx:1-35]()

---

## Cloud Deployments: Render and AWS

### Render Integration
Render deployments rely on a repository-root blueprint (`render.yaml`) that provisions a managed PostgreSQL instance and a single web container service running Puma [docs/developer/deployment/render.mdx:6-12](). 

- **Admin Provisioning**: First-boot initialization generates a one-time setup token, retrievable via `bin/rails spree:setup:token` in the web service shell (`[docs/developer/deployment/render.mdx:36]()`).
- **Background Jobs Dashboard**: Mission Control runs under HTTP Basic authentication (`jobs` user), with passwords supplied via `MISSION_CONTROL_PASSWORD` (`[docs/developer/deployment/render.mdx:38]()`).

### AWS EC2 + RDS Topology
For AWS deployments, the single-node stack runs on an EC2 instance (`t3.small` or `t3.medium`) paired with an RDS PostgreSQL instance (`[docs/developer/deployment/aws.mdx:7-18]()`). Caddy acts as a reverse proxy container handling automatic Let's Encrypt TLS termination (`[docs/developer/deployment/aws.mdx:70-76]()`).

Sources: [docs/developer/deployment/render.mdx:1-49](), [docs/developer/deployment/aws.mdx:1-98]()

---

## Environment Configuration & Active Record Encryption

Production deployments require explicit environment variable definitions (`[docs/developer/deployment/environment_variables.mdx:6-16]()`).

### Core Variables
| Variable | Description | Example |
| --- | --- | --- |
| `DATABASE_URL` | PostgreSQL connection string | `postgres://user:pass@localhost:5432/spree` |
| `SECRET_KEY_BASE` | Session and cookie encryption secret | Generated via `openssl rand -hex 64` |
| `SPREE_HOST` | Canonical public host for generated URLs | `store.example.com` |

### Active Record Encryption
Spree encrypts sensitive operational data at rest (payment gateway credentials, webhook secrets, OAuth tokens) using Active Record encryption (`[docs/developer/deployment/environment_variables.mdx:19-28]()`).

- `ACTIVE_RECORD_ENCRYPTION_PRIMARY_KEY`
- `ACTIVE_RECORD_ENCRYPTION_DETERMINISTIC_KEY` (required for model lookups such as webhook signing secrets)
- `ACTIVE_RECORD_ENCRYPTION_KEY_DERIVATION_SALT`

Keys are initialized via the CLI using `spree encryption init` (`[docs/developer/deployment/environment_variables.mdx:34]()`) or via Rails tasks (`bin/rails db:encryption:init`).

Sources: [docs/developer/deployment/environment_variables.mdx:1-110]()

---

## Caching & Performance Infrastructure

### Solid Cache
By default, Spree uses Solid Cache (`[docs/developer/deployment/caching.mdx:8-10]()`), storing application cache data directly inside the PostgreSQL database. For high-traffic workloads, applications can swap to Redis or Valkey by configuring `config.cache_store = :redis_cache_store` (`[docs/developer/deployment/caching.mdx:14-22]()`).

### HTTP Caching in API v3
Store API v3 read-only endpoints (products, collections, categories, markers) implement HTTP caching via `Spree::Api::V3::HttpCaching` (`[spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:11-154]()`).

```mermaid
graph TD
    subgraph "Request Processing"
        IncomingReq[""Incoming API Request""]
        HttpCachingModule[""Spree::Api::V3::HttpCaching<br/>spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb""]
        GuestCheck[""guest_user? check""]
    end

    subgraph "Caching Strategies"
        CacheCol[""cache_collection()<br/>ETag & stale_while_revalidate""]
        CacheRes[""cache_resource()<br/>stale? validation""]
        PrivateStore[""Cache-Control: private, no-store""]
    end

    IncomingReq --> HttpCachingModule
    HttpCachingModule --> GuestCheck
    GuestCheck -->|"Guest User"| CacheCol
    GuestCheck -->|"Guest User"| CacheRes
    GuestCheck -->|"Authenticated User"| PrivateStore

    style HttpCachingModule stroke-width:2px
    style CacheCol stroke-width:2px
    style CacheRes stroke-width:2px
```

- **Guest Users**: Public HTTP caching (`max-age=300`) with ETag validation derived from `collection_cache_key` or resource `updated_at` timestamps (`[spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:69-107]()`).
- **Authenticated Users**: Bypasses public caching, returning `Cache-Control: private, no-store` (`[spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:54-60]()`).
- **Vary Headers**: Responses vary by `VARY_HEADERS` (`[spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:31-39]()`) including `X-Spree-Api-Key`, `Authorization`, `X-Spree-Country`, `X-Spree-Currency`, `X-Spree-Locale`, and `X-Spree-Channel`.

Sources: [docs/developer/deployment/caching.mdx:1-61](), [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:1-157]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.mintlify/Assistant.md](docs/.mintlify/Assistant.md)
- [docs/api-reference/store-api/localization.mdx](docs/api-reference/store-api/localization.mdx)
- [docs/api-reference/store-api/migrating-from-storefront-api-v2.mdx](docs/api-reference/store-api/migrating-from-storefront-api-v2.mdx)
- [docs/api-reference/store-api/relations.mdx](docs/api-reference/store-api/relations.mdx)
- [docs/api-reference/v2/introduction.mdx](docs/api-reference/v2/introduction.mdx)
- [docs/developer/core-concepts/addresses.mdx](docs/developer/core-concepts/addresses.mdx)
- [docs/developer/core-concepts/events.mdx](docs/developer/core-concepts/events.mdx)
- [docs/developer/core-concepts/webhooks.mdx](docs/developer/core-concepts/webhooks.mdx)
- [docs/developer/customization/configuration.mdx](docs/developer/customization/configuration.mdx)
- [docs/developer/customization/quickstart.mdx](docs/developer/customization/quickstart.mdx)
- [docs/developer/dashboard/customization/theming.mdx](docs/developer/dashboard/customization/theming.mdx)
- [docs/developer/deployment/aws.mdx](docs/developer/deployment/aws.mdx)
- [docs/developer/deployment/aws_ecs.mdx](docs/developer/deployment/aws_ecs.mdx)
- [docs/developer/deployment/background_jobs.mdx](docs/developer/deployment/background_jobs.mdx)
- [docs/developer/deployment/caching.mdx](docs/developer/deployment/caching.mdx)
- [docs/developer/deployment/cdn.mdx](docs/developer/deployment/cdn.mdx)
- [docs/developer/deployment/database.mdx](docs/developer/deployment/database.mdx)
- [docs/developer/deployment/docker.mdx](docs/developer/deployment/docker.mdx)
- [docs/developer/deployment/emails.mdx](docs/developer/deployment/emails.mdx)
- [docs/developer/deployment/environment_variables.mdx](docs/developer/deployment/environment_variables.mdx)
- [docs/developer/deployment/quickstart.mdx](docs/developer/deployment/quickstart.mdx)
- [docs/developer/deployment/render.mdx](docs/developer/deployment/render.mdx)
- [docs/developer/deployment/usage-data.mdx](docs/developer/deployment/usage-data.mdx)
- [docs/developer/storefront/nextjs/deployment.mdx](docs/developer/storefront/nextjs/deployment.mdx)
- [docs/developer/storefront/nextjs/emails.mdx](docs/developer/storefront/nextjs/emails.mdx)
- [docs/developer/storefront/nextjs/quickstart.mdx](docs/developer/storefront/nextjs/quickstart.mdx)
- [docs/developer/storefront/nextjs/testing.mdx](docs/developer/storefront/nextjs/testing.mdx)
- [docs/developer/storefront/nextjs/wallet-payments.mdx](docs/developer/storefront/nextjs/wallet-payments.mdx)
- [docs/developer/tutorial/events.mdx](docs/developer/tutorial/events.mdx)
- [docs/plans/6.0-6.1-loyalty-gift-cards-store-credits.md](docs/plans/6.0-6.1-loyalty-gift-cards-store-credits.md)
- [docs/user/settings/zones.mdx](docs/user/settings/zones.mdx)
- [docs/user/using-spree.mdx](docs/user/using-spree.mdx)
- [docs/user/what-is-spree-commerce.mdx](docs/user/what-is-spree-commerce.mdx)
- [packages/admin-sdk/examples/updates/get.ts](packages/admin-sdk/examples/updates/get.ts)
- [packages/admin-sdk/src/types/generated/UpdateStatus.ts](packages/admin-sdk/src/types/generated/UpdateStatus.ts)
- [packages/dashboard/e2e/webhooks.spec.ts](packages/dashboard/e2e/webhooks.spec.ts)
- [packages/dashboard/src/components/spree/webhook-endpoint-form.tsx](packages/dashboard/src/components/spree/webhook-endpoint-form.tsx)
- [packages/dashboard/src/hooks/use-webhook-endpoints.ts](packages/dashboard/src/hooks/use-webhook-endpoints.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/webhooks/$webhookEndpointId.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/webhooks/$webhookEndpointId.tsx)
- [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb](spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb)
- [spree/api/app/controllers/spree/api/v3/admin/webhook_endpoints_controller.rb](spree/api/app/controllers/spree/api/v3/admin/webhook_endpoints_controller.rb)
- [spree/api/app/jobs/spree/webhook_delivery_job.rb](spree/api/app/jobs/spree/webhook_delivery_job.rb)
- [spree/api/app/services/spree/webhooks/deliver_webhook.rb](spree/api/app/services/spree/webhooks/deliver_webhook.rb)
- [spree/api/app/subscribers/spree/webhook_event_subscriber.rb](spree/api/app/subscribers/spree/webhook_event_subscriber.rb)
- [spree/api/lib/spree/api/configuration.rb](spree/api/lib/spree/api/configuration.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/http_caching_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/http_caching_spec.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/webhook_endpoints_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/webhook_endpoints_controller_spec.rb)
- [spree/api/spec/jobs/spree/webhook_delivery_job_spec.rb](spree/api/spec/jobs/spree/webhook_delivery_job_spec.rb)
- [spree/api/spec/lib/spree/api/configuration_spec.rb](spree/api/spec/lib/spree/api/configuration_spec.rb)
- [spree/api/spec/services/spree/webhooks/deliver_webhook_spec.rb](spree/api/spec/services/spree/webhooks/deliver_webhook_spec.rb)
- [spree/api/spec/subscribers/spree/webhook_event_subscriber_spec.rb](spree/api/spec/subscribers/spree/webhook_event_subscriber_spec.rb)
- [spree/core/app/helpers/spree/images_helper.rb](spree/core/app/helpers/spree/images_helper.rb)
- [spree/core/app/jobs/spree/exports/generate_job.rb](spree/core/app/jobs/spree/exports/generate_job.rb)
- [spree/core/app/jobs/spree/search_provider/index_job.rb](spree/core/app/jobs/spree/search_provider/index_job.rb)
- [spree/core/app/jobs/spree/search_provider/remove_job.rb](spree/core/app/jobs/spree/search_provider/remove_job.rb)
- [spree/core/app/models/spree/webhook_endpoint.rb](spree/core/app/models/spree/webhook_endpoint.rb)
- [spree/core/app/services/spree/update_check.rb](spree/core/app/services/spree/update_check.rb)
- [spree/core/lib/spree/core/configuration.rb](spree/core/lib/spree/core/configuration.rb)
- [spree/core/spec/helpers/images_helper_spec.rb](spree/core/spec/helpers/images_helper_spec.rb)
- [spree/core/spec/models/spree/webhook_endpoint_spec.rb](spree/core/spec/models/spree/webhook_endpoint_spec.rb)
- [spree/core/spec/services/spree/update_check_spec.rb](spree/core/spec/services/spree/update_check_spec.rb)

</details>



This document details the environment variables, configuration classes (`Spree::Core::Configuration` and `Spree::Api::Configuration`), Active Record Encryption setup, email/CDN settings, and update checks/usage data telemetry required to run and customize a Spree Commerce application. Spree follows the [twelve-factor app methodology](https://12factor.net/config), using environment variables to control runtime configuration across environments.

---

## 1. Configuration Architecture

Spree separates configuration into infrastructure-level parameters (governed by environment variables) and application-level preferences managed via `Spree::Config` and `Spree::Api::Config`.

```mermaid
graph TD
    subgraph "Infrastructure Layer (ENV)"
        DB_URL["DATABASE_URL"]
        SECRET["SECRET_KEY_BASE"]
        ENC_KEYS["ACTIVE_RECORD_ENCRYPTION_*"]
        SMTP_ENV["SMTP_*"]
    end

    subgraph "Application Code Entity Space"
        CoreConfig["Spree::Core::Configuration<br/>spree/core/lib/spree/core/configuration.rb"]
        ApiConfig["Spree::Api::Configuration<br/>spree/api/lib/spree/api/configuration.rb"]
        StoreModel["Spree::Store<br/>spree/core/app/models/spree/store.rb"]
    end

    subgraph "Runtime Services"
        AR["ActiveRecord Connection"]
        Mailer["ActionMailer / SMTP"]
        Webhooks["Spree::WebhookEndpoint"]
    end

    DB_URL --> AR
    SECRET --> AR
    ENC_KEYS --> AR
    SMTP_ENV --> Mailer
    CoreConfig --> Mailer
    ApiConfig --> Webhooks
```

**Sources:**
- [docs/developer/deployment/environment_variables.mdx:5-16]()
- [spree/core/lib/spree/core/configuration.rb:22-35]()

---

## 2. Required and Core Environment Variables

Production deployments require a core set of environment variables for database connectivity and session signing.

| Variable | Description | Example / Implementation |
| :--- | :--- | :--- |
| `DATABASE_URL` | PostgreSQL connection URL [docs/developer/deployment/environment_variables.mdx:14]() | `postgres://user:pass@localhost:5432/spree` |
| `SECRET_KEY_BASE` | Session encryption and cookie signing key [docs/developer/deployment/environment_variables.mdx:15]() | Generated via `openssl rand -hex 64` |
| `SPREE_HOST` | Public canonical host for generated URLs (emails, webhooks) [docs/developer/deployment/environment_variables.mdx:76]() | `store.example.com` |
| `CDN_HOST` | Optional host for static assets and images; takes precedence over `SPREE_HOST` for asset URLs [docs/developer/deployment/environment_variables.mdx:89]() | `cdn.example.com` |

**Sources:**
- [docs/developer/deployment/environment_variables.mdx:8-90]()

---

## 3. Active Record Encryption Setup

Spree encrypts sensitive attributes at rest using [Active Record encryption](https://guides.rubyonrails.org/active_record_encryption.html): payment gateway secrets, webhook signing secrets, customer IDs, and user OAuth tokens [docs/developer/deployment/environment_variables.mdx:21]().

| Variable | Description |
| :--- | :--- |
| `ACTIVE_RECORD_ENCRYPTION_PRIMARY_KEY` | Key for non-deterministic encrypted attributes [docs/developer/deployment/environment_variables.mdx:25]() |
| `ACTIVE_RECORD_ENCRYPTION_DETERMINISTIC_KEY` | Key for deterministic attributes (used for lookups like webhook secrets and gateway customer IDs) [docs/developer/deployment/environment_variables.mdx:26]() |
| `ACTIVE_RECORD_ENCRYPTION_KEY_DERIVATION_SALT` | Salt for deriving encryption keys [docs/developer/deployment/environment_variables.mdx:27]() |

### Enabling Encryption on Existing Installations
For existing installs containing plaintext records, configure unencrypted data support in `config/application.rb` temporarily, run migration scripts, and re-enable strict encryption [docs/developer/deployment/environment_variables.mdx:56-70]():

```ruby
config.active_record.encryption.support_unencrypted_data = true
config.active_record.encryption.extend_queries = true
```

**Sources:**
- [docs/developer/deployment/environment_variables.mdx:19-73]()

---

## 4. Spree::Configuration and Spree::Api::Configuration Options

Global application preferences are managed via `Spree::Config` (`Spree::Core::Configuration`) [spree/core/lib/spree/core/configuration.rb:24]() and API-specific options via `Spree::Api::Config`. Many preferences map directly to environment variables.

### Key Preferences in `Spree::Core::Configuration`
* `dashboard_url`: Origin where the React dashboard is hosted (`SPREE_DASHBOARD_URL`) [spree/core/lib/spree/core/configuration.rb:34]().
* `seller_panel_url`: Origin where the seller panel is hosted (`SPREE_SELLER_PANEL_URL`) [spree/core/lib/spree/core/configuration.rb:41]().
* `allow_empty_price_amount`: Controls allowance of empty prices (`SPREE_ALLOW_EMPTY_PRICE_AMOUNT`) [spree/core/lib/spree/core/configuration.rb:43]().
* `events_log_enabled`: Enables/disables logging all Spree events to the Rails logger (`SPREE_EVENTS_LOG_ENABLED`) [spree/core/lib/spree/core/configuration.rb:54]().
* `product_image_variant_sizes`: Preprocessed variant sizes (`mini`, `small`, `medium`, `large`, `xlarge`, `og_image`) [spree/core/lib/spree/core/configuration.rb:81-88]().

```mermaid
graph TD
    Env["Environment Variables<br/>(SPREE_DASHBOARD_URL, etc.)"] --> CoreConfig["Spree::Core::Configuration<br/>spree/core/lib/spree/core/configuration.rb"]
    CoreConfig --> Initializer["config/initializers/spree.rb"]
    Initializer --> AppRuntime["Spree Runtime Environment"]
```

**Sources:**
- [spree/core/lib/spree/core/configuration.rb:22-116]()

---

## 5. Email and CDN Settings

### Email Configuration
Spree handles system notifications and customer transactional emails using ActionMailer configured via SMTP environment variables [docs/developer/deployment/emails.mdx:86-97]().

| Variable | Default | Description |
| :--- | :--- | :--- |
| `SMTP_HOST` | — | SMTP server address (e.g. `smtp.resend.com`) [docs/developer/deployment/emails.mdx:90]() |
| `SMTP_PORT` | `587` | SMTP server port [docs/developer/deployment/emails.mdx:91]() |
| `SMTP_USERNAME` | — | SMTP authentication username [docs/developer/deployment/emails.mdx:92]() |
| `SMTP_PASSWORD` | — | SMTP authentication password [docs/developer/deployment/emails.mdx:93]() |
| `SMTP_FROM_ADDRESS` | — | Default sender address [docs/developer/deployment/emails.mdx:94]() |

### CDN Settings
Static assets and product images are served using local storage or cloud providers. When `CDN_HOST` is specified, generated image URLs point to the CDN distribution rather than the canonical `SPREE_HOST` [docs/developer/deployment/environment_variables.mdx:89]().

**Sources:**
- [docs/developer/deployment/environment_variables.mdx:76-90]()
- [docs/developer/deployment/emails.mdx:84-97]()

---

## 6. Update Checks and Usage Data Telemetry

Spree includes background utilities to check for new releases and transmit anonymous telemetry regarding usage and configuration (handled by `Spree::UpdateCheck`). This allows administrators to be notified of security advisories and version updates. Telemetry can be disabled via application configuration if required by privacy policies.

**Sources:**
- [spree/core/app/services/spree/update_check.rb:1-30]()
- [docs/developer/deployment/usage-data.mdx:1-20]()

---

# Page: Database, Seeds and Sample Data

# Database, Seeds and Sample Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/docker-network-pool-hint.md](.changeset/docker-network-pool-hint.md)
- [.changeset/mailpit-port-hint.md](.changeset/mailpit-port-hint.md)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [packages/cli/src/commands/api-key.ts](packages/cli/src/commands/api-key.ts)
- [packages/cli/src/commands/build.ts](packages/cli/src/commands/build.ts)
- [packages/cli/src/commands/bundle.ts](packages/cli/src/commands/bundle.ts)
- [packages/cli/src/commands/console.ts](packages/cli/src/commands/console.ts)
- [packages/cli/src/commands/db.ts](packages/cli/src/commands/db.ts)
- [packages/cli/src/commands/eject.ts](packages/cli/src/commands/eject.ts)
- [packages/cli/src/commands/generate.ts](packages/cli/src/commands/generate.ts)
- [packages/cli/src/commands/migrate.ts](packages/cli/src/commands/migrate.ts)
- [packages/cli/src/commands/rails.ts](packages/cli/src/commands/rails.ts)
- [packages/cli/src/commands/rake.ts](packages/cli/src/commands/rake.ts)
- [packages/cli/src/commands/routes.ts](packages/cli/src/commands/routes.ts)
- [packages/cli/src/commands/sample-data.ts](packages/cli/src/commands/sample-data.ts)
- [packages/cli/src/commands/seed.ts](packages/cli/src/commands/seed.ts)
- [packages/cli/src/commands/task.ts](packages/cli/src/commands/task.ts)
- [packages/cli/src/commands/user.ts](packages/cli/src/commands/user.ts)
- [packages/cli/src/docker.ts](packages/cli/src/docker.ts)
- [packages/cli/tests/db.test.ts](packages/cli/tests/db.test.ts)
- [packages/cli/tests/docker.test.ts](packages/cli/tests/docker.test.ts)
- [packages/cli/tests/eject.test.ts](packages/cli/tests/eject.test.ts)
- [packages/cli/tests/migrate.test.ts](packages/cli/tests/migrate.test.ts)
- [spree/Rakefile](spree/Rakefile)
- [spree/api/app/controllers/concerns/spree/api/v3/admin/store_context.rb](spree/api/app/controllers/concerns/spree/api/v3/admin/store_context.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/admin_authentication.rb](spree/api/app/controllers/concerns/spree/api/v3/admin_authentication.rb)
- [spree/api/app/controllers/spree/api/v3/admin/setup_controller.rb](spree/api/app/controllers/spree/api/v3/admin/setup_controller.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/setup_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/setup_controller_spec.rb)
- [spree/api/spec/spec_helper.rb](spree/api/spec/spec_helper.rb)
- [spree/common_spree_dependencies.rb](spree/common_spree_dependencies.rb)
- [spree/core/app/models/concerns/spree/publishable.rb](spree/core/app/models/concerns/spree/publishable.rb)
- [spree/core/app/models/concerns/spree/stores/channels.rb](spree/core/app/models/concerns/spree/stores/channels.rb)
- [spree/core/app/models/spree/package_type.rb](spree/core/app/models/spree/package_type.rb)
- [spree/core/app/services/spree/sample_data/loader.rb](spree/core/app/services/spree/sample_data/loader.rb)
- [spree/core/app/services/spree/seeds/admin_user.rb](spree/core/app/services/spree/seeds/admin_user.rb)
- [spree/core/app/services/spree/stores/provision_defaults.rb](spree/core/app/services/spree/stores/provision_defaults.rb)
- [spree/core/db/migrate/20260831100001_create_spree_package_types.rb](spree/core/db/migrate/20260831100001_create_spree_package_types.rb)
- [spree/core/db/sample_data/digital_products.rb](spree/core/db/sample_data/digital_products.rb)
- [spree/core/db/sample_data/fulfillment.rb](spree/core/db/sample_data/fulfillment.rb)
- [spree/core/db/sample_data/orders.rb](spree/core/db/sample_data/orders.rb)
- [spree/core/db/sample_data/products.csv](spree/core/db/sample_data/products.csv)
- [spree/core/db/sample_data/wholesale.rb](spree/core/db/sample_data/wholesale.rb)
- [spree/core/lib/spree/testing_support/factories/package_type_factory.rb](spree/core/lib/spree/testing_support/factories/package_type_factory.rb)
- [spree/core/lib/spree/testing_support/factories/payment_factory.rb](spree/core/lib/spree/testing_support/factories/payment_factory.rb)
- [spree/core/lib/tasks/cli.rake](spree/core/lib/tasks/cli.rake)
- [spree/core/lib/tasks/package_types.rake](spree/core/lib/tasks/package_types.rake)
- [spree/core/lib/tasks/seller_sample_data.rake](spree/core/lib/tasks/seller_sample_data.rake)
- [spree/core/spec/models/concerns/spree/publishable_spec.rb](spree/core/spec/models/concerns/spree/publishable_spec.rb)
- [spree/core/spec/models/spree/order/adjustments_spec.rb](spree/core/spec/models/spree/order/adjustments_spec.rb)
- [spree/core/spec/models/spree/package_type_spec.rb](spree/core/spec/models/spree/package_type_spec.rb)
- [spree/core/spec/services/spree/sample_data/loader_spec.rb](spree/core/spec/services/spree/sample_data/loader_spec.rb)
- [spree/core/spec/services/spree/stores/provision_defaults_spec.rb](spree/core/spec/services/spree/stores/provision_defaults_spec.rb)
- [spree/core/spec/spec_helper.rb](spree/core/spec/spec_helper.rb)
- [spree/dashboard/spec/spec_helper.rb](spree/dashboard/spec/spec_helper.rb)
- [spree/dashboard/spree_dashboard.gemspec](spree/dashboard/spree_dashboard.gemspec)
- [spree/emails/spec/spec_helper.rb](spree/emails/spec/spec_helper.rb)
- [spree/mcp/README.md](spree/mcp/README.md)
- [spree/mcp/spec/spec_helper.rb](spree/mcp/spec/spec_helper.rb)
- [spree/opentelemetry/spec/spec_helper.rb](spree/opentelemetry/spec/spec_helper.rb)
- [spree/providers/easypost/spec/spec_helper.rb](spree/providers/easypost/spec/spec_helper.rb)
- [spree/providers/meilisearch/spec/spec_helper.rb](spree/providers/meilisearch/spec/spec_helper.rb)

</details>



This section documents the database schema management, migration organization under `spree/core/db`, bootstrap seed services, the sample data loader engine, CSV seed importers, maintenance tasks, and CLI database commands in Spree Commerce.

---

## 1. Database Migrations and Schema Architecture

Spree relies on standard Rails ActiveRecord migrations located within individual engine directories, primarily `spree/core/db/migrate/` [spree/common_spree_dependencies.rb:1-24](). Database connections are managed via standard Rails connection pools and configured through `config/database.yml` or `DATABASE_URL` [spree/common_spree_dependencies.rb:19-24]().

Supported database engines include PostgreSQL, MySQL, and SQLite (for development and test environments) [spree/common_spree_dependencies.rb:19-24]().

**Database Configuration and Connection Flow**

```mermaid
graph TB
    subgraph "Environment / Config"
        ENV["DATABASE_URL"]
        YAML["config/database.yml"]
    end

    subgraph "ActiveRecord Layer"
        AR["ActiveRecord::Base"]
        CP["ActiveRecord::ConnectionPool"]
        Adapter["Database Adapter<br/>(pg, mysql2, sqlite3)"]
    end

    subgraph "Spree Domain Models"
        Base["Spree::BaseModel"]
        Store["Spree::Store"]
        Product["Spree::Product"]
        Order["Spree::Order"]
    end

    subgraph "Database Server"
        DB[(Relational DB)]
    end

    ENV --> AR
    YAML --> AR
    AR --> CP
    CP --> Adapter
    Adapter --> DB

    Base -.-> AR
    Store -- "inherits" --> Base
    Product -- "inherits" --> Base
    Order -- "inherits" --> Base
```

**Sources:** [spree/common_spree_dependencies.rb:1-24](), [packages/cli/src/docker.ts:174-189]()

---

## 2. Seeds Services and First-Run Provisioning

Spree structures its bootstrap data into modular seed services under `Spree::Seeds`. When initializing a new instance or testing environment, `Spree::Seeds::All` executes baseline records such as default stores, global taxonomies, payment method templates, and system configuration [spree/core/spec/services/spree/sample_data/loader_spec.rb:20-22]().

Because store location specifics (such as the default country, currency, and local tax/shipping rules) depend on merchant onboarding input rather than static defaults, store-specific provisioning is deferred to `Spree::Stores::ProvisionDefaults` [spree/core/app/services/spree/stores/provision_defaults.rb:3-13]().

### Store Provisioning Logic (`Spree::Stores::ProvisionDefaults`)

When a merchant configures their store location, `Spree::Stores::ProvisionDefaults` runs inside a transaction (with event dispatch temporarily disabled) to establish:
1. **Default Market**: Updates or initializes the store's default market with the selected country code, currency, and locale [spree/core/app/services/spree/stores/provision_defaults.rb:80-100]().
2. **Stock Location**: Creates or updates a default first-party warehouse (`Spree::StockLocation`) tied to the country code [spree/core/app/services/spree/stores/provision_defaults.rb:123-137]().
3. **Delivery Zones**: Sets up domestic and international delivery profiles and shipping zones (`Spree::DeliveryZone`) [spree/core/app/services/spree/stores/provision_defaults.rb:141-153]().

**Sources:** [spree/core/app/services/spree/stores/provision_defaults.rb:1-153](), [spree/core/spec/services/spree/sample_data/loader_spec.rb:18-25]()

---

## 3. Sample Data Loader and CSV Seeds

For staging, demo, and test environments, Spree provides the `Spree::SampleData::Loader` service [spree/core/app/services/spree/sample_data/loader.rb:3-26](). This service coordinates loading configuration fixtures, sample option types, product types, CSV-backed product and customer imports, digital product attachments, wholesale structures, and complete historical orders [spree/core/app/services/spree/sample_data/loader.rb:32-79]().

### Execution Flow of `Spree::SampleData::Loader`

```mermaid
sequenceDiagram
    participant CLI as CLI / Rake Task
    participant Loader as Spree::SampleData::Loader
    participant Seeds as Spree::Seeds::All
    participant Import as Spree::SampleData::ImportRunner
    participant DB as Database

    CLI->>Loader: call(store: @store)
    Loader->>Seeds: ensure_seeds_loaded()
    Seeds->>DB: Provision base configuration
    Loader->>Loader: load_configuration_data()
    Loader->>Loader: load_ruby_file('channels', 'options', 'product_types')
    Loader->>Import: call(csv_path: 'products.csv', import_class: Spree::Imports::Products)
    Import->>DB: Insert products, variants, prices
    Loader->>Loader: load_ruby_file('digital_products', 'wholesale')
    Loader->>Import: call(csv_path: 'customers.csv', import_class: Spree::Imports::Customers)
    Loader->>Loader: load_ruby_file('orders')
    Loader->>DB: Persist sample orders and fulfillment items
```

**Sources:** [spree/core/app/services/spree/sample_data/loader.rb:1-105](), [spree/core/spec/services/spree/sample_data/loader_spec.rb:3-26]()

### CSV Import Subsystem (`Spree::SampleData::ImportRunner`)
Bulk sample data—such as products, product translations, and customers—is parsed from CSV files located under `spree/core/db/sample_data/` and processed using `Spree::SampleData::ImportRunner` [spree/core/app/services/spree/sample_data/loader.rb:87-102]().

- **Products Import (`products.csv`)**: Seeds multi-variant merchandise across categories and product types with required custom fields [spree/core/spec/services/spree/sample_data/loader_spec.rb:63-125]().
- **Wholesale and B2B Demo Data (`wholesale.rb`)**: Configures customer groups (e.g., `Wholesale`), approved buyer accounts, price lists with volume tiers (`Spree::PriceRules::VolumeRule`), and company hierarchy divisions (`Spree::Company`) [spree/core/db/sample_data/wholesale.rb:5-110]().
- **Sample Orders (`orders.rb`)**: Establishes immutable `Spree::Order` records, line items, zero-amount sample tax lines, mock credit card payments via `Spree::Gateway::Bogus`, and initializes return workflows (`Spree::Returns::Create`) [spree/core/db/sample_data/orders.rb:38-153]().

**Sources:** [spree/core/app/services/spree/sample_data/loader.rb:81-103](), [spree/core/db/sample_data/wholesale.rb:1-110](), [spree/core/db/sample_data/orders.rb:1-153]()

---

## 4. Maintenance Tasks and CLI Database Commands

Database lifecycles in containerized and local Spree environments are orchestrated via Docker compose utilities and CLI wrappers (`packages/cli`) [packages/cli/src/docker.ts:7-16]().

### Database Preparation (`prepareDatabase`)
The CLI and Docker orchestrators utilize database preparation routines to guarantee that underlying database services are healthy before executing schema setup or migrations [packages/cli/tests/docker.test.ts:171-194]().

```typescript
// Example database preparation flow in packages/cli/src/docker.ts
export async function prepareDatabase(projectDir: string): Promise<void> {
  await dockerCompose(['up', '-d', '--wait', 'postgres'], projectDir, { stdio: 'pipe' })
  await dockerCompose(['compose', 'run', '--rm', '--build', 'web', 'bin/rails', 'db:prepare'], projectDir, { stdio: 'pipe' })
}
```

- **`spree db:prepare` / `spree migrate`**: Ensures the database exists, runs pending migrations, and loads seed definitions if empty [packages/cli/tests/docker.test.ts:171-194]().
- **Eject Workflow (`spree eject`)**: Swaps prebuilt production compose configurations with development bind-mounts and provisions a dedicated `spree_development` database container [packages/cli/src/commands/eject.ts:16-75]().

**Sources:** [packages/cli/src/docker.ts:7-89](), [packages/cli/tests/docker.test.ts:171-194](), [packages/cli/src/commands/eject.ts:16-93]()

---

## Sources

- [packages/cli/src/commands/eject.ts]()
- [packages/cli/src/docker.ts]()
- [packages/cli/tests/docker.test.ts]()
- [spree/common_spree_dependencies.rb]()
- [spree/core/app/services/spree/sample_data/loader.rb]()
- [spree/core/app/services/spree/stores/provision_defaults.rb]()
- [spree/core/db/sample_data/orders.rb]()
- [spree/core/db/sample_data/wholesale.rb]()
- [spree/core/spec/services/spree/sample_data/loader_spec.rb]()
- [spree/core/spec/spec_helper.rb]()

---

# Page: Caching and Performance

# Caching and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.mintlify/Assistant.md](docs/.mintlify/Assistant.md)
- [docs/api-reference/store-api/localization.mdx](docs/api-reference/store-api/localization.mdx)
- [docs/api-reference/store-api/migrating-from-storefront-api-v2.mdx](docs/api-reference/store-api/migrating-from-storefront-api-v2.mdx)
- [docs/api-reference/store-api/rate-limitting.mdx](docs/api-reference/store-api/rate-limitting.mdx)
- [docs/api-reference/store-api/relations.mdx](docs/api-reference/store-api/relations.mdx)
- [docs/api-reference/v2/introduction.mdx](docs/api-reference/v2/introduction.mdx)
- [docs/developer/customization/permissions.mdx](docs/developer/customization/permissions.mdx)
- [docs/developer/dashboard/customization/theming.mdx](docs/developer/dashboard/customization/theming.mdx)
- [docs/developer/deployment/aws.mdx](docs/developer/deployment/aws.mdx)
- [docs/developer/deployment/aws_ecs.mdx](docs/developer/deployment/aws_ecs.mdx)
- [docs/developer/deployment/background_jobs.mdx](docs/developer/deployment/background_jobs.mdx)
- [docs/developer/deployment/caching.mdx](docs/developer/deployment/caching.mdx)
- [docs/developer/deployment/cdn.mdx](docs/developer/deployment/cdn.mdx)
- [docs/developer/deployment/database.mdx](docs/developer/deployment/database.mdx)
- [docs/developer/deployment/docker.mdx](docs/developer/deployment/docker.mdx)
- [docs/developer/deployment/emails.mdx](docs/developer/deployment/emails.mdx)
- [docs/developer/deployment/environment_variables.mdx](docs/developer/deployment/environment_variables.mdx)
- [docs/developer/deployment/quickstart.mdx](docs/developer/deployment/quickstart.mdx)
- [docs/developer/deployment/render.mdx](docs/developer/deployment/render.mdx)
- [docs/developer/storefront/nextjs/deployment.mdx](docs/developer/storefront/nextjs/deployment.mdx)
- [docs/developer/storefront/nextjs/emails.mdx](docs/developer/storefront/nextjs/emails.mdx)
- [docs/developer/storefront/nextjs/quickstart.mdx](docs/developer/storefront/nextjs/quickstart.mdx)
- [docs/developer/storefront/nextjs/testing.mdx](docs/developer/storefront/nextjs/testing.mdx)
- [docs/developer/storefront/nextjs/wallet-payments.mdx](docs/developer/storefront/nextjs/wallet-payments.mdx)
- [docs/plans/6.0-6.1-loyalty-gift-cards-store-credits.md](docs/plans/6.0-6.1-loyalty-gift-cards-store-credits.md)
- [docs/user/settings/zones.mdx](docs/user/settings/zones.mdx)
- [docs/user/using-spree.mdx](docs/user/using-spree.mdx)
- [docs/user/what-is-spree-commerce.mdx](docs/user/what-is-spree-commerce.mdx)
- [spree/api/app/controllers/concerns/spree/api/v3/api_key_authentication.rb](spree/api/app/controllers/concerns/spree/api/v3/api_key_authentication.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/channel_resolution.rb](spree/api/app/controllers/concerns/spree/api/v3/channel_resolution.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb](spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/rate_limit_headers.rb](spree/api/app/controllers/concerns/spree/api/v3/rate_limit_headers.rb)
- [spree/api/app/controllers/concerns/spree/api/v3/security_headers.rb](spree/api/app/controllers/concerns/spree/api/v3/security_headers.rb)
- [spree/api/app/controllers/spree/api/v3/base_controller.rb](spree/api/app/controllers/spree/api/v3/base_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/auth_controller.rb](spree/api/app/controllers/spree/api/v3/store/auth_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/base_controller.rb](spree/api/app/controllers/spree/api/v3/store/base_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/resource_controller.rb](spree/api/app/controllers/spree/api/v3/store/resource_controller.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/admin_authentication_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/admin_authentication_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/channel_resolution_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/channel_resolution_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/http_caching_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/http_caching_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/rate_limiting_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/rate_limiting_spec.rb)
- [spree/api/spec/controllers/concerns/spree/api/v3/security_headers_spec.rb](spree/api/spec/controllers/concerns/spree/api/v3/security_headers_spec.rb)
- [spree/api/spec/requests/spree/api/v3/deleted_store_api_keys_spec.rb](spree/api/spec/requests/spree/api/v3/deleted_store_api_keys_spec.rb)

</details>



This document explains Spree Commerce's caching strategies and performance optimization techniques. It covers cache storage configuration (Solid Cache and Redis/Valkey), Store API v3 HTTP caching (ETags, `Last-Modified`, and cache keys for filters/listings), background processing queues, rate limiting, and CDN integration.

---

## Overview

Spree implements multi-layer caching and performance controls to optimize throughput and response times:
- **HTTP Caching** — Public and private response caching via `Spree::Api::V3::HttpCaching` using ETags, `Last-Modified` headers, and strict `Vary` headers.
- **Cache Storage** — Solid Cache (PostgreSQL-backed) by default, with seamless swapping to Redis or Valkey.
- **Rate Limiting** — Global and key-based rate limits enforced across API v3 endpoints via Rails built-in rate limiting and `Spree::Api::V3::RateLimitHeaders`.
- **Background Queues** — Asynchronous execution of webhooks, emails, and imports via Solid Queue or Redis-backed workers.

Sources: [docs/developer/deployment/caching.mdx:1-7](), [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:1-12](), [spree/api/app/controllers/spree/api/v3/base_controller.rb:25-41]()

---

## Caching Architecture and Code Mapping

The following diagram maps high-level caching and performance domains to their concrete Ruby classes and data stores.

**Caching Domain to Code Entity Mapping**

```mermaid
flowchart TB
    subgraph NaturalLanguage["Natural Language Domain"]
        GuestAPI["Guest API Requests"]
        AuthAPI["Authenticated API Requests"]
        BackgroundJobs["Background Tasks & Webhooks"]
        Throttling["Rate Limiting"]
    end

    subgraph CodeSpace["Code Entity Space"]
        HttpCaching["Spree::Api::V3::HttpCaching"]
        BaseController["Spree::Api::V3::BaseController"]
        RateLimitHeaders["Spree::Api::V3::RateLimitHeaders"]
        ActiveJob["ActiveJob / Solid Queue"]
    end

    subgraph StorageSpace["Data Persistence & Backends"]
        RailsCache["Rails.cache (Solid Cache / Redis)"]
        Postgres["PostgreSQL Database"]
    end

    GuestAPI --> HttpCaching
    AuthAPI --> HttpCaching
    Throttling --> RateLimitHeaders
    RateLimitHeaders --> BaseController
    BaseController --> RailsCache
    HttpCaching --> RailsCache
    BackgroundJobs --> ActiveJob
    ActiveJob --> Postgres
    RailsCache -.-> Postgres
```

Sources: [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:11-40](), [spree/api/app/controllers/spree/api/v3/base_controller.rb:20-41](), [docs/developer/deployment/caching.mdx:8-13]()

---

## Cache Storage Configuration

### Solid Cache vs. Redis/Valkey

Spree uses **Solid Cache** (`github.com/rails/solid_cache`) by default [docs/developer/deployment/caching.mdx:8-10](). Solid Cache stores cached data directly in the primary PostgreSQL database, eliminating the need for an external caching service on standard deployments.

For high-traffic installations requiring in-memory cache persistence, Solid Cache can be replaced with Redis or Valkey using standard Rails configuration [docs/developer/deployment/caching.mdx:12-24]():

```ruby
# config/environments/production.rb
config.cache_store = :redis_cache_store, { url: ENV["REDIS_CACHE_URL"] || ENV["REDIS_URL"] }
```

Sources: [docs/developer/deployment/caching.mdx:8-24](), [docs/developer/environment_variables.mdx:14-16]()

---

## API v3 HTTP Caching and Cache Keys

Store API v3 read endpoints use the `Spree::Api::V3::HttpCaching` concern to enable conditional GET requests and public caching for guest users [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:4-11]().

### Caching Strategy

1. **Guest Users (`guest_user?`)** — Public caching is enabled (`Cache-Control: public, max-age=300`) with `stale-while-revalidate` support on collections [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:48-73]().
2. **Authenticated Users** — Responses are forced to `private, no-store` to prevent user-specific pricing or cart data from entering shared proxy caches [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:48-60]().
3. **Vary Headers** — To prevent cache poisoning across different markets, currencies, or channels, `Spree::Api::V3::HttpCaching` sets strict `Vary` headers [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:14-43]():

```http
Vary: Accept, X-Spree-Api-Key, Authorization, X-Spree-Country, X-Spree-Currency, X-Spree-Locale, X-Spree-Channel
```

### Collection and Resource Cache Keys

Listings and show endpoints construct cache keys incorporating domain state, query parameters, pagination, and context:

- `cache_collection(collection, expires_in:, stale_while_revalidate:)` computes an ETag using the maximum `updated_at` timestamp of records in the collection, record count, pagination parameters (`params[:page]`, `params[:limit]`), filtering parameters (`params[:q]`), expanded relations (`params[:expand]`), currency, locale, market fragment (`cache_market_fragment`), and channel fragment (`cache_channel_fragment`) [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:69-136]().
- `cache_resource(resource, expires_in:)` evaluates Rails' `stale?` helper using the resource's `updated_at`, current currency, locale, market, and channel context [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:93-107]().

**HTTP Caching Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Controller as Spree::Api::V3::Store::ResourceController
    participant HttpCaching as Spree::Api::V3::HttpCaching
    participant Cache as Rails.cache

    Client->>Controller: GET /api/v3/store/products
    Controller->>HttpCaching: cache_collection(collection)
    HttpCaching->>HttpCaching: check guest_user?
    alt Authenticated User
        HttpCaching-->>Client: Cache-Control: private, no-store
    else Guest User
        HttpCaching->>Cache: Compute ETag via collection_cache_key
        Cache-->>HttpCaching: Return computed digest
        HttpCaching-->>Client: ETag & Cache-Control: public, max-age=300
        alt Client ETag matches server ETag
            Client-->>Controller: Conditional GET with If-None-Match
            Controller-->>Client: 304 Not Modified
        else ETag mismatch
            Controller-->>Client: 200 OK + JSON payload
        end
    end
```

Sources: [spree/api/app/controllers/concerns/spree/api/v3/http_caching.rb:1-157]()

---

## Rate Limiting

API v3 controllers enforce rate limiting via Rails' built-in `rate_limit` macro configured in `Spree::Api::V3::BaseController` [spree/api/app/controllers/concerns/spree/api/v3/base_controller.rb:25-41]().

### Throttling Rules

- **Secret Key Requests (`secret_key_request?`)** — Throttled according to `Spree::Api::Config[:rate_limit_per_secret_key]` within `Spree::Api::Config[:rate_limit_window]` seconds [spree/api/app/controllers/concerns/spree/api/v3/base_controller.rb:28-33]().
- **Standard Requests** — Throttled according to `Spree::Api::Config[:rate_limit_per_key]` using `Rails.cache` as the backing store [spree/api/app/controllers/concerns/spree/api/v3/base_controller.rb:35-40]().
- **Response Headers** — When limits are exceeded, `render_rate_limited` returns status `429 Too Many Requests` along with `Retry-After`, `X-RateLimit-Limit`, and `X-RateLimit-Remaining` headers [spree/api/app/controllers/concerns/spree/api/v3/base_controller.rb:60-66]().

Sources: [spree/api/app/controllers/concerns/spree/api/v3/base_controller.rb:25-66](), [spree/api/app/controllers/concerns/spree/api/v3/rate_limit_headers.rb:1-20]()

---

## Background Queues

Background tasks such as webhook deliveries, asynchronous report generation, and transactional emails execute via ActiveJob using Solid Queue (or Redis-backed queue adapters when configured) [docs/developer/deployment/environment_variables.mdx:101-110]().

- **Webhooks** — Enqueued asynchronously via `Spree::Webhooks::Endpoints::QueueRequests` to prevent external network latency from blocking HTTP response cycles [docs/developer/deployment/emails.mdx:24-27]().
- **Concurrency Control** — Job worker concurrency is managed via `JOB_THREADS` and `JOB_CONCURRENCY`, with dedicated controls such as `SPREE_IMPORT_JOB_CONCURRENCY` preventing heavy CSV imports from starving background queues [docs/developer/deployment/environment_variables.mdx:107-110]().

Sources: [docs/developer/deployment/environment_variables.mdx:101-110](), [docs/developer/deployment/emails.mdx:24-45]()

---

## CDN Integration

Using a Content Delivery Network (such as Cloudflare or AWS CloudFront) in front of Spree reduces server load for static assets and public Store API responses [docs/developer/deployment/cdn.mdx:1-12]().

### Configuration Requirements

1. **Cache Rules** — Configure the CDN to cache static assets under `/assets` and Active Storage representations under `/rails/active_storage/representations/` [docs/developer/deployment/cdn.mdx:25-37]().
2. **Vary Header Forwarding** — When caching API responses at the CDN edge, the custom cache key **must** include all headers specified in `Vary` (`Accept`, `X-Spree-Api-Key`, `Authorization`, `X-Spree-Country`, `X-Spree-Currency`, `X-Spree-Locale`, `X-Spree-Channel`), otherwise multi-market pricing or currency data may cross-contaminate responses [docs/developer/deployment/caching.mdx:33-44]().
3. **CDN Host** — Set `CDN_HOST` in environment variables when serving static files and media from a dedicated edge domain [docs/developer/deployment/cdn.mdx:45-52]().

Sources: [docs/developer/deployment/cdn.mdx:1-52](), [docs/developer/deployment/caching.mdx:26-44]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [.github/CLA.md](.github/CLA.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/signatures/version1/cla.json](.github/signatures/version1/cla.json)
- [docs/api-reference/storefront.yaml](docs/api-reference/storefront.yaml)
- [docs/api-reference/tutorials/adyen-integration-guide-for-android.mdx](docs/api-reference/tutorials/adyen-integration-guide-for-android.mdx)
- [docs/api-reference/tutorials/adyen-integration-guide-for-ios.mdx](docs/api-reference/tutorials/adyen-integration-guide-for-ios.mdx)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/developer/agentic/agent-skills.mdx](docs/developer/agentic/agent-skills.mdx)
- [docs/developer/agentic/llm-docs.mdx](docs/developer/agentic/llm-docs.mdx)
- [docs/developer/agentic/overview.mdx](docs/developer/agentic/overview.mdx)
- [docs/developer/cli/quickstart.mdx](docs/developer/cli/quickstart.mdx)
- [docs/developer/contributing/developing-spree.mdx](docs/developer/contributing/developing-spree.mdx)
- [docs/developer/create-spree-app/quickstart.mdx](docs/developer/create-spree-app/quickstart.mdx)
- [docs/developer/getting-started/quickstart.mdx](docs/developer/getting-started/quickstart.mdx)
- [docs/developer/sdk/quickstart.mdx](docs/developer/sdk/quickstart.mdx)
- [docs/developer/tutorial/introduction.mdx](docs/developer/tutorial/introduction.mdx)
- [docs/developer/upgrades/quickstart.mdx](docs/developer/upgrades/quickstart.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/style.css](docs/style.css)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/commands/upgrade.ts](packages/cli/src/commands/upgrade.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/tests/upgrade.test.ts](packages/cli/tests/upgrade.test.ts)
- [scripts/docker-compose.edge.yml](scripts/docker-compose.edge.yml)
- [scripts/server-setup.sh](scripts/server-setup.sh)

</details>



## Purpose and Scope
This page serves as a high-level overview for developers contributing to Spree Commerce or building advanced custom integrations. It summarizes the local environment bootstrapping, testing strategies, CI/CD pipelines, release management, and platform upgrade procedures. 

Spree is structured as a monorepo containing Ruby engines under `spree/`, TypeScript packages under `packages/`, and a local Rails development server containerized via Docker.

---

## Development Environment Setup

Spree provides automated setup scripts to bootstrap a local environment without requiring direct host installations of PostgreSQL, Redis, or Meilisearch [docs/developer/contributing/developing-spree.mdx:32-33](). The bootstrapping logic is driven by `scripts/server-setup.sh`, which configures `spree-starter` inside `./server/` and mounts local Ruby gems via edge mode Docker overlays (`scripts/docker-compose.edge.yml`) [docs/developer/contributing/developing-spree.mdx:38-39]().

```mermaid
graph TD
    subgraph "Host Environment"
        Pnpm["pnpm install"] --> ServerSetup["pnpm server:setup"]
    end
    
    subgraph "Docker Stack"
        ServerSetup --> Script["scripts/server-setup.sh"]
        Script --> Starter["server/ (spree-starter)"]
        Script --> Compose["scripts/docker-compose.edge.yml"]
        Compose --> Web["web (Rails Container)"]
        Compose --> DB["Postgres Container"]
        Web --> BindMount["Bind-mount spree/* gems"]
    end
```
Sources: [docs/developer/contributing/developing-spree.mdx:32-39](), [scripts/server-setup.sh:1-50]()

For detailed documentation on workspace pnpm scripts, sandbox configuration, and worktree setups, see [Development Environment Setup](#9.1).

Sources: [docs/developer/contributing/developing-spree.mdx:1-118]()

---

## Testing

Spree utilizes a multi-layered testing architecture tailored to its hybrid Ruby and TypeScript codebase:
- **Ruby Engines**: Each engine under `spree/` (`spree_core`, `spree_api`, etc.) maintains an independent RSpec suite operating against a generated test application (`test_app`) [.github/CONTRIBUTING.md:128-131]().
- **TypeScript Packages**: Packages under `packages/` use Vitest for unit validation and integration testing against active API endpoints [packages/cli/tests/upgrade.test.ts:1-15]() [packages/sdk/tests/integration/setup.ts:1-33]().
- **Dashboard E2E**: End-to-end browser workflows for the admin panel and dashboard packages are validated via Playwright [.github/CONTRIBUTING.md:182-184]().

For detailed instructions on running engine test matrices and factories, see [Testing](#9.2).

Sources: [.github/CONTRIBUTING.md:128-184](), [packages/cli/tests/upgrade.test.ts:1-60]()

---

## CI/CD, Releases and Changelogs

Continuous integration and automated deployments are managed via GitHub Actions workflows [ .github/workflows/tests.yml:1-124]() [.github/workflows/packages.yml:1-131](). Key pipelines include test matrices for Ruby engines across multiple database engines, package typechecking/build runs, security audits, and automated changesets-based versioning for `@spree/*` packages. Contributor licensing agreements (CLA) are verified automatically and recorded under `.github/signatures/version1/cla.json` [.github/signatures/version1/cla.json:1-10]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        CIWorkflow[".github/workflows/tests.yml"]
        PkgWorkflow[".github/workflows/packages.yml"]
        CLAStore[".github/signatures/version1/cla.json"]
        UpgradeCmd["packages/cli/src/commands/upgrade.ts"]
    end

    subgraph "Operations"
        CIWorkflow -->|Runs RSpec Matrix| RubyEngines["spree/* engines"]
        PkgWorkflow -->|Runs Vitest/Turbo| TSPkgs["packages/*"]
        CLAStore -->|Validates PRs| Contributors["Contributor PRs"]
        UpgradeCmd -->|Drives Migration| SpreeUpgrade["spree:upgrade rake task"]
    end
```
Sources: [.github/signatures/version1/cla.json:1-15](), [.github/workflows/tests.yml:1-50](), [packages/cli/src/commands/upgrade.ts:43-75]()

For comprehensive details on publishing workflows, changeset rules, and CLA enforcement, see [CI/CD, Releases and Changelogs](#9.3).

Sources: [.github/signatures/version1/cla.json:1-15](), [packages/cli/src/commands/upgrade.ts:43-110]()

---

## Upgrading to Spree 6.0

Upgrading instances to Spree 6.0 involves handling major architectural shifts, including the cart and order data model split, typed adjustments, inventory stock movements, category renamings (`taxon` to `category`), and customer domain migrations [packages/cli/src/commands/upgrade.ts:43-112](). The CLI command `spree upgrade` automates image updates, gem bumping, database migrations, and manifest-driven data backfills [packages/cli/src/commands/upgrade.ts:76-108]().

For step-by-step migration guides covering the 5.6 to 6.0 transition, see [Upgrading to Spree 6.0](#9.4).

Sources: [packages/cli/src/commands/upgrade.ts:43-112](), [docs/developer/cli/quickstart.mdx:95-120]()

---

## Documentation Site and Plans

Spree's documentation site is built on Mintlify, configured via `docs/docs.json` [docs/docs.json:1-10](). It aggregates developer guides, user manuals, API reference schemas (such as `docs/api-reference/storefront.yaml`), and design documents located under `docs/plans/`.

For more information on OpenAPI generation, snippet patterns, and the design document workflow, see [Documentation Site and Plans](#9.5).

Sources: [docs/docs.json:1-25](), [docs/api-reference/storefront.yaml:1-20]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/architect.md](.claude/agents/architect.md)
- [.claude/commands/create-plan.md](.claude/commands/create-plan.md)
- [.claude/commands/implement-plan.md](.claude/commands/implement-plan.md)
- [.claude/hooks/pre-commit-gate.sh](.claude/hooks/pre-commit-gate.sh)
- [.claude/settings.local.json](.claude/settings.local.json)
- [.config/wt.toml](.config/wt.toml)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [AGENTS.md](AGENTS.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/api-reference/storefront.yaml](docs/api-reference/storefront.yaml)
- [docs/api-reference/tutorials/adyen-integration-guide-for-android.mdx](docs/api-reference/tutorials/adyen-integration-guide-for-android.mdx)
- [docs/api-reference/tutorials/adyen-integration-guide-for-ios.mdx](docs/api-reference/tutorials/adyen-integration-guide-for-ios.mdx)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/developer/agentic/agent-skills.mdx](docs/developer/agentic/agent-skills.mdx)
- [docs/developer/agentic/llm-docs.mdx](docs/developer/agentic/llm-docs.mdx)
- [docs/developer/agentic/overview.mdx](docs/developer/agentic/overview.mdx)
- [docs/developer/cli/quickstart.mdx](docs/developer/cli/quickstart.mdx)
- [docs/developer/contributing/developing-spree.mdx](docs/developer/contributing/developing-spree.mdx)
- [docs/developer/create-spree-app/quickstart.mdx](docs/developer/create-spree-app/quickstart.mdx)
- [docs/developer/getting-started/quickstart.mdx](docs/developer/getting-started/quickstart.mdx)
- [docs/developer/sdk/quickstart.mdx](docs/developer/sdk/quickstart.mdx)
- [docs/developer/tutorial/introduction.mdx](docs/developer/tutorial/introduction.mdx)
- [docs/developer/upgrades/quickstart.mdx](docs/developer/upgrades/quickstart.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/style.css](docs/style.css)
- [packages/AGENTS.md](packages/AGENTS.md)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/commands/dev.ts](packages/cli/src/commands/dev.ts)
- [packages/cli/src/commands/init.ts](packages/cli/src/commands/init.ts)
- [packages/cli/src/commands/upgrade.ts](packages/cli/src/commands/upgrade.ts)
- [packages/cli/src/dashboard-server.ts](packages/cli/src/dashboard-server.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/tests/upgrade.test.ts](packages/cli/tests/upgrade.test.ts)
- [packages/create-spree-app/src/constants.ts](packages/create-spree-app/src/constants.ts)
- [packages/create-spree-app/src/index.ts](packages/create-spree-app/src/index.ts)
- [packages/create-spree-app/src/prompts.ts](packages/create-spree-app/src/prompts.ts)
- [packages/create-spree-app/src/scaffold.ts](packages/create-spree-app/src/scaffold.ts)
- [packages/create-spree-app/src/storefront.ts](packages/create-spree-app/src/storefront.ts)
- [packages/create-spree-app/src/templates/env.ts](packages/create-spree-app/src/templates/env.ts)
- [packages/create-spree-app/src/templates/package-json.ts](packages/create-spree-app/src/templates/package-json.ts)
- [packages/create-spree-app/src/templates/readme.ts](packages/create-spree-app/src/templates/readme.ts)
- [packages/create-spree-app/src/types.ts](packages/create-spree-app/src/types.ts)
- [packages/create-spree-app/src/utils.ts](packages/create-spree-app/src/utils.ts)
- [packages/create-spree-app/tests/scaffold.test.ts](packages/create-spree-app/tests/scaffold.test.ts)
- [packages/create-spree-app/tests/templates.test.ts](packages/create-spree-app/tests/templates.test.ts)
- [scripts/docker-compose.edge.yml](scripts/docker-compose.edge.yml)
- [scripts/server-setup.sh](scripts/server-setup.sh)
- [scripts/storefront-dev.sh](scripts/storefront-dev.sh)
- [scripts/test/changed](scripts/test/changed)
- [scripts/test/with-slot](scripts/test/with-slot)
- [scripts/worktree/dev-dashboard.sh](scripts/worktree/dev-dashboard.sh)
- [scripts/worktree/dev-storefront.sh](scripts/worktree/dev-storefront.sh)
- [scripts/worktree/dev.sh](scripts/worktree/dev.sh)
- [scripts/worktree/e2e.sh](scripts/worktree/e2e.sh)
- [scripts/worktree/lib.sh](scripts/worktree/lib.sh)
- [scripts/worktree/make-template.sh](scripts/worktree/make-template.sh)
- [scripts/worktree/setup.sh](scripts/worktree/setup.sh)
- [scripts/worktree/teardown.sh](scripts/worktree/teardown.sh)
- [spree/AGENTS.md](spree/AGENTS.md)

</details>



This document outlines the local development environment setup for Spree Commerce. It details the automated setup scripts, edge mode container orchestration, pnpm workspace management, the local gem sandbox, storefront development tooling, and multi-branch git worktree scripts.

## 1. Monorepo Structure and Workspace Scripts

Spree is structured as a monorepo combining Ruby engines, TypeScript packages, and documentation [docs/developer/contributing/developing-spree.mdx:22-29] [.github/CONTRIBUTING.md:58-65]. The repository workspace uses `pnpm` workspaces and Turborepo to orchestrate builds, tests, and development servers across packages.

- **`spree/`**: Ruby engines and provider gems (`spree_core`, `spree_api`, `spree_dashboard`, `spree_emails`, `spree_opentelemetry`, and `spree/providers/*`) [docs/developer/contributing/developing-spree.mdx:26-26] [.github/CONTRIBUTING.md:62-62].
- **`packages/`**: TypeScript packages including `@spree/sdk`, `@spree/admin-sdk`, `@spree/cli`, and the React admin dashboard [docs/developer/contributing/developing-spree.mdx:27-27] [.github/CONTRIBUTING.md:63-63].
- **`server/`**: A Rails application instantiated from `spree-starter` that mounts local Spree gems during development [docs/developer/contributing/developing-spree.mdx:28-29] [.github/CONTRIBUTING.md:64-64].

Sources: [docs/developer/contributing/developing-spree.mdx:22-29] [.github/CONTRIBUTING.md:58-65]

---

## 2. Server Setup and Edge Mode (`server-setup.sh` & Edge Docker Compose)

The environment bootstrap is automated via `scripts/server-setup.sh` [docs/developer/contributing/developing-spree.mdx:39-39] [.github/CONTRIBUTING.md:75-75]. When executing `pnpm server:setup`, the script clones the `spree-starter` repository into `./server/`, configures environment variables, and links local gem paths.

For edge development, Spree uses an edge Docker Compose configuration (`scripts/docker-compose.edge.yml`) that overrides the standard container definitions to bind-mount the local `spree/` Ruby gems directly into the Rails `web` container.

### Diagram: Sandbox Architecture & Code Entities
```mermaid
graph TD
    Title["Sandbox Architecture & Code Entities"]
    subgraph Host["Host Machine"]
        Script["scripts/server-setup.sh"]
        Compose["scripts/docker-compose.edge.yml"]
        Gems["spree/ (Ruby Engines)"]
    end
    subgraph Container["Docker Sandbox Container"]
        Server["server/ (Rails Application)"]
        Gemfile["Gemfile (Bundle path)"]
    end
    Script -->|Clones Starter| Server
    Compose -->|Bind-mounts Spree Gems| Server
    Gems -->|Mounted at /spree| Gemfile
```
Sources: [docs/developer/contributing/developing-spree.mdx:32-40] [.github/CONTRIBUTING.md:75-75] [scripts/server-setup.sh:1-1] [scripts/docker-compose.edge.yml:1-1]

---

## 3. The `spree/` Gem Sandbox & Day-to-Day Operations

After initial setup, backend operations are controlled through workspace scripts that invoke Docker compose or CLI tasks. Changes made to Ruby files inside `spree/*` are immediately available without restarting the container due to bind-mounting and Rails class reloading [docs/developer/contributing/developing-spree.mdx:80-80] [.github/CONTRIBUTING.md:133-133].

| Workspace Command | Action | Implementation / Target |
| :--- | :--- | :--- |
| `pnpm server:dev` | Boot stack in foreground | Streams web and worker logs [docs/developer/contributing/developing-spree.mdx:54-54] [.github/CONTRIBUTING.md:106-106] |
| `pnpm server:stop` | Teardown containers | Stops services while preserving volumes [docs/developer/contributing/developing-spree.mdx:55-55] [.github/CONTRIBUTING.md:107-107] |
| `pnpm server:console` | Open Rails console | Executes `bin/rails console` inside `web` container [docs/developer/contributing/developing-spree.mdx:58-58] [.github/CONTRIBUTING.md:111-111] |
| `pnpm server:seed` | Re-run seeds | Executes database seed tasks [docs/developer/contributing/developing-spree.mdx:59-59] [.github/CONTRIBUTING.md:112-112] |

### Diagram: Backend Execution Data Flow
```mermaid
graph LR
    Title["Backend Execution Data Flow"]
    CLI["packages/cli/src/commands/init.ts"] -->|Runs Docker Compose| Compose["scripts/docker-compose.edge.yml"]
    Compose -->|Spawns Web & Worker| Rails["server/ (Rails Engine Loader)"]
    Rails -->|Executes Migrations/Seeds| DB[(PostgreSQL)]
    Upgrade["packages/cli/src/commands/upgrade.ts"] -->|Triggers Rake Tasks| Rails
```
Sources: [docs/developer/contributing/developing-spree.mdx:49-61] [.github/CONTRIBUTING.md:101-114] [packages/cli/src/commands/init.ts:61-125] [packages/cli/src/commands/upgrade.ts:76-108]

---

## 4. Frontend & Storefront Development (`storefront-dev.sh`)

Frontend development apps (React admin dashboard, seller panel, and Next.js storefront) run as independent development servers outside the Docker container, communicating with the local Rails backend via proxy configuration [docs/developer/contributing/developing-spree.mdx:41-41] [.github/CONTRIBUTING.md:77-85].

The `scripts/storefront-dev.sh` script automates bootstrapping and running the Next.js storefront alongside local workspace packages.

| Command | Port / Target | Description |
| :--- | :--- | :--- |
| `pnpm dashboard:dev` | `http://localhost:5173` | React admin dashboard [docs/developer/contributing/developing-spree.mdx:41-41] [.github/CONTRIBUTING.md:80-80] |
| `pnpm seller:dev` | `http://localhost:5174` | Marketplace seller panel [.github/CONTRIBUTING.md:81-81] |
| `pnpm storefront:dev` | `http://localhost:3001` | Next.js storefront [.github/CONTRIBUTING.md:82-82] |

Sources: [.github/CONTRIBUTING.md:77-85] [scripts/storefront-dev.sh:1-1]

---

## 5. Git Worktree Automation (`scripts/worktree/`)

To support concurrent work on multiple feature branches or release lines without sharing state or repeatedly running full installs, Spree provides worktree management scripts under `scripts/worktree/`.

- **`scripts/worktree/setup.sh`**: Initializes isolated git worktrees with symlinked node modules, pre-configured `.env` files, and separate database container namespaces.
- **`scripts/worktree/lib.sh`**: Provides shared shell utility functions for path resolution, port allocation, and cleanup tasks across worktrees.

Sources: [scripts/worktree/setup.sh:1-1] [scripts/worktree/lib.sh:1-1]

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [docs/api-reference/admin-api/authentication.mdx](docs/api-reference/admin-api/authentication.mdx)
- [docs/api-reference/admin-api/errors.mdx](docs/api-reference/admin-api/errors.mdx)
- [docs/api-reference/admin-api/introduction.mdx](docs/api-reference/admin-api/introduction.mdx)
- [docs/developer/cli/admin-api.mdx](docs/developer/cli/admin-api.mdx)
- [docs/plans/5.5-admin-api-cli.md](docs/plans/5.5-admin-api-cli.md)
- [packages/cli/scripts/bundle-spec.mjs](packages/cli/scripts/bundle-spec.mjs)
- [packages/cli/scripts/generate-endpoints-doc.mjs](packages/cli/scripts/generate-endpoints-doc.mjs)
- [packages/cli/src/api/body.ts](packages/cli/src/api/body.ts)
- [packages/cli/src/api/output.ts](packages/cli/src/api/output.ts)
- [packages/cli/src/api/params.ts](packages/cli/src/api/params.ts)
- [packages/cli/src/api/ping.ts](packages/cli/src/api/ping.ts)
- [packages/cli/src/api/spec.ts](packages/cli/src/api/spec.ts)
- [packages/cli/src/commands/api.ts](packages/cli/src/commands/api.ts)
- [packages/cli/src/commands/auth.ts](packages/cli/src/commands/auth.ts)
- [packages/cli/src/commands/completion.ts](packages/cli/src/commands/completion.ts)
- [packages/cli/src/config.ts](packages/cli/src/config.ts)
- [packages/cli/tests/api-params.test.ts](packages/cli/tests/api-params.test.ts)
- [packages/cli/tests/completion.test.ts](packages/cli/tests/completion.test.ts)
- [packages/cli/tests/ping.test.ts](packages/cli/tests/ping.test.ts)
- [packages/dashboard-core/src/products/variant-edit-sheet.tsx](packages/dashboard-core/src/products/variant-edit-sheet.tsx)
- [packages/dashboard/e2e/channels-settings.spec.ts](packages/dashboard/e2e/channels-settings.spec.ts)
- [packages/dashboard/e2e/commission-rates.spec.ts](packages/dashboard/e2e/commission-rates.spec.ts)
- [packages/dashboard/e2e/customers-list.spec.ts](packages/dashboard/e2e/customers-list.spec.ts)
- [packages/dashboard/e2e/delivery-settings.spec.ts](packages/dashboard/e2e/delivery-settings.spec.ts)
- [packages/dashboard/e2e/global-setup.ts](packages/dashboard/e2e/global-setup.ts)
- [packages/dashboard/e2e/global-teardown.ts](packages/dashboard/e2e/global-teardown.ts)
- [packages/dashboard/e2e/helpers.ts](packages/dashboard/e2e/helpers.ts)
- [packages/dashboard/e2e/imports.spec.ts](packages/dashboard/e2e/imports.spec.ts)
- [packages/dashboard/e2e/integrations.spec.ts](packages/dashboard/e2e/integrations.spec.ts)
- [packages/dashboard/e2e/list-filters.spec.ts](packages/dashboard/e2e/list-filters.spec.ts)
- [packages/dashboard/e2e/media-library.spec.ts](packages/dashboard/e2e/media-library.spec.ts)
- [packages/dashboard/e2e/option-types.spec.ts](packages/dashboard/e2e/option-types.spec.ts)
- [packages/dashboard/e2e/orders-list.spec.ts](packages/dashboard/e2e/orders-list.spec.ts)
- [packages/dashboard/e2e/orders.spec.ts](packages/dashboard/e2e/orders.spec.ts)
- [packages/dashboard/e2e/paths.ts](packages/dashboard/e2e/paths.ts)
- [packages/dashboard/e2e/products-edit-media-variants.spec.ts](packages/dashboard/e2e/products-edit-media-variants.spec.ts)
- [packages/dashboard/e2e/products-list.spec.ts](packages/dashboard/e2e/products-list.spec.ts)
- [packages/dashboard/e2e/promotions.spec.ts](packages/dashboard/e2e/promotions.spec.ts)
- [packages/dashboard/e2e/seller-requirements.spec.ts](packages/dashboard/e2e/seller-requirements.spec.ts)
- [packages/dashboard/src/components/spree/shipping/delivery-method-sheet.tsx](packages/dashboard/src/components/spree/shipping/delivery-method-sheet.tsx)
- [packages/dashboard/src/hooks/use-imports.ts](packages/dashboard/src/hooks/use-imports.ts)
- [packages/dashboard/src/hooks/use-product-media.test.ts](packages/dashboard/src/hooks/use-product-media.test.ts)
- [packages/dashboard/src/hooks/use-product-media.ts](packages/dashboard/src/hooks/use-product-media.ts)
- [packages/dashboard/src/lib/import-types.test.ts](packages/dashboard/src/lib/import-types.test.ts)
- [packages/dashboard/src/lib/import-types.ts](packages/dashboard/src/lib/import-types.ts)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/channels.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/channels.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/delivery-profiles/$profileId/index.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/delivery-profiles/$profileId/index.tsx)
- [packages/dashboard/src/routes/_authenticated/$storeId/settings/seller-requirements.tsx](packages/dashboard/src/routes/_authenticated/$storeId/settings/seller-requirements.tsx)
- [packages/dashboard/src/schemas/channel.ts](packages/dashboard/src/schemas/channel.ts)
- [packages/dashboard/src/tables/channels.tsx](packages/dashboard/src/tables/channels.tsx)
- [packages/dashboard/src/tables/imports.tsx](packages/dashboard/src/tables/imports.tsx)
- [packages/sdk/src/zod/generated/Channel.ts](packages/sdk/src/zod/generated/Channel.ts)
- [spree/Rakefile](spree/Rakefile)
- [spree/api/app/controllers/spree/api/v3/admin/channels_controller.rb](spree/api/app/controllers/spree/api/v3/admin/channels_controller.rb)
- [spree/api/spec/controllers/spree/api/v3/admin/channels_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/admin/channels_controller_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/channels_spec.rb](spree/api/spec/integration/spree/api/v3/admin/channels_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/email_templates_spec.rb](spree/api/spec/integration/spree/api/v3/admin/email_templates_spec.rb)
- [spree/api/spec/spec_helper.rb](spree/api/spec/spec_helper.rb)
- [spree/api/spec/support/code_samples_helper.rb](spree/api/spec/support/code_samples_helper.rb)
- [spree/common_spree_dependencies.rb](spree/common_spree_dependencies.rb)
- [spree/core/app/services/spree/sample_data/loader.rb](spree/core/app/services/spree/sample_data/loader.rb)
- [spree/core/db/sample_data/digital_products.rb](spree/core/db/sample_data/digital_products.rb)
- [spree/core/db/sample_data/orders.rb](spree/core/db/sample_data/orders.rb)
- [spree/core/db/sample_data/products.csv](spree/core/db/sample_data/products.csv)
- [spree/core/db/sample_data/wholesale.rb](spree/core/db/sample_data/wholesale.rb)
- [spree/core/lib/generators/spree/dummy/templates/rails/database.yml](spree/core/lib/generators/spree/dummy/templates/rails/database.yml)
- [spree/core/lib/spree/testing_support/editable_email_templates.rb](spree/core/lib/spree/testing_support/editable_email_templates.rb)
- [spree/core/lib/spree/testing_support/factories/payment_factory.rb](spree/core/lib/spree/testing_support/factories/payment_factory.rb)
- [spree/core/spec/lib/tasks/cli_spec.rb](spree/core/spec/lib/tasks/cli_spec.rb)
- [spree/core/spec/models/spree/order/adjustments_spec.rb](spree/core/spec/models/spree/order/adjustments_spec.rb)
- [spree/core/spec/services/spree/sample_data/loader_spec.rb](spree/core/spec/services/spree/sample_data/loader_spec.rb)
- [spree/core/spec/spec_helper.rb](spree/core/spec/spec_helper.rb)
- [spree/dashboard/spec/spec_helper.rb](spree/dashboard/spec/spec_helper.rb)
- [spree/dashboard/spree_dashboard.gemspec](spree/dashboard/spree_dashboard.gemspec)
- [spree/emails/app/services/spree/emails/samples/base.rb](spree/emails/app/services/spree/emails/samples/base.rb)
- [spree/emails/spec/services/spree/emails/samples_spec.rb](spree/emails/spec/services/spree/emails/samples_spec.rb)
- [spree/emails/spec/spec_helper.rb](spree/emails/spec/spec_helper.rb)
- [spree/mcp/README.md](spree/mcp/README.md)
- [spree/mcp/spec/spec_helper.rb](spree/mcp/spec/spec_helper.rb)
- [spree/opentelemetry/spec/spec_helper.rb](spree/opentelemetry/spec/spec_helper.rb)
- [spree/providers/easypost/spec/spec_helper.rb](spree/providers/easypost/spec/spec_helper.rb)
- [spree/providers/meilisearch/spec/spec_helper.rb](spree/providers/meilisearch/spec/spec_helper.rb)

</details>



This page documents the testing infrastructure and practices across the Spree e-commerce platform. It covers RSpec suites per engine (`spec_helper`, testing support factories, and shared examples), API integration and code-sample request specs, Vitest unit tests for TypeScript packages, and Playwright end-to-end (e2e) tests for the admin dashboard.

Sources: [.github/workflows/tests.yml:1-21](), [spree/core/spec/spec_helper.rb:1-11]()

---

## 1. Ruby Testing Infrastructure & RSpec Suites

Ruby engines (`spree_core`, `spree_api`, `spree_emails`, `spree_dashboard`, `spree_mcp`, etc.) are tested using **RSpec**, **FactoryBot**, and **Capybara**. Shared dependencies across all component engines are centralized in `spree/common_spree_dependencies.rb` [spree/common_spree_dependencies.rb:1-3](), which specifies pinned versions for `rails`, `factory_bot_rails`, `rspec-rails`, `rswag-specs`, and `simplecov` [spree/common_spree_dependencies.rb:7-39]().

### Spec Helper Configuration
Each engine defines its own `spec_helper.rb` (e.g., `spree/core/spec/spec_helper.rb`) which loads the Rails dummy application environment, configures RSpec settings, and hooks into `SimpleCov` for code coverage sharding [spree/core/spec/spec_helper.rb:1-37](). 

Key configurations in `Spree::Core`'s spec helper include:
*   **Database Transactions:** `config.use_transactional_fixtures = true` ensures each example runs inside a rolling transaction [spree/core/spec/spec_helper.rb:83]() unless explicitly overridden.
*   **Event Handling:** Events are disabled globally (`Spree::Events.disable!`) [spree/core/spec/spec_helper.rb:85-86]() prior to the suite and can be selectively re-enabled via the `events: true` metadata tag [spree/core/spec/spec_helper.rb:91-96]().
*   **Preference and Context Resets:** `reset_spree_preferences` and `Spree::Current.reset` run before every example to prevent test pollution [spree/core/spec/spec_helper.rb:98-101]().

```mermaid
graph TD
    subgraph "RubyTestingStack"
        A["RSpecRunner"] --> B["spree/core/spec/spec_helper.rb"]
        B --> C["Spree::CommonSpreeDependencies"]
        B --> D["FactoryBot::Syntax::Methods"]
        B --> E["SimpleCov CoberturaFormatter"]
        F["Spree::SampleData::Loader"] --> G["ActiveRecord::Base Database"]
    end
```

Sources: [spree/common_spree_dependencies.rb:1-50](), [spree/core/spec/spec_helper.rb:1-110](), [spree/core/app/services/spree/sample_data/loader.rb:1-15]()

---

## 2. API Integration and Code-Sample Specs

Spree uses `rswag-specs` to test API endpoints via request specs and automatically generate OpenAPI definitions (e.g., `api-reference/admin.yaml`). These request specs serve a dual purpose: verifying controller behavior and minting SDK code examples.

### Request Spec Structure
API request specs (such as `Spree::Api::V3::Admin::EmailTemplatesController`) include authentication contexts, schema definitions, and parameter definitions.

```mermaid
sequenceDiagram
    participant RSpec as RSpecRequestSpec
    participant API as Spree::Api::V3::Admin::EmailTemplatesController
    participant DB as ActiveRecord Database
    RSpec->>API: GET /api/v3/admin/email_templates (Bearer JWT / x-spree-api-key)
    API->>DB: Query Spree::EmailTemplate records
    DB-->>API: Email templates collection
    API-->>RSpec: 200 OK (JSON Response matching OpenAPI Schema)
    RSpec->>Rswag: Capture Response for Swagger Documentation
```

Sources: [spree/api/spec/integration/spree/api/v3/admin/email_templates_spec.rb:1-65]()

---

## 3. TypeScript Package Unit Tests (Vitest)

TypeScript and JavaScript packages under `packages/` (such as `@spree/sdk`, `@spree/admin-sdk`, and `@spree/seller-sdk`) are tested using **Vitest**. 

*   **Mock Service Worker (MSW):** Unit tests intercept network calls to validate HTTP request formatting, payload serialization, and error translation without relying on a live Rails server.
*   **Schema Validation:** Response objects are validated against generated Zod schemas to ensure type correctness across API boundaries.

Sources: [.github/workflows/packages.yml:1-52]()

---

## 4. Playwright End-to-End (E2E) Tests for the Dashboard

The React admin dashboard (`packages/dashboard`) uses **Playwright** for end-to-end testing. These tests run against a live running Rails backend instance initialized with dedicated E2E fixtures.

### Global Setup and Fixtures
Before running the spec suite, `global-setup.ts` provisions a dedicated SQLite test database (`spree_test_e2e.sqlite3`), runs schema migrations, executes `Spree::Seeds::All.call`, and seeds specific test entities (promotions, delivery profiles, catalog picker products, and bulk products) [packages/dashboard/e2e/global-setup.ts:1-102]().

```mermaid
graph TD
    subgraph "PlaywrightE2EEnvironment"
        A["global-setup.ts"] --> B["rails s (Test Environment)"]
        B --> C["spree_test_e2e.sqlite3"]
        C --> D["Spree::Seeds::All.call"]
        D --> E["helpers.ts (Seed Fixtures & API Helpers)"]
        E --> F["delivery-settings.spec.ts"]
        E --> G["promotions.spec.ts"]
        E --> H["imports.spec.ts"]
    end
```

### Key Playwright Test Suites
*   **CSV Imports (`imports.spec.ts`):** Tests the end-to-end import wizard: file upload, delimiter configuration (`csvFile`), column mapping, progress polling, failed row pagination, and error retries [packages/dashboard/e2e/imports.spec.ts:1-157]().
*   **Delivery Settings (`delivery-settings.spec.ts`):** Validates the creation of delivery profiles, delivery zones with region filters, and delivery methods configured with flat-rate calculators [packages/dashboard/e2e/delivery-settings.spec.ts:1-152]().
*   **Promotions (`promotions.spec.ts`):** Exercises automatic and coupon-based promotions, rule/action pickers, and tiered percent whole-order adjustments [packages/dashboard/e2e/promotions.spec.ts:1-178]().

Sources: [packages/dashboard/e2e/helpers.ts:1-168](), [packages/dashboard/e2e/global-setup.ts:1-120](), [packages/dashboard/e2e/imports.spec.ts:1-157](), [packages/dashboard/e2e/delivery-settings.spec.ts:1-152](), [packages/dashboard/e2e/promotions.spec.ts:1-178]()

---

## 5. Continuous Integration (CI/CD) and Sharding

Spree uses GitHub Actions (`.github/workflows/tests.yml`) to execute tests across multiple database adapters and execution shards.

*   **Database Matrix:** Jobs run against **PostgreSQL 16** and **MySQL** [.github/workflows/tests.yml:22-119]().
*   **Parallel Sharding:** The `core` RSpec suite is split across runtime-weighted shards running multiple parallel processes to optimize pipeline duration [.github/workflows/tests.yml:120-135]().
*   **Coverage Reporting:** SimpleCov collects Cobertura-formatted reports partitioned by shard and process environment variables (`CI_SHARD`, `TEST_ENV_NUMBER`), merging them into consolidated metrics [spree/core/spec/spec_helper.rb:1-37](), [.github/workflows/tests.yml:180-188]().

Sources: [.github/workflows/tests.yml:1-191](), [spree/core/spec/spec_helper.rb:1-37]()

---

# Page: CI/CD, Releases and Changelogs

# CI/CD, Releases and Changelogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CLA.md](.github/CLA.md)
- [.github/signatures/version1/cla.json](.github/signatures/version1/cla.json)
- [.github/workflows/docs-package.yml](.github/workflows/docs-package.yml)
- [.github/workflows/packages.yml](.github/workflows/packages.yml)
- [.github/workflows/security-audit.yml](.github/workflows/security-audit.yml)
- [.gitignore](.gitignore)
- [.node-version](.node-version)
- [.npmrc](.npmrc)
- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [package.json](package.json)
- [packages/admin-sdk/CHANGELOG.md](packages/admin-sdk/CHANGELOG.md)
- [packages/admin-sdk/package.json](packages/admin-sdk/package.json)
- [packages/cli/CHANGELOG.md](packages/cli/CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/create-spree-app/CHANGELOG.md](packages/create-spree-app/CHANGELOG.md)
- [packages/create-spree-app/package.json](packages/create-spree-app/package.json)
- [packages/dashboard-core/CHANGELOG.md](packages/dashboard-core/CHANGELOG.md)
- [packages/dashboard-core/package.json](packages/dashboard-core/package.json)
- [packages/dashboard-ui/CHANGELOG.md](packages/dashboard-ui/CHANGELOG.md)
- [packages/dashboard-ui/package.json](packages/dashboard-ui/package.json)
- [packages/dashboard/CHANGELOG.md](packages/dashboard/CHANGELOG.md)
- [packages/dashboard/package.json](packages/dashboard/package.json)
- [packages/sdk/CHANGELOG.md](packages/sdk/CHANGELOG.md)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/seller-dashboard/CHANGELOG.md](packages/seller-dashboard/CHANGELOG.md)
- [packages/seller-dashboard/package.json](packages/seller-dashboard/package.json)
- [packages/seller-sdk/CHANGELOG.md](packages/seller-sdk/CHANGELOG.md)
- [packages/seller-sdk/package.json](packages/seller-sdk/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [spree/core/lib/spree/core/version.rb](spree/core/lib/spree/core/version.rb)

</details>



## Purpose and Scope

This document details the Continuous Integration and Continuous Deployment (CI/CD) pipelines, package versioning strategies, changelog management, and contributor agreements for the Spree Commerce repository. It covers GitHub Actions workflows (such as package checks, documentation builds, and security audits), the changesets-based versioning system for `@spree/*` TypeScript packages, Ruby gem version files, the `CHANGELOG.md` structure, and the automated Contributor License Agreement (CLA) process.

---

## GitHub Actions Workflows

Spree utilizes GitHub Actions to automate continuous integration, code verification, security scanning, and artifact publishing. Workflows are located in `.github/workflows/`.

### 1. Packages Workflow (`packages.yml`)
The packages workflow triggers on pushes and pull requests affecting the `packages/` directory, core API files, lockfiles, and workspace configurations [.github/workflows/packages.yml:1-39](). 
* **Typecheck, Test & Build (`check`)**: Runs on `ubuntu-latest`, sets up Node.js 22, caches Turbo artifacts [.github/workflows/packages.yml:48-72](), enforces frozen lockfile dependencies, verifies catalog dependency ranges (`node scripts/check-dependency-ranges.mjs`) [.github/workflows/packages.yml:73-79](), checks for duplicate packages via `pnpm dedupe --check` [.github/workflows/packages.yml:80-83](), and validates that generated Zod schemas, SDK filter types, request parameter types, and code lists are synchronized [.github/workflows/packages.yml:87-128](). Finally, it executes `pnpm turbo lint typecheck test build` [.github/workflows/packages.yml:130-131]().
* **Scaffolded App Check (`scaffolded-app`)**: Packs `@spree/*` workspace packages into temporary tarballs and simulates `create-spree-app` generation to ensure that consumer-facing apps build and typecheck cleanly outside the workspace symlink environment [.github/workflows/packages.yml:138-181]().

### 2. Additional Workflows
* **Security Audit (`security-audit.yml`)**: Scans dependencies and codebase for known vulnerabilities and audit failures.
* **Documentation Package (`docs-package.yml`)**: Validates and builds documentation packages and Mintlify configurations.

**Workflow Execution Flow Diagram:**

```mermaid
graph TD
    subgraph "Trigger Event"
        Push["Push / Pull Request"]:::code -->|Paths filter| WF[".github/workflows/packages.yml"]:::file
    end

    subgraph "Job: check"
        WF --> Checkout["actions/checkout"]:::code
        Checkout --> Setup["pnpm/action-setup & setup-node"]:::code
        Setup --> Install["pnpm install --frozen-lockfile"]:::code
        Install --> Validate["Verify Zod & SDK Typings"]:::code
        Validate --> Turbo["pnpm turbo lint typecheck test build"]:::code
    end

    subgraph "Job: scaffolded-app"
        WF --> Pack["pnpm pack packages/*"]:::code
        Pack --> Scaffold["Create Test Project"]:::code
        Scaffold --> AppBuild["Build & Lint Scaffolded App"]:::code
    end

    classDef code font-family:monospace,font-style:italic
    classDef file font-family:monospace
```
Sources: [.github/workflows/packages.yml:1-181]()

---

## Versioning Strategy and Package Layout

Spree maintains a multi-language release topology: Ruby gems on the backend and TypeScript packages in the monorepo.

### Ruby Backend Version
The canonical version for the Ruby backend is defined as a frozen string constant in the `Spree` module [spree/core/lib/spree/core/version.rb:1-7]().

```ruby
module Spree
  VERSION = '6.0.0'.freeze

  def self.version
    VERSION
  end
end
```

### TypeScript Packages and Changesets
TypeScript packages under `packages/` (such as `@spree/cli`, `@spree/sdk`, `@spree/dashboard`, etc.) utilize `@changesets/cli` for versioning and changelog generation.
* **Changeset Execution**: Root and package scripts expose changeset tools [package.json:46-48](), [packages/cli/package.json:24-26]().
* **Versioning Script**: `node scripts/version-packages.mjs` orchestrates version bumps across monorepo consumers and dependencies [package.json:47-48]().

**Entity Association Diagram:**

```mermaid
graph TD
    subgraph "Ruby Backend"
        RV["Spree::VERSION"]:::code
        RV_FILE["spree/core/lib/spree/core/version.rb"]:::file
    end

    subgraph "TypeScript Monorepo"
        TS_PKG["package.json version fields"]:::code
        CS["Changesets Config & CLI"]:::code
        CLI_PKG["packages/cli/package.json"]:::file
    end

    RV_FILE --> RV
    CLI_PKG --> TS_PKG
    CS --> TS_PKG

    classDef code font-family:monospace,font-style:italic
    classDef file font-family:monospace
```
Sources: [spree/core/lib/spree/core/version.rb:1-7](), [packages/cli/package.json:1-43](), [package.json:1-49]()

---

## CHANGELOG and Release Tracking

* **Root Changelog**: The main `CHANGELOG.md` in the repository root redirects contributors and users to the GitHub Releases tab for structured historical records [CHANGELOG.md:1-3]().
* **Package Changelogs**: Individual packages (e.g., `@spree/sdk`, `@spree/cli`, `@spree/dashboard`) maintain local changelogs managed via Changesets (`packages/*/CHANGELOG.md`).

Sources: [CHANGELOG.md:1-3](), [packages/sdk/CHANGELOG.md](), [packages/cli/CHANGELOG.md]()

---

## Contributor License Agreement (CLA) Process

To contribute code to Spree Commerce, developers must sign a Contributor License Agreement (CLA) with Vendo Connect Inc [.github/CLA.md:3-7]().

### CLA Workflow and Verification
1. **Pull Request Opening**: The CLA bot workflow intercepts pull requests and verifies signature status.
2. **Comment Signing**: Contributors sign the agreement by posting the required confirmation comment on the pull request.
3. **JSON Signature Record**: Verified signatures are automatically appended to `.github/signatures/version1/cla.json`, recording the contributor's GitHub username, user ID, comment ID, timestamp, repository ID, and pull request number [.github/signatures/version1/cla.json:1-10]().

**CLA Data Flow Diagram:**

```mermaid
graph LR
    PR["Pull Request Created"]:::code --> Check["CLA GitHub Workflow"]:::file
    Check --> Read["Read .github/signatures/version1/cla.json"]:::file
    Read -- "Signed?" --> Decision{Yes / No}
    Decision -- "No" --> Prompt["Request Contributor Comment"]:::code
    Prompt --> Sign["Comment: I have read the CLA..."]:::code
    Sign --> Append["Update cla.json & Pass CI"]:::code
    Decision -- "Yes" --> Pass["Pass CI Check"]:::code

    classDef code font-family:monospace,font-style:italic
    classDef file font-family:monospace
```
Sources: [.github/CLA.md:1-12](), [.github/signatures/version1/cla.json:1-10]()

---

# Page: Upgrading to Spree 6.0

# Upgrading to Spree 6.0

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/docker-network-pool-hint.md](.changeset/docker-network-pool-hint.md)
- [.changeset/mailpit-port-hint.md](.changeset/mailpit-port-hint.md)
- [docs/developer/upgrades/5.6-to-6.0.mdx](docs/developer/upgrades/5.6-to-6.0.mdx)
- [docs/plans/6.0-admin-spa.md](docs/plans/6.0-admin-spa.md)
- [docs/plans/6.0-channels-catalogs-b2b.md](docs/plans/6.0-channels-catalogs-b2b.md)
- [docs/plans/6.0-remove-master-variant.md](docs/plans/6.0-remove-master-variant.md)
- [docs/plans/6.0-replace-taxons-with-categories.md](docs/plans/6.0-replace-taxons-with-categories.md)
- [packages/cli/src/commands/api-key.ts](packages/cli/src/commands/api-key.ts)
- [packages/cli/src/commands/build.ts](packages/cli/src/commands/build.ts)
- [packages/cli/src/commands/bundle.ts](packages/cli/src/commands/bundle.ts)
- [packages/cli/src/commands/console.ts](packages/cli/src/commands/console.ts)
- [packages/cli/src/commands/db.ts](packages/cli/src/commands/db.ts)
- [packages/cli/src/commands/eject.ts](packages/cli/src/commands/eject.ts)
- [packages/cli/src/commands/generate.ts](packages/cli/src/commands/generate.ts)
- [packages/cli/src/commands/migrate.ts](packages/cli/src/commands/migrate.ts)
- [packages/cli/src/commands/rails.ts](packages/cli/src/commands/rails.ts)
- [packages/cli/src/commands/rake.ts](packages/cli/src/commands/rake.ts)
- [packages/cli/src/commands/routes.ts](packages/cli/src/commands/routes.ts)
- [packages/cli/src/commands/sample-data.ts](packages/cli/src/commands/sample-data.ts)
- [packages/cli/src/commands/seed.ts](packages/cli/src/commands/seed.ts)
- [packages/cli/src/commands/task.ts](packages/cli/src/commands/task.ts)
- [packages/cli/src/commands/user.ts](packages/cli/src/commands/user.ts)
- [packages/cli/src/docker.ts](packages/cli/src/docker.ts)
- [packages/cli/tests/db.test.ts](packages/cli/tests/db.test.ts)
- [packages/cli/tests/docker.test.ts](packages/cli/tests/docker.test.ts)
- [packages/cli/tests/eject.test.ts](packages/cli/tests/eject.test.ts)
- [packages/cli/tests/migrate.test.ts](packages/cli/tests/migrate.test.ts)
- [spree/core/app/models/spree/fulfillment_item.rb](spree/core/app/models/spree/fulfillment_item.rb)
- [spree/core/db/migrate/20260630000001_add_default_variant_id_to_spree_products.rb](spree/core/db/migrate/20260630000001_add_default_variant_id_to_spree_products.rb)
- [spree/core/lib/spree/upgrades/5_6_to_6_0/manifest.yml](spree/core/lib/spree/upgrades/5_6_to_6_0/manifest.yml)
- [spree/core/lib/tasks/carts_migration.rake](spree/core/lib/tasks/carts_migration.rake)
- [spree/core/lib/tasks/delivery_migration.rake](spree/core/lib/tasks/delivery_migration.rake)
- [spree/core/lib/tasks/migrate_users_to_customers.rake](spree/core/lib/tasks/migrate_users_to_customers.rake)
- [spree/core/lib/tasks/products.rake](spree/core/lib/tasks/products.rake)
- [spree/core/lib/tasks/remove_master_variant.rake](spree/core/lib/tasks/remove_master_variant.rake)
- [spree/core/lib/tasks/typed_adjustments_migration.rake](spree/core/lib/tasks/typed_adjustments_migration.rake)
- [spree/core/lib/tasks/typed_stock_movements_migration.rake](spree/core/lib/tasks/typed_stock_movements_migration.rake)
- [spree/core/spec/lib/tasks/migrate_users_to_customers_spec.rb](spree/core/spec/lib/tasks/migrate_users_to_customers_spec.rb)
- [spree/core/spec/lib/tasks/remove_master_variant_spec.rb](spree/core/spec/lib/tasks/remove_master_variant_spec.rb)
- [spree/core/spec/lib/tasks/six_zero_data_migrations_spec.rb](spree/core/spec/lib/tasks/six_zero_data_migrations_spec.rb)
- [spree/core/spec/models/spree/legacy_encrypted_password_recipe_spec.rb](spree/core/spec/models/spree/legacy_encrypted_password_recipe_spec.rb)
- [spree/core/spec/models/spree/taxon_category_aliases_spec.rb](spree/core/spec/models/spree/taxon_category_aliases_spec.rb)

</details>



This page documents the upgrade process from Spree 5.6 to Spree 6.0. Spree 6.0 requires **Rails 8.1** and introduces major breaking architectural changes, including a manifest-driven upgrade pipeline, a strict separation between shopping carts and completed orders, typed adjustments and stock movements, the retirement of hidden master variants, the migration from Devise users to gem-owned customers, and vocabulary renames across fulfillment and delivery domains [docs/developer/upgrades/5.6-to-6.0.mdx:1-18]().

---

## Headline Architectural Changes

Spree 6.0 represents a complete architectural modernization. The major breaking changes and domain renames include:

- **Cart and Order Split**: `Spree::Cart` owns shopping and checkout [docs/developer/upgrades/5.6-to-6.0.mdx:12](). Completing checkout copies the cart into an immutable `Spree::Order` [docs/developer/upgrades/5.6-to-6.0.mdx:12](). The legacy order state machine is removed [docs/developer/upgrades/5.6-to-6.0.mdx:12]().
- **Server-Side Checkout State Machine Removal**: Checkout steps are advisory front-end metadata; the backend enforces a single hard gate—completion [docs/developer/upgrades/5.6-to-6.0.mdx:13]().
- **Typed Adjustments**: The polymorphic `Spree::Adjustment` is replaced by dedicated typed rows: `Spree::TaxLine`, `Spree::Discount`, and `Spree::Fee` [docs/developer/upgrades/5.6-to-6.0.mdx:14]().
- **Master Variant Removal**: `Spree::Product` now carries a `default_variant_id` foreign key [docs/developer/upgrades/5.6-to-6.0.mdx:15](). Hidden master variants are gone; the default variant is a real variant with its own SKU, pricing, and stock [docs/developer/upgrades/5.6-to-6.0.mdx:15]().
- **Fulfillment and Delivery Rename**: `Spree::Shipment` becomes `Spree::Fulfillment`, `Spree::ShippingMethod` becomes `Spree::DeliveryMethod`, and `Spree::Zone` becomes `Spree::DeliveryZone`, powered by pluggable `FulfillmentProvider` strategies [docs/developer/upgrades/5.6-to-6.0.mdx:16]().
- **Taxons to Categories and Collections**: The overloaded `Spree::Taxon` model is split into hierarchical `Spree::Category` models and rule-driven `Spree::Collection` models [docs/plans/6.0-replace-taxons-with-categories.md:11-16]().
- **Users to Customers**: Devise-based `Spree::User` models are replaced by gem-owned `Spree::Customer` records using `has_secure_password` [spree/core/lib/tasks/migrate_users_to_customers.rake:1-13]().

### Diagram: Commerce Domain Entity Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Cart["Shopping Cart"]
        ImmutableOrder["Completed Order Record"]
        CustomerAccount["Customer Account"]
        CategoryTree["Category Hierarchy"]
    end

    subgraph "CodeEntitySpace"
        SpreeCart["Spree::Cart"]
        SpreeOrder["Spree::Order"]
        SpreeCustomer["Spree::Customer"]
        SpreeCategory["Spree::Category"]
        SpreeCollection["Spree::Collection"]
    end

    Cart --> SpreeCart
    ImmutableOrder --> SpreeOrder
    CustomerAccount --> SpreeCustomer
    CategoryTree --> SpreeCategory
    CategoryTree --> SpreeCollection
```
**Sources:** [docs/developer/upgrades/5.6-to-6.0.mdx:10-18](), [docs/plans/6.0-replace-taxons-with-categories.md:11-16]()

---

## Upgrade Execution & Manifest-Driven Tasks

The upgrade path from 5.6 to 6.0 is structured around a manifest-driven upgrade task runner (`spree:upgrade`), ensuring idempotency and trackable task progress [spree/core/lib/spree/upgrades/5_6_to_6_0/manifest.yml:14-23]().

To perform the upgrade:

```bash
# Using the Spree CLI in Docker
spree upgrade

# Or manually via Rails bundle
bundle update
bundle exec rake spree:install:migrations && bin/rails db:migrate
bundle exec rake spree:upgrade
```

Prior to running `bundle update`, update your Gemfile to replace legacy Rails admin and storefront engines with `spree_dashboard`:

```ruby
# Gemfile
gem 'spree_dashboard'
```
[docs/developer/upgrades/5.6-to-6.0.mdx:43-48]()

### Diagram: Upgrade Pipeline & Maintenance Task Execution
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CliUpgrade["Spree CLI Upgrade Command"]
        DatabaseMigrations["Database Schema Migrations"]
        DataBackfills["Data Backfill Tasks"]
    end

    subgraph "CodeEntitySpace"
        SpreeUpgradeTask["Spree::MaintenanceTask"]
        ManifestYml["Spree::Upgrades::_6_0::Manifest"]
        RakeTasks["Rake::Task['spree:upgrade']"]
    end

    CliUpgrade --> RakeTasks
    DatabaseMigrations --> ManifestYml
    DataBackfills --> SpreeUpgradeTask
    RakeTasks --> ManifestYml
    ManifestYml --> SpreeUpgradeTask
```
**Sources:** [docs/developer/upgrades/5.6-to-6.0.mdx:26-41](), [spree/core/lib/spree/upgrades/5_6_to_6_0/manifest.yml:14-30]()

---

## Step-by-Step Data Backfills

The upgrade runner executes a sequence of idempotent data backfill tasks defined in the upgrade manifest:

1. **Store Preferences as JSON**: Converts YAML preferences to JSON and extracts secrets into `secret_preferences` [docs/developer/upgrades/5.6-to-6.0.mdx:104-106]().
2. **Incomplete Orders to Carts**: Migrates incomplete orders into `Spree::Cart` instances, preserving line items, fulfillments, and payments while deleting hollow order records [docs/developer/upgrades/5.6-to-6.0.mdx:108-114]().
3. **Legacy Adjustments to Typed Rows**: Rebuilds `spree_adjustments` into `Spree::TaxLine`, `Spree::Discount`, and `Spree::Fee` records [docs/developer/upgrades/5.6-to-6.0.mdx:116-122]().
4. **Fulfillment and Delivery Naming**: Rewrites stored class-name strings, renames status flags from `shipped` to `fulfilled`, and converts delivery method visibility [spree/core/spec/lib/tasks/six_zero_data_migrations_spec.rb:71-106]().
5. **Master Variant Removal**: Backfills `spree_products.default_variant_id` and retires hidden master variants [spree/core/lib/spree/upgrades/5_6_to_6_0/manifest.yml:110-119]().
6. **Taxon to Category & Collection Migration**: Separates manual taxons into `Spree::Category` trees and automatic rule-based taxons into `Spree::Collection` records [docs/plans/6.0-replace-taxons-with-categories.md:11-18]().
7. **Users to Customers Migration**: Copies Devise user records into `Spree::Customer`, mapping `encrypted_password` to `password_digest` and re-pointing polymorphic relations (`Spree::User` → `Spree::Customer`) [spree/core/lib/tasks/migrate_users_to_customers.rake:4-13]().

**Sources:** [docs/developer/upgrades/5.6-to-6.0.mdx:83-122](), [spree/core/lib/spree/upgrades/5_6_to_6_0/manifest.yml:30-143](), [spree/core/lib/tasks/migrate_users_to_customers.rake:1-28]()

---

# Page: Documentation Site and Plans

# Documentation Site and Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/reviews-plans.md](.claude/commands/reviews-plans.md)
- [.claude/commands/update-plan.md](.claude/commands/update-plan.md)
- [.claude/settings.local.json](.claude/settings.local.json)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [docs/api-reference/storefront.yaml](docs/api-reference/storefront.yaml)
- [docs/api-reference/tutorials/adyen-integration-guide-for-android.mdx](docs/api-reference/tutorials/adyen-integration-guide-for-android.mdx)
- [docs/api-reference/tutorials/adyen-integration-guide-for-ios.mdx](docs/api-reference/tutorials/adyen-integration-guide-for-ios.mdx)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/developer/agentic/agent-skills.mdx](docs/developer/agentic/agent-skills.mdx)
- [docs/developer/agentic/docs-mcp.mdx](docs/developer/agentic/docs-mcp.mdx)
- [docs/developer/agentic/llm-docs.mdx](docs/developer/agentic/llm-docs.mdx)
- [docs/developer/agentic/overview.mdx](docs/developer/agentic/overview.mdx)
- [docs/developer/cli/quickstart.mdx](docs/developer/cli/quickstart.mdx)
- [docs/developer/contributing/developing-spree.mdx](docs/developer/contributing/developing-spree.mdx)
- [docs/developer/create-spree-app/quickstart.mdx](docs/developer/create-spree-app/quickstart.mdx)
- [docs/developer/getting-started/quickstart.mdx](docs/developer/getting-started/quickstart.mdx)
- [docs/developer/mcp/custom-tools.mdx](docs/developer/mcp/custom-tools.mdx)
- [docs/developer/mcp/overview.mdx](docs/developer/mcp/overview.mdx)
- [docs/developer/mcp/permissions.mdx](docs/developer/mcp/permissions.mdx)
- [docs/developer/mcp/quick-start.mdx](docs/developer/mcp/quick-start.mdx)
- [docs/developer/mcp/tools.mdx](docs/developer/mcp/tools.mdx)
- [docs/developer/sdk/quickstart.mdx](docs/developer/sdk/quickstart.mdx)
- [docs/developer/tutorial/introduction.mdx](docs/developer/tutorial/introduction.mdx)
- [docs/developer/upgrades/quickstart.mdx](docs/developer/upgrades/quickstart.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/plans/6.0-6.1-b2b-payment-terms.md](docs/plans/6.0-6.1-b2b-payment-terms.md)
- [docs/plans/6.0-action-actors.md](docs/plans/6.0-action-actors.md)
- [docs/plans/6.0-b2b-company-self-registration.md](docs/plans/6.0-b2b-company-self-registration.md)
- [docs/plans/6.0-b2b-customer-po-numbers.md](docs/plans/6.0-b2b-customer-po-numbers.md)
- [docs/plans/6.0-b2b-quantity-rules.md](docs/plans/6.0-b2b-quantity-rules.md)
- [docs/plans/6.0-b2b-wholesale-shipping.md](docs/plans/6.0-b2b-wholesale-shipping.md)
- [docs/plans/6.0-draft-order-negotiation-mechanics.md](docs/plans/6.0-draft-order-negotiation-mechanics.md)
- [docs/plans/6.0-inventory-operations.md](docs/plans/6.0-inventory-operations.md)
- [docs/plans/6.0-mcp-server.md](docs/plans/6.0-mcp-server.md)
- [docs/plans/6.0-shipping-labels-and-deliveries.md](docs/plans/6.0-shipping-labels-and-deliveries.md)
- [docs/plans/6.0-telemetry-and-update-check.md](docs/plans/6.0-telemetry-and-update-check.md)
- [docs/plans/6.1-b2b-order-documents.md](docs/plans/6.1-b2b-order-documents.md)
- [docs/plans/6.1-exchange-rates.md](docs/plans/6.1-exchange-rates.md)
- [docs/plans/6.1-marketplace-message-relay.md](docs/plans/6.1-marketplace-message-relay.md)
- [docs/plans/6.1-order-change-substrate.md](docs/plans/6.1-order-change-substrate.md)
- [docs/plans/6.1-order-stages.md](docs/plans/6.1-order-stages.md)
- [docs/plans/6.1-product-market-availability.md](docs/plans/6.1-product-market-availability.md)
- [docs/plans/6.1-vies-vat-validation.md](docs/plans/6.1-vies-vat-validation.md)
- [docs/plans/_template.md](docs/plans/_template.md)
- [docs/plans/decisions.md](docs/plans/decisions.md)
- [docs/style.css](docs/style.css)
- [packages/admin-sdk/src/types/generated/Actor.ts](packages/admin-sdk/src/types/generated/Actor.ts)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/commands/upgrade.ts](packages/cli/src/commands/upgrade.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/tests/upgrade.test.ts](packages/cli/tests/upgrade.test.ts)
- [scripts/docker-compose.edge.yml](scripts/docker-compose.edge.yml)
- [scripts/server-setup.sh](scripts/server-setup.sh)

</details>



## Purpose and Scope

This page documents the technical architecture, layout, generation pipelines, and design-document workflows for Spree Commerce's official documentation platform (`@spree/docs`). Spree hosts its documentation via [Mintlify](https://mintlify.com/), combining human-authored MDX guides, automated OpenAPI specifications, custom React components, and a rigorous plan-driven development workflow (`docs/plans/`). 

Targeting core maintainers and contributors, this guide details how documentation is structured, how API reference files are kept in sync with Rails serializers, and how engineering decisions are codified via architecture plans and decision records.

---

## 1. Mintlify Documentation Layout and Configuration

The documentation site is configured through `docs/docs.json`, which defines navigation tabs, brand themes (`almond` theme with custom colors and Geist typography), global redirects, and metadata [docs/docs.json:1-33](). 

The documentation tree is segmented into distinct domain directories under `docs/`:
- **`developer/`**: Architecture overviews, getting started guides, extension tutorials, custom core concepts, CLI references, and agentic/MCP configurations.
- **`user/`**: Back-office user manuals for merchants, catalog managers, and customer support representatives using the React Admin Dashboard or Seller Panel.
- **`api-reference/`**: Endpoints, parameters, schemas, and request/response examples for Store, Admin, and Seller APIs.
- **`integrations/`**: Guides for third-party service providers (Stripe, Adyen, PayPal, Avalara, EasyPost, Meilisearch).
- **`v5/`**: Archived documentation for Spree 5.x releases, preserved via global redirect mappings and isolated subdirectories to prevent broken inbound links.

```mermaid
graph TD
    subgraph "Natural Language Space: Documentation Source"
        A["docs/docs.json"] --> B["docs/developer/"]
        A --> C["docs/user/"]
        A --> D["docs/api-reference/"]
        A --> E["docs/integrations/"]
        A --> F["docs/v5/ (Archive)"]
    end

    subgraph "Code Entity Space: Mintlify Publishing Engine"
        B --> G["Mintlify Rendering Engine"]
        C --> G
        D --> G
        E --> G
        F --> G
        G --> H["docs.spreecommerce.org"]
    end

    classDef default font-family:monospace;
```

**Sources:** `docs/docs.json:1-120`

---

## 2. OpenAPI Specifications and API Reference Generation

API documentation is driven by OpenAPI 3.0 YAML specifications located in `docs/api-reference/` (e.g., `docs/api-reference/storefront.yaml`) [docs/api-reference/storefront.yaml:1-12](). 

These specifications document the JSON API v3 surfaces (`/api/v3/store`, `/api/v3/admin`, `/api/v3/seller`), defining request payloads, security schemes (such as `bearerAuth`), path parameters, sparse fields parameters, and standard HTTP error responses [docs/api-reference/storefront.yaml:21-39](). 

The SDK generation pipeline and documentation viewer consume these OpenAPI definitions to generate strongly typed TypeScript clients (`@spree/sdk`, `@spree/admin-sdk`, `@spree/seller-sdk`) and interactive API playgrounds.

```mermaid
graph TD
    subgraph "Code Entity Space: API Specifications"
        A["docs/api-reference/storefront.yaml"] --> C["OpenAPI Parser"]
        B["spree_api Serializers & Controllers"] --> C
    end

    subgraph "Output Targets"
        C --> D["TypeScript SDK Generators"]
        C --> E["Mintlify API Playground"]
        C --> F["Postman Collections"]
    end

    classDef default font-family:monospace;
```

**Sources:** `docs/api-reference/storefront.yaml:1-30`

---

## 3. MDX Components, Snippets, and Custom Layouts

Documentation pages use MDX (`.mdx`), allowing authors to embed interactive React components directly into guides. The root page `docs/index.mdx` defines client-side primitives and functional components (such as `Icon`, `Eyebrow`, `SectionTitle`, `Lede`, `Card`, `Steps`, `Pill`, `ConceptLink`, and `CopyBox`) [docs/index.mdx:11-125]().

These UI primitives enable rich landing pages, responsive grid layouts for core concepts, and interactive copy-to-clipboard command blocks without relying on external UI libraries. Global styling rules are injected via `docs/style.css`.

```mermaid
graph TD
    subgraph "Natural Language Space: MDX Sources"
        A["docs/index.mdx"] --> D["MDX Compiler"]
        B["docs/developer/getting-started/quickstart.mdx"] --> D
    end

    subgraph "Code Entity Space: React Primitives"
        C["docs/index.mdx (Exported Components: Card, Steps, CopyBox)"] --> D
        D --> E["Rendered HTML/JS Page"]
    end

    classDef default font-family:monospace;
```

**Sources:** `docs/index.mdx:1-125`, `docs/developer/getting-started/quickstart.mdx:1-24`

---

## 4. The Design Document and Plan Workflow

Before new subsystems or major migrations (such as Spree 6.0 features) are merged into the codebase, core maintainers author structured design documents under `docs/plans/`. 

Each plan file (e.g., `docs/plans/6.0-mcp-server.md`) includes frontmatter and standardized sections:
- **Status & Target**: Current review stage, target release version, and author attribution [docs/plans/6.0-mcp-server.md:1-8]().
- **Dependencies**: Explicit cross-references to prerequisite plans or merged PRs [docs/plans/6.0-mcp-server.md:5]().
- **Summary**: High-level technical overview of the proposed architecture [docs/plans/6.0-mcp-server.md:10-27]().
- **Key Decisions**: Immutable architectural rules and trade-offs agreed upon during design discussions [docs/plans/6.0-mcp-server.md:28-100]().

Architectural amendments and resolution of technical debt are tracked globally in `docs/plans/decisions.md`, which records decision dates, context, chosen implementation paths (`SpreeStripe::PayoutProvider#reverse!`, `Stock::Prioritizer`), and consequences across related plans [docs/plans/decisions.md:1-34]().

```mermaid
graph TD
    subgraph "Natural Language Space: Planning & RFCs"
        A["docs/plans/6.0-mcp-server.md"] --> C["Plan Review & Design Discussion"]
        B["docs/plans/decisions.md"] --> C
    end

    subgraph "Code Entity Space: Implementation & Tracking"
        C --> D["Linear Tracking V-3645"]
        C --> E["GitHub PRs spree/spree#14656"]
        E --> F["Codebase Implementation spree_core/spree_api"]
    end

    classDef default font-family:monospace;
```

**Sources:** `docs/plans/6.0-mcp-server.md:1-100`, `docs/plans/decisions.md:1-34`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/admin.yaml](docs/api-reference/admin.yaml)
- [docs/api-reference/oauth.yml](docs/api-reference/oauth.yml)
- [docs/api-reference/store-api/authentication.mdx](docs/api-reference/store-api/authentication.mdx)
- [docs/api-reference/store-api/monetary-amounts.mdx](docs/api-reference/store-api/monetary-amounts.mdx)
- [docs/api-reference/store.yaml](docs/api-reference/store.yaml)
- [docs/developer/core-concepts/carts.mdx](docs/developer/core-concepts/carts.mdx)
- [docs/developer/upgrades/5.6-to-6.0.mdx](docs/developer/upgrades/5.6-to-6.0.mdx)
- [docs/snippets/store-api/auth-jwt-example.mdx](docs/snippets/store-api/auth-jwt-example.mdx)
- [packages/admin-sdk/src/admin-client.ts](packages/admin-sdk/src/admin-client.ts)
- [packages/admin-sdk/src/params.ts](packages/admin-sdk/src/params.ts)
- [packages/admin-sdk/src/types/generated/index.ts](packages/admin-sdk/src/types/generated/index.ts)
- [packages/admin-sdk/src/types/index.ts](packages/admin-sdk/src/types/index.ts)
- [packages/dashboard/src/locales/ar.json](packages/dashboard/src/locales/ar.json)
- [packages/dashboard/src/locales/de.json](packages/dashboard/src/locales/de.json)
- [packages/dashboard/src/locales/en.json](packages/dashboard/src/locales/en.json)
- [packages/dashboard/src/locales/es.json](packages/dashboard/src/locales/es.json)
- [packages/dashboard/src/locales/fr.json](packages/dashboard/src/locales/fr.json)
- [packages/dashboard/src/locales/pl.json](packages/dashboard/src/locales/pl.json)
- [packages/dashboard/src/locales/zh-CN.json](packages/dashboard/src/locales/zh-CN.json)
- [spree/api/app/controllers/concerns/spree/api/v3/cart_resolvable.rb](spree/api/app/controllers/concerns/spree/api/v3/cart_resolvable.rb)
- [spree/api/app/controllers/spree/api/v3/admin/countries_controller.rb](spree/api/app/controllers/spree/api/v3/admin/countries_controller.rb)
- [spree/api/app/controllers/spree/api/v3/seller/countries_controller.rb](spree/api/app/controllers/spree/api/v3/seller/countries_controller.rb)
- [spree/api/app/controllers/spree/api/v3/store/carts_controller.rb](spree/api/app/controllers/spree/api/v3/store/carts_controller.rb)
- [spree/api/app/serializers/spree/api/v3/base_serializer.rb](spree/api/app/serializers/spree/api/v3/base_serializer.rb)
- [spree/api/config/initializers/pagy.rb](spree/api/config/initializers/pagy.rb)
- [spree/api/config/routes.rb](spree/api/config/routes.rb)
- [spree/api/lib/spree/api/dependencies.rb](spree/api/lib/spree/api/dependencies.rb)
- [spree/api/spec/controllers/spree/api/v3/store/carts_controller_spec.rb](spree/api/spec/controllers/spree/api/v3/store/carts_controller_spec.rb)
- [spree/api/spree_api.gemspec](spree/api/spree_api.gemspec)
- [spree/core/app/models/spree/cart.rb](spree/core/app/models/spree/cart.rb)
- [spree/core/app/models/spree/fulfillment.rb](spree/core/app/models/spree/fulfillment.rb)
- [spree/core/app/models/spree/fulfillment_item.rb](spree/core/app/models/spree/fulfillment_item.rb)
- [spree/core/app/models/spree/oauth_access_grant.rb](spree/core/app/models/spree/oauth_access_grant.rb)
- [spree/core/app/models/spree/oauth_access_token.rb](spree/core/app/models/spree/oauth_access_token.rb)
- [spree/core/app/models/spree/order.rb](spree/core/app/models/spree/order.rb)
- [spree/core/app/models/spree/shipment.rb](spree/core/app/models/spree/shipment.rb)
- [spree/core/app/services/spree/carts/create.rb](spree/core/app/services/spree/carts/create.rb)
- [spree/core/app/services/spree/carts/update.rb](spree/core/app/services/spree/carts/update.rb)
- [spree/core/app/subscribers/spree/seller_onboarding_subscriber.rb](spree/core/app/subscribers/spree/seller_onboarding_subscriber.rb)
- [spree/core/config/locales/en.yml](spree/core/config/locales/en.yml)
- [spree/core/lib/spree/checkout/default_requirements.rb](spree/core/lib/spree/checkout/default_requirements.rb)
- [spree/core/lib/spree/core.rb](spree/core/lib/spree/core.rb)
- [spree/core/lib/spree/core/engine.rb](spree/core/lib/spree/core/engine.rb)
- [spree/core/lib/spree/testing_support/factories/order_factory.rb](spree/core/lib/spree/testing_support/factories/order_factory.rb)
- [spree/core/lib/spree/upgrades/5_6_to_6_0/manifest.yml](spree/core/lib/spree/upgrades/5_6_to_6_0/manifest.yml)
- [spree/core/lib/tasks/carts_migration.rake](spree/core/lib/tasks/carts_migration.rake)
- [spree/core/lib/tasks/delivery_migration.rake](spree/core/lib/tasks/delivery_migration.rake)
- [spree/core/lib/tasks/migrate_users_to_customers.rake](spree/core/lib/tasks/migrate_users_to_customers.rake)
- [spree/core/lib/tasks/products.rake](spree/core/lib/tasks/products.rake)
- [spree/core/lib/tasks/typed_adjustments_migration.rake](spree/core/lib/tasks/typed_adjustments_migration.rake)
- [spree/core/lib/tasks/typed_stock_movements_migration.rake](spree/core/lib/tasks/typed_stock_movements_migration.rake)
- [spree/core/spec/lib/spree/checkout/requirements_spec.rb](spree/core/spec/lib/spree/checkout/requirements_spec.rb)
- [spree/core/spec/lib/spree/core_spec.rb](spree/core/spec/lib/spree/core_spec.rb)
- [spree/core/spec/lib/tasks/migrate_users_to_customers_spec.rb](spree/core/spec/lib/tasks/migrate_users_to_customers_spec.rb)
- [spree/core/spec/lib/tasks/six_zero_data_migrations_spec.rb](spree/core/spec/lib/tasks/six_zero_data_migrations_spec.rb)
- [spree/core/spec/models/spree/cart_spec.rb](spree/core/spec/models/spree/cart_spec.rb)
- [spree/core/spec/models/spree/legacy_encrypted_password_recipe_spec.rb](spree/core/spec/models/spree/legacy_encrypted_password_recipe_spec.rb)
- [spree/core/spec/models/spree/order_spec.rb](spree/core/spec/models/spree/order_spec.rb)
- [spree/core/spec/models/spree/shipment_spec.rb](spree/core/spec/models/spree/shipment_spec.rb)
- [spree/core/spec/services/spree/carts/create_spec.rb](spree/core/spec/services/spree/carts/create_spec.rb)
- [spree/core/spec/services/spree/carts/update_spec.rb](spree/core/spec/services/spree/carts/update_spec.rb)
- [spree/core/spec/workflows/spree/sellers/onboarding_lifecycle_spec.rb](spree/core/spec/workflows/spree/sellers/onboarding_lifecycle_spec.rb)
- [spree/core/spree_core.gemspec](spree/core/spree_core.gemspec)
- [spree/emails/spree_emails.gemspec](spree/emails/spree_emails.gemspec)
- [spree/spree.gemspec](spree/spree.gemspec)

</details>



## Purpose and Scope
This wiki page defines Spree-specific technical terms, domain vocabulary, abbreviations, and architectural concepts across the Ruby backend (`spree_core`, `spree_api`) and TypeScript package ecosystem (`@spree/*`). It serves as a definitive reference for developers working with Spree 6.0 components, APIs, and SDKs.

---

## 1. Commerce Domain & Catalog Concepts

### Cart vs Order
*   **Cart (`Spree::Cart`)**: A mutable, working transactional session where items are added, updated, and re-calculated before checkout completion.
*   **Order (`Spree::Order`)**: An immutable, completed transaction state representing a finalized purchase bound to finalized tax lines, payments, and fulfillment records.
*   **Code Pointers:** `Spree::Cart` [spree/core/app/models/spree/cart.rb:1-10](), `Spree::Order` [spree/core/app/models/spree/order.rb:1-15]()

### Default Variant
*   The primary `Spree::Variant` associated with a product when no specific option values (e.g., size, color) are selected, or the singular base variant created automatically for single-variant products.
*   **Code Pointers:** `Spree::Product` [spree/core/app/models/spree/product.rb:1-10](), `packages/admin-sdk/src/types/index.ts:1-30]()

### Buy Box
*   The winning variant offer selected in multi-seller marketplace contexts or catalog pricing configurations to be presented as the default purchase target on product detail pages.
*   **Code Pointers:** `packages/admin-sdk/src/admin-client.ts:151-158]()

### Catalog Narrowing
*   The scoping mechanism that restricts product visibility and assortments based on active `Market`, `Channel`, or B2B `Catalog` agreements assigned to a customer or company.
*   **Code Pointers:** `packages/dashboard/src/locales/en.json:116-117](), [packages/admin-sdk/src/admin-client.ts:25-28]()

### Market
*   A configuration object bundling a currency, locale, and country to manage regional pricing, tax inclusivity, and localization defaults.
*   **Code Pointers:** `Spree::Market` [spree/core/app/models/spree/market.rb:1-5](), `packages/admin-sdk/src/admin-client.ts:99-100]()

### Channel
*   The specific sales origin or platform gateway (e.g. storefront, mobile application, B2B wholesale portal) managing feature gating and context.
*   **Code Pointers:** `Spree::Api::V3::Store::ChannelController` [spree/api/config/routes.rb:22-23](), `packages/admin-sdk/src/admin-client.ts:31-32]()

### Catalog
*   An assortment boundary tied to a specific audience (companies or customer groups) that determines product availability and pricing rules.
*   **Code Pointers:** `packages/dashboard/src/locales/en.json:81-125](), [packages/admin-sdk/src/admin-client.ts:25-28]()

### Price List
*   A collection of explicit prices or automatic percentage adjustments applied to product variants within a catalog or agreement context.
*   **Code Pointers:** `Spree::PriceList` [spree/core/config/locales/en.yml:132-140](), `packages/admin-sdk/src/admin-client.ts:122-124]()

Sources: `spree/core/app/models/spree/cart.rb:1-10]`, `spree/core/app/models/spree/order.rb:1-15]`, `spree/core/app/models/spree/market.rb:1-5]`, `packages/dashboard/src/locales/en.json:81-125]`

---

## 2. Pricing, Adjustments & Fulfillment

### Typed Adjustments
*   The 6.0 architecture transition moving from generic polymorphic `Spree::Adjustment` records to explicit domain models (`TaxLine`, `Discount`, `Fee`) for financial clarity.
*   **Code Pointers:** `Spree::Adjustment` [spree/core/lib/spree/core/dependencies.rb:1-10](), `spree/core/config/locales/en.yml:200-210]()

### Fulfillment / Delivery Vocabulary
*   The modernized logistics domain terminology: `Shipment` is renamed to `Fulfillment`, `ShippingMethod` to `DeliveryMethod`, and `ShippingRate` to `DeliveryRate`.
*   **Code Pointers:** `Spree::Fulfillment` [spree/core/app/models/spree/fulfillment.rb:1-10](), `Spree::Shipment` [spree/core/app/models/spree/shipment.rb:1-5]()

### Seller Transfer
*   The financial ledger record tracking fund movements from the marketplace platform account to individual multi-vendor seller payout accounts.
*   **Code Pointers:** `packages/admin-sdk/src/admin-client.ts:159-160]()

### Commission Rate
*   The configurable percentage or fixed fee retained by the marketplace platform on line items fulfilled by third-party sellers.
*   **Code Pointers:** `packages/admin-sdk/src/admin-client.ts:41-42]()

Sources: `spree/core/lib/spree/core/dependencies.rb:1-10]`, `spree/core/app/models/spree/fulfillment.rb:1-10]`, `packages/admin-sdk/src/admin-client.ts:41-42]`

---

## 3. Architecture, Security & Extensibility

### Prefixed ID
*   Public-facing string identifiers prefixed by resource type (e.g., `prod_86Rf07xd4z`, `cust_UkLWZg9DAJ`, `or_UkLWZg9DAJ`) used in APIs to prevent enumeration and carry type context.
*   **Code Pointers:** `docs/api-reference/admin.yaml:22-26]`, `spree/core/app/models/spree/search_provider/meilisearch.rb:6-29]()

### Actor Attribution
*   The system mechanism tracking the identity (admin user, customer, or API key) responsible for executing an administrative action or state change.
*   **Code Pointers:** `packages/dashboard/src/locales/en.json:7-10]()

### Preference Mask Token
*   The security token masking logic applied to sensitive attributes (such as API secrets and gateway credentials) in JSON configuration schemas.
*   **Code Pointers:** `packages/dashboard/src/locales/en.json:79-80]()

### Publishable vs Secret Key
*   **Publishable Key:** Client-safe API key restricted to public storefront scopes (`x-spree-api-key`).
*   **Secret Key:** Server-to-server API key carrying explicit scopes and administrative permissions.
*   **Code Pointers:** `packages/dashboard/src/locales/en.json:57-62]`, `docs/api-reference/admin.yaml:14-16]()

### Dependency Registry
*   The container module (`Spree::Dependencies`) providing dependency injection for core models, controllers, and service objects across engines.
*   **Code Pointers:** `spree/core/lib/spree/core.rb:1-15]`, `spree/api/lib/spree/api/dependencies.rb:1-10]()

### Workflow vs Service
*   **Workflow:** Multi-step operational orchestrations (e.g., checkout completion, order routing rules).
*   **Service:** Atomic single-responsibility execution units encapsulating business logic (e.g., `Spree::Carts::Create`, `Spree::Carts::Update`).
*   **Code Pointers:** `spree/core/app/services/spree/carts/create.rb:1-10]`, `spree/core/app/services/spree/carts/update.rb:1-10]()

Sources: `docs/api-reference/admin.yaml:22-26]`, `packages/dashboard/src/locales/en.json:7-80]`, `spree/api/lib/spree/api/dependencies.rb:1-10]`

---

## 4. Search, AI & Operations

### Ransack Filters
*   The query parameter syntax and filtering conventions driven by the Ruby Ransack gem for list pagination, sorting, and attribute filtering on API endpoints.
*   **Code Pointers:** `docs/api-reference/admin.yaml:22-26]`, `packages/admin-sdk/src/admin-client.ts:213-224]()

### Disjunctive Facets
*   Faceted filtering architecture where selecting multiple options within the same filter group (e.g., multiple colors) uses an `OR` condition rather than narrowing results to zero.
*   **Code Pointers:** `packages/admin-sdk/src/admin-client.ts:1-25]()

### Agent Tool
*   The base class and registry definition wrapping Spree administrative operations for consumption by LLMs and AI agent runtimes.
*   **Code Pointers:** `packages/admin-sdk/src/admin-client.ts:230-250]()

### MCP (Model Context Protocol)
*   The `spree_mcp` engine implementation exposing a standard JSON-RPC endpoint (`POST /api/v3/admin/mcp`) for AI tool integration and context sharing.
*   **Code Pointers:** `spree/api/config/routes.rb:1-10]()`

### Edge Mode
*   Running Spree deployments against the unreleased main branch or development HEAD containers.
*   **Code Pointers:** `spree/core/lib/spree/core/engine.rb:1-10]()`

### Release Line
*   A major version stream (such as Spree 6.0) grouping breaking changes, database migrations, and compatibility boundaries.
*   **Code Pointers:** `docs/developer/upgrades/5.6-to-6.0.mdx:1-15]()`

### Slots
*   UI extension points in the React-based admin dashboard enabling plugins and custom extensions to inject components into standard views.
*   **Code Pointers:** `packages/dashboard/src/locales/en.json:1-30]()`

### Changeset
*   Workspace change record files utilized by Turborepo and pnpm packages to track version bumps and generate changelogs across `@spree/*` packages.
*   **Code Pointers:** `packages/admin-sdk/src/params.ts:1-20]()`

Sources: `docs/api-reference/admin.yaml:22-26]`, `packages/admin-sdk/src/admin-client.ts:213-250]`, `spree/api/config/routes.rb:1-10]`

---

## 5. System Mapping Diagrams

### Entity Relationship to Code Space: Commerce Domain
The following diagram maps natural language business concepts to their underlying Ruby models and API SDK structures.

Title: "Commerce Domain Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Cart["Customer Cart"]
        NL_Order["Completed Order"]
        NL_Fulfillment["Fulfillment / Shipment"]
        NL_Catalog["B2B Catalog"]
    end

    subgraph "CodeEntitySpace_Backend"
        RB_Cart["Spree::Cart"]
        RB_Order["Spree::Order"]
        RB_Fulfillment["Spree::Fulfillment"]
        RB_Catalog["Spree::Catalog"]
    end

    subgraph "CodeEntitySpace_SDK"
        SDK_Cart["StoreClient.carts"]
        SDK_Order["CustomerOrdersClient"]
        SDK_Admin["AdminClient.catalogs"]
    end

    NL_Cart --> RB_Cart
    NL_Order --> RB_Order
    NL_Fulfillment --> RB_Fulfillment
    NL_Catalog --> RB_Catalog

    RB_Cart -.-> SDK_Cart
    RB_Order -.-> SDK_Order
    RB_Catalog -.-> SDK_Admin
```
Sources: `spree/core/app/models/spree/cart.rb:1-10]`, `spree/core/app/models/spree/order.rb:1-15]`, `packages/admin-sdk/src/admin-client.ts:25-28]`

### Entity Relationship to Code Space: Security & Architecture
The following diagram connects security and architectural concepts to their API endpoints and configuration registries.

Title: "Security and Configuration Architecture Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SEC_Key["Publishable vs Secret Key"]
        SEC_Actor["Actor Attribution"]
        ARCH_Reg["Dependency Registry"]
        ARCH_AI["MCP Tooling"]
    end

    subgraph "CodeEntitySpace_Backend"
        RB_Key["Spree::ApiKey"]
        RB_Actor["Spree::Current"]
        RB_Deps["Spree::Dependencies"]
        RB_MCP["Spree::Api::V3::Admin::McpController"]
    end

    subgraph "CodeEntitySpace_SDK"
        SDK_Auth["createClient / createAdminClient"]
        SDK_Params["AdminUserFilters"]
    end

    SEC_Key --> RB_Key
    SEC_Actor --> RB_Actor
    ARCH_Reg --> RB_Deps
    ARCH_AI --> RB_MCP

    RB_Key -.-> SDK_Auth
    RB_Actor -.-> SDK_Params
```
Sources: `packages/dashboard/src/locales/en.json:7-62]`, `spree/api/lib/spree/api/dependencies.rb:1-10]`, `spree/api/config/routes.rb:1-10]`
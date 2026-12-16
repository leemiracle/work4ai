<!-- source: DeepWiki mcp.deepwiki.com · repo spree/spree · page 1 Overview · fetched 2026-11-17 -->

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


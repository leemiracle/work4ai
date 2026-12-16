<!-- source: DeepWiki mcp.deepwiki.com · repo spree/spree · page 5 Marketplace, B2B and Multi-Tenant · fetched 2026-11-17 -->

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


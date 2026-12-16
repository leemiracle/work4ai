<!-- source: DeepWiki mcp.deepwiki.com · repo spree/spree · page 3 Core Commerce Domain · fetched 2026-11-17 -->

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


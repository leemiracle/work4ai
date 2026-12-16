<!-- source: DeepWiki mcp.deepwiki.com · repo saleor/saleor · page 3 Data Models · fetched 2026-11-17 -->

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [conftest.py](conftest.py)
- [saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py](saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py)
- [saleor/checkout/models.py](saleor/checkout/models.py)
- [saleor/checkout/utils.py](saleor/checkout/utils.py)
- [saleor/core/management/commands/populatedb.py](saleor/core/management/commands/populatedb.py)
- [saleor/core/tests/test_core.py](saleor/core/tests/test_core.py)
- [saleor/core/utils/__init__.py](saleor/core/utils/__init__.py)
- [saleor/core/utils/random_data.py](saleor/core/utils/random_data.py)
- [saleor/graphql/checkout/tests/test_checkout.py](saleor/graphql/checkout/tests/test_checkout.py)
- [saleor/graphql/checkout/types.py](saleor/graphql/checkout/types.py)
- [saleor/graphql/order/tests/benchmark/test_order.py](saleor/graphql/order/tests/benchmark/test_order.py)
- [saleor/graphql/order/types.py](saleor/graphql/order/types.py)
- [saleor/graphql/product/enums.py](saleor/graphql/product/enums.py)
- [saleor/graphql/product/resolvers.py](saleor/graphql/product/resolvers.py)
- [saleor/graphql/product/schema.py](saleor/graphql/product/schema.py)
- [saleor/graphql/product/tests/queries/test_product_types_query.py](saleor/graphql/product/tests/queries/test_product_types_query.py)
- [saleor/graphql/product/tests/test_product_pagination.py](saleor/graphql/product/tests/test_product_pagination.py)
- [saleor/graphql/product/types/products.py](saleor/graphql/product/types/products.py)
- [saleor/graphql/schema.graphql](saleor/graphql/schema.graphql)
- [saleor/graphql/shop/tests/benchmark/test_homepage.py](saleor/graphql/shop/tests/benchmark/test_homepage.py)
- [saleor/graphql/shop/types.py](saleor/graphql/shop/types.py)
- [saleor/menu/migrations/0001_initial.py](saleor/menu/migrations/0001_initial.py)
- [saleor/menu/models.py](saleor/menu/models.py)
- [saleor/order/actions.py](saleor/order/actions.py)
- [saleor/order/models.py](saleor/order/models.py)
- [saleor/order/tests/test_order.py](saleor/order/tests/test_order.py)
- [saleor/order/tests/test_order_actions.py](saleor/order/tests/test_order_actions.py)
- [saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py](saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py)
- [saleor/order/tests/test_order_actions_refund_products.py](saleor/order/tests/test_order_actions_refund_products.py)
- [saleor/order/tests/test_order_utils.py](saleor/order/tests/test_order_utils.py)
- [saleor/order/utils.py](saleor/order/utils.py)
- [saleor/page/models.py](saleor/page/models.py)
- [saleor/product/migrations/0206_drop_digitalcontent_tables.py](saleor/product/migrations/0206_drop_digitalcontent_tables.py)
- [saleor/product/models.py](saleor/product/models.py)
- [saleor/site/models.py](saleor/site/models.py)
- [saleor/static/populatedb_data.json](saleor/static/populatedb_data.json)
- [saleor/tests/fixtures.py](saleor/tests/fixtures.py)

</details>



This document provides an overview of Saleor's core data models and database schema design. It covers the fundamental model relationships, inheritance patterns, and architectural decisions that form the backbone of the e-commerce platform.

## Data Model Architecture Overview

Saleor's data models are organized around several core domain areas, each representing a key aspect of e-commerce functionality. The models follow Django ORM conventions and implement a multi-tenant architecture through channel-aware design.

### Core Domain Model Relationships

The following diagram illustrates the primary entities in the system and how they relate across domain boundaries.

```mermaid
erDiagram
    "Order[order.Order]" ||--o{ "OrderLine[order.OrderLine]" : "contains"
    "OrderLine[order.OrderLine]" }o--|| "ProductVariant[product.ProductVariant]" : "references"
    "Order[order.Order]" ||--o{ "Fulfillment[order.Fulfillment]" : "has"
    "Fulfillment[order.Fulfillment]" ||--o{ "FulfillmentLine[order.FulfillmentLine]" : "contains"
    "Order[order.Order]" }o--|| "User[account.User]" : "belongs_to"
    "Order[order.Order]" }o--|| "Channel[channel.Channel]" : "in"
    "Order[order.Order]" ||--o{ "OrderEvent[order.OrderEvent]" : "tracks"
    
    "ProductVariant[product.ProductVariant]" }o--|| "Product[product.Product]" : "variant_of"
    "Product[product.Product]" }o--|| "ProductType[product.ProductType]" : "has_type"
    "Product[product.Product]" }o--|| "Category[product.Category]" : "in"
    "ProductVariant[product.ProductVariant]" ||--o{ "Stock[warehouse.Stock]" : "has_stock"
    "Stock[warehouse.Stock]" }o--|| "Warehouse[warehouse.Warehouse]" : "stored_in"
    
    "Checkout[checkout.Checkout]" ||--o{ "CheckoutLine[checkout.CheckoutLine]" : "contains"
    "CheckoutLine[checkout.CheckoutLine]" }o--|| "ProductVariant[product.ProductVariant]" : "references"
    "Checkout[checkout.Checkout]" }o--|| "Channel[channel.Channel]" : "in"
    
    "Payment[payment.Payment]" }o--|| "Order[order.Order]" : "pays_for"
    "TransactionItem[payment.TransactionItem]" }o--|| "Order[order.Order]" : "processes_payment"
```

Sources: [saleor/order/models.py:109-971](), [saleor/product/models.py:57-450](), [saleor/checkout/models.py:1-200](), [saleor/core/utils/random_data.py:27-112]()

### Model Base Classes and Mixins

Saleor implements several base classes and mixins to provide common functionality like metadata storage, external references, and publishing logic.

```mermaid
classDiagram
    class ModelWithMetadata {
        +JSONField metadata
        +JSONField private_metadata
    }
    
    class ModelWithExternalReference {
        +CharField external_reference
    }

    class PublishableModel {
        +DateTimeField published_at
        +BooleanField is_published
    }
    
    class Order {
        +UUIDField id
        +IntegerField number
        +CharField status
        +ForeignKey channel
    }
    
    class Product {
        +CharField name
        +CharField slug
        +ForeignKey category
    }
    
    ModelWithMetadata <|-- Order
    ModelWithExternalReference <|-- Order
    ModelWithMetadata <|-- Product
    ModelWithExternalReference <|-- Product
    PublishableModel <|-- Product
```

Sources: [saleor/core/models.py:1-100](), [saleor/order/models.py:109-115](), [saleor/product/models.py:176-185]()

## Domain Model Summaries

### Order Models
The Order system handles the post-checkout lifecycle, including fulfillment, refunds, and status tracking. It uses a sequence-based `number` for human-readable identification while maintaining a `UUID` for internal references.
For details, see [Order Models](#3.1).

Sources: [saleor/order/models.py:109-131](), [saleor/order/utils.py:159-190]()

### Product Models
The catalog is structured into `Category`, `Product`, and `ProductVariant`. Saleor 3.24 removed legacy digital content tables in favor of metadata and attributes. `ProductType` defines whether a product requires shipping and what attributes are available.
For details, see [Product Models](#3.2).

Sources: [saleor/product/models.py:127-146](), [CHANGELOG.md:41-43]()

### Checkout Models
`Checkout` and `CheckoutLine` represent the ephemeral state of a shopping cart. Unlike Orders, Checkouts are designed for high-frequency updates and include logic for price expiration (`price_expiration`) and discount validation.
For details, see [Checkout Models](#3.3).

Sources: [saleor/checkout/utils.py:106-122](), [saleor/checkout/models.py:1-100]()

### Discount and Promotion Models
Saleor uses `Voucher` for code-based discounts and the `Promotion` system (with `PromotionRule`) for automatic catalog-wide discounts. These models are channel-aware via listing tables.
For details, see [Discount and Promotion Models](#3.4).

Sources: [saleor/discount/models.py:1-500](), [saleor/core/utils/random_data.py:51-59]()

### Warehouse and Inventory Models
Inventory is tracked per `Warehouse` through the `Stock` model. The system supports complex allocation logic (`Allocation`) to reserve items during the checkout-to-order transition.
For details, see [Warehouse and Inventory Models](#3.5).

Sources: [saleor/warehouse/models.py:1-150](), [saleor/graphql/schema.graphql:51-83]()

### Tax and Permission Models
Tax logic is decoupled via `TaxClass` and `TaxConfiguration`. Access control is managed through `PermissionGroup` and a granular permission system associated with both `User` and `App`.
For details, see [Tax and Permission Models](#3.6).

Sources: [saleor/tax/models.py:1-100](), [saleor/permission/enums.py:1-100]()

## Key Design Patterns

### Channel-Aware Architecture
Most entities are associated with a `Channel`, enabling different prices, currencies, and availability per sales channel. This is often implemented via `ChannelListing` models (e.g., `ProductVariantChannelListing`).

Sources: [saleor/product/models.py:20-21](), [saleor/order/models.py:192-196]()

### Money and Currency Handling
Saleor uses a composite pattern for monetary values, storing the amount and currency separately. Custom fields like `MoneyField` and `TaxedMoneyField` provide abstraction for net/gross calculations.

Sources: [saleor/core/db/fields.py:1-50](), [saleor/order/models.py:264-307]()

### Database Search and Indexing
The schema leverages PostgreSQL features for performance, including `GinIndex` for full-text search and trigram indexes for fuzzy matching on fields like `name` and `slug`.

Sources: [saleor/order/models.py:356-384](), [saleor/product/models.py:75-84]()

---


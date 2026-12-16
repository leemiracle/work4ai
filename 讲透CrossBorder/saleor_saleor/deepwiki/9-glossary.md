<!-- source: DeepWiki mcp.deepwiki.com · repo saleor/saleor · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/backend.env](.devcontainer/backend.env)
- [.devcontainer/common.env](.devcontainer/common.env)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [conftest.py](conftest.py)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [saleor/__init__.py](saleor/__init__.py)
- [saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py](saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py)
- [saleor/attribute/__init__.py](saleor/attribute/__init__.py)
- [saleor/attribute/models/base.py](saleor/attribute/models/base.py)
- [saleor/checkout/models.py](saleor/checkout/models.py)
- [saleor/checkout/utils.py](saleor/checkout/utils.py)
- [saleor/core/auth_backend.py](saleor/core/auth_backend.py)
- [saleor/core/jwt.py](saleor/core/jwt.py)
- [saleor/core/jwt_manager.py](saleor/core/jwt_manager.py)
- [saleor/core/management/commands/populatedb.py](saleor/core/management/commands/populatedb.py)
- [saleor/core/middleware.py](saleor/core/middleware.py)
- [saleor/core/tests/test_auth_backend_default_header.py](saleor/core/tests/test_auth_backend_default_header.py)
- [saleor/core/tests/test_auth_backend_saleor_header.py](saleor/core/tests/test_auth_backend_saleor_header.py)
- [saleor/core/tests/test_core.py](saleor/core/tests/test_core.py)
- [saleor/core/tests/test_jwt.py](saleor/core/tests/test_jwt.py)
- [saleor/core/tests/test_jwt_manager.py](saleor/core/tests/test_jwt_manager.py)
- [saleor/core/tests/test_middleware.py](saleor/core/tests/test_middleware.py)
- [saleor/core/utils/__init__.py](saleor/core/utils/__init__.py)
- [saleor/core/utils/random_data.py](saleor/core/utils/random_data.py)
- [saleor/discount/models.py](saleor/discount/models.py)
- [saleor/graphql/account/mutations/base.py](saleor/graphql/account/mutations/base.py)
- [saleor/graphql/api.py](saleor/graphql/api.py)
- [saleor/graphql/attribute/descriptions.py](saleor/graphql/attribute/descriptions.py)
- [saleor/graphql/checkout/tests/test_checkout.py](saleor/graphql/checkout/tests/test_checkout.py)
- [saleor/graphql/checkout/types.py](saleor/graphql/checkout/types.py)
- [saleor/graphql/core/descriptions.py](saleor/graphql/core/descriptions.py)
- [saleor/graphql/core/enums.py](saleor/graphql/core/enums.py)
- [saleor/graphql/core/mutations.py](saleor/graphql/core/mutations.py)
- [saleor/graphql/core/types/__init__.py](saleor/graphql/core/types/__init__.py)
- [saleor/graphql/core/types/common.py](saleor/graphql/core/types/common.py)
- [saleor/graphql/core/utils/error_codes.py](saleor/graphql/core/utils/error_codes.py)
- [saleor/graphql/decorators.py](saleor/graphql/decorators.py)
- [saleor/graphql/menu/types.py](saleor/graphql/menu/types.py)
- [saleor/graphql/meta/permissions.py](saleor/graphql/meta/permissions.py)
- [saleor/graphql/meta/resolvers.py](saleor/graphql/meta/resolvers.py)
- [saleor/graphql/meta/tests/test_meta_queries.py](saleor/graphql/meta/tests/test_meta_queries.py)
- [saleor/graphql/meta/types.py](saleor/graphql/meta/types.py)
- [saleor/graphql/middleware.py](saleor/graphql/middleware.py)
- [saleor/graphql/order/tests/benchmark/test_order.py](saleor/graphql/order/tests/benchmark/test_order.py)
- [saleor/graphql/order/types.py](saleor/graphql/order/types.py)
- [saleor/graphql/page/resolvers.py](saleor/graphql/page/resolvers.py)
- [saleor/graphql/page/types.py](saleor/graphql/page/types.py)
- [saleor/graphql/payment/resolvers.py](saleor/graphql/payment/resolvers.py)
- [saleor/graphql/payment/schema.py](saleor/graphql/payment/schema.py)
- [saleor/graphql/payment/tests/queries/test_transaction.py](saleor/graphql/payment/tests/queries/test_transaction.py)
- [saleor/graphql/payment/types.py](saleor/graphql/payment/types.py)
- [saleor/graphql/plugins/dataloaders.py](saleor/graphql/plugins/dataloaders.py)
- [saleor/graphql/product/enums.py](saleor/graphql/product/enums.py)
- [saleor/graphql/product/mutations/attributes.py](saleor/graphql/product/mutations/attributes.py)
- [saleor/graphql/product/resolvers.py](saleor/graphql/product/resolvers.py)
- [saleor/graphql/product/schema.py](saleor/graphql/product/schema.py)
- [saleor/graphql/product/tests/queries/test_product_types_query.py](saleor/graphql/product/tests/queries/test_product_types_query.py)
- [saleor/graphql/product/tests/test_product_pagination.py](saleor/graphql/product/tests/test_product_pagination.py)
- [saleor/graphql/product/tests/test_variant_availability.py](saleor/graphql/product/tests/test_variant_availability.py)
- [saleor/graphql/product/types/products.py](saleor/graphql/product/types/products.py)
- [saleor/graphql/schema.graphql](saleor/graphql/schema.graphql)
- [saleor/graphql/shipping/types.py](saleor/graphql/shipping/types.py)
- [saleor/graphql/shop/mutations/__init__.py](saleor/graphql/shop/mutations/__init__.py)
- [saleor/graphql/shop/schema.py](saleor/graphql/shop/schema.py)
- [saleor/graphql/shop/tests/benchmark/test_homepage.py](saleor/graphql/shop/tests/benchmark/test_homepage.py)
- [saleor/graphql/shop/types.py](saleor/graphql/shop/types.py)
- [saleor/graphql/tests/test_context.py](saleor/graphql/tests/test_context.py)
- [saleor/graphql/translations/schema.py](saleor/graphql/translations/schema.py)
- [saleor/graphql/translations/tests/test_translations.py](saleor/graphql/translations/tests/test_translations.py)
- [saleor/graphql/translations/types.py](saleor/graphql/translations/types.py)
- [saleor/graphql/views.py](saleor/graphql/views.py)
- [saleor/graphql/warehouse/dataloaders.py](saleor/graphql/warehouse/dataloaders.py)
- [saleor/graphql/warehouse/schema.py](saleor/graphql/warehouse/schema.py)
- [saleor/graphql/warehouse/types.py](saleor/graphql/warehouse/types.py)
- [saleor/graphql/webhook/enums.py](saleor/graphql/webhook/enums.py)
- [saleor/graphql/webhook/subscription_types.py](saleor/graphql/webhook/subscription_types.py)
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
- [saleor/payment/__init__.py](saleor/payment/__init__.py)
- [saleor/payment/interface.py](saleor/payment/interface.py)
- [saleor/payment/models.py](saleor/payment/models.py)
- [saleor/payment/tests/test_payment.py](saleor/payment/tests/test_payment.py)
- [saleor/payment/utils.py](saleor/payment/utils.py)
- [saleor/plugins/base_plugin.py](saleor/plugins/base_plugin.py)
- [saleor/plugins/manager.py](saleor/plugins/manager.py)
- [saleor/plugins/webhook/plugin.py](saleor/plugins/webhook/plugin.py)
- [saleor/product/migrations/0112_auto_20200129_0050.py](saleor/product/migrations/0112_auto_20200129_0050.py)
- [saleor/product/migrations/0114_auto_20200129_0815.py](saleor/product/migrations/0114_auto_20200129_0815.py)
- [saleor/product/migrations/0206_drop_digitalcontent_tables.py](saleor/product/migrations/0206_drop_digitalcontent_tables.py)
- [saleor/product/models.py](saleor/product/models.py)
- [saleor/settings.py](saleor/settings.py)
- [saleor/shipping/models.py](saleor/shipping/models.py)
- [saleor/shipping/utils.py](saleor/shipping/utils.py)
- [saleor/site/error_codes.py](saleor/site/error_codes.py)
- [saleor/site/models.py](saleor/site/models.py)
- [saleor/static/populatedb_data.json](saleor/static/populatedb_data.json)
- [saleor/tests/fixtures.py](saleor/tests/fixtures.py)
- [saleor/tests/settings.py](saleor/tests/settings.py)
- [saleor/warehouse/availability.py](saleor/warehouse/availability.py)
- [saleor/warehouse/error_codes.py](saleor/warehouse/error_codes.py)
- [saleor/warehouse/management.py](saleor/warehouse/management.py)
- [saleor/warehouse/migrations/0001_initial.py](saleor/warehouse/migrations/0001_initial.py)
- [saleor/warehouse/migrations/0003_warehouse_slug.py](saleor/warehouse/migrations/0003_warehouse_slug.py)
- [saleor/warehouse/models.py](saleor/warehouse/models.py)
- [saleor/warehouse/tests/__init__.py](saleor/warehouse/tests/__init__.py)
- [saleor/warehouse/tests/test_stock.py](saleor/warehouse/tests/test_stock.py)
- [saleor/warehouse/tests/test_stock_availability.py](saleor/warehouse/tests/test_stock_availability.py)
- [saleor/warehouse/tests/test_stock_management.py](saleor/warehouse/tests/test_stock_management.py)
- [saleor/webhook/event_types.py](saleor/webhook/event_types.py)
- [setup.cfg](setup.cfg)
- [templates/graphql/playground.html](templates/graphql/playground.html)
- [uv.lock](uv.lock)

</details>



This glossary defines technical terms, domain concepts, and architectural patterns specific to the Saleor codebase. It serves as a reference for engineers to navigate the relationship between business logic and implementation details.

## Core Concepts

### Channel
A `Channel` represents a specific sales environment (e.g., "Web Storefront", "Mobile App", "B2B"). Most entities in Saleor, such as products, shipping methods, and vouchers, are channel-aware.
*   **Implementation**: Defined in `saleor/channel/models.py`.
*   **Data Flow**: GraphQL queries often require a `channel` slug to resolve prices and availability via `ChannelContext` [saleor/graphql/core/context.py:64-66]().

### Checkout vs. Order
A `Checkout` is a transient state representing a customer's shopping cart before payment completion. Once a checkout is successfully processed and paid, it is converted into an `Order`.
*   **Models**: `Checkout` [saleor/checkout/models.py]() and `Order` [saleor/order/models.py:109-115]().
*   **Transition**: The `complete_checkout` logic handles the conversion, creating `OrderLine` items from `CheckoutLine` items.

### Product vs. ProductVariant
Saleor uses a two-tier product hierarchy. A `Product` is a generic container (e.g., "T-Shirt"), while a `ProductVariant` is the specific SKU that is sold and tracked in inventory (e.g., "T-Shirt, Blue, Small").
*   **Models**: `Product` [saleor/product/models.py:176-180]() and `ProductVariant` [saleor/product/models.py:246]().
*   **Logic**: Stock is always associated with the variant, never the base product [saleor/warehouse/models.py]().

---

## Technical Terminology

### Dataloader
A pattern used to solve the N+1 query problem in GraphQL by batching database requests.
*   **Usage**: Extensive use of `promise` and custom loaders like `ProductByIdLoader` [saleor/graphql/product/dataloaders/__init__.py:141]().
*   **Implementation**: See `saleor/graphql/core/dataloaders.py`.

### Metadata (Public & Private)
A flexible key-value storage system attached to core models (Product, Order, User, etc.) allowing external apps to store custom data.
*   **Interface**: `ModelWithMetadata` [saleor/core/models.py:21]().
*   **Distinction**: `metadata` is visible to customers via API; `private_metadata` is only accessible to staff and apps with specific permissions [saleor/graphql/meta/resolvers.py:115]().

### Permission Group
A collection of permissions that can be assigned to staff users or apps. Saleor uses granular permissions like `MANAGE_ORDERS` or `MANAGE_PRODUCTS`.
*   **Definition**: `PermissionGroup` in `saleor/account/models.py`.
*   **Enforcement**: Checked in GraphQL via decorators like `one_of_permissions_required` [saleor/graphql/decorators.py:103]().

---

## Code Entity Mapping

### Entity Lifecycle: Checkout to Order
The following diagram bridges the natural language concept of "Completing a Purchase" to the specific code entities and functions involved in the transition.

**Purchase Workflow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Customer adds to Cart"] --> B["Customer pays"]
        B --> C["Order is created"]
    end

    subgraph "Code Entity Space"
        direction TB
        C1["Checkout (Model)"] -- "checkoutLines" --> C2["CheckoutLine (Model)"]
        C1 -- "complete_checkout (Mutation)" --> P["order/actions.py"]
        P -- "create_order_from_checkout" --> O1["Order (Model)"]
        O1 -- "orderLines" --> O2["OrderLine (Model)"]
        
        style C1 stroke-dasharray: 5 5
        style O1 stroke-width:2px
    end

    B -.-> P
```
**Sources**: [saleor/checkout/models.py](), [saleor/order/models.py:109-115](), [saleor/order/actions.py]().

### Inventory & Warehouse Logic
This diagram maps the physical storage concepts to the database models managing stock and availability.

**Inventory Mapping Diagram**
```mermaid
graph LR
    subgraph "Physical Concepts"
        W["Warehouse"]
        S["Physical Stock"]
        A["Reserved for Order"]
    end

    subgraph "Code Entities"
        WE["Warehouse (Model)"]
        ST["Stock (Model)"]
        AL["Allocation (Model)"]
        
        WE -- "1:N" --> ST
        ST -- "1:N" --> AL
        
        PV["ProductVariant (Model)"] -- "1:N" --> ST
    end

    W --- WE
    S --- ST
    A --- AL
```
**Sources**: [saleor/warehouse/models.py:112](), [saleor/product/models.py:246]().

---

## Abbreviations & Jargon

| Term | Full Name | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **SKU** | Stock Keeping Unit | The unique identifier for a `ProductVariant`. | [saleor/product/models.py:254]() |
| **GQL** | GraphQL | The primary API interface for Saleor. | [saleor/graphql/api.py]() |
| **ASGI** | Asynchronous Server Gateway Interface | The interface Saleor uses to handle async requests. | [saleor/asgi.py]() |
| **MPTT** | Modified Preorder Tree Traversal | Used for hierarchical categories to optimize tree queries. | [saleor/product/models.py:57]() |
| **Webhook** | - | An HTTP callback for event-driven architecture. | [saleor/webhook/models.py]() |

---

## Domain Concepts

### Promotions & Vouchers
*   **Voucher**: A discount applied via a specific code (e.g., "SUMMER20"). Defined in `Voucher` [saleor/discount/models.py:27]().
*   **Promotion**: Automatic discounts applied based on rules (e.g., "10% off all shoes"). Managed via `Promotion` and `PromotionRule` [saleor/discount/models.py:51-53]().

### Tax Calculation Strategies
Saleor supports different tax calculation modes:
*   **Flat Rates**: Defined per country/tax class in the database.
*   **Tax Plugins**: External services like Avalara (AvaTax).
*   **Tax Webhooks**: Synchronous webhooks sent to Saleor Apps for dynamic calculation.
*   **Implementation**: Logic resides in `saleor/tax/utils.py` and is controlled by `TaxConfiguration` [saleor/tax/models.py:108]().

**Sources**:
- [saleor/channel/models.py]()
- [saleor/checkout/models.py]()
- [saleor/order/models.py:109-115]()
- [saleor/product/models.py:176-254]()
- [saleor/warehouse/models.py:112]()
- [saleor/discount/models.py:27-53]()
- [saleor/tax/models.py:108]()
- [saleor/graphql/api.py]()
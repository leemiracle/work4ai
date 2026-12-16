<!-- source: DeepWiki mcp.deepwiki.com · repo PrestaShop/PrestaShop · page 2 Data Persistence and Core Models · fetched 2026-11-17 -->

# Data Persistence and Core Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classes/Address.php](classes/Address.php)
- [classes/Cart.php](classes/Cart.php)
- [classes/CartRule.php](classes/CartRule.php)
- [classes/Category.php](classes/Category.php)
- [classes/Customer.php](classes/Customer.php)
- [classes/Employee.php](classes/Employee.php)
- [classes/Manufacturer.php](classes/Manufacturer.php)
- [classes/ObjectModel.php](classes/ObjectModel.php)
- [classes/Pack.php](classes/Pack.php)
- [classes/PaymentModule.php](classes/PaymentModule.php)
- [classes/Product.php](classes/Product.php)
- [classes/ProductSale.php](classes/ProductSale.php)
- [classes/ProductSupplier.php](classes/ProductSupplier.php)
- [classes/Search.php](classes/Search.php)
- [classes/Supplier.php](classes/Supplier.php)
- [classes/cache/Cache.php](classes/cache/Cache.php)
- [classes/cache/CacheApc.php](classes/cache/CacheApc.php)
- [classes/cache/CacheMemcache.php](classes/cache/CacheMemcache.php)
- [classes/cache/CacheMemcached.php](classes/cache/CacheMemcached.php)
- [classes/cache/CacheXcache.php](classes/cache/CacheXcache.php)
- [classes/db/Db.php](classes/db/Db.php)
- [classes/db/DbMySQLi.php](classes/db/DbMySQLi.php)
- [classes/db/DbPDO.php](classes/db/DbPDO.php)
- [classes/order/Order.php](classes/order/Order.php)
- [classes/order/OrderDetail.php](classes/order/OrderDetail.php)
- [classes/order/OrderHistory.php](classes/order/OrderHistory.php)
- [classes/order/OrderInvoice.php](classes/order/OrderInvoice.php)
- [classes/order/OrderPayment.php](classes/order/OrderPayment.php)
- [classes/shop/Shop.php](classes/shop/Shop.php)
- [classes/shop/ShopUrl.php](classes/shop/ShopUrl.php)
- [classes/stock/Stock.php](classes/stock/Stock.php)
- [classes/stock/StockAvailable.php](classes/stock/StockAvailable.php)
- [classes/stock/StockManager.php](classes/stock/StockManager.php)
- [classes/stock/StockManagerInterface.php](classes/stock/StockManagerInterface.php)
- [classes/stock/StockMvt.php](classes/stock/StockMvt.php)
- [classes/stock/StockMvtReason.php](classes/stock/StockMvtReason.php)
- [classes/stock/SupplyOrder.php](classes/stock/SupplyOrder.php)
- [classes/stock/SupplyOrderDetail.php](classes/stock/SupplyOrderDetail.php)
- [classes/stock/SupplyOrderHistory.php](classes/stock/SupplyOrderHistory.php)
- [classes/stock/SupplyOrderReceiptHistory.php](classes/stock/SupplyOrderReceiptHistory.php)
- [classes/stock/SupplyOrderState.php](classes/stock/SupplyOrderState.php)
- [classes/stock/Warehouse.php](classes/stock/Warehouse.php)
- [classes/stock/WarehouseProductLocation.php](classes/stock/WarehouseProductLocation.php)
- [classes/webservice/WebserviceKey.php](classes/webservice/WebserviceKey.php)
- [controllers/admin/AdminSearchConfController.php](controllers/admin/AdminSearchConfController.php)
- [controllers/admin/AdminShopController.php](controllers/admin/AdminShopController.php)
- [controllers/admin/AdminShopGroupController.php](controllers/admin/AdminShopGroupController.php)
- [controllers/admin/AdminShopUrlController.php](controllers/admin/AdminShopUrlController.php)
- [install-dev/data/db_structure.sql](install-dev/data/db_structure.sql)
- [src/PrestaShopBundle/Install/Database.php](src/PrestaShopBundle/Install/Database.php)
- [tests/Integration/Classes/WebserviceKeyTest.php](tests/Integration/Classes/WebserviceKeyTest.php)

</details>



This page explains the data persistence layer of PrestaShop, focusing on the `ObjectModel` pattern, database abstraction, and core business entity models. PrestaShop uses a custom ORM-like layer to manage the lifecycle of business objects and their representation in the MySQL/MariaDB database.

For detailed technical implementation, see the following child pages:
- [ObjectModel and ORM Layer](#2.1) — Detail the `ObjectModel` base class, CRUD operations, validation, and lifecycle hooks.
- [Database Schema and Configuration System](#2.2) — Document the database schema structure, configuration tables, and system settings management.
- [Multi-Shop and Localization Architecture](#2.3) — Explain shop hierarchy, shop context, language management, and multi-shop data associations.
- [Currencies, CLDR and Locale Data](#2.4) — Document the Core/Localization CLDR reader, locale specifications, currency data layers, and the localization/ data directory.

## ObjectModel Pattern

The core of PrestaShop's data persistence is the `ObjectModel` class [classes/ObjectModel.php:24](). Most business entities (Products, Categories, Customers, Carts) inherit from this abstract class to benefit from automated CRUD operations and validation.

### Entity Definition Structure
Each model defines its database mapping through a static `$definition` array [classes/ObjectModel.php:118](). This array specifies the table name, primary key, and field types.

```mermaid
classDiagram
    class ObjectModel {
        +int id
        +static array definition
        +add() bool
        +update() bool
        +delete() bool
        +validateFields() bool
    }
    class Product {
        +string name
        +float price
    }
    class Category {
        +string name
        +int id_parent
    }
    ObjectModel <|-- Product
    ObjectModel <|-- Category
```
Sources: [classes/ObjectModel.php:24-118](), [classes/Product.php:27](), [classes/Category.php:15]()

### Core Business Entities
The following table highlights the primary entities managed via the `ObjectModel` pattern:

| Class | Table | Primary Key | Description |
|-------|-------|-------------|-------------|
| `Product` | `product` | `id_product` | Catalog items and their properties [classes/Product.php:27]() |
| `Category` | `category` | `id_category` | Hierarchical organization of products [classes/Category.php:15]() |
| `Cart` | `cart` | `id_cart` | Customer selection before order [classes/Cart.php:26]() |
| `CartRule` | `cart_rule` | `id_cart_rule` | Discount rules and vouchers [classes/CartRule.php:20]() |
| `Order` | `orders` | `id_order` | Validated purchases and payment info [classes/order/Order.php:10]() |
| `Customer` | `customer` | `id_customer` | User accounts and profiles [classes/Customer.php:15]() |
| `Shop` | `shop` | `id_shop` | Represents a single shop in a multi-shop environment [classes/shop/Shop.php:11]() |

Sources: [classes/Product.php:27](), [classes/Category.php:15](), [classes/Cart.php:26](), [classes/CartRule.php:20](), [classes/order/Order.php:10](), [classes/Customer.php:15](), [classes/shop/Shop.php:11]()

## Database Abstraction Layer

PrestaShop abstracts database interactions through the `Db` class [classes/db/Db.php](). It supports multiple drivers, primarily `DbPDO` [classes/db/DbPDO.php]() and `DbMySQLi` [classes/db/DbMySQLi.php]().

### SQL Execution Flow
The system uses a `DbQuery` builder [classes/db/DbQuery.php]() to programmatically construct SQL statements, ensuring compatibility and security through `pSQL()` (PrestaShop SQL) sanitization.

```mermaid
graph LR
    subgraph "Natural Language Space"
        req["'Get all active products'"]
    end

    subgraph "Code Entity Space"
        controller["AdminController"] --> query["DbQuery"]
        query --> db_exec["Db::getInstance()->executeS()"]
        db_exec --> driver["DbPDO / DbMySQLi"]
        driver --> mysql["MySQL Server"]
    end
    
    req -.-> controller
```
Sources: [classes/db/Db.php](), [classes/db/DbQuery.php]()

## Data Persistence Lifecycle

When an object is persisted (e.g., via `$product->save()`), the `ObjectModel` performs several automated steps:

1.  **Validation**: Checks fields against the `$definition` using `Validate` methods [classes/ObjectModel.php:223]().
2.  **Multishop Handling**: Distributes data to `_shop` tables if `multishop` is enabled in the definition [classes/ObjectModel.php:185]().
3.  **Localization**: Handles `_lang` table insertions for translatable fields [classes/ObjectModel.php:1111]().
4.  **Hooks**: Triggers lifecycle hooks such as `actionObjectProductAddAfter` [classes/ObjectModel.php:1240]().

### CRUD Operations Diagram

```mermaid
sequenceDiagram
    participant App as Application Logic
    participant OM as ObjectModel (Product)
    participant DB as Db Engine
    participant Hook as Hook Manager

    App->>OM: $product->add()
    OM->>OM: validateFields()
    OM->>DB: INSERT INTO PREFIX_product
    OM->>DB: INSERT INTO PREFIX_product_shop
    OM->>DB: INSERT INTO PREFIX_product_lang
    OM->>Hook: actionObjectProductAddAfter
    Hook-->>OM: return
    OM-->>App: true/false
```
Sources: [classes/ObjectModel.php:223](), [classes/ObjectModel.php:185](), [classes/ObjectModel.php:1111](), [classes/ObjectModel.php:1240]()

## Reference Data and Schema

The database schema is initialized during installation via `db_structure.sql` [install-dev/data/db_structure.sql](). It includes complex relationships for features like:
- **Product Packs**: Managed via the `Pack` class [classes/Pack.php]().
- **Specific Pricing**: Discounts and rules in `PREFIX_specific_price` [classes/SpecificPrice.php]().
- **Search Index**: Keyword mapping in `PREFIX_search_word` [classes/Search.php:105]().
- **Multi-shop associations**: Tables like `PREFIX_shop_url` [classes/shop/ShopUrl.php]() and `PREFIX_module_currency` [classes/PaymentModule.php:97]() manage shop-specific data.

### Schema Relationship (High Level)
```mermaid
erDiagram
    PRODUCT ||--o{ CATEGORY : "belongs to"
    PRODUCT ||--o{ COMBINATION : "has"
    CART ||--o{ PRODUCT : "contains"
    ORDER ||--|| CART : "generated from"
    CUSTOMER ||--o{ ADDRESS : "has"
    SHOP ||--o{ PRODUCT : "sells"
    SHOP ||--o{ SHOP_GROUP : "belongs to"
    SHOP ||--o{ SHOP_URL : "has"
    CART_RULE ||--o{ CART : "applies to"
```
Sources: [install-dev/data/db_structure.sql:1-171](), [classes/Pack.php](), [classes/SpecificPrice.php](), [classes/Search.php:105](), [classes/shop/ShopUrl.php](), [classes/PaymentModule.php:97]()

For details on how settings are stored, see [Database Schema and Configuration System](#2.2).

---


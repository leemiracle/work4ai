<!-- source: DeepWiki mcp.deepwiki.com · repo PrestaShop/PrestaShop · page 3 Product Management · fetched 2026-11-17 -->

# Product Management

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
- [src/Adapter/Product/Combination/QueryHandler/SearchCombinationsForAssociationHandler.php](src/Adapter/Product/Combination/QueryHandler/SearchCombinationsForAssociationHandler.php)
- [src/Adapter/Product/CommandHandler/AddProductHandler.php](src/Adapter/Product/CommandHandler/AddProductHandler.php)
- [src/Adapter/Product/Pack/CommandHandler/RemoveAllProductsFromPackHandler.php](src/Adapter/Product/Pack/CommandHandler/RemoveAllProductsFromPackHandler.php)
- [src/Adapter/Product/Pack/CommandHandler/SetPackProductsHandler.php](src/Adapter/Product/Pack/CommandHandler/SetPackProductsHandler.php)
- [src/Adapter/Product/Pack/QueryHandler/GetPackedProductsHandler.php](src/Adapter/Product/Pack/QueryHandler/GetPackedProductsHandler.php)
- [src/Adapter/Product/Pack/Repository/ProductPackRepository.php](src/Adapter/Product/Pack/Repository/ProductPackRepository.php)
- [src/Adapter/Product/Pack/Update/ProductPackUpdater.php](src/Adapter/Product/Pack/Update/ProductPackUpdater.php)
- [src/Adapter/Product/QueryHandler/GetProductForEditingHandler.php](src/Adapter/Product/QueryHandler/GetProductForEditingHandler.php)
- [src/Adapter/Product/QueryHandler/GetRelatedProductsHandler.php](src/Adapter/Product/QueryHandler/GetRelatedProductsHandler.php)
- [src/Adapter/Product/Repository/ProductRepository.php](src/Adapter/Product/Repository/ProductRepository.php)
- [src/Adapter/Product/Update/ProductShopUpdater.php](src/Adapter/Product/Update/ProductShopUpdater.php)
- [src/Adapter/Product/Validate/ProductValidator.php](src/Adapter/Product/Validate/ProductValidator.php)
- [src/Core/Domain/Product/CommandHandler/AddProductHandlerInterface.php](src/Core/Domain/Product/CommandHandler/AddProductHandlerInterface.php)
- [src/Core/Domain/Product/Exception/CannotUpdateProductException.php](src/Core/Domain/Product/Exception/CannotUpdateProductException.php)
- [src/Core/Domain/Product/Exception/ProductConstraintException.php](src/Core/Domain/Product/Exception/ProductConstraintException.php)
- [src/Core/Domain/Product/Pack/Command/SetPackProductsCommand.php](src/Core/Domain/Product/Pack/Command/SetPackProductsCommand.php)
- [src/Core/Domain/Product/Pack/Query/GetPackedProducts.php](src/Core/Domain/Product/Pack/Query/GetPackedProducts.php)
- [src/Core/Domain/Product/Pack/QueryHandler/GetPackedProductsHandlerInterface.php](src/Core/Domain/Product/Pack/QueryHandler/GetPackedProductsHandlerInterface.php)
- [src/Core/Domain/Product/Pack/QueryResult/PackedProductDetails.php](src/Core/Domain/Product/Pack/QueryResult/PackedProductDetails.php)
- [src/Core/Domain/Product/Query/GetRelatedProducts.php](src/Core/Domain/Product/Query/GetRelatedProducts.php)
- [src/Core/Domain/Product/QueryHandler/GetRelatedProductsHandlerInterface.php](src/Core/Domain/Product/QueryHandler/GetRelatedProductsHandlerInterface.php)
- [src/Core/Domain/Product/QueryResult/ProductBasicInformation.php](src/Core/Domain/Product/QueryResult/ProductBasicInformation.php)
- [src/Core/Domain/Product/QueryResult/ProductForEditing.php](src/Core/Domain/Product/QueryResult/ProductForEditing.php)
- [src/Core/Domain/Product/QueryResult/ProductOptions.php](src/Core/Domain/Product/QueryResult/ProductOptions.php)
- [src/Core/Domain/Product/QueryResult/ProductPricesInformation.php](src/Core/Domain/Product/QueryResult/ProductPricesInformation.php)
- [src/Core/Domain/Product/QueryResult/RelatedProduct.php](src/Core/Domain/Product/QueryResult/RelatedProduct.php)
- [src/Core/Domain/Product/ValueObject/ProductCondition.php](src/Core/Domain/Product/ValueObject/ProductCondition.php)
- [src/Core/Domain/Product/ValueObject/ProductType.php](src/Core/Domain/Product/ValueObject/ProductType.php)
- [src/Core/Form/ChoiceProvider/ProductConditionChoiceProvider.php](src/Core/Form/ChoiceProvider/ProductConditionChoiceProvider.php)
- [src/PrestaShopBundle/Resources/config/services/adapter/product.yml](src/PrestaShopBundle/Resources/config/services/adapter/product.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/product/_pack.yml](src/PrestaShopBundle/Resources/config/services/adapter/product/_pack.yml)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/SearchCombinationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/SearchCombinationFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/CommonProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/CommonProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/RelatedProductsFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/RelatedProductsFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/SearchProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/SearchProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdatePackFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdatePackFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateShippingFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateShippingFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateTagsFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateTagsFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/ProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/ProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Product/Combination/search_combinations_for_association.feature](tests/Integration/Behaviour/Features/Scenario/Product/Combination/search_combinations_for_association.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/add_product.feature](tests/Integration/Behaviour/Features/Scenario/Product/add_product.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/search_products_for_association.feature](tests/Integration/Behaviour/Features/Scenario/Product/search_products_for_association.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_basic_information.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_basic_information.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_customization_fields.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_customization_fields.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_details.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_details.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_options.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_options.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_pack.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_pack.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_related_products.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_related_products.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_seo.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_seo.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_shipping.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_shipping.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_tags.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_tags.feature)
- [tests/Integration/Classes/WebserviceKeyTest.php](tests/Integration/Classes/WebserviceKeyTest.php)

</details>



## Purpose and Scope

Product Management encompasses the complete lifecycle of products in PrestaShop, from data modeling and storage to administration interfaces and frontend display. This system handles product creation, modification, pricing, categorization, inventory tracking, and presentation to customers.

This document provides an overview of the product management architecture. For detailed information about:
- Product data models and services, see [Product Data Model and Services](#3.1)
- Admin UI and form handling, see [Product Administration Interface](#3.2)
- Stock tracking and availability, see [Stock and Inventory Management](#3.3)
- Frontend display and templates, see [Product Display and Frontend Integration](#3.4)
- Pricing architecture and the modern calculator pipeline, see [Pricing Architecture](#3.5)
- Data persistence patterns, see [ObjectModel and ORM Layer](#2.1)
- Multi-shop configuration, see [Multi-Shop and Localization Architecture](#2.3)

---

## Core Product Architecture

### Product Class Hierarchy

The `Product` class extends `ObjectModel`, inheriting the Active Record pattern for database operations, validation, and lifecycle management. Products are stored in the `ps_product` table with associations to `ps_product_shop` (multi-shop data) and `ps_product_lang` (multilingual fields).

```mermaid
graph TB
    ObjectModel["ObjectModel<br/>classes/ObjectModel.php<br/>Base Active Record<br/>CRUD Operations"]
    Product["Product<br/>classes/Product.php<br/>$definition array"]
    Category["Category<br/>classes/Category.php<br/>Nested Set Model"]
    Manufacturer["Manufacturer<br/>classes/Manufacturer.php"]
    Supplier["Supplier<br/>classes/Supplier.php"]
    
    ObjectModel --> Product
    ObjectModel --> Category
    ObjectModel --> Manufacturer
    ObjectModel --> Supplier
    
    Product -.->|"Many-to-Many"| Category
    Product -.->|"Many-to-One"| Manufacturer
    Product -.->|"Many-to-Many"| Supplier
    
    DBProduct[("PREFIX_product<br/>Core Fields")]
    DBProductShop[("PREFIX_product_shop<br/>Shop-Specific Fields")]
    DBProductLang[("PREFIX_product_lang<br/>Multilingual Fields")]
    DBCategoryProduct[("PREFIX_category_product<br/>Association + Position")]
    
    Product --> DBProduct
    Product --> DBProductShop
    Product --> DBProductLang
    Product --> DBCategoryProduct
    Category --> DBCategoryProduct
```

**Sources**: [classes/Product.php:27-28](), [classes/ObjectModel.php:10-11](), [classes/Category.php:15-16](), [install-dev/data/db_structure.sql:77-81]()

---

## Product Definition Schema

The `Product::$definition` array declares the complete data structure, validation rules, and persistence configuration for products.

| Property Category | Storage Location | Key Fields |
|------------------|------------------|------------|
| **Core Fields** | `PREFIX_product` | `id_product`, `reference`, `ean13`, `isbn`, `upc`, `mpn`, `product_type`, `state` |
| **Shop Fields** | `PREFIX_product_shop` | `id_category_default`, `id_tax_rules_group`, `price`, `wholesale_price`, `ecotax`, `active`, `visibility`, `cache_default_attribute` |
| **Multilang Fields** | `PREFIX_product_lang` | `name`, `description`, `description_short`, `link_rewrite`, `meta_title`, `meta_description`, `available_now`, `available_later` |
| **Associations** | Various | `manufacturer`, `supplier`, `categories`, `stock_availables`, `attachments` |

**Field Type Examples**:
- `TYPE_INT`: `id_manufacturer`, `id_supplier`, `minimal_quantity` [classes/Product.php:40-75]()
- `TYPE_FLOAT`: `price`, `wholesale_price`, `weight`, `width`, `height`, `depth` [classes/Product.php:89-147]()
- `TYPE_BOOL`: `active`, `on_sale`, `online_only`, `show_price`, `available_for_order` [classes/Product.php:102-217]()
- `TYPE_STRING`: `reference`, `name`, `link_rewrite`, `condition`, `visibility` [classes/Product.php:58-223]()
- `TYPE_HTML`: `description`, `description_short` [classes/Product.php:61-64]()
- `TYPE_DATE`: `available_date`, `date_add`, `date_upd` [classes/Product.php:208-229]()

**Sources**: [classes/Product.php:27-236](), [classes/ObjectModel.php:15-23](), [classes/ObjectModel.php:104-105]()

---

## Product Types and Variants

PrestaShop supports distinct product types, each with specialized behavior and storage patterns. Modern implementation uses the `ProductType` value object.

```mermaid
graph LR
    subgraph "Product Types"
        Standard["TYPE_STANDARD<br/>ProductType::TYPE_STANDARD<br/>Simple Product"]
        Combinations["TYPE_COMBINATIONS<br/>ProductType::TYPE_COMBINATIONS<br/>Product with Attributes"]
        Pack["TYPE_PACK<br/>ProductType::TYPE_PACK<br/>Bundle of Products"]
        Virtual["TYPE_VIRTUAL<br/>ProductType::TYPE_VIRTUAL<br/>Downloadable Product"]
    end
    
    subgraph "Storage Tables"
        PSProduct[("PREFIX_product<br/>product_type field")]
        PSProductAttribute[("PREFIX_product_attribute<br/>Combination Data")]
        PSPack[("PREFIX_pack<br/>Pack Composition")]
        PSProductDownload[("PREFIX_product_download<br/>Virtual File Data")]
    end
    
    Standard --> PSProduct
    Combinations --> PSProduct
    Combinations --> PSProductAttribute
    Pack --> PSProduct
    Pack --> PSPack
    Virtual --> PSProduct
    Virtual --> PSProductDownload
```

**Type Constants**:
- `ProductType::TYPE_STANDARD`: Modern value object for standard products [classes/Product.php:16]()
- `ProductType::TYPE_COMBINATIONS`: Products with attribute variations [classes/Product.php:16]()
- `ProductType::TYPE_PACK`: Bundles of multiple products [classes/Product.php:16]()
- `ProductType::TYPE_VIRTUAL`: Downloadable products without shipping [classes/Product.php:16]()

**Combinations/Attributes**: Variations are stored in the `PREFIX_product_attribute` table. Each combination can have its own price, weight, and stock levels. The `Combination` class handles these entities.

**Sources**: [classes/Product.php:10-20](), [classes/Pack.php:1-5](), [install-dev/data/db_structure.sql:77-81]()

---

## Product Pricing Architecture

Product pricing involves base prices, tax calculations, specific prices (discounts), and context-dependent calculations. PrestaShop is migrating to a modern composable pricing system.

### Modern Pricing Pipeline

The new pricing architecture uses a calculator pipeline and value objects like `TaxablePrice`.

```mermaid
graph LR
    subgraph "Pricing Components"
        ProductCalculatorInterface["ProductCalculatorInterface<br/>PrestaShop\PrestaShop\Core\Pricing\Product\Calculator\ProductCalculatorInterface"]
        SpecificPrice["SpecificPrice<br/>classes/SpecificPrice.php"]
        TaxRulesGroup["TaxRulesGroup"]
    end

    subgraph "Data Transfer"
        ProductPrice["ProductPrice VO<br/>PrestaShop\PrestaShop\Core\Pricing\Product\ProductPrice"]
        TaxablePrice["TaxablePrice VO"]
    end

    ProductCalculatorInterface --> SpecificPrice
    ProductCalculatorInterface --> TaxRulesGroup
    ProductCalculatorInterface --> ProductPrice
    ProductPrice --> TaxablePrice
```

**Key Price Fields**:
- `price`: Base price excluding tax (stored in `PREFIX_product_shop`) [classes/Product.php:90]()
- `wholesale_price`: Purchase cost from supplier [classes/Product.php:99]()
- `unit_price`: Price per unit of measurement [classes/Product.php:111]()
- `ecotax`: Environmental tax amount [classes/Product.php:117]()
- `specificPrice`: Populated during price calculation [classes/Product.php:93]()

**Sources**: [classes/Product.php:89-117](), [classes/Product.php:22-23]()

---

## Category Association and Positioning

Products are associated with categories through a many-to-many relationship with positional ordering per category. Each product has a default category (`id_category_default`) used for canonical URLs.

### Category-Product Relationship

```mermaid
graph TB
    Product["Product<br/>id_product<br/>id_category_default"]
    Category["Category<br/>id_category<br/>Nested Set (nleft, nright)"]
    
    Product -->|"Many-to-Many"| CategoryProduct
    Category -->|"Many-to-Many"| CategoryProduct
    
    CategoryProduct["PREFIX_category_product<br/>id_category + id_product<br/>position field"]
    
    DefaultCat["Default Category<br/>Used for URLs<br/>Breadcrumbs"]
    Product -->|"id_category_default"| DefaultCat
```

**Key Category Attributes**:
- `id_parent`: Parent category ID [classes/Category.php:38]()
- `level_depth`: Depth in the category tree [classes/Category.php:44]()
- `nleft` / `nright`: Nested set model values for efficient tree traversal [classes/Category.php:47-50]()
- `id_category_default`: Product's primary category [classes/Product.php:46]()

**Sources**: [classes/Product.php:46-47](), [classes/Category.php:15-53](), [install-dev/data/db_structure.sql:77-81]()

---

## Modern Product Administration

The product administration interface uses Symfony forms with a CQRS pattern, separating read operations (Queries) from write operations (Commands). The `ProductFormDataProvider` orchestrates data retrieval.

### Product Form System Architecture

```mermaid
graph TB
    subgraph "Form Layer"
        ProductType["ProductType Form<br/>PrestaShopBundle\Form\Admin\Product\ProductType"]
        FormBuilder["FormBuilder Service"]
    end
    
    subgraph "Data Layer"
        DataProvider["ProductFormDataProvider<br/>PrestaShop\PrestaShop\Core\Form\IdentifiableObject\DataProvider\ProductFormDataProvider"]
        DataHandler["ProductFormDataHandler<br/>PrestaShop\PrestaShop\Core\Form\IdentifiableObject\Handler\ProductFormDataHandler"]
    end
    
    subgraph "CQRS Pattern"
        QueryBus["Query Bus"]
        CommandBus["Command Bus"]
        GetProductForEditing["GetProductForEditing Query<br/>PrestaShop\PrestaShop\Adapter\Product\Query\GetProductForEditing"]
        UpdateProductCommand["UpdateProductCommand<br/>PrestaShop\PrestaShop\Adapter\Product\Command\UpdateProductCommand"]
    end
    
    ProductType --> DataProvider
    ProductType --> DataHandler
    
    DataProvider --> QueryBus
    QueryBus --> GetProductForEditing
    
    DataHandler --> CommandBus
    CommandBus --> UpdateProductCommand
```

**Core Services**:
- `ProductFormDataProvider`: Loads data for the product form.
- `GetProductForEditingHandler`: Handles the retrieval query for product editing [src/Adapter/Product/QueryHandler/GetProductForEditingHandler.php:60-65]().
- `AddProductHandler`: Processes the add product command [src/PrestaShopBundle/Resources/config/services/adapter/product.yml:71-74]().
- `UpdateProductHandler`: Processes the update command.

**Sources**: [src/PrestaShopBundle/Resources/config/services/adapter/product.yml:60-170](), [src/Adapter/Product/QueryHandler/GetProductForEditingHandler.php:60-65](), [src/Adapter/Product/CommandHandler/AddProductHandler.php:1-5]()

---

## Product Hooks and Extensibility

PrestaShop's hook system allows modules to interact with product lifecycle events.

**Common Product Hooks**:
- `actionProductAdd`: Triggered after a product is created.
- `actionProductUpdate`: Triggered after a product is modified.
- `actionProductDelete`: Triggered before a product is removed.
- `displayAdminProductsExtra`: Allows modules to add extra tabs/content to the admin product form.

**Sources**: [classes/ObjectModel.php:11-12](), [src/PrestaShopBundle/Resources/config/services/adapter/product.yml:1-10]()

---

## Multi-Shop and Multi-Language Support

Products support both multi-shop and multi-language configurations via the `ObjectModel` and `Shop` systems.

**Multi-Shop Fields** (`PREFIX_product_shop`):
- `price`, `active`, `visibility`, `id_category_default`, `id_tax_rules_group`.

**Multi-Language Fields** (`PREFIX_product_lang`):
- `name`, `description`, `description_short`, `link_rewrite`, `meta_title`.

**Sources**: [classes/Product.php:58-64](), [classes/shop/Shop.php:141-182](), [classes/ObjectModel.php:27-30]()

---

## Search and Indexation

Products are indexed for search functionality. The `indexed` field tracks status, and the `Search` class handles keyword extraction.

**Key Search Components**:
- `Product::$indexed`: Boolean flag for search index status [classes/Product.php:219-220]()
- `Search`: Core class for search operations and index management [classes/Search.php:1-10]()
- `AdminSearchConfController`: Manages search configuration and weightings.

**Sources**: [classes/Product.php:219-220](), [classes/Search.php:1-10]()

---


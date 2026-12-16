<!-- source: DeepWiki mcp.deepwiki.com · repo bagisto/bagisto · page 5 Product System · fetched 2026-11-17 -->

# Product System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [UPGRADE.md](UPGRADE.md)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/simple.blade.php](packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/simple.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/virtual.blade.php](packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/virtual.blade.php)
- [packages/Webkul/Core/src/Core.php](packages/Webkul/Core/src/Core.php)
- [packages/Webkul/Product/src/Helpers/BundleOption.php](packages/Webkul/Product/src/Helpers/BundleOption.php)
- [packages/Webkul/Product/src/Helpers/ConfigurableOption.php](packages/Webkul/Product/src/Helpers/ConfigurableOption.php)
- [packages/Webkul/Product/src/Helpers/ProductType.php](packages/Webkul/Product/src/Helpers/ProductType.php)
- [packages/Webkul/Product/src/Helpers/Review.php](packages/Webkul/Product/src/Helpers/Review.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)
- [packages/Webkul/Product/src/Models/ProductFlat.php](packages/Webkul/Product/src/Models/ProductFlat.php)
- [packages/Webkul/Product/src/Type/AbstractType.php](packages/Webkul/Product/src/Type/AbstractType.php)
- [packages/Webkul/Product/src/Type/Bundle.php](packages/Webkul/Product/src/Type/Bundle.php)
- [packages/Webkul/Product/src/Type/Configurable.php](packages/Webkul/Product/src/Type/Configurable.php)
- [packages/Webkul/Product/src/Type/Downloadable.php](packages/Webkul/Product/src/Type/Downloadable.php)
- [packages/Webkul/Product/src/Type/Grouped.php](packages/Webkul/Product/src/Type/Grouped.php)
- [packages/Webkul/Product/src/Type/Simple.php](packages/Webkul/Product/src/Type/Simple.php)
- [packages/Webkul/Product/src/Type/Virtual.php](packages/Webkul/Product/src/Type/Virtual.php)
- [packages/Webkul/RMA/src/Resources/manifest.php](packages/Webkul/RMA/src/Resources/manifest.php)

</details>



This document covers Bagisto's comprehensive product management system, including product types, repository patterns, search functionality, administrative interfaces, and indexing mechanisms. The product system handles multiple product types (simple, configurable, bundle, grouped, downloadable, virtual, and booking) with support for both database and Elasticsearch-based search engines.

For details on specific components, see the following child pages:
- [Product Types and Polymorphism](#5.1) — Technical implementation of the various product types.
- [Product Repository and Search](#5.2) — Data access layer and search engine logic.
- [Elasticsearch Integration](#5.3) — Indexing and synchronization with Elasticsearch.
- [Catalog Management Forms](#5.4) — Admin interface and form rendering.
- [Attributes and Attribute Families](#5.5) — The EAV (Entity-Attribute-Value) system.

## Product Type Architecture

The product system is built around a flexible type-based architecture where all product types inherit from `AbstractType` [packages/Webkul/Product/src/Type/AbstractType.php:32](). Each product type implements specific behaviors for pricing, inventory management, cart preparation, and validation by overriding methods in the base class.

### Product Type Hierarchy

```mermaid
graph TB
    AbstractType["AbstractType<br/>Webkul\Product\Type\AbstractType"]
    
    AbstractType --> Simple["Simple<br/>Webkul\Product\Type\Simple"]
    AbstractType --> Configurable["Configurable<br/>Webkul\Product\Type\Configurable"]
    AbstractType --> Bundle["Bundle<br/>Webkul\Product\Type\Bundle"]
    AbstractType --> Grouped["Grouped<br/>Webkul\Product\Type\Grouped"]
    AbstractType --> Downloadable["Downloadable<br/>Webkul\Product\Type\Downloadable"]
    AbstractType --> Virtual["Virtual<br/>Webkul\Product\Type\Virtual"]
    
    Simple --> ConfigVariants["Product Variants<br/>Child products (parent_id)"]
    
    subgraph "Core Properties [AbstractType.php]"
        direction TB
        Stockable["isStockable"]
        Composite["isComposite"] 
        ShowQty["showQuantityBox"]
        HasVariants["hasVariants"]
    end
    
    subgraph "Business Logic [TypeInstance]"
        direction TB
        Pricing["getFinalPrice()"]
        Inventory["haveSufficientQuantity()"]
        CartPrep["prepareForCart()"]
        Validation["getTypeValidationRules()"]
    end
```

### Key Product Type Characteristics

| Product Type | Stockable | Composite | Has Variants | Show Quantity |
|--------------|-----------|-----------|--------------|---------------|
| Simple | ✓ | ✗ | ✗ | ✓ |
| Configurable | ✓ | ✓ | ✓ | ✓ |
| Bundle | ✗ | ✓ | ✗ | ✓ |
| Grouped | ✗ | ✓ | ✗ | ✗ |
| Downloadable | ✗ | ✗ | ✗ | ✗ |
| Virtual | ✗ | ✗ | ✗ | ✓ |

**Sources:** [packages/Webkul/Product/src/Type/AbstractType.php:42-95](), [packages/Webkul/Product/src/Type/Simple.php:25-32](), [packages/Webkul/Product/src/Type/Configurable.php:21-91](), [packages/Webkul/Product/src/Type/Bundle.php:23-63](), [packages/Webkul/Product/src/Type/Grouped.php:17-43](), [packages/Webkul/Product/src/Type/Downloadable.php:21-45]()

## Product Repository and Search Engine

The `ProductRepository` serves as the central data access layer. It supports a layered navigation system and can utilize different search engines (Database or Elasticsearch) to retrieve product collections [packages/Webkul/Product/src/Models/Product.php:25-26]().

### Search Engine Architecture

```mermaid
graph TB
    ProductRepository["ProductRepository<br/>Webkul\Product\Repositories\ProductRepository"]
    
    subgraph "Search Engines"
        DatabaseSearch["searchFromDatabase()<br/>MySQL Fulltext / Flat Table"]
        ElasticSearch["searchFromElastic()<br/>Elasticsearch Integration"]
    end
    
    subgraph "Data Sources"
        ProductTable["products table"]
        ProductFlat["product_flat table"]
        PriceIndices["product_price_indices"]
        InventoryIndices["product_inventory_indices"]
        ESIndex["Elasticsearch Index<br/>Per channel/locale"]
    end
    
    ProductRepository --> DatabaseSearch
    ProductRepository --> ElasticSearch
    
    DatabaseSearch --> ProductFlat
    DatabaseSearch --> PriceIndices
    
    ElasticSearch --> ESIndex
```

For details, see [Product Repository and Search](#5.2) and [Elasticsearch Integration](#5.3).

## Catalog Management Forms

The admin interface provides comprehensive catalog management through Blade/Vue hybrid forms. The product edit page dynamically renders attribute groups based on the assigned `AttributeFamily` [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php:146-160]().

### Admin Form Architecture

```mermaid
graph TB
    subgraph "Blade Templates"
        ProductEdit["catalog/products/edit.blade.php"]
        CategoryEdit["catalog/categories/edit.blade.php"]
    end
    
    subgraph "Vue Components"
        VProduct["v-product-form"]
        VMedia["x-admin::media.images"]
    end
    
    subgraph "Logic Controllers"
        ProductController["ProductController<br/>Webkul\Admin\Http\Controllers\Catalog\ProductController"]
    end
    
    ProductEdit --> VProduct
    VProduct --> VMedia
    ProductEdit --> ProductController
```

### Multi-Channel and Locale Support
The product system is deeply integrated with the multi-channel architecture. Products can be enabled/disabled per channel and translated per locale [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php:63-138](). The `Core` helper is used to resolve the requested channel and locale context during editing [packages/Webkul/Core/src/Core.php:137-286]().

For details, see [Catalog Management Forms](#5.4).

## Attributes and Attribute Families

Bagisto uses an EAV (Entity-Attribute-Value) system to allow flexible product data structures. Attributes are grouped into families, which are then assigned to products [packages/Webkul/Product/src/Models/Product.php:73-76]().

- **Attributes**: Individual data points (e.g., color, size, SKU).
- **Attribute Families**: Sets of attributes (e.g., "Clothing" family contains size and material).
- **Attribute Values**: The actual data stored for a specific product and attribute [packages/Webkul/Product/src/Models/Product.php:89-92]().

For details, see [Attributes and Attribute Families](#5.5).

## Product Indexing System

To ensure high performance, Bagisto utilizes indexing for prices and inventory. The `ProductPriceIndex` and `ProductInventoryIndex` tables store pre-calculated data to avoid complex joins during storefront rendering [packages/Webkul/Product/src/Models/Product.php:111-124]().

When Elasticsearch is enabled, the system synchronizes these indices into Elasticsearch documents organized by channel and locale.

**Sources:** [packages/Webkul/Product/src/Models/Product.php:111-124](), [CHANGELOG.md:15-20](), [UPGRADE.md:32-36]()

---


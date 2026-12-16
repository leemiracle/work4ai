<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 7 Product Management · fetched 2026-11-17 -->

# Product Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/src/Filament/Resources/ProductResource.php](plugins/webkul/accounts/src/Filament/Resources/ProductResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource.php)
- [plugins/webkul/inventories/src/Models/Product.php](plugins/webkul/inventories/src/Models/Product.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/ProductResource.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/ProductResource.php)
- [plugins/webkul/products/resources/lang/ar/filament/resources/product.php](plugins/webkul/products/resources/lang/ar/filament/resources/product.php)
- [plugins/webkul/products/resources/lang/en/filament/resources/product.php](plugins/webkul/products/resources/lang/en/filament/resources/product.php)
- [plugins/webkul/products/resources/lang/es/filament/resources/category.php](plugins/webkul/products/resources/lang/es/filament/resources/category.php)
- [plugins/webkul/products/resources/lang/es/filament/resources/packaging.php](plugins/webkul/products/resources/lang/es/filament/resources/packaging.php)
- [plugins/webkul/products/resources/lang/es/filament/resources/product.php](plugins/webkul/products/resources/lang/es/filament/resources/product.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource.php](plugins/webkul/products/src/Filament/Resources/ProductResource.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Tables/ProductsTable.php](plugins/webkul/products/src/Filament/Resources/ProductResource/Tables/ProductsTable.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/CreateProduct.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/CreateProduct.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/EditProduct.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/EditProduct.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ListProducts.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ListProducts.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageAttributes.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageAttributes.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageMoves.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageMoves.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageVariants.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageVariants.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ViewProduct.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ViewProduct.php)

</details>



## Purpose and Scope

Product Management defines sellable items, services, raw materials, and their variants within AureusERP. It serves as a foundational catalog integrated across Sales, Purchase, Inventory, Manufacturing, and Accounting modules. 

The core resource classes and models manage product definitions, pricing, tracking modes, and relationships:
- `Webkul\Product\Filament\Resources\ProductResource` [plugins/webkul/products/src/Filament/Resources/ProductResource.php:21-22]()
- `Webkul\Inventory\Models\Product` [plugins/webkul/inventories/src/Models/Product.php:27-28]()
- Cluster-specific product resources in Invoices, Inventory, Sales, and Purchasing plugins [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/ProductResource.php:24-25](), [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource.php:21-22](), [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource.php:23-24](), [plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource.php:24-25]()

This page provides a high-level overview. For deep technical configurations, see [Product Configuration](#7.1). For variant management, see [Product Attributes and Variants](#7.2).

### Product Resource Inheritance Hierarchy

```mermaid
graph TB
    subgraph "Base Product Package"
        BaseProductResource["Webkul\Product\Filament\Resources\ProductResource"]
        BaseProduct["Webkul\Product\Models\Product"]
    end

    subgraph "Plugin Extensions"
        InventoryProduct["Webkul\Inventory\Models\Product"]
        InventoryProductResource["Webkul\Inventory\Filament\Clusters\Products\Resources\ProductResource"]
        InvoiceProductResource["Webkul\Invoice\Filament\Clusters\Vendors\Resources\ProductResource"]
        SaleProductResource["Webkul\Sale\Filament\Clusters\Products\Resources\ProductResource"]
        PurchaseProductResource["Webkul\Purchase\Filament\Admin\Clusters\Products\Resources\ProductResource"]
    end

    BaseProduct --> InventoryProduct
    BaseProductResource --> InventoryProductResource
    BaseProductResource --> InvoiceProductResource
    BaseProductResource --> SaleProductResource
    BaseProductResource --> PurchaseProductResource
```

Sources: [plugins/webkul/products/src/Filament/Resources/ProductResource.php:21-22](), [plugins/webkul/inventories/src/Models/Product.php:27-28](), [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/ProductResource.php:24-25](), [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource.php:21-22](), [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource.php:23-24](), [plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource.php:24-25]()

---

## 7.1 Product Configuration

Product configuration encompasses core attributes, types (`ProductType` enum), units of measure (UOM), storable flags (`is_storable`), barcode uniqueness constraints, packaging, categories, and price lists. Products are organized through Filament forms, infolists, and tables (`ProductForm`, `ProductInfolist`, `ProductsTable`).

The base resource handles dynamic UOM defaulting based on product type (such as resolving working hours for services via `getDefaultUomIdByProductType`) and merges custom form/table fields [plugins/webkul/products/src/Filament/Resources/ProductResource.php:58-141]().

For detailed documentation on form sections, UOM resolution logic, barcode validation, and pricing configurations, see [Product Configuration](#7.1).

Sources: [plugins/webkul/products/src/Filament/Resources/ProductResource.php:13-19](), [plugins/webkul/products/src/Filament/Resources/ProductResource.php:58-141]()

---

## 7.2 Product Attributes and Variants

Products support configurable variants through parent-child relationships where `is_configurable` enables attribute mapping and variant generation. The subsystem manages attributes via `AttributeResource`, specialized pages like `ManageAttributes` and `ManageVariants`, actions like `GenerateVariantsAction`, registry tracking via `ProductUsageRegistry`, and safety guards such as `VariantInUseException`.

Modules like Sales extend variant management by conditionally enforcing settings checks (e.g., `ProductSettings::enable_variants`) in classes such as `ManageVariants` [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageVariants.php:9-26]().

For detailed information on attribute management, variant generation workflows, and usage protections, see [Product Attributes and Variants](#7.2).

Sources: [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageVariants.php:9-26](), [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/ProductResource.php:50-51]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo saleor/saleor · page 7 Product Management · fetched 2026-11-17 -->

# Product Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [conftest.py](conftest.py)
- [saleor/graphql/checkout/tests/test_checkout.py](saleor/graphql/checkout/tests/test_checkout.py)
- [saleor/graphql/checkout/types.py](saleor/graphql/checkout/types.py)
- [saleor/graphql/core/tests/test_file_validation.py](saleor/graphql/core/tests/test_file_validation.py)
- [saleor/graphql/core/validators/file.py](saleor/graphql/core/validators/file.py)
- [saleor/graphql/order/tests/benchmark/test_order.py](saleor/graphql/order/tests/benchmark/test_order.py)
- [saleor/graphql/order/types.py](saleor/graphql/order/types.py)
- [saleor/graphql/product/bulk_mutations/product_bulk_create.py](saleor/graphql/product/bulk_mutations/product_bulk_create.py)
- [saleor/graphql/product/mutations/product/product_media_create.py](saleor/graphql/product/mutations/product/product_media_create.py)
- [saleor/graphql/product/resolvers.py](saleor/graphql/product/resolvers.py)
- [saleor/graphql/product/schema.py](saleor/graphql/product/schema.py)
- [saleor/graphql/product/tests/mutations/test_product_bulk_create.py](saleor/graphql/product/tests/mutations/test_product_bulk_create.py)
- [saleor/graphql/product/tests/mutations/test_product_media_create.py](saleor/graphql/product/tests/mutations/test_product_media_create.py)
- [saleor/graphql/product/types/products.py](saleor/graphql/product/types/products.py)
- [saleor/graphql/product/utils.py](saleor/graphql/product/utils.py)
- [saleor/graphql/schema.graphql](saleor/graphql/schema.graphql)
- [saleor/graphql/shop/tests/benchmark/test_homepage.py](saleor/graphql/shop/tests/benchmark/test_homepage.py)
- [saleor/graphql/shop/types.py](saleor/graphql/shop/types.py)
- [saleor/menu/migrations/0001_initial.py](saleor/menu/migrations/0001_initial.py)
- [saleor/menu/models.py](saleor/menu/models.py)
- [saleor/page/models.py](saleor/page/models.py)
- [saleor/product/__init__.py](saleor/product/__init__.py)
- [saleor/product/error_codes.py](saleor/product/error_codes.py)
- [saleor/product/migrations/0203_alter_productmedia_external_url.py](saleor/product/migrations/0203_alter_productmedia_external_url.py)
- [saleor/product/migrations/0205_merge_20260615_1308.py](saleor/product/migrations/0205_merge_20260615_1308.py)
- [saleor/product/models.py](saleor/product/models.py)
- [saleor/site/models.py](saleor/site/models.py)
- [saleor/tests/fixtures.py](saleor/tests/fixtures.py)
- [saleor/thumbnail/__init__.py](saleor/thumbnail/__init__.py)
- [saleor/thumbnail/tests/test_utils.py](saleor/thumbnail/tests/test_utils.py)
- [saleor/thumbnail/tests/test_views.py](saleor/thumbnail/tests/test_views.py)
- [saleor/thumbnail/utils.py](saleor/thumbnail/utils.py)
- [saleor/thumbnail/views.py](saleor/thumbnail/views.py)

</details>



## Purpose and Scope

The product management system serves as the foundation for the Saleor e-commerce catalog. It manages the lifecycle of products, variants, categories, and collections, while coordinating complex features like digital content delivery, gift card issuance, and media handling. This system is designed for multi-channel operations, allowing distinct pricing, availability, and attributes across different sales channels.

For detailed technical implementation of sub-systems, see the following child pages:
- **[Digital Products](#7.1)**: Covers modern digital content delivery, access control, and the transition away from legacy digital tables.
- **[Gift Cards](#7.2)**: Details the gift card lifecycle, including race-safe balance adjustments and the bearer instrument security model.
- **[Product Export and Media](#7.3)**: Explains CSV data export, thumbnail generation pipelines, and media upload management.

## Product Catalog Architecture

Saleor's catalog is structured around a hierarchy of `ProductType`, `Product`, and `ProductVariant`. This structure is further organized by `Category` (a tree structure) and `Collection` (flat groupings).

```mermaid
graph TD
    subgraph "Catalog Hierarchy"
        ProductType["ProductType<br/>product/models.py"]
        Product["Product<br/>product/models.py"]
        ProductVariant["ProductVariant<br/>product/models.py"]
    end
    
    subgraph "Organization"
        Category["Category (MPTT)<br/>product/models.py"]
        Collection["Collection<br/>product/models.py"]
    end

    subgraph "Channel & Pricing"
        ProductListing["ProductChannelListing<br/>product/models.py"]
        VariantListing["ProductVariantChannelListing<br/>product/models.py"]
    end

    ProductType --> Product
    Product --> ProductVariant
    Category -.-> Product
    Collection -.-> Product
    Product --- ProductListing
    ProductVariant --- VariantListing
```
Sources: [saleor/product/models.py:57-205]()

### Core Data Entities

The catalog relies on several key Django models to maintain data integrity and searchability:

| Model | Role | Key Features |
| :--- | :--- | :--- |
| `ProductType` | Defines common attributes for a group of products. | `kind` (Normal/GiftCard), `is_shipping_required`. [saleor/product/models.py:127-145]() |
| `Product` | The base entity for a catalog item. | `search_document`, `search_vector` for GIN indexing. [saleor/product/models.py:176-202]() |
| `ProductVariant` | The stock-keeping unit (SKU) that customers purchase. | `sku`, `track_inventory`, `quantity_limit_per_checkout`. [saleor/product/models.py:255-290]() |
| `Category` | Hierarchical organization using MPTT. | `parent` relationship, `slug` uniqueness. [saleor/product/models.py:57-84]() |

## Pricing and Availability

Saleor uses a channel-centric approach to pricing. Prices are not stored on the `Product` or `ProductVariant` models directly but in specific "Listing" models that link variants to `Channel` entities.

```mermaid
graph LR
    subgraph "Code Entities"
        PV["ProductVariant"]
        PVCL["ProductVariantChannelListing"]
        CH["Channel"]
    end

    subgraph "Pricing Logic"
        Price["price_amount"]
        Cost["cost_price_amount"]
        Preorder["preorder_threshold"]
    end

    PV --> PVCL
    CH --> PVCL
    PVCL --> Price
    PVCL --> Cost
    PVCL --> Preorder
```
Sources: [saleor/graphql/product/types/products.py:168-196](), [saleor/product/models.py:20-22]()

### Stock and Inventory
Inventory is managed via `Warehouse` and `Stock` models. The system supports stock reservations to prevent overselling during high-traffic checkout flows. Availability is calculated dynamically based on channel-warehouse mappings.

Sources: [saleor/graphql/product/types/products.py:122-130](), [saleor/site/models.py:83-86]()

## Digital Products and Gift Cards

Saleor handles non-physical goods through specialized logic within the product system.

*   **Digital Products**: Managed via the `ProductType` and `ProductVariant` models. Saleor has transitioned from legacy `DigitalContent` tables to a more streamlined approach. For details on how digital files are served via secure tokens, see **[Digital Products](#7.1)**.
*   **Gift Cards**: Represented as a specific `ProductTypeKind`. Unlike standard products, gift cards have a balance lifecycle and are treated as bearer instruments. For the security model and balance management, see **[Gift Cards](#7.2)**.

Sources: [saleor/product/models.py:130-133](), [saleor/site/models.py:95-104](), [CHANGELOG.md:23-24]()

## Media and Content Management

The product catalog includes support for multiple media types, including images and external URLs (e.g., video). 

*   **Media Handling**: `ProductMedia` objects are associated with products and can be assigned to specific variants.
*   **Thumbnails**: Saleor utilizes an on-the-fly thumbnail generation system to serve optimized images.
*   **Exports**: Catalog data can be exported to CSV files for external processing.

For implementation details on the media pipeline and export tasks, see **[Product Export and Media](#7.3)**.

Sources: [saleor/graphql/product/types/products.py:135-138](), [saleor/graphql/product/schema.py:46-53]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Products and Variants · fetched 2026-11-17 -->

# Products and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/collection.e2e-spec.ts](packages/core/e2e/collection.e2e-spec.ts)
- [packages/core/e2e/fixtures/test-plugins/list-query-plugin.ts](packages/core/e2e/fixtures/test-plugins/list-query-plugin.ts)
- [packages/core/e2e/list-query-builder.e2e-spec.ts](packages/core/e2e/list-query-builder.e2e-spec.ts)
- [packages/core/e2e/product-channel.e2e-spec.ts](packages/core/e2e/product-channel.e2e-spec.ts)
- [packages/core/e2e/product-option.e2e-spec.ts](packages/core/e2e/product-option.e2e-spec.ts)
- [packages/core/e2e/product.e2e-spec.ts](packages/core/e2e/product.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/collection.resolver.ts](packages/core/src/api/resolvers/admin/collection.resolver.ts)
- [packages/core/src/api/resolvers/admin/product-option.resolver.ts](packages/core/src/api/resolvers/admin/product-option.resolver.ts)
- [packages/core/src/api/resolvers/admin/product.resolver.ts](packages/core/src/api/resolvers/admin/product.resolver.ts)
- [packages/core/src/api/resolvers/entity/collection-entity.resolver.ts](packages/core/src/api/resolvers/entity/collection-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/country-entity.resolver.ts](packages/core/src/api/resolvers/entity/country-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-products.resolver.ts](packages/core/src/api/resolvers/shop/shop-products.resolver.ts)
- [packages/core/src/api/schema/admin-api/collection.api.graphql](packages/core/src/api/schema/admin-api/collection.api.graphql)
- [packages/core/src/api/schema/admin-api/product-option-group.api.graphql](packages/core/src/api/schema/admin-api/product-option-group.api.graphql)
- [packages/core/src/api/schema/admin-api/product.api.graphql](packages/core/src/api/schema/admin-api/product.api.graphql)
- [packages/core/src/api/schema/common/common-types.graphql](packages/core/src/api/schema/common/common-types.graphql)
- [packages/core/src/common/types/common-types.ts](packages/core/src/common/types/common-types.ts)
- [packages/core/src/entity/product-variant/product-variant.entity.ts](packages/core/src/entity/product-variant/product-variant.entity.ts)
- [packages/core/src/entity/product/product.entity.ts](packages/core/src/entity/product/product.entity.ts)
- [packages/core/src/service/helpers/list-query-builder/connection-utils.ts](packages/core/src/service/helpers/list-query-builder/connection-utils.ts)
- [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts](packages/core/src/service/helpers/list-query-builder/list-query-builder.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-channel-param.ts](packages/core/src/service/helpers/list-query-builder/parse-channel-param.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-filter-params.spec.ts](packages/core/src/service/helpers/list-query-builder/parse-filter-params.spec.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-filter-params.ts](packages/core/src/service/helpers/list-query-builder/parse-filter-params.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-sort-params.spec.ts](packages/core/src/service/helpers/list-query-builder/parse-sort-params.spec.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-sort-params.ts](packages/core/src/service/helpers/list-query-builder/parse-sort-params.ts)
- [packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts](packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts)
- [packages/core/src/service/services/collection.service.ts](packages/core/src/service/services/collection.service.ts)
- [packages/core/src/service/services/product-option-group.service.ts](packages/core/src/service/services/product-option-group.service.ts)
- [packages/core/src/service/services/product-option.service.ts](packages/core/src/service/services/product-option.service.ts)
- [packages/core/src/service/services/product-variant.service.ts](packages/core/src/service/services/product-variant.service.ts)
- [packages/core/src/service/services/product.service.ts](packages/core/src/service/services/product.service.ts)

</details>



This document explains the Product and ProductVariant data model in Vendure's catalog system. It covers the entity relationships, option groups, multi-channel assignment, pricing strategy, and the GraphQL API for managing products.

For information about organizing products into collections using filters, see [Collections and Filters](#4.2.2). For inventory tracking and stock management, see [Stock Management](#4.3).

## Overview

Vendure uses a two-tier product model where a `Product` represents a general item (e.g., "T-Shirt"), while `ProductVariant` entities represent specific purchasable SKUs (e.g., "T-Shirt, Red, Medium"). This model accommodates products with multiple options (size, color, material) while maintaining a single product entity for management purposes.

Each ProductVariant can have:
- Channel-specific pricing in multiple currencies via `ProductVariantPrice` [packages/core/src/entity/product-variant/product-variant-price.entity.ts]()
- Stock levels tracked per location via `StockLevel` [packages/core/src/service/services/product-variant.service.ts:84]()
- Unique SKU, assets, and translations
- Options selected from `ProductOptionGroup` entities [packages/core/src/entity/product-option-group/product-option-group.entity.ts]()

Sources: [packages/core/src/entity/product/product.entity.ts](), [packages/core/src/entity/product-variant/product-variant.entity.ts]()

## Product-Variant Entity Model

The relationship between catalog entities is managed through TypeORM decorators and the `TransactionalConnection` [packages/core/src/connection/transactional-connection.ts]().

"Product Catalog Entity Relationship"
```mermaid
erDiagram
    Product ||--o{ ProductVariant : "has variants"
    Product ||--o{ ProductOptionGroup : "defines"
    Product ||--o{ ProductTranslation : "translates"
    Product }o--o{ FacetValue : "categorized by"
    Product }o--o{ Channel : "assigned to"
    Product }o--o{ Asset : "has"
    
    ProductVariant ||--o{ ProductVariantTranslation : "translates"
    ProductVariant ||--o{ ProductVariantPrice : "priced in"
    ProductVariant ||--o{ StockLevel : "stocked at"
    ProductVariant }o--o{ ProductOption : "combines"
    ProductVariant }o--o{ FacetValue : "categorized by"
    ProductVariant }o--o{ Channel : "assigned to"
    ProductVariant }o--o{ Asset : "has"
    ProductVariant }o--|| TaxCategory : "taxed by"
    
    ProductOptionGroup ||--o{ ProductOption : "contains"
    ProductOptionGroup ||--o{ ProductOptionGroupTranslation : "translates"
    
    ProductVariantPrice }o--|| Channel : "for channel"
    
    Collection }o--o{ ProductVariant : "includes"
```

Sources: [packages/core/src/entity/product/product.entity.ts](), [packages/core/src/entity/product-variant/product-variant.entity.ts](), [packages/core/src/entity/product-option-group/product-option-group.entity.ts](), [packages/core/src/entity/product-variant/product-variant-price.entity.ts]()

## Product Entity

The `Product` entity represents a high-level catalog item. It does not directly track price or stock—those are managed at the variant level.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | ID | Primary identifier |
| `enabled` | boolean | Whether product is active |
| `slug` | string | URL-friendly identifier (translatable) |
| `name` | string | Product name (translatable) |
| `description` | string | Product description (translatable) |
| `featuredAsset` | Asset | Primary image |
| `assets` | Asset[] | Additional images |
| `variants` | ProductVariant[] | All product variants |
| `optionGroups` | ProductOptionGroup[] | Available option groups |
| `facetValues` | FacetValue[] | Classification facets |
| `channels` | Channel[] | Assigned channels |
| `translations` | ProductTranslation[] | Localized content |

Sources: [packages/core/src/entity/product/product.entity.ts:1-100]()

### Soft Deletion

Products use soft deletion—the `deletedAt` timestamp marks deleted products without removing data. Queries automatically filter soft-deleted products using `where: { deletedAt: IsNull() }` [packages/core/src/service/services/product.service.ts:111]().

Sources: [packages/core/src/service/services/product.service.ts:111-143]()

## ProductVariant Entity

The `ProductVariant` entity represents a specific purchasable item with a unique SKU. Variants are the atomic unit for pricing, inventory, and ordering.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | ID | Primary identifier |
| `productId` | ID | Parent product reference |
| `enabled` | boolean | Whether variant is purchasable |
| `sku` | string | Stock keeping unit (unique) |
| `name` | string | Variant name (translatable) |
| `options` | ProductOption[] | Selected options (e.g., "Red", "Large") |
| `facetValues` | FacetValue[] | Variant-specific facets |
| `featuredAsset` | Asset | Primary image |
| `assets` | Asset[] | Additional images |
| `taxCategory` | TaxCategory | Tax classification |
| `productVariantPrices` | ProductVariantPrice[] | Channel/currency prices |
| `stockLevels` | StockLevel[] | Stock per location |
| `channels` | Channel[] | Assigned channels |
| `trackInventory` | GlobalFlag | Whether to track stock |
| `outOfStockThreshold` | number | Minimum stock before unavailable |

Sources: [packages/core/src/entity/product-variant/product-variant.entity.ts:1-150]()

### Price Resolution

Prices are resolved at query time based on the request's channel and currency. The `ProductVariantEntityResolver` handles these fields lazily [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts:49-67]().

"ProductVariant Price Resolution Flow"
```mermaid
graph TD
    Request["GraphQL Request (ctx.channelId, ctx.currency)"]
    Resolver["ProductVariantEntityResolver"]
    PriceField["@ResolveField price()"]
    Service["ProductVariantService.hydratePriceFields()"]
    PVP["ProductVariantPrice lookup"]
    TaxCalc["ProductPriceApplicator"]
    Result["price, priceWithTax, currencyCode"]
    
    Request --> Resolver
    Resolver --> PriceField
    PriceField --> Service
    Service --> PVP
    Service --> TaxCalc
    PVP --> Result
    TaxCalc --> Result
```

Sources: [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts:49-75](), [packages/core/src/service/services/product-variant.service.ts:131-146](), [packages/core/src/service/helpers/product-price-applicator/product-price-applicator.ts]()

## Product Options and Option Groups

Products can have configurable options organized into `ProductOptionGroup` entities. Each group contains multiple `ProductOption` choices. ProductVariants select one option from each group.

### Structure

"Option and Variant Mapping"
```mermaid
graph LR
    Product["Product: T-Shirt"]
    SizeGroup["ProductOptionGroup: Size"]
    ColorGroup["ProductOptionGroup: Color"]
    Small["ProductOption: Small"]
    Medium["ProductOption: Medium"]
    Large["ProductOption: Large"]
    Red["ProductOption: Red"]
    Blue["ProductOption: Blue"]
    
    Variant1["ProductVariant: T-Shirt-S-Red<br/>SKU: TSHIRT-S-R"]
    Variant2["ProductVariant: T-Shirt-M-Blue<br/>SKU: TSHIRT-M-B"]
    
    Product --> SizeGroup
    Product --> ColorGroup
    SizeGroup --> Small
    SizeGroup --> Medium
    SizeGroup --> Large
    ColorGroup --> Red
    ColorGroup --> Blue
    
    Variant1 -.selects.-> Small
    Variant1 -.selects.-> Red
    Variant2 -.selects.-> Medium
    Variant2 -.selects.-> Blue
```

Sources: [packages/core/src/entity/product-option-group/product-option-group.entity.ts](), [packages/core/src/entity/product-option/product-option.entity.ts]()

### Adding and Removing Option Groups

Option groups are managed through `ProductService`:

- **Add:** `addOptionGroupToProduct` - Associates an existing option group with a product [packages/core/src/service/services/product.service.ts:72]().
- **Remove:** `removeOptionGroupFromProduct` - Removes the group. If variants use options from this group, it returns `ProductOptionInUseError` [packages/core/src/service/services/product.service.ts:20]().

Sources: [packages/core/src/service/services/product.service.ts:20](), [packages/core/src/service/services/product-option-group.service.ts]()

## Multi-Channel Product Assignment

Products and variants can be assigned to multiple channels independently. When a product is assigned to a channel, its variants are typically assigned as well via the `AssignProductsToChannelInput` [packages/core/src/service/services/product.service.ts:3]().

### Assignment Operations

| Operation | Description | Service Method |
|-----------|-------------|----------------|
| Assign Products to Channel | Assigns product + all variants | `ProductService.assignProductsToChannel()` [packages/core/src/service/services/product.service.ts:3]() |
| Remove Products from Channel | Removes product + all variants | `ProductService.removeProductsFromChannel()` [packages/core/src/service/services/product.service.ts:9]() |
| Assign Variants to Channel | Assigns only specific variants | `ProductVariantService.assignProductVariantsToChannel()` [packages/core/src/service/services/product-variant.service.ts:3]() |
| Remove Variants from Channel | Removes only specific variants | `ProductVariantService.removeProductVariantsFromChannel()` [packages/core/src/service/services/product-variant.service.ts:11]() |

Sources: [packages/core/src/service/services/product.service.ts:3-10](), [packages/core/src/service/services/product-variant.service.ts:3-12]()

### Channel-Specific Visibility

"Multi-Channel Visibility Logic"
```mermaid
graph TB
    DefaultChannel["Default Channel (T_1)"]
    SecondChannel["Second Channel (T_2)"]
    
    Product["Product: Laptop"]
    Variant1["Variant 1: 8GB"]
    Variant2["Variant 2: 16GB"]
    
    DefaultChannel -.assigned.-> Product
    DefaultChannel -.assigned.-> Variant1
    DefaultChannel -.assigned.-> Variant2
    
    SecondChannel -.assigned.-> Product
    SecondChannel -.assigned.-> Variant1
    
    Query1["Query from Default Channel<br/>Returns: Both variants"]
    Query2["Query from Second Channel<br/>Returns: Only Variant 1"]
    
    Product --> Query1
    Product --> Query2
    Variant1 --> Query1
    Variant2 --> Query1
    Variant1 --> Query2
```

When querying from a non-default channel, only entities assigned to that channel are visible [packages/core/e2e/product-channel.e2e-spec.ts:152-167]().

Sources: [packages/core/src/api/resolvers/entity/product-entity.resolver.ts](), [packages/core/e2e/product-channel.e2e-spec.ts:172-188]()

## Pricing System

### ProductVariantPrice Entity

Prices are associate a price with a specific variant, channel, and currency [packages/core/src/entity/product-variant/product-variant-price.entity.ts]().

| Property | Type | Description |
|----------|------|-------------|
| `variantId` | ID | Reference to ProductVariant |
| `channelId` | ID | Channel this price applies to |
| `price` | Money | Base price (integer, smallest currency unit) |
| `currencyCode` | CurrencyCode | Currency (USD, EUR, GBP, etc.) |

Sources: [packages/core/src/entity/product-variant/product-variant-price.entity.ts]()

### Creating and Updating Prices

Prices are managed through `ProductVariantService`. The service publishes `ProductVariantPriceEvent` when changes occur [packages/core/src/service/services/product-variant.service.ts:46]().

Sources: [packages/core/src/service/services/product-variant.service.ts:46]()

## Product Translations

Products and variants support multi-language content through translation entities like `ProductTranslation` [packages/core/src/entity/product/product-translation.entity.ts]() and `ProductVariantTranslation` [packages/core/src/entity/product-variant/product-variant-translation.entity.ts]().

"Translation Resolution Process"
```mermaid
graph LR
    Product["Product (Base)"]
    EnTrans["ProductTranslation (en)"]
    DeTrans["ProductTranslation (de)"]
    
    Product --> EnTrans
    Product --> DeTrans
    
    Query["Query with languageCode: de"]
    Result["Translated Product (de)"]
    
    Query --> Product
    Product --> Result
```

Sources: [packages/core/src/service/helpers/translator/translator.service.ts](), [packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts]()

## GraphQL Operations

### List Query Building

The `ListQueryBuilder` is the core utility for fetching paginated lists of products and variants [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts:136](). It dynamically generates SQL based on `ListQueryOptions` [packages/core/src/common/types/common-types.ts:19]().

"ListQueryBuilder Implementation"
```mermaid
graph TD
    Resolver["ProductResolver.products()"]
    Service["ProductService.findAll()"]
    LQB["ListQueryBuilder.build()"]
    Parser["parseFilterParams()"]
    Sorter["parseSortParams()"]
    TypeORM["TypeORM SelectQueryBuilder"]
    
    Resolver --> Service
    Service --> LQB
    LQB --> Sorter
    LQB --> Parser
    Parser --> TypeORM
```

Sources: [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts:136-200](), [packages/core/src/service/helpers/list-query-builder/parse-filter-params.ts:96-120](), [packages/core/src/service/services/product.service.ts:75-124]()

### Filtering and Sorting

Vendure allows complex filtering on products, including filtering by SKUs of related variants [packages/core/src/service/services/product.service.ts:96]() and facet values [packages/core/src/service/services/product.service.ts:92]().

| Filter Field | Mapping | Description |
|--------------|---------|-------------|
| `facetValueId` | `facetValues.id` | Filters products/variants by assigned facets [packages/core/src/service/services/product.service.ts:92]() |
| `sku` | `variants.sku` | Filters products by variant SKU [packages/core/src/service/services/product.service.ts:96]() |
| `optionGroupId` | `optionGroups.id` | Filters products by option groups [packages/core/src/service/services/product.service.ts:103]() |

Sources: [packages/core/src/service/services/product.service.ts:81-105](), [packages/core/src/service/helpers/list-query-builder/parse-filter-params.ts:132-158]()

## Product-Collection Relationship

Products are organized into `Collection` entities through their variants. The `CollectionService` manages these relationships and uses a job queue to update variant assignments when filters change [packages/core/src/service/services/collection.service.ts:127-145]().

"Collection Filter Job Queue"
```mermaid
graph LR
    EventBus["EventBus (ProductEvent)"]
    Subscriber["CollectionService.onModuleInit()"]
    Queue["JobQueue (apply-collection-filters)"]
    Worker["CollectionService.applyCollectionFilters()"]
    
    EventBus --> Subscriber
    Subscriber --> Queue
    Queue --> Worker
```

Sources: [packages/core/src/service/services/collection.service.ts:104-145](), [packages/core/src/entity/collection/collection.entity.ts]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Collections and Filters · fetched 2026-11-17 -->

# Collections and Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/common/src/shared-types.ts](packages/common/src/shared-types.ts)
- [packages/core/e2e/collection.e2e-spec.ts](packages/core/e2e/collection.e2e-spec.ts)
- [packages/core/e2e/fixtures/e2e-products-collections.csv](packages/core/e2e/fixtures/e2e-products-collections.csv)
- [packages/core/e2e/product-channel.e2e-spec.ts](packages/core/e2e/product-channel.e2e-spec.ts)
- [packages/core/e2e/product-option.e2e-spec.ts](packages/core/e2e/product-option.e2e-spec.ts)
- [packages/core/e2e/product.e2e-spec.ts](packages/core/e2e/product.e2e-spec.ts)
- [packages/core/e2e/shipping-method.e2e-spec.ts](packages/core/e2e/shipping-method.e2e-spec.ts)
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
- [packages/core/src/api/schema/admin-api/collection-admin.type.graphql](packages/core/src/api/schema/admin-api/collection-admin.type.graphql)
- [packages/core/src/api/schema/admin-api/collection.api.graphql](packages/core/src/api/schema/admin-api/collection.api.graphql)
- [packages/core/src/api/schema/admin-api/product-option-group.api.graphql](packages/core/src/api/schema/admin-api/product-option-group.api.graphql)
- [packages/core/src/api/schema/admin-api/product.api.graphql](packages/core/src/api/schema/admin-api/product.api.graphql)
- [packages/core/src/common/configurable-operation.ts](packages/core/src/common/configurable-operation.ts)
- [packages/core/src/config/promotion/promotion-action.ts](packages/core/src/config/promotion/promotion-action.ts)
- [packages/core/src/config/promotion/promotion-condition.ts](packages/core/src/config/promotion/promotion-condition.ts)
- [packages/core/src/config/shipping-method/default-shipping-calculator.ts](packages/core/src/config/shipping-method/default-shipping-calculator.ts)
- [packages/core/src/config/shipping-method/default-shipping-eligibility-checker.ts](packages/core/src/config/shipping-method/default-shipping-eligibility-checker.ts)
- [packages/core/src/config/shipping-method/shipping-calculator.ts](packages/core/src/config/shipping-method/shipping-calculator.ts)
- [packages/core/src/config/shipping-method/shipping-eligibility-checker.ts](packages/core/src/config/shipping-method/shipping-eligibility-checker.ts)
- [packages/core/src/entity/promotion/promotion.entity.ts](packages/core/src/entity/promotion/promotion.entity.ts)
- [packages/core/src/entity/shipping-method/shipping-method.entity.ts](packages/core/src/entity/shipping-method/shipping-method.entity.ts)
- [packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts](packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts)
- [packages/core/src/service/helpers/shipping-calculator/shipping-calculator.ts](packages/core/src/service/helpers/shipping-calculator/shipping-calculator.ts)
- [packages/core/src/service/services/collection.service.ts](packages/core/src/service/services/collection.service.ts)
- [packages/core/src/service/services/product-option-group.service.ts](packages/core/src/service/services/product-option-group.service.ts)
- [packages/core/src/service/services/product-option.service.ts](packages/core/src/service/services/product-option.service.ts)
- [packages/core/src/service/services/product-variant.service.ts](packages/core/src/service/services/product-variant.service.ts)
- [packages/core/src/service/services/product.service.ts](packages/core/src/service/services/product.service.ts)

</details>



This document describes the Collection system in Vendure, focusing on how Collections dynamically group ProductVariants using configurable filters. For information about product catalog management, see [Products and Variants](). For search functionality powered by collection data, see [Elasticsearch Plugin]().

## Purpose and Scope

Collections in Vendure provide a hierarchical system for organizing products into logical groups. Unlike static assignments, Collections use **configurable filters** to automatically determine membership based on product or variant attributes. This document covers:

- Collection entity structure and relationships
- The `CollectionFilter` system and built-in filter types
- The job queue-based filter application mechanism
- API operations for creating, updating, and managing collections
- Technical implementation details of filter evaluation using CTEs

---

## Collection Entity Architecture

Collections are organized in a tree structure with a single root collection per channel. Each collection can have child collections and dynamically includes `ProductVariant` entities based on its configured filters.

### Collection Hierarchy

```mermaid
graph TD
    Root["Root Collection<br/>(isRoot: true)"]
    Electronics["Electronics Collection"]
    Computers["Computers Collection"]
    Pear["Pear Collection"]
    
    Root --> Electronics
    Electronics --> Computers
    Computers --> Pear
    
    Electronics -.filters.-> FV1["facetValueCollectionFilter"]
    Computers -.filters.-> FV2["facetValueCollectionFilter"]
    Pear -.filters.-> FV3["facetValueCollectionFilter"]
    
    Electronics -.contains.-> V1["ProductVariants<br/>matching filters"]
    Computers -.contains.-> V2["ProductVariants<br/>matching filters + parent filters"]
    Pear -.contains.-> V3["ProductVariants<br/>matching filters + ancestor filters"]
```
Sources: [packages/core/src/entity/collection/collection.entity.ts:1-120](), [packages/core/e2e/collection.e2e-spec.ts:122-227]()

### Key Collection Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `ID` | Unique identifier |
| `name` | `string` | Localized collection name |
| `slug` | `string` | URL-safe identifier (per language) |
| `filters` | `ConfigurableOperation[]` | Filter definitions for this collection |
| `inheritFilters` | `boolean` | Whether to apply ancestor filters |
| `parent` | `Collection` | Parent collection in hierarchy |
| `children` | `Collection[]` | Child collections |
| `productVariants` | `ProductVariant[]` | Variants that match filters (many-to-many) |
| `isPrivate` | `boolean` | Hidden from Shop API if true |
| `isRoot` | `boolean` | True only for root collection |

Sources: [packages/core/src/entity/collection/collection.entity.ts:1-120](), [packages/core/src/service/services/collection.service.ts:36-80]()

---

## Collection Filter System

Filters are `ConfigurableOperation` objects that define the criteria for `ProductVariant` inclusion. Each filter provides a `code`, `args`, and an `apply` method that modifies a TypeORM `QueryBuilder`.

### Filter Execution Flow

```mermaid
graph LR
    Collection["Collection Entity"]
    Filters["filters:<br/>ConfigurableOperation[]"]
    AncestorFilters["Ancestor Filters<br/>(if inheritFilters=true)"]
    QueryBuilder["TypeORM QueryBuilder"]
    FilterTypes["CollectionFilter Implementations"]
    Results["Matching ProductVariant IDs"]
    
    Collection --> Filters
    Collection --> AncestorFilters
    Filters --> FilterTypes
    AncestorFilters --> FilterTypes
    FilterTypes --> QueryBuilder
    QueryBuilder --> Results
    
    FilterTypes -.examples.-> FVFilter["facetValueCollectionFilter"]
    FilterTypes -.examples.-> ProdFilter["productIdCollectionFilter"]
    FilterTypes -.examples.-> VarFilter["variantIdCollectionFilter"]
    FilterTypes -.examples.-> NameFilter["variantNameCollectionFilter"]
```
Sources: [packages/core/src/service/services/collection.service.ts:685-715](), [packages/core/e2e/collection.e2e-spec.ts:4-10]()

### Built-in Filter Types

1.  **`facetValueCollectionFilter`**: Matches variants with specific `FacetValue` assignments. Supports `containsAny` logic. [[packages/core/e2e/collection.e2e-spec.ts:131-145]()]
2.  **`productIdCollectionFilter`**: Matches variants belonging to specific products. [[packages/core/e2e/collection.e2e-spec.ts:7]()]
3.  **`variantIdCollectionFilter`**: Directly matches specific variant IDs. [[packages/core/e2e/collection.e2e-spec.ts:8]()]
4.  **`variantNameCollectionFilter`**: Matches variants by name pattern. [[packages/core/e2e/collection.e2e-spec.ts:9]()]

### ConfigurableOperation and Args
When stored in the database, filter arguments are JSON-encoded strings. The `ConfigArgService` handles the parsing and validation of these arguments against the `ConfigurableOperationDefinition`.

Sources: [packages/core/src/service/services/collection.service.ts:661-671](), [packages/core/src/service/helpers/config-arg/config-arg.service.ts:1-50]()

---

## Filter Application Job Queue

Collection filters are applied asynchronously via a dedicated job queue to prevent performance degradation during large catalog updates.

### Job Queue Architecture

```mermaid
graph TB
    Triggers["Filter Application Triggers"]
    Queue["JobQueue:<br/>apply-collection-filters"]
    Worker["Job Processor"]
    Collections["Collection Entities"]
    Variants["ProductVariant Relations"]
    Events["CollectionModificationEvent"]
    
    T1["Collection Create/Update"] --> Triggers
    T2["Product/Variant Update<br/>(ProductEvent, ProductVariantEvent)"] --> Triggers
    T3["Manual Trigger"] --> Triggers
    
    Triggers --> Queue
    Queue --> Worker
    Worker --> Process["applyCollectionFiltersInternal()"]
    Process --> CTE["CTE Queries<br/>(_filtered_variants,<br/>_existing_variants)"]
    CTE --> Add["Add New Variants"]
    CTE --> Remove["Remove Old Variants"]
    Add --> Variants
    Remove --> Variants
    Worker --> Events
    Events --> Plugins["Search Indexing / Cache Invalidation"]
```
Sources: [packages/core/src/service/services/collection.service.ts:127-191](), [packages/core/src/service/services/collection.service.ts:644-659]()

### Automatic Re-application
The `CollectionService` listens for `ProductEvent` and `ProductVariantEvent`. When product data changes, it triggers the `apply-collection-filters` queue to ensure memberships are up-to-date.

```typescript
// Debounced event subscription in CollectionService
const productEvents$ = this.eventBus.ofType(ProductEvent);
const variantEvents$ = this.eventBus.ofType(ProductVariantEvent);

merge(productEvents$, variantEvents$)
    .pipe(debounceTime(50))
    .subscribe(async event => {
        await this.triggerApplyFiltersJob(event.ctx);
    });
```
Sources: [packages/core/src/service/services/collection.service.ts:104-126]()

### ApplyCollectionFiltersJobData
The job payload contains the target collection IDs. An empty array indicates that all collections in the channel should be re-evaluated.

Sources: [packages/core/src/service/services/collection.service.ts:58-69](), [packages/core/src/service/services/collection.service.ts:135-144]()

---

## Creating and Managing Collections

### Collection Mutations
- **`createCollection`**: Creates a new collection and queues an initial filter application job. [[packages/core/src/service/services/collection.service.ts:486-516]()]
- **`updateCollection`**: Updates collection metadata. If filters are modified, a job is queued for that specific collection. [[packages/core/src/service/services/collection.service.ts:518-545]()]
- **`moveCollection`**: Changes the parent or position of a collection in the hierarchy. [[packages/core/src/service/services/collection.service.ts:568-614]()]

### Preview System
The `previewCollectionVariants` query allows administrators to see which variants would match a set of filters before persisting the collection. It uses the same underlying filter logic but does not write to the database.

Sources: [packages/core/src/service/services/collection.service.ts:446-484](), [packages/core/src/api/resolvers/admin/collection.resolver.ts:88-93]()

---

## Technical Implementation Details

### CTE-Based Filter Application
The core logic in `applyCollectionFiltersInternal` uses Common Table Expressions (CTEs) to calculate the delta between the current variants in a collection and the variants that match the filters.

1.  **`_filtered_variants`**: A CTE representing all variant IDs matching the current filter set.
2.  **`_existing_variants`**: A CTE representing all variant IDs currently associated with the collection.
3.  **`toAdd`**: Result of `_filtered_variants` EXCEPT `_existing_variants`.
4.  **`toRemove`**: Result of `_existing_variants` EXCEPT `_filtered_variants`.

Sources: [packages/core/src/service/services/collection.service.ts:685-794]()

### Performance Controls
- **Chunking**: When adding or removing large numbers of variants, the service processes them in chunks (default 5000) to avoid database parameter limits. [[packages/core/src/service/services/collection.service.ts:761-781]()]
- **`applyAllFiltersOnProductUpdates`**: A flag that can be toggled to disable automatic background updates during bulk operations like CSV imports. [[packages/core/src/service/services/collection.service.ts:616-633]()]

### Multi-Channel Assignment
Collections can be assigned to multiple channels. When a collection is evaluated, the filters are applied within the context of the specific channel's `ProductVariant` availability.

Sources: [packages/core/src/service/services/collection.service.ts:914-999](), [packages/core/src/api/schema/admin-api/collection.api.graphql:86-94]()

---

## CollectionModificationEvent

When the membership of a collection changes, a `CollectionModificationEvent` is fired. This is a critical integration point for the **Elasticsearch Plugin**, which uses this event to trigger partial re-indexing of affected variants.

Sources: [packages/core/src/service/services/collection.service.ts:178-185](), [packages/core/src/event-bus/events/collection-modification-event.ts:1-20]()

---


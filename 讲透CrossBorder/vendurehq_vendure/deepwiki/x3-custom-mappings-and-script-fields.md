<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Custom Mappings and Script Fields · fetched 2026-11-17 -->

# Custom Mappings and Script Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/default-search-plugin.e2e-spec.ts](packages/core/e2e/default-search-plugin.e2e-spec.ts)
- [packages/core/e2e/fixtures/e2e-products-default-search.csv](packages/core/e2e/fixtures/e2e-products-default-search.csv)
- [packages/core/src/plugin/default-search-plugin/api/api-extensions.ts](packages/core/src/plugin/default-search-plugin/api/api-extensions.ts)
- [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts](packages/core/src/plugin/default-search-plugin/default-search-plugin.ts)
- [packages/core/src/plugin/default-search-plugin/entities/search-index-item.entity.ts](packages/core/src/plugin/default-search-plugin/entities/search-index-item.entity.ts)
- [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts](packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts)
- [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts](packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts)
- [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts](packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-common.ts](packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-common.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts](packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/types.ts](packages/core/src/plugin/default-search-plugin/types.ts)
- [packages/core/src/service/services/search.service.ts](packages/core/src/service/services/search.service.ts)

</details>



The `DefaultSearchPlugin` provides a full-text search implementation based on the underlying database (SQL). While it does not use the same architecture as the Elasticsearch plugin, it supports extending the search index through its own mechanisms, including custom database columns and search strategies.

## Overview

The `DefaultSearchPlugin` uses a dedicated database entity, `SearchIndexItem`, to store searchable product data. Customization involves:
1.  **Enabling optional core fields** (e.g., stock status, currency codes) via plugin initialization options.
2.  **Implementing custom Search Strategies** to modify how data is retrieved, filtered, or ranked.
3.  **Extending the GraphQL schema** to expose additional search filters and results.

Sources: [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:38-69](), [packages/core/src/plugin/default-search-plugin/entities/search-index-item.entity.ts:1-20]()

## Search Index Architecture

The search index is maintained by the `SearchIndexService`, which coordinates updates via a job queue. The `IndexerController` performs the actual database operations, transforming `Product` and `ProductVariant` entities into `SearchIndexItem` rows.

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Event System"
        PE["ProductEvent"]
        PVE["ProductVariantEvent"]
    end

    subgraph "Indexing Layer"
        SIS["SearchIndexService"]
        JQ["JobQueue: update-search-index"]
        IC["IndexerController"]
    end

    subgraph "Storage"
        SII["SearchIndexItem Entity"]
        DB[("Database Table: search_index_item")]
    end

    PE --> SIS
    PVE --> SIS
    SIS -- "add job" --> JQ
    JQ -- "process" --> IC
    IC -- "save/delete" --> SII
    SII --> DB
```

Sources: [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:119-133](), [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts:27-66](), [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:83-121]()

## Customizing the Search Index

### Optional Core Mappings
The `DefaultSearchPlugin` allows enabling specific fields that are not indexed by default to save space and improve performance. These are configured via `DefaultSearchPluginInitOptions`.

| Option | Effect | Code Reference |
| :--- | :--- | :--- |
| `indexStockStatus` | Adds `inStock` column to `SearchIndexItem` and `inStock` filter to GraphQL. | [packages/core/src/plugin/default-search-plugin/types.ts:15-24]() |
| `indexCurrencyCode` | Adds `currencyCode` column to `SearchIndexItem` for multi-currency search support. | [packages/core/src/plugin/default-search-plugin/types.ts:25-34]() |

When enabled, the plugin dynamically adds these columns to the `SearchIndexItem` entity using TypeORM metadata modification during the `init` phase.

Sources: [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:107-116](), [packages/core/src/plugin/default-search-plugin/api/api-extensions.ts:1-15]()

### Custom Search Strategies

To implement advanced logic (similar to "Script Fields" in Elasticsearch), you can provide a custom `SearchStrategy`. This strategy defines how `SearchInput` is converted into SQL queries.

```mermaid
graph LR
    subgraph "GraphQL Input"
        SI["SearchInput"]
    end

    subgraph "Strategy Logic"
        PSS["PostgresSearchStrategy"]
        MSS["MysqlSearchStrategy"]
        SSS["SqliteSearchStrategy"]
        CSS["CustomSearchStrategy"]
    end

    subgraph "Execution"
        QB["TypeORM QueryBuilder"]
        RES["SearchResult[]"]
    end

    SI --> CSS
    CSS -- "applyTermAndFilters()" --> QB
    QB --> RES
```

Sources: [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy.ts:1-25](), [packages/core/src/plugin/default-search-plugin/types.ts:51-133]()

#### Implementing a Strategy
A custom strategy must implement the `SearchStrategy` interface. This allows you to override:
*   `getSearchResults`: The core logic for fetching items.
*   `getTotalCount`: Logic for pagination.
*   `getFacetValueIds` / `getCollectionIds`: Logic for aggregating facet/collection counts.

**Example: Custom Ranking Logic**
In the `PostgresSearchStrategy`, ranking is computed using `ts_rank_cd`. A custom strategy could modify this to include custom field weighting.

Sources: [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:182-195](), [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts:180-195]()

## Data Flow: Entity to Index

The `IndexerController` is responsible for fetching the necessary relations and mapping them to the search index.

### Relation Hydration
When indexing, the following relations are loaded to ensure all searchable data is available:
*   **Product Relations:** `translations`, `featuredAsset`, `facetValues`, `channels`.
*   **Variant Relations:** `taxCategory`, `productVariantPrices`, `collections`, and `product` (including its own translations and facets).

Sources: [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:42-66]()

### Mapping Logic
The `saveVariants` method in `IndexerController` (called during reindexing) iterates through variants and populates the `SearchIndexItem`. It handles:
1.  **Price Application:** Uses `ProductPriceApplicator` to calculate prices for the specific channel.
2.  **Asset Preview:** Extracts focal points and preview URLs.
3.  **Translation Management:** Selects the correct translation based on the `RequestContext`.

Sources: [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:106-112](), [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:19-68]()

## GraphQL Extensions

The `DefaultSearchPlugin` extends the core GraphQL schema based on its configuration.

### Stock Status Extension
If `indexStockStatus` is true, the `stockStatusExtension` is applied. This adds the `inStock` field to the `SearchInput` and `SearchResult` types.

```graphql
extend input SearchInput {
    inStock: Boolean
}

extend type SearchResult {
    inStock: Boolean
}
```

Sources: [packages/core/src/plugin/default-search-plugin/api/api-extensions.ts:1-15](), [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:83-92]()

## Reindexing Process

Reindexing is an asynchronous operation handled by the `JobQueue`. It involves:
1.  **Deletion:** Removing all existing `SearchIndexItem` entries for the current channel.
2.  **Batching:** Fetching variants in batches (default `BATCH_SIZE = 1000`) to prevent memory exhaustion.
3.  **Progress Tracking:** Updating the job progress as each batch is processed.

Sources: [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:41-41](), [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:83-121]()

## Comparison with Elasticsearch

| Feature | Default Search Plugin | Elasticsearch Plugin |
| :--- | :--- | :--- |
| **Storage** | SQL Table (`search_index_item`) | Elasticsearch Index |
| **Custom Fields** | Requires DB migration & custom strategy | `customProductMappings` in config |
| **Computed Fields** | Custom SQL in Search Strategy | `scriptFields` (Painless scripts) |
| **Performance** | Good for small/medium catalogs | Optimized for massive catalogs |

Sources: [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:38-50](), [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:113-137]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Elasticsearch Configuration · fetched 2026-11-17 -->

# Elasticsearch Configuration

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



## Purpose and Scope

The `DefaultSearchPlugin` provides full-text product search capabilities by leveraging the native full-text search features of the underlying database (MySQL, PostgreSQL, or SQLite). This document explains the configuration options, index management, and search strategies used by the plugin.

For information on the Elasticsearch-specific plugin (which is a separate package from the core `DefaultSearchPlugin` discussed here), refer to the `@vendure/elasticsearch-plugin` documentation.

---

## Configuration Object Structure

The `DefaultSearchPlugin` is initialized via the `init()` static method, which accepts a `DefaultSearchPluginInitOptions` object. These options control indexing behavior, database schema extensions, and search strategies.

```mermaid
graph TB
    subgraph "Initialization Flow"
        UserOptions["DefaultSearchPluginInitOptions"]
        InitMethod["DefaultSearchPlugin.init(options)<br/>[default-search-plugin.ts:107-116]"]
        PluginDecorator["@VendurePlugin Decorator<br/>[default-search-plugin.ts:70-95]"]
    end

    subgraph "State Management"
        StaticOptions["DefaultSearchPlugin.options<br/>[default-search-plugin.ts:97]"]
        PluginInitOptions["PLUGIN_INIT_OPTIONS Provider<br/>[default-search-plugin.ts:77]"]
    end

    UserOptions --> InitMethod
    InitMethod --> StaticOptions
    StaticOptions --> PluginInitOptions
    PluginInitOptions --> PluginDecorator
```

**Sources:** [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:70-116](), [packages/core/src/plugin/default-search-plugin/types.ts:15-134]()

---

## Configuration Options

The `DefaultSearchPluginInitOptions` interface defines the behavior of the search index and the query execution.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `indexStockStatus` | `boolean` | `false` | If true, adds an `inStock` column to the index and allows filtering by stock status [types.ts:24](). |
| `indexCurrencyCode` | `boolean` | `false` | If true, adds a `currencyCode` column to the index [types.ts:34](). |
| `bufferUpdates` | `boolean` | `false` | If true, index updates are buffered and must be run manually via the Admin API [types.ts:49](). |
| `searchStrategy` | `SearchStrategy` | `undefined` | Allows providing a custom implementation for query building and execution [types.ts:133](). |

### Index Stock Status
When `indexStockStatus` is enabled, the plugin dynamically adds `inStock` columns to the `SearchIndexItem` entity and extends the GraphQL schema to include an `inStock` filter in the `SearchInput` [default-search-plugin.ts:109-111]().

**Sources:** [packages/core/src/plugin/default-search-plugin/types.ts:15-134](), [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:107-116]()

---

## Indexing and Data Flow

The search index is maintained in a dedicated database table represented by the `SearchIndexItem` entity. This table acts as a flattened, denormalized view of products and variants optimized for search.

### Index Entity Structure
The `SearchIndexItem` contains fields such as `productName`, `sku`, `price`, `facetValueIds`, and `collectionIds` [search-index-item.entity.ts:1-100]().

### Search Index Lifecycle
The index is updated reactively based on events published to the `EventBus`.

```mermaid
sequenceDiagram
    participant EB as EventBus
    participant SP as DefaultSearchPlugin
    participant SIS as SearchIndexService
    participant JQ as JobQueue
    participant IC as IndexerController

    EB->>SP: ProductEvent / AssetEvent / etc.
    SP->>SIS: updateProduct(ctx, product) [default-search-plugin.ts:124]
    SIS->>JQ: add('update-product', data) [search-index.service.ts:74]
    Note over JQ: Job processed by worker
    JQ->>IC: updateProduct(data) [search-index.service.ts:37]
    IC->>IC: saveVariants(ctx, variants) [indexer.controller.ts:163]
```

**Sources:** [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:119-180](), [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts:22-67](), [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:70-121]()

---

## Search Strategies

The plugin abstracts database-specific full-text search logic into `SearchStrategy` implementations. At runtime, the `FulltextSearchService` selects the appropriate strategy based on the configured database driver [fulltext-search.service.ts:113-137]().

### Strategy Selection

| Database Type | Strategy Class | Implementation Details |
|---------------|----------------|------------------------|
| PostgreSQL | `PostgresSearchStrategy` | Uses `tsvector` and `ts_rank_cd` for weighted full-text search [postgres-search-strategy.ts:28](). |
| MySQL / MariaDB | `MysqlSearchStrategy` | Uses `MATCH...AGAINST` in boolean mode with weighted scoring [mysql-search-strategy.ts:28](). |
| SQLite / SQL.js | `SqliteSearchStrategy` | Uses weighted `LIKE` operators as a fallback for missing native FTS [sqlite-search-strategy.ts:30](). |

### Custom Strategy Implementation
Developers can provide a custom strategy by implementing the `SearchStrategy` interface. This requires defining methods for retrieving results, counts, and facet/collection distributions.

```typescript
export interface SearchStrategy {
    init(injector: Injector): void | Promise<void>;
    getSearchResults(ctx: RequestContext, input: SearchInput, enabledOnly: boolean): Promise<SearchResult[]>;
    getTotalCount(ctx: RequestContext, input: SearchInput, enabledOnly: boolean): Promise<number>;
    getFacetValueIds(ctx: RequestContext, input: SearchInput, enabledOnly: boolean): Promise<Map<ID, number>>;
    getCollectionIds(ctx: RequestContext, input: SearchInput, enabledOnly: boolean): Promise<Map<ID, number>>;
}
```

**Sources:** [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:113-142](), [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy.ts:1-20]()

---

## Search Query Construction

When a search is performed via the `search` GraphQL query, the `FulltextSearchService` delegates the execution to the active `SearchStrategy`.

### Code Entity Mapping
The following diagram bridges the high-level search request to the specific code entities involved in building the SQL query.

```mermaid
graph TD
    subgraph "GraphQL API Space"
        Query["Query.search(input)"]
        Resolver["ShopFulltextSearchResolver<br/>[fulltext-search.resolver.ts]"]
    end

    subgraph "Service Space"
        SearchSvc["SearchService.reindex()<br/>[search.service.ts:28]"]
        FTSvc["FulltextSearchService.search()<br/>[fulltext-search.service.ts:51]"]
    end

    subgraph "Strategy Space (Postgres Example)"
        Strategy["PostgresSearchStrategy<br/>[postgres-search-strategy.ts:28]"]
        ApplyFilters["applyTermAndFilters()<br/>[postgres-search-strategy.ts:156]"]
        MapResult["mapToSearchResult()<br/>[search-strategy-utils.ts:19]"]
    end

    Query --> Resolver
    Resolver --> FTSvc
    FTSvc --> Strategy
    Strategy --> ApplyFilters
    ApplyFilters --> MapResult
```

### Term Weighting
Strategies typically apply different weights to matches depending on the field. For example, in the `SqliteSearchStrategy`:
- **SKU match**: Weight 10 [sqlite-search-strategy.ts:170]()
- **Product Name match**: Weight 3 [sqlite-search-strategy.ts:171]()
- **Description match**: Weight 1 [sqlite-search-strategy.ts:173]()

**Sources:** [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:51-64](), [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts:165-185](), [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:182-200]()

---

## Index Maintenance

### Reindexing
A full reindex can be triggered via the `reindex` mutation. This process:
1. Deletes all existing `SearchIndexItem` entries for the current channel [indexer.controller.ts:93]().
2. Iterates through all `ProductVariants` in batches (default `BATCH_SIZE = 1000`) [indexer.controller.ts:41, 96]().
3. Hydrates necessary relations (translations, prices, channels, facets) [indexer.controller.ts:50-66]().
4. Saves the new index items to the database [indexer.controller.ts:106]().

### Job Progress Tracking
Reindexing jobs report progress to the `JobQueue`. The `jobWithProgress` helper maps the `Observable` stream from the `IndexerController` to the `Job.setProgress()` method [search-index.service.ts:153-170]().

**Sources:** [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:83-121](), [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts:153-170]()

---


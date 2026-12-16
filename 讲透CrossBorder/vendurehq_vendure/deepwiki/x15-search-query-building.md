<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Search Query Building · fetched 2026-11-17 -->

# Search Query Building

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

This document explains the search query building process in the `DefaultSearchPlugin`. Unlike the Elasticsearch plugin, which builds complex JSON query bodies, the `DefaultSearchPlugin` leverages the full-text search capabilities of the underlying database (MySQL, PostgreSQL, or SQLite) by constructing TypeORM `SelectQueryBuilder` instances.

The core logic resides in the `FulltextSearchService` and its database-specific `SearchStrategy` implementations. These strategies transform a GraphQL `SearchInput` into SQL queries that filter, sort, and aggregate product data stored in the `SearchIndexItem` entity.

## Overview

When a search request is received, the `FulltextSearchService` delegates the execution to a `SearchStrategy`. This strategy is responsible for:

- Building the base SQL query against the `SearchIndexItem` table. [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:90-93]()
- Applying full-text search terms using database-specific syntax (e.g., `MATCH...AGAINST` for MySQL or `tsvector` for Postgres). [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts:180-188]()
- Filtering by FacetValue IDs, Collection IDs, and Stock Status. [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts:148-185]()
- Handling product grouping (`groupByProduct`). [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:94-99]()
- Mapping raw database rows back to GraphQL `SearchResult` types. [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:19-68]()

**Sources:** [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:30-46](), [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy.ts:1-20]()

## Architecture and Data Flow

The following diagram illustrates how a GraphQL search request flows through the system to produce a database query.

### Search Execution Flow

```mermaid
graph TB
    subgraph "GraphQL API"
        ShopQuery["Shop API search"]
        AdminQuery["Admin API search"]
    end
    
    subgraph "FulltextSearchService"
        FSS_Search["search()"]
        FSS_Facets["facetValues()"]
        FSS_Collections["collections()"]
    end
    
    subgraph "Search Strategies"
        StrategyInterface["SearchStrategy Interface"]
        MySQL["MysqlSearchStrategy"]
        Postgres["PostgresSearchStrategy"]
        SQLite["SqliteSearchStrategy"]
    end
    
    subgraph "Database Layer"
        Table["SearchIndexItem Entity"]
        TypeORM["TypeORM SelectQueryBuilder"]
    end
    
    ShopQuery --> FSS_Search
    AdminQuery --> FSS_Search
    
    FSS_Search --> StrategyInterface
    FSS_Facets --> StrategyInterface
    FSS_Collections --> StrategyInterface
    
    StrategyInterface -.-> MySQL
    StrategyInterface -.-> Postgres
    StrategyInterface -.-> SQLite
    
    MySQL --> TypeORM
    Postgres --> TypeORM
    SQLite --> TypeORM
    
    TypeORM --> Table
```

**Sources:** [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:51-101](), [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:113-137]()

## The SearchStrategy Interface

Every database-specific strategy must implement the `SearchStrategy` interface. This ensures a consistent internal API for the `FulltextSearchService`.

| Method | Purpose |
|--------|---------|
| `getSearchResults` | Returns an array of `SearchResult` items based on filters and terms. |
| `getTotalCount` | Returns the total number of matching items (ignoring pagination). |
| `getFacetValueIds` | Returns a Map of FacetValue IDs and their occurrence counts. |
| `getCollectionIds` | Returns a Map of Collection IDs and their occurrence counts. |

**Sources:** [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy.ts:1-20]()

## Database-Specific Implementations

### PostgreSQL Search Strategy

The `PostgresSearchStrategy` uses PostgreSQL's `tsvector` and `ts_rank_cd` for weighted full-text searching.

- **Ranking:** It calculates a `score` based on matches in SKU (weight 10), Product Name (weight 2), and Description (weight 1). [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:185-195]()
- **Language:** It applies language constraints to ensure results match the requested `LanguageCode` or fall back to the default. [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:126-163]()

### MySQL Search Strategy

The `MysqlSearchStrategy` uses MySQL's `MATCH...AGAINST` in `BOOLEAN MODE`.

- **Score Calculation:** It combines `LIKE` for SKU prefix matching with `MATCH` scores for product names and descriptions. [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts:180-195]()
- **Aggregation:** It uses `GROUP_CONCAT` to aggregate FacetValue and Collection IDs for efficient counting. [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts:47-49]()

### SQLite Search Strategy

The `SqliteSearchStrategy` provides a simpler implementation for development environments.

- **Implementation:** Since SQLite lacks advanced full-text indexing by default in many distributions, it uses weighted `LIKE "%term%"` clauses. [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts:168-175]()
- **Ranking:** It manually calculates a score using `CASE` statements within the SQL query. [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts:170-173]()

**Sources:** [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:28-36](), [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts:28-36](), [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts:30-38]()

## Query Components

### Term Matching

Term matching is applied via the `applyTermAndFilters` private method in each strategy. It handles the conversion of a natural language string into a database query clause.

- **Min Length:** Terms shorter than 2 characters are ignored to prevent performance degradation. [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:29]()
- **Operator:** Most strategies split the term by whitespace and apply a logical AND between words. [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:173-179]()

### Facet and Collection Filtering

Filtering by FacetValues or Collections involves checking the comma-separated strings stored in the `SearchIndexItem`.

- **MySQL/Postgres:** Use `si.facetValueIds LIKE :id` or specific array functions. [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts:217-235]()
- **Logical Operators:** Supports `AND` (must match all provided IDs) and `OR` (must match at least one). [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:213-238]()

### Grouping and Pagination

- **Grouping:** If `groupByProduct` is true, the query selects aggregate values (like `MIN(price)` and `MAX(price)`) and groups by `productId`. [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:94-99]()
- **Pagination:** Standard SQL `LIMIT` (`take`) and `OFFSET` (`skip`) are applied to the final query. [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:123-125]()

**Sources:** [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:87-89](), [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:160-171]()

## Mapping Results

After the database returns raw rows, the `mapToSearchResult` utility converts them into the `SearchResult` interface expected by the GraphQL API.

### Code Entity Mapping

```mermaid
graph LR
    Raw["Raw Database Row"]
    Mapper["mapToSearchResult()"]
    SR["SearchResult Object"]
    
    Raw -->|si_sku| SR
    Raw -->|si_productName| SR
    Raw -->|minPrice / maxPrice| SR
    Raw -->|si_facetValueIds| SR
```

This mapping handles:
- **Price logic:** Determining if a single price or a price range should be returned based on grouping. [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:20-27]()
- **Assets:** Parsing focal points and IDs for product and variant images. [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:29-42]()
- **Collections/Facets:** Splitting the comma-separated ID strings back into arrays. [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:57-60]()

**Sources:** [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:19-68]()

---


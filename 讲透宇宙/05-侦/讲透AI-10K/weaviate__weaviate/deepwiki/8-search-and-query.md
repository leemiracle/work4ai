<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · page 8 Search and Query · fetched 2026-11-19 -->

# Search and Query

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/handlers/graphql/descriptions/explore.go](adapters/handlers/graphql/descriptions/explore.go)
- [adapters/handlers/graphql/local/aggregate/helpers_for_test.go](adapters/handlers/graphql/local/aggregate/helpers_for_test.go)
- [adapters/handlers/graphql/local/common_filters/helper_test.go](adapters/handlers/graphql/local/common_filters/helper_test.go)
- [adapters/handlers/graphql/local/explore/concepts.go](adapters/handlers/graphql/local/explore/concepts.go)
- [adapters/handlers/graphql/local/explore/concepts_resolver.go](adapters/handlers/graphql/local/explore/concepts_resolver.go)
- [adapters/handlers/graphql/local/explore/concepts_test.go](adapters/handlers/graphql/local/explore/concepts_test.go)
- [adapters/handlers/graphql/local/explore/helpers_for_test.go](adapters/handlers/graphql/local/explore/helpers_for_test.go)
- [adapters/handlers/graphql/local/get/class_builder.go](adapters/handlers/graphql/local/get/class_builder.go)
- [adapters/handlers/graphql/local/get/class_builder_fields.go](adapters/handlers/graphql/local/get/class_builder_fields.go)
- [adapters/handlers/graphql/local/get/explore_argument.go](adapters/handlers/graphql/local/get/explore_argument.go)
- [adapters/handlers/graphql/local/get/get_test.go](adapters/handlers/graphql/local/get/get_test.go)
- [adapters/handlers/graphql/local/get/helper_test.go](adapters/handlers/graphql/local/get/helper_test.go)
- [adapters/handlers/graphql/test/helper/schema_fixtures.go](adapters/handlers/graphql/test/helper/schema_fixtures.go)
- [adapters/handlers/rest/handlers_graphql.go](adapters/handlers/rest/handlers_graphql.go)
- [adapters/handlers/rest/handlers_graphql_test.go](adapters/handlers/rest/handlers_graphql_test.go)
- [adapters/repos/db/search.go](adapters/repos/db/search.go)
- [entities/additional/classification.go](entities/additional/classification.go)
- [modules/text2vec-contextionary/helpers_test.go](modules/text2vec-contextionary/helpers_test.go)
- [modules/text2vec-contextionary/module_graphql_test.go](modules/text2vec-contextionary/module_graphql_test.go)
- [test/acceptance/graphql_runtime_toggle/graphql_runtime_toggle_test.go](test/acceptance/graphql_runtime_toggle/graphql_runtime_toggle_test.go)
- [usecases/traverser/explorer.go](usecases/traverser/explorer.go)
- [usecases/traverser/explorer_test.go](usecases/traverser/explorer_test.go)
- [usecases/traverser/fakes_for_test.go](usecases/traverser/fakes_for_test.go)
- [usecases/traverser/traverser.go](usecases/traverser/traverser.go)
- [usecases/traverser/traverser_explore_concepts.go](usecases/traverser/traverser_explore_concepts.go)
- [usecases/traverser/traverser_explore_concepts_test.go](usecases/traverser/traverser_explore_concepts_test.go)

</details>



## Purpose and Scope

This document covers the search and query execution pipeline in Weaviate, including vector similarity search, keyword (BM25) search, hybrid search, and result processing. It explains how queries flow from the GraphQL API through the Traverser and Explorer layers into the storage engine, and how results are processed and returned to clients.

For details on specific aspects, refer to the child pages:
- [Query Execution: Traverser and Explorer](#8.1)
- [Vector Similarity Search](#8.2)
- [Keyword Search (BM25)](#8.3)
- [Hybrid and Filtered Search](#8.4)
- [Module Integration and Additional Properties](#8.5)
- [Aggregation and Classification](#8.6)

## Search Architecture Overview

Weaviate's search subsystem uses a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "API Layer"
        GQL["GraphQL API<br/>class_builder_fields.go"]
        REST["REST API<br/>handlers_graphql.go"]
    end
    
    subgraph "Business Logic Layer"
        TRAV["Traverser<br/>traverser.go"]
        EXPL["Explorer<br/>usecases/traverser/explorer.go"]
        NPVEC["nearParamsVector<br/>near_params_vector.go"]
    end
    
    subgraph "Repository Layer"
        DB["DB Repository<br/>adapters/repos/db/search.go"]
        IDX["Index Layer<br/>adapters/repos/db/index.go"]
    end
    
    subgraph "Storage Layer"
        SHARD["Shard Layer<br/>adapters/repos/db/shard.go"]
        VIDX["Vector Indexes (HNSW/Flat/Dynamic)"]
        INV["Inverted Index (BM25)"]
        LSMKV["LSM-KV Store"]
    end
    
    subgraph "Module System"
        MOD["Modules Provider<br/>text2vec, multi2vec, etc"]
    end
    
    GQL --> TRAV
    REST --> DB
    TRAV --> EXPL
    EXPL --> NPVEC
    NPVEC --> MOD
    EXPL --> DB
    DB --> IDX
    IDX --> SHARD
    SHARD --> VIDX
    SHARD --> INV
    SHARD --> LSMKV
```

**Description:**
- The **API Layer** handles external client requests via GraphQL (`class_builder_fields.go`) and REST (`handlers_graphql.go`).
- The **Business Logic Layer** features the `Traverser` (entry point with authorization & validation) and `Explorer` (search strategy selection and execution), supported by `nearParamsVector` for vector conversions.
- The **Repository Layer** (`DB`) coordinates access across indexes and shards.
- The **Storage Layer** contains physical storage components: shards, vector indexes, inverted indexes, and the LSM-KV store.
- The **Module System** integrates external vectorization and AI capabilities.

Sources: [usecases/traverser/explorer.go:51-61](), [adapters/repos/db/search.go:120-155](), [adapters/handlers/graphql/local/get/class_builder_fields.go:208-212](), [adapters/handlers/rest/handlers_graphql.go:141-142](), [adapters/repos/db/search.go:74-118]()

## Query Execution Pipeline: Traverser and Explorer

### Traverser: Entry Point and Validation

The `Traverser` is the main entry point for GraphQL and other queries, responsible for applying authorization, rate limiting, and input validation. It delegates complex search logic to the `Explorer`. It manages multi-class cross-search and validates query parameters such as distance type consistency between classes in cross-class queries.

### Explorer: Search Strategy Selection and Execution

The `Explorer` is a helper construct focused on performing vector-based and other search strategies. It does not perform authorization or monitoring; those are done in the `Traverser`. Its primary responsibility is to examine the query parameters and decide the appropriate search method, such as:
- Keyword-based BM25 search
- Vector similarity search (e.g., nearVector, nearObject)
- Hybrid search (combining keyword and vector)
- Basic list queries without search predicates

#### Search Strategy Selection Diagram:

```mermaid
graph TD
    EXPL[Explorer.GetClass()] --> PARAM_CHECK["Parameter Validation"]
    
    PARAM_CHECK --> |"KeywordRanking (BM25) set"| BM25["Call getClassKeywordBased()"]
    PARAM_CHECK --> |"nearVector or nearObject set or ModuleParams"| VECTOR["Call getClassVectorSearch()"]
    PARAM_CHECK --> |"Hybrid search requested"| HYBRID["Call getClassList() with hybrid search"]
    PARAM_CHECK --> |"No specific search params"| LIST["Call getClassList() for basic listing"]
    
    BM25 --> RESULT["Post-process and return results"]
    VECTOR --> RESULT
    HYBRID --> RESULT
    LIST --> RESULT
```

The `Explorer.GetClass` method sets pagination defaults, validates parameters such as sorting and cursors, then routes to the appropriate search function. It also incorporates search boosting and overfetching to provide better scoring when applicable.

Sources: [usecases/traverser/explorer.go:51-61](), [usecases/traverser/explorer.go:135-172](), [usecases/traverser/traverser_explore_concepts.go:23-40]()

## Vector Similarity Search

Vector similarity search identifies objects in the vector space closest to a query vector, using Approximate Nearest Neighbor (ANN) algorithms such as HNSW.

### Execution Flow

```mermaid
sequenceDiagram
    participant E as Explorer [usecases/traverser/explorer.go]
    participant NPV as nearParamsVector
    participant MP as ModulesProvider
    participant DB as DB [adapters/repos/db/search.go]
    participant IDX as Index Repository Layer
    
    E->>E: GetClass(params)
    
    alt Module-based search (e.g. nearText)
        E->>MP: VectorFromSearchParam(params.ModuleParams)
    else nearObject (Beacon or ID)
        E->>DB: Object(class, id)
        DB->>E: Result with vector
    end
    
    E->>DB: VectorSearch(params, targetVectors, searchVectors)
    DB->>IDX: objectVectorSearch()
    IDX-->>DB: results + distances
    DB-->>E: []search.Result
    E->>E: Post-process results + scoring
    E-->>Client: Search results
```

- `Explorer` uses `ModulesProvider` to obtain search vectors for module-based params like `nearText`.
- For `nearObject`, the vector is retrieved from the object by ID or beacon via the `DB`.
- Vector search requests are coordinated in `DB.VectorSearch`, which calls down to the index layer's `objectVectorSearch`.
- Results include distance or certainty scores and get post-processed for filtering and sorting.

Sources: [usecases/traverser/explorer.go:71-75](), [adapters/repos/db/search.go:157-212](), [usecases/traverser/explorer.go:89-105]()

## Keyword Search (BM25)

Keyword search uses the BM25 ranking algorithm over an inverted index to find documents matching text queries.

The `SparseObjectSearch` method in the `DB` repository handles BM25 searches by invoking the `objectSearch` method on the appropriate index. This returns raw storage objects and their BM25 scores for further processing.

| Component                  | Role                               | Code Citation                      |
|----------------------------|-----------------------------------|----------------------------------|
| `DB.SparseObjectSearch`     | Entry point for BM25 inverted index search | [adapters/repos/db/search.go:74-118]() |
| `DB.Search`                 | Combines sparse search results and resolves references | [adapters/repos/db/search.go:120-155]() |
| `dto.GetParams.KeywordRanking` | Encapsulates keyword search params like BM25 | [entities/dto/params.go]() (not shown) |

Sources: [adapters/repos/db/search.go:74-118](), [adapters/repos/db/search.go:120-155]()

## Hybrid and Filtered Search

Hybrid search combines vector and keyword scoring to provide richer results. Filtering allows complex conditions on properties, references, geo data, and more.

- Fusion algorithms (`rankedFusion`, `relativeScoreFusion`) define how scores are merged; these enums are defined during GraphQL schema building [adapters/handlers/graphql/local/get/class_builder.go:73-83]().
- Filtering is applied during the search in the `DB` and index layers.
- Result grouping and sorting post-process merged results to conform to client queries.

Sources: [adapters/handlers/graphql/local/get/class_builder.go:73-83](), [adapters/repos/db/search.go:144-147]()

## Module Integration and Additional Properties

Modules extend Weaviate's search capabilities beyond basic vector and keyword search by providing custom vectorization (e.g., `nearText`, `nearImage`) and additional output properties.

### Additional Properties in GraphQL

The `classBuilder` includes additional fields such as:
- `certainty`
- `distance`
- `vector` and `vectors`
- `id`
- `score` and `explainScore`
- `classification`

It handles complex primitive data types specially, such as `GeoCoordinates` and `PhoneNumber`, returning them as GraphQL objects rather than raw strings [adapters/handlers/graphql/local/get/class_builder.go:178-190](), [adapters/handlers/graphql/local/get/class_builder_fields.go:73-90]().

Modules can inject custom arguments and extend search filters, enriching the query input and search process [adapters/handlers/graphql/local/get/class_builder_fields.go:208-212]().

Sources: [adapters/handlers/graphql/local/get/class_builder.go:178-190](), [adapters/handlers/graphql/local/get/class_builder_fields.go:73-90](), [adapters/handlers/graphql/local/get/class_builder_fields.go:208-212]()

---

This page provides a high-level overview. For detailed technical descriptions, exploration of the implementation, and deeper understanding, see the linked child pages.

# References

- Traverser and Explorer: [usecases/traverser/explorer.go:51-61](), [usecases/traverser/traverser_explore_concepts.go:23-40](), [usecases/traverser/traverser.go:30-94]()
- Vector Similarity Search: [adapters/repos/db/search.go:150-212](), [usecases/traverser/explorer.go:71-75]()
- Keyword Search (BM25): [adapters/repos/db/search.go:74-118](), [adapters/repos/db/search.go:120-155]()
- Hybrid Search and Filtering: [adapters/handlers/graphql/local/get/class_builder.go:73-83](), [adapters/repos/db/search.go:144-147]()
- Module Integration and Additional Properties: [adapters/handlers/graphql/local/get/class_builder.go:178-190](), [adapters/handlers/graphql/local/get/class_builder_fields.go:73-90](), [adapters/handlers/graphql/local/get/class_builder_fields.go:208-212]()

---


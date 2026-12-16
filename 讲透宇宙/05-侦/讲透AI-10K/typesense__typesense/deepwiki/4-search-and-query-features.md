<!-- source: DeepWiki mcp.deepwiki.com · repo typesense/typesense · page 4 Search and Query Features · fetched 2026-11-19 -->

# Search and Query Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/art.h](include/art.h)
- [include/collection.h](include/collection.h)
- [include/index.h](include/index.h)
- [src/art.cpp](src/art.cpp)
- [src/collection.cpp](src/collection.cpp)
- [src/index.cpp](src/index.cpp)
- [test/art_test.cpp](test/art_test.cpp)
- [test/collection_specific_test.cpp](test/collection_specific_test.cpp)

</details>



This page provides a high-level overview of Typesense's search capabilities, including text search, complex filtering, faceting, and vector search. It describes how these subsystems interact within the search pipeline to deliver low-latency, typo-tolerant results.

## Text Search and Fuzzy Matching

Typesense provides sophisticated text search capabilities built on an Adaptive Radix Tree (ART) implementation that supports typo-tolerant fuzzy matching.

### Adaptive Radix Tree (ART) Index
The core text indexing uses an ART data structure (defined in [include/art.h]() and [src/art.cpp]()) that efficiently stores and retrieves string tokens with support for prefix matching and fuzzy search. Each leaf node in the ART tree contains posting lists that store document IDs and token position offsets. The `art_tree_init` function initializes an ART tree [src/art.cpp:137-141](), and `art_insert` adds new values [include/art.h:196-198]().

For details, see [Text Search and ART Index](#4.1).

**Sources:** [src/index.cpp:75-78](), [include/index.h:9-10](), [src/collection.cpp:10-11](), [include/art.h:154](), [src/art.cpp:137-141](), [include/art.h:196-198]()

### Fuzzy Search and Typo Tolerance
Typesense implements edit-distance based fuzzy search (Levenshtein distance) that allows finding matches despite character insertions, deletions, or substitutions. The search parameters `num_typos`, `min_len_1typo`, and `min_len_2typo` control this behavior [include/index.h:146-147](), [include/index.h:165-168](). The `art_fuzzy_recurse` function is central to this operation [src/art.cpp:47-49]().

```mermaid
graph TD
    subgraph "Text Search Execution"
        Q[Query String] --> Tokenizer[Tokenizer]
        Tokenizer --> QueryTokens[Query Tokens]
        QueryTokens --> ART_Lookup[ART Lookup (art_search)]
        ART_Lookup --> Fuzzy_Matching[Fuzzy Matching (art_fuzzy_recurse)]
        Fuzzy_Matching --> PostingList_Intersection[Posting List Intersection]
    end

    subgraph "Scoring & Ranking"
        PostingList_Intersection --> MatchScore[Match Score Calculation]
        MatchScore --> Topster_KV[Topster (KV) Ranking]
    end

    ART_Lookup -- "Calls art_search()" --> art_tree_obj["art_tree (src/art.cpp)"]
    Fuzzy_Matching -- "Calls art_fuzzy_recurse()" --> art_tree_obj
    Tokenizer -- "Uses" --> Tokenizer_Class[Tokenizer (src/tokenizer.cpp)]
    MatchScore -- "Uses" --> MatchScore_Class[match_score (src/match_score.cpp)]
    Topster_KV -- "Uses" --> Topster_Class[Topster<KV> (include/topster.h)]
```

**Sources:** [include/index.h:98-100](), [include/index.h:165-168](), [include/collection.h:84-86](), [src/art.cpp:47-49]()

## Filtering and Boolean Queries

The filtering system provides efficient query evaluation through a sophisticated iterator-based architecture that supports complex boolean expressions.

### Filter Parsing and Execution
Filter queries are parsed into a `filter_node_t` tree structure using a Shunting-yard-like process. The system supports various operators including `EQUALS`, `NOT_EQUALS`, `RANGE_INCLUSIVE`, and `GEO` comparisons. The `filter_node_t` structure is defined in [include/filter.h:93-118]().

For details, see [Filtering and Boolean Queries](#4.2).

**Sources:** [src/filter.cpp:334-376](), [include/filter.h:93-118](), [src/filter_result_iterator.cpp:264-339]()

### Lazy vs. Eager Evaluation
Typesense optimizes filter execution by choosing between lazy iterator-based evaluation and eager materialization based on the `COMPUTE_FILTER_ITERATOR_THRESHOLD`. The `filter_result_iterator_t` class [include/filter_result_iterator.h:174-184]() manages this evaluation.

```mermaid
graph LR
    Filter_Query[Filter Query String] --> Parser[Filter Parser]
    Parser --> filter_node_t_Tree["filter_node_t Tree (include/filter.h)"]
    filter_node_t_Tree --> filter_result_iterator_t_obj["filter_result_iterator_t (include/filter_result_iterator.h)"]

    subgraph "Evaluation Logic"
        filter_result_iterator_t_obj -- "Count < COMPUTE_FILTER_ITERATOR_THRESHOLD" --> Lazy_Iteration[Lazy Iteration]
        filter_result_iterator_t_obj -- "Count >= COMPUTE_FILTER_ITERATOR_THRESHOLD" --> Eager_Materialization[Eager Materialization]
    end
```

**Sources:** [include/filter.h:9-13](), [include/filter_result_iterator.h:174-184](), [src/filter_result_iterator.cpp:825-917]()

## Faceting and Aggregation

Typesense provides faceting capabilities for generating aggregated result counts and statistics. The `facet_index_t` handles the counting of field values across the filtered result set [include/index.h:34]().

### Facet Indexing
Non-string fields and string fields marked as `facet: true` in the schema are indexed in specialized facet structures within the `Index` class. This includes support for range facets and wildcard facets. The `initialize_facet_indexes` function [src/index.cpp:110]() is responsible for setting these up.

For details, see [Faceting and Aggregation](#4.3).

**Sources:** [src/index.cpp:62-63](), [src/index.cpp:109-111](), [include/index.h:34]()

## Vector Search and Embeddings

Typesense supports high-performance vector search using HNSW (Hierarchical Navigable Small World) indexes. This allows for semantic search and similarity matching. The `hnsw_index_t` is used for this purpose [src/index.cpp:70]().

### Hybrid Search
Typesense can combine traditional keyword search with vector search (Hybrid Search). The `rerank_hybrid_matches` parameter [include/index.h:201-202]() controls how these results are merged and ranked. Vector queries are handled by `vector_query_t` [include/index.h:184]().

For details, see [Vector Search and Embeddings](#4.4).

**Sources:** [src/index.cpp:69-73](), [include/index.h:31-32](), [include/index.h:201-202](), [include/index.h:184]()

## Numeric and Range Indexing

Efficient numeric indexing is achieved using `NumericTrie` and `num_tree_t` structures. These support fast range queries and sorting.

### Range Queries
The `range_index` within the `Index` class stores numeric values in a way that allows for efficient `LESS_THAN`, `GREATER_THAN`, and `RANGE_INCLUSIVE` operations. The `NumericTrie` class is instantiated for different numeric types [src/index.cpp:91-92]().

For details, see [Numeric and Range Indexing](#4.5).

**Sources:** [src/index.cpp:89-96](), [include/index.h:35](), [src/filter.h:17-28]()

## Reference Joins and Multi-Collection Queries

Typesense supports cross-collection queries through reference fields, allowing documents in one collection to link to documents in another. This enables join-like operations and multi-collection searches.

### Cross-Collection References
Fields can be defined as references to other collections, enabling `include_fields` expansion to fetch data from referenced documents. The `reference_fields` map in the `Collection` class stores this information [src/collection.cpp:89](). The `reference_index` in `Index` handles the indexing of these references [src/index.cpp:136-137]().

For details, see [Reference Joins and Multi-Collection Queries](#4.6).

**Sources:** [src/collection.cpp:89](), [src/index.cpp:136-137]()

## Search Pipeline Integration

The search pipeline coordinates text matching, filtering, and sorting into a unified execution flow.

### Execution Flow
1.  **Request Parsing**: The `collection_search_args_t` defines all possible search parameters [include/collection.h:83-160]().
2.  **Query Tokenization**: The `Tokenizer` breaks the query string into tokens [src/collection.cpp:13]().
3.  **Index Lookup**: The `Index` performs lookups in ART trees, numeric tries, and HNSW indexes [src/index.cpp:75-96]().
4.  **Result Merging**: `filter_result_iterator_t` and `or_iterator` merge results from different fields and filters [include/index.h:27-28]().
5.  **Ranking**: The `Topster<KV>` structure maintains the top hits based on `match_score` and `sort_by` clauses [include/topster.h]().

```mermaid
graph TD
    subgraph "Collection::search() Pipeline"
        Request[HTTP Request] --> collection_search_args_t_obj["collection_search_args_t (include/collection.h)"]
        collection_search_args_t_obj --> Index_search_call["Index::search (src/index.cpp)"]
        Index_search_call --> Query_Tokens[Tokenization & Query Parsing]
        Query_Tokens --> Posting_Lookups[Index Lookups (ART, NumericTrie, HNSW)]
        Posting_Lookups --> Filter_Intersection[Filter & Boolean Query Evaluation]
        Filter_Intersection --> Topster_Ranking[Scoring & Ranking (Topster<KV>)]
        Topster_Ranking --> Final_Results[Formatted Search Results]
    end

    Posting_Lookups -- "Uses" --> art_tree_obj["art_tree (src/art.cpp)"]
    Posting_Lookups -- "Uses" --> NumericTrie_obj["NumericTrie (include/numeric_range_trie.h)"]
    Posting_Lookups -- "Uses" --> hnsw_index_t_obj["hnsw_index_t (src/index.cpp)"]
    Filter_Intersection -- "Uses" --> filter_result_iterator_t_obj["filter_result_iterator_t (include/filter_result_iterator.h)"]
    Filter_Intersection -- "Uses" --> or_iterator_obj["or_iterator (include/or_iterator.h)"]
    Topster_Ranking -- "Uses" --> sort_index_map["sort_index (src/index.cpp)"]
    Query_Tokens -- "Uses" --> Tokenizer_Class[Tokenizer (src/tokenizer.cpp)]
```

**Sources:** [include/collection.h:83-160](), [include/index.h:137-210](), [src/index.cpp:154-184](), [src/collection.cpp:13](), [src/index.cpp:75-96](), [include/index.h:27-28](), [include/topster.h]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo meilisearch/meilisearch · page 4 Search System · fetched 2026-11-19 -->

# Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/meilisearch/src/documents_retrieval/mod.rs](crates/meilisearch/src/documents_retrieval/mod.rs)
- [crates/meilisearch/src/personalization/mod.rs](crates/meilisearch/src/personalization/mod.rs)
- [crates/meilisearch/src/routes/indexes/facet_search.rs](crates/meilisearch/src/routes/indexes/facet_search.rs)
- [crates/meilisearch/src/routes/indexes/search.rs](crates/meilisearch/src/routes/indexes/search.rs)
- [crates/meilisearch/src/routes/multi_search.rs](crates/meilisearch/src/routes/multi_search.rs)
- [crates/meilisearch/src/search/federated/perform.rs](crates/meilisearch/src/search/federated/perform.rs)
- [crates/meilisearch/src/search/federated/types.rs](crates/meilisearch/src/search/federated/types.rs)
- [crates/meilisearch/src/search/mod.rs](crates/meilisearch/src/search/mod.rs)
- [crates/milli/src/dynamic_search_rules.rs](crates/milli/src/dynamic_search_rules.rs)
- [crates/milli/src/lib.rs](crates/milli/src/lib.rs)
- [crates/milli/src/search/facet/search.rs](crates/milli/src/search/facet/search.rs)
- [crates/milli/src/search/hybrid.rs](crates/milli/src/search/hybrid.rs)
- [crates/milli/src/search/mod.rs](crates/milli/src/search/mod.rs)
- [crates/milli/src/search/new/matches/mod_test.rs](crates/milli/src/search/new/matches/mod_test.rs)
- [crates/milli/src/update/index_documents/mod_test.rs](crates/milli/src/update/index_documents/mod_test.rs)

</details>



## Purpose and Scope

The Search System implements Meilisearch's core search functionality, handling query processing, execution, ranking, and result formatting. This system supports multiple search modalities including keyword search, semantic (vector) search, and hybrid search that combines both approaches. It also includes federated search capabilities for querying multiple indexes simultaneously, personalization features for reranking results, and specialized search endpoints for facets and similar documents.

For information about the indexing pipeline that prepares documents for search, see [Indexing System](#3). For details about vector embeddings generation and storage, see [Vector Search](#4.3).

## Search Query Structure

The search system uses `SearchQuery` as its primary data structure for representing search requests. This structure contains all parameters that control search behavior.

### Core Query Parameters

**`SearchQuery` Structure:**

```mermaid
graph TB
    SearchQuery["SearchQuery struct<br/>[crates/meilisearch/src/search/mod.rs:89-217]"]
    
    subgraph "Query Input"
        Q["q: Option&lt;String&gt;<br/>Text query"]
        Vector["vector: Option&lt;Vec&lt;f32&gt;&gt;<br/>Vector for semantic search"]
        Media["media: Option&lt;Value&gt;<br/>Multimodal content"]
        Hybrid["hybrid: Option&lt;HybridQuery&gt;<br/>Hybrid configuration"]
    end
    
    subgraph "Pagination"
        Offset["offset: usize<br/>Documents to skip"]
        Limit["limit: usize<br/>Max documents"]
        Page["page/hits_per_page<br/>Page-based pagination"]
    end
    
    subgraph "Filtering & Sorting"
        Filter["filter: Option&lt;Value&gt;<br/>Filter expression"]
        Sort["sort: Option&lt;Vec&lt;String&gt;&gt;<br/>Sort criteria"]
        Distinct["distinct: Option&lt;String&gt;<br/>Deduplication field"]
    end
    
    subgraph "Result Formatting"
        AttrsRetrieve["attributes_to_retrieve<br/>Fields to return"]
        AttrsCrop["attributes_to_crop<br/>Fields to truncate"]
        AttrsHighlight["attributes_to_highlight<br/>Fields to highlight"]
        ShowScore["show_ranking_score<br/>Include scores"]
    end
    
    subgraph "Advanced Features"
        MatchStrategy["matching_strategy<br/>Term matching mode"]
        AttrsSearchOn["attributes_to_search_on<br/>Restrict search fields"]
        RankThreshold["ranking_score_threshold<br/>Minimum score filter"]
        Locales["locales<br/>Language-specific processing"]
        Personalize["personalize<br/>Personalization context"]
        UseNetwork["use_network<br/>Network-wide search"]
    end
    
    SearchQuery --> Q
    SearchQuery --> Vector
    SearchQuery --> Media
    SearchQuery --> Hybrid
    SearchQuery --> Offset
    SearchQuery --> Limit
    SearchQuery --> Page
    SearchQuery --> Filter
    SearchQuery --> Sort
    SearchQuery --> Distinct
    SearchQuery --> AttrsRetrieve
    SearchQuery --> AttrsCrop
    SearchQuery --> AttrsHighlight
    SearchQuery --> ShowScore
    SearchQuery --> MatchStrategy
    SearchQuery --> AttrsSearchOn
    SearchQuery --> RankThreshold
    SearchQuery --> Locales
    SearchQuery --> Personalize
    SearchQuery --> UseNetwork
```

**Sources:** [crates/meilisearch/src/search/mod.rs:89-217]()

### Hybrid Query Configuration

The `HybridQuery` structure configures the balance between keyword and semantic search:

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `semantic_ratio` | `SemanticRatio` (f32) | Weight for semantic vs keyword (0.0-1.0) | 0.5 |
| `embedder` | `String` | Name of embedder to use | Required |

**Sources:** [crates/meilisearch/src/search/mod.rs:456-468]()

## Search Execution Paths

The search system determines the execution path based on query parameters, choosing between keyword-only, semantic-only, or hybrid search.

### SearchKind Determination

**Search Mode Selection Flow:**

```mermaid
graph TD
    Start["search() entry point<br/>[crates/meilisearch/src/routes/indexes/search.rs:475-523]"]
    CheckVector{"query.vector<br/>present?"}
    CheckQ{"query.q<br/>present?"}
    CheckHybrid{"query.hybrid<br/>present?"}
    
    KeywordPath["SearchKind::KeywordOnly<br/>prepare_search()<br/>[crates/meilisearch/src/search/mod.rs:1495-1674]"]
    SemanticPath["SearchKind::SemanticOnly<br/>SearchKind::semantic()"]
    HybridPath["SearchKind::Hybrid<br/>SearchKind::hybrid()"]
    
    GetEmbedder["SearchKind::embedder()<br/>Retrieve embedder from index<br/>[crates/meilisearch/src/search/mod.rs:515-553]"]
    
    Execute["perform_search()<br/>[crates/meilisearch/src/search/mod.rs:1677-1823]"]
    
    Start --> CheckHybrid
    CheckHybrid -->|Yes| GetEmbedder
    CheckHybrid -->|No| CheckVector
    CheckVector -->|Yes| GetEmbedder
    CheckVector -->|No| CheckQ
    CheckQ -->|Yes| KeywordPath
    CheckQ -->|No| KeywordPath
    
    GetEmbedder --> CheckQ
    CheckQ -->|Yes & Hybrid| HybridPath
    CheckQ -->|No & Vector| SemanticPath
    
    KeywordPath --> Execute
    SemanticPath --> Execute
    HybridPath --> Execute
```

**Sources:** [crates/meilisearch/src/routes/indexes/search.rs:475-523](), [crates/meilisearch/src/search/mod.rs:471-554]()

### Search Execution in Milli

The `perform_search()` function delegates to the milli crate for actual search execution. For details, see [Search Query Processing](#4.1).

```mermaid
graph TB
    PerformSearch["perform_search()<br/>[crates/meilisearch/src/search/mod.rs:1677-1823]"]
    
    subgraph "Search Preparation"
        ParseFilter["Parse filter expression<br/>Filter::from_json()"]
        ParseSort["Parse sort parameters<br/>AscDesc::from_str()"]
        BuildSearch["Build milli::Search<br/>with query parameters"]
    end
    
    subgraph "Milli Execution"
        MilliSearch["milli::Search::execute()<br/>Returns documents + scores"]
        ApplyRanking["Apply ranking rules<br/>words, typo, proximity, etc."]
        ComputeScores["Compute ranking scores<br/>ScoreDetails for each hit"]
    end
    
    subgraph "Result Processing"
        MakeHits["HitMaker::make_hits()<br/>Format documents<br/>[crates/meilisearch/src/search/mod.rs:1150-1287]"]
        ApplyHighlight["Apply highlighting<br/>MatcherBuilder"]
        ApplyCrop["Apply cropping<br/>FormatOptions"]
        BuildResponse["Build SearchResult<br/>with hits, stats, metadata"]
    end
    
    PerformSearch --> ParseFilter
    ParseFilter --> ParseSort
    ParseSort --> BuildSearch
    BuildSearch --> MilliSearch
    MilliSearch --> ApplyRanking
    ApplyRanking --> ComputeScores
    ComputeScores --> MakeHits
    MakeHits --> ApplyHighlight
    ApplyHighlight --> ApplyCrop
    ApplyCrop --> BuildResponse
```

**Sources:** [crates/meilisearch/src/search/mod.rs:1677-1823](), [crates/meilisearch/src/search/mod.rs:1150-1287]()

### Keyword Search Path

Keyword search uses inverted indexes built during document ingestion. For details, see [Search Query Processing](#4.1).

| Database | Purpose |
|----------|---------|
| `word_docids` | Maps terms to document IDs |
| `word_pair_proximity_docids` | Maps term pairs to documents (proximity ranking) |
| `word_prefix_docids` | Maps term prefixes to documents (prefix search) |
| `exact_word_docids` | Maps exact terms to documents (exactness ranking) |

**Sources:** [crates/meilisearch/src/search/mod.rs:1495-1674]()

### Semantic Search Path

Semantic search uses vector similarity to find relevant documents. For details, see [Vector Search](#4.3).

```mermaid
graph LR
    Query["Query vector<br/>or q + embedder"]
    Embed["Generate embedding<br/>RuntimeEmbedders"]
    VectorStore["VectorStore::nns_by_vector()<br/>Arroy or Hannoy backend<br/>[crates/milli/src/vector/store.rs:300-309]"]
    Results["Document IDs + distances"]
    
    Query --> Embed
    Embed --> VectorStore
    VectorStore --> Results
```

**Sources:** [crates/meilisearch/src/search/mod.rs:484-494](), [crates/milli/src/vector/store.rs:300-309]()

### Hybrid Search Path

Hybrid search combines keyword and semantic approaches. For details, see [Search Query Processing](#4.1).

1. Execute keyword search to get keyword candidates and scores
2. Execute semantic search to get vector candidates and scores
3. Merge results using weighted fusion based on `semantic_ratio`
4. Apply final ranking rules to merged results

The `semantic_ratio` parameter controls the balance:
- `0.0` = Pure keyword search
- `1.0` = Pure semantic search
- `0.5` = Equal weighting (default)

**Sources:** [crates/meilisearch/src/search/mod.rs:496-513](), [crates/milli/src/search/hybrid.rs:102-181]()

## Ranking and Scoring

Meilisearch applies a configurable sequence of ranking rules to determine document order. For details, see [Search Query Processing](#4.1).

### Ranking Rules

Default ranking rules (in order):
1. **words** - Matches on more query terms rank higher
2. **typo** - Fewer typos rank higher
3. **proximity** - Closer term proximity ranks higher
4. **attribute** - Matches in earlier attributes rank higher
5. **sort** - Sort by attribute values (if specified)
6. **exactness** - Exact matches rank higher

### Score Calculation

**Ranking Score Computation:**

```mermaid
graph TB
    Documents["Candidate documents<br/>from search execution"]
    
    subgraph "Score Components"
        WordsScore["Words rule score<br/>Term match count"]
        TypoScore["Typo rule score<br/>Edit distance"]
        ProximityScore["Proximity score<br/>Term distances"]
        AttributeScore["Attribute score<br/>Field position"]
        ExactnessScore["Exactness score<br/>Exact vs prefix"]
    end
    
    subgraph "Score Details"
        GlobalScore["ScoreDetails::global_score()<br/>Single 0.0-1.0 value<br/>[crates/milli/src/score_details.rs]"]
        DetailedScore["ScoreDetails per rule<br/>Breakdown by rule"]
    end
    
    subgraph "Threshold Filtering"
        Threshold["ranking_score_threshold<br/>Filter low-scoring docs"]
        FilteredDocs["Documents above threshold"]
    end
    
    Documents --> WordsScore
    Documents --> TypoScore
    Documents --> ProximityScore
    Documents --> AttributeScore
    Documents --> ExactnessScore
    
    WordsScore --> GlobalScore
    TypoScore --> GlobalScore
    ProximityScore --> GlobalScore
    AttributeScore --> GlobalScore
    ExactnessScore --> GlobalScore
    
    WordsScore --> DetailedScore
    TypoScore --> DetailedScore
    ProximityScore --> DetailedScore
    AttributeScore --> DetailedScore
    ExactnessScore --> DetailedScore
    
    GlobalScore --> Threshold
    Threshold --> FilteredDocs
```

When `show_ranking_score` is enabled, each hit includes a `_rankingScore` field (0.0-1.0). When `show_ranking_score_details` is enabled, a `_rankingScoreDetails` object breaks down the contribution of each ranking rule.

**Sources:** [crates/meilisearch/src/search/mod.rs:1677-1823](), [crates/milli/src/score_details.rs:7-31]()

## Result Formatting

The `HitMaker` component transforms raw documents into formatted search results.

### HitMaker Operations

**Result Formatting Pipeline:**

```mermaid
graph TD
    RawDocs["Raw documents<br/>from milli::Index"]
    
    HitMaker["HitMaker::new()<br/>[crates/meilisearch/src/search/mod.rs:989-1042]"]
    
    subgraph "Document Formatting"
        RetrieveAttrs["Filter by<br/>attributes_to_retrieve"]
        Highlight["Highlight matching terms<br/>MatcherBuilder<br/>highlight_pre_tag/post_tag"]
        Crop["Crop long attributes<br/>FormatOptions<br/>crop_length/crop_marker"]
    end
    
    subgraph "Metadata Addition"
        AddScore["Add _rankingScore<br/>if show_ranking_score"]
        AddScoreDetails["Add _rankingScoreDetails<br/>if show_ranking_score_details"]
        AddMatches["Add _matchesPosition<br/>if show_matches_position"]
        AddVectors["Add _vectors<br/>if retrieve_vectors"]
    end
    
    FormattedHits["SearchHit structs<br/>Ready for response"]
    
    RawDocs --> HitMaker
    HitMaker --> RetrieveAttrs
    RetrieveAttrs --> Highlight
    Highlight --> Crop
    Crop --> AddScore
    AddScore --> AddScoreDetails
    AddScoreDetails --> AddMatches
    AddMatches --> AddVectors
    AddVectors --> FormattedHits
```

**Sources:** [crates/meilisearch/src/search/mod.rs:989-1042](), [crates/meilisearch/src/search/mod.rs:1150-1287]()

### Highlighting and Cropping

| Feature | Configuration | Purpose |
|---------|---------------|---------|
| Highlighting | `attributes_to_highlight`, `highlight_pre_tag`, `highlight_post_tag` | Wraps matching terms in custom tags (default: `<em>`) |
| Cropping | `attributes_to_crop`, `crop_length`, `crop_marker` | Truncates long attributes around matches (default: 10 words, `…` marker) |
| Matches Position | `show_matches_position` | Returns character offsets of matching terms |

**Sources:** [crates/meilisearch/src/search/mod.rs:1150-1287]()

## Personalization (Enterprise)

The personalization system reranks search results based on user context using external AI services.

### Personalization Architecture

```mermaid
graph TB
    SearchResults["Initial search results<br/>from perform_search()"]
    
    CheckPersonalize{"personalize<br/>parameter<br/>present?"}
    
    subgraph "Personalization Service"
        Service["PersonalizationService<br/>[crates/meilisearch/src/personalization/mod.rs:326-369]"]
        Cohere["CohereService<br/>rerank_search_results()<br/>[crates/meilisearch/src/personalization/mod.rs:74-132]"]
        
        subgraph "Cohere API"
            BuildPrompt["Build prompt:<br/>User Context + Query"]
            CallAPI["POST /v1/rerank<br/>Cohere API<br/>[crates/meilisearch/src/personalization/mod.rs:184-196]"]
            RetryLogic["Retry with exponential backoff<br/>MAX_RETRIES = 10"]
        end
        
        Reorder["Reorder hits by<br/>Cohere rerank indices"]
    end
    
    FinalResults["Reranked SearchResult"]
    
    SearchResults --> CheckPersonalize
    CheckPersonalize -->|Yes| Service
    CheckPersonalize -->|No| FinalResults
    
    Service --> Cohere
    Cohere --> BuildPrompt
    BuildPrompt --> CallAPI
    CallAPI --> RetryLogic
    RetryLogic --> Reorder
    Reorder --> FinalResults
```

### Cohere Reranking Flow

The `CohereService` implements the following flow:

1. **Extract user context** from `personalize.user_context` [crates/meilisearch/src/personalization/mod.rs:88]()
2. **Build prompt** by combining user context and query [crates/meilisearch/src/personalization/mod.rs:91-94]()
3. **Convert documents** to JSON strings for the API [crates/meilisearch/src/personalization/mod.rs:97-104]()
4. **Call Cohere rerank API** with retry logic (up to 10 attempts) [crates/meilisearch/src/personalization/mod.rs:134-182]()
5. **Handle errors**: 
   - 401: Invalid API key (give up) [crates/meilisearch/src/personalization/mod.rs:44]()
   - 429: Rate limited (retry with backoff) [crates/meilisearch/src/personalization/mod.rs:45]()
   - 5xx: Server errors (retry) [crates/meilisearch/src/personalization/mod.rs:47]()
   - Timeout: Return original results [crates/meilisearch/src/personalization/mod.rs:114-117]()
6. **Reorder hits** based on returned indices [crates/meilisearch/src/personalization/mod.rs:124-129]()

**Sources:** [crates/meilisearch/src/personalization/mod.rs:64-132](), [crates/meilisearch/src/personalization/mod.rs:134-182]()

### Configuration

Personalization is configured via the `--experimental-reranking-api-key` CLI option. If no API key is provided or the key is empty, personalization is disabled.

**Sources:** [crates/meilisearch/src/personalization/mod.rs:326-369]()

## Federated and Multi-Search

Federated search allows querying multiple indexes or remote instances in a single request, merging results into a unified response. For details, see [Federated and Multi-Search](#4.4).

### Multi-Search Endpoint

The `/multi-search` endpoint accepts an array of search queries:

```mermaid
graph TD
    Request["POST /multi-search<br/>[crates/meilisearch/src/routes/multi_search.rs:149-320]"]
    
    Parse["Parse FederatedSearch<br/>queries + federation"]
    
    CheckFederation{"federation<br/>parameter?"}
    
    subgraph "Non-Federated Mode"
        Sequential["Execute queries sequentially<br/>One per index"]
        IndividualResults["Return array of<br/>SearchResultWithIndex"]
    end
    
    subgraph "Federated Mode"
        Partition["PartitionedQueries<br/>Group by host + index<br/>[crates/meilisearch/src/search/federated/perform.rs:640-777]"]
        LocalExec["Execute local queries<br/>SearchByIndex<br/>[crates/meilisearch/src/search/federated/perform.rs:127-159]"]
        RemoteExec["Execute remote queries<br/>RemoteSearch::start()<br/>[crates/meilisearch/src/search/federated/perform.rs:779-847]"]
        Merge["merge_index_global_results()<br/>Merge + sort by score<br/>[crates/meilisearch/src/search/federated/perform.rs:355-386]"]
        FederatedResult["Single FederatedSearchResult"]
    end
    
    Request --> Parse
    Parse --> CheckFederation
    
    CheckFederation -->|No| Sequential
    Sequential --> IndividualResults
    
    CheckFederation -->|Yes| Partition
    Partition --> LocalExec
    Partition --> RemoteExec
    LocalExec --> Merge
    RemoteExec --> Merge
    Merge --> FederatedResult
```

**Sources:** [crates/meilisearch/src/routes/multi_search.rs:149-320](), [crates/meilisearch/src/search/federated/perform.rs:60-287]()

### Federated Search Query Partitioning

The `PartitionedQueries` structure groups queries by destination. For details, see [Federated and Multi-Search](#4.4).

**Partitioning Strategy:**

```mermaid
graph TB
    Queries["Array of SearchQueryWithIndex"]
    
    CheckRemote{"federation_options.remote<br/>present?"}
    CheckNetwork{"use_network<br/>parameter?"}
    
    Local["local_queries_by_index<br/>BTreeMap&lt;String, Vec&lt;QueryByIndex&gt;&gt;"]
    Remote["remote_queries_by_host<br/>BTreeMap&lt;String, (Remote, Vec&lt;...&gt;)&gt;"]
    
    NetworkPartition["network_partition()<br/>Split query across all remotes<br/>[crates/meilisearch/src/search/federated/network.rs:6-99]"]
    
    Queries --> CheckNetwork
    CheckNetwork -->|Yes| NetworkPartition
    NetworkPartition --> Queries
    
    CheckNetwork -->|No| CheckRemote
    CheckRemote -->|No| Local
    CheckRemote -->|Yes| Remote
```

The partitioning logic ensures:
- All queries to the same index use the same read transaction [crates/meilisearch/src/search/federated/perform.rs:163-165]()
- Remote queries are grouped by host for efficient parallel execution
- Network topology is respected (avoiding recursion)

**Sources:** [crates/meilisearch/src/search/federated/perform.rs:640-777](), [crates/meilisearch/src/search/federated/network.rs:6-99]()

### Result Merging

Federated results are merged using a weighted scoring system. For details, see [Federated and Multi-Search](#4.4).

**Weighted Score Merging:**

| Component | Description |
|-----------|-------------|
| `Weight` | Per-query weight (default: 1.0) from `federation_options.weight` |
| `WeightedScoreValue` | Individual rule scores multiplied by weight |
| `weighted_global_score` | Overall score × weight |
| Merge algorithm | k-way merge using `itertools::kmerge_by` with weighted score comparison |

The merge process:
1. Convert each hit to a scored item with weighted scores
2. Perform k-way merge across all query results
3. Break ties using `query_index` (preserves order)
4. Apply pagination (`skip` + `take`)

**Sources:** [crates/meilisearch/src/search/federated/perform.rs:333-353](), [crates/meilisearch/src/search/federated/perform.rs:355-386]()

### Facet Merging

When `merge_facets` is configured, facets from multiple indexes are combined. For details, see [Federated and Multi-Search](#4.4).

```mermaid
graph TB
    PerIndexFacets["Facets per index<br/>FederatedFacets"]
    
    CheckMerge{"merge_facets<br/>configured?"}
    
    Separate["facets_by_index<br/>Keep separate per index"]
    
    subgraph "Merge Process"
        CombineDistributions["Combine facet_distribution<br/>Sum counts across indexes"]
        CombineStats["Merge facet_stats<br/>Min/max/sum across indexes"]
        ApplyLimit["Apply max_values_per_facet<br/>Sort and truncate"]
    end
    
    MergedFacets["Unified facet_distribution<br/>+ facet_stats"]
    
    PerIndexFacets --> CheckMerge
    CheckMerge -->|No| Separate
    CheckMerge -->|Yes| CombineDistributions
    CombineDistributions --> CombineStats
    CombineStats --> ApplyLimit
    ApplyLimit --> MergedFacets
```

**Sources:** [crates/meilisearch/src/search/federated/types.rs:152-164]()

## Similar Document Search

The `/similar` endpoint finds documents similar to a reference document using vector similarity.

### Similar Search Flow

```mermaid
graph TD
    Request["GET/POST /indexes/{uid}/similar<br/>[crates/meilisearch/src/routes/indexes/similar.rs:107-256]"]
    
    Parse["Parse SimilarQuery<br/>id, embedder, filter, etc."]
    
    GetDoc["Retrieve reference document<br/>by id from index"]
    GetVector["Extract document vector<br/>for specified embedder"]
    
    VectorSearch["Perform vector similarity search<br/>VectorStore::nns_by_vector()"]
    
    ApplyFilter["Apply filter expression<br/>if specified"]
    
    Format["Format results<br/>HitMaker"]
    
    Response["SimilarResult<br/>hits + metadata"]
    
    Request --> Parse
    Parse --> GetDoc
    GetDoc --> GetVector
    GetVector --> VectorSearch
    VectorSearch --> ApplyFilter
    ApplyFilter --> Format
    Format --> Response
```

**Sources:** [crates/meilisearch/src/routes/indexes/similar.rs:107-256](), [crates/meilisearch/src/search/mod.rs:1895-2003]()

### SimilarQuery Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `id` | `Value` | Document ID to find similar documents for |
| `embedder` | `String` | Name of embedder to use for similarity |
| `offset` | `usize` | Number of results to skip |
| `limit` | `usize` | Maximum number of results |
| `filter` | `Option<Value>` | Filter expression to apply |
| `attributes_to_retrieve` | `Option<BTreeSet<String>>` | Fields to return |
| `retrieve_vectors` | `bool` | Include vector data in response |
| `show_ranking_score` | `bool` | Include similarity scores |
| `ranking_score_threshold` | `Option<f64>` | Minimum similarity threshold |

**Sources:** [crates/meilisearch/src/search/mod.rs:890-927]()

## Facet Search

The `/facet-search` endpoint searches for facet values with typo tolerance and prefix matching.

### Facet Search Architecture

```mermaid
graph TB
    Request["POST /indexes/{uid}/facet-search<br/>[crates/meilisearch/src/routes/indexes/facet_search.rs:33-273]"]
    
    Parse["Parse FacetSearchQuery<br/>facet_name, facet_query"]
    
    DetermineSearchKind["Determine SearchKind<br/>Based on q, vector, hybrid"]
    
    PrepareSearch["Prepare base search<br/>with filters"]
    
    subgraph "Facet Search Execution"
        MilliFacetSearch["milli::SearchForFacetValues<br/>Specialized facet searcher"]
        ApplyQuery["Apply facet_query<br/>Prefix + typo tolerance"]
        ComputeCandidates["Compute candidate documents<br/>from base search filters"]
        ExtractValues["Extract facet values<br/>from candidates"]
        SortValues["Sort lexicographically<br/>or by count"]
    end
    
    Response["FacetSearchResult<br/>facet_hits + processing_time"]
    
    Request --> Parse
    Parse --> DetermineSearchKind
    DetermineSearchKind --> PrepareSearch
    PrepareSearch --> MilliFacetSearch
    MilliFacetSearch --> ApplyQuery
    ApplyQuery --> ComputeCandidates
    ComputeCandidates --> ExtractValues
    ExtractValues --> SortValues
    SortValues --> Response
```

### Facet Search Features

- **Typo tolerance**: Facet search applies the same typo tolerance as regular search
- **Prefix search**: Supports searching facet values by prefix
- **Filter integration**: Respects base query filters (`q`, `vector`, `filter`, `hybrid`)
- **Sorting**: Facet values sorted according to `sortFacetValuesBy` index setting

**Sources:** [crates/meilisearch/src/routes/indexes/facet_search.rs:33-273](), [crates/meilisearch/src/search/mod.rs:2005-2126]()

## API Endpoints

### Search Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/indexes/{uid}/search` | GET, POST | Main search endpoint for keyword, semantic, or hybrid search |
| `/multi-search` | POST | Execute multiple search queries (federated or non-federated) |
| `/indexes/{uid}/similar` | GET, POST | Find documents similar to a reference document |
| `/indexes/{uid}/facet-search` | POST | Search for facet values with typo tolerance |

**Sources:** [crates/meilisearch/src/routes/indexes/search.rs:38-54](), [crates/meilisearch/src/routes/multi_search.rs:31-40](), [crates/meilisearch/src/routes/indexes/similar.rs:43-49](), [crates/meilisearch/src/routes/indexes/facet_search.rs:33-43]()

### Search Response Structure

**SearchResult Schema:**

```mermaid
graph TB
    SearchResult["SearchResult"]
    
    subgraph "Core Fields"
        Hits["hits: Vec&lt;SearchHit&gt;<br/>Matching documents"]
        Query["query: String<br/>Original query text"]
        ProcessingTime["processing_time_ms: u128"]
    end
    
    subgraph "Pagination"
        HitsInfo["hits_info: HitsInfo<br/>OffsetLimit or Pagination"]
        EstimatedTotal["estimated_total_hits<br/>or total_hits"]
    end
    
    subgraph "Vector Search"
        QueryVector["query_vector: Option&lt;Embedding&gt;<br/>Generated embedding"]
        SemanticCount["semantic_hit_count: Option&lt;u32&gt;<br/>Vector-matched hits"]
    end
    
    subgraph "Facets"
        FacetDist["facet_distribution<br/>Value counts"]
        FacetStats["facet_stats<br/>Min/max/sum"]
    end
    
    subgraph "Metadata"
        RequestUID["request_uid: Uuid"]
        Metadata["metadata: SearchMetadata<br/>Query info"]
        Degraded["degraded: bool"]
        NegativeOp["used_negative_operator: bool"]
    end
    
    SearchResult --> Hits
    SearchResult --> Query
    SearchResult --> ProcessingTime
    SearchResult --> HitsInfo
    SearchResult --> QueryVector
    SearchResult --> SemanticCount
    SearchResult --> FacetDist
    SearchResult --> FacetStats
    SearchResult --> RequestUID
    SearchResult --> Metadata
    SearchResult --> Degraded
    SearchResult --> NegativeOp
```

**Sources:** [crates/meilisearch/src/search/mod.rs:307-350]()

### SearchHit Structure

Each hit in the response includes:

| Field | Condition | Description |
|-------|-----------|-------------|
| Document fields | Always | User document data (filtered by `attributes_to_retrieve`) |
| `_formatted` | If cropping/highlighting | Formatted version of document |
| `_rankingScore` | If `show_ranking_score` | Score between 0.0 and 1.0 |
| `_rankingScoreDetails` | If `show_ranking_score_details` | Breakdown by ranking rule |
| `_matchesPosition` | If `show_matches_position` | Character offsets of matches |
| `_vectors` | If `retrieve_vectors` | Vector embeddings |
| `_federation` | In federated search | Origin index and query position |

**Sources:** [crates/meilisearch/src/search/mod.rs:291-305]()

## Search Queue and Rate Limiting

Search requests are managed through a `SearchQueue` that controls concurrency:

```mermaid
graph LR
    Request["Incoming search request"]
    GetPermit["search_queue.try_get_search_permit()<br/>[crates/meilisearch/src/search_queue.rs]"]
    Execute["Execute search"]
    DropPermit["permit.drop().await"]
    
    Request --> GetPermit
    GetPermit -->|Permit acquired| Execute
    GetPermit -->|Too many requests| Error429
    Execute --> DropPermit
```

This prevents overloading the server with concurrent search operations. The queue is checked before executing any search (single search, multi-search, similar, facet search).

**Sources:** [crates/meilisearch/src/routes/indexes/search.rs:433-434](), [crates/meilisearch/src/routes/multi_search.rs:160-164]()

---


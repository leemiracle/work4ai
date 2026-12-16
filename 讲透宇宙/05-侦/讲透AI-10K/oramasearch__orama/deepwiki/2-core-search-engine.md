<!-- source: DeepWiki mcp.deepwiki.com · repo oramasearch/orama · page 2 Core Search Engine · fetched 2026-11-19 -->

# Core Search Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/src/components.ts](packages/orama/src/components.ts)
- [packages/orama/src/components/algorithms.ts](packages/orama/src/components/algorithms.ts)
- [packages/orama/src/components/index.ts](packages/orama/src/components/index.ts)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/orama/src/methods/search-fulltext.ts](packages/orama/src/methods/search-fulltext.ts)
- [packages/orama/src/methods/search.ts](packages/orama/src/methods/search.ts)
- [packages/orama/src/types.ts](packages/orama/src/types.ts)
- [packages/orama/tests/threshold.test.ts](packages/orama/tests/threshold.test.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stopwords/README.md](packages/stopwords/README.md)

</details>



The `@orama/orama` package is the foundational search engine library that provides full-text, vector, and hybrid search capabilities. This page introduces the core architecture, API surface, and component system. For detailed information about specific features, refer to the sub-pages covering database creation, schema design, document operations, and search modes.

This page covers the overall architecture and basic concepts. For information about:
- Creating and configuring instances, see [Database Creation](#2.1)
- Defining data structures, see [Schema System](#2.2)
- Managing documents, see [Document Operations](#2.3)
- Search implementations, see [Full-Text Search](#2.4), [Vector Search](#2.5), [Hybrid Search](#2.6)
- Plugin extension mechanisms, see [Plugin System](#3)

## Multi-Environment Support

The core engine runs in multiple JavaScript environments without modification:

| Environment | Import Method | 
|------------|---------------|
| Node.js/Bun | `import { create, insert, search } from '@orama/orama'` |
| Browser (ESM) | `import { create, insert, search } from 'https://cdn.jsdelivr.net/npm/@orama/orama@latest/+esm'` |
| Deno | `import { create, search, insert } from 'npm:@orama/orama'` |

Sources: [README.md:27-51]()

## Component-Based Architecture

Orama uses a component-based design where five core interfaces define the engine's behavior. Implementations can be swapped via the plugin system.

```mermaid
graph TB
    subgraph "Core Orama Instance"
        API["Public API<br/>create()<br/>insert()<br/>search()"]
        Data["data: { index, docs, sorting, pinning }"]
    end
    
    subgraph "Component Interfaces"
        IIndex["IIndex<br/>create, insert, remove<br/>search, searchByWhereClause"]
        IDocumentsStore["IDocumentsStore<br/>create, get, store<br/>remove, count"]
        ISorter["ISorter<br/>create, insert, remove<br/>sortBy"]
        IPinning["IPinning<br/>create, addRule<br/>getMatchingRules"]
        Tokenizer["Tokenizer<br/>tokenize, language<br/>normalizationCache"]
    end
    
    subgraph "Default Implementations"
        Index["Index<br/>packages/orama/src/components/index.ts"]
        DocumentsStore["DocumentsStore<br/>packages/orama/src/components/documents-store.ts"]
        Sorter["Sorter<br/>packages/orama/src/components/sorter.ts"]
        Pinning["Pinning<br/>packages/orama/src/components/pinning-manager.ts"]
        DefaultTokenizer["DefaultTokenizer<br/>packages/orama/src/components/tokenizer/index.ts"]
    end
    
    API --> IIndex
    API --> IDocumentsStore
    API --> ISorter
    API --> IPinning
    API --> Tokenizer
    
    IIndex -.default.-> Index
    IDocumentsStore -.default.-> DocumentsStore
    ISorter -.default.-> Sorter
    IPinning -.default.-> Pinning
    Tokenizer -.default.-> DefaultTokenizer
    
    Data --> Index
    Data --> DocumentsStore
    Data --> Sorter
    Data --> Pinning
```

**Component Interfaces Overview**

Each component interface defines a contract that implementations must fulfill:

| Interface | Responsibility | Key Methods |
|-----------|----------------|-------------|
| `IIndex` | Manages inverted indexes and search | `create`, `insert`, `remove`, `search`, `searchByWhereClause` |
| `IDocumentsStore` | Stores and retrieves full documents | `create`, `get`, `store`, `remove`, `count` |
| `ISorter` | Provides sorting capabilities | `create`, `insert`, `remove`, `sortBy` |
| `IPinning` | Manages result pinning rules | `create`, `addRule`, `removeRule`, `getMatchingRules` |
| `Tokenizer` | Processes text into searchable tokens | `tokenize` |

Sources: [packages/orama/src/types.ts:934-1103](), [packages/orama/src/components/index.ts:67-77]()

## Index Data Structures

The default `IIndex` implementation uses specialized tree structures for different data types:

```mermaid
graph LR
    subgraph "Index Component"
        IndexStore["Index<br/>indexes: Record<string, Tree><br/>vectorIndexes: Record<string, VectorIndex>"]
    end
    
    subgraph "Tree Types by Schema Type"
        RadixTree["RadixTree<br/>type: 'string'<br/>prefix matching<br/>fuzzy search"]
        AVLTree["AVLTree<br/>type: 'number'<br/>range queries<br/>self-balancing"]
        BoolNode["BoolNode<br/>type: 'boolean'<br/>true/false sets"]
        FlatTree["FlatTree<br/>type: 'enum'<br/>exact matching"]
        BKDTree["BKDTree<br/>type: 'geopoint'<br/>spatial queries"]
        VectorIndex["VectorIndex (HNSW)<br/>type: 'vector[N]'<br/>similarity search"]
    end
    
    IndexStore --> RadixTree
    IndexStore --> AVLTree
    IndexStore --> BoolNode
    IndexStore --> FlatTree
    IndexStore --> BKDTree
    IndexStore --> VectorIndex
```

**Tree Selection Logic**

The `create` function in [packages/orama/src/components/index.ts:138-212]() selects the appropriate tree structure based on schema type:

| Schema Type | Tree Structure | Use Case |
|-------------|----------------|----------|
| `string`, `string[]` | `RadixTree` | Full-text search with tokenization |
| `number`, `number[]` | `AVLTree` | Numeric range queries |
| `boolean`, `boolean[]` | `BoolNode` | Boolean filtering |
| `enum`, `enum[]` | `FlatTree` | Categorical data |
| `geopoint` | `BKDTree` | Geospatial radius/polygon queries |
| `vector[N]` | `VectorIndex` | Similarity-based vector search |

Sources: [packages/orama/src/components/index.ts:177-209]()

## Core API Functions

The primary API surface consists of database lifecycle and CRUD operations:

```mermaid
graph TB
    subgraph "Database Lifecycle"
        create["create(config)<br/>returns Orama instance"]
        save["save(db)<br/>returns RawData"]
        load["load(raw)<br/>returns Orama instance"]
    end
    
    subgraph "Document Operations"
        insert["insert(db, doc)<br/>adds single document"]
        insertMultiple["insertMultiple(db, docs)<br/>batch insert"]
        update["update(db, id, doc)<br/>updates document"]
        remove["remove(db, id)<br/>deletes document"]
    end
    
    subgraph "Search Operations"
        search["search(db, params)<br/>returns Results"]
        searchFullText["fullTextSearch()<br/>BM25 scoring"]
        searchVector["searchVector()<br/>HNSW similarity"]
        searchHybrid["hybridSearch()<br/>combined scoring"]
    end
    
    create --> insert
    create --> search
    insert --> update
    insert --> remove
    
    search --> searchFullText
    search --> searchVector
    search --> searchHybrid
    
    save --> create
    load --> create
```

**Function Signatures**

```typescript
// Database creation
create(config: {
  schema: AnySchema,
  components?: ObjectComponents,
  plugins?: OramaPlugin[]
}): Orama

// Document insertion
insert(db: Orama, doc: TypedDocument): string
insertMultiple(db: Orama, docs: TypedDocument[], batchSize?: number): void

// Search
search(db: Orama, params: SearchParams): Results
```

Sources: [README.md:64-117](), [packages/orama/src/types.ts:291-743]()

## Supported Data Types

Orama's schema system supports ten data types with array variants:

| Type | Description | Example |
|------|-------------|---------|
| `string` | Text for full-text search | `"Hello world"` |
| `number` | Numeric values (int/float) | `42`, `3.14` |
| `boolean` | Boolean values | `true`, `false` |
| `enum` | Categorical values | `"drama"`, `"comedy"` |
| `geopoint` | Geographic coordinates | `{ lat: 40.7128, lon: 74.0060 }` |
| `string[]` | Array of strings | `["red", "green", "blue"]` |
| `number[]` | Array of numbers | `[42, 91, 28.5]` |
| `boolean[]` | Array of booleans | `[true, false, false]` |
| `enum[]` | Array of enums | `["comedy", "action", "romance"]` |
| `vector[N]` | Fixed-size numeric vector | `[0.403, 0.192, 0.830]` |

**Nested Objects**

Schemas support nested object structures with dot-notation access:

```javascript
const db = create({
  schema: {
    title: 'string',
    meta: {
      rating: 'number',
      category: 'string'
    }
  }
})

// Accessed as "meta.rating" and "meta.category" in queries
```

Sources: [README.md:120-133](), [packages/orama/src/types.ts:67-92]()

## Three Search Modes

The search function dispatches to different implementations based on the `mode` parameter:

```mermaid
graph TB
    SearchEntry["search(db, params)"]
    
    ModeCheck{"params.mode"}
    
    FullText["fullTextSearch()<br/>packages/orama/src/methods/search-fulltext.ts"]
    Vector["searchVector()<br/>packages/orama/src/methods/search-vector.ts"]
    Hybrid["hybridSearch()<br/>packages/orama/src/methods/search-hybrid.ts"]
    
    FullTextLogic["• Tokenize query<br/>• Search RadixTree indexes<br/>• Calculate BM25 scores<br/>• Apply WHERE filters<br/>• Sort by relevance"]
    
    VectorLogic["• Query VectorIndex (HNSW)<br/>• Calculate similarity (cosine/euclidean)<br/>• Filter by similarity threshold<br/>• Apply WHERE filters"]
    
    HybridLogic["• Execute full-text search<br/>• Execute vector search<br/>• Normalize scores<br/>• Merge with weights<br/>• Return combined results"]
    
    SearchEntry --> ModeCheck
    
    ModeCheck -->|"'fulltext' (default)"| FullText
    ModeCheck -->|"'vector'"| Vector
    ModeCheck -->|"'hybrid'"| Hybrid
    
    FullText --> FullTextLogic
    Vector --> VectorLogic
    Hybrid --> HybridLogic
```

**Mode Selection**

| Mode | Constant | Use Case |
|------|----------|----------|
| Full-text | `MODE_FULLTEXT_SEARCH` | Keyword-based search with BM25 ranking |
| Vector | `MODE_VECTOR_SEARCH` | Semantic similarity search using embeddings |
| Hybrid | `MODE_HYBRID_SEARCH` | Combined text and vector search |

Sources: [packages/orama/src/methods/search.ts:21-41](), [packages/orama/src/types.ts:288-308]()

## BM25 Scoring Algorithm

Full-text search uses the BM25 (Best Match 25) algorithm for relevance scoring. The implementation calculates term frequency-inverse document frequency with field length normalization.

**BM25 Parameters**

```typescript
type BM25Params = {
  k?: number  // Term frequency saturation (default: 1.2, range: 1.2-2.0)
  b?: number  // Document length impact (default: 0.75, range: 0-1)
  d?: number  // Frequency normalization lower bound (default: 0.5)
}
```

**Score Calculation**

The BM25 function at [packages/orama/src/components/algorithms.ts:116-126]() implements:

```
IDF = log(1 + (N - df + 0.5) / (df + 0.5))
score = (IDF * (d + tf * (k + 1))) / (tf + k * (1 - b + b * fieldLength / avgFieldLength))
```

Where:
- `N` = total document count
- `df` = document frequency (documents containing term)
- `tf` = term frequency in document
- `fieldLength` = number of tokens in document field
- `avgFieldLength` = average field length across all documents

Sources: [packages/orama/src/components/algorithms.ts:116-126](), [packages/orama/src/types.ts:141-145]()

## Search Pipeline

The full-text search pipeline processes queries through multiple stages:

```mermaid
graph TB
    Query["Search Query<br/>{ term: 'laptop', properties: ['title', 'description'] }"]
    
    Tokenize["Tokenize Query<br/>tokenizer.tokenize()"]
    
    IndexLookup["Index Lookup<br/>RadixTree.find()"]
    
    FilterWhere["WHERE Clause Filtering<br/>index.searchByWhereClause()"]
    
    ScoreCalc["BM25 Score Calculation<br/>calculateResultScores()"]
    
    Threshold["Threshold Filtering<br/>all keywords vs any keyword"]
    
    Boost["Field Boosting<br/>multiply by property weights"]
    
    Sort["Sorting<br/>by score or custom sorter"]
    
    Pinning["Apply Pinning Rules<br/>promotional documents"]
    
    Paginate["Pagination<br/>limit + offset"]
    
    FetchDocs["Fetch Documents<br/>documentsStore.get()"]
    
    Results["Results<br/>{ hits, count, elapsed, facets }"]
    
    Query --> Tokenize
    Tokenize --> IndexLookup
    IndexLookup --> FilterWhere
    FilterWhere --> ScoreCalc
    ScoreCalc --> Threshold
    Threshold --> Boost
    Boost --> Sort
    Sort --> Pinning
    Pinning --> Paginate
    Paginate --> FetchDocs
    FetchDocs --> Results
```

**Key Pipeline Functions**

| Stage | Function | Location |
|-------|----------|----------|
| Tokenization | `tokenizer.tokenize()` | [packages/orama/src/components/tokenizer/index.ts]() |
| Index lookup | `RadixTree.find()` | [packages/orama/src/trees/radix.ts]() |
| WHERE filtering | `searchByWhereClause()` | [packages/orama/src/components/index.ts:594-771]() |
| Score calculation | `calculateResultScores()` | [packages/orama/src/components/index.ts:408-455]() |
| Threshold filtering | Logic in `search()` | [packages/orama/src/components/index.ts:538-592]() |
| Sorting | `sorter.sortBy()` | [packages/orama/src/components/sorter.ts]() |
| Pinning | `applyPinningRules()` | [packages/orama/src/components/pinning-manager.ts]() |

Sources: [packages/orama/src/methods/search-fulltext.ts:23-136](), [packages/orama/src/components/index.ts:457-592]()

## Index Metadata for Scoring

The `Index` component maintains metadata structures that enable BM25 scoring:

```mermaid
graph TB
    subgraph "Index Structure"
        Indexes["indexes<br/>Record<string, Tree>"]
        Frequencies["frequencies<br/>FrequencyMap"]
        TokenOccurrences["tokenOccurrences<br/>Record<string, Record<string, number>>"]
        AvgFieldLength["avgFieldLength<br/>Record<string, number>"]
        FieldLengths["fieldLengths<br/>Record<string, Record<InternalDocumentID, number>>"]
    end
    
    subgraph "Scoring Data Flow"
        Insert["insert() operation"]
        InsertDoc["insertDocumentScoreParameters()"]
        InsertToken["insertTokenScoreParameters()"]
        Calculate["calculateResultScores()<br/>during search"]
    end
    
    Insert --> InsertDoc
    Insert --> InsertToken
    
    InsertDoc --> AvgFieldLength
    InsertDoc --> FieldLengths
    InsertDoc --> Frequencies
    
    InsertToken --> Frequencies
    InsertToken --> TokenOccurrences
    
    AvgFieldLength --> Calculate
    FieldLengths --> Calculate
    Frequencies --> Calculate
    TokenOccurrences --> Calculate
```

**Metadata Structures**

| Structure | Type | Purpose |
|-----------|------|---------|
| `frequencies` | `FrequencyMap` | Term frequency (TF) per document per property |
| `tokenOccurrences` | `Record<string, Record<string, number>>` | Document frequency (DF) per token per property |
| `avgFieldLength` | `Record<string, number>` | Average token count per property |
| `fieldLengths` | `Record<string, Record<InternalDocumentID, number>>` | Token count per document per property |

These structures are populated during insertion at [packages/orama/src/components/index.ts:79-119]() and consumed during search scoring at [packages/orama/src/components/index.ts:408-455]().

Sources: [packages/orama/src/components/index.ts:42-77](), [packages/orama/src/components/index.ts:79-136]()

## Query Features

Full-text search supports multiple query features:

**Fuzzy Matching (Tolerance)**

The `tolerance` parameter specifies maximum Levenshtein distance for fuzzy matching:

```javascript
search(db, {
  term: 'laptop',
  tolerance: 2  // Matches "laptpo", "laptp", etc.
})
```

**Exact Matching**

The `exact` parameter disables fuzzy matching and stemming:

```javascript
search(db, {
  term: 'running',
  exact: true  // Only matches "running", not "run" or "runs"
})
```

**Threshold Parameter**

The `threshold` parameter controls how many search terms must match:

```javascript
// threshold: 0 = all terms must match (AND behavior)
search(db, { term: 'red headphones', threshold: 0 })  

// threshold: 1 = any term can match (OR behavior)
search(db, { term: 'red headphones', threshold: 1 })

// threshold: 0-1 = percentage of partial matches to include
search(db, { term: 'red headphones', threshold: 0.5 })
```

The threshold implementation at [packages/orama/src/components/index.ts:538-592]() filters results based on keyword match counts.

Sources: [packages/orama/src/types.ts:329-470](), [packages/orama/tests/threshold.test.ts:1-204]()

## WHERE Clause Filtering

The WHERE clause system supports complex boolean logic and operator-based filtering:

```mermaid
graph TB
    WhereClause["WHERE Clause<br/>{ price: { lt: 100 }, category: 'electronics' }"]
    
    LogicalOps{"Logical Operator?"}
    
    AndOp["AND<br/>setIntersection()"]
    OrOp["OR<br/>setUnion()"]
    NotOp["NOT<br/>setDifference()"]
    PropertyOp["Property Operation"]
    
    TypeCheck{"Tree Type"}
    
    RadixOp["Radix: tokenize + find()"]
    AVLOp["AVL: greaterThan/lessThan/between"]
    BoolOp["Bool: true/false sets"]
    FlatOp["Flat: eq/in/nin operations"]
    BKDOp["BKD: radius/polygon search"]
    
    ResultSet["Set<InternalDocumentID>"]
    
    WhereClause --> LogicalOps
    
    LogicalOps -->|and| AndOp
    LogicalOps -->|or| OrOp
    LogicalOps -->|not| NotOp
    LogicalOps -->|property| PropertyOp
    
    PropertyOp --> TypeCheck
    
    TypeCheck --> RadixOp
    TypeCheck --> AVLOp
    TypeCheck --> BoolOp
    TypeCheck --> FlatOp
    TypeCheck --> BKDOp
    
    RadixOp --> ResultSet
    AVLOp --> ResultSet
    BoolOp --> ResultSet
    FlatOp --> ResultSet
    BKDOp --> ResultSet
    
    AndOp --> ResultSet
    OrOp --> ResultSet
    NotOp --> ResultSet
```

**Supported Operators**

| Data Type | Operators | Example |
|-----------|-----------|---------|
| `number` | `gt`, `gte`, `lt`, `lte`, `eq`, `between` | `{ price: { lt: 100 } }` |
| `string` | Exact match, array of values | `{ category: 'electronics' }` |
| `boolean` | Direct value | `{ inStock: true }` |
| `enum` | `eq`, `in`, `nin` | `{ genre: { in: ['drama', 'comedy'] } }` |
| `enum[]` | `containsAll`, `containsAny` | `{ tags: { containsAll: ['new', 'sale'] } }` |
| `geopoint` | `radius`, `polygon` | `{ location: { radius: { coordinates: {...}, value: 5, unit: 'km' } } }` |

**Logical Operators**

```javascript
// AND: all conditions must match
where: {
  and: [
    { price: { lt: 100 } },
    { category: 'electronics' }
  ]
}

// OR: any condition can match
where: {
  or: [
    { category: 'electronics' },
    { category: 'appliances' }
  ]
}

// NOT: exclude matching documents
where: {
  not: { category: 'discontinued' }
}
```

Sources: [packages/orama/src/components/index.ts:594-771](), [packages/orama/src/types.ts:182-255]()

## Performance Optimizations

The search implementation includes several performance optimizations:

**Early Filtering**

WHERE clause filters are evaluated before scoring to reduce the working set:

```javascript
// Filter applied early, only filtered documents are scored
const whereFiltersIDs = index.searchByWhereClause(index, tokenizer, params.where, language)
```

**Lazy Document Fetching**

Full documents are retrieved only after pagination, not during scoring:

```javascript
// Documents fetched only for the current page
for (let i = offset; i < limit + offset; i++) {
  const fullDoc = documentsStore.get(docs, id)  // Lazy fetch
}
```

**Score Caching**

BM25 scores are calculated once and stored in a `Map` for reuse:

```javascript
const resultsMap = new Map<InternalDocumentID, number>()
// Scores accumulated across properties
resultsMap.set(internalId, resultsMap.get(internalId)! + bm25 * boostPerProperty)
```

**Internal Document IDs**

The `InternalDocumentIDStore` maps string document IDs to numeric internal IDs for efficient array indexing and set operations.

Sources: [packages/orama/src/methods/search-fulltext.ts:58-133](), [packages/orama/src/methods/search.ts:101-137](), [packages/orama/src/components/index.ts:408-455]()

## Vector Search Overview

Vector search uses the HNSW (Hierarchical Navigable Small World) algorithm for approximate nearest neighbor search:

```javascript
const results = search(db, {
  mode: 'vector',
  vector: {
    value: [0.938292, 0.284961, 0.248264],  // Query embedding
    property: 'embedding'  // Schema property containing vectors
  },
  similarity: 0.85  // Minimum similarity threshold (default: 0.8)
})
```

**Similarity Metrics**

The `VectorIndex` implementation supports two distance metrics:
- **Cosine similarity**: Measures angle between vectors (default)
- **Euclidean distance**: Measures straight-line distance

Vector search details are covered in [Vector Search](#2.5).

Sources: [README.md:135-171](), [packages/orama/src/types.ts:646-743]()

## Hybrid Search Overview

Hybrid search combines full-text and vector search with configurable weights:

```javascript
const results = search(db, {
  mode: 'hybrid',
  term: 'noise cancelling headphones',  // For full-text search
  vector: {
    value: [0.1, 0.2, 0.3],  // For vector search
    property: 'embedding'
  },
  hybridWeights: {
    text: 0.7,    // 70% weight to full-text results
    vector: 0.3   // 30% weight to vector results
  }
})
```

The implementation:
1. Executes full-text search
2. Executes vector search
3. Normalizes scores using min-max scaling
4. Merges results with weighted combination
5. Sorts by combined score

Hybrid search details are covered in [Hybrid Search](#2.6).

Sources: [packages/orama/src/types.ts:505-644]()

## Plugin Hook System

Plugins can intercept operations at specific lifecycle points:

```mermaid
graph LR
    subgraph "Document Lifecycle Hooks"
        beforeInsert["beforeInsert(db, id, doc)"]
        afterInsert["afterInsert(db, id, doc)"]
        beforeRemove["beforeRemove(db, id, doc)"]
        afterRemove["afterRemove(db, id, doc)"]
        beforeUpdate["beforeUpdate(db, id, doc)"]
        afterUpdate["afterUpdate(db, id, doc)"]
    end
    
    subgraph "Search Lifecycle Hooks"
        beforeSearch["beforeSearch(db, params, language)"]
        afterSearch["afterSearch(db, params, language, results)"]
    end
    
    subgraph "Database Lifecycle Hooks"
        afterCreate["afterCreate(db)"]
    end
```

**Hook Execution**

Hooks are executed in registration order and can be synchronous or asynchronous. Multiple plugins can register the same hook, forming a chain:

```javascript
const plugin1 = {
  beforeInsert: async (db, id, doc) => {
    // Hook logic 1
  }
}

const plugin2 = {
  beforeInsert: async (db, id, doc) => {
    // Hook logic 2 (executes after plugin1)
  }
}
```

Detailed plugin architecture is covered in [Plugin System](#3) and [Plugin Architecture](#3.1).

Sources: [packages/orama/src/types.ts:875-915](), [packages/orama/src/types.ts:1154-1171]()

## Serialization and Persistence

The `save()` and `load()` functions enable index serialization:

```javascript
// Save entire index to JSON
const raw = await save(db)

// Load from serialized data
const db = await create({ schema })
await load(db, raw)
```

**Serialization Strategy**

Each component implements `save()` and `load()` methods:
- `IIndex.save()` serializes all tree structures
- `IDocumentsStore.save()` serializes document storage
- `ISorter.save()` serializes sorting metadata
- `IPinning.save()` serializes pinning rules

The serialization implementation at [packages/orama/src/components/index.ts:861-904]() converts each tree type to JSON using its `toJSON()` method.

For advanced serialization formats (msgpack, dpack, etc.), see [Data Persistence](#3.5).

Sources: [packages/orama/src/types.ts:1014-1015](), [packages/orama/src/components/index.ts:861-904]()

---


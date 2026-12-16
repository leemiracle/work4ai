<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 3 Embeddings Database Deep Dive · fetched 2026-11-19 -->

# Embeddings Database Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/configuration.md](docs/api/configuration.md)
- [docs/embeddings/index.md](docs/embeddings/index.md)
- [docs/embeddings/indexing.md](docs/embeddings/indexing.md)
- [docs/embeddings/query.md](docs/embeddings/query.md)
- [docs/workflow/index.md](docs/workflow/index.md)
- [examples/24_Whats_new_in_txtai_4_0.ipynb](examples/24_Whats_new_in_txtai_4_0.ipynb)
- [examples/workflow_quickstart.py](examples/workflow_quickstart.py)
- [src/python/txtai/embeddings/base.py](src/python/txtai/embeddings/base.py)
- [src/python/txtai/embeddings/index/configuration.py](src/python/txtai/embeddings/index/configuration.py)
- [test/python/testembeddings.py](test/python/testembeddings.py)

</details>



The embeddings database is the foundational component of txtai, serving as a unified system that integrates vector indexes (both sparse and dense), content storage (relational database), and graph networks. This document provides a detailed technical explanation of how the embeddings database works, its architecture, components, operations, and capabilities.

The `Embeddings` class in [src/python/txtai/embeddings/base.py:22-702]() acts as the central orchestrator that manages all components and provides a consistent API for indexing, searching, and managing semantic data.

For information about specific capabilities, see:
- [Architecture and Components](#3.1) — Core components and how they work together
- [Vector Search](#3.2) — Dense, sparse, and hybrid vector search
- [Content Storage and SQL](#3.3) — Database integration and SQL queries
- [Graph Networks](#3.4) — Relationship modeling and graph analysis
- [Index Operations](#3.5) — Indexing, updating, deleting, and transforming data

## Embeddings Database Architecture

The embeddings database is composed of multiple specialized components that work together to provide semantic search, content storage, and relationship modeling. Each component is optional and can be enabled based on the requirements of the application.

### Embeddings Database Components Diagram

```mermaid
graph TB
    subgraph "Embeddings Database (Embeddings class)"
        Embeddings["Embeddings\nCentral Orchestrator"]
        
        subgraph "Vector Indexing"
            Model["model: Vectors\nTransforms data to vectors"]
            ANN["ann: ANN\nDense vector index"]
            Scoring["scoring: Scoring\nSparse vector/keyword index"]
            Reducer["reducer: Reducer\nDimensionality reduction (PCA)"]
        end
        
        subgraph "Content Storage"
            Database["database: Database\nSQLite/DuckDB content store"]
            Ids["ids: IndexIds\nID mapping (when content disabled)"]
            Functions["functions: Functions\nResolvable SQL functions"]
        end
        
        subgraph "Relationships"
            Graph["graph: Graph\nNetworkX-based relationships"]
        end
        
        subgraph "Advanced Features"
            Indexes["indexes: Indexes\nMultiple specialized subindexes"]
            Query["query: Query\nNatural language to SQL"]
        end
        
        Embeddings --> Model
        Embeddings --> ANN
        Embeddings --> Scoring
        Embeddings --> Database
        Embeddings --> Graph
        Embeddings --> Indexes
        Embeddings --> Reducer
        Embeddings --> Query
        Embeddings --> Ids
        Embeddings --> Functions
    end
    
    subgraph "Factory Classes"
        VectorsFactory["VectorsFactory\nCreates vector models"]
        ANNFactory["ANNFactory\nCreates ANN backends"]
        DatabaseFactory["DatabaseFactory\nCreates database backends"]
        GraphFactory["GraphFactory\nCreates graph instances"]
        ScoringFactory["ScoringFactory\nCreates scoring instances"]
    end
    
    VectorsFactory -.->|creates| Model
    ANNFactory -.->|creates| ANN
    DatabaseFactory -.->|creates| Database
    GraphFactory -.->|creates| Graph
    ScoringFactory -.->|creates| Scoring
```

Sources:
- [src/python/txtai/embeddings/base.py:22-83]()
- [src/python/txtai/embeddings/base.py:761-846]()

## Component Initialization and Configuration

The embeddings database is initialized through the `Embeddings` class constructor, which accepts a configuration dictionary. Components are created lazily based on the configuration settings.

### Key Configuration Parameters

| Parameter | Purpose | Creates Component |
|-----------|---------|-------------------|
| `path` | Model path for dense vectors | `model: Vectors` |
| `scoring` | Sparse/keyword index config | `scoring: Scoring` |
| `keyword` | Shortcut for keyword index | `scoring: Scoring` |
| `sparse` | Shortcut for sparse vectors | `scoring: Scoring` |
| `hybrid` | Enable both dense + sparse | `ann: ANN` + `scoring: Scoring` |
| `content` | Enable content storage | `database: Database` |
| `graph` | Enable graph network | `graph: Graph` |
| `indexes` | Define subindexes | `indexes: Indexes` |
| `pca` | PCA components for reduction | `reducer: Reducer` |
| `backend` | ANN backend selection | `ann: ANN` |

Sources:
- [src/python/txtai/embeddings/base.py:30-83]()
- [src/python/txtai/embeddings/base.py:823-875]()

### Embeddings Class Structure

```mermaid
classDiagram
    class Embeddings {
        +config: dict
        +model: Vectors
        +ann: ANN
        +database: Database
        +scoring: Scoring
        +graph: Graph
        +reducer: Reducer
        +query: Query
        +ids: IndexIds
        +indexes: Indexes
        +functions: Functions
        +archive: Archive
        +index(documents, reindex, checkpoint)
        +upsert(documents, checkpoint)
        +delete(ids)
        +reindex(config, function)
        +search(query, limit, weights, index, parameters, graph)
        +batchsearch(queries, limit, weights, index, parameters, graph)
        +transform(document, category, index)
        +batchtransform(documents, category, index)
        +similarity(query, data)
        +batchsimilarity(queries, data)
        +count()
        +save(path, cloud)
        +load(path, cloud, config)
        +close()
    }
    
    class Transform {
        +__call__(stream, buffer)
    }
    
    class Stream {
        +__call__(documents)
    }
    
    class Search {
        +__call__(queries, limit, weights, index, parameters)
    }
    
    Embeddings --> Transform : uses during indexing
    Embeddings --> Stream : uses during indexing
    Embeddings --> Search : uses during search
```

Sources:
- [src/python/txtai/embeddings/base.py:22-702]()
- [src/python/txtai/embeddings/index/index.py:17-396]()
- [src/python/txtai/embeddings/search/search.py:17-267]()

## Index Operations

The embeddings database supports several core operations for building and maintaining the index. These operations work across all enabled components (vectors, database, scoring, graph).

### Index Operation Methods

| Method | Description | Components Affected | Key Parameters |
|--------|-------------|---------------------|----------------|
| `index` | Build index from scratch | All components | documents, reindex, checkpoint |
| `upsert` | Add/update documents | All components | documents, checkpoint |
| `delete` | Remove documents by ID | All components | ids |
| `reindex` | Rebuild with new config | All components | config, function |
| `transform` | Convert text to vector | model only | document, category, index |
| `batchtransform` | Batch text to vectors | model only | documents, category, index |

Sources:
- [src/python/txtai/embeddings/base.py:103-335]()

### Index Operation Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Embeddings
    participant Stream
    participant Transform
    participant Vectors
    participant ANN
    participant Database
    participant Scoring
    participant Graph
    
    User->>Embeddings: index(documents)
    Embeddings->>Embeddings: initindex(reindex=False)
    Embeddings->>Stream: Stream(documents)
    Stream->>Transform: Transform(stream, buffer)
    
    loop For each document
        Transform->>Vectors: batchtransform(batch)
        Vectors->>Transform: embeddings vectors
        Transform->>Database: insert(id, data, tags)
        Transform->>Scoring: index document (if sparse)
    end
    
    Transform->>Embeddings: (ids, dimensions, embeddings)
    
    opt PCA enabled
        Embeddings->>Embeddings: Reducer(embeddings, pca)
    end
    
    Embeddings->>ANNFactory: createann()
    ANNFactory->>Embeddings: ann instance
    Embeddings->>ANN: index(embeddings)
    
    opt Sparse enabled
        Embeddings->>Scoring: index()
    end
    
    opt Graph enabled
        Embeddings->>Graph: index(Search, Ids, batchsimilarity)
    end
    
    Embeddings->>User: Index complete
```

Sources:
- [src/python/txtai/embeddings/base.py:103-156]()
- [src/python/txtai/embeddings/index/index.py:17-396]()

### Upsert Operation

The `upsert` operation allows incremental updates to an existing index. If the index doesn't exist, it performs a standard index operation. For existing indexes, it appends new embeddings and updates the database.

```mermaid
flowchart TD
    Start["upsert(documents)"] --> CheckExists{"Index exists?"}
    CheckExists -->|No| StandardIndex["Call index(documents)"]
    CheckExists -->|Yes| CreateTransform["Create Transform\n(Action.UPSERT)"]
    
    CreateTransform --> ProcessDocs["Process documents\nthrough Stream"]
    ProcessDocs --> Transform["Transform to vectors\nInsert/update in database"]
    
    Transform --> UpdateANN["ann.append(embeddings)"]
    UpdateANN --> UpdateScoring["scoring.upsert()\nif sparse enabled"]
    UpdateScoring --> UpdateIndexes["indexes.upsert()\nif subindexes enabled"]
    UpdateIndexes --> UpdateGraph["graph.upsert()\nif graph enabled"]
    
    StandardIndex --> End["Complete"]
    UpdateGraph --> End
```

Sources:
- [src/python/txtai/embeddings/base.py:155-202]()

### Delete Operation

The `delete` operation removes documents from all components of the embeddings database.

```mermaid
flowchart TD
    Start["delete(ids)"] --> GetIndices["Get internal indices\nfrom database or ids list"]
    GetIndices --> DeleteDB["database.delete(ids)"]
    DeleteDB --> DeleteANN["ann.delete(indices)\nif dense enabled"]
    DeleteANN --> DeleteScoring["scoring.delete(indices)\nif sparse enabled"]
    DeleteScoring --> DeleteIndexes["indexes.delete(indices)\nif subindexes enabled"]
    DeleteIndexes --> DeleteGraph["graph.delete(indices)\nif graph enabled"]
    DeleteGraph --> Return["Return deleted ids"]
```

Sources:
- [src/python/txtai/embeddings/base.py:203-258]()

## Vector Search

Vector search is the core capability of the embeddings database. It converts text into embeddings vectors where similar concepts produce similar vectors, enabling semantic matching beyond keyword matching.

### Vector Search Types

The embeddings database supports three types of vector search:

| Search Type | Configuration | Component | Use Case |
|-------------|---------------|-----------|----------|
| Dense | `path` parameter | `ann: ANN` | Semantic similarity using transformer models |
| Sparse | `sparse` or `keyword` parameter | `scoring: Scoring` | Keyword matching or learned sparse retrieval |
| Hybrid | `hybrid` parameter | Both `ann` + `scoring` | Combines dense and sparse for improved accuracy |

Sources:
- [src/python/txtai/embeddings/base.py:713-732]()
- [src/python/txtai/embeddings/base.py:848-875]()

### Search Methods

The `Embeddings` class provides several search methods:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `search` | Search for similar documents | query, limit, weights, index, parameters, graph | List of (id, score) or dicts or graph |
| `batchsearch` | Batch search multiple queries | queries, limit, weights, index, parameters, graph | List of results per query |
| `similarity` | Compute similarity to data | query, data | List of (id, score) |
| `batchsimilarity` | Batch similarity computation | queries, data | List of (id, score) per query |
| `explain` | Explain token importance | query, texts, limit | List of dicts with token scores |
| `terms` | Extract keyword terms | query | Query reduced to terms |
| `batchterms` | Batch keyword extraction | queries | List of term strings |

Sources:
- [src/python/txtai/embeddings/base.py:358-504]()

### Vector Search Process

```mermaid
sequenceDiagram
    participant User
    participant Embeddings
    participant Search
    participant Vectors
    participant ANN
    participant Scoring
    participant Database
    
    User->>Embeddings: search(query, limit)
    Embeddings->>Search: Search(self)(query)
    Search->>Vectors: batchtransform([query])
    Vectors->>Search: query embedding
    
    alt Dense Search
        Search->>ANN: search(embedding, limit)
        ANN->>Search: (indices, scores)
    end
    
    alt Sparse Search
        Search->>Scoring: search(query, limit)
        Scoring->>Search: (indices, scores)
    end
    
    alt Hybrid Search
        Search->>ANN: search(embedding, limit*2)
        Search->>Scoring: search(query, limit*2)
        Search->>Search: Merge results with weights
    end
    
    opt Content enabled
        Search->>Database: get(indices)
        Database->>Search: document content
    end
    
    Search->>Embeddings: results
    Embeddings->>User: [(id, score)] or [dict]
```

Sources:
- [src/python/txtai/embeddings/base.py:358-406]()
- [src/python/txtai/embeddings/search/search.py:17-267]()

## Content Storage and SQL

When content storage is enabled via the `content` parameter, the embeddings database creates a relational database (SQLite or DuckDB) to store document content alongside vectors. This enables SQL queries that combine semantic search with structured filtering.

### Content Database Configuration

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `content` | Enable content storage | `False` |
| `backend` | Database backend | `"sqlite"` (or `"duckdb"`) |
| `objects` | Enable object/binary storage | `False` |
| `columns` | Custom column definitions | `{"text": "text"}` |

Sources:
- [src/python/txtai/embeddings/base.py:961-981]()

### SQL with SIMILAR() Function

The embeddings database extends SQL with a custom `similar()` function that performs vector search within SQL queries. The SQL parser extracts the `similar()` clause, executes it as a vector search, and injects the results into the main SQL query.

```mermaid
flowchart TD
    SQLQuery["SQL Query with similar()"] --> Parser["SQL Parser\nDatabase.parse()"]
    
    Parser --> ExtractSimilar["Extract similar() clause"]
    Parser --> ExtractFilters["Extract WHERE filters"]
    Parser --> ExtractColumns["Extract SELECT columns"]
    
    ExtractSimilar --> VectorSearch["Execute Vector Search\nEmbeddings.search()"]
    VectorSearch --> IndexIds["Get matching indices"]
    
    IndexIds --> InjectIds["Inject ids into SQL\nWHERE indexid IN (...)"]
    ExtractFilters --> InjectIds
    ExtractColumns --> InjectIds
    
    InjectIds --> ExecuteSQL["Execute SQL Query\nDatabase.execute()"]
    ExecuteSQL --> Results["Query Results"]
```

Sources:
- [src/python/txtai/embeddings/search/search.py:128-188]()

### SQL Query Examples

```sql
-- Basic semantic search with content
SELECT id, text, score FROM txtai WHERE similar('feel good story')

-- Semantic search with filters
SELECT text, date FROM txtai 
WHERE similar('machine learning') AND score >= 0.5 AND date >= '2023-01-01'

-- Aggregation with semantic search
SELECT count(*) FROM txtai WHERE similar('climate change') AND score >= 0.3

-- Using custom columns
SELECT title, author, score FROM txtai 
WHERE similar('natural language processing')
```

Sources:
- [src/python/txtai/embeddings/base.py:358-406]()
- [docs/embeddings/query.md:34-121]()

### Query Translation

The embeddings database can translate natural language queries into SQL statements using the `query` component. This allows users to express complex filtering requirements in natural language.

```mermaid
flowchart LR
    NLQuery["Natural Language Query\ne.g. 'feel good story since yesterday'"] --> Query["query: Query\nTranslation Model"]
    Query --> SQLQuery["SQL Query\nWHERE similar() AND date >= ..."]
    SQLQuery --> Search["search() execution"]
    Search --> Results["Filtered Results"]
```

Example:
- Input: "feel good story since yesterday"
- Output: `SELECT id, text, score FROM txtai WHERE similar('feel good story') AND entry >= date('now', '-1 day')`

The query translation model can be configured via the `query` parameter. Default model: `NeuML/t5-small-txtsql`.

Sources:
- [src/python/txtai/embeddings/base.py:856-867]()
- [docs/embeddings/query.md:8-17]()

## Graph Networks

The embeddings database supports graph networks through the `graph` component, which uses NetworkX to model relationships between documents. Graphs are built automatically during indexing based on similarity and can be queried using openCypher syntax.

### Graph Configuration

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `graph` | Enable graph network | `True` or `{"limit": 15}` |
| `graph.limit` | Max edges per node | `15` |
| `graph.topics` | Enable topic extraction | `True` |

Sources:
- [src/python/txtai/embeddings/base.py:838-840]()

### Graph Creation Process

```mermaid
flowchart TD
    IndexComplete["Index Complete\nVectors + Database ready"] --> GraphIndex["graph.index(Search, Ids, batchsimilarity)"]
    
    GraphIndex --> ForEachDoc["For each document"]
    ForEachDoc --> FindSimilar["Find similar documents\nusing batchsimilarity()"]
    FindSimilar --> CreateEdges["Create edges\nbased on similarity scores"]
    CreateEdges --> AddToGraph["Add nodes and edges\nto NetworkX graph"]
    
    AddToGraph --> MoreDocs{"More docs?"}
    MoreDocs -->|Yes| ForEachDoc
    MoreDocs -->|No| TopicAnalysis["Topic Analysis\n(if enabled)"]
    TopicAnalysis --> GraphComplete["Graph Complete"]
```

Sources:
- [src/python/txtai/embeddings/base.py:152-153]()

### Graph Queries

Graph queries use openCypher syntax to traverse relationships:

```cypher
-- Find path between nodes
MATCH P=({id: 0})-[*1..3]->({id: 5})
RETURN P

-- Find connected components
MATCH (n)-[r]->(m)
RETURN n, r, m
```

Standard search results can be returned as graph structures by setting `graph=True`:

```python
# Returns graph structure instead of list
results = embeddings.search("query", graph=True)
```

Sources:
- [src/python/txtai/embeddings/base.py:398-404]()

## Advanced Features

The embeddings database includes several advanced features for specialized use cases.

### Subindexes

Subindexes allow creating multiple specialized indexes within a single embeddings database. Each subindex can use a different vector model optimized for a specific domain.

```mermaid
graph TD
    Embeddings["Embeddings\nMain Index"] --> Indexes["indexes: Indexes"]
    
    Indexes --> Index1["Subindex 1\nmodel: ModelA"]
    Indexes --> Index2["Subindex 2\nmodel: ModelB"]
    Indexes --> Index3["Subindex 3\nmodel: ModelC"]
    
    Index1 --> ANN1["ann: ANN\nSpecialized vectors"]
    Index2 --> ANN2["ann: ANN\nSpecialized vectors"]
    Index3 --> ANN3["ann: ANN\nSpecialized vectors"]
    
    Query["Search Query"] --> Indexes
    Indexes --> Results["Merged Results"]
```

Configuration example:
```python
config = {
    "indexes": {
        "medical": {"path": "model/medical-embeddings"},
        "legal": {"path": "model/legal-embeddings"}
    }
}
```

Sources:
- [src/python/txtai/embeddings/base.py:74-74]()
- [test/python/testembeddings.py:525-573]()

### Dimensionality Reduction

PCA (Principal Component Analysis) can be applied to reduce vector dimensions, particularly useful for word vector models.

```mermaid
flowchart LR
    Embeddings["Raw Embeddings"] --> PCA["Reducer\nPCA transformation"]
    PCA --> Reduced["Reduced Embeddings"]
    Reduced --> ANN["Store in ANN"]
    
    Query["Query Vector"] --> PCA
```

Configuration:
```python
config = {"pca": 3}  # Reduce to 3 principal components
```

Sources:
- [src/python/txtai/embeddings/base.py:44-44]()
- [src/python/txtai/embeddings/base.py:125-127]()
- [src/python/txtai/embeddings/index/index.py:321-376]()

### Quantization

Scalar quantization reduces memory usage by storing vectors with lower precision (1-8 bit).

```python
config = {
    "path": "sentence-transformers/all-MiniLM-L6-v2",
    "quantize": 1  # 1-bit quantization
}
```

Sources:
- [test/python/testembeddings.py:358-371]()

## Persistence

The embeddings database supports saving and loading indexes to/from disk or cloud storage. All components are persisted together in a directory structure.

### Save/Load Operations

| Method | Description | Parameters |
|--------|-------------|------------|
| `save(path, cloud)` | Save index to path | path: local path or archive name; cloud: cloud config |
| `load(path, cloud, config)` | Load index from path | path: local path or archive name; cloud: cloud config; config: override config |
| `exists(path, cloud)` | Check if index exists | path: local path; cloud: cloud config |

Sources:
- [src/python/txtai/embeddings/base.py:506-662]()

### Index Directory Structure

```
index_directory/
├── config.json              # Index configuration
├── embeddings               # Dense vectors (ANN index)
├── documents                # Content database (SQLite/DuckDB)
├── scoring                  # Sparse vectors (if enabled)
├── graph                    # Graph network (if enabled)
├── indexes/                 # Subindexes (if enabled)
│   ├── index1/
│   └── index2/
├── lsa                      # PCA reducer (if enabled)
└── ids                      # ID mapping (if content disabled)
```

Sources:
- [src/python/txtai/embeddings/base.py:605-662]()

### Persistence Flow

```mermaid
sequenceDiagram
    participant User
    participant Embeddings
    participant Config
    participant ANN
    participant Database
    participant Scoring
    participant Graph
    participant Cloud
    
    User->>Embeddings: save(path)
    Embeddings->>Config: save(config, path)
    
    opt ANN enabled
        Embeddings->>ANN: save(path/embeddings)
    end
    
    opt Database enabled
        Embeddings->>Database: save(path/documents)
    end
    
    opt Scoring enabled
        Embeddings->>Scoring: save(path/scoring)
    end
    
    opt Graph enabled
        Embeddings->>Graph: save(path/graph)
    end
    
    opt Cloud configured
        Embeddings->>Cloud: save(path)
    end
    
    Embeddings->>User: Complete
```

Sources:
- [src/python/txtai/embeddings/base.py:605-662]()

### Cloud Storage

The embeddings database supports cloud storage backends (S3, GCS, Azure) for saving and loading indexes:

```python
# Save to cloud
embeddings.save("myindex", cloud={"provider": "s3", "bucket": "mybucket"})

# Load from cloud
embeddings.load("myindex", cloud={"provider": "s3", "bucket": "mybucket"})
```

Sources:
- [src/python/txtai/embeddings/base.py:547-549]()
- [src/python/txtai/embeddings/base.py:659-661]()

## Complete Index Lifecycle

The following diagram shows the complete lifecycle of an embeddings database from creation to querying:

```mermaid
stateDiagram-v2
    [*] --> Created: Embeddings(config)
    Created --> Configured: configure(config)
    
    Configured --> Indexing: index(documents)
    Indexing --> Indexed: Index complete
    
    Indexed --> Searching: search(query)
    Searching --> Indexed: Results returned
    
    Indexed --> Updating: upsert(documents)
    Updating --> Indexed: Updates applied
    
    Indexed --> Deleting: delete(ids)
    Deleting --> Indexed: Deletions applied
    
    Indexed --> Reindexing: reindex(config)
    Reindexing --> Indexed: Reindex complete
    
    Indexed --> Saving: save(path)
    Saving --> Persisted: Saved to disk/cloud
    
    Persisted --> Loading: load(path)
    Loading --> Indexed: Loaded from disk/cloud
    
    Indexed --> Closing: close()
    Closing --> [*]
```

Sources:
- [src/python/txtai/embeddings/base.py:30-702]()

## Conclusion

txtai's search capabilities provide a flexible and powerful system for finding relevant information using semantic understanding, structured queries, and relationship analysis. The combination of vector search, SQL integration, and graph capabilities allows for a wide range of search use cases, from simple semantic matching to complex data exploration and analysis.

By supporting multiple search modalities and index types, txtai enables developers to build sophisticated search applications that understand the meaning behind user queries and deliver contextually relevant results.

Sources:
- [src/python/txtai/embeddings/base.py:1-1045]()
- [docs/embeddings/index.md:1-121]()
- [docs/embeddings/query.md:1-180]()

---


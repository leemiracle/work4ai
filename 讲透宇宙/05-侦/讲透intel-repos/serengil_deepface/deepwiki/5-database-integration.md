<!-- source: DeepWiki mcp.deepwiki.com · repo serengil/deepface · page 5 Database Integration · fetched 2026-11-19 -->

# Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deepface/modules/database/mongo.py](deepface/modules/database/mongo.py)
- [deepface/modules/database/neo4j.py](deepface/modules/database/neo4j.py)
- [deepface/modules/database/pgvector.py](deepface/modules/database/pgvector.py)
- [deepface/modules/database/postgres.py](deepface/modules/database/postgres.py)
- [deepface/modules/database/types.py](deepface/modules/database/types.py)
- [deepface/modules/database/weaviate.py](deepface/modules/database/weaviate.py)
- [deepface/modules/datastore.py](deepface/modules/datastore.py)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [requirements_local](requirements_local)

</details>



This document covers the database-backed face recognition system in DeepFace, which provides persistent storage for facial embeddings with support for exact and approximate nearest neighbor (ANN) search across multiple database backends.

For file-based face recognition using pickle files and directory structures, see [Face Recognition](#4.2). For the high-level API functions that use these database features, see [Registration & Search Operations](#5.2).

## Purpose and Scope

The database integration layer enables DeepFace to store facial embeddings in external databases for scalable face recognition workloads. The system abstracts six different database backends through a unified interface, supporting both traditional databases (PostgreSQL, MongoDB) that require external indexing and vector databases (Weaviate, Neo4j, PGVector, Pinecone) that manage indexes natively.

Key capabilities:
- **Registration**: Store facial embeddings with metadata
- **Exact Search**: Brute-force distance calculations across all embeddings
- **ANN Search**: Fast approximate nearest neighbor retrieval using indexes
- **Multiple Backends**: Pluggable database implementations

Sources: [deepface/modules/datastore.py:1-733](), [README.md:70-98]()

## System Architecture

The database integration system consists of three layers: the public API in the `datastore` module, an abstract base class defining the database contract, and concrete implementations for each supported database.

### Datastore Module Components

```mermaid
graph TB
    subgraph "Public API Layer"
        register["register()<br/>deepface.modules.datastore"]
        search["search()<br/>deepface.modules.datastore"]
        build_index["build_index()<br/>deepface.modules.datastore"]
    end
    
    subgraph "Abstraction Layer"
        Database["Database ABC<br/>deepface.modules.database.types"]
        inventory["database_inventory<br/>deepface.modules.database.inventory"]
        connect["__connect_database()<br/>helper function"]
    end
    
    subgraph "Vector Databases"
        WeaviateClient["WeaviateClient<br/>deepface.modules.database.weaviate"]
        Neo4jClient["Neo4jClient<br/>deepface.modules.database.neo4j"]
        PGVectorClient["PGVectorClient<br/>deepface.modules.database.pgvector"]
        PineconeClient["PineconeClient<br/>deepface.modules.database.pinecone"]
    end
    
    subgraph "Traditional Databases"
        PostgresClient["PostgresClient<br/>deepface.modules.database.postgres"]
        MongoDbClient["MongoDbClient<br/>deepface.modules.database.mongo"]
    end
    
    subgraph "External Libraries"
        faiss["faiss<br/>IndexHNSWFlat<br/>ANN indexing"]
        psycopg["psycopg<br/>PostgreSQL driver"]
        pymongo["pymongo<br/>MongoDB driver"]
        weaviate_lib["weaviate-client<br/>Weaviate SDK"]
        neo4j_lib["neo4j<br/>Neo4j driver"]
        pgvector_lib["pgvector<br/>PostgreSQL extension"]
    end
    
    register --> connect
    search --> connect
    build_index --> connect
    
    connect --> inventory
    connect --> Database
    
    Database --> PostgresClient
    Database --> MongoDbClient
    Database --> WeaviateClient
    Database --> Neo4jClient
    Database --> PGVectorClient
    Database --> PineconeClient
    
    PostgresClient --> psycopg
    PostgresClient --> faiss
    MongoDbClient --> pymongo
    MongoDbClient --> faiss
    
    WeaviateClient --> weaviate_lib
    Neo4jClient --> neo4j_lib
    PGVectorClient --> pgvector_lib
    PGVectorClient --> psycopg
```

**Database Classification**

The system distinguishes between vector databases (native indexing) and traditional databases (external indexing):

| Database Type | Class Name | Native Indexing | Index Type | Distance Metrics |
|--------------|------------|-----------------|------------|------------------|
| PostgreSQL | `PostgresClient` | No | faiss HNSW | cosine, euclidean, angular, euclidean_l2 |
| MongoDB | `MongoDbClient` | No | faiss HNSW | cosine, euclidean, angular, euclidean_l2 |
| Weaviate | `WeaviateClient` | Yes | HNSW | cosine, l2-squared |
| Neo4j | `Neo4jClient` | Yes | GDS Vector Index | cosine, euclidean |
| PGVector | `PGVectorClient` | Yes | HNSW | cosine, euclidean |
| Pinecone | `PineconeClient` | Yes | Managed | cosine, euclidean |

Sources: [deepface/modules/datastore.py:1-33](), [deepface/modules/database/types.py:1-111](), [README.md:80-98]()

## Database Abstract Base Class

The `Database` abstract base class defines the contract that all database implementations must fulfill. It is located at [deepface/modules/database/types.py:7-111]().

### Required Methods

All database clients must implement these abstract methods:

```python
@abstractmethod
def __init__(self, connection_details, connection)
```
Initialize the database client with connection details or an existing connection object.

```python
@abstractmethod
def initialize_database(self, **kwargs)
```
Ensure that tables, collections, schemas, or indexes exist in the database.

```python
@abstractmethod
def insert_embeddings(embeddings: List[Dict[str, Any]], batch_size: int = 100) -> int
```
Insert embeddings into the database in batches. Returns the number of successfully inserted records.

```python
@abstractmethod
def fetch_all_embeddings(model_name, detector_backend, aligned, l2_normalized, batch_size) -> List[Dict]
```
Retrieve all embeddings matching the specified model and preprocessing configuration.

```python
@abstractmethod
def close(self)
```
Close the database connection and release resources.

### Optional Methods

Vector databases implement these additional methods:

```python
def search_by_vector(vector, model_name, detector_backend, aligned, l2_normalized, limit) -> List[Dict]
```
Perform ANN search using the database's native vector index. Returns similar embeddings with distances.

```python
def search_by_id(ids: Union[List[str], List[int]]) -> List[Dict]
```
Retrieve records by their IDs. Used by traditional databases after faiss ANN search returns indices.

Traditional databases (PostgreSQL, MongoDB) implement these methods:

```python
def upsert_embeddings_index(model_name, detector_backend, aligned, l2_normalized, index_data: bytes)
```
Store a serialized faiss index in the database.

```python
def get_embeddings_index(model_name, detector_backend, aligned, l2_normalized) -> bytes
```
Retrieve a serialized faiss index from the database.

Sources: [deepface/modules/database/types.py:7-111]()

## Connection Management

Database connections can be established in three ways, listed in order of precedence:

### 1. Explicit Connection Object

Pass an existing connection directly to the database client:

```python
import psycopg
conn = psycopg.connect("postgresql://user:pass@localhost/deepface")

DeepFace.register(
    img="face.jpg",
    database_type="postgres",
    connection=conn
)
```

### 2. Connection Details Parameter

Provide connection information as a dictionary or string:

```python
# Dictionary format
connection_details = {
    "host": "localhost",
    "port": 5432,
    "dbname": "deepface",
    "user": "deepface_user",
    "password": "deepface_pass"
}

# Or URI string format
connection_details = "postgresql://user:pass@localhost:5432/deepface"

DeepFace.register(
    img="face.jpg",
    database_type="postgres",
    connection_details=connection_details
)
```

### 3. Environment Variables

Set environment variables for automatic connection:

| Database | Environment Variable |
|----------|---------------------|
| PostgreSQL | `DEEPFACE_POSTGRES_URI` |
| MongoDB | `DEEPFACE_MONGO_URI` |
| Weaviate | `DEEPFACE_WEAVIATE_URL` |
| Neo4j | `DEEPFACE_NEO4J_URI` |
| Pinecone | `DEEPFACE_PINECONE_API_KEY` |

```bash
export DEEPFACE_POSTGRES_URI="postgresql://user:pass@localhost:5432/deepface"
```

```python
# No connection details needed when environment variable is set
DeepFace.register(img="face.jpg", database_type="postgres")
```

The `__connect_database()` helper function at [deepface/modules/datastore.py:692-733]() handles connection establishment and returns an initialized database client.

Sources: [deepface/modules/datastore.py:692-733](), [deepface/modules/database/postgres.py:56-92](), [deepface/modules/database/mongo.py:26-60](), [README.md:79-86]()

## Core Operations

The three primary operations in the database integration system are registration, search, and index building.

### Registration Flow

```mermaid
flowchart TD
    A["register(img, model_name, database_type, ...)"] --> B["__connect_database()"]
    B --> C["__get_embeddings()"]
    C --> D["represent()<br/>from representation module"]
    D --> E["Face detection & embedding extraction"]
    E --> F["Create embedding_record dict<br/>id, img_name, face, embedding, model_name, etc."]
    F --> G["db_client.insert_embeddings()"]
    
    G --> H{Database Type?}
    
    H -->|PostgreSQL| I["PostgresClient.insert_embeddings()"]
    H -->|MongoDB| J["MongoDbClient.insert_embeddings()"]
    H -->|Weaviate| K["WeaviateClient.insert_embeddings()"]
    H -->|Neo4j| L["Neo4jClient.insert_embeddings()"]
    H -->|PGVector| M["PGVectorClient.insert_embeddings()"]
    
    I --> N["Hash face & embedding<br/>SHA256 for deduplication"]
    J --> N
    K --> N
    L --> N
    M --> N
    
    N --> O["Store in database<br/>with UNIQUE constraint"]
    O --> P["Return inserted count"]
```

The `register()` function at [deepface/modules/datastore.py:34-136]() stores facial embeddings in the database. Key features:

- **Batch Processing**: Processes multiple images if a list is provided
- **Deduplication**: Uses SHA256 hashing of face pixels and embedding values to prevent duplicates
- **Metadata Storage**: Stores image name, model configuration, and preprocessing settings
- **Face Storage**: Stores the aligned face image as binary data for future reference

Example usage:

```python
# Register single image
result = DeepFace.register(
    img="person.jpg",
    img_name="john_doe",
    model_name="Facenet",
    database_type="postgres"
)
print(f"Inserted {result['inserted']} embeddings")

# Register multiple images
result = DeepFace.register(
    img=["person1.jpg", "person2.jpg"],
    model_name="ArcFace",
    database_type="weaviate"
)
```

Sources: [deepface/modules/datastore.py:34-136]()

### Search Flow

```mermaid
flowchart TD
    A["search(img, search_method, database_type, ...)"] --> B["__connect_database()"]
    B --> C["__get_embeddings()"]
    C --> D["Extract target embedding"]
    
    D --> E{Search Method?}
    
    E -->|exact| F["db_client.fetch_all_embeddings()"]
    F --> G["Load all embeddings into DataFrame"]
    G --> H["Calculate distances<br/>cosine/euclidean/angular"]
    H --> I["Filter by threshold"]
    I --> J["Sort by distance"]
    J --> K["Return DataFrame"]
    
    E -->|ann| L{Vector DB?}
    
    L -->|Yes| M["db_client.search_by_vector()"]
    M --> N["Native ANN search<br/>HNSW/GDS index"]
    N --> O["Return k nearest neighbors"]
    O --> K
    
    L -->|No| P["db_client.get_embeddings_index()"]
    P --> Q["faiss.deserialize_index()"]
    Q --> R["index.search(query_vector, k)"]
    R --> S["Get indices and distances"]
    S --> T["db_client.search_by_id(ids)"]
    T --> U["Fetch metadata for matched IDs"]
    U --> K
```

The `search()` function at [deepface/modules/datastore.py:139-475]() performs face recognition by finding similar embeddings in the database.

**Exact Search**

Brute-force comparison against all stored embeddings:

```python
dfs = DeepFace.search(
    img="query.jpg",
    model_name="Facenet",
    database_type="postgres",
    search_method="exact",
    distance_metric="cosine",
    k=5
)
```

Process:
1. Fetch all embeddings from database with matching configuration
2. Calculate distances between query and all database embeddings
3. Filter results below threshold
4. Return top-k matches sorted by distance

**ANN Search**

Fast approximate search using indexes:

```python
# Build index first (for postgres/mongo only)
DeepFace.build_index(
    model_name="Facenet",
    database_type="postgres"
)

# Perform ANN search
dfs = DeepFace.search(
    img="query.jpg",
    model_name="Facenet",
    database_type="postgres",
    search_method="ann",
    k=20
)
```

**Search Result Format**

Each DataFrame contains:

| Column | Description |
|--------|-------------|
| `id` | Database record ID |
| `img_name` | Name of the matched image |
| `model_name` | Recognition model used |
| `detector_backend` | Detector backend used |
| `aligned` | Whether alignment was applied |
| `l2_normalized` | Whether L2 normalization was applied |
| `search_method` | "exact" or "ann" |
| `target_x`, `target_y`, `target_w`, `target_h` | Bounding box coordinates |
| `threshold` | Distance threshold for verification |
| `distance` | Similarity score |
| `distance_metric` | Metric used (cosine/euclidean/angular) |
| `confidence` | Confidence score (0-100) |

Sources: [deepface/modules/datastore.py:139-475](), [README.md:82-98]()

### Index Building Flow

```mermaid
flowchart TD
    A["build_index(model_name, database_type, ...)"] --> B{Vector DB?}
    
    B -->|Yes| C["Log: Native indexing<br/>No manual index needed"]
    C --> Z["Return"]
    
    B -->|No| D["__connect_database()"]
    D --> E["Try to load existing index"]
    E --> F["db_client.get_embeddings_index()"]
    F --> G{Index exists?}
    
    G -->|Yes| H["faiss.deserialize_index()"]
    H --> I["Get indexed embedding IDs"]
    
    G -->|No| J["indexed_embeddings = empty set"]
    
    I --> K["db_client.fetch_all_embeddings()"]
    J --> K
    
    K --> L["Filter unindexed embeddings"]
    L --> M{Any unindexed?}
    
    M -->|No| N["Log: All indexed"]
    N --> Z
    
    M -->|Yes| O["Create faiss.IndexHNSWFlat<br/>with embedding dimensions"]
    O --> P["Add embeddings in batches<br/>index.add_with_ids()"]
    P --> Q["Serialize index<br/>faiss.write_index()"]
    Q --> R["db_client.upsert_embeddings_index()"]
    R --> Z
```

The `build_index()` function at [deepface/modules/datastore.py:478-626]() creates or updates faiss HNSW indexes for PostgreSQL and MongoDB. Vector databases handle indexing automatically.

**Parameters:**

- `max_neighbors_per_node` (default: 32): HNSW graph parameter controlling accuracy/speed tradeoff
- `batch_size` (default: 1000): Number of embeddings to add to index per batch

**Index Storage:**

For PostgreSQL and MongoDB, the serialized faiss index is stored in a separate table/collection:

- PostgreSQL: `embeddings_index` table [deepface/modules/database/postgres.py:39-51]()
- MongoDB: `embeddings_index` collection [deepface/modules/database/mongo.py:63]()

Each index is uniquely identified by:
- `model_name`: Recognition model (e.g., "Facenet")
- `detector_backend`: Detector (e.g., "opencv")
- `align`: Boolean indicating alignment
- `l2_normalized`: Boolean indicating L2 normalization

**Incremental Indexing:**

The function supports incremental updates:
1. Load existing index if present
2. Identify unindexed embeddings
3. Add only new embeddings to index
4. Update index in database

Example:

```python
# Initial index build
DeepFace.build_index(
    model_name="Facenet",
    detector_backend="retinaface",
    database_type="postgres",
    max_neighbors_per_node=32
)

# After registering more faces, rebuild incrementally
DeepFace.register(img="new_person.jpg")
DeepFace.build_index(model_name="Facenet", database_type="postgres")
```

Sources: [deepface/modules/datastore.py:478-626](), [README.md:89-97]()

## PostgreSQL Implementation

The `PostgresClient` class at [deepface/modules/database/postgres.py:55-340]() provides PostgreSQL integration using the `psycopg` driver.

### Schema Design

**Embeddings Table:**

```sql
CREATE TABLE IF NOT EXISTS embeddings (
    id BIGSERIAL PRIMARY KEY,
    img_name TEXT NOT NULL,
    face BYTEA NOT NULL,
    face_shape INT[] NOT NULL,
    model_name TEXT NOT NULL,
    detector_backend TEXT NOT NULL,
    aligned BOOLEAN DEFAULT true,
    l2_normalized BOOLEAN DEFAULT false,
    embedding FLOAT8[] NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now(),
    face_hash TEXT NOT NULL,
    embedding_hash TEXT NOT NULL,
    UNIQUE (face_hash, embedding_hash)
);
```

**Embeddings Index Table:**

```sql
CREATE TABLE IF NOT EXISTS embeddings_index (
    id SERIAL PRIMARY KEY,
    model_name TEXT,
    detector_backend TEXT,
    align BOOL,
    l2_normalized BOOL,
    index_data BYTEA,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (model_name, detector_backend, align, l2_normalized)
);
```

### Deduplication Strategy

Uses SHA256 hashing to prevent duplicate entries [deepface/modules/database/postgres.py:233-237]():

```python
face_json = json.dumps(face.tolist())
face_hash = hashlib.sha256(face_json.encode()).hexdigest()

embedding_bytes = struct.pack(f'{len(embedding)}d', *embedding)
embedding_hash = hashlib.sha256(embedding_bytes).hexdigest()
```

The `UNIQUE (face_hash, embedding_hash)` constraint ensures the same face detected with the same model produces only one database entry.

### Batch Operations

Insertions are performed in configurable batches [deepface/modules/database/postgres.py:254-260]():

```python
for i in range(0, len(values), batch_size):
    cur.executemany(query, values[i : i + batch_size])
    self.conn.commit()  # commit per batch
```

### Fetching Embeddings

Uses server-side cursors for memory-efficient retrieval [deepface/modules/database/postgres.py:288-306]():

```python
with self.conn.cursor(name="embeddings_cursor") as cur:
    cur.execute(query, (model_name, detector_backend, aligned, l2_normalized))
    while True:
        batch = cur.fetchmany(batch_size)
        if not batch:
            break
        # process batch
```

Sources: [deepface/modules/database/postgres.py:55-340]()

## MongoDB Implementation

The `MongoDbClient` class at [deepface/modules/database/mongo.py:21-314]() provides MongoDB integration using `pymongo`.

### Collection Structure

**embeddings Collection:**

Documents contain:
- `sequence`: Auto-incrementing integer ID
- `img_name`: Image identifier
- `face`: Binary face data (numpy array as bytes)
- `face_shape`: Array dimensions
- `model_name`, `detector_backend`, `aligned`, `l2_normalized`: Configuration
- `embedding`: Float array
- `face_hash`, `embedding_hash`: SHA256 hashes for uniqueness
- `created_at`: Timestamp

**Indexes:**

```python
embeddings.create_index(
    [("face_hash", ASCENDING), ("embedding_hash", ASCENDING)],
    unique=True,
    name="uniq_face_embedding"
)
```

### Auto-incrementing IDs

MongoDB doesn't have native auto-increment. Uses a `counters` collection [deepface/modules/database/mongo.py:96-97]():

```python
if not self.counters.find_one({"_id": "embedding_id"}):
    self.counters.insert_one({"_id": "embedding_id", "seq": 0})
```

During insertion [deepface/modules/database/mongo.py:199-201]():

```python
int_id = self.counters.find_one_and_update(
    {"_id": "embedding_id"}, {"$inc": {"seq": 1}}, 
    upsert=True, return_document=True
)["seq"]
```

### Binary Data Storage

Face images are stored using BSON Binary type [deepface/modules/database/mongo.py:192]():

```python
binary_face_data = self.Binary(face.astype(np.float32).tobytes())
```

Embeddings are stored as native arrays in MongoDB documents.

### Error Handling

Uses `ordered=False` for batch inserts to continue on duplicates [deepface/modules/database/mongo.py:222-231]():

```python
try:
    for i in range(0, len(docs), batch_size):
        result = self.embeddings.insert_many(docs[i : i + batch_size], ordered=False)
        inserted += len(result.inserted_ids)
except (self.DuplicateKeyError, self.BulkWriteError) as e:
    if len(docs) == 1:
        logger.warn("Duplicate detected")
        return inserted
    raise DuplicateEntryError(f"Duplicate in {i}-th batch") from e
```

Sources: [deepface/modules/database/mongo.py:21-314]()

## Weaviate Implementation

The `WeaviateClient` class at [deepface/modules/database/weaviate.py:22-305]() provides integration with Weaviate, a vector database with native HNSW indexing.

### Class Schema

Weaviate uses dynamic class names based on model configuration [deepface/modules/database/weaviate.py:289-305]():

```python
def __generate_class_name(model_name, detector_backend, aligned, l2_normalized):
    class_name_attributes = [
        model_name.replace("-", ""),
        detector_backend,
        "Aligned" if aligned else "Unaligned",
        "Norm" if l2_normalized else "Raw",
    ]
    return "Embeddings_" + "_".join(class_name_attributes).lower()
```

Example class names:
- `embeddings_facenet_opencv_aligned_norm`
- `embeddings_vggface_retinaface_unaligned_raw`

### Vector Index Configuration

Schema creation with HNSW parameters [deepface/modules/database/weaviate.py:93-115]():

```python
{
    "class": class_name,
    "vectorIndexType": "hnsw",
    "vectorizer": "none",  # DeepFace provides embeddings
    "vectorIndexConfig": {
        "M": int(os.getenv("WEAVIATE_HNSW_M", "16")),
        "distance": "cosine" if l2_normalized else "l2-squared",
    },
    "properties": [
        {"name": "img_name", "dataType": ["text"]},
        {"name": "face", "dataType": ["blob"]},
        {"name": "embedding", "dataType": ["number[]"]},
        # ... more properties
    ],
}
```

The `M` parameter controls the HNSW graph connectivity and can be tuned via the `WEAVIATE_HNSW_M` environment variable.

### Batch Insertion

Uses Weaviate's batch API for efficient inserts [deepface/modules/database/weaviate.py:141-185]():

```python
with self.client.batch as batcher:
    batcher.batch_size = batch_size
    batcher.timeout_retries = 3
    for e in embeddings:
        # Check for duplicates
        query = self.client.query.get(class_name, ["embedding_hash"])...
        existing = query.get("data", {}).get("Get", {}).get(class_name, [])
        if existing:
            continue
        
        # Add to batch
        batcher.add_data_object(properties, class_name, vector=embedding, uuid=uid)
```

### Vector Search

Native ANN search using cosine or L2 distance [deepface/modules/database/weaviate.py:234-281]():

```python
query = self.client.query.get(class_name, ["img_name", "embedding"])
query = (
    query.with_near_vector({"vector": vector})
    .with_limit(limit)
    .with_additional(["id", "distance"])
)
results = query.do()
```

Distance is adjusted based on normalization [deepface/modules/database/weaviate.py:274-278]():
- L2-normalized (cosine): distance as-is
- Non-normalized (Euclidean): `sqrt(distance)`

Sources: [deepface/modules/database/weaviate.py:22-305]()

## Neo4j Implementation

The `Neo4jClient` class at [deepface/modules/database/neo4j.py:22-347]() provides Neo4j graph database integration with Graph Data Science (GDS) plugin support.

### Requirements

Neo4j requires the GDS plugin for vector indexing. The client checks for GDS availability [deepface/modules/database/neo4j.py:317-329]():

```python
def __is_gds_installed(self):
    query = "RETURN gds.version() AS version"
    try:
        with self.conn.session() as session:
            result = session.run(query).single()
            return True
    except Exception as e:
        logger.error(f"GDS plugin not installed: {e}")
        return False
```

### Node Label Generation

Similar to Weaviate, Neo4j uses dynamic node labels [deepface/modules/database/neo4j.py:332-347]():

```python
def __generate_node_label(model_name, detector_backend, aligned, l2_normalized):
    label_parts = [
        model_name.replace("-", "_").capitalize(),
        detector_backend.capitalize(),
        "Aligned" if aligned else "Unaligned",
        "Norm" if l2_normalized else "Raw",
    ]
    return "".join(label_parts)
```

Example labels:
- `FacenetOpencvAlignedNorm`
- `ArcfaceRetinafaceUnalignedRaw`

### Vector Index Creation

Uses GDS vector index with configuration based on model dimensions [deepface/modules/database/neo4j.py:94-104]():

```cypher
CREATE VECTOR INDEX {label}_embedding_idx IF NOT EXISTS
FOR (d:{label})
ON (d.embedding)
OPTIONS {
    indexConfig: {
        `vector.dimensions`: {dimensions},
        `vector.similarity_function`: '{similarity_function}'
    }
}
```

Uniqueness constraint [deepface/modules/database/neo4j.py:106-110]():

```cypher
CREATE CONSTRAINT {label}_unique IF NOT EXISTS
FOR (n:{label})
REQUIRE (n.face_hash, n.embedding_hash) IS UNIQUE
```

### Graph-based Insertion

Uses Cypher MERGE for upsert behavior [deepface/modules/database/neo4j.py:140-152]():

```cypher
UNWIND $rows AS r
MERGE (n:{label} {face_hash: r.face_hash, embedding_hash: r.embedding_hash})
ON CREATE SET
  n.img_name = r.img_name,
  n.embedding = r.embedding,
  n.model_name = r.model_name,
  n.detector_backend = r.detector_backend,
  n.aligned = r.aligned,
  n.l2_normalized = r.l2_normalized
RETURN count(*) AS processed
```

### Vector Search with GDS

Queries the GDS vector index [deepface/modules/database/neo4j.py:271-282]():

```cypher
CALL db.index.vector.queryNodes($index_name, $limit, $vector)
YIELD node, score
RETURN
  elementId(node) AS id,
  node.img_name AS img_name,
  node.embedding AS embedding,
  score AS score
ORDER BY score DESC
```

Distance calculation [deepface/modules/database/neo4j.py:294-299]():
- L2-normalized: `find_cosine_distance(vector, embedding)`
- Non-normalized: `find_euclidean_distance(vector, embedding)`

### Pagination

Fetches embeddings using cursor-based pagination with `elementId` [deepface/modules/database/neo4j.py:205-242]():

```cypher
MATCH (n:{label})
WHERE n.embedding IS NOT NULL
AND ($last_eid IS NULL OR elementId(n) > $last_eid)
RETURN elementId(n) AS cursor, ...
ORDER BY cursor ASC
LIMIT $limit
```

Sources: [deepface/modules/database/neo4j.py:22-347]()

## PGVector Implementation

The `PGVectorClient` class at [deepface/modules/database/pgvector.py:24-384]() extends PostgreSQL with the pgvector extension for native vector similarity search.

### Extension Installation

Ensures pgvector extension is available [deepface/modules/database/pgvector.py:71-81]():

```python
if not _SCHEMA_CHECKED.get("pgvector_extension"):
    with self.conn.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        self.conn.commit()
        _SCHEMA_CHECKED["pgvector_extension"] = True
```

Registers vector type with psycopg:

```python
from pgvector.psycopg import register_vector
register_vector(self.conn)
```

### Dynamic Table Structure

Creates separate tables per model configuration [deepface/modules/database/pgvector.py:106-130]():

```python
def __generate_table_name(model_name, detector_backend, aligned, l2_normalized):
    class_name_attributes = [
        model_name.replace("-", ""),
        detector_backend,
        "Aligned" if aligned else "Unaligned",
        "Norm" if l2_normalized else "Raw",
    ]
    return "Embeddings_" + "_".join(class_name_attributes).lower()
```

```sql
CREATE TABLE IF NOT EXISTS {table_name} (
    id SERIAL PRIMARY KEY,
    img_name TEXT NOT NULL,
    face BYTEA NOT NULL,
    face_shape INT[] NOT NULL,
    model_name TEXT NOT NULL,
    detector_backend TEXT NOT NULL,
    aligned BOOLEAN DEFAULT true,
    l2_normalized BOOLEAN DEFAULT false,
    embedding vector({dimensions}) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now(),
    face_hash TEXT NOT NULL,
    embedding_hash TEXT NOT NULL,
    UNIQUE (face_hash, embedding_hash)
);
```

### HNSW Index Creation

Creates appropriate index based on normalization [deepface/modules/database/pgvector.py:132-138]():

```sql
CREATE INDEX {table_name}_{distance_type}_idx
ON {table_name}
USING hnsw (embedding {operator});
```

Where:
- L2-normalized: operator = `vector_cosine_ops`, distance_type = `cosine`
- Non-normalized: operator = `vector_l2_ops`, distance_type = `euclidean`

### Vector Search Operators

PGVector uses special operators for distance metrics [deepface/modules/database/pgvector.py:339-346]():

```sql
-- Cosine distance (for L2-normalized)
SELECT id, img_name, (embedding <=> (%s::vector)) AS distance
FROM {table_name}
ORDER BY embedding <=> (%s::vector)
LIMIT %s;

-- Euclidean distance (for non-normalized)
SELECT id, img_name, (embedding <-> (%s::vector)) AS distance
FROM {table_name}
ORDER BY embedding <-> (%s::vector)
LIMIT %s;
```

Operators:
- `<=>`: Cosine distance
- `<->`: L2 distance (Euclidean)
- `<#>`: Inner product (not used by DeepFace)

Sources: [deepface/modules/database/pgvector.py:24-384]()

## Pinecone Implementation

While the Pinecone implementation file is not provided in the sources, based on the architecture diagrams and README references, Pinecone follows the same pattern as other vector databases:

- Cloud-based managed vector database
- Native indexing without manual index building
- Supports cosine and euclidean distance metrics
- Accessed via `DEEPFACE_PINECONE_API_KEY` environment variable
- Implements `search_by_vector()` for ANN queries
- Does not implement `get_embeddings_index()` or `upsert_embeddings_index()`

Sources: [README.md:80-91]()

## Index Building with Faiss

The index building system uses Facebook AI Similarity Search (faiss) for PostgreSQL and MongoDB backends.

### Faiss HNSW Index

DeepFace uses `IndexHNSWFlat` for approximate nearest neighbor search [deepface/modules/datastore.py:587-594]():

```python
import faiss

# Create base HNSW index
base_index = faiss.IndexHNSWFlat(embedding_dim_size, max_neighbors_per_node)

# Wrap with ID mapping to preserve database IDs
index = faiss.IndexIDMap(base_index)

# Add embeddings with their database IDs
batch_ids = np.array(ids[i : i + batch_size], dtype="int64")
batch_vectors = vectors[i : i + batch_size]
index.add_with_ids(batch_vectors, batch_ids)
```

### HNSW Parameters

**max_neighbors_per_node** (default: 32)
- Controls the graph connectivity in HNSW
- Higher values improve recall but increase memory and search time
- Typical range: 16-64

### Index Serialization

Faiss indexes are serialized and stored in the database [deepface/modules/datastore.py:599-621]():

```python
# Write to temporary file
index_path = os.path.join(
    tempfile.gettempdir(), 
    f"{model_name}_{detector_backend}_{align}_{l2_normalize}.faiss"
)
faiss.write_index(index, index_path)

# Read as bytes
with open(index_path, "rb") as f:
    index_data = f.read()

# Store in database
db_client.upsert_embeddings_index(
    model_name=model_name,
    detector_backend=detector_backend,
    aligned=align,
    l2_normalized=l2_normalize,
    index_data=index_data,
)
```

### Index Deserialization

During ANN search, the index is loaded from the database [deepface/modules/datastore.py:277-285]():

```python
embeddings_index_bytes = db_client.get_embeddings_index(
    model_name=model_name,
    detector_backend=detector_backend,
    aligned=align,
    l2_normalized=l2_normalize,
)
embeddings_index_buffer = np.frombuffer(embeddings_index_bytes, dtype=np.uint8)
embeddings_index = faiss.deserialize_index(embeddings_index_buffer)
```

### Index Search

Performs k-nearest neighbor search [deepface/modules/datastore.py:288-296]():

```python
query_vector = np.array(embedding, dtype="float32").reshape(1, -1)
distances, indices = embeddings_index.search(query_vector, k or 20)

# Convert distances to DeepFace format
for i, index in enumerate(indices[0]):
    distance = (
        math.sqrt(distances[0][i])  # euclidean
        if distance_metric == "euclidean"
        else distances[0][i] / 2  # cosine
    )
```

**Distance Normalization:**
- Euclidean: Take square root of faiss distance
- Cosine: Divide faiss distance by 2

Sources: [deepface/modules/datastore.py:478-626](), [deepface/modules/datastore.py:269-339]()

## Comparison: Vector vs Traditional Databases

### Architecture Differences

```mermaid
graph TB
    subgraph "Traditional Database Flow (PostgreSQL/MongoDB)"
        T1["register()"] --> T2["insert_embeddings()"]
        T2 --> T3["Store in DB table/collection"]
        
        T4["build_index()"] --> T5["fetch_all_embeddings()"]
        T5 --> T6["faiss.IndexHNSWFlat<br/>Create in-memory index"]
        T6 --> T7["Serialize index<br/>faiss.write_index()"]
        T7 --> T8["upsert_embeddings_index()<br/>Store in DB"]
        
        T9["search(method='ann')"] --> T10["get_embeddings_index()<br/>Load from DB"]
        T10 --> T11["faiss.deserialize_index()<br/>Recreate in-memory"]
        T11 --> T12["index.search(vector, k)<br/>Returns: indices, distances"]
        T12 --> T13["search_by_id(indices)<br/>Fetch metadata"]
        T13 --> T14["Return results"]
    end
    
    subgraph "Vector Database Flow (Weaviate/Neo4j/PGVector/Pinecone)"
        V1["register()"] --> V2["insert_embeddings()"]
        V2 --> V3["Store with native vector type<br/>Auto-indexed"]
        
        V4["build_index()"] --> V5["No-op<br/>Native indexing"]
        
        V6["search(method='ann')"] --> V7["search_by_vector()"]
        V7 --> V8["Native ANN query<br/>DB manages index"]
        V8 --> V9["Return results with metadata"]
    end
```

### Feature Comparison

| Feature | PostgreSQL/MongoDB | Weaviate | Neo4j | PGVector | Pinecone |
|---------|-------------------|----------|-------|----------|----------|
| **Index Management** | Manual (faiss) | Automatic | Automatic | Automatic | Automatic |
| **Index Storage** | Separate table/collection | Internal | Internal | Internal | Cloud |
| **build_index() Required** | Yes | No | No | No | No |
| **Index Type** | faiss HNSW | Native HNSW | GDS Vector | PostgreSQL HNSW | Managed |
| **Distance Metrics** | All 4 supported | Cosine, L2 | Cosine, Euclidean | Cosine, Euclidean | Cosine, Euclidean |
| **Incremental Updates** | Manual rebuild | Automatic | Automatic | Automatic | Automatic |
| **Memory Overhead** | Index in memory during search | DB-managed | DB-managed | DB-managed | Cloud |
| **Setup Complexity** | Medium | Low | High (GDS required) | Low (extension) | Low (cloud) |

### Performance Characteristics

**Traditional Databases (PostgreSQL/MongoDB):**
- ✅ Flexible distance metric support (4 options)
- ✅ Full control over index parameters
- ✅ Can use existing database infrastructure
- ❌ Manual index building required
- ❌ Index loading overhead during search
- ❌ Separate index maintenance

**Vector Databases:**
- ✅ Automatic index management
- ✅ Optimized for vector operations
- ✅ No index deserialization overhead
- ✅ Seamless incremental updates
- ❌ Limited distance metric options (2 options)
- ❌ Additional database to manage

Sources: [deepface/modules/datastore.py:267-395](), [deepface/modules/datastore.py:519-526](), [README.md:89-97]()

## Environment Variables Reference

Complete list of environment variables for database configuration:

| Variable | Database | Format | Example |
|----------|----------|--------|---------|
| `DEEPFACE_POSTGRES_URI` | PostgreSQL | Connection URI | `postgresql://user:pass@localhost:5432/deepface` |
| `DEEPFACE_MONGO_URI` | MongoDB | Connection URI | `mongodb://user:pass@localhost:27017/deepface` |
| `DEEPFACE_WEAVIATE_URL` | Weaviate | HTTP URL | `http://localhost:8080` |
| `WEAVIATE_API_KEY` | Weaviate | API key (optional) | `your-api-key` |
| `WEAVIATE_HNSW_M` | Weaviate | Integer | `16` |
| `DEEPFACE_NEO4J_URI` | Neo4j | Connection URI | `neo4j://user:pass@localhost:7687` |
| `DEEPFACE_PINECONE_API_KEY` | Pinecone | API key | `your-api-key` |

### Docker Compose Example

The repository includes a docker-compose configuration for local testing [docker/docker-compose.yml:1-43]():

```yaml
services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: deepface
      POSTGRES_USER: deepface_user
      POSTGRES_PASSWORD: deepface_pass
    ports:
      - "5433:5432"
  
  pgvector:
    image: pgvector/pgvector:pg15
    environment:
      POSTGRES_DB: deepface
      POSTGRES_USER: deepface_user
      POSTGRES_PASSWORD: deepface_pass
    ports:
      - "5434:5432"
  
  weaviate:
    image: semitechnologies/weaviate:latest
    ports:
      - "8080:8080"
    environment:
      AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED: "true"
      DEFAULT_VECTORIZER_MODULE: "none"
      PERSISTENCE_DATA_PATH: "./data"
```

Sources: [docker/docker-compose.yml:1-43](), [deepface/modules/database/postgres.py:76-82](), [deepface/modules/database/weaviate.py:47-58]()

## Usage Examples

### Complete Registration and Search Workflow

```python
from deepface import DeepFace

# 1. Register faces to database
DeepFace.register(
    img="person1.jpg",
    img_name="john_doe",
    model_name="Facenet",
    detector_backend="retinaface",
    database_type="postgres",
    connection_details="postgresql://user:pass@localhost:5432/deepface"
)

DeepFace.register(
    img="person2.jpg",
    img_name="jane_smith",
    model_name="Facenet",
    detector_backend="retinaface",
    database_type="postgres"
)

# 2. Build index for fast search (postgres/mongo only)
DeepFace.build_index(
    model_name="Facenet",
    detector_backend="retinaface",
    database_type="postgres"
)

# 3. Perform exact search
exact_results = DeepFace.search(
    img="query.jpg",
    model_name="Facenet",
    detector_backend="retinaface",
    database_type="postgres",
    search_method="exact",
    distance_metric="cosine",
    k=5
)

# 4. Perform ANN search
ann_results = DeepFace.search(
    img="query.jpg",
    model_name="Facenet",
    detector_backend="retinaface",
    database_type="postgres",
    search_method="ann",
    k=20
)

for df in ann_results:
    print(f"Found {len(df)} matches")
    print(df[['img_name', 'distance', 'confidence']])
```

### Multi-Model Configuration

Different models can coexist in the same database:

```python
# Register with VGG-Face
DeepFace.register(
    img="person.jpg",
    model_name="VGG-Face",
    database_type="postgres"
)

# Register with ArcFace
DeepFace.register(
    img="person.jpg",
    model_name="ArcFace",
    database_type="postgres"
)

# Each model requires its own index
DeepFace.build_index(model_name="VGG-Face", database_type="postgres")
DeepFace.build_index(model_name="ArcFace", database_type="postgres")

# Search with specific model
results = DeepFace.search(
    img="query.jpg",
    model_name="ArcFace",
    database_type="postgres",
    search_method="ann"
)
```

### Using Vector Databases

```python
# Weaviate example
DeepFace.register(
    img="person.jpg",
    model_name="Facenet512",
    database_type="weaviate",
    connection_details="http://localhost:8080"
)

# No build_index() needed - automatic indexing
results = DeepFace.search(
    img="query.jpg",
    model_name="Facenet512",
    database_type="weaviate",
    search_method="ann",  # Always uses ANN
    l2_normalize=True,    # Use cosine distance
    k=10
)
```

### Connection Reuse

For multiple operations, reuse the connection object:

```python
import psycopg

conn = psycopg.connect("postgresql://user:pass@localhost:5432/deepface")

# Register multiple faces
for img in ["face1.jpg", "face2.jpg", "face3.jpg"]:
    DeepFace.register(
        img=img,
        database_type="postgres",
        connection=conn
    )

# Build index
DeepFace.build_index(
    database_type="postgres",
    connection=conn
)

# Search
results = DeepFace.search(
    img="query.jpg",
    database_type="postgres",
    connection=conn,
    search_method="ann"
)

conn.close()
```

Sources: [deepface/modules/datastore.py:34-136](), [deepface/modules/datastore.py:139-475](), [deepface/modules/datastore.py:478-626]()

## Error Handling and Edge Cases

### Duplicate Detection

All database implementations prevent duplicate embeddings using hash-based deduplication:

```python
# First insertion succeeds
DeepFace.register(img="person.jpg", database_type="postgres")

# Second insertion of same face is silently skipped or logged
result = DeepFace.register(img="person.jpg", database_type="postgres")
# result["inserted"] == 0
```

The uniqueness constraint is based on:
- `face_hash`: SHA256 of face pixel values
- `embedding_hash`: SHA256 of embedding vector

Sources: [deepface/modules/database/postgres.py:233-237](), [deepface/modules/database/mongo.py:196-197]()

### Missing Index Error

Attempting ANN search without building index (postgres/mongo):

```python
# This will raise ValueError
results = DeepFace.search(
    img="query.jpg",
    database_type="postgres",
    search_method="ann"
)
# ValueError: No Embeddings index found for the specified parameters.
# You must run build_index first.
```

Solution: Build the index before searching [deepface/modules/database/postgres.py:192-196]()

### Empty Database Error

Searching or building index on empty database:

```python
# Raises ValueError
results = DeepFace.search(img="query.jpg", database_type="postgres")
# ValueError: No embeddings found in the database for the criteria...
# You must call register some embeddings to the database before using search.
```

Sources: [deepface/modules/datastore.py:404-409](), [deepface/modules/datastore.py:563-568]()

### Permission Errors

PostgreSQL/PGVector may encounter permission issues:

```python
# If database user lacks CREATE privilege:
# ValueError: The PostgreSQL user does not have permission to create
# the required tables ('embeddings', 'embeddings_index').
# Please ask your database administrator to grant CREATE privileges.
```

Sources: [deepface/modules/database/postgres.py:114-121](), [deepface/modules/database/pgvector.py:157-164]()

### GDS Plugin Requirement

Neo4j requires the Graph Data Science plugin:

```python
# If GDS is not installed:
# ValueError: Neo4j Graph Data Science (GDS) plugin is not installed.
# Please install the GDS plugin to use Neo4j as a database backend.
```

Sources: [deepface/modules/database/neo4j.py:56-60]()

---


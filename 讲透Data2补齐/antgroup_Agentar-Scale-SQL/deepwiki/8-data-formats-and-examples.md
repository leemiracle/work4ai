<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/Agentar-Scale-SQL · page 8 Data Formats and Examples · fetched 2026-11-24 -->

# Data Formats and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ScaleSQL/dataset/bird_train.json](ScaleSQL/dataset/bird_train.json)

</details>



## Purpose and Scope

This page documents all data structures and file formats used throughout the Agentar-Scale-SQL system. It covers input datasets, configuration files, and generated output artifacts. Understanding these formats is essential for working with the preprocessing pipeline and integrating with the SQL generation system.

For information about how these data formats are processed, see [Preprocessing Pipeline](#3). For details on the infrastructure that handles these formats, see [Infrastructure Components](#5).

---

## System Data Flow Overview

The following diagram illustrates how different data formats flow through the system:

```mermaid
graph LR
    subgraph "Input Data"
        BIRD["bird_train.json<br/>Training Examples"]
        TEST["bird_test/<br/>Test Database"]
        COL["column_meaning.json<br/>Schema Metadata"]
    end
    
    subgraph "Configuration"
        YAML["pipeline_config.yaml<br/>Dataset Paths"]
        ENV[".env<br/>API Keys & Credentials"]
    end
    
    subgraph "Processing Pipeline"
        SCHEMA_GEN["schema_generation.py"]
        TRAIN_PROC["train_skeleton_process.py"]
        CELL_PROC["database_cell_process.py"]
        DDL_SCRIPT["ddl_schema.sh"]
    end
    
    subgraph "Output Artifacts"
        LIGHT["bird_test_light_schema.json<br/>Optimized Schema"]
        TRAIN_VDB[("chroma/bird_train_skeleton<br/>Vector Database")]
        CELL_VDB[("chroma/bird_test<br/>Vector Database")]
        DDL["bird_test_ddl_schema.json<br/>DDL Schema"]
        BM25["BM25 Content Index"]
    end
    
    BIRD --> TRAIN_PROC
    TEST --> SCHEMA_GEN
    TEST --> CELL_PROC
    TEST --> DDL_SCRIPT
    COL --> SCHEMA_GEN
    COL --> DDL_SCRIPT
    
    YAML --> SCHEMA_GEN
    YAML --> TRAIN_PROC
    YAML --> CELL_PROC
    YAML --> DDL_SCRIPT
    
    ENV --> TRAIN_PROC
    ENV --> CELL_PROC
    
    SCHEMA_GEN --> LIGHT
    TRAIN_PROC --> TRAIN_VDB
    CELL_PROC --> CELL_VDB
    DDL_SCRIPT --> DDL
    DDL_SCRIPT --> BM25
```

Sources: [README.md:85-186](), [README.md:67-81]()

---

## Training Data Format

### bird_train.json Structure

The training data file contains examples from the BIRD benchmark dataset. Each entry represents a question-SQL pair with associated metadata.

**File Location**: `ScaleSQL/dataset/bird_train.json`

**Format**: JSON array of objects

#### Field Specifications

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `db` | string | Yes | Database identifier (e.g., "movie_platform") |
| `id` | integer | Yes | Unique example identifier |
| `question` | string | Yes | Natural language query in English |
| `sql` | string | Yes | Corresponding SQL query |
| `evidence` | string | Yes | Hints or contextual information for query construction |
| `skeleton` | string | Yes | Templated question with placeholders (e.g., `<YEAR>`, `<MOVIE_TITLE>`) |

#### Example Entry

```json
{
    "db": "movie_platform",
    "id": 0,
    "question": "Name movie titles released in year 1945. Sort the listing by the descending order of movie popularity.",
    "sql": "SELECT movie_title FROM movies WHERE movie_release_year = 1945 ORDER BY movie_popularity DESC LIMIT 1",
    "evidence": "released in the year 1945 refers to movie_release_year = 1945;",
    "skeleton": "Name movie titles released in <YEAR>. Sort the listing by the descending order of movie popularity."
}
```

#### Skeleton Placeholders

Skeletons use angle-bracketed placeholders to represent variable components:

| Placeholder Pattern | Example Values | Purpose |
|---------------------|----------------|---------|
| `<YEAR>` | 1945, 2021 | Year references |
| `<MOVIE_TITLE>` | "Love Will Tear Us Apart" | Title strings |
| `<DIRECTOR_NAME>` | "Stanley Kubrick" | Person names |
| `<RATING_SCORE>` | 4, 5 | Numeric ratings |
| `<USER_ID>` | 41579158 | Identifier numbers |
| `<DATE>` | 2020-04-15 | Date values |
| `<NUMBER>` | 10, 100 | Generic numeric values |

The skeleton format enables pattern matching during SQL generation by abstracting away specific values while preserving query structure.

Sources: [ScaleSQL/dataset/bird_train.json:1-50]()

---

## Configuration File Formats

### pipeline_config.yaml

The main configuration file for the preprocessing pipeline, located at `ScaleSQL/workflows/config/pipeline_config.yaml`.

**Format**: YAML key-value pairs

#### Required Fields

```yaml
dataset_folder: /temp/bird_test
column_meaning_path: /your_path/column_meaning.json
```

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `dataset_folder` | string | Path to dataset directory containing test/dev databases | `/temp/bird_test` |
| `column_meaning_path` | string | Path to column metadata JSON file | `/your_path/column_meaning.json` |

#### Usage in Code

The configuration is loaded by preprocessing scripts:

- [ScaleSQL/workflows/schema_generation.py]() - Reads dataset paths
- [ScaleSQL/workflows/train_skeleton_process.py]() - Accesses training data location
- [ScaleSQL/workflows/database_cell_process.py]() - Gets database folder path

Sources: [README.md:133-141]()

---

### .env File Format

Environment configuration for API credentials and service URLs.

**File Location**: `.env` (project root)

**Format**: Key-value pairs (one per line)

#### Example Structure

```bash
# LLM API Configuration
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.openai.com/v1

# Model Paths
EMBEDDING_MODEL_PATH=./ScaleSQL/model/all-MiniLM-L6-v2

# Service Configuration
VLLM_ENDPOINT=http://localhost:8000
```

#### Standard Variables

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `OPENAI_API_KEY` | OpenAI API authentication | Metadata generation, keyword extraction |
| `OPENAI_BASE_URL` | OpenAI-compatible API endpoint | Custom LLM deployments |
| `EMBEDDING_MODEL_PATH` | Local embedding model path | Vector database creation |
| `ANONYMIZED_TELEMETRY` | ChromaDB telemetry control | Must be `False` for workflows |

The `ANONYMIZED_TELEMETRY=False` setting is critical for ChromaDB operations in steps 3.2 and 3.3.

Sources: [README.md:76-77](), [README.md:162-176]()

---

## Output Artifact Formats

### Light Schema JSON

**File Pattern**: `bird_{evaluation_type}_light_schema.json`  
**Example**: `ScaleSQL/dataset/bird_test_light_schema.json`

The light schema is an optimized database schema representation designed for LLM consumption. It reduces token count while preserving essential structural information.

#### Schema Structure

```mermaid
graph TB
    ROOT["light_schema.json"]
    
    ROOT --> DB_LIST["Array of Databases"]
    
    DB_LIST --> DB["Database Entry"]
    
    DB --> DB_NAME["db_name: string"]
    DB --> TABLES["tables: Array"]
    
    TABLES --> TABLE["Table Entry"]
    
    TABLE --> TBL_NAME["table_name: string"]
    TABLE --> COLS["columns: Array"]
    TABLE --> KEYS["primary_keys: Array"]
    TABLE --> FKEYS["foreign_keys: Array"]
    
    COLS --> COL["Column Entry"]
    
    COL --> COL_NAME["column_name: string"]
    COL --> COL_TYPE["data_type: string"]
    COL --> COL_NULLABLE["nullable: boolean"]
    COL --> COL_MEANING["meaning: string"]
    
    KEYS --> PK["primary_key: string"]
    
    FKEYS --> FK["Foreign Key Object"]
    FK --> FK_COL["column: string"]
    FK --> FK_REF_TBL["ref_table: string"]
    FK --> FK_REF_COL["ref_column: string"]
```

#### Example Light Schema Entry

```json
{
  "db_name": "movie_platform",
  "tables": [
    {
      "table_name": "movies",
      "columns": [
        {
          "column_name": "movie_id",
          "data_type": "INTEGER",
          "nullable": false,
          "meaning": "Unique identifier for each movie"
        },
        {
          "column_name": "movie_title",
          "data_type": "TEXT",
          "nullable": false,
          "meaning": "Title of the movie"
        },
        {
          "column_name": "movie_release_year",
          "data_type": "INTEGER",
          "nullable": true,
          "meaning": "Year the movie was released"
        }
      ],
      "primary_keys": ["movie_id"],
      "foreign_keys": []
    }
  ]
}
```

#### Key Differences from DDL Schema

| Aspect | Light Schema | DDL Schema |
|--------|--------------|------------|
| **Purpose** | LLM-optimized representation | Traditional database schema |
| **Column Metadata** | Includes `meaning` field | Standard DDL constraints only |
| **Format** | Structured JSON with minimal nesting | SQL DDL statements |
| **Token Efficiency** | High - removes redundant information | Lower - verbose SQL syntax |

The light schema is generated by [ScaleSQL/workflows/schema_generation.py]() and used during task understanding.

Sources: [README.md:149-156]()

---

### DDL Schema JSON

**File Pattern**: `bird_{evaluation_type}_ddl_schema.json`  
**Example**: `ScaleSQL/dataset/bird_test_ddl_schema.json`

Traditional DDL-based schema representation with BM25 indexing support.

#### DDL Schema Structure

```json
{
  "db_name": "movie_platform",
  "ddl_statements": [
    "CREATE TABLE movies (\n  movie_id INTEGER PRIMARY KEY,\n  movie_title TEXT NOT NULL,\n  movie_release_year INTEGER,\n  director_name TEXT,\n  movie_popularity INTEGER\n);",
    "CREATE TABLE ratings (\n  rating_id INTEGER PRIMARY KEY,\n  movie_id INTEGER,\n  user_id INTEGER,\n  rating_score INTEGER,\n  FOREIGN KEY (movie_id) REFERENCES movies(movie_id)\n);"
  ],
  "table_info": {
    "movies": {
      "columns": ["movie_id", "movie_title", "movie_release_year", "director_name", "movie_popularity"],
      "sample_rows": [
        ["1", "The General", "1926", "Buster Keaton", "15000"],
        ["2", "Metropolis", "1927", "Fritz Lang", "12500"]
      ]
    }
  }
}
```

#### Generation Process

The DDL schema is created by the Java-based script `ddl_schema.sh`, which:

1. Reads database files from `dataset_folder`
2. Extracts DDL statements using JDBC metadata
3. Samples rows from each table
4. Builds BM25 keyword index for content retrieval
5. Outputs JSON file with full schema

**Requirements**: Java runtime environment, `nltk_data.zip` for tokenization

Sources: [README.md:179-186](), [README.md:80]()

---

### Vector Database Formats

The system uses ChromaDB for semantic search over two distinct collections.

#### File System Organization

```
/tmp/ScaleSQL/chroma/
├── bird_train_skeleton/          # Training pattern embeddings
│   ├── chroma.sqlite3             # Metadata database
│   ├── collections/               # Vector storage
│   └── index/                     # HNSW index files
└── bird_test/                     # Database cell embeddings
    ├── chroma.sqlite3
    ├── collections/
    └── index/
```

#### Training Skeleton Collection

**Path**: `/tmp/ScaleSQL/chroma/bird_train_skeleton`  
**Purpose**: Store embeddings of SQL skeleton patterns from training examples

##### Document Structure

Each document in the collection represents a training example:

| Field | Content | Example |
|-------|---------|---------|
| `id` | Unique document ID | `"train_0"` |
| `embedding` | 384-dim vector from all-MiniLM-L6-v2 | `[0.234, -0.123, ...]` |
| `metadata.question` | Original natural language question | `"Name movie titles released in year 1945..."` |
| `metadata.skeleton` | Templated question pattern | `"Name movie titles released in <YEAR>..."` |
| `metadata.sql` | Corresponding SQL query | `"SELECT movie_title FROM movies WHERE..."` |
| `metadata.db` | Database identifier | `"movie_platform"` |

##### Retrieval Strategy

During SQL generation:
1. User question is embedded using the same model
2. Vector similarity search finds top-k similar skeletons
3. Retrieved SQL patterns inform candidate generation

**Generation Script**: [ScaleSQL/workflows/train_skeleton_process.py]()

Sources: [README.md:159-166]()

---

#### Database Cell Collection

**Path**: `/tmp/ScaleSQL/chroma/bird_test`  
**Purpose**: Store embeddings of actual database cell values for semantic search

##### Document Structure

Each document represents a cell value or row combination:

| Field | Content | Example |
|-------|---------|---------|
| `id` | Cell identifier | `"movies_movie_title_0"` |
| `embedding` | 384-dim vector | `[0.156, 0.891, ...]` |
| `metadata.table` | Table name | `"movies"` |
| `metadata.column` | Column name | `"movie_title"` |
| `metadata.value` | Actual cell value | `"The General"` |
| `metadata.db` | Database identifier | `"movie_platform"` |

##### Use Case Example

For the question "What movies did Buster Keaton direct?":
1. Embed "Buster Keaton"
2. Search cell collection for similar values
3. Retrieve: `{table: "movies", column: "director_name", value: "Buster Keaton"}`
4. Use retrieved context to construct accurate SQL

**Generation Script**: [ScaleSQL/workflows/database_cell_process.py]()

Sources: [README.md:169-176]()

---

### BM25 Index Format

**Associated File**: `bird_test_ddl_schema.json`  
**Purpose**: Keyword-based content retrieval (complementary to vector search)

The BM25 index is built during DDL schema generation and stored as part of the schema JSON file. It enables traditional keyword matching for:

- Column names
- Table names  
- Sample cell values
- Schema annotations

#### Index Structure

```json
{
  "bm25_index": {
    "term_frequencies": {
      "movie": {"movies.movie_title": 45, "movies.movie_id": 12},
      "director": {"movies.director_name": 38}
    },
    "document_frequencies": {
      "movie": 2,
      "director": 1
    },
    "total_documents": 156
  }
}
```

The BM25 algorithm provides a scoring function:

```
score(D, Q) = Σ IDF(qi) * (f(qi, D) * (k1 + 1)) / (f(qi, D) + k1 * (1 - b + b * |D| / avgdl))
```

Where:
- `D`: Document (table/column/cell)
- `Q`: Query terms
- `f(qi, D)`: Term frequency
- `k1`, `b`: Tuning parameters
- `|D|`: Document length
- `avgdl`: Average document length

Sources: [README.md:179-186]()

---

## Data Format Mapping Reference

The following table maps each data format to its generating component and consuming component:

| Data Format | Generator | Consumer | Format Type | Size (Typical) |
|-------------|-----------|----------|-------------|----------------|
| `bird_train.json` | BIRD Benchmark | `train_skeleton_process.py` | JSON | ~5 MB |
| `pipeline_config.yaml` | User/Manual | All workflow scripts | YAML | ~1 KB |
| `.env` | User/Manual | All workflow scripts | ENV | ~0.5 KB |
| `bird_test_light_schema.json` | `schema_generation.py` | Task Understanding (future) | JSON | ~500 KB |
| `bird_test_ddl_schema.json` | `ddl_schema.sh` | Task Understanding (future) | JSON | ~2 MB |
| `chroma/bird_train_skeleton/` | `train_skeleton_process.py` | SQL Generation (future) | ChromaDB | ~100 MB |
| `chroma/bird_test/` | `database_cell_process.py` | SQL Generation (future) | ChromaDB | ~50 MB |
| BM25 Index | `ddl_schema.sh` | SQL Generation (future) | Embedded in DDL JSON | N/A |

---

## Common Data Format Operations

### Loading Training Data

```python
import json

# Load training examples
with open('ScaleSQL/dataset/bird_train.json', 'r') as f:
    training_data = json.load(f)

# Access first example
example = training_data[0]
print(f"Question: {example['question']}")
print(f"SQL: {example['sql']}")
print(f"Skeleton: {example['skeleton']}")
```

### Reading Pipeline Configuration

```python
import yaml

# Load pipeline config
with open('ScaleSQL/workflows/config/pipeline_config.yaml', 'r') as f:
    config = yaml.safe_load(f)

dataset_path = config['dataset_folder']
column_meaning_path = config['column_meaning_path']
```

### Accessing Vector Database

```python
import chromadb

# Connect to training skeleton collection
client = chromadb.PersistentClient(path="/tmp/ScaleSQL/chroma/bird_train_skeleton")
collection = client.get_collection(name="training_skeletons")

# Query for similar patterns
results = collection.query(
    query_texts=["Find movies from the year 2020"],
    n_results=5
)

# Access retrieved skeletons
for i, metadata in enumerate(results['metadatas'][0]):
    print(f"Match {i+1}: {metadata['skeleton']}")
    print(f"SQL: {metadata['sql']}\n")
```

### Loading Light Schema

```python
import json

# Load light schema
with open('ScaleSQL/dataset/bird_test_light_schema.json', 'r') as f:
    light_schema = json.load(f)

# Iterate through databases
for db in light_schema:
    print(f"Database: {db['db_name']}")
    for table in db['tables']:
        print(f"  Table: {table['table_name']}")
        for col in table['columns']:
            print(f"    Column: {col['column_name']} ({col['data_type']})")
            print(f"    Meaning: {col['meaning']}")
```

Sources: [ScaleSQL/dataset/bird_train.json](), [README.md:133-186]()

---

## Validation and Quality Checks

### Data Format Validation Checklist

Before running the preprocessing pipeline, ensure:

| Check | Validation Method | Fix |
|-------|-------------------|-----|
| **Training data exists** | `ls ScaleSQL/dataset/bird_train.json` | Download from BIRD benchmark |
| **Config paths are absolute** | Verify `pipeline_config.yaml` paths | Update to absolute paths |
| **Database folder structure** | Check for SQLite `.db` files | Unzip dataset properly |
| **Column meaning file** | Verify JSON validity | Download metadata file |
| **Environment variables** | `grep OPENAI_API_KEY .env` | Set required API keys |
| **Telemetry disabled** | `ANONYMIZED_TELEMETRY=False` | Set before Chroma steps |

### Output Validation

After running preprocessing, verify outputs:

```bash
# Check light schema was created
ls -lh ScaleSQL/dataset/bird_test_light_schema.json

# Check DDL schema was created  
ls -lh ScaleSQL/dataset/bird_test_ddl_schema.json

# Check vector databases exist
ls -R /tmp/ScaleSQL/chroma/bird_train_skeleton/
ls -R /tmp/ScaleSQL/chroma/bird_test/

# Verify ChromaDB collections
python -c "
import chromadb
client = chromadb.PersistentClient(path='/tmp/ScaleSQL/chroma/bird_train_skeleton')
print('Collections:', client.list_collections())
"
```

Sources: [README.md:145-186]()

---

## Format Evolution and Versioning

### Current Version: v1.0

The data formats documented here correspond to the initial release of Agentar-Scale-SQL (November 2025). Future versions may introduce:

**Planned Enhancements**:
- Extended skeleton placeholder types
- Multi-language question support in training data
- Enhanced metadata in vector database collections
- Compressed light schema format for very large databases
- Incremental BM25 index updates

### Backward Compatibility

When formats change, the system will maintain backward compatibility by:
1. Version markers in JSON files (`"format_version": "1.0"`)
2. Automatic migration scripts for legacy formats
3. Deprecation warnings in preprocessing logs

---

## Troubleshooting Data Format Issues

### Common Issues and Solutions

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Invalid JSON** | Parse errors during load | Validate with `jq` or JSON linter |
| **Missing column meanings** | Incomplete light schema | Verify `column_meaning.json` path |
| **ChromaDB errors** | Collection not found | Check `ANONYMIZED_TELEMETRY=False` |
| **Empty skeletons** | No placeholders in patterns | Verify training data format |
| **Large file sizes** | Out of memory errors | Process databases in batches |
| **Path not found** | File access errors | Use absolute paths in config |

### Debug Mode

Enable verbose logging for data format processing:

```bash
# Add to .env
DEBUG_DATA_FORMATS=true
LOG_LEVEL=DEBUG

# Run with detailed output
python -m ScaleSQL.workflows.schema_generation --verbose
```

Sources: [README.md:85-186]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/Agentar-Scale-SQL · page 3 Preprocessing Pipeline · fetched 2026-11-24 -->

# Preprocessing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the **offline data preprocessing pipeline** that transforms raw Text-to-SQL datasets into optimized knowledge representations for SQL generation. The preprocessing phase is the first major component of Agentar-Scale-SQL and is currently released for public use.

The pipeline consists of four independent stages that run sequentially to create complementary knowledge bases: Light Schema generation, Training Skeleton processing, Database Cell processing, and DDL Schema generation with BM25 indexing. Each stage produces specific artifacts that will be consumed by the runtime SQL generation system.

For information about individual preprocessing stages, see:
- Light Schema generation: [Schema Generation](#3.1)
- Training example indexing: [Training Skeleton Processing](#3.2)
- Cell value indexing: [Database Cell Processing](#3.3)
- DDL and keyword indexing: [DDL Schema and BM25 Indexing](#3.4)

For runtime query processing (planned for future release), see [Task Understanding Module](#9.1), [SQL Candidate Generation](#9.2), and [SQL Selection Module](#9.3).

**Sources:** [README.md:1-219]()

---

## Pipeline Architecture

The preprocessing pipeline operates as a four-stage sequential process, where each stage produces independent knowledge artifacts from the raw BIRD dataset. The pipeline transforms structured database schemas and training examples into multiple representations optimized for different retrieval strategies during runtime SQL generation.

### Pipeline Stages and Data Flow

```mermaid
graph TB
    subgraph Input["Input Data Sources"]
        BIRD_TEST["BIRD Test/Dev Dataset<br/>(database files + test.json)"]
        COL_MEAN["column_meaning.json<br/>(Schema Metadata)"]
        BIRD_TRAIN["bird_train.json<br/>(Training Examples)"]
    end
    
    subgraph Stage1["Stage 1: Schema Generation"]
        SCHEMA_WF["ScaleSQL.workflows.schema_generation<br/>--evaluation_type test"]
    end
    
    subgraph Stage2["Stage 2: Training Skeleton Processing"]
        TRAIN_WF["ScaleSQL.workflows.train_skeleton_process<br/>ANONYMIZED_TELEMETRY=False"]
    end
    
    subgraph Stage3["Stage 3: Database Cell Processing"]
        CELL_WF["ScaleSQL.workflows.database_cell_process<br/>--evaluation_type test<br/>ANONYMIZED_TELEMETRY=False"]
    end
    
    subgraph Stage4["Stage 4: DDL Schema and BM25"]
        DDL_SCRIPT["ddl_schema.sh<br/>(Java-based Processing)"]
    end
    
    subgraph Output["Output Artifacts"]
        LIGHT_JSON["bird_test_light_schema.json<br/>(Optimized Schema)"]
        SKELETON_DB["chroma/bird_train_skeleton<br/>(Pattern Vector DB)"]
        CELL_DB["chroma/bird_test<br/>(Cell Value Vector DB)"]
        DDL_JSON["bird_test_ddl_schema.json<br/>(Traditional DDL)"]
        BM25_IDX["BM25 Index<br/>(Keyword Search)"]
    end
    
    subgraph Infrastructure["Shared Infrastructure"]
        EMB_MODEL["all-MiniLM-L6-v2<br/>(Sentence Transformer)"]
        CHROMA["ChromaDB<br/>(Vector Storage Backend)"]
    end
    
    BIRD_TEST --> SCHEMA_WF
    COL_MEAN --> SCHEMA_WF
    SCHEMA_WF --> LIGHT_JSON
    
    BIRD_TRAIN --> TRAIN_WF
    TRAIN_WF --> EMB_MODEL
    EMB_MODEL --> SKELETON_DB
    SKELETON_DB --> CHROMA
    
    BIRD_TEST --> CELL_WF
    CELL_WF --> EMB_MODEL
    EMB_MODEL --> CELL_DB
    CELL_DB --> CHROMA
    
    BIRD_TEST --> DDL_SCRIPT
    COL_MEAN --> DDL_SCRIPT
    DDL_SCRIPT --> DDL_JSON
    DDL_SCRIPT --> BM25_IDX
    
    LIGHT_JSON -.->|Future| RUNTIME["Runtime SQL<br/>Generation System"]
    SKELETON_DB -.->|Future| RUNTIME
    CELL_DB -.->|Future| RUNTIME
    DDL_JSON -.->|Future| RUNTIME
    BM25_IDX -.->|Future| RUNTIME
```

**Figure 1: Preprocessing Pipeline Architecture and Data Flow**

The pipeline follows a strictly sequential execution order where Stage 1 must complete before Stage 2, Stage 2 before Stage 3, and Stage 3 before Stage 4. However, the stages are logically independent—each produces distinct knowledge artifacts that serve different purposes during runtime SQL generation.

**Sources:** [README.md:145-186]()

---

## Execution Sequence

The preprocessing pipeline must be executed in the following order, with specific environment variables and command-line arguments for each stage:

| Stage | Command | Environment Variables | Required Args | Output Location |
|-------|---------|----------------------|---------------|-----------------|
| 1 | `python -m ScaleSQL.workflows.schema_generation` | None | `--evaluation_type test` | `ScaleSQL/dataset/bird_test_light_schema.json` |
| 2 | `python -m ScaleSQL.workflows.train_skeleton_process` | `ANONYMIZED_TELEMETRY=False` | None | `/tmp/ScaleSQL/chroma/bird_train_skeleton` |
| 3 | `python -m ScaleSQL.workflows.database_cell_process` | `ANONYMIZED_TELEMETRY=False` | `--evaluation_type test` | `/tmp/ScaleSQL/chroma/bird_test` |
| 4 | `bash ddl_schema.sh` | Java required in PATH | None | `ScaleSQL/dataset/bird_test_ddl_schema.json` + BM25 index |

### Execution Prerequisites

Before running the pipeline, ensure the following prerequisites are met:

1. **Configuration Files Populated:**
   - `ScaleSQL/workflows/config/pipeline_config.yaml` must specify `dataset_folder` and `column_meaning_path`
   - `.env` file must contain LLM API credentials (for metadata generation in Stage 1)

2. **Embedding Model Downloaded:**
   - `all-MiniLM-L6-v2` model must be present at `ScaleSQL/model/all-MiniLM-L6-v2/`
   - Downloaded via: `modelscope download --model sentence-transformers/all-MiniLM-L6-v2 --local_dir ./ScaleSQL/model/all-MiniLM-L6-v2`

3. **Java Environment (Stage 4 only):**
   - Java runtime must be installed and available in PATH for `ddl_schema.sh` execution
   - `nltk_data.zip` must be present in the repository root

### Stage-Specific Execution Details

**Stage 1: Schema Generation**
```bash
python -m ScaleSQL.workflows.schema_generation --evaluation_type test
```
Reads raw database schemas and `column_meaning.json`, generates optimized Light Schema format suitable for LLM consumption.

**Stage 2: Training Skeleton Processing**
```bash
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.train_skeleton_process
```
The `ANONYMIZED_TELEMETRY=False` environment variable disables ChromaDB telemetry collection. Processes training examples from `bird_train.json` and creates vector embeddings for SQL skeleton patterns.

**Stage 3: Database Cell Processing**
```bash
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.database_cell_process --evaluation_type test
```
Creates vector embeddings for actual database cell values, enabling semantic search during SQL generation.

**Stage 4: DDL and BM25 Generation**
```bash
bash ddl_schema.sh
```
Invokes Java-based processing to generate traditional DDL schemas and build BM25 keyword indexes for content-based retrieval.

**Sources:** [README.md:145-186]()

---

## Pipeline Module Organization

The preprocessing pipeline workflow scripts are organized under the `ScaleSQL/workflows/` directory, with supporting modules and infrastructure distributed across the codebase:

```mermaid
graph TB
    subgraph Workflows["ScaleSQL/workflows/"]
        SCHEMA_GEN["schema_generation.py<br/>(Main entry point)"]
        TRAIN_PROC["train_skeleton_process.py<br/>(Main entry point)"]
        CELL_PROC["database_cell_process.py<br/>(Main entry point)"]
    end
    
    subgraph Config["ScaleSQL/workflows/config/"]
        PIPELINE_CFG["pipeline_config.yaml<br/>(Dataset paths)"]
    end
    
    subgraph Modules["ScaleSQL/modules/"]
        LIGHT_SCHEMA["light_schema.py<br/>(Schema transformation)"]
        METADATA_GEN["metadata_generation.py<br/>(LLM-based annotations)"]
        RETRIEVE["retrieve.py<br/>(Vector operations)"]
        KEYWORD_EXTRACT["keyword_extraction.py<br/>(NLU processing)"]
    end
    
    subgraph Retrievers["ScaleSQL/retrievers/"]
        BASE_RET["base.py<br/>(Abstract retriever)"]
        CHROMA_RET["chroma.py<br/>(ChromaDB implementation)"]
    end
    
    subgraph LLMs["ScaleSQL/llms/"]
        LLM_CLIENT["llm.py<br/>(OpenAI-compatible client)"]
    end
    
    subgraph Prompts["ScaleSQL/prompts/"]
        PROMPT_UTILS["utils.py<br/>(Template loader)"]
        YAML_TEMPLATES["*.yaml<br/>(Prompt definitions)"]
    end
    
    subgraph External["External Scripts"]
        DDL_SCRIPT["ddl_schema.sh<br/>(Java-based processing)"]
    end
    
    SCHEMA_GEN --> LIGHT_SCHEMA
    SCHEMA_GEN --> METADATA_GEN
    SCHEMA_GEN --> PIPELINE_CFG
    
    TRAIN_PROC --> RETRIEVE
    TRAIN_PROC --> CHROMA_RET
    TRAIN_PROC --> PIPELINE_CFG
    
    CELL_PROC --> RETRIEVE
    CELL_PROC --> CHROMA_RET
    CELL_PROC --> PIPELINE_CFG
    
    METADATA_GEN --> LLM_CLIENT
    METADATA_GEN --> PROMPT_UTILS
    KEYWORD_EXTRACT --> LLM_CLIENT
    
    CHROMA_RET --> BASE_RET
    
    PROMPT_UTILS --> YAML_TEMPLATES
    
    DDL_SCRIPT --> PIPELINE_CFG
```

**Figure 2: Pipeline Module Dependencies and Code Organization**

The workflow scripts serve as orchestration entry points that coordinate multiple reusable modules. Each workflow script is designed to be executed independently via Python's `-m` flag, enabling modular pipeline execution.

**Sources:** [README.md:67-81]()

---

## Configuration Requirements

The preprocessing pipeline requires two primary configuration sources: `pipeline_config.yaml` for dataset paths and `.env` for LLM credentials.

### Pipeline Configuration (`pipeline_config.yaml`)

Located at `ScaleSQL/workflows/config/pipeline_config.yaml`, this YAML file specifies dataset locations:

```yaml
dataset_folder: /temp/bird_test  # Path to BIRD test/dev dataset
column_meaning_path: /your_path/column_meaning.json  # Schema metadata file
```

The `dataset_folder` should point to a directory containing:
- Database SQLite files (`.sqlite` format)
- Dataset definition files (`test.json` or `dev.json`)
- Database structure information

The `column_meaning_path` should point to the JSON file containing semantic descriptions of database columns, which is required for metadata generation in Stage 1 and DDL processing in Stage 4.

### Environment Configuration (`.env`)

The `.env` file must contain LLM API credentials used by Stage 1 for metadata generation. An example template is provided in `.env.example` located at the repository root.

Required environment variables include:
- API keys for OpenAI-compatible LLM endpoints
- Base URLs for LLM inference services
- Model identifiers for generation tasks

For detailed environment configuration, see [Environment Configuration](#7.3).

**Sources:** [README.md:133-141]()

---

## Output Artifacts Summary

The preprocessing pipeline generates four distinct types of output artifacts, each optimized for different retrieval and understanding tasks during runtime SQL generation:

| Artifact Type | File/Location | Format | Primary Use Case | Stage |
|--------------|---------------|--------|------------------|-------|
| **Light Schema** | `ScaleSQL/dataset/bird_test_light_schema.json` | JSON | LLM-optimized schema representation with metadata | 1 |
| **Training Skeleton Vector DB** | `/tmp/ScaleSQL/chroma/bird_train_skeleton/` | ChromaDB | Semantic search for similar SQL patterns | 2 |
| **Cell Value Vector DB** | `/tmp/ScaleSQL/chroma/bird_test/` | ChromaDB | Semantic search for database content | 3 |
| **DDL Schema** | `ScaleSQL/dataset/bird_test_ddl_schema.json` | JSON | Traditional schema representation | 4 |
| **BM25 Index** | Embedded in DDL processing | Binary | Keyword-based content retrieval | 4 |

### Artifact Characteristics

**Light Schema JSON:**
- Compact representation removing redundant information
- Includes LLM-generated column meanings and table descriptions
- Optimized token count for LLM context windows
- Used for task understanding and initial query interpretation

**Training Skeleton Vector Database:**
- Stores embedded representations of SQL query patterns from training examples
- Indexed using `all-MiniLM-L6-v2` sentence embeddings (384 dimensions)
- Enables retrieval of similar query structures based on semantic similarity
- Stored in ChromaDB format for efficient nearest-neighbor search

**Cell Value Vector Database:**
- Contains embedded representations of actual database cell values
- Supports value-based retrieval (e.g., finding "California" when query mentions "CA")
- Partitioned by database for efficient scoped retrieval
- Used during SQL generation to resolve entities and literals

**DDL Schema JSON:**
- Traditional database schema in CREATE TABLE format
- Preserves all structural information including foreign keys
- Used by generation models that prefer explicit DDL representation
- Accompanied by BM25 keyword index for content-based search

### Storage Locations and Sizing

The ChromaDB vector databases are stored in `/tmp/ScaleSQL/chroma/` by default, with subdirectories for each database type. For production deployments, this location should be configured to persistent storage. The combined size of all preprocessing artifacts for the BIRD test set is approximately:
- Light Schema: ~5-10 MB
- Training Skeleton DB: ~100-200 MB
- Cell Value DB: ~500 MB - 2 GB (varies by dataset size)
- DDL Schema + BM25: ~10-20 MB

**Sources:** [README.md:145-186]()

---

## Multi-Representation Strategy

The preprocessing pipeline's generation of four distinct knowledge representations enables the runtime system to leverage complementary retrieval strategies:

```mermaid
graph LR
    subgraph Query["Natural Language Query"]
        NL_QUERY["'Which employees in California<br/>earn more than $100k?'"]
    end
    
    subgraph Preprocessing["Preprocessing Artifacts"]
        LIGHT["Light Schema<br/>(Structural understanding)"]
        SKELETON["Training Skeletons<br/>(Pattern matching)"]
        CELLS["Cell Values<br/>(Entity resolution)"]
        DDL["DDL + BM25<br/>(Keyword search)"]
    end
    
    subgraph Runtime["Runtime Retrieval (Future)"]
        STRUCT["Schema<br/>Understanding"]
        SEMANTIC["Semantic<br/>Search"]
        KEYWORD["Keyword<br/>Matching"]
        ENTITY["Entity<br/>Resolution"]
    end
    
    subgraph Generation["SQL Generation"]
        SQL_OUT["SELECT e.name<br/>FROM employees e<br/>WHERE e.state = 'California'<br/>AND e.salary > 100000"]
    end
    
    NL_QUERY --> STRUCT
    NL_QUERY --> SEMANTIC
    NL_QUERY --> KEYWORD
    NL_QUERY --> ENTITY
    
    LIGHT --> STRUCT
    SKELETON --> SEMANTIC
    DDL --> KEYWORD
    CELLS --> ENTITY
    
    STRUCT --> Generation
    SEMANTIC --> Generation
    KEYWORD --> Generation
    ENTITY --> Generation
    
    Generation --> SQL_OUT
```

**Figure 3: Multi-Representation Strategy for Diverse Retrieval Methods**

This multi-perspective approach addresses different challenges in Text-to-SQL:
- **Light Schema** provides structural context and semantic annotations for understanding query intent
- **Training Skeletons** enable pattern-based retrieval to find similar query structures
- **Cell Values** support entity linking and literal resolution (e.g., "CA" → "California")
- **DDL + BM25** enables keyword-based search for schema elements mentioned in the query

The combination of these four representations is fundamental to Agentar-Scale-SQL's orchestrated test-time scaling strategy, allowing the system to synthesize evidence from multiple sources during SQL candidate generation.

**Sources:** [README.md:1-219]()

---

## Pipeline Dependencies and Infrastructure

The preprocessing pipeline relies on several key infrastructure components that must be properly configured before execution:

### Embedding Model Infrastructure

The pipeline uses the `all-MiniLM-L6-v2` sentence transformer model for generating vector embeddings in Stages 2 and 3. This model:
- Produces 384-dimensional dense vectors
- Is specifically optimized for sentence-level semantic similarity
- Must be downloaded to `ScaleSQL/model/all-MiniLM-L6-v2/` before running Stages 2-3
- Is loaded and invoked via the HuggingFace Transformers library

Download command:
```bash
modelscope download --model sentence-transformers/all-MiniLM-L6-v2 \
    --local_dir ./ScaleSQL/model/all-MiniLM-L6-v2
```

### Vector Storage: ChromaDB

ChromaDB serves as the vector database backend for Stages 2 and 3:
- Provides persistent storage for vector embeddings with metadata
- Supports efficient nearest-neighbor search using HNSW indexing
- Requires `ANONYMIZED_TELEMETRY=False` environment variable to disable telemetry
- Stores data in `/tmp/ScaleSQL/chroma/` by default (configurable)

The ChromaDB implementation is abstracted through `ScaleSQL/retrievers/chroma.py`, which implements the base retriever interface defined in `ScaleSQL/retrievers/base.py`.

### LLM Infrastructure (Stage 1 Only)

Stage 1 (Schema Generation) requires access to an OpenAI-compatible LLM endpoint for metadata generation:
- Used to generate column meanings and table descriptions
- Configured via `.env` file with API keys and base URLs
- Invoked through the abstraction layer in `ScaleSQL/llms/llm.py`
- Prompts defined in YAML files under `ScaleSQL/prompts/`

### Java Runtime (Stage 4 Only)

Stage 4 requires a Java runtime environment:
- Used by `ddl_schema.sh` for DDL schema processing and BM25 index construction
- Requires `nltk_data.zip` to be present in repository root
- Java executable must be available in system PATH
- No specific Java version constraints documented

**Sources:** [README.md:87-128]()

---

## Telemetry and Privacy Considerations

The `ANONYMIZED_TELEMETRY=False` environment variable in Stages 2 and 3 disables ChromaDB's default telemetry collection. This is important for:
- Privacy-sensitive deployments
- Compliance with data protection regulations
- Preventing network calls during vector database operations
- Ensuring reproducible execution in isolated environments

Without this flag, ChromaDB may attempt to send anonymized usage statistics to its telemetry endpoints, which may fail in air-gapped environments or cause latency issues.

**Sources:** [README.md:160-173]()

---

## Error Handling and Validation

While specific error handling mechanisms are detailed in [Exception Handling and Error Management](#6), the preprocessing pipeline implements validation at several checkpoints:

1. **Configuration Validation:** Each stage validates that required configuration keys are present in `pipeline_config.yaml` before processing
2. **File Existence Checks:** Stages verify input files exist before attempting to read them
3. **Embedding Model Validation:** Stages 2-3 check that the embedding model is properly downloaded
4. **ChromaDB Connection:** Stages 2-3 validate ChromaDB connectivity before initiating vector operations
5. **Java Environment Check:** Stage 4's shell script verifies Java availability

Failed validation typically results in early termination with descriptive error messages, preventing partial processing that could corrupt output artifacts.

**Sources:** [README.md:145-186]()

---

## Performance Considerations

The preprocessing pipeline is designed as a one-time offline operation, but performance characteristics vary significantly across stages:

| Stage | Typical Duration | Primary Bottleneck | Memory Usage |
|-------|-----------------|-------------------|--------------|
| 1 - Schema Generation | 10-30 minutes | LLM API latency | Low (~1 GB) |
| 2 - Training Skeleton | 30-60 minutes | Embedding inference | Medium (~4 GB) |
| 3 - Database Cell | 1-4 hours | Database I/O + embedding | High (~8 GB) |
| 4 - DDL + BM25 | 5-15 minutes | Java heap allocation | Medium (~4 GB) |

Stage 3 (Database Cell Processing) is typically the longest stage as it must:
- Read all tables from all databases in the dataset
- Process potentially millions of cell values
- Generate embeddings for unique cell values
- Write vectors to ChromaDB with metadata

For large datasets (e.g., BIRD with 100+ databases), consider:
- Running Stage 3 with increased memory allocation
- Using SSD storage for ChromaDB vector databases
- Monitoring disk space as vector databases can grow large
- Potentially parallelizing across database subsets (requires code modification)

**Sources:** [README.md:145-186]()

---

## Summary

The Preprocessing Pipeline is the foundational offline component of Agentar-Scale-SQL that transforms raw Text-to-SQL datasets into four complementary knowledge representations:

1. **Light Schema** - LLM-optimized structural representation
2. **Training Skeleton Vector DB** - Semantic pattern index
3. **Cell Value Vector DB** - Content-based semantic index  
4. **DDL Schema + BM25** - Traditional schema with keyword search

These artifacts are generated through four sequential stages executed via workflow scripts in `ScaleSQL/workflows/`. The pipeline is currently released and operational, with the runtime SQL generation system (which consumes these artifacts) planned for future release.

The multi-representation strategy enables the orchestrated test-time scaling approach that achieves state-of-the-art performance on the BIRD leaderboard by synthesizing evidence from diverse retrieval methods during SQL generation.

For detailed information on each preprocessing stage, see:
- [Schema Generation](#3.1) - Light Schema creation process
- [Training Skeleton Processing](#3.2) - SQL pattern indexing
- [Database Cell Processing](#3.3) - Cell value embedding
- [DDL Schema and BM25 Indexing](#3.4) - Traditional schema and keyword search

**Sources:** [README.md:1-219]()

---


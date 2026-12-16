<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/Agentar-Scale-SQL · page 4 Core Modules · fetched 2026-11-24 -->

# Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ScaleSQL/modules/__init__.py](ScaleSQL/modules/__init__.py)

</details>



## Purpose and Scope

This document provides technical documentation for the core functional modules that implement the business logic of Agentar-Scale-SQL's preprocessing pipeline. These modules reside in the `ScaleSQL/modules/` directory and provide reusable components for schema processing, natural language understanding, metadata generation, and retrieval operations.

The core modules support the offline preprocessing pipeline (see [Preprocessing Pipeline](#3)) and generate the knowledge bases used by the future runtime system. For information about the infrastructure components that support these modules (LLMs, vector stores, execution engines), see [Infrastructure Components](#5). For the main workflow scripts that orchestrate these modules, see [Preprocessing Pipeline](#3).

## Module Architecture Overview

The core modules provide four primary functional capabilities that transform raw database schemas and training data into optimized representations for SQL generation.

```mermaid
graph TB
    subgraph "ScaleSQL/modules/"
        KW["keyword_extraction.py<br/>NLU & Skeleton Generation"]
        META["metadata_generation.py<br/>Schema Annotation"]
        LIGHT["light_schema.py<br/>Schema Optimization"]
        RET["retrieve.py<br/>Semantic Search"]
    end
    
    subgraph "Consumed by Workflows"
        SCHEMA["workflows/schema_generation.py"]
        TRAIN["workflows/train_skeleton_process.py"]
        CELL["workflows/database_cell_process.py"]
    end
    
    subgraph "Depends on Infrastructure"
        LLM["llms/llm.py<br/>Language Model Client"]
        VSTORE["retrievers/chroma.py<br/>Vector Database"]
        PROMPT["prompts/<br/>Template System"]
    end
    
    subgraph "Produces Artifacts"
        LIGHT_JSON["bird_test_light_schema.json"]
        SKELETON_VDB[("chroma/bird_train_skeleton<br/>Vector DB")]
        CELL_VDB[("chroma/bird_test<br/>Vector DB")]
    end
    
    SCHEMA --> LIGHT
    SCHEMA --> META
    
    TRAIN --> RET
    TRAIN --> KW
    
    CELL --> RET
    
    KW --> LLM
    META --> LLM
    META --> PROMPT
    RET --> VSTORE
    
    LIGHT --> LIGHT_JSON
    RET --> SKELETON_VDB
    RET --> CELL_VDB
    
    linkStyle default stroke-width:2px
```

**Module Responsibilities:**

| Module | Primary Function | Key Operations | Output |
|--------|-----------------|----------------|--------|
| `keyword_extraction.py` | Natural language understanding | Extract database literals, generate question skeletons | Question skeletons, entity mappings |
| `metadata_generation.py` | Schema enrichment | Generate table descriptions, annotate columns with LLMs | Metadata annotations, semantic descriptions |
| `light_schema.py` | Schema optimization | Create compact schema representations for models | Light schema JSON files |
| `retrieve.py` | Semantic search | Index and retrieve training patterns and cell values | Vector database operations |

**Sources:** [ScaleSQL/modules/__init__.py:1-2](), README.md section on directory structure and preprocessing pipeline

## Module Integration Flow

The following diagram illustrates how core modules integrate with the preprocessing workflows and infrastructure components, mapping natural language operations to specific code entities.

```mermaid
graph LR
    subgraph "Input Data"
        RAW["Raw Dataset<br/>BIRD test/dev"]
        TRAIN_DATA["bird_train.json<br/>Training Examples"]
        COL_MEAN["column_meaning.json<br/>Schema Metadata"]
    end
    
    subgraph "workflows/schema_generation.py"
        SCHEMA_WF["Schema Generation Workflow"]
    end
    
    subgraph "Core Module Operations"
        LIGHT_MOD["modules/light_schema.py<br/>create_light_schema()"]
        META_MOD["modules/metadata_generation.py<br/>generate_table_metadata()<br/>annotate_columns()"]
        KW_MOD["modules/keyword_extraction.py<br/>extract_literals()<br/>generate_skeleton()"]
        RET_MOD["modules/retrieve.py<br/>index_embeddings()<br/>search_similar()"]
    end
    
    subgraph "Infrastructure Calls"
        LLM_CALL["llms/llm.py<br/>OpenAILLM.generate()"]
        CHROMA_CALL["retrievers/chroma.py<br/>ChromaRetriever.add()"]
    end
    
    RAW --> SCHEMA_WF
    COL_MEAN --> SCHEMA_WF
    
    SCHEMA_WF --> META_MOD
    META_MOD --> LLM_CALL
    
    SCHEMA_WF --> LIGHT_MOD
    
    TRAIN_DATA --> KW_MOD
    KW_MOD --> RET_MOD
    
    RET_MOD --> CHROMA_CALL
    
    linkStyle default stroke-width:2px
```

This integration pattern shows the dependency flow from raw data through module processing to infrastructure services. The workflows orchestrate module calls, while modules delegate to infrastructure components for LLM operations and vector storage.

**Sources:** README.md preprocessing pipeline section, high-level architecture diagrams

## Keyword Extraction Module

The keyword extraction module (`modules/keyword_extraction.py`) implements natural language understanding capabilities for Text-to-SQL processing. This module is responsible for:

1. **Literal Extraction**: Identifying database-specific literals (table names, column names, values) from natural language questions
2. **Question Skeleton Generation**: Creating abstracted question patterns by replacing literals with placeholders
3. **Entity Mapping**: Mapping natural language terms to database schema elements

The module uses LLM-based prompting to perform these tasks and is primarily invoked during training skeleton processing (see [Training Skeleton Processing](#3.2)).

```mermaid
graph TB
    INPUT["Natural Language Question<br/>'Show employees in Sales department'"]
    
    subgraph "modules/keyword_extraction.py"
        EXTRACT["extract_literals()<br/>Identify: 'employees', 'Sales', 'department'"]
        MAP["map_to_schema()<br/>employees → Employee table<br/>department → dept_name column"]
        SKELETON["generate_skeleton()<br/>'Show [TABLE] in [VALUE] [COLUMN]'"]
    end
    
    LLM["llms/llm.py<br/>LLM inference for<br/>entity recognition"]
    
    OUTPUT["Question Skeleton<br/>+ Entity Mappings"]
    
    INPUT --> EXTRACT
    EXTRACT --> LLM
    LLM --> MAP
    MAP --> SKELETON
    SKELETON --> OUTPUT
    
    linkStyle default stroke-width:2px
```

**Key Responsibilities:**
- Parse natural language questions to identify schema-relevant terms
- Generate reusable question patterns for similarity matching
- Support training example indexing by creating searchable skeletons

**Integration Points:**
- Called by `workflows/train_skeleton_process.py` during training data preprocessing
- Uses `llms/llm.py` for natural language understanding tasks
- Outputs feed into `modules/retrieve.py` for vector database indexing

For detailed implementation, see [Keyword Extraction Module](#4.1).

**Sources:** README.md task understanding section, high-level architecture diagram showing NLU components

## Metadata Generation Module

The metadata generation module (`modules/metadata_generation.py`) enriches database schemas with semantic annotations generated by language models. This module produces human-readable descriptions and contextual information that help subsequent generation models understand schema semantics.

```mermaid
graph TB
    subgraph "Input Schema Elements"
        TABLES["Database Tables<br/>names + structure"]
        COLUMNS["Column Definitions<br/>names + types"]
        COL_MEAN["column_meaning.json<br/>External Annotations"]
    end
    
    subgraph "modules/metadata_generation.py"
        TABLE_META["generate_table_metadata()<br/>Create table descriptions"]
        COL_ANNO["annotate_columns()<br/>Generate column semantics"]
        MERGE["merge_annotations()<br/>Combine metadata sources"]
    end
    
    subgraph "Infrastructure"
        PROMPT_SYS["prompts/database_understanding.yaml<br/>Metadata generation prompts"]
        LLM_GEN["llms/llm.py<br/>Generate descriptions"]
    end
    
    OUTPUT["Enriched Schema<br/>with semantic metadata"]
    
    TABLES --> TABLE_META
    COLUMNS --> COL_ANNO
    COL_MEAN --> MERGE
    
    TABLE_META --> PROMPT_SYS
    COL_ANNO --> PROMPT_SYS
    PROMPT_SYS --> LLM_GEN
    
    LLM_GEN --> MERGE
    MERGE --> OUTPUT
    
    linkStyle default stroke-width:2px
```

**Key Operations:**

| Function | Purpose | LLM Prompt Source |
|----------|---------|-------------------|
| `generate_table_metadata()` | Create table-level descriptions | `prompts/database_understanding.yaml` |
| `annotate_columns()` | Generate column semantic annotations | `prompts/database_understanding.yaml` |
| `merge_annotations()` | Combine external and generated metadata | N/A (data merging) |

**Usage in Pipeline:**
- Invoked by `workflows/schema_generation.py` during light schema creation
- Generates metadata that becomes part of `bird_test_light_schema.json`
- Enhances schema understanding for downstream SQL generation

For implementation details, see [Metadata Generation Module](#4.2).

**Sources:** README.md light schema engine description, prompt management system references

## Light Schema System

The light schema module (`modules/light_schema.py`) implements the Light Schema Engine, a core innovation of Agentar-Scale-SQL that creates optimized schema representations specifically designed for language model consumption.

```mermaid
graph TB
    subgraph "Input Schema Sources"
        DDL["DDL Schema<br/>CREATE TABLE statements"]
        META["Generated Metadata<br/>from metadata_generation.py"]
        COL_MEAN["column_meaning.json<br/>Domain annotations"]
    end
    
    subgraph "modules/light_schema.py"
        PARSE["parse_ddl()<br/>Extract schema structure"]
        FILTER["filter_irrelevant()<br/>Remove boilerplate"]
        OPTIMIZE["optimize_representation()<br/>Compact formatting"]
        ANNOTATE["add_metadata()<br/>Inject descriptions"]
        BUILD["build_light_schema()<br/>Final JSON construction"]
    end
    
    subgraph "Output Format"
        LIGHT_OUT["bird_test_light_schema.json<br/>{<br/>  database_id: {...},<br/>  tables: [...],<br/>  columns: [...],<br/>  metadata: {...}<br/>}"]
    end
    
    DDL --> PARSE
    META --> ANNOTATE
    COL_MEAN --> ANNOTATE
    
    PARSE --> FILTER
    FILTER --> OPTIMIZE
    OPTIMIZE --> ANNOTATE
    ANNOTATE --> BUILD
    
    BUILD --> LIGHT_OUT
    
    linkStyle default stroke-width:2px
```

**Light Schema Characteristics:**

| Feature | Traditional DDL | Light Schema |
|---------|----------------|--------------|
| Size | Full SQL syntax with constraints | Compact, token-efficient format |
| Metadata | Minimal or absent | Rich semantic annotations |
| Model Consumption | Requires parsing overhead | Directly consumable by LLMs |
| Foreign Keys | Explicit constraint syntax | Simplified relationship representation |
| Readability | Database-focused | Model-focused |

**Creation Process:**
1. Parse raw DDL schemas to extract structural information
2. Filter non-essential elements (indexes, constraints, defaults)
3. Optimize representation for minimal token usage
4. Inject metadata from `metadata_generation.py` and external sources
5. Construct final JSON format optimized for LLM consumption

The light schema is used extensively during the Task Understanding phase (see [Task Understanding Module](#9.1)) to provide schema context with minimal token overhead.

For detailed format specifications, see [Light Schema System](#4.3) and [Output Artifacts](#8.3).

**Sources:** [README.md:59]() (light schema engine), [README.md:149-156]() (schema generation workflow), high-level architecture showing schema optimization

## Retrieval System

The retrieval module (`modules/retrieve.py`) implements semantic search capabilities for both training skeleton patterns and database cell values. This module provides the foundation for context retrieval during SQL generation.

```mermaid
graph TB
    subgraph "Retrieval Operations"
        INDEX["index_embeddings()<br/>Store training patterns<br/>and cell values"]
        SEARCH["search_similar()<br/>K-nearest neighbor<br/>semantic search"]
        FILTER["filter_results()<br/>Post-retrieval filtering"]
    end
    
    subgraph "Vector Database Integration"
        EMBED["Embedding Model<br/>all-MiniLM-L6-v2<br/>sentence-transformers"]
        CHROMA["retrievers/chroma.py<br/>ChromaRetriever<br/>Vector storage"]
    end
    
    subgraph "Indexed Content"
        SKELETON_VDB[("chroma/bird_train_skeleton<br/>Training SQL patterns<br/>+ question skeletons")]
        CELL_VDB[("chroma/bird_test<br/>Database cell values<br/>+ table contexts")]
    end
    
    INPUT["Query: Question<br/>or SQL pattern"]
    
    INPUT --> SEARCH
    SEARCH --> EMBED
    EMBED --> CHROMA
    
    CHROMA --> SKELETON_VDB
    CHROMA --> CELL_VDB
    
    SKELETON_VDB --> FILTER
    CELL_VDB --> FILTER
    
    FILTER --> OUTPUT["Retrieved Context<br/>Similar patterns or values"]
    
    INDEX --> CHROMA
    
    linkStyle default stroke-width:2px
```

**Retrieval Types:**

| Retrieval Target | Vector DB Location | Content Type | Use Case |
|------------------|-------------------|--------------|----------|
| Training Skeletons | `/tmp/ScaleSQL/chroma/bird_train_skeleton` | Question-SQL pairs with skeletons | Find similar query patterns |
| Database Cells | `/tmp/ScaleSQL/chroma/bird_test` | Table cell values with context | Find relevant data values |

**Module Functions:**

```mermaid
graph LR
    subgraph "modules/retrieve.py API"
        INDEX_TRAIN["index_training_skeletons()<br/>Process bird_train.json"]
        INDEX_CELLS["index_database_cells()<br/>Process database tables"]
        SEARCH_SKEL["search_skeletons()<br/>Query: question text"]
        SEARCH_CELL["search_cells()<br/>Query: entities/values"]
    end
    
    TRAIN_DATA["Training Data"] --> INDEX_TRAIN
    DB_DATA["Database Tables"] --> INDEX_CELLS
    
    QUERY["User Question"] --> SEARCH_SKEL
    QUERY --> SEARCH_CELL
    
    INDEX_TRAIN --> VDB1[("Training Skeleton<br/>Vector DB")]
    INDEX_CELLS --> VDB2[("Cell Value<br/>Vector DB")]
    
    SEARCH_SKEL --> VDB1
    SEARCH_CELL --> VDB2
    
    VDB1 --> RESULTS["Retrieved<br/>Similar Examples"]
    VDB2 --> RESULTS
    
    linkStyle default stroke-width:2px
```

**Integration with Preprocessing Workflows:**
- `workflows/train_skeleton_process.py` calls `index_training_skeletons()` to populate training pattern database
- `workflows/database_cell_process.py` calls `index_database_cells()` to populate cell value database
- Future SQL generation module will call search functions to retrieve relevant context

**Embedding Infrastructure:**
- Uses `all-MiniLM-L6-v2` model for generating embeddings (see [README.md:123-127]())
- Delegates to `retrievers/chroma.py` for actual vector storage operations
- Requires `ANONYMIZED_TELEMETRY=False` environment variable for Chroma operations (see [README.md:162-176]())

For detailed retrieval mechanisms and vector database architecture, see [Retrieval System](#4.4) and [Vector Store System](#5.3).

**Sources:** [README.md:159-176]() (preprocessing pipeline steps 3.2 and 3.3), high-level architecture showing retrieval system integration

## Module Dependencies and Initialization

The `modules/__init__.py` file provides the package initialization for core modules. All modules are independent and can be imported individually:

```python
from ScaleSQL.modules.keyword_extraction import extract_literals, generate_skeleton
from ScaleSQL.modules.metadata_generation import generate_table_metadata, annotate_columns
from ScaleSQL.modules.light_schema import create_light_schema
from ScaleSQL.modules.retrieve import index_training_skeletons, search_skeletons
```

**Dependency Graph:**

```mermaid
graph TB
    subgraph "Core Modules"
        KW["keyword_extraction.py"]
        META["metadata_generation.py"]
        LIGHT["light_schema.py"]
        RET["retrieve.py"]
    end
    
    subgraph "Infrastructure Dependencies"
        LLM["llms/llm.py"]
        PROMPT["prompts/utils.py"]
        CHROMA["retrievers/chroma.py"]
        EXCEPT["exceptions/retrieve.py<br/>exceptions/execution.py"]
        UTILS["utils/logging.py<br/>utils/load_env.py"]
    end
    
    KW --> LLM
    KW --> UTILS
    
    META --> LLM
    META --> PROMPT
    META --> UTILS
    
    LIGHT --> UTILS
    
    RET --> CHROMA
    RET --> EXCEPT
    RET --> UTILS
    
    LLM --> UTILS
    CHROMA --> EXCEPT
    
    linkStyle default stroke-width:2px
```

**Common Dependencies:**
- All modules use `utils/logging.py` for structured logging
- Modules that interact with LLMs use `utils/load_env.py` for credential management
- Retrieval operations depend on `exceptions/retrieve.py` for error handling
- Metadata and keyword extraction depend on `prompts/utils.py` for template loading

**Sources:** [ScaleSQL/modules/__init__.py:1-2](), high-level architecture diagram showing module organization

## Usage in Preprocessing Pipeline

The core modules are orchestrated by workflow scripts to transform raw data into optimized knowledge representations. The following table summarizes module usage across the preprocessing pipeline:

| Preprocessing Step | Workflow Script | Core Modules Used | Output Artifact |
|-------------------|-----------------|-------------------|-----------------|
| Schema Generation | `workflows/schema_generation.py` | `light_schema.py`, `metadata_generation.py` | `bird_test_light_schema.json` |
| Training Skeleton | `workflows/train_skeleton_process.py` | `retrieve.py`, `keyword_extraction.py` | `chroma/bird_train_skeleton` |
| Database Cells | `workflows/database_cell_process.py` | `retrieve.py` | `chroma/bird_test` |
| DDL & BM25 | `ddl_schema.sh` (Java-based) | None (external Java process) | `bird_test_ddl_schema.json`, BM25 index |

Detailed documentation for each preprocessing step can be found in [Preprocessing Pipeline](#3).

**Sources:** [README.md:145-186]() (preprocessing pipeline), high-level architecture diagrams showing workflow integration

---


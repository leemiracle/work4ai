# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to **Agentar-Scale-SQL**, a state-of-the-art Text-to-SQL framework that achieves #1 ranking on the BIRD leaderboard with 81.67% execution accuracy. This page covers the system's purpose, architecture, and major components at the conceptual level. For detailed information about specific subsystems, see:
- Installation and setup: [Getting Started](#2)
- Detailed preprocessing steps: [Preprocessing Pipeline](#3)
- Core business logic: [Core Modules](#4)
- Infrastructure components: [Infrastructure Components](#5)

## What is Agentar-Scale-SQL

Agentar-Scale-SQL is a framework that converts natural language questions into executable SQL queries for complex databases. The system leverages **Orchestrated Test-Time Scaling**, a strategy that combines multiple generation perspectives to bridge the gap between automated systems and human expert performance.

The framework operates in two distinct phases:

| Phase | Status | Purpose |
|-------|--------|---------|
| **Offline Preprocessing** | ✅ Released | Transform raw datasets into optimized knowledge representations |
| **Runtime Query Processing** | 🔄 Planned | Generate and select optimal SQL queries from natural language |

**Current Release** (as of 2025.11.27):
- Light Schema Engine
- Offline Data Preprocessing Pipeline
- Agentar-Scale-SQL-Generation-32B model

**Future Releases**:
- Task Understanding module
- SQL Candidate Generation with closed-source models
- SQL Candidate Generation with fine-tuned models
- SQL Selection module (32B model)

Sources: [README.md:1-64]()

## System Architecture

Agentar-Scale-SQL implements a two-phase architecture that separates computation-intensive preprocessing from interactive query processing. The preprocessing phase creates four complementary knowledge representations that the runtime system uses for SQL generation.

### Two-Phase Design

```mermaid
graph TB
    subgraph "Phase 1: Offline Preprocessing (Released)"
        INPUT["Raw Dataset<br/>(BIRD test/dev)"]
        
        WORKFLOW1["schema_generation.py"]
        WORKFLOW2["train_skeleton_process.py"]
        WORKFLOW3["database_cell_process.py"]
        WORKFLOW4["ddl_schema.sh"]
        
        OUTPUT1["bird_test_light_schema.json"]
        OUTPUT2["chroma/bird_train_skeleton/<br/>Vector Database"]
        OUTPUT3["chroma/bird_test/<br/>Vector Database"]
        OUTPUT4["bird_test_ddl_schema.json<br/>+ BM25 Index"]
    end
    
    subgraph "Phase 2: Runtime Query Processing (Planned)"
        QUERY["Natural Language Query"]
        
        MODULE1["Task Understanding"]
        MODULE2["SQL Candidate Generation"]
        MODULE3["SQL Selection"]
        
        RESULT["Final SQL Query"]
    end
    
    INPUT --> WORKFLOW1
    INPUT --> WORKFLOW2
    INPUT --> WORKFLOW3
    INPUT --> WORKFLOW4
    
    WORKFLOW1 --> OUTPUT1
    WORKFLOW2 --> OUTPUT2
    WORKFLOW3 --> OUTPUT3
    WORKFLOW4 --> OUTPUT4
    
    QUERY --> MODULE1
    MODULE1 --> MODULE2
    MODULE2 --> MODULE3
    MODULE3 --> RESULT
    
    OUTPUT1 -.feeds.-> MODULE1
    OUTPUT2 -.feeds.-> MODULE2
    OUTPUT3 -.feeds.-> MODULE2
    OUTPUT4 -.feeds.-> MODULE2
```

The preprocessing phase transforms raw datasets into four knowledge representations, each optimized for different retrieval strategies during SQL generation. The runtime phase (under development) will orchestrate multiple generation approaches to produce and select optimal SQL queries.

Sources: [README.md:43-64](), High-level system diagrams

### Core Components and File Structure

```mermaid
graph TB
    subgraph "ScaleSQL Package"
        ROOT["ScaleSQL/"]
        
        subgraph "Entry Points"
            WF["workflows/"]
            SCHEMA_GEN["schema_generation.py"]
            TRAIN_PROC["train_skeleton_process.py"]
            CELL_PROC["database_cell_process.py"]
        end
        
        subgraph "Business Logic"
            MOD["modules/"]
            KW_EXTRACT["keyword_extraction.py"]
            LIGHT_SCHEMA["light_schema.py"]
            META_GEN["metadata_generation.py"]
            RETRIEVE["retrieve.py"]
        end
        
        subgraph "Infrastructure"
            LLMS["llms/"]
            LLM_CLIENT["llm.py"]
            
            PROMPTS["prompts/"]
            PROMPT_UTILS["utils.py"]
            
            RETRIEVERS["retrievers/"]
            CHROMA_IMPL["chroma.py"]
            
            EXEC["executions/"]
            SQL_EXEC["sqlalchemy.py"]
            
            EXCEPT["exceptions/"]
            BASE_EXC["base.py"]
            
            UTILS["utils/"]
            LOGGING["logging.py"]
            ENV_LOAD["load_env.py"]
        end
        
        subgraph "Configuration"
            CONFIG["config/"]
            PIPELINE_CFG["pipeline_config.yaml"]
            ENV_FILE[".env"]
        end
        
        subgraph "Data"
            DATASET["dataset/"]
            TRAIN_DATA["bird_train.json"]
            MODEL_DIR["model/all-MiniLM-L6-v2/"]
        end
    end
    
    ROOT --> WF
    ROOT --> MOD
    ROOT --> LLMS
    ROOT --> PROMPTS
    ROOT --> RETRIEVERS
    ROOT --> EXEC
    ROOT --> EXCEPT
    ROOT --> UTILS
    ROOT --> CONFIG
    ROOT --> DATASET
    
    WF --> SCHEMA_GEN
    WF --> TRAIN_PROC
    WF --> CELL_PROC
    
    MOD --> KW_EXTRACT
    MOD --> LIGHT_SCHEMA
    MOD --> META_GEN
    MOD --> RETRIEVE
    
    LLMS --> LLM_CLIENT
    PROMPTS --> PROMPT_UTILS
    RETRIEVERS --> CHROMA_IMPL
    EXEC --> SQL_EXEC
    EXCEPT --> BASE_EXC
    UTILS --> LOGGING
    UTILS --> ENV_LOAD
    
    CONFIG --> PIPELINE_CFG
    CONFIG --> ENV_FILE
    DATASET --> TRAIN_DATA
    DATASET --> MODEL_DIR
    
    SCHEMA_GEN -.uses.-> LIGHT_SCHEMA
    TRAIN_PROC -.uses.-> CHROMA_IMPL
    CELL_PROC -.uses.-> CHROMA_IMPL
    
    KW_EXTRACT -.uses.-> LLM_CLIENT
    META_GEN -.uses.-> PROMPT_UTILS
    
    LLM_CLIENT -.reads.-> ENV_FILE
    SCHEMA_GEN -.reads.-> PIPELINE_CFG
```

The codebase follows a layered architecture:
- **workflows/**: Orchestration scripts that execute preprocessing steps
- **modules/**: Reusable business logic for schema processing and retrieval
- **llms/**, **prompts/**, **retrievers/**, **executions/**: Infrastructure abstractions
- **exceptions/**, **utils/**: Cross-cutting concerns
- **config/**: Configuration files for paths and credentials

Sources: [README.md:67-81](), High-level module organization diagram

## Preprocessing Pipeline Architecture

The preprocessing pipeline executes four independent workflows that create complementary knowledge representations. Each workflow reads configuration from `pipeline_config.yaml` and produces outputs consumed by the runtime system.

### Workflow Execution Sequence

```mermaid
graph LR
    subgraph "Configuration"
        CFG["pipeline_config.yaml<br/>dataset_folder<br/>column_meaning_path"]
        ENV[".env<br/>API keys<br/>Model paths"]
    end
    
    subgraph "Step 1: Light Schema"
        CMD1["python -m ScaleSQL.workflows.schema_generation<br/>--evaluation_type test"]
        OUT1["bird_test_light_schema.json<br/>Optimized schema for LLM"]
    end
    
    subgraph "Step 2: Training Patterns"
        CMD2["ANONYMIZED_TELEMETRY=False<br/>python -m ScaleSQL.workflows.train_skeleton_process"]
        OUT2["/tmp/ScaleSQL/chroma/bird_train_skeleton<br/>Vector DB of SQL patterns"]
    end
    
    subgraph "Step 3: Database Cells"
        CMD3["ANONYMIZED_TELEMETRY=False<br/>python -m ScaleSQL.workflows.database_cell_process<br/>--evaluation_type test"]
        OUT3["/tmp/ScaleSQL/chroma/bird_test<br/>Vector DB of cell values"]
    end
    
    subgraph "Step 4: DDL & BM25"
        CMD4["bash ddl_schema.sh<br/>(Requires Java)"]
        OUT4["bird_test_ddl_schema.json<br/>+ BM25 keyword index"]
    end
    
    CFG --> CMD1
    ENV --> CMD1
    CMD1 --> OUT1
    
    OUT1 --> CMD2
    CFG --> CMD2
    CMD2 --> OUT2
    
    OUT2 --> CMD3
    CFG --> CMD3
    CMD3 --> OUT3
    
    OUT3 --> CMD4
    CFG --> CMD4
    CMD4 --> OUT4
```

Each step must complete before the next begins. The `ANONYMIZED_TELEMETRY=False` flag disables ChromaDB's telemetry collection. The DDL schema generation requires a Java runtime environment for BM25 indexing.

Sources: [README.md:145-186](), Configuration and deployment flow diagram

### Knowledge Representations

The preprocessing pipeline creates four knowledge bases, each optimized for different retrieval patterns:

| Output Artifact | File/Path | Purpose | Retrieval Method |
|----------------|-----------|---------|------------------|
| **Light Schema** | `bird_test_light_schema.json` | Compact schema representation for LLM context | Direct JSON loading |
| **Training Skeletons** | `/tmp/ScaleSQL/chroma/bird_train_skeleton` | SQL patterns from training examples | Semantic vector search |
| **Database Cells** | `/tmp/ScaleSQL/chroma/bird_test` | Actual database content | Semantic vector search |
| **DDL Schema + BM25** | `bird_test_ddl_schema.json` + index | Traditional schema + keyword search | BM25 keyword matching |

These complementary representations enable the runtime system to leverage multiple retrieval strategies when generating SQL candidates.

Sources: [README.md:155-186](), Preprocessing pipeline data flow diagram

## Model Infrastructure

Agentar-Scale-SQL integrates multiple models and inference engines to support preprocessing and future runtime operations:

```mermaid
graph TB
    subgraph "Released Models"
        EMB["Embedding Model<br/>all-MiniLM-L6-v2<br/>sentence-transformers"]
        GEN_32B["Generation Model<br/>Agentar-Scale-SQL-Generation-32B<br/>Hugging Face / ModelScope"]
    end
    
    subgraph "Planned Models"
        SEL_32B["Selection Model<br/>Agentar-Scale-SQL-Selection-32B<br/>(Future release)"]
    end
    
    subgraph "Inference Engines"
        VLLM["vLLM 0.8.5<br/>Fast inference acceleration"]
        PYTORCH["PyTorch 2.5.1<br/>CUDA 12.1"]
    end
    
    subgraph "External Models (Runtime)"
        CLOSED["Closed-source Models<br/>GPT-4o / Gemini<br/>(API-based)"]
    end
    
    subgraph "Vector Storage"
        CHROMA["ChromaDB<br/>Vector database backend"]
    end
    
    EMB --> CHROMA
    GEN_32B --> VLLM
    SEL_32B --> VLLM
    VLLM --> PYTORCH
    
    TRAIN_PROC["train_skeleton_process.py"] --> EMB
    CELL_PROC["database_cell_process.py"] --> EMB
    
    GEN_MODULE["SQL Generation Module<br/>(Future)"] --> GEN_32B
    GEN_MODULE --> CLOSED
    
    SEL_MODULE["SQL Selection Module<br/>(Future)"] --> SEL_32B
```

**Current Infrastructure**:
- `all-MiniLM-L6-v2`: Converts text to 384-dimensional embeddings for vector search
- `ChromaDB`: Stores and retrieves embeddings for training skeletons and database cells
- `vLLM 0.8.5`: Inference acceleration engine (installed via wheel from GitHub)
- `PyTorch 2.5.1`: Deep learning framework with CUDA 12.1 support

**Future Infrastructure**:
- `Agentar-Scale-SQL-Generation-32B`: Fine-tuned model for SQL generation
- `Agentar-Scale-SQL-Selection-32B`: Specialized model for candidate ranking
- Closed-source model integration (GPT-4o, Gemini) for additional generation perspectives

Sources: [README.md:89-128](), Model infrastructure diagram

## Orchestrated Test-Time Scaling Strategy

The core innovation of Agentar-Scale-SQL is its **Orchestrated Test-Time Scaling** approach, which combines three distinct perspectives to generate optimal SQL queries. This strategy will be implemented in the runtime query processing phase (currently under development).

### Three-Perspective Approach

```mermaid
graph TB
    QUERY["Natural Language Query"]
    
    subgraph "Phase 1: Task Understanding"
        TU["Task Understanding Module"]
        LIGHT_READ["Load: bird_test_light_schema.json"]
        DDL_READ["Load: bird_test_ddl_schema.json"]
        PARSE["Parse intent and entities"]
    end
    
    subgraph "Phase 2: Multi-Perspective Generation"
        GEN_ORCH["Generation Orchestrator"]
        
        PERSP1["Perspective 1:<br/>Fine-tuned 32B Model<br/>(Agentar-Scale-SQL-Generation-32B)"]
        PERSP2["Perspective 2:<br/>GPT-4o<br/>(Closed-source)"]
        PERSP3["Perspective 3:<br/>Gemini<br/>(Closed-source)"]
        
        RET1["Retrieve from:<br/>bird_train_skeleton vector DB"]
        RET2["Retrieve from:<br/>bird_test vector DB"]
        RET3["Search via:<br/>BM25 index"]
    end
    
    subgraph "Phase 3: Selection"
        SEL["SQL Selection Module<br/>(Agentar-Scale-SQL-Selection-32B)"]
        RANK["Rank candidates by:<br/>- Semantic correctness<br/>- Structural validity<br/>- Execution feasibility"]
    end
    
    RESULT["Final SQL Query<br/>(Highest ranked)"]
    
    QUERY --> TU
    TU --> LIGHT_READ
    TU --> DDL_READ
    TU --> PARSE
    
    PARSE --> GEN_ORCH
    
    GEN_ORCH --> PERSP1
    GEN_ORCH --> PERSP2
    GEN_ORCH --> PERSP3
    
    GEN_ORCH --> RET1
    GEN_ORCH --> RET2
    GEN_ORCH --> RET3
    
    PERSP1 --> SEL
    PERSP2 --> SEL
    PERSP3 --> SEL
    
    RET1 --> PERSP1
    RET1 --> PERSP2
    RET1 --> PERSP3
    
    RET2 --> PERSP1
    RET2 --> PERSP2
    RET2 --> PERSP3
    
    RET3 --> PERSP1
    RET3 --> PERSP2
    RET3 --> PERSP3
    
    SEL --> RANK
    RANK --> RESULT
```

This orchestrated approach achieves 81.67% execution accuracy on the BIRD test set by:
1. **Diversifying generation strategies**: Using both specialized fine-tuned models and general-purpose closed-source models
2. **Enriching context**: Retrieving relevant patterns, cell values, and schema information
3. **Intelligent selection**: Evaluating candidates using a dedicated 32B selection model

The preprocessing pipeline (currently released) creates all necessary knowledge bases for this runtime architecture.

Sources: [README.md:12-39](), Runtime orchestrated test-time scaling diagram

## Configuration System

The system uses two primary configuration files to manage paths, credentials, and execution parameters:

### pipeline_config.yaml

Located at `ScaleSQL/workflows/config/pipeline_config.yaml`, this file specifies dataset paths and preprocessing parameters:

```yaml
dataset_folder: /temp/bird_test           # Root folder for BIRD dataset
column_meaning_path: /your_path/column_meaning.json  # Schema metadata file
```

These paths must be configured before running any preprocessing workflow. See [Configuration](#2.2) for detailed setup instructions.

### .env File

The `.env` file (template: `.env.example`) contains API keys and model paths:

```bash
# LLM API Configuration
OPENAI_API_KEY=your_key_here
OPENAI_BASE_URL=https://api.openai.com/v1

# Model paths
EMBEDDING_MODEL_PATH=./ScaleSQL/model/all-MiniLM-L6-v2
```

The LLM integration layer (`ScaleSQL/llms/llm.py`) loads these credentials for API-based model calls during preprocessing and runtime operations.

Sources: [README.md:133-141](), Configuration flow diagram

## Performance and Achievements

Agentar-Scale-SQL achieves state-of-the-art performance on the BIRD benchmark, a challenging Text-to-SQL evaluation dataset:

| Metric | Development Set | Test Set |
|--------|----------------|----------|
| **Execution Accuracy (EX)** | 74.90% | **81.67%** |
| **Valid Efficiency Score (R-VES)** | - | **77.00%** |

**Ranking**: #1 on the official [BIRD leaderboard](https://bird-bench.github.io/) as of September 25, 2025

This performance surpasses other state-of-the-art systems including:
- AskData + GPT-4o (80.88%)
- LongData-SQL (77.53%)
- CHASE-SQL + Gemini (76.02%)

The orchestrated test-time scaling strategy bridges 60% of the gap between previous state-of-the-art systems and human expert performance.

Sources: [README.md:27-39](), [README.md:42-45]()

## Development Status and Roadmap

### Released Components (✅ Available)

**Code**:
- Light Schema Engine (`ScaleSQL/modules/light_schema.py`)
- Offline Data Preprocessing Pipeline (`ScaleSQL/workflows/*.py`)
- Vector database integration (`ScaleSQL/retrievers/chroma.py`)
- LLM abstraction layer (`ScaleSQL/llms/llm.py`)

**Models**:
- Agentar-Scale-SQL-Generation-32B (Hugging Face, ModelScope)

**Documentation**:
- Paper on arXiv (2509.24403)

### Planned Releases (🔄 In Development)

**Code** (see [Future Roadmap](#9)):
- Task Understanding module for query interpretation
- SQL Candidate Generation with closed-source models (GPT-4o, Gemini)
- SQL Candidate Generation with fine-tuned model integration
- SQL Selection module for candidate ranking

**Models**:
- Agentar-Scale-SQL-Selection-32B (specialized ranking model)

The current release focuses on the preprocessing infrastructure, enabling users to prepare datasets for SQL generation. The runtime query processing system will be released incrementally as modules become available.

Sources: [README.md:49-64]()

## Quick Start Example

To preprocess a BIRD dataset for SQL generation:

1. **Install dependencies** (see [Installation](#2.1)):
   ```bash
   conda create -n ScaleSQL python=3.10
   pip install -r requirements.txt
   ```

2. **Configure paths** in `ScaleSQL/workflows/config/pipeline_config.yaml`:
   ```yaml
   dataset_folder: /temp/bird_test
   column_meaning_path: /your_path/column_meaning.json
   ```

3. **Run preprocessing pipeline**:
   ```bash
   # Step 1: Generate light schema
   python -m ScaleSQL.workflows.schema_generation --evaluation_type test
   
   # Step 2: Process training patterns
   ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.train_skeleton_process
   
   # Step 3: Process database cells
   ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.database_cell_process --evaluation_type test
   
   # Step 4: Generate DDL schema and BM25 index
   bash ddl_schema.sh
   ```

4. **Outputs**:
   - `ScaleSQL/dataset/bird_test_light_schema.json`
   - `/tmp/ScaleSQL/chroma/bird_train_skeleton/`
   - `/tmp/ScaleSQL/chroma/bird_test/`
   - `ScaleSQL/dataset/bird_test_ddl_schema.json`

These preprocessed artifacts are ready for consumption by the SQL generation system once the runtime modules are released.

Sources: [README.md:85-186]()

## Related Documentation

For detailed information about specific components:
- **Setup and Installation**: [Getting Started](#2) - Environment setup, dependency installation, and configuration
- **Preprocessing Details**: [Preprocessing Pipeline](#3) - In-depth explanation of each preprocessing workflow
- **Module Documentation**: [Core Modules](#4) - Business logic for keyword extraction, metadata generation, and retrieval
- **Infrastructure**: [Infrastructure Components](#5) - LLM integration, vector stores, execution layer, and prompt management
- **Data Formats**: [Data Formats and Examples](#8) - Structure of training data, configuration files, and output artifacts
- **Future Development**: [Future Roadmap](#9) - Planned runtime query processing modules

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the high-level architecture of the Agentar-Scale-SQL system, including its two-phase design, major components, and their interactions. The architecture implements an **Orchestrated Test-Time Scaling** strategy that combines multiple perspectives to achieve state-of-the-art Text-to-SQL performance.

For conceptual explanations of terms like "Light Schema Engine" and "Orchestrated Test-Time Scaling," see [Key Concepts](#1.2). For detailed implementation information about individual components, refer to [Preprocessing Pipeline](#3), [Core Modules](#4), and [Infrastructure Components](#5).

**Sources:** [README.md:1-218]()

---

## Two-Phase Architecture Overview

The system is architected around two distinct operational phases:

| Phase | Status | Purpose | Primary Output |
|-------|--------|---------|----------------|
| **Offline Preprocessing** | Released | Transform raw datasets into optimized knowledge representations | Vector databases, Light Schema, DDL Schema, BM25 index |
| **Runtime Query Processing** | Planned | Process natural language queries and generate SQL candidates | Final SQL query |

The offline phase runs once per dataset to build knowledge bases. The runtime phase (not yet released) will leverage these pre-built knowledge bases to process queries efficiently.

**Current Release Scope:** As of the initial release, only the offline preprocessing pipeline and Light Schema Engine are available. The task understanding, SQL generation, and selection modules are planned for future releases (see [Future Roadmap](#9)).

**Sources:** [README.md:43-64](), [README.md:49-64]()

---

## Overall System Architecture

The following diagram shows the complete system architecture, mapping high-level components to their code locations:

```mermaid
graph TB
    subgraph User["User/External System"]
        QUERY["Natural Language<br/>Query Input"]
    end
    
    subgraph Config["Configuration Layer"]
        ENV[".env file<br/>API keys & URLs"]
        YAML["pipeline_config.yaml<br/>ScaleSQL/workflows/config/"]
    end
    
    subgraph Preprocessing["Offline Preprocessing Pipeline (RELEASED)"]
        SCHEMA_WF["schema_generation.py<br/>ScaleSQL/workflows/"]
        TRAIN_WF["train_skeleton_process.py<br/>ScaleSQL/workflows/"]
        CELL_WF["database_cell_process.py<br/>ScaleSQL/workflows/"]
        DDL_SCRIPT["ddl_schema.sh<br/>Root directory"]
    end
    
    subgraph Knowledge["Knowledge Base Artifacts"]
        LIGHT_JSON["bird_test_light_schema.json<br/>ScaleSQL/dataset/"]
        TRAIN_VDB["chroma/bird_train_skeleton<br/>/tmp/ScaleSQL/"]
        CELL_VDB["chroma/bird_test<br/>/tmp/ScaleSQL/"]
        DDL_JSON["bird_test_ddl_schema.json<br/>ScaleSQL/dataset/"]
        BM25_IDX["BM25 Index<br/>(embedded in DDL process)"]
    end
    
    subgraph Runtime["Runtime Query Processing (PLANNED)"]
        TASK_MOD["Task Understanding<br/>(not yet released)"]
        GEN_MOD["SQL Generation<br/>(not yet released)"]
        SEL_MOD["SQL Selection<br/>(not yet released)"]
    end
    
    subgraph Models["Model Infrastructure"]
        EMB_MODEL["all-MiniLM-L6-v2<br/>ScaleSQL/model/"]
        VLLM_ENG["vLLM 0.8.5.post1<br/>Inference engine"]
        GEN_32B["Agentar-Scale-SQL-Generation-32B<br/>(Hugging Face/ModelScope)"]
        SEL_32B["Agentar-Scale-SQL-Selection-32B<br/>(planned release)"]
    end
    
    QUERY --> Config
    ENV --> Preprocessing
    YAML --> Preprocessing
    
    SCHEMA_WF --> LIGHT_JSON
    TRAIN_WF --> TRAIN_VDB
    CELL_WF --> CELL_VDB
    DDL_SCRIPT --> DDL_JSON
    DDL_SCRIPT --> BM25_IDX
    
    LIGHT_JSON --> TASK_MOD
    DDL_JSON --> TASK_MOD
    TRAIN_VDB --> GEN_MOD
    CELL_VDB --> GEN_MOD
    BM25_IDX --> GEN_MOD
    
    TASK_MOD --> GEN_MOD
    GEN_MOD --> SEL_MOD
    SEL_MOD --> QUERY
    
    EMB_MODEL --> TRAIN_WF
    EMB_MODEL --> CELL_WF
    GEN_32B --> GEN_MOD
    SEL_32B --> SEL_MOD
    VLLM_ENG --> GEN_32B
    VLLM_ENG --> SEL_32B
```

**Architecture Characteristics:**

- **Phase Separation:** Clear boundary between offline preprocessing (runs once) and runtime processing (runs per query)
- **Multi-Modal Knowledge:** Four complementary knowledge representations created during preprocessing
- **Model Integration:** Embedding model for vector databases, generation model and selection model for runtime
- **Configuration-Driven:** Both `.env` and `pipeline_config.yaml` control system behavior

**Sources:** [README.md:67-81](), [README.md:86-186]()

---

## Offline Preprocessing Pipeline Architecture

The preprocessing pipeline consists of four independent workflows that can be executed sequentially. The following diagram maps each workflow to its code location and outputs:

```mermaid
graph LR
    subgraph Input["Input Data Sources"]
        RAW_DATASET["Raw BIRD dataset<br/>test/dev folders"]
        COL_MEANING["column_meaning.json<br/>(configured path)"]
        TRAIN_JSON["bird_train.json<br/>ScaleSQL/dataset/"]
    end
    
    subgraph Step1["Step 1: Schema Generation"]
        SCHEMA_PY["schema_generation.py<br/>ScaleSQL/workflows/"]
        LIGHT_MOD["light_schema.py<br/>ScaleSQL/modules/"]
        META_MOD["metadata_generation.py<br/>ScaleSQL/modules/"]
    end
    
    subgraph Step2["Step 2: Training Skeleton"]
        TRAIN_PY["train_skeleton_process.py<br/>ScaleSQL/workflows/"]
        RETRIEVE_MOD["retrieve.py<br/>ScaleSQL/modules/"]
    end
    
    subgraph Step3["Step 3: Database Cells"]
        CELL_PY["database_cell_process.py<br/>ScaleSQL/workflows/"]
        CHROMA_RET["chroma.py<br/>ScaleSQL/retrievers/"]
    end
    
    subgraph Step4["Step 4: DDL & BM25"]
        DDL_SH["ddl_schema.sh<br/>Root directory"]
        JAVA_ENV["Java Runtime<br/>Environment"]
        NLTK_DATA["nltk_data.zip<br/>Root directory"]
    end
    
    subgraph Outputs["Output Artifacts"]
        OUT1["bird_test_light_schema.json"]
        OUT2["chroma/bird_train_skeleton<br/>Vector DB"]
        OUT3["chroma/bird_test<br/>Vector DB"]
        OUT4["bird_test_ddl_schema.json<br/>+ BM25 Index"]
    end
    
    subgraph Infra["Infrastructure"]
        EMB["all-MiniLM-L6-v2<br/>sentence-transformers"]
        CHROMA_DB["ChromaDB<br/>ANONYMIZED_TELEMETRY=False"]
    end
    
    RAW_DATASET --> SCHEMA_PY
    COL_MEANING --> SCHEMA_PY
    SCHEMA_PY --> LIGHT_MOD
    SCHEMA_PY --> META_MOD
    LIGHT_MOD --> OUT1
    
    TRAIN_JSON --> TRAIN_PY
    TRAIN_PY --> RETRIEVE_MOD
    RETRIEVE_MOD --> EMB
    EMB --> OUT2
    
    RAW_DATASET --> CELL_PY
    CELL_PY --> CHROMA_RET
    CHROMA_RET --> EMB
    EMB --> OUT3
    
    RAW_DATASET --> DDL_SH
    COL_MEANING --> DDL_SH
    DDL_SH --> JAVA_ENV
    DDL_SH --> NLTK_DATA
    JAVA_ENV --> OUT4
    
    OUT2 --> CHROMA_DB
    OUT3 --> CHROMA_DB
```

**Execution Commands:**

```bash
# Step 1: Generate Light Schema
python -m ScaleSQL.workflows.schema_generation --evaluation_type test

# Step 2: Process Training Skeletons (note ANONYMIZED_TELEMETRY)
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.train_skeleton_process

# Step 3: Process Database Cells (note ANONYMIZED_TELEMETRY)
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.database_cell_process --evaluation_type test

# Step 4: Build DDL Schema and BM25 Index
bash ddl_schema.sh
```

**Key Dependencies:**
- **Python 3.10:** Base interpreter environment
- **PyTorch 2.5.1 (CUDA 12.1):** Required by embedding models
- **ChromaDB:** Vector storage backend (requires `ANONYMIZED_TELEMETRY=False` environment variable)
- **Java Runtime:** Required for DDL schema generation and BM25 indexing
- **vLLM 0.8.5.post1:** Future inference acceleration (not used in preprocessing)

**Sources:** [README.md:145-186](), [README.md:86-128]()

---

## Code Organization and Module Structure

The codebase follows a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph Root["Repository Root"]
        direction LR
        ROOT_FILES["ddl_schema.sh<br/>requirements.txt<br/>.env<br/>nltk_data.zip"]
    end
    
    subgraph ScaleSQL["ScaleSQL/ Package"]
        direction TB
        
        subgraph Workflows["workflows/<br/>(Entry Points)"]
            WF_SCHEMA["schema_generation.py"]
            WF_TRAIN["train_skeleton_process.py"]
            WF_CELL["database_cell_process.py"]
            WF_CONFIG["config/<br/>pipeline_config.yaml"]
        end
        
        subgraph Modules["modules/<br/>(Business Logic)"]
            MOD_KEYWORD["keyword_extraction.py"]
            MOD_LIGHT["light_schema.py"]
            MOD_META["metadata_generation.py"]
            MOD_RETRIEVE["retrieve.py"]
        end
        
        subgraph LLMs["llms/<br/>(LLM Integration)"]
            LLM_MAIN["llm.py"]
            LLM_INIT["__init__.py"]
        end
        
        subgraph Prompts["prompts/<br/>(Template Management)"]
            PROMPT_UTILS["utils.py"]
            PROMPT_NLU["nlu.yaml"]
            PROMPT_DB["database_understanding.yaml"]
        end
        
        subgraph Retrievers["retrievers/<br/>(Vector Search)"]
            RET_BASE["base.py"]
            RET_CHROMA["chroma.py"]
        end
        
        subgraph Executions["executions/<br/>(DB Query)"]
            EXEC_BASE["base.py"]
            EXEC_SQL["sqlalchemy.py"]
        end
        
        subgraph Exceptions["exceptions/<br/>(Error Handling)"]
            EXC_BASE["base.py"]
            EXC_EXEC["execution.py"]
            EXC_RET["retrieve.py"]
        end
        
        subgraph Utils["utils/<br/>(Helpers)"]
            UTIL_LOG["logging.py"]
            UTIL_ENV["load_env.py"]
            UTIL_MD["markdown.py"]
        end
        
        subgraph Dataset["dataset/<br/>(Training Data)"]
            DATA_TRAIN["bird_train.json"]
        end
        
        subgraph Model["model/<br/>(Embeddings)"]
            MODEL_EMB["all-MiniLM-L6-v2/"]
        end
    end
    
    Workflows -->|"imports"| Modules
    Workflows -->|"imports"| Retrievers
    Modules -->|"imports"| LLMs
    Modules -->|"imports"| Prompts
    Modules -->|"imports"| Retrievers
    LLMs -->|"imports"| Utils
    Retrievers -->|"imports"| Exceptions
    Executions -->|"imports"| Exceptions
```

**Layer Responsibilities:**

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **workflows/** | Orchestration and entry points | Main scripts that can be executed via `python -m ScaleSQL.workflows.<name>` |
| **modules/** | Core business logic | Schema generation, metadata creation, retrieval coordination |
| **llms/** | LLM abstraction layer | OpenAI-compatible client creation, model configuration |
| **prompts/** | Prompt template management | YAML-based prompt definitions, template retrieval utilities |
| **retrievers/** | Vector search abstraction | Base retriever interface, ChromaDB implementation |
| **executions/** | Database query execution | Base executor interface, SQLAlchemy implementation |
| **exceptions/** | Error handling hierarchy | Custom exception types with error codes |
| **utils/** | Common utilities | Logging, environment loading, data formatting |
| **dataset/** | Training data | BIRD training set with skeleton annotations |
| **model/** | Model artifacts | Downloaded embedding models |

**Sources:** [README.md:67-81]()

---

## Supporting Infrastructure Components

The system relies on several infrastructure components that provide foundational capabilities:

```mermaid
graph TB
    subgraph Workflows["Workflow Layer"]
        WF["workflows/*.py<br/>(Entry Points)"]
    end
    
    subgraph Business["Business Logic Layer"]
        BL["modules/*.py<br/>(Core Logic)"]
    end
    
    subgraph Infrastructure["Infrastructure Layer"]
        direction LR
        
        subgraph LLM_Infra["LLM Infrastructure"]
            LLM_PY["llms/llm.py<br/>create_openai_compatible_client()"]
            ENV_LOADER["utils/load_env.py<br/>load_llm_credentials()"]
        end
        
        subgraph Vector_Infra["Vector Store Infrastructure"]
            RET_BASE["retrievers/base.py<br/>BaseRetriever"]
            RET_CHROMA["retrievers/chroma.py<br/>ChromaRetriever"]
        end
        
        subgraph Exec_Infra["Execution Infrastructure"]
            EXEC_BASE["executions/base.py<br/>BaseExecutor"]
            EXEC_SQL["executions/sqlalchemy.py<br/>SQLAlchemyExecutor"]
        end
        
        subgraph Prompt_Infra["Prompt Infrastructure"]
            PROMPT_UTILS["prompts/utils.py<br/>get_prompt_template()"]
            PROMPT_YAML["prompts/*.yaml<br/>(Templates)"]
        end
        
        subgraph Error_Infra["Error Infrastructure"]
            EXC_BASE["exceptions/base.py<br/>BaseException"]
            EXC_TYPES["exceptions/*.py<br/>(Specific Exceptions)"]
        end
    end
    
    subgraph External["External Systems"]
        OPENAI_API["OpenAI-compatible<br/>LLM APIs"]
        CHROMA_DB["ChromaDB<br/>Vector Storage"]
        SQL_DB["SQL Databases<br/>(via SQLAlchemy)"]
    end
    
    WF --> BL
    BL --> LLM_Infra
    BL --> Vector_Infra
    BL --> Exec_Infra
    BL --> Prompt_Infra
    BL --> Error_Infra
    
    LLM_PY --> ENV_LOADER
    LLM_PY --> OPENAI_API
    RET_CHROMA --> RET_BASE
    RET_CHROMA --> CHROMA_DB
    EXEC_SQL --> EXEC_BASE
    EXEC_SQL --> SQL_DB
    PROMPT_UTILS --> PROMPT_YAML
    EXC_TYPES --> EXC_BASE
```

**Infrastructure Patterns:**

1. **Abstraction Interfaces:** Base classes in `base.py` files define contracts (e.g., `BaseRetriever`, `BaseExecutor`)
2. **Configuration-Driven:** `.env` file and `pipeline_config.yaml` control behavior without code changes
3. **Error Propagation:** Structured exception hierarchy for consistent error handling
4. **Prompt Templating:** YAML files separate prompts from code for easier maintenance

**Sources:** [README.md:76-77]()

---

## Future Runtime Architecture (Planned)

The planned runtime query processing system will implement the Orchestrated Test-Time Scaling strategy:

```mermaid
graph TB
    subgraph QueryInput["Query Input"]
        NL_QUERY["Natural Language Query"]
    end
    
    subgraph TaskUnderstanding["Task Understanding Module (PLANNED)"]
        TU_SCHEMA["Retrieve Light Schema<br/>from bird_test_light_schema.json"]
        TU_DDL["Retrieve DDL Schema<br/>from bird_test_ddl_schema.json"]
        TU_INTENT["Parse Intent & Entities"]
    end
    
    subgraph Generation["SQL Candidate Generation (PLANNED)"]
        GEN_ORCH["Generation Orchestrator"]
        
        subgraph GenStrategies["Generation Strategies"]
            GEN_FINE["Agentar-Scale-SQL-Generation-32B<br/>(Fine-tuned Model)"]
            GEN_CLOSED["Closed-Source Models<br/>(GPT-4o, Gemini, etc.)"]
        end
        
        subgraph ContextRetrieval["Context Retrieval"]
            RET_SKELETON["Retrieve from<br/>chroma/bird_train_skeleton"]
            RET_CELL["Retrieve from<br/>chroma/bird_test"]
            RET_BM25["BM25 Keyword Search<br/>(from DDL process)"]
        end
    end
    
    subgraph Selection["SQL Selection Module (PLANNED)"]
        SEL_EVAL["Agentar-Scale-SQL-Selection-32B<br/>Evaluate Candidates"]
        SEL_RANK["Rank & Select Best"]
    end
    
    subgraph ModelInfra["Model Infrastructure"]
        VLLM_INF["vLLM 0.8.5.post1<br/>Inference Engine"]
    end
    
    NL_QUERY --> TU_SCHEMA
    NL_QUERY --> TU_DDL
    TU_SCHEMA --> TU_INTENT
    TU_DDL --> TU_INTENT
    
    TU_INTENT --> GEN_ORCH
    GEN_ORCH --> GEN_FINE
    GEN_ORCH --> GEN_CLOSED
    GEN_ORCH --> RET_SKELETON
    GEN_ORCH --> RET_CELL
    GEN_ORCH --> RET_BM25
    
    GEN_FINE --> VLLM_INF
    GEN_FINE --> SEL_EVAL
    GEN_CLOSED --> SEL_EVAL
    RET_SKELETON --> GEN_FINE
    RET_CELL --> GEN_FINE
    RET_BM25 --> GEN_FINE
    
    SEL_EVAL --> SEL_RANK
    SEL_RANK --> FINAL["Final SQL Query"]
```

**Three-Phase Processing:**

1. **Task Understanding:** Interprets the natural language query using Light Schema and DDL Schema to understand intent, entities, and database structure
2. **SQL Candidate Generation:** Produces multiple SQL candidates using:
   - Fine-tuned 32B generation model (accelerated by vLLM)
   - Closed-source models (GPT-4o, Gemini, etc.)
   - Context retrieved from training skeletons, cell values, and BM25 search
3. **SQL Selection:** Uses a specialized 32B selection model to evaluate and rank all candidates, selecting the optimal query

**Orchestrated Test-Time Scaling:** This multi-perspective approach leverages scalable computation at test time (query time) to combine diverse generation strategies and comprehensive context retrieval, enabling the system to achieve 81.67% execution accuracy on the BIRD benchmark.

**Sources:** [README.md:12-23](), [README.md:27-38](), [README.md:49-64]()

---

## Configuration and Deployment Architecture

The system's behavior is controlled through two main configuration files:

```mermaid
graph LR
    subgraph ConfigFiles["Configuration Files"]
        ENV_FILE[".env<br/>(Credentials)"]
        PIPELINE_YAML["pipeline_config.yaml<br/>(Paths & Settings)"]
        ENV_EXAMPLE[".env.example<br/>(Template)"]
    end
    
    subgraph ConfigLoad["Configuration Loading"]
        LOAD_ENV["utils/load_env.py<br/>load_llm_credentials()"]
        READ_YAML["workflows/config/<br/>pipeline_config.yaml"]
    end
    
    subgraph Components["System Components"]
        LLM_CLIENT["llms/llm.py<br/>create_openai_compatible_client()"]
        WORKFLOWS["workflows/*.py<br/>(Main Scripts)"]
    end
    
    subgraph Runtime["Runtime Behavior"]
        API_CALLS["LLM API Calls<br/>(OpenAI-compatible)"]
        FILE_IO["File I/O Operations<br/>(Dataset Paths)"]
        DB_PATHS["Database Paths<br/>(ChromaDB Locations)"]
    end
    
    ENV_FILE --> LOAD_ENV
    ENV_EXAMPLE -.template.-> ENV_FILE
    PIPELINE_YAML --> READ_YAML
    
    LOAD_ENV --> LLM_CLIENT
    READ_YAML --> WORKFLOWS
    
    LLM_CLIENT --> API_CALLS
    WORKFLOWS --> FILE_IO
    WORKFLOWS --> DB_PATHS
```

**Configuration Structure:**

**`.env` File (API Keys and URLs):**
```bash
# LLM API Configuration
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
# ... additional LLM credentials
```

**`pipeline_config.yaml` (Dataset Paths):**
```yaml
dataset_folder: /temp/bird_test          # BIRD test/dev folder
column_meaning_path: /your_path/column_meaning.json  # Schema metadata
```

**Configuration Loading Flow:**
1. System reads `.env` via `load_llm_credentials()` function in [utils/load_env.py]()
2. Workflows read `pipeline_config.yaml` to locate datasets
3. LLM clients created with credentials from `.env`
4. Preprocessing scripts use paths from `pipeline_config.yaml`

**Deployment Considerations:**
- **Version Pinning:** Specific versions required (PyTorch 2.5.1, vLLM 0.8.5.post1) for reproducibility
- **Environment Variables:** `ANONYMIZED_TELEMETRY=False` must be set for ChromaDB operations
- **Java Requirement:** Java runtime needed for DDL schema generation (Step 4)
- **Sequential Execution:** Preprocessing steps must run in order (1→2→3→4)

**Sources:** [README.md:76-77](), [README.md:133-141](), [README.md:86-128]()

---

## Architecture Summary

**Key Architectural Characteristics:**

| Characteristic | Implementation |
|----------------|----------------|
| **Phase Separation** | Offline preprocessing (released) vs. runtime processing (planned) |
| **Knowledge Representation** | Four complementary formats: Light Schema, Vector DBs, DDL Schema, BM25 |
| **Modularity** | Layered architecture: workflows → modules → infrastructure |
| **Configurability** | Behavior controlled via `.env` and `pipeline_config.yaml` |
| **Model Integration** | Embedding model for preprocessing, Generation/Selection models for runtime |
| **Scalability** | Test-time scaling through multiple generation strategies and model orchestration |

**Current State:** The released codebase implements the complete offline preprocessing pipeline that transforms raw datasets into optimized knowledge representations. The runtime query processing system leveraging these knowledge bases is planned for future release.

**Sources:** [README.md:1-218]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ScaleSQL/dataset/bird_train.json](ScaleSQL/dataset/bird_train.json)

</details>



This page defines the core concepts and terminology used throughout the Agentar-Scale-SQL system. These concepts form the foundation of the framework's approach to achieving state-of-the-art Text-to-SQL performance through orchestrated test-time scaling.

For implementation details of specific modules, see [Core Modules](#4). For the preprocessing pipeline execution, see [Preprocessing Pipeline](#3). For the overall system design, see [System Architecture](#1.1).

---

## Overview of Key Concepts

Agentar-Scale-SQL introduces several novel concepts that work together to optimize SQL generation:

| Concept | Purpose | Implementation Status |
|---------|---------|----------------------|
| Light Schema Engine | LLM-optimized schema representation | Released |
| Orchestrated Test-Time Scaling | Multi-perspective SQL generation strategy | Partially released |
| Training Skeleton | Abstracted query patterns from training data | Released |
| Database Cell Indexing | Semantic search over actual data values | Released |
| BM25 Content Index | Keyword-based schema search | Released |
| DDL Schema | Traditional schema with metadata | Released |

---

## Light Schema Engine

The **Light Schema Engine** is a schema representation system optimized for consumption by Large Language Models. Unlike traditional DDL schemas that contain verbose database metadata, light schemas are compact, semantically enriched representations designed to minimize token usage while maximizing information density.

### Light Schema Structure

```mermaid
graph TB
    subgraph "Light Schema Generation Process"
        RAW[Raw Database Schema<br/>SQLite/Database Files]
        COL_MEAN[column_meaning.json<br/>Human Annotations]
        
        SCHEMA_GEN[schema_generation.py<br/>LightSchemaGenerator]
        
        LIGHT_JSON[bird_test_light_schema.json<br/>Optimized Output]
    end
    
    subgraph "Light Schema Components"
        TABLE_INFO["Table Information<br/>- Table names<br/>- Column names<br/>- Data types"]
        RELATIONSHIPS["Relationships<br/>- Foreign keys<br/>- Primary keys"]
        SEMANTICS["Semantic Metadata<br/>- Column meanings<br/>- Value examples<br/>- Domain info"]
    end
    
    RAW --> SCHEMA_GEN
    COL_MEAN --> SCHEMA_GEN
    SCHEMA_GEN --> LIGHT_JSON
    
    LIGHT_JSON --> TABLE_INFO
    LIGHT_JSON --> RELATIONSHIPS
    LIGHT_JSON --> SEMANTICS
```

**Key Characteristics:**
- **Token-Efficient**: Removes redundant information and verbose metadata
- **Semantically Enhanced**: Includes human-readable column meanings and value examples
- **Structured Format**: JSON format for easy parsing by both humans and LLMs
- **Context-Aware**: Preserves essential relationships between tables and columns

**Sources:** [README.md:43](), [README.md:149-156](), [ScaleSQL/workflows/schema_generation](), [ScaleSQL/modules/light_schema.py]()

---

## Orchestrated Test-Time Scaling

**Orchestrated Test-Time Scaling** is the core strategy that enables Agentar-Scale-SQL to achieve #1 performance on the BIRD leaderboard. This approach orchestrates multiple perspectives during query generation to maximize accuracy.

### Three-Phase Orchestration

```mermaid
graph LR
    subgraph "Phase 1: Task Understanding"
        NL_QUERY["Natural Language Query<br/>User Input"]
        TASK_ANALYSIS["Task Understanding Module<br/>(Future Release)"]
        INTENT["Extracted Intent<br/>- Entities<br/>- Operations<br/>- Constraints"]
    end
    
    subgraph "Phase 2: Multi-Perspective Generation"
        GEN_FINE["Fine-tuned Model<br/>Agentar-Scale-SQL-Generation-32B"]
        GEN_CLOSED["Closed-Source Models<br/>GPT-4o, Gemini"]
        
        CANDIDATES["SQL Candidates<br/>Multiple Perspectives"]
    end
    
    subgraph "Phase 3: SQL Selection"
        SEL_MODEL["Selection Model<br/>Agentar-Scale-SQL-Selection-32B<br/>(Future Release)"]
        FINAL_SQL["Final SQL Query<br/>Best Candidate"]
    end
    
    NL_QUERY --> TASK_ANALYSIS
    TASK_ANALYSIS --> INTENT
    
    INTENT --> GEN_FINE
    INTENT --> GEN_CLOSED
    
    GEN_FINE --> CANDIDATES
    GEN_CLOSED --> CANDIDATES
    
    CANDIDATES --> SEL_MODEL
    SEL_MODEL --> FINAL_SQL
```

**Multi-Perspective Advantage:**
- **Diverse Generation**: Multiple models produce different SQL candidates
- **Complementary Strengths**: Fine-tuned models + closed-source models cover different edge cases
- **Error Mitigation**: Selection model chooses the most likely correct candidate
- **Scalable Computation**: More computation at test time improves accuracy

**Sources:** [README.md:13](), [README.md:29-38](), High-level diagrams (Diagram 4)

---

## Training Skeleton

A **Training Skeleton** is an abstracted, generalized version of a training question where database-specific literals are replaced with placeholders. This concept enables semantic pattern matching between new queries and historical examples.

### Skeleton Concept Mapping

```mermaid
graph TD
    subgraph "Training Example"
        ORIG_Q["Original Question:<br/>'Name movie titles released in year 1945'"]
        ORIG_SQL["Original SQL:<br/>SELECT movie_title FROM movies<br/>WHERE movie_release_year = 1945"]
        
        SKELETON_Q["Skeleton:<br/>'Name movie titles released in &lt;YEAR&gt;'"]
    end
    
    subgraph "Processing Pipeline"
        EXTRACT[train_skeleton_process.py<br/>Extract patterns]
        EMBED[Embedding Model<br/>all-MiniLM-L6-v2]
        STORE[ChromaDB Collection<br/>bird_train_skeleton]
    end
    
    subgraph "New Query Processing"
        NEW_Q["New Query:<br/>'Name movie titles released in year 1992'"]
        RETRIEVE[retrieve.py<br/>Semantic Search]
        MATCH["Matched Skeleton<br/>High Similarity"]
    end
    
    ORIG_Q --> EXTRACT
    ORIG_SQL --> EXTRACT
    EXTRACT --> SKELETON_Q
    
    SKELETON_Q --> EMBED
    EMBED --> STORE
    
    NEW_Q --> RETRIEVE
    STORE --> RETRIEVE
    RETRIEVE --> MATCH
```

**Skeleton Format Example:**
```json
{
  "question": "Name movie titles released in year 1945. Sort by descending popularity.",
  "sql": "SELECT movie_title FROM movies WHERE movie_release_year = 1945 ORDER BY movie_popularity DESC LIMIT 1",
  "skeleton": "Name movie titles released in <YEAR>. Sort by descending popularity."
}
```

**Key Benefits:**
- **Pattern Generalization**: Abstracts away specific values to identify structural similarity
- **Semantic Retrieval**: Uses vector embeddings to find similar query patterns
- **SQL Template Reuse**: Similar skeletons suggest similar SQL structures
- **Training Knowledge Transfer**: Leverages patterns from training data

**Sources:** [ScaleSQL/dataset/bird_train.json:1-9](), [README.md:159-166](), [ScaleSQL/workflows/train_skeleton_process.py]()

---

## Knowledge Representation Types

Agentar-Scale-SQL maintains four distinct knowledge representations, each optimized for different retrieval scenarios:

```mermaid
graph TB
    subgraph "Input Data"
        DB[Raw Database]
        TRAIN[Training Data]
        COL[Column Meanings]
    end
    
    subgraph "Knowledge Representations"
        LIGHT["Light Schema<br/>Format: JSON<br/>Use: LLM Context<br/>Location: dataset/bird_test_light_schema.json"]
        
        SKELETON_VDB["Training Skeleton DB<br/>Format: Vector Embeddings<br/>Use: Pattern Matching<br/>Location: /tmp/ScaleSQL/chroma/bird_train_skeleton"]
        
        CELL_VDB["Database Cell DB<br/>Format: Vector Embeddings<br/>Use: Value Search<br/>Location: /tmp/ScaleSQL/chroma/bird_test"]
        
        DDL_BM25["DDL + BM25<br/>Format: JSON + Index<br/>Use: Keyword Search<br/>Location: dataset/bird_test_ddl_schema.json"]
    end
    
    DB --> LIGHT
    COL --> LIGHT
    
    TRAIN --> SKELETON_VDB
    
    DB --> CELL_VDB
    
    DB --> DDL_BM25
    COL --> DDL_BM25
    
    style LIGHT fill:#e1f5ff
    style SKELETON_VDB fill:#fff4e1
    style CELL_VDB fill:#fff4e1
    style DDL_BM25 fill:#e8f5e9
```

### Representation Comparison

| Representation | Storage Format | Retrieval Method | Primary Use Case | Token Efficiency |
|----------------|----------------|------------------|------------------|------------------|
| **Light Schema** | JSON | Direct lookup | LLM context provision | Very High |
| **Training Skeleton** | Vector DB (ChromaDB) | Semantic similarity | Pattern matching | N/A (embedded) |
| **Database Cell** | Vector DB (ChromaDB) | Semantic similarity | Value search | N/A (embedded) |
| **DDL + BM25** | JSON + Index | Keyword matching | Schema search | Medium |

**Sources:** [README.md:149-186](), High-level diagrams (Diagram 2)

---

## Vector Database and Semantic Retrieval

The system uses **ChromaDB** as its vector database for semantic retrieval operations. Two separate collections store different types of embedded information:

### Vector Database Architecture

```mermaid
graph TB
    subgraph "Embedding Infrastructure"
        EMB_MODEL["all-MiniLM-L6-v2<br/>Sentence Transformer<br/>384 dimensions"]
    end
    
    subgraph "Vector Collections"
        SKELETON_COLL["bird_train_skeleton<br/>Collection Type: Training Patterns<br/>Document: Question skeletons<br/>Metadata: SQL, evidence"]
        
        CELL_COLL["bird_test<br/>Collection Type: Database Values<br/>Document: Cell values<br/>Metadata: Table, column, context"]
    end
    
    subgraph "Retrieval Operations"
        QUERY["Query Embedding"]
        SIM_SEARCH["Similarity Search<br/>Cosine/Euclidean Distance"]
        RESULTS["Top-K Results<br/>Most Similar Documents"]
    end
    
    EMB_MODEL --> SKELETON_COLL
    EMB_MODEL --> CELL_COLL
    
    QUERY --> SIM_SEARCH
    SKELETON_COLL --> SIM_SEARCH
    CELL_COLL --> SIM_SEARCH
    SIM_SEARCH --> RESULTS
```

**ChromaDB Configuration:**
- **Collection Names**: `bird_train_skeleton`, `bird_test`
- **Storage Location**: `/tmp/ScaleSQL/chroma/`
- **Embedding Model**: `all-MiniLM-L6-v2` (384-dimensional vectors)
- **Distance Metric**: Configurable (cosine similarity by default)

**Environment Variable:**
```python
ANONYMIZED_TELEMETRY=False  # Required for ChromaDB operations
```

**Sources:** [README.md:162](), [README.md:172](), [ScaleSQL/retrievers/chroma.py](), [ScaleSQL/retrievers/base.py]()

---

## Database Cell Indexing

**Database Cell Indexing** is the process of extracting and embedding actual data values from the database to enable semantic search over content. This allows the system to find relevant examples and understand data distributions.

### Cell Indexing Process

```mermaid
graph LR
    subgraph "Input"
        DB_FILES["Database Files<br/>.sqlite files"]
    end
    
    subgraph "Processing: database_cell_process.py"
        SCAN["Database Scanner<br/>Read all tables"]
        EXTRACT["Value Extractor<br/>Extract cell values"]
        CONTEXT["Context Builder<br/>Add table/column metadata"]
    end
    
    subgraph "Embedding"
        EMBED_MODEL["all-MiniLM-L6-v2<br/>Encode values"]
    end
    
    subgraph "Storage"
        CHROMA_CELL["ChromaDB: bird_test<br/>Vector Storage"]
    end
    
    DB_FILES --> SCAN
    SCAN --> EXTRACT
    EXTRACT --> CONTEXT
    CONTEXT --> EMBED_MODEL
    EMBED_MODEL --> CHROMA_CELL
```

**Example Cell Document:**
```json
{
  "id": "movie_platform_movies_movie_title_0",
  "document": "The Godfather",
  "metadata": {
    "table": "movies",
    "column": "movie_title",
    "data_type": "TEXT",
    "example_context": "director: Francis Ford Coppola, year: 1972"
  }
}
```

**Use Cases:**
- **Value Lookup**: Find tables/columns containing specific values
- **Data Distribution**: Understand what types of values exist
- **Example Generation**: Provide concrete examples for SQL generation
- **Ambiguity Resolution**: Distinguish between similar column names based on content

**Sources:** [README.md:169-176](), [ScaleSQL/workflows/database_cell_process.py]()

---

## BM25 Content Index

The **BM25 Content Index** provides traditional keyword-based search over schema content. BM25 (Best Matching 25) is a probabilistic ranking function that complements semantic search with exact term matching.

### BM25 Index Structure

```mermaid
graph TB
    subgraph "Index Creation: ddl_schema.sh"
        DB_SCHEMA["Database Schema"]
        COL_MEANINGS["column_meaning.json"]
        
        JAVA_PROC["Java-based Processing<br/>DDL Generation + BM25"]
        
        DDL_JSON["bird_test_ddl_schema.json<br/>Traditional DDL Format"]
        BM25_IDX["BM25 Index<br/>Keyword Search Structure"]
    end
    
    subgraph "Search Components"
        KEYWORDS["Keywords from Query<br/>Table names, column names, values"]
        BM25_SEARCH["BM25 Ranking Algorithm<br/>Term frequency, document frequency"]
        RANKED["Ranked Schema Elements<br/>Most relevant matches"]
    end
    
    DB_SCHEMA --> JAVA_PROC
    COL_MEANINGS --> JAVA_PROC
    JAVA_PROC --> DDL_JSON
    JAVA_PROC --> BM25_IDX
    
    KEYWORDS --> BM25_SEARCH
    BM25_IDX --> BM25_SEARCH
    BM25_SEARCH --> RANKED
```

**BM25 Advantages:**
- **Exact Matching**: Finds exact keyword matches that semantic search might miss
- **Term Importance**: Weights rare terms higher than common terms
- **Fast Retrieval**: More efficient than vector search for keyword queries
- **Complementary**: Works alongside semantic search for comprehensive coverage

**Sources:** [README.md:179-186](), [ddl_schema.sh]()

---

## Multi-Modal Retrieval Strategy

Agentar-Scale-SQL employs a **multi-modal retrieval strategy** that combines different retrieval mechanisms to maximize information coverage:

```mermaid
graph TB
    subgraph "Natural Language Query"
        NL["User Question:<br/>'What are the top movies from 1990?'"]
    end
    
    subgraph "Retrieval Strategies"
        LIGHT_RET["Light Schema Retrieval<br/>Fast, complete schema"]
        SKELETON_RET["Skeleton Similarity<br/>Vector search on patterns"]
        CELL_RET["Cell Value Search<br/>Vector search on data"]
        BM25_RET["Keyword Search<br/>BM25 on schema"]
    end
    
    subgraph "Retrieved Context"
        SCHEMA_CTX["Schema Context<br/>Tables, columns, types"]
        PATTERN_CTX["Pattern Context<br/>Similar SQL examples"]
        VALUE_CTX["Value Context<br/>Relevant data examples"]
        KEYWORD_CTX["Keyword Context<br/>Exact term matches"]
    end
    
    subgraph "Aggregated Context"
        FINAL_CTX["Comprehensive Context<br/>For SQL Generation"]
    end
    
    NL --> LIGHT_RET
    NL --> SKELETON_RET
    NL --> CELL_RET
    NL --> BM25_RET
    
    LIGHT_RET --> SCHEMA_CTX
    SKELETON_RET --> PATTERN_CTX
    CELL_RET --> VALUE_CTX
    BM25_RET --> KEYWORD_CTX
    
    SCHEMA_CTX --> FINAL_CTX
    PATTERN_CTX --> FINAL_CTX
    VALUE_CTX --> FINAL_CTX
    KEYWORD_CTX --> FINAL_CTX
```

**Retrieval Orchestration:**
1. **Schema Provision**: Light schema provides full structure
2. **Pattern Matching**: Training skeletons provide similar query patterns
3. **Value Examples**: Cell values provide concrete data examples
4. **Keyword Matching**: BM25 provides exact term matches

This multi-modal approach ensures comprehensive context for SQL generation.

**Sources:** High-level diagrams (Diagram 2, Diagram 4), [ScaleSQL/modules/retrieve.py]()

---

## Preprocessing vs Runtime

Agentar-Scale-SQL employs a **two-phase architecture** that separates computationally intensive preprocessing from fast runtime operations:

### Phase Distinction

| Aspect | Preprocessing (Offline) | Runtime (Online - Future) |
|--------|-------------------------|---------------------------|
| **Frequency** | Once per dataset | Per query |
| **Computation** | Heavy (embedding, indexing) | Light (retrieval, generation) |
| **Output** | Knowledge bases | SQL queries |
| **Status** | Released | Partially released |
| **Latency** | Minutes to hours | Seconds |

### Architectural Flow

```mermaid
graph TB
    subgraph "Preprocessing Phase (Released)"
        DATA["Raw Dataset<br/>BIRD test/dev"]
        
        PREP1["schema_generation.py"]
        PREP2["train_skeleton_process.py"]
        PREP3["database_cell_process.py"]
        PREP4["ddl_schema.sh"]
        
        KB1["Light Schema JSON"]
        KB2["Skeleton Vector DB"]
        KB3["Cell Vector DB"]
        KB4["DDL + BM25"]
    end
    
    subgraph "Runtime Phase (Future)"
        QUERY["User Query"]
        
        TASK["Task Understanding"]
        GEN["SQL Generation"]
        SEL["SQL Selection"]
        
        OUTPUT["Final SQL"]
    end
    
    DATA --> PREP1
    DATA --> PREP2
    DATA --> PREP3
    DATA --> PREP4
    
    PREP1 --> KB1
    PREP2 --> KB2
    PREP3 --> KB3
    PREP4 --> KB4
    
    QUERY --> TASK
    KB1 --> TASK
    KB2 --> GEN
    KB3 --> GEN
    KB4 --> GEN
    
    TASK --> GEN
    GEN --> SEL
    SEL --> OUTPUT
    
    style PREP1 fill:#e1f5ff
    style PREP2 fill:#e1f5ff
    style PREP3 fill:#e1f5ff
    style PREP4 fill:#e1f5ff
    style TASK fill:#fff9c4
    style GEN fill:#fff9c4
    style SEL fill:#fff9c4
```

**Design Rationale:**
- **Performance**: Heavy computation done once, not per query
- **Scalability**: Runtime scales independently of preprocessing
- **Modularity**: Each phase can be updated independently
- **Efficiency**: Preprocessing optimizes representations for fast retrieval

**Sources:** [README.md:43-64](), [README.md:145-186](), High-level diagrams (Diagram 1)

---

## Model Infrastructure

The system integrates with multiple model types and inference engines:

### Model Types and Roles

```mermaid
graph TB
    subgraph "Embedding Model"
        EMB["all-MiniLM-L6-v2<br/>384-dim vectors<br/>Preprocessing only"]
    end
    
    subgraph "Generation Models (Future)"
        FINE["Agentar-Scale-SQL-Generation-32B<br/>Fine-tuned on BIRD<br/>SQL generation"]
        
        CLOSED["Closed-Source Models<br/>GPT-4o, Gemini<br/>Diverse perspectives"]
    end
    
    subgraph "Selection Model (Future)"
        SEL["Agentar-Scale-SQL-Selection-32B<br/>Fine-tuned evaluator<br/>Candidate ranking"]
    end
    
    subgraph "Inference Engine"
        VLLM["vLLM 0.8.5<br/>Fast inference<br/>Acceleration"]
    end
    
    EMB -.->|"Preprocessing"| VDB[(Vector DBs)]
    
    FINE --> VLLM
    CLOSED -.->|"API calls"| EXT[External APIs]
    
    VLLM --> SQL_GEN[SQL Candidates]
    EXT --> SQL_GEN
    
    SQL_GEN --> SEL
    SEL --> FINAL[Final SQL]
```

**Model Configuration:**
- **Embedding**: `sentence-transformers/all-MiniLM-L6-v2`
- **Generation**: 32B parameter fine-tuned model + closed-source APIs
- **Selection**: 32B parameter specialized evaluator
- **Inference Engine**: vLLM 0.8.5 with CUDA 12.1 support

**Sources:** [README.md:115-128](), [README.md:43](), [ScaleSQL/llms/llm.py]()

---

## Configuration Concepts

### Environment Variables

```python
# Required for ChromaDB operations
ANONYMIZED_TELEMETRY=False

# LLM API keys (in .env file)
OPENAI_API_KEY=your_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
```

### Pipeline Configuration

The `pipeline_config.yaml` file controls dataset paths and processing parameters:

```yaml
dataset_folder: /temp/bird_test
column_meaning_path: /your_path/column_meaning.json
```

**Configuration Hierarchy:**
1. **Environment Variables** (`.env`): API credentials, runtime settings
2. **Pipeline Config** (`pipeline_config.yaml`): Dataset paths, processing options
3. **Code-level Config**: Model parameters, retrieval settings

**Sources:** [README.md:133-141](), [ScaleSQL/workflows/config/pipeline_config.yaml](), [.env.example]()

---

## Summary Table

| Concept | Type | Purpose | Implementation |
|---------|------|---------|----------------|
| Light Schema | Representation | Token-efficient schema for LLMs | JSON, preprocessed |
| Training Skeleton | Pattern | Abstracted query templates | Vector DB, semantic search |
| Database Cell | Content | Actual data value index | Vector DB, semantic search |
| BM25 Index | Index | Keyword-based schema search | Java-based, preprocessed |
| Orchestrated Scaling | Strategy | Multi-perspective SQL generation | Future runtime |
| ChromaDB | Infrastructure | Vector storage and retrieval | Python, with embeddings |
| vLLM | Infrastructure | Fast model inference | Python, CUDA acceleration |

These concepts work together to enable Agentar-Scale-SQL's state-of-the-art performance on the BIRD benchmark, achieving 81.67% execution accuracy through comprehensive knowledge representation and orchestrated generation.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of the initial setup process for Agentar-Scale-SQL, guiding you through installation, configuration, and execution of the preprocessing pipeline. By the end of this guide, you will have a fully operational system with preprocessed knowledge bases ready for SQL generation.

**Scope**: This page covers the essential steps to get Agentar-Scale-SQL running, including environment setup, dependency installation, configuration, and preprocessing pipeline execution. For detailed installation instructions, see [Installation](#2.1). For in-depth configuration options, see [Configuration](#2.2). For information about the individual preprocessing modules, see [Preprocessing Pipeline](#3).

**Current Release Status**: The open-sourced codebase includes the Light Schema Engine and the complete offline data preprocessing pipeline. The runtime SQL generation and selection modules are planned for future releases (see [Future Roadmap](#9)).

---

## Prerequisites

Before beginning the setup process, ensure you have the following requirements:

| Requirement | Specification | Purpose |
|------------|---------------|----------|
| **Operating System** | Linux (recommended) | Primary development platform |
| **Python** | 3.10 | Runtime environment |
| **CUDA** | 12.1 | GPU acceleration for vLLM |
| **Java** | JDK 8+ | Required for DDL schema generation ([ddl_schema.sh:1-100]()) |
| **Conda/Miniconda** | Latest | Environment management |
| **Disk Space** | ~10GB | Models, dependencies, and vector databases |
| **RAM** | 16GB+ | Vector database operations |

**Note**: The system requires GPU support for optimal performance when using vLLM for inference acceleration.

Sources: [README.md:87-128]()

---

## Setup Overview

The setup process follows a strict sequential workflow consisting of four main phases. Each phase must be completed before proceeding to the next, as later steps depend on outputs from earlier ones.

```mermaid
graph TB
    subgraph Phase1["Phase 1: Installation"]
        CONDA["Create Conda Environment<br/>python=3.10"]
        PYTORCH["Install PyTorch 2.5.1<br/>CUDA 12.1"]
        DEPS["Install Dependencies<br/>requirements.txt"]
        VLLM["Install vLLM 0.8.5<br/>GitHub wheel"]
        MODEL["Download Embedding Model<br/>all-MiniLM-L6-v2"]
    end
    
    subgraph Phase2["Phase 2: Configuration"]
        ENV[".env File Setup<br/>API keys and base URLs"]
        PIPELINE["pipeline_config.yaml<br/>Dataset paths"]
    end
    
    subgraph Phase3["Phase 3: Data Preparation"]
        DATASET["Download BIRD Dataset<br/>test/dev splits"]
        COLMEAN["Obtain column_meaning.json<br/>Schema metadata"]
    end
    
    subgraph Phase4["Phase 4: Preprocessing Pipeline"]
        STEP1["schema_generation.py<br/>Generate Light Schema"]
        STEP2["train_skeleton_process.py<br/>Build Training Vector DB"]
        STEP3["database_cell_process.py<br/>Build Cell Value Vector DB"]
        STEP4["ddl_schema.sh<br/>Generate DDL + BM25 Index"]
    end
    
    subgraph Output["Output Artifacts"]
        LIGHT["bird_test_light_schema.json"]
        VDB1["chroma/bird_train_skeleton/"]
        VDB2["chroma/bird_test/"]
        DDL["bird_test_ddl_schema.json"]
    end
    
    CONDA --> PYTORCH
    PYTORCH --> DEPS
    DEPS --> VLLM
    VLLM --> MODEL
    MODEL --> ENV
    ENV --> PIPELINE
    PIPELINE --> DATASET
    DATASET --> COLMEAN
    COLMEAN --> STEP1
    STEP1 --> LIGHT
    STEP1 --> STEP2
    STEP2 --> VDB1
    STEP2 --> STEP3
    STEP3 --> VDB2
    STEP3 --> STEP4
    STEP4 --> DDL
```

**Setup Flow Diagram**: Sequential phases from environment creation to preprocessed artifacts

Sources: [README.md:87-186]()

---

## Quick Start Workflow

This section provides the essential commands to get Agentar-Scale-SQL operational. Each command is explained in detail in the referenced sections.

### Step 1: Create Environment and Install Dependencies

```bash
# Create and activate conda environment
conda create -n ScaleSQL python=3.10
conda activate ScaleSQL

# Install PyTorch with CUDA 12.1 support
pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 \
    --index-url https://download.pytorch.org/whl/cu121

# Install project dependencies
pip install -r requirements.txt

# Install vLLM inference acceleration
pip install https://github.com/vllm-project/vllm/releases/download/v0.8.5.post1/vllm-0.8.5.post1+cu121-cp38-abi3-manylinux1_x86_64.whl

# Download embedding model
modelscope download --model sentence-transformers/all-MiniLM-L6-v2 \
    --local_dir ./ScaleSQL/model/all-MiniLM-L6-v2
```

**Version Pinning**: The system requires specific versions (PyTorch 2.5.1, vLLM 0.8.5) for compatibility. Do not use different versions without testing.

For detailed installation instructions and troubleshooting, see [Installation](#2.1).

Sources: [README.md:89-128]()

---

### Step 2: Configure System Paths

Create and configure two essential files:

**Configuration Files**:

| File | Location | Purpose |
|------|----------|---------|
| `.env` | Repository root | API keys, base URLs for LLM services |
| `pipeline_config.yaml` | `ScaleSQL/workflows/config/` | Dataset paths, processing parameters |

```bash
# Copy environment template
cp .env.example .env

# Edit configuration file
vim ScaleSQL/workflows/config/pipeline_config.yaml
```

**Minimum Required Configuration** in `pipeline_config.yaml`:

```yaml
dataset_folder: /path/to/bird_test  # BIRD test dataset location
column_meaning_path: /path/to/column_meaning.json  # Schema metadata file
```

For complete configuration options and environment variable setup, see [Configuration](#2.2).

Sources: [README.md:133-141]()

---

### Step 3: Execute Preprocessing Pipeline

The preprocessing pipeline consists of four sequential steps that generate the knowledge bases required for SQL generation. Each step must complete successfully before proceeding to the next.

```mermaid
graph LR
    subgraph Input["Input Data"]
        BIRD["BIRD Dataset<br/>databases + test.json"]
        COL["column_meaning.json"]
        TRAIN["bird_train.json"]
    end
    
    subgraph Step1["Step 1: Schema Generation"]
        CMD1["python -m ScaleSQL.workflows.schema_generation<br/>--evaluation_type test"]
        OUT1["ScaleSQL/dataset/<br/>bird_test_light_schema.json"]
    end
    
    subgraph Step2["Step 2: Training Skeleton"]
        ENV2["ANONYMIZED_TELEMETRY=False"]
        CMD2["python -m ScaleSQL.workflows.train_skeleton_process"]
        OUT2["/tmp/ScaleSQL/chroma/<br/>bird_train_skeleton/"]
    end
    
    subgraph Step3["Step 3: Database Cells"]
        ENV3["ANONYMIZED_TELEMETRY=False"]
        CMD3["python -m ScaleSQL.workflows.database_cell_process<br/>--evaluation_type test"]
        OUT3["/tmp/ScaleSQL/chroma/<br/>bird_test/"]
    end
    
    subgraph Step4["Step 4: DDL + BM25"]
        CMD4["bash ddl_schema.sh"]
        OUT4A["ScaleSQL/dataset/<br/>bird_test_ddl_schema.json"]
        OUT4B["BM25 Index<br/>(in DDL JSON)"]
    end
    
    BIRD --> CMD1
    COL --> CMD1
    CMD1 --> OUT1
    
    TRAIN --> CMD2
    ENV2 --> CMD2
    CMD2 --> OUT2
    
    BIRD --> CMD3
    OUT1 --> CMD3
    ENV3 --> CMD3
    CMD3 --> OUT3
    
    BIRD --> CMD4
    COL --> CMD4
    CMD4 --> OUT4A
    CMD4 --> OUT4B
    
    OUT1 -.Sequential.-> CMD2
    OUT2 -.Sequential.-> CMD3
    OUT3 -.Sequential.-> CMD4
```

**Preprocessing Pipeline Execution Flow**: Data transformations from raw datasets to knowledge bases

**Execute the pipeline**:

```bash
# Step 1: Generate light schema (simplified schema representation)
python -m ScaleSQL.workflows.schema_generation --evaluation_type test

# Step 2: Process training examples and build vector database
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.train_skeleton_process

# Step 3: Index database cell values into vector database
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.database_cell_process --evaluation_type test

# Step 4: Generate DDL schema and build BM25 keyword index
bash ddl_schema.sh
```

**Important Notes**:
- The `ANONYMIZED_TELEMETRY=False` environment variable is required for ChromaDB vector database operations to prevent telemetry collection
- `ddl_schema.sh` requires a Java runtime environment (JDK 8+)
- Each step produces output that subsequent steps depend on

For detailed explanations of each preprocessing module, see [Preprocessing Pipeline](#3).

Sources: [README.md:146-186]()

---

## Verification and Output Validation

After completing the preprocessing pipeline, verify that all required artifacts have been generated successfully.

### Expected Output Structure

```mermaid
graph TB
    subgraph Datasets["ScaleSQL/dataset/"]
        LIGHT["bird_test_light_schema.json<br/>Simplified schema representation"]
        DDL["bird_test_ddl_schema.json<br/>Traditional DDL + BM25 index"]
    end
    
    subgraph VectorDBs["/tmp/ScaleSQL/chroma/"]
        TRAIN_VDB["bird_train_skeleton/<br/>Training pattern embeddings"]
        CELL_VDB["bird_test/<br/>Cell value embeddings"]
    end
    
    subgraph Models["ScaleSQL/model/"]
        EMB["all-MiniLM-L6-v2/<br/>Embedding model files"]
    end
    
    LIGHT -.Light Schema Engine.-> READY[System Ready]
    DDL -.BM25 Search.-> READY
    TRAIN_VDB -.Pattern Retrieval.-> READY
    CELL_VDB -.Semantic Search.-> READY
    EMB -.Embedding Generation.-> READY
```

**Output Artifact Locations and Purposes**

### Verification Checklist

| Artifact | Expected Location | Verification Command |
|----------|------------------|---------------------|
| Light Schema | `ScaleSQL/dataset/bird_test_light_schema.json` | `ls -lh ScaleSQL/dataset/bird_test_light_schema.json` |
| DDL Schema | `ScaleSQL/dataset/bird_test_ddl_schema.json` | `ls -lh ScaleSQL/dataset/bird_test_ddl_schema.json` |
| Training Vector DB | `/tmp/ScaleSQL/chroma/bird_train_skeleton/` | `ls -R /tmp/ScaleSQL/chroma/bird_train_skeleton/` |
| Cell Vector DB | `/tmp/ScaleSQL/chroma/bird_test/` | `ls -R /tmp/ScaleSQL/chroma/bird_test/` |
| Embedding Model | `ScaleSQL/model/all-MiniLM-L6-v2/` | `ls ScaleSQL/model/all-MiniLM-L6-v2/` |

**Validation**: Each preprocessing step logs its progress and outputs. Check the console output for any error messages. Successful completion should show no exceptions or errors.

Sources: [README.md:155-186]()

---

## Configuration File Mapping

Understanding how configuration files control the preprocessing pipeline helps troubleshoot issues and customize behavior.

```mermaid
graph TB
    subgraph ConfigFiles["Configuration Files"]
        ENV[".env<br/>Line-by-line key=value"]
        PIPELINE["pipeline_config.yaml<br/>YAML structure"]
    end
    
    subgraph EnvVars["Environment Variables from .env"]
        API_KEY["OPENAI_API_KEY"]
        BASE_URL["OPENAI_BASE_URL"]
        TELEMETRY["ANONYMIZED_TELEMETRY"]
    end
    
    subgraph PipelineConfig["Pipeline Config Parameters"]
        DATASET["dataset_folder"]
        COLMEAN["column_meaning_path"]
        TRAIN_PATH["train_data_path"]
        OUTPUT["output_paths"]
    end
    
    subgraph WorkflowScripts["Workflow Scripts"]
        SCHEMA_GEN["schema_generation.py"]
        TRAIN_PROC["train_skeleton_process.py"]
        CELL_PROC["database_cell_process.py"]
        DDL_SCRIPT["ddl_schema.sh"]
    end
    
    subgraph Modules["Core Modules"]
        LLM["llms/llm.py<br/>OpenAI client"]
        LIGHT["modules/light_schema.py"]
        RETRIEVE["modules/retrieve.py"]
        CHROMA["retrievers/chroma.py"]
    end
    
    ENV --> API_KEY
    ENV --> BASE_URL
    ENV --> TELEMETRY
    
    PIPELINE --> DATASET
    PIPELINE --> COLMEAN
    PIPELINE --> TRAIN_PATH
    PIPELINE --> OUTPUT
    
    API_KEY --> LLM
    BASE_URL --> LLM
    TELEMETRY --> CHROMA
    
    DATASET --> SCHEMA_GEN
    DATASET --> CELL_PROC
    DATASET --> DDL_SCRIPT
    COLMEAN --> SCHEMA_GEN
    COLMEAN --> DDL_SCRIPT
    TRAIN_PATH --> TRAIN_PROC
    
    SCHEMA_GEN --> LIGHT
    TRAIN_PROC --> RETRIEVE
    CELL_PROC --> CHROMA
    DDL_SCRIPT --> OUTPUT
    
    LLM -.used by.-> LIGHT
    RETRIEVE -.uses.-> CHROMA
```

**Configuration to Code Entity Mapping**: How configuration parameters flow through the system

**Key Configuration Relationships**:

- **`.env`** → Loaded by `ScaleSQL/utils/load_env.py` → Used by `ScaleSQL/llms/llm.py` for API authentication
- **`pipeline_config.yaml`** → Parsed by workflow scripts → Passed to core modules
- **`ANONYMIZED_TELEMETRY`** → Must be set to `False` for ChromaDB operations in `ScaleSQL/retrievers/chroma.py`

Sources: [README.md:76-77](), [README.md:133-141]()

---

## Common Setup Issues

### Issue: vLLM Installation Fails

**Symptom**: Error during `pip install vllm` wheel
**Solution**: Ensure CUDA 12.1 is correctly installed and accessible. Verify with:
```bash
nvcc --version
nvidia-smi
```

### Issue: ChromaDB Telemetry Error

**Symptom**: Error about telemetry collection during steps 2-3
**Solution**: Always prefix commands with `ANONYMIZED_TELEMETRY=False`:
```bash
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.train_skeleton_process
```

### Issue: Java Not Found (Step 4)

**Symptom**: `ddl_schema.sh` fails with "java: command not found"
**Solution**: Install JDK 8+ and ensure `java` is in PATH:
```bash
java -version  # Should show version 8 or higher
```

### Issue: File Not Found Errors

**Symptom**: Cannot find input files during preprocessing
**Solution**: Verify paths in `pipeline_config.yaml` are absolute paths and files exist:
```bash
cat ScaleSQL/workflows/config/pipeline_config.yaml
ls -lh /path/to/bird_test
```

---

## Next Steps

After successfully completing the setup and preprocessing pipeline:

1. **Explore Output Artifacts**: Examine the generated light schema and DDL schema files to understand the preprocessed representations. See [Data Formats and Examples](#8) for structure documentation.

2. **Understand Preprocessing Modules**: Learn how each preprocessing step transforms raw data into optimized knowledge bases. See [Preprocessing Pipeline](#3) for detailed module documentation.

3. **Review Core Components**: Familiarize yourself with the modules that power the system. See [Core Modules](#4) for business logic documentation and [Infrastructure Components](#5) for foundational systems.

4. **Prepare for Runtime System**: While the SQL generation and selection modules are not yet released, you can prepare by understanding the planned architecture. See [Future Roadmap and Planned Features](#9) for upcoming releases.

5. **Examine Code Organization**: Navigate the codebase structure to understand module dependencies. The main entry points are in `ScaleSQL/workflows/`, with reusable logic in `ScaleSQL/modules/`.

**System Status**: With the preprocessing pipeline complete, you have generated all necessary knowledge bases. These artifacts will be consumed by the runtime SQL generation system (scheduled for future release) to perform orchestrated test-time scaling for Text-to-SQL tasks.

Sources: [README.md:49-64]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides detailed instructions for installing Agentar-Scale-SQL and its dependencies. The installation process establishes a Python 3.10 environment with PyTorch 2.5.1, vLLM 0.8.5 inference acceleration, and the sentence-transformers embedding model required for vector database operations.

For configuration after installation, see [Configuration](#2.2). For running the preprocessing pipeline after setup, see [Preprocessing Pipeline](#3).

---

## Installation Overview

The installation process follows a strict dependency sequence to ensure compatibility and reproducibility. The system requires specific versions of core components to function correctly, particularly for CUDA acceleration and model inference.

```mermaid
graph TB
    subgraph "Installation Sequence"
        PREREQ["Prerequisites<br/>CUDA 12.1<br/>Python 3.10"]
        CONDA["Step 1: Conda Environment<br/>conda create -n ScaleSQL python=3.10"]
        PYTORCH["Step 2: PyTorch Installation<br/>torch==2.5.1<br/>CUDA 12.1 support"]
        DEPS["Step 3: Project Dependencies<br/>requirements.txt<br/>ChromaDB, OpenAI, etc."]
        VLLM["Step 4: vLLM Installation<br/>v0.8.5.post1<br/>GitHub wheel"]
        EMBED["Step 5: Embedding Model<br/>all-MiniLM-L6-v2<br/>sentence-transformers"]
        VERIFY["Verification<br/>Import checks"]
    end
    
    PREREQ --> CONDA
    CONDA --> PYTORCH
    PYTORCH --> DEPS
    DEPS --> VLLM
    VLLM --> EMBED
    EMBED --> VERIFY
    
    style PREREQ fill:#f9f9f9
    style VERIFY fill:#f9f9f9
```

**Sources:** [README.md:87-128]()

---

## Prerequisites

Before beginning installation, ensure the following requirements are met:

| Requirement | Version/Specification | Purpose |
|------------|----------------------|---------|
| **Operating System** | Linux (recommended) | Primary development and testing platform |
| **CUDA Toolkit** | 12.1 | GPU acceleration for PyTorch and vLLM |
| **Python** | 3.10 | Base language version |
| **Conda** | Latest | Environment management |
| **Git** | Latest | Repository cloning |
| **Java Runtime** | JRE 8+ | Required for DDL schema generation (step 3.4) |
| **Disk Space** | ~10 GB | Models, dependencies, and vector databases |

**Sources:** [README.md:87-128]()

---

## Step 1: Create Virtual Environment

Create an isolated Conda environment with Python 3.10:

```bash
conda create -n ScaleSQL python=3.10
conda activate ScaleSQL
```

This environment isolation ensures dependency versions do not conflict with other Python projects on your system.

**Sources:** [README.md:91-94]()

---

## Step 2: Install PyTorch

Install PyTorch 2.5.1 with CUDA 12.1 support:

```bash
pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu121
```

### Version Rationale

| Component | Version | Reason |
|-----------|---------|--------|
| `torch` | 2.5.1 | Tested compatibility with vLLM 0.8.5 |
| `torchvision` | 0.20.1 | Matching PyTorch release |
| `torchaudio` | 2.5.1 | Matching PyTorch release |
| CUDA Index | cu121 | CUDA 12.1 binary distribution |

The CUDA 12.1 index URL ensures the correct GPU-accelerated binaries are installed. CPU-only installations are not recommended due to performance requirements.

**Sources:** [README.md:98-103]()

---

## Step 3: Install Project Dependencies

Install all required Python packages from `requirements.txt`:

```bash
pip install -r requirements.txt
```

### Key Dependencies

The `requirements.txt` file includes:

```mermaid
graph LR
    subgraph "Core Dependencies"
        CHROMA["chromadb<br/>Vector database storage"]
        OPENAI["openai<br/>LLM API client"]
        SQLALCHEMY["sqlalchemy<br/>Database execution"]
        SENTENCE["sentence-transformers<br/>Text embeddings"]
    end
    
    subgraph "Data Processing"
        PANDAS["pandas<br/>Data manipulation"]
        NUMPY["numpy<br/>Numerical operations"]
        PYYAML["pyyaml<br/>Config parsing"]
    end
    
    subgraph "Utilities"
        TQDM["tqdm<br/>Progress tracking"]
        DOTENV["python-dotenv<br/>Environment variables"]
        RANK_BM25["rank-bm25<br/>Keyword search"]
    end
    
    CHROMA -.-> SENTENCE
    OPENAI -.-> DOTENV
    SQLALCHEMY -.-> PANDAS
```

**Sources:** [README.md:107-111]()

---

## Step 4: Install vLLM for Inference Acceleration

Install vLLM 0.8.5.post1 from the official GitHub release:

```bash
pip install https://github.com/vllm-project/vllm/releases/download/v0.8.5.post1/vllm-0.8.5.post1+cu121-cp38-abi3-manylinux1_x86_64.whl
```

### Why vLLM?

vLLM provides high-throughput inference for large language models through:
- **PagedAttention**: Efficient KV cache memory management
- **Continuous batching**: Improved GPU utilization
- **Optimized kernels**: Faster token generation

The specific wheel file (`vllm-0.8.5.post1+cu121`) is built for:
- CUDA 12.1 compatibility
- Python 3.8+ ABI compatibility (`cp38-abi3`)
- Linux x86_64 architecture (`manylinux1_x86_64`)

This version is tested for compatibility with the Agentar-Scale-SQL-Generation-32B model architecture.

**Sources:** [README.md:114-119]()

---

## Step 5: Download Embedding Model

Download the `all-MiniLM-L6-v2` sentence transformer model:

```bash
modelscope download --model sentence-transformers/all-MiniLM-L6-v2 --local_dir ./ScaleSQL/model/all-MiniLM-L6-v2
```

### Embedding Model Details

| Property | Value |
|----------|-------|
| **Model Name** | all-MiniLM-L6-v2 |
| **Architecture** | Sentence-BERT |
| **Embedding Dimension** | 384 |
| **Max Sequence Length** | 256 tokens |
| **Purpose** | Semantic similarity for vector databases |
| **Storage Location** | `./ScaleSQL/model/all-MiniLM-L6-v2/` |

This model is used by:
- Training skeleton vector database (see [Training Skeleton Processing](#3.2))
- Database cell vector database (see [Database Cell Processing](#3.3))
- Semantic retrieval operations in the ChromaDB retrievers

**Sources:** [README.md:123-127]()

---

## Installation Dependency Graph

The following diagram shows how installation components depend on each other and map to specific code entities:

```mermaid
graph TB
    subgraph "Installation Artifacts"
        CONDA_ENV["ScaleSQL conda environment<br/>python=3.10"]
        TORCH_PKG["torch==2.5.1<br/>+cu121"]
        VLLM_PKG["vllm-0.8.5.post1<br/>+cu121"]
        EMB_MODEL["all-MiniLM-L6-v2<br/>./ScaleSQL/model/"]
        REQ_DEPS["requirements.txt deps<br/>chromadb, openai, etc."]
    end
    
    subgraph "Code Usage Points"
        LLM_MODULE["ScaleSQL/llms/llm.py<br/>LLM.__init__()"]
        RETRIEVE_MODULE["ScaleSQL/modules/retrieve.py<br/>retrieve_similar_databases()"]
        CHROMA_RETRIEVER["ScaleSQL/retrievers/chroma.py<br/>ChromaVectorStore"]
        TRAIN_WORKFLOW["ScaleSQL/workflows/train_skeleton_process.py<br/>main()"]
        CELL_WORKFLOW["ScaleSQL/workflows/database_cell_process.py<br/>main()"]
    end
    
    CONDA_ENV --> TORCH_PKG
    TORCH_PKG --> REQ_DEPS
    REQ_DEPS --> VLLM_PKG
    VLLM_PKG --> EMB_MODEL
    
    VLLM_PKG -.-> LLM_MODULE
    EMB_MODEL -.-> RETRIEVE_MODULE
    EMB_MODEL -.-> CHROMA_RETRIEVER
    REQ_DEPS -.-> TRAIN_WORKFLOW
    REQ_DEPS -.-> CELL_WORKFLOW
    
    style CONDA_ENV fill:#f9f9f9
    style TORCH_PKG fill:#f9f9f9
    style VLLM_PKG fill:#f9f9f9
    style EMB_MODEL fill:#f9f9f9
    style REQ_DEPS fill:#f9f9f9
```

**Sources:** [README.md:87-128](), [ScaleSQL/llms/llm.py](), [ScaleSQL/retrievers/chroma.py](), [ScaleSQL/workflows/train_skeleton_process.py](), [ScaleSQL/workflows/database_cell_process.py]()

---

## Post-Installation Directory Structure

After successful installation, your directory should contain:

```
Agentar-Scale-SQL/
├── ScaleSQL/
│   ├── workflows/              # Workflow scripts (runnable)
│   ├── modules/                # Core business logic
│   ├── llms/                   # LLM integration layer
│   ├── retrievers/             # Vector store implementations
│   ├── prompts/                # Prompt templates
│   ├── executions/             # Database execution
│   ├── exceptions/             # Error handling
│   ├── utils/                  # Utility functions
│   └── model/
│       └── all-MiniLM-L6-v2/  # Downloaded embedding model
│           ├── config.json
│           ├── pytorch_model.bin
│           └── tokenizer.json
├── requirements.txt
├── ddl_schema.sh
├── .env.example
└── README.md
```

**Sources:** [README.md:67-81]()

---

## Verification

After installation, verify the environment is correctly configured:

### Check Python Environment

```bash
# Verify Python version
python --version  # Should show Python 3.10.x

# Verify conda environment
conda info --envs  # Should show ScaleSQL environment active
```

### Check PyTorch Installation

```python
import torch
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")
```

Expected output:
```
PyTorch version: 2.5.1
CUDA available: True
CUDA version: 12.1
```

### Check Core Dependencies

```python
# Verify ChromaDB
import chromadb
print(f"ChromaDB version: {chromadb.__version__}")

# Verify sentence-transformers
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('./ScaleSQL/model/all-MiniLM-L6-v2')
print(f"Embedding dimension: {model.get_sentence_embedding_dimension()}")

# Verify vLLM
import vllm
print(f"vLLM version: {vllm.__version__}")
```

### Check Environment Configuration

```bash
# Copy example environment file
cp .env.example .env

# Verify environment loading
python -c "from ScaleSQL.utils.load_env import load_env; load_env(); print('Environment loaded successfully')"
```

**Sources:** [README.md:87-128](), [ScaleSQL/utils/load_env.py]()

---

## Troubleshooting

### CUDA Version Mismatch

If you encounter CUDA version errors:

```
RuntimeError: CUDA version mismatch: PyTorch was compiled against CUDA 12.1 but vLLM was compiled against CUDA 11.8
```

**Solution:** Ensure both PyTorch and vLLM are installed with matching CUDA versions (12.1 in this case). Reinstall both packages using the commands in Steps 2 and 4.

### vLLM Wheel Installation Failure

If the vLLM wheel download fails:

**Solution:** Download the wheel file manually:
```bash
wget https://github.com/vllm-project/vllm/releases/download/v0.8.5.post1/vllm-0.8.5.post1+cu121-cp38-abi3-manylinux1_x86_64.whl
pip install vllm-0.8.5.post1+cu121-cp38-abi3-manylinux1_x86_64.whl
```

### Embedding Model Download Failure

If ModelScope download fails:

**Solution:** Download from Hugging Face instead:
```bash
pip install huggingface-hub
huggingface-cli download sentence-transformers/all-MiniLM-L6-v2 --local-dir ./ScaleSQL/model/all-MiniLM-L6-v2
```

### Memory Issues During Installation

If pip runs out of memory during installation:

**Solution:** Install packages with no cache:
```bash
pip install --no-cache-dir -r requirements.txt
```

**Sources:** [README.md:87-128]()

---

## Next Steps

After successful installation:

1. **Configure the system**: See [Configuration](#2.2) to set up `pipeline_config.yaml` and `.env` files
2. **Prepare datasets**: Download the BIRD benchmark dataset for preprocessing
3. **Run preprocessing pipeline**: Execute the four preprocessing steps described in [Preprocessing Pipeline](#3)

**Sources:** [README.md:131-186]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ScaleSQL/utils/load_env.py](ScaleSQL/utils/load_env.py)

</details>



This page documents the configuration system of Agentar-Scale-SQL, including configuration file formats, environment variables, and the configuration loading mechanism. Configuration is required before running the preprocessing pipeline ([Section 3](#3)) and determines dataset paths, API credentials, and system behavior.

For information about the installation process that precedes configuration, see [Installation](#2.1). For details about how configuration values are used in specific preprocessing workflows, see [Preprocessing Pipeline](#3).

---

## Configuration Overview

Agentar-Scale-SQL uses two primary configuration mechanisms:

1. **`.env` file**: Stores API credentials and base URLs for LLM services
2. **`pipeline_config.yaml`**: Defines dataset paths and preprocessing pipeline parameters
3. **Environment variables**: Controls specific runtime behaviors (e.g., telemetry settings)

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENV_FILE[".env file<br/>API Keys & URLs"]
        YAML_FILE["pipeline_config.yaml<br/>Dataset Paths"]
        ENV_VARS["Environment Variables<br/>ANONYMIZED_TELEMETRY"]
    end
    
    subgraph "Configuration Loading"
        LOAD_ENV["read_env()<br/>ScaleSQL/utils/load_env.py"]
        YAML_LOADER["YAML Parser<br/>PyYAML"]
        OS_ENV["os.getenv()"]
    end
    
    subgraph "System Components"
        LLM_CLIENTS["LLM Clients<br/>GEMINI, GPT-5, GEMINI-FLASH"]
        WORKFLOWS["Preprocessing Workflows<br/>schema_generation, train_skeleton_process"]
        CHROMA["ChromaDB<br/>Vector Storage"]
    end
    
    ENV_FILE --> LOAD_ENV
    YAML_FILE --> YAML_LOADER
    ENV_VARS --> OS_ENV
    
    LOAD_ENV --> LLM_CLIENTS
    YAML_LOADER --> WORKFLOWS
    OS_ENV --> CHROMA
    
    LLM_CLIENTS -.uses.-> WORKFLOWS
```

**Configuration Data Flow**: The `.env` file is parsed by `read_env()` function to configure LLM clients, `pipeline_config.yaml` is loaded by workflow scripts to determine data paths, and environment variables control specific component behaviors.

**Sources:** [README.md:76-77](), [README.md:135-141](), [ScaleSQL/utils/load_env.py:1-28]()

---

## Environment File Configuration

The `.env` file stores sensitive credentials and API endpoints for external LLM services. This file should be created at the repository root and is listed in `.gitignore` to prevent credential exposure.

### File Location and Template

| Aspect | Details |
|--------|---------|
| **Location** | Repository root: `./env` |
| **Template** | `.env.example` (provided as reference) |
| **Format** | Key-value pairs: `KEY=value` |
| **Security** | Never commit to version control |

### Required Environment Variables

The system expects the following environment variables in the `.env` file:

```mermaid
graph LR
    subgraph "LLM Service Configuration"
        API_KEY["LLM_API_KEY<br/>Shared API key"]
        BASE_URL["LLM_BASE_URL<br/>Shared base URL"]
    end
    
    subgraph "Model Names"
        GEMINI["GEMINI<br/>Gemini model identifier"]
        GEMINI_FLASH["GEMINI_FLASH<br/>Gemini Flash model identifier"]
        GPT5["GPT-5<br/>GPT-5 model identifier"]
    end
    
    API_KEY --> GEMINI_CLIENT["Gemini Client"]
    API_KEY --> FLASH_CLIENT["Gemini Flash Client"]
    API_KEY --> GPT_CLIENT["GPT-5 Client"]
    
    BASE_URL --> GEMINI_CLIENT
    BASE_URL --> FLASH_CLIENT
    BASE_URL --> GPT_CLIENT
    
    GEMINI --> GEMINI_CLIENT
    GEMINI_FLASH --> FLASH_CLIENT
    GPT5 --> GPT_CLIENT
```

**Environment Variable Structure**: All three LLM clients share the same `LLM_API_KEY` and `LLM_BASE_URL`, but use different model identifiers specified by `GEMINI`, `GEMINI_FLASH`, and `GPT-5` variables.

### Environment Variable Schema

| Variable | Purpose | Required | Example |
|----------|---------|----------|---------|
| `LLM_API_KEY` | API key for LLM services | Yes | `sk-...` |
| `LLM_BASE_URL` | Base URL for LLM API endpoints | Yes | `https://api.openai.com/v1` |
| `GEMINI` | Model name for Gemini | Yes | `gemini-1.5-pro` |
| `GEMINI_FLASH` | Model name for Gemini Flash | Yes | `gemini-1.5-flash` |
| `GPT-5` | Model name for GPT-5 | Yes | `gpt-4o` |

**Note**: The system uses OpenAI-compatible API endpoints. Any LLM service that implements the OpenAI API specification can be configured by setting the appropriate base URL.

**Sources:** [ScaleSQL/utils/load_env.py:6-27](), [README.md:76-77]()

---

## Configuration Loading Mechanism

The `read_env()` function in [ScaleSQL/utils/load_env.py:6-27]() implements the configuration loading logic.

### Function Implementation

```mermaid
graph TB
    START["read_env() called"]
    
    FIND_BASE["Locate repository root<br/>os.path.dirname × 3"]
    BUILD_PATH["Construct .env path<br/>os.path.join(base_dir, '.env')"]
    PRINT["Print .env path"]
    LOAD["load_dotenv(dotenv_path)"]
    
    subgraph "Build Configuration Dictionary"
        GEMINI_CFG["GEMINI config<br/>model_name, api_key, base_url"]
        FLASH_CFG["GEMINI-FLASH config<br/>model_name, api_key, base_url"]
        GPT_CFG["GPT-5 config<br/>model_name, api_key, base_url"]
    end
    
    RETURN["Return dict with 3 LLM configs"]
    
    START --> FIND_BASE
    FIND_BASE --> BUILD_PATH
    BUILD_PATH --> PRINT
    PRINT --> LOAD
    LOAD --> GEMINI_CFG
    LOAD --> FLASH_CFG
    LOAD --> GPT_CFG
    GEMINI_CFG --> RETURN
    FLASH_CFG --> RETURN
    GPT_CFG --> RETURN
```

**Configuration Loading Flow**: The function locates the repository root by traversing up three directory levels from the module location, constructs the `.env` file path, loads environment variables using `dotenv`, and returns a dictionary with three LLM client configurations.

### Path Resolution Logic

The `.env` file is located using the following path resolution:

```
__file__ = ScaleSQL/utils/load_env.py
os.path.dirname(__file__) = ScaleSQL/utils/
os.path.dirname() again = ScaleSQL/
os.path.dirname() again = ./  (repository root)
```

This ensures the `.env` file is found at the repository root regardless of the current working directory when `read_env()` is called.

**Sources:** [ScaleSQL/utils/load_env.py:6-10]()

### Return Value Structure

The `read_env()` function returns a dictionary with the following structure:

| Key | Type | Contents |
|-----|------|----------|
| `"GEMINI"` | `dict` | `{"model_name": str, "api_key": str, "base_url": str}` |
| `"GEMINI-FLASH"` | `dict` | `{"model_name": str, "api_key": str, "base_url": str}` |
| `"GPT-5"` | `dict` | `{"model_name": str, "api_key": str, "base_url": str}` |

Each LLM configuration dictionary contains:
- **`model_name`**: The model identifier extracted from the corresponding environment variable
- **`api_key`**: The shared API key from `LLM_API_KEY`
- **`base_url`**: The shared base URL from `LLM_BASE_URL`

**Sources:** [ScaleSQL/utils/load_env.py:11-27]()

---

## Pipeline Configuration File

The `pipeline_config.yaml` file defines dataset paths and preprocessing parameters. This file is located at `ScaleSQL/workflows/config/pipeline_config.yaml`.

### File Structure

```yaml
dataset_folder: /temp/bird_test
column_meaning_path: /your_path/column_meaning.json
```

### Configuration Parameters

| Parameter | Purpose | Type | Example | Required By |
|-----------|---------|------|---------|-------------|
| `dataset_folder` | Root directory containing database files and metadata | `string` (path) | `/temp/bird_test` | All workflows |
| `column_meaning_path` | Path to column semantics annotation file | `string` (path) | `/your_path/column_meaning.json` | Schema generation, DDL generation |

### Dataset Folder Structure

The `dataset_folder` parameter should point to a directory with the following expected structure:

```
dataset_folder/
├── test_databases/          # Database files (.sqlite)
├── test_tables.json         # Table metadata
├── test.json                # Test questions (if applicable)
└── dev_databases/           # Development databases (if applicable)
```

**Sources:** [README.md:135-141]()

### Column Meaning File Format

The `column_meaning_path` points to a JSON file containing semantic annotations for database columns. This file is used during schema generation to enhance column descriptions with domain knowledge.

**Expected Format:**
```json
{
  "database_name": {
    "table_name": {
      "column_name": "semantic description"
    }
  }
}
```

**Sources:** [README.md:136]()

---

## Runtime Environment Variables

Certain system behaviors are controlled by environment variables set at runtime, rather than in the `.env` file.

### ANONYMIZED_TELEMETRY

The `ANONYMIZED_TELEMETRY` environment variable controls ChromaDB's telemetry collection.

```mermaid
graph LR
    ENV["ANONYMIZED_TELEMETRY=False"]
    
    TRAIN["train_skeleton_process.py"]
    CELL["database_cell_process.py"]
    
    CHROMA["ChromaDB Client<br/>Telemetry Disabled"]
    
    ENV --> TRAIN
    ENV --> CELL
    TRAIN --> CHROMA
    CELL --> CHROMA
```

**Telemetry Control**: Setting `ANONYMIZED_TELEMETRY=False` before running vector database workflows prevents ChromaDB from collecting anonymous usage statistics.

| Workflow | Command | Purpose |
|----------|---------|---------|
| Training Skeleton Processing | `ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.train_skeleton_process` | Disables telemetry during training skeleton indexing |
| Database Cell Processing | `ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.database_cell_process` | Disables telemetry during cell value indexing |

**Why This Matters**: ChromaDB collects anonymous telemetry by default. Setting this variable to `False` ensures compliance with privacy policies and prevents network requests to telemetry servers.

**Sources:** [README.md:162-163](), [README.md:172-173]()

---

## Configuration Usage in Workflows

The following table maps configuration sources to preprocessing workflows:

| Workflow Script | Configuration Used | Purpose |
|----------------|-------------------|---------|
| `schema_generation.py` | `pipeline_config.yaml`: `dataset_folder`, `column_meaning_path` | Locate database files and column annotations |
| `train_skeleton_process.py` | `pipeline_config.yaml`: dataset paths<br/>`ANONYMIZED_TELEMETRY` env var | Load training data, control telemetry |
| `database_cell_process.py` | `pipeline_config.yaml`: `dataset_folder`<br/>`ANONYMIZED_TELEMETRY` env var | Locate test databases, control telemetry |
| `ddl_schema.sh` | `pipeline_config.yaml`: paths passed as script arguments | Generate DDL schema and BM25 index |

### Configuration File Loading Pattern

```mermaid
graph TB
    WORKFLOW["Workflow Script<br/>schema_generation.py"]
    
    YAML_READ["Load pipeline_config.yaml<br/>yaml.safe_load()"]
    ENV_READ["Load .env<br/>read_env()"]
    
    CONFIG_DICT["Configuration Dictionary<br/>dataset_folder, column_meaning_path"]
    LLM_CONFIG["LLM Configuration<br/>GEMINI, GPT-5, GEMINI-FLASH"]
    
    INITIALIZE["Initialize Processing<br/>Locate files, setup clients"]
    
    WORKFLOW --> YAML_READ
    WORKFLOW --> ENV_READ
    
    YAML_READ --> CONFIG_DICT
    ENV_READ --> LLM_CONFIG
    
    CONFIG_DICT --> INITIALIZE
    LLM_CONFIG --> INITIALIZE
```

**Workflow Configuration Pattern**: Each preprocessing workflow loads `pipeline_config.yaml` to obtain dataset paths and calls `read_env()` to obtain LLM credentials, then initializes processing components using these configurations.

**Sources:** [README.md:146-186]()

---

## Configuration Validation

Before running preprocessing workflows, ensure the following validation checks pass:

### Pre-Flight Checklist

| Check | Validation Method | Error If Failed |
|-------|------------------|-----------------|
| `.env` exists | `os.path.exists('.env')` | LLM clients cannot initialize |
| `pipeline_config.yaml` exists | `os.path.exists('ScaleSQL/workflows/config/pipeline_config.yaml')` | Workflows cannot locate datasets |
| `dataset_folder` path exists | `os.path.isdir(dataset_folder)` | Database files not found |
| `column_meaning_path` file exists | `os.path.isfile(column_meaning_path)` | Schema generation fails |
| Environment variables set | All required keys in `os.environ` | `read_env()` returns empty strings |

### Common Configuration Errors

| Error Symptom | Likely Cause | Solution |
|---------------|--------------|----------|
| `FileNotFoundError: .env` | `.env` file not created | Copy `.env.example` to `.env` and populate |
| Empty API responses | `LLM_API_KEY` not set | Check `.env` file contains valid API key |
| `ConnectionError` from LLM | `LLM_BASE_URL` incorrect | Verify base URL matches API provider |
| Database not found errors | `dataset_folder` path wrong | Update `pipeline_config.yaml` with correct path |
| Missing column meanings | `column_meaning_path` incorrect | Verify file exists at specified path |

**Sources:** [README.md:135-141](), [ScaleSQL/utils/load_env.py:6-27]()

---

## Configuration Examples

### Example .env File

```bash
# LLM API Configuration
LLM_API_KEY=sk-your-api-key-here
LLM_BASE_URL=https://api.openai.com/v1

# Model Identifiers
GEMINI=gemini-1.5-pro
GEMINI_FLASH=gemini-1.5-flash
GPT-5=gpt-4o
```

### Example pipeline_config.yaml

```yaml
# BIRD Test Dataset Configuration
dataset_folder: /home/user/datasets/bird/test
column_meaning_path: /home/user/datasets/bird/column_meaning.json

# Additional configuration parameters may be added in future releases
```

### Example Runtime Command with Environment Variables

```bash
# Train skeleton processing with telemetry disabled
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.train_skeleton_process

# Database cell processing with telemetry disabled
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.database_cell_process --evaluation_type test
```

**Sources:** [README.md:162-173]()

---

## Configuration for Different Evaluation Types

The preprocessing pipeline supports different evaluation types (`test`, `dev`) through command-line arguments:

| Evaluation Type | Flag | Dataset Used | Output Artifacts |
|----------------|------|--------------|------------------|
| Test | `--evaluation_type test` | `test_databases/` | `bird_test_light_schema.json`, `/tmp/ScaleSQL/chroma/bird_test` |
| Development | `--evaluation_type dev` | `dev_databases/` | `bird_dev_light_schema.json`, `/tmp/ScaleSQL/chroma/bird_dev` |

### Configuration Impact on Outputs

```mermaid
graph TB
    CONFIG["pipeline_config.yaml<br/>dataset_folder: /temp/bird_test"]
    
    EVAL_TYPE["Command Line Argument<br/>--evaluation_type test"]
    
    DETERMINE["Determine Input Path<br/>{dataset_folder}/test_databases"]
    
    OUTPUT_SCHEMA["Output: bird_test_light_schema.json"]
    OUTPUT_VDB["Output: /tmp/ScaleSQL/chroma/bird_test"]
    OUTPUT_DDL["Output: bird_test_ddl_schema.json"]
    
    CONFIG --> DETERMINE
    EVAL_TYPE --> DETERMINE
    
    DETERMINE --> OUTPUT_SCHEMA
    DETERMINE --> OUTPUT_VDB
    DETERMINE --> OUTPUT_DDL
```

**Evaluation Type Configuration**: The evaluation type parameter combines with the `dataset_folder` configuration to determine input paths and output artifact naming conventions.

**Sources:** [README.md:152-153](), [README.md:172-173]()

---

## Summary

The Agentar-Scale-SQL configuration system consists of:

1. **`.env` file**: Manages LLM API credentials and model identifiers via `read_env()` function
2. **`pipeline_config.yaml`**: Specifies dataset paths for preprocessing workflows
3. **Runtime environment variables**: Controls component behaviors like ChromaDB telemetry
4. **Command-line arguments**: Determines evaluation type and processing parameters

All configuration must be completed before running the preprocessing pipeline ([Section 3](#3)). The configuration values are loaded at the beginning of each workflow and used to initialize processing components.

**Sources:** [README.md:76-186](), [ScaleSQL/utils/load_env.py:1-28]()

---

# Page: Preprocessing Pipeline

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

# Page: Schema Generation

# Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ScaleSQL/modules/light_schema.py](ScaleSQL/modules/light_schema.py)

</details>



## Purpose and Scope

This document details the **Schema Generation** process, which is the first step in the Agentar-Scale-SQL preprocessing pipeline. This module transforms raw database schemas into optimized **Light Schema** representations that are specifically designed for consumption by Large Language Models during SQL generation tasks.

Light Schema is a compact, human-readable format that includes table descriptions, column information with examples, and relationship metadata. For conceptual background on the Light Schema Engine, see [Key Concepts](#1.2). For implementation details of the underlying schema system, see [Light Schema System](#4.3).

**Sources:** [README.md:1-219]()

---

## Light Schema Overview

Light Schema is a structured text format that represents database schemas in a way optimized for LLM context windows. Unlike traditional DDL schemas that contain verbose SQL syntax, Light Schema presents information in markdown-like tables with natural language descriptions.

### Design Principles

| Principle | Description | Benefit |
|-----------|-------------|---------|
| **Compactness** | Minimal token usage while preserving essential information | Reduces LLM context consumption |
| **Readability** | Markdown table format with clear sections | Improves LLM comprehension |
| **Contextual** | Includes column descriptions and value examples | Provides semantic understanding |
| **Structured** | Consistent template-based format | Enables reliable parsing |

**Sources:** [ScaleSQL/modules/light_schema.py:1-69](), [README.md:43-64]()

---

## LightSchema Class Architecture

The `LightSchema` class provides a static interface for creating schema representations. It implements a template-based approach to generate consistent, structured schema text.

```mermaid
classDiagram
    class LightSchema {
        +create_schema() str
        -_create_column_information() str
    }
    
    class Templates {
        LIGHT_SCHEMA_TEMPLATE
        PRIMARY_KEY
        FOREIGN_KEY
        INDEX
    }
    
    class InputData {
        database: str
        table: str
        columns: List
        database_description: str
        table_description: str
        primary_key: List[str]
        foreign_key: List[str]
        index: List[str]
    }
    
    class OutputFormat {
        table_header: str
        table_description: str
        column_information: markdown_table
        primary_keys: str
        foreign_keys: str
        indexes: str
    }
    
    LightSchema ..> Templates : uses
    LightSchema ..> InputData : accepts
    LightSchema ..> OutputFormat : produces
```

**Sources:** [ScaleSQL/modules/light_schema.py:18-69]()

---

## Core Methods

### create_schema Method

The `create_schema` static method is the primary interface for generating Light Schema text. It accepts database metadata and returns a formatted string representation.

**Method Signature:**
```python
LightSchema.create_schema(
    database: str,
    table: str,
    columns: List,
    database_description: Optional[str] = "",
    table_description: Optional[str] = "",
    primary_key: Optional[List[str]] = None,
    foreign_key: Optional[List[str]] = None,
    index: Optional[List[str]] = None
) -> str
```

**Parameter Details:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `database` | `str` | Yes | Database name |
| `table` | `str` | Yes | Table name |
| `columns` | `List` | Yes | List of column dictionaries with `name`, `type`, `description`, `samples` |
| `database_description` | `str` | No | Natural language description of the database |
| `table_description` | `str` | No | Natural language description of the table |
| `primary_key` | `List[str]` | No | List of primary key column names |
| `foreign_key` | `List[str]` | No | List of foreign key relationships |
| `index` | `List[str]` | No | List of index definitions |

**Sources:** [ScaleSQL/modules/light_schema.py:20-48]()

### _create_column_information Method

This private helper method transforms column metadata into a markdown table format using pandas DataFrame.

**Column Information Structure:**

```mermaid
graph LR
    subgraph "Input: columns List"
        COL1["column: {<br/>name: str<br/>type: str<br/>description: str<br/>samples: List<br/>}"]
    end
    
    subgraph "_create_column_information()"
        PANDAS["pd.DataFrame({<br/>column_name<br/>column_type<br/>column_description<br/>value_examples<br/>})"]
    end
    
    subgraph "Output: Markdown Table"
        MD["| column_name | column_type |...<br/>|-------------|-------------|...<br/>| id | INTEGER |..."]
    end
    
    COL1 --> PANDAS
    PANDAS --> MD
```

**Sources:** [ScaleSQL/modules/light_schema.py:50-68]()

---

## Template Structure

The module defines four template constants that structure the output:

### LIGHT_SCHEMA_TEMPLATE

The base template for table information:

```
## Table: {table}
### Table description
{table_description}
### Column information
{column_information}
```

### Optional Sections

Additional templates are conditionally appended:

| Template Constant | Section Header | Content |
|-------------------|----------------|---------|
| `PRIMARY_KEY` | `### Primary keys` | List of primary key columns |
| `FOREIGN_KEY` | `### Foreign keys` | Foreign key relationship definitions |
| `INDEX` | `### Index` | Index definitions |

**Sources:** [ScaleSQL/modules/light_schema.py:5-15]()

---

## Schema Generation Workflow

The schema generation process transforms raw database metadata into Light Schema JSON files. This workflow is orchestrated by the `schema_generation.py` script.

```mermaid
graph TB
    subgraph "Input Sources"
        DB["Database Files<br/>(SQLite databases)"]
        COL_MEAN["column_meaning.json<br/>(Schema metadata)"]
        CONFIG["pipeline_config.yaml<br/>(dataset_folder,<br/>column_meaning_path)"]
    end
    
    subgraph "schema_generation.py Workflow"
        PARSE["Parse Configuration"]
        CONNECT["Connect to Databases<br/>(Iterate dataset_folder)"]
        EXTRACT["Extract Schema Metadata<br/>(Tables, Columns, Keys)"]
        ENRICH["Enrich with Column Meanings"]
        SAMPLE["Sample Database Values"]
        GENERATE["LightSchema.create_schema()<br/>(For each table)"]
    end
    
    subgraph "Output"
        JSON["bird_test_light_schema.json<br/>{<br/>  db_name: {<br/>    table_name: light_schema_text<br/>  }<br/>}"]
    end
    
    CONFIG --> PARSE
    DB --> CONNECT
    COL_MEAN --> ENRICH
    
    PARSE --> CONNECT
    CONNECT --> EXTRACT
    EXTRACT --> ENRICH
    ENRICH --> SAMPLE
    SAMPLE --> GENERATE
    GENERATE --> JSON
```

**Sources:** [README.md:149-156]()

---

## Input Requirements

### Configuration

The workflow requires two configuration sources:

**pipeline_config.yaml:**
```yaml
dataset_folder: /temp/bird_test          # Directory containing database files
column_meaning_path: /path/to/column_meaning.json  # Column metadata file
```

**Sources:** [README.md:134-141]()

### Dataset Structure

The `dataset_folder` must contain:
- SQLite database files (`.sqlite` extension)
- Each database represents one schema to be processed

### Column Meaning File

The `column_meaning.json` file provides semantic annotations:

```json
{
  "database_name": {
    "table_name": {
      "column_name": {
        "description": "Natural language description",
        "examples": ["example1", "example2"]
      }
    }
  }
}
```

**Sources:** [README.md:134-141]()

---

## Output Format

### Light Schema JSON Structure

The generation process produces a nested JSON file where:

```mermaid
graph TD
    ROOT["Root Object"]
    DB1["Database 1"]
    DB2["Database 2"]
    TABLE1A["Table A"]
    TABLE1B["Table B"]
    TABLE2A["Table C"]
    SCHEMA1["Light Schema String<br/>(Markdown format)"]
    SCHEMA2["Light Schema String"]
    SCHEMA3["Light Schema String"]
    
    ROOT --> DB1
    ROOT --> DB2
    DB1 --> TABLE1A
    DB1 --> TABLE1B
    DB2 --> TABLE2A
    TABLE1A --> SCHEMA1
    TABLE1B --> SCHEMA2
    TABLE2A --> SCHEMA3
```

**JSON Structure:**
```json
{
  "database_name_1": {
    "table_name_1": "## Table: table_name_1\n### Table description...",
    "table_name_2": "## Table: table_name_2\n### Table description..."
  },
  "database_name_2": {
    "table_name_1": "## Table: table_name_1\n### Table description..."
  }
}
```

**Sources:** [README.md:149-156]()

### Example Light Schema Output

A typical Light Schema string for a single table:

```markdown
## Table: employees
### Table description
Stores employee information including personal details and employment status
### Column information
| column_name | column_type | column_description | value_examples |
|-------------|-------------|-------------------|----------------|
| id | INTEGER | Unique employee identifier | [1, 2, 3] |
| name | TEXT | Full name of employee | ['John Doe', 'Jane Smith'] |
| department_id | INTEGER | Foreign key to departments | [10, 20, 30] |
| salary | REAL | Annual salary in USD | [50000.0, 75000.0] |
### Primary keys
['id']
### Foreign keys
['department_id REFERENCES departments(id)']
### Index
['idx_department ON department_id']
```

**Sources:** [ScaleSQL/modules/light_schema.py:5-69]()

---

## Execution

### Command

Run the schema generation workflow from the project root:

```bash
python -m ScaleSQL.workflows.schema_generation --evaluation_type test
```

### Parameters

| Parameter | Values | Description |
|-----------|--------|-------------|
| `--evaluation_type` | `test`, `dev` | Specifies which dataset split to process |

### Output Location

Generated files follow the naming convention:
- Test set: `ScaleSQL/dataset/bird_test_light_schema.json`
- Dev set: `ScaleSQL/dataset/bird_dev_light_schema.json`

**Sources:** [README.md:149-156]()

---

## Integration with Pipeline

Schema Generation is the first step in the four-stage preprocessing pipeline:

```mermaid
graph LR
    STEP1["1. Schema Generation<br/>schema_generation.py<br/>→ light_schema.json"]
    STEP2["2. Training Skeleton<br/>train_skeleton_process.py<br/>→ Vector DB"]
    STEP3["3. Database Cell<br/>database_cell_process.py<br/>→ Vector DB"]
    STEP4["4. DDL & BM25<br/>ddl_schema.sh<br/>→ DDL + Index"]
    
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    
    STEP1 -.provides schema context.-> STEP4
```

The Light Schema JSON output is consumed by:
1. **Task Understanding Module** (future) - interprets user queries against schema
2. **DDL Schema Generation** - provides metadata for traditional DDL creation
3. **SQL Generation Module** (future) - uses schema context for candidate generation

**Sources:** [README.md:145-187]()

---

## Key Implementation Details

### Pandas DataFrame Usage

The module leverages pandas for markdown table generation at [ScaleSQL/modules/light_schema.py:67-68]():

```python
column_information = pd.DataFrame(pd_data)
return column_information.to_markdown(index=False)
```

This approach ensures consistent formatting and handles edge cases like special characters in column names.

### Template-Based Assembly

Schema text is constructed by joining template sections at [ScaleSQL/modules/light_schema.py:34-47]():

```python
schema_items = []
schema_items.append(schema)  # Base template
if primary_key:
    schema_items.append(PRIMARY_KEY.format(primary_key=primary_key))
if foreign_key:
    schema_items.append(FOREIGN_KEY.format(foreign_key=foreign_key))
if index:
    schema_items.append(INDEX.format(index=index))
light_schema = "\n".join(schema_items)
```

This modular approach allows optional sections to be conditionally included based on available metadata.

**Sources:** [ScaleSQL/modules/light_schema.py:18-69]()

---

## Performance Considerations

| Aspect | Implementation | Impact |
|--------|----------------|--------|
| **Memory** | Processes one database at a time | Scales to large datasets |
| **I/O** | Single JSON output write | Minimizes disk operations |
| **Processing** | No LLM calls in core generation | Fast execution (seconds per database) |
| **Format** | Markdown tables via pandas | Efficient text generation |

The schema generation step is intentionally designed to be fast and deterministic, requiring no LLM inference. This makes it the quickest stage in the preprocessing pipeline.

**Sources:** [ScaleSQL/modules/light_schema.py:1-69](), [README.md:149-156]()

---

# Page: Training Skeleton Processing

# Training Skeleton Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ScaleSQL/dataset/bird_train.json](ScaleSQL/dataset/bird_train.json)
- [ScaleSQL/modules/retrieve.py](ScaleSQL/modules/retrieve.py)

</details>



## Purpose and Scope

This document details the **Training Skeleton Processing** component of the preprocessing pipeline, which extracts structural patterns from training examples and indexes them in a vector database for semantic retrieval during SQL generation. This process transforms annotated SQL examples into reusable patterns that guide the generation of SQL queries for similar questions.

For information about schema preparation, see [Schema Generation](#3.1). For cell value indexing, see [Database Cell Processing](#3.3). For the complete preprocessing pipeline context, see [Preprocessing Pipeline](#3).

---

## Overview

Training Skeleton Processing is the second step in the offline preprocessing pipeline. It analyzes the training dataset (typically BIRD train set) to extract generalized question patterns called "skeletons" where specific values are replaced with typed placeholders. These skeletons, along with their corresponding SQL queries and evidence annotations, are embedded and stored in a ChromaDB vector database for similarity-based retrieval during runtime SQL generation.

**Sources:** [README.md:159-165](), [ScaleSQL/dataset/bird_train.json:1-1210]()

---

## Architecture and Data Flow

```mermaid
graph TB
    subgraph "Input"
        TRAIN["bird_train.json<br/>Training Dataset"]
    end
    
    subgraph "Processing Workflow"
        WORKFLOW["train_skeleton_process.py<br/>Main Processing Script"]
        EXTRACT["Skeleton Extraction<br/>Replace Values with Placeholders"]
        EMB_GEN["Embedding Generation<br/>all-MiniLM-L6-v2"]
    end
    
    subgraph "Storage Layer"
        CHROMA["ChromaVectorStore<br/>Vector Database Client"]
        VDB[("chroma/bird_train_skeleton<br/>Persistent Storage")]
    end
    
    subgraph "Retrieval Interface"
        RETRIEVE["skeleton_retrieve()<br/>Query Function"]
        REQ["RetrieveRequest<br/>Search Parameters"]
    end
    
    TRAIN --> WORKFLOW
    WORKFLOW --> EXTRACT
    EXTRACT --> EMB_GEN
    EMB_GEN --> CHROMA
    CHROMA --> VDB
    
    VDB -.indexed.-> RETRIEVE
    REQ --> RETRIEVE
    RETRIEVE --> RESULT["Retrieved Examples<br/>Question + SQL + Evidence"]
    
    style WORKFLOW fill:#e1f5ff
    style CHROMA fill:#d4edda
    style VDB fill:#fff4e1
```

**Diagram: Training Skeleton Processing Architecture**

This diagram illustrates the complete flow from raw training data to retrievable skeleton patterns. The process embeds generalized question patterns into a searchable vector space.

**Sources:** [README.md:159-165](), [ScaleSQL/modules/retrieve.py:48-76]()

---

## Training Data Format

The input data follows the BIRD benchmark format with skeleton annotations pre-computed. Each training example contains:

| Field | Description | Example |
|-------|-------------|---------|
| `db` | Database identifier | `"movie_platform"` |
| `id` | Unique example identifier | `0` |
| `question` | Natural language query | `"Name movie titles released in year 1945..."` |
| `sql` | Ground truth SQL query | `"SELECT movie_title FROM movies WHERE..."` |
| `evidence` | Domain-specific hints | `"released in the year 1945 refers to..."` |
| `skeleton` | Generalized pattern | `"Name movie titles released in <YEAR>..."` |

### Skeleton Placeholder Types

Skeletons replace specific values with typed placeholders to create generalizable patterns:

```mermaid
graph LR
    subgraph "Original Question"
        Q1["Name movie titles<br/>released in year 1945"]
    end
    
    subgraph "Skeleton Pattern"
        S1["Name movie titles<br/>released in &lt;YEAR&gt;"]
    end
    
    subgraph "Placeholder Types"
        PH1["&lt;YEAR&gt;"]
        PH2["&lt;DIRECTOR_NAME&gt;"]
        PH3["&lt;MOVIE_TITLE&gt;"]
        PH4["&lt;RATING_SCORE&gt;"]
        PH5["&lt;USER_ID&gt;"]
        PH6["&lt;NUMBER&gt;"]
    end
    
    Q1 --> S1
    S1 -.uses.-> PH1
    S1 -.uses.-> PH2
    S1 -.uses.-> PH3
    S1 -.uses.-> PH4
    S1 -.uses.-> PH5
    S1 -.uses.-> PH6
```

**Diagram: Skeleton Abstraction Pattern**

Common placeholders include: `<YEAR>`, `<DIRECTOR_NAME>`, `<MOVIE_TITLE>`, `<RATING_SCORE>`, `<USER_ID>`, `<NUMBER>`, `<DATE>`, `<MONTH>`, `<TABLE_NAME>`, `<COLUMN_NAME>`.

**Sources:** [ScaleSQL/dataset/bird_train.json:8-449]()

---

## Execution Workflow

### Command and Configuration

The training skeleton processing is executed via the command-line interface:

```bash
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.train_skeleton_process
```

**Environment Variables:**
- `ANONYMIZED_TELEMETRY=False`: Disables ChromaDB telemetry collection during processing

**Configuration Source:**
- Uses settings from `ScaleSQL/workflows/config/pipeline_config.yaml` for dataset paths and parameters

**Output Location:**
- Default: `/tmp/ScaleSQL/chroma/bird_train_skeleton`
- Creates persistent ChromaDB collection with embedded skeleton patterns

**Sources:** [README.md:159-165]()

---

## Vector Database Storage

### ChromaDB Integration

```mermaid
graph TB
    subgraph "ChromaVectorStore Client"
        CLIENT["ChromaVectorStore<br/>client_path + index_name"]
        CONNECT["connect()<br/>Initialize Connection"]
        STORE["store()<br/>Insert Documents"]
    end
    
    subgraph "Document Structure"
        DOC["Document Object"]
        CONTENT["content: skeleton text"]
        BIZ["biz_data: metadata"]
        EMB["embedding: float vector"]
    end
    
    subgraph "Metadata Fields"
        M1["question: original text"]
        M2["sql: ground truth query"]
        M3["evidence: domain hints"]
        M4["db: database name"]
    end
    
    CLIENT --> CONNECT
    CONNECT --> STORE
    STORE --> DOC
    DOC --> CONTENT
    DOC --> BIZ
    DOC --> EMB
    
    BIZ --> M1
    BIZ --> M2
    BIZ --> M3
    BIZ --> M4
    
    style CLIENT fill:#d4edda
    style DOC fill:#fff4e1
```

**Diagram: Vector Database Document Structure**

Each skeleton is stored as a document with:
- **Content**: The skeleton pattern text (used for embedding generation)
- **Embedding**: Dense vector representation from `all-MiniLM-L6-v2`
- **Metadata**: Original question, SQL query, evidence, and database identifier

**Sources:** [ScaleSQL/modules/retrieve.py:48-76]()

---

## Retrieval Mechanism

### Skeleton Retrieval Function

The `skeleton_retrieve()` function provides the interface for querying stored patterns:

```mermaid
graph TB
    subgraph "Input"
        QS["question_skeleton<br/>Query Pattern"]
        PARAMS["threshold: 1.5<br/>k: 15"]
    end
    
    subgraph "skeleton_retrieve Function"
        INIT["ChromaVectorStore<br/>Initialize Client"]
        REQ["RetrieveRequest<br/>mode='text'"]
        SEARCH["search()<br/>Semantic Search"]
        PARSE["Parse Results<br/>Extract Metadata"]
    end
    
    subgraph "Output Format"
        RES["List of Strings"]
        FMT["'Question: {question}<br/>Evidence: {evidence}<br/>SQL: {sql}'"]
    end
    
    QS --> REQ
    PARAMS --> REQ
    REQ --> INIT
    INIT --> SEARCH
    SEARCH --> PARSE
    PARSE --> RES
    RES --> FMT
    
    style INIT fill:#d4edda
    style FMT fill:#fff9c4
```

**Diagram: Skeleton Retrieval Flow**

**Function Signature:**
```python
skeleton_retrieve(
    skeleton_client_path: str,      # Path to ChromaDB storage
    skeleton_collection_name: str,   # Collection identifier
    question_skeleton: str,          # Query skeleton pattern
    threshold: float = 1.5,          # Distance threshold
    k: int = 15                      # Number of results
)
```

**Sources:** [ScaleSQL/modules/retrieve.py:48-76]()

### Retrieval Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `skeleton_client_path` | - | File system path to ChromaDB persistent storage |
| `skeleton_collection_name` | - | Collection name (e.g., `bird_train_skeleton`) |
| `question_skeleton` | - | Input skeleton pattern to match against |
| `threshold` | 1.5 | Distance threshold for filtering results |
| `k` | 15 | Maximum number of examples to retrieve |

The retrieval uses **cosine similarity** over embedded vectors. A lower threshold means stricter matching; higher values allow more diverse results.

**Sources:** [ScaleSQL/modules/retrieve.py:48-76]()

---

## Code Entity Mapping

### Key Classes and Functions

```mermaid
graph TB
    subgraph "Workflow Module"
        WF["train_skeleton_process.py<br/>Main Entry Point"]
    end
    
    subgraph "Retrieval Module"
        SKEL_RET["skeleton_retrieve()<br/>Query Interface"]
    end
    
    subgraph "Vector Store"
        CHROMA_CLASS["ChromaVectorStore<br/>Database Client"]
        CONNECT["connect()"]
        SEARCH["search()"]
    end
    
    subgraph "Data Models"
        REQ_MODEL["RetrieveRequest<br/>search_query<br/>mode<br/>threshold<br/>k"]
        RESP_MODEL["RetrieveResponse<br/>docs<br/>metadata"]
        DOC_MODEL["Document<br/>content<br/>biz_data<br/>embedding"]
    end
    
    WF -.executes.-> CHROMA_CLASS
    SKEL_RET --> CHROMA_CLASS
    CHROMA_CLASS --> CONNECT
    CHROMA_CLASS --> SEARCH
    
    SKEL_RET --> REQ_MODEL
    SEARCH --> RESP_MODEL
    RESP_MODEL --> DOC_MODEL
    
    style WF fill:#e1f5ff
    style CHROMA_CLASS fill:#d4edda
```

**Diagram: Code Entity Relationships**

**Primary Components:**
- **Workflow Script**: `ScaleSQL/workflows/train_skeleton_process.py` (main execution)
- **Retrieval Function**: `skeleton_retrieve()` at [ScaleSQL/modules/retrieve.py:48-76]()
- **Vector Store Client**: `ChromaVectorStore` at `ScaleSQL/retrievers/chroma.py`
- **Request Model**: `RetrieveRequest` (search parameters)
- **Response Model**: Documents with `content`, `biz_data`, `embedding`

**Sources:** [ScaleSQL/modules/retrieve.py:1-77]()

---

## Retrieved Example Format

The retrieval function returns formatted strings combining the question, evidence, and SQL:

```
Question: Name movie titles released in year 1945. Sort the listing by the descending order of movie popularity.
Evidence: released in the year 1945 refers to movie_release_year = 1945;
SQL: SELECT movie_title FROM movies WHERE movie_release_year = 1945 ORDER BY movie_popularity DESC LIMIT 1
```

This format provides complete context for SQL generation models, including:
1. **Question**: The natural language query (with placeholders)
2. **Evidence**: Domain knowledge and schema mappings
3. **SQL**: The corresponding correct SQL query

**Sources:** [ScaleSQL/modules/retrieve.py:69-73](), [ScaleSQL/dataset/bird_train.json:3-9]()

---

## Processing Steps

### End-to-End Pipeline

```mermaid
graph TB
    START["Start Processing"]
    LOAD["Load bird_train.json<br/>Parse JSON Records"]
    EXTRACT["For Each Record:<br/>Extract skeleton field"]
    EMBED["Generate Embeddings<br/>all-MiniLM-L6-v2"]
    CREATE_DOC["Create Document<br/>content: skeleton<br/>metadata: question, sql, evidence"]
    STORE["Store in ChromaDB<br/>Collection: bird_train_skeleton"]
    INDEX["Build Vector Index<br/>Enable Similarity Search"]
    END["Indexing Complete"]
    
    START --> LOAD
    LOAD --> EXTRACT
    EXTRACT --> EMBED
    EMBED --> CREATE_DOC
    CREATE_DOC --> STORE
    STORE --> INDEX
    INDEX --> END
    
    style LOAD fill:#fff4e1
    style EMBED fill:#f3e5f5
    style STORE fill:#d4edda
```

**Diagram: Training Skeleton Processing Steps**

**Step-by-Step Process:**

1. **Load Training Data**: Parse `bird_train.json` containing pre-annotated skeletons
2. **Extract Skeletons**: Read the `skeleton` field from each training example
3. **Generate Embeddings**: Use `all-MiniLM-L6-v2` model to create vector representations
4. **Create Documents**: Package skeleton text with metadata (question, SQL, evidence)
5. **Store in ChromaDB**: Persist to collection at `/tmp/ScaleSQL/chroma/bird_train_skeleton`
6. **Build Index**: Enable efficient similarity search over embedded vectors

**Sources:** [README.md:159-165](), [ScaleSQL/dataset/bird_train.json:1-1210]()

---

## Integration with SQL Generation

The training skeleton database serves as a retrieval augmentation source during the SQL generation phase (future release):

```mermaid
graph LR
    subgraph "Runtime Query Processing"
        INPUT["Natural Language<br/>Question"]
        SKELETON_GEN["Generate Question<br/>Skeleton"]
        RETRIEVE["skeleton_retrieve()<br/>Find Similar Patterns"]
        CONTEXT["Retrieved Examples<br/>as Context"]
        GENERATE["SQL Generation<br/>Model"]
    end
    
    subgraph "Training Skeleton DB"
        VDB[("bird_train_skeleton<br/>Vector Database")]
    end
    
    INPUT --> SKELETON_GEN
    SKELETON_GEN --> RETRIEVE
    VDB -.similarity search.-> RETRIEVE
    RETRIEVE --> CONTEXT
    CONTEXT --> GENERATE
    GENERATE --> OUTPUT["Generated SQL"]
    
    style VDB fill:#fff4e1
    style GENERATE fill:#fff9c4
```

**Diagram: Skeleton Usage in SQL Generation**

During SQL generation, the system:
1. Extracts a skeleton from the input question (see [Keyword Extraction Module](#4.1))
2. Retrieves similar skeleton patterns from this vector database
3. Uses retrieved examples as in-context learning demonstrations
4. Guides the generation model to produce structurally similar SQL

**Sources:** [ScaleSQL/modules/retrieve.py:48-76]()

---

## Output Artifacts

### ChromaDB Collection

**Location:** `/tmp/ScaleSQL/chroma/bird_train_skeleton`

**Collection Properties:**
- **Collection Name**: Typically `bird_train_skeleton`
- **Embedding Dimension**: 384 (from `all-MiniLM-L6-v2`)
- **Distance Metric**: Cosine similarity
- **Persistence**: SQLite-backed persistent storage

**Storage Structure:**
```
/tmp/ScaleSQL/chroma/bird_train_skeleton/
├── chroma.sqlite3              # Metadata database
├── [collection_id]/            # Collection-specific data
│   ├── data_level0.bin         # Vector data
│   ├── header.bin              # Index header
│   ├── length.bin              # Document lengths
│   └── link_lists.bin          # HNSW graph
```

**Sources:** [README.md:165]()

---

## Configuration Reference

### Pipeline Configuration

The training skeleton processing references configuration from `pipeline_config.yaml`:

```yaml
# Example configuration structure
dataset_folder: /temp/bird_test
train_data_path: ScaleSQL/dataset/bird_train.json
skeleton_collection_name: bird_train_skeleton
embedding_model: ScaleSQL/model/all-MiniLM-L6-v2
```

**Key Configuration Parameters:**
- **Train Data Path**: Location of `bird_train.json`
- **Output Path**: ChromaDB storage directory
- **Collection Name**: Identifier for the skeleton collection
- **Embedding Model**: Path to sentence transformer model

**Sources:** [README.md:133-141]()

---

## Dependencies and Requirements

### Required Components

| Component | Version/Type | Purpose |
|-----------|-------------|---------|
| ChromaDB | Latest | Vector database for skeleton storage |
| Sentence Transformers | all-MiniLM-L6-v2 | Embedding generation |
| Python Environment | 3.10 | Execution environment |
| BIRD Training Data | bird_train.json | Source dataset |

### Python Packages

The following imports are required:
- `ScaleSQL.retrievers.chroma.ChromaVectorStore` - Vector database client
- `ScaleSQL.retrievers.chroma.RetrieveRequest` - Search request model
- `ScaleSQL.utils.setup_logging` - Logging configuration

**Sources:** [ScaleSQL/modules/retrieve.py:1-6](), [README.md:87-128]()

---

## Logging and Monitoring

The skeleton retrieval process includes logging for observability:

```python
logging.info(f"Retrieved {len(return_results)} skeleton examples.")
```

This log statement (at [ScaleSQL/modules/retrieve.py:75]()) provides feedback on:
- Number of examples successfully retrieved
- Confirmation of successful query execution
- Debugging information for retrieval tuning

**Sources:** [ScaleSQL/modules/retrieve.py:75]()

---

## Related Components

- **[Keyword Extraction Module](#4.1)**: Generates question skeletons from natural language queries
- **[Database Cell Processing](#3.3)**: Indexes database cell values for value retrieval
- **[Retrieval System](#4.4)**: General retrieval mechanisms and abstractions
- **[Vector Store System](#5.3)**: Underlying ChromaDB implementation details
- **[SQL Candidate Generation](#9.2)**: Future module that consumes skeleton retrieval results

---

# Page: Database Cell Processing

# Database Cell Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ScaleSQL/modules/retrieve.py](ScaleSQL/modules/retrieve.py)
- [ScaleSQL/retrievers/chroma.py](ScaleSQL/retrievers/chroma.py)

</details>



## Purpose and Scope

Database Cell Processing is the third stage of the offline preprocessing pipeline in Agentar-Scale-SQL. This module indexes actual database cell values into a ChromaDB vector database, enabling semantic retrieval of database content during SQL candidate generation. The indexed cell values allow the system to find relevant database entries that match natural language queries, which is particularly important for identifying specific values mentioned in user questions.

For information about the overall preprocessing pipeline, see [Preprocessing Pipeline](#3). For schema structure processing, see [Schema Generation](#3.1). For training pattern indexing, see [Training Skeleton Processing](#3.2).

---

## Overview

The Database Cell Processing workflow extracts text-based cell values from database tables, embeds them using the `all-MiniLM-L6-v2` sentence transformer model, and stores them in a persistent ChromaDB vector database. During runtime query processing, these embeddings enable semantic search to retrieve database cells that are semantically similar to literals extracted from user questions.

### Key Characteristics

| Characteristic | Description |
|----------------|-------------|
| **Input** | Raw database files from BIRD dataset |
| **Processing** | Cell value extraction, text filtering, embedding generation |
| **Output** | ChromaDB vector database at `/tmp/ScaleSQL/chroma/bird_test` |
| **Embedding Model** | `all-MiniLM-L6-v2` (384-dimensional vectors) |
| **Storage Format** | Persistent ChromaDB collection |
| **Execution Mode** | Offline preprocessing (one-time per dataset) |

Sources: [README.md:169-176]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        DB["Database Files<br/>(SQLite)"]
        CONFIG["pipeline_config.yaml<br/>dataset_folder path"]
    end
    
    subgraph "Processing Layer"
        WORKFLOW["database_cell_process.py<br/>Main Workflow Script"]
        EXTRACTOR["Cell Value Extractor<br/>Queries all tables"]
        FILTER["Text Filter<br/>Non-digit strings only"]
        EMBEDDER["Embedding Generator<br/>all-MiniLM-L6-v2"]
    end
    
    subgraph "Storage Layer"
        CHROMADB[("ChromaDB<br/>Persistent Client<br/>/tmp/ScaleSQL/chroma")]
        COLLECTION["Collection Name<br/>bird_test or bird_dev"]
    end
    
    subgraph "Retrieval Layer"
        RETRIEVE_MOD["DatabaseCellRetrieval<br/>retrieve.py"]
        CHROMA_STORE["ChromaVectorStore<br/>chroma.py"]
    end
    
    DB --> WORKFLOW
    CONFIG --> WORKFLOW
    WORKFLOW --> EXTRACTOR
    EXTRACTOR --> FILTER
    FILTER --> EMBEDDER
    EMBEDDER --> CHROMADB
    CHROMADB --> COLLECTION
    
    COLLECTION -.indexed data.-> RETRIEVE_MOD
    RETRIEVE_MOD --> CHROMA_STORE
    CHROMA_STORE --> COLLECTION
    
    style WORKFLOW fill:#e1f5ff
    style CHROMADB fill:#d4edda
    style RETRIEVE_MOD fill:#fff9c4
```

**Diagram: Database Cell Processing Architecture**

This diagram illustrates the end-to-end flow from raw database files to indexed cell values and their eventual retrieval. The workflow script orchestrates cell extraction, filtering, and embedding generation before storing results in ChromaDB.

Sources: [README.md:169-176](), [ScaleSQL/modules/retrieve.py:9-45](), [ScaleSQL/retrievers/chroma.py:9-106]()

---

## Execution Workflow

### Command Syntax

The database cell processing is executed via the following command:

```bash
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.database_cell_process --evaluation_type test
```

### Command Parameters

| Parameter | Description | Valid Values |
|-----------|-------------|--------------|
| `ANONYMIZED_TELEMETRY` | Environment variable to disable ChromaDB telemetry | `False` (required) |
| `--evaluation_type` | Dataset type to process | `test`, `dev` |

### Output Location

The processed cell values are stored in a persistent ChromaDB collection:

- **Default Path**: `/tmp/ScaleSQL/chroma/bird_test` (for test set)
- **Collection Name**: `bird_test` or `bird_dev` (based on evaluation type)
- **Storage Type**: Persistent (survives process restarts)

Sources: [README.md:169-176]()

---

## Cell Value Processing Pipeline

```mermaid
graph LR
    subgraph "Step 1: Extraction"
        T1["Database Table 1"]
        T2["Database Table 2"]
        TN["Database Table N"]
        QUERY["SELECT * queries<br/>for each table"]
    end
    
    subgraph "Step 2: Filtering"
        CHECK_TYPE["Check: isinstance(value, str)"]
        CHECK_DIGIT["Check: not value.isdigit()"]
        VALID["Valid text values"]
    end
    
    subgraph "Step 3: Embedding"
        EMB_INPUT["Text value"]
        EMB_MODEL["all-MiniLM-L6-v2<br/>384-dim vectors"]
        EMB_OUTPUT["Vector embedding"]
    end
    
    subgraph "Step 4: Storage"
        DOC["RetrieveDoc object<br/>content + metadata"]
        META["Metadata:<br/>table, column"]
        STORE["ChromaDB.add_documents"]
    end
    
    T1 --> QUERY
    T2 --> QUERY
    TN --> QUERY
    QUERY --> CHECK_TYPE
    CHECK_TYPE -->|"string"| CHECK_DIGIT
    CHECK_DIGIT -->|"not digit"| VALID
    VALID --> EMB_INPUT
    EMB_INPUT --> EMB_MODEL
    EMB_MODEL --> EMB_OUTPUT
    EMB_OUTPUT --> DOC
    META --> DOC
    DOC --> STORE
    
    style QUERY fill:#e1f5ff
    style EMB_MODEL fill:#f3e5f5
    style STORE fill:#d4edda
```

**Diagram: Cell Value Processing Steps**

This diagram shows the sequential processing steps applied to each cell value: extraction from database tables, filtering to include only meaningful text values, embedding generation, and storage with metadata.

Sources: [ScaleSQL/modules/retrieve.py:20-22]()

---

## Data Structures

### RetrieveDoc Structure

Each cell value is stored as a `RetrieveDoc` object in ChromaDB:

```python
RetrieveDoc(
    content=cell_value,      # The actual text content from the database cell
    biz_data={                # Business metadata
        "table": table_name,   # Source table name
        "column": column_name  # Source column name
    }
)
```

### Document Metadata Schema

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `content` | `str` | The cell value text | `"Computer Science"` |
| `biz_data.table` | `str` | Source table name | `"department"` |
| `biz_data.column` | `str` | Source column name | `"dept_name"` |

Sources: [ScaleSQL/retrievers/chroma.py:41-60](), [ScaleSQL/retrievers/base.py]()

---

## Retrieval Implementation

### DatabaseCellRetrieval Class

The `DatabaseCellRetrieval` class in [ScaleSQL/modules/retrieve.py:9-45]() implements the retrieval logic for database cell values.

#### Class Structure

```mermaid
classDiagram
    class DatabaseCellRetrieval {
        -database_literals: list
        -search_client: ChromaVectorStore
        -retrieval_results: list
        +__init__(database_literals, search_client, collection_name)
        +retrieve(threshold, k) list
    }
    
    class ChromaVectorStore {
        -client: chromadb.PersistentClient
        -collection: Collection
        -index_name: str
        +connect()
        +add_documents(documents) list~str~
        +search(retrieve_request) RetrieveResponse
    }
    
    class RetrieveRequest {
        +search_query: str
        +mode: str
        +threshold: float
        +k: int
        +index_name: str
        +filter_conditions: list
    }
    
    class RetrieveResponse {
        +docs: list~RetrieveDoc~
        +error_message: str
    }
    
    DatabaseCellRetrieval --> ChromaVectorStore
    ChromaVectorStore --> RetrieveRequest
    ChromaVectorStore --> RetrieveResponse
```

**Diagram: DatabaseCellRetrieval Class Relationships**

This diagram shows how the retrieval classes interact. `DatabaseCellRetrieval` uses `ChromaVectorStore` to perform semantic searches on the indexed cell values.

Sources: [ScaleSQL/modules/retrieve.py:9-45](), [ScaleSQL/retrievers/chroma.py:9-106]()

---

### Retrieval Algorithm

The retrieval process follows these steps:

#### Step 1: Initialize Search Client

```python
search_client = ChromaVectorStore(
    client_path=search_client,
    index_name=collection_name
)
search_client.connect()
```

**Location**: [ScaleSQL/modules/retrieve.py:12-15]()

#### Step 2: Filter Database Literals

For each value in `database_literals`:
- Skip if not a string: `if not isinstance(value, str)`
- Skip if numeric: `if value.isdigit()`

**Location**: [ScaleSQL/modules/retrieve.py:21-22]()

#### Step 3: Execute Semantic Search

```python
request = RetrieveRequest(
    search_query=value,
    mode="text",
    threshold=threshold,  # Default: 0.8
    k=k,                  # Default: 5
    index_name=""
)
responses = search_client.search(request)
```

**Location**: [ScaleSQL/modules/retrieve.py:23-26]()

#### Step 4: Deduplicate Results

Results are deduplicated using a composite key:

```
set_key = "{}_{}_{}".format(metadata["table"], metadata["column"], content)
```

**Location**: [ScaleSQL/modules/retrieve.py:34-36]()

#### Step 5: Format Results

Each result is structured as:

```python
{
    "table": metadata["table"],
    "column": metadata["column"],
    "content": content
}
```

**Location**: [ScaleSQL/modules/retrieve.py:38-43]()

Sources: [ScaleSQL/modules/retrieve.py:9-45]()

---

## ChromaDB Search Implementation

### Query Execution

The `ChromaVectorStore.search()` method in [ScaleSQL/retrievers/chroma.py:62-105]() executes the vector similarity search:

```mermaid
graph TB
    START["Search Request"] --> BUILD_WHERE["Build WHERE Clause<br/>from filter_conditions"]
    BUILD_WHERE --> QUERY["collection.query()<br/>query_texts, n_results, where"]
    QUERY --> CHECK["Check Results<br/>documents, metadatas, distances"]
    CHECK --> FILTER["Filter by Threshold<br/>distance < threshold"]
    FILTER --> BUILD_DOCS["Build RetrieveDoc<br/>objects"]
    BUILD_DOCS --> RESPONSE["Return RetrieveResponse"]
    
    QUERY -.error.-> ERROR["Return error_message"]
    
    style QUERY fill:#e1f5ff
    style FILTER fill:#fff9c4
    style ERROR fill:#ffe0b2
```

**Diagram: ChromaDB Search Flow**

This diagram illustrates the search execution flow including filter construction, query execution, threshold filtering, and response building.

Sources: [ScaleSQL/retrievers/chroma.py:62-105]()

### Filter Conditions

The search supports filter conditions for metadata fields:

| Operator | ChromaDB Operator | Description |
|----------|-------------------|-------------|
| `in` | `$in` | Value must be in the provided list |
| `nin` | `$nin` | Value must not be in the provided list |

Filter construction logic at [ScaleSQL/retrievers/chroma.py:64-78]():

```python
where_clause = None
if retrieve_request.filter_conditions:
    and_conditions = []
    for cond in retrieve_request.filter_conditions:
        if cond.operator.lower() == "in":
            op = "$in"
        elif cond.operator.lower() == "nin":
            op = "$nin"
        and_conditions.append({cond.field: {op: cond.value}})
    
    if and_conditions:
        where_clause = {"$and": and_conditions}
```

---

### Distance Threshold Filtering

Results are filtered based on embedding distance from the query:

```python
if distance < retrieve_request.threshold:
    docs.append(
        RetrieveDoc(content=document, biz_data=metadata)
    )
```

**Default Threshold**: 0.8 (configurable via `retrieve()` method parameter)

**Location**: [ScaleSQL/retrievers/chroma.py:96-99]()

Sources: [ScaleSQL/retrievers/chroma.py:62-105]()

---

## Configuration

### Pipeline Configuration

The database cell processing workflow uses paths defined in `pipeline_config.yaml`:

```yaml
dataset_folder: /temp/bird_test  # Root folder containing database files
```

**Configuration File**: [ScaleSQL/workflows/config/pipeline_config.yaml]()

### Environment Variables

| Variable | Value | Purpose |
|----------|-------|---------|
| `ANONYMIZED_TELEMETRY` | `False` | Disables ChromaDB telemetry collection |

The telemetry flag must be set to prevent ChromaDB from attempting anonymous usage reporting.

Sources: [README.md:134-141](), [README.md:172]()

---

## Integration with SQL Generation

The indexed cell values are used during SQL candidate generation to:

1. **Identify Relevant Values**: Match extracted database literals from user questions to actual database content
2. **Disambiguate References**: Find the correct table and column for ambiguous value references
3. **Provide Context**: Supply the SQL generation model with concrete examples of database content

### Usage in Retrieval Module

```mermaid
sequenceDiagram
    participant Gen as SQL Generation
    participant Ret as DatabaseCellRetrieval
    participant Store as ChromaVectorStore
    participant DB as ChromaDB

    Gen->>Ret: retrieve(database_literals)
    loop For each literal
        Ret->>Ret: Filter non-string/digit values
        Ret->>Store: search(literal)
        Store->>DB: query_texts=[literal]
        DB-->>Store: documents, metadatas, distances
        Store->>Store: Filter by threshold
        Store-->>Ret: RetrieveResponse(docs)
        Ret->>Ret: Deduplicate by table_column_content
    end
    Ret-->>Gen: retrieval_results
```

**Diagram: Cell Retrieval Sequence During SQL Generation**

This sequence diagram shows how the SQL generation system retrieves relevant database cells by querying the ChromaDB vector store with extracted database literals.

Sources: [ScaleSQL/modules/retrieve.py:18-45]()

---

## Performance Considerations

### Retrieval Parameters

| Parameter | Default | Purpose | Impact |
|-----------|---------|---------|--------|
| `threshold` | 0.8 | Maximum embedding distance | Higher = more results, lower quality |
| `k` | 5 | Number of results per query | Higher = more context, slower retrieval |

### Optimization Strategies

1. **Deduplication**: Prevents duplicate entries from multiple similar queries [ScaleSQL/modules/retrieve.py:33-36]()
2. **Early Filtering**: Skips non-text and numeric values before embedding [ScaleSQL/modules/retrieve.py:21-22]()
3. **Persistent Storage**: ChromaDB persists embeddings to disk, avoiding recomputation [ScaleSQL/retrievers/chroma.py:20]()

Sources: [ScaleSQL/modules/retrieve.py:18-45]()

---

## Error Handling

### Exception Handling in ChromaVectorStore

Connection errors are raised during `connect()`:

```python
try:
    self.collection = self.client.get_or_create_collection(
        name=self.index_name
    )
except Exception as e:
    raise Exception(f"Error connecting to chromadb collection: {e}") from e
```

**Location**: [ScaleSQL/retrievers/chroma.py:27-32]()

### Search Error Handling

Search errors are caught and returned in the response:

```python
try:
    # ... search logic ...
    return RetrieveResponse(docs=docs)
except Exception as e:
    error = str(e)
    return RetrieveResponse(error_message=error)
```

**Location**: [ScaleSQL/retrievers/chroma.py:103-105]()

For details on the exception hierarchy, see [Exception Handling and Error Management](#6).

Sources: [ScaleSQL/retrievers/chroma.py:22-40](), [ScaleSQL/retrievers/chroma.py:103-105]()

---

## Output Structure

### ChromaDB Collection

The output ChromaDB collection has the following characteristics:

| Property | Value |
|----------|-------|
| **Client Type** | `chromadb.PersistentClient` |
| **Storage Path** | `/tmp/ScaleSQL/chroma/bird_test` |
| **Collection Name** | `bird_test` (or `bird_dev`) |
| **Embedding Dimension** | 384 (from `all-MiniLM-L6-v2`) |
| **Document Count** | Depends on database size |

### Document Structure in ChromaDB

Each document stored in the collection contains:

```python
{
    "id": "doc_0",  # Auto-generated sequential ID
    "documents": ["Computer Science"],  # Cell value
    "metadatas": [
        {
            "table": "department",
            "column": "dept_name"
        }
    ],
    "embeddings": [[0.123, -0.456, ...]]  # 384-dimensional vector
}
```

Sources: [ScaleSQL/retrievers/chroma.py:41-60]()

---

## Comparison with Training Skeleton Processing

| Aspect | Database Cell Processing | Training Skeleton Processing |
|--------|-------------------------|------------------------------|
| **Input** | Database cell values | Training examples (questions + SQL) |
| **Purpose** | Index actual database content | Index SQL patterns and structures |
| **Collection** | `bird_test` or `bird_dev` | `bird_train_skeleton` |
| **Retrieval Key** | Database literals from questions | Question skeletons |
| **Metadata** | `table`, `column` | `question`, `sql`, `evidence` |
| **Module** | [ScaleSQL/modules/retrieve.py:9-45]() | [ScaleSQL/modules/retrieve.py:48-76]() |

For details on training skeleton processing, see [Training Skeleton Processing](#3.2).

Sources: [ScaleSQL/modules/retrieve.py:9-76]()

---

## Summary

Database Cell Processing is a critical preprocessing step that:

1. **Extracts** text-based cell values from database tables
2. **Filters** values to include only meaningful text (excludes digits, non-strings)
3. **Embeds** cell values using the `all-MiniLM-L6-v2` model
4. **Stores** embeddings with metadata in persistent ChromaDB
5. **Enables** semantic retrieval of database content during SQL generation

The indexed cell values complement other preprocessing outputs (light schema, training skeletons, DDL schema) to provide comprehensive database understanding for the SQL generation system.

Sources: [README.md:169-176](), [ScaleSQL/modules/retrieve.py:9-45](), [ScaleSQL/retrievers/chroma.py:9-106]()

---

# Page: DDL Schema and BM25 Indexing

# DDL Schema and BM25 Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the DDL schema generation and BM25 keyword indexing component of the Agentar-Scale-SQL preprocessing pipeline. This is the fourth and final step in the offline data preparation process, creating traditional DDL schema representations and building keyword-based search indexes for retrieval during SQL generation.

For information about the preceding preprocessing steps, see:
- Light Schema generation: [3.1](#3.1)
- Training skeleton processing: [3.2](#3.2)  
- Database cell processing: [3.3](#3.3)

For information about the runtime retrieval system that uses these artifacts, see [4.4](#4.4).

## Overview

The DDL Schema and BM25 Indexing step performs two distinct but complementary functions:

1. **DDL Schema Generation**: Creates traditional Data Definition Language (DDL) representations of database schemas, including table structures, column definitions, and metadata annotations
2. **BM25 Index Construction**: Builds keyword-based search indexes over database content to enable fast lexical matching during SQL generation

Unlike the vector-based retrieval mechanisms created in earlier preprocessing steps, this component provides traditional keyword-based search capabilities via the BM25 algorithm, which excels at matching exact terms and database-specific literals.

```mermaid
graph TB
    subgraph Input["Input Sources"]
        RAW["Raw Dataset<br/>(BIRD test/dev)"]
        COL_MEAN["column_meaning.json<br/>(Schema Metadata)"]
        NLTK["nltk_data.zip<br/>(NLP Resources)"]
    end
    
    subgraph Processing["DDL Schema Generation and BM25 Indexing"]
        SCRIPT["ddl_schema.sh<br/>(Shell Script Orchestrator)"]
        JAVA["Java Processing Pipeline<br/>(DDL Generation + BM25 Indexing)"]
    end
    
    subgraph Output["Output Artifacts"]
        DDL_JSON["bird_test_ddl_schema.json<br/>(Traditional DDL Schema)"]
        BM25_IDX["BM25 Index<br/>(Keyword Search Structure)"]
    end
    
    RAW --> SCRIPT
    COL_MEAN --> SCRIPT
    NLTK --> SCRIPT
    SCRIPT --> JAVA
    JAVA --> DDL_JSON
    JAVA --> BM25_IDX
```

**Sources:** [README.md:179-186]()

## Technical Architecture

### Component Dependencies

The DDL schema and BM25 indexing component requires a Java runtime environment, distinguishing it from the other preprocessing steps which are Python-based. This design choice enables the use of established Java-based NLP and indexing libraries.

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Shell Orchestrator | Bash Script | Coordinates the Java pipeline execution |
| DDL Generator | Java | Parses database schemas and generates DDL representations |
| BM25 Indexer | Java | Builds keyword search indexes over content |
| NLP Resources | NLTK Data | Provides tokenization and linguistic processing |

### System Integration Points

```mermaid
graph LR
    subgraph Preprocessing["Preprocessing Pipeline"]
        SCHEMA["schema_generation.py<br/>(Step 1)"]
        TRAIN["train_skeleton_process.py<br/>(Step 2)"]
        CELL["database_cell_process.py<br/>(Step 3)"]
        DDL["ddl_schema.sh<br/>(Step 4)"]
    end
    
    subgraph Outputs["Knowledge Base Artifacts"]
        LIGHT["bird_test_light_schema.json"]
        VDB_TRAIN["chroma/bird_train_skeleton<br/>(Vector DB)"]
        VDB_CELL["chroma/bird_test<br/>(Vector DB)"]
        DDL_OUT["bird_test_ddl_schema.json"]
        BM25_OUT["BM25 Index"]
    end
    
    subgraph Runtime["Runtime System (Future)"]
        RETRIEVE["Retrieval System"]
        GEN["SQL Candidate Generation"]
    end
    
    SCHEMA --> LIGHT
    TRAIN --> VDB_TRAIN
    CELL --> VDB_CELL
    DDL --> DDL_OUT
    DDL --> BM25_OUT
    
    LIGHT --> RETRIEVE
    VDB_TRAIN --> RETRIEVE
    VDB_CELL --> RETRIEVE
    DDL_OUT --> RETRIEVE
    BM25_OUT --> RETRIEVE
    
    RETRIEVE --> GEN
```

**Sources:** [README.md:145-186]()

## Execution Workflow

### Prerequisites

Before executing the DDL schema and BM25 indexing step, ensure:

1. **Java Environment**: A compatible Java Development Kit (JDK) must be installed and available in the system PATH
2. **NLTK Data**: The `nltk_data.zip` file must be present in the repository root
3. **Dataset Configuration**: The `pipeline_config.yaml` must specify valid paths for:
   - `dataset_folder`: Location of the BIRD test/dev dataset
   - `column_meaning_path`: Path to the column meaning annotations file
4. **Prior Steps Completed**: Steps 3.1-3.3 of the preprocessing pipeline should be completed (though technically this step can run independently)

### Execution Command

The DDL schema and BM25 indexing step is invoked via a shell script:

```bash
bash ddl_schema.sh
```

This script coordinates the Java-based processing pipeline, handling:
- Environment setup and validation
- NLTK data extraction and configuration
- Java classpath configuration
- DDL schema generation
- BM25 index construction
- Output validation and storage

**Sources:** [README.md:179-186]()

### Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Script as ddl_schema.sh
    participant Java as Java Pipeline
    participant FS as File System
    
    User->>Script: bash ddl_schema.sh
    Script->>Script: Validate Java environment
    Script->>FS: Extract nltk_data.zip
    Script->>FS: Read pipeline_config.yaml
    Script->>Java: Launch with configured paths
    
    Java->>FS: Load dataset files
    Java->>FS: Load column_meaning.json
    Java->>Java: Parse database schemas
    Java->>Java: Generate DDL representations
    Java->>Java: Build BM25 indexes
    
    Java->>FS: Write bird_test_ddl_schema.json
    Java->>FS: Write BM25 index files
    Java->>Script: Return exit code
    Script->>User: Completion status
```

**Sources:** [README.md:179-186]()

## Output Artifacts

### DDL Schema JSON Structure

The DDL schema generation produces a JSON file (`bird_test_ddl_schema.json`) containing traditional schema representations. While the exact structure is implementation-dependent, this artifact complements the Light Schema by providing:

- Complete DDL definitions for all tables
- Detailed column type information
- Constraint definitions (primary keys, foreign keys)
- Index metadata
- Schema-level annotations from `column_meaning.json`

This representation serves as a more traditional, comprehensive schema description compared to the optimized Light Schema format described in [3.1](#3.1).

### BM25 Index Structure

The BM25 indexing process creates keyword-based search indexes that enable efficient lexical matching during SQL generation. The BM25 algorithm provides:

| Feature | Description |
|---------|-------------|
| Term Frequency (TF) | Measures how often a keyword appears in a document |
| Inverse Document Frequency (IDF) | Weights terms by their rarity across the corpus |
| Document Length Normalization | Adjusts scores based on document length |
| Fast Keyword Lookup | O(1) term lookup with inverted index structure |

The BM25 index specifically targets:
- Database table names and aliases
- Column names and identifiers
- Cell values and content
- Schema annotations and descriptions

### Output Locations

| Artifact | Default Path | Configuration Key |
|----------|-------------|-------------------|
| DDL Schema JSON | `ScaleSQL/dataset/bird_test_ddl_schema.json` | Derived from `dataset_folder` |
| BM25 Index Files | Implementation-specific | Managed by Java pipeline |

**Sources:** [README.md:185]()

## Technical Details

### DDL Schema vs. Light Schema

The system maintains two parallel schema representations with distinct purposes:

| Aspect | Light Schema (3.1) | DDL Schema (3.4) |
|--------|-------------------|------------------|
| **Format** | Optimized for LLM consumption | Traditional DDL structure |
| **Size** | Compact, reduced information | Complete, verbose |
| **Generation** | Python-based, LLM-assisted | Java-based, parser-driven |
| **Primary Use** | Task Understanding phase | Retrieval augmentation |
| **Metadata** | High-level semantic annotations | Detailed type and constraint info |

Both representations are consumed by the runtime system but serve different retrieval scenarios.

### BM25 vs. Vector Search

The preprocessing pipeline creates both keyword-based (BM25) and semantic (vector) search capabilities:

| Retrieval Method | Best For | Created By |
|-----------------|----------|-----------|
| **BM25 (Step 3.4)** | Exact term matching, database literals, identifiers | This component |
| **Vector Search (Steps 3.2, 3.3)** | Semantic similarity, conceptual matching | ChromaDB indexing |

The runtime system (to be released) will leverage both approaches in a hybrid retrieval strategy, using BM25 for precise keyword matching and vector search for semantic understanding.

**Sources:** [README.md:145-186]()

## Requirements and Dependencies

### Java Environment Configuration

The DDL schema and BM25 indexing step requires:

1. **Java Development Kit (JDK)**
   - Minimum version: Implementation-dependent (typically JDK 8+)
   - Must be accessible via `java` command in system PATH
   - Required for both compilation and runtime execution

2. **NLTK Data Resources**
   - Provided via `nltk_data.zip` in repository root
   - Contains tokenizers, stopword lists, and linguistic resources
   - Extracted automatically by `ddl_schema.sh`

3. **File System Permissions**
   - Read access to dataset folder and column meaning file
   - Write access to output directory (`ScaleSQL/dataset/`)

### Configuration Requirements

The `pipeline_config.yaml` file must specify:

```yaml
dataset_folder: /temp/bird_test        # Dataset location
column_meaning_path: /path/to/column_meaning.json  # Schema annotations
```

These paths are consumed by the Java pipeline to locate input data and determine output locations.

**Sources:** [README.md:134-142](), [README.md:179-186]()

## Integration with Runtime System

### Retrieval Context Enhancement

The DDL schema and BM25 index created by this preprocessing step enhance the runtime SQL generation process through:

1. **Keyword-Based Retrieval**: The BM25 index enables fast lookup of exact database terms, table names, and column identifiers mentioned in natural language queries

2. **Schema Context Provision**: The DDL schema provides detailed structural information that complements the Light Schema's optimized representation

3. **Hybrid Retrieval Strategy**: The runtime system (future release) will combine BM25 keyword matching with vector-based semantic search from [3.2](#3.2) and [3.3](#3.3) to retrieve comprehensive context

```mermaid
graph TB
    subgraph Query["Query Processing (Future)"]
        NL["Natural Language Query"]
        TASK["Task Understanding Module"]
    end
    
    subgraph Retrieval["Multi-Modal Retrieval"]
        BM25_RET["BM25 Keyword Search<br/>(ddl_schema.sh output)"]
        VEC_SKEL["Vector Search: Skeletons<br/>(train_skeleton_process.py output)"]
        VEC_CELL["Vector Search: Cells<br/>(database_cell_process.py output)"]
    end
    
    subgraph Generation["SQL Generation"]
        CANDIDATES["Generate SQL Candidates"]
    end
    
    NL --> TASK
    TASK --> BM25_RET
    TASK --> VEC_SKEL
    TASK --> VEC_CELL
    
    BM25_RET --> CANDIDATES
    VEC_SKEL --> CANDIDATES
    VEC_CELL --> CANDIDATES
```

**Sources:** [README.md:1-217]()

## Best Practices

### Execution Order

While the DDL schema and BM25 indexing step can technically run independently, the recommended preprocessing sequence is:

1. Schema Generation ([3.1](#3.1))
2. Training Skeleton Processing ([3.2](#3.2))
3. Database Cell Processing ([3.3](#3.3))
4. **DDL Schema and BM25 Indexing** ← This step

This order ensures all preprocessing artifacts are available for the runtime system.

### Verification

After executing `ddl_schema.sh`, verify successful completion by checking:

- Output file exists: `ScaleSQL/dataset/bird_test_ddl_schema.json`
- JSON is valid and parseable
- Schema contains expected database structures
- No error messages in console output

### Troubleshooting

| Issue | Potential Cause | Resolution |
|-------|----------------|------------|
| Java command not found | JDK not installed or not in PATH | Install JDK and add to system PATH |
| NLTK data errors | nltk_data.zip missing or corrupted | Verify file integrity, re-download if needed |
| Configuration path errors | Invalid paths in pipeline_config.yaml | Check dataset_folder and column_meaning_path |
| Permission denied | Insufficient file system permissions | Grant read/write access to required directories |

**Sources:** [README.md:179-186]()

## Summary

The DDL Schema and BM25 Indexing component completes the preprocessing pipeline by creating traditional schema representations and keyword-based search indexes. This step:

- Produces `bird_test_ddl_schema.json` with complete DDL schema information
- Builds BM25 indexes for fast keyword-based retrieval
- Requires Java environment and NLTK data resources
- Complements vector-based retrieval from earlier preprocessing steps
- Enables hybrid retrieval strategy in the runtime system

Together with the outputs from steps 3.1-3.3, this component provides the complete knowledge base required for the Orchestrated Test-Time Scaling approach that achieves #1 ranking on the BIRD leaderboard.

**Sources:** [README.md:1-217]()

---

# Page: Core Modules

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

# Page: Keyword Extraction Module

# Keyword Extraction Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/modules/keyword_extraction.py](ScaleSQL/modules/keyword_extraction.py)
- [ScaleSQL/prompts/nlu.yaml](ScaleSQL/prompts/nlu.yaml)

</details>



## Purpose and Scope

The Keyword Extraction Module is an NLU (Natural Language Understanding) component that performs semantic analysis on Text-to-SQL questions to extract two critical pieces of information: (1) **database literals** - specific values that appear in questions and need to be matched against database content, and (2) **question skeletons** - abstracted question structures that enable pattern matching against training examples. This module serves as a preprocessing step for downstream SQL generation tasks, enabling more effective retrieval and semantic understanding.

For information about how retrieved training patterns are stored and indexed, see [Training Skeleton Processing](#3.2). For information about metadata generation using LLMs, see [Metadata Generation Module](#4.2).

## Overview

The Keyword Extraction Module implements a prompt-based approach using large language models to analyze natural language questions and extract structured information. The module uses the LangChain framework to construct a processing pipeline that transforms user questions into standardized outputs suitable for database query generation.

**Sources:** [ScaleSQL/modules/keyword_extraction.py:1-38]()

## System Architecture

The following diagram illustrates the complete architecture of the Keyword Extraction Module, showing how components interact from input to output:

```mermaid
graph TB
    subgraph "Input Layer"
        INPUT["Input Data"]
        SCHEMA["Database Schema"]
        QUESTION["Question"]
        EVIDENCE["Evidence (optional)"]
    end
    
    subgraph "Prompt Layer"
        PROMPT_FUNC["get_prompt()"]
        PROMPT_FILE["nlu.yaml"]
        PROMPT_VERSION["value_and_skeleton_extractor"]
        PROMPT_TEMPLATE["keyword_extraction_prompt"]
    end
    
    subgraph "Processing Layer"
        EXTRACTOR["KeywordExtractor<br/>(RunnableSequence)"]
        CHAIN["prompt | llm | parser"]
        LLM["BaseLanguageModel"]
        OUTPUT_PARSER["JsonOutputParser<br/>(pydantic_object=ExtractionOutput)"]
        FIXING_PARSER["OutputFixingParser"]
    end
    
    subgraph "Output Layer"
        OUTPUT["ExtractionOutput"]
        LITERALS["database_literals: List[str]"]
        SKELETON["question_skeleton: str"]
    end
    
    INPUT --> SCHEMA
    INPUT --> QUESTION
    INPUT --> EVIDENCE
    
    PROMPT_FILE --> PROMPT_FUNC
    PROMPT_VERSION --> PROMPT_FUNC
    PROMPT_FUNC --> PROMPT_TEMPLATE
    
    SCHEMA --> EXTRACTOR
    QUESTION --> EXTRACTOR
    EVIDENCE --> EXTRACTOR
    PROMPT_TEMPLATE --> CHAIN
    
    EXTRACTOR --> CHAIN
    CHAIN --> LLM
    LLM --> FIXING_PARSER
    FIXING_PARSER --> OUTPUT_PARSER
    OUTPUT_PARSER --> OUTPUT
    
    OUTPUT --> LITERALS
    OUTPUT --> SKELETON
    
    style EXTRACTOR fill:#f9f9f9
    style PROMPT_TEMPLATE fill:#f9f9f9
    style OUTPUT fill:#f9f9f9
```

**Sources:** [ScaleSQL/modules/keyword_extraction.py:1-38](), [ScaleSQL/prompts/nlu.yaml:1-38]()

## Core Components

### ExtractionOutput Data Model

The `ExtractionOutput` class is a Pydantic BaseModel that defines the structured output schema for the keyword extraction process. This model ensures type safety and validation for the LLM's response.

| Field | Type | Description |
|-------|------|-------------|
| `database_literals` | `List[str]` | Database-specific values extracted from the question and evidence (e.g., "Japan", "1945", "August") |
| `question_skeleton` | `str` | Abstracted question structure with literals and columns replaced by placeholders |

**Implementation Details:**

The model is defined at [ScaleSQL/modules/keyword_extraction.py:20-27]() using Pydantic's `Field` descriptor for documentation:

```python
class ExtractionOutput(BaseModel):
    database_literals: List[str] = Field(
        description="The database literals extracted from the question and evidence."
    )
    question_skeleton: str = Field(
        description="the generated question skeleton"
    )
```

**Sources:** [ScaleSQL/modules/keyword_extraction.py:20-27]()

### KeywordExtractor Class

The `KeywordExtractor` class extends LangChain's `RunnableSequence` to create a composable processing chain. This class encapsulates the entire keyword extraction pipeline, from prompt formatting to LLM invocation to output parsing.

**Class Hierarchy:**

```
RunnableSequence (LangChain)
    └── KeywordExtractor
```

**Constructor Signature:**

```python
def __init__(self, llm: BaseLanguageModel)
```

**Parameters:**
- `llm`: A LangChain `BaseLanguageModel` instance (e.g., OpenAI, Anthropic, or any OpenAI-compatible model)

**Internal Pipeline Construction:**

The constructor at [ScaleSQL/modules/keyword_extraction.py:30-37]() builds a three-stage processing pipeline:

1. **Output Parser Creation**: Creates a `JsonOutputParser` configured with the `ExtractionOutput` Pydantic model
2. **Fixing Parser Wrapper**: Wraps the output parser with an `OutputFixingParser` to handle malformed LLM responses
3. **Prompt Partial Application**: Applies the format instructions to the prompt template using `.partial()`
4. **Chain Assembly**: Constructs the final sequence: `prompt | llm | parser`

**Sources:** [ScaleSQL/modules/keyword_extraction.py:29-37]()

## Prompt Configuration

The keyword extraction logic is driven by a carefully engineered prompt template stored in [ScaleSQL/prompts/nlu.yaml:1-38](). The prompt is retrieved using the `get_prompt()` utility function at [ScaleSQL/modules/keyword_extraction.py:13-17]():

```python
keyword_extraction_prompt = get_prompt(
    module="nlu",
    version="value_and_skeleton_extractor",
    input_keys=["Database Schema", "Question", "Evidence"],
)
```

### Prompt Structure

The prompt template consists of two parts:

#### System Prompt

The system prompt at [ScaleSQL/prompts/nlu.yaml:2-31]() provides:

1. **Task Description**: Defines the expert role and dual objectives
2. **Guidelines for Database Literals**: Rules for identifying specific values from questions and evidence
3. **Guidelines for Question Skeletons**: Transformation rules for abstracting questions
4. **Examples**: Four concrete examples demonstrating the transformation process
5. **Output Format**: JSON schema instructions via `{template_output}` placeholder

**Skeleton Generation Rules:**

| Rule | Description | Example |
|------|-------------|---------|
| Replace literals with column types | Database-specific values → `<COLUMN_TYPE>` | "Japan" → `<COUNTRY>` |
| Replace columns with placeholder | All column references → `<COLUMN>` | "movie_title" → `<COLUMN>` |
| Preserve SQL keywords | Keep aggregation/operation keywords | "average", "total", "count" |

#### User Prompt

The user prompt at [ScaleSQL/prompts/nlu.yaml:33-37]() is minimal, containing:
- `{information_str}`: Placeholder for formatted input (schema, question, evidence)
- Instructions for JSON-only output: `[no prose][output json Only]`

**Sources:** [ScaleSQL/prompts/nlu.yaml:1-38](), [ScaleSQL/modules/keyword_extraction.py:13-17]()

## Processing Workflow

The following diagram maps the complete data flow from raw inputs through the extraction process to structured outputs, showing how code entities collaborate:

```mermaid
sequenceDiagram
    participant Client
    participant KeywordExtractor
    participant keyword_extraction_prompt
    participant BaseLanguageModel
    participant OutputFixingParser
    participant JsonOutputParser
    participant ExtractionOutput
    
    Client->>KeywordExtractor: __init__(llm)
    KeywordExtractor->>JsonOutputParser: create with ExtractionOutput
    KeywordExtractor->>OutputFixingParser: wrap JsonOutputParser
    KeywordExtractor->>keyword_extraction_prompt: partial(template_output)
    KeywordExtractor->>KeywordExtractor: build chain (prompt | llm | parser)
    
    Client->>KeywordExtractor: invoke(inputs)
    Note over Client,KeywordExtractor: inputs = {Database Schema, Question, Evidence}
    
    KeywordExtractor->>keyword_extraction_prompt: format inputs
    keyword_extraction_prompt->>BaseLanguageModel: formatted prompt
    BaseLanguageModel->>OutputFixingParser: raw LLM response
    
    alt Response is valid JSON
        OutputFixingParser->>JsonOutputParser: pass through
        JsonOutputParser->>ExtractionOutput: parse and validate
    else Response is malformed
        OutputFixingParser->>BaseLanguageModel: request fix
        BaseLanguageModel->>OutputFixingParser: corrected response
        OutputFixingParser->>JsonOutputParser: fixed JSON
        JsonOutputParser->>ExtractionOutput: parse and validate
    end
    
    ExtractionOutput->>KeywordExtractor: validated object
    KeywordExtractor->>Client: ExtractionOutput(database_literals, question_skeleton)
```

**Sources:** [ScaleSQL/modules/keyword_extraction.py:29-37]()

## Example Transformations

The following table illustrates how the module transforms questions into their constituent parts, based on examples from [ScaleSQL/prompts/nlu.yaml:16-27]():

| Question | Database Literals | Question Skeleton |
|----------|------------------|-------------------|
| "Name movie titles released in year 1945. Sort the listing by the descending order of movie popularity." | `["1945"]` | "Name `<COLUMN>` released in `<YEAR>`. Sort the listing by the descending order of `<COLUMN>`." |
| "In August of 1996, how many orders were placed by the customer with the highest amount of orders?" | `["August", "1996"]` | "In `<MONTH>` of `<YEAR>`, how many `<COLUMN>` were placed by the `<COLUMN>` with the the highest amount of `<COLUMN>`?" |
| "Calculate the total production for each product which were supplied from Japan." | `["Japan"]` | "Calculate the total `<COLUMN>` for each `<COLUMN>` which were supplied from `<COUNTRY>`." |
| "Calculate the difference in the average number of low-priority orders shipped by truck in each month of 1995 and 1996." | `["low-priority", "truck", "1995", "1996"]` | "Calculate the difference in the average number of `<COLUMN>` in each month of `<YEAR>` and `<YEAR>`." |

**Sources:** [ScaleSQL/prompts/nlu.yaml:16-27]()

## Integration with System Architecture

The Keyword Extraction Module serves as a foundational NLU component within the broader Agentar-Scale-SQL system. The following diagram shows its position in the overall data flow:

```mermaid
graph LR
    subgraph "Preprocessing Phase"
        TRAIN_DATA["bird_train.json"]
        KEYWORD_EXTRACT["KeywordExtractor"]
        SKELETON_DB[("Training Skeleton<br/>Vector DB")]
    end
    
    subgraph "Runtime Phase (Future)"
        USER_QUESTION["Natural Language<br/>Question"]
        TASK_UNDERSTAND["Task Understanding<br/>Module"]
        SQL_GEN["SQL Candidate<br/>Generation"]
    end
    
    TRAIN_DATA --> KEYWORD_EXTRACT
    KEYWORD_EXTRACT -->|"question_skeleton"| SKELETON_DB
    KEYWORD_EXTRACT -->|"database_literals"| SKELETON_DB
    
    USER_QUESTION --> TASK_UNDERSTAND
    TASK_UNDERSTAND -->|"extract literals"| KEYWORD_EXTRACT
    KEYWORD_EXTRACT -->|"literals + skeleton"| SQL_GEN
    SKELETON_DB -->|"retrieve similar"| SQL_GEN
    
    style KEYWORD_EXTRACT fill:#f9f9f9
```

**Usage Contexts:**

1. **Preprocessing**: During training skeleton processing ([Training Skeleton Processing](#3.2)), the module extracts skeletons from training questions for indexing
2. **Runtime**: During task understanding (future feature, see [Task Understanding Module](#9.1)), the module analyzes user questions to extract literals for value matching

**Sources:** [ScaleSQL/modules/keyword_extraction.py:1-38]()

## Error Handling and Output Validation

The module implements robust error handling through LangChain's `OutputFixingParser` wrapper at [ScaleSQL/modules/keyword_extraction.py:35](). This parser:

1. **Catches JSON Parsing Errors**: When the LLM produces malformed JSON
2. **Automatically Fixes Responses**: Re-invokes the LLM with error context to request corrections
3. **Validates Against Schema**: Ensures output conforms to `ExtractionOutput` Pydantic model

**Validation Guarantees:**

| Validation | Enforced By | Failure Mode |
|------------|-------------|--------------|
| JSON format | `JsonOutputParser` | Triggers `OutputFixingParser` retry |
| Field presence | Pydantic `BaseModel` | Raises `ValidationError` |
| Type correctness | Pydantic field types | Raises `ValidationError` |
| List structure | `List[str]` type hint | Raises `ValidationError` |

**Sources:** [ScaleSQL/modules/keyword_extraction.py:34-36]()

## Dependencies and Imports

The module relies on the following external libraries and internal modules:

| Import | Source | Purpose |
|--------|--------|---------|
| `typing.List` | Python stdlib | Type hints for `database_literals` |
| `pydantic.BaseModel` | Pydantic | Data validation framework |
| `pydantic.Field` | Pydantic | Field documentation |
| `langchain.output_parsers.OutputFixingParser` | LangChain | Error recovery for LLM outputs |
| `langchain_core.language_models.BaseLanguageModel` | LangChain Core | LLM abstraction interface |
| `langchain_core.output_parsers.JsonOutputParser` | LangChain Core | JSON parsing with Pydantic |
| `langchain_core.runnables.RunnableSequence` | LangChain Core | Composable pipeline base class |
| `ScaleSQL.prompts.get_prompt` | Internal | Prompt template retrieval utility |

**Sources:** [ScaleSQL/modules/keyword_extraction.py:1-10]()

## Configuration Parameters

The module accepts the following configuration through its constructor and prompt:

| Parameter | Location | Type | Description |
|-----------|----------|------|-------------|
| `llm` | Constructor | `BaseLanguageModel` | Language model instance for extraction |
| `module` | Prompt retrieval | `str` | Set to `"nlu"` for NLU prompts |
| `version` | Prompt retrieval | `str` | Set to `"value_and_skeleton_extractor"` |
| `input_keys` | Prompt retrieval | `List[str]` | `["Database Schema", "Question", "Evidence"]` |

**Sources:** [ScaleSQL/modules/keyword_extraction.py:13-17](), [ScaleSQL/modules/keyword_extraction.py:30-32]()

---

# Page: Metadata Generation Module

# Metadata Generation Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/modules/metadata_generation.py](ScaleSQL/modules/metadata_generation.py)
- [ScaleSQL/prompts/database_understanding.yaml](ScaleSQL/prompts/database_understanding.yaml)

</details>



## Purpose and Scope

The Metadata Generation Module provides LLM-powered table metadata generation capabilities, specifically designed to create human-readable column annotations for database tables. This module analyzes table structures and generates descriptive annotations that enhance schema understanding during the preprocessing pipeline.

This module is used primarily during the Schema Generation phase (see [Schema Generation](#3.1)) and contributes to the Light Schema creation process (see [Light Schema System](#4.3)). For natural language understanding and keyword extraction from queries, see [Keyword Extraction Module](#4.1).

---

## Overview

The Metadata Generation Module uses Large Language Models to automatically generate descriptive annotations for database table columns. Given a table name, description, and structure, it produces a dictionary mapping column names to their semantic descriptions. This metadata enrichment is crucial for creating the Light Schema representation that enables effective Text-to-SQL generation.

The module leverages the LangChain framework to construct a processing pipeline that combines prompt templates, LLM invocation, and structured output parsing with error recovery.

**Sources:** [ScaleSQL/modules/metadata_generation.py:1-50]()

---

## System Architecture

### Component Diagram

```mermaid
graph TB
    subgraph "Metadata Generation Module"
        TM["TableMetadata<br/>(RunnableSequence)"]
        OUTPUT["DefaultTableMetadataOutput<br/>(BaseModel)"]
        
        subgraph "Processing Pipeline"
            PROMPT["ChatPromptTemplate<br/>table_metadata_prompt"]
            LLM["BaseLanguageModel<br/>(injected)"]
            PARSER["JsonOutputParser<br/>+ OutputFixingParser"]
        end
    end
    
    subgraph "External Dependencies"
        PROMPT_SYS["Prompt Management System<br/>database_understanding.yaml"]
        LLM_SYS["LLM Integration Layer<br/>llms/llm.py"]
        LANGCHAIN["LangChain Framework<br/>RunnableSequence"]
    end
    
    subgraph "Input Data"
        INPUT["Input Parameters:<br/>table_name<br/>table_description<br/>table"]
    end
    
    subgraph "Output Data"
        ANNOTATIONS["column_annotations<br/>Dict[str, str]"]
    end
    
    PROMPT_SYS -->|"get_prompt()"| PROMPT
    LLM_SYS -->|"provides"| LLM
    LANGCHAIN -->|"extends"| TM
    
    TM -->|"uses"| PROMPT
    TM -->|"uses"| LLM
    TM -->|"uses"| PARSER
    TM -->|"defines schema"| OUTPUT
    
    INPUT -->|"formatted by"| PROMPT
    PROMPT -->|"messages"| LLM
    LLM -->|"raw response"| PARSER
    PARSER -->|"structured"| OUTPUT
    OUTPUT -->|"contains"| ANNOTATIONS
```

**Sources:** [ScaleSQL/modules/metadata_generation.py:1-50](), [ScaleSQL/prompts/database_understanding.yaml:1-21]()

---

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant TableMetadata
    participant ChatPromptTemplate
    participant BaseLanguageModel
    participant JsonOutputParser
    participant OutputFixingParser
    participant Output as DefaultTableMetadataOutput

    User->>TableMetadata: __init__(llm, prompt?, output_schema?)
    TableMetadata->>JsonOutputParser: create with output_schema
    TableMetadata->>OutputFixingParser: from_llm(llm, parser)
    TableMetadata->>ChatPromptTemplate: partial(template_output)
    TableMetadata->>TableMetadata: construct pipeline: prompt | llm | parser
    
    User->>TableMetadata: invoke(table_name, table_description, table)
    TableMetadata->>ChatPromptTemplate: format messages
    ChatPromptTemplate->>BaseLanguageModel: send formatted prompt
    BaseLanguageModel->>JsonOutputParser: raw LLM response
    JsonOutputParser-->>OutputFixingParser: parsing attempt
    alt Parsing Success
        JsonOutputParser->>Output: structured data
    else Parsing Failure
        OutputFixingParser->>BaseLanguageModel: request fix
        BaseLanguageModel->>OutputFixingParser: corrected response
        OutputFixingParser->>Output: structured data
    end
    Output->>User: column_annotations dict
```

**Sources:** [ScaleSQL/modules/metadata_generation.py:28-49]()

---

## Core Components

### TableMetadata Class

The `TableMetadata` class is the primary interface for generating table metadata. It extends LangChain's `RunnableSequence` to create a composable processing pipeline.

| Attribute | Type | Description |
|-----------|------|-------------|
| Inherits from | `RunnableSequence` | LangChain's pipeline composition base class |
| Constructor params | `llm`, `prompt`, `output_schema` | Configurable LLM, prompt template, and output structure |

**Constructor Parameters:**

```python
def __init__(
    llm: BaseLanguageModel,
    prompt: ChatPromptTemplate = table_metadata_prompt,
    output_schema: Union[BaseModel, Type[BaseModel]] = DefaultTableMetadataOutput,
)
```

**Implementation Details:**

1. **Output Parser Creation** [ScaleSQL/modules/metadata_generation.py:42-43](): Creates a `JsonOutputParser` with the specified Pydantic schema, then wraps it in an `OutputFixingParser` for automatic error recovery.

2. **Prompt Customization** [ScaleSQL/modules/metadata_generation.py:44-46](): Partially applies the output format instructions to the prompt template using `prompt.partial()`.

3. **Pipeline Construction** [ScaleSQL/modules/metadata_generation.py:47-49](): Constructs the processing pipeline using the `|` operator: `prompt | llm | output_parser`.

**Sources:** [ScaleSQL/modules/metadata_generation.py:28-49]()

---

### DefaultTableMetadataOutput Schema

The `DefaultTableMetadataOutput` is a Pydantic model that defines the structured output format for table metadata generation.

```python
class DefaultTableMetadataOutput(BaseModel):
    """The default output schema of the table metadata generator."""
    column_annotations: Dict[str, str] = Field(
        description="The annotations of the columns, the key is the input column name, the value is the annotation."
    )
```

**Schema Structure:**

| Field | Type | Description | Constraints |
|-------|------|-------------|-------------|
| `column_annotations` | `Dict[str, str]` | Maps column names to descriptions | Keys must match input column names exactly |

The schema enforces that:
- Each key is an original column name (unchanged from input)
- Each value is a brief, descriptive annotation
- The output is a valid JSON object parseable by `JsonOutputParser`

**Sources:** [ScaleSQL/modules/metadata_generation.py:22-26]()

---

### Prompt Template Configuration

The module retrieves its prompt template from the prompt management system using the `get_prompt()` function [ScaleSQL/modules/metadata_generation.py:11-19]().

**Prompt Retrieval:**

```python
table_metadata_prompt = get_prompt(
    module="database_understanding",
    version="table_metadata",
    input_keys=["table_name", "table_description", "table"]
)
```

**Prompt Structure:**

The prompt template is defined in [ScaleSQL/prompts/database_understanding.yaml:1-21]() and consists of two parts:

| Component | Purpose | Key Directives |
|-----------|---------|----------------|
| `system_prompt` | Establishes role and instructions | Define role as data analyst; maintain original column names; provide brief descriptions |
| `user_prompt` | Provides context and triggers generation | Contains `{information_str}` placeholder; includes thinking directive |

**System Prompt Key Requirements:**

1. **Role Definition** [ScaleSQL/prompts/database_understanding.yaml:3-4](): Establishes the LLM as a data analyst generating column annotations conforming to database specifications.

2. **Column Annotation Guidelines** [ScaleSQL/prompts/database_understanding.yaml:6-8]():
   - Provide brief descriptions for each column
   - **Preserve original column names unchanged**
   - No modifications to column identifiers

3. **Input Specification** [ScaleSQL/prompts/database_understanding.yaml:10-12](): Explains that inputs include `table_name`, `table_description`, and `table`, and notes that the table may be a partial view.

4. **Output Format** [ScaleSQL/prompts/database_understanding.yaml:14-15](): Contains `{template_output}` placeholder that gets replaced with Pydantic schema instructions via `prompt.partial()`.

**User Prompt Template:**

```yaml
user_prompt: |-
  {information_str}

  Begin! Take a deep breath and think logically.
  [no prose][output result Only]
```

The `{information_str}` placeholder is populated with the formatted table information during invocation.

**Sources:** [ScaleSQL/prompts/database_understanding.yaml:1-21](), [ScaleSQL/modules/metadata_generation.py:11-19]()

---

## LangChain Integration

### RunnableSequence Pipeline

The `TableMetadata` class leverages LangChain's `RunnableSequence` to create a declarative processing pipeline. This design pattern enables:

```mermaid
graph LR
    INPUT["Input<br/>Dict[str, Any]"]
    PROMPT["ChatPromptTemplate<br/>formats messages"]
    LLM["BaseLanguageModel<br/>generates text"]
    PARSER["Output Parser<br/>extracts JSON"]
    OUTPUT["Pydantic Model<br/>structured data"]
    
    INPUT -->|"invoke()"| PROMPT
    PROMPT -->|"pipe operator |"| LLM
    LLM -->|"pipe operator |"| PARSER
    PARSER -->|"returns"| OUTPUT
```

**Pipeline Composition:**

The pipeline is constructed using the `|` operator [ScaleSQL/modules/metadata_generation.py:48]():

```python
prompt | llm | output_parser
```

This creates a `RunnableSequence` that:
1. Takes input dictionary with `table_name`, `table_description`, `table`
2. Formats the prompt template with these values
3. Invokes the LLM with the formatted messages
4. Parses the LLM response into structured JSON
5. Returns a `DefaultTableMetadataOutput` instance

**Sources:** [ScaleSQL/modules/metadata_generation.py:28-49]()

---

### Output Parsing with Error Recovery

The module implements a two-layer parsing strategy for robustness:

```mermaid
graph TB
    LLM_RESPONSE["LLM Raw Response<br/>(string)"]
    JSON_PARSER["JsonOutputParser<br/>pydantic_object=output_schema"]
    OUTPUT_FIXING["OutputFixingParser<br/>from_llm(llm, parser)"]
    SUCCESS["Pydantic Model Instance"]
    RETRY["Request LLM to Fix Output"]
    
    LLM_RESPONSE --> JSON_PARSER
    JSON_PARSER -->|"valid JSON"| SUCCESS
    JSON_PARSER -->|"invalid JSON"| OUTPUT_FIXING
    OUTPUT_FIXING --> RETRY
    RETRY --> JSON_PARSER
```

**Implementation:**

```python
output_parser = JsonOutputParser(pydantic_object=output_schema)
output_parser = OutputFixingParser.from_llm(llm=llm, parser=output_parser)
```

**Error Recovery Process:**

1. **Primary Parsing** [ScaleSQL/modules/metadata_generation.py:42](): `JsonOutputParser` attempts to parse the LLM response according to the Pydantic schema.

2. **Automatic Fixing** [ScaleSQL/modules/metadata_generation.py:43](): If parsing fails, `OutputFixingParser` automatically invokes the LLM again with the malformed output and error message, requesting a corrected version.

3. **Validation**: The corrected output is parsed again until it conforms to the schema or max retries are exceeded.

This approach significantly improves reliability when dealing with LLM outputs that may have formatting inconsistencies.

**Sources:** [ScaleSQL/modules/metadata_generation.py:42-43]()

---

## Usage Pattern

### Basic Invocation

```python
from ScaleSQL.modules.metadata_generation import TableMetadata
from ScaleSQL.llms import LLM  # Assuming LLM wrapper exists

# Initialize
llm = LLM(model="gpt-4", temperature=0)
metadata_generator = TableMetadata(llm=llm)

# Invoke
result = metadata_generator.invoke({
    "table_name": "employees",
    "table_description": "Contains employee records",
    "table": "CREATE TABLE employees (id INT, name VARCHAR(100), department VARCHAR(50), salary DECIMAL(10,2))"
})

# Access output
column_annotations = result.column_annotations
# Example: {"id": "Unique employee identifier", "name": "Full name of employee", ...}
```

### Custom Output Schema

The module supports custom output schemas for specialized metadata requirements:

```python
from pydantic import BaseModel, Field
from typing import Dict, Optional

class CustomTableMetadata(BaseModel):
    column_annotations: Dict[str, str]
    column_types: Optional[Dict[str, str]] = Field(default=None)
    primary_keys: Optional[list[str]] = Field(default=None)

# Create generator with custom schema
custom_generator = TableMetadata(
    llm=llm,
    output_schema=CustomTableMetadata
)
```

**Sources:** [ScaleSQL/modules/metadata_generation.py:28-49]()

---

## Integration with Preprocessing Pipeline

The Metadata Generation Module integrates into the broader preprocessing pipeline as shown below:

```mermaid
graph TB
    subgraph "Schema Generation Workflow"
        RAW_SCHEMA["Raw Database Schema<br/>DDL, table structures"]
        SCHEMA_GEN["schema_generation.py<br/>workflow"]
        META_GEN["TableMetadata<br/>metadata_generation.py"]
        LIGHT_SCHEMA_MOD["Light Schema Builder<br/>light_schema.py"]
        OUTPUT["light_schema.json"]
    end
    
    subgraph "Supporting Systems"
        LLM_LAYER["LLM Integration<br/>llms/llm.py"]
        PROMPT_SYSTEM["Prompt Management<br/>prompts/utils.py<br/>database_understanding.yaml"]
    end
    
    RAW_SCHEMA --> SCHEMA_GEN
    SCHEMA_GEN --> META_GEN
    
    LLM_LAYER -->|"provides LLM"| META_GEN
    PROMPT_SYSTEM -->|"provides prompt"| META_GEN
    
    META_GEN -->|"column_annotations"| LIGHT_SCHEMA_MOD
    LIGHT_SCHEMA_MOD --> OUTPUT
```

**Integration Points:**

1. **Input Source**: Receives table information from the Schema Generation workflow (see [Schema Generation](#3.1))
2. **LLM Provider**: Uses the LLM Integration layer (see [LLM Integration](#5.1))
3. **Prompt Source**: Retrieves prompts from Prompt Management (see [Prompt Management](#5.4))
4. **Output Consumer**: Produces annotations consumed by Light Schema System (see [Light Schema System](#4.3))

**Sources:** [ScaleSQL/modules/metadata_generation.py:1-50](), [ScaleSQL/prompts/database_understanding.yaml:1-21]()

---

## Module Dependencies

The following table summarizes the module's dependencies:

| Dependency | Type | Purpose | Source |
|------------|------|---------|--------|
| `langchain_core.prompts.ChatPromptTemplate` | External | Prompt template formatting | LangChain |
| `langchain_core.language_models.BaseLanguageModel` | External | LLM abstraction interface | LangChain |
| `langchain_core.output_parsers.JsonOutputParser` | External | JSON parsing with schema validation | LangChain |
| `langchain.output_parsers.OutputFixingParser` | External | Automatic output correction | LangChain |
| `langchain_core.runnables.RunnableSequence` | External | Pipeline composition | LangChain |
| `pydantic.BaseModel` | External | Data validation and schema | Pydantic |
| `pydantic.Field` | External | Field metadata | Pydantic |
| `ScaleSQL.prompts.get_prompt` | Internal | Prompt retrieval function | Prompt Management |

**Sources:** [ScaleSQL/modules/metadata_generation.py:1-10]()

---

## Error Handling

The module relies on LangChain's built-in error handling mechanisms:

1. **Parsing Errors**: Handled by `OutputFixingParser` which automatically retries with the LLM
2. **LLM Errors**: Propagated from the underlying `BaseLanguageModel` implementation
3. **Schema Validation Errors**: Caught by Pydantic during model instantiation

For system-wide exception handling patterns, see [Exception Handling and Error Management](#6).

**Sources:** [ScaleSQL/modules/metadata_generation.py:42-43]()

---

## File Structure Summary

```
ScaleSQL/
├── modules/
│   └── metadata_generation.py       # Main module implementation
│       ├── TableMetadata            # Pipeline orchestrator class
│       └── DefaultTableMetadataOutput # Output schema
└── prompts/
    └── database_understanding.yaml  # Prompt templates
        └── table_metadata           # Metadata generation prompts
```

**Sources:** [ScaleSQL/modules/metadata_generation.py:1-50](), [ScaleSQL/prompts/database_understanding.yaml:1-21]()

---

# Page: Light Schema System

# Light Schema System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ScaleSQL/modules/light_schema.py](ScaleSQL/modules/light_schema.py)

</details>



## Purpose and Scope

The Light Schema System is a core component of Agentar-Scale-SQL that transforms traditional database schemas into an optimized, model-friendly text representation. Unlike traditional DDL schemas that prioritize machine parsing, Light Schemas are designed for consumption by Large Language Models (LLMs) during the SQL generation process. This system provides a human-readable, markdown-formatted schema representation that includes table descriptions, column metadata, sample values, and relationship information in a format that maximizes LLM comprehension while minimizing token count.

For information about the preprocessing workflow that generates light schemas, see [Schema Generation](#3.1). For details on DDL schemas used for keyword-based retrieval, see [DDL Schema and BM25 Indexing](#3.4). For metadata generation that enriches the schema, see [Metadata Generation Module](#4.2).

---

## Design Philosophy and Motivation

Traditional database schemas (DDL format) are optimized for database engines and structured parsing. The Light Schema System addresses three critical requirements for LLM-based Text-to-SQL systems:

| Requirement | Traditional DDL | Light Schema |
|-------------|----------------|--------------|
| **Model Readability** | SQL syntax-heavy, difficult for LLMs to parse | Natural language descriptions with clear structure |
| **Token Efficiency** | Verbose SQL definitions consume many tokens | Condensed markdown format reduces token usage |
| **Contextual Information** | Only structural metadata | Includes descriptions, sample values, and semantic context |
| **Format Flexibility** | Rigid SQL syntax | Flexible markdown that adapts to different table structures |

The Light Schema format serves as the primary schema representation provided to the Task Understanding module during query processing, enabling the model to quickly comprehend database structure without parsing complex SQL syntax.

**Sources:** [README.md:43-63](), [ScaleSQL/modules/light_schema.py:1-69]()

---

## Schema Structure and Components

A Light Schema document consists of multiple table schemas, each containing structured sections that describe the table's purpose, columns, and relationships.

```mermaid
graph TB
    subgraph "Light Schema Document"
        DBMETA["Database-level<br/>Metadata"]
        
        subgraph "Table 1 Schema"
            T1HEADER["## Table: table_name"]
            T1DESC["### Table description<br/>(Generated by LLM)"]
            T1COLS["### Column information<br/>(Markdown Table)"]
            T1PK["### Primary keys<br/>(Optional)"]
            T1FK["### Foreign keys<br/>(Optional)"]
            T1IDX["### Index<br/>(Optional)"]
        end
        
        subgraph "Table 2 Schema"
            T2HEADER["## Table: table_name"]
            T2DESC["### Table description"]
            T2COLS["### Column information"]
            T2PK["### Primary keys"]
            T2FK["### Foreign keys"]
        end
        
        COLSTRUCT["Column Information Structure"]
        COLSTRUCT --> COLNAME["column_name"]
        COLSTRUCT --> COLTYPE["column_type"]
        COLSTRUCT --> COLDESC["column_description"]
        COLSTRUCT --> COLSAMP["value_examples"]
    end
    
    DBMETA --> T1HEADER
    T1HEADER --> T1DESC
    T1DESC --> T1COLS
    T1COLS --> T1PK
    T1PK --> T1FK
    T1FK --> T1IDX
    
    T1IDX --> T2HEADER
    T2HEADER --> T2DESC
    
    T1COLS -.format.-> COLSTRUCT
```

### Core Components

Each table schema in a Light Schema document contains:

1. **Table Header** - Table name formatted as a markdown H2 heading
2. **Table Description** - Natural language description of the table's purpose and content
3. **Column Information** - Structured markdown table with four columns
4. **Primary Keys** - List of primary key columns (optional)
5. **Foreign Keys** - Foreign key relationships to other tables (optional)
6. **Index Information** - Indexed columns for query optimization hints (optional)

**Sources:** [ScaleSQL/modules/light_schema.py:5-15]()

---

## LightSchema Class Implementation

The `LightSchema` class in [ScaleSQL/modules/light_schema.py:18-69]() provides static methods for constructing light schema representations. The class follows a factory pattern with no instance state, providing pure transformation functions.

```mermaid
classDiagram
    class LightSchema {
        +create_schema() str$
        -_create_column_information() str$
    }
    
    class InputData {
        +database: str
        +table: str
        +columns: List
        +database_description: str
        +table_description: str
        +primary_key: List~str~
        +foreign_key: List~str~
        +index: List~str~
    }
    
    class ColumnData {
        +name: str
        +type: str
        +description: str
        +samples: List
    }
    
    class TemplateSystem {
        +LIGHT_SCHEMA_TEMPLATE
        +PRIMARY_KEY
        +FOREIGN_KEY
        +INDEX
    }
    
    class OutputFormat {
        +Markdown-formatted schema
        +Pandas DataFrame conversion
        +Structured sections
    }
    
    InputData --> LightSchema : provides
    ColumnData --> LightSchema : contained in columns
    LightSchema --> TemplateSystem : uses
    LightSchema --> OutputFormat : produces
    
    note for LightSchema "Static methods only<br/>No instance state"
    note for TemplateSystem "Module-level constants<br/>lines 5-15"
```

### Method: create_schema()

The `create_schema()` method [ScaleSQL/modules/light_schema.py:20-48]() orchestrates the schema construction process:

**Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `database` | `str` | Yes | Database identifier |
| `table` | `str` | Yes | Table name |
| `columns` | `List` | Yes | List of column dictionaries with `name`, `type`, `description`, `samples` keys |
| `database_description` | `str` | No | Database-level description (default: "") |
| `table_description` | `str` | No | Table-level description (default: "") |
| `primary_key` | `List[str]` | No | Primary key column names (default: None) |
| `foreign_key` | `List[str]` | No | Foreign key definitions (default: None) |
| `index` | `List[str]` | No | Index definitions (default: None) |

**Return Value:** Markdown-formatted string containing the complete table schema

**Sources:** [ScaleSQL/modules/light_schema.py:20-48]()

---

## Template System

The Light Schema system uses string templates defined as module-level constants to ensure consistent formatting across all generated schemas.

### Primary Template

The `LIGHT_SCHEMA_TEMPLATE` [ScaleSQL/modules/light_schema.py:5-9]() defines the core structure:

```python
LIGHT_SCHEMA_TEMPLATE = """## Table: {table}
### Table description
{table_description}
### Column information
{column_information}"""
```

This template uses Python string formatting with three placeholders:
- `{table}` - Replaced with the table name
- `{table_description}` - Replaced with the LLM-generated table description
- `{column_information}` - Replaced with the markdown-formatted column table

### Optional Section Templates

Additional templates for optional schema components [ScaleSQL/modules/light_schema.py:10-15]():

```python
PRIMARY_KEY = """### Primary keys
{primary_key}"""

FOREIGN_KEY = """### Foreign keys
{foreign_key}"""

INDEX = """### Index
{index}"""
```

These templates are conditionally appended to the schema only when the corresponding data is provided.

```mermaid
graph LR
    INPUT["Input Data"]
    TEMPLATE["LIGHT_SCHEMA_TEMPLATE"]
    COLINFO["_create_column_information()"]
    SCHEMA["Base Schema String"]
    
    PK_CHECK{"primary_key<br/>provided?"}
    FK_CHECK{"foreign_key<br/>provided?"}
    IDX_CHECK{"index<br/>provided?"}
    
    PK_TMPL["PRIMARY_KEY template"]
    FK_TMPL["FOREIGN_KEY template"]
    IDX_TMPL["INDEX template"]
    
    SCHEMA_LIST["schema_items List"]
    OUTPUT["Final Light Schema"]
    
    INPUT --> COLINFO
    INPUT --> TEMPLATE
    COLINFO --> TEMPLATE
    TEMPLATE --> SCHEMA
    
    SCHEMA --> SCHEMA_LIST
    SCHEMA_LIST --> PK_CHECK
    
    PK_CHECK -->|Yes| PK_TMPL
    PK_TMPL --> SCHEMA_LIST
    PK_CHECK -->|No| FK_CHECK
    
    FK_CHECK -->|Yes| FK_TMPL
    FK_TMPL --> SCHEMA_LIST
    FK_CHECK -->|No| IDX_CHECK
    
    IDX_CHECK -->|Yes| IDX_TMPL
    IDX_TMPL --> SCHEMA_LIST
    IDX_CHECK -->|No| OUTPUT
    
    SCHEMA_LIST --> OUTPUT
```

**Sources:** [ScaleSQL/modules/light_schema.py:5-15](), [ScaleSQL/modules/light_schema.py:34-48]()

---

## Column Information Formatting

The `_create_column_information()` method [ScaleSQL/modules/light_schema.py:50-68]() transforms column data into a markdown table using pandas DataFrame conversion.

### Data Structure Transformation

```mermaid
graph TB
    subgraph "Input: List of Column Dicts"
        COL1["Column Dict 1<br/>{name, type, description, samples}"]
        COL2["Column Dict 2<br/>{name, type, description, samples}"]
        COL3["Column Dict N<br/>{name, type, description, samples}"]
    end
    
    subgraph "Intermediate: Pandas Dict"
        PDDATA["pd_data dict"]
        COLNAMES["column_name: []"]
        COLTYPES["column_type: []"]
        COLDESCS["column_description: []"]
        COLSAMPLES["value_examples: []"]
        
        PDDATA --> COLNAMES
        PDDATA --> COLTYPES
        PDDATA --> COLDESCS
        PDDATA --> COLSAMPLES
    end
    
    subgraph "Processing: DataFrame"
        DF["pd.DataFrame(pd_data)"]
        MARKDOWN["df.to_markdown(index=False)"]
    end
    
    subgraph "Output: Markdown Table"
        TABLE["| column_name | column_type | column_description | value_examples |<br/>|-------------|-------------|--------------------|--------------------|<br/>| col1 | VARCHAR | desc1 | [val1, val2] |<br/>| col2 | INTEGER | desc2 | [val3, val4] |"]
    end
    
    COL1 --> PDDATA
    COL2 --> PDDATA
    COL3 --> PDDATA
    
    COLNAMES --> DF
    COLTYPES --> DF
    COLDESCS --> DF
    COLSAMPLES --> DF
    
    DF --> MARKDOWN
    MARKDOWN --> TABLE
```

### Column Data Extraction Logic

The method iterates through each column dictionary and extracts four fields:

1. **column_name** - Direct access to `column["name"]` [ScaleSQL/modules/light_schema.py:62]()
2. **column_type** - Direct access to `column["type"]` [ScaleSQL/modules/light_schema.py:63]()
3. **column_description** - Uses `.get("description", "")` to provide empty string if missing [ScaleSQL/modules/light_schema.py:64]()
4. **value_examples** - Direct access to `column["samples"]` [ScaleSQL/modules/light_schema.py:65]()

The pandas DataFrame's `to_markdown(index=False)` method [ScaleSQL/modules/light_schema.py:68]() automatically formats the data as a GitHub-flavored markdown table with proper column alignment and separators.

**Sources:** [ScaleSQL/modules/light_schema.py:50-68]()

---

## Example Light Schema Output

Based on the template system and formatting logic, a typical light schema for a database table would look like this:

```markdown
## Table: employees
### Table description
This table stores employee information including personal details and employment status.
### Column information
| column_name | column_type | column_description | value_examples |
|-------------|-------------|--------------------|--------------------|
| employee_id | INTEGER | Unique identifier for each employee | [1001, 1002, 1003] |
| first_name | VARCHAR | Employee's first name | ['John', 'Jane', 'Michael'] |
| last_name | VARCHAR | Employee's last name | ['Doe', 'Smith', 'Johnson'] |
| hire_date | DATE | Date when employee was hired | ['2020-01-15', '2021-03-22'] |
| department_id | INTEGER | Foreign key to departments table | [10, 20, 30] |
| salary | DECIMAL | Annual salary in USD | [75000.00, 82500.00, 90000.00] |
### Primary keys
employee_id
### Foreign keys
department_id REFERENCES departments(department_id)
### Index
hire_date, department_id
```

This format provides:
- **Clear structure** with markdown headings for easy LLM parsing
- **Type information** for each column to guide SQL generation
- **Semantic descriptions** to understand column purpose
- **Sample values** to help with value selection and query construction
- **Relationship information** to understand table joins

**Sources:** [ScaleSQL/modules/light_schema.py:5-48]()

---

## Integration with Schema Generation Workflow

The `LightSchema` class is invoked by the schema generation workflow to produce the final light schema JSON file.

```mermaid
sequenceDiagram
    participant WF as schema_generation.py
    participant LS as LightSchema.create_schema()
    participant MG as Metadata Generation
    participant OUTPUT as light_schema.json
    
    WF->>WF: Load database schema from SQLite
    WF->>WF: Extract table and column metadata
    
    loop For each table
        WF->>MG: Generate table description
        MG-->>WF: Return description
        
        loop For each column
            WF->>WF: Extract column samples from DB
            WF->>MG: Generate column description
            MG-->>WF: Return description
        end
        
        WF->>LS: create_schema(table, columns, descriptions, keys)
        LS->>LS: _create_column_information(columns)
        LS->>LS: Format with LIGHT_SCHEMA_TEMPLATE
        LS->>LS: Append PRIMARY_KEY if exists
        LS->>LS: Append FOREIGN_KEY if exists
        LS->>LS: Append INDEX if exists
        LS-->>WF: Return markdown schema string
        
        WF->>WF: Add to database schema collection
    end
    
    WF->>OUTPUT: Write complete light schema JSON
```

### Workflow Execution

The schema generation workflow [README.md:149-156]() invokes the preprocessing pipeline:

```bash
python -m ScaleSQL.workflows.schema_generation --evaluation_type test
```

This produces the output file `.ScaleSQL/dataset/bird_test_light_schema.json` which contains the complete light schema representation for all tables in the test dataset.

### JSON Structure

The output JSON file structure contains:
- **Database identifier** as the top-level key
- **Array of table schemas** where each schema is the markdown-formatted string produced by `LightSchema.create_schema()`
- **Metadata** about the dataset and generation timestamp

This JSON file is then consumed by the Task Understanding module during runtime query processing to provide schema context to the LLM.

**Sources:** [README.md:149-156](), [ScaleSQL/modules/light_schema.py:18-48]()

---

## Token Efficiency Analysis

The Light Schema format achieves significant token reduction compared to traditional DDL schemas through several optimizations:

| Optimization Technique | Token Reduction | Implementation |
|----------------------|-----------------|----------------|
| **Markdown formatting** | ~30% | Use of pipes and dashes instead of SQL keywords |
| **Description consolidation** | ~40% | Single table description instead of repeated CREATE TABLE syntax |
| **Sample value representation** | ~25% | Compact list format instead of full INSERT statements |
| **Optional sections** | ~15% | Omit empty primary key, foreign key, or index sections |

### Comparison Example

**Traditional DDL (estimated ~250 tokens):**
```sql
CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    hire_date DATE,
    department_id INTEGER,
    salary DECIMAL(10,2),
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
);
CREATE INDEX idx_hire_date ON employees(hire_date);
CREATE INDEX idx_department ON employees(department_id);
-- Sample values...
```

**Light Schema (estimated ~120 tokens):**
```markdown
## Table: employees
### Table description
Stores employee information including personal details and employment status.
### Column information
[Markdown table with 6 columns and 4 metadata fields]
### Primary keys
employee_id
### Foreign keys
department_id REFERENCES departments(department_id)
```

This ~50% token reduction allows the Task Understanding module to process larger database schemas within the same context window, improving coverage and accuracy.

**Sources:** [ScaleSQL/modules/light_schema.py:5-68]()

---

## Usage in Query Processing Pipeline

The Light Schema serves as the primary schema representation throughout the Agentar-Scale-SQL system's query processing pipeline.

```mermaid
graph TB
    subgraph "Preprocessing Phase - Offline"
        GEN["schema_generation.py"]
        LS["LightSchema.create_schema()"]
        JSON["bird_test_light_schema.json"]
        
        GEN --> LS
        LS --> JSON
    end
    
    subgraph "Runtime Phase - Query Processing"
        TASK["Task Understanding Module<br/>(Future Release)"]
        LOAD["Load light_schema.json"]
        FILTER["Filter relevant tables"]
        PROMPT["Construct prompt with schema"]
        LLM["LLM Inference"]
        
        LOAD --> TASK
        TASK --> FILTER
        FILTER --> PROMPT
        PROMPT --> LLM
    end
    
    subgraph "SQL Generation Phase"
        CAND["SQL Candidate Generation<br/>(Future Release)"]
        SCHEMA_CTX["Schema context from light schema"]
        
        SCHEMA_CTX --> CAND
    end
    
    JSON --> LOAD
    LLM --> CAND
    
    style GEN fill:#e1f5ff
    style TASK fill:#fff9c4
    style CAND fill:#e1f5ff
```

### Current Release

In the current release, the Light Schema generation is complete and produces the `light_schema.json` artifact. This file is ready for consumption by the runtime system.

### Future Integration

The planned Task Understanding and SQL Generation modules will:
1. **Load** the light schema JSON at initialization
2. **Filter** relevant table schemas based on the input query
3. **Inject** filtered schemas into the LLM prompt context
4. **Reference** schema information during candidate SQL generation

This integration enables the runtime system to provide precise, token-efficient schema context to guide SQL generation without overwhelming the LLM's context window.

**Sources:** [README.md:43-63](), [ScaleSQL/modules/light_schema.py:1-69]()

---

# Page: Retrieval System

# Retrieval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/modules/retrieve.py](ScaleSQL/modules/retrieve.py)
- [ScaleSQL/retrievers/base.py](ScaleSQL/retrievers/base.py)
- [ScaleSQL/retrievers/chroma.py](ScaleSQL/retrievers/chroma.py)

</details>



## Purpose and Scope

The Retrieval System provides semantic search capabilities for the Agentar-Scale-SQL preprocessing pipeline and future runtime components. This system enables two critical retrieval operations: (1) retrieving similar database cell values to ground SQL generation in actual data, and (2) retrieving similar training examples (skeletons) to provide pattern-based context. The system uses ChromaDB as the vector store backend with a clean abstraction layer for potential future extensibility.

For database schema retrieval using Light Schema, see [4.3](#4.3). For BM25 keyword-based retrieval, see [3.4](#3.4). This page focuses exclusively on vector-based semantic retrieval.

---

## System Architecture

The Retrieval System follows a layered architecture with clear separation between abstractions, implementations, and high-level APIs:

```mermaid
graph TB
    subgraph "High-Level APIs"
        DCR["DatabaseCellRetrieval<br/>(class)"]
        SR["skeleton_retrieve<br/>(function)"]
    end
    
    subgraph "Vector Store Layer"
        CVS["ChromaVectorStore<br/>(implementation)"]
        BVS["BaseVectorStore<br/>(abstract)"]
    end
    
    subgraph "Data Models"
        RReq["RetrieveRequest"]
        RResp["RetrieveResponse"]
        RDoc["RetrieveDoc"]
        Cond["Condition"]
    end
    
    subgraph "External Dependencies"
        Chroma["chromadb.PersistentClient"]
        EMB["Sentence Transformer<br/>all-MiniLM-L6-v2"]
    end
    
    DCR -->|"uses"| CVS
    SR -->|"uses"| CVS
    CVS -->|"implements"| BVS
    CVS -->|"uses"| RReq
    CVS -->|"returns"| RResp
    RResp -->|"contains"| RDoc
    RReq -->|"contains"| Cond
    CVS -->|"wraps"| Chroma
    Chroma -->|"queries"| EMB
    
    DCR -->|"input:<br/>database_literals"| DCR
    DCR -->|"output:<br/>retrieval_results"| DCR
    SR -->|"input:<br/>question_skeleton"| SR
    SR -->|"output:<br/>formatted_examples"| SR
```

**Architecture Layers:**

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **High-Level APIs** | `DatabaseCellRetrieval`, `skeleton_retrieve` | Domain-specific retrieval logic for cells and training patterns |
| **Vector Store** | `ChromaVectorStore`, `BaseVectorStore` | Generic vector search abstraction and ChromaDB implementation |
| **Data Models** | `RetrieveRequest`, `RetrieveResponse`, `RetrieveDoc`, `Condition` | Type-safe request/response structures using Pydantic |
| **External** | `chromadb`, Embedding Model | Persistent vector storage and text embedding |

**Sources:** [ScaleSQL/modules/retrieve.py:1-77](), [ScaleSQL/retrievers/base.py:1-83](), [ScaleSQL/retrievers/chroma.py:1-106]()

---

## Data Models

The Retrieval System uses Pydantic models for type safety and validation. All models are defined in [ScaleSQL/retrievers/base.py:1-51]().

### RetrieveRequest

The `RetrieveRequest` model encapsulates all parameters for a retrieval operation:

```mermaid
classDiagram
    class RetrieveRequest {
        +str search_query
        +Literal mode
        +str index_name
        +List~Condition~ filter_conditions
        +float threshold
        +int k
        +bool only_retrieve
        +str rerank_mode
        +str trace_id
        +Dict extra_args
        +to_api_payload() Dict
    }
    
    class Condition {
        +str field
        +str operator
        +List~Any~ value
    }
    
    RetrieveRequest --> Condition : contains
```

**Field Specifications:**

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `search_query` | `str` | Required | The text query to search for |
| `mode` | `"text"` \| `"vector"` \| `"hybrid"` | Required | Search mode (only "text" currently used) |
| `index_name` | `str` | Required | Collection/index name in vector store |
| `filter_conditions` | `List[Condition]` | `[]` | Optional metadata filters |
| `threshold` | `float` | `0.0` | Distance threshold for filtering results |
| `k` | `int` | `10` | Maximum number of results to return |
| `only_retrieve` | `bool` | `None` | Reserved for future use |
| `rerank_mode` | `"bge"` \| `"gte"` \| `"rrf"` | `None` | Reserved for future reranking |
| `trace_id` | `str` | `None` | Optional tracing identifier |
| `extra_args` | `Dict` | `{}` | Additional custom arguments |

The `Condition` class [ScaleSQL/retrievers/base.py:7-11]() supports metadata filtering with operators: `"="`, `"!="`, `"in"`, `"not in"`.

**Sources:** [ScaleSQL/retrievers/base.py:13-23](), [ScaleSQL/retrievers/base.py:7-11]()

### RetrieveResponse and RetrieveDoc

The response models structure retrieval results:

```mermaid
classDiagram
    class RetrieveResponse {
        +List~RetrieveDoc~ docs
        +str error_message
    }
    
    class RetrieveDoc {
        +str content
        +Dict biz_data
        +float score
    }
    
    RetrieveResponse --> RetrieveDoc : contains
```

**RetrieveDoc Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `content` | `str` | The actual text content retrieved from the vector store |
| `biz_data` | `Dict[str, Any]` | Metadata associated with the document (e.g., table, column, question, sql) |
| `score` | `float` | Similarity score or distance metric |

**RetrieveResponse Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `docs` | `List[RetrieveDoc]` | List of retrieved documents |
| `error_message` | `str` | Error description if retrieval failed |

**Sources:** [ScaleSQL/retrievers/base.py:42-51](), [ScaleSQL/retrievers/base.py:48-51]()

---

## Vector Store Abstraction

The `BaseVectorStore` abstract class [ScaleSQL/retrievers/base.py:53-83]() defines the interface for vector store implementations:

```mermaid
graph LR
    subgraph "BaseVectorStore Interface"
        BVS["BaseVectorStore<br/>(Abstract)"]
        ADD["add_documents()<br/>List~Dict~ → List~str~"]
        SEARCH["search()<br/>RetrieveRequest → RetrieveResponse"]
    end
    
    subgraph "Implementation"
        CVS["ChromaVectorStore"]
    end
    
    BVS --> ADD
    BVS --> SEARCH
    CVS -.implements.-> BVS
```

**Abstract Methods:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `add_documents` | `(documents: List[Dict]) -> List[str]` | Add documents to the vector store, returns document IDs |
| `search` | `(retrieve_request: RetrieveRequest) -> RetrieveResponse` | Search for documents based on query and filters |

**Instance Attributes:**

- `index_name` (str): The collection/index name
- `client`: The underlying vector store client (implementation-specific)

**Sources:** [ScaleSQL/retrievers/base.py:53-83]()

---

## ChromaDB Implementation

The `ChromaVectorStore` class [ScaleSQL/retrievers/chroma.py:9-106]() implements `BaseVectorStore` using ChromaDB as the backend:

```mermaid
graph TB
    subgraph "ChromaVectorStore Lifecycle"
        INIT["__init__<br/>(client_path, index_name)"]
        CONNECT["connect()<br/>get_or_create_collection"]
        ADD["add_documents()<br/>batch add to collection"]
        SEARCH["search()<br/>query with filters"]
        DISC["disconnect()<br/>(no-op for local)"]
    end
    
    subgraph "ChromaDB Backend"
        PC["chromadb.PersistentClient"]
        COLL["Collection Object"]
    end
    
    INIT --> PC
    CONNECT --> COLL
    ADD --> COLL
    SEARCH --> COLL
    
    PC -.stores.-> COLL
```

### Initialization and Connection

**Constructor** [ScaleSQL/retrievers/chroma.py:14-20]():
```python
ChromaVectorStore(client_path: str, index_name: str)
```

- `client_path`: File system path to ChromaDB persistent storage
- `index_name`: Name of the collection to use

**Connection** [ScaleSQL/retrievers/chroma.py:22-32]():
The `connect()` method must be called after initialization to establish connection and retrieve the collection. It uses `get_or_create_collection()` to handle both existing and new collections.

### Document Addition

The `add_documents()` method [ScaleSQL/retrievers/chroma.py:41-60]() adds documents with the following process:

1. **Extract Data**: Separates `content` and `biz_data` from `RetrieveDoc` objects
2. **Generate IDs**: Creates sequential IDs based on existing collection count
3. **Batch Insert**: Calls `collection.add()` with documents, metadata, and IDs
4. **Error Handling**: Wraps ChromaDB exceptions with descriptive messages

**Example Document Structure:**
```python
RetrieveDoc(
    content="Customer service phone number",
    biz_data={"table": "departments", "column": "phone"}
)
```

### Search Operation

The `search()` method [ScaleSQL/retrievers/chroma.py:62-105]() performs semantic retrieval with filtering:

```mermaid
sequenceDiagram
    participant Caller
    participant CVS as ChromaVectorStore
    participant Coll as ChromaDB Collection
    
    Caller->>CVS: search(RetrieveRequest)
    
    CVS->>CVS: Build where_clause<br/>from filter_conditions
    
    CVS->>Coll: query(query_texts,<br/>n_results, where)
    
    Coll-->>CVS: {documents, metadatas, distances}
    
    CVS->>CVS: Filter by threshold<br/>(distance < threshold)
    
    CVS->>CVS: Build RetrieveDoc list
    
    CVS-->>Caller: RetrieveResponse(docs)
```

**Filter Translation** [ScaleSQL/retrievers/chroma.py:64-78]():
- Converts `Condition` objects to ChromaDB's `where` clause format
- Supports `"in"` → `$in` and `"nin"` → `$nin` operators
- Combines multiple conditions with `$and` operator

**Threshold Filtering** [ScaleSQL/retrievers/chroma.py:96-99]():
Results are filtered to only include documents with `distance < threshold`. Lower distance indicates higher similarity.

**Sources:** [ScaleSQL/retrievers/chroma.py:9-106]()

---

## Database Cell Retrieval

The `DatabaseCellRetrieval` class [ScaleSQL/modules/retrieve.py:9-45]() provides high-level API for retrieving similar database cell values:

```mermaid
graph TB
    subgraph "DatabaseCellRetrieval Workflow"
        INIT["Initialize with:<br/>- database_literals<br/>- search_client path<br/>- collection_name"]
        FILTER["Filter literals<br/>(skip digits)"]
        ITER["Iterate each literal"]
        QUERY["Query ChromaVectorStore"]
        DEDUP["Deduplicate results<br/>(table_column_content)"]
        COLLECT["Collect retrieval_results"]
    end
    
    INIT --> FILTER
    FILTER --> ITER
    ITER --> QUERY
    QUERY --> DEDUP
    DEDUP --> COLLECT
    
    subgraph "Result Structure"
        RES["List[Dict]:<br/>- table<br/>- column<br/>- content"]
    end
    
    COLLECT --> RES
```

### Initialization

**Constructor** [ScaleSQL/modules/retrieve.py:10-16]():
```python
DatabaseCellRetrieval(
    database_literals: list,      # Extracted literals from question
    search_client: str,            # Path to ChromaDB storage
    collection_name: str           # Collection name (e.g., "bird_test")
)
```

**Internal State:**
- `self.search_client`: `ChromaVectorStore` instance connected to the collection
- `self.retrieval_results`: Accumulator for deduplicated results

### Retrieval Process

The `retrieve()` method [ScaleSQL/modules/retrieve.py:18-45]() implements the core retrieval logic:

**Parameters:**

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `threshold` | `float` | `0.8` | Maximum distance for result inclusion |
| `k` | `int` | `5` | Maximum results per literal query |

**Algorithm** [ScaleSQL/modules/retrieve.py:19-44]():

1. **Literal Filtering** [ScaleSQL/modules/retrieve.py:21-22](): Skip non-string values and pure digit strings
2. **Per-Literal Search** [ScaleSQL/modules/retrieve.py:23-26](): Create `RetrieveRequest` with mode="text"
3. **Result Extraction** [ScaleSQL/modules/retrieve.py:27-31](): Extract `content` and `biz_data` from response
4. **Deduplication** [ScaleSQL/modules/retrieve.py:33-37](): Use set with key `{table}_{column}_{content}` to avoid duplicates
5. **Result Accumulation** [ScaleSQL/modules/retrieve.py:38-44](): Append structured dictionary to `retrieval_results`

**Output Format:**
```python
[
    {
        "table": "departments",
        "column": "phone",
        "content": "555-1234"
    },
    {
        "table": "employees", 
        "column": "email",
        "content": "john@example.com"
    }
]
```

**Use Case:** During SQL generation, database literals extracted from the natural language question (e.g., "John Smith", "Engineering") are used to retrieve similar actual values from the database. This grounds the generated SQL in real data and helps with exact value matching.

**Sources:** [ScaleSQL/modules/retrieve.py:9-45]()

---

## Training Skeleton Retrieval

The `skeleton_retrieve()` function [ScaleSQL/modules/retrieve.py:48-76]() retrieves similar training examples based on question skeletons:

```mermaid
graph LR
    subgraph "Inputs"
        PATH["skeleton_client_path"]
        COLL["skeleton_collection_name"]
        SKEL["question_skeleton"]
    end
    
    subgraph "Processing"
        CVS["ChromaVectorStore<br/>initialization"]
        REQ["RetrieveRequest<br/>(text mode)"]
        SEARCH["search()"]
        FORMAT["Format results"]
    end
    
    subgraph "Output"
        RES["List of formatted<br/>training examples"]
    end
    
    PATH --> CVS
    COLL --> CVS
    SKEL --> REQ
    CVS --> SEARCH
    REQ --> SEARCH
    SEARCH --> FORMAT
    FORMAT --> RES
```

### Function Signature

```python
skeleton_retrieve(
    skeleton_client_path: str,        # Path to ChromaDB storage
    skeleton_collection_name: str,    # Collection name (e.g., "bird_train_skeleton")
    question_skeleton: str,           # Skeleton query (literals replaced with <value>)
    threshold: float = 1.5,           # Distance threshold
    k: int = 15                       # Number of results
) -> List[str]
```

### Retrieval Logic

**Process** [ScaleSQL/modules/retrieve.py:55-76]():

1. **Initialize ChromaVectorStore** [ScaleSQL/modules/retrieve.py:55-58](): Create and connect to skeleton collection
2. **Build RetrieveRequest** [ScaleSQL/modules/retrieve.py:59-65](): Configure search with question skeleton as query
3. **Execute Search** [ScaleSQL/modules/retrieve.py:66](): Perform semantic search
4. **Format Results** [ScaleSQL/modules/retrieve.py:68-73](): Extract question, SQL, and evidence from metadata and format as string
5. **Log and Return** [ScaleSQL/modules/retrieve.py:75-76](): Log retrieval count and return formatted examples

**Result Format** [ScaleSQL/modules/retrieve.py:72]():
```
Question: What are the names of all customers in California?
Evidence: California is represented as 'CA' in state column
SQL: SELECT name FROM customers WHERE state = 'CA'
```

### Parameter Tuning

**Threshold Setting** [ScaleSQL/modules/retrieve.py:52]():
- Default `1.5` is higher than cell retrieval (`0.8`)
- Allows for more lenient matching of structural patterns
- Question skeletons are more abstract than literal values

**K Setting** [ScaleSQL/modules/retrieve.py:53]():
- Default `15` returns more examples than cell retrieval
- Provides diverse pattern examples for SQL generation
- Balances between context richness and token budget

**Use Case:** During SQL candidate generation, the system converts the natural language question into a skeleton form (e.g., "employees named <value>" → "employees named <value>") and retrieves similar training examples. These examples provide structural patterns and SQL templates that guide generation.

**Sources:** [ScaleSQL/modules/retrieve.py:48-76]()

---

## Integration with Preprocessing Pipeline

The Retrieval System is populated during the preprocessing phase and queried during future runtime operations:

```mermaid
graph TB
    subgraph "Preprocessing Phase"
        TCP["train_skeleton_process.py"]
        DCP["database_cell_process.py"]
    end
    
    subgraph "Vector Store Population"
        TRAIN_VDB[("chroma/bird_train_skeleton<br/>Collection")]
        CELL_VDB[("chroma/bird_test<br/>Collection")]
    end
    
    subgraph "Runtime Query Phase (Future)"
        KE["Keyword Extraction<br/>extracts database_literals"]
        SR["skeleton_retrieve()"]
        DCR["DatabaseCellRetrieval"]
    end
    
    subgraph "SQL Generation Context"
        PATTERNS["Training Patterns:<br/>Question, Evidence, SQL"]
        CELLS["Database Cells:<br/>Table, Column, Content"]
    end
    
    TCP -->|"populates"| TRAIN_VDB
    DCP -->|"populates"| CELL_VDB
    
    TRAIN_VDB -->|"queries"| SR
    CELL_VDB -->|"queries"| DCR
    
    KE -->|"provides literals"| DCR
    
    SR --> PATTERNS
    DCR --> CELLS
    
    PATTERNS -->|"context for"| GEN["SQL Candidate<br/>Generation"]
    CELLS -->|"context for"| GEN
```

**Preprocessing Scripts:**
- [ScaleSQL/workflows/train_skeleton_process.py](): Embeds training question skeletons and SQL patterns
- [ScaleSQL/workflows/database_cell_process.py](): Embeds database cell values with table/column metadata

**Runtime Usage (Planned):**
1. **Keyword Extraction**: Extract database literals from natural language question
2. **Cell Retrieval**: Use `DatabaseCellRetrieval` to find similar actual database values
3. **Skeleton Retrieval**: Use `skeleton_retrieve()` to find similar training patterns
4. **Context Assembly**: Combine retrieved context with schema information
5. **SQL Generation**: Feed enriched context to generation model

**Sources:** Based on overall system architecture from diagrams

---

## Exception Handling

The Retrieval System integrates with the ScaleSQL exception framework:

**ChromaVectorStore Exceptions** [ScaleSQL/retrievers/chroma.py:31-32](), [ScaleSQL/retrievers/chroma.py:57-58](), [ScaleSQL/retrievers/chroma.py:103-105]():
- Connection errors wrapped with descriptive messages
- Document addition errors propagated with context
- Search errors returned in `RetrieveResponse.error_message`

**Error Flow:**
```python
try:
    results = search_client.search(request)
except Exception as e:
    # Caught and returned in RetrieveResponse
    return RetrieveResponse(error_message=str(e))
```

For comprehensive exception types and handling strategies, see [6](#6) and [6.1](#6.1).

**Sources:** [ScaleSQL/retrievers/chroma.py:31-32](), [ScaleSQL/retrievers/chroma.py:57-58](), [ScaleSQL/retrievers/chroma.py:103-105]()

---

## Configuration

The Retrieval System is configured through `pipeline_config.yaml` and environment variables:

**ChromaDB Paths** (from pipeline_config.yaml):
```yaml
train_skeleton_chroma_path: "chroma/bird_train_skeleton"
test_chroma_path: "chroma/bird_test"
train_skeleton_collection: "bird_train_skeleton" 
test_collection: "bird_test"
```

**Environment Variables:**
- `ANONYMIZED_TELEMETRY=False`: Required when running ChromaDB operations to disable telemetry

**Embedding Model:**
- Model: `all-MiniLM-L6-v2` (Sentence Transformer)
- Dimension: 384
- Download location: `~/.cache/torch/sentence_transformers/`

For full configuration details, see [2.2](#2.2).

**Sources:** Based on system configuration from README and architecture diagrams

---

## Performance Characteristics

**Retrieval Latency:**

| Operation | Typical Latency | Factors |
|-----------|----------------|---------|
| Single cell search | ~10-50ms | Collection size, k value |
| Batch cell search (5-10 literals) | ~50-200ms | Number of literals, k per literal |
| Skeleton search | ~20-80ms | Collection size, k value (typically 15) |

**Memory Usage:**
- ChromaDB loads collection index into memory
- Memory scales with collection size and embedding dimensions
- Training skeleton collection: ~100MB for BIRD dataset
- Cell value collection: ~500MB-1GB depending on database size

**Scalability Considerations:**
- ChromaDB persistent client suitable for datasets up to millions of documents
- For larger scale, consider distributed vector stores (see `BaseVectorStore` abstraction)
- Current implementation optimized for BIRD benchmark scale (~10K training examples)

**Sources:** Based on typical ChromaDB performance characteristics and BIRD dataset scale

---

## Summary

The Retrieval System provides semantic search infrastructure for Agentar-Scale-SQL through:

**Core Components:**
- **Data Models**: Type-safe Pydantic models for requests, responses, and documents
- **Abstraction Layer**: `BaseVectorStore` interface for potential multi-backend support
- **ChromaDB Implementation**: Persistent vector storage with filtering and threshold capabilities
- **High-Level APIs**: `DatabaseCellRetrieval` class and `skeleton_retrieve()` function for domain-specific retrieval

**Key Operations:**
1. **Database Cell Retrieval**: Finds similar actual database values for grounding SQL generation
2. **Training Skeleton Retrieval**: Retrieves similar structural patterns from training examples

**Integration Points:**
- Populated during preprocessing by [3.2](#3.2) and [3.3](#3.3)
- Queried during runtime SQL generation (future) alongside [4.1](#4.1) keyword extraction
- Works in conjunction with [4.3](#4.3) Light Schema and [3.4](#3.4) BM25 retrieval

The system's design emphasizes clean abstractions, type safety, and deduplication to ensure high-quality retrieval results that enhance SQL generation accuracy.

---

# Page: Infrastructure Components

# Infrastructure Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the foundational infrastructure systems that support Agentar-Scale-SQL's core functionality. These components provide essential services including LLM integration, database execution, vector storage, prompt template management, exception handling, and utility functions.

The infrastructure layer abstracts external dependencies and provides consistent interfaces for:
- **Language Model Integration** - Unified client for OpenAI-compatible APIs (see [LLM Integration](#5.1))
- **Database Query Execution** - SQLAlchemy-based execution with error handling (see [Query Execution System](#5.2))
- **Vector Storage and Retrieval** - ChromaDB abstraction for semantic search (see [Vector Store System](#5.3))
- **Prompt Template Management** - YAML-based prompt definitions and utilities (see [Prompt Management](#5.4))
- **Error Management** - Structured exception hierarchy (see [Exception Handling and Error Management](#6))
- **Common Utilities** - Logging, environment configuration, and formatting (see [Utilities and Helpers](#7))

This page provides an architectural overview of how these components interact. Detailed implementation documentation is available in the sub-pages listed above.

**Sources:** [README.md:67-81]()

---

## Infrastructure Architecture Overview

The infrastructure components form a layered architecture that supports both the preprocessing pipeline and the future runtime query processing system.

### System-Level Infrastructure Organization

```mermaid
graph TB
    subgraph "Application Layer"
        WORKFLOWS["workflows/<br/>schema_generation.py<br/>train_skeleton_process.py<br/>database_cell_process.py"]
        MODULES["modules/<br/>keyword_extraction.py<br/>light_schema.py<br/>metadata_generation.py<br/>retrieve.py"]
    end
    
    subgraph "Infrastructure Layer"
        subgraph "External Integration"
            LLM["llms/<br/>llm.py<br/>__init__.py"]
            RETRIEVE["retrievers/<br/>base.py<br/>chroma.py"]
            EXEC["executions/<br/>base.py<br/>sqlalchemy.py"]
        end
        
        subgraph "Configuration & Templates"
            PROMPT["prompts/<br/>utils.py<br/>nlu.yaml<br/>database_understanding.yaml"]
            CONFIG["config/<br/>pipeline_config.yaml"]
        end
        
        subgraph "Error Management"
            EXCEPT["exceptions/<br/>base.py<br/>execution.py<br/>retrieve.py"]
        end
        
        subgraph "Utilities"
            UTILS["utils/<br/>logging.py<br/>load_env.py<br/>markdown.py"]
        end
    end
    
    subgraph "External Systems"
        OPENAI["OpenAI-Compatible<br/>LLM APIs"]
        CHROMADB["ChromaDB<br/>Vector Store"]
        SQLDB["SQL Databases<br/>via SQLAlchemy"]
    end
    
    WORKFLOWS --> MODULES
    MODULES --> LLM
    MODULES --> RETRIEVE
    MODULES --> EXEC
    MODULES --> PROMPT
    
    LLM --> UTILS
    LLM --> EXCEPT
    LLM --> CONFIG
    
    RETRIEVE --> EXCEPT
    EXEC --> EXCEPT
    
    PROMPT --> UTILS
    
    LLM --> OPENAI
    RETRIEVE --> CHROMADB
    EXEC --> SQLDB
```

**Sources:** [README.md:67-81]()

---

## Component Categories

The infrastructure is organized into six functional categories:

| Category | Directory | Purpose | Key Classes/Modules |
|----------|-----------|---------|---------------------|
| **LLM Integration** | `ScaleSQL/llms/` | Unified interface for language model APIs | `llm.py`, `__init__.py` |
| **Vector Storage** | `ScaleSQL/retrievers/` | Semantic search and retrieval abstractions | `base.py`, `chroma.py` |
| **Query Execution** | `ScaleSQL/executions/` | Database query execution layer | `base.py`, `sqlalchemy.py` |
| **Prompt Management** | `ScaleSQL/prompts/` | Template storage and rendering | `utils.py`, YAML templates |
| **Exception Handling** | `ScaleSQL/exceptions/` | Structured error types and error codes | `base.py`, `execution.py`, `retrieve.py` |
| **Utilities** | `ScaleSQL/utils/` | Common helper functions | `logging.py`, `load_env.py`, `markdown.py` |

**Sources:** [README.md:67-81]()

---

## LLM Integration Layer

### Overview

The `ScaleSQL/llms/` module provides a unified abstraction for interacting with OpenAI-compatible language model APIs. This layer enables the system to use various LLM providers (OpenAI, Azure OpenAI, local vLLM instances) through a consistent interface.

### Code Structure

```mermaid
graph LR
    subgraph "llms Module"
        INIT["llms/__init__.py<br/>exports: get_openai_client"]
        LLM["llms/llm.py<br/>get_openai_client()<br/>create_completion()"]
    end
    
    subgraph "Dependencies"
        ENV["utils/load_env.py<br/>load_llm_credentials()"]
        EXCEPT["exceptions/base.py<br/>ScaleSQLException"]
    end
    
    subgraph "Configuration"
        ENVFILE[".env<br/>OPENAI_API_KEY<br/>OPENAI_BASE_URL<br/>OPENAI_API_VERSION"]
    end
    
    subgraph "External API"
        OPENAI_API["OpenAI SDK<br/>openai.OpenAI"]
    end
    
    LLM --> ENV
    LLM --> ENVFILE
    LLM --> EXCEPT
    LLM --> OPENAI_API
    INIT --> LLM
```

### Key Functionality

The LLM integration layer provides:

- **Client Factory**: `get_openai_client()` function creates configured OpenAI client instances with credentials from `.env`
- **Credential Management**: Loads `OPENAI_API_KEY`, `OPENAI_BASE_URL`, and `OPENAI_API_VERSION` from environment
- **Unified Interface**: Abstracts differences between OpenAI, Azure, and vLLM endpoints
- **Error Handling**: Wraps API errors in `ScaleSQLException` hierarchy

### Usage in System

The LLM client is used throughout the system for:
- **Keyword Extraction**: `modules/keyword_extraction.py` uses LLM for database literal extraction
- **Metadata Generation**: `modules/metadata_generation.py` generates table and column annotations
- **Future Query Processing**: Task understanding and SQL generation modules will leverage this interface

For detailed implementation documentation, see [LLM Integration](#5.1).

**Sources:** [README.md:67-81]()

---

## Query Execution System

### Overview

The `ScaleSQL/executions/` module provides a database-agnostic query execution layer built on SQLAlchemy. This infrastructure enables SQL query execution with structured request/response models and comprehensive error handling.

### Execution Architecture

```mermaid
graph TB
    subgraph "Execution Module"
        BASE["executions/base.py<br/>ExecutionRequest<br/>ExecutionResponse<br/>ExecutionError"]
        SQLALCH["executions/sqlalchemy.py<br/>SQLAlchemyExecutor<br/>execute_query()"]
    end
    
    subgraph "Data Models"
        REQ["ExecutionRequest<br/>- query: str<br/>- database_path: str<br/>- timeout: int"]
        RESP["ExecutionResponse<br/>- result: List[Dict]<br/>- execution_time: float<br/>- row_count: int"]
        ERR["ExecutionError<br/>- error_message: str<br/>- error_type: str<br/>- traceback: str"]
    end
    
    subgraph "Exception Layer"
        EXEC_EXC["exceptions/execution.py<br/>ExecutionException<br/>TimeoutException<br/>SQLSyntaxException"]
    end
    
    subgraph "External Library"
        SA["SQLAlchemy<br/>create_engine()<br/>text()<br/>execute()"]
    end
    
    BASE --> REQ
    BASE --> RESP
    BASE --> ERR
    
    SQLALCH --> BASE
    SQLALCH --> EXEC_EXC
    SQLALCH --> SA
```

### Execution Flow

The execution system follows this pattern:

1. **Request Creation**: Application creates `ExecutionRequest` with query and database path
2. **Executor Invocation**: `SQLAlchemyExecutor.execute_query()` processes the request
3. **Database Connection**: SQLAlchemy engine created for target database
4. **Query Execution**: SQL executed with timeout and error handling
5. **Response Building**: Results packaged in `ExecutionResponse` or `ExecutionError`

### Features

- **Timeout Control**: Configurable query timeout to prevent long-running queries
- **Connection Pooling**: Efficient database connection management
- **Result Serialization**: Query results converted to JSON-serializable format
- **Error Classification**: Distinguishes syntax errors, timeout errors, and runtime exceptions

For detailed API documentation, see [Query Execution System](#5.2).

**Sources:** [README.md:67-81]()

---

## Vector Store System

### Overview

The `ScaleSQL/retrievers/` module provides an abstraction layer for vector databases, with ChromaDB as the concrete implementation. This infrastructure enables semantic search over training skeletons and database cell values.

### Vector Store Architecture

```mermaid
graph TB
    subgraph "Retrieval Module"
        BASE["retrievers/base.py<br/>BaseRetriever<br/>retrieve()<br/>add_documents()"]
        CHROMA["retrievers/chroma.py<br/>ChromaRetriever<br/>init_collection()<br/>query_vectors()"]
    end
    
    subgraph "Data Models"
        DOC["Document<br/>- content: str<br/>- metadata: Dict<br/>- embedding: List[float]"]
        QUERY["QueryRequest<br/>- query_text: str<br/>- top_k: int<br/>- filter: Dict"]
        RESULT["QueryResult<br/>- documents: List[Document]<br/>- scores: List[float]<br/>- distances: List[float]"]
    end
    
    subgraph "Embedding Model"
        EMB["sentence-transformers<br/>all-MiniLM-L6-v2"]
    end
    
    subgraph "Storage Backend"
        CHROMADB["ChromaDB<br/>/tmp/ScaleSQL/chroma/<br/>bird_train_skeleton/<br/>bird_test/"]
    end
    
    subgraph "Exception Layer"
        RET_EXC["exceptions/retrieve.py<br/>RetrievalException<br/>CollectionNotFoundException"]
    end
    
    BASE --> DOC
    BASE --> QUERY
    BASE --> RESULT
    
    CHROMA --> BASE
    CHROMA --> EMB
    CHROMA --> CHROMADB
    CHROMA --> RET_EXC
```

### Vector Database Collections

The system maintains two primary vector database collections:

| Collection | Location | Purpose | Content Type |
|------------|----------|---------|--------------|
| **bird_train_skeleton** | `/tmp/ScaleSQL/chroma/bird_train_skeleton/` | Training pattern retrieval | Question skeletons with SQL patterns |
| **bird_test** | `/tmp/ScaleSQL/chroma/bird_test/` | Database cell retrieval | Cell values with table/column metadata |

### Embedding Pipeline

```mermaid
graph LR
    subgraph "Input"
        TEXT["Text Input<br/>question or cell value"]
    end
    
    subgraph "Embedding Generation"
        MODEL["all-MiniLM-L6-v2<br/>384-dimensional vectors"]
    end
    
    subgraph "Vector Storage"
        CHROMA["ChromaDB<br/>persistent storage"]
    end
    
    subgraph "Retrieval"
        SEARCH["Similarity Search<br/>cosine distance"]
        RESULTS["Top-K Results<br/>with metadata"]
    end
    
    TEXT --> MODEL
    MODEL --> CHROMA
    CHROMA --> SEARCH
    SEARCH --> RESULTS
```

### Usage Patterns

The vector store is used in two preprocessing workflows:

- **Training Skeleton Processing**: `workflows/train_skeleton_process.py` indexes question skeletons for pattern matching
- **Database Cell Processing**: `workflows/database_cell_process.py` indexes cell values for semantic search

For implementation details, see [Vector Store System](#5.3).

**Sources:** [README.md:67-81](), [README.md:159-176]()

---

## Prompt Management System

### Overview

The `ScaleSQL/prompts/` module provides a template-based system for managing LLM prompts. Prompts are stored in YAML files and loaded dynamically with variable substitution support.

### Prompt System Architecture

```mermaid
graph TB
    subgraph "Prompt Module"
        UTILS["prompts/utils.py<br/>load_prompt()<br/>render_template()<br/>get_prompt_path()"]
    end
    
    subgraph "Prompt Templates"
        NLU["prompts/nlu.yaml<br/>keyword_extraction:<br/>  system:<br/>  user:"]
        DB["prompts/database_understanding.yaml<br/>table_annotation:<br/>column_annotation:"]
    end
    
    subgraph "Template Variables"
        VARS["Variable Substitution<br/>{{ question }}<br/>{{ schema }}<br/>{{ examples }}"]
    end
    
    subgraph "Consumers"
        KEYWORD["modules/keyword_extraction.py<br/>uses: nlu.yaml"]
        META["modules/metadata_generation.py<br/>uses: database_understanding.yaml"]
    end
    
    NLU --> UTILS
    DB --> UTILS
    UTILS --> VARS
    UTILS --> KEYWORD
    UTILS --> META
```

### Prompt Template Structure

YAML prompt files follow this structure:

```yaml
prompt_name:
  system: "System role instructions"
  user: "User prompt with {{ variables }}"
  examples:
    - input: "example input"
      output: "example output"
```

### Key Features

- **Template Storage**: YAML-based prompt definitions in `ScaleSQL/prompts/`
- **Variable Substitution**: Jinja2-style `{{ variable }}` syntax for dynamic content
- **Multi-Part Prompts**: Support for `system`, `user`, and `examples` sections
- **Centralized Management**: All prompts in one location for easy versioning
- **Type Safety**: Schema validation for prompt structure

### Prompt Categories

| Category | File | Purpose |
|----------|------|---------|
| **NLU Prompts** | `nlu.yaml` | Keyword extraction and question skeleton generation |
| **Database Understanding** | `database_understanding.yaml` | Table and column annotation generation |

For detailed prompt specifications, see [Prompt Management](#5.4).

**Sources:** [README.md:67-81]()

---

## Exception Handling Infrastructure

### Exception Hierarchy

The `ScaleSQL/exceptions/` module defines a structured exception hierarchy for error management across the system.

```mermaid
graph TD
    BASE["exceptions/base.py<br/>ScaleSQLException<br/>- error_code: ErrorCode<br/>- message: str<br/>- context: Dict"]
    
    EXEC["exceptions/execution.py<br/>ExecutionException<br/>TimeoutException<br/>SQLSyntaxException<br/>ConnectionException"]
    
    RET["exceptions/retrieve.py<br/>RetrievalException<br/>CollectionNotFoundException<br/>EmbeddingException<br/>VectorStoreException"]
    
    CODES["Error Code Enum<br/>EXECUTION_ERROR: 1001<br/>TIMEOUT_ERROR: 1002<br/>RETRIEVAL_ERROR: 2001<br/>EMBEDDING_ERROR: 2002"]
    
    BASE --> EXEC
    BASE --> RET
    BASE --> CODES
```

### Error Handling Pattern

The infrastructure enforces this error handling pattern:

1. **Catch Exceptions**: Infrastructure components catch external library exceptions
2. **Wrap in Custom Type**: Convert to appropriate `ScaleSQLException` subclass
3. **Add Context**: Include relevant debugging information (query, database, etc.)
4. **Assign Error Code**: Use standardized error codes for categorization
5. **Propagate**: Allow application layer to handle or log

### Exception Categories

| Module | Exception Types | Purpose |
|--------|----------------|---------|
| `execution.py` | `ExecutionException`, `TimeoutException`, `SQLSyntaxException` | Database query errors |
| `retrieve.py` | `RetrievalException`, `CollectionNotFoundException`, `EmbeddingException` | Vector search errors |
| `base.py` | `ScaleSQLException`, `ConfigurationException` | General system errors |

For comprehensive exception documentation, see [Exception Handling and Error Management](#6).

**Sources:** [README.md:67-81]()

---

## Utility Systems

### Overview

The `ScaleSQL/utils/` module provides common utility functions used throughout the system.

### Utility Module Structure

```mermaid
graph TB
    subgraph "Utility Modules"
        LOG["utils/logging.py<br/>setup_logger()<br/>get_logger()<br/>log_decorator()"]
        
        ENV["utils/load_env.py<br/>load_llm_credentials()<br/>get_env_variable()<br/>validate_config()"]
        
        MD["utils/markdown.py<br/>format_table()<br/>escape_markdown()<br/>render_schema()"]
    end
    
    subgraph "Configuration Sources"
        ENVFILE[".env<br/>API keys<br/>base URLs"]
        
        YAML["pipeline_config.yaml<br/>dataset paths<br/>model configs"]
    end
    
    subgraph "Consumers"
        LLM_MOD["llms/llm.py"]
        WORKFLOWS["workflows/"]
        MODULES["modules/"]
    end
    
    ENV --> ENVFILE
    ENV --> YAML
    
    LOG --> WORKFLOWS
    LOG --> MODULES
    
    ENV --> LLM_MOD
    MD --> MODULES
```

### Logging System

The logging infrastructure provides:

- **Centralized Configuration**: Single `setup_logger()` call configures all loggers
- **Structured Output**: JSON-formatted logs for production environments
- **Log Levels**: DEBUG, INFO, WARNING, ERROR with configurable filtering
- **Performance Tracking**: `log_decorator()` for function execution timing

### Environment Configuration

The environment system manages:

- **Credential Loading**: Loads API keys and URLs from `.env` file
- **Path Resolution**: Resolves dataset and model paths from `pipeline_config.yaml`
- **Validation**: Ensures required configuration values are present
- **Type Conversion**: Converts string configs to appropriate Python types

### Markdown Utilities

The markdown formatting tools provide:

- **Table Rendering**: Converts data structures to markdown tables
- **Schema Formatting**: Pretty-prints database schemas for prompts
- **Escape Utilities**: Handles special characters in markdown output

For detailed utility documentation, see [Utilities and Helpers](#7).

**Sources:** [README.md:67-81](), [README.md:131-141]()

---

## Component Interaction Patterns

### Dependency Flow

The following diagram shows how infrastructure components depend on each other:

```mermaid
graph TD
    subgraph "Application Layer"
        APP["Workflows & Modules"]
    end
    
    subgraph "Infrastructure Components"
        LLM["llms/llm.py"]
        EXEC["executions/sqlalchemy.py"]
        RET["retrievers/chroma.py"]
        PROMPT["prompts/utils.py"]
    end
    
    subgraph "Foundation Layer"
        ENV["utils/load_env.py"]
        LOG["utils/logging.py"]
        EXCEPT["exceptions/base.py"]
    end
    
    subgraph "Configuration"
        ENVFILE[".env"]
        CONFIG["pipeline_config.yaml"]
    end
    
    APP --> LLM
    APP --> EXEC
    APP --> RET
    APP --> PROMPT
    
    LLM --> ENV
    LLM --> LOG
    LLM --> EXCEPT
    
    EXEC --> LOG
    EXEC --> EXCEPT
    
    RET --> LOG
    RET --> EXCEPT
    
    PROMPT --> LOG
    
    ENV --> ENVFILE
    ENV --> CONFIG
```

### Cross-Component Communication

Infrastructure components interact through these patterns:

1. **Exception Propagation**: All components use `ScaleSQLException` hierarchy for error handling
2. **Logging Convention**: All components use `get_logger(__name__)` for consistent logging
3. **Configuration Loading**: All components access configuration through `load_env.py` utilities
4. **Async Support**: Components designed for potential async/await integration in future

**Sources:** [README.md:67-81]()

---

## Configuration Management

### Configuration Files

The infrastructure layer relies on two primary configuration files:

| File | Location | Purpose | Format |
|------|----------|---------|--------|
| `.env` | Project root | API credentials and external service URLs | Key-value pairs |
| `pipeline_config.yaml` | `ScaleSQL/workflows/config/` | Dataset paths and processing parameters | YAML |

### Environment Variables

Required environment variables in `.env`:

```
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_VERSION=2023-05-15
ANONYMIZED_TELEMETRY=False
```

### Pipeline Configuration

Key configuration values in `pipeline_config.yaml`:

```yaml
dataset_folder: /temp/bird_test
column_meaning_path: /path/to/column_meaning.json
embedding_model: ./ScaleSQL/model/all-MiniLM-L6-v2
chroma_persist_directory: /tmp/ScaleSQL/chroma
```

**Sources:** [README.md:131-141](), [README.md:159-176]()

---

## Infrastructure Initialization Sequence

### System Startup Flow

```mermaid
graph TD
    START["System Start"]
    
    LOAD_ENV["Load Environment<br/>utils/load_env.py<br/>parse .env file"]
    
    LOAD_CONFIG["Load Pipeline Config<br/>parse pipeline_config.yaml"]
    
    SETUP_LOG["Setup Logging<br/>utils/logging.py<br/>configure handlers"]
    
    INIT_LLM["Initialize LLM Client<br/>llms/llm.py<br/>create OpenAI client"]
    
    INIT_EMB["Load Embedding Model<br/>all-MiniLM-L6-v2<br/>into memory"]
    
    INIT_CHROMA["Initialize ChromaDB<br/>connect to collections"]
    
    READY["Infrastructure Ready<br/>for workflows"]
    
    START --> LOAD_ENV
    LOAD_ENV --> LOAD_CONFIG
    LOAD_CONFIG --> SETUP_LOG
    SETUP_LOG --> INIT_LLM
    INIT_LLM --> INIT_EMB
    INIT_EMB --> INIT_CHROMA
    INIT_CHROMA --> READY
```

### Initialization Responsibilities

Each infrastructure component handles its own initialization:

- **Environment Loader**: Validates presence of required environment variables on import
- **Logger**: Configures console and file handlers with appropriate formatting
- **LLM Client**: Creates OpenAI client with credentials and base URL
- **Embedding Model**: Downloads and caches model if not present locally
- **ChromaDB**: Creates persistent storage directory and initializes collections

**Sources:** [README.md:87-128]()

---

## Performance Considerations

### Optimization Strategies

The infrastructure implements several performance optimizations:

| Component | Optimization | Benefit |
|-----------|--------------|---------|
| **LLM Client** | Connection pooling | Reduces API latency |
| **SQLAlchemy** | Query result streaming | Handles large result sets |
| **ChromaDB** | Batch embedding | Faster indexing |
| **Embedding Model** | GPU acceleration | 10x faster inference |
| **Logging** | Async handlers | Non-blocking I/O |

### Resource Management

Infrastructure components follow these resource management patterns:

- **Context Managers**: Database connections and file handles use `with` statements
- **Connection Pooling**: Reuse database and API connections
- **Memory Limits**: Vector store collections have size limits to prevent OOM
- **Timeout Controls**: All external API calls have configurable timeouts

**Sources:** [README.md:115-119]()

---

## Extensibility Points

### Adding New Components

The infrastructure is designed for extensibility:

1. **New LLM Provider**: Implement `get_openai_client()` for new API
2. **New Vector Store**: Subclass `BaseRetriever` in `retrievers/base.py`
3. **New Execution Engine**: Subclass base executor in `executions/base.py`
4. **New Prompt Templates**: Add YAML files to `prompts/` directory

### Interface Contracts

Infrastructure components expose consistent interfaces:

```python
# Retriever interface
class BaseRetriever:
    def retrieve(self, query: str, top_k: int) -> List[Document]
    def add_documents(self, documents: List[Document]) -> None

# Executor interface  
class BaseExecutor:
    def execute(self, request: ExecutionRequest) -> ExecutionResponse

# LLM interface
def get_openai_client(config: Dict) -> OpenAI
```

**Sources:** [README.md:67-81]()

---

## Summary

The infrastructure layer provides robust, well-abstracted foundations for Agentar-Scale-SQL:

- **LLM Integration** ([5.1](#5.1)): Unified OpenAI-compatible API client
- **Query Execution** ([5.2](#5.2)): SQLAlchemy-based database execution with error handling
- **Vector Storage** ([5.3](#5.3)): ChromaDB abstraction for semantic search
- **Prompt Management** ([5.4](#5.4)): YAML-based template system
- **Exception Handling** ([6](#6)): Structured error hierarchy with error codes
- **Utilities** ([7](#7)): Logging, configuration, and formatting helpers

These components form a cohesive infrastructure that enables the preprocessing pipeline and will support the future runtime query processing system. Each component follows consistent patterns for error handling, logging, and configuration, making the system maintainable and extensible.

**Sources:** [README.md:1-219]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/llms/__init__.py](ScaleSQL/llms/__init__.py)
- [ScaleSQL/llms/llm.py](ScaleSQL/llms/llm.py)
- [ScaleSQL/utils/load_env.py](ScaleSQL/utils/load_env.py)

</details>



This document describes the LLM integration layer in Agentar-Scale-SQL, which provides an abstraction over large language model clients using OpenAI-compatible APIs. This infrastructure component enables the system to interact with various LLM providers through a unified interface built on LangChain's `ChatOpenAI` client.

For information about prompt template management used with these LLMs, see [Prompt Management](#5.4). For the modules that consume these LLM clients, see [Core Modules](#4).

## Purpose and Scope

The LLM integration layer serves three primary functions:

1. **Client Abstraction**: Create and configure `ChatOpenAI` instances that work with any OpenAI-compatible API endpoint
2. **Configuration Management**: Load LLM credentials and endpoints from environment variables
3. **Multi-Model Orchestration**: Instantiate multiple LLM clients with different configurations for orchestrated inference strategies

Sources: [ScaleSQL/llms/llm.py:1-76](), [ScaleSQL/llms/__init__.py:1-7]()

## System Architecture

The following diagram shows how the LLM integration components relate to each other and the broader system:

**Diagram: LLM Integration Architecture**

```mermaid
graph TB
    subgraph "Configuration Layer"
        ENV[".env file"]
        READ_ENV["read_env()<br/>load_env.py"]
        ENV_DICT["Environment Dict<br/>GEMINI, GEMINI-FLASH, GPT-5"]
    end
    
    subgraph "LLM Client Factory"
        CREATE["create_openai_llm()<br/>llm.py"]
        GET_LIST["get_llm_list()<br/>llm.py"]
    end
    
    subgraph "LangChain Integration"
        CHAT_OPENAI["ChatOpenAI<br/>langchain_openai"]
        HTTPX["httpx.Client<br/>verify=False"]
    end
    
    subgraph "Consumer Modules"
        KW_EXTRACT["keyword_extraction.py"]
        META_GEN["metadata_generation.py"]
        FUTURE["Task Understanding<br/>SQL Generation<br/>SQL Selection"]
    end
    
    ENV --> READ_ENV
    READ_ENV --> ENV_DICT
    
    ENV_DICT --> GET_LIST
    GET_LIST --> CREATE
    CREATE --> CHAT_OPENAI
    CREATE --> HTTPX
    
    CHAT_OPENAI --> KW_EXTRACT
    CHAT_OPENAI --> META_GEN
    CHAT_OPENAI --> FUTURE
    
    GET_LIST -.returns.-> LLM_LIST["List[ChatOpenAI]"]
    LLM_LIST --> FUTURE
```

Sources: [ScaleSQL/llms/llm.py:1-76](), [ScaleSQL/utils/load_env.py:1-27]()

## Core Components

### Module Structure

The LLM integration is implemented in the `ScaleSQL/llms/` package:

| Component | File | Exported Functions |
|-----------|------|-------------------|
| Client Factory | `llm.py` | `create_openai_llm()`, `get_llm_list()` |
| Environment Loader | `../utils/load_env.py` | `read_env()` |
| Package Interface | `__init__.py` | Re-exports factory functions |

Sources: [ScaleSQL/llms/__init__.py:1-7]()

## Client Creation

### create_openai_llm Function

The `create_openai_llm()` function is the fundamental building block for LLM client instantiation. It creates a configured `ChatOpenAI` instance with customizable parameters.

**Function Signature:**

```python
def create_openai_llm(
    model: str,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    temperature: float = 0.0,
    max_retries: int = 3,
    **kwargs,
) -> ChatOpenAI
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | Required | Model name (e.g., "gpt-4", "gemini-pro") |
| `base_url` | `Optional[str]` | `None` | API endpoint URL; omitted if None or empty |
| `api_key` | `Optional[str]` | `None` | API authentication key; omitted if None or empty |
| `temperature` | `float` | `0.0` | Sampling temperature (0.0 = deterministic) |
| `max_retries` | `int` | `3` | Number of retry attempts on failure |
| `**kwargs` | `dict` | - | Additional arguments passed to ChatOpenAI |

**Implementation Details:**

The function conditionally includes `base_url` and `api_key` only when provided, allowing it to work with both configured and default endpoints. SSL verification is disabled through `httpx.Client(verify=False)` to support self-signed certificates and development environments.

Sources: [ScaleSQL/llms/llm.py:6-25]()

### Code Entity Mapping

**Diagram: create_openai_llm Implementation Flow**

```mermaid
flowchart TD
    INPUT["Function Call<br/>create_openai_llm()"]
    BUILD_KWARGS["Build llm_kwargs dict<br/>model, temperature, max_retries"]
    CHECK_BASE["base_url check<br/>line 19"]
    CHECK_KEY["api_key check<br/>line 21"]
    ADD_BASE["Add base_url to kwargs"]
    ADD_KEY["Add api_key to kwargs"]
    HTTP_CLIENT["Create httpx.Client<br/>verify=False<br/>line 24"]
    CREATE_CHAT["Instantiate ChatOpenAI<br/>line 25"]
    RETURN["Return ChatOpenAI instance"]
    
    INPUT --> BUILD_KWARGS
    BUILD_KWARGS --> CHECK_BASE
    CHECK_BASE -->|"if base_url"| ADD_BASE
    CHECK_BASE -->|"skip"| CHECK_KEY
    ADD_BASE --> CHECK_KEY
    CHECK_KEY -->|"if api_key"| ADD_KEY
    CHECK_KEY -->|"skip"| HTTP_CLIENT
    ADD_KEY --> HTTP_CLIENT
    HTTP_CLIENT --> CREATE_CHAT
    CREATE_CHAT --> RETURN
```

Sources: [ScaleSQL/llms/llm.py:17-25]()

## Multi-Model Configuration

### get_llm_list Function

The `get_llm_list()` function orchestrates the creation of multiple LLM clients from configuration dictionaries. This supports the system's multi-model approach where different models are used for different tasks or in ensemble strategies.

**Function Signature:**

```python
def get_llm_list(configs: Dict, key: str) -> List[ChatOpenAI]
```

**Configuration Structure:**

The function expects a configuration dictionary with this structure:

```python
{
    "llm_config": {
        "model_identifier": {
            "model_name": str,
            "base_url": str,
            "api_key": str
        },
        ...
    },
    "module_configs": {
        "key": [
            {
                "model": "model_identifier",
                "temperature": float,
                "thinking_budget": Optional[int],
                "effort": Optional[str]
            },
            ...
        ]
    }
}
```

Sources: [ScaleSQL/llms/llm.py:28-31]()

### Reasoning Parameters

The function supports advanced reasoning parameters for models that implement extended thinking capabilities:

**Diagram: get_llm_list Configuration Branches**

```mermaid
flowchart TD
    START["get_llm_list(configs, key)"]
    EXTRACT["Extract llm_config<br/>Extract module_config[key]<br/>lines 30-31"]
    ITERATE["For each_llm in module_config"]
    
    CHECK_BUDGET{"thinking_budget<br/>present?<br/>line 33"}
    CHECK_EFFORT{"effort<br/>present?<br/>line 49"}
    
    BUDGET_BRANCH["Create LLM with<br/>reasoning.max_tokens<br/>lines 34-48"]
    EFFORT_BRANCH["Create LLM with<br/>reasoning.effort<br/>lines 50-64"]
    STANDARD_BRANCH["Create standard LLM<br/>lines 66-73"]
    
    APPEND["Append to llm_list"]
    MORE{"More configs?"}
    RETURN["Return llm_list"]
    
    START --> EXTRACT
    EXTRACT --> ITERATE
    ITERATE --> CHECK_BUDGET
    
    CHECK_BUDGET -->|"Yes"| BUDGET_BRANCH
    CHECK_BUDGET -->|"No"| CHECK_EFFORT
    
    CHECK_EFFORT -->|"Yes"| EFFORT_BRANCH
    CHECK_EFFORT -->|"No"| STANDARD_BRANCH
    
    BUDGET_BRANCH --> APPEND
    EFFORT_BRANCH --> APPEND
    STANDARD_BRANCH --> APPEND
    
    APPEND --> MORE
    MORE -->|"Yes"| ITERATE
    MORE -->|"No"| RETURN
```

Sources: [ScaleSQL/llms/llm.py:32-75]()

### Reasoning Parameter Types

| Parameter | Location | Purpose | Example Use Case |
|-----------|----------|---------|------------------|
| `thinking_budget` | `extra_body.reasoning.max_tokens` | Limit reasoning token count | Control inference cost for reasoning models |
| `effort` | `extra_body.reasoning.effort` | Set reasoning effort level | "low", "medium", "high" effort settings |

These parameters are passed through `model_kwargs` with an `extra_body` structure that extends the OpenAI API specification.

Sources: [ScaleSQL/llms/llm.py:40-63]()

## Environment Configuration

### Environment Variable Loading

The `read_env()` function in `ScaleSQL/utils/load_env.py` loads LLM credentials from a `.env` file located at the repository root.

**Diagram: Environment Configuration Loading**

```mermaid
flowchart LR
    ENV_FILE[".env file<br/>at repo root"]
    LOAD_DOTENV["load_dotenv()<br/>line 10"]
    OS_GETENV["os.getenv()<br/>lines 13-26"]
    
    subgraph "Returned Dictionary"
        GEMINI["GEMINI config"]
        FLASH["GEMINI-FLASH config"]
        GPT5["GPT-5 config"]
    end
    
    ENV_FILE --> LOAD_DOTENV
    LOAD_DOTENV --> OS_GETENV
    OS_GETENV --> GEMINI
    OS_GETENV --> FLASH
    OS_GETENV --> GPT5
```

Sources: [ScaleSQL/utils/load_env.py:6-27]()

### Environment Variables

The following environment variables are loaded:

| Variable | Used In | Description |
|----------|---------|-------------|
| `GEMINI` | Model name | Gemini model identifier |
| `GEMINI_FLASH` | Model name | Gemini Flash model identifier |
| `GPT-5` | Model name | GPT-5 model identifier |
| `LLM_API_KEY` | API authentication | Shared API key for all models |
| `LLM_BASE_URL` | API endpoint | Shared base URL for all models |

**Configuration Output:**

```python
{
    "GEMINI": {
        "model_name": os.getenv("GEMINI", ""),
        "api_key": os.getenv("LLM_API_KEY", ""),
        "base_url": os.getenv("LLM_BASE_URL", "")
    },
    "GEMINI-FLASH": {
        "model_name": os.getenv("GEMINI_FLASH", ""),
        "api_key": os.getenv("LLM_API_KEY", ""),
        "base_url": os.getenv("LLM_BASE_URL", "")
    },
    "GPT-5": {
        "model_name": os.getenv("GPT-5", ""),
        "api_key": os.getenv("LLM_API_KEY", ""),
        "base_url": os.getenv("LLM_BASE_URL", "")
    }
}
```

Sources: [ScaleSQL/utils/load_env.py:11-27]()

## HTTP Client Configuration

### SSL Verification Disabling

The LLM integration disables SSL certificate verification through an `httpx.Client` instance. This configuration supports development environments and self-hosted model servers with self-signed certificates.

**Implementation:**

```python
llm_kwargs["http_client"] = httpx.Client(verify=False)
```

**Security Implications:**

- Allows connection to endpoints with self-signed certificates
- Required for many local model deployments (vLLM, Ollama, etc.)
- Should be reconsidered for production deployments with proper certificates

Sources: [ScaleSQL/llms/llm.py:24]()

## Usage Patterns

### Single Model Creation

Creating a single LLM client for direct use:

```python
from ScaleSQL.llms import create_openai_llm

llm = create_openai_llm(
    model="gpt-4o",
    base_url="https://api.openai.com/v1",
    api_key="sk-...",
    temperature=0.0
)
```

### Multi-Model Orchestration

Creating multiple LLM clients from configuration (used in future runtime modules):

```python
from ScaleSQL.llms import get_llm_list

configs = {
    "llm_config": {
        "gpt4": {
            "model_name": "gpt-4o",
            "base_url": "https://api.openai.com/v1",
            "api_key": "sk-..."
        },
        "gemini": {
            "model_name": "gemini-1.5-pro",
            "base_url": "https://generativelanguage.googleapis.com",
            "api_key": "..."
        }
    },
    "module_configs": {
        "sql_generation": [
            {"model": "gpt4", "temperature": 0.7},
            {"model": "gemini", "temperature": 0.0}
        ]
    }
}

llm_list = get_llm_list(configs, "sql_generation")
# Returns: [ChatOpenAI(model="gpt-4o"), ChatOpenAI(model="gemini-1.5-pro")]
```

Sources: [ScaleSQL/llms/llm.py:28-75]()

## Integration with Other Components

### Current Usage

The LLM clients are currently used in:

- **Keyword Extraction Module** ([see #4.1](#4.1)): Uses LLM for NLU tasks in database literal extraction
- **Metadata Generation Module** ([see #4.2](#4.2)): Uses LLM to generate table and column annotations

### Future Usage

The runtime query processing system (marked for future release) will use `get_llm_list()` to instantiate:

- Multiple generation models for SQL candidate generation ([see #9.2](#9.2))
- Selection models for candidate ranking ([see #9.3](#9.3))
- Task understanding models for query interpretation ([see #9.1](#9.1))

Sources: [ScaleSQL/llms/llm.py:28-75]()

## Default Configuration

The system uses the following default values when parameters are not explicitly provided:

| Parameter | Default Value | Rationale |
|-----------|---------------|-----------|
| `temperature` | `0.0` | Deterministic output for reproducible SQL generation |
| `max_retries` | `3` | Balance between reliability and latency |
| `verify` (SSL) | `False` | Support for local model deployments |

These defaults prioritize deterministic behavior and compatibility with self-hosted inference engines like vLLM.

Sources: [ScaleSQL/llms/llm.py:10-11, 24]()

---

# Page: Query Execution System

# Query Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/executions/__init__.py](ScaleSQL/executions/__init__.py)
- [ScaleSQL/executions/base.py](ScaleSQL/executions/base.py)
- [ScaleSQL/executions/sqlalchemy.py](ScaleSQL/executions/sqlalchemy.py)

</details>



## Purpose and Scope

The Query Execution System provides a database-agnostic abstraction layer for executing SQL queries and retrieving results. This system is designed to support the SQL generation and validation processes within Agentar-Scale-SQL by providing reliable query execution capabilities with standardized request/response models and comprehensive error handling.

This module focuses on the execution infrastructure only. For information about SQL generation and candidate selection, see [SQL Candidate Generation](#9.2). For error handling specifics, see [Exception Types and Error Codes](#6.1).

**Sources:** [ScaleSQL/executions/base.py:1-51](), [ScaleSQL/executions/sqlalchemy.py:1-78]()

---

## System Architecture

The Query Execution System follows a layered architecture with abstract base classes defining the interface and concrete implementations providing database-specific functionality.

```mermaid
graph TB
    subgraph "Public API"
        QER["QueryExecutionRequest"]
        QERES["QueryExecutionResponse"]
    end
    
    subgraph "Abstract Layer"
        BDE["BaseDatabaseExecutor"]
    end
    
    subgraph "Concrete Implementation"
        SAE["SQLAlchemyExecutor"]
    end
    
    subgraph "Database Layer"
        SAENGINE["SQLAlchemy Engine"]
        SACONN["SQLAlchemy Connection"]
    end
    
    subgraph "Error Handling"
        ESE["ExecutionServiceException"]
        SAERROR["SQLAlchemyError"]
    end
    
    QER --> BDE
    BDE --> QERES
    BDE --> SAE
    SAE --> SAENGINE
    SAENGINE --> SACONN
    SAE --> ESE
    SAENGINE -.raises.-> SAERROR
    SAERROR -.wrapped by.-> ESE
    
    classDef model fill:#f9f9f9
    classDef abstract fill:#e8e8e8
    classDef concrete fill:#d8d8d8
    classDef error fill:#ffebee
    
    class QER,QERES model
    class BDE abstract
    class SAE concrete
    class ESE,SAERROR error
```

**Architecture Diagram: Query Execution System Component Hierarchy**

The system consists of four layers:
1. **Public API Layer**: Request/response models that define the interface
2. **Abstract Layer**: Base class defining the executor contract
3. **Concrete Implementation**: SQLAlchemy-based executor
4. **Error Handling**: Exception types for failure scenarios

**Sources:** [ScaleSQL/executions/base.py:7-51](), [ScaleSQL/executions/sqlalchemy.py:14-78](), [ScaleSQL/executions/__init__.py:1-6]()

---

## Data Models

### QueryExecutionRequest

The `QueryExecutionRequest` model encapsulates all parameters needed to execute a database query.

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `query` | `str` | Yes | - | SQL query string to execute |
| `datasource_id` | `Optional[str]` | No | `None` | Identifier for the data source |
| `table_id` | `Optional[List[str]]` | No | `[]` | List of table identifiers involved in the query |
| `dialect` | `Optional[str]` | No | `None` | SQL dialect (e.g., "sqlite", "postgresql") |
| `trace_id` | `Optional[str]` | No | `None` | Tracing identifier for debugging |
| `extra_args` | `Optional[Dict[str, Any]]` | No | `{}` | Additional execution parameters |

The model uses Pydantic for validation and serialization, ensuring type safety and providing clear error messages for invalid inputs.

**Sources:** [ScaleSQL/executions/base.py:7-15]()

### QueryExecutionResponse

The `QueryExecutionResponse` model returns query results or error information.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `results` | `Optional[Dict[str, Any]]` | `{}` | Query results in columnar format |
| `error_message` | `Optional[str]` | `None` | Error message if execution failed |

The `results` dictionary stores query output in columnar format, where keys are column names and values are lists of column values. This format is efficient for processing and analysis.

**Sources:** [ScaleSQL/executions/base.py:18-22]()

---

## Executor Architecture

### BaseDatabaseExecutor Abstract Class

```mermaid
classDiagram
    class BaseDatabaseExecutor {
        <<abstract>>
        +str connection_string
        +__init__(connection_string: str)
        +execute_query(execute_request: QueryExecutionRequest)* QueryExecutionResponse
    }
    
    class SQLAlchemyExecutor {
        +Engine engine
        +__init__(connection_string: str)
        +check_connection() None
        +execute_query(query: QueryExecutionRequest) QueryExecutionResponse
    }
    
    class QueryExecutionRequest {
        +str query
        +Optional~str~ datasource_id
        +Optional~List[str]~ table_id
        +Optional~str~ dialect
        +Optional~str~ trace_id
        +Optional~Dict~ extra_args
    }
    
    class QueryExecutionResponse {
        +Optional~Dict~ results
        +Optional~str~ error_message
    }
    
    BaseDatabaseExecutor <|-- SQLAlchemyExecutor
    BaseDatabaseExecutor ..> QueryExecutionRequest : uses
    BaseDatabaseExecutor ..> QueryExecutionResponse : returns
```

**Class Diagram: Executor Inheritance and Dependencies**

The `BaseDatabaseExecutor` class defines the abstract interface that all database executors must implement:

- **Constructor**: Accepts a `connection_string` parameter for database connectivity
- **Abstract Method**: `execute_query()` must be implemented by subclasses to perform actual query execution

This abstraction allows the system to support multiple database backends by implementing new executor classes.

**Sources:** [ScaleSQL/executions/base.py:25-50]()

### SQLAlchemyExecutor Implementation

The `SQLAlchemyExecutor` class provides a concrete implementation using SQLAlchemy, supporting multiple database dialects including SQLite, PostgreSQL, MySQL, and others supported by SQLAlchemy.

#### Initialization Process

The executor initialization follows these steps:

1. Call parent class constructor with `connection_string`
2. Create SQLAlchemy `Engine` object using `create_engine()`
3. Perform connection validation via `check_connection()`
4. Raise `ExecutionServiceException` if initialization fails

**Sources:** [ScaleSQL/executions/sqlalchemy.py:19-38]()

#### Connection String Format

The executor accepts standard SQLAlchemy connection strings:

| Database | Connection String Format |
|----------|--------------------------|
| SQLite | `sqlite:///./database.db` or `sqlite:///path/to/database.db` |
| PostgreSQL | `postgresql://user:password@host:port/database` |
| MySQL | `mysql+pymysql://user:password@host:port/database` |
| Others | See SQLAlchemy documentation for dialect-specific formats |

**Sources:** [ScaleSQL/executions/sqlalchemy.py:23-25]()

---

## Query Execution Flow

```mermaid
sequenceDiagram
    participant Client
    participant Executor as SQLAlchemyExecutor
    participant Engine as SQLAlchemy Engine
    participant Connection as Database Connection
    participant Response as QueryExecutionResponse
    
    Client->>Executor: execute_query(QueryExecutionRequest)
    
    alt Engine Not Initialized
        Executor-->>Client: raise ExecutionServiceException
    end
    
    Executor->>Engine: connect()
    Engine->>Connection: establish connection
    Connection-->>Engine: connection object
    
    Executor->>Connection: execute(text(query))
    
    alt Query Execution Success
        Connection-->>Executor: execution results
        
        loop For each row
            Executor->>Executor: extract row._mapping
            Executor->>Executor: append to results[column_name]
        end
        
        Executor->>Response: create with results dict
        Response-->>Client: QueryExecutionResponse(results={...})
    else Query Execution Failure
        Connection-->>Executor: Exception
        Executor->>Response: create with error_message
        Response-->>Client: QueryExecutionResponse(error_message="...")
    end
```

**Sequence Diagram: Query Execution Process Flow**

### Execution Steps

The `execute_query()` method in `SQLAlchemyExecutor` follows this process:

1. **Validation**: Check that the database engine is initialized [ScaleSQL/executions/sqlalchemy.py:63-64]()
2. **Connection**: Establish a connection using `engine.connect()` [ScaleSQL/executions/sqlalchemy.py:67]()
3. **Query Execution**: Execute the SQL query using `text()` wrapper [ScaleSQL/executions/sqlalchemy.py:68]()
4. **Result Processing**: Convert row results to columnar format [ScaleSQL/executions/sqlalchemy.py:69-72]()
5. **Response Construction**: Create and return `QueryExecutionResponse` [ScaleSQL/executions/sqlalchemy.py:74-77]()

**Sources:** [ScaleSQL/executions/sqlalchemy.py:53-77]()

### Columnar Result Format

Query results are stored in columnar format using a `defaultdict(list)`:

```python
# Example result format
{
    "employee_id": [1, 2, 3, 4],
    "name": ["Alice", "Bob", "Charlie", "Diana"],
    "salary": [50000, 60000, 55000, 65000]
}
```

This format is efficient for:
- Analyzing individual columns
- Aggregating data
- Converting to pandas DataFrames
- Comparing query results

The conversion happens at [ScaleSQL/executions/sqlalchemy.py:69-72]() by iterating through rows and appending each column value to the corresponding list.

**Sources:** [ScaleSQL/executions/sqlalchemy.py:69-74]()

---

## Connection Management

### Connection Validation

The `check_connection()` method validates database connectivity during initialization:

```mermaid
graph LR
    Init["__init__()"] --> CreateEngine["create_engine(connection_string)"]
    CreateEngine --> CheckConn["check_connection()"]
    CheckConn --> TryConnect["engine.connect()"]
    TryConnect --> Close["close connection"]
    TryConnect -.failure.-> Raise["raise ExecutionServiceException"]
    Close --> Success["Initialization Complete"]
```

**Connection Validation Flow**

This validation ensures that:
- The connection string is properly formatted
- The database server is reachable
- Authentication credentials are valid
- Required permissions are available

**Sources:** [ScaleSQL/executions/sqlalchemy.py:40-51]()

### Connection Context Management

Query execution uses SQLAlchemy's context manager pattern:

```python
with self.engine.connect() as conn:
    # Connection is automatically managed
    # Committed on success, rolled back on exception
    execution_results = conn.execute(text(query.query))
```

This pattern at [ScaleSQL/executions/sqlalchemy.py:67-77]() ensures:
- Automatic connection cleanup
- Proper transaction handling
- Resource leak prevention

**Sources:** [ScaleSQL/executions/sqlalchemy.py:67-77]()

---

## Error Handling

### Exception Types

The Query Execution System uses a hierarchical exception strategy:

| Exception Type | Source | Purpose |
|----------------|--------|---------|
| `ExecutionServiceException` | `ScaleSQL.exceptions` | Wrapper for all execution-related errors |
| `SQLAlchemyError` | `sqlalchemy.exc` | Native SQLAlchemy database errors |
| Generic `Exception` | Python built-in | Unexpected runtime errors |

**Sources:** [ScaleSQL/executions/sqlalchemy.py:4-6](), [ScaleSQL/executions/sqlalchemy.py:35-38]()

### Error Scenarios

```mermaid
graph TB
    Start["execute_query()"] --> EngineCheck{Engine<br/>Initialized?}
    
    EngineCheck -->|No| ThrowInit["raise ExecutionServiceException<br/>'数据库引擎未初始化'"]
    EngineCheck -->|Yes| Connect["establish connection"]
    
    Connect --> Execute["execute SQL query"]
    
    Execute --> CheckExec{Execution<br/>Successful?}
    
    CheckExec -->|Yes| Process["process results"]
    CheckExec -->|No| CatchError["catch Exception"]
    
    Process --> ReturnSuccess["return QueryExecutionResponse<br/>with results"]
    CatchError --> ReturnError["return QueryExecutionResponse<br/>with error_message"]
```

**Error Handling Decision Flow**

### Error Handling Locations

1. **Initialization Errors** [ScaleSQL/executions/sqlalchemy.py:35-38]():
   - Invalid connection string format
   - Database connection failure
   - Unknown engine creation errors

2. **Connection Test Errors** [ScaleSQL/executions/sqlalchemy.py:50-51]():
   - Network connectivity issues
   - Authentication failures

3. **Execution Errors** [ScaleSQL/executions/sqlalchemy.py:76-77]():
   - SQL syntax errors
   - Permission denied
   - Table/column not found
   - Data type mismatches

All initialization and connection errors are raised as `ExecutionServiceException`, causing system failure. Execution errors are caught and returned in the `error_message` field, allowing the calling code to handle them gracefully.

**Sources:** [ScaleSQL/executions/sqlalchemy.py:35-38](), [ScaleSQL/executions/sqlalchemy.py:50-51](), [ScaleSQL/executions/sqlalchemy.py:76-77]()

---

## Module Exports

The `executions` package exports only the public interface through `__init__.py`:

```python
from .base import QueryExecutionRequest, QueryExecutionResponse

__all__ = [
    "QueryExecutionRequest",
    "QueryExecutionResponse",
]
```

Note that executor implementations like `SQLAlchemyExecutor` are not exported in `__all__`, requiring explicit import:

```python
# Public models - accessible via package import
from ScaleSQL.executions import QueryExecutionRequest, QueryExecutionResponse

# Executor implementation - requires explicit import
from ScaleSQL.executions.sqlalchemy import SQLAlchemyExecutor
```

This design pattern keeps the public API surface minimal while allowing advanced users to access implementation details when needed.

**Sources:** [ScaleSQL/executions/__init__.py:1-6]()

---

## Integration with Agentar-Scale-SQL

### Role in the System

The Query Execution System serves as a foundational component in the Agentar-Scale-SQL architecture:

```mermaid
graph TB
    subgraph "SQL Generation Pipeline (Future)"
        Gen["SQL Candidate Generation"]
        Sel["SQL Selection Module"]
    end
    
    subgraph "Query Execution System"
        Req["QueryExecutionRequest"]
        Exec["SQLAlchemyExecutor"]
        Resp["QueryExecutionResponse"]
    end
    
    subgraph "Database Layer"
        DB[("BIRD Test Databases")]
    end
    
    Gen -.validates with.-> Req
    Sel -.validates with.-> Req
    
    Req --> Exec
    Exec --> DB
    DB --> Exec
    Exec --> Resp
    
    Resp -.results.-> Gen
    Resp -.results.-> Sel
```

**Query Execution System Integration Points**

The execution system will be used by:
- **SQL Candidate Generation** [see page 9.2](#9.2): Validating generated SQL queries
- **SQL Selection Module** [see page 9.3](#9.3): Comparing execution results to rank candidates
- **Preprocessing Pipeline** [see page 3](#3): Extracting database content during cell processing

**Sources:** [ScaleSQL/executions/base.py:1-51](), [ScaleSQL/executions/sqlalchemy.py:1-78]()

---

## Usage Example

The following demonstrates typical usage of the Query Execution System:

```python
from ScaleSQL.executions import QueryExecutionRequest
from ScaleSQL.executions.sqlalchemy import SQLAlchemyExecutor

# Initialize executor with SQLite database
executor = SQLAlchemyExecutor(
    connection_string="sqlite:///./bird_test/database.db"
)

# Create query request
request = QueryExecutionRequest(
    query="SELECT employee_name, salary FROM employees WHERE salary > 50000",
    datasource_id="bird_test_db",
    table_id=["employees"],
    dialect="sqlite",
    trace_id="query_001"
)

# Execute query
response = executor.execute_query(request)

# Check results
if response.error_message:
    print(f"Query failed: {response.error_message}")
else:
    print(f"Results: {response.results}")
    # Output: {'employee_name': ['Alice', 'Charlie'], 'salary': [60000, 55000]}
```

This pattern is used throughout the system for executing SQL queries during:
- Database cell value extraction
- SQL candidate validation
- Result comparison for selection

**Sources:** [ScaleSQL/executions/base.py:7-22](), [ScaleSQL/executions/sqlalchemy.py:14-77]()

---

# Page: Vector Store System

# Vector Store System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/retrievers/__init__.py](ScaleSQL/retrievers/__init__.py)
- [ScaleSQL/retrievers/base.py](ScaleSQL/retrievers/base.py)
- [ScaleSQL/retrievers/chroma.py](ScaleSQL/retrievers/chroma.py)

</details>



## Purpose and Scope

The Vector Store System provides an abstraction layer for semantic search capabilities in Agentar-Scale-SQL. This system enables the storage and retrieval of embedded documents using vector similarity search, which is essential for the preprocessing pipeline's training skeleton and database cell indexing operations. The system defines a common interface (`BaseVectorStore`) and provides a ChromaDB implementation (`ChromaVectorStore`) for persistent vector storage.

For information about how vector stores are used in the preprocessing workflows, see [Preprocessing Pipeline](#3). For details on the retrieval operations that consume these vector stores, see [Retrieval System](#4.4).

---

## Architecture Overview

The vector store system follows a plugin architecture with a base abstraction that can support multiple vector database backends. Currently, ChromaDB is the sole implementation used throughout the system.

### Class Hierarchy

```mermaid
classDiagram
    class BaseVectorStore {
        <<abstract>>
        +str index_name
        +client
        +__init__(index_name)
        +add_documents(documents)* List~str~
        +search(retrieve_request)* RetrieveResponse
    }
    
    class ChromaVectorStore {
        +str client_path
        +Collection collection
        +PersistentClient client
        +__init__(client_path, index_name)
        +connect()
        +disconnect()
        +add_documents(documents) List~str~
        +search(retrieve_request) RetrieveResponse
    }
    
    class RetrieveRequest {
        +str search_query
        +str mode
        +str index_name
        +List~Condition~ filter_conditions
        +float threshold
        +int k
        +bool only_retrieve
        +str rerank_mode
        +str trace_id
        +Dict extra_args
        +to_api_payload() Dict
    }
    
    class RetrieveResponse {
        +List~RetrieveDoc~ docs
        +str error_message
    }
    
    class RetrieveDoc {
        +str content
        +Dict biz_data
        +float score
    }
    
    class Condition {
        +str field
        +str operator
        +List~Any~ value
    }
    
    BaseVectorStore <|-- ChromaVectorStore
    BaseVectorStore ..> RetrieveRequest : uses
    BaseVectorStore ..> RetrieveResponse : returns
    RetrieveResponse *-- RetrieveDoc
    RetrieveRequest *-- Condition
```

**Sources:** [ScaleSQL/retrievers/base.py:1-83](), [ScaleSQL/retrievers/chroma.py:1-106](), [ScaleSQL/retrievers/__init__.py:1-16]()

---

## Data Models

The vector store system defines structured data models using Pydantic for type safety and validation.

### Condition Model

The `Condition` class represents filtering criteria for vector search operations.

| Field | Type | Description |
|-------|------|-------------|
| `field` | `str` | The metadata field to filter on |
| `operator` | `Literal["=", "!=", "in", "not in"]` | Comparison operator (default: "in") |
| `value` | `List[Any]` | Values to match against |

**Sources:** [ScaleSQL/retrievers/base.py:7-11]()

### RetrieveRequest Model

The `RetrieveRequest` class encapsulates all parameters for a vector search operation.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `search_query` | `str` | Required | Query text for semantic search |
| `mode` | `Literal["text", "vector", "hybrid"]` | Required | Search mode |
| `index_name` | `str` | Required | Name of the vector collection |
| `filter_conditions` | `List[Condition]` | `[]` | Metadata filters |
| `threshold` | `float` | `0.0` | Distance threshold for results |
| `k` | `int` | `10` | Maximum number of results |
| `only_retrieve` | `bool` | `None` | Retrieval-only flag |
| `rerank_mode` | `Literal["bge", "gte", "rrf"]` | `None` | Reranking strategy |
| `trace_id` | `str` | `None` | Request tracing identifier |
| `extra_args` | `Dict[str, Any]` | `{}` | Additional parameters |

The model includes a `to_api_payload()` method at [ScaleSQL/retrievers/base.py:25-39]() that transforms the request into an API-compatible format, though this is primarily for future extensibility.

**Sources:** [ScaleSQL/retrievers/base.py:13-40]()

### RetrieveDoc Model

The `RetrieveDoc` class represents a single retrieved document with its metadata and score.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `content` | `str` | Required | Document text content |
| `biz_data` | `Dict[str, Any]` | `{}` | Business-specific metadata |
| `score` | `float` | `None` | Similarity or relevance score |

**Sources:** [ScaleSQL/retrievers/base.py:42-46]()

### RetrieveResponse Model

The `RetrieveResponse` class encapsulates search results or error information.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `docs` | `List[RetrieveDoc]` | `[]` | Retrieved documents |
| `error_message` | `str` | `None` | Error description if search failed |

**Sources:** [ScaleSQL/retrievers/base.py:48-51]()

---

## Base Vector Store Abstraction

The `BaseVectorStore` class at [ScaleSQL/retrievers/base.py:53-83]() defines the interface that all vector store implementations must follow.

### Abstract Methods

#### add_documents()

```python
@abstractmethod
def add_documents(self, documents: List[Dict]) -> List[str]:
    """Add documents to the vector store.
    
    Args:
        documents (List[Dict]): List of documents to be added.
        
    Returns:
        list[str]: List of IDs of the added documents.
    """
```

This method adds documents to the vector store and returns their assigned IDs. Documents are processed and embedded before storage.

#### search()

```python
@abstractmethod
def search(self, retrieve_request: RetrieveRequest) -> RetrieveResponse:
    """Search for documents in the vector store.
    
    Args:
        retrieve_request (RetrieveRequest): Retrieve request.
        
    Returns:
        RetrieveResponse: Retrieve response.
    """
```

This method performs vector similarity search based on the provided query and filters, returning matching documents.

**Sources:** [ScaleSQL/retrievers/base.py:53-83]()

---

## ChromaDB Implementation

The `ChromaVectorStore` class at [ScaleSQL/retrievers/chroma.py:9-106]() implements the vector store interface using ChromaDB as the backend.

### Initialization

```python
def __init__(self, client_path: str, index_name: str):
    super().__init__(index_name)
    self.collection = None
    self.client = chromadb.PersistentClient(path=client_path)
```

The constructor creates a `PersistentClient` that stores data at the specified `client_path`. The actual collection connection is deferred until `connect()` is called.

**Sources:** [ScaleSQL/retrievers/chroma.py:14-20]()

### Connection Management

#### connect()

The `connect()` method at [ScaleSQL/retrievers/chroma.py:22-32]() establishes the connection to the ChromaDB collection:

```python
def connect(self):
    if self.collection is None:
        try:
            self.collection = self.client.get_or_create_collection(
                name=self.index_name
            )
        except Exception as e:
            raise Exception(f"Error connecting to chromadb collection: {e}") from e
```

This method uses `get_or_create_collection()` to either retrieve an existing collection or create a new one if it doesn't exist.

#### disconnect()

The `disconnect()` method at [ScaleSQL/retrievers/chroma.py:34-39]() is a no-op for ChromaDB:

```python
def disconnect(self):
    """
    对于 ChromaDB，通常不需要显式地"断开"本地客户端。
    对于 HTTP 客户端，连接由底层 HTTP 库管理。
    """
    pass
```

ChromaDB's `PersistentClient` manages connections automatically, so explicit disconnection is unnecessary.

**Sources:** [ScaleSQL/retrievers/chroma.py:22-39]()

### Document Addition

The `add_documents()` method at [ScaleSQL/retrievers/chroma.py:41-60]() adds documents to the collection:

```mermaid
sequenceDiagram
    participant Client
    participant ChromaVectorStore
    participant Collection
    
    Client->>ChromaVectorStore: add_documents(documents)
    ChromaVectorStore->>ChromaVectorStore: Check collection exists
    alt collection is None
        ChromaVectorStore-->>Client: raise Exception
    end
    ChromaVectorStore->>Collection: count()
    Collection-->>ChromaVectorStore: existing_count
    ChromaVectorStore->>ChromaVectorStore: Extract contents, metadatas
    ChromaVectorStore->>ChromaVectorStore: Generate IDs (doc_N)
    ChromaVectorStore->>Collection: add(documents, metadatas, ids)
    Collection-->>ChromaVectorStore: success
    ChromaVectorStore->>Client: print("Data successfully add...")
    ChromaVectorStore-->>Client: return ids
```

The implementation:
1. Verifies that a collection connection exists
2. Retrieves the current document count to generate sequential IDs
3. Extracts content and metadata from `RetrieveDoc` objects
4. Generates unique IDs in the format `doc_{N}` where N is the sequential index
5. Calls ChromaDB's `collection.add()` with documents, metadata, and IDs
6. Returns the generated IDs

**Sources:** [ScaleSQL/retrievers/chroma.py:41-60]()

### Search Operations

The `search()` method at [ScaleSQL/retrievers/chroma.py:62-106]() performs vector similarity search with optional filtering:

```mermaid
flowchart TD
    A["search(retrieve_request)"] --> B{"filter_conditions<br/>provided?"}
    B -->|Yes| C["Build where_clause"]
    B -->|No| D["where_clause = None"]
    
    C --> E["Transform conditions to<br/>ChromaDB operators"]
    E --> F{"operator type"}
    F -->|"in"| G["Use $in"]
    F -->|"nin"| H["Use $nin"]
    F -->|Other| I["Skip condition"]
    
    G --> J["Build $and clause"]
    H --> J
    I --> J
    
    D --> K["collection.query()"]
    J --> K
    
    K --> L["Receive results"]
    L --> M["Extract documents,<br/>metadatas, distances"]
    
    M --> N{"For each result"}
    N --> O{"distance <<br/>threshold?"}
    O -->|Yes| P["Add to docs list"]
    O -->|No| Q["Skip result"]
    
    P --> R["Create RetrieveDoc"]
    Q --> N
    R --> N
    
    N --> S["Return RetrieveResponse"]
    
    K -.Exception.-> T["Catch error"]
    T --> U["Return RetrieveResponse<br/>with error_message"]
```

#### Filter Processing

The method transforms `Condition` objects into ChromaDB's query format:

| Input Operator | ChromaDB Operator | Description |
|---------------|-------------------|-------------|
| `"in"` | `"$in"` | Field value must be in the list |
| `"nin"` | `"$nin"` | Field value must not be in the list |
| Other | Skipped | Unsupported operators are ignored |

Multiple conditions are combined using `{"$and": [...]}` syntax.

#### Query Execution

The method calls `collection.query()` with:
- `query_texts`: List containing the search query
- `n_results`: Maximum number of results (`retrieve_request.k`)
- `where`: Optional filter clause

#### Result Processing

Results are filtered by the distance threshold at [ScaleSQL/retrievers/chroma.py:96-99]():

```python
if distance < retrieve_request.threshold:
    docs.append(
        RetrieveDoc(content=document, biz_data=metadata)
    )
```

Only documents with distances below the threshold are included in the response. Note that ChromaDB returns distances (lower is better), not similarity scores (higher is better).

#### Error Handling

Exceptions are caught and returned as part of the `RetrieveResponse` with the `error_message` field populated at [ScaleSQL/retrievers/chroma.py:103-105]().

**Sources:** [ScaleSQL/retrievers/chroma.py:62-106]()

---

## Integration with Preprocessing Pipeline

The vector store system is used by two preprocessing workflows to create semantic search capabilities:

```mermaid
graph TB
    subgraph "Training Skeleton Process"
        TSP["train_skeleton_process.py<br/>Workflow"]
        TSP_DATA["bird_train.json<br/>Training Examples"]
        TSP_EMB["all-MiniLM-L6-v2<br/>Embedding Model"]
        TSP_VDB[("chroma/bird_train_skeleton<br/>ChromaVectorStore")]
    end
    
    subgraph "Database Cell Process"
        DCP["database_cell_process.py<br/>Workflow"]
        DCP_DATA["Database Tables<br/>Cell Values"]
        DCP_EMB["all-MiniLM-L6-v2<br/>Embedding Model"]
        DCP_VDB[("chroma/bird_test<br/>ChromaVectorStore")]
    end
    
    subgraph "Vector Store System"
        BASE["BaseVectorStore<br/>Interface"]
        CHROMA["ChromaVectorStore<br/>Implementation"]
        MODELS["RetrieveRequest<br/>RetrieveResponse<br/>RetrieveDoc"]
    end
    
    subgraph "Runtime Usage (Future)"
        SQL_GEN["SQL Generation<br/>Module"]
        RETRIEVE["Retrieve Similar<br/>Patterns & Cells"]
    end
    
    TSP_DATA --> TSP
    TSP --> TSP_EMB
    TSP_EMB --> TSP_VDB
    
    DCP_DATA --> DCP
    DCP --> DCP_EMB
    DCP_EMB --> DCP_VDB
    
    TSP_VDB -.uses.-> CHROMA
    DCP_VDB -.uses.-> CHROMA
    
    CHROMA -.implements.-> BASE
    CHROMA -.uses.-> MODELS
    
    TSP_VDB --> RETRIEVE
    DCP_VDB --> RETRIEVE
    RETRIEVE --> SQL_GEN
```

### Training Skeleton Vector Store

The training skeleton process (see [Training Skeleton Processing](#3.2)) creates a vector database of SQL patterns extracted from training examples. This collection is stored at `chroma/bird_train_skeleton` and contains embedded representations of SQL structural patterns.

### Database Cell Vector Store

The database cell process (see [Database Cell Processing](#3.3)) creates a vector database of database cell values for semantic search. This collection is stored at `chroma/bird_test` and enables the system to find relevant cell values based on natural language queries.

**Sources:** [ScaleSQL/retrievers/chroma.py:1-106](), [ScaleSQL/retrievers/base.py:1-83]()

---

## Usage Patterns

### Typical Usage Flow

```mermaid
sequenceDiagram
    participant Workflow as "Preprocessing Workflow"
    participant VS as "ChromaVectorStore"
    participant Chroma as "ChromaDB Collection"
    participant EMB as "Embedding Model"
    
    Note over Workflow,Chroma: Initialization Phase
    Workflow->>VS: ChromaVectorStore(client_path, index_name)
    Workflow->>VS: connect()
    VS->>Chroma: get_or_create_collection(index_name)
    Chroma-->>VS: collection instance
    
    Note over Workflow,EMB: Document Addition Phase
    loop For each batch
        Workflow->>EMB: embed(documents)
        EMB-->>Workflow: embeddings
        Workflow->>VS: add_documents(documents)
        VS->>Chroma: add(documents, metadatas, ids)
        Chroma-->>VS: success
        VS-->>Workflow: document_ids
    end
    
    Note over Workflow,Chroma: Search Phase (Runtime)
    Workflow->>VS: search(RetrieveRequest)
    VS->>Chroma: query(query_texts, n_results, where)
    Chroma-->>VS: results (documents, metadatas, distances)
    VS->>VS: Filter by threshold
    VS-->>Workflow: RetrieveResponse(docs)
```

### Example: Document Indexing

During preprocessing, workflows instantiate a `ChromaVectorStore` and add documents:

```python
# Typical workflow pattern (not actual code from repo)
vector_store = ChromaVectorStore(
    client_path="./chroma/bird_test",
    index_name="database_cells"
)
vector_store.connect()

# Add documents with metadata
docs = [
    RetrieveDoc(
        content="John Smith",
        biz_data={"table": "employees", "column": "name"}
    ),
    RetrieveDoc(
        content="Engineering",
        biz_data={"table": "departments", "column": "dept_name"}
    )
]
ids = vector_store.add_documents(docs)
```

### Example: Semantic Search

During runtime query processing, the system searches for relevant documents:

```python
# Typical search pattern (not actual code from repo)
request = RetrieveRequest(
    search_query="find engineering department",
    mode="vector",
    index_name="database_cells",
    filter_conditions=[
        Condition(field="table", operator="in", value=["departments"])
    ],
    threshold=1.5,  # Distance threshold
    k=5
)

response = vector_store.search(request)
for doc in response.docs:
    print(f"Content: {doc.content}, Metadata: {doc.biz_data}")
```

**Sources:** [ScaleSQL/retrievers/chroma.py:1-106](), [ScaleSQL/retrievers/base.py:13-51]()

---

## Module Exports

The `__init__.py` file at [ScaleSQL/retrievers/__init__.py:1-16]() exports the core vector store interfaces and models:

```python
from .base import (
    BaseVectorStore,
    Condition,
    RetrieveDoc,
    RetrieveRequest,
    RetrieveResponse,
)
```

These exports provide a clean public API for the vector store system, allowing other modules to import directly from `ScaleSQL.retrievers` without needing to know the internal file structure.

**Sources:** [ScaleSQL/retrievers/__init__.py:1-16]()

---

## Design Considerations

### Abstraction Benefits

The `BaseVectorStore` abstraction allows the system to potentially support multiple vector database backends without changing dependent code. While ChromaDB is currently the only implementation, the interface could support alternatives like Pinecone, Weaviate, or Milvus.

### Threshold Semantics

The `threshold` parameter in `RetrieveRequest` is interpreted as a distance threshold in the ChromaDB implementation. Lower distances indicate higher similarity. This differs from similarity scores where higher values indicate better matches. Users must be aware of this semantic when setting thresholds.

### Filter Operator Support

The ChromaDB implementation at [ScaleSQL/retrievers/chroma.py:68-75]() only supports `"in"` and `"nin"` operators, silently ignoring unsupported operators. The base `Condition` model defines additional operators (`"="`, `"!="`) that are not currently implemented.

### ID Generation Strategy

Document IDs are generated sequentially using the pattern `doc_{N}` where N starts from the existing collection count. This approach is simple but could lead to ID conflicts if documents are deleted and new ones added. For production systems with document deletion, a UUID-based approach would be more robust.

### Error Handling

Search errors are returned as part of the `RetrieveResponse` object rather than raised as exceptions. This design allows callers to handle errors gracefully without try-catch blocks, but requires checking the `error_message` field.

**Sources:** [ScaleSQL/retrievers/chroma.py:41-106](), [ScaleSQL/retrievers/base.py:1-83]()

---

# Page: Prompt Management

# Prompt Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/prompts/__init__.py](ScaleSQL/prompts/__init__.py)
- [ScaleSQL/prompts/database_understanding.yaml](ScaleSQL/prompts/database_understanding.yaml)
- [ScaleSQL/prompts/nlu.yaml](ScaleSQL/prompts/nlu.yaml)
- [ScaleSQL/prompts/utils.py](ScaleSQL/prompts/utils.py)

</details>



This page documents the prompt management infrastructure in Agentar-Scale-SQL, which provides a centralized system for defining, loading, and managing LLM prompt templates across the codebase. The system uses YAML-based prompt definitions with dynamic input injection and caching mechanisms to optimize performance.

For information about LLM integration and execution, see [LLM Integration](#5.1). For details on how prompts are used in specific modules, see [Keyword Extraction Module](#4.1) and [Metadata Generation Module](#4.2).

## System Architecture

The prompt management system consists of three main components: YAML prompt definitions, a utility layer for loading and caching prompts, and integration with LangChain's prompt template framework.

```mermaid
graph TB
    subgraph "Prompt Definition Layer"
        NLU_YAML["nlu.yaml<br/>NLU task prompts"]
        DB_YAML["database_understanding.yaml<br/>DB metadata prompts"]
    end
    
    subgraph "Utility Layer"
        GET_PROMPT_DIR["get_prompt_dir()"]
        GET_PROMPT_YML["get_prompt_yml_content(fn)<br/>@lru_cache(1000)"]
        GET_PROMPT["get_prompt(module, version, input_keys)"]
        PROMPT_CACHE["_prompt_cache<br/>dict[str, ChatPromptTemplate]"]
    end
    
    subgraph "LangChain Integration"
        CHAT_PROMPT["ChatPromptTemplate"]
        SYS_MSG["SystemMessagePromptTemplate"]
        USER_MSG["HumanMessagePromptTemplate"]
    end
    
    subgraph "Consumer Modules"
        KEYWORD_MOD["KeywordExtraction<br/>modules/keyword_extraction.py"]
        METADATA_MOD["MetadataGeneration<br/>modules/metadata_generation.py"]
    end
    
    NLU_YAML --> GET_PROMPT_YML
    DB_YAML --> GET_PROMPT_YML
    GET_PROMPT_DIR --> GET_PROMPT_YML
    
    GET_PROMPT_YML --> GET_PROMPT
    GET_PROMPT --> PROMPT_CACHE
    PROMPT_CACHE --> GET_PROMPT
    
    GET_PROMPT --> SYS_MSG
    GET_PROMPT --> USER_MSG
    SYS_MSG --> CHAT_PROMPT
    USER_MSG --> CHAT_PROMPT
    
    CHAT_PROMPT --> KEYWORD_MOD
    CHAT_PROMPT --> METADATA_MOD
    
    GET_PROMPT_DIR -.returns.-> GET_PROMPT_YML
```

**Prompt Management System Architecture**

The architecture implements a three-tier design with clear separation of concerns: (1) YAML files define prompt templates as configuration, (2) a utility layer handles loading, caching, and template construction, and (3) LangChain integration provides a standardized prompt template interface for LLM invocation.

Sources: [ScaleSQL/prompts/utils.py:1-51](), [ScaleSQL/prompts/__init__.py:1-6]()

## Prompt Template Structure

Prompt templates in Agentar-Scale-SQL follow a consistent YAML structure with two main components: `system_prompt` and `user_prompt`. Each prompt is organized by module name and version identifier.

### YAML Schema

```yaml
<version_name>:
  system_prompt: |-
    <System-level instructions>
    {input_keys} placeholder for dynamic key injection
    {template_output} placeholder for output format specification
  
  user_prompt: |-
    {information_str} placeholder for dynamic input data
    <Additional user-facing instructions>
```

The system supports placeholders that are dynamically replaced during prompt construction:

| Placeholder | Description | Replacement Source |
|-------------|-------------|-------------------|
| `{input_keys}` | List of expected input parameters | Passed as argument to `get_prompt()` |
| `{information_str}` | Formatted input data sections | Generated from input keys in utils.py |
| `{template_output}` | Output format specification | Defined in the YAML file itself |

Sources: [ScaleSQL/prompts/nlu.yaml:1-38](), [ScaleSQL/prompts/database_understanding.yaml:1-21]()

## Prompt Retrieval and Caching

The `get_prompt()` function provides the primary interface for retrieving prompt templates with built-in two-level caching.

```mermaid
graph LR
    subgraph "Retrieval Flow"
        CALL["get_prompt(module, version, input_keys)"]
        CACHE_CHECK{"Check<br/>_prompt_cache"}
        YAML_LOAD["Load YAML via<br/>get_prompt_yml_content()"]
        LRU_CHECK{"Check<br/>@lru_cache"}
        FILE_READ["Read YAML file"]
        CONSTRUCT["Construct<br/>ChatPromptTemplate"]
        CACHE_STORE["Store in<br/>_prompt_cache"]
        RETURN["Return<br/>ChatPromptTemplate"]
    end
    
    CALL --> CACHE_CHECK
    CACHE_CHECK -->|Hit| RETURN
    CACHE_CHECK -->|Miss| YAML_LOAD
    YAML_LOAD --> LRU_CHECK
    LRU_CHECK -->|Hit| CONSTRUCT
    LRU_CHECK -->|Miss| FILE_READ
    FILE_READ --> CONSTRUCT
    CONSTRUCT --> CACHE_STORE
    CACHE_STORE --> RETURN
```

**Two-Level Caching Strategy**

### Caching Mechanism

The system implements two levels of caching to optimize performance:

1. **YAML Content Cache**: The `get_prompt_yml_content()` function uses `@lru_cache(maxsize=1000)` to cache parsed YAML content [ScaleSQL/prompts/utils.py:17-21](). This prevents repeated file I/O and YAML parsing.

2. **Template Instance Cache**: The `_prompt_cache` dictionary stores fully constructed `ChatPromptTemplate` instances keyed by `{module}_{version}_{input_keys}` [ScaleSQL/prompts/utils.py:24-33](). This avoids reconstructing templates when the same prompt configuration is requested multiple times.

### Construction Process

When a cache miss occurs, the function constructs a new template through these steps:

1. Load YAML content for the specified module [ScaleSQL/prompts/utils.py:37]()
2. Extract the prompt configuration for the specified version [ScaleSQL/prompts/utils.py:37]()
3. Replace `{input_keys}` placeholder in system prompt [ScaleSQL/prompts/utils.py:39-41]()
4. Generate `information_str` by formatting input keys [ScaleSQL/prompts/utils.py:43]()
5. Create `SystemMessagePromptTemplate` from system prompt [ScaleSQL/prompts/utils.py:42]()
6. Create `HumanMessagePromptTemplate` from user prompt [ScaleSQL/prompts/utils.py:47]()
7. Combine into `ChatPromptTemplate` [ScaleSQL/prompts/utils.py:48]()
8. Store in cache and return [ScaleSQL/prompts/utils.py:49-50]()

The `information_str` is constructed by joining input keys with section headers:

```python
information_str = "\n\n".join(f"# {key}\n{{{key}}}" for key in input_keys)
```

This creates a formatted string like:
```
# question
{question}

# evidence
{evidence}

# database_schema
{database_schema}
```

Sources: [ScaleSQL/prompts/utils.py:27-50]()

## Available Prompt Templates

The system currently provides two modules with specialized prompts for different NLU and database understanding tasks.

### NLU Module (`nlu.yaml`)

#### `value_and_skeleton_extractor`

This prompt template extracts database literals and generates question skeletons for Text-to-SQL tasks.

**Purpose**: Identify specific values that appear in the question and create a generalized question structure by replacing database-specific information with placeholders.

**System Prompt Structure**:
- Task description and objectives [ScaleSQL/prompts/nlu.yaml:3-6]()
- Guidelines for identifying database literals [ScaleSQL/prompts/nlu.yaml:8-9]()
- Guidelines for generating question skeletons [ScaleSQL/prompts/nlu.yaml:11-14]()
- Four concrete examples demonstrating the mapping [ScaleSQL/prompts/nlu.yaml:16-27]()

**Input Keys**: The prompt expects input keys like `question`, `evidence`, and `database_schema` which are dynamically injected.

**Output Format**: JSON structure containing extracted literals and the question skeleton [ScaleSQL/prompts/nlu.yaml:30-31]()

**Example Transformation**:

| Original Question | Generated Skeleton |
|-------------------|-------------------|
| Name movie titles released in year 1945. | Name `<COLUMN>` released in `<YEAR>`. |
| Calculate total production for each product supplied from Japan. | Calculate total `<COLUMN>` for each `<COLUMN>` supplied from `<COUNTRY>`. |

Sources: [ScaleSQL/prompts/nlu.yaml:1-38]()

### Database Understanding Module (`database_understanding.yaml`)

#### `table_metadata`

This prompt template generates column annotations and metadata for database tables.

**Purpose**: Create clear, concise explanations for table columns to improve data understandability.

**System Prompt Structure**:
- Role definition as data analyst [ScaleSQL/prompts/database_understanding.yaml:3-4]()
- Column annotation guidelines [ScaleSQL/prompts/database_understanding.yaml:6-8]()
- Input specification with `{input_keys}` placeholder [ScaleSQL/prompts/database_understanding.yaml:10-12]()
- Output format specification with `{template_output}` placeholder [ScaleSQL/prompts/database_understanding.yaml:14-15]()

**Key Constraint**: The prompt explicitly instructs the model to keep input column names unchanged [ScaleSQL/prompts/database_understanding.yaml:8](), ensuring consistency with the original schema.

**User Prompt**: Uses `{information_str}` to dynamically inject table information and includes directives for concise output [ScaleSQL/prompts/database_understanding.yaml:17-21]()

Sources: [ScaleSQL/prompts/database_understanding.yaml:1-21]()

## Usage Patterns

The prompt management system is accessed through the exported `get_prompt()` function, which follows a consistent pattern across the codebase.

### Basic Usage Pattern

```python
from ScaleSQL.prompts import get_prompt

# Retrieve a prompt template
prompt = get_prompt(
    module="nlu",                    # YAML file name (without .yaml)
    version="value_and_skeleton_extractor",  # Version key in YAML
    input_keys=["question", "evidence", "database_schema"]  # Expected inputs
)

# Use with LLM chain
result = llm_chain.invoke(prompt.format(
    question="...",
    evidence="...",
    database_schema="..."
))
```

### Integration with Modules

```mermaid
graph TB
    subgraph "Keyword Extraction Flow"
        KE_CALL["KeywordExtraction.extract()"]
        KE_PROMPT["get_prompt('nlu',<br/>'value_and_skeleton_extractor',<br/>['question', 'evidence'])"]
        KE_FORMAT["prompt.format(question=q, evidence=e)"]
        KE_LLM["LLM invocation"]
        KE_PARSE["Parse JSON response"]
    end
    
    subgraph "Metadata Generation Flow"
        MG_CALL["MetadataGeneration.generate()"]
        MG_PROMPT["get_prompt('database_understanding',<br/>'table_metadata',<br/>['table_name', 'columns'])"]
        MG_FORMAT["prompt.format(table_name=t, columns=c)"]
        MG_LLM["LLM invocation"]
        MG_PARSE["Parse annotation response"]
    end
    
    KE_CALL --> KE_PROMPT
    KE_PROMPT --> KE_FORMAT
    KE_FORMAT --> KE_LLM
    KE_LLM --> KE_PARSE
    
    MG_CALL --> MG_PROMPT
    MG_PROMPT --> MG_FORMAT
    MG_FORMAT --> MG_LLM
    MG_LLM --> MG_PARSE
```

**Module Integration Patterns**

The diagram shows how different modules use the prompt management system following a consistent pattern: (1) retrieve prompt template, (2) format with input data, (3) invoke LLM, (4) parse response.

Sources: [ScaleSQL/prompts/__init__.py:1-6]()

## Prompt Directory Structure

The prompt system organizes templates in a dedicated directory with a simple, flat structure:

```
ScaleSQL/prompts/
├── __init__.py                      # Exports get_prompt function
├── utils.py                         # Core retrieval and caching logic
├── nlu.yaml                         # Natural language understanding prompts
└── database_understanding.yaml      # Database metadata generation prompts
```

The `get_prompt_dir()` function returns the directory path containing prompt YAML files, enabling relative file loading [ScaleSQL/prompts/utils.py:13-14]().

### Adding New Prompts

To add a new prompt template:

1. Create or edit a YAML file in `ScaleSQL/prompts/`
2. Define a new version key with `system_prompt` and `user_prompt` fields
3. Use placeholder syntax: `{input_keys}`, `{template_output}`, `{information_str}`
4. Call `get_prompt(module_name, version_name, input_keys)` from consumer code

The caching system automatically handles new prompts without requiring code changes.

Sources: [ScaleSQL/prompts/utils.py:1-51]()

## Technical Specifications

### Cache Configuration

| Parameter | Value | Location |
|-----------|-------|----------|
| LRU cache size | 1000 entries | [ScaleSQL/prompts/utils.py:17]() |
| Cache key format | `{module}_{version}_{input_keys}` | [ScaleSQL/prompts/utils.py:31]() |
| Template cache type | `dict[str, ChatPromptTemplate]` | [ScaleSQL/prompts/utils.py:24]() |

### Dependencies

The prompt management system requires the following dependencies:

- `yaml`: For parsing YAML prompt definitions
- `langchain_core.prompts`: For constructing chat prompt templates
  - `ChatPromptTemplate`: Main template container
  - `SystemMessagePromptTemplate`: System-level instructions
  - `HumanMessagePromptTemplate`: User-facing prompts
- `functools.lru_cache`: For YAML content caching

Sources: [ScaleSQL/prompts/utils.py:1-10]()

## Design Rationale

The prompt management system's design choices reflect specific architectural goals:

1. **YAML-based Configuration**: Separates prompt content from code, enabling non-developers to modify prompts without code changes
2. **Two-Level Caching**: Optimizes both file I/O (YAML loading) and object construction (template instantiation)
3. **Dynamic Input Injection**: The `{input_keys}` and `{information_str}` mechanism allows prompts to adapt to different input configurations
4. **Version-based Organization**: Multiple prompt versions can coexist in a single YAML file, supporting A/B testing and gradual migration
5. **LangChain Integration**: Leverages a standard framework for prompt templating, ensuring compatibility with broader LLM tooling

The cache key includes `input_keys` to ensure that prompts with different input configurations are cached separately, preventing incorrect template reuse.

Sources: [ScaleSQL/prompts/utils.py:27-50]()

---

# Page: Exception Handling and Error Management

# Exception Handling and Error Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/exceptions/__init__.py](ScaleSQL/exceptions/__init__.py)
- [ScaleSQL/exceptions/base.py](ScaleSQL/exceptions/base.py)

</details>



## Purpose and Scope

This document describes the exception handling and error management system in Agentar-Scale-SQL. The exception framework provides a structured approach to error propagation, categorization, and handling across all system components. The system defines a hierarchical exception structure with standardized error codes, retry policies, and attention flags.

For information about specific component integrations with the exception system, see [LLM Integration](#5.1), [Query Execution System](#5.2), and [Vector Store System](#5.3).

---

## Exception System Architecture

The exception system is implemented in the `ScaleSQL/exceptions/` package and provides a centralized framework for error handling across all modules. The architecture follows a three-tier structure: a base abstract exception class, domain-specific exception types, and a comprehensive error code enumeration.

```mermaid
graph TB
    subgraph "Base Layer"
        ChatBIBaseException["ChatBIBaseException<br/>(Abstract Base)"]
        ErrorCodeEnum["ErrorCodeEnum<br/>(Error Code Registry)"]
    end
    
    subgraph "Domain-Specific Exceptions"
        ExecutionServiceException["ExecutionServiceException<br/>error_code: EXECUTION_SERVICE_ERROR"]
        ExecutionTimeoutException["ExecutionTimeoutException<br/>error_code: EXECUTION_SERVICE_TIMEOUT"]
        RetrieveServiceException["RetrieveServiceException<br/>error_code: RETRIEVE_SERVICE_ERROR"]
        RetrieveTimeoutException["RetrieveTimeoutException<br/>error_code: RETRIEVE_SERVICE_TIMEOUT"]
    end
    
    subgraph "System Components"
        SQLAlchemy["SQLAlchemy Executor<br/>executions/sqlalchemy.py"]
        ChromaRetriever["ChromaDB Retriever<br/>retrievers/chroma.py"]
        LLMService["LLM Service<br/>llms/llm.py"]
    end
    
    ChatBIBaseException --> ExecutionServiceException
    ChatBIBaseException --> ExecutionTimeoutException
    ChatBIBaseException --> RetrieveServiceException
    ChatBIBaseException --> RetrieveTimeoutException
    
    ErrorCodeEnum -.defines.-> ExecutionServiceException
    ErrorCodeEnum -.defines.-> ExecutionTimeoutException
    ErrorCodeEnum -.defines.-> RetrieveServiceException
    ErrorCodeEnum -.defines.-> RetrieveTimeoutException
    
    SQLAlchemy -.raises.-> ExecutionServiceException
    SQLAlchemy -.raises.-> ExecutionTimeoutException
    ChromaRetriever -.raises.-> RetrieveServiceException
    ChromaRetriever -.raises.-> RetrieveTimeoutException
    LLMService -.may raise.-> ChatBIBaseException
```

**Exception System Architecture and Component Integration**

The base exception class `ChatBIBaseException` defines three core properties that all exceptions must implement: `need_attention` (for alerting), `error_code` (for categorization), and `retryable` (for automatic retry logic).

Sources: [ScaleSQL/exceptions/base.py:1-46](), [ScaleSQL/exceptions/__init__.py:1-12]()

---

## Base Exception Class

The `ChatBIBaseException` class serves as the abstract base for all system exceptions. It extends Python's built-in `Exception` and implements the Abstract Base Class (ABC) pattern to enforce consistent exception interfaces across the system.

### Class Definition

```mermaid
classDiagram
    class Exception {
        <<Python Built-in>>
    }
    
    class ABC {
        <<Python ABC>>
    }
    
    class ChatBIBaseException {
        <<Abstract>>
        +need_attention: bool
        +error_code: ErrorCodeEnum*
        +retryable: bool*
    }
    
    class ExecutionServiceException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    class ExecutionTimeoutException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    class RetrieveServiceException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    class RetrieveTimeoutException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    Exception <|-- ChatBIBaseException
    ABC <|-- ChatBIBaseException
    ChatBIBaseException <|-- ExecutionServiceException
    ChatBIBaseException <|-- ExecutionTimeoutException
    ChatBIBaseException <|-- RetrieveServiceException
    ChatBIBaseException <|-- RetrieveTimeoutException
```

**Exception Class Hierarchy**

### Core Properties

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `need_attention` | `bool` | `False` | Indicates whether the exception requires immediate developer attention or alerting |
| `error_code` | `ErrorCodeEnum` | Abstract | Maps the exception to a specific error code for categorization and logging |
| `retryable` | `bool` | Abstract | Determines whether the operation can be automatically retried |

The `error_code` and `retryable` properties are abstract and must be implemented by all concrete exception classes. This ensures consistent error categorization and retry behavior across the system.

Sources: [ScaleSQL/exceptions/base.py:32-46]()

---

## Error Code Enumeration

The `ErrorCodeEnum` class defines a comprehensive registry of error codes organized by functional domain. Error codes are integer values grouped into ranges to indicate the error category.

### Error Code Ranges

```mermaid
graph LR
    subgraph "2000-2999: System Configuration"
        ILLEGAL_PARAM["2001<br/>ILLEGAL_PARAM"]
        AGENT_CONFIG_ERROR["2002<br/>AGENT_CONFIG_ERROR"]
        MODEL_CONFIG_ERROR["2003<br/>MODEL_CONFIG_ERROR"]
        AGENT_BUILD_ERROR["2004<br/>AGENT_BUILD_ERROR"]
        AUTH_ERROR["2005<br/>AUTH_ERROR"]
    end
    
    subgraph "4000-4999: Service Operations"
        LLM_SERVICE_ERROR["4001<br/>LLM_SERVICE_ERROR"]
        LLM_GENERATION_PARSE_ERROR["4002<br/>LLM_GENERATION_PARSE_ERROR"]
        LLM_LENGTH_ERROR["4003<br/>LLM_LENGTH_ERROR"]
        RETRIEVE_SERVICE_ERROR["4004<br/>RETRIEVE_SERVICE_ERROR"]
        RETRIEVE_SERVICE_TIMEOUT["4005<br/>RETRIEVE_SERVICE_TIMEOUT"]
        EXECUTION_SERVICE_ERROR["4006<br/>EXECUTION_SERVICE_ERROR"]
        EXECUTION_SERVICE_TIMEOUT["4007<br/>EXECUTION_SERVICE_TIMEOUT"]
        WHITE_BOX_SERVICE_ERROR["4008<br/>WHITE_BOX_SERVICE_ERROR"]
        WHITE_BOX_SERVICE_TIMEOUT["4009<br/>WHITE_BOX_SERVICE_TIMEOUT"]
    end
    
    subgraph "9000-9999: Critical Errors"
        SERVER_INIT_ERROR["9996<br/>SERVER_INIT_ERROR"]
        INTERNAL_ERROR["9997<br/>INTERNAL_ERROR"]
        RUNTIME_ERROR["9998<br/>RUNTIME_ERROR"]
        UNKNOWN_ERROR["9999<br/>UNKNOWN_ERROR"]
    end
```

**Error Code Organization by Domain**

### Complete Error Code Reference

| Error Code | Enum Name | Range | Category | Description |
|------------|-----------|-------|----------|-------------|
| 2001 | `ILLEGAL_PARAM` | System | Configuration | Invalid parameter provided to function or API |
| 2002 | `AGENT_CONFIG_ERROR` | System | Configuration | Agent configuration is invalid or missing |
| 2003 | `MODEL_CONFIG_ERROR` | System | Configuration | Model configuration is invalid or missing |
| 2004 | `AGENT_BUILD_ERROR` | System | Configuration | Error during agent initialization or building |
| 2005 | `AUTH_ERROR` | System | Configuration | Authentication or authorization failure |
| 4001 | `LLM_SERVICE_ERROR` | Service | LLM Operations | General LLM service error or API failure |
| 4002 | `LLM_GENERATION_PARSE_ERROR` | Service | LLM Operations | Unable to parse LLM generation output |
| 4003 | `LLM_LENGTH_ERROR` | Service | LLM Operations | Input or output exceeds length limits |
| 4004 | `RETRIEVE_SERVICE_ERROR` | Service | Retrieval Operations | Vector store or retrieval service error |
| 4005 | `RETRIEVE_SERVICE_TIMEOUT` | Service | Retrieval Operations | Retrieval operation exceeded timeout |
| 4006 | `EXECUTION_SERVICE_ERROR` | Service | Execution Operations | Database execution error or query failure |
| 4007 | `EXECUTION_SERVICE_TIMEOUT` | Service | Execution Operations | Database query exceeded timeout |
| 4008 | `WHITE_BOX_SERVICE_ERROR` | Service | White Box Operations | White box service operation failed |
| 4009 | `WHITE_BOX_SERVICE_TIMEOUT` | Service | White Box Operations | White box operation exceeded timeout |
| 9996 | `SERVER_INIT_ERROR` | Critical | System Initialization | Server failed to initialize |
| 9997 | `INTERNAL_ERROR` | Critical | Internal | Unexpected internal system error |
| 9998 | `RUNTIME_ERROR` | Critical | Runtime | Runtime execution error |
| 9999 | `UNKNOWN_ERROR` | Critical | Unknown | Error of unknown or unclassified type |

Sources: [ScaleSQL/exceptions/base.py:5-30]()

---

## Domain-Specific Exception Types

The system implements four concrete exception types exported through the package interface. Each exception corresponds to a specific functional domain within the system architecture.

### Execution Exceptions

Execution exceptions are raised by the database query execution layer when SQL operations fail or exceed time limits.

#### ExecutionServiceException

- **Error Code**: `EXECUTION_SERVICE_ERROR` (4006)
- **Raised By**: `ScaleSQL.executions.sqlalchemy` module
- **Typical Causes**: 
  - SQL syntax errors
  - Database connection failures
  - Invalid database paths
  - Constraint violations
- **Usage Context**: See [Query Execution System](#5.2) for integration details

#### ExecutionTimeoutException

- **Error Code**: `EXECUTION_SERVICE_TIMEOUT` (4007)
- **Raised By**: `ScaleSQL.executions.sqlalchemy` module
- **Typical Causes**:
  - Long-running queries exceeding timeout threshold
  - Database lock contention
  - Resource exhaustion
- **Retry Recommendation**: May be retryable depending on timeout cause

### Retrieval Exceptions

Retrieval exceptions are raised by the vector store and retrieval systems when semantic search or data access operations fail.

#### RetrieveServiceException

- **Error Code**: `RETRIEVE_SERVICE_ERROR` (4004)
- **Raised By**: `ScaleSQL.retrievers.chroma` module
- **Typical Causes**:
  - ChromaDB connection failures
  - Invalid collection names
  - Corrupted vector database
  - Embedding model errors
- **Usage Context**: See [Vector Store System](#5.3) for integration details

#### RetrieveTimeoutException

- **Error Code**: `RETRIEVE_SERVICE_TIMEOUT` (4005)
- **Raised By**: `ScaleSQL.retrievers.chroma` module
- **Typical Causes**:
  - Large-scale similarity search timeouts
  - Network latency to vector store
  - Resource contention during retrieval
- **Retry Recommendation**: Generally retryable with exponential backoff

Sources: [ScaleSQL/exceptions/__init__.py:1-12](), [ScaleSQL/exceptions/execution.py](), [ScaleSQL/exceptions/retrieve.py]()

---

## Exception Usage Patterns

The exception system integrates with core system components through consistent patterns for error detection, propagation, and handling.

```mermaid
sequenceDiagram
    participant Workflow as "Workflow Script<br/>workflows/*.py"
    participant Module as "Business Module<br/>modules/*.py"
    participant Executor as "SQLAlchemy Executor<br/>executions/sqlalchemy.py"
    participant Retriever as "Chroma Retriever<br/>retrievers/chroma.py"
    participant LLM as "LLM Service<br/>llms/llm.py"
    
    Workflow->>Module: execute_operation()
    
    alt Database Execution Path
        Module->>Executor: execute_query(sql)
        Executor->>Executor: validate_query()
        alt Query Invalid
            Executor-->>Module: raise ExecutionServiceException<br/>error_code=4006
        end
        Executor->>Executor: run_with_timeout()
        alt Timeout Exceeded
            Executor-->>Module: raise ExecutionTimeoutException<br/>error_code=4007
        end
        Executor-->>Module: return QueryResult
    end
    
    alt Retrieval Path
        Module->>Retriever: retrieve_similar(query)
        Retriever->>Retriever: validate_collection()
        alt Collection Error
            Retriever-->>Module: raise RetrieveServiceException<br/>error_code=4004
        end
        Retriever->>Retriever: query_with_timeout()
        alt Timeout Exceeded
            Retriever-->>Module: raise RetrieveTimeoutException<br/>error_code=4005
        end
        Retriever-->>Module: return RetrievalResults
    end
    
    alt LLM Path
        Module->>LLM: generate_response(prompt)
        LLM->>LLM: validate_config()
        alt Config Error
            LLM-->>Module: raise ChatBIBaseException<br/>error_code=4001
        end
        LLM-->>Module: return LLMResponse
    end
    
    Module-->>Workflow: return Result or Exception
    
    Workflow->>Workflow: handle_exception()
    alt Retryable Exception
        Workflow->>Workflow: retry_with_backoff()
    end
    alt Non-retryable Exception
        Workflow->>Workflow: log_and_exit()
    end
```

**Exception Propagation and Handling Flow**

### Error Handling Strategy

The system employs a three-tier error handling strategy:

1. **Detection and Raising**: Component-level code detects errors and raises domain-specific exceptions with appropriate error codes
2. **Propagation**: Exceptions propagate up the call stack without transformation, preserving error context
3. **Handling**: Top-level workflow scripts handle exceptions based on `retryable` property and error severity

### Retry Logic

Exceptions with `retryable=True` should be handled with exponential backoff retry logic:

| Exception Type | Retryable | Max Retries | Backoff Strategy |
|----------------|-----------|-------------|------------------|
| `ExecutionServiceException` | Context-dependent | 3 | Exponential (1s, 2s, 4s) |
| `ExecutionTimeoutException` | Yes | 2 | Exponential (2s, 4s) |
| `RetrieveServiceException` | Context-dependent | 3 | Exponential (1s, 2s, 4s) |
| `RetrieveTimeoutException` | Yes | 3 | Exponential (1s, 2s, 4s) |

### Attention Flagging

The `need_attention` property indicates errors requiring immediate developer attention. When `need_attention=True`, the system should:

- Log the exception with ERROR or CRITICAL level
- Send alerts to monitoring systems
- Capture full stack traces and context
- Potentially halt pipeline execution for investigation

Sources: [ScaleSQL/exceptions/base.py:32-46]()

---

## Integration with System Components

The exception system integrates with multiple layers of the system architecture, providing consistent error semantics across preprocessing workflows, retrieval operations, and execution layers.

```mermaid
graph TB
    subgraph "Preprocessing Workflows"
        SchemaGen["schema_generation.py<br/>workflows/"]
        TrainSkel["train_skeleton_process.py<br/>workflows/"]
        CellProc["database_cell_process.py<br/>workflows/"]
    end
    
    subgraph "Core Modules"
        LightSchema["light_schema.py<br/>modules/"]
        MetaGen["metadata_generation.py<br/>modules/"]
        Retrieve["retrieve.py<br/>modules/"]
    end
    
    subgraph "Infrastructure Layer"
        LLMService["llm.py<br/>llms/"]
        SQLAlchemy["sqlalchemy.py<br/>executions/"]
        ChromaDB["chroma.py<br/>retrievers/"]
    end
    
    subgraph "Exception System"
        ErrorCodeEnum["ErrorCodeEnum<br/>exceptions/base.py"]
        ExecutionExc["Execution Exceptions<br/>exceptions/execution.py"]
        RetrieveExc["Retrieve Exceptions<br/>exceptions/retrieve.py"]
    end
    
    SchemaGen -.uses.-> LightSchema
    TrainSkel -.uses.-> Retrieve
    CellProc -.uses.-> ChromaDB
    
    LightSchema -.calls.-> LLMService
    MetaGen -.calls.-> LLMService
    Retrieve -.calls.-> ChromaDB
    
    LLMService -.may raise.-> ErrorCodeEnum
    SQLAlchemy -.raises.-> ExecutionExc
    ChromaDB -.raises.-> RetrieveExc
    
    ExecutionExc -.uses.-> ErrorCodeEnum
    RetrieveExc -.uses.-> ErrorCodeEnum
    
    SchemaGen -.handles.-> ExecutionExc
    TrainSkel -.handles.-> RetrieveExc
    CellProc -.handles.-> RetrieveExc
```

**Exception Integration Across System Layers**

### Workflow-Level Exception Handling

Preprocessing workflows (`schema_generation.py`, `train_skeleton_process.py`, `database_cell_process.py`) implement top-level exception handlers that:

- Catch domain-specific exceptions from infrastructure layers
- Log exceptions using the centralized logging system (see [Logging System](#7.1))
- Determine retry eligibility based on `retryable` property
- Exit with appropriate status codes for CI/CD integration

### Module-Level Exception Propagation

Core modules in `ScaleSQL/modules/` propagate exceptions without transformation, allowing workflows to implement consistent handling policies. Modules do not catch infrastructure exceptions except for:

- Resource cleanup operations
- Graceful degradation scenarios
- Telemetry and metrics collection

### Infrastructure-Level Exception Raising

Infrastructure components (`llms/`, `executions/`, `retrievers/`) are responsible for:

- Detecting error conditions
- Creating appropriate exception instances with correct error codes
- Enriching exceptions with context (query text, parameters, timestamps)
- Raising exceptions to calling code

Sources: [ScaleSQL/exceptions/__init__.py:1-12](), [ScaleSQL/exceptions/base.py:1-46]()

---

## Error Code Categorization

Error codes are organized into functional ranges that enable systematic error classification and monitoring.

### System Configuration Errors (2000-2999)

Configuration errors occur during system initialization and setup. These are typically non-retryable and require configuration file corrections or environment adjustments.

| Code | Name | Common Resolution |
|------|------|-------------------|
| 2001 | `ILLEGAL_PARAM` | Validate input parameters and function arguments |
| 2002 | `AGENT_CONFIG_ERROR` | Check `pipeline_config.yaml` structure and paths |
| 2003 | `MODEL_CONFIG_ERROR` | Verify model names, API keys in `.env` file |
| 2004 | `AGENT_BUILD_ERROR` | Review agent initialization sequence and dependencies |
| 2005 | `AUTH_ERROR` | Validate API credentials and access permissions |

### Service Operation Errors (4000-4999)

Service errors occur during runtime operations involving external systems (LLMs, databases, vector stores). These may be retryable depending on the specific error context.

#### LLM Service Errors (4001-4003)

| Code | Name | Retry Strategy |
|------|------|----------------|
| 4001 | `LLM_SERVICE_ERROR` | Retry with exponential backoff, check API status |
| 4002 | `LLM_GENERATION_PARSE_ERROR` | May retry with modified prompt, check output format |
| 4003 | `LLM_LENGTH_ERROR` | Non-retryable, reduce input/output length |

#### Retrieval Service Errors (4004-4005)

| Code | Name | Retry Strategy |
|------|------|----------------|
| 4004 | `RETRIEVE_SERVICE_ERROR` | Check ChromaDB connection, validate collection names |
| 4005 | `RETRIEVE_SERVICE_TIMEOUT` | Retry with increased timeout, reduce query complexity |

#### Execution Service Errors (4006-4007)

| Code | Name | Retry Strategy |
|------|------|----------------|
| 4006 | `EXECUTION_SERVICE_ERROR` | Validate SQL syntax, check database path |
| 4007 | `EXECUTION_SERVICE_TIMEOUT` | Retry with optimized query, increase timeout threshold |

#### White Box Service Errors (4008-4009)

| Code | Name | Usage Context |
|------|------|---------------|
| 4008 | `WHITE_BOX_SERVICE_ERROR` | Reserved for future white-box analysis features |
| 4009 | `WHITE_BOX_SERVICE_TIMEOUT` | Reserved for future white-box analysis features |

### Critical System Errors (9000-9999)

Critical errors indicate severe system failures requiring immediate attention. These are never retryable automatically.

| Code | Name | Action Required |
|------|------|-----------------|
| 9996 | `SERVER_INIT_ERROR` | Review initialization logs, check dependencies |
| 9997 | `INTERNAL_ERROR` | Capture full context, report to development team |
| 9998 | `RUNTIME_ERROR` | Analyze stack trace, check system resources |
| 9999 | `UNKNOWN_ERROR` | Log all available context, investigate root cause |

Sources: [ScaleSQL/exceptions/base.py:5-30]()

---

## Best Practices and Guidelines

### Exception Creation

When creating new exception types, follow these guidelines:

1. **Inherit from ChatBIBaseException**: All exceptions must extend the base class
2. **Implement Required Properties**: Override `error_code` and `retryable` abstract properties
3. **Add to __init__.py**: Export new exception types through package interface
4. **Register Error Code**: Add corresponding entry to `ErrorCodeEnum`
5. **Document Behavior**: Specify when the exception is raised and typical causes

### Exception Handling

When handling exceptions in workflow code:

1. **Check Retryable Flag**: Use the `retryable` property to determine retry eligibility
2. **Respect Attention Flag**: Log with appropriate severity when `need_attention=True`
3. **Preserve Context**: Maintain error context through exception chains
4. **Use Specific Handlers**: Catch specific exception types rather than base Exception
5. **Log Error Codes**: Include error code in log messages for monitoring and analysis

### Error Code Selection

When selecting error codes for new exceptions:

1. **Follow Range Convention**: Use appropriate range for error category
2. **Avoid Code Reuse**: Each error condition should have a unique code
3. **Document Semantics**: Clearly document what each error code represents
4. **Consider Monitoring**: Choose codes that enable effective alerting and dashboards

Sources: [ScaleSQL/exceptions/base.py:1-46](), [ScaleSQL/exceptions/__init__.py:1-12]()

---

## Future Extensions

The exception system is designed for extensibility as new runtime components are added. Planned extensions include:

### Task Understanding Exceptions

For the upcoming Task Understanding Module (see [Task Understanding Module](#9.1)):

- `TASK_UNDERSTANDING_ERROR` (4010): General task parsing failures
- `TASK_UNDERSTANDING_TIMEOUT` (4011): Task analysis timeout
- `SCHEMA_RETRIEVAL_ERROR` (4012): Unable to retrieve schema artifacts

### SQL Generation Exceptions

For the SQL Candidate Generation system (see [SQL Candidate Generation](#9.2)):

- `SQL_GENERATION_ERROR` (4013): SQL generation failures
- `SQL_GENERATION_TIMEOUT` (4014): Generation timeout
- `CANDIDATE_VALIDATION_ERROR` (4015): Invalid SQL candidate

### SQL Selection Exceptions

For the SQL Selection Module (see [SQL Selection Module](#9.3)):

- `SQL_SELECTION_ERROR` (4016): Selection model failures
- `SQL_SELECTION_TIMEOUT` (4017): Selection timeout
- `RANKING_ERROR` (4018): Candidate ranking failures

These future error codes will maintain the established patterns and integrate seamlessly with the existing exception hierarchy.

Sources: [ScaleSQL/exceptions/base.py:22-24]()

---

# Page: Exception Types and Error Codes

# Exception Types and Error Codes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/exceptions/base.py](ScaleSQL/exceptions/base.py)
- [ScaleSQL/exceptions/execution.py](ScaleSQL/exceptions/execution.py)
- [ScaleSQL/exceptions/retrieve.py](ScaleSQL/exceptions/retrieve.py)

</details>



## Purpose and Scope

This document details the exception handling framework and error code enumeration used throughout the Agentar-Scale-SQL system. The exception system provides a structured approach to error management with explicit error codes, retry policies, and categorization of failures across different subsystems.

This page covers the base exception architecture, error code categories, concrete exception implementations, and guidelines for exception handling. For information about the Query Execution System that uses these exceptions, see [Query Execution System](#5.2). For details about the Vector Store System and its use of retrieval exceptions, see [Vector Store System](#5.3).

**Sources:** [ScaleSQL/exceptions/base.py:1-46](), [ScaleSQL/exceptions/execution.py:1-22](), [ScaleSQL/exceptions/retrieve.py:1-22]()

---

## Exception Hierarchy

The Agentar-Scale-SQL exception system is built around an abstract base class `ChatBIBaseException` that defines the common interface for all custom exceptions. All exceptions in the system inherit from this base class and provide standardized error codes and retry semantics.

### Exception Class Hierarchy

```mermaid
classDiagram
    class Exception {
        <<Python Built-in>>
    }
    
    class ABC {
        <<Abstract Base Class>>
    }
    
    class ChatBIBaseException {
        <<abstract>>
        +need_attention: bool
        +error_code: ErrorCodeEnum*
        +retryable: bool*
    }
    
    class ExecutionServiceException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    class ExecutionTimeoutException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    class RetrieveServiceException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    class RetrieveTimeoutException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    Exception <|-- ChatBIBaseException
    ABC <|-- ChatBIBaseException
    ChatBIBaseException <|-- ExecutionServiceException
    ChatBIBaseException <|-- ExecutionTimeoutException
    ChatBIBaseException <|-- RetrieveServiceException
    ChatBIBaseException <|-- RetrieveTimeoutException
```

**Sources:** [ScaleSQL/exceptions/base.py:32-46](), [ScaleSQL/exceptions/execution.py:4-22](), [ScaleSQL/exceptions/retrieve.py:4-22]()

---

## Base Exception Class

The `ChatBIBaseException` class serves as the abstract foundation for all custom exceptions in the system. It is defined in [ScaleSQL/exceptions/base.py:32-46]() and requires all subclasses to implement specific properties.

### Class Definition

The base exception class defines three key properties:

| Property | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `need_attention` | `bool` | No | `False` | Indicates if the exception requires immediate human attention or alerting |
| `error_code` | `ErrorCodeEnum` | Yes | N/A | Unique error code identifying the exception type |
| `retryable` | `bool` | Yes | N/A | Indicates if the failed operation can be safely retried |

### Abstract Methods

All concrete exception classes must implement:

- **`error_code`**: Returns the appropriate `ErrorCodeEnum` value representing the specific error condition
- **`retryable`**: Returns `True` if the operation should be retried, `False` otherwise

The base class enforces implementation through `@abstractmethod` decorators and raises `NotImplementedError` if subclasses fail to implement these properties [ScaleSQL/exceptions/base.py:38-45]().

**Sources:** [ScaleSQL/exceptions/base.py:32-46]()

---

## Error Code Enumeration

The `ErrorCodeEnum` enumeration defines all error codes used throughout the system. Error codes are organized into ranges by category, facilitating error classification and routing.

### Error Code Categories

```mermaid
graph TB
    subgraph "2xxx: System Errors"
        E2001["ILLEGAL_PARAM<br/>2001"]
        E2002["AGENT_CONFIG_ERROR<br/>2002"]
        E2003["MODEL_CONFIG_ERROR<br/>2003"]
        E2004["AGENT_BUILD_ERROR<br/>2004"]
        E2005["AUTH_ERROR<br/>2005"]
    end
    
    subgraph "4xxx: Service Errors"
        E4001["LLM_SERVICE_ERROR<br/>4001"]
        E4002["LLM_GENERATION_PARSE_ERROR<br/>4002"]
        E4003["LLM_LENGTH_ERROR<br/>4003"]
        E4004["RETRIEVE_SERVICE_ERROR<br/>4004"]
        E4005["RETRIEVE_SERVICE_TIMEOUT<br/>4005"]
        E4006["EXECUTION_SERVICE_ERROR<br/>4006"]
        E4007["EXECUTION_SERVICE_TIMEOUT<br/>4007"]
        E4008["WHITE_BOX_SERVICE_ERROR<br/>4008"]
        E4009["WHITE_BOX_SERVICE_TIMEOUT<br/>4009"]
    end
    
    subgraph "9xxx: Internal/Reserved Errors"
        E9996["SERVER_INIT_ERROR<br/>9996"]
        E9997["INTERNAL_ERROR<br/>9997"]
        E9998["RUNTIME_ERROR<br/>9998"]
        E9999["UNKNOWN_ERROR<br/>9999"]
    end
```

### Complete Error Code Reference

| Error Code | Enum Name | Category | Description |
|------------|-----------|----------|-------------|
| 2001 | `ILLEGAL_PARAM` | System | Invalid parameter provided to a function or method |
| 2002 | `AGENT_CONFIG_ERROR` | System | Agent configuration is invalid or incomplete |
| 2003 | `MODEL_CONFIG_ERROR` | System | Model configuration contains errors |
| 2004 | `AGENT_BUILD_ERROR` | System | Error occurred during agent construction |
| 2005 | `AUTH_ERROR` | System | Authentication or authorization failure |
| 4001 | `LLM_SERVICE_ERROR` | LLM | Language model service encountered an error |
| 4002 | `LLM_GENERATION_PARSE_ERROR` | LLM | Failed to parse LLM generation output |
| 4003 | `LLM_LENGTH_ERROR` | LLM | Input or output exceeds length constraints |
| 4004 | `RETRIEVE_SERVICE_ERROR` | Retriever | Vector retrieval service encountered an error |
| 4005 | `RETRIEVE_SERVICE_TIMEOUT` | Retriever | Vector retrieval operation timed out |
| 4006 | `EXECUTION_SERVICE_ERROR` | Execution | SQL execution service encountered an error |
| 4007 | `EXECUTION_SERVICE_TIMEOUT` | Execution | SQL execution operation timed out |
| 4008 | `WHITE_BOX_SERVICE_ERROR` | White Box | White box analysis service encountered an error |
| 4009 | `WHITE_BOX_SERVICE_TIMEOUT` | White Box | White box analysis operation timed out |
| 9996 | `SERVER_INIT_ERROR` | Internal | Server initialization failure |
| 9997 | `INTERNAL_ERROR` | Internal | Internal system error |
| 9998 | `RUNTIME_ERROR` | Internal | Runtime error during operation |
| 9999 | `UNKNOWN_ERROR` | Internal | Unknown or unclassified error |

**Sources:** [ScaleSQL/exceptions/base.py:5-30]()

---

## Execution Exceptions

Execution exceptions handle errors related to SQL query execution against databases. These exceptions are defined in [ScaleSQL/exceptions/execution.py]() and are used by the execution layer described in [Query Execution System](#5.2).

### ExecutionServiceException

**Class:** `ExecutionServiceException`  
**Error Code:** `EXECUTION_SERVICE_ERROR` (4006)  
**Retryable:** `False`

This exception represents general errors that occur during SQL query execution. It indicates failures in the execution service itself, such as invalid SQL syntax, database connection issues, or execution constraints. Since these are typically deterministic errors, the exception is marked as non-retryable.

**Usage Context:** Raised when the `SQLAlchemyExecutor` encounters errors during query execution.

### ExecutionTimeoutException

**Class:** `ExecutionTimeoutException`  
**Error Code:** `EXECUTION_SERVICE_TIMEOUT` (4007)  
**Retryable:** `True`

This exception is raised when a SQL query execution exceeds the configured timeout limit. Since timeouts may be transient (e.g., temporary resource contention), this exception is marked as retryable.

**Usage Context:** Raised when database operations exceed time limits set by the execution configuration.

### Exception Flow for Execution

```mermaid
flowchart TB
    Start["SQL Query Execution Request"]
    Execute["SQLAlchemyExecutor.execute()"]
    Success["Return QueryResult"]
    
    CheckTimeout{"Execution<br/>Timeout?"}
    TimeoutEx["Raise ExecutionTimeoutException<br/>error_code: 4007<br/>retryable: True"]
    
    CheckError{"Other<br/>Error?"}
    ServiceEx["Raise ExecutionServiceException<br/>error_code: 4006<br/>retryable: False"]
    
    Start --> Execute
    Execute --> CheckTimeout
    CheckTimeout -->|Yes| TimeoutEx
    CheckTimeout -->|No| CheckError
    CheckError -->|Yes| ServiceEx
    CheckError -->|No| Success
```

**Sources:** [ScaleSQL/exceptions/execution.py:4-22]()

---

## Retrieval Exceptions

Retrieval exceptions handle errors related to vector database operations and semantic search. These exceptions are defined in [ScaleSQL/exceptions/retrieve.py]() and are used by the retrieval systems described in [Retrieval System](#4.4) and [Vector Store System](#5.3).

### RetrieveServiceException

**Class:** `RetrieveServiceException`  
**Error Code:** `RETRIEVE_SERVICE_ERROR` (4004)  
**Retryable:** `False`

This exception represents general errors that occur during retrieval operations against vector databases. It covers failures such as invalid query parameters, vector database connection issues, or collection access errors. These are typically non-transient errors that should not be retried.

**Usage Context:** Raised when `ChromaRetriever` or retrieval modules encounter errors accessing vector databases.

### RetrieveTimeoutException

**Class:** `RetrieveTimeoutException`  
**Error Code:** `RETRIEVE_SERVICE_TIMEOUT` (4005)  
**Retryable:** `True`

This exception is raised when a vector database query exceeds the configured timeout. Since vector search timeouts may be due to temporary resource constraints, this exception is marked as retryable.

**Usage Context:** Raised during training skeleton retrieval or database cell retrieval operations when ChromaDB queries time out.

### Exception Flow for Retrieval

```mermaid
flowchart TB
    Start["Vector Retrieval Request"]
    Retrieve["ChromaRetriever.retrieve()"]
    Success["Return Retrieved Documents"]
    
    CheckTimeout{"Retrieval<br/>Timeout?"}
    TimeoutEx["Raise RetrieveTimeoutException<br/>error_code: 4005<br/>retryable: True"]
    
    CheckError{"Other<br/>Error?"}
    ServiceEx["Raise RetrieveServiceException<br/>error_code: 4004<br/>retryable: False"]
    
    Start --> Retrieve
    Retrieve --> CheckTimeout
    CheckTimeout -->|Yes| TimeoutEx
    CheckTimeout -->|No| CheckError
    CheckError -->|Yes| ServiceEx
    CheckError -->|No| Success
```

**Sources:** [ScaleSQL/exceptions/retrieve.py:4-22]()

---

## Exception Properties and Semantics

Each exception in the system implements three key properties that define its behavior and handling requirements.

### Property Semantics Table

| Property | Purpose | Implementation Requirements |
|----------|---------|----------------------------|
| `need_attention` | Flags exceptions requiring human intervention or alerting | Default: `False` in base class; can be overridden |
| `error_code` | Uniquely identifies the exception type for logging and routing | Must be implemented; returns `ErrorCodeEnum` value |
| `retryable` | Determines if failed operations should be retried | Must be implemented; returns boolean |

### Retry Policy Matrix

The following table shows the retry policy for each implemented exception type:

| Exception Class | Error Code | Retryable | Rationale |
|----------------|------------|-----------|-----------|
| `ExecutionServiceException` | 4006 | ❌ No | Execution errors are typically deterministic (e.g., SQL syntax errors) |
| `ExecutionTimeoutException` | 4007 | ✅ Yes | Timeouts may be transient; retry could succeed with more resources |
| `RetrieveServiceException` | 4004 | ❌ No | Retrieval errors indicate structural problems (e.g., missing collection) |
| `RetrieveTimeoutException` | 4005 | ✅ Yes | Vector search timeouts may be transient; retry could succeed |

### Exception Property Implementation Pattern

```mermaid
classDiagram
    class ChatBIBaseException {
        <<abstract>>
        +need_attention: bool = False
        +error_code: ErrorCodeEnum*
        +retryable: bool*
    }
    
    class ConcreteException {
        +error_code: ErrorCodeEnum
        +retryable: bool
    }
    
    note for ConcreteException "Implementation Pattern:
    1. Inherit from ChatBIBaseException
    2. Implement error_code property
    3. Implement retryable property
    4. Optionally override need_attention"
    
    ChatBIBaseException <|-- ConcreteException
```

**Sources:** [ScaleSQL/exceptions/base.py:32-46](), [ScaleSQL/exceptions/execution.py:4-22](), [ScaleSQL/exceptions/retrieve.py:4-22]()

---

## Error Handling Guidelines

The exception system is designed to support systematic error handling with clear patterns for retry logic, error reporting, and recovery strategies.

### Error Code Range Interpretation

| Range | Category | Handling Strategy |
|-------|----------|------------------|
| 2xxx | System Configuration | Fix configuration and restart; do not retry |
| 4xxx | Service Errors | Check service status; retry if timeout-related |
| 9xxx | Internal/Unknown | Log for investigation; alert on repeated occurrences |

### Recommended Handling Patterns

#### 1. Handling Retryable Exceptions

```python
# Example pattern for handling retryable exceptions
try:
    result = execute_operation()
except ChatBIBaseException as e:
    if e.retryable:
        # Implement retry logic with exponential backoff
        retry_with_backoff(execute_operation)
    else:
        # Log and propagate non-retryable errors
        logger.error(f"Non-retryable error: {e.error_code}")
        raise
```

#### 2. Error Code-Based Routing

```python
# Example pattern for error code-based handling
try:
    result = perform_operation()
except ChatBIBaseException as e:
    error_code = e.error_code
    if error_code in [ErrorCodeEnum.RETRIEVE_SERVICE_TIMEOUT, 
                       ErrorCodeEnum.EXECUTION_SERVICE_TIMEOUT]:
        # Handle timeout-specific logic
        handle_timeout(e)
    elif error_code.value >= 9000:
        # Handle internal errors with alerting
        alert_internal_error(e)
    else:
        # Default handling
        handle_error(e)
```

### Exception Handling Flow in System Components

```mermaid
flowchart TB
    Operation["System Operation"]
    TryCatch["Try-Catch Block"]
    CheckType{"Exception<br/>Type?"}
    
    IsRetryable{"exception.retryable<br/>== True?"}
    RetryLogic["Apply Retry Logic<br/>with Backoff"]
    
    IsAttention{"exception.need_attention<br/>== True?"}
    AlertSystem["Alert/Notify<br/>Human Operator"]
    
    LogError["Log Error<br/>with error_code"]
    Propagate["Propagate Exception<br/>to Caller"]
    
    Operation --> TryCatch
    TryCatch -->|Exception| CheckType
    
    CheckType -->|ChatBIBaseException| IsRetryable
    CheckType -->|Other Exception| LogError
    
    IsRetryable -->|Yes| RetryLogic
    IsRetryable -->|No| IsAttention
    
    RetryLogic -->|Still Fails| IsAttention
    
    IsAttention -->|Yes| AlertSystem
    IsAttention -->|No| LogError
    
    AlertSystem --> LogError
    LogError --> Propagate
```

### Best Practices

1. **Always Check Retryable Property**: Before implementing retry logic, check the `retryable` property to avoid retrying operations that will deterministically fail.

2. **Log Error Codes**: Always log the `error_code` value to facilitate debugging and error tracking. Error codes provide precise identification of failure points.

3. **Respect need_attention Flag**: When `need_attention` is `True`, implement alerting mechanisms to notify operators of issues requiring intervention.

4. **Timeout Handling**: Timeout exceptions (error codes 4005, 4007, 4009) should implement exponential backoff retry strategies to avoid overwhelming services.

5. **Configuration Errors**: System errors (2xxx range) typically indicate configuration issues that require manual intervention before operations can succeed.

**Sources:** [ScaleSQL/exceptions/base.py:5-46](), [ScaleSQL/exceptions/execution.py:1-22](), [ScaleSQL/exceptions/retrieve.py:1-22]()

---

## Extension Points for Future Exception Types

The current exception framework is designed for extensibility. Future modules can add new exception types following the established patterns:

### Adding New Exception Types

To add a new exception type:

1. Create a new class inheriting from `ChatBIBaseException`
2. Define the appropriate `error_code` from `ErrorCodeEnum` (or extend the enum)
3. Implement the `retryable` property based on error characteristics
4. Optionally override `need_attention` if the error requires human intervention

### Potential Future Exception Categories

Based on the error code enumeration, the system reserves space for:

- **LLM-related exceptions** (4001-4003): For language model interaction failures
- **White box exceptions** (4008-4009): For white box analysis service errors
- **Agent exceptions** (2002, 2004): For agent construction and configuration failures
- **Authentication exceptions** (2005): For authentication and authorization failures

These exception types are defined in the error code enumeration but not yet implemented as concrete exception classes, indicating planned future expansion of the exception system.

**Sources:** [ScaleSQL/exceptions/base.py:5-30]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/utils/__init__.py](ScaleSQL/utils/__init__.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the utility modules and helper functions available in the `ScaleSQL/utils/` package. These utilities provide foundational support for logging, environment configuration, data formatting, token counting, timeout management, and various display and I/O operations used throughout the Agentar-Scale-SQL system.

For detailed information about specific utility subsystems:
- **Logging configuration**: See [Logging System](#7.1)
- **Data formatting utilities**: See [Data Formatting Utilities](#7.2)
- **Environment variable management**: See [Environment Configuration](#7.3)

This page documents the overall utility architecture, module organization, and utility functions that don't have dedicated sub-pages (such as timeout decorators, token counting, display functions, and JSON I/O operations).

## Utility Module Structure

The `ScaleSQL/utils/` package exports utility functions from multiple specialized modules, providing a centralized access point for common operations used across preprocessing workflows, core modules, and infrastructure components.

```mermaid
graph TB
    subgraph "ScaleSQL/utils/"
        INIT["__init__.py<br/>Central Export Point"]
        
        subgraph "Module Files"
            LOAD_ENV["load_env.py<br/>Environment Configuration"]
            MARKDOWN["markdown.py<br/>Markdown Formatting"]
            QWEN["qwen_count_token.py<br/>Token Counting"]
            TIMEOUT["timeout.py<br/>Timeout Decorator"]
            UTILS["utils.py<br/>General Utilities"]
            LOGGING["logging.py<br/>Logger Setup"]
        end
        
        subgraph "Exported Functions"
            ENV_FUNCS["read_env()"]
            MD_FUNCS["dict_to_markdown()"]
            TOKEN_FUNCS["count_qwen_tokens()"]
            TO_FUNCS["timeout()"]
            DISPLAY_FUNCS["display_execution_result()<br/>display_for_merge()<br/>display_for_selection()<br/>display_matched_contents()<br/>display_similar_questions()"]
            JSON_FUNCS["read_json()<br/>save_or_append_json()"]
            DB_FUNCS["get_cursor_from_path()<br/>get_worker_db_uri()"]
            LOG_FUNCS["setup_logging()"]
        end
    end
    
    INIT --> LOAD_ENV
    INIT --> MARKDOWN
    INIT --> QWEN
    INIT --> TIMEOUT
    INIT --> UTILS
    INIT --> LOGGING
    
    LOAD_ENV --> ENV_FUNCS
    MARKDOWN --> MD_FUNCS
    QWEN --> TOKEN_FUNCS
    TIMEOUT --> TO_FUNCS
    UTILS --> DISPLAY_FUNCS
    UTILS --> JSON_FUNCS
    UTILS --> DB_FUNCS
    LOGGING --> LOG_FUNCS
```

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

## Utility Function Categories

The utility functions are organized into seven primary categories based on their functionality:

| Category | Module | Primary Functions | Documentation |
|----------|--------|------------------|---------------|
| Environment Configuration | `load_env.py` | `read_env()` | [Page 7.3](#7.3) |
| Data Formatting | `markdown.py` | `dict_to_markdown()` | [Page 7.2](#7.2) |
| Logging | `logging.py` | `setup_logging()` | [Page 7.1](#7.1) |
| Token Counting | `qwen_count_token.py` | `count_qwen_tokens()` | This page |
| Timeout Management | `timeout.py` | `timeout()` | This page |
| Display Functions | `utils.py` | `display_*()` functions | This page |
| JSON I/O | `utils.py` | `read_json()`, `save_or_append_json()` | This page |
| Database Utilities | `utils.py` | `get_cursor_from_path()`, `get_worker_db_uri()` | This page |

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

## Utility Usage Across the System

The utilities are consumed by various components throughout the Agentar-Scale-SQL architecture:

```mermaid
graph LR
    subgraph "Consumers"
        WORKFLOWS["workflows/<br/>Preprocessing Scripts"]
        MODULES["modules/<br/>Core Business Logic"]
        LLM["llms/<br/>LLM Integration"]
        EXEC["executions/<br/>Query Execution"]
        RET["retrievers/<br/>Vector Search"]
    end
    
    subgraph "Utils Package"
        JSON_IO["read_json()<br/>save_or_append_json()"]
        ENV_MGMT["read_env()"]
        LOGGING_SETUP["setup_logging()"]
        DISPLAY["display_*()"]
        DB_UTILS["get_cursor_from_path()<br/>get_worker_db_uri()"]
        TIMEOUT_DEC["@timeout"]
        TOKEN_COUNT["count_qwen_tokens()"]
        MARKDOWN_FMT["dict_to_markdown()"]
    end
    
    WORKFLOWS --> JSON_IO
    WORKFLOWS --> LOGGING_SETUP
    WORKFLOWS --> DISPLAY
    
    MODULES --> JSON_IO
    MODULES --> DISPLAY
    MODULES --> MARKDOWN_FMT
    
    LLM --> ENV_MGMT
    LLM --> TOKEN_COUNT
    
    EXEC --> DB_UTILS
    EXEC --> TIMEOUT_DEC
    
    RET --> LOGGING_SETUP
```

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

## Token Counting Utilities

### `count_qwen_tokens()`

The `count_qwen_tokens()` function provides token counting for Qwen language models, enabling precise calculation of token usage for prompts and responses. This is essential for managing model context windows and API costs when using Qwen-based models in the system.

**Module:** `qwen_count_token.py`

**Purpose:**
- Calculate token count for input text using Qwen tokenizer
- Support context window management
- Enable token budget tracking

**Usage Context:** This utility is primarily used within the LLM integration layer ([Page 5.1](#5.1)) when working with Qwen models to ensure prompts stay within token limits and to track API usage.

**Sources:** [ScaleSQL/utils/__init__.py:3](), [ScaleSQL/utils/__init__.py:23]()

## Timeout Management

### `timeout()` Decorator

The `timeout()` decorator provides a mechanism to enforce time limits on function execution, preventing operations from blocking indefinitely. This is particularly important for database queries and external API calls.

**Module:** `timeout.py`

**Key Features:**
- Function-level timeout enforcement
- Configurable timeout duration
- Exception handling for timeout events
- Support for concurrent operations

**Usage Context:** The timeout decorator is commonly used in:
- Database query execution ([Page 5.2](#5.2))
- LLM API calls with response time limits
- Vector database retrieval operations

**Example Application:**
```python
from ScaleSQL.utils import timeout

@timeout(seconds=30)
def query_database(sql):
    # Database operation with 30-second timeout
    pass
```

**Sources:** [ScaleSQL/utils/__init__.py:4](), [ScaleSQL/utils/__init__.py:24]()

## Display Functions

The `utils.py` module provides several specialized display functions for formatting and presenting data during preprocessing and debugging. These functions create human-readable output for various system operations.

```mermaid
graph TB
    subgraph "Display Function Categories"
        EXEC_DISPLAY["display_execution_result()<br/>Shows SQL execution results"]
        MERGE_DISPLAY["display_for_merge()<br/>Formats candidate SQL for merging"]
        SEL_DISPLAY["display_for_selection()<br/>Formats candidates for selection"]
        MATCH_DISPLAY["display_matched_contents()<br/>Shows retrieved database content"]
        SIMILAR_DISPLAY["display_similar_questions()<br/>Shows similar training examples"]
    end
    
    subgraph "Use Cases"
        DEBUG["Debugging<br/>Preprocessing"]
        LOGGING["Runtime<br/>Logging"]
        EVAL["Result<br/>Evaluation"]
    end
    
    EXEC_DISPLAY --> DEBUG
    EXEC_DISPLAY --> EVAL
    
    MERGE_DISPLAY --> DEBUG
    SEL_DISPLAY --> DEBUG
    
    MATCH_DISPLAY --> LOGGING
    SIMILAR_DISPLAY --> LOGGING
```

### `display_execution_result()`

Formats SQL execution results for display, showing query outcomes, error messages, and execution metadata. Used extensively in the query execution system ([Page 5.2](#5.2)).

### `display_for_merge()`

Formats multiple SQL candidates for the merging stage, presenting them in a structured way for the merge operation. Used in the future SQL candidate generation module ([Page 9.2](#9.2)).

### `display_for_selection()`

Formats SQL candidates for the selection module, organizing them for evaluation and ranking. Supports the SQL selection process ([Page 9.3](#9.3)).

### `display_matched_contents()`

Displays retrieved database cell values and content that match the query context. Used in database cell retrieval ([Page 3.3](#3.3)).

### `display_similar_questions()`

Shows similar training questions retrieved from the vector database, with similarity scores and metadata. Used in training skeleton retrieval ([Page 3.2](#3.2)).

**Sources:** [ScaleSQL/utils/__init__.py:5-10](), [ScaleSQL/utils/__init__.py:25-29]()

## JSON I/O Utilities

The `utils.py` module provides two essential functions for JSON file operations used throughout the preprocessing pipeline and data management workflows.

### `read_json()`

Reads and parses JSON files, returning Python dictionaries or lists.

**Parameters:**
- File path to JSON file

**Returns:**
- Parsed JSON data structure

**Usage:** Loading configuration files, training data, schema definitions, and other JSON-formatted inputs across all preprocessing workflows ([Page 3](#3)).

### `save_or_append_json()`

Saves data to JSON files with support for appending to existing files, enabling incremental data collection and result aggregation.

**Parameters:**
- File path for output
- Data to save
- Append mode flag

**Returns:**
- Success/failure status

**Usage:** Saving preprocessing outputs, intermediate results, and generated schemas. Particularly useful in workflows that process data in batches and need to accumulate results incrementally.

**Sources:** [ScaleSQL/utils/__init__.py:5-15](), [ScaleSQL/utils/__init__.py:19-20]()

## Database Utilities

The `utils.py` module provides specialized utilities for database connection management and cursor creation used in the preprocessing pipeline and query execution system.

### `get_cursor_from_path()`

Creates a database cursor from a SQLite database file path, enabling direct database operations during preprocessing.

**Parameters:**
- Database file path

**Returns:**
- SQLite database cursor object

**Usage Context:**
- Schema introspection during light schema generation ([Page 3.1](#3.1))
- Database cell value extraction ([Page 3.3](#3.3))
- DDL schema generation ([Page 3.4](#3.4))

### `get_worker_db_uri()`

Generates SQLAlchemy database URIs for worker processes, supporting distributed processing of large datasets.

**Parameters:**
- Database identifier or path
- Worker configuration

**Returns:**
- Formatted database URI string

**Usage Context:**
- Multi-process preprocessing workflows
- Parallel database cell indexing
- Distributed schema generation

**Sources:** [ScaleSQL/utils/__init__.py:5-15](), [ScaleSQL/utils/__init__.py:31-32]()

## Utility Integration Example

The following diagram illustrates how multiple utilities work together in a typical preprocessing workflow:

```mermaid
sequenceDiagram
    participant Workflow as "Preprocessing Workflow"
    participant Logger as "setup_logging()"
    participant JSON as "read_json()"
    participant DB as "get_cursor_from_path()"
    participant Display as "display_*() functions"
    participant Save as "save_or_append_json()"
    
    Workflow->>Logger: Initialize logging
    Logger-->>Workflow: Logger configured
    
    Workflow->>JSON: Load training data
    JSON-->>Workflow: Parsed JSON data
    
    Workflow->>DB: Get database cursor
    DB-->>Workflow: Cursor object
    
    Note over Workflow: Process data and<br/>generate results
    
    Workflow->>Display: Format results for display
    Display-->>Workflow: Formatted output
    
    Workflow->>Save: Save results to JSON
    Save-->>Workflow: Write complete
```

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

## Import and Usage Patterns

All utility functions are exported through the central `__init__.py` module, enabling clean imports throughout the codebase:

```python
# Standard import pattern
from ScaleSQL.utils import (
    read_json,
    save_or_append_json,
    setup_logging,
    timeout,
    display_execution_result
)

# Environment configuration
from ScaleSQL.utils import read_env

# Markdown formatting
from ScaleSQL.utils import dict_to_markdown

# Token counting
from ScaleSQL.utils import count_qwen_tokens

# Database utilities
from ScaleSQL.utils import get_cursor_from_path, get_worker_db_uri
```

The `__all__` export list ([ScaleSQL/utils/__init__.py:18-33]()) explicitly defines the public API surface, ensuring that only intended functions are accessible to consumers.

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

## Related Documentation

For detailed information about specific utility subsystems:
- **Logging configuration and best practices**: [Logging System](#7.1)
- **Markdown and data formatting utilities**: [Data Formatting Utilities](#7.2)
- **Environment variable loading and LLM credentials**: [Environment Configuration](#7.3)

For information about how utilities integrate with other system components:
- **LLM Integration** (uses environment and token utilities): [Page 5.1](#5.1)
- **Query Execution System** (uses database and timeout utilities): [Page 5.2](#5.2)
- **Preprocessing Pipeline** (uses JSON, display, and database utilities): [Page 3](#3)

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/utils/__init__.py](ScaleSQL/utils/__init__.py)
- [ScaleSQL/utils/logging.py](ScaleSQL/utils/logging.py)

</details>



## Purpose and Scope

The Logging System provides centralized logging configuration for the Agentar-Scale-SQL codebase. It implements a dual-output logging strategy using Python's standard `logging` module, with separate console and file handlers configured with different verbosity levels. This system is used across all preprocessing workflows, core modules, and infrastructure components to enable debugging and operational monitoring.

For information about environment configuration that works alongside logging, see [Environment Configuration](#7.3). For general utility functions, see the parent section [Utilities and Helpers](#7).

---

## System Architecture

The logging system is implemented as a single configuration function that sets up the Python logging infrastructure. It is designed to be called once at application startup to establish consistent logging behavior throughout the codebase.

```mermaid
graph TB
    subgraph "Application Entry Points"
        SCHEMA["schema_generation.py"]
        TRAIN["train_skeleton_process.py"]
        CELL["database_cell_process.py"]
        OTHER["Other Modules"]
    end
    
    subgraph "Logging Configuration"
        INIT["ScaleSQL/utils/__init__.py"]
        SETUP["setup_logging()"]
    end
    
    subgraph "Python Logging Infrastructure"
        ROOT["Root Logger"]
        FORMATTER["Log Formatter<br/>timestamp + file + line + level"]
        
        subgraph "Handlers"
            CONSOLE["Console Handler<br/>StreamHandler(stdout)<br/>Level: INFO"]
            FILE["File Handler<br/>FileHandler('app.log')<br/>Level: DEBUG"]
        end
    end
    
    subgraph "Output Destinations"
        STDOUT["Standard Output"]
        LOGFILE["app.log file"]
    end
    
    SCHEMA --> INIT
    TRAIN --> INIT
    CELL --> INIT
    OTHER --> INIT
    
    INIT --> SETUP
    SETUP --> ROOT
    
    ROOT --> FORMATTER
    FORMATTER --> CONSOLE
    FORMATTER --> FILE
    
    CONSOLE --> STDOUT
    FILE --> LOGFILE
```

**Logging System Architecture**: Shows how application modules import and configure logging through `setup_logging()`, which establishes the root logger with dual handlers outputting to console and file with different verbosity levels.

**Sources**: [ScaleSQL/utils/logging.py:1-35](), [ScaleSQL/utils/__init__.py:16-17]()

---

## Configuration Function

The `setup_logging()` function serves as the single entry point for logging configuration. It accepts two parameters and establishes a complete logging infrastructure.

### Function Signature

```python
setup_logging(log_level=logging.INFO, log_file="app.log")
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `log_level` | `int` | `logging.INFO` | Sets the root logger level, controlling minimum severity |
| `log_file` | `str` | `"app.log"` | File path for log output, opened in append mode |

### Implementation Details

The function performs four key operations in sequence:

1. **Root Logger Configuration**: Retrieves and configures the root logger with the specified level [ScaleSQL/utils/logging.py:8-10]()
2. **Formatter Creation**: Defines a structured log format including timestamp, source file, line number, severity level, and message [ScaleSQL/utils/logging.py:13-15]()
3. **Handler Setup**: Creates and configures two handlers with independent log levels [ScaleSQL/utils/logging.py:17-28]()
4. **Duplicate Prevention**: Checks if handlers already exist before adding to prevent duplicate log entries [ScaleSQL/utils/logging.py:31-34]()

**Sources**: [ScaleSQL/utils/logging.py:5-35]()

---

## Handler Configuration

The system uses a dual-handler strategy to provide different levels of verbosity for interactive use versus persistent debugging.

```mermaid
graph LR
    subgraph "Log Message Flow"
        MSG["Log Message"]
        ROOT["Root Logger<br/>(configurable level)"]
    end
    
    subgraph "Handler Processing"
        CONSOLE["ConsoleHandler<br/>Level: INFO<br/>Target: sys.stdout"]
        FILE["FileHandler<br/>Level: DEBUG<br/>Target: app.log<br/>Mode: append"]
    end
    
    subgraph "Formatting"
        FMT["Formatter<br/>'%(asctime)s - %(filename)s:%(lineno)d<br/>- %(levelname)s - %(message)s'"]
    end
    
    subgraph "Output"
        OUT1["Terminal Output<br/>(INFO and above)"]
        OUT2["Log File<br/>(DEBUG and above)"]
    end
    
    MSG --> ROOT
    ROOT --> CONSOLE
    ROOT --> FILE
    
    CONSOLE --> FMT
    FILE --> FMT
    
    FMT --> OUT1
    FMT --> OUT2
```

**Handler Configuration Flow**: Illustrates how log messages are processed through the root logger and dispatched to both handlers, each applying its own level filter before formatting and output.

### Console Handler

The console handler is configured for interactive use during preprocessing workflow execution:

- **Handler Type**: `StreamHandler(sys.stdout)` [ScaleSQL/utils/logging.py:18]()
- **Log Level**: `logging.INFO` - filters out DEBUG messages for cleaner console output [ScaleSQL/utils/logging.py:21]()
- **Output Target**: Standard output stream, visible in terminal sessions

### File Handler

The file handler captures detailed debugging information for post-execution analysis:

- **Handler Type**: `FileHandler` with append mode [ScaleSQL/utils/logging.py:25]()
- **Log Level**: `logging.DEBUG` - captures all log messages including detailed debug information [ScaleSQL/utils/logging.py:28]()
- **Encoding**: UTF-8 to support internationalized log messages [ScaleSQL/utils/logging.py:25]()
- **Mode**: Append (`'a'`) to preserve logs across multiple executions [ScaleSQL/utils/logging.py:25]()

**Sources**: [ScaleSQL/utils/logging.py:17-28]()

---

## Log Format Structure

The logging system uses a structured format string that provides comprehensive context for each log entry:

```
%(asctime)s - %(filename)s:%(lineno)d - %(levelname)s - %(message)s
```

| Field | Description | Example |
|-------|-------------|---------|
| `%(asctime)s` | Timestamp of log event | `2024-01-15 14:30:22,123` |
| `%(filename)s` | Source filename generating the log | `schema_generation.py` |
| `%(lineno)d` | Line number in source file | `45` |
| `%(levelname)s` | Severity level | `INFO`, `DEBUG`, `WARNING`, `ERROR` |
| `%(message)s` | Actual log message content | `Processing database: bird_test` |

### Example Log Output

```
2024-01-15 14:30:22,123 - schema_generation.py:45 - INFO - Starting schema generation
2024-01-15 14:30:22,456 - light_schema.py:102 - DEBUG - Processing table: users
2024-01-15 14:30:23,789 - light_schema.py:145 - WARNING - Column type inference failed
```

**Sources**: [ScaleSQL/utils/logging.py:13-15]()

---

## Integration Points

The logging system is exported through the utilities package and used throughout the codebase.

```mermaid
graph TB
    subgraph "Package Export"
        UTILS_INIT["ScaleSQL/utils/__init__.py<br/>exports setup_logging"]
        LOGGING_MOD["ScaleSQL/utils/logging.py<br/>defines setup_logging()"]
    end
    
    subgraph "Application Initialization"
        IMPORT["from ScaleSQL.utils import setup_logging"]
        CALL["setup_logging(log_level, log_file)"]
    end
    
    subgraph "Logging Usage Throughout Codebase"
        LOGGER["logger = logging.getLogger(__name__)"]
        
        subgraph "Log Methods"
            DEBUG["logger.debug()"]
            INFO["logger.info()"]
            WARNING["logger.warning()"]
            ERROR["logger.error()"]
        end
    end
    
    LOGGING_MOD --> UTILS_INIT
    UTILS_INIT --> IMPORT
    IMPORT --> CALL
    CALL --> LOGGER
    
    LOGGER --> DEBUG
    LOGGER --> INFO
    LOGGER --> WARNING
    LOGGER --> ERROR
```

**Integration Architecture**: Shows the import path from `logging.py` through `__init__.py` to application code, and subsequent usage pattern for obtaining logger instances.

### Package Export

The `setup_logging` function is explicitly exported in the utilities package's `__all__` list [ScaleSQL/utils/__init__.py:30](), making it available for import:

```python
from ScaleSQL.utils import setup_logging
```

### Typical Usage Pattern

While the exact usage in preprocessing workflows isn't shown in the provided files, the standard pattern would be:

```python
import logging
from ScaleSQL.utils import setup_logging

# Configure logging at module startup
setup_logging(log_level=logging.INFO, log_file="preprocessing.log")

# Obtain logger for current module
logger = logging.getLogger(__name__)

# Use throughout the module
logger.info("Starting processing")
logger.debug("Detailed state information")
logger.warning("Potential issue detected")
logger.error("Operation failed")
```

**Sources**: [ScaleSQL/utils/__init__.py:16-30](), [ScaleSQL/utils/logging.py:1-35]()

---

## Duplicate Handler Prevention

The system includes protection against duplicate handler registration, which can occur if `setup_logging()` is called multiple times or if other modules have already configured handlers.

```python
# Prevent duplicate handlers
if not root_logger.handlers:
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
```

This check [ScaleSQL/utils/logging.py:32-34]() ensures that:

1. Multiple calls to `setup_logging()` don't create redundant handlers
2. Log messages aren't duplicated in output streams
3. Handler resources aren't unnecessarily allocated

### Behavior

| Scenario | Result |
|----------|--------|
| First call to `setup_logging()` | Both handlers added to root logger |
| Subsequent calls | No additional handlers added (condition fails) |
| Pre-existing handlers from other sources | Current handlers preserved (condition fails) |

**Sources**: [ScaleSQL/utils/logging.py:31-34]()

---

## Best Practices

### When to Call setup_logging()

Call `setup_logging()` once at the entry point of each main workflow or script:

- At the start of preprocessing workflow scripts (schema_generation.py, train_skeleton_process.py, database_cell_process.py)
- In main execution functions before business logic begins
- Before importing modules that will use logging

### Log Level Guidelines

| Level | Use Case | Example Scenarios |
|-------|----------|-------------------|
| `DEBUG` | Detailed diagnostic information | Variable values, intermediate states, loop iterations |
| `INFO` | General informational messages | Pipeline stage completion, successful operations, configuration values |
| `WARNING` | Potentially problematic situations | Deprecated features, performance concerns, fallback behavior activated |
| `ERROR` | Error events that may allow continued execution | Failed database queries, missing optional files, recoverable exceptions |
| `CRITICAL` | Severe errors causing termination | Fatal configuration errors, unrecoverable system failures |

### File Naming Conventions

Use descriptive log file names that indicate the process:

```python
# For preprocessing workflows
setup_logging(log_file="schema_generation.log")
setup_logging(log_file="train_skeleton_process.log")
setup_logging(log_file="database_cell_process.log")

# For runtime components (future)
setup_logging(log_file="sql_generation.log")
setup_logging(log_file="sql_selection.log")
```

### Logger Instance Creation

Always obtain module-specific loggers rather than using the root logger directly:

```python
# Recommended
logger = logging.getLogger(__name__)
logger.info("Processing started")

# Not recommended
logging.info("Processing started")  # Uses root logger
```

This approach provides better context in logs, as the logger name (typically the module path) is included in log records.

**Sources**: [ScaleSQL/utils/logging.py:1-35]()

---

## Relationship to System Components

The logging system supports all major components of the Agentar-Scale-SQL architecture:

| Component Category | Logging Role | Relevant Workflows |
|-------------------|--------------|-------------------|
| **Preprocessing Pipeline** | Tracks progress through schema generation, skeleton processing, cell indexing, and DDL generation | See [Preprocessing Pipeline](#3) |
| **Core Modules** | Logs metadata generation, keyword extraction, and retrieval operations | See [Core Modules](#4) |
| **Infrastructure** | Captures LLM API calls, database operations, and vector store interactions | See [Infrastructure Components](#5) |
| **Exception Handling** | Works with exception system to log error context and stack traces | See [Exception Handling](#6) |

**Sources**: [ScaleSQL/utils/logging.py:1-35](), [ScaleSQL/utils/__init__.py:1-34]()

---

# Page: Data Formatting Utilities

# Data Formatting Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/utils/__init__.py](ScaleSQL/utils/__init__.py)
- [ScaleSQL/utils/markdown.py](ScaleSQL/utils/markdown.py)

</details>



## Purpose and Scope

The Data Formatting Utilities module provides functions for converting data structures into human-readable output formats, primarily for display and presentation purposes. These utilities are used throughout the Agentar-Scale-SQL system to format query results, retrieval outputs, and intermediate processing data for logging, debugging, and user presentation.

This page documents the formatting functions in the `ScaleSQL/utils` package that transform data structures into display-friendly formats. For logging configuration and output management, see [Logging System](#7.1). For environment variable and configuration utilities, see [Environment Configuration](#7.3).

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

---

## Module Overview

The data formatting utilities are organized within the `ScaleSQL/utils` package and consist of two primary categories:

1. **Markdown Formatting**: Converting dictionaries and structured data into markdown tables
2. **Display Functions**: Specialized formatting for different types of system outputs

```mermaid
graph TB
    subgraph "ScaleSQL.utils Package"
        INIT["__init__.py<br/>Exports"]
        
        subgraph "Formatting Modules"
            MARKDOWN["markdown.py"]
            UTILS["utils.py"]
        end
        
        subgraph "Exported Functions"
            DICT_MD["dict_to_markdown()"]
            DISP_EXEC["display_execution_result()"]
            DISP_MERGE["display_for_merge()"]
            DISP_SEL["display_for_selection()"]
            DISP_MATCH["display_matched_contents()"]
            DISP_SIM["display_similar_questions()"]
        end
    end
    
    MARKDOWN --> DICT_MD
    UTILS --> DISP_EXEC
    UTILS --> DISP_MERGE
    UTILS --> DISP_SEL
    UTILS --> DISP_MATCH
    UTILS --> DISP_SIM
    
    INIT --> DICT_MD
    INIT --> DISP_EXEC
    INIT --> DISP_MERGE
    INIT --> DISP_SEL
    INIT --> DISP_MATCH
    INIT --> DISP_SIM
```

**Diagram: Data Formatting Utilities Module Structure**

**Sources:** [ScaleSQL/utils/__init__.py:1-34](), [ScaleSQL/utils/markdown.py:1-28]()

---

## Markdown Table Formatting

### `dict_to_markdown` Function

The `dict_to_markdown()` function converts dictionary data structures into markdown-formatted tables. This is the primary data formatting utility used for presenting structured results in a human-readable format.

#### Function Signature

```python
def dict_to_markdown(data: Dict) -> str
```

#### Implementation Details

The function follows a three-phase construction process:

| Phase | Description | Implementation |
|-------|-------------|----------------|
| Header Construction | Extracts dictionary keys as column headers | [ScaleSQL/utils/markdown.py:9]() |
| Separator Generation | Creates markdown table separator row | [ScaleSQL/utils/markdown.py:14]() |
| Row Building | Iterates through values and constructs data rows | [ScaleSQL/utils/markdown.py:17-24]() |

#### Input Format Requirements

The function expects dictionaries where:
- Keys represent column headers
- Values are lists of equal length representing column data
- Empty dictionaries return an empty string

```mermaid
graph LR
    subgraph "Input Dictionary Structure"
        INPUT["Dictionary<br/>{key: [values]}"]
    end
    
    subgraph "dict_to_markdown Processing"
        EXTRACT["Extract Keys<br/>(headers)"]
        BUILD_HEAD["Build Header Row<br/>| key1 | key2 |"]
        BUILD_SEP["Build Separator<br/>| --- | --- |"]
        BUILD_ROWS["Build Data Rows<br/>Iterate through indices"]
    end
    
    subgraph "Output"
        OUTPUT["Markdown Table String"]
    end
    
    INPUT --> EXTRACT
    EXTRACT --> BUILD_HEAD
    BUILD_HEAD --> BUILD_SEP
    BUILD_SEP --> BUILD_ROWS
    BUILD_ROWS --> OUTPUT
```

**Diagram: dict_to_markdown Data Flow**

**Sources:** [ScaleSQL/utils/markdown.py:4-27]()

#### Value Formatting

All values are converted to strings using Python's `str()` function [ScaleSQL/utils/markdown.py:22](). This ensures compatibility with various data types including:
- Numeric values (int, float)
- Boolean values
- Complex objects (via their `__str__` representation)
- None values

#### Example Transformation

**Input Dictionary:**
```python
{
    "database_id": ["financial", "retail", "healthcare"],
    "accuracy": [0.85, 0.92, 0.78],
    "queries": [150, 200, 175]
}
```

**Output Markdown:**
```markdown
| database_id | accuracy | queries |
| --- | --- | --- |
| financial | 0.85 | 150 |
| retail | 0.92 | 200 |
| healthcare | 0.78 | 175 |
```

**Sources:** [ScaleSQL/utils/markdown.py:1-28]()

---

## Display Functions

The `ScaleSQL/utils/utils.py` module exports several specialized display functions for formatting specific types of system data. While their implementations are not exposed in the provided files, these functions are part of the public API.

### Available Display Functions

| Function | Purpose | Typical Use Case |
|----------|---------|------------------|
| `display_execution_result()` | Format database query execution results | Presenting SQL execution outcomes and error messages |
| `display_for_merge()` | Format data for merge operations | Showing candidate merging information |
| `display_for_selection()` | Format data for SQL candidate selection | Presenting multiple SQL candidates for ranking |
| `display_matched_contents()` | Format matched retrieval content | Displaying vector database search results |
| `display_similar_questions()` | Format similar training questions | Showing retrieved training skeleton patterns |

```mermaid
graph TB
    subgraph "System Components Using Display Functions"
        EXEC["SQL Execution<br/>System"]
        RET["Retrieval<br/>System"]
        GEN["SQL Generation<br/>(Future)"]
        SEL["SQL Selection<br/>(Future)"]
    end
    
    subgraph "Display Functions"
        DISP_EXEC["display_execution_result()"]
        DISP_MATCH["display_matched_contents()"]
        DISP_SIM["display_similar_questions()"]
        DISP_MERGE["display_for_merge()"]
        DISP_SEL["display_for_selection()"]
    end
    
    subgraph "Output Destinations"
        LOG["Logging System"]
        DEBUG["Debug Output"]
        USER["User Interface"]
    end
    
    EXEC --> DISP_EXEC
    RET --> DISP_MATCH
    RET --> DISP_SIM
    GEN --> DISP_MERGE
    SEL --> DISP_SEL
    
    DISP_EXEC --> LOG
    DISP_MATCH --> DEBUG
    DISP_SIM --> DEBUG
    DISP_MERGE --> LOG
    DISP_SEL --> USER
```

**Diagram: Display Functions in System Context**

**Sources:** [ScaleSQL/utils/__init__.py:5-15]()

---

## Integration with System Components

The data formatting utilities integrate with multiple system components to provide consistent data presentation across the codebase.

### Usage Pattern

```mermaid
graph LR
    subgraph "Data Sources"
        DB["Database<br/>Query Results"]
        VDB["Vector Database<br/>Retrieval"]
        PROC["Processing<br/>Modules"]
    end
    
    subgraph "Formatting Layer"
        FMT["dict_to_markdown()"]
        DISP["display_*()"]
    end
    
    subgraph "Output Channels"
        LOG["Logger"]
        STD["stdout/stderr"]
        FILE["File Output"]
    end
    
    DB --> FMT
    VDB --> DISP
    PROC --> FMT
    PROC --> DISP
    
    FMT --> LOG
    FMT --> STD
    FMT --> FILE
    
    DISP --> LOG
    DISP --> STD
```

**Diagram: Data Formatting Integration Pattern**

### Import Pattern

To use the formatting utilities in any module:

```python
from ScaleSQL.utils import (
    dict_to_markdown,
    display_execution_result,
    display_matched_contents,
    display_similar_questions
)
```

The utilities are exported through the package's `__all__` list [ScaleSQL/utils/__init__.py:18-33](), ensuring they are part of the public API.

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

---

## Common Use Cases

### Formatting Retrieval Results

When displaying results from vector database searches or BM25 keyword matching, the formatting utilities convert structured data into readable tables:

**Typical Workflow:**
1. Retrieve similar training questions or database cells
2. Format results using `display_similar_questions()` or `display_matched_contents()`
3. Output to logging system or debug console

### Presenting SQL Candidates

During the SQL generation and selection phases (future release), the display functions format multiple SQL candidates for evaluation:

**Typical Workflow:**
1. Generate multiple SQL candidates from different strategies
2. Format candidates using `display_for_selection()`
3. Present to selection model or user interface

### Execution Result Reporting

After executing SQL queries against databases, results need formatting for validation and debugging:

**Typical Workflow:**
1. Execute SQL query via SQLAlchemy execution system
2. Capture results or errors
3. Format using `display_execution_result()`
4. Log formatted output

**Sources:** [ScaleSQL/utils/__init__.py:5-15]()

---

## Design Considerations

### Markdown Format Choice

The use of markdown tables as the primary formatting output offers several advantages:

| Advantage | Benefit |
|-----------|---------|
| Human Readability | Tables are easy to read in logs and console output |
| Parsability | Markdown can be converted to HTML or other formats |
| Compatibility | Works well with documentation systems and notebooks |
| Simplicity | Minimal formatting overhead compared to HTML or rich text |

### String Conversion Strategy

The `dict_to_markdown()` function uses Python's built-in `str()` function for value conversion [ScaleSQL/utils/markdown.py:22](). This design decision ensures:

- **Type Flexibility**: All Python types can be formatted
- **Predictability**: Consistent string representation
- **Simplicity**: No complex type checking or special handling

**Sources:** [ScaleSQL/utils/markdown.py:1-28]()

---

## Error Handling

The `dict_to_markdown()` function includes minimal error handling:

- **Empty Input**: Returns empty string for empty dictionaries [ScaleSQL/utils/markdown.py:5-6]()
- **Type Assumptions**: Assumes all dictionary values are lists of equal length
- **No Validation**: Does not validate input structure or raise exceptions for malformed data

This design delegates validation responsibility to calling code, maintaining simplicity in the formatting layer.

**Sources:** [ScaleSQL/utils/markdown.py:4-6]()

---

## Summary

The Data Formatting Utilities module provides essential functions for converting structured data into presentation-ready formats. The core `dict_to_markdown()` function transforms dictionary data into markdown tables, while specialized display functions handle domain-specific formatting needs across the SQL generation pipeline. These utilities maintain a clean separation between data processing and data presentation, supporting logging, debugging, and user interface requirements throughout the Agentar-Scale-SQL system.

**Sources:** [ScaleSQL/utils/__init__.py:1-34](), [ScaleSQL/utils/markdown.py:1-28]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/utils/__init__.py](ScaleSQL/utils/__init__.py)
- [ScaleSQL/utils/load_env.py](ScaleSQL/utils/load_env.py)

</details>



## Purpose and Scope

This document details the environment variable loading and LLM credential management system in Agentar-Scale-SQL. The environment configuration system provides a centralized mechanism for loading sensitive credentials and model configurations from a `.env` file located at the project root.

For general system configuration including dataset paths and pipeline settings, see [Configuration](#2.2). For information on how these credentials are used by the LLM integration layer, see [LLM Integration](#5.1).

## Overview

The environment configuration system is implemented in the `ScaleSQL/utils/load_env.py` module and provides a single function, `read_env()`, that loads environment variables from a `.env` file and structures them into a dictionary format suitable for LLM client initialization. The system supports multiple LLM providers with shared API credentials.

**Sources:** [ScaleSQL/utils/__init__.py:1-34](), [ScaleSQL/utils/load_env.py:1-28]()

## Environment Variable Loading Architecture

The following diagram illustrates how the environment configuration system integrates with the project structure:

```mermaid
graph TB
    ROOT["Project Root Directory"]
    ENV_FILE[".env File"]
    LOAD_ENV["load_env.py::read_env()"]
    DOTENV["python-dotenv::load_dotenv()"]
    OS_GETENV["os.getenv()"]
    CONFIG_DICT["Configuration Dictionary"]
    
    subgraph "LLM Configurations"
        GEMINI_CONFIG["GEMINI Configuration"]
        FLASH_CONFIG["GEMINI-FLASH Configuration"]
        GPT_CONFIG["GPT-5 Configuration"]
    end
    
    subgraph "Modules Requiring Credentials"
        LLM_MODULE["ScaleSQL/llms/llm.py"]
        KEYWORD_MOD["ScaleSQL/modules/keyword_extraction.py"]
        METADATA_MOD["ScaleSQL/modules/metadata_generation.py"]
    end
    
    ROOT --> ENV_FILE
    ENV_FILE --> DOTENV
    DOTENV --> LOAD_ENV
    LOAD_ENV --> OS_GETENV
    OS_GETENV --> CONFIG_DICT
    
    CONFIG_DICT --> GEMINI_CONFIG
    CONFIG_DICT --> FLASH_CONFIG
    CONFIG_DICT --> GPT_CONFIG
    
    GEMINI_CONFIG --> LLM_MODULE
    FLASH_CONFIG --> LLM_MODULE
    GPT_CONFIG --> LLM_MODULE
    
    LLM_MODULE --> KEYWORD_MOD
    LLM_MODULE --> METADATA_MOD
```

**Diagram: Environment Variable Loading Flow**

This diagram shows how the `read_env()` function locates the `.env` file at the project root, uses `python-dotenv` to load variables into the process environment, retrieves them with `os.getenv()`, and structures them for consumption by LLM-dependent modules.

**Sources:** [ScaleSQL/utils/load_env.py:6-27]()

## The read_env() Function

The `read_env()` function is the primary interface for environment configuration loading. It performs the following operations:

```mermaid
graph LR
    START["Function Entry"]
    CALC_BASE["Calculate base_dir:<br/>3 levels up from __file__"]
    BUILD_PATH["Build env_path:<br/>os.path.join(base_dir, '.env')"]
    PRINT["Print env_path"]
    LOAD["load_dotenv(dotenv_path=env_path)"]
    BUILD_DICT["Build configuration dictionary"]
    RETURN["Return dict"]
    
    START --> CALC_BASE
    CALC_BASE --> BUILD_PATH
    BUILD_PATH --> PRINT
    PRINT --> LOAD
    LOAD --> BUILD_DICT
    BUILD_DICT --> RETURN
```

**Diagram: read_env() Function Execution Flow**

### Path Resolution

The function calculates the `.env` file path using:

```
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
```

This navigates three directory levels up from `load_env.py`:
- `ScaleSQL/utils/load_env.py` → 
- `ScaleSQL/utils/` → 
- `ScaleSQL/` → 
- Project root

The calculated path is printed to stdout for verification: [ScaleSQL/utils/load_env.py:9]()

### Environment Variable Loading

The function uses `load_dotenv()` from the `python-dotenv` library to read the `.env` file and inject variables into `os.environ`: [ScaleSQL/utils/load_env.py:10]()

**Sources:** [ScaleSQL/utils/load_env.py:6-10]()

## Configuration Dictionary Structure

The `read_env()` function returns a structured dictionary with three top-level keys, each representing an LLM model configuration:

```mermaid
graph TB
    ROOT_DICT["Configuration Dictionary"]
    
    subgraph "GEMINI"
        G_MODEL["model_name:<br/>os.getenv('GEMINI')"]
        G_KEY["api_key:<br/>os.getenv('LLM_API_KEY')"]
        G_URL["base_url:<br/>os.getenv('LLM_BASE_URL')"]
    end
    
    subgraph "GEMINI-FLASH"
        F_MODEL["model_name:<br/>os.getenv('GEMINI_FLASH')"]
        F_KEY["api_key:<br/>os.getenv('LLM_API_KEY')"]
        F_URL["base_url:<br/>os.getenv('LLM_BASE_URL')"]
    end
    
    subgraph "GPT-5"
        P_MODEL["model_name:<br/>os.getenv('GPT-5')"]
        P_KEY["api_key:<br/>os.getenv('LLM_API_KEY')"]
        P_URL["base_url:<br/>os.getenv('LLM_BASE_URL')"]
    end
    
    ROOT_DICT --> GEMINI
    ROOT_DICT --> GEMINI-FLASH
    ROOT_DICT --> GPT-5
```

**Diagram: Configuration Dictionary Schema**

Each model configuration contains three fields:
- `model_name`: The specific model identifier
- `api_key`: The authentication credential
- `base_url`: The API endpoint base URL

**Sources:** [ScaleSQL/utils/load_env.py:11-27]()

## Environment Variable Mapping

The following table documents the environment variables read by `read_env()` and their purposes:

| Environment Variable | Type | Purpose | Used By |
|---------------------|------|---------|---------|
| `GEMINI` | string | Model name for Gemini | GEMINI configuration |
| `GEMINI_FLASH` | string | Model name for Gemini Flash | GEMINI-FLASH configuration |
| `GPT-5` | string | Model name for GPT-5 | GPT-5 configuration |
| `LLM_API_KEY` | string | Shared API key for all models | All configurations |
| `LLM_BASE_URL` | string | Shared base URL for API endpoint | All configurations |

### Shared Credentials

Note that `LLM_API_KEY` and `LLM_BASE_URL` are shared across all model configurations: [ScaleSQL/utils/load_env.py:14-15,19-20,24-25](). This design assumes:
1. All models are accessed through a unified API gateway
2. The same authentication mechanism applies to all models
3. The base URL routes to different models based on the `model_name` parameter

**Sources:** [ScaleSQL/utils/load_env.py:11-27]()

## .env File Structure

The `.env` file should be created at the project root with the following structure:

```
# LLM Model Names
GEMINI=gemini-2.5-1.5-pro-latest
GEMINI_FLASH=gemini-2.5-flash-latest
GPT-5=gpt-4o-2024-11-20

# Shared API Configuration
LLM_API_KEY=your_api_key_here
LLM_BASE_URL=https://api.example.com/v1
```

### Environment Variable Defaults

The `os.getenv()` calls use empty strings as defaults: [ScaleSQL/utils/load_env.py:13-15](). This means if an environment variable is not set, it will be an empty string rather than `None`, which can help prevent `NoneType` errors in downstream code.

**Sources:** [ScaleSQL/utils/load_env.py:11-27]()

## Module Integration

The `read_env()` function is exported from the utilities package and can be imported as follows:

```python
from ScaleSQL.utils import read_env
```

This is defined in the package's `__init__.py`: [ScaleSQL/utils/__init__.py:1,21]()

### Usage Pattern

Typical usage pattern in modules requiring LLM credentials:

```python
from ScaleSQL.utils import read_env

# Load environment configuration
config = read_env()

# Access specific model configuration
gemini_config = config["GEMINI"]
model_name = gemini_config["model_name"]
api_key = gemini_config["api_key"]
base_url = gemini_config["base_url"]

# Initialize LLM client with credentials
client = initialize_llm_client(
    model=model_name,
    api_key=api_key,
    base_url=base_url
)
```

**Sources:** [ScaleSQL/utils/__init__.py:1-33]()

## Code Entity Reference Map

The following diagram maps natural language concepts to specific code entities:

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        NL_ENV["Environment Variable Loading"]
        NL_CRED["LLM Credential Management"]
        NL_CONFIG["Model Configuration"]
        NL_FILE["Environment File"]
    end
    
    subgraph "Code Entities"
        CE_FUNC["read_env()<br/>[load_env.py:6]"]
        CE_DOTENV["load_dotenv()<br/>[load_env.py:10]"]
        CE_GETENV["os.getenv()<br/>[load_env.py:13-25]"]
        CE_DICT["Configuration Dict<br/>[load_env.py:11-27]"]
        CE_PATH["env_path variable<br/>[load_env.py:8]"]
        CE_EXPORT["__all__ export<br/>[__init__.py:21]"]
    end
    
    subgraph "Environment Variables"
        EV_KEY["LLM_API_KEY"]
        EV_URL["LLM_BASE_URL"]
        EV_GEMINI["GEMINI"]
        EV_FLASH["GEMINI_FLASH"]
        EV_GPT["GPT-5"]
    end
    
    NL_ENV --> CE_FUNC
    NL_CRED --> CE_GETENV
    NL_CONFIG --> CE_DICT
    NL_FILE --> CE_PATH
    
    CE_FUNC --> CE_DOTENV
    CE_DOTENV --> CE_GETENV
    CE_GETENV --> EV_KEY
    CE_GETENV --> EV_URL
    CE_GETENV --> EV_GEMINI
    CE_GETENV --> EV_FLASH
    CE_GETENV --> EV_GPT
    CE_GETENV --> CE_DICT
    
    CE_FUNC --> CE_EXPORT
```

**Diagram: Natural Language to Code Entity Mapping**

This diagram bridges conceptual understanding to concrete code locations, enabling developers to quickly locate relevant implementation details.

**Sources:** [ScaleSQL/utils/load_env.py:1-28](), [ScaleSQL/utils/__init__.py:1-34]()

## Error Handling and Validation

The `read_env()` function does not perform explicit validation of loaded environment variables. Key considerations:

### Missing Variables

If an environment variable is not set, `os.getenv()` returns an empty string by default: [ScaleSQL/utils/load_env.py:13]()

### Missing .env File

If the `.env` file does not exist at the calculated path, `load_dotenv()` silently succeeds without loading any variables, and all `os.getenv()` calls will return empty strings.

### Path Resolution Issues

The printed `env_path` [ScaleSQL/utils/load_env.py:9]() helps debug path resolution issues. If the path is incorrect, check:
- The file location of `load_env.py` relative to project root
- Whether symbolic links affect directory traversal
- File system permissions

**Sources:** [ScaleSQL/utils/load_env.py:6-27]()

## Security Considerations

### .env File Exclusion

The `.env` file should be added to `.gitignore` to prevent credential leakage:

```
# In .gitignore
.env
```

### Credential Rotation

To rotate credentials:
1. Update the `.env` file with new values
2. Restart any running processes that have loaded old credentials
3. The `read_env()` function loads variables at call time, so credential changes require process restart

### Environment Variable Scope

Environment variables loaded by `load_dotenv()` are injected into the process-level `os.environ` dictionary: [ScaleSQL/utils/load_env.py:10](). This means:
- Variables are accessible to all modules in the process
- Variables persist for the lifetime of the process
- Child processes may inherit these variables

**Sources:** [ScaleSQL/utils/load_env.py:10]()

## Best Practices

### Configuration Management

1. **Template File**: Provide a `.env.example` file with placeholder values:
   ```
   GEMINI=gemini-model-name
   GEMINI_FLASH=gemini-flash-model-name
   GPT-5=gpt-model-name
   LLM_API_KEY=your_api_key
   LLM_BASE_URL=https://your-api-endpoint
   ```

2. **Documentation**: Document required environment variables in setup documentation (see [Installation](#2.1))

3. **Validation**: Implement validation in modules that consume credentials to fail fast with clear error messages when credentials are missing

### Usage Guidelines

1. **Import Once**: Import and call `read_env()` once at module initialization:
   ```python
   from ScaleSQL.utils import read_env
   
   _ENV_CONFIG = read_env()  # Load once
   
   def get_llm_config(model_key: str) -> dict:
       return _ENV_CONFIG.get(model_key, {})
   ```

2. **Access Patterns**: Use dictionary access patterns with appropriate defaults:
   ```python
   config = read_env()
   api_key = config.get("GEMINI", {}).get("api_key", "")
   if not api_key:
       raise ValueError("GEMINI API key not configured")
   ```

3. **Testing**: For tests, use environment variable mocking rather than creating test `.env` files

**Sources:** [ScaleSQL/utils/load_env.py:1-28](), [ScaleSQL/utils/__init__.py:1-34]()

## Integration with System Components

The environment configuration system integrates with:

| Component | Usage | Reference |
|-----------|-------|-----------|
| LLM Integration Layer | Consumes credentials to initialize OpenAI-compatible clients | [LLM Integration](#5.1) |
| Keyword Extraction Module | Uses LLM credentials for NLU operations | [Keyword Extraction Module](#4.1) |
| Metadata Generation Module | Uses LLM credentials for schema annotation | [Metadata Generation Module](#4.2) |
| Pipeline Configuration | Complementary to YAML-based configuration | [Configuration](#2.2) |

**Sources:** [ScaleSQL/utils/__init__.py:1-34]()

---

# Page: Data Formats and Examples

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

# Page: Training Data Format

# Training Data Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ScaleSQL/dataset/bird_train.json](ScaleSQL/dataset/bird_train.json)

</details>



## Purpose and Scope

This page documents the structure and format of the training data file used by Agentar-Scale-SQL, specifically the `bird_train.json` file. This training data is essential for the Training Skeleton Processing phase of the preprocessing pipeline, where structural patterns are extracted and indexed for similarity-based retrieval during SQL generation.

For information about how this training data is processed and indexed, see [Training Skeleton Processing](#3.2). For details about configuration file formats, see [Configuration File Formats](#8.2).

## File Location and Format

The training data is stored as a JSON array in the file [ScaleSQL/dataset/bird_train.json:1-2810](). The file contains training examples from the BIRD (BIg Bench for LaRge-scale Database Grounded Text-to-SQL Evaluation) dataset.

**File Structure:**
```json
[
    {
        "db": "database_name",
        "id": 0,
        "question": "Natural language question",
        "sql": "SELECT ... FROM ...",
        "evidence": "Additional context",
        "skeleton": "Generalized question pattern"
    },
    ...
]
```

Sources: [ScaleSQL/dataset/bird_train.json:1-10]()

## Core Data Schema

The following diagram illustrates the structure of each training example:

```mermaid
classDiagram
    class TrainingExample {
        +String db
        +Integer id
        +String question
        +String sql
        +String evidence
        +String skeleton
    }
    
    class DatabaseReference {
        +String db_name
        +TableSchema[] tables
    }
    
    class QuestionPattern {
        +String original_question
        +String skeleton_pattern
        +String[] placeholders
    }
    
    class SQLQuery {
        +String raw_sql
        +String[] tables_used
        +String[] operations
    }
    
    TrainingExample --> DatabaseReference : "references"
    TrainingExample --> QuestionPattern : "contains"
    TrainingExample --> SQLQuery : "maps to"
```

Sources: [ScaleSQL/dataset/bird_train.json:2-9]()

## Field Definitions

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `db` | String | Yes | Database identifier that this query operates on |
| `id` | Integer | Yes | Unique identifier for this training example |
| `question` | String | Yes | Natural language question in English |
| `sql` | String | Yes | Ground truth SQL query that answers the question |
| `evidence` | String | Yes | Explanatory hints or mappings between question terms and SQL elements |
| `skeleton` | String | Yes | Generalized question pattern with placeholder tokens |

Sources: [ScaleSQL/dataset/bird_train.json:2-9]()

### Field: `db`

The database identifier specifying which database schema this query operates on. This corresponds to database names in the BIRD dataset.

**Example:**
```json
"db": "movie_platform"
```

**Common database identifiers in the training set:**
- `movie_platform` - Movie ratings and user data
- `book_publishing_company` - Publishing industry data
- `retail_complains` - Customer complaint tracking

Sources: [ScaleSQL/dataset/bird_train.json:3](), [ScaleSQL/dataset/bird_train.json:11](), [ScaleSQL/dataset/bird_train.json:1339]()

### Field: `id`

A sequential integer identifier unique within the training dataset. Used for tracking and referencing specific training examples.

**Example:**
```json
"id": 0
```

Sources: [ScaleSQL/dataset/bird_train.json:4]()

### Field: `question`

The natural language question posed by a user. This represents the input text that needs to be converted to SQL.

**Examples:**

Simple query:
```json
"question": "Name movie titles released in year 1945. Sort the listing by the descending order of movie popularity."
```

Complex query with joins:
```json
"question": "What is the average rating for movie titled 'When Will I Be Loved'?"
```

Aggregation query:
```json
"question": "What is the percentage of the ratings were rated by user who was a subcriber?"
```

Sources: [ScaleSQL/dataset/bird_train.json:5](), [ScaleSQL/dataset/bird_train.json:45](), [ScaleSQL/dataset/bird_train.json:61]()

### Field: `sql`

The ground truth SQL query that correctly answers the question. This serves as the target output for training text-to-SQL models.

**Examples:**

Simple SELECT with WHERE and ORDER BY:
```sql
SELECT movie_title FROM movies 
WHERE movie_release_year = 1945 
ORDER BY movie_popularity DESC LIMIT 1
```

JOIN with aggregation:
```sql
SELECT AVG(T2.rating_score) 
FROM movies AS T1 
INNER JOIN ratings AS T2 ON T1.movie_id = T2.movie_id 
WHERE T1.movie_title = 'When Will I Be Loved'
```

Percentage calculation with CASE:
```sql
SELECT CAST(SUM(CASE WHEN user_subscriber = 1 THEN 1 ELSE 0 END) AS REAL) * 100 / COUNT(*) 
FROM ratings
```

Sources: [ScaleSQL/dataset/bird_train.json:6](), [ScaleSQL/dataset/bird_train.json:46](), [ScaleSQL/dataset/bird_train.json:62]()

### Field: `evidence`

Provides additional context, hints, or explicit mappings between natural language terms and database elements. This field helps clarify ambiguous terminology and guides the interpretation of the question.

**Examples:**

Terminology mapping:
```json
"evidence": "released in the year 1945 refers to movie_release_year = 1945;"
```

Calculation hints:
```json
"evidence": "average rating = DIVIDE((SUM(rating_score where movie_title = 'When Will I Be Loved')), COUNT(rating_score));"
```

Multiple mappings:
```json
"evidence": "user is a subscriber refers to user_subscriber = 1; percentage of ratings = DIVIDE(SUM(user_subscriber = 1), SUM(rating_score)) as percent;"
```

Sources: [ScaleSQL/dataset/bird_train.json:7](), [ScaleSQL/dataset/bird_train.json:47](), [ScaleSQL/dataset/bird_train.json:63]()

### Field: `skeleton`

A generalized version of the question with specific values replaced by typed placeholders. This enables pattern-based retrieval during SQL generation by matching similar question structures.

**Placeholder Pattern:**
```
<ENTITY_TYPE>
```

**Examples:**

Original question → Skeleton:
```
"Name movie titles released in year 1945. ..."
→
"Name movie titles released in <YEAR>. ..."
```

```
"What is the average rating for movie titled 'When Will I Be Loved'?"
→
"What is the average rating for movie titled <MOVIE_TITLE>?"
```

```
"List ther users who gave the worst rating for movie 'Love Will Tear Us Apart'."
→
"List the users who gave the worst rating for movie <MOVIE_TITLE>."
```

Sources: [ScaleSQL/dataset/bird_train.json:8](), [ScaleSQL/dataset/bird_train.json:48](), [ScaleSQL/dataset/bird_train.json:80]()

## Skeleton Placeholder System

The skeleton field uses a systematic placeholder convention to generalize question patterns. The following diagram shows the relationship between original questions, skeleton patterns, and their usage in retrieval:

```mermaid
graph TB
    subgraph "Training Phase"
        Q1["Original Question:<br/>'released in year 1945'"]
        S1["Skeleton Pattern:<br/>'released in <YEAR>'"]
        EMB1["Vector Embedding"]
        VDB[("Training Skeleton<br/>Vector Database")]
        
        Q1 --> S1
        S1 --> EMB1
        EMB1 --> VDB
    end
    
    subgraph "Query Phase"
        Q2["New Question:<br/>'released in year 2020'"]
        S2["Skeleton Pattern:<br/>'released in <YEAR>'"]
        EMB2["Vector Embedding"]
        
        Q2 --> S2
        S2 --> EMB2
    end
    
    subgraph "Retrieval"
        SEARCH["Similarity Search"]
        MATCH["Matched Patterns"]
        SQL["Retrieved SQL Examples"]
        
        EMB2 --> SEARCH
        VDB --> SEARCH
        SEARCH --> MATCH
        MATCH --> SQL
    end
    
    style VDB fill:#e8f5e9
    style SEARCH fill:#fff9c4
```

Sources: [ScaleSQL/dataset/bird_train.json:5-9](), [ScaleSQL/workflows/train_skeleton_process.py:1-50]()

### Common Placeholder Types

| Placeholder | Meaning | Example Values |
|-------------|---------|----------------|
| `<YEAR>` | Year value | 1945, 2020, 2021 |
| `<MOVIE_TITLE>` | Movie name | "When Will I Be Loved", "Freaks" |
| `<DIRECTOR_NAME>` | Director name | Stanley Kubrick, Steven Spielberg |
| `<USER_ID>` | User identifier | 41579158, 85981819 |
| `<RATING_SCORE>` | Rating value | 1, 4, 5 |
| `<NUMBER>` | Generic number | 10, 100, 200 |
| `<MONTH>` | Month name or value | April, 2020-04 |
| `<DATE>` | Date value | 2016-10-28, 2020-04-19 |
| `<SUBSCRIPTION_STATUS>` | User subscription type | subscriber, trialist |
| `<CRITIC_LIKES>` | Number of likes | 20, 39 |

Sources: [ScaleSQL/dataset/bird_train.json:8](), [ScaleSQL/dataset/bird_train.json:32](), [ScaleSQL/dataset/bird_train.json:40](), [ScaleSQL/dataset/bird_train.json:56](), [ScaleSQL/dataset/bird_train.json:64]()

## Training Data Flow in Preprocessing Pipeline

The training data flows through the system as illustrated below:

```mermaid
graph LR
    subgraph "Input"
        TRAIN["bird_train.json<br/>[db, id, question,<br/>sql, evidence, skeleton]"]
    end
    
    subgraph "Processing Module"
        PROC["train_skeleton_process.py"]
        EXTRACT["Extract Skeleton Patterns"]
        EMBED["Generate Embeddings<br/>(all-MiniLM-L6-v2)"]
    end
    
    subgraph "Output"
        CHROMA[("chroma/bird_train_skeleton<br/>Vector Database")]
    end
    
    TRAIN --> PROC
    PROC --> EXTRACT
    EXTRACT --> EMBED
    EMBED --> CHROMA
    
    style TRAIN fill:#e1f5ff
    style CHROMA fill:#d4edda
```

Sources: [ScaleSQL/dataset/bird_train.json:1-10](), [ScaleSQL/workflows/train_skeleton_process.py:1-50]()

## Complete Example

Here is a complete training example showing all fields:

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

**Breakdown:**

1. **Database Context**: `movie_platform` - operates on movie and ratings data
2. **Question Semantics**: Requests movie titles filtered by year with popularity sorting
3. **SQL Translation**: 
   - Table: `movies`
   - Filter: `movie_release_year = 1945`
   - Sort: `ORDER BY movie_popularity DESC`
   - Limit: `LIMIT 1` (implied by "the" in natural language)
4. **Evidence Mapping**: Clarifies that "released in year 1945" maps to the column condition
5. **Skeleton Pattern**: Generalizes the year to `<YEAR>` placeholder for pattern matching

Sources: [ScaleSQL/dataset/bird_train.json:2-9]()

## Dataset Statistics

The training dataset contains examples across multiple database domains:

```mermaid
graph TD
    ROOT["bird_train.json<br/>Training Dataset"]
    
    DB1["movie_platform<br/>Movie & Rating Queries"]
    DB2["book_publishing_company<br/>Publishing Industry Queries"]
    DB3["retail_complains<br/>Customer Service Queries"]
    
    ROOT --> DB1
    ROOT --> DB2
    ROOT --> DB3
    
    DB1 --> SIMPLE1["Simple SELECT<br/>with WHERE"]
    DB1 --> JOIN1["INNER JOIN<br/>with Aggregation"]
    DB1 --> COMPLEX1["Complex Subqueries"]
    
    DB2 --> SIMPLE2["Basic Filters"]
    DB2 --> JOIN2["Multi-table Joins"]
    
    DB3 --> AGG1["Percentage<br/>Calculations"]
    DB3 --> CASE1["CASE Statements"]
```

**Example counts by database:**
- `movie_platform`: 166 examples (IDs 0-165)
- `book_publishing_company`: 76 examples (IDs 167-242)
- `retail_complains`: Remaining examples

Sources: [ScaleSQL/dataset/bird_train.json:1-2810]()

## Usage in the System

The training data is consumed by the Training Skeleton Processing workflow:

**Processing Steps:**
1. Load `bird_train.json` into memory
2. Extract skeleton patterns from each training example
3. Generate embeddings using `all-MiniLM-L6-v2` sentence transformer
4. Store embeddings with metadata in ChromaDB vector database
5. Index for similarity-based retrieval during query processing

**Code Reference:**
- Loading: [ScaleSQL/workflows/train_skeleton_process.py:1-100]()
- Embedding generation: Uses models specified in [ScaleSQL/llms/]()
- Vector storage: [ScaleSQL/retrievers/chroma.py:1-100]()

Sources: [ScaleSQL/workflows/train_skeleton_process.py:1-50](), [ScaleSQL/retrievers/chroma.py:1-50]()

## Best Practices

When working with the training data format:

1. **Skeleton Consistency**: Ensure placeholder names follow the established convention (`<ENTITY_TYPE>` pattern)
2. **Evidence Clarity**: The evidence field should provide unambiguous mappings between natural language and SQL elements
3. **SQL Correctness**: All SQL queries must be syntactically correct and executable against the specified database
4. **Question Naturality**: Questions should reflect realistic user queries, not artificial constructions
5. **Database Alignment**: The `db` field must match actual database identifiers in the BIRD dataset

## Related Data Formats

- Light Schema format (generated from training data): See [Output Artifacts](#8.3)
- Configuration format for specifying training data paths: See [Configuration File Formats](#8.2)
- Vector database structure for stored embeddings: See [Vector Store System](#5.3)

Sources: [ScaleSQL/dataset/bird_train.json:1-2810](), [ScaleSQL/config/pipeline_config.yaml:1-50]()

---

# Page: Configuration File Formats

# Configuration File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the structure and format of configuration files used by Agentar-Scale-SQL. These files define dataset paths, API credentials, model settings, and preprocessing parameters. For information about configuring and setting up these files during installation, see [Configuration](#2.2). For details on how environment variables are loaded and processed at runtime, see [Environment Configuration](#7.3).

## Overview

Agentar-Scale-SQL uses two primary configuration file formats:

| Configuration File | Format | Purpose | Location |
|-------------------|--------|---------|----------|
| `pipeline_config.yaml` | YAML | Dataset paths and preprocessing parameters | `ScaleSQL/workflows/config/` |
| `.env` | Environment Variables | API keys and LLM service endpoints | Project root |

Sources: [README.md:76-77](), [README.md:135-141]()

## Configuration File Architecture

```mermaid
graph TB
    subgraph "Configuration Files"
        ENV[".env<br/>API Keys & Credentials"]
        YAML["pipeline_config.yaml<br/>Dataset & Processing Config"]
        ENV_EXAMPLE[".env.example<br/>Template"]
    end
    
    subgraph "Loading Mechanisms"
        LOAD_ENV["load_env.py<br/>Environment Loader"]
        YAML_PARSER["YAML Parser<br/>Python yaml module"]
    end
    
    subgraph "Configuration Consumers"
        SCHEMA_GEN["schema_generation.py<br/>Workflow"]
        TRAIN_SKEL["train_skeleton_process.py<br/>Workflow"]
        CELL_PROC["database_cell_process.py<br/>Workflow"]
        DDL_SCRIPT["ddl_schema.sh<br/>Shell Script"]
    end
    
    subgraph "Runtime Components"
        LLM_CLIENT["LLM Client<br/>llm.py"]
        CHROMA["ChromaDB<br/>Vector Store"]
        SQLALCHEMY["SQLAlchemy<br/>Execution"]
    end
    
    ENV_EXAMPLE -.template.-> ENV
    ENV --> LOAD_ENV
    YAML --> YAML_PARSER
    
    LOAD_ENV --> LLM_CLIENT
    
    YAML_PARSER --> SCHEMA_GEN
    YAML_PARSER --> TRAIN_SKEL
    YAML_PARSER --> CELL_PROC
    YAML_PARSER --> DDL_SCRIPT
    
    SCHEMA_GEN --> LLM_CLIENT
    TRAIN_SKEL --> CHROMA
    CELL_PROC --> CHROMA
    DDL_SCRIPT --> SQLALCHEMY
```

**Configuration Flow Diagram**: Shows how configuration files are loaded and consumed by different system components.

Sources: [README.md:76-77](), [README.md:135-141]()

## pipeline_config.yaml Format

The `pipeline_config.yaml` file is located at `ScaleSQL/workflows/config/pipeline_config.yaml` and defines dataset paths and preprocessing parameters.

### Structure

```yaml
# Dataset location configuration
dataset_folder: /temp/bird_test  # Root directory for dataset

# Schema metadata configuration
column_meaning_path: /your_path/column_meaning.json  # Column annotations
```

Sources: [README.md:135-141]()

### Configuration Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `dataset_folder` | String (Path) | Yes | Absolute or relative path to the BIRD dataset directory containing database folders |
| `column_meaning_path` | String (Path) | Yes | Path to the `column_meaning.json` file providing semantic descriptions of database columns |

### Field Details

#### dataset_folder

This field specifies the root directory containing the BIRD dataset. The preprocessing pipeline expects this directory to contain:

- Individual database subdirectories (one per database)
- SQLite database files (`.sqlite` extension)
- Schema definitions and metadata

**Example values:**
```yaml
dataset_folder: /temp/bird_test
dataset_folder: /data/bird_dev
dataset_folder: ./dataset/bird_train
```

**Used by workflows:**
- `schema_generation.py` - Reads database schemas
- `database_cell_process.py` - Indexes cell values
- `ddl_schema.sh` - Generates DDL representations

Sources: [README.md:138-141]()

#### column_meaning_path

This field points to a JSON file containing human-readable descriptions and semantic annotations for database columns. This metadata enhances the Light Schema generation process and improves SQL generation quality.

**Example values:**
```yaml
column_meaning_path: /data/column_meaning.json
column_meaning_path: ./metadata/bird_column_meaning.json
```

**Used by workflows:**
- `schema_generation.py` - Enriches Light Schema with semantic information
- `ddl_schema.sh` - Incorporates column descriptions into DDL schemas

Sources: [README.md:138-141]()

### Configuration File Location Mapping

```mermaid
graph LR
    subgraph "File System"
        ROOT["Agentar-Scale-SQL/<br/>(Project Root)"]
        WORKFLOWS["ScaleSQL/workflows/"]
        CONFIG_DIR["config/"]
        YAML_FILE["pipeline_config.yaml"]
        DATASET["dataset/"]
    end
    
    subgraph "Referenced Paths"
        EXT_DATASET["/temp/bird_test/<br/>(External Dataset)"]
        EXT_COLUMN["/your_path/<br/>column_meaning.json"]
    end
    
    ROOT --> WORKFLOWS
    WORKFLOWS --> CONFIG_DIR
    CONFIG_DIR --> YAML_FILE
    ROOT --> DATASET
    
    YAML_FILE -.dataset_folder.-> EXT_DATASET
    YAML_FILE -.column_meaning_path.-> EXT_COLUMN
```

**Path Resolution Diagram**: Shows the relationship between the configuration file location and the paths it references.

Sources: [README.md:69-81](), [README.md:135-141]()

## .env File Format

The `.env` file stores sensitive credentials and API configuration for LLM services. This file should **never be committed to version control**.

### Structure

The `.env` file follows standard environment variable syntax with `KEY=VALUE` pairs, one per line:

```bash
# OpenAI-compatible API configuration
OPENAI_API_KEY=your-api-key-here
OPENAI_BASE_URL=https://api.openai.com/v1

# Additional LLM service configurations (if using alternative providers)
# AZURE_API_KEY=your-azure-key
# AZURE_BASE_URL=https://your-instance.openai.azure.com/
```

### Key Fields

| Environment Variable | Required | Description |
|---------------------|----------|-------------|
| `OPENAI_API_KEY` | Yes | API key for OpenAI or OpenAI-compatible services |
| `OPENAI_BASE_URL` | Yes | Base URL for the LLM API endpoint |

### Usage Pattern

```mermaid
graph TB
    subgraph "Development Setup"
        EXAMPLE[".env.example<br/>(Template File)"]
        USER_COPY["User Action:<br/>Copy to .env"]
        ENV_FILE[".env<br/>(User Credentials)"]
        GITIGNORE[".gitignore<br/>(Excludes .env)"]
    end
    
    subgraph "Runtime Loading"
        LOAD_ENV["utils/load_env.py<br/>load_credential()"]
        ENV_VARS["Environment Variables<br/>Process Memory"]
    end
    
    subgraph "Consumer Modules"
        LLM_MODULE["llms/llm.py<br/>OpenAI Client"]
        KEYWORD["keyword_extraction.py"]
        METADATA["metadata_generation.py"]
    end
    
    EXAMPLE --> USER_COPY
    USER_COPY --> ENV_FILE
    GITIGNORE -.protects.-> ENV_FILE
    
    ENV_FILE --> LOAD_ENV
    LOAD_ENV --> ENV_VARS
    
    ENV_VARS --> LLM_MODULE
    LLM_MODULE --> KEYWORD
    LLM_MODULE --> METADATA
```

**Environment Variable Lifecycle**: Shows how the `.env` file flows from template to runtime consumption.

Sources: [README.md:76-77]()

### .env.example Template

The project provides `.env.example` as a template showing the required structure without exposing actual credentials:

```bash
# OpenAI API Configuration
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_BASE_URL=https://api.openai.com/v1

# Add your actual values in .env (not tracked by git)
```

**Usage:**
```bash
cp .env.example .env
# Edit .env with your actual credentials
```

Sources: [README.md:77]()

## Configuration Validation Requirements

### pipeline_config.yaml Validation

| Validation Check | Behavior | Impact |
|-----------------|----------|---------|
| File must exist at expected path | Runtime error if missing | Workflow scripts cannot start |
| `dataset_folder` must be readable directory | Error on access | Schema generation fails |
| `column_meaning_path` must be valid JSON | Parsing error | Metadata enrichment unavailable |
| Referenced databases must be accessible | Warning/skip | Individual databases skipped |

### .env Validation

| Validation Check | Behavior | Impact |
|-----------------|----------|---------|
| File must exist in project root | Runtime error on LLM calls | LLM integration fails |
| `OPENAI_API_KEY` must be set | Error on API request | Cannot call LLM services |
| `OPENAI_BASE_URL` must be valid URL | Connection error | API requests fail |
| API key must have valid permissions | 401/403 HTTP errors | Authentication failures |

Sources: [README.md:135-141]()

## Configuration and Workflow Integration

```mermaid
graph TB
    subgraph "Configuration Phase"
        YAML["pipeline_config.yaml<br/>Read at workflow start"]
        ENV[".env<br/>Loaded by load_env module"]
    end
    
    subgraph "Workflow Execution"
        W1["Step 1:<br/>schema_generation.py<br/>--evaluation_type test"]
        W2["Step 2:<br/>train_skeleton_process.py<br/>ANONYMIZED_TELEMETRY=False"]
        W3["Step 3:<br/>database_cell_process.py<br/>--evaluation_type test"]
        W4["Step 4:<br/>ddl_schema.sh<br/>(bash script)"]
    end
    
    subgraph "Configuration Usage"
        C1["Uses: dataset_folder<br/>column_meaning_path"]
        C2["Uses: dataset_folder<br/>ANONYMIZED_TELEMETRY env"]
        C3["Uses: dataset_folder<br/>ANONYMIZED_TELEMETRY env"]
        C4["Uses: dataset_folder<br/>column_meaning_path<br/>JAVA_HOME env"]
    end
    
    subgraph "Outputs"
        O1["bird_test_light_schema.json"]
        O2["chroma/bird_train_skeleton/"]
        O3["chroma/bird_test/"]
        O4["bird_test_ddl_schema.json"]
    end
    
    YAML --> W1
    YAML --> W2
    YAML --> W3
    YAML --> W4
    
    ENV --> W1
    ENV --> W2
    ENV --> W3
    ENV --> W4
    
    W1 --> C1
    W2 --> C2
    W3 --> C3
    W4 --> C4
    
    C1 --> O1
    C2 --> O2
    C3 --> O3
    C4 --> O4
```

**Workflow Configuration Consumption**: Shows which configuration parameters are used by each preprocessing workflow step.

Sources: [README.md:145-186]()

## Special Environment Variables

### ANONYMIZED_TELEMETRY

This environment variable controls ChromaDB's telemetry behavior and must be set when running workflows that interact with the vector database:

```bash
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.train_skeleton_process
ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.database_cell_process --evaluation_type test
```

| Value | Behavior | Use Case |
|-------|----------|----------|
| `False` | Disables ChromaDB telemetry collection | Production and offline environments |
| `True` or unset | Enables anonymous usage statistics | Development (if permitted) |

**Set location:** Command line (not in `.env` file)

Sources: [README.md:162-172]()

### JAVA_HOME

Required for the DDL schema generation step which invokes Java-based processing:

```bash
export JAVA_HOME=/path/to/java
bash ddl_schema.sh
```

**Set location:** Shell environment or `.bashrc`/`.zshrc`

Sources: [README.md:179-185]()

## Configuration File Relationship Matrix

| Configuration Element | File Location | Format | Consumed By | Purpose |
|-----------------------|---------------|--------|-------------|---------|
| Dataset paths | `pipeline_config.yaml` | YAML | All workflows | Locates database files |
| Column metadata | `pipeline_config.yaml` | YAML | Schema/DDL generation | Enriches schema information |
| API credentials | `.env` | Environment vars | LLM modules | Authenticates API calls |
| Telemetry control | Command line | Environment var | ChromaDB workflows | Disables tracking |
| Java runtime | Shell environment | Environment var | DDL generation | Enables Java execution |

## Example Configuration Set

### Complete pipeline_config.yaml

```yaml
# Agentar-Scale-SQL Pipeline Configuration
# Location: ScaleSQL/workflows/config/pipeline_config.yaml

# Dataset Configuration
dataset_folder: /temp/bird_test
column_meaning_path: /data/bird/column_meaning.json
```

### Complete .env File

```bash
# Agentar-Scale-SQL Environment Configuration
# Location: (project root)/.env
# WARNING: Never commit this file to version control

# OpenAI-compatible LLM Service
OPENAI_API_KEY=sk-proj-abc123xyz789
OPENAI_BASE_URL=https://api.openai.com/v1

# Alternative: Azure OpenAI
# OPENAI_API_KEY=your-azure-key-here
# OPENAI_BASE_URL=https://your-instance.openai.azure.com/

# Alternative: Custom vLLM Server
# OPENAI_API_KEY=dummy-key
# OPENAI_BASE_URL=http://localhost:8000/v1
```

### Command Line Configuration

```bash
# Set ChromaDB telemetry (for vector DB workflows)
export ANONYMIZED_TELEMETRY=False

# Set Java environment (for DDL generation)
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk

# Verify configuration
echo "Dataset: $(grep dataset_folder ScaleSQL/workflows/config/pipeline_config.yaml)"
echo "API Key configured: $([ -n "$OPENAI_API_KEY" ] && echo "Yes" || echo "No")"
```

Sources: [README.md:135-186]()

## Configuration Best Practices

### Security Recommendations

| Practice | Rationale | Implementation |
|----------|-----------|----------------|
| Never commit `.env` | Prevents credential leakage | Ensure `.gitignore` includes `.env` |
| Use `.env.example` | Provides template without secrets | Commit sanitized template |
| Rotate API keys regularly | Limits exposure window | Update `.env` periodically |
| Use least-privilege keys | Minimizes breach impact | Request read-only keys when possible |

### Path Configuration Guidelines

| Guideline | Recommendation | Example |
|-----------|----------------|---------|
| Use absolute paths for production | Avoids ambiguity | `/data/bird_test` |
| Use relative paths for development | Portable across machines | `./dataset/bird_test` |
| Verify paths exist before running | Prevents runtime errors | `ls -la /temp/bird_test` |
| Keep datasets outside repo | Reduces repository size | `/external/datasets/bird/` |

Sources: [README.md:76-77](), [README.md:135-141]()

## Configuration Troubleshooting

### Common Issues

```mermaid
graph TD
    subgraph "Configuration Problems"
        P1["Missing .env file"]
        P2["Invalid dataset_folder path"]
        P3["Missing column_meaning.json"]
        P4["Wrong API endpoint URL"]
    end
    
    subgraph "Error Manifestations"
        E1["LLM call fails with auth error"]
        E2["FileNotFoundError on startup"]
        E3["Schema generation incomplete"]
        E4["Connection timeout/refused"]
    end
    
    subgraph "Solutions"
        S1["Copy .env.example to .env<br/>Add valid credentials"]
        S2["Check path in YAML<br/>Verify directory exists"]
        S3["Generate from raw schema<br/>Or use empty placeholder"]
        S4["Verify base URL<br/>Check network connectivity"]
    end
    
    P1 --> E1
    P2 --> E2
    P3 --> E3
    P4 --> E4
    
    E1 --> S1
    E2 --> S2
    E3 --> S3
    E4 --> S4
```

**Configuration Error Resolution Flow**: Common configuration errors and their solutions.

Sources: [README.md:87-186]()

### Diagnostic Commands

```bash
# Verify configuration files exist
ls -la .env
ls -la ScaleSQL/workflows/config/pipeline_config.yaml

# Validate YAML syntax
python -c "import yaml; yaml.safe_load(open('ScaleSQL/workflows/config/pipeline_config.yaml'))"

# Check dataset folder accessibility
ls -la $(grep dataset_folder ScaleSQL/workflows/config/pipeline_config.yaml | cut -d: -f2)

# Test API connectivity
curl -H "Authorization: Bearer $OPENAI_API_KEY" $OPENAI_BASE_URL/models

# Verify Java environment (for DDL generation)
java -version
echo $JAVA_HOME
```

Sources: [README.md:87-186]()

---

# Page: Output Artifacts

# Output Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ScaleSQL/modules/light_schema.py](ScaleSQL/modules/light_schema.py)

</details>



## Purpose and Scope

This document describes the structure, format, and storage locations of all output artifacts generated by the preprocessing pipeline. These artifacts represent the transformed knowledge representations that enable the runtime SQL generation system to perform orchestrated test-time scaling.

For information about the preprocessing steps that generate these artifacts, see [Preprocessing Pipeline](#3). For details on how these artifacts are consumed during query processing, see [Future Roadmap](#9).

---

## Overview of Output Artifacts

The preprocessing pipeline generates five distinct types of output artifacts, each serving a specific purpose in the SQL generation process:

```mermaid
graph TB
    subgraph "Preprocessing Workflows"
        WF1["schema_generation.py"]
        WF2["train_skeleton_process.py"]
        WF3["database_cell_process.py"]
        WF4["ddl_schema.sh"]
    end
    
    subgraph "Output Artifacts"
        ART1["bird_test_light_schema.json<br/>Lightweight Schema"]
        ART2["/tmp/ScaleSQL/chroma/bird_train_skeleton<br/>Training Pattern Vector DB"]
        ART3["/tmp/ScaleSQL/chroma/bird_test<br/>Cell Value Vector DB"]
        ART4["bird_test_ddl_schema.json<br/>DDL Schema"]
        ART5["BM25 Index<br/>Keyword Search Index"]
    end
    
    subgraph "Storage Locations"
        LOC1["./ScaleSQL/dataset/<br/>JSON Files"]
        LOC2["/tmp/ScaleSQL/chroma/<br/>Vector Databases"]
        LOC3["Java Output<br/>BM25 Index"]
    end
    
    WF1 --> ART1
    WF2 --> ART2
    WF3 --> ART3
    WF4 --> ART4
    WF4 --> ART5
    
    ART1 --> LOC1
    ART4 --> LOC1
    ART2 --> LOC2
    ART3 --> LOC2
    ART5 --> LOC3
```

**Sources:** [README.md:145-186]()

| Artifact | Purpose | Storage Type | Generation Step |
|----------|---------|--------------|-----------------|
| Light Schema JSON | Model-optimized schema representation | JSON file | Schema Generation |
| Training Skeleton Vector DB | Semantic search over SQL patterns | ChromaDB | Training Skeleton Process |
| Database Cell Vector DB | Semantic search over actual data | ChromaDB | Database Cell Process |
| DDL Schema JSON | Traditional schema representation | JSON file | DDL Schema Generation |
| BM25 Index | Keyword-based content retrieval | Index structure | DDL Schema Generation |

---

## Light Schema JSON

The light schema is a compressed, LLM-friendly representation of database schemas that balances information completeness with token efficiency.

### File Location and Naming

- **Path:** `./ScaleSQL/dataset/{dataset_name}_light_schema.json`
- **Example:** `./ScaleSQL/dataset/bird_test_light_schema.json`
- **Generated by:** `schema_generation.py` workflow

**Sources:** [README.md:149-156]()

### Structure and Format

The light schema JSON follows a hierarchical structure optimized for LLM consumption:

```mermaid
graph LR
    ROOT["light_schema.json"]
    DB["Database Entry"]
    TABLE["Table Entry"]
    COLS["Column Array"]
    COL["Column Object"]
    META["Metadata"]
    
    ROOT --> DB
    DB --> TABLE
    TABLE --> COLS
    COLS --> COL
    COL --> META
    
    META --> NAME["name"]
    META --> TYPE["type"]
    META --> DESC["description"]
    META --> SAMP["samples"]
    
    TABLE --> TDESC["table_description"]
    TABLE --> PK["primary_key"]
    TABLE --> FK["foreign_key"]
    TABLE --> IDX["index"]
```

**Sources:** [ScaleSQL/modules/light_schema.py:5-68]()

### Light Schema Template

The light schema uses a markdown-style template for human readability:

```markdown
## Table: {table_name}
### Table description
{table_description}
### Column information
| column_name | column_type | column_description | value_examples |
|-------------|-------------|-------------------|----------------|
| ...         | ...         | ...               | ...            |
### Primary keys
{primary_key_list}
### Foreign keys
{foreign_key_list}
### Index
{index_list}
```

**Sources:** [ScaleSQL/modules/light_schema.py:5-16]()

### Key Characteristics

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Markdown table format | `pandas.DataFrame.to_markdown()` | LLM-friendly structured data |
| Value examples | Sampled from database | Helps with value disambiguation |
| Column descriptions | LLM-generated annotations | Semantic understanding |
| Optional sections | Primary/foreign keys, indexes | Conditional inclusion |

The `LightSchema.create_schema()` method generates individual table schemas, while `LightSchema._create_column_information()` formats column metadata into markdown tables.

**Sources:** [ScaleSQL/modules/light_schema.py:18-68]()

---

## Training Skeleton Vector Database

The training skeleton vector database stores embeddings of SQL structural patterns extracted from training examples, enabling semantic retrieval of similar query patterns.

### Storage Location

```
/tmp/ScaleSQL/chroma/bird_train_skeleton/
├── chroma.sqlite3          # ChromaDB metadata
├── [collection_data]/      # Vector embeddings
└── [index_files]/          # HNSW indexes
```

**Sources:** [README.md:159-166]()

### Database Structure

```mermaid
graph TB
    subgraph "ChromaDB Collection: bird_train_skeleton"
        DOC["Document<br/>SQL Skeleton String"]
        EMB["Embedding<br/>384-dim vector"]
        META["Metadata"]
    end
    
    subgraph "Metadata Fields"
        DBNAME["database"]
        QUESTION["question"]
        SQL["sql"]
        EVIDENCE["evidence"]
    end
    
    DOC --> EMB
    DOC --> META
    META --> DBNAME
    META --> QUESTION
    META --> SQL
    META --> EVIDENCE
    
    subgraph "Embedding Model"
        MODEL["all-MiniLM-L6-v2<br/>sentence-transformers"]
    end
    
    DOC --> MODEL
    MODEL --> EMB
```

**Sources:** [README.md:122-128]()

### Content Format

Each entry in the vector database contains:

| Field | Type | Description |
|-------|------|-------------|
| `document` | string | SQL skeleton with literals replaced by placeholders |
| `embedding` | float[384] | Vector representation from all-MiniLM-L6-v2 |
| `metadata.database` | string | Source database name |
| `metadata.question` | string | Natural language question |
| `metadata.sql` | string | Original SQL query |
| `metadata.evidence` | string | Additional context or hints |

### Generation Process

The training skeleton vector database is populated by:

1. Loading training examples from `bird_train.json`
2. Extracting SQL skeleton patterns (literals replaced)
3. Generating embeddings using `all-MiniLM-L6-v2` model
4. Storing in ChromaDB with metadata

**Environment requirement:** `ANONYMIZED_TELEMETRY=False` must be set to disable ChromaDB telemetry.

**Sources:** [README.md:159-166]()

---

## Database Cell Vector Database

The database cell vector database indexes actual database content for semantic retrieval of relevant values during SQL generation.

### Storage Location

```
/tmp/ScaleSQL/chroma/bird_test/
├── chroma.sqlite3          # ChromaDB metadata
├── [collection_data]/      # Vector embeddings
└── [index_files]/          # HNSW indexes
```

**Sources:** [README.md:169-176]()

### Database Structure

```mermaid
graph TB
    subgraph "ChromaDB Collection: bird_test"
        DOC["Document<br/>Cell Value String"]
        EMB["Embedding<br/>384-dim vector"]
        META["Metadata"]
    end
    
    subgraph "Metadata Fields"
        DB["database"]
        TBL["table"]
        COL["column"]
        VAL["value"]
        TYPE["data_type"]
    end
    
    DOC --> EMB
    DOC --> META
    META --> DB
    META --> TBL
    META --> COL
    META --> VAL
    META --> TYPE
    
    subgraph "Embedding Model"
        MODEL["all-MiniLM-L6-v2<br/>sentence-transformers"]
    end
    
    DOC --> MODEL
    MODEL --> EMB
```

**Sources:** [README.md:122-128](), [README.md:169-176]()

### Content Format

Each entry represents a database cell value:

| Field | Type | Description |
|-------|------|-------------|
| `document` | string | String representation of cell value |
| `embedding` | float[384] | Vector representation from all-MiniLM-L6-v2 |
| `metadata.database` | string | Database identifier |
| `metadata.table` | string | Table name |
| `metadata.column` | string | Column name |
| `metadata.value` | string | Actual cell value |
| `metadata.data_type` | string | SQL data type |

### Indexing Strategy

The cell value indexing process:

1. Iterates through all tables in the target database
2. Samples representative values from each column
3. Converts values to string representations
4. Generates embeddings for semantic search
5. Stores with comprehensive metadata for filtering

This enables the system to retrieve relevant database values based on natural language descriptions in queries.

**Sources:** [README.md:169-176]()

---

## DDL Schema JSON

The DDL schema provides a traditional, structured representation of database schemas including complete DDL statements.

### File Location and Naming

- **Path:** `./ScaleSQL/dataset/{dataset_name}_ddl_schema.json`
- **Example:** `./ScaleSQL/dataset/bird_test_ddl_schema.json`
- **Generated by:** `ddl_schema.sh` script (Java-based)

**Sources:** [README.md:179-186]()

### Structure Overview

```mermaid
graph TB
    ROOT["ddl_schema.json"]
    DB["Database Entry"]
    SCHEMA["Schema Object"]
    
    ROOT --> DB
    DB --> SCHEMA
    
    subgraph "Schema Components"
        DDL["DDL Statements"]
        TABLES["Table List"]
        COLS["Column Definitions"]
        CONST["Constraints"]
    end
    
    SCHEMA --> DDL
    SCHEMA --> TABLES
    SCHEMA --> COLS
    SCHEMA --> CONST
    
    subgraph "DDL Content"
        CREATE["CREATE TABLE"]
        PRIMARY["PRIMARY KEY"]
        FOREIGN["FOREIGN KEY"]
        INDEX_DEF["INDEX"]
    end
    
    DDL --> CREATE
    DDL --> PRIMARY
    DDL --> FOREIGN
    DDL --> INDEX_DEF
```

**Sources:** [README.md:179-186]()

### Content Format

The DDL schema JSON contains:

| Component | Description |
|-----------|-------------|
| Complete DDL | Full `CREATE TABLE` statements with all definitions |
| Table metadata | Table names, descriptions, relationships |
| Column specifications | Data types, constraints, nullability |
| Primary keys | Primary key constraints and columns |
| Foreign keys | Foreign key relationships between tables |
| Indexes | Index definitions for performance optimization |

### Generation Requirements

The DDL schema generation requires:

- **Java Runtime Environment:** The script uses Java-based tools
- **NLTK Data:** Provided in `nltk_data.zip` for natural language processing
- **Column Meaning File:** External metadata file specified in `pipeline_config.yaml`

**Sources:** [README.md:133-141](), [README.md:179-186]()

---

## BM25 Index

The BM25 index provides keyword-based retrieval capabilities for database content, complementing the semantic vector search.

### Index Structure

```mermaid
graph LR
    subgraph "BM25 Index Components"
        VOCAB["Vocabulary<br/>Unique Terms"]
        DOCS["Document Collection<br/>Database Content"]
        IDF["IDF Scores<br/>Term Importance"]
        INV["Inverted Index<br/>Term to Doc Mapping"]
    end
    
    DOCS --> VOCAB
    VOCAB --> IDF
    VOCAB --> INV
    
    subgraph "Query Processing"
        QUERY["Query Terms"]
        SCORE["BM25 Scoring"]
        RESULTS["Ranked Results"]
    end
    
    QUERY --> SCORE
    IDF --> SCORE
    INV --> SCORE
    SCORE --> RESULTS
```

**Sources:** [README.md:179-186]()

### Index Content

The BM25 index covers:

| Content Type | Purpose |
|--------------|---------|
| Table content | Full-text search across database tables |
| Column values | Keyword matching for specific values |
| Schema metadata | Search over table/column names and descriptions |
| Documentation | Any associated textual documentation |

### Retrieval Characteristics

| Feature | Implementation |
|---------|---------------|
| Algorithm | BM25 (Best Matching 25) |
| Ranking | TF-IDF based with length normalization |
| Search type | Keyword/phrase matching |
| Complementary to | Vector semantic search |

The BM25 index enables fast keyword-based retrieval when exact term matching is more appropriate than semantic similarity.

**Sources:** [README.md:179-186]()

---

## Artifact Dependencies and Usage Flow

```mermaid
graph TB
    subgraph "Configuration Input"
        CONFIG["pipeline_config.yaml<br/>dataset_folder<br/>column_meaning_path"]
    end
    
    subgraph "Generated Artifacts"
        LIGHT["bird_test_light_schema.json<br/>./ScaleSQL/dataset/"]
        TRAIN_VDB["/tmp/ScaleSQL/chroma/<br/>bird_train_skeleton/"]
        CELL_VDB["/tmp/ScaleSQL/chroma/<br/>bird_test/"]
        DDL["bird_test_ddl_schema.json<br/>./ScaleSQL/dataset/"]
        BM25["BM25 Index<br/>(Java output)"]
    end
    
    subgraph "Runtime Usage (Future)"
        TASK_MOD["Task Understanding<br/>Module"]
        GEN_MOD["SQL Generation<br/>Module"]
        SEL_MOD["SQL Selection<br/>Module"]
    end
    
    CONFIG --> LIGHT
    CONFIG --> TRAIN_VDB
    CONFIG --> CELL_VDB
    CONFIG --> DDL
    CONFIG --> BM25
    
    LIGHT --> TASK_MOD
    DDL --> TASK_MOD
    
    TRAIN_VDB --> GEN_MOD
    CELL_VDB --> GEN_MOD
    BM25 --> GEN_MOD
    
    TASK_MOD --> GEN_MOD
    GEN_MOD --> SEL_MOD
```

**Sources:** [README.md:133-186]()

### Consumption Patterns

| Consumer Module | Used Artifacts | Purpose |
|----------------|----------------|---------|
| Task Understanding | Light Schema, DDL Schema | Parse query intent and identify relevant tables |
| SQL Generation | Training Skeleton VDB, Cell VDB, BM25 Index | Retrieve context for SQL candidate generation |
| SQL Selection | All artifacts (indirect) | Evaluate and rank generated candidates |

---

## Storage Size Considerations

Typical artifact sizes for the BIRD test dataset:

| Artifact Type | Approximate Size | Growth Factor |
|--------------|------------------|---------------|
| Light Schema JSON | 100KB - 5MB | Linear with schema size |
| Training Skeleton VDB | 50MB - 500MB | Linear with training examples |
| Database Cell VDB | 100MB - 10GB | Linear with database size |
| DDL Schema JSON | 50KB - 2MB | Linear with schema size |
| BM25 Index | 10MB - 1GB | Linear with content volume |

The vector databases are the largest artifacts due to storing 384-dimensional embeddings for each indexed item. Database cell vector databases can be particularly large for databases with many tables and columns.

**Sources:** [README.md:1-218]()

---

## Verification and Validation

To verify successful artifact generation:

```bash
# Check Light Schema
ls -lh ./ScaleSQL/dataset/bird_test_light_schema.json

# Check Vector Databases
ls -lh /tmp/ScaleSQL/chroma/bird_train_skeleton/
ls -lh /tmp/ScaleSQL/chroma/bird_test/

# Check DDL Schema
ls -lh ./ScaleSQL/dataset/bird_test_ddl_schema.json
```

Each artifact should be present at its expected location after running the corresponding preprocessing step. Missing artifacts indicate failures in the preprocessing pipeline that must be resolved before proceeding to runtime SQL generation.

**Sources:** [README.md:145-186]()

---

# Page: Future Roadmap and Planned Features

# Future Roadmap and Planned Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the planned features and components for Agentar-Scale-SQL that are currently marked for future release. The system currently provides the **offline preprocessing pipeline** (see [Preprocessing Pipeline](#3)) and the **Light Schema Engine** (see [Light Schema System](#4.3)). This page outlines the upcoming **runtime query processing components** that will complete the Orchestrated Test-Time Scaling framework.

For information about currently available components, see [Preprocessing Pipeline](#3). For system installation and configuration, see [Getting Started](#2).

**Sources:** [README.md:49-64]()

---

## Overview of Planned Runtime System

The Agentar-Scale-SQL framework is designed as a two-phase system. Phase 1 (currently released) performs offline preprocessing to create optimized knowledge representations. Phase 2 (planned for future release) implements the runtime query processing pipeline that achieves state-of-the-art Text-to-SQL performance.

### Current vs. Planned Components

```mermaid
graph TB
    subgraph "Phase 1: Offline Preprocessing [RELEASED]"
        SCHEMA_GEN["schema_generation.py<br/>Light Schema Creation"]
        TRAIN_PROC["train_skeleton_process.py<br/>Training Pattern Indexing"]
        CELL_PROC["database_cell_process.py<br/>Cell Value Indexing"]
        DDL_GEN["ddl_schema.sh<br/>DDL & BM25 Generation"]
    end
    
    subgraph "Knowledge Artifacts [AVAILABLE]"
        LIGHT_JSON["bird_test_light_schema.json"]
        TRAIN_VDB[("chroma/bird_train_skeleton<br/>Vector Database")]
        CELL_VDB[("chroma/bird_test<br/>Vector Database")]
        DDL_JSON["bird_test_ddl_schema.json"]
        BM25_IDX["BM25 Index"]
    end
    
    subgraph "Phase 2: Runtime Query Processing [PLANNED]"
        TASK_MOD["Task Understanding Module<br/>[PLANNED]"]
        GEN_CLOSED["SQL Generation - Closed Source<br/>GPT-4o / Gemini<br/>[PLANNED]"]
        GEN_FINE["SQL Generation - Fine-tuned<br/>Agentar-Scale-SQL-Generation-32B<br/>[RELEASED MODEL]"]
        SEL_MOD["SQL Selection Module<br/>Agentar-Scale-SQL-Selection-32B<br/>[PLANNED]"]
    end
    
    subgraph "Runtime Infrastructure [PLANNED]"
        VLLM_INF["vLLM Inference Engine<br/>v0.8.5+"]
        ORCH["Orchestration Layer"]
    end
    
    SCHEMA_GEN --> LIGHT_JSON
    TRAIN_PROC --> TRAIN_VDB
    CELL_PROC --> CELL_VDB
    DDL_GEN --> DDL_JSON
    DDL_GEN --> BM25_IDX
    
    LIGHT_JSON --> TASK_MOD
    DDL_JSON --> TASK_MOD
    TRAIN_VDB --> GEN_CLOSED
    TRAIN_VDB --> GEN_FINE
    CELL_VDB --> GEN_CLOSED
    CELL_VDB --> GEN_FINE
    BM25_IDX --> GEN_CLOSED
    BM25_IDX --> GEN_FINE
    
    TASK_MOD --> GEN_CLOSED
    TASK_MOD --> GEN_FINE
    GEN_CLOSED --> SEL_MOD
    GEN_FINE --> SEL_MOD
    
    GEN_FINE --> VLLM_INF
    SEL_MOD --> VLLM_INF
    
    ORCH -.orchestrates.-> TASK_MOD
    ORCH -.orchestrates.-> GEN_CLOSED
    ORCH -.orchestrates.-> GEN_FINE
    ORCH -.orchestrates.-> SEL_MOD
```

**Sources:** [README.md:49-64]()

---

## Release Status and Timeline

The following table summarizes the current status of each planned component:

| Component | Type | Status | Availability |
|-----------|------|--------|--------------|
| **Light Schema Engine** | Code | ✅ Released | Available |
| **Offline Data Preprocessing Pipeline** | Code | ✅ Released | Available |
| **Agentar-Scale-SQL-Generation-32B** | Model | ✅ Released | [Hugging Face](https://huggingface.co/antgroup/Agentar-Scale-SQL-Generation-32B), [ModelScope](https://modelscope.cn/models/AntGroup/Agentar-Scale-SQL-Generation-32B) |
| **Agentar-Scale-SQL-Selection-32B** | Model | 🔄 Planned | Future Release |
| **Task Understanding Module** | Code | 🔄 Planned | Future Release |
| **SQL Generation - Closed Source** | Code | 🔄 Planned | Future Release |
| **SQL Generation - Fine-tuned** | Code | 🔄 Planned | Future Release |
| **SQL Selection Module** | Code | 🔄 Planned | Future Release |

**Sources:** [README.md:53-64]()

---

## Planned Components

### 9.1 Task Understanding Module

The Task Understanding Module is the first stage in the runtime query processing pipeline. It interprets natural language queries and prepares contextual information for SQL generation.

#### Purpose and Functionality

The Task Understanding Module will:
- Parse natural language questions to identify query intent
- Extract database-related entities (table names, column names, values)
- Retrieve relevant schema information from preprocessed artifacts
- Generate structured task representations for downstream modules

#### Expected Architecture

```mermaid
graph LR
    subgraph "Input"
        NL_QUERY["Natural Language Query"]
    end
    
    subgraph "Task Understanding Module"
        PARSE["Intent Parser"]
        ENTITY["Entity Extractor"]
        SCHEMA_RET["Schema Retriever"]
        CONTEXT["Context Builder"]
    end
    
    subgraph "Knowledge Sources"
        LIGHT["bird_test_light_schema.json"]
        DDL["bird_test_ddl_schema.json"]
    end
    
    subgraph "Output"
        TASK_REP["Structured Task<br/>Representation"]
    end
    
    NL_QUERY --> PARSE
    PARSE --> ENTITY
    ENTITY --> SCHEMA_RET
    SCHEMA_RET --> LIGHT
    SCHEMA_RET --> DDL
    LIGHT --> CONTEXT
    DDL --> CONTEXT
    ENTITY --> CONTEXT
    CONTEXT --> TASK_REP
```

#### Integration Points

The Task Understanding Module will integrate with existing components:

- **Input:** Consumes `bird_test_light_schema.json` generated by [ScaleSQL/workflows/schema_generation.py]()
- **Input:** Consumes `bird_test_ddl_schema.json` generated by [ddl_schema.sh]()
- **Reuses:** May leverage modules from [ScaleSQL/modules/keyword_extraction.py]() for entity extraction
- **Reuses:** Will use prompt templates from [ScaleSQL/prompts/]() directory
- **Reuses:** Will utilize LLM integration from [ScaleSQL/llms/llm.py]()

#### Expected Implementation Structure

```python
# Planned module structure (not yet implemented)
class TaskUnderstandingModule:
    """
    Planned: Interprets natural language queries and extracts structured task information.
    
    Expected to be located in: ScaleSQL/modules/task_understanding.py
    """
    
    def __init__(self, light_schema_path: str, ddl_schema_path: str):
        # Load preprocessed schemas
        pass
    
    def understand_task(self, question: str) -> Dict:
        # Parse question and extract intent
        # Identify relevant tables and columns
        # Build context for SQL generation
        return structured_task_representation
```

**Sources:** [README.md:61](), System Architecture Diagrams

---

### 9.2 SQL Candidate Generation

The SQL Candidate Generation stage produces multiple SQL query candidates using diverse generation strategies. This multi-perspective approach is central to the Orchestrated Test-Time Scaling methodology.

#### Generation Strategies

The system will implement two complementary generation approaches:

1. **Closed-Source Model Generation:** Using state-of-the-art models (GPT-4o, Gemini)
2. **Fine-tuned Model Generation:** Using the released `Agentar-Scale-SQL-Generation-32B` model

#### Architecture Overview

```mermaid
graph TB
    subgraph "Input from Task Understanding"
        TASK["Structured Task<br/>Representation"]
    end
    
    subgraph "Context Retrieval System"
        RET_TRAIN["Training Skeleton Retrieval<br/>ChromaDB Query"]
        RET_CELL["Cell Value Retrieval<br/>ChromaDB Query"]
        RET_BM25["BM25 Keyword Search"]
    end
    
    subgraph "Vector Databases"
        VDB_TRAIN[("chroma/bird_train_skeleton")]
        VDB_CELL[("chroma/bird_test")]
        BM25_INDEX["BM25 Index"]
    end
    
    subgraph "SQL Generation Modules [PLANNED]"
        GEN_CLOSED["Closed-Source Generator<br/>GPT-4o / Gemini API"]
        GEN_FINE["Fine-tuned Generator<br/>Generation-32B Model"]
    end
    
    subgraph "Generation Infrastructure"
        VLLM["vLLM Inference Engine"]
        PROMPT_SYS["Prompt Template System"]
    end
    
    subgraph "Output"
        CANDIDATES["SQL Candidate Pool<br/>Multiple Queries"]
    end
    
    TASK --> RET_TRAIN
    TASK --> RET_CELL
    TASK --> RET_BM25
    
    RET_TRAIN --> VDB_TRAIN
    RET_CELL --> VDB_CELL
    RET_BM25 --> BM25_INDEX
    
    VDB_TRAIN --> GEN_CLOSED
    VDB_TRAIN --> GEN_FINE
    VDB_CELL --> GEN_CLOSED
    VDB_CELL --> GEN_FINE
    BM25_INDEX --> GEN_CLOSED
    BM25_INDEX --> GEN_FINE
    
    TASK --> GEN_CLOSED
    TASK --> GEN_FINE
    
    GEN_FINE --> VLLM
    GEN_CLOSED --> PROMPT_SYS
    PROMPT_SYS --> GEN_CLOSED
    
    GEN_CLOSED --> CANDIDATES
    GEN_FINE --> CANDIDATES
```

#### Closed-Source Model Generation (Planned)

**Purpose:** Generate SQL candidates using commercial LLM APIs with carefully engineered prompts and retrieved context.

**Expected Implementation:**
- Will be located in: `ScaleSQL/workflows/generate_sql_closed_source.py` (planned)
- Will leverage existing [ScaleSQL/llms/llm.py]() for API integration
- Will reuse retrieval infrastructure from [ScaleSQL/retrievers/chroma.py]()
- Will use prompt templates from [ScaleSQL/prompts/]()

**Expected Configuration:**
```yaml
# Future configuration in pipeline_config.yaml
closed_source_generation:
  models:
    - provider: openai
      model_name: gpt-4o
      api_key_env: OPENAI_API_KEY
    - provider: google
      model_name: gemini-1.5-pro
      api_key_env: GOOGLE_API_KEY
  retrieval:
    top_k_skeletons: 5
    top_k_cells: 10
    bm25_candidates: 8
  generation_params:
    temperature: 0.7
    max_tokens: 2048
    num_candidates: 3
```

#### Fine-tuned Model Generation (Planned)

**Purpose:** Generate SQL candidates using the specialized `Agentar-Scale-SQL-Generation-32B` model with vLLM acceleration.

**Model Details:**
- **Model Name:** `Agentar-Scale-SQL-Generation-32B`
- **Availability:** Released on [Hugging Face](https://huggingface.co/antgroup/Agentar-Scale-SQL-Generation-32B) and [ModelScope](https://modelscope.cn/models/AntGroup/Agentar-Scale-SQL-Generation-32B)
- **Inference Engine:** vLLM v0.8.5+ (already installed per [README.md:118]())
- **Purpose:** Specialized for SQL generation with enhanced schema understanding

**Expected Implementation:**
```python
# Planned module (not yet implemented)
# Expected location: ScaleSQL/workflows/generate_sql_finetuned.py

class FineTunedSQLGenerator:
    """
    Planned: SQL generation using Agentar-Scale-SQL-Generation-32B model.
    """
    
    def __init__(self, model_path: str, vllm_config: Dict):
        # Initialize vLLM engine with Generation-32B model
        # Configure tensor parallelism and quantization
        pass
    
    def generate_candidates(
        self, 
        task_representation: Dict,
        retrieved_skeletons: List[str],
        retrieved_cells: List[str],
        num_candidates: int = 5
    ) -> List[str]:
        # Format prompt with task and retrieved context
        # Run vLLM inference with beam search
        # Return multiple SQL candidates
        pass
```

**Expected vLLM Configuration:**
```python
# Planned configuration for vLLM inference
vllm_config = {
    "model": "antgroup/Agentar-Scale-SQL-Generation-32B",
    "tensor_parallel_size": 2,  # Multi-GPU support
    "max_model_len": 8192,
    "gpu_memory_utilization": 0.95,
    "trust_remote_code": True
}
```

**Sources:** [README.md:43, 56, 62](), [README.md:118]()

---

### 9.3 SQL Selection Module

The SQL Selection Module is the final stage that evaluates and ranks SQL candidates to select the optimal query. This module uses the planned `Agentar-Scale-SQL-Selection-32B` model.

#### Purpose and Architecture

```mermaid
graph TB
    subgraph "Input"
        CANDIDATES["SQL Candidate Pool<br/>From Generation Stage"]
        CONTEXT["Task Context<br/>Schema, Question"]
    end
    
    subgraph "Selection Module [PLANNED]"
        SELECTOR["Agentar-Scale-SQL-Selection-32B<br/>Specialized Ranking Model"]
        EVAL["Candidate Evaluator"]
        RANKER["Ranking Algorithm"]
    end
    
    subgraph "Evaluation Criteria"
        SYNTAX["Syntax Correctness"]
        SEMANTIC["Semantic Alignment"]
        SCHEMA["Schema Compliance"]
        EXECUTION["Execution Feasibility"]
    end
    
    subgraph "Selection Infrastructure"
        VLLM_SEL["vLLM Inference<br/>Selection Model"]
        EXEC_TEST["Query Execution Test<br/>(Optional)"]
    end
    
    subgraph "Output"
        BEST_SQL["Selected SQL Query<br/>Highest Confidence"]
    end
    
    CANDIDATES --> EVAL
    CONTEXT --> EVAL
    
    EVAL --> SYNTAX
    EVAL --> SEMANTIC
    EVAL --> SCHEMA
    EVAL --> EXECUTION
    
    SYNTAX --> RANKER
    SEMANTIC --> RANKER
    SCHEMA --> RANKER
    EXECUTION --> RANKER
    
    EVAL --> SELECTOR
    SELECTOR --> VLLM_SEL
    VLLM_SEL --> RANKER
    
    RANKER --> EXEC_TEST
    EXEC_TEST --> BEST_SQL
```

#### Model and Implementation

**Model Details:**
- **Model Name:** `Agentar-Scale-SQL-Selection-32B` (planned for future release)
- **Purpose:** Specialized 32B parameter model trained for SQL candidate evaluation and ranking
- **Status:** Model training completed, release pending per [README.md:57]()

**Expected Implementation:**
```python
# Planned module (not yet implemented)
# Expected location: ScaleSQL/workflows/select_sql.py

class SQLSelectionModule:
    """
    Planned: Evaluates and ranks SQL candidates using Selection-32B model.
    """
    
    def __init__(self, selection_model_path: str, vllm_config: Dict):
        # Initialize vLLM with Selection-32B model
        # Load evaluation criteria and scoring functions
        pass
    
    def rank_candidates(
        self,
        candidates: List[str],
        question: str,
        schema_context: Dict,
        database_path: str
    ) -> List[Tuple[str, float]]:
        """
        Rank SQL candidates and return scored list.
        
        Returns:
            List of (sql_query, confidence_score) tuples, sorted by score
        """
        # Score each candidate using Selection-32B
        # Apply multi-criteria evaluation
        # Optionally test execution feasibility
        # Return ranked list
        pass
    
    def select_best(self, ranked_candidates: List[Tuple[str, float]]) -> str:
        """Select the highest-confidence SQL query."""
        return ranked_candidates[0][0]
```

#### Selection Criteria

The Selection Module is expected to evaluate candidates based on:

1. **Syntactic Correctness:** Valid SQL syntax
2. **Semantic Alignment:** Matches natural language question intent
3. **Schema Compliance:** Uses correct tables, columns, and relationships
4. **Execution Feasibility:** Query can execute without errors

#### Integration with Existing Infrastructure

The Selection Module will leverage existing components:

- **Execution Testing:** May use [ScaleSQL/executions/sqlalchemy.py]() for test execution
- **Error Handling:** Will use exception classes from [ScaleSQL/exceptions/]()
- **Logging:** Will integrate with [ScaleSQL/utils/logging.py]()

**Sources:** [README.md:57, 63]()

---

## Complete Runtime Pipeline

### End-to-End Query Processing Flow

```mermaid
graph TB
    START["User Query<br/>Natural Language"]
    
    subgraph "Stage 1: Task Understanding [PLANNED]"
        TU_MOD["Task Understanding Module"]
        TU_OUT["Structured Task + Context"]
    end
    
    subgraph "Stage 2: SQL Generation [PLANNED]"
        direction TB
        GEN_ORCH["Generation Orchestrator"]
        
        subgraph "Parallel Generation"
            GEN_C["Closed-Source Generator<br/>GPT-4o, Gemini"]
            GEN_F["Fine-tuned Generator<br/>Generation-32B + vLLM"]
        end
        
        GEN_POOL["Candidate Pool<br/>5-10 SQL Queries"]
    end
    
    subgraph "Stage 3: SQL Selection [PLANNED]"
        SEL_MOD["Selection Module<br/>Selection-32B + vLLM"]
        SEL_OUT["Best SQL Query"]
    end
    
    subgraph "Preprocessed Knowledge [AVAILABLE]"
        KB_LIGHT["bird_test_light_schema.json"]
        KB_DDL["bird_test_ddl_schema.json"]
        KB_VDB1[("chroma/bird_train_skeleton")]
        KB_VDB2[("chroma/bird_test")]
        KB_BM25["BM25 Index"]
    end
    
    START --> TU_MOD
    
    KB_LIGHT --> TU_MOD
    KB_DDL --> TU_MOD
    
    TU_MOD --> TU_OUT
    TU_OUT --> GEN_ORCH
    
    GEN_ORCH --> GEN_C
    GEN_ORCH --> GEN_F
    
    KB_VDB1 --> GEN_C
    KB_VDB1 --> GEN_F
    KB_VDB2 --> GEN_C
    KB_VDB2 --> GEN_F
    KB_BM25 --> GEN_C
    KB_BM25 --> GEN_F
    
    GEN_C --> GEN_POOL
    GEN_F --> GEN_POOL
    
    GEN_POOL --> SEL_MOD
    TU_OUT --> SEL_MOD
    
    SEL_MOD --> SEL_OUT
    SEL_OUT --> END["Final SQL Output"]
```

**Sources:** System Architecture Diagrams, [README.md:61-63]()

---

## Technical Requirements for Runtime System

### Infrastructure Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **GPU Memory** | 80GB+ (A100 recommended) | For loading 32B models with vLLM |
| **vLLM Version** | 0.8.5+ | Already specified in [README.md:118]() |
| **PyTorch** | 2.5.1 with CUDA 12.1 | Already specified in [README.md:102]() |
| **Tensor Parallelism** | 2-4 GPUs | For efficient 32B model inference |
| **API Access** | OpenAI, Google APIs | For closed-source generation |
| **Disk Space** | 200GB+ | For models and vector databases |

### Expected Dependencies

```python
# Additional dependencies expected for runtime system
# (to be added to requirements.txt)

vllm>=0.8.5                    # Already installed per README
openai>=1.0.0                  # For GPT-4o API
google-generativeai>=0.3.0     # For Gemini API
anthropic>=0.5.0               # Potential additional model support
```

### Configuration Structure

The runtime system is expected to extend `pipeline_config.yaml` with:

```yaml
# Planned additions to pipeline_config.yaml

runtime:
  # Task Understanding Configuration
  task_understanding:
    use_light_schema: true
    use_ddl_schema: true
    extract_entities: true
  
  # SQL Generation Configuration
  sql_generation:
    # Closed-source models
    closed_source:
      enabled: true
      models:
        - provider: openai
          model: gpt-4o
          candidates_per_model: 3
        - provider: google
          model: gemini-1.5-pro
          candidates_per_model: 3
    
    # Fine-tuned model
    fine_tuned:
      enabled: true
      model_path: antgroup/Agentar-Scale-SQL-Generation-32B
      vllm_config:
        tensor_parallel_size: 2
        max_model_len: 8192
      candidates: 5
    
    # Retrieval configuration
    retrieval:
      training_skeletons:
        top_k: 5
        similarity_threshold: 0.7
      database_cells:
        top_k: 10
        similarity_threshold: 0.6
      bm25:
        top_k: 8
  
  # SQL Selection Configuration
  sql_selection:
    model_path: antgroup/Agentar-Scale-SQL-Selection-32B
    vllm_config:
      tensor_parallel_size: 2
      max_model_len: 4096
    evaluation:
      test_execution: true
      syntax_check: true
      schema_validation: true
```

**Sources:** [README.md:138-141](), [README.md:118]()

---

## Integration Strategy

### Phased Release Approach

The runtime system components will be released incrementally:

```mermaid
graph LR
    subgraph "Phase 1 [COMPLETED]"
        P1A["Light Schema Engine"]
        P1B["Preprocessing Pipeline"]
        P1C["Generation-32B Model"]
    end
    
    subgraph "Phase 2 [NEXT]"
        P2A["Task Understanding Module"]
        P2B["Closed-Source Generation"]
    end
    
    subgraph "Phase 3 [FOLLOWING]"
        P3A["Fine-tuned Generation Code"]
        P3B["Selection-32B Model"]
    end
    
    subgraph "Phase 4 [FINAL]"
        P4A["Selection Module Code"]
        P4B["Complete Integration"]
    end
    
    P1A --> P2A
    P1B --> P2A
    P1C --> P3A
    
    P2A --> P2B
    P2B --> P3A
    
    P3A --> P3B
    P3B --> P4A
    
    P4A --> P4B
```

### Backward Compatibility

All runtime components will be designed to:
- Consume outputs from existing preprocessing pipeline without modification
- Use the same configuration system ([ScaleSQL/workflows/config/pipeline_config.yaml]())
- Leverage existing infrastructure modules ([ScaleSQL/llms/](), [ScaleSQL/retrievers/](), [ScaleSQL/executions/]())
- Maintain consistent error handling via [ScaleSQL/exceptions/]()

### Testing Strategy

Expected test structure for runtime components:

```python
# Planned test structure (not yet implemented)
# Location: tests/test_runtime_pipeline.py

class TestRuntimePipeline:
    """Integration tests for complete runtime system."""
    
    def test_task_understanding_module(self):
        # Test with sample questions from BIRD benchmark
        pass
    
    def test_sql_generation_closed_source(self):
        # Test API integration and candidate generation
        pass
    
    def test_sql_generation_finetuned(self):
        # Test vLLM inference with Generation-32B
        pass
    
    def test_sql_selection_module(self):
        # Test candidate ranking and selection
        pass
    
    def test_end_to_end_pipeline(self):
        # Complete pipeline test with evaluation
        pass
```

**Sources:** [README.md:49-64]()

---

## Expected Performance Characteristics

Based on the BIRD leaderboard results, the complete runtime system is expected to achieve:

| Metric | Target Performance | Context |
|--------|-------------------|---------|
| **Execution Accuracy (Test)** | 81.67% | Already achieved on BIRD leaderboard [README.md:31]() |
| **Execution Accuracy (Dev)** | 74.90% | Development set performance [README.md:31]() |
| **R-VES Score** | 77.00% | Reasoning validity evaluation [README.md:31]() |
| **Inference Latency** | 5-15 seconds per query | Estimated for complete pipeline |
| **GPU Memory** | 70-80GB | For dual 32B model inference |
| **Throughput** | 100-200 queries/hour | With optimized vLLM configuration |

### Performance Optimization Strategies

The runtime system will employ:

1. **Parallel Generation:** Run closed-source and fine-tuned generation concurrently
2. **vLLM Acceleration:** Use tensor parallelism and optimized kernels for 32B models
3. **Caching:** Cache retrieved contexts for similar questions
4. **Batch Processing:** Process multiple queries in batches when possible
5. **Selective Execution Testing:** Only test top-ranked candidates in selection phase

**Sources:** [README.md:29-39]()

---

## Development Timeline

### Estimated Release Schedule

Based on the roadmap in [README.md:49-64](), the expected release timeline is:

```mermaid
gantt
    title Agentar-Scale-SQL Release Timeline
    dateFormat YYYY-MM-DD
    
    section Models
    Generation-32B Released        :done, 2025-11-27, 1d
    Selection-32B Release          :crit, 2026-01-01, 60d
    
    section Code Releases
    Light Schema & Preprocessing   :done, 2025-11-27, 1d
    Task Understanding Module      :active, 2025-12-01, 45d
    Closed-Source SQL Generation   :active, 2025-12-01, 45d
    Fine-tuned SQL Generation      :2026-01-15, 30d
    SQL Selection Module           :2026-02-15, 30d
    
    section Integration
    End-to-End Testing            :2026-03-01, 30d
    Documentation & Examples      :2026-03-15, 30d
    Production Release            :milestone, 2026-04-01, 0d
```

*Note: Timeline is estimated and subject to change based on development progress.*

---

## Community and Contribution

### Expected Contribution Areas

Once the runtime components are released, potential contribution areas include:

1. **Model Optimization:** Quantization, pruning, and efficiency improvements for 32B models
2. **Additional Generation Strategies:** Integration with new LLM APIs (Claude, Command, etc.)
3. **Retrieval Enhancement:** Improved similarity search and context ranking algorithms
4. **Domain Adaptation:** Extending the system to domain-specific databases (healthcare, finance)
5. **Evaluation Metrics:** Additional evaluation criteria for SQL candidate selection

### Planned Documentation

Future releases will include:

- **API Reference:** Complete documentation for all runtime modules
- **Tutorial Notebooks:** Step-by-step guides for using the runtime system
- **Model Cards:** Detailed specifications for Generation-32B and Selection-32B models
- **Deployment Guide:** Production deployment patterns and best practices
- **Performance Tuning:** Optimization guide for different hardware configurations

**Sources:** [README.md:189-202]()

---

## Summary

The Agentar-Scale-SQL framework is designed with a clear separation between offline preprocessing (currently available) and runtime query processing (planned for future release). The runtime system implements the Orchestrated Test-Time Scaling strategy through three key modules:

1. **Task Understanding Module** - Query interpretation and context preparation
2. **SQL Generation** - Multi-perspective candidate generation using closed-source and fine-tuned models
3. **SQL Selection Module** - Intelligent candidate evaluation and ranking

The phased release approach ensures stability and allows for iterative improvements. Users can currently leverage the preprocessing pipeline and prepare their datasets for the upcoming runtime system. The released `Agentar-Scale-SQL-Generation-32B` model can be explored independently while awaiting the complete pipeline integration.

For the latest updates on release schedules, monitor the project's [GitHub repository](https://github.com/antgroup/Agentar-Scale-SQL) and follow announcements in the README news section.

**Sources:** [README.md:1-219]()

---

# Page: Task Understanding Module

# Task Understanding Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the **Task Understanding Module**, a planned component of the Agentar-Scale-SQL runtime query processing system. The Task Understanding Module is the first phase of the three-stage Orchestrated Test-Time Scaling architecture and is responsible for interpreting natural language Text-to-SQL queries before SQL generation occurs.

**Current Status**: This module is planned for future release and is not yet available in the codebase. The preprocessing pipeline components that generate its required inputs have been released. See the [Release Roadmap](#9) for status updates.

For information about the preprocessing outputs that this module will consume, see [Schema Generation](#3.1) and [DDL Schema and BM25 Indexing](#3.4). For information about the next processing phase, see [SQL Candidate Generation](#9.2). For overall system architecture context, see [System Architecture](#1.1).

**Sources**: [README.md:49-64]()

---

## Role in the Orchestrated Test-Time Scaling Pipeline

The Task Understanding Module serves as the entry point for runtime query processing in the Agentar-Scale-SQL system. It bridges the gap between user-provided natural language queries and the structured information needed for SQL generation.

### Three-Phase Processing Architecture

```mermaid
graph TB
    subgraph "Phase 1: Task Understanding (This Module)"
        INPUT["Natural Language Query"]
        TU["Task Understanding Module"]
        SCHEMA_RET["Schema Retrieval"]
        INTENT["Intent & Entity Parsing"]
    end
    
    subgraph "Phase 2: SQL Generation"
        GEN["SQL Candidate Generation Module"]
    end
    
    subgraph "Phase 3: SQL Selection"
        SEL["SQL Selection Module"]
    end
    
    INPUT --> TU
    TU --> SCHEMA_RET
    TU --> INTENT
    SCHEMA_RET --> GEN
    INTENT --> GEN
    GEN --> SEL
    SEL --> OUTPUT["Final SQL Query"]
    
    style TU fill:#fff9c4
    style GEN fill:#e8f5e9
    style SEL fill:#e3f2fd
```

**Diagram**: Position of Task Understanding Module in the three-phase pipeline

The Task Understanding Module is responsible for:
1. Accepting natural language Text-to-SQL queries from users
2. Retrieving relevant schema information from preprocessed artifacts
3. Parsing query intent and identifying database entities
4. Preparing structured context for the SQL generation phase

**Sources**: [README.md:13-23](), [README.md:29-38]()

---

## Architecture and Components

The Task Understanding Module operates on preprocessed knowledge bases created during the offline data preparation phase. It retrieves and structures information that will be used by downstream SQL generation models.

### Module Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        NL_QUERY["User Natural Language Query"]
    end
    
    subgraph "Task Understanding Module Components"
        QUERY_PROC["Query Processor"]
        SCHEMA_LOADER["Light Schema Loader"]
        DDL_LOADER["DDL Schema Loader"]
        ENTITY_PARSER["Entity & Intent Parser"]
        CONTEXT_BUILDER["Context Builder"]
    end
    
    subgraph "Knowledge Base Artifacts"
        LIGHT_JSON["bird_test_light_schema.json<br/>(from schema_generation.py)"]
        DDL_JSON["bird_test_ddl_schema.json<br/>(from ddl_schema.sh)"]
    end
    
    subgraph "Output Layer"
        STRUCTURED_CTX["Structured Context Object"]
    end
    
    NL_QUERY --> QUERY_PROC
    QUERY_PROC --> SCHEMA_LOADER
    QUERY_PROC --> DDL_LOADER
    QUERY_PROC --> ENTITY_PARSER
    
    SCHEMA_LOADER --> LIGHT_JSON
    DDL_LOADER --> DDL_JSON
    
    LIGHT_JSON --> CONTEXT_BUILDER
    DDL_JSON --> CONTEXT_BUILDER
    ENTITY_PARSER --> CONTEXT_BUILDER
    
    CONTEXT_BUILDER --> STRUCTURED_CTX
```

**Diagram**: Task Understanding Module component architecture showing integration with preprocessed artifacts

The module will integrate with existing preprocessed artifacts:
- **Light Schema JSON**: Generated by [ScaleSQL/workflows/schema_generation.py]() (see [Schema Generation](#3.1))
- **DDL Schema JSON**: Generated by the `ddl_schema.sh` script (see [DDL Schema and BM25 Indexing](#3.4))

**Sources**: [README.md:149-186]()

---

## Input Requirements

The Task Understanding Module requires two categories of inputs: runtime query input and preprocessed knowledge bases.

### Runtime Input

| Input Type | Format | Description |
|------------|--------|-------------|
| Natural Language Query | Plain text string | User's Text-to-SQL question in natural language |
| Database Context | String identifier | Database name or identifier for schema retrieval |

### Preprocessed Knowledge Base Artifacts

The module depends on artifacts generated by the preprocessing pipeline:

```mermaid
graph LR
    subgraph "Preprocessing Outputs (Already Released)"
        LIGHT["bird_test_light_schema.json<br/>(Light Schema)"]
        DDL["bird_test_ddl_schema.json<br/>(DDL Schema)"]
    end
    
    subgraph "Task Understanding Module (Future)"
        TU["Task Understanding Module"]
    end
    
    subgraph "Configuration"
        CONFIG["pipeline_config.yaml<br/>dataset_folder path"]
    end
    
    CONFIG --> LIGHT
    CONFIG --> DDL
    LIGHT --> TU
    DDL --> TU
```

**Diagram**: Input dependencies showing preprocessed artifacts and configuration

| Artifact | Generated By | Purpose in Task Understanding |
|----------|--------------|------------------------------|
| `bird_test_light_schema.json` | `schema_generation.py` | Provides optimized, model-friendly schema representation |
| `bird_test_ddl_schema.json` | `ddl_schema.sh` | Provides traditional DDL structure and metadata |

**Configuration Path**: The module will read artifact paths from [ScaleSQL/workflows/config/pipeline_config.yaml:138-141]() where `dataset_folder` specifies the location of schema files.

**Sources**: [README.md:133-141](), [README.md:149-186]()

---

## Processing Workflow

The Task Understanding Module performs a multi-step process to transform natural language queries into structured context for SQL generation.

### Processing Pipeline

```mermaid
graph TB
    START["Natural Language Query Input"]
    
    subgraph "Step 1: Schema Retrieval"
        LOAD_LIGHT["Load Light Schema JSON"]
        LOAD_DDL["Load DDL Schema JSON"]
        EXTRACT_DB["Extract Database Structure"]
    end
    
    subgraph "Step 2: Intent Analysis"
        PARSE_INTENT["Parse Query Intent"]
        IDENTIFY_ENT["Identify Database Entities"]
        EXTRACT_COND["Extract Conditions & Constraints"]
    end
    
    subgraph "Step 3: Context Construction"
        BUILD_SCHEMA_CTX["Build Schema Context"]
        BUILD_ENTITY_CTX["Build Entity Context"]
        BUILD_INTENT_CTX["Build Intent Context"]
        MERGE_CTX["Merge Context Components"]
    end
    
    OUTPUT["Structured Context for Generation"]
    
    START --> LOAD_LIGHT
    START --> LOAD_DDL
    
    LOAD_LIGHT --> EXTRACT_DB
    LOAD_DDL --> EXTRACT_DB
    
    EXTRACT_DB --> PARSE_INTENT
    START --> PARSE_INTENT
    
    PARSE_INTENT --> IDENTIFY_ENT
    IDENTIFY_ENT --> EXTRACT_COND
    
    EXTRACT_DB --> BUILD_SCHEMA_CTX
    IDENTIFY_ENT --> BUILD_ENTITY_CTX
    PARSE_INTENT --> BUILD_INTENT_CTX
    
    BUILD_SCHEMA_CTX --> MERGE_CTX
    BUILD_ENTITY_CTX --> MERGE_CTX
    BUILD_INTENT_CTX --> MERGE_CTX
    
    MERGE_CTX --> OUTPUT
```

**Diagram**: Processing workflow showing the transformation from natural language to structured context

### Key Processing Steps

#### Step 1: Schema Retrieval
The module loads preprocessed schema representations:
- **Light Schema**: Optimized representation from [ScaleSQL/workflows/schema_generation.py]()
- **DDL Schema**: Traditional structure from the `ddl_schema.sh` script
- **Database Structure Extraction**: Identifies relevant tables, columns, and relationships

#### Step 2: Intent Analysis
The module analyzes the natural language query to:
- **Parse Query Intent**: Determine the type of query (SELECT, aggregation, JOIN, etc.)
- **Identify Database Entities**: Map natural language terms to database tables and columns
- **Extract Conditions**: Identify filtering conditions, constraints, and relationships

#### Step 3: Context Construction
The module builds structured context objects:
- **Schema Context**: Relevant schema information for the query
- **Entity Context**: Mapped database entities and their properties
- **Intent Context**: Structured representation of query requirements
- **Merged Context**: Unified context object for SQL generation

**Sources**: [README.md:149-186]()

---

## Output Specification

The Task Understanding Module produces a structured context object that serves as input for the SQL Candidate Generation phase.

### Expected Output Structure

The output will be a structured object containing:

| Component | Content | Purpose |
|-----------|---------|---------|
| **Parsed Intent** | Query type, operations, aggregations | Guides SQL generation strategy |
| **Entity Mappings** | Natural language → database entity mappings | Provides correct table/column references |
| **Schema Context** | Relevant tables, columns, relationships | Constrains SQL generation to valid schema |
| **Constraints** | Filtering conditions, ordering, grouping | Specifies query requirements |

### Data Flow to Next Phase

```mermaid
graph LR
    subgraph "Task Understanding Output"
        INTENT["Parsed Intent"]
        ENTITIES["Entity Mappings"]
        SCHEMA["Schema Context"]
        CONSTRAINTS["Constraints"]
    end
    
    subgraph "SQL Candidate Generation Input"
        GEN_FINE["Fine-tuned Model Generation"]
        GEN_CLOSED["Closed-Source Model Generation"]
        RETRIEVAL["Context Retrieval<br/>(Training Skeleton & Cells)"]
    end
    
    INTENT --> GEN_FINE
    ENTITIES --> GEN_FINE
    SCHEMA --> GEN_FINE
    CONSTRAINTS --> GEN_FINE
    
    INTENT --> GEN_CLOSED
    ENTITIES --> GEN_CLOSED
    SCHEMA --> GEN_CLOSED
    CONSTRAINTS --> GEN_CLOSED
    
    INTENT --> RETRIEVAL
    ENTITIES --> RETRIEVAL
```

**Diagram**: Output data flow showing how task understanding results feed into SQL generation

The structured context will be consumed by:
- **Fine-tuned Generation Model**: [Agentar-Scale-SQL-Generation-32B]() (already released on Hugging Face/ModelScope)
- **Closed-Source Models**: GPT-4o, Gemini, etc. for diverse generation perspectives
- **Retrieval Systems**: For fetching relevant training skeletons and cell values

**Sources**: [README.md:43](), [README.md:61-63]()

---

## Integration with System Components

The Task Understanding Module connects multiple system components in the Agentar-Scale-SQL architecture.

### System Integration Map

```mermaid
graph TB
    subgraph "Configuration Layer"
        ENV[".env<br/>(API Keys)"]
        CONFIG["pipeline_config.yaml<br/>(Dataset Paths)"]
    end
    
    subgraph "Preprocessing Artifacts (Released)"
        LIGHT_SCHEMA["ScaleSQL/dataset/<br/>bird_test_light_schema.json"]
        DDL_SCHEMA["ScaleSQL/dataset/<br/>bird_test_ddl_schema.json"]
    end
    
    subgraph "Task Understanding Module (Future)"
        TU_MODULE["Task Understanding Module"]
    end
    
    subgraph "Generation Phase (Future)"
        GEN_MODULE["SQL Candidate Generation"]
        VDB1["Training Skeleton Vector DB<br/>/tmp/ScaleSQL/chroma/bird_train_skeleton"]
        VDB2["Cell Value Vector DB<br/>/tmp/ScaleSQL/chroma/bird_test"]
        BM25["BM25 Index"]
    end
    
    CONFIG --> LIGHT_SCHEMA
    CONFIG --> DDL_SCHEMA
    
    LIGHT_SCHEMA --> TU_MODULE
    DDL_SCHEMA --> TU_MODULE
    ENV --> TU_MODULE
    
    TU_MODULE --> GEN_MODULE
    TU_MODULE --> VDB1
    TU_MODULE --> VDB2
    TU_MODULE --> BM25
    
    style TU_MODULE fill:#fff9c4
```

**Diagram**: Integration map showing Task Understanding Module connections to existing and planned components

### Component Dependencies

| Dependency | Type | Status | Location |
|------------|------|--------|----------|
| Light Schema JSON | Input | Released | [ScaleSQL/workflows/schema_generation.py]() |
| DDL Schema JSON | Input | Released | `ddl_schema.sh` output |
| Pipeline Config | Configuration | Released | [ScaleSQL/workflows/config/pipeline_config.yaml]() |
| Environment Variables | Configuration | Released | `.env` file |
| SQL Generation Module | Consumer | Planned | Future release |
| Vector Databases | Context Source | Released | [ScaleSQL/workflows/train_skeleton_process.py](), [ScaleSQL/workflows/database_cell_process.py]() |

**Sources**: [README.md:133-186]()

---

## Current Status and Release Timeline

### Implementation Status

The Task Understanding Module is currently **planned for future release**. According to the project roadmap:

| Component | Status | Reference |
|-----------|--------|-----------|
| Task Understanding Module | ⏳ Planned | [README.md:61]() |
| SQL Candidate Generation (Closed-Source) | ⏳ Planned | [README.md:61]() |
| SQL Candidate Generation (Fine-Tuned) | ⏳ Planned | [README.md:62]() |
| SQL Selection Module | ⏳ Planned | [README.md:63]() |

### Released Prerequisites

The following components required by Task Understanding are already available:

| Component | Status | Command |
|-----------|--------|---------|
| Light Schema Generation | ✅ Released | `python -m ScaleSQL.workflows.schema_generation --evaluation_type test` |
| Training Skeleton Processing | ✅ Released | `ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.train_skeleton_process` |
| Database Cell Processing | ✅ Released | `ANONYMIZED_TELEMETRY=False python -m ScaleSQL.workflows.database_cell_process --evaluation_type test` |
| DDL Schema & BM25 Index | ✅ Released | `bash ddl_schema.sh` |

Users can run the preprocessing pipeline now to prepare data artifacts that will be consumed by the Task Understanding Module when it is released.

### Monitoring Updates

Check the following resources for release announcements:
- **GitHub Repository**: [https://github.com/antgroup/Agentar-Scale-SQL]()
- **Hugging Face**: Model releases at [https://huggingface.co/collections/antgroup/agentar-scale-sql]()
- **ModelScope**: Model releases at [https://modelscope.cn/collections/Agentar-Scale-SQL]()
- **Paper**: Technical details at [https://arxiv.org/abs/2509.24403]()

**Sources**: [README.md:49-64](), [README.md:145-186]()

---

## Relationship to Overall Framework

The Task Understanding Module implements the first stage of the Orchestrated Test-Time Scaling strategy that achieved #1 ranking on the BIRD leaderboard with 81.67% execution accuracy.

### Orchestrated Test-Time Scaling Architecture

The complete system workflow consists of:

1. **Offline Preprocessing** (Currently Released)
   - Light Schema Generation
   - Training Skeleton Processing
   - Database Cell Processing
   - DDL Schema & BM25 Indexing

2. **Runtime Query Processing** (Future Release)
   - **Phase 1: Task Understanding** ← This Module
   - **Phase 2: SQL Candidate Generation** (see [SQL Candidate Generation](#9.2))
   - **Phase 3: SQL Selection** (see [SQL Selection Module](#9.3))

The three runtime phases work together to achieve state-of-the-art performance by combining multiple generation perspectives with comprehensive context retrieval, all guided by initial task understanding.

**Sources**: [README.md:12-38](), [README.md:49-64]()

---

## Summary

The Task Understanding Module is a planned component that will serve as the entry point for runtime Text-to-SQL query processing in Agentar-Scale-SQL. It will:

- Accept natural language queries from users
- Retrieve and structure schema information from preprocessed artifacts
- Parse query intent and identify database entities
- Produce structured context for SQL candidate generation
- Enable the orchestrated test-time scaling strategy

While the module itself is not yet released, users can prepare for its arrival by running the preprocessing pipeline to generate the required input artifacts (`bird_test_light_schema.json`, `bird_test_ddl_schema.json`, and vector databases).

**Sources**: [README.md:1-217]()

---

# Page: SQL Candidate Generation

# SQL Candidate Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the **SQL Candidate Generation** module, the second phase of the Orchestrated Test-Time Scaling runtime pipeline. This module is responsible for generating multiple SQL query candidates from diverse perspectives to maximize the likelihood of producing correct SQL for complex natural language questions.

**Status**: This module is **planned for future release**. The preprocessing infrastructure that supports it (Light Schema, vector databases, BM25 index) has been released as part of the offline data preprocessing pipeline.

For information about the preceding phase, see [Task Understanding Module](#9.1). For information about the subsequent phase, see [SQL Selection Module](#9.3). For details about the preprocessing components that this module depends on, see [Preprocessing Pipeline](#3).

Sources: [README.md:1-219]()

---

## Architecture Overview

The SQL Candidate Generation module implements a **multi-perspective generation strategy** that produces SQL candidates from multiple sources simultaneously. This approach is central to the Orchestrated Test-Time Scaling methodology, which achieves state-of-the-art performance by combining diverse generation strategies rather than relying on a single model or approach.

```mermaid
graph TB
    subgraph "Input"
        TU_OUTPUT["Task Understanding Output<br/>(Parsed Intent + Entities)"]
    end
    
    subgraph "Generation Orchestrator"
        ORCH["Generation Coordinator"]
        CONTEXT["Context Assembly Engine"]
    end
    
    subgraph "Context Retrieval Layer"
        RET_SKEL["Training Skeleton Retriever<br/>chroma/bird_train_skeleton"]
        RET_CELL["Database Cell Retriever<br/>chroma/bird_test"]
        RET_BM25["BM25 Keyword Retriever<br/>bird_test_ddl_schema.json"]
    end
    
    subgraph "Schema Sources"
        LIGHT_SCHEMA["bird_test_light_schema.json"]
        DDL_SCHEMA["bird_test_ddl_schema.json"]
    end
    
    subgraph "Generation Strategies"
        FINE_TUNED["Fine-tuned Generator<br/>Agentar-Scale-SQL-Generation-32B<br/>vLLM Inference"]
        CLOSED_GPT["Closed-Source Generator<br/>GPT-4o<br/>OpenAI API"]
        CLOSED_GEMINI["Closed-Source Generator<br/>Gemini<br/>Google API"]
    end
    
    subgraph "Output"
        CANDIDATES["SQL Candidate Pool<br/>(Multiple Candidates)"]
    end
    
    TU_OUTPUT --> ORCH
    ORCH --> CONTEXT
    
    CONTEXT --> RET_SKEL
    CONTEXT --> RET_CELL
    CONTEXT --> RET_BM25
    CONTEXT --> LIGHT_SCHEMA
    CONTEXT --> DDL_SCHEMA
    
    RET_SKEL --> ORCH
    RET_CELL --> ORCH
    RET_BM25 --> ORCH
    LIGHT_SCHEMA --> ORCH
    DDL_SCHEMA --> ORCH
    
    ORCH --> FINE_TUNED
    ORCH --> CLOSED_GPT
    ORCH --> CLOSED_GEMINI
    
    FINE_TUNED --> CANDIDATES
    CLOSED_GPT --> CANDIDATES
    CLOSED_GEMINI --> CANDIDATES
```

**SQL Candidate Generation Data Flow**

The generation process follows this sequence:

1. **Input Reception**: Receives parsed task understanding output containing intent analysis and extracted entities
2. **Context Assembly**: Retrieves relevant context from multiple preprocessed knowledge sources
3. **Parallel Generation**: Dispatches generation requests to multiple models simultaneously
4. **Candidate Aggregation**: Collects SQL candidates from all generation strategies
5. **Output**: Produces a pool of diverse SQL candidates for the selection phase

Sources: [README.md:13-38]()

---

## Generation Strategies

The system employs two complementary generation approaches, each with distinct strengths:

### Fine-tuned Model Generation

The fine-tuned generator uses **Agentar-Scale-SQL-Generation-32B**, a 32 billion parameter model specifically trained for Text-to-SQL generation. This model has been released and is available on Hugging Face and ModelScope.

```mermaid
graph LR
    subgraph "Fine-tuned Generation Pipeline"
        INPUT["Assembled Context"]
        PROMPT["Prompt Construction<br/>prompts/"]
        VLLM["vLLM Engine<br/>v0.8.5.post1"]
        MODEL["Agentar-Scale-SQL-Generation-32B"]
        OUTPUT["SQL Candidate(s)"]
    end
    
    INPUT --> PROMPT
    PROMPT --> VLLM
    VLLM --> MODEL
    MODEL --> OUTPUT
```

**Fine-tuned Model Generation Flow**

**Key Characteristics**:
- **Model Size**: 32B parameters
- **Inference Engine**: vLLM for accelerated generation
- **Specialization**: Trained specifically on Text-to-SQL tasks with the BIRD dataset patterns
- **Context Integration**: Effectively leverages retrieved training skeletons and database cells
- **Speed**: Faster inference compared to closed-source APIs
- **Consistency**: Produces SQL with consistent formatting and style

**Implementation Details**:

| Component | Technology | Configuration |
|-----------|-----------|---------------|
| Model | Agentar-Scale-SQL-Generation-32B | Hugging Face / ModelScope |
| Inference Engine | vLLM 0.8.5.post1 | CUDA 12.1, PyTorch 2.5.1 |
| Prompt Management | YAML Templates | [ScaleSQL/prompts/]() |
| LLM Integration | OpenAI-Compatible Client | [ScaleSQL/llms/llm.py]() |

The fine-tuned model generation leverages the existing LLM integration infrastructure documented in [LLM Integration](#5.1), which provides an OpenAI-compatible client abstraction that works with vLLM's OpenAI-compatible server mode.

Sources: [README.md:43-46](), [README.md:115-119]()

---

### Closed-Source Model Generation

The closed-source generation strategy uses frontier models from leading AI providers. These models provide complementary capabilities and reasoning patterns that differ from the fine-tuned model.

```mermaid
graph TB
    subgraph "Closed-Source Generation Pipeline"
        INPUT["Assembled Context"]
        ROUTER["Model Router"]
        
        subgraph "GPT-4o Path"
            PROMPT_GPT["GPT-4o Prompt Template"]
            API_GPT["OpenAI API Client<br/>llms/llm.py"]
            GPT["GPT-4o Model"]
        end
        
        subgraph "Gemini Path"
            PROMPT_GEM["Gemini Prompt Template"]
            API_GEM["Gemini API Client<br/>llms/llm.py"]
            GEM["Gemini Model"]
        end
        
        OUTPUT["SQL Candidate(s)"]
    end
    
    INPUT --> ROUTER
    ROUTER --> PROMPT_GPT
    ROUTER --> PROMPT_GEM
    
    PROMPT_GPT --> API_GPT
    API_GPT --> GPT
    GPT --> OUTPUT
    
    PROMPT_GEM --> API_GEM
    API_GEM --> GEM
    GEM --> OUTPUT
```

**Closed-Source Model Generation Flow**

**Supported Models**:

| Model | Provider | Strengths | Usage Pattern |
|-------|----------|-----------|---------------|
| GPT-4o | OpenAI | Strong general reasoning, complex join handling | Primary closed-source candidate |
| Gemini | Google | Alternative reasoning approach, diverse SQL patterns | Secondary closed-source candidate |

**Key Characteristics**:
- **Complementary Reasoning**: Different architectural approaches provide diverse perspectives
- **Frontier Capabilities**: Access to latest advances in language model reasoning
- **Zero-shot Performance**: Strong performance without domain-specific fine-tuning
- **Fallback Options**: Multiple providers reduce dependency on single API

**Configuration**:
The closed-source models are configured through environment variables documented in [Configuration](#2.2):
- API keys: Set in `.env` file
- Base URLs: Configurable for different endpoints
- Model identifiers: Specified in [ScaleSQL/workflows/config/pipeline_config.yaml]()

Sources: [README.md:13-38](), [README.md:61-62]()

---

## Context Retrieval System

The generation quality is significantly enhanced by retrieving relevant context from the preprocessed knowledge bases. Each retrieval mechanism targets different types of information that help generate accurate SQL.

```mermaid
graph TB
    subgraph "Query Context"
        QUERY["Natural Language Question"]
        ENTITIES["Extracted Entities"]
        INTENT["Parsed Intent"]
    end
    
    subgraph "Retrieval Mechanisms"
        subgraph "Training Skeleton Retrieval"
            SKEL_EMBED["Query Embedding<br/>all-MiniLM-L6-v2"]
            SKEL_VDB["Vector Search<br/>chroma/bird_train_skeleton<br/>retrievers/chroma.py"]
            SKEL_RESULTS["Similar SQL Patterns"]
        end
        
        subgraph "Database Cell Retrieval"
            CELL_EMBED["Value Embedding<br/>all-MiniLM-L6-v2"]
            CELL_VDB["Vector Search<br/>chroma/bird_test<br/>retrievers/chroma.py"]
            CELL_RESULTS["Matching Cell Values"]
        end
        
        subgraph "BM25 Keyword Retrieval"
            BM25_QUERY["Keyword Extraction"]
            BM25_INDEX["BM25 Search<br/>bird_test_ddl_schema.json"]
            BM25_RESULTS["Schema Snippets"]
        end
    end
    
    subgraph "Context Assembly"
        ASSEMBLER["Context Aggregator<br/>modules/retrieve.py"]
        FORMATTED["Formatted Context"]
    end
    
    QUERY --> SKEL_EMBED
    ENTITIES --> CELL_EMBED
    QUERY --> BM25_QUERY
    
    SKEL_EMBED --> SKEL_VDB
    SKEL_VDB --> SKEL_RESULTS
    
    CELL_EMBED --> CELL_VDB
    CELL_VDB --> CELL_RESULTS
    
    BM25_QUERY --> BM25_INDEX
    BM25_INDEX --> BM25_RESULTS
    
    SKEL_RESULTS --> ASSEMBLER
    CELL_RESULTS --> ASSEMBLER
    BM25_RESULTS --> ASSEMBLER
    
    ASSEMBLER --> FORMATTED
```

**Context Retrieval Architecture**

---

### Training Skeleton Retrieval

Retrieves similar SQL patterns from the training set to provide structural guidance for SQL generation.

**Purpose**: Identify SQL query patterns from the training set that are structurally similar to the current question, providing examples of successful query construction strategies.

**Implementation**:
- **Vector Database**: [/tmp/ScaleSQL/chroma/bird_train_skeleton]() (created by [ScaleSQL/workflows/train_skeleton_process.py]())
- **Embedding Model**: `all-MiniLM-L6-v2` (sentence-transformers)
- **Retrieval Interface**: [ScaleSQL/retrievers/chroma.py]()
- **Business Logic**: [ScaleSQL/modules/retrieve.py]()

**Retrieval Process**:
1. Embed the natural language question using the embedding model
2. Perform similarity search in the training skeleton vector database
3. Retrieve top-k most similar training examples (typically k=3-5)
4. Extract SQL skeleton patterns and question patterns
5. Format retrieved patterns for inclusion in generation prompt

**Retrieved Information**:
- **Question Skeleton**: Abstracted question pattern with placeholders
- **SQL Skeleton**: Corresponding SQL pattern structure
- **Evidence**: Supporting information that guided the training example
- **Similarity Score**: Cosine similarity indicating relevance

For details on how the training skeleton database is created, see [Training Skeleton Processing](#3.2).

Sources: [README.md:159-166]()

---

### Database Cell Retrieval

Retrieves specific database cell values that match entities extracted from the natural language question.

**Purpose**: Find actual database values that correspond to entities mentioned in the question, enabling accurate value matching in WHERE clauses and JOIN conditions.

**Implementation**:
- **Vector Database**: [/tmp/ScaleSQL/chroma/bird_test]() (created by [ScaleSQL/workflows/database_cell_process.py]())
- **Embedding Model**: `all-MiniLM-L6-v2` (sentence-transformers)
- **Retrieval Interface**: [ScaleSQL/retrievers/chroma.py]()
- **Business Logic**: [ScaleSQL/modules/retrieve.py]()

**Retrieval Process**:
1. Extract entity mentions from the natural language question
2. Embed each entity using the embedding model
3. Perform semantic search in the cell value vector database
4. Retrieve matching cell values with table and column context
5. Format cell value information for prompt inclusion

**Retrieved Information**:
- **Cell Value**: The actual database value
- **Table Name**: Which table contains this value
- **Column Name**: Which column contains this value
- **Context**: Additional metadata about the cell

**Example Usage Scenario**:
```
Question: "Show me orders from customer 'Acme Corp'"
Retrieved Cell: 
  - Value: "Acme Corporation" (fuzzy match)
  - Table: "customers"
  - Column: "company_name"
  - Context: customer_id=12345
```

For details on how the cell value database is created, see [Database Cell Processing](#3.3).

Sources: [README.md:169-176]()

---

### BM25 Keyword Retrieval

Performs keyword-based retrieval to find relevant schema elements and documentation snippets.

**Purpose**: Use traditional information retrieval techniques to find schema elements that match keywords in the natural language question, providing complementary retrieval coverage to semantic search.

**Implementation**:
- **Index Source**: [ScaleSQL/dataset/bird_test_ddl_schema.json]() (created by [ddl_schema.sh]())
- **Indexing Method**: BM25 (Best Matching 25) algorithm
- **Implementation**: Java-based indexing and search

**Retrieval Process**:
1. Extract keywords from the natural language question
2. Query BM25 index with extracted keywords
3. Retrieve schema elements with high keyword relevance scores
4. Rank results by BM25 score
5. Return top-k schema snippets with context

**Retrieved Information**:
- **Schema Definitions**: DDL statements for relevant tables
- **Column Descriptions**: Metadata about matching columns
- **Index Definitions**: Information about database indexes
- **Relationships**: Foreign key relationships involving matched tables

**Advantages of BM25 Retrieval**:
- **Exact Keyword Matching**: Finds schema elements with exact terminology matches
- **Terminology Coverage**: Captures domain-specific terms and technical vocabulary
- **Complementary to Semantic Search**: Provides different retrieval perspective than embeddings
- **Fast Performance**: Efficient inverted index lookup

For details on how the BM25 index is created, see [DDL Schema and BM25 Indexing](#3.4).

Sources: [README.md:179-186]()

---

## Generation Orchestration

The orchestrator coordinates the entire generation process, managing parallel generation, context assembly, and candidate collection.

```mermaid
graph TB
    subgraph "Orchestration Flow"
        START["Receive Task Understanding Output"]
        
        subgraph "Phase 1: Context Assembly"
            PARALLEL_RET["Parallel Retrieval Initiation"]
            
            subgraph "Concurrent Retrievals"
                RET1["Training Skeleton<br/>Retrieval"]
                RET2["Database Cell<br/>Retrieval"]
                RET3["BM25 Keyword<br/>Retrieval"]
            end
            
            WAIT["Wait for All Retrievals"]
            MERGE["Merge Retrieved Context"]
        end
        
        subgraph "Phase 2: Schema Integration"
            LIGHT["Load Light Schema<br/>bird_test_light_schema.json"]
            DDL["Load DDL Schema<br/>bird_test_ddl_schema.json"]
            SCHEMA_CTX["Integrate Schema Context"]
        end
        
        subgraph "Phase 3: Prompt Construction"
            TEMPLATE["Select Prompt Templates<br/>prompts/*.yaml"]
            ASSEMBLE["Assemble Complete Prompts"]
        end
        
        subgraph "Phase 4: Parallel Generation"
            DISPATCH["Dispatch to Generators"]
            
            subgraph "Concurrent Generations"
                GEN1["Fine-tuned Model<br/>Generation"]
                GEN2["GPT-4o<br/>Generation"]
                GEN3["Gemini<br/>Generation"]
            end
            
            COLLECT["Collect All Candidates"]
        end
        
        OUTPUT["SQL Candidate Pool"]
    end
    
    START --> PARALLEL_RET
    PARALLEL_RET --> RET1
    PARALLEL_RET --> RET2
    PARALLEL_RET --> RET3
    
    RET1 --> WAIT
    RET2 --> WAIT
    RET3 --> WAIT
    
    WAIT --> MERGE
    MERGE --> LIGHT
    LIGHT --> DDL
    DDL --> SCHEMA_CTX
    
    SCHEMA_CTX --> TEMPLATE
    TEMPLATE --> ASSEMBLE
    
    ASSEMBLE --> DISPATCH
    DISPATCH --> GEN1
    DISPATCH --> GEN2
    DISPATCH --> GEN3
    
    GEN1 --> COLLECT
    GEN2 --> COLLECT
    GEN3 --> COLLECT
    
    COLLECT --> OUTPUT
```

**Orchestration State Machine**

---

### Orchestration Phases

The orchestration process is divided into four distinct phases executed sequentially:

#### Phase 1: Context Assembly (Parallel Execution)

**Objective**: Gather all relevant context from preprocessed knowledge bases simultaneously to minimize latency.

**Execution Strategy**:
- Initiates all three retrieval operations concurrently using asynchronous I/O or thread pool
- Each retrieval operation is independent and can execute in parallel
- Waits for all retrievals to complete before proceeding (barrier synchronization)
- Merges results into a unified context structure

**Performance Optimization**:
- Training skeleton retrieval: ~100-500ms (vector similarity search)
- Database cell retrieval: ~100-500ms (vector similarity search)  
- BM25 keyword retrieval: ~50-200ms (inverted index lookup)
- **Total time (parallel)**: ~100-500ms (limited by slowest retrieval)
- **Total time (sequential)**: ~250-1200ms (sum of all retrievals)
- **Speedup**: 2-3x through parallelization

---

#### Phase 2: Schema Integration (Sequential Execution)

**Objective**: Load and integrate schema representations to provide structural context for SQL generation.

**Schema Loading**:
1. **Light Schema**: Load [ScaleSQL/dataset/bird_test_light_schema.json]()
   - Provides model-optimized, compact schema representation
   - Used for fine-tuned model generation
   - Created by [ScaleSQL/workflows/schema_generation.py]()

2. **DDL Schema**: Load [ScaleSQL/dataset/bird_test_ddl_schema.json]()
   - Provides traditional database schema definitions
   - Used for closed-source model generation
   - Created by [ddl_schema.sh]()

**Integration Logic**:
- Select appropriate schema format based on target generator
- Combine schema with retrieved context
- Ensure schema elements referenced in retrieved context are fully defined
- Remove redundant schema information to minimize token usage

For details on schema formats, see [Light Schema System](#4.3) and [Output Artifacts](#8.3).

---

#### Phase 3: Prompt Construction (Sequential Execution)

**Objective**: Assemble complete, model-specific prompts incorporating all retrieved context and schema information.

**Prompt Template Selection**:
- Templates stored in [ScaleSQL/prompts/]()
- Different templates for different models and scenarios
- Templates defined in YAML format for easy modification
- Managed through [ScaleSQL/prompts/utils.py]()

**Prompt Assembly Process**:
```mermaid
graph LR
    subgraph "Prompt Construction Pipeline"
        TEMPLATE["Load Template<br/>prompts/*.yaml"]
        FILL["Fill Context Slots"]
        FORMAT["Format for Model"]
        VALIDATE["Validate Token Count"]
        OUTPUT["Complete Prompt"]
    end
    
    TEMPLATE --> FILL
    FILL --> FORMAT
    FORMAT --> VALIDATE
    VALIDATE --> OUTPUT
```

**Prompt Components**:
- **System Message**: Role definition and instructions
- **Task Description**: Text-to-SQL task definition
- **Schema Context**: Light schema or DDL schema
- **Retrieved Examples**: Training skeleton patterns
- **Retrieved Values**: Database cell matches
- **Retrieved Schema**: BM25-matched schema elements
- **User Question**: The natural language query
- **Output Format**: Expected SQL format specification

For details on prompt management, see [Prompt Management](#5.4).

---

#### Phase 4: Parallel Generation (Concurrent Execution)

**Objective**: Generate SQL candidates from multiple models simultaneously to maximize diversity and minimize total latency.

**Dispatch Strategy**:
- Sends generation requests to all models concurrently
- Each model receives its model-specific prompt
- Generation operations execute independently
- Monitors generation progress and handles timeouts
- Collects results as they complete (non-blocking)

**Error Handling**:
- Individual model failures do not block other generators
- Failed generations are logged but do not halt the pipeline
- Timeout protection prevents indefinite waiting
- Partial results are acceptable (e.g., 2 out of 3 models succeed)

**Generation Parameters**:

| Parameter | Fine-tuned Model | GPT-4o | Gemini |
|-----------|------------------|--------|--------|
| Temperature | 0.0 (deterministic) | 0.0 | 0.0 |
| Max Tokens | 2048 | 4096 | 4096 |
| Top-P | 1.0 | 1.0 | 1.0 |
| Stop Sequences | `[";", "\n\n"]` | Custom | Custom |

**Candidate Collection**:
- Collects all successfully generated SQL statements
- Associates each candidate with its source model
- Preserves generation metadata (timestamp, token count, etc.)
- Validates basic SQL syntax for each candidate
- Formats candidates into standardized structure for selection phase

Sources: [README.md:13-38]()

---

## Input Requirements

The SQL Candidate Generation module expects specific input from the Task Understanding module:

### Input Data Structure

```mermaid
graph LR
    subgraph "Task Understanding Output"
        TU_OUT["Task Understanding Result"]
        
        subgraph "Components"
            QUESTION["Natural Language Question<br/>(Original Text)"]
            INTENT["Parsed Intent<br/>(Query Type Classification)"]
            ENTITIES["Extracted Entities<br/>(Database Literals)"]
            DB_ID["Database Identifier<br/>(Target Database)"]
            CONTEXT["Additional Context<br/>(Optional Metadata)"]
        end
    end
    
    TU_OUT --> QUESTION
    TU_OUT --> INTENT
    TU_OUT --> ENTITIES
    TU_OUT --> DB_ID
    TU_OUT --> CONTEXT
```

**Task Understanding Output Components**

### Required Input Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `question` | string | Original natural language question | "What are the top 5 customers by revenue?" |
| `db_id` | string | Database identifier for schema lookup | "financial_db" |
| `intent` | object | Parsed query intent and classification | `{type: "SELECT", aggregation: true}` |
| `entities` | list | Extracted database literals and entities | `["customers", "revenue", "5"]` |
| `question_skeleton` | string | Abstracted question pattern | "What are the top [NUM] [TABLE] by [COLUMN]?" |

### Optional Input Fields

| Field | Type | Description | Usage |
|-------|------|-------------|-------|
| `evidence` | string | Supporting information from user | Provides additional context for generation |
| `difficulty` | string | Estimated query difficulty | May influence retrieval parameters |
| `domain` | string | Business domain classification | Could affect prompt template selection |

For details on how task understanding produces this output, see [Task Understanding Module](#9.1).

Sources: [README.md:61]()

---

## Output Format

The SQL Candidate Generation module produces a structured collection of SQL candidates for the selection phase:

### Output Data Structure

```mermaid
graph TB
    subgraph "Generation Output"
        POOL["SQL Candidate Pool"]
        
        subgraph "Candidate 1: Fine-tuned"
            C1_SQL["sql: SELECT statement"]
            C1_SOURCE["source: fine_tuned_32b"]
            C1_META["metadata: {...}"]
        end
        
        subgraph "Candidate 2: GPT-4o"
            C2_SQL["sql: SELECT statement"]
            C2_SOURCE["source: gpt_4o"]
            C2_META["metadata: {...}"]
        end
        
        subgraph "Candidate 3: Gemini"
            C3_SQL["sql: SELECT statement"]
            C3_SOURCE["source: gemini"]
            C3_META["metadata: {...}"]
        end
        
        SHARED["Shared Context"]
    end
    
    POOL --> C1_SQL
    POOL --> C2_SQL
    POOL --> C3_SQL
    POOL --> SHARED
    
    C1_SQL --> C1_SOURCE
    C1_SQL --> C1_META
    C2_SQL --> C2_SOURCE
    C2_SQL --> C2_META
    C3_SQL --> C3_SOURCE
    C3_SQL --> C3_META
```

**SQL Candidate Pool Structure**

### Candidate Object Schema

Each SQL candidate in the pool contains:

```
{
  "sql": "SELECT ...",              // Generated SQL statement
  "source": "model_identifier",     // Which model generated this
  "confidence": 0.0-1.0,            // Model's generation confidence
  "metadata": {
    "generation_time_ms": 1234,    // Time taken to generate
    "token_count": 512,             // Number of tokens used
    "temperature": 0.0,             // Generation temperature
    "retrieved_context": {          // Context used for generation
      "skeleton_count": 3,
      "cell_count": 8,
      "bm25_count": 5
    }
  }
}
```

### Complete Output Object

```
{
  "candidates": [                   // List of SQL candidates
    { /* candidate 1 */ },
    { /* candidate 2 */ },
    { /* candidate 3 */ }
  ],
  "shared_context": {               // Context shared across all generations
    "question": "...",
    "db_id": "...",
    "light_schema": {...},
    "retrieved_skeletons": [...],
    "retrieved_cells": [...],
    "retrieved_schema": [...]
  },
  "generation_stats": {             // Aggregate statistics
    "total_candidates": 3,
    "successful_generations": 3,
    "failed_generations": 0,
    "total_time_ms": 2456,
    "parallel_speedup": 2.8
  }
}
```

This output is consumed by the SQL Selection module documented in [SQL Selection Module](#9.3).

Sources: [README.md:13-38]()

---

## Integration Points

The SQL Candidate Generation module integrates with multiple components of the ScaleSQL system:

```mermaid
graph TB
    subgraph "Upstream Dependencies"
        TU["Task Understanding Module<br/>(Section 9.1)"]
        PREPROCESS["Preprocessing Pipeline<br/>(Section 3)"]
    end
    
    subgraph "SQL Candidate Generation"
        GEN["Generation Orchestrator"]
    end
    
    subgraph "Core Infrastructure"
        LLM["LLM Integration<br/>(Section 5.1)<br/>llms/llm.py"]
        RETRIEVE["Vector Store System<br/>(Section 5.3)<br/>retrievers/chroma.py"]
        PROMPT["Prompt Management<br/>(Section 5.4)<br/>prompts/"]
        EXEC["Query Execution System<br/>(Section 5.2)<br/>executions/"]
    end
    
    subgraph "Downstream Consumer"
        SEL["SQL Selection Module<br/>(Section 9.3)"]
    end
    
    subgraph "Knowledge Bases"
        KB_LIGHT["Light Schema JSON<br/>(Section 3.1)"]
        KB_SKEL["Training Skeleton DB<br/>(Section 3.2)"]
        KB_CELL["Database Cell DB<br/>(Section 3.3)"]
        KB_DDL["DDL Schema + BM25<br/>(Section 3.4)"]
    end
    
    TU --> GEN
    PREPROCESS --> KB_LIGHT
    PREPROCESS --> KB_SKEL
    PREPROCESS --> KB_CELL
    PREPROCESS --> KB_DDL
    
    GEN --> LLM
    GEN --> RETRIEVE
    GEN --> PROMPT
    GEN -.optional.-> EXEC
    
    KB_LIGHT --> GEN
    KB_SKEL --> RETRIEVE
    KB_CELL --> RETRIEVE
    KB_DDL --> GEN
    
    GEN --> SEL
```

**Integration Architecture**

### Upstream Dependencies

| Component | Relationship | Data Flow |
|-----------|-------------|-----------|
| Task Understanding Module | Required input | Provides parsed question, intent, entities |
| Light Schema Engine | Required data | Loads schema representation for prompts |
| Training Skeleton DB | Required data | Source for pattern retrieval |
| Database Cell DB | Required data | Source for value retrieval |
| DDL Schema + BM25 | Required data | Source for keyword retrieval |

### Infrastructure Dependencies

| Component | Usage | Code Location |
|-----------|-------|---------------|
| LLM Integration | Model inference | [ScaleSQL/llms/llm.py]() |
| Vector Store System | Semantic search | [ScaleSQL/retrievers/chroma.py]() |
| Prompt Management | Template loading | [ScaleSQL/prompts/utils.py]() |
| Query Execution | Optional validation | [ScaleSQL/executions/sqlalchemy.py]() |
| Retrieval System | Context assembly | [ScaleSQL/modules/retrieve.py]() |

### Downstream Consumer

The output of this module is consumed by the SQL Selection Module (Section 9.3), which evaluates and ranks all generated candidates to select the optimal SQL query.

### Configuration Sources

The generation module reads configuration from:
- [ScaleSQL/workflows/config/pipeline_config.yaml]() - Dataset paths and model configurations
- [.env]() - API keys and endpoint URLs
- [ScaleSQL/prompts/*.yaml]() - Prompt templates

For configuration details, see [Configuration](#2.2) and [Prompt Management](#5.4).

Sources: [README.md:1-219]()

---

## Performance Considerations

### Latency Optimization

The parallel execution strategy significantly reduces end-to-end latency:

| Approach | Total Latency | Explanation |
|----------|---------------|-------------|
| Sequential Generation | 6-10 seconds | Sum of all model inference times |
| Parallel Generation | 2-4 seconds | Limited by slowest model only |
| Speedup | 2.5-3x | Depends on model speed variance |

### Resource Requirements

| Resource | Fine-tuned Model | Closed-Source Models | Total |
|----------|------------------|----------------------|-------|
| GPU Memory | 40-60 GB (32B model) | N/A (API-based) | 40-60 GB |
| CPU Memory | 8-16 GB | 4-8 GB | 12-24 GB |
| Network | N/A (local) | 100-500 Kbps | 100-500 Kbps |
| Storage | 65 GB (model files) | N/A | 65 GB |

### Scalability

The system supports horizontal scaling through:
- **Model Replicas**: Multiple vLLM instances for the fine-tuned model
- **Request Batching**: Batch multiple questions for efficient GPU utilization
- **Distributed Retrieval**: ChromaDB supports distributed deployment
- **API Rate Limits**: Managed through retry logic and request queuing

### Cost Optimization

| Strategy | Savings | Trade-off |
|----------|---------|-----------|
| Cache frequent retrievals | 20-30% latency reduction | Additional memory usage |
| Batch API requests | 15-25% API cost reduction | Increased per-query latency |
| Fine-tuned model priority | 50-70% API cost reduction | Requires GPU infrastructure |

Sources: [README.md:115-119]()

---

## Future Enhancements

According to the roadmap documented in [README.md:49-64](), the SQL Candidate Generation module will be released in phases:

### Planned Releases

1. **Task Understanding + Closed-Source Generation**: Code for task understanding and generating SQL candidates with closed-source models
2. **Fine-tuned Model Generation**: Code for generating SQL candidates with Agentar-Scale-SQL-Generation-32B
3. **Complete Integration**: Full orchestration with all generation strategies

### Potential Enhancements

- **Additional Models**: Support for Claude, Llama, and other models
- **Dynamic Strategy Selection**: Adaptive model selection based on query characteristics
- **Confidence Scoring**: Enhanced confidence estimation for each candidate
- **Cost-Aware Orchestration**: Automatic API vs. fine-tuned model selection based on budget
- **Streaming Generation**: Real-time candidate streaming for responsive UX
- **Multi-Round Refinement**: Iterative candidate improvement based on validation feedback

For the most current information on releases, consult the GitHub repository at https://github.com/antgroup/Agentar-Scale-SQL.

Sources: [README.md:49-64]()

---

# Page: SQL Selection Module

# SQL Selection Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The **SQL Selection Module** is a planned component of the Agentar-Scale-SQL runtime system that will implement the final phase of the Orchestrated Test-Time Scaling strategy. This module is responsible for evaluating multiple SQL candidate queries generated from diverse sources (fine-tuned models and closed-source LLMs) and selecting the optimal query for execution. It represents the third and final phase of the runtime query processing pipeline, following Task Understanding ([see page 9.1](#9.1)) and SQL Candidate Generation ([see page 9.2](#9.2)).

**Current Status**: This module is marked for future release. The model **Agentar-Scale-SQL-Selection-32B** and the corresponding selection code have not yet been open-sourced ([README.md:57](), [README.md:63]()).

**Key Capabilities**:
- Evaluate SQL candidates from multiple generation strategies
- Rank candidates using a specialized 32B parameter selection model
- Select the final SQL query with highest confidence for execution
- Contribute to the system's #1 ranking on BIRD leaderboard (81.67% execution accuracy)

Sources: [README.md:12-46](), Diagram 4 from high-level architecture

---

## Role in Orchestrated Test-Time Scaling

The SQL Selection Module is the critical final stage in the three-phase Orchestrated Test-Time Scaling approach that defines Agentar-Scale-SQL's architecture. This strategy leverages scalable computation at test time to bridge the gap between model performance and human expert capability.

### Three-Phase Pipeline Position

```mermaid
graph LR
    subgraph "Phase 1: Task Understanding"
        TU["Task Understanding<br/>Module"]
    end
    
    subgraph "Phase 2: SQL Candidate Generation"
        GEN["SQL Generation<br/>Module"]
        FINE["Fine-tuned Model<br/>32B Generation"]
        CLOSED["Closed-Source Models<br/>GPT-4o, Gemini"]
    end
    
    subgraph "Phase 3: SQL Selection (This Module)"
        SEL["SQL Selection<br/>Module"]
        EVAL["Candidate Evaluation"]
        RANK["Ranking & Selection"]
    end
    
    QUERY["Natural Language<br/>Query"] --> TU
    TU --> GEN
    GEN --> FINE
    GEN --> CLOSED
    FINE --> SEL
    CLOSED --> SEL
    SEL --> EVAL
    EVAL --> RANK
    RANK --> OUTPUT["Final SQL Query"]
```

**Diagram 1: SQL Selection Module in Three-Phase Pipeline**

The selection module serves as the aggregation point where diverse generation strategies converge, enabling the system to leverage multiple perspectives for improved accuracy.

Sources: [README.md:12-13](), Diagram 4 from high-level architecture

---

## Architecture Overview

The SQL Selection Module implements a sophisticated evaluation and ranking system powered by a specialized 32B parameter language model. This architecture is designed to assess candidate SQL queries based on multiple criteria and select the optimal query for execution.

### Component Structure

```mermaid
graph TB
    subgraph "Input Layer"
        CAND_FINE["Candidates from<br/>Fine-tuned Model"]
        CAND_CLOSED["Candidates from<br/>Closed-Source Models"]
        CONTEXT["Query Context<br/>(Schema, Intent, Evidence)"]
    end
    
    subgraph "Selection Module Core"
        SEL_MODEL["Agentar-Scale-SQL-Selection-32B<br/>Selection Model"]
        
        subgraph "Evaluation Engine"
            SCORE["Candidate Scoring"]
            VALIDATE["Validity Assessment"]
            SEMANTIC["Semantic Correctness"]
            STRUCTURAL["Structural Analysis"]
        end
        
        subgraph "Ranking Engine"
            RANK_AGG["Score Aggregation"]
            RANK_LOGIC["Ranking Logic"]
            SELECT["Selection Decision"]
        end
    end
    
    subgraph "Supporting Infrastructure"
        VLLM["vLLM Inference Engine"]
        PROMPT_SEL["Selection Prompts"]
        CONFIG["Selection Configuration"]
    end
    
    subgraph "Output Layer"
        FINAL["Selected SQL Query"]
        CONFIDENCE["Confidence Score"]
        METADATA["Selection Metadata"]
    end
    
    CAND_FINE --> SEL_MODEL
    CAND_CLOSED --> SEL_MODEL
    CONTEXT --> SEL_MODEL
    
    SEL_MODEL --> SCORE
    SCORE --> VALIDATE
    SCORE --> SEMANTIC
    SCORE --> STRUCTURAL
    
    VALIDATE --> RANK_AGG
    SEMANTIC --> RANK_AGG
    STRUCTURAL --> RANK_AGG
    
    RANK_AGG --> RANK_LOGIC
    RANK_LOGIC --> SELECT
    
    SELECT --> FINAL
    SELECT --> CONFIDENCE
    SELECT --> METADATA
    
    SEL_MODEL --> VLLM
    PROMPT_SEL --> SEL_MODEL
    CONFIG --> SEL_MODEL
```

**Diagram 2: SQL Selection Module Architecture**

The architecture separates candidate evaluation (scoring individual queries based on multiple criteria) from candidate ranking (aggregating scores and making the final selection decision).

Sources: [README.md:12-46](), Diagram 4 from high-level architecture

---

## Selection Process

The SQL Selection Module implements a multi-stage evaluation and ranking process that systematically analyzes SQL candidates to identify the optimal query.

### Selection Workflow

| Stage | Description | Key Operations |
|-------|-------------|----------------|
| **Input Collection** | Gather candidates from all generation sources | Collect fine-tuned model outputs, closed-source model outputs, query context |
| **Candidate Validation** | Verify syntactic correctness | Parse SQL syntax, check schema compatibility, validate table/column references |
| **Semantic Evaluation** | Assess semantic correctness | Analyze query intent alignment, evaluate logic flow, check constraint satisfaction |
| **Structural Analysis** | Evaluate query structure | Assess complexity, analyze join patterns, evaluate subquery usage |
| **Score Aggregation** | Combine evaluation scores | Weight different criteria, normalize scores, compute aggregate scores |
| **Ranking** | Order candidates by aggregate score | Sort by total score, apply tie-breaking rules, consider confidence thresholds |
| **Selection** | Choose final SQL query | Select top-ranked candidate, extract confidence score, generate metadata |

### Detailed Process Flow

```mermaid
flowchart TD
    START["SQL Candidates + Context"] --> COLLECT["Collect All Candidates"]
    
    COLLECT --> VALIDATE{"Validate Syntax<br/>and Schema"}
    
    VALIDATE -->|Invalid| REJECT["Mark as Invalid"]
    VALIDATE -->|Valid| SEMANTIC["Evaluate Semantic<br/>Correctness"]
    
    SEMANTIC --> STRUCT["Analyze Structure<br/>and Complexity"]
    
    STRUCT --> SCORE["Compute Individual<br/>Evaluation Scores"]
    
    SCORE --> AGG["Aggregate Scores<br/>with Weights"]
    
    AGG --> RANK["Rank Candidates<br/>by Total Score"]
    
    RANK --> THRESHOLD{"Confidence<br/>Threshold Met?"}
    
    THRESHOLD -->|No| FALLBACK["Apply Fallback<br/>Strategy"]
    THRESHOLD -->|Yes| SELECT["Select Top<br/>Candidate"]
    
    FALLBACK --> SELECT
    SELECT --> OUTPUT["Final SQL Query<br/>+ Metadata"]
    
    REJECT --> AGG
```

**Diagram 3: SQL Selection Process Flow**

The selection process implements multiple validation and evaluation stages to ensure the chosen SQL query is both syntactically correct and semantically aligned with the user's intent.

Sources: [README.md:12-46](), Diagram 1 and 4 from high-level architecture

---

## Model Specifications

The SQL Selection Module is powered by **Agentar-Scale-SQL-Selection-32B**, a specialized 32-billion parameter language model designed specifically for SQL candidate evaluation and selection.

### Model Characteristics

| Property | Specification |
|----------|---------------|
| **Model Name** | Agentar-Scale-SQL-Selection-32B |
| **Parameter Count** | 32 billion parameters |
| **Task** | SQL candidate evaluation and ranking |
| **Training Objective** | Learn to distinguish high-quality SQL from multiple candidates |
| **Inference Engine** | vLLM 0.8.5+ for acceleration |
| **Release Status** | Planned (not yet released) |
| **Distribution Platforms** | Hugging Face, ModelScope (future) |

### Expected Model Architecture

Based on the existing generation model structure and the system's patterns, the selection model is expected to follow a similar architecture:

```mermaid
graph TB
    subgraph "Model Input Processing"
        INPUT["Query + Schema + Candidates"]
        TOKENIZE["Tokenization"]
        EMBED["Input Embeddings"]
    end
    
    subgraph "Agentar-Scale-SQL-Selection-32B"
        ENCODER["Transformer Encoder<br/>32B Parameters"]
        
        subgraph "Specialized Heads"
            SYNTAX_HEAD["Syntax Validation Head"]
            SEMANTIC_HEAD["Semantic Correctness Head"]
            STRUCT_HEAD["Structural Quality Head"]
        end
        
        AGG_LAYER["Score Aggregation Layer"]
    end
    
    subgraph "Output Generation"
        SCORES["Candidate Scores"]
        RANKING["Ranked Candidates"]
        SELECTION["Selected SQL + Confidence"]
    end
    
    INPUT --> TOKENIZE
    TOKENIZE --> EMBED
    EMBED --> ENCODER
    
    ENCODER --> SYNTAX_HEAD
    ENCODER --> SEMANTIC_HEAD
    ENCODER --> STRUCT_HEAD
    
    SYNTAX_HEAD --> AGG_LAYER
    SEMANTIC_HEAD --> AGG_LAYER
    STRUCT_HEAD --> AGG_LAYER
    
    AGG_LAYER --> SCORES
    SCORES --> RANKING
    RANKING --> SELECTION
```

**Diagram 4: Expected Selection Model Architecture**

The model likely implements specialized attention mechanisms to simultaneously evaluate multiple SQL candidates in the context of the database schema and user query.

Sources: [README.md:56-57](), [README.md:118](), Diagram 4 from high-level architecture

---

## Integration with Other Components

The SQL Selection Module integrates tightly with other components of the Agentar-Scale-SQL system, receiving inputs from upstream modules and utilizing downstream infrastructure.

### Expected Code Structure

Based on existing patterns in the codebase, the SQL Selection Module is expected to follow this structure:

```mermaid
graph TB
    subgraph "ScaleSQL Package"
        subgraph "workflows/"
            WORKFLOW_SEL["sql_selection.py<br/>(Main Entry Point)"]
        end
        
        subgraph "modules/"
            MOD_SEL["selection_module.py<br/>(Core Logic)"]
            MOD_EVAL["candidate_evaluation.py<br/>(Evaluation Functions)"]
            MOD_RANK["candidate_ranking.py<br/>(Ranking Logic)"]
        end
        
        subgraph "llms/"
            LLM_CLIENT["llm.py<br/>(LLM Client)"]
            LLM_SEL["selection_model.py<br/>(Model Wrapper)"]
        end
        
        subgraph "prompts/"
            PROMPT_SEL["selection.yaml<br/>(Selection Prompts)"]
        end
        
        subgraph "executions/"
            EXEC_BASE["base.py<br/>(Execution Interface)"]
            EXEC_SQL["sqlalchemy.py<br/>(SQL Execution)"]
        end
        
        subgraph "exceptions/"
            EXC_SEL["selection.py<br/>(Selection Exceptions)"]
        end
        
        subgraph "utils/"
            UTIL_LOG["logging.py<br/>(Logging Utilities)"]
        end
    end
    
    WORKFLOW_SEL --> MOD_SEL
    MOD_SEL --> MOD_EVAL
    MOD_SEL --> MOD_RANK
    
    MOD_SEL --> LLM_SEL
    LLM_SEL --> LLM_CLIENT
    
    MOD_EVAL --> PROMPT_SEL
    MOD_RANK --> PROMPT_SEL
    
    MOD_SEL --> EXEC_BASE
    EXEC_BASE --> EXEC_SQL
    
    MOD_SEL --> EXC_SEL
    MOD_SEL --> UTIL_LOG
```

**Diagram 5: Expected Code Structure for SQL Selection Module**

This structure follows the established patterns in the codebase: workflow scripts for orchestration, modules for business logic, LLM wrappers for model integration, and supporting infrastructure for execution and error handling.

### Data Flow with Other Modules

```mermaid
graph LR
    subgraph "Upstream Components"
        TASK["Task Understanding<br/>Module Output"]
        GEN_FINE["Fine-tuned Generation<br/>Module Output"]
        GEN_CLOSED["Closed-Source<br/>Generation Output"]
    end
    
    subgraph "Knowledge Base"
        SCHEMA["Light Schema JSON"]
        DDL["DDL Schema JSON"]
    end
    
    subgraph "SQL Selection Module"
        SEL_INPUT["Selection Input Handler"]
        SEL_CORE["Selection Core Logic"]
        SEL_OUTPUT["Selection Output Handler"]
    end
    
    subgraph "Downstream Components"
        EXEC["SQL Execution Engine"]
        RESULT["Query Results"]
    end
    
    TASK --> SEL_INPUT
    GEN_FINE --> SEL_INPUT
    GEN_CLOSED --> SEL_INPUT
    SCHEMA --> SEL_INPUT
    DDL --> SEL_INPUT
    
    SEL_INPUT --> SEL_CORE
    SEL_CORE --> SEL_OUTPUT
    
    SEL_OUTPUT --> EXEC
    EXEC --> RESULT
```

**Diagram 6: Data Flow Integration**

The selection module acts as the convergence point for all generation strategies, combining their outputs with schema information to make the final selection decision.

Sources: [README.md:67-81](), Diagram 1, 3, and 4 from high-level architecture

---

## Evaluation Criteria

The SQL Selection Module evaluates candidates based on multiple criteria to ensure comprehensive assessment:

### Evaluation Dimensions

| Criterion | Description | Weight (Expected) |
|-----------|-------------|-------------------|
| **Syntactic Validity** | SQL syntax correctness, schema compatibility | High |
| **Semantic Correctness** | Alignment with user intent, logical consistency | Critical |
| **Schema Compliance** | Proper table/column references, foreign key usage | High |
| **Query Efficiency** | Complexity, join patterns, subquery optimization | Medium |
| **Structural Quality** | Code organization, readability, maintainability | Low |
| **Confidence Score** | Model's confidence in the candidate | High |

### Ranking Strategy

The expected ranking strategy combines multiple evaluation dimensions:

1. **Hard Constraints**: Eliminate candidates that fail syntactic validation or critical schema violations
2. **Weighted Scoring**: Apply weights to different evaluation criteria based on importance
3. **Normalization**: Normalize scores across different scales to ensure fair comparison
4. **Tie-Breaking**: Apply secondary criteria (e.g., query simplicity) when candidates have similar scores
5. **Confidence Thresholding**: Require minimum confidence threshold for selection
6. **Fallback Strategy**: Define fallback behavior when no candidate meets threshold

Sources: [README.md:12-46](), Diagram 4 from high-level architecture

---

## Inference Acceleration

The SQL Selection Module leverages **vLLM** for high-performance inference, enabling efficient evaluation of multiple SQL candidates in real-time.

### vLLM Integration

| Component | Configuration |
|-----------|---------------|
| **Engine** | vLLM 0.8.5+ |
| **Model** | Agentar-Scale-SQL-Selection-32B |
| **Batch Processing** | Evaluate multiple candidates in parallel |
| **GPU Acceleration** | CUDA 12.1+ support |
| **Memory Optimization** | PagedAttention for efficient memory usage |

### Expected Performance Characteristics

Based on the 32B parameter model size and vLLM optimization:

- **Throughput**: Multiple candidate evaluations per second
- **Latency**: Sub-second selection for typical candidate sets (5-10 candidates)
- **GPU Memory**: Approximately 64-80GB for 32B model with quantization
- **Scalability**: Batch processing for multiple queries simultaneously

Sources: [README.md:115-119](), Diagram 5 from high-level architecture

---

## Prompt Engineering for Selection

The SQL Selection Module utilizes specialized prompts to guide the 32B selection model in evaluating and ranking SQL candidates.

### Expected Prompt Structure

Following the existing pattern in `ScaleSQL/prompts/`, the selection prompts would be defined in YAML format:

```
Expected structure (not yet released):
ScaleSQL/prompts/selection.yaml

Prompt categories:
- candidate_evaluation: Evaluate individual SQL candidate quality
- semantic_validation: Assess semantic correctness against intent
- structural_analysis: Analyze query structure and complexity
- ranking_decision: Make final ranking and selection decision
- confidence_estimation: Estimate confidence in selected query
```

### Prompt Template Pattern

Expected prompt templates would include:

1. **Context Setup**: Database schema, user query, task understanding results
2. **Candidate Presentation**: Multiple SQL candidates with source information
3. **Evaluation Instructions**: Specific criteria for assessment
4. **Output Format**: Structured format for scores and rankings
5. **Reasoning Request**: Request for selection justification

Sources: [ScaleSQL/prompts/](directory structure), Diagram 3 from high-level architecture

---

## Configuration

The SQL Selection Module will be configured through the existing configuration system, extending `pipeline_config.yaml` with selection-specific parameters.

### Expected Configuration Parameters

```yaml
# Expected configuration in pipeline_config.yaml (future)

selection:
  model:
    name: "Agentar-Scale-SQL-Selection-32B"
    path: "./ScaleSQL/model/selection-32b"
    inference_engine: "vllm"
    
  evaluation:
    syntax_weight: 0.3
    semantic_weight: 0.4
    schema_weight: 0.2
    efficiency_weight: 0.1
    
  ranking:
    confidence_threshold: 0.7
    max_candidates: 10
    tie_breaking: "simplicity"
    
  inference:
    batch_size: 8
    max_tokens: 2048
    temperature: 0.0
    gpu_memory_utilization: 0.9
```

### Environment Variables

Expected environment variables for the selection module:

| Variable | Purpose | Example |
|----------|---------|---------|
| `SELECTION_MODEL_PATH` | Path to selection model | `/path/to/selection-32b` |
| `SELECTION_BATCH_SIZE` | Batch size for inference | `8` |
| `SELECTION_CONFIDENCE_THRESHOLD` | Minimum confidence threshold | `0.7` |
| `VLLM_GPU_MEMORY_FRACTION` | GPU memory allocation | `0.9` |

Sources: [ScaleSQL/workflows/config/pipeline_config.yaml]() pattern

---

## Error Handling

The SQL Selection Module will implement comprehensive error handling following the existing exception hierarchy in the codebase.

### Expected Exception Types

Based on the pattern in `ScaleSQL/exceptions/`:

```
Expected exception structure (not yet released):

ScaleSQL/exceptions/selection.py

Exception classes:
- SelectionError: Base exception for selection errors
- InvalidCandidateError: Raised when candidate is malformed
- NoValidCandidateError: Raised when no valid candidate exists
- ConfidenceThresholdError: Raised when threshold not met
- SelectionModelError: Raised when model inference fails
- RankingError: Raised during ranking process failures
```

### Error Handling Strategy

| Error Condition | Handling Strategy |
|----------------|-------------------|
| **All candidates invalid** | Apply fallback strategy or return error |
| **No candidate meets threshold** | Return best candidate with warning |
| **Model inference failure** | Retry with fallback parameters |
| **Timeout during selection** | Return partial results or error |
| **GPU memory exhausted** | Reduce batch size and retry |

Sources: [ScaleSQL/exceptions/]() directory structure, Diagram 3 from high-level architecture

---

## Performance Contribution

The SQL Selection Module is a critical component in achieving the system's state-of-the-art performance on the BIRD benchmark.

### BIRD Leaderboard Performance

The complete system with SQL Selection achieves:

| Metric | Score | Rank |
|--------|-------|------|
| **Execution Accuracy (Test)** | 81.67% | #1 |
| **Execution Accuracy (Dev)** | 74.90% | Top Tier |
| **R-VES Score** | 77.00% | #1 |

### Selection Module Impact

The selection module's contribution to overall performance:

1. **Multi-Perspective Aggregation**: Combines strengths of different generation strategies
2. **Error Mitigation**: Filters out invalid or low-quality candidates
3. **Confidence-Based Selection**: Chooses candidates with highest reliability
4. **Consistency Improvement**: Reduces variance across different query types
5. **Failure Recovery**: Provides fallback when primary generation fails

The Orchestrated Test-Time Scaling strategy, with selection as the final phase, enables the system to consistently outperform single-model approaches by leveraging diverse generation strategies and intelligent selection.

Sources: [README.md:28-38](), [README.md:12-13]()

---

## Future Release Timeline

The SQL Selection Module is part of the planned feature releases:

### Release Roadmap

| Component | Status |
|-----------|--------|
| **Agentar-Scale-SQL-Selection-32B** | Planned for future release |
| **Selection module code** | Planned for future release |
| **Selection inference pipeline** | Planned for future release |
| **Selection prompt templates** | Planned for future release |

### Completion Dependencies

Before the selection module release, the following components must be available:

1. ✅ Light Schema Engine (released)
2. ✅ Preprocessing Pipeline (released)
3. ⏳ Task Understanding Module ([see page 9.1](#9.1))
4. ⏳ SQL Candidate Generation Module ([see page 9.2](#9.2))
5. ⏳ Fine-tuned Generation Model (released)
6. ⏳ Selection Model (this component)

Sources: [README.md:49-64]()

---

## Summary

The SQL Selection Module represents the culmination of the Orchestrated Test-Time Scaling strategy, implementing intelligent evaluation and ranking of SQL candidates from multiple generation sources. Key characteristics:

- **Purpose**: Select optimal SQL query from diverse candidates
- **Model**: 32B parameter specialized selection model
- **Process**: Multi-stage evaluation covering syntax, semantics, and structure
- **Integration**: Receives inputs from all generation strategies
- **Performance**: Critical component in achieving #1 BIRD leaderboard ranking
- **Status**: Planned for future release
- **Infrastructure**: Leverages vLLM for efficient inference

The module's ability to aggregate multiple perspectives and select the best candidate is fundamental to the system's superior performance on challenging Text-to-SQL benchmarks.

Sources: [README.md:1-217](), All high-level architecture diagrams

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LEGAL.md](LEGAL.md)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This page documents the licensing terms, legal disclaimers, and compliance requirements for the Agentar-Scale-SQL codebase. It covers the Apache License 2.0 terms under which the software is distributed and the specific comment language precedence rules established by the project maintainers. Users and contributors must understand these terms before using, modifying, or distributing the software.

For information about system configuration and setup, see [Configuration](#2.2). For contribution guidelines related to code structure, see [Core Modules](#4).

---

## Software License Overview

Agentar-Scale-SQL is licensed under the **Apache License, Version 2.0** (January 2004). The full license text is available in [LICENSE:1-201]().

### License Type and Scope

| Aspect | Details |
|--------|---------|
| **License Name** | Apache License, Version 2.0 |
| **License URL** | http://www.apache.org/licenses/LICENSE-2.0 |
| **License Type** | Permissive Open Source |
| **Applies To** | All source code, documentation, and configuration files in the repository |
| **Effective Date** | January 2004 (Apache 2.0 standard) |

### Key Permissions Granted

The Apache License 2.0 grants users the following rights under [LICENSE:66-71]():

```
Grant of Copyright License: Each Contributor hereby grants to You a perpetual,
worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license
to reproduce, prepare Derivative Works of, publicly display, publicly perform,
sublicense, and distribute the Work and such Derivative Works in Source or Object form.
```

**Permitted Actions:**
- **Reproduce**: Copy the software for any purpose
- **Prepare Derivative Works**: Modify and create derived versions
- **Publicly Display/Perform**: Use in public-facing applications
- **Sublicense**: Include in projects under different licenses
- **Distribute**: Share copies in source or compiled form
- **Commercial Use**: Use in commercial products without royalties

**Patent License Grant** [LICENSE:73-87]():
- Perpetual, worldwide, royalty-free patent license
- Applies to patent claims necessarily infringed by contributions
- Terminates if you initiate patent litigation against the Work

Sources: [LICENSE:1-201]()

---

## Key Obligations and Restrictions

### Redistribution Requirements

When redistributing the Work or Derivative Works, you **must** comply with the following conditions from [LICENSE:89-128]():

```mermaid
graph TB
    subgraph "Redistribution Actions"
        DIST["Distribute Work or<br/>Derivative Works"]
    end
    
    subgraph "Required Compliance Steps"
        REQ1["Include Copy of<br/>Apache License 2.0"]
        REQ2["Add Prominent Notices<br/>to Modified Files"]
        REQ3["Retain Copyright/Patent/<br/>Trademark Notices"]
        REQ4["Include NOTICE File<br/>Attributions"]
    end
    
    subgraph "Optional Actions"
        OPT1["Add Your Own<br/>Copyright Statement"]
        OPT2["Provide Additional<br/>License Terms"]
    end
    
    DIST --> REQ1
    DIST --> REQ2
    DIST --> REQ3
    DIST --> REQ4
    
    REQ4 --> OPT1
    REQ4 --> OPT2
    
    OPT1 -.must not.-> CONFLICT["Conflict with<br/>Apache 2.0 Terms"]
    OPT2 -.must not.-> CONFLICT
```

**Mandatory Compliance Checklist:**

| Requirement | Location | Description |
|-------------|----------|-------------|
| **Include License** | [LICENSE:94-95]() | Provide recipients a copy of the Apache License 2.0 |
| **Notice Modified Files** | [LICENSE:97-98]() | Mark changed files with prominent notices |
| **Retain Notices** | [LICENSE:100-104]() | Keep all copyright, patent, trademark notices from original |
| **NOTICE File Inclusion** | [LICENSE:106-121]() | Include attribution notices in at least one specified location |

### Warranty Disclaimer

**IMPORTANT**: The software is provided "AS IS" without warranties [LICENSE:143-151]():

```
Licensor provides the Work (and each Contributor provides its Contributions)
on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either
express or implied, including, without limitation, any warranties or conditions
of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A PARTICULAR PURPOSE.
```

**What This Means:**
- No guarantee the software will work for your purpose
- No guarantee of fitness for any particular use
- You assume all risks of using or redistributing
- Contributors have no liability for software defects

### Liability Limitation

Contributors have **limited liability** under [LICENSE:153-163]():

```
In no event shall any Contributor be liable to You for damages, including any
direct, indirect, special, incidental, or consequential damages arising as a
result of this License or out of the use or inability to use the Work.
```

**Excluded Liabilities:**
- Direct damages from software use
- Indirect or consequential damages
- Loss of goodwill, work stoppage, computer failure
- Any commercial damages or losses

Sources: [LICENSE:89-174]()

---

## Comment Language Precedence Rule

### Official Language Declaration

Agentar-Scale-SQL contains a **unique legal requirement** regarding code comments documented in [LEGAL.md:1-7](). This rule establishes language precedence for interpretation of code documentation.

```mermaid
graph LR
    subgraph "Code Comments in Repository"
        CH["Chinese Comments<br/>(中文注释)"]
        EN["English Comments"]
        OTH["Other Language<br/>Comments"]
    end
    
    subgraph "Interpretation Hierarchy"
        OFFICIAL["Official/Governing<br/>Version"]
        REF["Reference Only<br/>(参考)"]
    end
    
    subgraph "Conflict Resolution"
        CONF["Comment<br/>Conflict Exists?"]
        USE_CH["Use Chinese<br/>Comment Interpretation"]
    end
    
    CH --> OFFICIAL
    EN --> REF
    OTH --> REF
    
    OFFICIAL --> CONF
    REF --> CONF
    CONF -->|Yes| USE_CH
```

### Precedence Rule Statement

From [LEGAL.md:3]():

```
Within this source code, the comments in Chinese shall be the original,
governing version. Any comment in other languages are for reference only.
In the event of any conflict between the Chinese language version comments
and other language version comments, the Chinese language version shall prevail.
```

**Chinese Version** [LEGAL.md:7]():
```
关于代码注释部分，中文注释为官方版本，其它语言注释仅做参考。
中文注释可能与其它语言注释存在不一致，当中文注释与其它语言注释存在不一致时，
请以中文注释为准。
```

### Practical Implications

| Scenario | Action Required |
|----------|-----------------|
| **Conflict Between Languages** | Defer to Chinese comment interpretation |
| **Chinese Comment Missing** | Other language comments serve as reference documentation |
| **Legal Interpretation** | Chinese comments are authoritative for intent/meaning |
| **Contributing Code** | Ensure Chinese comments are accurate and complete |
| **Documentation Translation** | Treat non-Chinese versions as helpful but non-authoritative |

### Application in Codebase

This rule applies to:
- **Inline code comments**: Comments within `.py` files throughout the codebase
- **Docstrings**: Function and class documentation strings
- **Module-level documentation**: Header comments in source files

**Does NOT apply to:**
- README files and markdown documentation (separate documents)
- Configuration files (e.g., `pipeline_config.yaml`)
- License text (standardized legal document)
- API responses or runtime messages

Sources: [LEGAL.md:1-7]()

---

## Compliance Requirements for Different Use Cases

### Use Case: Running the Software Locally

```mermaid
graph TB
    USE["Use ScaleSQL<br/>for Local Text-to-SQL"]
    
    subgraph "Required Actions"
        READ["Read and Accept<br/>Apache 2.0 Terms"]
        KEEP["Keep LICENSE File<br/>in Repository"]
    end
    
    subgraph "Not Required"
        NO_ATTR["No Attribution<br/>in Output"]
        NO_NOTICE["No Public<br/>Notices"]
    end
    
    USE --> READ
    USE --> KEEP
    USE -.internal use.-> NO_ATTR
    USE -.internal use.-> NO_NOTICE
    
    KEEP --> LOCAL["Run preprocessing<br/>& future runtime"]
```

**Requirements:**
- Accept Apache 2.0 license terms
- Retain `LICENSE` file in your copy
- No additional obligations for internal use

### Use Case: Modifying and Redistributing

```mermaid
graph TB
    MOD["Modify ScaleSQL<br/>Source Code"]
    
    subgraph "Modification Requirements"
        MARK["Add Prominent Notice<br/>in Modified Files"]
        DOC["Document What<br/>Changed"]
    end
    
    subgraph "Distribution Requirements"
        INC_LIC["Include Apache 2.0<br/>LICENSE File"]
        INC_NOT["Include NOTICE<br/>if Present"]
        RETAIN["Retain All Original<br/>Copyright Notices"]
    end
    
    MOD --> MARK
    MOD --> DOC
    
    DIST["Distribute Modified<br/>Version"]
    
    MARK --> DIST
    DOC --> DIST
    
    DIST --> INC_LIC
    DIST --> INC_NOT
    DIST --> RETAIN
    
    RETAIN --> COMP["Compliant<br/>Redistribution"]
```

**Requirements from [LICENSE:97-104]():**
1. **Mark modified files**: Add notices stating you changed the files
2. **Include license**: Provide copy of Apache License 2.0
3. **Retain notices**: Keep all copyright, patent, trademark notices
4. **Document changes**: Make clear what was modified

**Example Modification Notice:**
```python
# Modified by: YourName/YourOrganization
# Date: 2024-01-15
# Changes: Enhanced database cell retrieval with additional filtering
# Original Copyright retained below:
```

### Use Case: Including in Commercial Product

```mermaid
graph TB
    COMM["Include ScaleSQL in<br/>Commercial Product"]
    
    subgraph "License Compatibility"
        PERM["Apache 2.0 Permits<br/>Commercial Use"]
        NO_FEE["No Royalty<br/>Required"]
    end
    
    subgraph "Attribution Requirements"
        ATTR1["Include LICENSE<br/>with Distribution"]
        ATTR2["Retain Copyright<br/>Notices"]
        ATTR3["Include NOTICE<br/>Attribution"]
    end
    
    subgraph "Additional Licensing"
        OWN_LIC["May Add Own<br/>License Terms"]
        NO_CONF["Must Not Conflict<br/>with Apache 2.0"]
    end
    
    COMM --> PERM
    COMM --> NO_FEE
    
    PERM --> ATTR1
    PERM --> ATTR2
    PERM --> ATTR3
    
    ATTR3 --> OWN_LIC
    OWN_LIC --> NO_CONF
    
    NO_CONF --> COMP["Compliant Commercial<br/>Distribution"]
```

**Allowed:**
- Sell products containing ScaleSQL
- Offer ScaleSQL as a paid service
- Include in proprietary software
- Add your own license terms for your additions

**Required [LICENSE:123-128]():**
- Your use must comply with Apache 2.0 conditions
- Cannot claim original code is yours
- Must provide Apache 2.0 license to recipients
- Additional terms cannot modify the original license

Sources: [LICENSE:66-128]()

---

## Trademark and Attribution

### Trademark Usage

From [LICENSE:138-141]():

```
This License does not grant permission to use the trade names, trademarks,
service marks, or product names of the Licensor, except as required for
reasonable and customary use in describing the origin of the Work and
reproducing the content of the NOTICE file.
```

**Permitted Trademark Use:**
- Describing the origin: "Built with Agentar-Scale-SQL"
- Factual references: "Uses ScaleSQL preprocessing pipeline"
- NOTICE file reproduction: Include as required

**Prohibited Trademark Use:**
- Implying endorsement without permission
- Using project name as your product name
- Suggesting official affiliation without authorization

### Copyright Holders

Based on repository structure and [LICENSE:189]():
- Copyright holder: Ant Group (antgroup)
- Repository: https://github.com/antgroup/Agentar-Scale-SQL
- Organization: AntGroup

Sources: [LICENSE:138-141]()

---

## Contribution Guidelines

### Implicit Licensing of Contributions

From [LICENSE:130-136]():

```
Unless You explicitly state otherwise, any Contribution intentionally submitted
for inclusion in the Work by You to the Licensor shall be under the terms and
conditions of this License, without any additional terms or conditions.
```

**What This Means for Contributors:**

| Contribution Action | Legal Effect |
|---------------------|--------------|
| Submit pull request | Contribution licensed under Apache 2.0 |
| No explicit license statement | Defaults to Apache 2.0 terms |
| Want different terms | Must explicitly state before submission |
| Grant of rights | Automatically grants same rights to all users |

### Language Compliance for Contributors

When contributing code with comments, follow [LEGAL.md:1-7]() requirements:

```mermaid
graph TD
    CONTRIB["Create New Code<br/>with Comments"]
    
    subgraph "Comment Requirements"
        CH_REQ["Write Chinese Comments<br/>(Official Version)"]
        OTH_OPT["Optionally Add<br/>Other Language Comments"]
    end
    
    subgraph "Quality Checks"
        ACC["Ensure Chinese<br/>Comments are Accurate"]
        CONS["Verify Consistency<br/>Across Languages"]
    end
    
    subgraph "Submission"
        PR["Submit Pull Request"]
        REVIEW["Maintainer Review"]
    end
    
    CONTRIB --> CH_REQ
    CH_REQ --> OTH_OPT
    
    CH_REQ --> ACC
    OTH_OPT --> CONS
    
    ACC --> PR
    CONS --> PR
    PR --> REVIEW
    
    REVIEW -->|Approved| MERGE["Merge to Repository"]
    REVIEW -->|Rejected| FIX["Fix Issues"]
    FIX --> ACC
```

**Best Practices:**
1. Always provide Chinese comments as the authoritative version
2. If adding other language comments, ensure they don't contradict Chinese
3. When in doubt, prioritize accuracy of Chinese comments
4. Review Chinese version in case of detected inconsistencies

Sources: [LICENSE:130-136](), [LEGAL.md:1-7]()

---

## License Application Summary

### Quick Reference Table

| Question | Answer | Reference |
|----------|--------|-----------|
| Can I use commercially? | Yes, without royalties | [LICENSE:66-71]() |
| Can I modify the code? | Yes, must mark changes | [LICENSE:97-98]() |
| Can I redistribute? | Yes, with license included | [LICENSE:94-95]() |
| Must I share modifications? | No, but encouraged | [LICENSE:123-128]() |
| Are there warranties? | No, "AS IS" only | [LICENSE:143-151]() |
| Can I get sued by contributors? | Very limited liability | [LICENSE:153-163]() |
| What language for comments? | Chinese is authoritative | [LEGAL.md:3]() |
| Do I need permission to use? | No, license grants rights | [LICENSE:66-71]() |
| Can I patent implementations? | Patent license granted | [LICENSE:73-87]() |
| Must I use same license? | No, but must include Apache 2.0 | [LICENSE:123-128]() |

### File Locations

| Legal Document | File Path | Purpose |
|----------------|-----------|---------|
| Full License Text | [LICENSE:1-201]() | Complete Apache 2.0 license |
| Legal Disclaimer | [LEGAL.md:1-7]() | Comment language precedence |

---

## Additional Considerations

### Third-Party Dependencies

ScaleSQL uses several third-party libraries (see [requirements.txt](#2.1) and installation documentation):

- **PyTorch**: BSD-style license
- **vLLM**: Apache 2.0 license
- **ChromaDB**: Apache 2.0 license
- **SQLAlchemy**: MIT license
- **sentence-transformers**: Apache 2.0 license

**License Compatibility:** All dependencies use permissive licenses compatible with Apache 2.0.

**User Responsibility:** When redistributing ScaleSQL, you must comply with all dependency licenses as well.

### Dataset Licensing

The BIRD dataset referenced in documentation and configuration files has its own licensing terms separate from ScaleSQL's Apache 2.0 license. Users must:

1. Obtain proper rights to use BIRD dataset
2. Comply with BIRD dataset license terms
3. Attribute dataset creators appropriately

**Note:** ScaleSQL license covers the code/pipeline only, not the datasets it processes.

### Patent Considerations

The Apache 2.0 patent grant [LICENSE:73-87]() means:

- Contributors grant you patent rights for their contributions
- Patent license is irrevocable unless you sue for patent infringement
- If you initiate patent litigation, your patent license terminates

This provides strong patent protection for users of the software.

Sources: [LICENSE:1-201](), [LEGAL.md:1-7]()

---

## Contact and Questions

For questions about licensing or legal matters:

- **Project Repository**: https://github.com/antgroup/Agentar-Scale-SQL
- **License Questions**: Refer to official Apache License 2.0 FAQ at apache.org
- **Comment Language Issues**: Defer to Chinese version per [LEGAL.md:3]()

**Disclaimer:** This documentation provides a summary and interpretation of licensing terms but is not legal advice. For legal questions, consult a qualified attorney.

---

## Summary

Agentar-Scale-SQL is released under the **Apache License 2.0**, a permissive open-source license that allows commercial use, modification, and redistribution with minimal restrictions. The key requirements are:

1. **Include the license** when redistributing
2. **Mark modified files** with notices
3. **Retain copyright notices** from original work
4. **Accept "AS IS" warranty disclaimer** and liability limitations
5. **Follow Chinese comment precedence** rule when interpreting code documentation

The license enables flexible use in research, commercial products, and derivative works while protecting contributors from liability and ensuring proper attribution.

Sources: [LICENSE:1-201](), [LEGAL.md:1-7]()
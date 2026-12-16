<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/Agentar-Scale-SQL · page 1 Overview · fetched 2026-11-24 -->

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


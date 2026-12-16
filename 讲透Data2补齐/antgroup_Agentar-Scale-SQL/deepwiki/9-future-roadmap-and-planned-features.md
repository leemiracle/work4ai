<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/Agentar-Scale-SQL · page 9 Future Roadmap and Planned Features · fetched 2026-11-24 -->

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


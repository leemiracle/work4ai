<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/GraphGen · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graphgen/bases/__init__.py](graphgen/bases/__init__.py)
- [graphgen/models/__init__.py](graphgen/models/__init__.py)
- [graphgen/operators/__init__.py](graphgen/operators/__init__.py)
- [requirements.txt](requirements.txt)
- [webui/app.py](webui/app.py)
- [webui/base.py](webui/base.py)
- [webui/i18n.py](webui/i18n.py)
- [webui/translation.json](webui/translation.json)

</details>



This document provides a high-level introduction to GraphGen, a knowledge-driven synthetic data generation framework for LLM fine-tuning. It covers the system's purpose, architecture, key components, and data processing pipeline.

For detailed information about specific subsystems, refer to:
- Installation and configuration: [Getting Started](#2)
- Core architectural patterns: [Core Architecture](#3)
- Data processing stages: [Data Processing Pipeline](#4)
- LLM backend configuration: [LLM Integration](#5)
- Component implementations: [Model Components](#6)

## What is GraphGen

GraphGen is a framework for synthetic question-answer (QA) data generation guided by knowledge graphs. It addresses the challenge of creating high-quality training data for knowledge-intensive fine-tuning tasks. The framework constructs fine-grained knowledge graphs from source documents, identifies knowledge gaps in target LLMs using calibration metrics, and generates QA pairs that target high-value, long-tail knowledge.

The system is built on a distributed Ray-based pipeline architecture that orchestrates multiple data transformation stages, from raw text ingestion to synthetic QA pair generation. GraphGen supports various data sources (text files, PDFs, databases, HuggingFace datasets), multiple LLM backends (OpenAI API, local inference servers), and diverse QA generation strategies (atomic, aggregated, multi-hop, chain-of-thought).

**Sources:** [README.md:44-62](), [README.md:86-95]()

## System Entry Points

GraphGen provides two primary interfaces for users: a command-line interface (CLI) and a web-based user interface (WebUI).

### Entry Points Diagram

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI: graphg command"]
        WebUI["Gradio WebUI<br/>webui/app.py"]
    end
    
    subgraph "Configuration"
        EnvVars[".env file<br/>Environment Variables"]
        YAMLConfig["Pipeline Config<br/>YAML format"]
        WebuiParams["WebuiParams<br/>webui/base.py"]
    end
    
    subgraph "Engine Layer"
        Engine["Engine<br/>graphgen/engine.py"]
        RayRuntime["Ray Distributed Runtime"]
    end
    
    CLI --> EnvVars
    CLI --> YAMLConfig
    WebUI --> WebuiParams
    WebuiParams --> EnvVars
    
    EnvVars --> Engine
    YAMLConfig --> Engine
    
    Engine --> RayRuntime
    
    style CLI fill:#f9f9f9
    style WebUI fill:#f9f9f9
    style Engine fill:#f9f9f9
```

The **CLI** (`graphg` command) is invoked directly from the terminal with environment variables configured via a `.env` file and pipeline configuration specified in YAML files. The **WebUI** ([webui/app.py]()) provides a Gradio-based interface that translates user inputs into environment variables and constructs pipeline configurations programmatically in the `run_graphgen` function ([webui/app.py:61-225]()).

Both interfaces converge at the `Engine` class ([graphgen/engine.py]()), which orchestrates the Ray-based distributed execution of the data processing pipeline.

**Sources:** [README.md:129-311](), [webui/app.py:61-225](), [webui/base.py:1-38]()

## Core Architecture

GraphGen employs a layered architecture that separates concerns across orchestration, business logic, and implementation layers.

### Architecture Overview

```mermaid
graph TB
    subgraph "Orchestration Layer"
        Engine["Engine<br/>graphgen/engine.py<br/>execute()"]
        DAG["Pipeline DAG<br/>Topological Sort"]
    end
    
    subgraph "Operator Layer"
        BaseOperator["BaseOperator<br/>graphgen/bases/base_operator.py"]
        Operators["Operator Registry<br/>graphgen/operators/__init__.py<br/>operators dict"]
    end
    
    subgraph "Implementation Layer"
        Models["Model Registry<br/>graphgen/models/__init__.py<br/>__getattr__()"]
        
        subgraph "Model Components"
            Readers["Readers:<br/>CSVReader, PDFReader,<br/>HuggingFaceReader"]
            KGBuilders["KG Builders:<br/>LightRAGKGBuilder,<br/>MMKGBuilder"]
            Partitioners["Partitioners:<br/>BFSPartitioner, ECEPartitioner,<br/>LeidenPartitioner"]
            Generators["Generators:<br/>AtomicGenerator, AggregatedGenerator,<br/>MultiHopGenerator, CoTGenerator"]
        end
    end
    
    subgraph "Infrastructure Layer"
        LLMFactory["LLM Factory<br/>init_llm()"]
        Storage["Storage Proxies<br/>RemoteKVStorageProxy<br/>RemoteGraphStorageProxy"]
    end
    
    Engine --> DAG
    DAG --> Operators
    Operators --> BaseOperator
    BaseOperator --> Models
    
    Models --> Readers
    Models --> KGBuilders
    Models --> Partitioners
    Models --> Generators
    
    Operators --> LLMFactory
    Operators --> Storage
    
    style Engine fill:#f9f9f9
    style BaseOperator fill:#f9f9f9
    style Models fill:#f9f9f9
```

The **Engine** constructs a directed acyclic graph (DAG) from the YAML configuration, performs topological sorting to determine execution order, and orchestrates Ray dataset transformations. Each node in the DAG represents an **Operator** that implements the `BaseOperator` interface ([graphgen/bases/base_operator.py]()).

Operators delegate to **Model** components via a dynamic import mechanism ([graphgen/models/__init__.py:116-122]()) that enables lazy loading and extensibility. This plugin architecture allows users to add new readers, generators, or partitioners without modifying core framework code.

**Sources:** [graphgen/bases/base_operator.py](), [graphgen/operators/__init__.py:1-28](), [graphgen/models/__init__.py:55-125]()

## Data Processing Pipeline

GraphGen transforms raw input documents into synthetic QA pairs through a multi-stage pipeline. Each stage is implemented as an operator that processes Ray datasets in a distributed manner.

### Pipeline Stages

```mermaid
graph LR
    subgraph "Stage 1: Ingestion"
        InputFiles["Input Files<br/>PDF/CSV/JSON/TXT"]
        ReadOp["read operator<br/>graphgen/operators/read.py"]
        Docs["Documents<br/>{id, content, metadata}"]
    end
    
    subgraph "Stage 2: Chunking"
        ChunkOp["ChunkService<br/>graphgen/operators/chunk.py"]
        Chunks["Chunks<br/>{chunk_id, content, tokens}"]
    end
    
    subgraph "Stage 3: KG Construction"
        BuildKGOp["BuildKGService<br/>graphgen/operators/build_kg.py"]
        KG["Knowledge Graph<br/>Nodes: entities<br/>Edges: relations"]
    end
    
    subgraph "Stage 4: Assessment (Optional)"
        QuizOp["QuizService<br/>graphgen/operators/quiz.py"]
        JudgeOp["JudgeService<br/>graphgen/operators/judge.py"]
        Loss["Comprehension Loss<br/>{unit_id, loss_score}"]
    end
    
    subgraph "Stage 5: Partitioning"
        PartitionOp["PartitionService<br/>graphgen/operators/partition.py"]
        Communities["Communities<br/>{community_id, units[]}"]
    end
    
    subgraph "Stage 6: Generation"
        GenerateOp["GenerateService<br/>graphgen/operators/generate.py"]
        QAPairs["QA Pairs<br/>{question, answer, format}"]
    end
    
    InputFiles --> ReadOp
    ReadOp --> Docs
    Docs --> ChunkOp
    ChunkOp --> Chunks
    Chunks --> BuildKGOp
    BuildKGOp --> KG
    KG --> QuizOp
    QuizOp --> JudgeOp
    JudgeOp --> Loss
    Loss -.optional.-> PartitionOp
    KG --> PartitionOp
    PartitionOp --> Communities
    Communities --> GenerateOp
    GenerateOp --> QAPairs
    
    style ReadOp fill:#f9f9f9
    style BuildKGOp fill:#f9f9f9
    style PartitionOp fill:#f9f9f9
    style GenerateOp fill:#f9f9f9
```

| Stage | Operator | Input | Output | Purpose |
|-------|----------|-------|--------|---------|
| 1 | `read` | Files, URLs, Datasets | Documents | Ingest data from various sources |
| 2 | `chunk` | Documents | Chunks | Split long texts into manageable segments |
| 3 | `build_kg` | Chunks | Knowledge Graph | Extract entities and relations |
| 4a | `quiz` | Knowledge Graph | Quiz Questions | Generate assessment questions |
| 4b | `judge` | Quiz Questions + Trainee Responses | Loss Scores | Evaluate trainee model comprehension |
| 5 | `partition` | Knowledge Graph + Loss Scores | Communities | Partition graph into generation units |
| 6 | `generate` | Communities | QA Pairs | Generate synthetic question-answer data |

The **assessment stage** (quiz and judge) is optional and only executes when a trainee model is configured. It enables the Expected Calibration Error (ECE) partitioner to prioritize knowledge gaps for generation (see [Advanced Topics: ECE System](#9.3)).

**Sources:** [graphgen/operators/__init__.py:1-28](), [webui/app.py:84-171]()

## Component Plugin Architecture

GraphGen uses a dynamic import system that enables extensible component registration without tight coupling.

### Component Registry Pattern

```mermaid
graph TB
    subgraph "Dynamic Import System"
        ImportMap["_import_map dict<br/>graphgen/models/__init__.py"]
        GetAttr["__getattr__()<br/>Lazy loading function"]
    end
    
    subgraph "Base Abstractions"
        BaseReader["BaseReader<br/>graphgen/bases/base_reader.py"]
        BaseKGBuilder["BaseKGBuilder<br/>graphgen/bases/base_kg_builder.py"]
        BasePartitioner["BasePartitioner<br/>graphgen/bases/base_partitioner.py"]
        BaseGenerator["BaseGenerator<br/>graphgen/bases/base_generator.py"]
    end
    
    subgraph "Concrete Implementations"
        CSVReader["CSVReader<br/>graphgen/models/reader/csv_reader.py"]
        HFReader["HuggingFaceReader<br/>graphgen/models/reader/hf_reader.py"]
        
        LightRAG["LightRAGKGBuilder<br/>graphgen/models/kg_builder/"]
        
        ECE["ECEPartitioner<br/>graphgen/models/partitioner/ece_partitioner.py"]
        Leiden["LeidenPartitioner<br/>graphgen/models/partitioner/leiden_partitioner.py"]
        
        Atomic["AtomicGenerator<br/>graphgen/models/generator/atomic_generator.py"]
        Aggregated["AggregatedGenerator<br/>graphgen/models/generator/aggregated_generator.py"]
    end
    
    ImportMap --> GetAttr
    GetAttr -.instantiates.-> BaseReader
    GetAttr -.instantiates.-> BaseKGBuilder
    GetAttr -.instantiates.-> BasePartitioner
    GetAttr -.instantiates.-> BaseGenerator
    
    BaseReader --> CSVReader
    BaseReader --> HFReader
    BaseKGBuilder --> LightRAG
    BasePartitioner --> ECE
    BasePartitioner --> Leiden
    BaseGenerator --> Atomic
    BaseGenerator --> Aggregated
    
    style ImportMap fill:#f9f9f9
    style GetAttr fill:#f9f9f9
```

The `_import_map` dictionary ([graphgen/models/__init__.py:55-113]()) maps component names to their module paths. When a component is accessed (e.g., `models.CSVReader`), the `__getattr__` function ([graphgen/models/__init__.py:116-122]()) dynamically imports the module and returns the class. This lazy loading pattern:

1. **Reduces startup time** - components are imported only when needed
2. **Enables extensibility** - new components can be added by updating the import map
3. **Maintains loose coupling** - operators reference components by name, not direct imports

Users can add custom components by implementing the appropriate base class and registering it in the import map.

**Sources:** [graphgen/models/__init__.py:1-126](), [graphgen/bases/__init__.py:1-16]()

## LLM Integration

GraphGen supports a dual-model architecture: a **Synthesizer Model** for content generation (KG construction, QA generation) and an optional **Trainee Model** for evaluation and calibration.

### LLM Backend Architecture

```mermaid
graph TB
    subgraph "Configuration"
        EnvSynth["SYNTHESIZER_BACKEND<br/>SYNTHESIZER_MODEL<br/>SYNTHESIZER_BASE_URL<br/>SYNTHESIZER_API_KEY"]
        EnvTrainee["TRAINEE_BACKEND<br/>TRAINEE_MODEL<br/>TRAINEE_BASE_URL<br/>TRAINEE_API_KEY"]
    end
    
    subgraph "Factory Layer"
        InitLLM["init_llm()<br/>graphgen/common/init_llm.py"]
        Factory["LLMFactory.create_llm()"]
    end
    
    subgraph "Ray Actor Layer"
        ActorSynth["LLMServiceActor<br/>(Synthesizer)"]
        ActorTrainee["LLMServiceActor<br/>(Trainee)"]
        ProxySynth["LLMServiceProxy"]
        ProxyTrainee["LLMServiceProxy"]
    end
    
    subgraph "Backend Implementations"
        OpenAI["OpenAIClient<br/>graphgen/models/llm/api/openai_client.py"]
        Ollama["OllamaClient<br/>graphgen/models/llm/api/ollama_client.py"]
        HTTP["HTTPClient<br/>graphgen/models/llm/api/http_client.py"]
        
        vLLM["VLLMWrapper<br/>graphgen/models/llm/local/vllm_wrapper.py"]
        SGLang["SGLangWrapper<br/>graphgen/models/llm/local/sglang_wrapper.py"]
        HF["HuggingFaceWrapper<br/>graphgen/models/llm/local/hf_wrapper.py"]
    end
    
    EnvSynth --> InitLLM
    EnvTrainee --> InitLLM
    InitLLM --> Factory
    
    Factory --> ActorSynth
    Factory --> ActorTrainee
    
    ActorSynth --> ProxySynth
    ActorTrainee --> ProxyTrainee
    
    ActorSynth -.uses.-> OpenAI
    ActorSynth -.uses.-> vLLM
    ActorSynth -.uses.-> SGLang
    
    ActorTrainee -.uses.-> OpenAI
    ActorTrainee -.uses.-> HF
    
    style InitLLM fill:#f9f9f9
    style Factory fill:#f9f9f9
```

The `init_llm()` function ([graphgen/common/init_llm.py]()) reads environment variables to determine backend type and configuration. It creates **Ray actors** that wrap LLM clients, enabling distributed execution and resource isolation. Operators interact with these actors through **proxy objects** that provide a synchronous interface to the async Ray runtime.

Supported backends include:
- **API-based**: OpenAI API, Azure OpenAI, Ollama, generic HTTP
- **Local inference**: vLLM, SGLang, HuggingFace Transformers, TGI

The dual-model architecture allows using a powerful cloud model for synthesis while evaluating a smaller local model's comprehension—a key feature for knowledge gap identification (see [LLM Integration](#5)).

**Sources:** [webui/app.py:68-82](), [README.md:92-127]()

## Storage Architecture

GraphGen maintains two separate storage systems: key-value (KV) storage for metadata and caching, and graph storage for knowledge graph structures.

### Dual Storage System

```mermaid
graph TB
    subgraph "Storage Initialization"
        GlobalParams["global_params:<br/>graph_backend<br/>kv_backend"]
        InitStorage["init_storage()<br/>graphgen/common/init_storage.py"]
    end
    
    subgraph "Ray Actor Layer"
        KVActor["KVStorageActor<br/>Ray remote actor"]
        GraphActor["GraphStorageActor<br/>Ray remote actor"]
    end
    
    subgraph "Proxy Layer"
        KVProxy["RemoteKVStorageProxy<br/>graphgen/storage/remote_kv_storage.py"]
        GraphProxy["RemoteGraphStorageProxy<br/>graphgen/storage/remote_graph_storage.py"]
    end
    
    subgraph "Backend Implementations"
        RocksDB["RocksDBKVStorage<br/>graphgen/storage/rocksdb_kv_storage.py"]
        JsonKV["JsonKVStorage<br/>graphgen/storage/json_kv_storage.py"]
        
        Kuzu["KuzuStorage<br/>graphgen/storage/kuzu_storage.py"]
        NetworkX["NetworkXStorage<br/>graphgen/storage/networkx_storage.py"]
    end
    
    subgraph "Namespaces"
        NSInput["input_path<br/>File scan cache"]
        NSRead["read<br/>Document metadata"]
        NSBuildKG["build_kg<br/>Entity/relation data"]
        NSPartition["partition<br/>Community data"]
    end
    
    GlobalParams --> InitStorage
    InitStorage --> KVActor
    InitStorage --> GraphActor
    
    KVActor --> KVProxy
    GraphActor --> GraphProxy
    
    KVProxy -.uses.-> RocksDB
    KVProxy -.uses.-> JsonKV
    
    GraphProxy -.uses.-> Kuzu
    GraphProxy -.uses.-> NetworkX
    
    RocksDB --> NSInput
    RocksDB --> NSRead
    RocksDB --> NSBuildKG
    RocksDB --> NSPartition
    
    Kuzu --> NSBuildKG
    
    style InitStorage fill:#f9f9f9
    style KVProxy fill:#f9f9f9
    style GraphProxy fill:#f9f9f9
```

**Key-Value Storage** is used for:
- Input file caching and deduplication
- Document metadata (chunk boundaries, token counts)
- Entity and relation metadata
- Community assignments and statistics

**Graph Storage** is used for:
- Knowledge graph topology (nodes and edges)
- Community detection and traversal
- Neighborhood sampling for multi-hop generation

The namespace system ([graphgen/bases/base_storage.py]()) provides logical isolation between pipeline stages, preventing key collisions. For example, the `build_kg` namespace stores entity/relation data separately from the `partition` namespace's community data.

**Backend selection:**
- **RocksDB + Kuzu**: Recommended for production (high performance, ACID guarantees)
- **JSON KV + NetworkX**: Suitable for development and debugging (human-readable, no dependencies)

**Sources:** [webui/app.py:175-178](), [requirements.txt:31-33](), [graphgen/bases/base_storage.py]()

## Key Features

### Multi-Modal Data Sources

GraphGen ingests data from diverse sources through pluggable reader implementations:

| Source Type | Implementation | Example |
|-------------|---------------|---------|
| Local Files | `CSVReader`, `JSONReader`, `PDFReader`, `TXTReader` | CSV tables, JSON documents, PDF papers |
| HuggingFace | `HuggingFaceReader` | Datasets from HuggingFace Hub |
| Databases | `NCBISearch`, `UniProtSearch`, `RNACentralSearch` | Scientific databases |
| Web Search | `GoogleSearch`, `BingSearch` | Search engine results |
| Knowledge Graphs | `WikiSearch` | Wikipedia entity data |

**Sources:** [README.md:86-127](), [graphgen/models/__init__.py:34-52]()

### Diverse QA Generation Strategies

The framework supports multiple generation modes through polymorphic generators:

| Mode | Generator | Description |
|------|-----------|-------------|
| `atomic` | `AtomicGenerator` | Single-fact questions from individual entities/relations |
| `aggregated` | `AggregatedGenerator` | Complex questions integrating multiple knowledge units |
| `multi_hop` | `MultiHopGenerator` | Multi-step reasoning across graph neighborhoods |
| `CoT` | `CoTGenerator` | Chain-of-thought questions with step-by-step reasoning |
| `vqa` | `VQAGenerator` | Visual question answering combining text and images |
| `multi_choice` | `MultiChoiceGenerator` | Multiple-choice questions |
| `true_false` | `TrueFalseGenerator` | True/false questions |
| `fill_in_blank` | `FillInBlankGenerator` | Fill-in-the-blank questions |

**Sources:** [README.md:283-295](), [graphgen/models/__init__.py:13-24]()

### Output Format Integration

Generated QA pairs are formatted for direct integration with popular fine-tuning frameworks:

| Format | Description | Compatible Frameworks |
|--------|-------------|----------------------|
| `Alpaca` | Instruction-input-output format | LLaMA-Factory |
| `Sharegpt` | Conversational turn format | LLaMA-Factory, xtuner |
| `ChatML` | Chat markup language format | xtuner |

**Sources:** [README.md:61](), [webui/app.py:540-546]()

### Expected Calibration Error (ECE) Partitioning

When a trainee model is configured, GraphGen computes comprehension loss for each knowledge unit and uses the ECE partitioner to prioritize generation on high-loss (poorly understood) knowledge. This adaptive strategy focuses resources on knowledge gaps rather than uniform coverage.

The ECE partitioner supports multiple unit sampling strategies:
- `random`: Uniform sampling (baseline)
- `max_loss`: Prioritize high-loss units (knowledge gaps)
- `min_loss`: Prioritize low-loss units (well-understood knowledge)

**Sources:** [webui/app.py:117-141](), [webui/translation.json:41-47]()

## Technology Stack

GraphGen is built on modern Python frameworks and libraries:

| Category | Technology | Purpose |
|----------|-----------|---------|
| Distributed Execution | Ray 2.53.0 | Pipeline orchestration, actor-based concurrency |
| Web Interface | Gradio 5.50.0 | Interactive UI with internationalization |
| Storage | RocksDB, KuzuDB | High-performance KV and graph storage |
| Graph Processing | NetworkX, igraph, leidenalg | Graph algorithms and community detection |
| LLM Integration | OpenAI SDK, vLLM, SGLang, HuggingFace Transformers | Multi-backend LLM support |
| Text Processing | tiktoken, jieba, nltk | Tokenization and text analysis |
| Configuration | PyYAML, python-dotenv | Pipeline and environment configuration |

**Sources:** [requirements.txt:1-44]()

## Workflow Summary

A typical GraphGen execution follows this sequence:

1. **Configuration**: User specifies input files, LLM credentials, and generation parameters via CLI or WebUI
2. **Pipeline Construction**: `Engine` constructs a DAG from YAML configuration or programmatic specification
3. **Distributed Execution**: Ray orchestrates operator execution across nodes:
   - `read` → ingest documents
   - `chunk` → segment text
   - `build_kg` → extract knowledge graph
   - `quiz` + `judge` → (optional) assess trainee comprehension
   - `partition` → create communities
   - `generate` → synthesize QA pairs
4. **Output Formatting**: Results are formatted for training frameworks and saved to disk

The entire pipeline is stateful, with intermediate results cached in storage backends to enable resumption and debugging.

**Sources:** [README.md:318-319](), [webui/app.py:61-225]()

---


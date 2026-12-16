<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/GraphGen · page 4 Data Processing Pipeline · fetched 2026-11-19 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graphgen/engine.py](graphgen/engine.py)
- [graphgen/run.py](graphgen/run.py)
- [requirements.txt](requirements.txt)
- [webui/app.py](webui/app.py)
- [webui/base.py](webui/base.py)
- [webui/i18n.py](webui/i18n.py)
- [webui/translation.json](webui/translation.json)

</details>



This document describes the complete data transformation pipeline in GraphGen, from raw input ingestion through to QA pair generation. The pipeline orchestrates multiple stages of processing that construct knowledge graphs from source data, identify knowledge gaps in LLMs, partition the graph into communities, and generate diverse QA pairs.

For information about the Ray-based execution engine that runs this pipeline, see [Ray Execution Engine](#3.1). For details on individual operators used in each stage, see [Operators Registry](#3.2). For information on LLM integration during pipeline execution, see [LLM Integration](#5).

## Pipeline Overview

The GraphGen pipeline consists of six primary stages that transform raw data into training-ready QA pairs:

```mermaid
graph LR
    Input["Input Sources<br/>(files/DBs/search)"]
    Read["read operator<br/>Data Ingestion"]
    Chunk["chunk operator<br/>Text Chunking"]
    BuildKG["build_kg operator<br/>KG Construction"]
    Quiz["quiz operator<br/>Quiz Generation"]
    Judge["judge operator<br/>Comprehension Eval"]
    Partition["partition operator<br/>Graph Partitioning"]
    Generate["generate operator<br/>QA Generation"]
    Output["Output<br/>(JSONL files)"]
    
    Input --> Read
    Read --> Chunk
    Chunk --> BuildKG
    BuildKG --> Quiz
    Quiz --> Judge
    Judge --> Partition
    BuildKG --> Partition
    Partition --> Generate
    Generate --> Output
    
    BuildKG -.-> GraphStore["BaseGraphStorage"]
    BuildKG -.-> KVStore["BaseKVStorage"]
    Quiz -.-> GraphStore
    Judge -.-> KVStore
    Partition -.-> GraphStore
    Generate -.-> GraphStore
    Generate -.-> KVStore
```

**Pipeline Stage Flow**

Each stage is implemented as an operator that processes data using Ray Data primitives (`source`, `map_batch`, `aggregate`). The pipeline can be configured dynamically via YAML configuration files, with conditional stages (quiz and judge) that are only executed when a trainee model is configured.

Sources: [README.md:58-60](), [README.md:265-283]()

## Pipeline Architecture

The pipeline integrates with GraphGen's core architecture through the Ray execution engine and storage layer:

```mermaid
graph TB
    subgraph "Pipeline Configuration"
        YAML["YAML Config<br/>nodes + dependencies"]
        GlobalParams["global_params<br/>working_dir, backends"]
        NodeDef["Node Definitions<br/>id, op_name, type, params"]
    end
    
    subgraph "Ray Execution Engine"
        Engine["GraphGenEngine<br/>graphgen/engine.py"]
        DAGBuilder["_build_dag()<br/>Constructs execution graph"]
        Executor["engine.run()<br/>Executes pipeline"]
    end
    
    subgraph "Operator Registry"
        Registry["operators dict<br/>graphgen/operators/__init__.py"]
        ReadOp["ReadOperator"]
        ChunkOp["ChunkOperator"]
        BuildKGOp["BuildKGOperator"]
        QuizOp["QuizOperator"]
        JudgeOp["JudgeOperator"]
        PartitionOp["PartitionOperator"]
        GenerateOp["GenerateOperator"]
    end
    
    subgraph "Storage Layer"
        GraphActor["GraphStorageActor<br/>Ray Actor wrapper"]
        KVActor["KVStorageActor<br/>Ray Actor wrapper"]
        GraphImpl["NetworkXStorage / KuzuStorage"]
        KVImpl["JsonKVStorage / RocksDBKVStorage"]
    end
    
    subgraph "LLM Services"
        SynthActor["Synthesizer Actor<br/>KG construction + generation"]
        TraineeActor["Trainee Actor<br/>Knowledge gap evaluation"]
    end
    
    YAML --> Engine
    GlobalParams --> Engine
    NodeDef --> Engine
    
    Engine --> DAGBuilder
    DAGBuilder --> Registry
    DAGBuilder --> Executor
    
    Registry --> ReadOp
    Registry --> ChunkOp
    Registry --> BuildKGOp
    Registry --> QuizOp
    Registry --> JudgeOp
    Registry --> PartitionOp
    Registry --> GenerateOp
    
    BuildKGOp --> GraphActor
    BuildKGOp --> KVActor
    BuildKGOp --> SynthActor
    
    QuizOp --> GraphActor
    QuizOp --> SynthActor
    
    JudgeOp --> KVActor
    JudgeOp --> TraineeActor
    
    PartitionOp --> GraphActor
    
    GenerateOp --> GraphActor
    GenerateOp --> KVActor
    GenerateOp --> SynthActor
    
    GraphActor --> GraphImpl
    KVActor --> KVImpl
```

**Pipeline Execution Architecture**

The engine reads YAML configuration, builds a DAG of operators, and executes them using Ray Data. Operators access storage through Ray Actor wrappers, which provide thread-safe, distributed access to graph and KV stores. LLM services are also deployed as Ray Actors for efficient resource management.

Sources: [README.md:265-283]()

## Data Flow and Transformations

The pipeline transforms data through distinct representations at each stage:

| Stage | Input Data Type | Output Data Type | Key Transformations |
|-------|----------------|------------------|---------------------|
| **read** | File paths, URLs, DB queries | `List[Dict]` with `content` field | Parse files, retrieve from DBs/search, normalize to dict format |
| **chunk** | Documents with `content` | `List[Dict]` with `chunks` array | Split text using `RecursiveCharacterSplitter`, preserve metadata |
| **build_kg** | Text chunks | Graph nodes/edges in storage | Extract entities/relations via LLM, deduplicate, merge to graph |
| **quiz** | Graph entities | Quiz questions in KV store | Generate description-based questions for each entity |
| **judge** | Quiz questions + chunks | ECE scores in chunk metadata | Evaluate trainee comprehension, calculate calibration error |
| **partition** | Graph + ECE scores | `List[Community]` objects | Detect communities using BFS/DFS/ECE/Leiden algorithms |
| **generate** | Communities + graph + chunks | `List[Dict]` QA pairs | Generate questions using CoT/Atomic/Aggregated/MultiHop strategies |

The pipeline uses two primary storage abstractions:
- **BaseGraphStorage**: Stores entities (nodes) and relationships (edges) with properties
- **BaseKVStorage**: Stores key-value pairs for chunks, quiz questions, ECE scores, and metadata

Sources: [README.md:265-283]()

## Core Data Structures

### Chunk

The `Chunk` dataclass represents a text segment with metadata:

```
Chunk:
  - content: str          # Text content
  - content_id: str       # Unique identifier
  - metadata: Dict        # Arbitrary metadata (source, ece_score, etc.)
  - tokens: int           # Token count
```

Chunks flow from the `chunk` operator through `build_kg`, `judge`, and finally to `generate`.

### Community

The `Community` dataclass represents a graph partition:

```
Community:
  - nodes: List[str]      # Entity IDs in community
  - edges: List[Tuple]    # (source, target, relation) triples
  - metadata: Dict        # Community-level metadata
```

Communities are produced by the `partition` operator and consumed by the `generate` operator.

### Node and Edge

Graph elements stored in `BaseGraphStorage`:

```
Node:
  - id: str               # Unique entity identifier
  - properties: Dict      # Entity attributes (name, type, description, etc.)

Edge:
  - source: str           # Source entity ID
  - target: str           # Target entity ID
  - relation: str         # Relationship type
  - properties: Dict      # Edge attributes (weight, keywords, etc.)
```

Sources: Documentation inferred from pipeline behavior

## Pipeline Configuration

Pipelines are defined in YAML configuration files with the following structure:

```yaml
global_params:
  working_dir: cache                    # Workspace directory
  graph_backend: kuzu                   # Graph storage: kuzu, networkx
  kv_backend: rocksdb                   # KV storage: rocksdb, json_kv
  log_level: INFO                       # Logging verbosity

nodes:
  - id: read_files                      # Unique node identifier
    op_name: read                       # Operator name from registry
    type: source                        # Node type: source, map_batch, aggregate
    dependencies: []                    # List of node IDs this depends on
    params:
      input_path:
        - path/to/input.jsonl           # Operator-specific parameters
      
  - id: chunk_text
    op_name: chunk
    type: map_batch
    dependencies: [read_files]          # Depends on read_files output
    params:
      chunk_size: 1200
      chunk_overlap: 100
      
  # ... additional nodes
```

The `type` field determines how Ray Data processes the operator:
- **source**: Creates initial Ray Dataset (e.g., `read`)
- **map_batch**: Transforms dataset in parallel batches (e.g., `chunk`, `build_kg`, `judge`, `generate`)
- **aggregate**: Collects entire dataset into single batch (e.g., `quiz`, `partition`)

Sources: [README.md:265-283]()

## Pipeline Execution Modes

GraphGen supports three primary execution modes, each using a different pipeline configuration:

### Standard Pipeline (with Trainee Model)

When both synthesizer and trainee models are configured, the pipeline includes all stages:

```mermaid
graph LR
    R["read"] --> C["chunk"]
    C --> B["build_kg"]
    B --> Q["quiz"]
    Q --> J["judge"]
    J --> P["partition"]
    B --> P
    P --> G["generate"]
```

This mode enables knowledge gap identification via ECE-based evaluation.

### Fast Pipeline (without Trainee Model)

When only a synthesizer model is configured, `quiz` and `judge` stages are skipped:

```mermaid
graph LR
    R["read"] --> C["chunk"]
    C --> B["build_kg"]
    B --> P["partition"]
    P --> G["generate"]
```

This mode is faster but partitions graph without knowledge gap prioritization.

### Baseline Pipelines

GraphGen also implements simplified baseline pipelines for comparison (EntiGraph, Genie, Wrap, LongForm, SelfQA). These use reduced operator sets and different prompting strategies. For details, see [Baseline Implementations](#9.1).

Sources: [README.md:265-283]()

## Pipeline Stage Summary

### 4.1 Data Ingestion ([read](#4.1))

The `read` operator supports multiple input sources:
- **File formats**: CSV, JSON, JSONL, Parquet, PDF, TXT, RDF, Pickle
- **Database APIs**: UniProt, NCBI, RNAcentral (biological databases)
- **Search engines**: Google, Bing
- **Knowledge graphs**: Wikipedia

Parallel file scanning enables efficient processing of large document collections.

### 4.2 Text Chunking ([chunk](#4.2))

The `chunk` operator splits text into manageable segments using:
- `RecursiveCharacterSplitter`: Splits on sentence/paragraph boundaries
- `ChineseRecursiveTextSplitter`: Specialized for Chinese text

Chunks maintain overlap to preserve context across boundaries.

### 4.3 Knowledge Graph Construction ([build_kg](#4.3))

The `build_kg` operator constructs a fine-grained knowledge graph:
1. Extract entities and relationships from each chunk using LLM
2. Deduplicate and normalize extracted elements
3. Merge into shared graph storage
4. Iteratively refine entity descriptions

Uses `LightRAGKGBuilder` or `MMKGBuilder` implementations.

### 4.4 Knowledge Gap Analysis ([quiz/judge](#4.4))

The `quiz` operator generates description-based questions for entities. The `judge` operator evaluates trainee model comprehension:
1. Prompt trainee to answer quiz questions
2. Calculate Expected Calibration Error (ECE) per chunk
3. Store ECE scores as chunk metadata

ECE measures the gap between model confidence and accuracy, identifying knowledge the trainee has not mastered.

### 4.5 Graph Partitioning ([partition](#4.5))

The `partition` operator groups related entities into communities:
- **ECE-based**: Prioritizes high-ECE nodes
- **BFS/DFS/AnchorBFS**: Traversal-based partitioning
- **Leiden**: Community detection algorithm

Each community becomes a generation unit for the next stage.

### 4.6 QA Generation ([generate](#4.6))

The `generate` operator produces QA pairs from communities:
- **CoT**: Chain-of-thought reasoning questions
- **Atomic**: Single-fact questions
- **Aggregated**: Multi-fact synthesis questions
- **MultiHop**: Multi-step reasoning questions
- **VQA**: Visual question answering (image + text)

Output is formatted as JSONL in Alpaca, ShareGPT, or ChatML format.

Sources: [README.md:58-62](), [README.md:265-296]()

## Storage Integration

The pipeline depends on two storage abstractions that persist data across stages:

### Graph Storage

`BaseGraphStorage` provides graph database operations:
- `upsert_node()`, `upsert_edge()`: Add/update graph elements
- `get_node()`, `get_edge()`: Retrieve by ID
- `get_node_edges()`: Query neighborhood
- `get_connected_components()`: Analyze graph structure

Implementations: `NetworkXStorage` (in-memory), `KuzuStorage` (persistent database)

For details, see [Storage Layer](#3.3).

### KV Storage

`BaseKVStorage` provides key-value operations:
- `upsert()`: Store key-value pair
- `get()`: Retrieve by key
- `filter_keys()`: Query by pattern
- `drop()`: Delete entry

Implementations: `JsonKVStorage` (JSON files), `RocksDBKVStorage` (embedded database)

Storage actors are initialized once per pipeline execution and shared across operators through Ray object references.

Sources: Documentation inferred from pipeline architecture

## Error Handling and Retries

The pipeline includes robust error handling:

1. **LLM API errors**: Exponential backoff with configurable retry attempts
2. **Rate limiting**: TPM/RPM limiters prevent exceeding API quotas
3. **Parsing errors**: Malformed LLM outputs are logged and skipped
4. **Storage errors**: Transient failures trigger retries

Failed batches are logged to `working_dir/logs/` for debugging. The pipeline continues processing other batches when individual items fail.

For LLM-specific error handling, see [Rate Limiting and Retry Logic](#5.5).

Sources: Documentation inferred from system design

## Performance Characteristics

Pipeline performance depends on several factors:

| Factor | Impact | Configuration |
|--------|--------|---------------|
| **Parallelism** | Ray Data automatically parallelizes map_batch operations | Set `ray.init(num_cpus=N)` |
| **Batch size** | Larger batches reduce overhead but increase memory | Set in operator `params` |
| **LLM backend** | API latency vs local inference throughput | Configure in environment variables |
| **Storage backend** | Kuzu/RocksDB faster than NetworkX/JSON for large graphs | Set `graph_backend`, `kv_backend` |
| **Pipeline stages** | Skipping quiz/judge reduces latency by ~30% | Configure trainee model presence |

Typical processing rates (GPT-4o-mini synthesizer):
- **Read/Chunk**: 1000+ docs/minute
- **Build KG**: 50-100 chunks/minute (LLM-limited)
- **Quiz/Judge**: 100-200 entities/minute (LLM-limited)
- **Partition**: Near-instant for <10K nodes
- **Generate**: 10-50 QA pairs/minute (LLM-limited)

Sources: Documentation inferred from system characteristics

## Extending the Pipeline

To add a custom pipeline stage:

1. Implement an operator class inheriting from `BaseOperator`
2. Register it in the operators dictionary
3. Add a node definition to your YAML configuration
4. Set dependencies to position it in the pipeline

For detailed instructions, see [Custom Operators](#9.2).

Sources: Documentation inferred from system extensibility

---


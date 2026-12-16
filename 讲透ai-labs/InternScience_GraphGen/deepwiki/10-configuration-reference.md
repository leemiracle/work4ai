<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/GraphGen · page 10 Configuration Reference · fetched 2026-11-19 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_zh.md](README_zh.md)
- [examples/generate/generate_aggregated_qa/generate_aggregated_from_hf.sh](examples/generate/generate_aggregated_qa/generate_aggregated_from_hf.sh)
- [examples/generate/generate_aggregated_qa/huggingface_config.yaml](examples/generate/generate_aggregated_qa/huggingface_config.yaml)
- [graphgen/engine.py](graphgen/engine.py)
- [graphgen/models/reader/__init__.py](graphgen/models/reader/__init__.py)
- [graphgen/models/reader/huggingface_reader.py](graphgen/models/reader/huggingface_reader.py)
- [graphgen/operators/read/read.py](graphgen/operators/read/read.py)
- [graphgen/run.py](graphgen/run.py)

</details>



This document provides a comprehensive reference for GraphGen's YAML configuration system. It details the structure of configuration files, all available parameters, their types, defaults, and usage patterns. For step-by-step configuration instructions, see [Configuration](#2.2). For detailed operator-specific parameters, see [Operator Parameters](#10.2). For underlying data type definitions, see [Data Types and Structures](#10.3).

## Overview

GraphGen uses YAML configuration files to define data processing pipelines. The Engine class parses these configurations and orchestrates distributed execution via Ray. Configuration files consist of two main sections: `global_params` for system-wide settings and `nodes` for defining the operator pipeline graph.

### Configuration Flow Architecture

```mermaid
flowchart TB
    YAML["YAML Config File<br/>(*.yaml)"]
    Env[".env File<br/>Environment Variables"]
    CLI["CLI Arguments<br/>(graphgen.run)"]
    
    subgraph Parsing["Configuration Parsing"]
        Loader["yaml.load()<br/>FullLoader"]
        ConfigClass["Config dataclass<br/>(graphgen.bases)"]
        GlobalParams["global_params dict"]
        NodesConfig["nodes: List[Node]"]
    end
    
    subgraph Engine["Engine Initialization<br/>(graphgen.engine.Engine)"]
        InitLLM["init_llm()<br/>Synthesizer & Trainee"]
        InitStorage["init_storage()<br/>KV & Graph Storage"]
        TopoSort["_topo_sort()<br/>Dependency Resolution"]
    end
    
    subgraph Execution["Operator Execution"]
        FilterKwargs["_filter_kwargs()<br/>Parameter Injection"]
        OpHandler["op_handler function<br/>(from operators dict)"]
        RayDataset["Ray Dataset<br/>map_batches()"]
    end
    
    YAML --> Loader
    Env --> InitLLM
    CLI --> Loader
    
    Loader --> ConfigClass
    ConfigClass --> GlobalParams
    ConfigClass --> NodesConfig
    
    GlobalParams --> Engine
    NodesConfig --> Engine
    
    Engine --> InitLLM
    Engine --> InitStorage
    Engine --> TopoSort
    
    TopoSort --> FilterKwargs
    FilterKwargs --> OpHandler
    OpHandler --> RayDataset
```

**Sources:** [graphgen/run.py:45-46](), [graphgen/engine.py:44-48](), [graphgen/engine.py:134-175](), [graphgen/engine.py:192-266]()

## YAML Configuration File Structure

Configuration files follow a strict hierarchical schema validated by the `Config` class. The root structure contains two required keys:

```yaml
global_params:
  # System-wide parameters
  working_dir: cache
  graph_backend: kuzu
  kv_backend: rocksdb

nodes:
  # List of operator nodes
  - id: node_1
    op_name: read
    type: source
    dependencies: []
    params: {}
    execution_params: {}
    save_output: false
```

### Configuration Schema Mapping

```mermaid
graph TB
    subgraph YAMLStructure["YAML File Structure"]
        Root["Root Object"]
        GP["global_params:<br/>working_dir, backends"]
        Nodes["nodes:<br/>List of node defs"]
    end
    
    subgraph PythonClasses["Python Class Hierarchy"]
        ConfigCls["Config<br/>(graphgen.bases.Config)"]
        GlobalDict["global_params: Dict[str, Any]"]
        NodeList["nodes: List[Node]"]
        NodeCls["Node<br/>(graphgen.bases.Node)"]
    end
    
    subgraph NodeAttributes["Node Attributes"]
        NodeId["id: str"]
        OpName["op_name: str"]
        NodeType["type: str"]
        Deps["dependencies: List[str]"]
        Params["params: Dict[str, Any]"]
        ExecParams["execution_params: Dict"]
        SaveOut["save_output: bool"]
    end
    
    Root --> GP
    Root --> Nodes
    
    GP -.maps to.-> GlobalDict
    Nodes -.maps to.-> NodeList
    NodeList -.contains.-> NodeCls
    
    ConfigCls --> GlobalDict
    ConfigCls --> NodeList
    
    NodeCls --> NodeId
    NodeCls --> OpName
    NodeCls --> NodeType
    NodeCls --> Deps
    NodeCls --> Params
    NodeCls --> ExecParams
    NodeCls --> SaveOut
```

**Sources:** [graphgen/engine.py:47-48](), [graphgen/run.py:45-46](), [examples/generate/generate_aggregated_qa/huggingface_config.yaml:1-84]()

## Global Parameters Reference

The `global_params` section defines system-wide configuration that applies to all operators. These parameters are automatically injected into operator constructors that declare them in their function signatures.

### Core Global Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `working_dir` | `str` | Yes | `"cache"` | Root directory for all intermediate files, logs, and outputs |
| `graph_backend` | `str` | Yes | `"kuzu"` | Graph database backend: `kuzu` or `networkx` |
| `kv_backend` | `str` | Yes | `"rocksdb"` | Key-value storage backend: `rocksdb` or `json_kv` |

### Global Parameters Usage Pattern

```mermaid
flowchart LR
    GlobalParams["global_params<br/>Dict[str, Any]"]
    
    subgraph ParameterInjection["Parameter Injection Logic"]
        FilterFunc["_filter_kwargs()<br/>(engine.py:193-221)"]
        InspectSig["inspect.signature()<br/>Get function params"]
        HasVarKw["Check for **kwargs"]
    end
    
    subgraph OperatorConstructor["Operator Constructor"]
        OpSig["Function signature<br/>def read(working_dir, kv_backend, ...)"]
        ValidKeys["Valid parameter names"]
        FinalKwargs["Final injected kwargs"]
    end
    
    GlobalParams --> FilterFunc
    FilterFunc --> InspectSig
    InspectSig --> HasVarKw
    HasVarKw --> ValidKeys
    ValidKeys --> FinalKwargs
    FinalKwargs --> OpSig
```

The `_filter_kwargs` function inspects each operator's signature and only passes global parameters that are explicitly declared or if the operator accepts `**kwargs`.

**Sources:** [graphgen/engine.py:193-221](), [graphgen/engine.py:227](), [examples/generate/generate_aggregated_qa/huggingface_config.yaml:1-4]()

### Storage Backend Configuration

```yaml
global_params:
  working_dir: cache
  
  # Graph database backend
  graph_backend: kuzu  # Options: kuzu, networkx
  
  # Key-value storage backend  
  kv_backend: rocksdb  # Options: rocksdb, json_kv
```

Storage backends are initialized during Engine construction via `_init_storage()` which scans operator requirements:

**Sources:** [graphgen/engine.py:89-113](), [README_zh.md:263-264]()

## Node Configuration Schema

Each node in the `nodes` list represents an operator in the processing pipeline. Nodes are executed in topologically sorted order based on their dependencies.

### Node Field Reference

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | `str` | Yes | Unique identifier for this node. Must be unique across all nodes in the pipeline. |
| `op_name` | `str` | Yes | Operator name from the `operators` registry (e.g., `read`, `chunk`, `build_kg`, `generate`) |
| `type` | `str` | Yes | Execution type: `source`, `map_batch`, or `aggregate` |
| `dependencies` | `List[str]` | Yes | List of node IDs that must complete before this node executes. Empty for source nodes. |
| `params` | `Dict[str, Any]` | No | Operator-specific parameters passed to the operator constructor |
| `execution_params` | `Dict[str, Any]` | No | Ray execution parameters (replicas, batch_size, compute_resources) |
| `save_output` | `bool` | No | If `true`, saves this node's output to disk as JSONL files |

### Node Types and Execution Patterns

```mermaid
graph TB
    subgraph SourceNode["type: source"]
        SourceDesc["Creates initial dataset<br/>No input dataset required<br/>Example: read operator"]
        SourceExec["Execution:<br/>op_handler(**params)<br/>Returns Ray Dataset"]
    end
    
    subgraph MapBatchNode["type: map_batch"]
        MapDesc["Transforms dataset in parallel<br/>Processes batches independently<br/>Examples: chunk, build_kg, generate"]
        MapExec["Execution:<br/>input_ds.map_batches(op_handler)<br/>ActorPoolStrategy with replicas"]
    end
    
    subgraph AggregateNode["type: aggregate"]
        AggDesc["Processes entire dataset at once<br/>Requires all data in memory<br/>Example: partition operator"]
        AggExec["Execution:<br/>input_ds.repartition(1).map_batches()<br/>Single actor, batch_size=None"]
    end
    
    SourceDesc --> SourceExec
    MapDesc --> MapExec
    AggDesc --> AggExec
```

**Sources:** [graphgen/engine.py:229-266](), [examples/generate/generate_aggregated_qa/huggingface_config.yaml:7-84]()

### Node Configuration Example

```yaml
nodes:
  # Source node - creates initial dataset
  - id: read_files
    op_name: read
    type: source
    dependencies: []
    params:
      input_path:
        - examples/input_examples/jsonl_demo.jsonl
      allowed_suffix: [json, jsonl, txt, pdf]
      recursive: true
      read_nums: 1000
  
  # Map batch node - parallel processing
  - id: chunk_documents
    op_name: chunk
    type: map_batch
    dependencies:
      - read_files
    execution_params:
      replicas: 4
      batch_size: 128
    params:
      chunk_size: 1024
      chunk_overlap: 100
  
  # Aggregate node - processes entire dataset
  - id: partition
    op_name: partition
    type: aggregate
    dependencies:
      - judge
    params:
      method: ece
      method_params:
        max_units_per_community: 20
```

**Sources:** [examples/generate/generate_aggregated_qa/huggingface_config.yaml:6-84]()

## Execution Parameters

The `execution_params` field controls Ray's distributed execution behavior for map_batch and aggregate nodes. These parameters are processed by the Engine's `_execute_node` method.

### Execution Parameters Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `replicas` | `int` | `1` | Number of parallel actor instances for processing. Higher values enable more parallelism. |
| `batch_size` | `int` or `"default"` | `"default"` | Number of records per batch passed to operator. `"default"` lets Ray decide. |
| `compute_resources` | `Dict[str, float]` | `{}` | Resource requirements per actor |
| `compute_resources.num_gpus` | `float` | `0` | Number of GPUs allocated per actor instance |

### Execution Parameter Flow

```mermaid
flowchart TB
    NodeConfig["Node Configuration<br/>execution_params"]
    
    subgraph ExecutionLogic["Engine._execute_node()"]
        ExtractParams["Extract execution_params<br/>(line 237-243)"]
        Replicas["replicas = params.get('replicas', 1)"]
        BatchSize["batch_size = params.get('batch_size', 'default')"]
        Resources["compute_resources = params.get('compute_resources', {})"]
    end
    
    subgraph RayExecution["Ray Dataset Execution"]
        MapBatches["ds.map_batches(op_handler)"]
        ActorPool["ActorPoolStrategy<br/>min_size=1, max_size=replicas"]
        GPUAlloc["num_gpus = resources.get('num_gpus', 0)"]
    end
    
    NodeConfig --> ExtractParams
    ExtractParams --> Replicas
    ExtractParams --> BatchSize
    ExtractParams --> Resources
    
    Replicas --> ActorPool
    BatchSize --> MapBatches
    Resources --> GPUAlloc
    
    ActorPool --> MapBatches
    GPUAlloc --> MapBatches
```

**Sources:** [graphgen/engine.py:237-266](), [examples/generate/generate_aggregated_qa/huggingface_config.yaml:24-26]()

### Example: High-Parallelism Configuration

```yaml
- id: build_kg
  op_name: build_kg
  type: map_batch
  dependencies:
    - chunk_documents
  execution_params:
    replicas: 8          # 8 parallel actors
    batch_size: 64       # Process 64 records per batch
    compute_resources:
      num_gpus: 0.25     # 1/4 GPU per actor (4 actors per GPU)
```

**Sources:** [graphgen/engine.py:257-266]()

## Operator-Specific Parameters

The `params` field contains parameters specific to each operator. These are passed directly to the operator's constructor via `fn_constructor_kwargs`.

### Read Operator Parameters

```yaml
- id: read_files
  op_name: read
  type: source
  params:
    input_path: ["path/to/files"]           # File paths or HuggingFace URIs
    allowed_suffix: [json, jsonl, txt, pdf] # File types to process
    recursive: true                          # Scan directories recursively
    read_nums: null                          # Limit number of documents (null = unlimited)
    parallelism: 4                           # Parallel file scanning workers
```

#### HuggingFace Dataset URI Format

```yaml
params:
  input_path:
    - "huggingface://dataset_name:subset:split"
    # Examples:
    - "huggingface://wikitext:wikitext-103-v1:train"
  text_column: text     # Column containing text data
  cache_dir: /path/to/cache  # Optional cache directory
```

**Sources:** [graphgen/operators/read/read.py:152-177](), [examples/generate/generate_aggregated_qa/huggingface_config.yaml:11-17](), [graphgen/models/reader/huggingface_reader.py:53-72]()

### Chunk Operator Parameters

```yaml
- id: chunk_documents
  op_name: chunk
  type: map_batch
  params:
    chunk_size: 1024      # Maximum characters per chunk
    chunk_overlap: 100     # Character overlap between chunks
    splitter_type: recursive  # Splitter: recursive or chinese_recursive
```

**Sources:** [examples/generate/generate_aggregated_qa/huggingface_config.yaml:27-28]()

### Build KG Operator Parameters

```yaml
- id: build_kg
  op_name: build_kg
  type: map_batch
  params:
    kg_builder: lightrag  # KG builder type: lightrag or mmkg
    max_loop: 3           # Max extraction refinement iterations
    summarize_long_text: true  # Summarize lengthy descriptions
```

### Quiz Operator Parameters

```yaml
- id: quiz
  op_name: quiz
  type: map_batch
  params:
    quiz_samples: 2       # Number of quiz questions per entity/relation
    generator_type: quiz  # Generator type for quiz questions
```

**Sources:** [examples/generate/generate_aggregated_qa/huggingface_config.yaml:47-48]()

### Partition Operator Parameters

```yaml
- id: partition
  op_name: partition
  type: aggregate
  params:
    method: ece           # Partitioning method: bfs, dfs, leiden, ece, anchor_bfs
    method_params:
      max_units_per_community: 20     # Max entities per community
      min_units_per_community: 5      # Min entities per community  
      max_tokens_per_community: 10240 # Max token budget
      unit_sampling: max_loss         # Sampling: random, max_loss
```

**Sources:** [examples/generate/generate_aggregated_qa/huggingface_config.yaml:64-70]()

### Generate Operator Parameters

```yaml
- id: generate
  op_name: generate
  type: map_batch
  params:
    method: aggregated    # Generation method: atomic, aggregated, cot, multi_hop, vqa
    data_format: ChatML   # Output format: ChatML, Alpaca, ShareGPT
    num_samples: 1        # QA pairs per community
```

**Sources:** [examples/generate/generate_aggregated_qa/huggingface_config.yaml:82-83]()

## Output Configuration

The `save_output` field controls whether a node's output is persisted to disk. When enabled, outputs are written as JSONL files with a structured naming convention.

### Output File Naming Pattern

```mermaid
flowchart LR
    SaveOutput["save_output: true"]
    
    subgraph FilenameGen["NodeFilenameProvider"]
        Pattern["Format:<br/>{node_id}_{write_uuid}_{task_idx:06d}_{block_idx:06d}.jsonl"]
        Example["Example:<br/>generate_1735123456_000001_000000.jsonl"]
    end
    
    subgraph OutputDir["Output Directory Structure"]
        WorkDir["working_dir/output/{unique_id}/"]
        NodeDir["{node_id}/"]
        Files["*.jsonl files"]
    end
    
    SaveOutput --> Pattern
    Pattern --> Example
    Example --> WorkDir
    WorkDir --> NodeDir
    NodeDir --> Files
```

**Sources:** [graphgen/engine.py:19-40](), [graphgen/engine.py:276-302]()

### Example: Saving Final Output

```yaml
- id: generate
  op_name: generate
  type: map_batch
  dependencies:
    - partition
  save_output: true  # Saves output to working_dir/output/{timestamp}/generate/
  params:
    method: aggregated
    data_format: ChatML
```

**Sources:** [examples/generate/generate_aggregated_qa/huggingface_config.yaml:80](), [graphgen/engine.py:276-291]()

## Environment Variables

In addition to YAML configuration, GraphGen uses environment variables for LLM backend configuration. These are loaded from `.env` files via `dotenv`.

### LLM Backend Environment Variables

```bash
# Tokenizer (optional)
TOKENIZER_MODEL=Qwen/Qwen2.5-7B-Instruct

# Synthesizer LLM (used for KG building and QA generation)
SYNTHESIZER_BACKEND=openai_api  # Backend type
SYNTHESIZER_MODEL=gpt-4o-mini   # Model name
SYNTHESIZER_BASE_URL=https://api.openai.com/v1
SYNTHESIZER_API_KEY=sk-...

# Trainee LLM (used for comprehension testing)
TRAINEE_BACKEND=openai_api
TRAINEE_MODEL=gpt-4o-mini
TRAINEE_BASE_URL=https://api.openai.com/v1
TRAINEE_API_KEY=sk-...
```

### Supported Backend Types

| Backend Value | Description | Required Variables |
|---------------|-------------|-------------------|
| `openai_api` | OpenAI-compatible API | `*_MODEL`, `*_BASE_URL`, `*_API_KEY` |
| `azure_openai_api` | Azure OpenAI | `*_MODEL`, `*_BASE_URL`, `*_API_KEY`, `*_API_VERSION` |
| `ollama_api` | Ollama API server | `*_MODEL`, `*_BASE_URL` |
| `http_api` | Generic HTTP API | `*_MODEL`, `*_BASE_URL`, `*_API_KEY` |
| `huggingface` | Local HF Transformers | `*_MODEL` |
| `sglang` | SGLang server | `*_MODEL`, `*_TP_SIZE`, `*_NUM_GPUS` |
| `vllm` | vLLM server | `*_MODEL`, `*_NUM_GPUS` |

**Sources:** [README_zh.md:195-254](), [graphgen/run.py:14](), [graphgen/engine.py:85-87]()

## Complete Configuration Examples

### Example 1: Aggregated QA Generation from HuggingFace

```yaml
global_params:
  working_dir: cache
  graph_backend: networkx
  kv_backend: json_kv

nodes:
  - id: read_hf_dataset
    op_name: read
    type: source
    dependencies: []
    params:
      input_path:
        - huggingface://wikitext:wikitext-103-v1:train
      text_column: text

  - id: chunk_documents
    op_name: chunk
    type: map_batch
    dependencies:
      - read_hf_dataset
    execution_params:
      replicas: 4
    params:
      chunk_size: 1024
      chunk_overlap: 100

  - id: build_kg
    op_name: build_kg
    type: map_batch
    dependencies:
      - chunk_documents
    execution_params:
      replicas: 1
      batch_size: 128

  - id: quiz
    op_name: quiz
    type: map_batch
    dependencies:
      - build_kg
    execution_params:
      replicas: 1
      batch_size: 128
    params:
      quiz_samples: 2

  - id: judge
    op_name: judge
    type: map_batch
    dependencies:
      - quiz
    execution_params:
      replicas: 1
      batch_size: 128

  - id: partition
    op_name: partition
    type: aggregate
    dependencies:
      - judge
    params:
      method: ece
      method_params:
        max_units_per_community: 20
        min_units_per_community: 5
        max_tokens_per_community: 10240
        unit_sampling: max_loss

  - id: generate
    op_name: generate
    type: map_batch
    dependencies:
      - partition
    execution_params:
      replicas: 1
      batch_size: 128
    save_output: true
    params:
      method: aggregated
      data_format: ChatML
```

**Sources:** [examples/generate/generate_aggregated_qa/huggingface_config.yaml:1-84]()

### Example 2: Minimal Local File Processing

```yaml
global_params:
  working_dir: cache
  graph_backend: kuzu
  kv_backend: rocksdb

nodes:
  - id: read_files
    op_name: read
    type: source
    dependencies: []
    params:
      input_path:
        - examples/input_examples/jsonl_demo.jsonl

  - id: chunk_documents
    op_name: chunk
    type: map_batch
    dependencies:
      - read_files
    params:
      chunk_size: 512
      chunk_overlap: 50

  - id: build_kg
    op_name: build_kg
    type: map_batch
    dependencies:
      - chunk_documents

  - id: generate
    op_name: generate
    type: map_batch
    dependencies:
      - build_kg
    save_output: true
    params:
      method: atomic
      data_format: Alpaca
```

**Sources:** [README_zh.md:260-276]()

## Configuration Validation and Error Handling

The Engine performs several validation checks during initialization and execution:

### Validation Checks

```mermaid
flowchart TB
    ConfigLoad["Load YAML Config"]
    
    subgraph Validation["Validation Steps"]
        CheckNodes["Check all nodes have valid op_name"]
        CheckDeps["Verify dependencies exist"]
        CheckCycle["Detect circular dependencies"]
        CheckType["Validate node types"]
    end
    
    subgraph Errors["Error Conditions"]
        MissingOp["ValueError:<br/>Operator not found"]
        MissingDep["ValueError:<br/>Dependency node not defined"]
        CycleError["ValueError:<br/>Configuration contains cycles"]
    end
    
    ConfigLoad --> CheckNodes
    CheckNodes --> CheckDeps
    CheckDeps --> CheckCycle
    CheckCycle --> CheckType
    
    CheckNodes -.invalid.-> MissingOp
    CheckDeps -.invalid.-> MissingDep
    CheckCycle -.invalid.-> CycleError
```

**Sources:** [graphgen/engine.py:134-175](), [graphgen/engine.py:223-224]()

### Common Configuration Errors

| Error Message | Cause | Solution |
|---------------|-------|----------|
| `Operator {op_name} not found for node {node_id}` | Invalid `op_name` value | Use valid operator name from `operators` registry |
| `The dependency node id {dep_id} of node {node_id} is not defined` | Dependency references non-existent node | Ensure dependency node is defined in config |
| `The configuration contains cycles` | Circular dependency detected | Review dependencies to eliminate cycles |
| `Node {node_id} output path is empty` | No data produced by node | Check operator logic and input data |

**Sources:** [graphgen/engine.py:148-151](), [graphgen/engine.py:169-173](), [graphgen/engine.py:223-224](), [graphgen/engine.py:298-302]()

---


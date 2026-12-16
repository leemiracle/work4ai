<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/GraphGen · page 11 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgen/bases/__init__.py](graphgen/bases/__init__.py)
- [graphgen/bases/base_operator.py](graphgen/bases/base_operator.py)
- [graphgen/models/__init__.py](graphgen/models/__init__.py)
- [graphgen/models/evaluator/kg/structure_evaluator.py](graphgen/models/evaluator/kg/structure_evaluator.py)
- [graphgen/models/reader/csv_reader.py](graphgen/models/reader/csv_reader.py)
- [graphgen/models/reader/json_reader.py](graphgen/models/reader/json_reader.py)
- [graphgen/models/reader/parquet_reader.py](graphgen/models/reader/parquet_reader.py)
- [graphgen/models/reader/pdf_reader.py](graphgen/models/reader/pdf_reader.py)
- [graphgen/models/reader/rdf_reader.py](graphgen/models/reader/rdf_reader.py)
- [graphgen/models/reader/txt_reader.py](graphgen/models/reader/txt_reader.py)
- [graphgen/operators/__init__.py](graphgen/operators/__init__.py)
- [graphgen/operators/chunk/chunk_service.py](graphgen/operators/chunk/chunk_service.py)
- [graphgen/utils/device.py](graphgen/utils/device.py)

</details>



This section provides technical API documentation for GraphGen's core interfaces, initialization patterns, and execution engine. It serves as a reference for developers using GraphGen programmatically or extending the framework.

**Scope**: This page documents the main API entry points including the `Engine` class, initialization functions (`init_llm`, `init_storage`), configuration objects, and abstract base interfaces. For detailed data type specifications, see [Data Types and Structures](#10.1). For utility functions, see [Utility Functions](#10.2).

---

## API Organization

GraphGen's public API is organized into three layers:

1. **Execution API**: The `Engine` class and `run` function for executing pipelines defined as DAGs
2. **Initialization API**: Factory functions `init_llm()` and `init_storage()` for creating Ray actors
3. **Extension API**: Abstract base classes (`BaseGraphStorage`, `BaseKVStorage`, `BasePartitioner`, `BaseGenerator`, etc.) for implementing custom components

The design uses Ray for distributed execution, with all LLM and storage backends wrapped as Ray actors for parallel processing. Components communicate through standardized interfaces defined by abstract base classes.

---

## Engine Execution API

The `Engine` class is the primary entry point for executing GraphGen pipelines. It constructs a DAG from configuration, initializes Ray actors for LLMs and storage, and orchestrates distributed execution.

### Engine Class

```mermaid
classDiagram
    class Engine {
        +Config config
        +dict global_params
        +dict functions
        +dict datasets
        +dict llm_actors
        +dict storage_actors
        +__init__(config, functions, ray_init_kwargs)
        +execute(initial_ds) dict
        -_init_llms()
        -_init_storage()
        -_scan_storage_requirements() tuple
        -_topo_sort(nodes) list
        -_get_input_dataset(node, initial_ds) Dataset
        -_execute_node(node, initial_ds)
    }
    
    class Config {
        +list nodes
        +dict global_params
    }
    
    class Node {
        +str id
        +str op_name
        +str type
        +list dependencies
        +dict params
        +dict execution_params
        +bool save_output
    }
    
    Engine --> Config
    Config --> Node
```

**Constructor**: `Engine(config: dict, functions: dict, **ray_init_kwargs)`

Parameters:
- `config`: Dictionary containing `nodes` (list of Node definitions) and `global_params` (pipeline configuration)
- `functions`: Dictionary mapping operator names to callable implementations (typically the `operators` registry)
- `ray_init_kwargs`: Optional Ray initialization parameters passed to `ray.init()`

**Key Methods**:

| Method | Description | Returns |
|--------|-------------|---------|
| `execute(initial_ds)` | Execute the DAG starting from an initial Ray Dataset | `Dict[str, ray.data.Dataset]` mapping node IDs to output datasets |
| `_init_llms()` | Initialize Synthesizer and Trainee LLM actors using `init_llm()` | None |
| `_init_storage()` | Scan DAG for storage requirements and create KV/Graph actors | None |
| `_topo_sort(nodes)` | Topologically sort nodes based on dependencies | `List[Node]` |

**Execution Flow**:
1. Parse configuration into `Config` object containing `Node` instances
2. Initialize Ray if not already initialized, propagating environment variables
3. Call `_init_llms()` to create `Actor_LLM_synthesizer` and `Actor_LLM_trainee`
4. Call `_init_storage()` to create `Actor_KV_{namespace}` and `Actor_Graph_{namespace}` actors
5. Topologically sort nodes to determine execution order
6. Execute each node by calling its operator function with filtered parameters
7. Return datasets from nodes with `save_output=True`

**Node Types and Execution**:

| Node Type | Ray Data Operation | Use Case |
|-----------|-------------------|----------|
| `source` | Direct call, no input dataset | Data ingestion (e.g., `read` operator) |
| `map` | `dataset.map(func)` | Row-wise transformation |
| `filter` | `dataset.filter(func)` | Row filtering |
| `flatmap` | `dataset.flat_map(func)` | One-to-many row expansion |
| `map_batch` | `dataset.map_batches(Class)` | Batch processing with stateful actor |
| `aggregate` | `dataset.repartition(1).map_batches(Class)` | Global aggregation (single partition) |

Sources: [graphgen/engine.py:17-276]()

### Run Function

The `main()` function in `graphgen/run.py` provides a command-line interface to the Engine:

```python
def main():
    # Parse config from YAML
    # Create working directory and logger
    # Initialize Engine with config and operators
    # Execute pipeline with empty initial dataset
    # Save results to output directory
```

**Output Format**: Results are written as JSONL files with naming pattern:
```
{node_id}_{write_uuid}_{task_index:06d}_{block_index:06d}.jsonl
```

This is implemented by the `NodeFilenameProvider` class in [graphgen/run.py:35-56]().

Sources: [graphgen/run.py:59-116]()

### Configuration Objects

**Config Dataclass**: Parsed from YAML configuration files, containing:
- `nodes: List[Node]` - Pipeline DAG definitions
- `global_params: dict` - Shared parameters like `working_dir`, `kv_backend`, `graph_backend`

**Node Dataclass**: Represents a single pipeline stage:
- `id: str` - Unique node identifier
- `op_name: str` - Operator name from registry (e.g., "read", "chunk", "build_kg")
- `type: str` - Execution type ("source", "map", "filter", "flatmap", "map_batch", "aggregate")
- `dependencies: List[str]` - List of node IDs this node depends on
- `params: dict` - Operator-specific parameters
- `execution_params: dict` - Ray execution parameters (`replicas`, `batch_size`, `compute_resources`)
- `save_output: bool` - Whether to materialize and save this node's output

Sources: [graphgen/bases/__init__.py](), [graphgen/engine.py:18-22]()

---

## Initialization API

GraphGen provides factory functions for creating LLM and storage Ray actors. These functions handle backend selection, actor lifecycle, and proxy creation.

### LLM Initialization

**Function**: `init_llm(model_type: str) -> Optional[BaseLLMWrapper]`

Creates a Ray actor wrapping an LLM client and returns a proxy for remote invocation.

**Parameters**:
- `model_type`: Either "synthesizer" or "trainee"

**Configuration**: Reads environment variables with prefix `SYNTHESIZER_*` or `TRAINEE_*`:
- `{PREFIX}_BACKEND`: Backend type ("openai_api", "ollama_api", "http_api", "azure_openai_api", "huggingface", "sglang", "vllm")
- `{PREFIX}_MODEL`: Model identifier
- `{PREFIX}_API_KEY`: API key (for API backends)
- `{PREFIX}_BASE_URL`: API endpoint (for API backends)
- `{PREFIX}_NUM_GPUS`: Number of GPUs to allocate to actor
- Additional backend-specific parameters

**Actor Creation**:

```mermaid
graph LR
    init_llm["init_llm(model_type)"]
    load_env["_load_env_group(prefix)"]
    factory["LLMFactory.create_llm()"]
    actor["LLMServiceActor"]
    proxy["LLMServiceProxy"]
    
    init_llm --> load_env
    load_env --> factory
    factory --> actor
    actor --> proxy
    
    actor -.actor_name.-> name["Actor_LLM_{model_type}"]
    proxy -.methods.-> methods["generate_answer()<br/>generate_topk_per_token()<br/>generate_inputs_prob()"]
```

**Return Value**: 
- `LLMServiceProxy` instance implementing `BaseLLMWrapper` interface
- `None` if no configuration found for the model type

**Actor Lifecycle**: Actors are created with `get_if_exists=True`, so multiple calls with the same `model_type` return the same actor instance. Actor name: `Actor_LLM_{model_type}`.

Sources: [graphgen/common/init_llm.py:163-176](), [graphgen/common/init_llm.py:108-148]()

### Storage Initialization

**Function**: `init_storage(backend: str, working_dir: str, namespace: str) -> Union[BaseKVStorage, BaseGraphStorage]`

Creates a Ray actor wrapping a storage backend and returns a proxy for remote invocation.

**Parameters**:
- `backend`: Storage backend type ("json_kv", "rocksdb", "networkx", "kuzu")
- `working_dir`: Root directory for persistent storage
- `namespace`: Logical partition identifier for workspace isolation

**Backend Selection**:

| Backend | Storage Type | Actor Class | Proxy Class |
|---------|-------------|-------------|-------------|
| `json_kv` | Key-Value | `KVStorageActor` | `RemoteKVStorageProxy` |
| `rocksdb` | Key-Value | `KVStorageActor` | `RemoteKVStorageProxy` |
| `networkx` | Graph | `GraphStorageActor` | `RemoteGraphStorageProxy` |
| `kuzu` | Graph | `GraphStorageActor` | `RemoteGraphStorageProxy` |

**Actor Creation Flow**:

```mermaid
graph TB
    init_storage["init_storage(backend, working_dir, namespace)"]
    factory["StorageFactory.create_storage()"]
    
    subgraph "KV Backends"
        kv_actor["KVStorageActor"]
        json_kv["JsonKVStorage"]
        rocksdb["RocksDBKVStorage"]
    end
    
    subgraph "Graph Backends"
        graph_actor["GraphStorageActor"]
        networkx["NetworkXStorage"]
        kuzu["KuzuStorage"]
    end
    
    kv_proxy["RemoteKVStorageProxy"]
    graph_proxy["RemoteGraphStorageProxy"]
    
    init_storage --> factory
    factory --> kv_actor
    factory --> graph_actor
    
    kv_actor --> json_kv
    kv_actor --> rocksdb
    graph_actor --> networkx
    graph_actor --> kuzu
    
    kv_actor --> kv_proxy
    graph_actor --> graph_proxy
```

**Actor Lifecycle**: Actors are created with `get_if_exists=True` and named:
- KV actors: `Actor_KV_{namespace}`
- Graph actors: `Actor_Graph_{namespace}`

Multiple calls with the same backend and namespace return the same actor instance.

**Proxy Methods**: Proxies implement the full `BaseKVStorage` or `BaseGraphStorage` interface, forwarding all method calls to the remote actor using `ray.get()`.

Sources: [graphgen/common/init_storage.py:252-285](), [graphgen/common/init_storage.py:8-53](), [graphgen/common/init_storage.py:55-137]()

---

## Abstract Base Interfaces

GraphGen defines several abstract interfaces that components must implement. This enables pluggable backends and algorithms while maintaining a consistent API.

### Storage Abstractions

```mermaid
classDiagram
    class StorageNameSpace {
        +str working_dir
        +str namespace
        +index_done_callback()
        +query_done_callback()
    }
    
    class BaseKVStorage {
        <<abstract>>
        +all_keys() list
        +get_by_id(id) Any
        +get_by_ids(ids, fields) list
        +get_all() dict
        +filter_keys(data) set
        +upsert(data)
        +drop()
        +reload()
    }
    
    class BaseGraphStorage {
        <<abstract>>
        +is_directed() bool
        +has_node(node_id) bool
        +has_edge(source, target) bool
        +node_degree(node_id) int
        +get_all_node_degrees() dict
        +get_node(node_id) dict
        +update_node(node_id, data)
        +get_all_nodes() list
        +get_node_count() int
        +get_edge(source, target) dict
        +update_edge(source, target, data)
        +get_all_edges() list
        +get_edge_count() int
        +get_node_edges(source) list
        +upsert_node(node_id, data)
        +upsert_edge(source, target, data)
        +delete_node(node_id)
        +get_connected_components(undirected) list
        +reload()
    }
    
    class RemoteKVStorageProxy {
        +ActorHandle actor
    }
    
    class RemoteGraphStorageProxy {
        +ActorHandle actor
    }
    
    StorageNameSpace <|-- BaseKVStorage
    StorageNameSpace <|-- BaseGraphStorage
    BaseKVStorage <|-- RemoteKVStorageProxy
    BaseGraphStorage <|-- RemoteGraphStorageProxy
```

**BaseKVStorage**: Generic key-value storage interface for storing chunks, documents, and intermediate results. All methods are synchronous from the caller's perspective (proxies use `ray.get()` internally).

**BaseGraphStorage**: Graph database interface for knowledge graph storage and querying. Supports CRUD operations, graph traversal, and analysis methods like connected components. All node/edge data is represented as tuples with metadata dictionaries (see [Data Types and Structures](#10.1)).

**Namespace Pattern**: Both interfaces extend `StorageNameSpace`, providing workspace isolation through the `namespace` parameter. This allows multiple independent storage instances in the same `working_dir`.

Sources: [graphgen/bases/base_storage.py:8-136](), [graphgen/common/init_storage.py:139-250]()

### LLM Wrapper Interface

```mermaid
classDiagram
    class BaseLLMWrapper {
        <<abstract>>
        +Tokenizer tokenizer
        +generate_answer(text, history, **extra) str
        +generate_topk_per_token(text, history, **extra) list
        +generate_inputs_prob(text, history, **extra) list
        +count_tokens(text, **extra) int
    }
    
    class LLMServiceProxy {
        +ActorHandle actor_handle
        +Tokenizer tokenizer
        +generate_answer(text, history, **extra) str
        +generate_topk_per_token(text, history, **extra) list
        +generate_inputs_prob(text, history, **extra) list
    }
    
    class LLMServiceActor {
        +str backend
        +BaseLLMWrapper llm_instance
        +generate_answer(text, history, **extra) str
        +generate_topk_per_token(text, history, **extra) list
        +generate_inputs_prob(text, history, **extra) list
        +ready() bool
    }
    
    BaseLLMWrapper <|-- LLMServiceProxy
    LLMServiceProxy --> LLMServiceActor
```

**BaseLLMWrapper**: Abstract interface for LLM clients. All implementations provide:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `generate_answer(text, history, **extra)` | Generate text completion | `str` |
| `generate_topk_per_token(text, history, **extra)` | Get top-k token probabilities per position | `list` |
| `generate_inputs_prob(text, history, **extra)` | Get token probabilities for input sequence | `list` |
| `count_tokens(text, **extra)` | Count tokens in text using tokenizer | `int` |

**LLMServiceProxy**: Implements `BaseLLMWrapper` by forwarding calls to a Ray actor. Maintains a local `Tokenizer` instance for `count_tokens()` to avoid remote calls.

**LLMServiceActor**: Ray actor wrapper that instantiates the actual backend client (`OpenAIClient`, `OllamaClient`, `HTTPClient`, `HuggingFaceWrapper`, `SGLangWrapper`, `VLLMWrapper`) based on the `backend` parameter.

Sources: [graphgen/bases/base_llm.py](), [graphgen/common/init_llm.py:71-106](), [graphgen/common/init_llm.py:10-69]()

### Partitioner Interface

```mermaid
classDiagram
    class BasePartitioner {
        <<abstract>>
        +partition(g, **kwargs) Iterable
        +community2batch(comm, g)$ tuple
        +_build_adjacency_list(nodes, edges)$ tuple
    }
    
    class BFSPartitioner {
        +partition(g, max_units_per_community) Iterable
    }
    
    class DFSPartitioner {
        +partition(g, max_units_per_community) Iterable
    }
    
    class ECEPartitioner {
        -_sort_units(units, unit_sampling)$ list
        +partition(g, max_units_per_community, unit_sampling) Iterable
    }
    
    class LeidenPartitioner {
        -_run_leiden(nodes, edges, use_lcc, random_seed)$ dict
        -_split_communities(node2cid, max_size)$ dict
        +partition(g, max_size, use_lcc, random_seed) List
    }
    
    class AnchorBFSPartitioner {
        -str anchor_type
        -set anchor_ids
        -_pick_anchor_ids(nodes) set
        -_grow_community(seed, adj, max_units, used_n, used_e)$ tuple
        +partition(g, max_units_per_community) Iterable
    }
    
    BasePartitioner <|-- BFSPartitioner
    BFSPartitioner <|-- ECEPartitioner
    BFSPartitioner <|-- AnchorBFSPartitioner
    BasePartitioner <|-- DFSPartitioner
    BasePartitioner <|-- LeidenPartitioner
```

**BasePartitioner**: Abstract interface for graph partitioning algorithms. All partitioners:
- Accept a `BaseGraphStorage` instance via the `partition()` method
- Return an iterable of `Community` objects (see [Data Types and Structures](#10.1))
- Provide static helper methods for adjacency list construction and community-to-batch conversion

**Key Methods**:
- `partition(g, **kwargs)`: Main partitioning logic, yields `Community` instances
- `community2batch(comm, g)`: Static method to convert a `Community` to `(nodes_data, edges_data)` tuples
- `_build_adjacency_list(nodes, edges)`: Static helper for building adjacency list from node/edge tuples

**Implementation Pattern**: Partitioners typically:
1. Fetch all nodes and edges from storage using `g.get_all_nodes()` and `g.get_all_edges()`
2. Build adjacency list representation
3. Apply partitioning algorithm (BFS, DFS, Leiden, etc.)
4. Yield `Community` objects grouping nodes and edges

Sources: [graphgen/bases/base_partitioner.py:1-70]()

### Generator Interface

```mermaid
classDiagram
    class BaseGenerator {
        <<abstract>>
        +str mode
        +BaseLLMWrapper synthesizer
        +str language
        +dict params
        +generate(batch) dict
        +batch_generate(batches) list
    }
    
    class AtomicGenerator {
        +generate(batch) dict
    }
    
    class AggregatedGenerator {
        +generate(batch) dict
    }
    
    class CoTGenerator {
        +generate(batch) dict
    }
    
    class MultiHopGenerator {
        +generate(batch) dict
    }
    
    class VQAGenerator {
        +generate(batch) dict
    }
    
    BaseGenerator <|-- AtomicGenerator
    BaseGenerator <|-- AggregatedGenerator
    BaseGenerator <|-- CoTGenerator
    BaseGenerator <|-- MultiHopGenerator
    BaseGenerator <|-- VQAGenerator
```

**BaseGenerator**: Abstract interface for QA generation strategies. All generators:
- Receive batches of `(nodes_data, edges_data)` tuples from partitioners
- Use the `synthesizer` LLM to generate question-answer pairs
- Return dictionaries with fields like `question`, `answer`, `context`
- Support batch generation via `batch_generate()` method

**Generation Flow**:
1. Receive node/edge batch from partitioner output
2. Format context from node descriptions and edge relationships
3. Construct prompt using language-specific templates
4. Call `synthesizer.generate_answer()` to generate QA pairs
5. Parse and validate output
6. Return structured dictionary

**Common Parameters**:
- `mode: str` - Generator type identifier
- `synthesizer: BaseLLMWrapper` - LLM instance for generation
- `language: str` - Language for prompts ("en" or "zh")
- `params: dict` - Generator-specific configuration

Sources: [graphgen/bases/base_generator.py](), [graphgen/models/generator/]()

---

## Parameter Filtering in Engine

The Engine automatically filters parameters passed to operators based on their function signatures. This allows global parameters to be shared across operators while also supporting operator-specific parameters.

### Parameter Resolution Strategy

```mermaid
graph TB
    subgraph "Configuration"
        global_params["global_params<br/>(working_dir, kv_backend, etc.)"]
        node_params["node.params<br/>(operator-specific)"]
    end
    
    subgraph "Filtering Logic"
        inspect_sig["inspect.signature(operator)"]
        valid_keys["Extract valid parameter names"]
        check_var_kw["Check for **kwargs"]
    end
    
    subgraph "Parameter Assembly"
        add_global["Add global params<br/>if in signature"]
        add_node["Add node params<br/>if in signature or **kwargs"]
        final_kwargs["final_kwargs"]
    end
    
    subgraph "Execution"
        call_op["operator(**final_kwargs)"]
    end
    
    global_params --> add_global
    node_params --> add_node
    
    inspect_sig --> valid_keys
    inspect_sig --> check_var_kw
    
    valid_keys --> add_global
    valid_keys --> add_node
    check_var_kw --> add_node
    
    add_global --> final_kwargs
    add_node --> final_kwargs
    final_kwargs --> call_op
```

**Filter Function**: [graphgen/engine.py:167-195]()

The `_filter_kwargs()` helper function:
1. Inspects the operator's signature using `inspect.signature()`
2. Checks if the operator accepts `**kwargs` (VAR_KEYWORD parameter)
3. For global parameters: Only passes if explicitly in signature
4. For node parameters: Passes if in signature OR if `**kwargs` exists
5. Returns the filtered dictionary

**Example**:
```python
# Global params
global_params = {"working_dir": "/cache", "language": "en"}

# Operator signature
def my_operator(working_dir: str, custom_param: int, **kwargs):
    pass

# Node params
node_params = {"custom_param": 5, "extra_param": "value"}

# Filtered result:
# {"working_dir": "/cache", "custom_param": 5, "extra_param": "value"}
# Note: "language" is NOT passed (not in signature, no **kwargs would exclude it)
```

Sources: [graphgen/engine.py:167-195](), [graphgen/engine.py:200-201]()

---

## Ray Actor Lifecycle

GraphGen uses Ray actors for distributed LLM and storage access. Understanding the actor lifecycle is important for debugging and resource management.

### Actor Creation and Reuse

```mermaid
graph TB
    subgraph "First Pipeline Run"
        init1["init_llm('synthesizer')"]
        check1["ray.get_actor('Actor_LLM_synthesizer')"]
        create1["Create new actor with options"]
        wait1["ray.get(actor.ready.remote())"]
        proxy1["Return LLMServiceProxy"]
    end
    
    subgraph "Second Pipeline Run"
        init2["init_llm('synthesizer')"]
        check2["ray.get_actor('Actor_LLM_synthesizer')"]
        reuse["Reuse existing actor"]
        proxy2["Return LLMServiceProxy (same actor)"]
    end
    
    init1 --> check1
    check1 -.ValueError.-> create1
    create1 --> wait1
    wait1 --> proxy1
    
    init2 --> check2
    check2 -.Found.-> reuse
    reuse --> proxy2
```

**Actor Naming Convention**:
- LLM actors: `Actor_LLM_{model_type}` (e.g., `Actor_LLM_synthesizer`, `Actor_LLM_trainee`)
- KV storage actors: `Actor_KV_{namespace}` (e.g., `Actor_KV_read`, `Actor_KV_chunk`)
- Graph storage actors: `Actor_Graph_{namespace}` (e.g., `Actor_Graph_graph`)

**Actor Options**:
- `get_if_exists=True`: Reuse actor if already exists with same name
- `num_gpus`: GPU allocation for LLM actors (from config)
- `name`: Unique actor identifier for retrieval

**Lifecycle**:
1. First call: Actor created, initialized, and registered with Ray
2. `ready()` method called to ensure initialization complete
3. Subsequent calls: Existing actor retrieved by name
4. Actors persist until Ray cluster shutdown or explicit cleanup

Sources: [graphgen/common/init_llm.py:129-147](), [graphgen/common/init_storage.py:269-281]()

---

## Data Flow Through Core Types

This diagram illustrates how data types and API calls flow through a typical GraphGen pipeline:

```mermaid
graph TB
    subgraph "Setup Phase"
        config["Config YAML"]
        engine["Engine(config, operators)"]
        init_llm_syn["init_llm('synthesizer')"]
        init_llm_tra["init_llm('trainee')"]
        init_stor["init_storage(backend, dir, ns)"]
        actors["Ray Actors<br/>Actor_LLM_synthesizer<br/>Actor_LLM_trainee<br/>Actor_Graph_graph<br/>Actor_KV_*"]
    end
    
    subgraph "Execution Phase"
        topo["_topo_sort(nodes)"]
        exec_node["_execute_node(node, ds)"]
        
        subgraph "Operator Types"
            source_op["source: op_handler()"]
            map_op["map: ds.map(op_handler)"]
            batch_op["map_batch: ds.map_batches(Class)"]
        end
    end
    
    subgraph "Data Flow"
        read_ds["read operator<br/>→ Dataset[file_path]"]
        chunk_ds["chunk operator<br/>→ Dataset[Chunk]"]
        kg_ds["build_kg operator<br/>→ upsert to BaseGraphStorage"]
        part_ds["partition operator<br/>→ Dataset[Community]"]
        gen_ds["generate operator<br/>→ Dataset[QA_pair]"]
    end
    
    config --> engine
    engine --> init_llm_syn
    engine --> init_llm_tra
    engine --> init_stor
    init_llm_syn & init_llm_tra & init_stor --> actors
    
    engine --> topo
    topo --> exec_node
    exec_node --> source_op
    exec_node --> map_op
    exec_node --> batch_op
    
    source_op --> read_ds
    map_op --> chunk_ds
    batch_op --> kg_ds
    batch_op --> part_ds
    batch_op --> gen_ds
    
    read_ds --> chunk_ds
    chunk_ds --> kg_ds
    kg_ds --> part_ds
    part_ds --> gen_ds
```

**Type Transformations by Stage**:

| Stage | Input Type | Output Type | Storage Used |
|-------|-----------|-------------|--------------|
| `read` | None (source) | `Dataset[{"file_path": str, ...}]` | None |
| `chunk` | `Dataset[dict]` | `Dataset[{"chunk_id": str, "content": str, ...}]` | `BaseKVStorage` (chunk namespace) |
| `build_kg` | `Dataset[chunk_dict]` | Same dataset (side effect: populates graph) | `BaseGraphStorage`, `BaseKVStorage` |
| `partition` | `Dataset[any]` | `Dataset[{"community_id": str, "nodes": list, "edges": list}]` | `BaseGraphStorage` (read) |
| `generate` | `Dataset[community_dict]` | `Dataset[{"question": str, "answer": str, ...}]` | None (or `BaseKVStorage` for caching) |

See [Data Types and Structures](#10.1) for detailed schemas of `Chunk`, `Community`, and node/edge representations.

Sources: [graphgen/engine.py:108-149](), [graphgen/engine.py:266-275]()

---

## Operator Registry Pattern

Operators in GraphGen are registered in a centralized dictionary that maps operator names to implementations. The Engine uses this registry to resolve operator references in DAG configurations.

### Operators Dictionary

The `operators` dictionary in [graphgen/operators/__init__.py]() contains all available operators:

```python
operators = {
    "read": ParallelFileScanner,
    "chunk": ChunkService,
    "build_kg": BuildKGService,
    "quiz": QuizService,
    "judge": JudgeService,
    "extract": ExtractService,
    "search": SearchService,
    "partition": PartitionService,
    "generate": GenerateService,
    "evaluate": EvaluateService,
    # ... additional operators
}
```

**Usage in Engine**: [graphgen/engine.py:198-204]()

```python
if node.op_name not in self.functions:
    raise ValueError(f"Operator {node.op_name} not found for node {node.id}")

op_handler = self.functions[node.op_name]
```

### Operator Implementation Patterns

Operators can be implemented as either classes or functions:

**Class-Based Operator** (for stateful, batch processing):
```python
class MyOperator:
    def __init__(self, param1, param2, **kwargs):
        # Initialize state, load models, etc.
        pass
    
    def __call__(self, batch: pd.DataFrame) -> pd.DataFrame:
        # Process batch, return transformed batch
        pass
```

**Function-Based Operator** (for stateless transformations):
```python
def my_operator(row: dict, param1, param2) -> dict:
    # Process single row, return transformed row
    pass
```

The Engine automatically handles both patterns based on the node type and whether the operator is a class or function (see [graphgen/engine.py:209-264]()).

Sources: [graphgen/operators/__init__.py](), [graphgen/engine.py:198-264]()

---

## Detailed API Reference

For comprehensive documentation of specific components, see the child sections:

- **[Data Types and Structures](#10.1)**: Detailed specifications for `Community`, `Chunk`, `Token`, node/edge representations, and schemas
- **[Utility Functions](#10.2)**: Reference for logging, language detection, hashing, coreference resolution, NLTK helpers, and other utilities

These pages provide method signatures, parameter descriptions, return types, and usage examples for all data types and utility functions used throughout the codebase.

---

## Detailed Documentation

For comprehensive API documentation of specific data types and utility functions, see:

- **[Data Types](#10.1)**: Detailed specifications for `Community`, `Token`, `Chunk`, and node/edge representations
- **[Utility Functions](#10.2)**: Reference for language detection, hashing, logging, coreference resolution, and other helper functions

These sub-pages provide method signatures, parameter descriptions, return types, and usage examples for all public APIs.

---


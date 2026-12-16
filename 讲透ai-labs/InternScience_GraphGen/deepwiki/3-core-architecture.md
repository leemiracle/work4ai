<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/GraphGen · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgen/bases/__init__.py](graphgen/bases/__init__.py)
- [graphgen/engine.py](graphgen/engine.py)
- [graphgen/models/__init__.py](graphgen/models/__init__.py)
- [graphgen/operators/__init__.py](graphgen/operators/__init__.py)
- [graphgen/run.py](graphgen/run.py)

</details>



This document explains the fundamental architectural patterns and design principles that underpin the GraphGen framework. It covers the four core subsystems that enable GraphGen's distributed, plugin-based, configuration-driven pipeline execution model:

- **Engine and Ray Execution**: The orchestration layer that manages distributed pipeline execution
- **Operators System**: The processing layer where business logic is implemented
- **Storage Layer**: The persistence layer with dual KV and graph storage backends
- **Models and Dynamic Loading**: The plugin registry system for extensible components

For detailed pipeline stages and data transformations, see [Data Processing Pipeline](#4). For LLM integration specifics, see [LLM Integration](#5). For concrete implementations of readers, builders, and generators, see [Model Components](#6).

---

## System Overview

GraphGen is built on three foundational architectural patterns: **configuration-driven orchestration**, **Ray-based distributed execution**, and **plugin-based extensibility**. These patterns work together to provide a flexible, scalable framework for synthetic data generation.

### High-Level Component Interactions

```mermaid
graph TB
    Config["YAML Configuration<br/>Config dataclass"]
    Engine["Engine<br/>graphgen/engine.py"]
    Registry["Component Registry<br/>operators/__init__.py<br/>models/__init__.py"]
    
    subgraph "Initialization Layer"
        InitLLM["init_llm()<br/>common/init_llm.py"]
        InitStorage["init_storage()<br/>common/init_storage.py"]
        LLMFactory["LLMFactory<br/>Ray Actors"]
        StorageFactory["Storage Actors<br/>Ray Actors"]
    end
    
    subgraph "Execution Layer"
        TopoSort["_topo_sort()<br/>DAG ordering"]
        ExecuteNode["_execute_node()<br/>Ray map_batches"]
        Datasets["Ray Datasets<br/>Distributed data"]
    end
    
    subgraph "Processing Layer"
        Operators["BaseOperator<br/>Stateful actors"]
        Models["BaseReader<br/>BaseKGBuilder<br/>BasePartitioner<br/>BaseGenerator"]
    end
    
    subgraph "Storage Layer"
        KVProxy["RemoteKVStorageProxy<br/>Namespace isolation"]
        GraphProxy["RemoteGraphStorageProxy<br/>Graph operations"]
    end
    
    Config --> Engine
    Engine --> InitLLM
    Engine --> InitStorage
    InitLLM --> LLMFactory
    InitStorage --> StorageFactory
    
    Engine --> Registry
    Registry --> Operators
    Registry --> Models
    
    Engine --> TopoSort
    TopoSort --> ExecuteNode
    ExecuteNode --> Datasets
    
    ExecuteNode --> Operators
    Operators --> Models
    
    Operators --> KVProxy
    Operators --> GraphProxy
    
    StorageFactory --> KVProxy
    StorageFactory --> GraphProxy
    LLMFactory --> Operators
```

**Description**: This diagram shows how GraphGen's core components interact during pipeline execution. The Engine reads YAML configuration, initializes LLM and storage actors, performs topological sorting of the pipeline DAG, and executes each node using Ray's distributed data processing. Operators access LLM actors and storage proxies to process data through Ray Datasets.

**Sources**: [graphgen/engine.py:1-305](), [graphgen/run.py:1-75](), [graphgen/operators/__init__.py:1-28]()

---

## Architecture Principles

GraphGen's architecture is guided by several key design principles that enable scalability, extensibility, and maintainability.

### Design Patterns

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| **DAG Orchestration** | `Engine._topo_sort()` | Defines execution order via dependency graph |
| **Actor Model** | Ray remote actors | Enables distributed, stateful processing |
| **Factory Pattern** | `init_llm()`, `init_storage()` | Abstracts backend selection and initialization |
| **Plugin Architecture** | `__getattr__` in models module | Supports lazy loading and extensibility |
| **Proxy Pattern** | Storage/LLM proxies | Provides uniform interface to distributed actors |
| **Namespace Isolation** | Storage namespaces | Prevents key collisions across operators |
| **Strategy Pattern** | Base classes with multiple implementations | Allows algorithm swapping at runtime |

**Sources**: [graphgen/engine.py:43-84](), [graphgen/models/__init__.py:116-122]()

### Configuration-Driven Design

GraphGen pipelines are defined entirely through YAML configuration files rather than code. The `Config` dataclass represents the pipeline structure:

```mermaid
graph LR
    YAML["YAML Config File<br/>aggregated_config.yaml"]
    Config["Config dataclass<br/>bases/datatypes.py"]
    
    subgraph "Config Structure"
        GlobalParams["global_params<br/>Dict[str, Any]"]
        Nodes["nodes: List[Node]<br/>Pipeline stages"]
        Node["Node dataclass<br/>id, op_name, type,<br/>dependencies, params"]
    end
    
    YAML --> Config
    Config --> GlobalParams
    Config --> Nodes
    Nodes --> Node
    
    Node --> Engine["Engine.execute()<br/>Processes nodes"]
```

**Description**: Configuration files define the entire pipeline structure. The `Config` object contains global parameters and a list of `Node` objects, each representing a pipeline stage with its operator, dependencies, and parameters.

**Sources**: [graphgen/bases/datatypes.py:1-100](), [graphgen/engine.py:47-48](), [graphgen/run.py:45-46]()

---

## Component Registry System

GraphGen uses a two-tier registry system to organize components: **operators** (pipeline stages) and **models** (concrete implementations). This separation enables clean abstraction layers and plugin-based extensibility.

### Operator Registry

The operator registry maps operator names to their implementations. Operators are either functions or classes that inherit from `BaseOperator`.

**Operator Registry Mapping**:

```python
# From graphgen/operators/__init__.py
operators = {
    "read": read,                    # Function
    "chunk": ChunkService,           # BaseOperator class
    "build_kg": BuildKGService,      # BaseOperator class
    "quiz": QuizService,             # BaseOperator class
    "judge": JudgeService,           # BaseOperator class
    "extract": ExtractService,       # BaseOperator class
    "search": SearchService,         # BaseOperator class
    "partition": PartitionService,   # BaseOperator class
    "generate": GenerateService,     # BaseOperator class
    "evaluate": EvaluateService,     # BaseOperator class
    "rephrase": RephraseService,     # BaseOperator class
    "filter": FilterService,         # BaseOperator class
}
```

**Sources**: [graphgen/operators/__init__.py:14-27]()

### Model Registry with Lazy Loading

The models registry uses Python's `__getattr__` mechanism to implement lazy loading. Components are only imported when first accessed, reducing startup time and memory usage.

```mermaid
graph TB
    Import["from graphgen.models import<br/>AtomicGenerator"]
    GetAttr["__getattr__('AtomicGenerator')"]
    ImportMap["_import_map lookup<br/>'AtomicGenerator': '.generator'"]
    DynamicImport["importlib.import_module<br/>('.generator', 'graphgen.models')"]
    GetModule["getattr(module, 'AtomicGenerator')"]
    Return["Return class object"]
    
    Import --> GetAttr
    GetAttr --> ImportMap
    ImportMap --> DynamicImport
    DynamicImport --> GetModule
    GetModule --> Return
```

**Description**: When a component is imported from `graphgen.models`, Python's `__getattr__` hook intercepts the attribute access. The function looks up the module path in `_import_map`, dynamically imports the module, and returns the requested class. This defers imports until needed.

**Component Categories in Model Registry**:

| Category | Example Classes | Module Path |
|----------|----------------|-------------|
| **Readers** | `CSVReader`, `JSONReader`, `PDFReader`, `HuggingFaceReader` | `.reader` |
| **KG Builders** | `LightRAGKGBuilder`, `MMKGBuilder` | `.kg_builder` |
| **Partitioners** | `BFSPartitioner`, `ECEPartitioner`, `LeidenPartitioner` | `.partitioner` |
| **Generators** | `AtomicGenerator`, `AggregatedGenerator`, `MultiHopGenerator` | `.generator` |
| **LLM Clients** | `OpenAIClient`, `OllamaClient`, `HTTPClient` | `.llm` |
| **Searchers** | `NCBISearch`, `UniProtSearch`, `WikiSearch` | `.searcher.*` |
| **Utilities** | `Tokenizer`, `RecursiveCharacterSplitter` | `.tokenizer`, `.splitter` |
| **Evaluators** | `AccuracyEvaluator`, `StructureEvaluator` | `.evaluator` |

**Sources**: [graphgen/models/__init__.py:55-125]()

---

## Base Class Hierarchy

All components inherit from abstract base classes that define standard interfaces. This enables polymorphism and makes it easy to swap implementations.

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        BaseOperator["BaseOperator<br/>bases/base_operator.py<br/>process(batch)"]
        BaseReader["BaseReader<br/>bases/base_reader.py<br/>read()"]
        BaseKGBuilder["BaseKGBuilder<br/>bases/base_kg_builder.py<br/>build_kg()"]
        BasePartitioner["BasePartitioner<br/>bases/base_partitioner.py<br/>partition()"]
        BaseGenerator["BaseGenerator<br/>bases/base_generator.py<br/>generate()"]
        BaseLLMWrapper["BaseLLMWrapper<br/>bases/base_llm_wrapper.py<br/>complete()"]
        BaseStorage["BaseKVStorage<br/>BaseGraphStorage<br/>bases/base_storage.py"]
    end
    
    subgraph "Concrete Operators"
        ChunkService["ChunkService"]
        BuildKGService["BuildKGService"]
        PartitionService["PartitionService"]
        GenerateService["GenerateService"]
    end
    
    subgraph "Concrete Models"
        LightRAGKGBuilder["LightRAGKGBuilder"]
        BFSPartitioner["BFSPartitioner"]
        AtomicGenerator["AtomicGenerator"]
        OpenAIClient["OpenAIClient"]
    end
    
    BaseOperator -.inherits.-> ChunkService
    BaseOperator -.inherits.-> BuildKGService
    BaseOperator -.inherits.-> PartitionService
    BaseOperator -.inherits.-> GenerateService
    
    BaseKGBuilder -.inherits.-> LightRAGKGBuilder
    BasePartitioner -.inherits.-> BFSPartitioner
    BaseGenerator -.inherits.-> AtomicGenerator
    BaseLLMWrapper -.inherits.-> OpenAIClient
    
    BuildKGService --> BaseKGBuilder
    PartitionService --> BasePartitioner
    GenerateService --> BaseGenerator
```

**Description**: GraphGen uses a two-layer abstraction model. Operators inherit from `BaseOperator` and orchestrate the processing logic. They delegate to model classes (readers, builders, partitioners, generators) that inherit from their respective base classes. This separation allows operators to be reusable while models can be swapped based on configuration.

**Sources**: [graphgen/bases/__init__.py:1-16]()

---

## Pipeline Execution Flow

The Engine class orchestrates pipeline execution through several phases: initialization, topological sorting, node execution, and output persistence.

### Execution Phases

```mermaid
sequenceDiagram
    participant Config as "YAML Config"
    participant Main as "run.py main()"
    participant Engine as "Engine"
    participant Ray as "Ray Runtime"
    participant Topo as "_topo_sort()"
    participant Execute as "_execute_node()"
    participant Operator as "Operator Actor"
    
    Config->>Main: Load config
    Main->>Engine: Engine(config, operators)
    
    Engine->>Engine: _init_llms()
    Engine->>Ray: Create LLM actors
    Ray-->>Engine: LLM proxies
    
    Engine->>Engine: _init_storage()
    Engine->>Ray: Create storage actors
    Ray-->>Engine: Storage proxies
    
    Main->>Engine: execute(initial_ds, output_dir)
    Engine->>Topo: _topo_sort(nodes)
    Topo-->>Engine: sorted_nodes
    
    loop For each node in sorted_nodes
        Engine->>Execute: _execute_node(node, initial_ds)
        Execute->>Engine: _get_input_dataset(node)
        Execute->>Ray: map_batches(operator, batch_size, replicas)
        Ray->>Operator: Instantiate actor pool
        Operator->>Operator: process(batch)
        Operator-->>Ray: Processed batch
        Ray-->>Execute: Dataset
        Execute-->>Engine: datasets[node.id]
        
        alt save_output == True
            Engine->>Engine: Write to disk
            Engine->>Ray: read_json(output_path)
            Ray-->>Engine: Reloaded dataset
        end
    end
    
    Engine-->>Main: All datasets
```

**Description**: This sequence diagram shows the complete execution lifecycle. The Engine initializes LLM and storage actors, performs topological sorting to determine execution order, then executes each node by creating Ray actor pools that run operator instances. Results are optionally persisted to disk and reloaded as Ray datasets.

**Sources**: [graphgen/engine.py:268-304](), [graphgen/run.py:32-74]()

### Node Execution Strategy

The Engine uses different execution strategies based on node type:

| Node Type | Execution Strategy | Use Case |
|-----------|-------------------|----------|
| **source** | Direct invocation | Data ingestion (e.g., `read` operator) |
| **transform** | `map_batches()` with actor pool | Stateful processing (most operators) |
| **aggregate** | `repartition(1)` + `map_batches()` | Full dataset operations (e.g., graph partitioning) |

**Transform Node Execution**:
```python
# From graphgen/engine.py:257-266
self.datasets[node.id] = input_ds.map_batches(
    op_handler,
    compute=ray.data.ActorPoolStrategy(min_size=1, max_size=replicas),
    batch_size=batch_size,
    num_gpus=compute_resources.get("num_gpus", 0),
    fn_constructor_kwargs=node_params,
    batch_format="pandas",
)
```

**Aggregate Node Execution**:
```python
# From graphgen/engine.py:246-255
self.datasets[node.id] = input_ds.repartition(1).map_batches(
    op_handler,
    compute=ray.data.ActorPoolStrategy(min_size=1, max_size=1),
    batch_size=None,  # Processes whole dataset at once
    num_gpus=compute_resources.get("num_gpus", 0),
    fn_constructor_kwargs=node_params,
    batch_format="pandas",
)
```

**Sources**: [graphgen/engine.py:192-266]()

---

## Dependency Resolution and DAG Construction

The Engine performs topological sorting to determine node execution order based on dependencies. This ensures nodes are executed only after their dependencies complete.

### Topological Sorting Algorithm

```mermaid
graph TB
    Start["Start _topo_sort()"]
    BuildGraph["Build dependency graph<br/>indegree, adjacency list"]
    FindZero["Find nodes with indegree 0<br/>zero_deg queue"]
    Loop{"Queue empty?"}
    PopNode["Pop node from queue<br/>Add to sorted_nodes"]
    UpdateNeighbors["Decrement neighbors' indegree<br/>Add to queue if indegree becomes 0"]
    CheckCycle{"len(sorted_nodes)<br/>== len(nodes)?"}
    Error["Raise ValueError<br/>'Configuration contains cycles'"]
    Return["Return sorted_nodes"]
    
    Start --> BuildGraph
    BuildGraph --> FindZero
    FindZero --> Loop
    Loop -->|No| PopNode
    PopNode --> UpdateNeighbors
    UpdateNeighbors --> Loop
    Loop -->|Yes| CheckCycle
    CheckCycle -->|No| Error
    CheckCycle -->|Yes| Return
```

**Description**: The topological sorting algorithm implements Kahn's algorithm. It builds a dependency graph with in-degree counts, processes nodes with zero in-degree, and updates neighbors' in-degrees. If any nodes remain after processing, the configuration contains cycles and execution fails.

**Sources**: [graphgen/engine.py:134-175]()

### Parameter Filtering and Injection

The Engine automatically filters parameters based on function signatures, injecting only the parameters each operator expects:

```python
# From graphgen/engine.py:193-221
def _filter_kwargs(func_or_class, global_params, func_params):
    """
    1. global_params: only when specified in function signature, will be passed
    2. func_params: pass specified params first, then **kwargs if exists
    """
    sig = inspect.signature(func_or_class)
    params = sig.parameters
    final_kwargs = {}
    
    # Check if function accepts **kwargs
    has_var_keywords = any(
        p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values()
    )
    
    # Inject matching global_params
    for k, v in global_params.items():
        if k in params:
            final_kwargs[k] = v
    
    # Inject matching func_params or all if **kwargs exists
    for k, v in func_params.items():
        if k in params or has_var_keywords:
            final_kwargs[k] = v
    
    return final_kwargs
```

This mechanism allows operators to declare their dependencies explicitly in function signatures while the Engine handles parameter wiring automatically.

**Sources**: [graphgen/engine.py:193-227]()

---

## Actor-Based Resource Management

GraphGen uses Ray's actor model to manage stateful resources (LLMs and storage backends) across distributed execution. Actors are long-lived processes that maintain state between method calls.

### Actor Initialization Pattern

```mermaid
graph TB
    Engine["Engine.__init__()"]
    InitLLM["_init_llms()"]
    InitStorage["_init_storage()"]
    
    subgraph "LLM Actors"
        SynthActor["init_llm('synthesizer')<br/>LLMServiceActor"]
        TraineeActor["init_llm('trainee')<br/>LLMServiceActor"]
    end
    
    subgraph "Storage Actors"
        ScanReqs["_scan_storage_requirements()<br/>Inspect operator signatures"]
        CreateKV["init_storage(kv_backend)<br/>KVStorageActor per namespace"]
        CreateGraph["init_storage(graph_backend)<br/>GraphStorageActor"]
    end
    
    subgraph "Actor Registry"
        LLMActors["self.llm_actors<br/>{'synthesizer': proxy,<br/>'trainee': proxy}"]
        StorageActors["self.storage_actors<br/>{'kv_read': proxy,<br/>'kv_build_kg': proxy,<br/>'graph_graph': proxy}"]
    end
    
    Engine --> InitLLM
    Engine --> InitStorage
    
    InitLLM --> SynthActor
    InitLLM --> TraineeActor
    SynthActor --> LLMActors
    TraineeActor --> LLMActors
    
    InitStorage --> ScanReqs
    ScanReqs --> CreateKV
    ScanReqs --> CreateGraph
    CreateKV --> StorageActors
    CreateGraph --> StorageActors
```

**Description**: During initialization, the Engine creates Ray actors for LLMs and storage backends. LLM actors are created for the "synthesizer" and "trainee" roles. Storage actors are created based on operator requirements detected through signature inspection. Actor proxies are stored in registries for operator access.

**Sources**: [graphgen/engine.py:82-101]()

### Storage Namespace Isolation

Storage actors use namespace isolation to prevent key collisions between operators:

| Namespace Pattern | Example | Purpose |
|-------------------|---------|---------|
| **Operator name** | `kv_read`, `kv_build_kg` | Per-operator KV storage |
| **Global** | `graph_graph` | Shared graph storage |
| **Input cache** | `input_path` | File scan cache |

**Namespace Detection Logic**:
```python
# From graphgen/engine.py:103-113
def _scan_storage_requirements(self):
    kv_namespaces = set()
    graph_namespaces = set()
    
    for node in self.config.nodes:
        op_name = node.op_name
        # Check if operator signature includes kv_backend parameter
        if self._function_needs_param(op_name, "kv_backend"):
            kv_namespaces.add(op_name)
        # Check if operator signature includes graph_backend parameter
        if self._function_needs_param(op_name, "graph_backend"):
            graph_namespaces.add("graph")
    
    return kv_namespaces, graph_namespaces
```

**Sources**: [graphgen/engine.py:89-113]()

---

## Dataset Management and Caching

The Engine maintains a registry of Ray datasets for each pipeline node. Datasets can be optionally persisted to disk for caching and resumption.

### Dataset Persistence

```mermaid
graph LR
    ProcessData["Operator processes data<br/>Ray Dataset in memory"]
    CheckSave{"node.save_output<br/>== True?"}
    WriteDisk["write_json()<br/>NodeFilenameProvider"]
    FileCheck{"Output files<br/>exist?"}
    ReadBack["read_json()<br/>Reload from disk"]
    EmptyDS["Create empty dataset"]
    Continue["Continue execution"]
    
    ProcessData --> CheckSave
    CheckSave -->|Yes| WriteDisk
    WriteDisk --> FileCheck
    FileCheck -->|Yes| ReadBack
    FileCheck -->|No| EmptyDS
    ReadBack --> Continue
    EmptyDS --> Continue
    CheckSave -->|No| Continue
```

**Description**: When `save_output` is enabled for a node, the Engine writes the dataset to disk using a custom filename provider that includes the node ID. After writing, the dataset is reloaded from disk to support lazy evaluation. If the output directory is empty, an empty dataset is created to prevent downstream errors.

**Custom Filename Format**:
```python
# From graphgen/engine.py:19-40
class NodeFilenameProvider(FilenameProvider):
    def get_filename_for_block(self, block, write_uuid, task_index, block_index):
        # Format: {node_id}_{write_uuid}_{task_index:06}_{block_index:06}.jsonl
        return f"{self.node_id}_{write_uuid}_{task_index:06d}_{block_index:06d}.jsonl"
```

**Sources**: [graphgen/engine.py:19-40](), [graphgen/engine.py:276-302]()

---

## Summary

GraphGen's core architecture provides a robust foundation for distributed synthetic data generation through:

1. **DAG-based orchestration** via topological sorting and dependency resolution
2. **Ray-based distributed execution** with actor pools for stateful processing
3. **Plugin architecture** with lazy loading for extensibility
4. **Dual storage model** with KV and graph backends accessed via Ray actors
5. **Configuration-driven pipelines** enabling declarative workflow definition
6. **Automatic parameter injection** based on function signature inspection

For detailed information about specific subsystems:
- Ray execution model and dataset operations: [Engine and Ray Execution](#3.1)
- Operator lifecycle and processing patterns: [Operators System](#3.2)
- Storage backends and namespace management: [Storage Layer](#3.3)
- Plugin system and component registration: [Models and Dynamic Loading](#3.4)

**Sources**: [graphgen/engine.py:1-305](), [graphgen/operators/__init__.py:1-28](), [graphgen/models/__init__.py:1-126](), [graphgen/bases/__init__.py:1-16](), [graphgen/run.py:1-75]()

---


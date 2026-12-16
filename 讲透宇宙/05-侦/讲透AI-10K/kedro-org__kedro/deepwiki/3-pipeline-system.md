<!-- source: DeepWiki mcp.deepwiki.com · repo kedro-org/kedro · page 3 Pipeline System · fetched 2026-11-19 -->

# Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kedro/pipeline/node.py](kedro/pipeline/node.py)
- [kedro/pipeline/pipeline.py](kedro/pipeline/pipeline.py)
- [tests/pipeline/test_node.py](tests/pipeline/test_node.py)
- [tests/pipeline/test_pipeline.py](tests/pipeline/test_pipeline.py)
- [tests/pipeline/test_pipeline_namespaces.py](tests/pipeline/test_pipeline_namespaces.py)
- [tests/pipeline/test_pipeline_with_transcoding.py](tests/pipeline/test_pipeline_with_transcoding.py)

</details>



The Pipeline System is a core component of Kedro that enables the definition, management, and execution of data workflows as directed acyclic graphs (DAGs). It provides the foundation for organizing data processing tasks, managing dependencies between them, and determining their execution order.

For information about data loading and saving, see [Data Management: I/O and DataCatalog](#2). For information about how pipelines are executed, see [Runner System](#4).

## Core Architecture

The Pipeline System consists of three main classes: `Node`, `Pipeline`, and `GroupedNodes`.

**Pipeline System Class Diagram**
```mermaid
classDiagram
    class Node {
        +func: Callable
        +inputs: list[str]
        +outputs: list[str]
        +name: str
        +tags: set[str]
        +namespace: str
        +confirms: list[str]
        +run(inputs: dict): dict
        +tag(tags): Node
    }
    
    class Pipeline {
        +nodes: list[Node]
        +grouped_nodes: list[list[Node]]
        +node_dependencies: dict[Node, set[Node]]
        +inputs(): set[str]
        +outputs(): set[str]
        +datasets(): set[str]
        +describe(): str
        +only_nodes(*node_names): Pipeline
        +only_nodes_with_tags(*tags): Pipeline
        +only_nodes_with_namespaces(namespaces): Pipeline
        +from_inputs(*inputs): Pipeline
        +to_outputs(*outputs): Pipeline
        +from_nodes(*node_names): Pipeline
        +to_nodes(*node_names): Pipeline
        +filter(...): Pipeline
        +group_nodes_by(group_by): list[GroupedNodes]
    }
    
    class GroupedNodes {
        +name: str
        +type: str
        +nodes: list[str]
        +dependencies: list[str]
    }
    
    Pipeline "1" *-- "many" Node: contains
    Pipeline --> GroupedNodes: creates
```

Sources: [kedro/pipeline/pipeline.py:134-610](), [kedro/pipeline/node.py:27-707]()

### Node

A `Node` represents a single processing task within a pipeline. It wraps a Python function with information about its inputs, outputs, and metadata. Nodes are created using the `node()` function.

```python
# Example Node creation using node() function
node(
    func=process_data,          # Function to execute
    inputs="raw_data",          # Input dataset(s)
    outputs="processed_data",   # Output dataset(s)
    name="process_data_node",   # Optional name
    tags=["data_processing"],   # Optional tags
    namespace="preprocessing",  # Optional namespace
    confirms=["validation_ds"]  # Optional confirms
)
```

Key implementation details:
- Inputs and outputs can be specified as strings, lists, or dictionaries
- The `run()` method executes the node's function with provided inputs
- The node validates that the function's signature matches the specified inputs using `inspect.signature()`
- Tags and namespace provide organizational structure and filtering capabilities
- The `confirms` parameter specifies datasets that should be validated by calling their `confirm()` method
- Node names are automatically generated with hash suffixes if not specified

Sources: [kedro/pipeline/node.py:46-707](), [tests/pipeline/test_node.py:46-455]()

### Pipeline

A `Pipeline` is a collection of nodes that forms a directed acyclic graph (DAG). The Pipeline class:
- Maintains the dependency structure between nodes
- Determines the execution order of nodes
- Validates pipeline integrity (no circular dependencies, unique outputs)
- Provides methods to query and manipulate the pipeline

```mermaid
graph TD
    subgraph "Pipeline: Data Processing"
        A["raw_data"] --> N1["clean_data_node"]
        N1 --> B["clean_data"]
        B --> N2["preprocessing_node"]
        N2 --> C["features"]
        C --> N3["model_training_node"]
        N3 --> D["model"]
    end
    
    style N1 fill:#f9f,stroke:#333,stroke-width:2px
    style N2 fill:#f9f,stroke:#333,stroke-width:2px
    style N3 fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [kedro/pipeline/pipeline.py:134-580](), [tests/pipeline/test_pipeline.py:309-377]()

## Pipeline Construction and Validation

When a pipeline is instantiated, it performs several validation steps:

1. **Node Name Validation**: Ensures all nodes have unique names via `_validate_duplicate_nodes()`
2. **Output Uniqueness**: Checks that no two nodes produce the same output via `_validate_unique_outputs()`
3. **Circular Dependency Detection**: Uses `TopologicalSorter` to detect circular dependencies, raising `CircularDependencyError` if found
4. **Confirm Uniqueness**: Ensures no dataset is confirmed by multiple nodes via `_validate_unique_confirms()`
5. **Transcoding Validation**: Ensures transcoded datasets are referenced consistently via `_validate_transcoded_inputs_outputs()`

The pipeline then builds internal data structures to track dependencies and enable efficient operations:

```python
# Key internal data structures from Pipeline.__init__()
self._nodes_by_name = {node.name: node for node in nodes}  # Node lookup by name
self._nodes_by_input = defaultdict(set)  # Map input names to nodes requiring them 
self._nodes_by_output = {}  # Map output names to nodes producing them
self._toposorter = TopologicalSorter(node_parents)  # For topological sorting
```

The constructor also supports several parameters for creating modular pipelines:
- `inputs`: External input mappings
- `outputs`: External output mappings  
- `parameters`: Parameter mappings
- `namespace`: Namespace prefix for datasets
- `prefix_datasets_with_namespace`: Whether to prefix datasets with namespace

Sources: [kedro/pipeline/pipeline.py:140-294](), [tests/pipeline/test_pipeline.py:538-641]()

## Dependency Management and Execution Order

The `Pipeline` class provides three key properties for determining execution order:

1. `node_dependencies`: Returns a dictionary mapping each node to its parent nodes
2. `nodes`: Returns a topologically sorted list of nodes for sequential execution  
3. `grouped_nodes`: Returns nodes grouped by execution layer for parallel execution

**Pipeline Execution Order and Grouping**
```mermaid
graph TD
    subgraph Layer1["Execution Layer 1"]
        N1["node_1"]
        N4["node_4"]
    end
    
    subgraph Layer2["Execution Layer 2"]
        N2["node_2"]
        N5["node_5"]
    end
    
    subgraph Layer3["Execution Layer 3"]
        N3["node_3"]
    end
    
    N1 --> N2
    N2 --> N3
    N4 --> N5
    N5 --> N3
```

The execution layers are determined by topologically sorting the nodes using the `TopologicalSorter` class from Python's `graphlib` module. Nodes in the same layer have no dependencies on each other and can be executed in parallel.

### Node Grouping

The `group_nodes_by()` method provides different grouping strategies:

- `group_by="namespace"`: Groups nodes by their top-level namespace
- `group_by=None`: Each node is its own group (no grouping)

This method returns a list of `GroupedNodes` objects, each containing:
- `name`: The group name
- `type`: Either "namespace" or "nodes"
- `nodes`: List of node names in the group
- `dependencies`: List of group names this group depends on

Sources: [kedro/pipeline/pipeline.py:498-610](), [tests/pipeline/test_pipeline.py:360-520]()

## Pipeline Operations

Kedro's Pipeline class supports various operations for combining and manipulating pipelines:

| Operation | Description | Method |
|-----------|-------------|--------|
| Addition | Combines two pipelines | `pipeline1 + pipeline2` |
| Subtraction | Removes nodes from a pipeline | `pipeline1 - pipeline2` |
| Intersection | Creates a pipeline with nodes common to both | `pipeline1 & pipeline2` |
| Union | Creates a pipeline with all nodes from both | `pipeline1 | pipeline2` |

These operations create new `Pipeline` instances without modifying the original pipelines, enabling declarative pipeline composition.

Sources: [kedro/pipeline/pipeline.py:349-372](), [tests/pipeline/test_pipeline_integration.py:18-84]()

## Pipeline Filtering

The Pipeline class includes various methods for filtering nodes:

**Individual Filtering Methods**
```python
# Node-based filtering
pipeline.only_nodes("node1", "node2")                    # Only specific nodes
pipeline.only_nodes_with_tags("tag1", "tag2")            # Only nodes with tags
pipeline.only_nodes_with_namespaces(["namespace"])       # Only nodes in namespace

# Dataset-based filtering
pipeline.only_nodes_with_inputs("dataset1", "dataset2")  # Nodes consuming inputs
pipeline.only_nodes_with_outputs("dataset1", "dataset2") # Nodes producing outputs

# Traversal-based filtering
pipeline.from_inputs("dataset1", "dataset2")             # Nodes downstream from inputs
pipeline.to_outputs("dataset1", "dataset2")              # Nodes upstream to outputs
pipeline.from_nodes("node1", "node2")                    # Nodes downstream from nodes
pipeline.to_nodes("node1", "node2")                      # Nodes upstream to nodes
```

**Unified Filtering**

The `filter()` method combines multiple filtering criteria with intersection logic:

```python
# Combined filtering - returns intersection of all filters
pipeline.filter(
    tags=["tag1", "tag2"],
    from_nodes=["node1"],
    to_outputs=["output1"],
    node_namespaces=["preprocessing"]
)
```

**Transcoding Support**

All filtering methods support transcoding notation. If a dataset name without format is provided (e.g., "data"), it matches all transcoded versions (e.g., "data@pandas", "data@spark").

Sources: [kedro/pipeline/pipeline.py:612-1096](), [tests/pipeline/test_pipeline.py:377-516]()

## Dataset Management

The Pipeline system manages three types of datasets:

1. **Free Inputs**: Datasets consumed by the pipeline but not produced by any node
2. **Intermediate Datasets**: Datasets produced and consumed within the pipeline
3. **Outputs**: Datasets produced by the pipeline but not consumed by any node

```python
# Dataset query methods
pipeline.inputs()      # All free inputs
pipeline.outputs()     # All outputs
pipeline.datasets()    # All datasets (inputs, outputs, and intermediates)
```

Sources: [kedro/pipeline/pipeline.py:374-429](), [tests/pipeline/test_pipeline.py:329-343]()

## Transcoding Support

The Pipeline system supports dataset transcoding, which allows nodes to use the same logical dataset in different formats using the `@` notation:

```
dataset_name@format
```

For example, a pipeline might have:
- `customers@pandas` (dataset "customers" in pandas format)
- `customers@spark` (same dataset in Spark format)

The Pipeline class handles this through specialized methods:
- `_strip_transcoding`: Gets the base name (e.g., "customers")
- `_transcode_split`: Splits into base name and format

Sources: [kedro/pipeline/pipeline.py:640-704](), [tests/pipeline/test_pipeline_with_transcoding.py:35-294]()

## Modular Pipelines

Modular pipelines allow complex workflows to be built from reusable, namespaced components. This is achieved through the `Pipeline` constructor's parameters:

**Modular Pipeline Parameters**
- `namespace`: Prefixes all dataset names (except those in inputs/outputs/parameters mappings)
- `inputs`: Maps external input names to internal pipeline dataset names
- `outputs`: Maps internal pipeline dataset names to external output names  
- `parameters`: Maps external parameter names to internal parameter names
- `prefix_datasets_with_namespace`: Controls whether to prefix datasets with namespace

**Modular Pipeline Transformation**
```mermaid
graph TD
    subgraph Original["Original Pipeline"]
        A1["input"] --> N1_1["node1"]
        N1_1 --> B1["intermediate"]
        B1 --> N2_1["node2"] 
        N2_1 --> C1["output"]
    end
    
    subgraph Transformed["Transformed Pipeline (namespace='proc')"]
        A2["external_input"] --> N1_2["proc.node1"]
        N1_2 --> B2["proc.intermediate"]
        B2 --> N2_2["proc.node2"] 
        N2_2 --> C2["external_output"]
    end
```

**Example Usage**
```python
# Create modular pipeline
modular_pipeline = Pipeline(
    nodes=[node1, node2],
    namespace="preprocessing",
    inputs={"raw_data": "external_input"},
    outputs={"processed_data": "external_output"}
)
```

The transformation is handled by the `_map_nodes()` method which processes each node's inputs and outputs according to the mapping rules.

Sources: [kedro/pipeline/pipeline.py:231-240](), [kedro/pipeline/pipeline.py:1098-1380]()

## Integration with Kedro

The Pipeline System integrates with other Kedro components:

1. **DataCatalog**: Provides data for node inputs and stores node outputs
2. **Runner**: Executes nodes in the correct order, following dependencies
3. **KedroSession**: Creates and manages pipelines during a Kedro run
4. **CLI**: Provides commands for running pipelines or specific nodes via `kedro run`

**Pipeline Execution Flow**
```mermaid
sequenceDiagram
    participant CLI as "kedro run CLI"
    participant Session as "KedroSession"
    participant Pipeline as "Pipeline"
    participant Runner as "SequentialRunner"
    participant Node as "Node"
    participant DataCatalog as "DataCatalog"
    
    CLI->>Session: "create()"
    Session->>Pipeline: "Load from registry"
    CLI->>Session: "run()"
    Session->>Runner: "run(pipeline, catalog)"
    
    loop "For each node in pipeline.nodes"
        Runner->>Pipeline: "Get next node"
        Pipeline-->>Runner: "Return Node"
        Runner->>DataCatalog: "load(node.inputs)"
        DataCatalog-->>Runner: "Return input data"
        Runner->>Node: "run(inputs)"
        Node-->>Runner: "Return outputs"
        Runner->>DataCatalog: "save(outputs)"
    end
    
    Runner-->>Session: "Return run results"
    Session-->>CLI: "Return results"
```

The pipeline's `nodes` property provides the topologically sorted execution order, while `grouped_nodes` enables parallel execution in runners like `ParallelRunner`.

Sources: [kedro/framework/cli/run.py:1-30](), [kedro/framework/cli/registry.py:1-53]()

## Pipeline Registry

In a Kedro project, pipelines are registered in the `pipeline_registry.py` file through the `register_pipelines()` function:

```python
def register_pipelines() -> Dict[str, Pipeline]:
    """Register the project's pipelines."""
    data_processing_pipeline = dp.create_pipeline()
    data_science_pipeline = ds.create_pipeline()
    
    return {
        "__default__": data_processing_pipeline + data_science_pipeline,
        "data_processing": data_processing_pipeline,
        "data_science": data_science_pipeline,
    }
```

**Registry CLI Commands**

The registry can be queried using CLI commands:

```bash
# List all registered pipelines
kedro registry list

# Describe a specific pipeline (shows nodes and their functions)
kedro registry describe data_processing

# Describe default pipeline
kedro registry describe
```

The `describe` command uses the pipeline's `nodes` property to show each node's namespace, name, and function name in the format: `namespace.node_name (function_name)`.

Sources: [kedro/framework/cli/registry.py:23-52](), [tests/framework/cli/test_registry.py:28-92]()

## Summary

The Kedro Pipeline System provides a robust foundation for defining, managing, and executing data workflows as directed acyclic graphs. It offers:

1. **Dependency Management**: Automatically determines execution order based on data dependencies
2. **Pipeline Operations**: Combines and manipulates pipelines declaratively
3. **Modular Pipelines**: Creates reusable, namespaced pipeline components
4. **Transcoding Support**: Handles datasets in multiple formats
5. **Integration**: Works seamlessly with other Kedro components

These capabilities enable the creation of complex, maintainable data workflows while enforcing best practices through structure and validation.

Sources: [kedro/pipeline/pipeline.py:134-580](), [kedro/pipeline/node.py:24-337](), [kedro/pipeline/modular_pipeline.py:38-179]()

---


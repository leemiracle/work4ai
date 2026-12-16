# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [INSTALL.rst](INSTALL.rst)
- [doc/_static/version_switcher.json](doc/_static/version_switcher.json)
- [doc/conf.py](doc/conf.py)
- [doc/developer/about_us.rst](doc/developer/about_us.rst)
- [doc/developer/new_contributor_faq.rst](doc/developer/new_contributor_faq.rst)
- [doc/developer/nxeps/nxep-0002.rst](doc/developer/nxeps/nxep-0002.rst)
- [doc/developer/nxeps/nxep-0004.rst](doc/developer/nxeps/nxep-0004.rst)
- [doc/developer/projects.rst](doc/developer/projects.rst)
- [doc/developer/release.rst](doc/developer/release.rst)
- [doc/reference/glossary.rst](doc/reference/glossary.rst)
- [doc/reference/readwrite/dot.rst](doc/reference/readwrite/dot.rst)
- [doc/release/index.rst](doc/release/index.rst)
- [doc/release/migration_guide_from_2.x_to_3.0.rst](doc/release/migration_guide_from_2.x_to_3.0.rst)
- [doc/release/release_2.7.rst](doc/release/release_2.7.rst)
- [doc/release/release_3.0.rst](doc/release/release_3.0.rst)
- [doc/release/release_3.2.1.rst](doc/release/release_3.2.1.rst)
- [doc/release/release_3.2.rst](doc/release/release_3.2.rst)
- [doc/release/release_3.4.1.rst](doc/release/release_3.4.1.rst)
- [doc/release/release_3.4.2.rst](doc/release/release_3.4.2.rst)
- [networkx/__init__.py](networkx/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements/README.md](requirements/README.md)
- [requirements/default.txt](requirements/default.txt)
- [requirements/developer.txt](requirements/developer.txt)
- [requirements/doc.txt](requirements/doc.txt)
- [requirements/extra.txt](requirements/extra.txt)
- [requirements/release.txt](requirements/release.txt)
- [requirements/test-extras.txt](requirements/test-extras.txt)
- [requirements/test.txt](requirements/test.txt)

</details>



NetworkX is a Python package for the creation, manipulation, and study of the structure, dynamics, and functions of complex networks. This document provides a high-level overview of NetworkX's architecture and components.

## Purpose and Scope

NetworkX is designed to be a comprehensive toolkit for working with graphs and networks in Python. It provides:

- Data structures for representing graphs (directed, undirected, with or without parallel edges)
- Algorithms for analyzing network properties and structure
- Tools for generating various types of graphs 
- Functions for reading and writing graphs in multiple formats
- Visualization capabilities for exploring networks

The library is built with a focus on simplicity, flexibility, and compatibility with the broader Python scientific ecosystem.

## Core Architecture

NetworkX is organized around core graph data structures with additional functionality built on top of them.

```mermaid
graph TD
    subgraph "Core Data Structures"
        Graph["Graph Classes\nGraph, DiGraph, MultiGraph, MultiDiGraph"]
        NodeViews["NodeView/NodeDataView"]
        EdgeViews["EdgeView/EdgeDataView"]
        Attributes["Node/Edge Attributes"]
    end
    
    subgraph "Functional Components"
        Algorithms["algorithms package"]
        IO["readwrite package"]
        Generators["generators package"]
        Drawing["drawing package"]
        Linalg["linalg package"]
    end
    
    Graph --> NodeViews
    Graph --> EdgeViews
    Graph --> Attributes
    
    Graph --> Algorithms
    Graph --> IO
    Graph --> Generators
    Graph --> Drawing
    Graph --> Linalg
```

Sources: [networkx/__init__.py:26-53](), [pyproject.toml:104-130]()

## Data Flow

The following diagram illustrates how data flows through NetworkX, from various input sources through conversion to graph objects, processing with algorithms, and finally to output formats:

```mermaid
flowchart LR
    subgraph "Input Sources"
        Files["File Formats\n(readwrite package)"]
        Arrays["NumPy/SciPy Arrays\n(convert_matrix module)"]
        DataFrames["Pandas DataFrames"]
        Generators["Graph Generators\n(generators package)"]
        Manual["Manual Construction\nG.add_node(), G.add_edge()"]
    end

    subgraph "Core Processing"
        Convert["to_networkx_graph()\nconvert module"]
        Graph["NetworkX Graph Objects\nG, DiG, MultiG, MultiDiG classes"]
        Process["Graph Algorithms\nalgorithms package"]
    end

    subgraph "Output"
        Viz["Visualization\ndrawing package"]
        Export["File Export\nwrite_* functions"]
        Matrix["Matrix Export\nto_numpy_array(),\nto_scipy_sparse_array()"]
        Results["Algorithm Results"]
    end

    Files --> Convert
    Arrays --> Convert
    DataFrames --> Convert
    Convert --> Graph
    Generators --> Graph
    Manual --> Graph

    Graph --> Process
    Process --> Results
    Graph --> Viz
    Graph --> Export
    Graph --> Matrix
```

Sources: [networkx/__init__.py:30-44](), [networkx/convert.py](), [networkx/convert_matrix.py]()

## Core Graph Classes

NetworkX provides four primary graph classes:

| Class | Description | Key Internal Attributes |
|-------|-------------|------------------------|
| `Graph` | Undirected graph without parallel edges | `_adj`, `_node` |
| `DiGraph` | Directed graph without parallel edges | `_succ`, `_pred`, `_node` |
| `MultiGraph` | Undirected graph with parallel edges | `_adj`, `_node` |
| `MultiDiGraph` | Directed graph with parallel edges | `_succ`, `_pred`, `_node` |

All graph classes use Python dictionaries as the underlying data structure, providing efficient operations and flexible attribute storage.

Sources: [networkx/__init__.py:26-28](), [pyproject.toml:124]()

## Algorithm Ecosystem

NetworkX implements numerous graph algorithms organized into categories:

```mermaid
graph TD
    subgraph "algorithms package"
        ShortestPaths["shortest_paths package\nDijkstra, Bellman-Ford, A*"]
        DAG["dag module\nTopological Sort, Transitive Closure"]
        Flow["flow package\nFord-Fulkerson, Preflow Push"]
        LinkAnalysis["link_analysis package\nPageRank, HITS"]
        Centrality["centrality package\nEigenvector, Betweenness"]
        Components["components package\nStrong, Weak, Biconnected"]
        Cycles["cycles module"]
        SpectralTheory["spectral_graph_theory module\nLaplacian, Adjacency"]
        Community["community package\nLouvain, Label Propagation"]
    end

    ShortestPaths --> Centrality
    ShortestPaths --> Flow
    
    Components --> Community
    
    LinkAnalysis --> Centrality
    SpectralTheory --> Centrality
    SpectralTheory --> Community

    DAG --> Cycles
    
    Flow --> Components
```

Sources: [networkx/__init__.py:46-47](), [pyproject.toml:107-123]()

## Input/Output Capabilities

NetworkX supports reading and writing graphs in various formats:

| Format | Read Function | Write Function | Module |
|--------|---------------|---------------|--------|
| GraphML | `read_graphml` | `write_graphml` | `networkx.readwrite.graphml` |
| GML | `read_gml` | `write_gml` | `networkx.readwrite.gml` |
| GEXF | `read_gexf` | `write_gexf` | `networkx.readwrite.gexf` |
| Adjacency List | `read_adjlist` | `write_adjlist` | `networkx.readwrite.adjlist` |
| Edge List | `read_edgelist` | `write_edgelist` | `networkx.readwrite.edgelist` |
| JSON | `node_link_graph` | `node_link_data` | `networkx.readwrite.json_graph` |

Additionally, conversion functions allow interoperability with matrix representations:
- `to_numpy_array` / `from_numpy_array` 
- `to_scipy_sparse_array` / `from_scipy_sparse_array`

Sources: [networkx/__init__.py:42-43](), [pyproject.toml:128-129]()

## Graph Generation

NetworkX includes a rich set of graph generators:

| Category | Examples | Module |
|----------|----------|--------|
| Classic Graphs | `complete_graph`, `path_graph`, `cycle_graph` | `networkx.generators.classic` |
| Random Graphs | `erdos_renyi_graph`, `barabasi_albert_graph` | `networkx.generators.random_graphs` |
| Small Graphs | `petersen_graph`, `karate_club_graph` | `networkx.generators.small` |
| Social Networks | `karate_club_graph`, `davis_southern_women_graph` | `networkx.generators.social` |
| Lattices | `grid_2d_graph`, `hexagonal_lattice_graph` | `networkx.generators.lattice` |

Sources: [networkx/__init__.py:39-40](), [pyproject.toml:125-126]()

## Backend System

NetworkX 3.0 introduced a backend system that allows dispatching computations to specialized libraries:

```mermaid
graph TD
    subgraph "NetworkX API"
        Function["nx.function_name(G, ...)"]
        Decorator["@nx._dispatchable decorator"]
    end
    
    subgraph "Backend Infrastructure"
        BackendSystem["utils.backends module"]
        ConfigSystem["utils.configs module"]
        EntryPoints["Entry Points\nnetworkx.backends"]
    end
    
    subgraph "Available Backends"
        NativeImpl["NetworkX Native Implementation"]
        GraphBLASBackend["GraphBLAS Backend\nnx-graphblas"]
        CuGraphBackend["CUDA Graph Backend\nnx-cugraph"]
    end
    
    Function --> Decorator
    Decorator --> BackendSystem
    BackendSystem --> ConfigSystem
    ConfigSystem --> EntryPoints
    EntryPoints --> NativeImpl
    EntryPoints --> GraphBLASBackend
    EntryPoints --> CuGraphBackend
```

This opt-in feature enables improved performance through specialized libraries while maintaining the NetworkX API.

Sources: [doc/release/release_3.0.rst:42-45](), [pyproject.toml:53-54]()

## Dependencies

NetworkX has no mandatory dependencies, making it lightweight and portable. However, it integrates well with optional dependencies:

| Package | Purpose | Used By |
|---------|---------|---------|
| NumPy | Efficient array operations | Matrix conversions, numerical algorithms |
| SciPy | Sparse matrix operations | Matrix conversions, spectral algorithms |
| Matplotlib | Visualization | Drawing functions |
| Pandas | DataFrame support | Data import/export |
| PyGraphviz | Graphviz integration | Advanced layout and visualization |
| pydot | Alternate Graphviz integration | DOT format support |

Sources: [pyproject.toml:37-100](), [INSTALL.rst:19-122]()

## Development Infrastructure

NetworkX has a robust development infrastructure:

```mermaid
graph TD
    subgraph "Development Tools"
        Git["Git Version Control"]
        GitHub["GitHub Platform"]
        PyTest["pytest Testing Framework"]
        PreCommit["pre-commit Hooks"]
    end
    
    subgraph "Quality Processes"
        CI["GitHub Actions CI"]
        CodeReview["Pull Request Reviews"]
        Testing["Test Suite"]
        Documentation["Sphinx Documentation"]
    end
    
    subgraph "Release Process"
        VersionBump["Version Bump in __init__.py"]
        ReleaseNotes["Release Notes Generation"]
        PackageBuilding["Package Building"]
        PyPI["PyPI Publishing"]
    end
    
    Git --> GitHub
    GitHub --> CI
    GitHub --> CodeReview
    
    PyTest --> Testing
    
    PreCommit --> CI
    
    CI --> ReleaseProcess
    CodeReview --> ReleaseProcess
    
    ReleaseProcess --> VersionBump
    ReleaseProcess --> ReleaseNotes
    VersionBump --> PackageBuilding
    ReleaseNotes --> PackageBuilding
    PackageBuilding --> PyPI
```

Sources: [CONTRIBUTING.rst](), [.pre-commit-config.yaml](), [doc/developer/release.rst]()

NetworkX uses semantic versioning, with major versions indicating API breaks, and minor versions potentially containing minor API changes after deprecation periods.

Sources: [doc/release/index.rst:4-11]()

## Community and Support

NetworkX is an open-source project maintained by a community of contributors. Support is available through:

- Documentation: https://networkx.org/documentation/
- Mailing list: networkx-discuss@googlegroups.com
- GitHub issues: https://github.com/networkx/networkx/issues

Sources: [pyproject.toml:47-51](), [doc/developer/about_us.rst](), [CONTRIBUTING.rst:136-138]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/benchmarks/benchmark_to_networkx_graph.py](benchmarks/benchmarks/benchmark_to_networkx_graph.py)
- [doc/backends.md](doc/backends.md)
- [doc/developer/nxeps/nxep-0003.rst](doc/developer/nxeps/nxep-0003.rst)
- [doc/index.rst](doc/index.rst)
- [doc/reference/backends.rst](doc/reference/backends.rst)
- [doc/reference/configs.rst](doc/reference/configs.rst)
- [doc/reference/index.rst](doc/reference/index.rst)
- [doc/release/release_3.3.rst](doc/release/release_3.3.rst)
- [doc/release/release_3.4.rst](doc/release/release_3.4.rst)
- [doc/tutorial.md](doc/tutorial.md)
- [examples/3d_drawing/plot_3d_animation_walk.py](examples/3d_drawing/plot_3d_animation_walk.py)
- [examples/algorithms/plot_bipartite_motif_abcore.py](examples/algorithms/plot_bipartite_motif_abcore.py)
- [networkx/algorithms/__init__.py](networkx/algorithms/__init__.py)
- [networkx/algorithms/community/local.py](networkx/algorithms/community/local.py)
- [networkx/algorithms/tree/mst.py](networkx/algorithms/tree/mst.py)
- [networkx/algorithms/tree/tests/test_mst.py](networkx/algorithms/tree/tests/test_mst.py)
- [networkx/classes/digraph.py](networkx/classes/digraph.py)
- [networkx/classes/function.py](networkx/classes/function.py)
- [networkx/classes/graph.py](networkx/classes/graph.py)
- [networkx/classes/multidigraph.py](networkx/classes/multidigraph.py)
- [networkx/classes/multigraph.py](networkx/classes/multigraph.py)
- [networkx/classes/tests/dispatch_interface.py](networkx/classes/tests/dispatch_interface.py)
- [networkx/classes/tests/test_digraph.py](networkx/classes/tests/test_digraph.py)
- [networkx/classes/tests/test_function.py](networkx/classes/tests/test_function.py)
- [networkx/classes/tests/test_graph.py](networkx/classes/tests/test_graph.py)
- [networkx/classes/tests/test_multidigraph.py](networkx/classes/tests/test_multidigraph.py)
- [networkx/classes/tests/test_multigraph.py](networkx/classes/tests/test_multigraph.py)
- [networkx/utils/backends.py](networkx/utils/backends.py)
- [networkx/utils/configs.py](networkx/utils/configs.py)
- [networkx/utils/tests/test_backends.py](networkx/utils/tests/test_backends.py)
- [networkx/utils/tests/test_config.py](networkx/utils/tests/test_config.py)

</details>



This document describes the core architecture of NetworkX, focusing on the fundamental data structures and design patterns that form the foundation of the library. It covers the main graph classes, how they store data internally, and how they interact with the rest of the system.

For information about algorithms built on top of this architecture, see [Algorithms](#3).

## Graph Classes Hierarchy

NetworkX provides four primary graph classes to represent different types of graphs:

1. **Graph**: Undirected graph with self-loops but no parallel edges
2. **DiGraph**: Directed graph with self-loops but no parallel edges
3. **MultiGraph**: Undirected graph that allows parallel edges and self-loops
4. **MultiDiGraph**: Directed graph that allows parallel edges and self-loops

These classes form an inheritance hierarchy where `DiGraph` and `MultiGraph` both inherit from `Graph`, and `MultiDiGraph` inherits from both `DiGraph` and `MultiGraph`.

```mermaid
classDiagram
    class Graph {
        +graph dict
        +_node dict
        +_adj dict
        +add_node()
        +add_edge()
        +nodes()
        +edges()
    }
    
    class DiGraph {
        +_succ dict (same as _adj)
        +_pred dict
        +successors()
        +predecessors()
        +in_edges()
        +out_edges()
    }
    
    class MultiGraph {
        +edge_key_dict_factory
        +new_edge_key()
        +add_edge() returns key
    }
    
    class MultiDiGraph {
        +Combined functionality
    }
    
    Graph <|-- DiGraph
    Graph <|-- MultiGraph
    DiGraph <|-- MultiDiGraph
    MultiGraph <|-- MultiDiGraph
```

Sources:
- [networkx/classes/graph.py:71-309]()
- [networkx/classes/digraph.py:88-328]()
- [networkx/classes/multigraph.py:15-286]()
- [networkx/classes/multidigraph.py:23-328]()

## Internal Data Structures

All graph classes in NetworkX use nested Python dictionaries to store nodes, edges, and their attributes. This design provides a flexible and intuitive representation of graph structures.

### Base Graph Structure

The base `Graph` class uses these primary internal dictionaries:

```mermaid
graph TD
    subgraph "Graph Object Internal Structure"
        G["Graph instance"]
        graph["graph: dict
        {attribute: value}"]
        node_dict["_node: dict
        {node: {attribute: value}}"]
        adj_dict["_adj: dict
        {node: {neighbor: {attribute: value}}}"]
        
        G --> graph
        G --> node_dict
        G --> adj_dict
    end
```

- **`graph`**: Dictionary storing graph-level attributes
- **`_node`**: Dictionary mapping each node to its attribute dictionary
- **`_adj`**: Dictionary of dictionaries representing the adjacency structure
  - Maps each node to another dictionary of its neighbors
  - Each neighbor maps to an edge attribute dictionary

For example, setting an edge attribute like `G[1][2]['weight'] = 5` will store the weight in the edge attribute dictionary accessible via `_adj[1][2]`.

Sources:
- [networkx/classes/graph.py:232-238]()
- [networkx/classes/graph.py:371-380]()

### Directed Graph Structure

The `DiGraph` class extends the base structure by adding a predecessor dictionary:

```mermaid
graph TD
    subgraph "DiGraph Object Internal Structure"
        DG["DiGraph instance"]
        graph["graph: dict
        {attribute: value}"]
        node_dict["_node: dict
        {node: {attribute: value}}"]
        succ_dict["_succ/_adj: dict
        {node: {successor: {attribute: value}}}"]
        pred_dict["_pred: dict
        {node: {predecessor: {attribute: value}}}"]
        
        DG --> graph
        DG --> node_dict
        DG --> succ_dict
        DG --> pred_dict
    end
```

- **`_succ`**: Alias for `_adj`, maps each node to its successors
- **`_pred`**: Maps each node to its predecessors (reverse of `_succ`)

This dual representation allows efficient access to both outgoing and incoming edges.

Sources:
- [networkx/classes/digraph.py:22-69]()
- [networkx/classes/digraph.py:367-376]()

### MultiGraph Structure

The `MultiGraph` class adds an additional level of nesting to support parallel edges:

```mermaid
graph TD
    subgraph "MultiGraph Object Internal Structure"
        MG["MultiGraph instance"]
        graph["graph: dict
        {attribute: value}"]
        node_dict["_node: dict
        {node: {attribute: value}}"]
        adj_dict["_adj: dict
        {node: {neighbor: {key: {attribute: value}}}}"]
        
        MG --> graph
        MG --> node_dict
        MG --> adj_dict
    end
```

The key difference is that the adjacency dict maps to an edge key dict, which then maps to edge attributes:
- Each pair of nodes can have multiple edges identified by unique keys
- Keys are managed by the `new_edge_key()` method

Sources:
- [networkx/classes/multigraph.py:199-206]()
- [networkx/classes/multigraph.py:402-526]()

## Property Caching and Views

NetworkX uses cached properties to provide efficient, dictionary-like access to graph elements while keeping the underlying data structures encapsulated.

### Cached Properties

NetworkX uses Python's `@cached_property` decorator to create properties that are computed only once and then cached:

```mermaid
graph LR
    subgraph "Cached Property System"
        A["User accesses property
        (e.g., G.adj)"]
        B["Is property already cached?"]
        C["Compute property and cache"]
        D["Return cached value"]
        
        A --> B
        B -->|"No"| C
        C --> D
        B -->|"Yes"| D
    end
```

The library uses data descriptors (like `_CachedPropertyResetterAdj`) to ensure that the cached properties are reset when the underlying data changes.

Sources:
- [networkx/classes/graph.py:23-68]()
- [networkx/classes/graph.py:382-399]()
- [networkx/classes/digraph.py:22-86]()

### View Objects

NetworkX provides view objects for nodes, edges, adjacency lists, and degrees:

- **NodeView**: Read-only view of node data
- **EdgeView**: Read-only view of edge data
- **AdjacencyView**: Read-only view of adjacency information
- **DegreeView**: Read-only view of node degrees

These views provide dictionary-like access without exposing the internal data structures. They support methods like `.items()`, `.data()`, and indexing.

```mermaid
graph TD
    subgraph "View Objects Hierarchy"
        G["Graph instance"]
        NV["NodeView
        G.nodes"]
        EV["EdgeView
        G.edges"]
        AV["AdjacencyView
        G.adj"]
        DV["DegreeView
        G.degree"]
        
        G -->|"nodes()"| NV
        G -->|"edges()"| EV
        G -->|"adj"| AV
        G -->|"degree()"| DV
    end
```

Sources:
- [networkx/classes/graph.py:745-836]()
- [networkx/classes/reportviews.py]()

## Basic Operations

The core graph classes provide a consistent set of basic operations for manipulating graphs.

### Node Operations

All graph classes support these node operations:

- `add_node(node, **attr)`: Add a single node with attributes
- `add_nodes_from(nodes, **attr)`: Add multiple nodes with attributes
- `remove_node(node)`: Remove a node and all connected edges
- `remove_nodes_from(nodes)`: Remove multiple nodes and their edges

```python
G.add_node(1, weight=10)  # Add node 1 with weight attribute
G.add_nodes_from([2, 3], color='blue')  # Add nodes 2 and 3 with color attribute
G.remove_node(1)  # Remove node 1
G.remove_nodes_from([2, 3])  # Remove nodes 2 and 3
```

Sources:
- [networkx/classes/graph.py:524-743]()

### Edge Operations

Edge operations vary slightly between simple graphs and multigraphs:

- `add_edge(u, v, **attr)`: Add an edge with attributes
  - In multigraphs, returns a key to identify the edge
- `add_edges_from(ebunch, **attr)`: Add multiple edges
- `remove_edge(u, v)`: Remove an edge
  - In multigraphs, requires a key to identify which parallel edge to remove
- `remove_edges_from(ebunch)`: Remove multiple edges

```python
G.add_edge(1, 2, weight=5)  # Add edge (1,2) with weight 5
G.add_edges_from([(1, 3), (2, 3)], color='red')  # Add edges with color attribute
G.remove_edge(1, 2)  # Remove edge (1,2)
G.remove_edges_from([(1, 3), (2, 3)])  # Remove multiple edges
```

Sources:
- [networkx/classes/graph.py:906-1055]()
- [networkx/classes/multigraph.py:431-545]()

## Backend System

NetworkX 3.x introduces a backend system that allows algorithms to be dispatched to specialized implementations.

```mermaid
sequenceDiagram
    participant User
    participant Dispatcher as "_dispatchable decorator"
    participant Backend as "Backend Implementation"
    participant NX as "NetworkX Implementation"
    
    User->>Dispatcher: Call nx.algorithm(G, ...)
    Dispatcher->>Dispatcher: Check configuration
    
    alt Backend Configured
        Dispatcher->>Backend: Convert graph and dispatch
        Backend->>Dispatcher: Return result
    else No backend or fallback
        Dispatcher->>NX: Call original implementation
        NX->>Dispatcher: Return result
    end
    
    Dispatcher->>User: Return final result
```

The `_dispatchable` decorator marks functions that can be dispatched to backend implementations. The dispatcher:

1. Checks if a backend should be used based on configuration
2. Converts NetworkX graphs to the backend's format if needed
3. Calls the backend implementation
4. Converts the result back to NetworkX format if needed

Sources:
- [networkx/utils/backends.py:207-891]()
- [networkx/utils/backends.py:93-177]()

## Functional Interface

In addition to the object-oriented interface, NetworkX provides a functional interface through modules like `networkx.classes.function`. This allows operations to be performed as standalone functions rather than methods:

```python
# Object-oriented interface
G.add_node(1)
G.add_edge(1, 2)

# Equivalent functional interface
nx.add_node(G, 1)
nx.add_edge(G, 1, 2)
```

The functional interface is particularly useful in combination with the dispatching system and for operating on graph views, which may not have all the methods of the base graph classes.

```mermaid
graph LR
    subgraph "Method vs. Function Interface"
        Method["G.method(args)"]
        Function["nx.function(G, args)"]
        
        Method --> Backend["Backend Dispatch System"]
        Function --> Backend
    end
```

Sources:
- [networkx/classes/function.py:52-985]()

## Integration with Algorithms

NetworkX's algorithms are implemented in a way that makes them independent of the specific graph implementation. They use only the public interface of the graph classes, allowing them to work with any graph class that provides the required interface.

Most algorithm functions are decorated with `@nx._dispatchable`, making them available for dispatch to backend implementations.

```mermaid
graph TD
    subgraph "Algorithm Integration"
        G["Graph object"]
        Algo["Algorithm function"]
        
        G -->|"G.nodes(), G.edges()"| Algo
        Algo -->|"Generate result"| Result["Result"]
    end
```

Sources:
- [networkx/algorithms/__init__.py:1-86]()
- [networkx/algorithms/tree/mst.py:46-119]()

## Test Infrastructure

NetworkX includes comprehensive test classes that validate the behavior of the graph classes. These tests are structured hierarchically, with base test classes providing common tests for all graph types, and specialized test classes for specific graph types.

Sources:
- [networkx/classes/tests/test_graph.py:19-321]()
- [networkx/classes/tests/test_digraph.py:11-73]()
- [networkx/classes/tests/test_multigraph.py:12-108]()
- [networkx/classes/tests/test_multidigraph.py:13-136]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/developer/deprecations.rst](doc/developer/deprecations.rst)
- [doc/reference/utils.rst](doc/reference/utils.rst)
- [doc/release/release_2.3.rst](doc/release/release_2.3.rst)
- [networkx/classes/digraph.py](networkx/classes/digraph.py)
- [networkx/classes/function.py](networkx/classes/function.py)
- [networkx/classes/graph.py](networkx/classes/graph.py)
- [networkx/classes/multidigraph.py](networkx/classes/multidigraph.py)
- [networkx/classes/multigraph.py](networkx/classes/multigraph.py)
- [networkx/classes/tests/test_digraph.py](networkx/classes/tests/test_digraph.py)
- [networkx/classes/tests/test_function.py](networkx/classes/tests/test_function.py)
- [networkx/classes/tests/test_graph.py](networkx/classes/tests/test_graph.py)
- [networkx/classes/tests/test_multidigraph.py](networkx/classes/tests/test_multidigraph.py)
- [networkx/classes/tests/test_multigraph.py](networkx/classes/tests/test_multigraph.py)
- [networkx/conftest.py](networkx/conftest.py)
- [networkx/utils/decorators.py](networkx/utils/decorators.py)
- [networkx/utils/misc.py](networkx/utils/misc.py)
- [networkx/utils/random_sequence.py](networkx/utils/random_sequence.py)
- [networkx/utils/tests/test_decorators.py](networkx/utils/tests/test_decorators.py)
- [networkx/utils/tests/test_misc.py](networkx/utils/tests/test_misc.py)
- [networkx/utils/tests/test_random_sequence.py](networkx/utils/tests/test_random_sequence.py)

</details>



This page explains the fundamental concepts and terminology used throughout NetworkX, providing a foundation for understanding the library's architecture and usage. The focus is on the core data structures, graph types, and fundamental operations that form the building blocks of network analysis with NetworkX.

For information about specific algorithms, see [Algorithms](#3). For details on graph classes implementation, see [Graph Classes](#2).

## Graph Types

NetworkX provides four primary graph classes, each serving different modeling needs:

```mermaid
classDiagram
    class "Graph" {
        +Undirected
        +No parallel edges
        +Self-loops allowed
    }
    class "DiGraph" {
        +Directed
        +No parallel edges
        +Self-loops allowed
    }
    class "MultiGraph" {
        +Undirected
        +Parallel edges allowed
        +Self-loops allowed
    }
    class "MultiDiGraph" {
        +Directed
        +Parallel edges allowed
        +Self-loops allowed
    }
    
    "Graph" <|-- "DiGraph"
    "Graph" <|-- "MultiGraph"
    "DiGraph" <|-- "MultiDiGraph"
    "MultiGraph" <|-- "MultiDiGraph"
```

Sources: [networkx/classes/graph.py:71-309](), [networkx/classes/digraph.py:88-328](), [networkx/classes/multigraph.py:15-286](), [networkx/classes/multidigraph.py:23-294]()

### Graph Type Comparison

| Feature | Graph | DiGraph | MultiGraph | MultiDiGraph |
|---------|-------|---------|------------|--------------|
| Directed edges | No | Yes | No | Yes |
| Multiple edges | No | No | Yes | Yes |
| Self-loops | Yes | Yes | Yes | Yes |
| Edge keys required | No | No | Yes | Yes |
| Base class | - | Graph | Graph | DiGraph, MultiGraph |

Sources: [networkx/classes/graph.py:71-309](), [networkx/classes/digraph.py:88-328](), [networkx/classes/multigraph.py:15-286](), [networkx/classes/multidigraph.py:23-294]()

## Core Data Structures

NetworkX uses a nested dictionary structure to represent graphs efficiently. Understanding this structure is key to working with NetworkX effectively.

### Dict-of-Dict-of-Dict Structure

```mermaid
flowchart TD
    subgraph "Internal Structure"
        G["G._node dict"] --> N1["Node 1 attribute dict"]
        G --> N2["Node 2 attribute dict"]
        G --> N3["Node 3 attribute dict"]
        
        A["G._adj dict"] --> A1["Node 1 adjacency dict"]
        A --> A2["Node 2 adjacency dict"]
        A --> A3["Node 3 adjacency dict"]
        
        A1 --> E12["Edge (1,2) attribute dict"]
        A1 --> E13["Edge (1,3) attribute dict"]
        A2 --> E21["Edge (2,1) attribute dict"]
        A2 --> E23["Edge (2,3) attribute dict"]
        A3 --> E31["Edge (3,1) attribute dict"]
        A3 --> E32["Edge (3,2) attribute dict"]
    end
    
    subgraph "For Directed Graphs"
        P["G._pred dict"] --> P1["Node 1 predecessor dict"]
        P --> P2["Node 2 predecessor dict"]
        P --> P3["Node 3 predecessor dict"]
        
        S["G._succ dict (alias for _adj)"] --> S1["Node 1 successor dict"]
        S --> S2["Node 2 successor dict"]
        S --> S3["Node 3 successor dict"]
    end
    
    subgraph "For MultiGraphs"
        ME["Edge dicts contain key dicts"] --> K1["Key 0 attribute dict"]
        ME --> K2["Key 1 attribute dict"]
    end
```

Sources: [networkx/classes/graph.py:232-245](), [networkx/classes/digraph.py:250-262](), [networkx/classes/multigraph.py:199-215](), [networkx/classes/multidigraph.py:207-223]()

### Graph Object Anatomy

```mermaid
classDiagram
    class "NetworkX Graph" {
        +graph: graph_attr_dict
        +_node: node_dict
        +_adj: adjacency_dict
        +add_node()
        +add_edge()
        +neighbors()
        +...()
    }
    
    class "DiGraph Extension" {
        +_pred: predecessor_dict
        +_succ: successor_dict (alias for _adj)
    }
    
    class "View Objects" {
        +nodes: NodeView
        +edges: EdgeView
        +adj: AdjacencyView
        +degree: DegreeView
    }
    
    "NetworkX Graph" --> "View Objects"
    "NetworkX Graph" <|-- "DiGraph Extension"
```

Sources: [networkx/classes/graph.py:371-375](), [networkx/classes/digraph.py:367-374](), [networkx/classes/reportviews.py]()

## Nodes, Edges, and Attributes

### Nodes

Nodes in NetworkX can be any hashable object (except `None`), including strings, numbers, tuples, custom objects, or even other graphs.

```python
G = nx.Graph()
G.add_node(1)                     # Integer node
G.add_node("Hello")               # String node
G.add_node((1, 2))                # Tuple node
G.add_node(nx.Graph())            # A graph as a node
```

Node attributes are stored in dictionary form:

```python
G.add_node(1, weight=10, color="red")
G.nodes[1]["size"] = 5            # Add/update attribute
```

Sources: [networkx/classes/graph.py:524-571](), [networkx/classes/graph.py:745-837]()

### Edges

Edges connect pairs of nodes and can have attributes:

```python
G.add_edge(1, 2)                  # Basic edge
G.add_edge(1, 2, weight=4.7)      # Edge with attribute
G.edges[1, 2]["capacity"] = 10    # Add/update attribute
```

In MultiGraphs, edges require a key to distinguish parallel edges:

```python
M = nx.MultiGraph()
M.add_edge(1, 2)                  # Key auto-assigned (0)
M.add_edge(1, 2)                  # Another edge (key=1)
M.add_edge(1, 2, key=5)           # Specific key
```

Sources: [networkx/classes/graph.py:906-973](), [networkx/classes/multigraph.py:431-513]()

### Views

NetworkX uses View objects to provide dict-like access to graph elements without copying data:

```mermaid
flowchart TD
    subgraph "View Interfaces"
        G["NetworkX Graph"] --> N["G.nodes\nNodeView"]
        G --> E["G.edges\nEdgeView"]
        G --> A["G.adj\nAdjacencyView"]
        G --> D["G.degree\nDegreeView"]
        
        N --> ND["G.nodes.data()\nNodeDataView"]
        E --> ED["G.edges.data()\nEdgeDataView"]
    end
    
    subgraph "DiGraph Extensions"
        DG["DiGraph"] --> IN["G.in_edges\nInEdgeView"]
        DG --> OUT["G.out_edges\nOutEdgeView"]
        DG --> P["G.pred\nAdjacencyView"]
        DG --> S["G.succ\nAdjacencyView"]
    end
```

Sources: [networkx/classes/graph.py:745-837](), [networkx/classes/reportviews.py]()

## Graph Methods and Operations

### Common Graph Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| Add node | `G.add_node(n, **attr)` | Add a single node with optional attributes |
| Add nodes | `G.add_nodes_from(nodes, **attr)` | Add multiple nodes at once |
| Remove node | `G.remove_node(n)` | Remove node and all connected edges |
| Add edge | `G.add_edge(u, v, **attr)` | Add an edge with optional attributes |
| Add edges | `G.add_edges_from(ebunch, **attr)` | Add multiple edges at once |
| Remove edge | `G.remove_edge(u, v)` | Remove a single edge |
| Check node | `n in G` or `G.has_node(n)` | Test if node exists |
| Check edge | `G.has_edge(u, v)` | Test if edge exists |
| Neighbors | `G.neighbors(n)` | Iterator over neighbor nodes |
| Count nodes | `len(G)` or `G.number_of_nodes()` | Count nodes in graph |
| Count edges | `G.number_of_edges()` | Count edges in graph |

Sources: [networkx/classes/graph.py:524-973](), [networkx/classes/function.py:52-102]()

### Graph, Node, and Edge Attributes

NetworkX allows storing attributes at three levels:

```mermaid
flowchart TD
    subgraph "Attribute Hierarchy"
        G["G.graph dictionary\nGraph-level attributes"] 
        N["G.nodes[n] dictionaries\nNode-level attributes"]
        E["G.edges[u,v] dictionaries\nEdge-level attributes"]
    end
    
    subgraph "Helper Functions"
        GNA["nx.set_node_attributes()\nBulk set node attributes"]
        GEA["nx.set_edge_attributes()\nBulk set edge attributes"]
        RNA["nx.get_node_attributes()\nRetrieve node attributes"]
        REA["nx.get_edge_attributes()\nRetrieve edge attributes"]
    end
```

Sources: [networkx/classes/graph.py:401-413](), [networkx/classes/function.py:569-744]()

## Backend System and Dispatching

NetworkX 2.0+ introduced a backend system for algorithm dispatching, allowing computation on different array formats:

```mermaid
flowchart LR
    subgraph "Dispatch System"
        F["@nx._dispatchable decorator"] --> D["Dispatch handler"]
        D --> NX["NetworkX native implementation"]
        D --> BK1["Backend 1 implementation"]
        D --> BK2["Backend 2 implementation"]
    end
    
    subgraph "Configuration"
        C["nx.config.backend_priority"] --> BKS["Ordered list of backends"]
    end
```

Sources: [networkx/utils/decorators.py](), [networkx/conftest.py:43-92]()

## Helper Utilities and Decorators

NetworkX provides several helper utilities and decorators for common operations:

### Function Decorators

| Decorator | Purpose |
|-----------|---------|
| `@not_implemented_for` | Mark methods not implemented for specific graph types |
| `@open_file` | Handle file opening/closing for methods dealing with files |
| `@py_random_state` | Standardize random number generation across functions |
| `@nodes_or_number` | Allow either node list or number of nodes as argument |

Sources: [networkx/utils/decorators.py:24-207]()

### Data Structure Utilities

| Utility | Purpose |
|---------|---------|
| `nx.utils.flatten` | Flatten nested containers |
| `nx.utils.make_list_of_ints` | Convert sequence to list of integers |
| `nx.utils.pairwise` | Generate consecutive pairs from a sequence |
| `nx.utils.arbitrary_element` | Get an arbitrary element from a container |
| `nx.utils.groups` | Convert many-to-one mapping to one-to-many |

Sources: [networkx/utils/misc.py:45-242]()

## Python Interfaces and Graph Iteration

NetworkX graphs implement standard Python interfaces for easy iteration and access:

```python
# Dictionary-like access
G[node]          # Get neighbors of node
G[u][v]          # Access edge data
len(G)           # Number of nodes

# Iteration
for n in G:      # Iterate through nodes
    ...
for u, v in G.edges():  # Iterate through edges
    ...
for u, v, d in G.edges(data=True):  # Edges with attributes
    ...
```

Sources: [networkx/classes/graph.py:444-522]()

## Graph Creation and Conversion

NetworkX provides flexible ways to create and convert graphs:

```mermaid
flowchart TD
    subgraph "Graph Creation"
        Empty["Empty graph\nG = nx.Graph()"] --> Manual["Manual building\nG.add_node()/G.add_edge()"]
        Empty --> Bulk["Bulk loading\nG.add_nodes_from()/G.add_edges_from()"]
        
        Convert["nx.to_networkx_graph()\nConverter function"] --> FromDict["From dict of dicts"]
        Convert --> FromEdgeList["From edge list"]
        Convert --> FromMatrix["From matrix representations"]
        Convert --> FromOther["From other graph objects"]
    end
    
    subgraph "Graph Conversion"
        G["Graph object"] --> Dir["G.to_directed()\nConvert to directed"]
        G --> Undir["G.to_undirected()\nConvert to undirected"]
        G --> Sub["G.subgraph()\nCreate node-induced subgraph"]
        G --> Edge["G.edge_subgraph()\nCreate edge-induced subgraph"]
    end
```

Sources: [networkx/classes/graph.py:339-378](), [networkx/classes/function.py:342-467]()

## Graph Implementation Details

### Factory Methods for Customization

NetworkX allows customization of internal data structures through factory methods:

| Factory | Purpose |
|---------|---------|
| `node_dict_factory` | Factory for node storage dict |
| `node_attr_dict_factory` | Factory for node attribute dict |
| `adjlist_outer_dict_factory` | Factory for adjacency dict |
| `adjlist_inner_dict_factory` | Factory for neighbor dict |
| `edge_attr_dict_factory` | Factory for edge attribute dict |
| `graph_attr_dict_factory` | Factory for graph attribute dict |

These factories enable customized graph implementations with different performance characteristics or storage requirements.

Sources: [networkx/classes/graph.py:316-322](), [networkx/classes/multigraph.py:291-293]()

### Class Special Methods

NetworkX graphs implement several special methods for Python integration:

```python
G = nx.Graph()
# Special methods
len(G)            # __len__ returns number of nodes
n in G            # __contains__ checks if node exists
for n in G:       # __iter__ iterates over nodes
G[u][v]           # __getitem__ accesses neighbors/edges
```

Sources: [networkx/classes/graph.py:444-522]()

---

# Page: Graph Classes

# Graph Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/classes/digraph.py](networkx/classes/digraph.py)
- [networkx/classes/function.py](networkx/classes/function.py)
- [networkx/classes/graph.py](networkx/classes/graph.py)
- [networkx/classes/multidigraph.py](networkx/classes/multidigraph.py)
- [networkx/classes/multigraph.py](networkx/classes/multigraph.py)
- [networkx/classes/tests/test_digraph.py](networkx/classes/tests/test_digraph.py)
- [networkx/classes/tests/test_function.py](networkx/classes/tests/test_function.py)
- [networkx/classes/tests/test_graph.py](networkx/classes/tests/test_graph.py)
- [networkx/classes/tests/test_multidigraph.py](networkx/classes/tests/test_multidigraph.py)
- [networkx/classes/tests/test_multigraph.py](networkx/classes/tests/test_multigraph.py)

</details>



NetworkX is built around a set of core graph data structures that represent networks of nodes with edges connecting them. This page explains the fundamental graph classes available in NetworkX, their organization, key features, and internal implementation details.

The graph classes provide the essential structure for storing and working with graph data, with specialized implementations for different graph types (directed/undirected, with/without parallel edges). If you're looking for information about algorithms operating on these graph classes, see [Algorithms](#3).

## Graph Class Hierarchy

NetworkX provides four primary graph classes that support different graph-theoretic structures. These classes form a logical organization based on two primary characteristics: whether the graph is directed and whether it allows multiple edges (parallel edges) between the same nodes.

```mermaid
classDiagram
    class Graph {
        +dict _adj
        +dict _node
        +dict graph
        +add_node()
        +add_edge()
        +neighbors()
    }
    class DiGraph {
        +dict _succ
        +dict _pred
        +in_edges()
        +out_edges()
        +predecessors()
        +successors()
    }
    class MultiGraph {
        +dict edge_key_dict_factory
        +new_edge_key()
        +add_edge(key=None)
    }
    class MultiDiGraph {
        +in_degree()
        +out_degree()
    }
    
    Graph <|-- DiGraph
    Graph <|-- MultiGraph
    DiGraph <|-- MultiDiGraph
    MultiGraph <|-- MultiDiGraph
```

Sources: [networkx/classes/graph.py:71-1830](), [networkx/classes/digraph.py:88-328](), [networkx/classes/multigraph.py:15-286](), [networkx/classes/multidigraph.py:23-294]()

## Graph Data Structure Fundamentals

All graph classes in NetworkX share a common approach to storing data - they use nested dictionary (dict-of-dict-of-dict) structures to represent nodes, edges, and their attributes. This design enables efficient operations and flexible attribute storage.

```mermaid
flowchart TD
    subgraph "Graph Data Structure"
        G["Graph Object"] --> NodeDict["_node Dict\n{node: attr_dict}"]
        G --> AdjDict["_adj Dict\n{node: {neighbor: edge_attr_dict}}"]
        G --> GraphDict["graph Dict\n{attribute_name: value}"]
        
        NodeDict --> NodeAttr["Node Attribute Dict\n{attr_name: value}"]
        AdjDict --> NeighborDict["Neighbor Dict\n{neighbor: edge_attr_dict}"]
        NeighborDict --> EdgeAttr["Edge Attribute Dict\n{attr_name: value}"]
    end
```

Sources: [networkx/classes/graph.py:233-273]()

### Internal Storage Details

The base Graph class uses the following primary dictionaries:

- `_node`: Maps nodes to their attribute dictionaries
- `_adj`: Maps nodes to adjacency dictionaries (neighbors)
- `graph`: Stores graph-level attributes

The underlying storage structure varies slightly between graph types:

| Graph Type | Internal Structure |
|------------|-------------------|
| Graph      | `_node` and `_adj` dictionaries |
| DiGraph    | `_node`, `_adj`/`_succ`, and `_pred` dictionaries |
| MultiGraph | `_node` and `_adj` with additional key level |
| MultiDiGraph | `_node`, `_succ`/`_adj`, and `_pred` with additional key level |

Sources: [networkx/classes/graph.py:311-375](), [networkx/classes/digraph.py:368-375](), [networkx/classes/multigraph.py:286-292]()

## Base Graph Class

The `Graph` class is the foundation for all other graph classes in NetworkX. It implements an undirected graph where nodes can be any hashable object (except None), and edges are represented as links between nodes.

### Key Features

- Undirected edges (bidirectional relationships between nodes)
- Self-loops are allowed (edges connecting a node to itself)
- No parallel/multi-edges (only one edge allowed between any two nodes)
- Node and edge attributes (arbitrary key-value pairs)

### Graph Construction and Initialization

A Graph can be created empty, from edge lists, dictionaries, or other graph sources:

```python
G = nx.Graph()                            # Empty graph
G = nx.Graph([(0, 1), (1, 2)])           # From edge list
G = nx.Graph({0: [1, 2], 1: [0, 2]})     # From adjacency dictionary 
G = nx.Graph(name="My Graph", day="Monday") # With graph attributes
```

The initialization process creates empty internal dictionaries and then populates them from any provided data source.

Sources: [networkx/classes/graph.py:339-380]()

### Node and Edge Management

Graph nodes and edges are managed through a set of methods that manipulate the underlying dictionary structure:

```mermaid
flowchart LR
    subgraph "Node Operations"
        AN["add_node()"] --> NOD["_node dict"]
        ANF["add_nodes_from()"] --> NOD
        RN["remove_node()"] --> NOD
        RNF["remove_nodes_from()"] --> NOD
    end
    
    subgraph "Edge Operations"
        AE["add_edge()"] --> ED["_adj dict"]
        AEF["add_edges_from()"] --> ED
        RE["remove_edge()"] --> ED
        REF["remove_edges_from()"] --> ED
    end
```

Sources: [networkx/classes/graph.py:524-743](), [networkx/classes/graph.py:906-1054]()

### View Classes and Data Access

NetworkX uses special "view" classes to provide read-only access to graph data:

- `NodeView`: Access to node data
- `EdgeView`: Access to edge data
- `AdjacencyView`: Access to adjacency data

These view objects allow dictionary-like access to the data while maintaining consistency with the underlying graph structure.

```python
G.nodes[0]['weight'] = 10        # Access node attributes
G.edges[1, 2]['weight'] = 5      # Access edge attributes
for n, nbrs in G.adj.items():    # Adjacency iteration
    print(n, nbrs)
```

Sources: [networkx/classes/graph.py:746-836](), [networkx/classes/reportviews.py:1-1200]()

## Directed Graph (DiGraph)

The `DiGraph` class extends the base `Graph` class to represent directed graphs where edges have a defined direction (from source to target).

### Key Features

- Directed edges (distinct source and target nodes)
- Separate tracking of incoming and outgoing edges
- Separate notions of predecessors and successors

### DiGraph Data Structure

DiGraphs maintain distinct data structures for tracking edge direction:

```mermaid
flowchart TD
    subgraph "DiGraph Specific Structure"
        DG["DiGraph Object"]
        DG --> N["_node Dict\n{node: attr_dict}"]
        DG --> S["_succ/_adj Dict\n{node: {successor: edge_attr_dict}}"]
        DG --> P["_pred Dict\n{node: {predecessor: edge_attr_dict}}"]
    end
```

Note that `_succ` and `_adj` refer to the same dictionary.

Sources: [networkx/classes/digraph.py:368-375]()

### Directional Operations

DiGraphs provide directional methods not available in undirected graphs:

- `in_edges()`: Returns incoming edges
- `out_edges()`: Returns outgoing edges
- `predecessors()`: Returns nodes with edges pointing to a given node
- `successors()`: Returns nodes that a given node points to
- `in_degree()`: Returns number of incoming edges
- `out_degree()`: Returns number of outgoing edges

Sources: [networkx/classes/digraph.py:384-437]()

## MultiGraph

The `MultiGraph` class extends the base `Graph` class to represent undirected graphs with multiple edges (parallel edges) allowed between any pair of nodes.

### Key Features

- Multiple edges between the same pair of nodes
- Each edge has a key identifier for disambiguation
- Default key assignment using `new_edge_key()` method

### MultiGraph Edge Structure

MultiGraphs add an additional layer to the edge storage hierarchy:

```mermaid
flowchart TD
    subgraph "MultiGraph Edge Structure"
        N1["Node"] --> N2["Neighbor"]
        N2 --> K["Key Dict\n{key: edge_attr_dict}"]
        K --> E["Edge Attributes\n{attr_name: value}"]
    end
```

Sources: [networkx/classes/multigraph.py:199-215]()

### Edge Key Management

Edge keys in MultiGraphs allow multiple edges between the same nodes:

```python
G = nx.MultiGraph()
G.add_edge(1, 2)               # Auto-assigned key (0)
G.add_edge(1, 2)               # Auto-assigned key (1)
G.add_edge(1, 2, key='special') # User-specified key
```

The `new_edge_key()` method determines the next available key when adding edges without a specified key.

Sources: [networkx/classes/multigraph.py:402-425](), [networkx/classes/multigraph.py:431-525]()

## MultiDiGraph

The `MultiDiGraph` class combines the features of `DiGraph` and `MultiGraph` to represent directed graphs with multiple edges allowed between any pair of nodes.

### Key Features

- Directed edges with defined source and target
- Multiple edges between the same source-target pair
- Separate tracking of incoming and outgoing multi-edges

### MultiDiGraph Data Structure

MultiDiGraphs combine the directed structure of DiGraphs with the multi-edge capability of MultiGraphs:

```mermaid
flowchart TD
    subgraph "MultiDiGraph Structure"
        MDG["MultiDiGraph Object"]
        MDG --> N["_node Dict\n{node: attr_dict}"]
        MDG --> S["_succ/_adj Dict\n{node: {successor: {key: edge_attr_dict}}}"]
        MDG --> P["_pred Dict\n{node: {predecessor: {key: edge_attr_dict}}}"]
    end
```

Sources: [networkx/classes/multidigraph.py:207-214](), [networkx/classes/multidigraph.py:302-364]()

## Factory Customization 

All graph classes in NetworkX allow customization of their internal dictionary factories, enabling users to modify the underlying data structures.

### Customizable Factories

```python
class CustomGraph(nx.Graph):
    # Customize factory for node dict
    node_dict_factory = OrderedDict
    # Customize factory for edge attributes 
    edge_attr_dict_factory = my_custom_dict_factory
```

The customizable factories include:

- `node_dict_factory`: Creates the dictionary of nodes
- `node_attr_dict_factory`: Creates node attribute dictionaries
- `adjlist_outer_dict_factory`: Creates outer adjacency dict
- `adjlist_inner_dict_factory`: Creates inner adjacency dict
- `edge_attr_dict_factory`: Creates edge attribute dictionaries
- `graph_attr_dict_factory`: Creates the graph attribute dictionary
- `edge_key_dict_factory`: (Multi* only) Creates the edge key dictionary

Sources: [networkx/classes/graph.py:316-321](), [networkx/classes/multigraph.py:286-292]()

## Converting Between Graph Types

NetworkX provides methods to convert between graph types:

- `to_directed()`: Convert undirected graph to directed
- `to_undirected()`: Convert directed graph to undirected
- `copy()`: Create a new copy of a graph

The `as_view=True` parameter creates lightweight views rather than full copies:

```python
G = nx.Graph()
# ... build graph ...
DG = G.to_directed()           # Full copy as DiGraph
DG_view = G.to_directed(as_view=True)  # View as DiGraph
```

Sources: [networkx/classes/function.py:526-543](), [networkx/classes/graph.py:323-337]()

## Key View Classes

NetworkX uses specialized view classes to provide efficient access to graph data:

| View Class | Purpose | Graph Types |
|------------|---------|-------------|
| NodeView | Access to nodes and their attributes | All |
| EdgeView | Access to edges and their attributes | Graph, DiGraph |
| MultiEdgeView | Access to multi-edges and their attributes | MultiGraph, MultiDiGraph |
| AdjacencyView | Access to adjacency information | All |
| DegreeView | Access to degree information | Graph, DiGraph |
| MultiDegreeView | Access to multi-degree information | MultiGraph, MultiDiGraph |
| InEdgeView/OutEdgeView | Access to in/out edges | DiGraph |
| InMultiEdgeView/OutMultiEdgeView | Access to in/out multi-edges | MultiDiGraph |

These views provide a read-only dict-like interface to the underlying graph data, with methods for data retrieval and iteration.

Sources: [networkx/classes/reportviews.py:1-1200](), [networkx/classes/graph.py:746-836](), [networkx/classes/coreviews.py:1-150]()

## Using Functional Interfaces 

In addition to the object-oriented interface, NetworkX provides functional equivalents for many graph operations:

```python
# Object-oriented approach
nodes = G.nodes()
edges = G.edges()
degree = G.degree()

# Functional equivalent
nodes = nx.nodes(G)
edges = nx.edges(G)
degree = nx.degree(G)
```

The functional interface wraps the object-oriented methods and provides a consistent interface across all graph types.

Sources: [networkx/classes/function.py:52-102]()

## Summary

NetworkX's graph classes provide a flexible foundation for graph algorithms and applications:

- `Graph`: For undirected graphs without parallel edges
- `DiGraph`: For directed graphs without parallel edges
- `MultiGraph`: For undirected graphs with parallel edges
- `MultiDiGraph`: For directed graphs with parallel edges

Their dict-of-dict structure enables efficient operations and flexible attribute storage, while factory customization allows for tailored implementations. Understanding these graph classes is essential for effectively working with the NetworkX library.

---

# Page: Basic Graph Types

# Basic Graph Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/classes/digraph.py](networkx/classes/digraph.py)
- [networkx/classes/function.py](networkx/classes/function.py)
- [networkx/classes/graph.py](networkx/classes/graph.py)
- [networkx/classes/multidigraph.py](networkx/classes/multidigraph.py)
- [networkx/classes/multigraph.py](networkx/classes/multigraph.py)
- [networkx/classes/tests/test_digraph.py](networkx/classes/tests/test_digraph.py)
- [networkx/classes/tests/test_function.py](networkx/classes/tests/test_function.py)
- [networkx/classes/tests/test_graph.py](networkx/classes/tests/test_graph.py)
- [networkx/classes/tests/test_multidigraph.py](networkx/classes/tests/test_multidigraph.py)
- [networkx/classes/tests/test_multigraph.py](networkx/classes/tests/test_multigraph.py)

</details>



This page documents the four fundamental graph types in NetworkX: Graph, DiGraph, MultiGraph, and MultiDiGraph. These classes provide the foundation for representing different kinds of networks that vary in directedness and support for parallel edges.

For more advanced concepts like views and data structures used by these graph types, see [Views and Data Structures](#2.3).

## Graph Type Taxonomy

The four basic graph types are categorized along two dimensions:

```mermaid
graph TD
    subgraph "Undirected"
        Graph["Graph"]
        MultiGraph["MultiGraph"]
    end
    
    subgraph "Directed"
        DiGraph["DiGraph"]
        MultiDiGraph["MultiDiGraph"]
    end
    
    Graph -->|"Add direction"| DiGraph
    Graph -->|"Allow parallel edges"| MultiGraph
    DiGraph -->|"Allow parallel edges"| MultiDiGraph
    MultiGraph -->|"Add direction"| MultiDiGraph
```

Sources: [networkx/classes/graph.py](https://github.com/networkx/networkx/blob/main/networkx/classes/graph.py), [networkx/classes/digraph.py](https://github.com/networkx/networkx/blob/main/networkx/classes/digraph.py), [networkx/classes/multigraph.py](https://github.com/networkx/networkx/blob/main/networkx/classes/multigraph.py), [networkx/classes/multidigraph.py](https://github.com/networkx/networkx/blob/main/networkx/classes/multidigraph.py)

## Inheritance Structure

The inheritance hierarchy shows how the graph classes build upon each other:

```mermaid
classDiagram
    Graph <|-- DiGraph
    Graph <|-- MultiGraph
    DiGraph <|-- MultiDiGraph
    MultiGraph <|-- MultiDiGraph
    
    class Graph {
        +graph
        +_node
        +_adj
        +add_node()
        +add_edge()
        +remove_node()
        +remove_edge()
    }
    
    class DiGraph {
        +_pred
        +_succ
        +in_edges()
        +out_edges()
        +predecessors()
        +successors()
    }
    
    class MultiGraph {
        +edge_key_dict_factory
        +new_edge_key()
    }
    
    class MultiDiGraph {
        +in_edges()
        +out_edges()
        +predecessors()
        +successors()
        +new_edge_key()
    }
```

Sources: [networkx/classes/graph.py:71-309](https://github.com/networkx/networkx/blob/main/networkx/classes/graph.py#L71-L309), [networkx/classes/digraph.py:88-328](https://github.com/networkx/networkx/blob/main/networkx/classes/digraph.py#L88-L328), [networkx/classes/multigraph.py:15-286](https://github.com/networkx/networkx/blob/main/networkx/classes/multigraph.py#L15-L286), [networkx/classes/multidigraph.py:23-294](https://github.com/networkx/networkx/blob/main/networkx/classes/multidigraph.py#L23-L294)

## Graph Class (Undirected Graph)

The `Graph` class is the base class for representing undirected graphs. It's defined in [networkx/classes/graph.py](https://github.com/networkx/networkx/blob/main/networkx/classes/graph.py).

### Key Features

- Undirected edges
- Self-loops allowed (an edge connecting a node to itself)
- No parallel edges (only one edge between any pair of nodes)
- Support for node, edge, and graph attributes

### Data Structure

```mermaid
graph TD
    G["G (Graph instance)"] -->|"._node"| NodeDict["Node dict: {node_id: attribute_dict}"]
    G -->|"._adj"| AdjDict["Adjacency dict: {node_id: {neighbor_id: attribute_dict}}"]
    G -->|".graph"| GraphDict["Graph attributes dict"]
    
    NodeDict -->|"Example"| NodeEx["{1: {'time': '5pm'}, <br>2: {}, <br>3: {}}"]
    AdjDict -->|"Example"| AdjEx["{1: {2: {'weight': 4.7}}, <br>2: {1: {'weight': 4.7}, 3: {}}, <br>3: {2: {}}}"]
    GraphDict -->|"Example"| GraphEx["{'name': 'example'}"]
```

Sources: [networkx/classes/graph.py:233-238](https://github.com/networkx/networkx/blob/main/networkx/classes/graph.py#L233-L238), [networkx/classes/graph.py:372-375](https://github.com/networkx/networkx/blob/main/networkx/classes/graph.py#L372-L375)

## DiGraph Class (Directed Graph)

The `DiGraph` class extends the `Graph` class to represent directed graphs. It's defined in [networkx/classes/digraph.py](https://github.com/networkx/networkx/blob/main/networkx/classes/digraph.py).

### Key Features

- Directed edges
- Self-loops allowed
- No parallel edges
- Additional methods for directed graphs (in_edges, out_edges, predecessors, successors)

### Data Structure

```mermaid
graph TD
    G["G (DiGraph instance)"] -->|"._node"| NodeDict["Node dict: {node_id: attribute_dict}"]
    G -->|"._succ"| SuccDict["Successor dict: {node_id: {successor_id: attribute_dict}}"]
    G -->|"._pred"| PredDict["Predecessor dict: {node_id: {predecessor_id: attribute_dict}}"]
    G -->|".graph"| GraphDict["Graph attributes dict"]
    G -.->|"._adj"| SuccDict
    
    NodeDict -->|"Example"| NodeEx["{1: {}, 2: {}, 3: {}}"]
    SuccDict -->|"Example"| SuccEx["{1: {2: {}}, <br>2: {3: {}}, <br>3: {1: {}}}"]
    PredDict -->|"Example"| PredEx["{1: {3: {}}, <br>2: {1: {}}, <br>3: {2: {}}}"]
    GraphDict -->|"Example"| GraphEx["{'name': 'example'}"]
```

Note: In a `DiGraph`, `_adj` is identical to `_succ` (it's a reference to the same dictionary).

Sources: [networkx/classes/digraph.py:250-263](https://github.com/networkx/networkx/blob/main/networkx/classes/digraph.py#L250-L263), [networkx/classes/digraph.py:367-373](https://github.com/networkx/networkx/blob/main/networkx/classes/digraph.py#L367-L373)

## MultiGraph Class (Undirected Multigraph)

The `MultiGraph` class extends the `Graph` class to allow multiple edges between the same pair of nodes. It's defined in [networkx/classes/multigraph.py](https://github.com/networkx/networkx/blob/main/networkx/classes/multigraph.py).

### Key Features

- Undirected edges
- Self-loops allowed
- Multiple edges between the same pair of nodes (distinguished by keys)
- Edge keys can be any hashable object (defaults to integer keys starting from 0)

### Data Structure

```mermaid
graph TD
    G["G (MultiGraph instance)"] -->|"._node"| NodeDict["Node dict: {node_id: attribute_dict}"]
    G -->|"._adj"| AdjDict["Adjacency dict: {node_id: {neighbor_id: {key: attribute_dict}}}"]
    G -->|".graph"| GraphDict["Graph attributes dict"]
    
    NodeDict -->|"Example"| NodeEx["{1: {}, 2: {}}"]
    AdjDict -->|"Example"| AdjEx["{1: {2: {'first': {'weight': 3}, <br>'second': {'weight': 5}}}, <br>2: {1: {'first': {'weight': 3}, <br>'second': {'weight': 5}}}}"]
    GraphDict -->|"Example"| GraphEx["{'name': 'example'}"]
```

Sources: [networkx/classes/multigraph.py:199-205](https://github.com/networkx/networkx/blob/main/networkx/classes/multigraph.py#L199-L205), [networkx/classes/multigraph.py:291-293](https://github.com/networkx/networkx/blob/main/networkx/classes/multigraph.py#L291-L293)

## MultiDiGraph Class (Directed Multigraph)

The `MultiDiGraph` class combines features of `DiGraph` and `MultiGraph` to represent directed graphs with multiple edges between the same pair of nodes. It's defined in [networkx/classes/multidigraph.py](https://github.com/networkx/networkx/blob/main/networkx/classes/multidigraph.py).

### Key Features

- Directed edges
- Self-loops allowed
- Multiple edges between the same pair of nodes
- Combines features of `DiGraph` and `MultiGraph`

### Data Structure

```mermaid
graph TD
    G["G (MultiDiGraph instance)"] -->|"._node"| NodeDict["Node dict: {node_id: attribute_dict}"]
    G -->|"._succ"| SuccDict["Successor dict: {node_id: {successor_id: {key: attribute_dict}}}"]
    G -->|"._pred"| PredDict["Predecessor dict: {node_id: {predecessor_id: {key: attribute_dict}}}"]
    G -->|".graph"| GraphDict["Graph attributes dict"]
    G -.->|"._adj"| SuccDict
    
    NodeDict -->|"Example"| NodeEx["{1: {}, 2: {}}"]
    SuccDict -->|"Example"| SuccEx["{1: {2: {'first': {'weight': 3}, <br>'second': {'weight': 5}}}, <br>2: {1: {0: {'weight': 2}}}}"]
    PredDict -->|"Example"| PredEx["{1: {2: {0: {'weight': 2}}}, <br>2: {1: {'first': {'weight': 3}, <br>'second': {'weight': 5}}}}"]
    GraphDict -->|"Example"| GraphEx["{'name': 'example'}"]
```

Sources: [networkx/classes/multidigraph.py:207-215](https://github.com/networkx/networkx/blob/main/networkx/classes/multidigraph.py#L207-L215), [networkx/classes/multidigraph.py:302-304](https://github.com/networkx/networkx/blob/main/networkx/classes/multidigraph.py#L302-L304)

## Visual Comparison of Graph Types

The following diagram shows the same logical graph represented using each of the four graph types:

```mermaid
graph TD
    subgraph "Graph"
        A1(("1")) --- B1(("2"))
        B1 --- C1(("3"))
        C1 --- A1
    end
    
    subgraph "DiGraph"
        A2(("1")) --> B2(("2"))
        B2 --> C2(("3"))
        C2 --> A2
    end
    
    subgraph "MultiGraph"
        A3(("1")) -- "key=0" --- B3(("2"))
        A3 -- "key=1" --- B3
        B3 --- C3(("3"))
        C3 --- A3
    end
    
    subgraph "MultiDiGraph"
        A4(("1")) -- "key=0" --> B4(("2"))
        A4 -- "key=1" --> B4
        B4 --> C4(("3"))
        C4 --> A4
    end
```

Sources: [networkx/classes/graph.py](https://github.com/networkx/networkx/blob/main/networkx/classes/graph.py), [networkx/classes/digraph.py](https://github.com/networkx/networkx/blob/main/networkx/classes/digraph.py), [networkx/classes/multigraph.py](https://github.com/networkx/networkx/blob/main/networkx/classes/multigraph.py), [networkx/classes/multidigraph.py](https://github.com/networkx/networkx/blob/main/networkx/classes/multidigraph.py)

## Common Operations

All graph types support these core operations:

| Operation | Graph | DiGraph | MultiGraph | MultiDiGraph |
|-----------|-------|---------|------------|--------------|
| Add node | `G.add_node(n, **attr)` | Same | Same | Same |
| Add edge | `G.add_edge(u, v, **attr)` | Same | `G.add_edge(u, v, key=None, **attr)` | Same as MultiGraph |
| Remove node | `G.remove_node(n)` | Same | Same | Same |
| Remove edge | `G.remove_edge(u, v)` | Same | `G.remove_edge(u, v, key=None)` | Same as MultiGraph |
| Get node data | `G.nodes[n]` | Same | Same | Same |
| Get edge data | `G[u][v]` | Same | `G[u][v][key]` | Same as MultiGraph |
| Iterate nodes | `for n in G:` | Same | Same | Same |
| Iterate edges | `for u, v in G.edges():` | Same | `for u, v, k in G.edges(keys=True):` | Same as MultiGraph |

Sources: [networkx/classes/function.py:52-101](https://github.com/networkx/networkx/blob/main/networkx/classes/function.py#L52-L101), [networkx/classes/graph.py:524-651](https://github.com/networkx/networkx/blob/main/networkx/classes/graph.py#L524-L651), [networkx/classes/multigraph.py:431-525](https://github.com/networkx/networkx/blob/main/networkx/classes/multigraph.py#L431-L525)

## Conversion Between Graph Types

NetworkX provides methods to convert between different graph types:

```mermaid
graph LR
    Graph <-->|"to_directed() / to_undirected()"| DiGraph
    MultiGraph <-->|"to_directed() / to_undirected()"| MultiDiGraph
    Graph -->|"Create MultiGraph<br>and copy edges"| MultiGraph
    DiGraph -->|"Create MultiDiGraph<br>and copy edges"| MultiDiGraph
```

Method examples:
- To convert between directed and undirected: `G.to_directed()` and `G.to_undirected()`
- To convert between regular and multi-graphs: Create a new graph of the desired type and copy nodes and edges

Sources: [networkx/classes/function.py:526-543](https://github.com/networkx/networkx/blob/main/networkx/classes/function.py#L526-L543), [networkx/classes/graph.py:323-337](https://github.com/networkx/networkx/blob/main/networkx/classes/graph.py#L323-L337), [networkx/classes/multigraph.py:294-308](https://github.com/networkx/networkx/blob/main/networkx/classes/multigraph.py#L294-L308)

## When to Use Each Graph Type

| Graph Type | Use Cases |
|------------|-----------|
| **Graph** | Simple undirected networks with at most one edge between nodes:<br>- Social networks (friendship connections)<br>- Collaboration networks<br>- Physical infrastructure (with simple connections) |
| **DiGraph** | Networks where direction matters:<br>- Citation networks<br>- Web page links<br>- Flow networks<br>- Food webs |
| **MultiGraph** | Undirected networks with multiple connections between the same nodes:<br>- Transportation networks (multiple roads between cities)<br>- Telecommunications (multiple connections between devices)<br>- Social networks with different relationship types |
| **MultiDiGraph** | Directed networks with multiple connections:<br>- Flight networks (multiple airlines between airports)<br>- Communication networks (different message types)<br>- Multiple transaction types between accounts |

Sources: [networkx/classes/graph.py:72-103](https://github.com/networkx/networkx/blob/main/networkx/classes/graph.py#L72-L103), [networkx/classes/digraph.py:89-120](https://github.com/networkx/networkx/blob/main/networkx/classes/digraph.py#L89-L120), [networkx/classes/multigraph.py:16-67](https://github.com/networkx/networkx/blob/main/networkx/classes/multigraph.py#L16-L67), [networkx/classes/multidigraph.py:24-74](https://github.com/networkx/networkx/blob/main/networkx/classes/multidigraph.py#L24-L74)

---

# Page: MultiGraphs

# MultiGraphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/classes/digraph.py](networkx/classes/digraph.py)
- [networkx/classes/function.py](networkx/classes/function.py)
- [networkx/classes/graph.py](networkx/classes/graph.py)
- [networkx/classes/multidigraph.py](networkx/classes/multidigraph.py)
- [networkx/classes/multigraph.py](networkx/classes/multigraph.py)
- [networkx/classes/tests/test_digraph.py](networkx/classes/tests/test_digraph.py)
- [networkx/classes/tests/test_function.py](networkx/classes/tests/test_function.py)
- [networkx/classes/tests/test_graph.py](networkx/classes/tests/test_graph.py)
- [networkx/classes/tests/test_multidigraph.py](networkx/classes/tests/test_multidigraph.py)
- [networkx/classes/tests/test_multigraph.py](networkx/classes/tests/test_multigraph.py)

</details>



This document explains the MultiGraph and MultiDiGraph classes in NetworkX, which support multiple edges between the same pair of nodes. If you're looking for information about the base Graph class, see [Basic Graph Types](#2.1), or for information about Views and internal data structures, see [Views and Data Structures](#2.3).

## Overview

In NetworkX, a MultiGraph is an undirected graph class that allows multiple edges (parallel edges) between the same nodes. Similarly, a MultiDiGraph is a directed graph class that supports multiple edges. The key difference from the basic Graph and DiGraph classes is the ability to store multiple edges between the same pair of nodes, with each edge uniquely identified by a key.

MultiGraphs are useful for modeling systems where multiple relationships can exist between the same entities, such as:
- Transportation networks with multiple routes between locations
- Social networks with different types of relationships between people
- Network flows with multiple channels between nodes
- Citation networks where papers cite other papers multiple times

Sources: [networkx/classes/multigraph.py:1-22](networkx/classes/multigraph.py:1-22), [networkx/classes/multidigraph.py:1-37](networkx/classes/multidigraph.py:1-37)

## Class Hierarchy

MultiGraph and MultiDiGraph fit into the NetworkX class hierarchy as follows:

```mermaid
classDiagram
    class Graph {
        +single edge between nodes
        +undirected
    }
    class DiGraph {
        +single edge between nodes
        +directed
    }
    class MultiGraph {
        +multiple edges between nodes
        +undirected
    }
    class MultiDiGraph {
        +multiple edges between nodes
        +directed
    }
    
    Graph <|-- MultiGraph : inherits
    DiGraph <|-- MultiDiGraph : inherits
    MultiGraph <|-- MultiDiGraph : inherits
```

MultiGraph inherits from the base Graph class, while MultiDiGraph inherits from both MultiGraph and DiGraph. This inheritance structure allows MultiDiGraph to leverage functionality from both the directed graph implementation and the multi-edge graph implementation.

Sources: [networkx/classes/multigraph.py:15](networkx/classes/multigraph.py:15), [networkx/classes/multidigraph.py:23](networkx/classes/multidigraph.py:23)

## Key Differences from Basic Graphs

### Edge Representation

The primary difference between Graph/DiGraph and MultiGraph/MultiDiGraph is how edges are represented:

```mermaid
graph TD
    subgraph "Graph/DiGraph"
        A1["Node A"] --- B1["Node B"]
        C1["Node C"] --- D1["Node D"]
    end
    
    subgraph "MultiGraph/MultiDiGraph"
        A2["Node A"] --- |"key=0"| B2["Node B"]
        A2 --- |"key=1"| B2
        A2 --- |"key='route_1'"| B2
        C2["Node C"] --- |"key=0"| D2["Node D"]
    end
```

In a MultiGraph, each edge between nodes is distinguished by a unique key (by default, the lowest unused integer). This allows multiple distinct edges to exist between the same pair of nodes.

Sources: [networkx/classes/multigraph.py:15-31](networkx/classes/multigraph.py:15-31), [networkx/classes/multidigraph.py:23-36](networkx/classes/multidigraph.py:23-36)

### Data Structure Comparison

Basic graphs use a dict-of-dict structure, while multigraphs use a more complex dict-of-dict-of-dict-of-dict structure to accommodate the additional edge keys:

```mermaid
graph TD
    subgraph "Graph Data Structure"
        GN["G._node"] --> N1["node dict"]
        G["G._adj"] --> A1["adjacency dict"]
        A1 --> N1A["node 1 adjacency dict"]
        A1 --> N2A["node 2 adjacency dict"]
        N1A --> E12["edge (1,2) attribute dict"]
        N2A --> E21["edge (2,1) attribute dict"]
    end
    
    subgraph "MultiGraph Data Structure"
        MGN["G._node"] --> MN1["node dict"]
        MG["G._adj"] --> MA1["adjacency dict"]
        MA1 --> MN1A["node 1 adjacency dict"]
        MA1 --> MN2A["node 2 adjacency dict"]
        MN1A --> ME12["edge (1,2) key dict"]
        MN2A --> ME21["edge (2,1) key dict"]
        ME12 --> K0["key 0 attribute dict"]
        ME12 --> K1["key 1 attribute dict"]
        ME12 --> K2["key 'special' attribute dict"]
        ME21 --> K0C["key 0 attribute dict"]
        ME21 --> K1C["key 1 attribute dict"]
        ME21 --> K2C["key 'special' attribute dict"]
    end
```

Sources: [networkx/classes/multigraph.py:199-215](networkx/classes/multigraph.py:199-215), [networkx/classes/multidigraph.py:207-224](networkx/classes/multidigraph.py:207-224)

## Creating MultiGraphs

Creating MultiGraph and MultiDiGraph objects follows the same pattern as other graph types in NetworkX:

```python
import networkx as nx

# Empty MultiGraph
G = nx.MultiGraph()

# MultiGraph from edge list
G = nx.MultiGraph([(1, 2), (1, 2), (2, 3)])  # Creates 2 edges between nodes 1 and 2

# MultiDiGraph
D = nx.MultiDiGraph()
D = nx.MultiDiGraph([(1, 2), (2, 1)])  # Creates directed edges in both directions
```

Sources: [networkx/classes/multigraph.py:310-364](networkx/classes/multigraph.py:310-364), [networkx/classes/multidigraph.py:302-363](networkx/classes/multidigraph.py:302-363)

## Working with Edge Keys

### Adding Edges with Keys

The `add_edge` method allows specifying a key for the new edge:

```python
G = nx.MultiGraph()

# Add edge with automatic key assignment (will be 0)
key0 = G.add_edge(1, 2)
print(key0)  # 0

# Add edge with specific key
G.add_edge(1, 2, key='route_66')

# Add edge with attributes
G.add_edge(1, 2, key='special', weight=10, color='red')
```

If no key is provided, the `new_edge_key` method is used to generate a new key (defaults to the lowest unused integer).

Sources: [networkx/classes/multigraph.py:431-526](networkx/classes/multigraph.py:431-526), [networkx/classes/multidigraph.py:417-444](networkx/classes/multidigraph.py:417-444)

### Accessing Edge Data

To access edge data in a MultiGraph, you need to specify the edge key:

```python
G = nx.MultiGraph()
G.add_edge(1, 2, key=0, weight=3)
G.add_edge(1, 2, key='special', weight=5)

# Access via subscripting
print(G[1][2][0])  # {'weight': 3}
print(G[1][2]['special'])  # {'weight': 5}

# Access via .edges
print(G.edges[1, 2, 0])  # {'weight': 3}
print(G.edges[1, 2, 'special'])  # {'weight': 5}
```

Sources: [networkx/classes/multigraph.py:120-147](networkx/classes/multigraph.py:120-147), [networkx/classes/multidigraph.py:171-183](networkx/classes/multidigraph.py:171-183)

## Edge Iteration

MultiGraph provides several methods for iterating over edges, with options to include edge keys and data:

```python
G = nx.MultiGraph()
G.add_edge(1, 2, key=0, weight=3)
G.add_edge(1, 2, key=1, weight=5)
G.add_edge(2, 3, key=0, color='red')

# Iterate over all edges (returns node pairs by default)
for u, v in G.edges():
    print(u, v)

# Iterate with keys
for u, v, k in G.edges(keys=True):
    print(u, v, k)

# Iterate with data
for u, v, d in G.edges(data=True):
    print(u, v, d)

# Iterate with keys and data
for u, v, k, d in G.edges(keys=True, data=True):
    print(u, v, k, d)
```

For MultiDiGraph, you can also use `in_edges()` and `out_edges()` to iterate over incoming and outgoing edges respectively.

Sources: [networkx/classes/multigraph.py:134-182](networkx/classes/multigraph.py:134-182), [networkx/classes/multidigraph.py:176-190](networkx/classes/multidigraph.py:176-190)

## Internal Data Structure

### Dict-of-Dict-of-Dict-of-Dict

MultiGraph uses a complex nested dictionary structure to store its data:

```mermaid
graph TD
    subgraph "MultiGraph Internal Structure"
        adj["G._adj: adjlist_outer_dict_factory"]
        node["G._node: node_dict_factory"]
        
        adj --> n1adj["Node 1: adjlist_inner_dict_factory"]
        adj --> n2adj["Node 2: adjlist_inner_dict_factory"]
        
        n1adj --> n1n2keys["Node 2: edge_key_dict_factory"]
        n2adj --> n2n1keys["Node 1: edge_key_dict_factory"]
        
        n1n2keys --> k1["Key 0: edge_attr_dict_factory"]
        n1n2keys --> k2["Key 1: edge_attr_dict_factory"]
        n1n2keys --> k3["Key 'special': edge_attr_dict_factory"]
        
        n2n1keys --> k1c["Key 0: edge_attr_dict_factory"]
        n2n1keys --> k2c["Key 1: edge_attr_dict_factory"]
        n2n1keys --> k3c["Key 'special': edge_attr_dict_factory"]
        
        node --> n1attrs["Node 1: node_attr_dict_factory"]
        node --> n2attrs["Node 2: node_attr_dict_factory"]
        
        k1 --> attr1["weight: 3"]
        k2 --> attr2["color: 'red'"]
        k3 --> attr3["type: 'special'"]
    end
```

Each level in this structure is created using customizable factory functions:

- `node_dict_factory`: Creates the dict for nodes
- `adjlist_outer_dict_factory`: Creates the outer adjacency dict
- `adjlist_inner_dict_factory`: Creates the inner adjacency dict
- `edge_key_dict_factory`: Creates the dict holding edge keys
- `edge_attr_dict_factory`: Creates the dict for edge attributes

For undirected MultiGraph, the edge dicts are shared between directions (`G._adj[u][v][k] is G._adj[v][u][k]`).

For MultiDiGraph, there are additional dictionaries for predecessor and successor relationships:
- `G._succ`: Outgoing edges (identical to `G._adj`)
- `G._pred`: Incoming edges

Sources: [networkx/classes/multigraph.py:199-245](networkx/classes/multigraph.py:199-245), [networkx/classes/multidigraph.py:207-258](networkx/classes/multidigraph.py:207-258)

## Edge Key Assignment

When adding an edge without specifying a key, MultiGraph uses the `new_edge_key` method to generate a unique key:

```python
def new_edge_key(self, u, v):
    """Returns an unused key for edges between nodes `u` and `v`.

    The nodes `u` and `v` do not need to be already in the graph.

    Notes
    -----
    In the standard MultiGraph class the new key is the number of existing
    edges between `u` and `v` (increased if necessary to ensure unused).
    The first edge will have key 0, then 1, etc. If an edge is removed
    further new_edge_keys may not be in this order.

    Parameters
    ----------
    u, v : nodes

    Returns
    -------
    key : int
    """
    try:
        keydict = self._adj[u][v]
    except KeyError:
        return 0
    key = len(keydict)
    while key in keydict:
        key += 1
    return key
```

This method ensures that each edge between a pair of nodes has a unique key, starting from 0 and incrementing as needed.

Sources: [networkx/classes/multigraph.py:402-429](networkx/classes/multigraph.py:402-429)

## MultiDiGraph Specific Features

MultiDiGraph inherits from both MultiGraph and DiGraph, combining the features of both. Some key differences and additional features:

### Successor and Predecessor Access

MultiDiGraph provides methods for accessing successors and predecessors:

```python
D = nx.MultiDiGraph()
D.add_edge(1, 2)
D.add_edge(2, 3)
D.add_edge(3, 1)

# Successors of node 1
print(list(D.successors(1)))  # [2]

# Predecessors of node 1
print(list(D.predecessors(1)))  # [3]
```

### Directional Edge Views

MultiDiGraph provides views for incoming and outgoing edges:

```python
D = nx.MultiDiGraph()
D.add_edge(1, 2, key=0, weight=3)
D.add_edge(1, 2, key=1, weight=5)
D.add_edge(2, 1, weight=2)

# Outgoing edges from node 1
print(list(D.out_edges(1, keys=True, data=True)))  
# [(1, 2, 0, {'weight': 3}), (1, 2, 1, {'weight': 5})]

# Incoming edges to node 1
print(list(D.in_edges(1, keys=True, data=True)))  
# [(2, 1, 0, {'weight': 2})]
```

### Adjacency Views

MultiDiGraph provides three adjacency views:
- `G.adj`: General adjacency view (identical to `G.succ`)
- `G.succ`: Successor view for outgoing edges
- `G.pred`: Predecessor view for incoming edges

Sources: [networkx/classes/multidigraph.py:366-415](networkx/classes/multidigraph.py:366-415), [networkx/classes/multidigraph.py:169-204](networkx/classes/multidigraph.py:169-204)

## Converting Between Graph Types

NetworkX provides methods to convert between different graph types:

```python
# Create a MultiGraph
MG = nx.MultiGraph()
MG.add_edge(1, 2, key=0, weight=3)
MG.add_edge(1, 2, key=1, weight=5)
MG.add_edge(2, 3)

# Convert to regular Graph
G = nx.Graph(MG)  # Loses parallel edges, keeps only one edge per node pair

# Convert to DiGraph
DG = MG.to_directed()  # Creates a MultiDiGraph

# Convert MultiDiGraph to undirected MultiGraph
MDG = nx.MultiDiGraph()
MDG.add_edge(1, 2)
MDG.add_edge(2, 1)
MG2 = MDG.to_undirected()  # Combines edges in both directions
```

When converting from a multigraph to a regular graph, only one edge is kept between each pair of nodes. The attributes of this edge will be those of an arbitrary edge from the original multigraph.

Sources: [networkx/classes/multigraph.py:94-109](networkx/classes/multigraph.py:94-109), [networkx/classes/multidigraph.py:153-166](networkx/classes/multidigraph.py:153-166)

## Common Use Cases

### Weighted MultiGraph

```python
G = nx.MultiGraph()

# Add multiple weighted edges between the same nodes
G.add_edge(1, 2, weight=3)
G.add_edge(1, 2, weight=5)
G.add_edge(2, 3, weight=7)

# Calculate total weight between nodes 1 and 2
total_weight = sum(data['weight'] for _, _, data in G.edges(data=True) 
                  if (_, _) == (1, 2) or (_, _) == (2, 1))
```

### Transportation Network

```python
G = nx.MultiGraph()

# Add multiple routes between cities
G.add_edge("New York", "Boston", key="bus", travel_time=4.5, cost=40)
G.add_edge("New York", "Boston", key="train", travel_time=3.5, cost=70)
G.add_edge("New York", "Boston", key="plane", travel_time=1.0, cost=150)

# Find the fastest route
fastest_route = min([(k, d["travel_time"]) for k, d in G["New York"]["Boston"].items()], 
                   key=lambda x: x[1])
```

### Graph Density

Note that for multigraphs, the density can exceed 1.0 since multiple edges can exist between nodes:

```python
G = nx.MultiGraph()
G.add_edges_from([(1, 2), (1, 2), (1, 3), (2, 3), (2, 3), (2, 3)])

# Calculate density
density = nx.density(G)  # Can exceed 1.0 for multigraphs
```

Sources: [networkx/classes/function.py:105-137](networkx/classes/function.py:105-137)

## Notes and Caveats

1. **NetworkX algorithms**: Many NetworkX algorithms designed for weighted graphs cannot use multigraphs directly because it's not clear how to handle multiedge weights. Convert to a Graph using edge attribute 'weight' to enable weighted graph algorithms.

2. **Edge iteration**: When iterating over edges with `G.edges()`, each edge will appear multiple times if there are parallel edges between the same nodes. Use `keys=True` to differentiate them.

3. **Edge removal**: When removing an edge with `G.remove_edge(u, v)` without specifying a key, all edges between `u` and `v` are removed.

4. **Edge keys**: Edge keys should be hashable Python objects, typically integers or strings.

5. **Dict-like access**: Edge data can be accessed via the graph's adjacency structure (`G[u][v][key]`) or via the edges view (`G.edges[u, v, key]`).

Sources: [networkx/classes/multigraph.py:431-491](networkx/classes/multigraph.py:431-491), [networkx/classes/multidigraph.py:417-444](networkx/classes/multidigraph.py:417-444)

---

# Page: Views and Data Structures

# Views and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/classes/digraph.py](networkx/classes/digraph.py)
- [networkx/classes/function.py](networkx/classes/function.py)
- [networkx/classes/graph.py](networkx/classes/graph.py)
- [networkx/classes/multidigraph.py](networkx/classes/multidigraph.py)
- [networkx/classes/multigraph.py](networkx/classes/multigraph.py)
- [networkx/classes/tests/test_digraph.py](networkx/classes/tests/test_digraph.py)
- [networkx/classes/tests/test_function.py](networkx/classes/tests/test_function.py)
- [networkx/classes/tests/test_graph.py](networkx/classes/tests/test_graph.py)
- [networkx/classes/tests/test_multidigraph.py](networkx/classes/tests/test_multidigraph.py)
- [networkx/classes/tests/test_multigraph.py](networkx/classes/tests/test_multigraph.py)
- [networkx/convert.py](networkx/convert.py)
- [networkx/convert_matrix.py](networkx/convert_matrix.py)
- [networkx/linalg/attrmatrix.py](networkx/linalg/attrmatrix.py)
- [networkx/tests/test_convert.py](networkx/tests/test_convert.py)
- [networkx/tests/test_convert_numpy.py](networkx/tests/test_convert_numpy.py)
- [networkx/tests/test_convert_pandas.py](networkx/tests/test_convert_pandas.py)
- [networkx/tests/test_convert_scipy.py](networkx/tests/test_convert_scipy.py)

</details>



This page explains the key view classes and data structures used in NetworkX for accessing and representing graph elements. Views provide efficient, read-only access to graph data without copying, while presenting convenient interfaces for working with nodes, edges, adjacency information, and node degrees.

## Introduction to Views in NetworkX

NetworkX uses view objects to provide read-only access to graph data. These views are generated on-demand and present a consistent interface for working with graph elements. View objects are memory-efficient because they don't copy the underlying data, making them particularly valuable for large graphs.

The four primary view types in NetworkX are:

1. **NodeView**: Access nodes and node attributes 
2. **EdgeView**: Access edges and edge attributes
3. **AdjacencyView**: Access neighbor information
4. **DegreeView**: Access node degree information

These views are typically accessed through properties of graph objects: `G.nodes`, `G.edges`, `G.adj`, and `G.degree`.

```mermaid
graph TD
    subgraph "Graph View Objects"
        G["Graph G"] --> NV["G.nodes<br>NodeView"]
        G --> EV["G.edges<br>EdgeView"]
        G --> AV["G.adj<br>AdjacencyView"]
        G --> DV["G.degree<br>DegreeView"]
    end
    
    subgraph "Return Types & Methods"
        NV --> Node["Node set operations"]
        NV --> NDA["Node attribute dict-like access<br>G.nodes[n]['attr']"]
        NV --> NDV["NodeDataView<br>G.nodes(data='attr')"]
        
        EV --> Edge["Edge iteration"]
        EV --> EDA["Edge attribute dict-like access<br>G.edges[u,v]['attr']"]
        EV --> EDV["EdgeDataView<br>G.edges(data='attr')"]
        
        AV --> Adj["Adjacency dict-like access<br>G.adj[u][v]['attr']"]
        
        DV --> Deg["Degree dict-like access<br>G.degree[n]"]
        DV --> DegW["Weighted degree<br>G.degree(weight='attr')"]
    end
```

Sources: [networkx/classes/graph.py:371-837](networkx/classes/graph.py:371-837), [networkx/classes/function.py:52-102](networkx/classes/function.py:52-102)

## Core Graph Data Structures

Graph objects in NetworkX use dictionary-based data structures to store graph elements and their attributes.

### Main Internal Dictionaries

```mermaid
classDiagram
    class Graph {
        +graph : dict
        -_node : dict
        -_adj : dict
        +__init__(incoming_graph_data, **attr)
        +nodes() NodeView
        +edges() EdgeView
        +adj() AdjacencyView
        +degree() DegreeView
    }

    class DiGraph {
        +graph : dict
        -_node : dict
        -_adj/_succ : dict
        -_pred : dict
        +__init__(incoming_graph_data, **attr)
        +nodes() NodeView
        +edges() EdgeView
        +in_edges() InEdgeView
        +out_edges() OutEdgeView
        +adj() AdjacencyView
        +succ() AdjacencyView
        +pred() AdjacencyView
        +degree() DiDegreeView
        +in_degree() InDegreeView
        +out_degree() OutDegreeView
    }

    class MultiGraph {
        +graph : dict
        -_node : dict
        -_adj : dict
        -edge_key_dict_factory : function
        +__init__(incoming_graph_data, **attr)
        +nodes() NodeView
        +edges() MultiEdgeView
        +adj() MultiAdjacencyView
        +degree() MultiDegreeView
    }

    class MultiDiGraph {
        +graph : dict
        -_node : dict
        -_adj/_succ : dict
        -_pred : dict
        -edge_key_dict_factory : function
        +__init__(incoming_graph_data, **attr)
        +nodes() NodeView
        +edges() MultiEdgeView
        +in_edges() InMultiEdgeView
        +out_edges() OutMultiEdgeView
        +adj() MultiAdjacencyView
        +succ() MultiAdjacencyView
        +pred() MultiAdjacencyView
        +degree() DiMultiDegreeView
        +in_degree() InMultiDegreeView
        +out_degree() OutMultiDegreeView
    }
    
    Graph <|-- DiGraph
    Graph <|-- MultiGraph
    MultiGraph <|-- MultiDiGraph
```

Sources: [networkx/classes/graph.py:310-375](networkx/classes/graph.py:310-375), [networkx/classes/digraph.py:334-376](networkx/classes/digraph.py:334-376), [networkx/classes/multigraph.py:310-371](networkx/classes/multigraph.py:310-371), [networkx/classes/multidigraph.py:302-404](networkx/classes/multidigraph.py:302-404)

### Dictionary Structure for Different Graph Types

```mermaid
graph TD
    subgraph "Graph Dictionary Structure"
        GG["Graph G"] --- G_graph["G.graph<br>Graph attributes"]
        GG --- G_node["G._node<br>Node attributes"]
        GG --- G_adj["G._adj<br>Adjacency structure"]
        
        G_node --- n1["n1: {attr1: val1, ...}"]
        G_node --- n2["n2: {attr1: val1, ...}"]
        
        G_adj --- adj_n1["n1: {...}"]
        G_adj --- adj_n2["n2: {...}"]
        
        adj_n1 --- e_n1_n2["n2: {attr1: val1, ...}"]
        adj_n2 --- e_n2_n1["n1: {attr1: val1, ...}"]
    end
    
    subgraph "DiGraph Dictionary Structure"
        DG["DiGraph G"] --- DG_graph["G.graph<br>Graph attributes"]
        DG --- DG_node["G._node<br>Node attributes"]
        DG --- DG_adj["G._adj/G._succ<br>Successors"]
        DG --- DG_pred["G._pred<br>Predecessors"]
        
        DG_node --- dg_n1["n1: {attr1: val1, ...}"]
        DG_node --- dg_n2["n2: {attr1: val1, ...}"]
        
        DG_adj --- dg_adj_n1["n1: {...}"]
        DG_adj --- dg_adj_n2["n2: {...}"]
        
        dg_adj_n1 --- dg_e_n1_n2["n2: {attr1: val1, ...}"]
        
        DG_pred --- dg_pred_n1["n1: {...}"]
        DG_pred --- dg_pred_n2["n2: {...}"]
        
        dg_pred_n2 --- dg_e_n1_n2_pred["n1: {attr1: val1, ...}"]
    end
    
    subgraph "MultiGraph Dictionary Structure"
        MG["MultiGraph G"] --- MG_graph["G.graph<br>Graph attributes"]
        MG --- MG_node["G._node<br>Node attributes"]
        MG --- MG_adj["G._adj<br>Adjacency structure"]
        
        MG_node --- mg_n1["n1: {attr1: val1, ...}"]
        MG_node --- mg_n2["n2: {attr1: val1, ...}"]
        
        MG_adj --- mg_adj_n1["n1: {...}"]
        MG_adj --- mg_adj_n2["n2: {...}"]
        
        mg_adj_n1 --- mg_e_n1_n2["n2: {...}"]
        mg_adj_n2 --- mg_e_n2_n1["n1: {...}"]
        
        mg_e_n1_n2 --- mg_k1["0: {attr1: val1, ...}"]
        mg_e_n1_n2 --- mg_k2["1: {attr1: val1, ...}"]
    end
```

Sources: [networkx/classes/graph.py:233-239](networkx/classes/graph.py:233-239), [networkx/classes/digraph.py:207-254](networkx/classes/digraph.py:207-254), [networkx/classes/multigraph.py:199-246](networkx/classes/multigraph.py:199-246)

## NodeView and Node Data Structures

The `NodeView` class provides a view of the nodes in a graph as well as access to node attributes. It's accessible through the `G.nodes` property.

### Key Features of NodeView:

1. **Set-like operations**: Supports union, intersection, difference, etc.
2. **Dict-like access to attributes**: Supports `G.nodes[n]['attr']` for attribute access
3. **Iteration**: Supports `for n in G.nodes` to iterate over nodes
4. **Data projection**: Supports `G.nodes(data='attr')` to get specific attributes
5. **Default values**: Supports `G.nodes(data='attr', default=default_value)` for missing attributes

### Example Usage:

```python
# Set-like operations
nodes_subset = G.nodes & {1, 2, 3}  # Intersection
nodes_union = G.nodes | {4, 5, 6}   # Union

# Dict-like access to attributes
attribute_value = G.nodes[1]['color']

# Iteration
for node in G.nodes:
    print(node)

# Data projection
color_dict = {n: c for n, c in G.nodes(data='color')}

# Default values for missing attributes
size_dict = {n: s for n, s in G.nodes(data='size', default=1.0)}
```

Sources: [networkx/classes/graph.py:745-837](networkx/classes/graph.py:745-837), [networkx/classes/function.py:52-57](networkx/classes/function.py:52-57)

## EdgeView and Edge Data Structures

The `EdgeView` class provides a view of the edges in a graph as well as access to edge attributes. It's accessible through the `G.edges` property.

### Key Features of EdgeView:

1. **Iteration**: Supports `for e in G.edges` to iterate over edges
2. **Filtering by node**: Supports `G.edges(nbunch)` to filter edges connected to specific nodes
3. **Dict-like access to attributes**: Supports `G.edges[u, v]['attr']` for attribute access
4. **Data projection**: Supports `G.edges(data='attr')` to get specific attributes
5. **Default values**: Supports `G.edges(data='attr', default=default_value)` for missing attributes

### Example Usage:

```python
# Iteration
for u, v in G.edges:
    print(f"Edge between {u} and {v}")

# Filtering by node
node_edges = G.edges(1)  # Edges connected to node 1

# Dict-like access to attributes
weight = G.edges[1, 2]['weight']

# Data projection
weight_list = [(u, v, w) for u, v, w in G.edges(data='weight')]

# Default values for missing attributes
weights = [(u, v, w) for u, v, w in G.edges(data='weight', default=1.0)]
```

For directed graphs, additional views are available: `G.in_edges` and `G.out_edges`.

For multigraphs, edge keys are added to identify parallel edges: `G.edges[u, v, k]['attr']`.

Sources: [networkx/classes/graph.py:115-216](networkx/classes/graph.py:115-216), [networkx/classes/function.py:60-70](networkx/classes/function.py:60-70), [networkx/classes/digraph.py:400-437](networkx/classes/digraph.py:400-437)

## AdjacencyView and Neighbor Access

The `AdjacencyView` class provides a view of the graph's adjacency structure, which maps nodes to their neighbors. It's accessible through the `G.adj` property.

### Key Features of AdjacencyView:

1. **Dict-like access**: Supports `G.adj[u][v]` to access edge data between nodes `u` and `v`
2. **Edge attribute access**: Supports `G.adj[u][v]['attr']` to access edge attributes
3. **Iteration**: Supports iterating over nodes and their adjacency dictionaries

### Example Usage:

```python
# Checking if two nodes are adjacent
if v in G.adj[u]:
    print(f"Node {u} is adjacent to node {v}")

# Accessing edge attributes
weight = G.adj[u][v]['weight']

# Iterating over adjacent nodes and edge data
for neighbor, edge_attr_dict in G.adj[node].items():
    print(f"Edge to {neighbor} has attributes: {edge_attr_dict}")

# Iterating over all nodes and their adjacency
for node, nbrs in G.adj.items():
    for neighbor, edge_attrs in nbrs.items():
        print(f"Edge {node}-{neighbor} has attributes: {edge_attrs}")
```

For directed graphs, additional views are available: `G.succ` (same as `G.adj`) and `G.pred`.

For multigraphs, the adjacency structure includes an additional level for edge keys: `G.adj[u][v][k]`.

Sources: [networkx/classes/graph.py:382-399](networkx/classes/graph.py:382-399), [networkx/classes/digraph.py:383-421](networkx/classes/digraph.py:383-421), [networkx/classes/multigraph.py:373-389](networkx/classes/multigraph.py:373-389)

## DegreeView and Degree Information

The `DegreeView` class provides a view of the degrees of nodes in a graph. It's accessible through the `G.degree` property.

### Key Features of DegreeView:

1. **Dict-like access**: Supports `G.degree[node]` to get the degree of a specific node
2. **Iteration**: Supports iterating over (node, degree) pairs
3. **Filtering by node**: Supports `G.degree(nbunch)` to filter by specific nodes
4. **Weighted degrees**: Supports `G.degree(weight='attr')` to calculate weighted degrees

### Example Usage:

```python
# Accessing a node's degree
node_degree = G.degree[1]

# Iterating over all nodes and their degrees
for node, degree in G.degree:
    print(f"Node {node} has degree {degree}")

# Filtering by node
degree_subset = G.degree([1, 2, 3])

# Weighted degrees using an edge attribute
weighted_degrees = G.degree(weight='weight')
```

For directed graphs, additional views are available: `G.in_degree` and `G.out_degree`.

Sources: [networkx/classes/graph.py:124-136](networkx/classes/graph.py:124-136), [networkx/classes/function.py:72-78](networkx/classes/function.py:72-78), [networkx/classes/digraph.py:72-85](networkx/classes/digraph.py:72-85)

## View Implementation Details

Views in NetworkX are implemented using various techniques to provide efficient access to graph data.

### View Caching

Views are created using the `@cached_property` decorator, which means they're created once when first accessed and then cached for future use. However, the cache is reset whenever the underlying data structures change.

```python
@cached_property
def nodes(self):
    """A NodeView of the Graph as G.nodes or G.nodes()."""
    return NodeView(self)

@cached_property
def edges(self):
    """A view of the graph as G.edges or G.edges()."""
    return EdgeView(self)
```

### Cache Resetting

The Graph class uses custom data descriptors that automatically reset cached views when the underlying data structures change:

```mermaid
graph TD
    subgraph "Cache Resetting Mechanism"
        G_adj["G._adj = new_value"] --> reset["Reset cached properties<br>adj, edges, degree"]
        G_node["G._node = new_value"] --> reset_nodes["Reset cached property<br>nodes"]
    end
```

The data descriptors are implemented as special classes:
- `_CachedPropertyResetterAdj`: Resets adj, edges, and degree cached properties
- `_CachedPropertyResetterNode`: Resets the nodes cached property

Sources: [networkx/classes/graph.py:23-69](networkx/classes/graph.py:23-69), [networkx/classes/digraph.py:23-85](networkx/classes/digraph.py:23-85)

### Factory Pattern for Customization

Graph classes use a factory pattern that allows customization of the underlying data structures:

```python
node_dict_factory = dict
node_attr_dict_factory = dict
adjlist_outer_dict_factory = dict
adjlist_inner_dict_factory = dict
edge_attr_dict_factory = dict
graph_attr_dict_factory = dict
```

This allows users to create custom graph classes with specialized behavior by changing these factories.

Sources: [networkx/classes/graph.py:316-321](networkx/classes/graph.py:316-321), [networkx/classes/multigraph.py:288-292](networkx/classes/multigraph.py:288-292)

## Common Operations with View Objects

Here's a reference table showing common operations with NetworkX views:

| Operation | NodeView | EdgeView | AdjacencyView | DegreeView |
|-----------|----------|----------|--------------|------------|
| Iteration | `for n in G.nodes` | `for u, v in G.edges` | `for n, nbrs in G.adj.items()` | `for n, d in G.degree` |
| Data access | `G.nodes[n]['attr']` | `G.edges[u, v]['attr']` | `G.adj[u][v]['attr']` | `G.degree[n]` |
| Data projection | `G.nodes(data='attr')` | `G.edges(data='attr')` | N/A | `G.degree(weight='attr')` |
| Filtering | N/A | `G.edges(nbunch)` | N/A | `G.degree(nbunch)` |
| Set operations | `G.nodes & other_set` | N/A | N/A | N/A |
| Length | `len(G.nodes)` | `len(G.edges)` | `len(G.adj)` | `len(G.degree)` |
| Membership | `n in G.nodes` | `(u, v) in G.edges` | `v in G.adj[u]` | `n in G.degree` |

Sources: [networkx/classes/graph.py:115-837](networkx/classes/graph.py:115-837), [networkx/classes/function.py:52-102](networkx/classes/function.py:52-102)

## Converting Between Views and Other Data Structures

NetworkX provides functions to convert between graph views and other data structures:

```mermaid
graph LR
    subgraph "Graph Views"
        nodes["G.nodes"]
        edges["G.edges"]
        adj["G.adj"]
    end
    
    subgraph "Conversion Functions"
        to_numpy["to_numpy_array()"]
        to_scipy["to_scipy_sparse_array()"]
        to_pandas_adj["to_pandas_adjacency()"]
        to_pandas_edge["to_pandas_edgelist()"]
        to_dict_lists["to_dict_of_lists()"]
        to_dict_dicts["to_dict_of_dicts()"]
        to_edgelist["to_edgelist()"]
    end
    
    subgraph "Data Structures"
        numpy["NumPy array"]
        scipy["SciPy sparse array"]
        pandas_df["Pandas DataFrame"]
        dict_lists["Dictionary of lists"]
        dict_dicts["Dictionary of dicts"]
        edge_list["Edge list"]
    end
    
    adj --> to_numpy --> numpy
    adj --> to_scipy --> scipy
    adj --> to_pandas_adj --> pandas_df
    edges --> to_pandas_edge --> pandas_df
    adj --> to_dict_lists --> dict_lists
    adj --> to_dict_dicts --> dict_dicts
    edges --> to_edgelist --> edge_list
```

The following modules provide conversion functions:
- `networkx.convert`: Basic conversions (dict, list, edge list)
- `networkx.convert_matrix`: Matrix conversions (NumPy, SciPy, pandas)

Sources: [networkx/convert.py:34-185](networkx/convert.py:34-185), [networkx/convert_matrix.py:45-918](networkx/convert_matrix.py:45-918)

## Best Practices for Working with Views

1. **Use views directly** instead of converting to lists or dictionaries when possible
2. **Prefer iteration** over explicit conversion to improve memory efficiency
3. **Leverage data projection** (e.g., `data='weight'`) instead of filtering manually
4. **Be aware that views are read-only**; to modify graph elements, use graph methods
5. **Remember that views update automatically** when the graph changes

```python
# Not memory-efficient
nodes_list = list(G.nodes)  # Creates a copy
for node in nodes_list:
    # Process node...

# Memory-efficient
for node in G.nodes:  # Uses view directly
    # Process node...

# Not memory-efficient
edges_with_weight = [(u, v, d['weight']) for u, v, d in G.edges(data=True) if 'weight' in d]

# Memory-efficient
edges_with_weight = [(u, v, w) for u, v, w in G.edges(data='weight', default=None) if w is not None]
```

Sources: [networkx/classes/graph.py:115-216](networkx/classes/graph.py:115-216), [networkx/classes/graph.py:745-837](networkx/classes/graph.py:745-837)

## View Class Hierarchy

The NetworkX view classes form a hierarchy that handles different graph types:

```mermaid
classDiagram
    class NodeView {
        +__getitem__(node)
        +__iter__()
        +__contains__(node)
        +__len__()
        +data(data, default)
        +items()
    }
    
    class EdgeView {
        +__getitem__(edge)
        +__iter__()
        +__contains__(edge)
        +__len__()
        +data(data, default)
        +__call__(nbunch, data, default)
    }
    
    class OutEdgeView {
        +__iter__()
        +__len__()
        +__call__(nbunch, data, default)
    }
    
    class InEdgeView {
        +__iter__()
        +__len__()
        +__call__(nbunch, data, default)
    }
    
    class MultiEdgeView {
        +__getitem__(edge)
        +__iter__()
        +__contains__(edge)
        +__len__()
        +data(data, default)
        +__call__(nbunch, data, keys, default)
    }
    
    class OutMultiEdgeView {
        +__iter__()
        +__len__()
        +__call__(nbunch, data, keys, default)
    }
    
    class InMultiEdgeView {
        +__iter__()
        +__len__()
        +__call__(nbunch, data, keys, default)
    }
    
    class DegreeView {
        +__getitem__(node)
        +__iter__()
        +__len__()
        +__call__(nbunch, weight)
    }
    
    class DiDegreeView {
        +__iter__()
    }
    
    class InDegreeView {
        +__iter__()
    }
    
    class OutDegreeView {
        +__iter__()
    }
    
    class MultiDegreeView {
        +__iter__()
    }
    
    class DiMultiDegreeView {
        +__iter__()
    }
    
    class AdjacencyView {
        +__getitem__(node)
        +__iter__()
        +__contains__(node)
        +__len__()
    }
    
    class MultiAdjacencyView {
        +__getitem__(node)
        +__iter__()
        +__contains__(node)
        +__len__()
    }
    
    EdgeView <|-- OutEdgeView
    EdgeView <|-- InEdgeView
    EdgeView <|-- MultiEdgeView
    MultiEdgeView <|-- OutMultiEdgeView
    MultiEdgeView <|-- InMultiEdgeView
    
    DegreeView <|-- DiDegreeView
    DegreeView <|-- InDegreeView
    DegreeView <|-- OutDegreeView
    DegreeView <|-- MultiDegreeView
    DegreeView <|-- DiMultiDegreeView
```

Sources: [networkx/classes/reportviews.py](networkx/classes/reportviews.py), [networkx/classes/coreviews.py](networkx/classes/coreviews.py), [networkx/classes/digraph.py:10-16](networkx/classes/digraph.py:10-16), [networkx/classes/multigraph.py:10-11](networkx/classes/multigraph.py:10-11), [networkx/classes/multidigraph.py:10-17](networkx/classes/multidigraph.py:10-17)

## Conclusion

NetworkX's view classes provide a powerful interface for working with graph elements efficiently. They offer:

1. **Memory efficiency** through lazy evaluation and avoiding unnecessary copies
2. **Intuitive interfaces** for accessing graph data through properties like `G.nodes`, `G.edges`, etc.
3. **Consistent behavior** across different graph types
4. **Automatic updates** when the underlying graph changes
5. **Specialized operations** for different view types

By understanding and leveraging these view classes, you can write more efficient and readable code when working with NetworkX graphs.

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/algorithms/__init__.py](networkx/algorithms/__init__.py)
- [networkx/algorithms/centrality/reaching.py](networkx/algorithms/centrality/reaching.py)
- [networkx/algorithms/centrality/tests/test_reaching.py](networkx/algorithms/centrality/tests/test_reaching.py)
- [networkx/algorithms/connectivity/disjoint_paths.py](networkx/algorithms/connectivity/disjoint_paths.py)
- [networkx/algorithms/shortest_paths/astar.py](networkx/algorithms/shortest_paths/astar.py)
- [networkx/algorithms/shortest_paths/generic.py](networkx/algorithms/shortest_paths/generic.py)
- [networkx/algorithms/shortest_paths/tests/test_astar.py](networkx/algorithms/shortest_paths/tests/test_astar.py)
- [networkx/algorithms/shortest_paths/tests/test_generic.py](networkx/algorithms/shortest_paths/tests/test_generic.py)
- [networkx/algorithms/shortest_paths/tests/test_unweighted.py](networkx/algorithms/shortest_paths/tests/test_unweighted.py)
- [networkx/algorithms/shortest_paths/tests/test_weighted.py](networkx/algorithms/shortest_paths/tests/test_weighted.py)
- [networkx/algorithms/shortest_paths/unweighted.py](networkx/algorithms/shortest_paths/unweighted.py)
- [networkx/algorithms/shortest_paths/weighted.py](networkx/algorithms/shortest_paths/weighted.py)
- [networkx/algorithms/tree/mst.py](networkx/algorithms/tree/mst.py)
- [networkx/algorithms/tree/tests/test_mst.py](networkx/algorithms/tree/tests/test_mst.py)

</details>



NetworkX provides an extensive collection of graph algorithms implemented in Python. This page provides an overview of the algorithm modules available in NetworkX, their organization, and how they relate to each other. For more specific implementation details of the graph data structures that these algorithms operate on, see [Graph Classes](#2).

## Overview of Algorithm System

NetworkX implements a wide variety of graph algorithms covering path finding, flow analysis, structural analysis, centrality metrics, and more. The algorithms are organized into subpackages within the `networkx/algorithms/` directory, with related algorithms grouped together.

Most algorithm functions accept a graph object as their first parameter, along with various algorithm-specific parameters. Many algorithms are also decorated with `@nx._dispatchable` to support backend-specific optimized implementations.

### Algorithm Organization

```mermaid
graph TD
    subgraph "NetworkX Algorithms"
        SP["Shortest Paths
        (dijkstra, bellman_ford, etc.)"]
        Flow["Network Flows
        (max_flow, min_cost_flow)"]
        Conn["Connectivity
        (components, k_components)"]
        Cent["Centrality Measures
        (betweenness, eigenvector)"]
        Link["Link Analysis
        (pagerank, hits)"]
        DAG["Directed Acyclic Graphs
        (topological_sort, ancestors)"]
        Comm["Community Detection
        (modularity, label_propagation)"]
        Tree["Trees
        (minimum_spanning_tree)"]
        Isom["Isomorphism
        (is_isomorphic, graph_edit_distance)"]
        Clust["Clustering
        (triangles, clustering_coefficient)"]
    end

    Graph["Graph Classes
    (Graph, DiGraph, etc.)"] --> SP
    Graph --> Flow
    Graph --> Conn
    Graph --> Cent
    Graph --> Link
    Graph --> DAG
    Graph --> Comm
    Graph --> Tree
    Graph --> Isom
    Graph --> Clust
```

Sources: [networkx/algorithms/__init__.py:1-134](), [networkx/algorithms/shortest_paths/weighted.py:1-40]()

## Key Algorithm Categories

### Shortest Path Algorithms

The shortest path algorithms find paths between nodes in a graph such that the sum of the weights of the constituent edges is minimized. These are among the most commonly used algorithms in NetworkX.

```mermaid
flowchart TD
    subgraph "Shortest Path Algorithms"
        generic["Generic Interfaces
        shortest_path(), shortest_path_length()"] 
        unweighted["Unweighted Graphs
        single_source_shortest_path()"]
        weighted["Weighted Graphs
        dijkstra_path(), bellman_ford_path()"]
        astar["A* Algorithm
        astar_path()"]
        all_pairs["All Pairs
        all_pairs_shortest_path()"]
    end

    Graph["NetworkX Graph"] --> generic
    generic --> unweighted
    generic --> weighted
    generic --> astar
    generic --> all_pairs

    subgraph "Common Operations"
        single_source["Single-Source to Single-Target"]
        single_all["Single-Source to All-Targets"]
        all_pairs_op["All-Pairs Shortest Paths"]
    end

    unweighted --> single_source
    unweighted --> single_all
    weighted --> single_source
    weighted --> single_all
    astar --> single_source
    all_pairs --> all_pairs_op
```

Sources: [networkx/algorithms/shortest_paths/generic.py:1-180](), [networkx/algorithms/shortest_paths/weighted.py:41-250](), [networkx/algorithms/shortest_paths/unweighted.py:1-50](), [networkx/algorithms/shortest_paths/astar.py:1-100]()

#### Shortest Path Implementation Structure

NetworkX implements several algorithms for finding shortest paths, with different implementations optimized for different scenarios:

1. **Unweighted paths**: Breadth-First Search (BFS) based algorithms
2. **Weighted paths**: Dijkstra's algorithm, Bellman-Ford algorithm
3. **Heuristic search**: A* algorithm with customizable heuristics
4. **Bidirectional search**: For faster path finding between specific node pairs

The generic interface functions like `shortest_path()` automatically select the appropriate algorithm based on the parameters provided.

```mermaid
sequenceDiagram
    participant User
    participant Generic as "Generic Interface<br>(shortest_path)"
    participant Weighted as "Weighted Algorithms<br>(dijkstra, bellman-ford)"
    participant Unweighted as "Unweighted Algorithms<br>(BFS-based)"
    
    User->>Generic: shortest_path(G, source, target)
    Generic->>Generic: Check params (weight, method)
    
    alt weight parameter provided
        Generic->>Weighted: Call weighted algorithm
        alt method="dijkstra"
            Weighted->>Weighted: Run Dijkstra's algorithm
        else method="bellman-ford"
            Weighted->>Weighted: Run Bellman-Ford algorithm
        end
        Weighted-->>Generic: Return path
    else no weight parameter
        Generic->>Unweighted: Call unweighted algorithm
        Unweighted->>Unweighted: Run BFS-based algorithm
        Unweighted-->>Generic: Return path
    end
    
    Generic-->>User: Return path to user
```

Sources: [networkx/algorithms/shortest_paths/generic.py:42-175](), [networkx/algorithms/shortest_paths/weighted.py:81-172]()

### Network Flow Algorithms

NetworkX provides implementations of various network flow algorithms, including maximum flow, minimum cost flow, and minimum cut algorithms.

#### Key Flow Algorithms

- Maximum flow algorithms (Ford-Fulkerson, capacity scaling)
- Minimum cost flow
- Gomory-Hu tree
- Min-cut algorithms

Flow algorithms are extensively used in connectivity analysis, network reliability, and transportation problems.

Sources: [networkx/algorithms/__init__.py:107-118](), [networkx/algorithms/connectivity/disjoint_paths.py:23-100]()

### Centrality Measures

Centrality algorithms identify the most important nodes or edges in a graph according to various definitions of "importance".

```mermaid
graph TD
    subgraph "Centrality Algorithms"
        degree["Degree Centrality
        (degree_centrality)"]
        betweenness["Betweenness Centrality 
        (betweenness_centrality)"]
        closeness["Closeness Centrality
        (closeness_centrality)"]
        eigenvector["Eigenvector Centrality
        (eigenvector_centrality)"]
        katz["Katz Centrality
        (katz_centrality)"]
        reaching["Reaching Centrality
        (local_reaching_centrality)"]
        pagerank["PageRank
        (pagerank)"]
    end

    subgraph "Dependencies"
        SP["Shortest Paths"]
        LA["Linear Algebra"]
        Flow["Network Flow"]
    end

    SP --> betweenness
    SP --> closeness
    SP --> reaching
    LA --> eigenvector
    LA --> katz
    LA --> pagerank
    Flow --> betweenness
```

Sources: [networkx/algorithms/centrality/reaching.py:34-209]()

### Trees and Spanning Trees

NetworkX provides algorithms for working with trees and finding spanning trees in graphs.

```mermaid
graph TD
    subgraph "Tree Algorithms"
        mst["Minimum Spanning Tree
        (minimum_spanning_tree)"]
        maxst["Maximum Spanning Tree
        (maximum_spanning_tree)"]
        spaniter["Spanning Tree Iterator
        (SpanningTreeIterator)"]
    end

    subgraph "MST Algorithms"
        kruskal["Kruskal's Algorithm
        (kruskal_mst_edges)"]
        prim["Prim's Algorithm
        (prim_mst_edges)"]
        boruvka["Borůvka's Algorithm
        (boruvka_mst_edges)"]
    end

    mst --> kruskal
    mst --> prim
    mst --> boruvka
    maxst --> kruskal
    maxst --> prim
    maxst --> boruvka
```

Sources: [networkx/algorithms/tree/mst.py:45-254]()

## Common Algorithm Interfaces and Patterns

Many NetworkX algorithms follow common patterns in their interface design:

### Input Parameters

1. **Graph parameter (G)**: The first parameter is almost always the graph to operate on.
2. **Source/target nodes**: For path-related algorithms, source and target nodes are often required.
3. **Weight parameter**: Many algorithms accept a `weight` parameter that specifies the edge attribute to use as weight.
4. **Cutoff parameter**: Limits the search depth or number of results.

### Return Types

Algorithms typically return:

1. **Scalar values**: Single numerical results (e.g., shortest path length)
2. **Lists**: Ordered collections (e.g., shortest path as a node list)
3. **Dictionaries**: For mapping nodes to values (e.g., all shortest paths)
4. **Generators**: For efficiently yielding multiple results

### Dispatching System

Many NetworkX algorithms use the `@nx._dispatchable` decorator, which enables:

1. Backend-specific optimized implementations
2. Preserving edge and node attributes
3. Type checking and validation

```python
@nx._dispatchable(edge_attrs="weight")
def algorithm_name(G, source, target, weight="weight"):
    # Implementation
```

Sources: [networkx/algorithms/shortest_paths/weighted.py:81-83](), [networkx/algorithms/shortest_paths/astar.py:12-14]()

## Example: Shortest Path Algorithms in Detail

The shortest path algorithms are among the most used in NetworkX. The library implements:

### Weighted Shortest Paths

For graphs with weighted edges:

1. **Dijkstra's algorithm** - For graphs with non-negative weights
   - `dijkstra_path()` - Returns the path as a list of nodes
   - `dijkstra_path_length()` - Returns the path length
   - `single_source_dijkstra()` - Computes paths from one source to all nodes

2. **Bellman-Ford algorithm** - Can handle negative weights (but not negative cycles)
   - `bellman_ford_path()`
   - `bellman_ford_path_length()`
   - `single_source_bellman_ford()`

3. **A* algorithm** - Uses heuristics to speed up path finding
   - `astar_path()`
   - `astar_path_length()`

### Unweighted Shortest Paths

For graphs where all edges have equal weight:

1. **BFS-based algorithms**
   - `single_source_shortest_path()`
   - `single_source_shortest_path_length()`
   - `bidirectional_shortest_path()`

### Generic Interfaces

These automatically select the appropriate algorithm:

- `shortest_path()` - Selects algorithm based on parameters
- `shortest_path_length()` - Selects algorithm based on parameters
- `average_shortest_path_length()` - Calculates the average path length

Sources: [networkx/algorithms/shortest_paths/weighted.py:81-250](), [networkx/algorithms/shortest_paths/generic.py:42-175](), [networkx/algorithms/shortest_paths/unweighted.py:20-140](), [networkx/algorithms/shortest_paths/astar.py:12-100]()

## Implementation Details and Performance

When using NetworkX algorithms, consider:

### Time Complexity

Different algorithm implementations have different time complexities:

| Algorithm | Typical Time Complexity | Notes |
|-----------|-------------------------|-------|
| BFS Shortest Path | O(V+E) | Fast for unweighted graphs |
| Dijkstra's Algorithm | O(E + V log V) | With priority queue implementation |
| Bellman-Ford | O(V·E) | Slower but handles negative weights |
| A* | O(E) | Best case, depends on heuristic |
| Kruskal's MST | O(E log E) | Uses Union-Find data structure |
| Prim's MST | O(E log V) | With binary heap implementation |

### Space Requirements

Most path-finding algorithms require O(V) space for visited nodes and path construction. More complex algorithms like betweenness centrality may require O(V²) space.

### Scaling Considerations

For large graphs:
- Consider using `cutoff` parameters to limit search depth
- Use generators instead of constructing full result sets
- Consider using weighted algorithms only when necessary
- For very large graphs, consider using specialized libraries that implement these algorithms with optimized C/C++ code

Sources: [networkx/algorithms/shortest_paths/weighted.py:397-450](), [networkx/algorithms/shortest_paths/tests/test_weighted.py:397-416]()

---

# Page: Shortest Path Algorithms

# Shortest Path Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/algorithms/centrality/reaching.py](networkx/algorithms/centrality/reaching.py)
- [networkx/algorithms/centrality/tests/test_reaching.py](networkx/algorithms/centrality/tests/test_reaching.py)
- [networkx/algorithms/connectivity/disjoint_paths.py](networkx/algorithms/connectivity/disjoint_paths.py)
- [networkx/algorithms/shortest_paths/astar.py](networkx/algorithms/shortest_paths/astar.py)
- [networkx/algorithms/shortest_paths/generic.py](networkx/algorithms/shortest_paths/generic.py)
- [networkx/algorithms/shortest_paths/tests/test_astar.py](networkx/algorithms/shortest_paths/tests/test_astar.py)
- [networkx/algorithms/shortest_paths/tests/test_generic.py](networkx/algorithms/shortest_paths/tests/test_generic.py)
- [networkx/algorithms/shortest_paths/tests/test_unweighted.py](networkx/algorithms/shortest_paths/tests/test_unweighted.py)
- [networkx/algorithms/shortest_paths/tests/test_weighted.py](networkx/algorithms/shortest_paths/tests/test_weighted.py)
- [networkx/algorithms/shortest_paths/unweighted.py](networkx/algorithms/shortest_paths/unweighted.py)
- [networkx/algorithms/shortest_paths/weighted.py](networkx/algorithms/shortest_paths/weighted.py)

</details>



This document describes the shortest path algorithms available in NetworkX, how they work, and how to use them. These algorithms compute paths between nodes in a graph that minimize some cost function, typically the number of edges in the path (for unweighted graphs) or the sum of edge weights (for weighted graphs).

NetworkX offers several shortest path algorithms, including Dijkstra's algorithm, Bellman-Ford, and A*, each with different characteristics, strengths, and use cases. This page focuses on the implementation and usage of these algorithms in NetworkX.

## Algorithm Overview

NetworkX implements three main types of shortest path algorithms:

1. **Unweighted shortest path algorithms** - For when all edges have equal weights or when only the path with the fewest edges matters
2. **Weighted shortest path algorithms** - For when edges have different weights/costs
3. **Specialized algorithms** - For specific cases (like A* with heuristics)

```mermaid
flowchart TD
    subgraph "Shortest Path Algorithms"
        Generic["Generic Interface (shortest_path)"]
        Unweighted["Unweighted Algorithms
        (BFS-based)"]
        Weighted["Weighted Algorithms"]
        
        Generic --> Unweighted
        Generic --> Weighted
        
        subgraph "Weighted Algorithms"
            Dijkstra["Dijkstra's Algorithm"]
            BellmanFord["Bellman-Ford"]
            AStar["A* Algorithm"]
            BiDirectional["Bidirectional Dijkstra"]
        end
    end

    User["User Code"] --> Generic
    User --> Unweighted
    User --> Dijkstra
    User --> BellmanFord
    User --> AStar
    User --> BiDirectional
```

Sources: [networkx/algorithms/shortest_paths/generic.py:43-175](networkx/algorithms/shortest_paths/generic.py:43-175), [networkx/algorithms/shortest_paths/weighted.py:12-38](networkx/algorithms/shortest_paths/weighted.py:12-38), [networkx/algorithms/shortest_paths/unweighted.py:1-17](networkx/algorithms/shortest_paths/unweighted.py:1-17)

## The Generic Interface

NetworkX offers a universal `shortest_path` function that serves as a gateway to the appropriate underlying algorithm based on the parameters provided. This allows users to focus on what they need rather than how to get it.

```mermaid
flowchart TD
    ShortestPath["shortest_path()"] -->|weight=None| Unweighted["Unweighted Algorithm"]
    ShortestPath -->|weight provided| WeightSelection["Method Selection"]
    
    WeightSelection -->|method='dijkstra'| Dijkstra["Dijkstra's Algorithm"]
    WeightSelection -->|method='bellman-ford'| BellmanFord["Bellman-Ford Algorithm"]
    
    subgraph "Parameter combinations"
        SourceTarget["source & target
        (single path)"]
        SourceOnly["source only
        (paths to all nodes)"]
        TargetOnly["target only
        (paths from all nodes)"]
        NeitherSourceNorTarget["no source or target
        (all pairs)"]
    end
    
    ShortestPath --> SourceTarget
    ShortestPath --> SourceOnly
    ShortestPath --> TargetOnly
    ShortestPath --> NeitherSourceNorTarget
```

Sources: [networkx/algorithms/shortest_paths/generic.py:43-175](networkx/algorithms/shortest_paths/generic.py:43-175)

The generic interface offers flexibility in specifying source and target nodes:

```python
# Single path between specific nodes
path = nx.shortest_path(G, source=0, target=4)

# All paths from a specific source
paths_from_source = nx.shortest_path(G, source=0)

# All paths to a specific target
paths_to_target = nx.shortest_path(G, target=4)

# All paths between all pairs of nodes
all_paths = dict(nx.shortest_path(G))
```

Similarly, the `shortest_path_length` function provides the same flexibility but returns only the length of the shortest path(s) rather than the path(s) themselves.

Sources: [networkx/algorithms/shortest_paths/generic.py:43-175](networkx/algorithms/shortest_paths/generic.py:43-175), [networkx/algorithms/shortest_paths/generic.py:179-319](networkx/algorithms/shortest_paths/generic.py:179-319)

## Key Algorithms

### Dijkstra's Algorithm

Dijkstra's algorithm is a greedy algorithm for finding shortest paths in a weighted graph with non-negative edge weights. NetworkX implements several variants of Dijkstra's algorithm, which are used when the weight parameter is specified.

```mermaid
graph TD
    subgraph "Dijkstra Function Family"
        dijkstra_path["dijkstra_path()"]
        dijkstra_path_length["dijkstra_path_length()"]
        single_source_dijkstra["single_source_dijkstra()"]
        single_source_dijkstra_path["single_source_dijkstra_path()"]
        single_source_dijkstra_path_length["single_source_dijkstra_path_length()"]
        multi_source_dijkstra["multi_source_dijkstra()"]
        all_pairs_dijkstra["all_pairs_dijkstra()"]
    end
    
    _dijkstra["_dijkstra() - Core implementation"] --> single_source_dijkstra
    _dijkstra_multisource["_dijkstra_multisource()"] --> multi_source_dijkstra
    
    single_source_dijkstra --> dijkstra_path
    multi_source_dijkstra --> single_source_dijkstra
    single_source_dijkstra_path_length --> dijkstra_path_length
    multi_source_dijkstra_path_length --> single_source_dijkstra_path_length
    multi_source_dijkstra_path --> single_source_dijkstra_path
    single_source_dijkstra --> all_pairs_dijkstra
```

Sources: [networkx/algorithms/shortest_paths/weighted.py:81-172](networkx/algorithms/shortest_paths/weighted.py:81-172), [networkx/algorithms/shortest_paths/weighted.py:175-252](networkx/algorithms/shortest_paths/weighted.py:175-252), [networkx/algorithms/shortest_paths/weighted.py:393-491](networkx/algorithms/shortest_paths/weighted.py:393-491)

The core implementation uses a priority queue (heap) to find the shortest paths:

```python
# Key implementation of Dijkstra's algorithm
def _dijkstra(G, source, weight, pred=None, paths=None, cutoff=None, target=None):
    G_succ = G._adj  # adjacency list for efficient neighbor access
    push = heappush
    pop = heappop
    dist = {}  # dictionary of final distances
    seen = {}
    # fringe is a heap of (distance, count, node) tuples
    fringe = []
    # Add source to fringe
    seen[source] = 0
    push(fringe, (0, next(c), source))
    
    # Process nodes by increasing distance
    while fringe:
        (d, _, v) = pop(fringe)
        if v in dist:  # Already processed this node
            continue
        dist[v] = d  # Record final distance
        if v == target:  # Early termination if target found
            break
            
        # Process neighbors
        for u, e in G_succ[v].items():
            cost = weight(v, u, e)
            if cost is None:  # Skip hidden edges
                continue
            vu_dist = dist[v] + cost
            # Update if we found a better path
            if u not in seen or vu_dist < seen[u]:
                seen[u] = vu_dist
                push(fringe, (vu_dist, next(c), u))
                if paths is not None:
                    paths[u] = paths[v] + [u]
                # ... More code for handling predecessors ...
                
    return dist
```

The multi-source variant of Dijkstra's algorithm starts with multiple source nodes simultaneously, making it useful for finding the shortest path from any of several starting points.

Sources: [networkx/algorithms/shortest_paths/weighted.py:770-884](networkx/algorithms/shortest_paths/weighted.py:770-884), [networkx/algorithms/shortest_paths/weighted.py:784-836](networkx/algorithms/shortest_paths/weighted.py:784-836)

### Bidirectional Dijkstra Algorithm

The bidirectional Dijkstra algorithm runs two simultaneous searches: one forward from the source and one backward from the target, stopping when they meet in the middle. This can be significantly faster than the standard Dijkstra algorithm, especially when the target is far from the source.

```mermaid
graph TD
    subgraph "Bidirectional Dijkstra"
        bidirectional_dijkstra["bidirectional_dijkstra()"]
    end
    
    bidirectional_dijkstra --> FwdSearch["Forward Search from Source"]
    bidirectional_dijkstra --> BwdSearch["Backward Search from Target"]
    
    FwdSearch --> MeetingPoint["Meeting Point"]
    BwdSearch --> MeetingPoint
    
    MeetingPoint --> ShortestPath["Construct Shortest Path"]
```

Sources: [networkx/algorithms/shortest_paths/weighted.py:165-167](networkx/algorithms/shortest_paths/weighted.py:165-167), [networkx/algorithms/shortest_paths/tests/test_weighted.py:165-183](networkx/algorithms/shortest_paths/tests/test_weighted.py:165-183)

### Bellman-Ford Algorithm

The Bellman-Ford algorithm is capable of handling graphs with negative edge weights, which Dijkstra's algorithm cannot. It also detects negative cycles that would make a shortest path undefined.

```mermaid
graph TD
    subgraph "Bellman-Ford Family"
        bellman_ford_path["bellman_ford_path()"]
        bellman_ford_path_length["bellman_ford_path_length()"]
        single_source_bellman_ford["single_source_bellman_ford()"]
        negative_edge_cycle["negative_edge_cycle()"]
        find_negative_cycle["find_negative_cycle()"]
    end
    
    _bellman_ford_relaxation["_bellman_ford_relaxation() - Core implementation"] --> single_source_bellman_ford
    single_source_bellman_ford --> bellman_ford_path
    single_source_bellman_ford --> bellman_ford_path_length
    _bellman_ford_relaxation --> negative_edge_cycle
    negative_edge_cycle --> find_negative_cycle
```

Sources: [networkx/algorithms/shortest_paths/weighted.py:26-37](networkx/algorithms/shortest_paths/weighted.py:26-37), [networkx/algorithms/shortest_paths/tests/test_weighted.py:503-610](networkx/algorithms/shortest_paths/tests/test_weighted.py:503-610)

Unlike Dijkstra's algorithm, Bellman-Ford iteratively relaxes all edges for V-1 times (where V is the number of vertices), guaranteeing that it finds the shortest path even with negative weights. It also detects negative cycles.

### A* Algorithm

A* is an extension of Dijkstra's algorithm that uses a heuristic to guide the search toward the target, often making it more efficient.

```mermaid
graph TD
    subgraph "A* Algorithm"
        astar_path["astar_path()"]
        astar_path_length["astar_path_length()"]
    end
    
    astar_path --> weight_function["_weight_function()"]
    astar_path --> heuristic["Heuristic Function
    (user-provided)"]
    
    heuristic --> priority["Priority Queue
    (distance + heuristic)"]
    weight_function --> priority
    
    priority --> path["Construct Path"]
    
    astar_path --> astar_path_length
```

Sources: [networkx/algorithms/shortest_paths/astar.py:13-174](networkx/algorithms/shortest_paths/astar.py:13-174), [networkx/algorithms/shortest_paths/astar.py:177-241](networkx/algorithms/shortest_paths/astar.py:177-241)

A* requires a heuristic function that estimates the distance from any node to the target. If this heuristic is "admissible" (never overestimates the actual distance), A* is guaranteed to find the optimal path.

```python
# Example of using A* with a custom heuristic
def heuristic(a, b):
    (x1, y1) = a
    (x2, y2) = b
    return ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5

path = nx.astar_path(G, start, goal, heuristic=heuristic)
```

Sources: [networkx/algorithms/shortest_paths/tests/test_astar.py:126-139](networkx/algorithms/shortest_paths/tests/test_astar.py:126-139), [networkx/algorithms/shortest_paths/tests/test_astar.py:185-195](networkx/algorithms/shortest_paths/tests/test_astar.py:185-195)

### Unweighted Shortest Path Algorithms

For unweighted graphs or when all edges have equal weights, NetworkX uses efficient breadth-first search algorithms to find the shortest paths.

```mermaid
graph TD
    subgraph "Unweighted Algorithms"
        single_source_shortest_path["single_source_shortest_path()"]
        single_source_shortest_path_length["single_source_shortest_path_length()"]
        all_pairs_shortest_path["all_pairs_shortest_path()"]
        bidirectional_shortest_path["bidirectional_shortest_path()"]
    end
    
    _single_shortest_path_length["_single_shortest_path_length()"] --> single_source_shortest_path_length
    _single_shortest_path["_single_shortest_path()"] --> single_source_shortest_path
    
    single_source_shortest_path --> all_pairs_shortest_path
    _bidirectional_pred_succ["_bidirectional_pred_succ()"] --> bidirectional_shortest_path
```

Sources: [networkx/algorithms/shortest_paths/unweighted.py:20-58](networkx/algorithms/shortest_paths/unweighted.py:20-58), [networkx/algorithms/shortest_paths/unweighted.py:305-352](networkx/algorithms/shortest_paths/unweighted.py:305-352), [networkx/algorithms/shortest_paths/unweighted.py:187-249](networkx/algorithms/shortest_paths/unweighted.py:187-249)

These algorithms are typically faster than their weighted counterparts since they can use simple breadth-first search instead of priority queues.

## API Structure

NetworkX provides a consistent API structure across all shortest path algorithms:

```mermaid
graph TD
    subgraph "API Structure"
        SinglePath["single_path(source, target)
        Find one specific path"]
        
        SingleSource["single_source_*(source)
        Paths from one source to all nodes"]
        
        SingleTarget["single_target_*(target)
        Paths from all nodes to one target"]
        
        AllPairs["all_pairs_*()
        Paths between all pairs of nodes"]
        
        PathLength["*_path_length()
        Return only path lengths"]
        
        PathAndLength["*() without suffix
        Return both paths and lengths"]
        
        ActualPaths["*_path()
        Return only the paths"]
    end
```

Sources: [networkx/algorithms/shortest_paths/generic.py:12-18](networkx/algorithms/shortest_paths/generic.py:12-18), [networkx/algorithms/shortest_paths/weighted.py:12-38](networkx/algorithms/shortest_paths/weighted.py:12-38), [networkx/algorithms/shortest_paths/unweighted.py:7-17](networkx/algorithms/shortest_paths/unweighted.py:7-17)

### Common Function Patterns

The API follows consistent patterns for all algorithm types:

| Function Type | Example | Description |
|--------------|---------|-------------|
| Single path | `dijkstra_path(G, source, target)` | Find one path between specific source and target |
| Path length | `dijkstra_path_length(G, source, target)` | Find the length of path between source and target |
| Single-source | `single_source_dijkstra(G, source)` | Find paths from source to all reachable nodes |
| All-pairs | `all_pairs_dijkstra(G)` | Find paths between all pairs of nodes |
| Multi-source | `multi_source_dijkstra(G, sources)` | Find paths from any node in sources to all others |

Sources: [networkx/algorithms/shortest_paths/weighted.py:12-38](networkx/algorithms/shortest_paths/weighted.py:12-38)

## Weight Handling

NetworkX provides flexible ways to specify edge weights:

1. **Edge attribute**: A string specifying the edge attribute to use as weight
2. **Weight function**: A callable that takes `(u, v, edge_data)` and returns a weight

```python
# Using edge attribute
path = nx.dijkstra_path(G, source, target, weight='distance')

# Using weight function
def weight_function(u, v, d):
    return d.get('distance', 1) / d.get('capacity', 1)
    
path = nx.dijkstra_path(G, source, target, weight=weight_function)
```

The `_weight_function` helper constructs a suitable weight function:

```mermaid
graph TD
    weight_param["weight parameter"] -->|string| EdgeAttribute["Use edge attribute"]
    weight_param -->|callable| UseFunction["Use provided function"]
    weight_param -->|None| DefaultWeight["Default weight = 1"]
    
    EdgeAttribute --> MG{Is multigraph?}
    MG -->|Yes| MinWeight["Use minimum weight among parallel edges"]
    MG -->|No| SingleWeight["Use single edge weight"]
```

Sources: [networkx/algorithms/shortest_paths/weighted.py:41-78](networkx/algorithms/shortest_paths/weighted.py:41-78)

## Implementation Details

### Error Handling

NetworkX's shortest path algorithms handle various edge cases gracefully:

1. **Node not in graph**: Raises `NodeNotFound`
2. **No path exists**: Raises `NetworkXNoPath`
3. **Negative cycles**: Raises `NetworkXUnbounded` (for Bellman-Ford)
4. **Invalid method**: Raises `ValueError`

Sources: [networkx/algorithms/shortest_paths/weighted.py:243-252](networkx/algorithms/shortest_paths/weighted.py:243-252), [networkx/algorithms/shortest_paths/weighted.py:762-767](networkx/algorithms/shortest_paths/weighted.py:762-767)

### Cutoff Parameter

Most shortest path functions accept a `cutoff` parameter that limits the search to paths with length ≤ cutoff:

```python
# Only find paths with length <= 5
paths = nx.single_source_dijkstra_path(G, source, cutoff=5)
```

This can significantly speed up computations when you only care about short paths.

Sources: [networkx/algorithms/shortest_paths/weighted.py:256-317](networkx/algorithms/shortest_paths/weighted.py:256-317), [networkx/algorithms/shortest_paths/weighted.py:393-436](networkx/algorithms/shortest_paths/weighted.py:393-436)

### Reusing Data Structures

For repetitive calculations, NetworkX allows reusing internal data structures:

```python
# Computing paths between multiple pairs efficiently
H = build_auxiliary_edge_connectivity(G)
R = build_residual_network(H, "capacity")
for u, v in itertools.combinations(G, 2):
    k = len(list(nx.edge_disjoint_paths(G, u, v, auxiliary=H, residual=R)))
```

This pattern is particularly useful in algorithms like `edge_disjoint_paths` and `node_disjoint_paths`.

Sources: [networkx/algorithms/connectivity/disjoint_paths.py:27-232](networkx/algorithms/connectivity/disjoint_paths.py:27-232)

## Advanced Usage

### Finding All Shortest Paths

NetworkX can find all shortest paths between nodes (when multiple paths have the same minimum length):

```python
all_paths = list(nx.all_shortest_paths(G, source, target))
```

This is useful when you need to analyze all possible optimal routes.

Sources: [networkx/algorithms/shortest_paths/generic.py:439-502](networkx/algorithms/shortest_paths/generic.py:439-502)

### Average Shortest Path Length

The `average_shortest_path_length` function calculates the average of all shortest path lengths in a graph:

```python
avg_length = nx.average_shortest_path_length(G)
```

This is a common metric for analyzing network structure and efficiency.

Sources: [networkx/algorithms/shortest_paths/generic.py:323-435](networkx/algorithms/shortest_paths/generic.py:323-435)

### Checking Path Existence

The `has_path` function efficiently checks if any path exists between two nodes:

```python
if nx.has_path(G, source, target):
    # Some path exists, but might not be shortest
```

This is faster than computing the actual path when you only need to know if nodes are connected.

Sources: [networkx/algorithms/shortest_paths/generic.py:22-39](networkx/algorithms/shortest_paths/generic.py:22-39)

## Applications

Shortest path algorithms in NetworkX have many applications in practical graph problems:

1. **Route finding**: Finding optimal paths in transportation networks
2. **Network flow**: Computing maximum flow with algorithms like `edge_disjoint_paths`
3. **Centrality measures**: Computing metrics like the reaching centrality
4. **Connectivity analysis**: Determining if graphs are connected and how strongly

Sources: [networkx/algorithms/connectivity/disjoint_paths.py:27-232](networkx/algorithms/connectivity/disjoint_paths.py:27-232), [networkx/algorithms/centrality/reaching.py:87-119](networkx/algorithms/centrality/reaching.py:87-119)

## Algorithm Selection Guide

The following table provides guidance on which algorithm to use in different scenarios:

| Scenario | Recommended Algorithm | Function |
|----------|----------------------|----------|
| Unweighted graph | BFS-based algorithms | `shortest_path` with `weight=None` |
| Weighted graph (non-negative) | Dijkstra's algorithm | `dijkstra_path` or `shortest_path` |
| Graph with negative weights | Bellman-Ford algorithm | `bellman_ford_path` or `shortest_path` with `method='bellman-ford'` |
| Targeted search with heuristic | A* algorithm | `astar_path` |
| Checking for negative cycles | Bellman-Ford algorithm | `negative_edge_cycle` |
| Large sparse graph | Bidirectional Dijkstra | `bidirectional_dijkstra` |

Sources: [networkx/algorithms/shortest_paths/generic.py:43-175](networkx/algorithms/shortest_paths/generic.py:43-175), [networkx/algorithms/shortest_paths/tests/test_weighted.py:165-183](networkx/algorithms/shortest_paths/tests/test_weighted.py:165-183)

---

# Page: Network Flow Algorithms

# Network Flow Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/algorithms/flow/__init__.py](networkx/algorithms/flow/__init__.py)
- [networkx/algorithms/flow/maxflow.py](networkx/algorithms/flow/maxflow.py)
- [networkx/algorithms/flow/tests/test_maxflow.py](networkx/algorithms/flow/tests/test_maxflow.py)
- [networkx/algorithms/flow/tests/test_maxflow_large_graph.py](networkx/algorithms/flow/tests/test_maxflow_large_graph.py)
- [networkx/algorithms/flow/utils.py](networkx/algorithms/flow/utils.py)

</details>



Network flow algorithms are a fundamental class of graph algorithms used for finding the maximum amount of flow that can pass through a network from a source node to a sink node, while respecting capacity constraints on the edges. NetworkX provides robust implementations of several key flow algorithms, enabling the solving of problems in transportation networks, utility distribution (water, electricity), telecommunications routing, and other network optimization scenarios.

For related algorithm types like minimum cost flow problems, see [Algorithms](#3).

## Overview of Network Flow Algorithms

NetworkX provides several maximum flow algorithm implementations, each with different characteristics in terms of performance and applicability to different types of problems.

```mermaid
flowchart TD
    subgraph "NetworkX Flow Algorithms"
        MaxFlow["maximum_flow()"]
        MaxFlowVal["maximum_flow_value()"]
        MinCut["minimum_cut()"]
        MinCutVal["minimum_cut_value()"]
        
        MaxFlow --> Default["Default Algorithm: preflow_push"]
        MaxFlowVal --> Default
        MinCut --> Default
        MinCutVal --> Default
        
        MaxFlow --> Custom["Custom flow_func Parameter"]
        MaxFlowVal --> Custom
        MinCut --> Custom
        MinCutVal --> Custom
        
        Custom --> Algo1["preflow_push"]
        Custom --> Algo2["edmonds_karp"]
        Custom --> Algo3["dinitz"]
        Custom --> Algo4["boykov_kolmogorov"]
        Custom --> Algo5["shortest_augmenting_path"]
    end
```

Sources: [networkx/algorithms/flow/maxflow.py:1-608](), [networkx/algorithms/flow/__init__.py:1-12]()

### Available Algorithms

| Algorithm | Function | Description | Good For |
|-----------|----------|-------------|----------|
| Preflow-Push | `preflow_push` | Implements the push-relabel algorithm with highest-label vertex selection rule and global relabeling heuristic | General purpose, particularly efficient on dense graphs |
| Edmonds-Karp | `edmonds_karp` | Uses BFS to find augmenting paths | Sparse graphs with small flow values |
| Dinitz | `dinitz` | Uses a layer graph approach to find blocking flows | Sparse graphs, especially with unit capacities |
| Boykov-Kolmogorov | `boykov_kolmogorov` | Uses a bidirectional search with growth and augmentation stages | Vision-related problems, graphs with low connectivity |
| Shortest Augmenting Path | `shortest_augmenting_path` | Uses a modified version of Edmonds-Karp, finding shortest augmenting paths | When specific flow values are needed as early as possible |

Sources: [networkx/algorithms/flow/maxflow.py:6-11](), [networkx/algorithms/flow/tests/test_maxflow.py:16-22]()

## Core API Functions

NetworkX provides four primary user-facing API functions for network flow calculations:

```mermaid
flowchart LR
    subgraph "User API"
        MaxFlow["maximum_flow(G, s, t)"]
        MaxFlowVal["maximum_flow_value(G, s, t)"]
        MinCut["minimum_cut(G, s, t)"]
        MinCutVal["minimum_cut_value(G, s, t)"]
    end
    
    subgraph "Flow Computation"
        R["Residual Network"]
        FlowFunc["Flow Algorithm\n(preflow_push by default)"]
        FlowDict["Flow Dictionary"]
        FlowVal["Flow Value"]
        Partition["Node Partition"]
    end
    
    MaxFlow --> FlowFunc
    MaxFlowVal --> FlowFunc
    MinCut --> FlowFunc
    MinCutVal --> FlowFunc
    
    FlowFunc --> R
    R --> FlowDict
    R --> FlowVal
    R --> Partition
    
    FlowDict --> MaxFlow
    FlowVal --> MaxFlow
    FlowVal --> MaxFlowVal
    FlowVal --> MinCut
    FlowVal --> MinCutVal
    Partition --> MinCut
```

Sources: [networkx/algorithms/flow/maxflow.py:17-21](), [networkx/algorithms/flow/maxflow.py:21-164]()

### `maximum_flow()`

```python
maximum_flow(G, s, t, capacity='capacity', flow_func=None, **kwargs)
```

Computes the maximum flow from source `s` to sink `t` in graph `G`. Returns both the flow value and a dictionary mapping node pairs to flow values.

Parameters:
- `G`: NetworkX graph (directed or undirected)
- `s`: Source node
- `t`: Sink node
- `capacity`: Edge attribute specifying capacity (default: 'capacity')
- `flow_func`: Function for computing the flow (default: `preflow_push`)

Returns:
- `flow_value`: Value of the maximum flow
- `flow_dict`: Dictionary of edge flows

Sources: [networkx/algorithms/flow/maxflow.py:21-164]()

### `maximum_flow_value()`

```python
maximum_flow_value(G, s, t, capacity='capacity', flow_func=None, **kwargs)
```

Computes only the value of the maximum flow (same parameters as `maximum_flow`).

Sources: [networkx/algorithms/flow/maxflow.py:168-304]()

### `minimum_cut()`

```python
minimum_cut(G, s, t, capacity='capacity', flow_func=None, **kwargs)
```

Computes the minimum cut partition using the max-flow min-cut theorem. Returns both the cut value and the node partition.

Returns:
- `cut_value`: Capacity of the minimum cut
- `partition`: Tuple of two sets of nodes, representing the partition

Sources: [networkx/algorithms/flow/maxflow.py:308-468]()

### `minimum_cut_value()`

```python
minimum_cut_value(G, s, t, capacity='capacity', flow_func=None, **kwargs)
```

Computes only the value of the minimum cut (same parameters as `minimum_cut`).

Sources: [networkx/algorithms/flow/maxflow.py:471-607]()

## Implementation Details

### Flow Computation Process

```mermaid
flowchart TD
    Input["Input Graph G with capacity attributes"] --> BuildResidual["build_residual_network(G, capacity)"]
    BuildResidual --> Residual["Residual Network R"]
    Residual --> FlowAlgo["flow_func(R, s, t, ...)"]
    FlowAlgo --> UpdatedR["Updated R with flow values"]
    UpdatedR --> ExtractFlow["build_flow_dict(G, R)"]
    UpdatedR --> FlowValue["R.graph['flow_value']"]
    ExtractFlow --> FlowDict["Flow Dictionary"]
    
    subgraph "Return Values"
        FlowValue
        FlowDict
    end
```

Sources: [networkx/algorithms/flow/maxflow.py:150-164](), [networkx/algorithms/flow/utils.py:80-160]()

### Residual Network

The residual network is a crucial concept in flow algorithms. It represents both the original capacities and the current flow state, enabling the algorithm to find augmenting paths.

```mermaid
graph TD
    subgraph "Original Directed Graph"
        A1["A"] -->|"capacity=10"| B1["B"]
    end
    
    subgraph "Initial Residual Network"
        A2["A"] -->|"capacity=10, flow=0"| B2["B"]
        B2 -->|"capacity=0, flow=0"| A2
    end
    
    subgraph "After Pushing 7 Units of Flow"
        A3["A"] -->|"capacity=3, flow=7"| B3["B"]
        B3 -->|"capacity=7, flow=-7"| A3
    end
```

In the residual network:
- Each edge in the original graph becomes a pair of edges (forward and backward)
- Forward edges represent remaining capacity
- Backward edges represent the ability to "undo" flow (with capacity equal to current flow)
- Flow conservation is maintained at each node except source and sink

Sources: [networkx/algorithms/flow/utils.py:81-160]()

### Flow Dictionary

The flow dictionary represents the actual flow solution, mapping each node to a dictionary of neighboring nodes and corresponding flow values.

```python
# Example flow dictionary
{
    's': {'a': 5, 'b': 3},
    'a': {'c': 5},
    'b': {'c': 3},
    'c': {'t': 8},
    't': {}
}
```

Sources: [networkx/algorithms/flow/utils.py:185-194]()

## Algorithm Characteristics

### Performance Considerations

| Algorithm | Time Complexity | Special Properties |
|-----------|-----------------|-------------------|
| Edmonds-Karp | O(VE²) | Guarantees finding the maximum flow with at most O(VE) augmentations |
| Dinitz | O(V²E) | Runs in O(V²) for unit capacity networks |
| Preflow-Push | O(V²E) | Can be implemented in O(V²√E) with appropriate data structures |
| Boykov-Kolmogorov | O(V²E²) | Very fast in practice for graphs arising in computer vision |
| Shortest Augmenting Path | O(V²E) | Can benefit from the two-phase option for large networks |

Sources: [networkx/algorithms/flow/tests/test_maxflow.py:75-88](), [networkx/algorithms/flow/tests/test_maxflow_large_graph.py:20-26]()

### Algorithm Selection Guidelines

- **Preflow-Push**: Good general-purpose algorithm (default)
- **Edmonds-Karp**: Simple implementation, but may be slow on large graphs
- **Dinitz**: Often faster than Edmonds-Karp for sparse graphs
- **Boykov-Kolmogorov**: Particularly efficient for vision-related problems and graphs with low connectivity
- **Shortest Augmenting Path**: Good when specific flow values are needed as early as possible

Sources: [networkx/algorithms/flow/maxflow.py:15-16]()

## Usage Examples

### Basic Maximum Flow Calculation

```python
import networkx as nx

# Create a directed graph
G = nx.DiGraph()
G.add_edge("s", "a", capacity=3.0)
G.add_edge("s", "b", capacity=1.0)
G.add_edge("a", "c", capacity=3.0)
G.add_edge("b", "c", capacity=5.0)
G.add_edge("b", "d", capacity=4.0)
G.add_edge("d", "e", capacity=2.0)
G.add_edge("c", "y", capacity=2.0)
G.add_edge("e", "y", capacity=3.0)

# Compute maximum flow
flow_value, flow_dict = nx.maximum_flow(G, "s", "y")
print(f"Maximum flow value: {flow_value}")  # Output: 3.0
```

Sources: [networkx/algorithms/flow/maxflow.py:121-138]()

### Choosing a Specific Algorithm

```python
from networkx.algorithms.flow import edmonds_karp

# Compute maximum flow using Edmonds-Karp algorithm
flow_value, flow_dict = nx.maximum_flow(G, "s", "y", flow_func=edmonds_karp)
```

Sources: [networkx/algorithms/flow/maxflow.py:143-147]()

### Computing Minimum Cut

```python
# Compute minimum cut
cut_value, partition = nx.minimum_cut(G, "s", "y")
reachable, non_reachable = partition

# Compute the cut set
cutset = set()
for u, nbrs in ((n, G[n]) for n in reachable):
    cutset.update((u, v) for v in nbrs if v in non_reachable)

print(f"Minimum cut value: {cut_value}")
print(f"Cut edges: {cutset}")
```

Sources: [networkx/algorithms/flow/maxflow.py:414-430]()

## Advanced Topics

### Custom Capacity Attribute

The capacity attribute name can be specified if your graph doesn't use the default 'capacity' edge attribute:

```python
G = nx.DiGraph()
G.add_edge("s", "a", weight=10)
G.add_edge("a", "t", weight=5)

flow_value = nx.maximum_flow_value(G, "s", "t", capacity="weight")
```

Sources: [networkx/algorithms/flow/maxflow.py:246-272](), [networkx/algorithms/flow/tests/test_maxflow.py:247-272]()

### Handling Infinite Capacities

If edge capacities are not specified, they are treated as infinite. Networks with infinite-capacity paths from source to sink will raise a `NetworkXUnbounded` exception.

```python
G = nx.DiGraph()
G.add_edge("s", "a")  # Infinite capacity
G.add_edge("a", "t", capacity=10)

# This will raise NetworkXUnbounded
try:
    flow_value = nx.maximum_flow_value(G, "s", "t")
except nx.NetworkXUnbounded:
    print("Network has infinite capacity path")
```

Sources: [networkx/algorithms/flow/utils.py:168-182](), [networkx/algorithms/flow/tests/test_maxflow.py:316-327]()

### Algorithm-Specific Parameters

Some algorithms accept additional parameters that can be passed through the main flow functions:

```python
# Using global relabeling frequency for preflow_push
flow_value = nx.maximum_flow_value(
    G, "s", "t", flow_func=preflow_push, global_relabel_freq=5
)

# Using two-phase option for shortest_augmenting_path
flow_value = nx.maximum_flow_value(
    G, "s", "t", flow_func=shortest_augmenting_path, two_phase=True
)
```

Sources: [networkx/algorithms/flow/tests/test_maxflow.py:466-469](), [networkx/algorithms/flow/tests/test_maxflow.py:526-537]()

## Residual Network Convention

All flow algorithms in NetworkX follow a specific convention for the residual network:

- The residual network `R` has the same nodes as the input graph `G`
- `R` is a DiGraph containing edges (u, v) and (v, u) for each edge (u, v) in `G` (excluding self-loops)
- For each edge (u, v) in `R`, `R[u][v]['capacity']` equals the capacity of (u, v) in `G` or zero
- For each edge (u, v) in `R`, `R[u][v]['flow']` represents the flow, with `R[u][v]['flow'] == -R[v][u]['flow']`
- The total flow value is stored in `R.graph['flow_value']`

This convention allows algorithms to share a common interface and enables utility functions to work across all flow algorithms.

Sources: [networkx/algorithms/flow/maxflow.py:88-117](), [networkx/algorithms/flow/utils.py:82-97]()

---

# Page: Connected Components

# Connected Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/algorithms/components/attracting.py](networkx/algorithms/components/attracting.py)
- [networkx/algorithms/components/biconnected.py](networkx/algorithms/components/biconnected.py)
- [networkx/algorithms/components/connected.py](networkx/algorithms/components/connected.py)
- [networkx/algorithms/components/strongly_connected.py](networkx/algorithms/components/strongly_connected.py)
- [networkx/algorithms/components/tests/test_attracting.py](networkx/algorithms/components/tests/test_attracting.py)
- [networkx/algorithms/components/tests/test_biconnected.py](networkx/algorithms/components/tests/test_biconnected.py)
- [networkx/algorithms/components/tests/test_connected.py](networkx/algorithms/components/tests/test_connected.py)
- [networkx/algorithms/components/tests/test_strongly_connected.py](networkx/algorithms/components/tests/test_strongly_connected.py)
- [networkx/algorithms/components/tests/test_weakly_connected.py](networkx/algorithms/components/tests/test_weakly_connected.py)
- [networkx/algorithms/components/weakly_connected.py](networkx/algorithms/components/weakly_connected.py)

</details>



This page documents NetworkX's algorithms for identifying and working with connected components in graphs. Connected components are fundamental structures in graph theory that partition a graph into maximal connected subgraphs. NetworkX provides implementations for various types of connected components including standard connected components for undirected graphs, as well as strongly connected, weakly connected, biconnected, and attracting components for directed graphs.

For information about community detection algorithms, see [Community Detection](#3.11). For path finding between nodes, see [Shortest Path Algorithms](#3.1).

## Overview of Component Types

Different types of connected components exist depending on the graph type (directed or undirected) and the connectivity requirements.

```mermaid
graph TD
    subgraph "Component Types"
        CC["Connected Components
        (Undirected Graphs)"]
        SCC["Strongly Connected Components
        (Directed Graphs)"]
        WCC["Weakly Connected Components
        (Directed Graphs)"]
        BCC["Biconnected Components
        (Undirected Graphs)"]
        ATTR["Attracting Components
        (Directed Graphs)"]
    end

    CC --> |"Each node can reach any other"|BASIC["Basic connectivity property"]
    SCC --> |"Each node can reach any other<br>following edge directions"|STRONG["Strong connectivity property"]
    WCC --> |"Each node can reach any other<br>ignoring edge directions"|WEAK["Weak connectivity property"]
    BCC --> |"Remains connected after<br>removing any single node"|ROBUST["Robustness property"]
    ATTR --> |"Random walker cannot<br>leave once entered"|TRAP["Sink property"]

    classDef comp stroke:#333,stroke-width:1px;
    class CC,SCC,WCC,BCC,ATTR comp;
```

Sources: [networkx/algorithms/components/connected.py](), [networkx/algorithms/components/strongly_connected.py](), [networkx/algorithms/components/weakly_connected.py](), [networkx/algorithms/components/biconnected.py](), [networkx/algorithms/components/attracting.py]()

## Connected Components (Undirected Graphs)

In undirected graphs, a connected component is a subgraph where any two vertices are connected by a path. NetworkX provides several functions to work with connected components in undirected graphs.

### Key Functions

| Function | Description | Returns |
|----------|-------------|---------|
| `connected_components(G)` | Generate connected components | Generator of sets of nodes |
| `number_connected_components(G)` | Count number of connected components | Integer |
| `is_connected(G)` | Test if graph is connected | Boolean |
| `node_connected_component(G, n)` | Get component containing node n | Set of nodes |

### Implementation Details

Connected components are found using a breadth-first search approach implemented in the `_plain_bfs` function. For each unvisited node, a BFS is performed to find all reachable nodes, which form a connected component.

```python
# Example: Finding and working with connected components
import networkx as nx

G = nx.Graph()
G.add_edges_from([(0, 1), (1, 2), (3, 4), (5, 6), (6, 7)])

# Get all connected components
components = list(nx.connected_components(G))
print(f"Number of components: {len(components)}")

# Find largest component
largest_cc = max(nx.connected_components(G), key=len)

# Create subgraph of each component
subgraphs = [G.subgraph(c).copy() for c in nx.connected_components(G)]
```

Sources: [networkx/algorithms/components/connected.py:16-70](), [networkx/algorithms/components/connected.py:73-110](), [networkx/algorithms/components/connected.py:114-157](), [networkx/algorithms/components/connected.py:160-198]()

## Strongly Connected Components (Directed Graphs)

In directed graphs, a strongly connected component (SCC) is a subgraph where every node is reachable from every other node by following directed edges. NetworkX implements two algorithms for finding SCCs: Tarjan's algorithm and Kosaraju's algorithm.

```mermaid
graph TD
    subgraph "Directed Graph"
        A --> B
        B --> C
        C --> A
        C --> D
        D --> E
        E --> F
        F --> D
        G --> D
    end

    subgraph "Strongly Connected Components"
        SCC1["SCC1: {A, B, C}"]
        SCC2["SCC2: {D, E, F}"]
        SCC3["SCC3: {G}"]
    end
    
    A -.-> SCC1
    B -.-> SCC1
    C -.-> SCC1
    D -.-> SCC2
    E -.-> SCC2
    F -.-> SCC2
    G -.-> SCC3
```

### Key Functions

| Function | Description | Returns |
|----------|-------------|---------|
| `strongly_connected_components(G)` | Generate SCCs using Tarjan's algorithm | Generator of sets of nodes |
| `kosaraju_strongly_connected_components(G)` | Generate SCCs using Kosaraju's algorithm | Generator of sets of nodes |
| `number_strongly_connected_components(G)` | Count number of SCCs | Integer |
| `is_strongly_connected(G)` | Test if graph is strongly connected | Boolean |
| `condensation(G, scc=None)` | Create graph with SCCs contracted to single nodes | NetworkX DiGraph |

### Algorithms

1. **Tarjan's Algorithm** (default):
   - Uses a non-recursive depth-first search with Nuutila's modifications
   - Tracks preorder discovery time and lowest reachable node
   - Time complexity: O(|V| + |E|) where |V| is the number of vertices and |E| is the number of edges

2. **Kosaraju's Algorithm**:
   - Uses two depth-first searches: first on the reversed graph, then on the original graph
   - Simpler to understand but slightly less efficient in practice
   - Time complexity: O(|V| + |E|)

### Condensation Graph

The `condensation` function creates a new directed graph where each strongly connected component is contracted into a single node. The resulting graph is always a directed acyclic graph (DAG).

```python
# Example: Working with strongly connected components
import networkx as nx

G = nx.DiGraph()
G.add_edges_from([(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5), (5, 3)])

# Find strongly connected components
sccs = list(nx.strongly_connected_components(G))
print(f"Number of SCCs: {nx.number_strongly_connected_components(G)}")

# Create condensation graph
C = nx.condensation(G)
# The condensation graph is a DAG
print(f"Is condensation a DAG: {nx.is_directed_acyclic_graph(C)}")
```

Sources: [networkx/algorithms/components/strongly_connected.py:15-111](), [networkx/algorithms/components/strongly_connected.py:114-173](), [networkx/algorithms/components/strongly_connected.py:176-214](), [networkx/algorithms/components/strongly_connected.py:217-266](), [networkx/algorithms/components/strongly_connected.py:269-351]()

## Weakly Connected Components (Directed Graphs)

A weakly connected component (WCC) of a directed graph is a connected component of the underlying undirected graph. In other words, a WCC is a subgraph where any two vertices are connected by a path that ignores edge directions.

### Key Functions

| Function | Description | Returns |
|----------|-------------|---------|
| `weakly_connected_components(G)` | Generate WCCs | Generator of sets of nodes |
| `number_weakly_connected_components(G)` | Count number of WCCs | Integer |
| `is_weakly_connected(G)` | Test if graph is weakly connected | Boolean |

### Implementation Details

Weakly connected components are found using a modified breadth-first search that traverses both incoming and outgoing edges, effectively ignoring edge directions.

```python
# Example: Finding weakly connected components
import networkx as nx

G = nx.DiGraph()
G.add_edges_from([(0, 1), (1, 2), (3, 4), (5, 6)])

# Get weakly connected components
wccs = list(nx.weakly_connected_components(G))
print(f"Number of weakly connected components: {len(wccs)}")

# Check if graph is weakly connected
print(f"Is weakly connected: {nx.is_weakly_connected(G)}")
```

Sources: [networkx/algorithms/components/weakly_connected.py:14-67](), [networkx/algorithms/components/weakly_connected.py:70-107](), [networkx/algorithms/components/weakly_connected.py:110-165]()

## Biconnected Components and Articulation Points

A biconnected component is a maximal subgraph of an undirected graph such that the removal of any single vertex (and its incident edges) does not disconnect the subgraph. An articulation point (or cut vertex) is a vertex whose removal increases the number of connected components in the graph.

```mermaid
graph TD
    subgraph "Example Graph"
        A --- B
        B --- C
        C --- A
        C --- D
        D --- E
        E --- F
        F --- D
        E --- G
    end

    subgraph "Biconnected Components"
        BC1["BC1: {A, B, C}"]
        BC2["BC2: {C, D}"]
        BC3["BC3: {D, E, F}"]
        BC4["BC4: {E, G}"]
    end
    
    A -.-> BC1
    B -.-> BC1
    C -.-> BC1
    C -.-> BC2
    D -.-> BC2
    D -.-> BC3
    E -.-> BC3
    F -.-> BC3
    E -.-> BC4
    G -.-> BC4
    
    AP["Articulation Points: {C, D, E}"]
```

### Key Functions

| Function | Description | Returns |
|----------|-------------|---------|
| `biconnected_components(G)` | Generate biconnected components | Generator of sets of nodes |
| `biconnected_component_edges(G)` | Generate edges in biconnected components | Generator of lists of edge tuples |
| `is_biconnected(G)` | Test if graph is biconnected | Boolean |
| `articulation_points(G)` | Generate articulation points | Generator of nodes |

### Algorithm

Biconnected components are found using a non-recursive depth-first search that keeps track of the highest level that back edges reach in the DFS tree. A node is an articulation point if there exists a subtree rooted at that node with no back edge to ancestors.

```python
# Example: Working with biconnected components
import networkx as nx

G = nx.Graph()
G.add_edges_from([(0, 1), (1, 2), (2, 0), (1, 3), (3, 4), (4, 5), (5, 3)])

# Find biconnected components
bicomps = list(nx.biconnected_components(G))
print(f"Number of biconnected components: {len(bicomps)}")

# Find articulation points
cutpoints = list(nx.articulation_points(G))
print(f"Articulation points: {cutpoints}")

# Check if graph is biconnected
print(f"Is biconnected: {nx.is_biconnected(G)}")
```

Sources: [networkx/algorithms/components/biconnected.py:16-94](), [networkx/algorithms/components/biconnected.py:97-167](), [networkx/algorithms/components/biconnected.py:170-260](), [networkx/algorithms/components/biconnected.py:263-335]()

## Attracting Components

An attracting component in a directed graph is a strongly connected component with the property that a random walker on the graph will never leave the component once it enters. Attracting components can be thought of as "sink" components with no edges leading out of them.

### Key Functions

| Function | Description | Returns |
|----------|-------------|---------|
| `attracting_components(G)` | Generate attracting components | Generator of sets of nodes |
| `number_attracting_components(G)` | Count number of attracting components | Integer |
| `is_attracting_component(G)` | Test if graph is an attracting component | Boolean |

### Implementation Details

Attracting components are identified by first finding all strongly connected components and then selecting those that have no outgoing edges in the condensation graph.

```python
# Example: Finding attracting components
import networkx as nx

G = nx.DiGraph()
G.add_edges_from([(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5)])

# Get attracting components
attr_comps = list(nx.attracting_components(G))
print(f"Number of attracting components: {nx.number_attracting_components(G)}")

# Check if a subgraph is an attracting component
subgraph = G.subgraph([3, 4, 5])
print(f"Is subgraph an attracting component: {nx.is_attracting_component(subgraph)}")
```

Sources: [networkx/algorithms/components/attracting.py:13-54](), [networkx/algorithms/components/attracting.py:57-83](), [networkx/algorithms/components/attracting.py:86-115]()

## Usage Patterns and Performance Considerations

### Finding the Largest Component

A common use case is finding the largest connected component:

```python
# Most efficient way to find the largest component
largest_cc = max(nx.connected_components(G), key=len)
```

### Creating Subgraphs from Components

To work with components as separate graphs:

```python
# Create a list of subgraphs
subgraphs = [G.subgraph(c).copy() for c in nx.connected_components(G)]
```

### Performance Considerations

- For large graphs, use the generator-based functions directly instead of converting to lists
- Strongly connected components: Tarjan's algorithm (default) is generally more efficient than Kosaraju's algorithm
- Both algorithms for strongly connected components have O(V+E) time complexity
- Connected component algorithms use breadth-first search, which is O(V+E) for both time and space complexity

## Implementation Notes

All component functions in NetworkX are implemented with appropriate decorators:

1. `@not_implemented_for` decorators ensure functions are only called on the appropriate graph types:
   - Connected and biconnected component functions: only for undirected graphs
   - Strongly connected, weakly connected, and attracting component functions: only for directed graphs

2. `@nx._dispatchable` decorators enable the function to work with NetworkX's backend dispatch system, allowing custom implementations in specialized libraries.

Sources: [networkx/algorithms/components/connected.py](), [networkx/algorithms/components/strongly_connected.py](), [networkx/algorithms/components/weakly_connected.py](), [networkx/algorithms/components/biconnected.py](), [networkx/algorithms/components/attracting.py]()

---

# Page: Centrality Measures

# Centrality Measures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/algorithms/centrality/current_flow_betweenness.py](networkx/algorithms/centrality/current_flow_betweenness.py)
- [networkx/algorithms/centrality/current_flow_betweenness_subset.py](networkx/algorithms/centrality/current_flow_betweenness_subset.py)
- [networkx/algorithms/centrality/current_flow_closeness.py](networkx/algorithms/centrality/current_flow_closeness.py)
- [networkx/algorithms/centrality/eigenvector.py](networkx/algorithms/centrality/eigenvector.py)
- [networkx/algorithms/centrality/flow_matrix.py](networkx/algorithms/centrality/flow_matrix.py)
- [networkx/algorithms/centrality/katz.py](networkx/algorithms/centrality/katz.py)
- [networkx/algorithms/centrality/tests/test_current_flow_betweenness_centrality.py](networkx/algorithms/centrality/tests/test_current_flow_betweenness_centrality.py)
- [networkx/algorithms/centrality/tests/test_current_flow_betweenness_centrality_subset.py](networkx/algorithms/centrality/tests/test_current_flow_betweenness_centrality_subset.py)
- [networkx/algorithms/centrality/tests/test_current_flow_closeness.py](networkx/algorithms/centrality/tests/test_current_flow_closeness.py)
- [networkx/algorithms/centrality/tests/test_eigenvector_centrality.py](networkx/algorithms/centrality/tests/test_eigenvector_centrality.py)
- [networkx/algorithms/centrality/tests/test_katz_centrality.py](networkx/algorithms/centrality/tests/test_katz_centrality.py)

</details>



Centrality measures in network analysis identify the most important nodes (vertices) in a graph. This page documents the centrality measures implemented in NetworkX, focusing on eigenvector centrality, Katz centrality, and current-flow based centrality measures. For other centrality measures like betweenness or closeness centrality, see corresponding pages in the Algorithms section.

## Overview of Centrality Measures in NetworkX

NetworkX implements several centrality measures, each quantifying node importance from different perspectives. These measures are essential for analyzing influence, information flow, and structural importance in networks.

```mermaid
graph TD
    subgraph "Centrality Measures"
        eigenvector["Eigenvector Centrality"]
        katz["Katz Centrality"]
        cf_betw["Current-flow Betweenness"]
        cf_close["Current-flow Closeness"]
    end
    
    subgraph "Relationship to Other Algorithms"
        eigen["Eigenvector Methods"]
        flow["Flow-based Methods"]
        path["Path-based Methods"]
    end
    
    subgraph "Implementation Types"
        standard["Standard Implementation"]
        numpy["NumPy Implementation"]
        approx["Approximate Implementation"]
        subset["Subset Implementation"]
    end
    
    eigenvector --> eigen
    katz --> eigen
    cf_betw --> flow
    cf_close --> flow
    
    eigenvector --> standard
    eigenvector --> numpy
    katz --> standard
    katz --> numpy
    cf_betw --> standard
    cf_betw --> approx
    cf_betw --> subset
    cf_close --> standard
```

Sources: [networkx/algorithms/centrality/eigenvector.py:11-194](), [networkx/algorithms/centrality/katz.py:11-194](), [networkx/algorithms/centrality/current_flow_betweenness.py:22-144](), [networkx/algorithms/centrality/current_flow_closeness.py:14-93]()

## Eigenvector Centrality

Eigenvector centrality measures node importance based on the importance of its neighbors. A node with high eigenvector centrality is connected to other nodes that also have high centrality.

### Mathematical Definition

The eigenvector centrality for node $i$ is defined as:

$$\lambda x_i = \sum_{j \to i} x_j$$

where $\lambda$ is the largest eigenvalue of the adjacency matrix and $x$ is the corresponding eigenvector. This can be written in matrix form as:

$$\lambda x^T = x^T A$$

where $A$ is the adjacency matrix of the graph.

### Implementation

NetworkX offers two implementations:

1. **Power Iteration Method** (`eigenvector_centrality`): Iteratively computes the eigenvector
2. **NumPy-based Method** (`eigenvector_centrality_numpy`): Uses SciPy's eigenvalue solver

```mermaid
flowchart TD
    subgraph "eigenvector_centrality"
        A["Initialize vector x with ones"]
        B["Iterate: x' = A·x"]
        C["Normalize x"]
        D["Check convergence"]
        E["Return normalized centrality"]
        
        A --> B
        B --> C
        C --> D
        D -->|"Not converged"| B
        D -->|"Converged"| E
    end
    
    subgraph "eigenvector_centrality_numpy"
        A2["Convert graph to adjacency matrix"]
        B2["Use SciPy to find largest eigenvalue/vector"]
        C2["Normalize result"]
        D2["Return centrality"]
        
        A2 --> B2
        B2 --> C2
        C2 --> D2
    end
```

Sources: [networkx/algorithms/centrality/eigenvector.py:11-194](), [networkx/algorithms/centrality/eigenvector.py:197-357]()

#### Usage Example

```python
# For connected graphs (recommended)
centrality = nx.eigenvector_centrality(G)

# Alternative method using NumPy (faster for large graphs)
centrality = nx.eigenvector_centrality_numpy(G)

# For directed graphs (in-centrality)
# Measures centrality based on in-edges
centrality = nx.eigenvector_centrality(G)  

# For directed graphs (out-centrality)
# Measures centrality based on out-edges
centrality = nx.eigenvector_centrality(G.reverse())
```

### Limitations and Considerations

- The power iteration method may fail to converge for some graphs.
- The NumPy implementation requires the graph to be connected (or strongly connected for directed graphs).
- For disconnected graphs, solutions can be ambiguous.
- Eigenvector centrality is undefined for directed acyclic graphs since all nodes would have zero centrality.

Sources: [networkx/algorithms/centrality/eigenvector.py:84-124](), [networkx/algorithms/centrality/eigenvector.py:267-278]()

## Katz Centrality

Katz centrality is a generalization of eigenvector centrality that handles graphs where eigenvector centrality is undefined or ambiguous. It adds a small constant to ensure the measure is well-defined.

### Mathematical Definition

The Katz centrality for node $i$ is defined as:

$$x_i = \alpha \sum_{j} A_{ij} x_j + \beta$$

where:
- $A$ is the adjacency matrix
- $\alpha$ is an attenuation factor (must be less than $1/\lambda_{max}$, where $\lambda_{max}$ is the largest eigenvalue of $A$)
- $\beta$ is a constant bias term (default is 1.0)

### Implementation

NetworkX offers two implementations:

1. **Power Iteration Method** (`katz_centrality`): Iteratively computes centrality
2. **NumPy-based Method** (`katz_centrality_numpy`): Directly solves the linear system

```mermaid
flowchart TD
    subgraph "katz_centrality"
        A["Initialize x with zeros"]
        B["Iterate: x' = α·A·x + β"]
        C["Check convergence"]
        D["Normalize result"]
        E["Return centrality"]
        
        A --> B
        B --> C
        C -->|"Not converged"| B
        C -->|"Converged"| D
        D --> E
    end
    
    subgraph "katz_centrality_numpy"
        A2["Convert graph to adjacency matrix A"]
        B2["Solve (I - αA)x = β directly"]
        C2["Normalize if requested"]
        D2["Return centrality"]
        
        A2 --> B2
        B2 --> C2
        C2 --> D2
    end
```

Sources: [networkx/algorithms/centrality/katz.py:11-194](), [networkx/algorithms/centrality/katz.py:197-331]()

#### Usage Example

```python
# Basic usage
centrality = nx.katz_centrality(G, alpha=0.1)

# NumPy-based implementation (faster for large graphs)
centrality = nx.katz_centrality_numpy(G, alpha=0.1)

# With custom parameters
centrality = nx.katz_centrality(G, alpha=0.1, beta=0.8, normalized=True)
```

### Relationship to Eigenvector Centrality

As $\alpha$ approaches $1/\lambda_{max}$ and $\beta > 0$, Katz centrality approaches eigenvector centrality for strongly connected graphs.

Sources: [networkx/algorithms/centrality/katz.py:132-133](), [networkx/algorithms/centrality/katz.py:291-293]()

## Current-Flow Betweenness Centrality

Current-flow betweenness centrality uses an electrical current model for information spreading, in contrast to traditional betweenness centrality which uses shortest paths.

### Mathematical Definition

For each pair of nodes $s$ and $t$, current is injected at $s$ and extracted at $t$. The current-flow betweenness of a node $v$ is the sum of the current flowing through $v$ over all node pairs $s,t$.

### Implementation

NetworkX provides multiple implementations:

1. **Standard Implementation** (`current_flow_betweenness_centrality`)
2. **Approximate Implementation** (`approximate_current_flow_betweenness_centrality`) for large networks
3. **Edge-centric Implementation** (`edge_current_flow_betweenness_centrality`)
4. **Subset-based Implementation** (`current_flow_betweenness_centrality_subset`) for specific node pairs

```mermaid
flowchart TD
    subgraph "Flow Matrix Computation"
        A["Construct Laplacian matrix L"]
        B["Choose solver (full, lu, cg)"]
        C["Compute L⁻¹ (inverse Laplacian)"]
        D["For each node pair (s,t)"]
        E["Compute current flows"]
        F["Sum flows through each node"]
        G["Normalize if requested"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
    
    subgraph "Approximate Implementation"
        A2["Construct Laplacian matrix L"]
        B2["Choose solver"]
        C2["Sample random node pairs (s,t)"]
        D2["Compute flows for sampled pairs"]
        E2["Scale the results"]
        F2["Return approximated centrality"]
        
        A2 --> B2
        B2 --> C2
        C2 --> D2
        D2 --> E2
        E2 --> F2
    end
```

Sources: [networkx/algorithms/centrality/current_flow_betweenness.py:22-144](), [networkx/algorithms/centrality/current_flow_betweenness.py:147-241](), [networkx/algorithms/centrality/current_flow_betweenness.py:244-342]()

#### Usage Example

```python
# Standard implementation
centrality = nx.current_flow_betweenness_centrality(G)

# Approximate implementation for large graphs
centrality = nx.approximate_current_flow_betweenness_centrality(G, epsilon=0.1)

# Edge-centric implementation
edge_centrality = nx.edge_current_flow_betweenness_centrality(G)

# Subset-based implementation
centrality = nx.current_flow_betweenness_centrality_subset(
    G, sources=[0, 1], targets=[2, 3]
)
```

### Solvers and Performance

Three solver options are available:

| Solver | Description | Memory Use | Recommended For |
|--------|-------------|------------|-----------------|
| "full" | Direct dense matrix solver | Highest | Small graphs |
| "lu" | LU decomposition | Medium | Most cases |
| "cg" | Conjugate gradient | Lowest | Large graphs |

Sources: [networkx/algorithms/centrality/flow_matrix.py:11-131](), [networkx/algorithms/centrality/current_flow_betweenness.py:105-109]()

## Current-Flow Closeness Centrality

Current-flow closeness centrality (also known as information centrality) is a variant of closeness centrality based on effective resistance between nodes.

### Mathematical Definition

The current-flow closeness centrality of a node is the inverse of the average effective resistance to all other nodes in the network.

### Implementation

```mermaid
flowchart TD
    A["Construct Laplacian matrix L"]
    B["Choose solver (full, lu, cg)"]
    C["Compute L⁻¹ (inverse Laplacian)"]
    D["For each node v"]
    E["Compute effective resistance to all other nodes"]
    F["Calculate inverse of average resistance"]
    G["Return closeness values"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [networkx/algorithms/centrality/current_flow_closeness.py:14-93]()

#### Usage Example

```python
# Standard usage
centrality = nx.current_flow_closeness_centrality(G)

# With solver option
centrality = nx.current_flow_closeness_centrality(G, solver="lu")

# With weighted edges
centrality = nx.current_flow_closeness_centrality(G, weight="capacity")

# Information centrality (alias)
centrality = nx.information_centrality(G)
```

## Matrix Computations and Infrastructure

All current-flow based centrality measures rely on the same underlying matrix computation infrastructure, primarily using the graph Laplacian and its inverse.

```mermaid
flowchart LR
    subgraph "Centrality Computation Pipeline"
        G["NetworkX Graph Object"]
        L["Laplacian Matrix"]
        InvL["Inverse Laplacian"]
        Flow["Flow Matrix Rows"]
        Cent["Centrality Values"]
        
        G -->|"Construct Laplacian"| L
        L -->|"Solve using chosen solver"| InvL
        InvL -->|"Compute flow matrix rows"| Flow
        Flow -->|"Calculate centrality"| Cent
    end
    
    subgraph "Solver Classes"
        FullSolver["FullInverseLaplacian"]
        LUSolver["SuperLUInverseLaplacian"]
        CGSolver["CGInverseLaplacian"]
    end
    
    L --> FullSolver
    L --> LUSolver
    L --> CGSolver
    FullSolver --> InvL
    LUSolver --> InvL
    CGSolver --> InvL
```

Sources: [networkx/algorithms/centrality/flow_matrix.py:6-131]()

## Common Implementation Features

All centrality measures in NetworkX share several common features:

1. **Dispatchable**: Functions use the `@nx._dispatchable` decorator to support different backends
2. **Weighted Networks**: Most measures support edge weights through a `weight` parameter
3. **Normalization**: Most measures offer normalized versions of the centrality scores
4. **NumPy Integration**: Many measures have NumPy-based implementations for better performance
5. **Error Handling**: Functions include appropriate error handling for disconnected graphs and other invalid inputs

### Time and Space Complexity

| Centrality Measure | Time Complexity | Space Complexity | Notes |
|-------------------|-----------------|-------------------|-------|
| Eigenvector (power iteration) | O(m·iter) | O(n) | m=edges, n=nodes, iter=iterations |
| Eigenvector (NumPy) | O(n³) | O(n²) | Uses dense matrix operations |
| Katz (power iteration) | O(m·iter) | O(n) | |
| Katz (NumPy) | O(n³) | O(n²) | Uses direct linear solver |
| Current-flow Betweenness | O(I(n-1)+mn log n) | O(nw) | I(n-1)=time to compute inverse Laplacian, w=matrix width |
| Approximate CF Betweenness | O((1/ε²)m√k log n) | O(m) | ε=error tolerance, k=samples |
| Current-flow Closeness | O(I(n-1)) | O(nw) | |

Sources: [networkx/algorithms/centrality/eigenvector.py:115-130](), [networkx/algorithms/centrality/katz.py:121-131](), [networkx/algorithms/centrality/current_flow_betweenness.py:199-206](), [networkx/algorithms/centrality/current_flow_betweenness.py:87-88]()

## Relationship Between Centrality Measures

The following diagram shows the conceptual relationships between the centrality measures and their implementations:

```mermaid
graph TD
    subgraph "Centrality Concepts"
        basic["Basic Centrality<br>Concepts"]
        eigen["Eigenvector-based<br>Measures"]
        flow["Flow-based<br>Measures"]
    end
    
    subgraph "NetworkX Implementations"
        eigenvector["eigenvector_centrality()"]
        eigenvector_numpy["eigenvector_centrality_numpy()"]
        katz["katz_centrality()"]
        katz_numpy["katz_centrality_numpy()"]
        cf_betweenness["current_flow_betweenness_centrality()"]
        approx_cf["approximate_current_flow_betweenness_centrality()"]
        edge_cf["edge_current_flow_betweenness_centrality()"]
        cf_subset["current_flow_betweenness_centrality_subset()"]
        cf_closeness["current_flow_closeness_centrality()"]
        info_cent["information_centrality()"]
    end
    
    basic --> eigen
    basic --> flow
    
    eigen --> eigenvector
    eigen --> eigenvector_numpy
    eigen --> katz
    eigen --> katz_numpy
    
    flow --> cf_betweenness
    flow --> cf_closeness
    flow --> info_cent
    
    cf_betweenness --> approx_cf
    cf_betweenness --> edge_cf
    cf_betweenness --> cf_subset
    cf_closeness --> info_cent
```

Sources: [networkx/algorithms/centrality/eigenvector.py:8](), [networkx/algorithms/centrality/katz.py:8](), [networkx/algorithms/centrality/current_flow_betweenness.py:16-20](), [networkx/algorithms/centrality/current_flow_closeness.py:11](), [networkx/algorithms/centrality/current_flow_betweenness_subset.py:7-10]()

## Summary

NetworkX provides a comprehensive set of centrality measures with multiple implementation options for different use cases and graph sizes. The eigenvector-based measures (eigenvector and Katz centrality) focus on influence propagation, while the current-flow based measures incorporate electrical network analogies for more nuanced centrality calculations.

Each measure offers flexibility in terms of normalization, edge weights, and computational approaches, allowing users to choose the most appropriate method for their specific network analysis needs.

---

# Page: Link Analysis

# Link Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/algorithms/link_analysis.rst](doc/reference/algorithms/link_analysis.rst)
- [networkx/algorithms/link_analysis/hits_alg.py](networkx/algorithms/link_analysis/hits_alg.py)
- [networkx/algorithms/link_analysis/pagerank_alg.py](networkx/algorithms/link_analysis/pagerank_alg.py)
- [networkx/algorithms/link_analysis/tests/test_hits.py](networkx/algorithms/link_analysis/tests/test_hits.py)
- [networkx/algorithms/link_analysis/tests/test_pagerank.py](networkx/algorithms/link_analysis/tests/test_pagerank.py)
- [networkx/algorithms/reciprocity.py](networkx/algorithms/reciprocity.py)
- [networkx/algorithms/structuralholes.py](networkx/algorithms/structuralholes.py)
- [networkx/algorithms/tests/test_structuralholes.py](networkx/algorithms/tests/test_structuralholes.py)

</details>



This page documents the link analysis algorithms implemented in NetworkX. Link analysis algorithms are used to analyze the structure of a network to extract information about the importance and roles of nodes based on their connections. The algorithms covered here include PageRank, HITS, structural holes analysis, and reciprocity measures.

For general graph algorithms, see [Algorithms](#3), and for specific implementations of centrality measures, see [Centrality Measures](#3.4).

## Overview

NetworkX provides several established link analysis algorithms that are commonly used in network analysis, particularly for directed networks like web graphs, citation networks, and social networks.

```mermaid
graph TD
    subgraph "Link Analysis Algorithms"
        PR["PageRank Algorithm
        - Ranks nodes by importance
        - Used for web page ranking"]
        HITS["HITS Algorithm
        - Computes hub and authority scores
        - Used for analyzing hyperlink structures"]
        SH["Structural Holes
        - Measures network advantage
        - Identifies strategic positions"]
        RC["Reciprocity
        - Measures mutual connections
        - Analyzes directed relationships"]
    end
    
    subgraph "Implementation Variants"
        PR_SCIPY["SciPy Implementation
        - _pagerank_scipy()
        - Fast sparse matrix operations"]
        PR_NUMPY["NumPy Implementation
        - _pagerank_numpy()
        - Using eigenvalue computation"]
        PR_PYTHON["Python Implementation
        - _pagerank_python()
        - Pure Python version"]
        
        HITS_SCIPY["SciPy Implementation
        - _hits_scipy()"]
        HITS_NUMPY["NumPy Implementation
        - _hits_numpy()"]
        HITS_PYTHON["Python Implementation
        - _hits_python()"]
    end
    
    PR --> PR_SCIPY
    PR --> PR_NUMPY
    PR --> PR_PYTHON
    
    HITS --> HITS_SCIPY
    HITS --> HITS_NUMPY
    HITS --> HITS_PYTHON
```

Sources: [networkx/algorithms/link_analysis/pagerank_alg.py:19-108](), [networkx/algorithms/link_analysis/hits_alg.py:10-72](), [networkx/algorithms/structuralholes.py:1-6](), [networkx/algorithms/reciprocity.py:1-9]()

## PageRank Algorithm

PageRank is an algorithm originally developed by Google to rank web pages in search engine results. It assigns a numerical weighting to each node in a directed graph, with the purpose of measuring its relative importance within the graph.

### Concept and Implementation

The PageRank score of a node is determined by the quantity and quality of links to it. A high PageRank score means that a node has many incoming links from other highly ranked nodes.

```mermaid
graph LR
    subgraph "PageRank Computation Process"
        direction LR
        A["1. Initialize
        - Uniform distribution
        - or Custom nstart"]
        B["2. Iterative Update
        - Power iteration method
        - Apply damping factor"]
        C["3. Handle Dangling Nodes
        - Nodes with no outlinks
        - Redistribute probability"]
        D["4. Check Convergence
        - Compare with tolerance
        - Return when converged"]
    end
    
    A --> B
    B --> C
    C --> D
    D -->|"Not converged"| B
```

Sources: [networkx/algorithms/link_analysis/pagerank_alg.py:19-108](), [networkx/algorithms/link_analysis/pagerank_alg.py:357-498]()

### API and Parameters

NetworkX's PageRank implementation provides several parameters to customize the algorithm:

```python
pagerank(G, alpha=0.85, personalization=None, max_iter=100, tol=1.0e-6, 
         nstart=None, weight="weight", dangling=None)
```

| Parameter | Description |
|-----------|-------------|
| `G` | A NetworkX graph (will be converted to directed if undirected) |
| `alpha` | Damping factor (default: 0.85) |
| `personalization` | Dictionary with personalization vector |
| `max_iter` | Maximum number of iterations |
| `tol` | Error tolerance for convergence check |
| `nstart` | Starting value dictionary for iteration |
| `weight` | Edge attribute used as weight |
| `dangling` | How to handle dangling nodes |

There are three implementations available, with the default being the SciPy-based version for performance:

1. `_pagerank_scipy`: Uses SciPy sparse matrices (fastest for large graphs)
2. `_pagerank_numpy`: Uses NumPy eigenvalue computation
3. `_pagerank_python`: Pure Python implementation

The `google_matrix` function is also provided to construct the Google matrix used in PageRank calculation.

Sources: [networkx/algorithms/link_analysis/pagerank_alg.py:9-18](), [networkx/algorithms/link_analysis/pagerank_alg.py:175-267]()

### Example

```python
# Calculate PageRank on a directed graph
G = nx.DiGraph(nx.path_graph(4))
pr = nx.pagerank(G, alpha=0.9)
```

Sources: [networkx/algorithms/link_analysis/pagerank_alg.py:71-72]()

## HITS Algorithm

HITS (Hyperlink-Induced Topic Search) is an algorithm that rates nodes in a network based on two scores: the hub score and the authority score. Developed by Jon Kleinberg, it's especially useful for analyzing hyperlink structures in web graphs.

### Concept and Implementation

In HITS, authorities are nodes that contain valuable information, while hubs are nodes that link to good authorities.

```mermaid
graph TD
    subgraph "HITS Algorithm Components"
        AUTH["Authority Score
        - Based on incoming links
        - High when pointed to by good hubs"]
        HUB["Hub Score
        - Based on outgoing links
        - High when pointing to good authorities"]
        
        MATRIX_A["Authority Matrix
        - A = AT * A
        - Used to compute authority scores"]
        MATRIX_H["Hub Matrix
        - H = A * AT
        - Used to compute hub scores"]
        
        EIGEN["Eigenvector Computation
        - Principal eigenvector
        - Power iteration method"]
    end
    
    HUB --> AUTH
    AUTH --> HUB
    
    MATRIX_H --- HUB
    MATRIX_A --- AUTH
    
    EIGEN --- MATRIX_H
    EIGEN --- MATRIX_A
```

Sources: [networkx/algorithms/link_analysis/hits_alg.py:10-72](), [networkx/algorithms/link_analysis/hits_alg.py:73-148]()

### API and Parameters

The main API function for HITS is:

```python
hits(G, max_iter=100, tol=1.0e-8, nstart=None, normalized=True)
```

| Parameter | Description |
|-----------|-------------|
| `G` | A NetworkX graph |
| `max_iter` | Maximum number of iterations |
| `tol` | Error tolerance for convergence |
| `nstart` | Starting value dictionary |
| `normalized` | Whether to normalize results |

Like PageRank, HITS has three implementations:
1. `hits`: Default implementation using SciPy's sparse SVD
2. `_hits_numpy`: Using NumPy's eigenvalue computation
3. `_hits_python`: Pure Python implementation

Sources: [networkx/algorithms/link_analysis/hits_alg.py:8-9](), [networkx/algorithms/link_analysis/hits_alg.py:150-232]()

### Example

```python
# Calculate HITS scores on a directed graph
G = nx.path_graph(4)
hubs, authorities = nx.hits(G)
```

Sources: [networkx/algorithms/link_analysis/hits_alg.py:48-49]()

## Structural Holes Analysis

Structural holes analysis identifies nodes that bridge different parts of a network, providing them with strategic advantages in terms of information flow and control.

### Concept and Implementation

Based on Ronald Burt's theory, structural holes measure the extent to which a node's connections are non-redundant. Key metrics include constraint and effective size.

```mermaid
graph TD
    subgraph "Structural Holes Concepts"
        ES["Effective Size
        - Measures non-redundancy
        - Higher is more advantageous"]
        
        LC["Local Constraint
        - Measures investment in connections
        - Lower is more advantageous"]
        
        C["Constraint
        - Sum of local constraints
        - Measures overall redundancy"]
        
        RED["Redundancy
        - When contacts are connected
        - Reduces strategic advantage"]
    end
    
    ES -->|"inverse of"| RED
    LC -->|"contributes to"| C
    RED -->|"increases"| C
```

Sources: [networkx/algorithms/structuralholes.py:53-214](), [networkx/algorithms/structuralholes.py:218-374]()

### API and Functions

NetworkX provides three main functions for structural holes analysis:

| Function | Description |
|----------|-------------|
| `effective_size(G, nodes=None, weight=None)` | Computes the effective size of nodes' ego networks |
| `constraint(G, nodes=None, weight=None)` | Computes the constraint on nodes |
| `local_constraint(G, u, v, weight=None)` | Computes the local constraint on node u with respect to node v |

Sources: [networkx/algorithms/structuralholes.py:5-6](), [networkx/algorithms/structuralholes.py:53-214]()

### Example

```python
# Calculate constraint for all nodes in a graph
G = nx.DiGraph()
G.add_edges_from([(0, 1), (0, 2), (1, 0), (2, 1)])
constraint_values = nx.constraint(G)

# Calculate effective size
effective_sizes = nx.effective_size(G)
```

Sources: [networkx/algorithms/tests/test_structuralholes.py:23-29]()

## Reciprocity Analysis

Reciprocity measures the tendency of pairs of nodes to form mutual connections in directed graphs. It's useful for analyzing social networks, where mutual relationships may indicate stronger ties.

### Concept and Implementation

In a directed graph, reciprocity is the proportion of edges that are reciprocated (have a corresponding edge in the opposite direction).

```mermaid
graph LR
    subgraph "Reciprocity Calculation"
        A["Graph-Level Reciprocity
        |{(u,v) ∈ G|(v,u) ∈ G}| / |{(u,v) ∈ G}|"]
        
        B["Node-Level Reciprocity
        For each node, proportion of
        mutual connections"]
        
        C["Implementation
        - Count mutual edges
        - Divide by total edges"]
    end
```

Sources: [networkx/algorithms/reciprocity.py:14-42](), [networkx/algorithms/reciprocity.py:81-98]()

### API and Functions

NetworkX provides two main functions for reciprocity:

| Function | Description |
|----------|-------------|
| `reciprocity(G, nodes=None)` | Computes reciprocity for specified nodes or overall if nodes=None |
| `overall_reciprocity(G)` | Computes reciprocity for the whole graph |

Sources: [networkx/algorithms/reciprocity.py:8-9](), [networkx/algorithms/reciprocity.py:14-42]()

### Example

```python
# Calculate overall reciprocity of a directed graph
G = nx.DiGraph()
G.add_edges_from([(0, 1), (1, 2), (2, 0), (1, 0)])
r = nx.overall_reciprocity(G)

# Calculate node-specific reciprocity
node_r = nx.reciprocity(G, nodes=[0, 1])
```

Sources: [networkx/algorithms/reciprocity.py:14-42]()

## Implementation Details

### PageRank Implementation Flow

The default PageRank implementation in NetworkX is based on the SciPy sparse matrix operations. Here's how the algorithm flow works:

```mermaid
flowchart TD
    subgraph "PageRank Implementation Flow"
        START["pagerank() function call"]
        PREPROCESS["Preprocess graph
        - Handle directed/undirected
        - Initialize vectors"]
        MATRIX["Build transition matrix
        - Stochastic matrix
        - Google matrix"]
        ITERATE["Power Iteration
        - Update rank vector
        - Handle dangling nodes"]
        CONVERGE["Check Convergence
        - Compare with tolerance
        - Raise exception if max_iter reached"]
        RETURN["Return PageRank dictionary"]
    end
    
    START --> PREPROCESS
    PREPROCESS --> MATRIX
    MATRIX --> ITERATE
    ITERATE --> CONVERGE
    CONVERGE -->|"Not converged"| ITERATE
    CONVERGE -->|"Converged"| RETURN
```

Sources: [networkx/algorithms/link_analysis/pagerank_alg.py:109-111](), [networkx/algorithms/link_analysis/pagerank_alg.py:357-498]()

### HITS Implementation Flow

The default HITS implementation uses SciPy's sparse SVD computation:

```mermaid
flowchart TD
    subgraph "HITS Implementation Flow"
        START["hits() function call"]
        ADJ["Build adjacency matrix
        - Get node ordering
        - Create sparse matrix"]
        SVD["Perform SVD decomposition
        - sparse.linalg.svds for largest singular vector"]
        COMPUTE["Compute scores
        - Authority = singular vector
        - Hubs = A * Authority"]
        NORMALIZE["Normalize scores
        - Sum to 1 if normalized=True"]
        RETURN["Return (hubs, authorities) dictionaries"]
    end
    
    START --> ADJ
    ADJ --> SVD
    SVD --> COMPUTE
    COMPUTE --> NORMALIZE
    NORMALIZE --> RETURN
```

Sources: [networkx/algorithms/link_analysis/hits_alg.py:72-96]()

## Performance Considerations

The link analysis algorithms in NetworkX offer multiple implementations with different performance characteristics:

| Algorithm | Implementation | Performance Characteristics |
|-----------|---------------|----------------------------|
| PageRank | SciPy (`_pagerank_scipy`) | Best for large sparse graphs, uses efficient sparse matrix operations |
| PageRank | NumPy (`_pagerank_numpy`) | Good for small to medium graphs, uses eigenvalue decomposition |
| PageRank | Python (`_pagerank_python`) | Slowest but most readable, useful for understanding the algorithm |
| HITS | SciPy SVD (default) | Best performance using sparse SVD |
| HITS | NumPy (`_hits_numpy`) | Good for small to medium graphs, full eigenvalue decomposition |
| HITS | Python (`_hits_python`) | Slowest but most readable implementation |
| Structural Holes | SciPy (when available) | Fast matrix-based implementation for large graphs |
| Structural Holes | Python (fallback) | Used when SciPy isn't available or for specific nodes |

NetworkX automatically selects the most appropriate implementation based on available dependencies and the size/structure of the input graph.

Sources: [networkx/algorithms/link_analysis/pagerank_alg.py:109-111](), [networkx/algorithms/structuralholes.py:149-160](), [networkx/algorithms/link_analysis/hits_alg.py:73-96]()

---

# Page: Directed Acyclic Graphs

# Directed Acyclic Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/algorithms/dag.rst](doc/reference/algorithms/dag.rst)
- [doc/reference/exceptions.rst](doc/reference/exceptions.rst)
- [networkx/algorithms/dag.py](networkx/algorithms/dag.py)
- [networkx/algorithms/tests/test_dag.py](networkx/algorithms/tests/test_dag.py)
- [networkx/relabel.py](networkx/relabel.py)
- [networkx/tests/test_relabel.py](networkx/tests/test_relabel.py)

</details>



This page documents the algorithms and utilities in NetworkX for working with Directed Acyclic Graphs (DAGs). A directed acyclic graph is a directed graph with no directed cycles, making it suitable for representing hierarchical structures, dependencies, schedules, and other ordered relationships.

## Key Concepts

A Directed Acyclic Graph (DAG) has several important properties:

- It is a **directed graph** (edges have a direction)
- It contains **no cycles** (you cannot follow a path that returns to a starting node)
- It can model **partial orderings** of elements

Most algorithms in this module assume the graph is acyclic and will not explicitly verify this property unless necessary, so it is the user's responsibility to ensure acyclicity when required.

Sources: [networkx/algorithms/dag.py:1-5]()

## DAG Structure and Properties

### Verification Functions

NetworkX provides functions to verify if a graph is a DAG:

```python
# Test if a graph is a directed acyclic graph
is_directed_acyclic_graph(G)

# Test if a DAG contains cycles (internal utility)
has_cycle(G)
```

These functions work by attempting to perform a topological sort and checking if it fails, which would indicate a cycle.

Sources: [networkx/algorithms/dag.py:113-163]()

### Graph Traversal

For navigating DAGs, two key functions are provided:

```python
# Get all nodes reachable from a source
descendants(G, source)

# Get all nodes that can reach a source
ancestors(G, source)
```

These functions are useful for determining upstream and downstream relationships in DAGs.

Sources: [networkx/algorithms/dag.py:39-110]()

## DAG Visualization

Here's a visual representation of a simple DAG and the key traversal operations:

```mermaid
graph TD
    subgraph "DAG Example"
        A["A"] --> B["B"]
        A --> C["C"]
        B --> D["D"]
        C --> D
    end

    subgraph "Traversal Operations"
        A1["ancestors(G, D)"] --> B1["Returns {A, B, C}"]
        A2["descendants(G, A)"] --> B2["Returns {B, C, D}"]
    end
```

Sources: [networkx/algorithms/dag.py:39-110]()

## Topological Sorting

Topological sorting is a fundamental operation for DAGs that produces a linear ordering of nodes such that for every directed edge (u, v), node u comes before node v in the ordering.

### Topological Sort Variants

NetworkX provides several variants of topological sorting:

```mermaid
flowchart TD
    subgraph "Topological Sort Functions"
        TS["topological_sort(G)"] --> BASIC["Basic topological sort"]
        LTS["lexicographical_topological_sort(G, key=None)"] --> LEX["Sorted lexicographically"]
        ATS["all_topological_sorts(G)"] --> ALL["All valid orderings"]
        TG["topological_generations(G)"] --> GEN["Nodes grouped by generation"]
    end
```

Sources: [networkx/algorithms/dag.py:167-573]()

### Example of Topological Generations

```mermaid
graph TD
    subgraph "DAG"
        A["A"] --> B["B"]
        A --> C["C"]
        B --> D["D"]
        C --> D
        C --> E["E"]
    end

    subgraph "Generations"
        G0["Generation 0"] --- A0["A"]
        G1["Generation 1"] --- B0["B, C"]
        G2["Generation 2"] --- D0["D, E"]
    end
```

In each generation, nodes have all their ancestors in previous generations. This partitioning is useful for level-based processing of DAGs.

Sources: [networkx/algorithms/dag.py:167-241](), [networkx/algorithms/tests/test_dag.py:561-584]()

## Transitive Operations

NetworkX provides several algorithms for computing transitive relationships in DAGs:

### Transitive Closure

The transitive closure of a graph G is a graph G+ where there is an edge (u, v) if there is a path from u to v in G.

```mermaid
graph TD
    subgraph "Original DAG"
        A1["A"] --> B1["B"]
        B1 --> C1["C"]
    end

    subgraph "Transitive Closure"
        A2["A"] --> B2["B"]
        B2 --> C2["C"]
        A2 --> C2["C"]
    end
```

NetworkX provides two implementations:
- `transitive_closure(G, reflexive=False)` - Works for any graph
- `transitive_closure_dag(G, topo_order=None)` - Optimized for DAGs

Sources: [networkx/algorithms/dag.py:669-814]()

### Transitive Reduction

The transitive reduction of a graph G is a minimal graph G- with the same reachability as G.

```mermaid
graph TD
    subgraph "Original DAG"
        A1["A"] --> B1["B"]
        B1 --> C1["C"]
        A1 --> C1["C"]
    end

    subgraph "Transitive Reduction"
        A2["A"] --> B2["B"]
        B2 --> C2["C"]
    end
```

Sources: [networkx/algorithms/dag.py:817-887]()

## Antichains

An antichain is a subset of nodes in a DAG such that no node is reachable from any other node in the subset. NetworkX provides a function to generate all antichains in a DAG:

```python
antichains(G, topo_order=None)
```

This is useful in analyzing partially ordered sets.

Sources: [networkx/algorithms/dag.py:890-955]()

## Path Analysis

### Longest Path Algorithms

Finding the longest path in a general graph is NP-hard, but in a DAG it can be done efficiently:

```python
# Find the longest path in a DAG
dag_longest_path(G, weight="weight", default_weight=1)

# Find the length of the longest path
dag_longest_path_length(G, weight="weight", default_weight=1)
```

These functions support weighted edges and are useful for critical path analysis in project scheduling.

```mermaid
graph TD
    subgraph "Longest Path in DAG"
        A["A/0"] --> B["B/3"]
        A --> C["C/1"]
        B --> D["D/2"]
        C --> D
        
        style A fill:#f9f,stroke:#333,stroke-width:1px
        style B fill:#f9f,stroke:#333,stroke-width:1px
        style D fill:#f9f,stroke:#333,stroke-width:1px
    end
    
    LP["Longest Path: A → B → D"]
```

Sources: [networkx/algorithms/dag.py:957-1107](), [networkx/algorithms/tests/test_dag.py:17-135]()

## Periodicity Analysis

The `is_aperiodic` function determines if a directed graph is aperiodic, which means there is no integer k > 1 that divides the length of every cycle in the graph.

```python
is_aperiodic(G)
```

This is important for determining the convergence properties of certain algorithms on directed graphs.

Sources: [networkx/algorithms/dag.py:575-665]()

## Structural Analysis

### V-Structures and Colliders

V-structures (also called colliders) occur when two nodes point to a common child node but have no direct connection between them.

```mermaid
graph TD
    subgraph "V-Structure/Collider"
        A["A"] --> C["C"]
        B["B"] --> C
    end
```

NetworkX provides functions to identify these structures:

```python
v_structures(G)  # Preferred
colliders(G)     # More general
compute_v_structures(G)  # Deprecated
```

Sources: [networkx/algorithms/tests/test_dag.py:761-835]()

## Branching Operations

### DAG to Branching Conversion

The `dag_to_branching` function converts a DAG into a branching (a directed forest where each node has at most one parent):

```python
dag_to_branching(G)
```

This is useful for creating tree-like representations of DAGs where each distinct path from a root to a node in the original DAG becomes a unique path in the branching.

Sources: [networkx/algorithms/dag.py:1109-1161](), [networkx/algorithms/tests/test_dag.py:661-751]()

## Integration with Other NetworkX Components

DAG algorithms are designed to integrate with the broader NetworkX ecosystem. For instance:

- Topological sorting is used in `relabel_nodes` to handle overlapping label mappings
- DAG path finding forms the basis for many more complex network analysis tools
- DAG algorithms are optimized but fall back to general graph algorithms when appropriate

```mermaid
graph TD
    subgraph "NetworkX Architecture"
        DAG["DAG Algorithms"] --> CORE["Core Graph Classes"]
        DAG --> PATH["Path Algorithms"]
        DAG --> TRAV["Graph Traversal"]
        
        RELABEL["Relabel Functions"] --> DAG
        CENTRALITY["Centrality Measures"] --> PATH
    end
```

Sources: [networkx/relabel.py:130-142]()

## Implementation Details

Most DAG algorithms in NetworkX are implemented with efficiency in mind:

1. Topological sort uses a generation-based approach for stability
2. Transitive closure has specialized implementations for DAGs that are faster than the general case
3. Longest path algorithms use dynamic programming for optimal performance

The module uses `@nx._dispatchable` decorators to support the NetworkX dispatching system, enabling algorithm delegation to specialized backends when available.

Sources: [networkx/algorithms/dag.py:39-41](), [networkx/algorithms/dag.py:668-669]()

## Exception Handling

When DAG algorithms are applied to graphs that are not DAGs, they typically raise exceptions:

- `NetworkXUnfeasible` - Raised when a graph contains cycles but a DAG is required
- `NetworkXError` - Raised for general errors like using undirected graphs
- `HasACycle` - Specific exception for cycle detection

Sources: [networkx/algorithms/dag.py:113-123](), [networkx/algorithms/dag.py:451-452]()

## Common Use Cases

DAGs in NetworkX are commonly used for:

1. **Dependency resolution** - Package dependencies, build systems
2. **Workflow scheduling** - Task scheduling with prerequisites
3. **Causal inference** - Bayesian networks, causal graphs
4. **Version control** - Git commit history analysis

The rich set of algorithms allows for sophisticated analysis of these structures.

---

# Page: Spectral Graph Theory

# Spectral Graph Theory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/algorithms/bipartite/matrix.py](networkx/algorithms/bipartite/matrix.py)
- [networkx/linalg/bethehessianmatrix.py](networkx/linalg/bethehessianmatrix.py)
- [networkx/linalg/graphmatrix.py](networkx/linalg/graphmatrix.py)
- [networkx/linalg/laplacianmatrix.py](networkx/linalg/laplacianmatrix.py)
- [networkx/linalg/modularitymatrix.py](networkx/linalg/modularitymatrix.py)
- [networkx/linalg/spectrum.py](networkx/linalg/spectrum.py)
- [networkx/linalg/tests/test_attrmatrix.py](networkx/linalg/tests/test_attrmatrix.py)
- [networkx/linalg/tests/test_bethehessian.py](networkx/linalg/tests/test_bethehessian.py)
- [networkx/linalg/tests/test_graphmatrix.py](networkx/linalg/tests/test_graphmatrix.py)
- [networkx/linalg/tests/test_laplacian.py](networkx/linalg/tests/test_laplacian.py)
- [networkx/linalg/tests/test_modularity.py](networkx/linalg/tests/test_modularity.py)
- [networkx/linalg/tests/test_spectrum.py](networkx/linalg/tests/test_spectrum.py)

</details>



This page documents NetworkX's spectral graph theory functionality, which provides tools for analyzing graphs through matrix representations and their eigenvalues/eigenvectors. Spectral methods are powerful techniques for understanding graph structure, community detection, partitioning, and dimensionality reduction.

For related matrix conversion functions, see [Matrix Conversions](#5.2).

## Overview

Spectral graph theory studies the properties of graphs through the eigenvalues and eigenvectors of various matrix representations. NetworkX's implementation includes:

- Multiple matrix representations of graphs (Laplacian, adjacency, etc.)
- Spectral functions for computing eigenvalues
- Specialized matrices for community detection and graph analysis

```mermaid
graph TD
    subgraph "Matrix Representations"
        adjMatrix["adjacency_matrix()"]
        incMatrix["incidence_matrix()"] 
        lapMatrix["laplacian_matrix()"]
        normLapMatrix["normalized_laplacian_matrix()"]
        dirLapMatrix["directed_laplacian_matrix()"]
        modMatrix["modularity_matrix()"]
        betheMatrix["bethe_hessian_matrix()"]
    end

    subgraph "Spectral Functions"
        adjSpec["adjacency_spectrum()"]
        lapSpec["laplacian_spectrum()"]
        normSpec["normalized_laplacian_spectrum()"]
        modSpec["modularity_spectrum()"]
        betheSpec["bethe_hessian_spectrum()"]
    end

    adjMatrix --> adjSpec
    lapMatrix --> lapSpec
    normLapMatrix --> normSpec
    modMatrix --> modSpec
    betheMatrix --> betheSpec

    subgraph "Applications"
        Clustering["Clustering"]
        Partitioning["Graph Partitioning"]
        Community["Community Detection"]
        Embedding["Dimensionality Reduction"]
    end

    adjSpec --> Embedding
    lapSpec --> Partitioning
    normSpec --> Clustering
    modSpec --> Community
    betheSpec --> Community
```

Sources: [networkx/linalg/laplacianmatrix.py:1-521](), [networkx/linalg/spectrum.py:1-187](), [networkx/linalg/graphmatrix.py:1-169](), [networkx/linalg/modularitymatrix.py:1-167](), [networkx/linalg/bethehessianmatrix.py:1-80]()

## Mathematical Framework

Spectral graph theory in NetworkX is built around these key matrix representations and their mathematical relationships:

```mermaid
graph TD
    G["Graph G = (V, E)"]
    A["Adjacency Matrix (A)"]
    D["Degree Matrix (D)"]
    L["Laplacian Matrix (L = D - A)"]
    NL["Normalized Laplacian (Normalized L)"]
    M["Modularity Matrix (B = A - expected A)"]
    BH["Bethe Hessian Matrix (H(r))"]

    G --> A
    G --> D
    A --> L
    D --> L
    L --> NL
    D --> NL
    A --> M
    A --> BH
    D --> BH
```

Sources: [networkx/linalg/laplacianmatrix.py:23-130](), [networkx/linalg/graphmatrix.py:109-169](), [networkx/linalg/modularitymatrix.py:12-76](), [networkx/linalg/bethehessianmatrix.py:12-79]()

## Laplacian Matrices

The Laplacian matrix is one of the most important matrix representations in spectral graph theory. NetworkX provides several variants:

### Standard Laplacian Matrix

The Laplacian matrix `L` is defined as `L = D - A`, where `D` is the diagonal degree matrix and `A` is the adjacency matrix.

```python
# Example usage
>>> G = nx.Graph([(1, 2), (2, 3), (4, 5)])
>>> print(nx.laplacian_matrix(G).toarray())
[[ 1 -1  0  0  0]
 [-1  2 -1  0  0]
 [ 0 -1  1  0  0]
 [ 0  0  0  1 -1]
 [ 0  0  0 -1  1]]
```

For a graph with multiple connected components, the Laplacian has a block diagonal structure.

Sources: [networkx/linalg/laplacianmatrix.py:23-130]()

### Normalized Laplacian Matrix

The normalized Laplacian `L_norm` is defined as:

```
L_norm = D^(-1/2) * L * D^(-1/2)
```

It's particularly useful for comparing graphs of different sizes and for spectral clustering.

```python
# Example usage
>>> G = nx.Graph([(1, 2), (2, 4), (4, 3), (3, 4)])
>>> print(nx.normalized_laplacian_matrix(G).toarray())
[[ 1.         -0.70710678  0.          0.        ]
 [-0.70710678  1.          0.         -0.5       ]
 [ 0.          0.          1.         -0.70710678]
 [ 0.         -0.5        -0.70710678  1.        ]]
```

Sources: [networkx/linalg/laplacianmatrix.py:133-246]()

### Directed Laplacian Matrices

NetworkX provides two specialized Laplacian matrices for directed graphs:

1. **Directed Laplacian Matrix**: Based on a random walk transition matrix
2. **Directed Combinatorial Laplacian Matrix**: A different normalization of the directed Laplacian

These are particularly useful for analyzing directed networks like web graphs or citation networks.

```python
# Example usage for directed graphs
>>> G = nx.DiGraph([(1, 2), (2, 3), (3, 1)])  # Directed cycle
>>> L = nx.directed_laplacian_matrix(G)
```

Sources: [networkx/linalg/laplacianmatrix.py:253-440](), [networkx/linalg/laplacianmatrix.py:356-440]()

## Computing Spectra

NetworkX provides functions to compute eigenvalues (spectrum) of various matrices:

| Function | Purpose | Returns |
|----------|---------|---------|
| `laplacian_spectrum()` | Eigenvalues of Laplacian | NumPy array |
| `normalized_laplacian_spectrum()` | Eigenvalues of normalized Laplacian | NumPy array |
| `adjacency_spectrum()` | Eigenvalues of adjacency matrix | NumPy array |
| `modularity_spectrum()` | Eigenvalues of modularity matrix | NumPy array |
| `bethe_hessian_spectrum()` | Eigenvalues of Bethe Hessian matrix | NumPy array |

Example:
```python
>>> G = nx.path_graph(4)
>>> eigenvalues = nx.laplacian_spectrum(G)
>>> print(eigenvalues)  # Sorted eigenvalues
[0. 0.5857864  2. 3.4142136]
```

The multiplicity of the eigenvalue 0 in the Laplacian spectrum corresponds to the number of connected components in the graph.

Sources: [networkx/linalg/spectrum.py:1-187](), [networkx/linalg/spectrum.py:17-57](), [networkx/linalg/spectrum.py:61-91]()

## Other Matrix Representations

### Adjacency Matrix

Represents the connections between nodes:
- `A[i,j] = 1` if there's an edge from node i to node j
- `A[i,j] = 0` otherwise
- For weighted graphs, the weight value is used instead of 1

```python
>>> G = nx.path_graph(4)
>>> A = nx.adjacency_matrix(G)
>>> print(A.toarray())
[[0 1 0 0]
 [1 0 1 0]
 [0 1 0 1]
 [0 0 1 0]]
```

Sources: [networkx/linalg/graphmatrix.py:108-169]()

### Incidence Matrix

Represents the relationship between nodes and edges:
- For unoriented incidence matrix, `I[i,j] = 1` if node i is incident to edge j
- For oriented incidence matrix, `I[i,j] = -1` if node i is the tail of edge j, and `I[i,j] = 1` if node i is the head

```python
>>> G = nx.path_graph(4)
>>> I = nx.incidence_matrix(G, oriented=True)
>>> print(I.toarray())
[[-1  0  0]
 [ 1 -1  0]
 [ 0  1 -1]
 [ 0  0  1]]
```

Sources: [networkx/linalg/graphmatrix.py:10-106]()

### Modularity Matrix

Used in community detection, the modularity matrix `B` is defined as:

```
B = A - expected_A
```

where `expected_A` is the expected adjacency matrix under a null model (typically the configuration model).

```python
>>> G = nx.karate_club_graph()
>>> B = nx.modularity_matrix(G)
```

NetworkX provides both `modularity_matrix()` for undirected graphs and `directed_modularity_matrix()` for directed graphs.

Sources: [networkx/linalg/modularitymatrix.py:1-167]()

### Bethe Hessian Matrix

A generalization of the Laplacian, defined as:

```
H(r) = (r^2 - 1)I - rA + D
```

where `r` is a regularization parameter, `I` is the identity matrix, `A` is the adjacency matrix, and `D` is the degree matrix.

```python
>>> G = nx.karate_club_graph()
>>> H = nx.bethe_hessian_matrix(G)
```

The Bethe Hessian matrix is particularly useful for community detection in sparse networks.

Sources: [networkx/linalg/bethehessianmatrix.py:1-80]()

## Implementation Details

```mermaid
flowchart TD
    subgraph "Input"
        G["NetworkX Graph"]
        nodelist["Optional nodelist"]
        weight["Optional weight attribute"]
    end

    subgraph "Matrix Generation"
        to_scipy["to_scipy_sparse_array()"]
        matrix_calc["Matrix Calculations"]
    end

    subgraph "Spectral Functions"
        eigen["scipy.linalg.eigvalsh/eigvals"]
    end

    subgraph "Output"
        matrix["SciPy sparse matrix"]
        spectrum["NumPy array of eigenvalues"]
    end

    G --> to_scipy
    nodelist --> to_scipy
    weight --> to_scipy
    
    to_scipy --> matrix_calc
    matrix_calc --> matrix
    
    matrix --> eigen
    eigen --> spectrum
```

Key implementation notes:

1. All matrix functions return SciPy sparse arrays for memory efficiency
2. Spectral functions use SciPy's eigenvalue solvers
3. The `nodelist` parameter allows controlling the order of nodes in the matrix
4. The `weight` parameter specifies which edge attribute to use as weight

Sources: [networkx/linalg/laplacianmatrix.py:121-130](), [networkx/linalg/spectrum.py:45-57]()

## Application Examples

### Graph Partitioning with Fiedler Vector

The second smallest eigenvalue of the Laplacian and its associated eigenvector (called the Fiedler vector) can be used for graph partitioning:

```python
import numpy as np
import scipy as sp

# Create a graph with two clear communities
G = nx.barbell_graph(10, 1)

# Get the Laplacian matrix
L = nx.laplacian_matrix(G).todense()

# Compute eigenvalues and eigenvectors
eigenvalues, eigenvectors = sp.linalg.eigh(L)

# The Fiedler vector is the eigenvector corresponding to
# the second smallest eigenvalue
fiedler_index = np.argsort(eigenvalues)[1]
fiedler_vector = eigenvectors[:, fiedler_index]

# Partition the graph based on the sign of the Fiedler vector
partition1 = [i for i, x in enumerate(fiedler_vector) if x > 0]
partition2 = [i for i, x in enumerate(fiedler_vector) if x <= 0]
```

### Community Detection with Modularity Matrix

The modularity matrix can be used for community detection:

```python
import numpy as np
import scipy as sp

G = nx.karate_club_graph()
B = nx.modularity_matrix(G)

# Get the leading eigenvector
eigenvalues, eigenvectors = sp.linalg.eigh(B)
leading_index = np.argsort(eigenvalues)[-1]
leading_eigenvector = eigenvectors[:, leading_index]

# Communities based on the sign of the eigenvector
community1 = [i for i, x in enumerate(leading_eigenvector) if x > 0]
community2 = [i for i, x in enumerate(leading_eigenvector) if x <= 0]
```

Sources: [networkx/linalg/modularitymatrix.py:12-76](), [networkx/linalg/spectrum.py:126-154]()

## Performance Considerations

1. For large graphs, working with sparse matrices is essential
2. Computing full eigendecompositions is expensive - use specialized algorithms when only a few eigenvalues are needed
3. The functions in NetworkX are designed to work with SciPy's sparse matrix and eigenvalue solvers
4. For very large graphs, consider using specialized libraries like ARPACK (through SciPy) for computing only the needed eigenvalues

Sources: [networkx/linalg/laplacianmatrix.py:121-130](), [networkx/linalg/spectrum.py:45-57]()

## Reference Guide

| Function | Purpose | Returns | File |
|----------|---------|---------|------|
| `laplacian_matrix()` | Computes the graph Laplacian L = D - A | SciPy sparse array | [laplacianmatrix.py]() |
| `normalized_laplacian_matrix()` | Computes normalized Laplacian | SciPy sparse array | [laplacianmatrix.py]() |
| `directed_laplacian_matrix()` | Laplacian for directed graphs | NumPy array | [laplacianmatrix.py]() |
| `directed_combinatorial_laplacian_matrix()` | Alternative directed Laplacian | NumPy array | [laplacianmatrix.py]() |
| `adjacency_matrix()` | Computes adjacency matrix | SciPy sparse array | [graphmatrix.py]() |
| `incidence_matrix()` | Computes incidence matrix | SciPy sparse array | [graphmatrix.py]() |
| `modularity_matrix()` | Computes modularity matrix | NumPy array | [modularitymatrix.py]() |
| `directed_modularity_matrix()` | Modularity for directed graphs | NumPy array | [modularitymatrix.py]() |
| `bethe_hessian_matrix()` | Computes Bethe Hessian matrix | SciPy sparse array | [bethehessianmatrix.py]() |
| `laplacian_spectrum()` | Eigenvalues of Laplacian | NumPy array | [spectrum.py]() |
| `normalized_laplacian_spectrum()` | Eigenvalues of normalized Laplacian | NumPy array | [spectrum.py]() |
| `adjacency_spectrum()` | Eigenvalues of adjacency matrix | NumPy array | [spectrum.py]() |
| `modularity_spectrum()` | Eigenvalues of modularity matrix | NumPy array | [spectrum.py]() |
| `bethe_hessian_spectrum()` | Eigenvalues of Bethe Hessian | NumPy array | [spectrum.py]() |

Sources: [networkx/linalg/laplacianmatrix.py:14-19](), [networkx/linalg/graphmatrix.py:7](), [networkx/linalg/modularitymatrix.py:6](), [networkx/linalg/bethehessianmatrix.py:6](), [networkx/linalg/spectrum.py:7-13]()

---

# Page: Cycle Detection and Edge Swapping

# Cycle Detection and Edge Swapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/algorithms/cycles.rst](doc/reference/algorithms/cycles.rst)
- [doc/reference/algorithms/swap.rst](doc/reference/algorithms/swap.rst)
- [examples/algorithms/plot_lca.py](examples/algorithms/plot_lca.py)
- [networkx/algorithms/cycles.py](networkx/algorithms/cycles.py)
- [networkx/algorithms/swap.py](networkx/algorithms/swap.py)
- [networkx/algorithms/tests/test_cycles.py](networkx/algorithms/tests/test_cycles.py)
- [networkx/algorithms/tests/test_swap.py](networkx/algorithms/tests/test_swap.py)

</details>



This wiki page documents NetworkX's algorithms for detecting cycles in graphs and for swapping edges while preserving graph properties. These functions are essential tools for graph analysis, random graph generation, and graph manipulation. For information about related algorithms such as finding minimum cycle bases, see [Algorithms](#3).

## Cycle Detection

Cycle detection algorithms identify closed paths in graphs where no node appears twice (except for the start/end node). NetworkX provides several algorithms with different behaviors depending on the graph type (directed/undirected) and specific cycle properties needed.

### Types of Cycles

```mermaid
flowchart TD
    Cycles["Graph Cycles"] --> SimpleC["Simple Cycles"]
    Cycles --> ChordlessC["Chordless Cycles"]
    Cycles --> CycleB["Cycle Basis"]
    
    SimpleC --> DirSimple["Directed Simple Cycles"]
    SimpleC --> UndirSimple["Undirected Simple Cycles"]
    
    ChordlessC --> DirChordless["Directed Chordless Cycles"]
    ChordlessC --> UndirChordless["Undirected Chordless Cycles"]
    
    subgraph Definitions
        SimpleDef["Simple Cycle: Closed path where no\nnode appears twice (except start/end)"]
        ChordlessDef["Chordless Cycle: Simple cycle\nwith no shortcuts (chords)"]
        BasisDef["Cycle Basis: Minimal set of cycles that\ncan generate all cycles through XOR"]
    end
    
    SimpleC --- SimpleDef
    ChordlessC --- ChordlessDef
    CycleB --- BasisDef
```

Sources: [networkx/algorithms/cycles.py:1-23](), [networkx/algorithms/cycles.py:107-195](), [networkx/algorithms/cycles.py:477-566]()

### Main Cycle Detection Functions

NetworkX provides several functions for finding cycles:

1. **`cycle_basis`**: Returns a list of cycles that form a basis for cycles of an undirected graph
2. **`simple_cycles`**: Finds all simple cycles of a graph (works with both directed and undirected graphs)
3. **`chordless_cycles`**: Finds simple cycles without chords (shortcuts)
4. **`find_cycle`**: Returns a single cycle found via depth-first traversal
5. **`recursive_simple_cycles`**: A recursive version of `simple_cycles` (primarily for educational purposes)

```mermaid
graph TD
    subgraph "Function Selection Guide"
        Start["Need to find cycles?"]
        DirectedQ["Is the graph directed?"]
        AllCyclesQ["Need all cycles?"]
        ChordlessQ["Need chordless cycles?"]
        BasisQ["Need cycle basis?"]
        SingleQ["Need just one cycle?"]
        
        Start --> DirectedQ
        DirectedQ -->|"Yes"| AllCyclesQ
        DirectedQ -->|"No"| BasisQ
        
        AllCyclesQ -->|"Yes"| ChordlessQ
        AllCyclesQ -->|"No"| SingleQ
        
        ChordlessQ -->|"Yes"| ChordlessCycles["Use chordless_cycles()"]
        ChordlessQ -->|"No"| SimpleCycles["Use simple_cycles()"]
        
        BasisQ -->|"Yes"| CycleBasis["Use cycle_basis()"]
        BasisQ -->|"No"| SingleQ
        
        SingleQ -->|"Yes"| FindCycle["Use find_cycle()"]
        SingleQ -->|"No"| AllCyclesAgain["Need all cycles?"]
        
        AllCyclesAgain -->|"Yes"| ChordlessQ
    end
```

Sources: [networkx/algorithms/cycles.py:14-22](), [networkx/algorithms/cycles.py:25-102](), [networkx/algorithms/cycles.py:105-238](), [networkx/algorithms/cycles.py:477-767](), [networkx/algorithms/cycles.py:769-881]()

### Algorithm Details

#### cycle_basis

`cycle_basis` finds a basis for cycles in an undirected graph - a minimal collection of cycles such that any cycle can be written as a sum (XOR of the edges) of cycles in the basis. It uses Paton's algorithm.

Constraints:
- Works only on undirected graphs
- Not implemented for multigraphs

```python
# Example usage
G = nx.Graph()
nx.add_cycle(G, [0, 1, 2, 3])
nx.add_cycle(G, [0, 3, 4, 5])
cycles = nx.cycle_basis(G, 0)
# Result: [[3, 4, 5, 0], [1, 2, 3, 0]]
```

Sources: [networkx/algorithms/cycles.py:25-102]()

#### simple_cycles

`simple_cycles` finds all simple cycles (elementary circuits) in a graph. In directed graphs, two simple cycles are distinct if they're not cyclic permutations of each other. The implementation uses Johnson's algorithm for unbounded cycle detection and Gupta and Suzumura's algorithm for bounded cycle detection.

Supports:
- Both directed and undirected graphs
- Multigraphs
- Optional length bound to limit cycle size

```python
# Example usage
G = nx.DiGraph([(0, 1), (1, 2), (2, 0)])
cycles = list(nx.simple_cycles(G))
# Result: [[0, 1, 2]]

# With length bound
cycles = list(nx.simple_cycles(G, length_bound=2))
# Result: []  (No cycles of length ≤ 2)
```

Sources: [networkx/algorithms/cycles.py:105-238](), [networkx/algorithms/cycles.py:240-475]()

#### chordless_cycles

`chordless_cycles` finds simple cycles with no chords (no edges between non-consecutive nodes in the cycle). The algorithm is based on Dias et al.'s approach, modified for NetworkX.

```python
# Example usage
G = nx.Graph()
nx.add_path(G, [0, 1, 2, 3])
G.add_edge(0, 2)  # Adding a chord
G.add_edge(0, 3)  # Completing a cycle
chordless = list(nx.chordless_cycles(G))
# Result: [[0, 3]]  (only [0,3] is chordless)
```

Sources: [networkx/algorithms/cycles.py:477-766]()

#### find_cycle

`find_cycle` returns a single cycle found via depth-first traversal, useful when you only need to check if a cycle exists.

```python
# Example usage
G = nx.DiGraph([(0, 1), (1, 2), (2, 0)])
cycle = list(nx.find_cycle(G))
# Result: [(0, 1), (1, 2), (2, 0)]

# With orientation parameter
cycle = list(nx.find_cycle(G, orientation="original"))
# Result: [(0, 1, 'forward'), (1, 2, 'forward'), (2, 0, 'forward')]
```

Sources: [networkx/algorithms/cycles.py:880-1037]()

## Edge Swapping

Edge swapping algorithms modify a graph by replacing some edges with others while preserving properties like node degrees. These algorithms are useful for generating random graphs with specific properties or randomizing existing graphs.

### Types of Edge Swaps

```mermaid
flowchart TD
    EdgeSwap["Edge Swapping Algorithms"]
    EdgeSwap --> DirectedSwap["Directed Edge Swap\n3-edge swap"]
    EdgeSwap --> UndirectedSwap["Undirected Edge Swap\n2-edge swap"]
    UndirectedSwap --> DoubleEdge["double_edge_swap()\nPreserves degree sequence"]
    UndirectedSwap --> ConnectedDouble["connected_double_edge_swap()\nPreserves connectivity"]
    DirectedSwap --> DirectedEdge["directed_edge_swap()\nPreserves in/out-degree sequence"]
    
    subgraph "Swap Patterns"
        Dir3Swap["Directed 3-edge swap:
        a -> b -> c -> d becomes
        a -> c -> b -> d"]
        
        Undir2Swap["Undirected 2-edge swap:
        u--v and x--y become
        u--x and v--y"]
    end
    
    DirectedEdge --- Dir3Swap
    DoubleEdge --- Undir2Swap
    ConnectedDouble --- Undir2Swap
```

Sources: [networkx/algorithms/swap.py:1-13](), [networkx/algorithms/swap.py:134-229](), [networkx/algorithms/swap.py:11-131](), [networkx/algorithms/swap.py:232-406]()

### Directed Edge Swap

`directed_edge_swap` swaps three edges in a directed graph while preserving the in-degree and out-degree of each node. The swap pattern changes `a -> b -> c -> d` into `a -> c -> b -> d`. This approach allows all possible states with the same degree distribution to be reached.

```python
# Example usage
G = nx.DiGraph([(0, 1), (1, 2), (2, 3), (3, 4)])
nx.directed_edge_swap(G, nswap=1, max_tries=100, seed=42)
# Graph will have the same in/out-degree sequence but different edge structure
```

The algorithm:
1. Randomly chooses a starting node biased by degree
2. Selects a 3-edge path from that node
3. Performs the swap if it doesn't create parallel edges
4. Repeats until the desired number of swaps is achieved

Sources: [networkx/algorithms/swap.py:11-131]()

### Undirected Edge Swap

#### double_edge_swap

`double_edge_swap` swaps two edges in an undirected graph while preserving the degree of each node. The swap pattern changes edges `u-v` and `x-y` into `u-x` and `v-y`.

```python
# Example usage
G = nx.barabasi_albert_graph(100, 2)  # Generate a scale-free graph
original_degrees = sorted(d for n, d in G.degree())
nx.double_edge_swap(G, nswap=10, max_tries=100, seed=42)
new_degrees = sorted(d for n, d in G.degree())
# original_degrees == new_degrees (degree sequence preserved)
```

Sources: [networkx/algorithms/swap.py:134-229]()

#### connected_double_edge_swap

`connected_double_edge_swap` performs the same edge swap as `double_edge_swap` but ensures the graph remains connected. It uses an adaptive window approach to check connectivity efficiently.

```python
# Example usage
G = nx.connected_watts_strogatz_graph(100, 4, 0.1)
nx.connected_double_edge_swap(G, nswap=10, seed=42)
# Graph remains connected and degree sequence is preserved
```

The window mechanism:
- The "window" is the number of swaps to perform before checking if the graph remains connected
- Small window: Check connectivity after each swap
- Large window: Perform multiple swaps then check connectivity
- Window size adapts based on success/failure of swaps

Sources: [networkx/algorithms/swap.py:232-406]()

## Implementation Details

### Cycle Detection Performance Considerations

```mermaid
graph TD
    subgraph "Cycle Detection Performance"
        SimplePerf["simple_cycles:\nO((n+e)(c+1)) for unbounded\nO((c+n)(k-1)d^k) for bounded"]
        ChordlessPerf["chordless_cycles:\nO((n+e)(c+1)) for unbounded"]
        CycleBasePerf["cycle_basis:\nO(n+e) - linear in graph size"]
        
        Performance["Performance Improvements"]
        Performance -->|"1"| Preprocessing["Preprocessing Steps"]
        Performance -->|"2"| Algorithm["Algorithm Selection"]
        Performance -->|"3"| Bounds["Length Bounds"]
        
        Preprocessing --> SCC["Decompose into Strongly\nConnected Components"]
        Preprocessing --> BCC["Decompose into Biconnected\nComponents"]
        Preprocessing --> Remove["Remove self-loops and\nparallel edges first"]
        
        Algorithm --> Johnson["Johnson's Algorithm for\nunbounded cycles"]
        Algorithm --> Gupta["Gupta-Suzumura for\nbounded cycles"]
        Algorithm --> Dias["Dias et al. for\nchordless cycles"]
        
        Bounds --> Limit["Use length_bound parameter\nto find only short cycles"]
    end
    
    n["n = nodes"]
    e["e = edges"]
    c["c = cycles"]
    k["k = length bound"]
    d["d = average degree"]
```

Sources: [networkx/algorithms/cycles.py:166-174](), [networkx/algorithms/cycles.py:181-189](), [networkx/algorithms/cycles.py:548-551]()

### Edge Swap Considerations

Edge swapping maintains specific graph properties but has some limitations:

1. **Connectivity**: Only `connected_double_edge_swap` guarantees connectivity
2. **Parallelism**: Swaps are rejected if they would create parallel edges
3. **Self-loops**: Existing self-loops are preserved but no new ones are created
4. **Undo Previous**: Later swaps may undo previous swaps

```mermaid
flowchart TD
    subgraph "Edge Swapping Process"
        Select["Select edges based on\ndegree distribution"]
        Check["Check compatibility\nfor swapping"]
        Perform["Perform swap"]
        Verify["Verify graph properties\n(connectivity if needed)"]
        Undo["Undo swap if needed"]
        
        Select --> Check
        Check -->|"Compatible"| Perform
        Check -->|"Incompatible"| Select
        Perform --> Verify
        Verify -->|"Properties violated"| Undo
        Verify -->|"Properties maintained"| Continue
        Undo --> Select
        Continue --> Select
    end
```

Sources: [networkx/algorithms/swap.py:54-59](), [networkx/algorithms/swap.py:180-182](), [networkx/algorithms/swap.py:292-294]()

## Applications

### Common Use Cases

| Algorithm | Primary Use Cases |
|-----------|-----------------|
| `cycle_basis` | Finding fundamental cycles in electrical circuits, structural analysis |
| `simple_cycles` | Network analysis, deadlock detection, checking graph properties |
| `chordless_cycles` | Analyzing graph structure, finding minimal cycles |
| `find_cycle` | Quick cycle detection, checking if a graph is acyclic |
| `directed_edge_swap` | Generating random directed graphs with fixed degree sequence |
| `double_edge_swap` | Generating random undirected graphs with fixed degree sequence |
| `connected_double_edge_swap` | Generating connected random graphs with fixed degree sequence |

Sources: [networkx/algorithms/cycles.py:29-47](), [networkx/algorithms/cycles.py:107-133](), [networkx/algorithms/swap.py:15-22](), [networkx/algorithms/swap.py:137-145](), [networkx/algorithms/swap.py:235-243]()

### Example Workflow: Random Graph Generation

A common workflow is to generate a specific graph structure and then randomize it while preserving degrees:

```python
# Create a scale-free graph
G = nx.barabasi_albert_graph(100, 2)

# Check for cycles
has_cycles = len(list(nx.simple_cycles(G, length_bound=10))) > 0

# Randomize while preserving degrees
G_random = nx.double_edge_swap(G, nswap=100, max_tries=1000)

# Verify degree sequence is preserved
assert sorted(d for _, d in G.degree()) == sorted(d for _, d in G_random.degree())
```

Another workflow is detecting and analyzing cycles in networks:

```python
# Create a directed graph
G = nx.DiGraph([(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 2)])

# Find all simple cycles
cycles = list(nx.simple_cycles(G))

# Find chordless cycles
chordless = list(nx.chordless_cycles(G))

# Analyze cycle lengths
cycle_lengths = [len(c) for c in cycles]
```

Sources: [networkx/algorithms/cycles.py:150-162](), [networkx/algorithms/tests/test_swap.py:50-61](), [networkx/algorithms/tests/test_cycles.py:90-97]()

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/drawing.rst](doc/reference/drawing.rst)
- [examples/drawing/plot_multipartite_graph.py](examples/drawing/plot_multipartite_graph.py)
- [networkx/drawing/__init__.py](networkx/drawing/__init__.py)
- [networkx/drawing/layout.py](networkx/drawing/layout.py)
- [networkx/drawing/nx_agraph.py](networkx/drawing/nx_agraph.py)
- [networkx/drawing/nx_pydot.py](networkx/drawing/nx_pydot.py)
- [networkx/drawing/nx_pylab.py](networkx/drawing/nx_pylab.py)
- [networkx/drawing/tests/test_agraph.py](networkx/drawing/tests/test_agraph.py)
- [networkx/drawing/tests/test_layout.py](networkx/drawing/tests/test_layout.py)
- [networkx/drawing/tests/test_pydot.py](networkx/drawing/tests/test_pydot.py)
- [networkx/drawing/tests/test_pylab.py](networkx/drawing/tests/test_pylab.py)

</details>



The NetworkX visualization system provides functionality for drawing graphs using various layout algorithms, styling options, and integration with external tools. The system supports visualization through Matplotlib integration, several built-in layout algorithms, and connections to specialized graph drawing software like Graphviz.

This page focuses on the visualization architecture and capabilities. For information about specific layout algorithms, see [Graph Classes](#2), and for details about data conversion and importing/exporting, see [Input/Output](#5).

## System Architecture

### Overall Visualization Workflow

```mermaid
flowchart LR
    G["NetworkX Graph Object"] --> Layout["Layout Algorithm"]
    Layout --> Positions["Node Positions Dictionary"]
    Positions --> DrawFunc["Drawing Functions"]
    DrawFunc --> Output["Visualization Output"]
    
    subgraph "Layout Options"
        Spring["spring_layout()"]
        Circular["circular_layout()"]
        Shell["shell_layout()"]
        Spectral["spectral_layout()"]
        KamadaKawai["kamada_kawai_layout()"]
        External["External Tools"]
    end
    
    Layout --- Spring
    Layout --- Circular
    Layout --- Shell
    Layout --- Spectral
    Layout --- KamadaKawai
    Layout --- External
```

Sources: [networkx/drawing/nx_pylab.py:45-120](). [networkx/drawing/layout.py:42-60](), [networkx/drawing/nx_agraph.py:225-256]()

### Drawing Components

```mermaid
flowchart TD
    Draw["draw()/draw_networkx()"] --> Nodes["draw_networkx_nodes()"]
    Draw --> Edges["draw_networkx_edges()"]
    Draw --> NodeLabels["draw_networkx_labels()"]
    Draw --> EdgeLabels["draw_networkx_edge_labels()"]
    
    Nodes --> NodeCollection["matplotlib.collections.PathCollection"]
    Edges --> EdgeViz["LineCollection or FancyArrowPatch list"]
    
    subgraph "Specialized Drawing Functions"
        DrawCircular["draw_circular()"]
        DrawSpring["draw_spring()"]
        DrawShell["draw_shell()"]
        DrawKamada["draw_kamada_kawai()"]
        DrawPlanar["draw_planar()"]
        DrawSpectral["draw_spectral()"]
        DrawBipartite["draw_bipartite()"]
    end
    
    Draw --- DrawCircular
    Draw --- DrawSpring
    Draw --- DrawShell
    Draw --- DrawKamada
    Draw --- DrawPlanar
    Draw --- DrawSpectral
    Draw --- DrawBipartite
```

Sources: [networkx/drawing/nx_pylab.py:26-42](), [networkx/drawing/nx_pylab.py:123-310](), [networkx/drawing/nx_pylab.py:312-479](), [networkx/drawing/nx_pylab.py:701-884]()

## Layout Algorithms

NetworkX provides several layout algorithms to position graph nodes for visualization. Each algorithm offers different aesthetic properties and is suitable for different types of graphs.

| Layout Algorithm | Function | Description | Best For |
|-----------------|----------|-------------|----------|
| Spring | `spring_layout()` | Force-directed layout using Fruchterman-Reingold algorithm | General-purpose, shows symmetry |
| Circular | `circular_layout()` | Positions nodes on a circle | Showing cyclic structures |
| Spectral | `spectral_layout()` | Uses the eigenvectors of the graph Laplacian | Revealing graph clusters |
| Shell | `shell_layout()` | Places nodes in concentric circles | Hierarchical or grouped data |
| Kamada-Kawai | `kamada_kawai_layout()` | Force-directed layout optimizing path distances | Preserving graph-theoretic distances |
| Planar | `planar_layout()` | Layout for planar graphs | Planar graphs without edge crossings |
| Bipartite | `bipartite_layout()` | Layout for bipartite graphs | Two-mode networks |
| Multipartite | `multipartite_layout()` | Layout for multipartite graphs | Multi-layered networks |
| Random | `random_layout()` | Random positioning | Testing or initial positions |

Sources: [networkx/drawing/layout.py:64-119](), [networkx/drawing/layout.py:122-199](), [networkx/drawing/layout.py:202-303](), [networkx/drawing/layout.py:430-629](), [networkx/drawing/layout.py:845-903]()

### Position Data Flow

```mermaid
flowchart LR
    G["NetworkX Graph"] -- "Call layout function" --> LayoutFunc["Layout Algorithm"]
    LayoutFunc -- "Compute positions" --> Pos["Position Dictionary {node: (x,y)}"]
    Pos -- "Input to" --> Draw["Drawing Function"]
    
    subgraph "Position Dictionary Format"
        Node1["node1"] --> Coords1["(x1, y1)"]
        Node2["node2"] --> Coords2["(x2, y2)"]
        Node3["node3"] --> Coords3["(x3, y3)"]
    end

    Pos ---- Position Dictionary Format
```

Sources: [networkx/drawing/layout.py:64-119](), [networkx/drawing/nx_pylab.py:45-120]()

## Drawing with Matplotlib

NetworkX uses Matplotlib as the primary backend for visualizing graphs. The main drawing functions are defined in `nx_pylab.py`.

### Primary Drawing Functions

| Function | Description | Key Parameters |
|----------|-------------|----------------|
| `draw()` | General purpose drawing function | `G`, `pos`, `ax`, various keyword args |
| `draw_networkx()` | More customizable drawing | `G`, `pos`, `arrows`, `with_labels`, styling options |
| `draw_networkx_nodes()` | Draw only nodes | `G`, `pos`, `nodelist`, `node_size`, `node_color`, etc. |
| `draw_networkx_edges()` | Draw only edges | `G`, `pos`, `edgelist`, `width`, `edge_color`, etc. |
| `draw_networkx_labels()` | Draw node labels | `G`, `pos`, `labels`, `font_size`, `font_color`, etc. |
| `draw_networkx_edge_labels()` | Draw edge labels | `G`, `pos`, `edge_labels`, styling options |

Sources: [networkx/drawing/nx_pylab.py:45-120](), [networkx/drawing/nx_pylab.py:123-310](), [networkx/drawing/nx_pylab.py:312-479](), [networkx/drawing/nx_pylab.py:701-884]()

### Drawing Process Flow

```mermaid
sequenceDiagram
    participant User
    participant draw as draw()
    participant draw_networkx as draw_networkx()
    participant Components as "Component Drawing Functions"
    participant matplotlib as "Matplotlib"
    
    User->>draw: G, pos, **kwargs
    Note over draw: Default styling applied
    draw->>draw_networkx: G, pos, **kwargs
    draw_networkx->>Components: Draw nodes, edges, labels
    Components->>matplotlib: Create visual elements
    matplotlib-->>User: Rendered graph
```

Sources: [networkx/drawing/nx_pylab.py:45-120](), [networkx/drawing/nx_pylab.py:123-310]()

## External Tool Integration

NetworkX integrates with specialized graph visualization software through two main interfaces:

### Graphviz Integration

```mermaid
flowchart TD
    NetworkX["NetworkX Graph"] --> PyGraphviz["PyGraphviz Interface\n(nx_agraph.py)"]
    NetworkX --> Pydot["Pydot Interface\n(nx_pydot.py)"]
    
    PyGraphviz --> toagraph["to_agraph()"]
    PyGraphviz --> fromagraph["from_agraph()"]
    PyGraphviz --> pygraphvizlayout["pygraphviz_layout()"]
    
    Pydot --> topydot["to_pydot()"]
    Pydot --> frompydot["from_pydot()"]
    Pydot --> pydotlayout["pydot_layout()"]
    
    subgraph "External Tools"
        Dot["dot"]
        Neato["neato"]
        Twopi["twopi"]
        Circo["circo"]
        Fdp["fdp"]
    end
    
    pygraphvizlayout --- External Tools
    pydotlayout --- External Tools
```

Sources: [networkx/drawing/nx_agraph.py:37-110](), [networkx/drawing/nx_agraph.py:225-316](), [networkx/drawing/nx_pydot.py:37-145](), [networkx/drawing/nx_pydot.py:248-359]()

### Graphviz Layout Functions

The Graphviz integration provides access to sophisticated layout algorithms through the following functions:

| Module | Function | Description |
|--------|----------|-------------|
| nx_agraph | `graphviz_layout()` | Layout using pygraphviz |
| nx_agraph | `pygraphviz_layout()` | Same as graphviz_layout (implementation) |
| nx_pydot | `graphviz_layout()` | Layout using pydot |
| nx_pydot | `pydot_layout()` | Same as graphviz_layout (implementation) |

These functions support several Graphviz layout programs:

- `dot`: Hierarchical layout
- `neato`: Spring-model layouts
- `twopi`: Radial layout
- `circo`: Circular layout
- `fdp`: Spring model layout (alternative)

Sources: [networkx/drawing/nx_agraph.py:225-316](), [networkx/drawing/nx_pydot.py:248-359]()

## Usage Examples

### Basic Graph Drawing

```python
import networkx as nx
import matplotlib.pyplot as plt

# Create a graph
G = nx.complete_graph(5)

# Draw with default settings
nx.draw(G)

# Draw with custom settings
nx.draw_networkx(
    G,
    pos=nx.circular_layout(G),
    node_color='skyblue',
    node_size=1000,
    width=2,
    with_labels=True,
    font_size=15
)

plt.axis('off')
plt.show()
```

### Component-wise Drawing

```python
import networkx as nx
import matplotlib.pyplot as plt

G = nx.cycle_graph(5)
pos = nx.spring_layout(G, seed=42)  # For reproducible layout

# Draw nodes with custom properties
nx.draw_networkx_nodes(G, pos, node_color='lightblue', node_size=500)

# Draw edges with custom properties
nx.draw_networkx_edges(G, pos, width=2, alpha=0.5, edge_color='gray')

# Draw labels with custom properties
nx.draw_networkx_labels(G, pos, font_size=14, font_family='sans-serif')

plt.axis('off')
plt.show()
```

### Using External Layout Tools

```python
import networkx as nx
import matplotlib.pyplot as plt

# Create a directed graph
G = nx.DiGraph()
G.add_edges_from([(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)])

# Use Graphviz for layout
try:
    pos = nx.nx_agraph.graphviz_layout(G, prog='dot')
except ImportError:
    # Fall back to NetworkX's layout if pygraphviz is not available
    pos = nx.spring_layout(G)

nx.draw(G, pos, with_labels=True, node_size=700, node_color='lightgreen',
        arrows=True, arrowsize=20, width=2)

plt.show()
```

Sources: [networkx/drawing/nx_pylab.py:45-120](), [networkx/drawing/nx_pylab.py:123-310](), [networkx/drawing/nx_agraph.py:225-316](), [networkx/drawing/nx_pydot.py:248-359]()

## Practical Considerations and Limitations

- **Performance**: Drawing large graphs (>1000 nodes) can be slow, especially with force-directed layouts
- **Edge Rendering**: Directed edges use `FancyArrowPatch` objects while undirected edges use `LineCollection` objects for better performance
- **Customization**: Many drawing parameters can be node or edge-specific by passing lists or dictionaries
- **Layout Seed**: For reproducible layouts, use the `seed` parameter in layout functions
- **Dependencies**: 
  - Matplotlib is required for all drawing functions
  - PyGraphviz or pydot is required for Graphviz integration
  - SciPy is required for some layout algorithms like kamada_kawai_layout

Sources: [networkx/drawing/nx_pylab.py:482-699](), [networkx/drawing/nx_pylab.py:877-961](), [doc/reference/drawing.rst:7-23]()

## Integration with NetworkX Architecture

```mermaid
flowchart TD
    Graph["Graph Classes\n(Graph, DiGraph, MultiGraph, MultiDiGraph)"] --> Drawing["Drawing System\n(nx_pylab.py)"]
    Layout["Layout Algorithms\n(layout.py)"] --> Drawing
    External["External Tool Integration\n(nx_agraph.py, nx_pydot.py)"] --> Drawing
    
    Drawing --> DrawFunc["Drawing Functions\ndraw(), draw_networkx()"]
    DrawFunc --> Components["Component Functions\ndraw_networkx_nodes(),\ndraw_networkx_edges(),\ndraw_networkx_labels()"]
    
    Layout --> BasicLayout["Basic Layouts\nspring_layout(),\ncircular_layout()"]
    Layout --> SpecialLayout["Specialized Layouts\nbipartite_layout(),\nspectral_layout()"]
    
    External --> AGraph["PyGraphviz\nto_agraph(),\nfrom_agraph()"]
    External --> Pydot["Pydot\nto_pydot(),\nfrom_pydot()"]
```

Sources: [networkx/drawing/__init__.py:1-8](), [networkx/drawing/nx_pylab.py:26-42](), [networkx/drawing/layout.py:22-39]()

## Conclusion

NetworkX's visualization system provides a flexible framework for graph drawing with support for various layout algorithms and styling options. While it is primarily built around Matplotlib, the integration with external tools like Graphviz expands its capabilities for more specialized visualization needs.

For intensive visualization work, consider using specialized graph visualization tools by exporting NetworkX graphs to appropriate formats (see [Input/Output](#5)).

---

# Page: Matplotlib Drawing

# Matplotlib Drawing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/drawing.rst](doc/reference/drawing.rst)
- [examples/drawing/plot_multipartite_graph.py](examples/drawing/plot_multipartite_graph.py)
- [networkx/drawing/__init__.py](networkx/drawing/__init__.py)
- [networkx/drawing/layout.py](networkx/drawing/layout.py)
- [networkx/drawing/nx_agraph.py](networkx/drawing/nx_agraph.py)
- [networkx/drawing/nx_pydot.py](networkx/drawing/nx_pydot.py)
- [networkx/drawing/nx_pylab.py](networkx/drawing/nx_pylab.py)
- [networkx/drawing/tests/test_agraph.py](networkx/drawing/tests/test_agraph.py)
- [networkx/drawing/tests/test_layout.py](networkx/drawing/tests/test_layout.py)
- [networkx/drawing/tests/test_pydot.py](networkx/drawing/tests/test_pydot.py)
- [networkx/drawing/tests/test_pylab.py](networkx/drawing/tests/test_pylab.py)

</details>



This page documents NetworkX's Matplotlib integration for drawing and visualizing graphs. NetworkX provides a set of functions that build on Matplotlib to create visual representations of graph structures with customizable appearance of nodes, edges, and labels.

For more advanced visualization capabilities or other visualization backends, see:
- External tools integration: [Graphviz Drawing](#4.3)
- Layout algorithms: [Layout Algorithms](#4.2)

## Drawing System Architecture

The drawing system in NetworkX follows a layered architecture that separates graph structures, layout computation, and rendering:

```mermaid
flowchart TD
    subgraph Input["Input"]
        G["NetworkX Graph"]
    end

    subgraph Layout["Layout Computation"]
        layout["Layout Functions
        spring_layout, circular_layout, etc."]
    end

    subgraph Drawing["Drawing Functions"]
        draw["draw()"]
        draw_networkx["draw_networkx()"]
        draw_components["Component Functions
        draw_networkx_nodes()
        draw_networkx_edges()
        draw_networkx_labels()
        draw_networkx_edge_labels()"]
    end

    subgraph Output["Matplotlib Output"]
        mpl["Matplotlib Rendering"]
        visual["Visualization"]
    end

    G --> layout
    layout --> pos["Node Positions Dictionary"]
    pos --> draw
    pos --> draw_networkx
    pos --> draw_components
    G --> draw
    G --> draw_networkx
    G --> draw_components
    draw --> draw_networkx
    draw_networkx --> draw_components
    draw_components --> mpl
    mpl --> visual

    classDef highlight fill:#f9f,stroke:#333,stroke-width:1px;
    class draw,draw_networkx,draw_components highlight;
```

Sources:
- [networkx/drawing/nx_pylab.py:45-120]()
- [networkx/drawing/nx_pylab.py:123-310]()
- [networkx/drawing/nx_pylab.py:312-479]()

## Core Drawing Functions

NetworkX provides a hierarchical set of drawing functions with increasing levels of control:

```mermaid
flowchart TD
    draw["draw()
    Simple all-in-one function"] --> draw_networkx["draw_networkx()
    Full-featured drawing with options"]
    
    draw_networkx --> nodes["draw_networkx_nodes()
    Draw only nodes"]
    draw_networkx --> edges["draw_networkx_edges()
    Draw only edges"]
    draw_networkx --> node_labels["draw_networkx_labels()
    Add node labels"]
    draw_networkx --> edge_labels["draw_networkx_edge_labels()
    Add edge labels"]
    
    nodes --> PathCollection["Matplotlib PathCollection"]
    edges --> LineCollection["Matplotlib LineCollection (undirected)"]
    edges --> FancyArrow["Matplotlib FancyArrowPatch (directed)"]
    node_labels --> Text["Matplotlib Text objects"]
    edge_labels --> Text
```

Sources:
- [networkx/drawing/nx_pylab.py:45-120]()
- [networkx/drawing/nx_pylab.py:123-310]()
- [networkx/drawing/nx_pylab.py:312-479]()
- [networkx/drawing/nx_pylab.py:701-884]()

### Basic Function: `draw()`

The simplest function for drawing a graph. It provides a streamlined interface with reasonable defaults:

```python
nx.draw(G, pos=None, ax=None, **kwds)
```

Key parameters:
- `G`: NetworkX graph
- `pos`: Dictionary of node positions (if None, uses spring_layout)
- `ax`: Matplotlib axes object (optional)
- `**kwds`: Additional keywords passed to `draw_networkx()`

Sources:
- [networkx/drawing/nx_pylab.py:45-120]()

### Main Function: `draw_networkx()`

The primary drawing function with extensive customization options:

```python
nx.draw_networkx(G, pos=None, arrows=None, with_labels=True, **kwds)
```

Key parameters:
- `G`: NetworkX graph
- `pos`: Dictionary of node positions
- `arrows`: Whether to draw arrowheads (for directed graphs)
- `with_labels`: Whether to draw node labels
- `**kwds`: Keywords for component drawing functions

Sources:
- [networkx/drawing/nx_pylab.py:123-310]()

### Component Functions

These functions provide fine-grained control for drawing specific elements:

#### `draw_networkx_nodes()`

```python
nx.draw_networkx_nodes(G, pos, nodelist=None, node_size=300, node_color='#1f78b4',
                      node_shape='o', alpha=None, cmap=None, vmin=None, vmax=None,
                      ax=None, linewidths=None, edgecolors=None, label=None)
```

Returns a `matplotlib.collections.PathCollection` of the nodes.

Sources:
- [networkx/drawing/nx_pylab.py:312-479]()

#### `draw_networkx_edges()`

```python
nx.draw_networkx_edges(G, pos, edgelist=None, width=1.0, edge_color='k',
                      style='solid', alpha=None, arrowstyle=None, arrowsize=10,
                      edge_cmap=None, edge_vmin=None, edge_vmax=None, ax=None,
                      arrows=None, label=None, node_size=300, nodelist=None,
                      node_shape='o', connectionstyle='arc3', min_source_margin=0,
                      min_target_margin=0)
```

Returns a `matplotlib.collections.LineCollection` or a list of `matplotlib.patches.FancyArrowPatch`.

Sources:
- [networkx/drawing/nx_pylab.py:701-884]()

#### `draw_networkx_labels()`

For adding text labels to nodes.

#### `draw_networkx_edge_labels()`

For adding text labels to edges.

## Specialized Drawing Functions

NetworkX provides convenience functions that combine graph layout and drawing:

| Function | Purpose |
|----------|---------|
| `draw_circular` | Draw with circular layout |
| `draw_kamada_kawai` | Draw with Kamada-Kawai force-directed layout |
| `draw_planar` | Draw with planar layout |
| `draw_random` | Draw with random layout |
| `draw_spectral` | Draw with spectral layout |
| `draw_spring` | Draw with Fruchterman-Reingold spring layout |
| `draw_shell` | Draw with shell layout |
| `draw_bipartite` | Draw with bipartite layout |

Sources:
- [networkx/drawing/nx_pylab.py:26-42]()

## Node and Edge Customization

### Node Appearance Options

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `node_size` | Size of nodes | `300`, `[100, 200, 300]` |
| `node_color` | Color of nodes | `'blue'`, `['r', 'g', 'b']`, `[0.1, 0.2, 0.3]` |
| `node_shape` | Shape of nodes | `'o'` (circle), `'s'` (square), `'^'` (triangle) |
| `alpha` | Transparency | `0.5` |
| `linewidths` | Width of node borders | `1.0` |
| `edgecolors` | Color of node borders | `'black'` |

Sources:
- [networkx/drawing/nx_pylab.py:312-479]()

### Edge Appearance Options

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `width` | Width of edges | `1.0`, `[1.0, 2.0, 3.0]` |
| `edge_color` | Color of edges | `'black'`, `['r', 'g', 'b']` |
| `style` | Line style | `'solid'`, `'dashed'`, `'dotted'` |
| `alpha` | Transparency | `0.5` |
| `arrows` | Whether to show arrows | `True`, `False` |
| `arrowstyle` | Arrow style | `'-\|>'`, `'->'` |
| `arrowsize` | Size of arrows | `10` |
| `connectionstyle` | Edge curve style | `'arc3'`, `'arc3,rad=0.2'` |

Sources:
- [networkx/drawing/nx_pylab.py:701-884]()

## Example Usage Patterns

### Basic Graph Drawing

```python
import networkx as nx
import matplotlib.pyplot as plt

G = nx.dodecahedral_graph()
nx.draw(G)
plt.show()
```

### Advanced Customization

```python
import networkx as nx
import matplotlib.pyplot as plt

G = nx.karate_club_graph()
pos = nx.spring_layout(G)  # positions for all nodes

# Node colors based on community structure
communities = {0: [0, 1, 2, 3, 7, 11, 12, 13, 17, 19, 21],
               1: [4, 5, 6, 10, 16],
               2: [8, 9, 14, 15, 18, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33]}
node_colors = []
for node in G.nodes():
    if node in communities[0]:
        node_colors.append('red')
    elif node in communities[1]:
        node_colors.append('green')
    else:
        node_colors.append('blue')

# Draw nodes and edges separately with different settings
nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=500)
nx.draw_networkx_edges(G, pos, width=1.0, alpha=0.5)
nx.draw_networkx_labels(G, pos, font_size=12, font_family='sans-serif')

plt.axis('off')
plt.show()
```

### Drawing with Different Layouts

```python
import networkx as nx
import matplotlib.pyplot as plt

G = nx.petersen_graph()
plt.figure(figsize=(12, 10))

# Spring layout
plt.subplot(221)
nx.draw(G, pos=nx.spring_layout(G), with_labels=True)
plt.title('Spring Layout')

# Circular layout
plt.subplot(222)
nx.draw(G, pos=nx.circular_layout(G), with_labels=True)
plt.title('Circular Layout')

# Spectral layout
plt.subplot(223)
nx.draw(G, pos=nx.spectral_layout(G), with_labels=True)
plt.title('Spectral Layout')

# Shell layout
plt.subplot(224)
nx.draw(G, pos=nx.shell_layout(G), with_labels=True)
plt.title('Shell Layout')

plt.tight_layout()
plt.show()
```

## Implementation Details

### Drawing Pipeline

```mermaid
flowchart LR
    subgraph Input["Graph Preparation"]
        G["NetworkX Graph"]
        pos["Node Positions"]
    end

    subgraph Processing["Drawing Steps"]
        validate["Parameter Validation"]
        prepare["Prepare Figure/Axes"]
        nodes["Draw Nodes"]
        edges["Draw Edges"]
        labels["Draw Labels"]
        format["Format Plot"]
    end

    subgraph Output["Output"]
        display["Interactive Display"]
        save["Save to File"]
    end

    G --> validate
    pos --> validate
    validate --> prepare
    prepare --> nodes
    nodes --> edges
    edges --> labels
    labels --> format
    format --> display
    format --> save
```

Sources:
- [networkx/drawing/nx_pylab.py:123-310]()

### Edge Drawing Strategy

NetworkX selects the drawing method for edges based on the graph type:

1. For undirected graphs without self-loops: Uses `matplotlib.collections.LineCollection` for efficiency
2. For directed graphs or graphs with self-loops: Uses `matplotlib.patches.FancyArrowPatch` for each edge
3. This behavior can be overridden with the `arrows` parameter

Sources:
- [networkx/drawing/nx_pylab.py:701-884]()

## Integration with Matplotlib

Since NetworkX's drawing functions are built on Matplotlib, you can leverage all Matplotlib functionality:

- Creating subplots with multiple graphs
- Adding titles, legends, and annotations
- Setting figure size and DPI
- Saving to various file formats (PNG, PDF, SVG, etc.)
- Customizing colormaps and color scales
- Combining with other plot types

Example with custom Matplotlib configuration:

```python
import networkx as nx
import matplotlib.pyplot as plt

G = nx.cycle_graph(8)

fig, ax = plt.subplots(figsize=(8, 6))
pos = nx.circular_layout(G)

# Draw the graph on the specific axes
nx.draw_networkx(G, pos=pos, ax=ax)

# Add title and customize the plot
ax.set_title('Cycle Graph with 8 Nodes')
fig.tight_layout()
plt.savefig('cycle_graph.png', dpi=300)
plt.show()
```

Sources:
- [networkx/drawing/nx_pylab.py:45-120]()
- [networkx/drawing/tests/test_pylab.py:29-46]()

## Best Practices and Limitations

### Best Practices
- For large graphs, consider drawing only nodes for better performance
- Use appropriate layouts for specific graph types (e.g., circular for cycles, shell for communities)
- When drawing directed graphs, adjust node sizes and margins to avoid overlap with arrows
- Set `with_labels=False` for large graphs to avoid label clutter

### Limitations
- Performance decreases significantly for large graphs (>1000 nodes)
- Layout computation can be slow for large graphs
- Limited 3D visualization capabilities
- Basic customization compared to specialized graph visualization tools

## Conclusion

The Matplotlib drawing module provides a straightforward way to visualize NetworkX graphs with reasonable defaults and good integration with the Python scientific ecosystem. For more complex visualization needs, consider using specialized visualization tools like Gephi or Cytoscape by exporting your NetworkX graphs to a compatible format.

Sources:
- [doc/reference/drawing.rst:1-33]()
- [networkx/drawing/nx_pylab.py:1-18]()

---

# Page: Layout Algorithms

# Layout Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/drawing.rst](doc/reference/drawing.rst)
- [examples/drawing/plot_multipartite_graph.py](examples/drawing/plot_multipartite_graph.py)
- [networkx/drawing/__init__.py](networkx/drawing/__init__.py)
- [networkx/drawing/layout.py](networkx/drawing/layout.py)
- [networkx/drawing/nx_agraph.py](networkx/drawing/nx_agraph.py)
- [networkx/drawing/nx_pydot.py](networkx/drawing/nx_pydot.py)
- [networkx/drawing/nx_pylab.py](networkx/drawing/nx_pylab.py)
- [networkx/drawing/tests/test_agraph.py](networkx/drawing/tests/test_agraph.py)
- [networkx/drawing/tests/test_layout.py](networkx/drawing/tests/test_layout.py)
- [networkx/drawing/tests/test_pydot.py](networkx/drawing/tests/test_pydot.py)
- [networkx/drawing/tests/test_pylab.py](networkx/drawing/tests/test_pylab.py)

</details>



Layout algorithms in NetworkX are responsible for computing node positions when visualizing graphs. They determine where each node should be placed to create meaningful and visually appealing graph layouts. These algorithms are a key component of the visualization system in NetworkX, bridging the gap between graph data structures and visual representation.

For information about the drawing functions that use these layouts, see [Visualization](#4), and for details on integration with external visualization tools, see [External Tools Integration](#4.3).

## Overview of Layout Algorithms

NetworkX provides a variety of layout algorithms that serve different visualization needs:

```mermaid
graph TD
    subgraph "Force-Directed Layouts"
        Spring["spring_layout
        (Fruchterman-Reingold)"]
        KK["kamada_kawai_layout"]
        FA2["forceatlas2_layout"]
        ARF["arf_layout"]
    end
    
    subgraph "Geometric Layouts"
        Random["random_layout"]
        Circular["circular_layout"]
        Shell["shell_layout"]
        Spiral["spiral_layout"]
    end
    
    subgraph "Spectral Layout"
        Spectral["spectral_layout"]
    end
    
    subgraph "Special Purpose Layouts"
        Bipartite["bipartite_layout"]
        Multi["multipartite_layout"]
        Planar["planar_layout"]
        BFS["bfs_layout"]
    end
    
    Layout["networkx.drawing.layout
    Module"] --> Spring
    Layout --> KK
    Layout --> FA2
    Layout --> ARF
    Layout --> Random
    Layout --> Circular
    Layout --> Shell
    Layout --> Spiral
    Layout --> Spectral
    Layout --> Bipartite
    Layout --> Multi
    Layout --> Planar
    Layout --> BFS
```

Sources: [networkx/drawing/layout.py:18-39](networkx/drawing/layout.py:18-39), [networkx/drawing/__init__.py:3](networkx/drawing/__init__.py:3)

## Common Parameters and Usage

Most layout algorithms share several common parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `G` | NetworkX graph | Required |
| `scale` | Scale factor for positions | 1.0 |
| `center` | Coordinates for center of layout | (0, 0) |
| `dim` | Dimension of layout (2D or 3D) | 2 |
| `seed` | Random seed for deterministic layouts | None |
| `store_pos_as` | Node attribute to store positions | None |

When a layout algorithm is called, it returns a dictionary where keys are nodes and values are coordinate tuples:

```python
import networkx as nx
G = nx.path_graph(4)
pos = nx.spring_layout(G)
# pos = {0: array([-1., 0.]), 1: array([-0.33, 0.]), 2: array([0.33, 0.]), 3: array([1., 0.])}
```

Sources: [networkx/drawing/layout.py:42-60](networkx/drawing/layout.py:42-60), [networkx/drawing/layout.py:63-119](networkx/drawing/layout.py:63-119)

## Force-Directed Layouts

Force-directed layouts model the graph as a physical system, simulating forces that produce layouts with minimal edge crossings and good node distribution.

### Spring Layout (Fruchterman-Reingold)

The most commonly used layout algorithm in NetworkX, implemented as both `spring_layout` and its alias `fruchterman_reingold_layout`. It models edges as springs and simulates repulsive forces between nodes.

Key parameters:
- `k`: Optimal distance between nodes
- `iterations`: Maximum number of iterations
- `threshold`: Convergence threshold
- `weight`: Edge attribute for weights
- `method`: Algorithm implementation ('auto', 'force', or 'energy')

```mermaid
graph TD
    subgraph "Fruchterman-Reingold Implementation"
        Auto["method='auto'
        (default)"]
        Force["method='force'
        (original algorithm)"]
        Energy["method='energy'
        (optimization-based)"]
    end
    
    Auto -->|"G<500 nodes"| Force
    Auto -->|"G≥500 nodes"| Energy
    
    Force --> Dense["Dense Matrix
    _fruchterman_reingold()
    for small graphs"]
    Force --> Sparse["Sparse Matrix
    _sparse_fruchterman_reingold()
    for large graphs"]
    
    Energy --> OptAlg["Optimization with L-BFGS
    _energy_fruchterman_reingold()"]
```

Sources: [networkx/drawing/layout.py:430-625](networkx/drawing/layout.py:430-625), [networkx/drawing/layout.py:632-780](networkx/drawing/layout.py:632-780)

### Kamada-Kawai Layout

Implements the Kamada-Kawai algorithm, which minimizes a global energy function based on graph-theoretic distances.

Key parameters:
- `dist`: Dictionary of shortest path distances
- `weight`: Edge attribute for weights
- `scale`: Scale factor for positions
- `dim`: Dimension of layout

Sources: [networkx/drawing/layout.py:845-1189](networkx/drawing/layout.py:845-1189)

### ForceAtlas2 Layout

Implements the ForceAtlas2 algorithm, which is particularly effective for visualizing social networks and communities.

Key parameters:
- `iterations`: Maximum number of iterations
- `pos`: Initial node positions
- `scale`: Scale factor for positions

Sources: [networkx/drawing/layout.py:3088-3390](networkx/drawing/layout.py:3088-3390)

### ARF Layout

A force-directed algorithm with adaptive resolution, particularly useful for large graphs.

Key parameters:
- `iterations`: Maximum number of iterations
- `weight`: Edge attribute for weights
- `pos`: Initial node positions

Sources: [networkx/drawing/layout.py:3586-3701](networkx/drawing/layout.py:3586-3701)

## Geometric Layouts

Geometric layouts place nodes according to predefined mathematical patterns.

### Random Layout

Places nodes randomly in a unit square.

Key parameters:
- `center`: Center of the layout
- `dim`: Dimension of layout
- `seed`: Random seed for reproducibility

Sources: [networkx/drawing/layout.py:63-119](networkx/drawing/layout.py:63-119)

### Circular Layout

Places nodes on a circle.

Key parameters:
- `scale`: Scale factor for positions
- `center`: Center of layout
- `dim`: Must be 2

Sources: [networkx/drawing/layout.py:122-199](networkx/drawing/layout.py:122-199)

### Shell Layout

Places nodes in concentric circles (shells).

Key parameters:
- `nlist`: List of node lists for each shell
- `rotate`: Angle to rotate each shell
- `scale`: Scale factor for positions
- `center`: Center of layout

Sources: [networkx/drawing/layout.py:202-303](networkx/drawing/layout.py:202-303)

### Spiral Layout

Places nodes in a spiral pattern, useful for path-like graphs.

Key parameters:
- `resolution`: Controls spacing between successive nodes
- `equidistant`: Whether to space nodes equidistantly
- `scale`: Scale factor for positions

Sources: [networkx/drawing/layout.py:3482-3583](networkx/drawing/layout.py:3482-3583)

## Spectral Layout

Uses the eigenvalues and eigenvectors of the graph Laplacian matrix to place nodes, which can reveal structural properties of the graph.

Key parameters:
- `weight`: Edge attribute for weights
- `scale`: Scale factor for positions
- `center`: Center of layout
- `dim`: Dimension of layout

Sources: [networkx/drawing/layout.py:1192-1377](networkx/drawing/layout.py:1192-1377)

## Special Purpose Layouts

### Bipartite Layout

Designed for bipartite graphs, positioning nodes in two parallel lines.

Key parameters:
- `nodes`: Nodes in one node set of the graph
- `align`: Alignment ('vertical' or 'horizontal')
- `scale`: Scale factor for positions
- `aspect_ratio`: Ratio of width to height

```mermaid
graph LR
    subgraph "Vertical Layout (default)"
        A1["Node Set A"] --- B1["Node Set B"]
        A1 -.- A2
        A2 --- B1
        A2 -.- A3
        A3 --- B1
        B1 -.- B2
        A3 --- B2
    end
```

Sources: [networkx/drawing/layout.py:306-426](networkx/drawing/layout.py:306-426)

### Multipartite Layout

Extends bipartite layout to multiple node sets, placing each set in a separate line.

Key parameters:
- `subset_key`: Node attribute determining partition
- `align`: Alignment ('vertical' or 'horizontal')
- `scale`: Scale factor for positions

Sources: [networkx/drawing/layout.py:3393-3479](networkx/drawing/layout.py:3393-3479)

### Planar Layout

Specialized for planar graphs, maintaining planarity in the visualization.

Key parameters:
- `scale`: Scale factor for positions
- `center`: Center of layout
- `dim`: Must be 2

Sources: [networkx/drawing/layout.py:1810-1853](networkx/drawing/layout.py:1810-1853)

### BFS Layout

Positions nodes based on breadth-first search traversal, ideal for tree-like graphs.

Key parameters:
- `sources`: Source nodes for BFS
- `reverse`: Whether to reverse the direction

Sources: [networkx/drawing/layout.py:3704-3803](networkx/drawing/layout.py:3704-3803)

## Integration with Drawing Functions

NetworkX provides specialized drawing functions that directly use these layout algorithms:

```mermaid
graph LR
    subgraph "Layout Algorithms"
        Spring["spring_layout"]
        Circular["circular_layout"]
        Spectral["spectral_layout"]
        Random["random_layout"]
        Shell["shell_layout"]
        KK["kamada_kawai_layout"]
        Planar["planar_layout"]
        FA2["forceatlas2_layout"]
        Bipartite["bipartite_layout"]
    end
    
    subgraph "Drawing Functions"
        DrawSpring["draw_spring()"]
        DrawCircular["draw_circular()"]
        DrawSpectral["draw_spectral()"]
        DrawRandom["draw_random()"]
        DrawShell["draw_shell()"]
        DrawKK["draw_kamada_kawai()"]
        DrawPlanar["draw_planar()"]
        DrawFA2["draw_forceatlas2()"]
        DrawBipartite["draw_bipartite()"]
        
        Draw["draw()"]
    end
    
    Spring --> DrawSpring
    Circular --> DrawCircular
    Spectral --> DrawSpectral
    Random --> DrawRandom
    Shell --> DrawShell
    KK --> DrawKK
    Planar --> DrawPlanar
    FA2 --> DrawFA2
    Bipartite --> DrawBipartite
    
    DrawSpring --> Draw
    DrawCircular --> Draw
    DrawSpectral --> Draw
    DrawRandom --> Draw
    DrawShell --> Draw
    DrawKK --> Draw
    DrawPlanar --> Draw
    DrawFA2 --> Draw
    DrawBipartite --> Draw
```

Sources: [networkx/drawing/nx_pylab.py:26-41](networkx/drawing/nx_pylab.py:26-41), [networkx/drawing/nx_pylab.py:45-120](networkx/drawing/nx_pylab.py:45-120)

## External Layout Algorithms

NetworkX interfaces with external graph visualization tools through the `nx_agraph` and `nx_pydot` modules:

### Graphviz Layouts

```python
# Using pygraphviz
pos = nx.nx_agraph.graphviz_layout(G, prog='neato')

# Using pydot
pos = nx.nx_pydot.graphviz_layout(G, prog='dot')
```

Available Graphviz programs:
- `dot`: Hierarchical layout for directed graphs
- `neato`: Spring layout based on stress minimization
- `fdp`: Force-directed layout
- `sfdp`: Scalable force-directed layout
- `twopi`: Radial layout
- `circo`: Circular layout

Sources: [networkx/drawing/nx_agraph.py:225-256](networkx/drawing/nx_agraph.py:225-256), [networkx/drawing/nx_pydot.py:248-279](networkx/drawing/nx_pydot.py:248-279)

## Algorithm Comparison and Selection

| Algorithm | Best For | Strengths | Limitations |
|-----------|----------|-----------|------------|
| Spring Layout | General purpose | Fast, aesthetically pleasing | May not handle very large graphs well |
| Kamada-Kawai | Graphs where edge length matters | Preserves graph-theoretic distances | Slow for large graphs |
| Circular | Highlighting symmetry | Simple, deterministic | Doesn't consider graph structure |
| Spectral | Community detection | Reveals structural properties | Can be crowded in center |
| Shell | Hierarchical structures | Clear display of hierarchy | Requires manual shell specification |
| Bipartite | Two-part graphs | Perfect for bipartite visualization | Only works for bipartite graphs |
| ForceAtlas2 | Social networks | Good for community visualization | Can be slow for large graphs |
| Planar | Planar graphs | Preserves planarity | Only works for planar graphs |
| Graphviz layouts | Production-quality visualization | Highly optimized algorithms | Requires external dependency |

## Performance Considerations

For large graphs:

1. **Algorithm Selection**:
   - For graphs < 500 nodes: Most algorithms work well
   - For graphs ≥ 500 nodes: `spring_layout` with `method='energy'` or Graphviz layouts

2. **Implementation Details**:
   - `spring_layout` automatically switches to sparse matrices for large graphs
   - Setting `iterations` to a lower value can speed up convergence at the cost of quality
   - Initial positions with `pos` parameter can significantly reduce compute time

3. **Dimensionality Reduction**:
   - Most algorithms support 3D layouts by setting `dim=3`
   - Higher dimensions increase computational complexity

Sources: [networkx/drawing/layout.py:597-625](networkx/drawing/layout.py:597-625), [networkx/drawing/layout.py:707-737](networkx/drawing/layout.py:707-737)

## Example Use Cases

### Basic Graph Visualization

```python
import networkx as nx
import matplotlib.pyplot as plt

G = nx.dodecahedral_graph()
pos = nx.spring_layout(G)  # Calculate node positions
nx.draw(G, pos, with_labels=True)
plt.show()
```

### Visualizing Communities

```python
import networkx as nx
import matplotlib.pyplot as plt
from community import community_louvain

G = nx.karate_club_graph()
communities = community_louvain.best_partition(G)
colors = [communities[n] for n in G.nodes()]

pos = nx.kamada_kawai_layout(G)  # Better for preserving community structure
nx.draw(G, pos, node_color=colors, cmap=plt.cm.tab10)
plt.show()
```

### Hierarchical Visualization

```python
import networkx as nx
import matplotlib.pyplot as plt

G = nx.balanced_tree(2, 3)
shells = [[0], list(range(1, 3)), list(range(3, 7)), list(range(7, 15))]
pos = nx.shell_layout(G, shells)
nx.draw(G, pos, with_labels=True)
plt.show()
```

## Conclusion

NetworkX's layout algorithms provide a flexible foundation for graph visualization. Understanding the strengths and limitations of each algorithm helps in selecting the most appropriate layout for specific visualization goals. For complex or very large graphs, consider using external layout algorithms through the Graphviz integration or exporting to specialized visualization tools.

Sources: [networkx/drawing/layout.py](networkx/drawing/layout.py), [networkx/drawing/nx_pylab.py](networkx/drawing/nx_pylab.py), [doc/reference/drawing.rst:81-101](doc/reference/drawing.rst:81-101)

---

# Page: External Tools Integration

# External Tools Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/drawing.rst](doc/reference/drawing.rst)
- [examples/drawing/plot_multipartite_graph.py](examples/drawing/plot_multipartite_graph.py)
- [networkx/drawing/__init__.py](networkx/drawing/__init__.py)
- [networkx/drawing/layout.py](networkx/drawing/layout.py)
- [networkx/drawing/nx_agraph.py](networkx/drawing/nx_agraph.py)
- [networkx/drawing/nx_pydot.py](networkx/drawing/nx_pydot.py)
- [networkx/drawing/nx_pylab.py](networkx/drawing/nx_pylab.py)
- [networkx/drawing/tests/test_agraph.py](networkx/drawing/tests/test_agraph.py)
- [networkx/drawing/tests/test_layout.py](networkx/drawing/tests/test_layout.py)
- [networkx/drawing/tests/test_pydot.py](networkx/drawing/tests/test_pydot.py)
- [networkx/drawing/tests/test_pylab.py](networkx/drawing/tests/test_pylab.py)

</details>



This document explains how NetworkX integrates with external visualization and graph processing tools. NetworkX provides interfaces to external libraries like Graphviz (through both PyGraphviz and PyDot) which enable advanced graph visualization options beyond what's possible with the built-in Matplotlib integration covered in [Matplotlib Drawing](#4.1).

## Overview

NetworkX provides integration with external graph visualization and processing tools through several modules. These integrations allow users to:

1. Convert NetworkX graphs to formats compatible with external tools
2. Import graphs from these external formats into NetworkX
3. Compute node layouts using external layout algorithms
4. Visualize graphs using these external rendering engines

```mermaid
flowchart LR
    subgraph NetworkX["NetworkX Graph Objects"]
        Graph["Graph, DiGraph,\nMultiGraph, MultiDiGraph"]
    end

    subgraph ExternalTools["External Tool Integration"]
        PyGraphviz["PyGraphviz Interface\n(nx_agraph)"]
        PyDot["PyDot Interface\n(nx_pydot)"]
        MPL["Matplotlib Interface\n(nx_pylab)"]
    end

    subgraph Outputs["Visualization & Export"]
        GraphvizRender["Graphviz Rendering"]
        DOTFiles["DOT Files"]
        MPLPlots["Matplotlib Plots"]
        Layouts["Graph Layouts"]
    end

    Graph --> PyGraphviz
    Graph --> PyDot
    Graph --> MPL
    
    PyGraphviz --> GraphvizRender
    PyGraphviz --> DOTFiles
    PyGraphviz --> Layouts
    
    PyDot --> DOTFiles
    PyDot --> Layouts
    
    MPL --> MPLPlots
```

Sources: [networkx/drawing/__init__.py](), [networkx/drawing/nx_agraph.py](), [networkx/drawing/nx_pydot.py](), [networkx/drawing/nx_pylab.py]()

## Graphviz Integration

NetworkX provides two separate modules for interfacing with Graphviz, a powerful open-source graph visualization software:

1. **PyGraphviz Interface** (`nx_agraph`) - interfaces with the PyGraphviz library
2. **PyDot Interface** (`nx_pydot`) - interfaces with the PyDot library

Both interfaces provide similar functionality but use different underlying libraries for the Graphviz interaction.

### Integration Capabilities

```mermaid
flowchart TD
    subgraph NetworkX["NetworkX"]
        NXGraph["Graph Objects"]
    end

    subgraph GraphvizInterfaces["Graphviz Interfaces"]
        PyGraphviz["nx_agraph Module\nPyGraphviz Interface"]
        PyDot["nx_pydot Module\nPyDot Interface"]
    end

    subgraph Conversion["Graph Conversion"]
        ToGraphviz["to_agraph()/to_pydot()\nConvert NetworkX → Graphviz"]
        FromGraphviz["from_agraph()/from_pydot()\nConvert Graphviz → NetworkX"]
        WriteDot["write_dot()\nExport to DOT file"]
        ReadDot["read_dot()\nImport from DOT file"]
    end

    subgraph Layout["Layout Functions"]
        GraphvizLayout["graphviz_layout()/pydot_layout()\nCompute node positions"]
        LayoutProgs["Layout Programs\n- dot\n- neato\n- twopi\n- circo\n- fdp\n- sfdp"]
    end

    NXGraph --> PyGraphviz
    NXGraph --> PyDot
    
    PyGraphviz --> ToGraphviz
    PyGraphviz --> FromGraphviz
    PyGraphviz --> WriteDot
    PyGraphviz --> ReadDot
    PyGraphviz --> GraphvizLayout
    
    PyDot --> ToGraphviz
    PyDot --> FromGraphviz
    PyDot --> WriteDot
    PyDot --> ReadDot
    PyDot --> GraphvizLayout
    
    GraphvizLayout --> LayoutProgs
```

Sources: [networkx/drawing/nx_agraph.py](), [networkx/drawing/nx_pydot.py]()

### PyGraphviz Interface

The PyGraphviz interface provides functions for converting between NetworkX graphs and PyGraphviz's AGraph objects, as well as layout computation using Graphviz algorithms.

Key functions:

| Function | Description |
|----------|-------------|
| `to_agraph(G)` | Converts a NetworkX graph to a PyGraphviz graph |
| `from_agraph(A)` | Converts a PyGraphviz graph to a NetworkX graph |
| `write_dot(G, path)` | Writes a NetworkX graph to a DOT file |
| `read_dot(path)` | Reads a DOT file and returns a NetworkX graph |
| `pygraphviz_layout(G, prog='neato')` | Computes node positions using Graphviz layout |
| `view_pygraphviz(G)` | Visualizes the graph using PyGraphviz |

Example usage:

```python
import networkx as nx
G = nx.petersen_graph()
# Convert to PyGraphviz graph
A = nx.nx_agraph.to_agraph(G)
# Apply dot layout
A.layout(prog='dot')
# Render to PNG file
A.draw('petersen.png')
```

Sources: [networkx/drawing/nx_agraph.py:37-110](), [networkx/drawing/nx_agraph.py:182-201](), [networkx/drawing/nx_agraph.py:225-256](), [networkx/drawing/nx_agraph.py:319-464]()

### PyDot Interface

The PyDot interface provides similar functionality to PyGraphviz but uses PyDot as the backend.

Key functions:

| Function | Description |
|----------|-------------|
| `to_pydot(G)` | Converts a NetworkX graph to a PyDot graph |
| `from_pydot(P)` | Converts a PyDot graph to a NetworkX graph |
| `write_dot(G, path)` | Writes a NetworkX graph to a DOT file |
| `read_dot(path)` | Reads a DOT file and returns a NetworkX graph |
| `pydot_layout(G, prog='neato')` | Computes node positions using Graphviz layout |

Example usage:

```python
import networkx as nx
G = nx.complete_graph(5)
# Convert to PyDot graph
P = nx.nx_pydot.to_pydot(G)
# Write to DOT file
P.write_dot('complete.dot')
```

Sources: [networkx/drawing/nx_pydot.py:92-180](), [networkx/drawing/nx_pydot.py:39-52](), [networkx/drawing/nx_pydot.py:281-359]()

### Choosing Between PyGraphviz and PyDot

Both interfaces provide similar functionality, but there are some differences to consider:

| Feature | PyGraphviz | PyDot |
|---------|------------|-------|
| Performance | Generally faster | Slower for large graphs |
| Dependencies | Requires compilation | Pure Python, easier to install |
| Advanced features | More complete Graphviz support | Limited support for advanced features |
| Visualization | Direct visualization with `view_pygraphviz()` | No direct visualization function |

Sources: [networkx/drawing/nx_agraph.py](), [networkx/drawing/nx_pydot.py]()

## Layout Algorithms

One of the most valuable features of the external tool integration is access to Graphviz's layout algorithms, which can be used to position nodes before visualization with Matplotlib or other tools.

### Available Graphviz Layout Algorithms

Both interfaces support the following Graphviz layout programs:

1. `dot` - Hierarchical layout for directed graphs
2. `neato` - Spring model layout (default)
3. `twopi` - Radial layout
4. `circo` - Circular layout
5. `fdp` - Spring model layout for undirected graphs
6. `sfdp` - Multiscale version of fdp for large graphs

```mermaid
flowchart LR
    subgraph NXGraph["NetworkX Graph"]
        Graph["G = nx.Graph()"]
    end

    subgraph LayoutComputation["Layout Computation"]
        GraphvizLayout["graphviz_layout(G, prog)"]
        PyDotLayout["pydot_layout(G, prog)"]
    end

    subgraph LayoutPrograms["Graphviz Layout Programs"]
        Dot["prog='dot'\n(Hierarchical)"]
        Neato["prog='neato'\n(Spring Model)"]
        Twopi["prog='twopi'\n(Radial)"]
        Circo["prog='circo'\n(Circular)"]
        Fdp["prog='fdp'\n(Force-Directed)"]
    end

    subgraph NodePositions["Node Positions"]
        Positions["pos = {node: (x,y)}\nDictionary of coordinates"]
    end

    Graph --> GraphvizLayout
    Graph --> PyDotLayout
    
    GraphvizLayout --> Dot
    GraphvizLayout --> Neato
    GraphvizLayout --> Twopi
    GraphvizLayout --> Circo
    GraphvizLayout --> Fdp
    
    PyDotLayout --> Dot
    PyDotLayout --> Neato
    PyDotLayout --> Twopi
    PyDotLayout --> Circo
    PyDotLayout --> Fdp
    
    Dot --> Positions
    Neato --> Positions
    Twopi --> Positions
    Circo --> Positions
    Fdp --> Positions
```

Sources: [networkx/drawing/nx_agraph.py:225-256](), [networkx/drawing/nx_pydot.py:248-359](), [networkx/drawing/layout.py]()

### Using Graphviz Layouts with Matplotlib

One common workflow is to compute node positions using Graphviz layout algorithms and then visualize the graph using Matplotlib:

```python
import networkx as nx
import matplotlib.pyplot as plt

# Create a graph
G = nx.petersen_graph()

# Compute layout using Graphviz
pos = nx.nx_agraph.graphviz_layout(G, prog='dot')
# Or using PyDot
# pos = nx.nx_pydot.pydot_layout(G, prog='dot')

# Draw with Matplotlib using the computed positions
nx.draw(G, pos, with_labels=True)
plt.show()
```

This approach combines the sophisticated layout algorithms of Graphviz with the customization capabilities of Matplotlib.

Sources: [networkx/drawing/nx_agraph.py:225-256](), [networkx/drawing/nx_pydot.py:248-359](), [networkx/drawing/nx_pylab.py:45-120]()

## Visualization Workflow

The integration with external tools enables different visualization workflows.

```mermaid
flowchart TD
    subgraph Creation["Graph Creation"]
        Create["Create NetworkX Graph"]
    end

    subgraph Processing["Processing & Layout"]
        BuiltInLayout["NetworkX Layout\n(spring_layout, etc.)"]
        GraphvizLayout["Graphviz Layout\n(graphviz_layout)"]
    end

    subgraph Visualization["Visualization"]
        MPLDraw["Matplotlib Draw\n(nx.draw)"]
        GraphvizRender["Graphviz Render\n(A.draw, view_pygraphviz)"]
    end

    subgraph Export["Export"]
        DotFile["DOT File\n(write_dot)"]
        ImageFile["Image File\n(PNG, SVG, etc.)"]
    end

    Create --> BuiltInLayout
    Create --> GraphvizLayout
    
    BuiltInLayout --> MPLDraw
    GraphvizLayout --> MPLDraw
    GraphvizLayout --> GraphvizRender
    
    MPLDraw --> ImageFile
    GraphvizRender --> ImageFile
    Create --> DotFile
```

Sources: [networkx/drawing/nx_agraph.py](), [networkx/drawing/nx_pydot.py](), [networkx/drawing/nx_pylab.py](), [networkx/drawing/layout.py]()

### Direct Graphviz Rendering

You can use the `view_pygraphviz` function to directly render and display a graph using Graphviz:

```python
import networkx as nx

G = nx.petersen_graph()
nx.nx_agraph.view_pygraphviz(G, prog='dot')
```

This function creates a temporary image file and opens it with the default image viewer.

Sources: [networkx/drawing/nx_agraph.py:319-464]()

### Exporting to DOT Format

Both interfaces allow exporting NetworkX graphs to DOT format, which can be used with other Graphviz tools:

```python
import networkx as nx

G = nx.petersen_graph()
# Using PyGraphviz
nx.nx_agraph.write_dot(G, 'petersen.dot')
# Or using PyDot
nx.nx_pydot.write_dot(G, 'petersen.dot')
```

Sources: [networkx/drawing/nx_agraph.py:182-201](), [networkx/drawing/nx_pydot.py:39-52]()

## Installation Requirements

To use these external tool integrations, you need to install the corresponding Python packages and their dependencies:

1. **PyGraphviz Interface**:
   - Install PyGraphviz: `pip install pygraphviz`
   - Requires Graphviz to be installed on your system

2. **PyDot Interface**:
   - Install PyDot: `pip install pydot`
   - Requires Graphviz to be installed on your system

System-level installation of Graphviz varies by platform:
- **Ubuntu/Debian**: `apt-get install graphviz`
- **Fedora/RHEL/CentOS**: `dnf install graphviz`
- **macOS with Homebrew**: `brew install graphviz`
- **Windows**: Download installer from the Graphviz website or use `conda install graphviz`

Sources: [networkx/drawing/nx_agraph.py:20-33](), [networkx/drawing/nx_pydot.py:20-35](), [doc/reference/drawing.rst:15-19]()

## Common Issues and Troubleshooting

### Missing Dependencies

If you encounter `ImportError` when trying to use these modules, it means you need to install the corresponding dependencies:

```python
try:
    import pygraphviz
except ImportError as err:
    raise ImportError("requires pygraphviz http://pygraphviz.github.io/") from err
```

Solution: Install the required dependencies as described in the Installation Requirements section.

### Layout Issues

If the layout doesn't appear as expected, you can try different layout programs:

```python
# Try different layout algorithms
pos = nx.nx_agraph.graphviz_layout(G, prog='neato')  # or 'dot', 'twopi', 'circo', 'fdp'
```

### Node and Edge Attribute Handling

Be careful with node and edge attributes when converting between formats, as some attribute types may not be preserved:

```python
# Convert node attributes to strings for compatibility
G.add_node(1, weight=2.0)
# will be converted to string in PyDot:
# {"weight": "2.0"}
```

Sources: [networkx/drawing/nx_agraph.py:135-180](), [networkx/drawing/nx_pydot.py:199-245]()

## Integration with NetworkX Core

The external tool integration modules are designed to work seamlessly with NetworkX's core graph objects and other visualization modules.

```mermaid
flowchart TD
    subgraph CoreDataStructures["Core Data Structures"]
        Graph["Graph Classes\nGraph, DiGraph,\nMultiGraph, MultiDiGraph"]
    end

    subgraph Drawing["Drawing System"]
        Layout["Layout Module\n(layout.py)"]
        Matplotlib["Matplotlib Interface\n(nx_pylab.py)"]
        Graphviz["Graphviz Interfaces\n(nx_agraph.py, nx_pydot.py)"]
    end

    subgraph IO["I/O System"]
        GraphFormats["Graph File Formats\n(GraphML, GML, etc.)"]
    end

    Graph --> Layout
    Graph --> Matplotlib
    Graph --> Graphviz
    
    Layout --> Matplotlib
    Graphviz --> Layout
    
    Graph --> GraphFormats
    GraphFormats --> Graph
    Graphviz --> GraphFormats
```

Sources: [networkx/drawing/__init__.py](), [networkx/drawing/nx_agraph.py](), [networkx/drawing/nx_pydot.py](), [networkx/drawing/nx_pylab.py](), [networkx/drawing/layout.py]()

## Conclusion

The external tools integration in NetworkX provides powerful capabilities for graph visualization and processing through interfaces to established tools like Graphviz. These interfaces extend NetworkX's built-in visualization capabilities, allowing for more sophisticated and customizable graph layouts and renderings.

While basic visualization can be achieved with NetworkX's Matplotlib integration, the Graphviz integration provides access to advanced layout algorithms and rendering options, making it suitable for more complex visualization needs.

For more information about the built-in Matplotlib-based visualization, refer to the [Matplotlib Drawing](#4.1) page.

---

# Page: Input/Output

# Input/Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/algorithms/bipartite/edgelist.py](networkx/algorithms/bipartite/edgelist.py)
- [networkx/algorithms/bipartite/tests/test_edgelist.py](networkx/algorithms/bipartite/tests/test_edgelist.py)
- [networkx/classes/tests/historical_tests.py](networkx/classes/tests/historical_tests.py)
- [networkx/convert.py](networkx/convert.py)
- [networkx/convert_matrix.py](networkx/convert_matrix.py)
- [networkx/linalg/attrmatrix.py](networkx/linalg/attrmatrix.py)
- [networkx/readwrite/adjlist.py](networkx/readwrite/adjlist.py)
- [networkx/readwrite/edgelist.py](networkx/readwrite/edgelist.py)
- [networkx/readwrite/gexf.py](networkx/readwrite/gexf.py)
- [networkx/readwrite/gml.py](networkx/readwrite/gml.py)
- [networkx/readwrite/graphml.py](networkx/readwrite/graphml.py)
- [networkx/readwrite/leda.py](networkx/readwrite/leda.py)
- [networkx/readwrite/multiline_adjlist.py](networkx/readwrite/multiline_adjlist.py)
- [networkx/readwrite/p2g.py](networkx/readwrite/p2g.py)
- [networkx/readwrite/pajek.py](networkx/readwrite/pajek.py)
- [networkx/readwrite/tests/test_adjlist.py](networkx/readwrite/tests/test_adjlist.py)
- [networkx/readwrite/tests/test_edgelist.py](networkx/readwrite/tests/test_edgelist.py)
- [networkx/readwrite/tests/test_gexf.py](networkx/readwrite/tests/test_gexf.py)
- [networkx/readwrite/tests/test_gml.py](networkx/readwrite/tests/test_gml.py)
- [networkx/readwrite/tests/test_graphml.py](networkx/readwrite/tests/test_graphml.py)
- [networkx/readwrite/tests/test_pajek.py](networkx/readwrite/tests/test_pajek.py)
- [networkx/tests/test_convert.py](networkx/tests/test_convert.py)
- [networkx/tests/test_convert_numpy.py](networkx/tests/test_convert_numpy.py)
- [networkx/tests/test_convert_pandas.py](networkx/tests/test_convert_pandas.py)
- [networkx/tests/test_convert_scipy.py](networkx/tests/test_convert_scipy.py)

</details>



NetworkX provides extensive functionality for reading and writing graph data in various formats, enabling interoperability with other software systems and data sources. The I/O system serves as a bridge between NetworkX's internal graph representations and external data formats, allowing users to import existing graph data or export NetworkX graphs for use with other tools.

## Core Conversion Architecture

At the heart of NetworkX's I/O system is the `to_networkx_graph()` function, which serves as a universal converter that attempts to detect and automatically convert various input types into a NetworkX graph. This function acts as a central hub for conversion operations.

```mermaid
flowchart TD
    subgraph Inputs["Input Sources"]
        NXGraph["NetworkX Graph"]
        Dict["Python Dictionaries"]
        Edge["Edge Lists/Iterables"]
        NumPy["NumPy Arrays"]
        SciPy["SciPy Sparse Arrays"]
        Pandas["Pandas DataFrames"]
        Files["File Formats (GML, GraphML, etc.)"]
    end
    
    Inputs --> Converter["to_networkx_graph()"]
    Converter --> G["NetworkX Graph"]
    
    style G fill:#f5f5f5,stroke:#333,stroke-width:2px
    style Converter fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [networkx/convert.py:34-183](). This function provides a single entry point for conversion from many different formats.

## Supported Format Categories

NetworkX's I/O functionality can be categorized into several types of conversions:

```mermaid
flowchart LR
    NXGraph[("NetworkX Graph")]

    subgraph Matrix["Matrix Representations"]
        NumPy["NumPy Arrays"]
        SciPy["SciPy Sparse Matrices"]
        Pandas["Pandas DataFrames"]
    end

    subgraph Text["Text-Based Formats"]
        Edge["Edge Lists"]
        Adj["Adjacency Lists"]
        MultiAdj["Multi-line Adjacency Lists"]
    end

    subgraph Structured["Structured Formats"]
        GML["GML Format"]
        GraphML["GraphML (XML)"]
        GEXF["GEXF (XML)"]
    end

    subgraph Other["Other Formats"]
        Pajek["Pajek Format"]
        LEDA["LEDA Format"]
        P2G["P2G Format"]
    end

    subgraph Dict["Dictionary Representations"]
        DictDict["Dict of Dicts"]
        DictList["Dict of Lists"]
    end

    NXGraph -->|"to_*"| Matrix
    Matrix -->|"from_*"| NXGraph
    
    NXGraph -->|"write_*"| Text
    Text -->|"read_*"| NXGraph
    
    NXGraph -->|"write_*"| Structured
    Structured -->|"read_*"| NXGraph
    
    NXGraph -->|"write_*"| Other
    Other -->|"read_*"| NXGraph
    
    NXGraph -->|"to_*"| Dict
    Dict -->|"from_*"| NXGraph
```

Sources: [networkx/convert.py:1-33](), [networkx/convert_matrix.py:1-26](), [networkx/readwrite/gml.py:1-29](), [networkx/readwrite/graphml.py:1-42](), [networkx/readwrite/gexf.py:1-18](), [networkx/readwrite/edgelist.py:1-37]()

## Matrix Conversions

NetworkX provides functions to convert between graph structures and matrix representations using NumPy, SciPy, and Pandas.

### NumPy Array Conversions

Convert between NetworkX graphs and NumPy arrays:

- `to_numpy_array()`: Convert graph to NumPy adjacency matrix
- `from_numpy_array()`: Create graph from NumPy array

```python
import networkx as nx
import numpy as np

# Create a graph
G = nx.path_graph(4)

# Convert to numpy array
A = nx.to_numpy_array(G)
# A is a 4x4 array with 1s along the off-diagonal

# Convert back to a graph
H = nx.from_numpy_array(A)
```

Sources: [networkx/convert_matrix.py:882-1040](), [networkx/convert_matrix.py:777-878]()

### SciPy Sparse Matrix Conversions

Convert between NetworkX graphs and SciPy sparse matrices:

- `to_scipy_sparse_array()`: Convert graph to SciPy sparse array
- `from_scipy_sparse_array()`: Create graph from SciPy sparse array

Sources: [networkx/convert_matrix.py:490-713](), [networkx/convert_matrix.py:777-878]()

### Pandas DataFrame Conversions

Convert between NetworkX graphs and Pandas DataFrames:

- `to_pandas_adjacency()`: Convert graph to Pandas DataFrame adjacency matrix
- `from_pandas_adjacency()`: Create graph from Pandas DataFrame adjacency matrix
- `to_pandas_edgelist()`: Convert graph edges to Pandas DataFrame
- `from_pandas_edgelist()`: Create graph from Pandas DataFrame edge list

Sources: [networkx/convert_matrix.py:46-150](), [networkx/convert_matrix.py:154-216](), [networkx/convert_matrix.py:220-308](), [networkx/convert_matrix.py:312-486]()

## Text-Based Formats

### Edge Lists

Edge list is a simple format that represents a graph as a list of edges. NetworkX provides:

- `write_edgelist()`: Write graph as an edge list
- `read_edgelist()`: Read graph from an edge list
- `parse_edgelist()`: Parse edge list data

Example edge list format:
```
# Comments start with #
1 2
1 3 {'weight': 7.5}
2 3
```

Sources: [networkx/readwrite/edgelist.py:1-37](), [networkx/readwrite/edgelist.py:127-174](), [networkx/readwrite/edgelist.py:302-385]()

### Adjacency Lists

Adjacency list format represents a graph by listing each node followed by its neighbors:

- `write_adjlist()`: Write graph as an adjacency list
- `read_adjlist()`: Read graph from an adjacency list
- `parse_adjlist()`: Parse adjacency list data

Example adjacency list format:
```
# Comments start with #
1 2 3
2 1 3
3 1 2
```

Sources: [networkx/readwrite/adjlist.py:1-37](), [networkx/readwrite/adjlist.py:90-150](), [networkx/readwrite/adjlist.py:153-253]()

### Multi-line Adjacency Lists

Multi-line adjacency list is a more detailed format that can include edge attributes:

- `write_multiline_adjlist()`: Write graph as a multi-line adjacency list
- `read_multiline_adjlist()`: Read graph from a multi-line adjacency list
- `parse_multiline_adjlist()`: Parse multi-line adjacency list data

Example multi-line adjacency list format:
```
# Comments start with #
1 2
2 {'weight': 1.0}
3 {'weight': 2.0}
2 2
1 {'weight': 1.0}
3 {'weight': 0.5}
```

Sources: [networkx/readwrite/multiline_adjlist.py:1-38]()

## Structured File Formats

### GML Format

GML (Graph Modeling Language) is a hierarchical ASCII-based file format. NetworkX provides:

- `write_gml()`: Write graph in GML format
- `read_gml()`: Read graph in GML format
- `parse_gml()`: Parse GML data

GML can store node and edge attributes, and is suitable for graphs with rich metadata.

Sources: [networkx/readwrite/gml.py:1-42](), [networkx/readwrite/gml.py:114-196](), [networkx/readwrite/gml.py:200-247]()

### GraphML Format

GraphML is an XML-based format for graphs:

- `write_graphml()`: Write graph in GraphML format
- `read_graphml()`: Read graph in GraphML format
- `parse_graphml()`: Parse GraphML data

GraphML is highly extensible and can represent directed, undirected, mixed graphs, hypergraphs, and can include arbitrary data.

Sources: [networkx/readwrite/graphml.py:1-59](), [networkx/readwrite/graphml.py:238-307](), [networkx/readwrite/graphml.py:311-380]()

### GEXF Format

GEXF (Graph Exchange XML Format) is an XML format used for representing complex network structures:

- `write_gexf()`: Write graph in GEXF format
- `read_gexf()`: Read graph in GEXF format

GEXF is particularly well-suited for visualization tools like Gephi.

Sources: [networkx/readwrite/gexf.py:1-33](), [networkx/readwrite/gexf.py:37-89](), [networkx/readwrite/gexf.py:138-178]()

## Data Flow in NetworkX I/O System

The following diagram illustrates the data flow pathways in NetworkX's I/O system:

```mermaid
flowchart LR
    subgraph Input["Input Sources"]
        Files["Files (GML, GraphML, etc.)"]
        Arrays["NumPy/SciPy Arrays"]
        DataFrames["Pandas DataFrames"]
        Dicts["Python Dictionaries"]
        EdgeL["Edge Lists"]
    end

    subgraph Core["Core Conversion Functions"]
        to_nx["to_networkx_graph()"]
        specific["Format-Specific\nConverters"]
    end

    subgraph NX["NetworkX Graph Objects"]
        Graph["Graph"]
        DiGraph["DiGraph"]
        MultiGraph["MultiGraph"]
        MultiDiGraph["MultiDiGraph"]
    end

    subgraph Output["Output Destinations"]
        OutFiles["Exported Files"]
        OutArrays["Matrices/Arrays"]
        OutFrames["DataFrames"]
        OutDicts["Dictionaries"]
        OutEdgeL["Edge Lists"]
    end

    Files --> specific
    Arrays --> specific
    DataFrames --> specific
    Dicts --> specific
    EdgeL --> specific
    
    specific --> to_nx
    to_nx --> NX
    
    NX -->|"write_* / to_*"| Output
```

Sources: [networkx/convert.py:34-183](), [networkx/convert_matrix.py:1-42]()

## Dictionary-Based Representations

NetworkX provides functions for converting between graphs and Python dictionary structures:

- `to_dict_of_dicts()`: Convert graph to a dictionary of dictionaries
- `from_dict_of_dicts()`: Create graph from a dictionary of dictionaries
- `to_dict_of_lists()`: Convert graph to a dictionary of lists
- `from_dict_of_lists()`: Create graph from a dictionary of lists

These conversions are particularly useful for serialization and working with graph data in pure Python.

Sources: [networkx/convert.py:253-370](), [networkx/convert.py:374-456](), [networkx/convert.py:187-209](), [networkx/convert.py:213-250]()

## Format Selection Guide

When choosing a format for importing or exporting NetworkX graphs, consider the following factors:

```mermaid
flowchart TD
    Start["Choose Format"] --> Q1{"Need to preserve\nnode/edge attributes?"}
    
    Q1 -->|"Yes"| Q2{"Need XML/standard\ncompliance?"}
    Q1 -->|"No"| Q3{"Need human\nreadability?"}
    
    Q2 -->|"Yes"| Q4{"Visualization\nneeded?"}
    Q2 -->|"No"| Q5{"Complex data\nstructures?"}
    
    Q4 -->|"Yes"| GEXF["GEXF Format"]
    Q4 -->|"No"| GraphML["GraphML Format"]
    
    Q5 -->|"Yes"| GML["GML Format"]
    Q5 -->|"No"| Q6{"Numeric data?"}
    
    Q6 -->|"Yes"| Matrix["Matrix Format\n(NumPy/SciPy/Pandas)"]
    Q6 -->|"No"| Dict["Dictionary Format"]
    
    Q3 -->|"Yes"| EdgeList["Edge List"]
    Q3 -->|"No"| AdjList["Adjacency List"]
```

Sources: Various format documentation in [networkx/readwrite]() files

## Performance Considerations

Different I/O formats have different performance characteristics:

| Format | Read Speed | Write Speed | Size Efficiency | Attribute Support |
|--------|------------|-------------|-----------------|-------------------|
| Edge List | Fast | Fast | Good | Limited |
| Adjacency List | Fast | Fast | Good | Limited |
| GML | Medium | Medium | Medium | Good |
| GraphML | Slow | Slow | Poor | Excellent |
| GEXF | Slow | Slow | Poor | Excellent |
| NumPy Array | Very Fast | Very Fast | Excellent | None |
| SciPy Sparse | Very Fast | Very Fast | Excellent | Limited |
| Dict of Dicts | Fast | Fast | Good | Good |

Sources: Performance characteristics derived from format implementations

## Common Usage Patterns

Below are common patterns for converting between NetworkX graphs and various formats:

### Reading and Writing Files

```python
# Reading from a file
G = nx.read_graphml("graph.graphml")
G = nx.read_gml("graph.gml")
G = nx.read_edgelist("graph.edgelist")

# Writing to a file
nx.write_graphml(G, "graph.graphml")
nx.write_gml(G, "graph.gml")
nx.write_edgelist(G, "graph.edgelist")
```

### Matrix Conversions

```python
# Convert to/from NumPy array
A = nx.to_numpy_array(G)
G = nx.from_numpy_array(A)

# Convert to/from SciPy sparse array
S = nx.to_scipy_sparse_array(G)
G = nx.from_scipy_sparse_array(S)

# Convert to/from Pandas DataFrame
df = nx.to_pandas_adjacency(G)
G = nx.from_pandas_adjacency(df)
```

### Dictionary Conversions

```python
# Convert to/from dictionary of dictionaries
d = nx.to_dict_of_dicts(G)
G = nx.from_dict_of_dicts(d)

# Convert to/from dictionary of lists
d = nx.to_dict_of_lists(G)
G = nx.from_dict_of_lists(d)
```

Sources: Examples derived from function signatures in provided code files

## Practical Examples

### Converting Between Formats

Sometimes you might need to convert from one file format to another:

```python
# Convert from GML to GraphML
G = nx.read_gml("input.gml")
nx.write_graphml(G, "output.graphml")

# Convert from edge list to GEXF
G = nx.read_edgelist("edges.txt", nodetype=int)
nx.write_gexf(G, "graph.gexf")
```

### Working with Matrix Data

NetworkX can be integrated with NumPy/SciPy workflows:

```python
import numpy as np
import networkx as nx

# Create a random adjacency matrix
adjacency = np.random.randint(0, 2, size=(10, 10))
# Make it symmetric for an undirected graph
adjacency = adjacency + adjacency.T
# Ensure diagonal is 0 (no self-loops)
np.fill_diagonal(adjacency, 0)

# Convert to NetworkX graph
G = nx.from_numpy_array(adjacency)

# Analyze with NetworkX
shortest_paths = dict(nx.shortest_path_length(G))
```

### Parsing Graph Data from Other Sources

```python
# Parse edge list data from a string
data = """
# Comments
1 2 {'weight': 1.0}
1 3 {'weight': 2.0}
2 3 {'weight': 1.5}
"""
G = nx.parse_edgelist(data.splitlines(), nodetype=int, comments="#", data=True)
```

Sources: Examples based on function usages in the provided code

---

# Page: File Formats

# File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/algorithms/bipartite/edgelist.py](networkx/algorithms/bipartite/edgelist.py)
- [networkx/algorithms/bipartite/tests/test_edgelist.py](networkx/algorithms/bipartite/tests/test_edgelist.py)
- [networkx/classes/tests/historical_tests.py](networkx/classes/tests/historical_tests.py)
- [networkx/readwrite/adjlist.py](networkx/readwrite/adjlist.py)
- [networkx/readwrite/edgelist.py](networkx/readwrite/edgelist.py)
- [networkx/readwrite/gexf.py](networkx/readwrite/gexf.py)
- [networkx/readwrite/gml.py](networkx/readwrite/gml.py)
- [networkx/readwrite/graphml.py](networkx/readwrite/graphml.py)
- [networkx/readwrite/leda.py](networkx/readwrite/leda.py)
- [networkx/readwrite/multiline_adjlist.py](networkx/readwrite/multiline_adjlist.py)
- [networkx/readwrite/p2g.py](networkx/readwrite/p2g.py)
- [networkx/readwrite/pajek.py](networkx/readwrite/pajek.py)
- [networkx/readwrite/tests/test_adjlist.py](networkx/readwrite/tests/test_adjlist.py)
- [networkx/readwrite/tests/test_edgelist.py](networkx/readwrite/tests/test_edgelist.py)
- [networkx/readwrite/tests/test_gexf.py](networkx/readwrite/tests/test_gexf.py)
- [networkx/readwrite/tests/test_gml.py](networkx/readwrite/tests/test_gml.py)
- [networkx/readwrite/tests/test_graphml.py](networkx/readwrite/tests/test_graphml.py)
- [networkx/readwrite/tests/test_pajek.py](networkx/readwrite/tests/test_pajek.py)

</details>



NetworkX provides robust support for a variety of graph file formats, enabling users to import and export graphs from and to external sources. This page documents the file formats supported by NetworkX, including their characteristics, usage patterns, and implementation details.

For information about matrix conversions and other specific data transformations, see [Matrix Conversions](#5.2).

## Overview of Supported Formats

NetworkX supports several standard graph file formats, each with its own strengths and use cases:

Format | Description | Characteristics
-------|-------------|----------------
GraphML | XML-based format | Rich support for attributes, extensible
GML | Graph Modelling Language | Text-based, human-readable
GEXF | Graph Exchange XML Format | Rich metadata, dynamic graphs
Edgelist | Simple list of edges | Lightweight, human-readable
Adjacency list | Node-centric listing | Compact, intuitive
Multiline adjacency list | Extended adjacency list | More detailed edge information
Pajek | Network analysis format | Used in social network analysis
LEDA | C++ library format | Directed/undirected graphs 
p2g | Metabolic pathway format | Used in pathway studies

Sources: [networkx/readwrite/gml.py:1-43](networkx/readwrite/gml.py:1-43), [networkx/readwrite/graphml.py:1-42](networkx/readwrite/graphml.py:1-42), [networkx/readwrite/gexf.py:1-18](networkx/readwrite/gexf.py:1-18), [networkx/readwrite/edgelist.py:1-37](networkx/readwrite/edgelist.py:1-37), [networkx/readwrite/adjlist.py:1-23](networkx/readwrite/adjlist.py:1-23), [networkx/readwrite/multiline_adjlist.py:1-26](networkx/readwrite/multiline_adjlist.py:1-26), [networkx/readwrite/pajek.py:1-14](networkx/readwrite/pajek.py:1-14), [networkx/readwrite/leda.py:1-11](networkx/readwrite/leda.py:1-11), [networkx/readwrite/p2g.py:1-32](networkx/readwrite/p2g.py:1-32)

## Common API Patterns

All file format modules in NetworkX follow consistent API patterns:

```mermaid
flowchart TB
    subgraph "File Format API Patterns"
        ReadFunctions["Read functions (read_X)"] -- "Loads directly\nfrom file" --> Graph(["NetworkX Graph"])
        ParseFunctions["Parse functions (parse_X)"] -- "Parses from\nstring/iterable" --> Graph
        Graph -- "Exported to\nfile" --> WriteFunctions["Write functions (write_X)"]
        Graph -- "Converted to\nstring/iterable" --> GenerateFunctions["Generate functions (generate_X)"]
    end
```

Sources: [networkx/readwrite/gml.py:114-196](networkx/readwrite/gml.py:114-196), [networkx/readwrite/graphml.py:236-307](networkx/readwrite/graphml.py:236-307), [networkx/readwrite/gexf.py:136-178](networkx/readwrite/gexf.py:136-178), [networkx/readwrite/edgelist.py:300-365](networkx/readwrite/edgelist.py:300-365)

### Core Decorators

Most read/write functions utilize these decorators:

- `@open_file`: Handles file opening/closing, compression, and ensures proper file modes
- `@nx._dispatchable`: Supports NetworkX's dispatching mechanism for graph operations

Sources: [networkx/readwrite/gml.py:114-116](networkx/readwrite/gml.py:114-116), [networkx/readwrite/graphml.py:236-238](networkx/readwrite/graphml.py:236-238), [networkx/readwrite/edgelist.py:126-127](networkx/readwrite/edgelist.py:126-127)

## Graph Storage Model

The following diagram shows how NetworkX's internal graph representation relates to external file formats:

```mermaid
flowchart LR
    subgraph "External Formats"
        GraphML("GraphML (XML)")
        GML("GML")
        GEXF("GEXF (XML)")
        EdgeList("Edge List")
        AdjList("Adjacency List")
    end

    subgraph "NetworkX Graph"
        NodeData["Node Data\n- Attributes\n- Labels"]
        EdgeData["Edge Data\n- Weights\n- Attributes"]
        GraphData["Graph Data\n- Name\n- Type\n- Global Attributes"]
    end

    GraphML --> |"read_graphml()"| NodeData & EdgeData & GraphData
    GML --> |"read_gml()"| NodeData & EdgeData & GraphData
    GEXF --> |"read_gexf()"| NodeData & EdgeData & GraphData
    EdgeList --> |"read_edgelist()"| NodeData & EdgeData
    AdjList --> |"read_adjlist()"| NodeData & EdgeData

    NodeData & EdgeData & GraphData --> |"write_graphml()"| GraphML
    NodeData & EdgeData & GraphData --> |"write_gml()"| GML
    NodeData & EdgeData & GraphData --> |"write_gexf()"| GEXF
    NodeData & EdgeData --> |"write_edgelist()"| EdgeList
    NodeData & EdgeData --> |"write_adjlist()"| AdjList
```

Sources: [networkx/readwrite/graphml.py:1-42](networkx/readwrite/graphml.py:1-42), [networkx/readwrite/gml.py:1-43](networkx/readwrite/gml.py:1-43), [networkx/readwrite/gexf.py:1-18](networkx/readwrite/gexf.py:1-18), [networkx/readwrite/edgelist.py:1-37](networkx/readwrite/edgelist.py:1-37), [networkx/readwrite/adjlist.py:1-23](networkx/readwrite/adjlist.py:1-23)

## Format Details

### GraphML Format

GraphML is an XML-based format for representing graphs. It provides rich support for node and edge attributes and is highly extensible.

```mermaid
flowchart TD
    subgraph "GraphML Structure"
        GraphMLRoot[["GraphML Root"]]
        Graph[["Graph Element"]]
        Nodes[["Nodes Collection"]]
        Edges[["Edges Collection"]]
        AttrDefs[["Attribute Definitions"]]
        
        GraphMLRoot --> Graph
        GraphMLRoot --> AttrDefs
        Graph --> Nodes
        Graph --> Edges
        
        Node[["Node"]]
        Edge[["Edge"]]
        
        Nodes --> Node
        Edges --> Edge
        
        NodeData[["Node Data"]]
        EdgeData[["Edge Data"]]
        
        Node --> NodeData
        Edge --> EdgeData
    end
```

Key functions:
- `read_graphml(path, node_type=str)`: Reads a GraphML file and returns a NetworkX graph
- `write_graphml(G, path, ...)`: Writes a NetworkX graph to a GraphML file
- `parse_graphml(graphml_string)`: Parses a GraphML string and returns a NetworkX graph
- `generate_graphml(G)`: Generates GraphML lines for a NetworkX graph

Implementation classes:
- `GraphML`: Base class for GraphML handling 
- `GraphMLWriter`: Class for writing GraphML files
- `GraphMLReader`: Class for reading GraphML files

Example:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<graphml xmlns="http://graphml.graphdrawing.org/xmlns">
  <graph id="G" edgedefault="directed">
    <node id="n0"/>
    <node id="n1"/>
    <edge source="n0" target="n1"/>
  </graph>
</graphml>
```

Sources: [networkx/readwrite/graphml.py:1-42](networkx/readwrite/graphml.py:1-42), [networkx/readwrite/graphml.py:236-307](networkx/readwrite/graphml.py:236-307), [networkx/readwrite/graphml.py:384-434](networkx/readwrite/graphml.py:384-434), [networkx/readwrite/tests/test_graphml.py:10-43](networkx/readwrite/tests/test_graphml.py:10-43)

### GML Format

GML (Graph Modelling Language) is a human-readable text-based format for graph representation. It supports attributes for nodes and edges and is widely used in graph analysis.

```mermaid
flowchart TD
    subgraph "GML Structure"
        GMLRoot[["graph ["]]]
        GMLAttrs[["Graph Attributes"]]
        GMLNodes[["Node Definitions"]]
        GMLEdges[["Edge Definitions"]]
        
        GMLRoot --> GMLAttrs
        GMLRoot --> GMLNodes
        GMLRoot --> GMLEdges
        
        Node[["node [ id X ]"]]
        Edge[["edge [ source X target Y ]"]]
        
        GMLNodes --> Node
        GMLEdges --> Edge
        
        NodeAttrs[["Node Attributes"]]
        EdgeAttrs[["Edge Attributes"]]
        
        Node --> NodeAttrs
        Edge --> EdgeAttrs
    end
```

Key functions:
- `read_gml(path, label='label')`: Reads a GML file and returns a NetworkX graph
- `write_gml(G, path)`: Writes a NetworkX graph to a GML file
- `parse_gml(lines)`: Parses a GML string and returns a NetworkX graph
- `generate_gml(G)`: Generates GML lines for a NetworkX graph

Special features:
- Support for stringizing/destringizing data types
- Support for multi-graphs
- Handling of special character encoding

Example:
```
graph [
  directed 1
  node [
    id 0
    label "A"
  ]
  node [
    id 1
    label "B"
  ]
  edge [
    source 0
    target 1
    weight 2.0
  ]
]
```

Sources: [networkx/readwrite/gml.py:1-43](networkx/readwrite/gml.py:1-43), [networkx/readwrite/gml.py:114-196](networkx/readwrite/gml.py:114-196), [networkx/readwrite/gml.py:625-814](networkx/readwrite/gml.py:625-814), [networkx/readwrite/tests/test_gml.py:14-57](networkx/readwrite/tests/test_gml.py:14-57)

### GEXF Format

GEXF (Graph Exchange XML Format) is an XML-based format that provides rich support for metadata, dynamic graphs, and visualization data.

```mermaid
flowchart TD
    subgraph "GEXF Structure"
        GEXFRoot[["GEXF Root"]]
        Meta[["Meta Information"]]
        Graph[["Graph Element"]]
        Nodes[["Nodes Collection"]]
        Edges[["Edges Collection"]]
        Attributes[["Attribute Declarations"]]
        
        GEXFRoot --> Meta
        GEXFRoot --> Graph
        Graph --> Attributes
        Graph --> Nodes
        Graph --> Edges
        
        Node[["Node"]]
        Edge[["Edge"]]
        
        Nodes --> Node
        Edges --> Edge
        
        NodeViz[["Node Visualization"]]
        EdgeViz[["Edge Visualization"]]
        
        Node --> NodeViz
        Edge --> EdgeViz
    end
```

Key functions:
- `read_gexf(path, node_type=None)`: Reads a GEXF file and returns a NetworkX graph
- `write_gexf(G, path)`: Writes a NetworkX graph to a GEXF file
- `generate_gexf(G)`: Generates GEXF lines for a NetworkX graph

Special features:
- Support for dynamic graphs with time data
- Rich visualization metadata (colors, positions, sizes)
- Support for hierarchical graphs

Sources: [networkx/readwrite/gexf.py:1-18](networkx/readwrite/gexf.py:1-18), [networkx/readwrite/gexf.py:136-178](networkx/readwrite/gexf.py:136-178), [networkx/readwrite/gexf.py:275-331](networkx/readwrite/gexf.py:275-331), [networkx/readwrite/tests/test_gexf.py:31-147](networkx/readwrite/tests/test_gexf.py:31-147)

### Edge List

Edge lists are simple, lightweight text-based formats that list the graph's edges, optionally with edge data.

```mermaid
flowchart TD
    subgraph "Edge List Formats"
        SimpleFormat[["Simple Format\n1 2\n2 3"]]
        
        AttributeFormat[["With Attributes\n1 2 {'weight': 3}\n2 3 {'weight': 2}"]]
        
        CustomFormat[["Custom Format\n1 2 3 red\n2 3 2 blue"]]
    end
```

Key functions:
- `read_edgelist(path)`: Reads an edge list file and returns a NetworkX graph
- `write_edgelist(G, path)`: Writes a NetworkX graph to an edge list file
- `parse_edgelist(lines)`: Parses edge list lines and returns a NetworkX graph
- `generate_edgelist(G)`: Generates edge list lines for a NetworkX graph

Specialized variants:
- `read_weighted_edgelist()`: Reads an edge list with weights
- `write_weighted_edgelist()`: Writes a graph with edge weights to an edge list file

Example formats:
1. Simple edge list: `1 2`
2. With dictionary data: `1 2 {'weight': 3, 'color': 'red'}`
3. With specific attributes: `1 2 3 red`

Sources: [networkx/readwrite/edgelist.py:1-37](networkx/readwrite/edgelist.py:1-37), [networkx/readwrite/edgelist.py:300-365](networkx/readwrite/edgelist.py:300-365), [networkx/readwrite/tests/test_edgelist.py:13-71](networkx/readwrite/tests/test_edgelist.py:13-71)

### Adjacency List

Adjacency lists are text-based formats that show each node followed by its adjacent nodes.

```mermaid
flowchart TD
    subgraph "Adjacency List Formats"
        SingleLine[["Single-line Format\n1 2 3\n2 3\n3"]]
        
        MultiLine[["Multi-line Format\n1 2\n2\n3\n2 1\n3"]]
    end
```

Key functions for single-line adjacency lists:
- `read_adjlist(path)`: Reads an adjacency list file and returns a NetworkX graph
- `write_adjlist(G, path)`: Writes a NetworkX graph to an adjacency list file
- `parse_adjlist(lines)`: Parses adjacency list lines and returns a NetworkX graph
- `generate_adjlist(G)`: Generates adjacency list lines for a NetworkX graph

Key functions for multi-line adjacency lists:
- `read_multiline_adjlist(path)`: Reads a multi-line adjacency list file
- `write_multiline_adjlist(G, path)`: Writes a graph to a multi-line adjacency list file
- `parse_multiline_adjlist(lines)`: Parses multi-line adjacency list lines
- `generate_multiline_adjlist(G)`: Generates multi-line adjacency list lines

Examples:
1. Single-line format: 
```
1 2 3
2 3
3
```

2. Multi-line format:
```
1 2
2
3
2 1
3
```

Sources: [networkx/readwrite/adjlist.py:1-23](networkx/readwrite/adjlist.py:1-23), [networkx/readwrite/multiline_adjlist.py:1-26](networkx/readwrite/multiline_adjlist.py:1-26), [networkx/readwrite/tests/test_adjlist.py:13-25](networkx/readwrite/tests/test_adjlist.py:13-25)

### Other Formats

NetworkX also supports several specialized graph formats:

1. **Pajek Format**:
   - Used in social network analysis
   - Functions: `read_pajek()`, `write_pajek()`, `parse_pajek()`, `generate_pajek()`
   - Supports directed and undirected graphs with attributes

2. **LEDA Format**:
   - From the LEDA C++ library
   - Functions: `read_leda()`, `parse_leda()`
   - Supports both directed and undirected graphs

3. **p2g Format**:
   - Used in metabolic pathway studies
   - Functions: `read_p2g()`, `write_p2g()`, `parse_p2g()`
   - Specialized for directed graphs with self-loops

Sources: [networkx/readwrite/pajek.py:1-14](networkx/readwrite/pajek.py:1-14), [networkx/readwrite/leda.py:1-11](networkx/readwrite/leda.py:1-11), [networkx/readwrite/p2g.py:1-32](networkx/readwrite/p2g.py:1-32)

## Usage Examples

### Reading and Writing Common Formats

```python
# Reading a graph
G = nx.read_graphml("graph.graphml")
G = nx.read_gml("graph.gml")
G = nx.read_gexf("graph.gexf")
G = nx.read_edgelist("graph.edgelist", nodetype=int)

# Writing a graph
nx.write_graphml(G, "graph.graphml")
nx.write_gml(G, "graph.gml")
nx.write_gexf(G, "graph.gexf")
nx.write_edgelist(G, "graph.edgelist")
```

### Handling Node and Edge Attributes

NetworkX preserves node and edge attributes when reading/writing most formats, but with some format-specific considerations:

```mermaid
flowchart TD
    subgraph "Attribute Handling"
        Graph["NetworkX Graph"]
        GraphML["GraphML Format"]
        GML["GML Format"]
        GEXF["GEXF Format"]
        EdgeList["Edge List Format"]
        
        Graph <--> |"Full attribute support"| GraphML
        Graph <--> |"Full attribute support"| GML
        Graph <--> |"Full attribute support\n+ visualization"| GEXF
        Graph <--> |"Limited attribute support"| EdgeList
    end
```

Sources: [networkx/readwrite/graphml.py:267-279](networkx/readwrite/graphml.py:267-279), [networkx/readwrite/gml.py:233-245](networkx/readwrite/gml.py:233-245), [networkx/readwrite/gexf.py:41-46](networkx/readwrite/gexf.py:41-46), [networkx/readwrite/edgelist.py:141-146](networkx/readwrite/edgelist.py:141-146)

## Implementation Details

### Type Conversion

NetworkX handles data type conversion when reading graph formats:

```mermaid
flowchart LR
    subgraph "Type Conversion Flow"
        FileData["File Data\n(strings)"]
        TypedData["Typed Data\n(int, float, etc.)"]
        NetworkXGraph["NetworkX Graph"]
        
        FileData --> |"nodetype parameter\ndesringizer()"| TypedData
        TypedData --> NetworkXGraph
        
        NetworkXGraph --> |"stringizer()"| FileData
    end
```

Key mechanisms:
- `nodetype` parameter in read functions (e.g., `int`, `float`)
- `destringizer` functions (convert strings to Python objects)
- `stringizer` functions (convert Python objects to strings)

Sources: [networkx/readwrite/gml.py:86-111](networkx/readwrite/gml.py:86-111), [networkx/readwrite/gml.py:525-624](networkx/readwrite/gml.py:525-624), [networkx/readwrite/graphml.py:396-460](networkx/readwrite/graphml.py:396-460)

### Encoding Handling

NetworkX handles different text encodings for file formats:

```python
# Reading with specific encoding
G = nx.read_edgelist("graph.edgelist", encoding="latin-1")

# Writing with specific encoding
nx.write_edgelist(G, "graph.edgelist", encoding="utf-8")
```

Sources: [networkx/readwrite/edgelist.py:146-147](networkx/readwrite/edgelist.py:146-147), [networkx/readwrite/tests/test_adjlist.py:49-66](networkx/readwrite/tests/test_adjlist.py:49-66)

## Bipartite Graphs

NetworkX provides specialized functions for handling bipartite graphs in edge list format:

- `bipartite.read_edgelist()`: Reads a bipartite graph edge list
- `bipartite.write_edgelist()`: Writes a bipartite graph as an edge list

Bipartite graphs represent nodes in two distinct parts, with edges only connecting nodes from different parts.

Sources: [networkx/algorithms/bipartite/edgelist.py:1-24](networkx/algorithms/bipartite/edgelist.py:1-24), [networkx/algorithms/bipartite/tests/test_edgelist.py:14-28](networkx/algorithms/bipartite/tests/test_edgelist.py:14-28)

## Best Practices and Recommendations

1. **Format Selection**:
   - Use GraphML or GEXF for preserving complex graph attributes
   - Use Edge Lists for simple interchange with other software
   - Use GML for human-readable graph storage

2. **Error Handling**:
   - Always validate input data to avoid parsing errors
   - Specify correct node types (`nodetype`) when reading files
   - Handle potential encoding issues with the `encoding` parameter

3. **Performance Considerations**:
   - For large graphs, edge lists may be more memory-efficient
   - XML-based formats (GraphML, GEXF) have higher overhead
   - Consider stream processing for very large graphs

Sources: [networkx/readwrite/graphml.py:1-42](networkx/readwrite/graphml.py:1-42), [networkx/readwrite/gml.py:1-43](networkx/readwrite/gml.py:1-43), [networkx/readwrite/edgelist.py:1-37](networkx/readwrite/edgelist.py:1-37)

---

# Page: Matrix Conversions

# Matrix Conversions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networkx/convert.py](networkx/convert.py)
- [networkx/convert_matrix.py](networkx/convert_matrix.py)
- [networkx/linalg/attrmatrix.py](networkx/linalg/attrmatrix.py)
- [networkx/tests/test_convert.py](networkx/tests/test_convert.py)
- [networkx/tests/test_convert_numpy.py](networkx/tests/test_convert_numpy.py)
- [networkx/tests/test_convert_pandas.py](networkx/tests/test_convert_pandas.py)
- [networkx/tests/test_convert_scipy.py](networkx/tests/test_convert_scipy.py)

</details>



This page documents the functionality in NetworkX for converting between graph objects and matrix representations. The module provides functions for converting NetworkX graphs to and from NumPy arrays, SciPy sparse arrays, and Pandas DataFrames. These conversions are essential for graph analysis, visualization, and interfacing with other scientific computing libraries.

For file formats like GraphML, GML, and GEXF, see [File Formats](#5.1).

## Overview of Matrix Representations

NetworkX provides several ways to represent graphs as matrices:

```mermaid
flowchart TD
    G["NetworkX Graph"]
    
    subgraph "Matrix Representations"
        NA["NumPy Array\n(Dense Adjacency Matrix)"]
        SSA["SciPy Sparse Array\n(Sparse Adjacency Matrix)"]
        PDA["Pandas DataFrame\n(Adjacency Format)"]
        PDE["Pandas DataFrame\n(Edge List Format)"]
    end
    
    G <-->|"to_numpy_array()\nfrom_numpy_array()"| NA
    G <-->|"to_scipy_sparse_array()\nfrom_scipy_sparse_array()"| SSA
    G <-->|"to_pandas_adjacency()\nfrom_pandas_adjacency()"| PDA
    G <-->|"to_pandas_edgelist()\nfrom_pandas_edgelist()"| PDE
```

Sources: [networkx/convert_matrix.py:1-42]()

### Adjacency Matrix Representation

The adjacency matrix is a square matrix where entry (i,j) represents the edge between nodes i and j:
- For unweighted graphs, entries are 0 (no edge) or 1 (edge exists)
- For weighted graphs, entries contain the edge weight
- For directed graphs, entry (i,j) represents an edge from i to j
- For undirected graphs, the matrix is symmetric

```mermaid
flowchart LR
    subgraph "Undirected Graph"
        UG_0["0"] --- UG_1["1"]
        UG_1 --- UG_2["2"]
    end

    subgraph "Adjacency Matrix"
        M["\[\[0, 1, 0\],
           \[1, 0, 1\],
           \[0, 1, 0\]\]"]
    end
```

Sources: [networkx/convert_matrix.py:882-1040](), [networkx/convert_matrix.py:490-668]()

## NumPy Array Conversions

NetworkX provides functions to convert graphs to and from NumPy arrays.

### to_numpy_array

This function converts a NetworkX graph to a NumPy array representing its adjacency matrix.

```python
to_numpy_array(G, nodelist=None, dtype=None, order=None, 
               multigraph_weight=sum, weight='weight', nonedge=0.0)
```

Key parameters:
- `G`: The NetworkX graph
- `nodelist`: Order of nodes in the matrix (defaults to G.nodes())
- `weight`: Edge attribute to use as weight (defaults to 'weight')
- `multigraph_weight`: Function to reduce multiple edge weights (defaults to sum)

Sources: [networkx/convert_matrix.py:882-1040]()

### from_numpy_array

This function creates a NetworkX graph from a NumPy array representing an adjacency matrix.

```python
from_numpy_array(A, parallel_edges=False, create_using=None, edge_attribute='weight')
```

Key parameters:
- `A`: NumPy array (adjacency matrix)
- `create_using`: Type of graph to create (defaults to nx.Graph)
- `edge_attribute`: Name of edge attribute for values in matrix
- `parallel_edges`: For multigraphs, whether to create parallel edges for integers

Sources: [networkx/tests/test_convert_numpy.py:132-166](), [networkx/convert.py:146-156]()

## SciPy Sparse Array Conversions

For large, sparse graphs, SciPy sparse arrays provide a more memory-efficient representation.

### to_scipy_sparse_array

Converts a NetworkX graph to a SciPy sparse array.

```python
to_scipy_sparse_array(G, nodelist=None, dtype=None, weight='weight', format='csr')
```

Key parameters:
- `G`: The NetworkX graph
- `nodelist`: Order of nodes in the matrix
- `weight`: Edge attribute to use as weight
- `format`: SciPy sparse format ('csr', 'csc', 'coo', etc.)

Sources: [networkx/convert_matrix.py:490-668]()

### from_scipy_sparse_array

Creates a NetworkX graph from a SciPy sparse array.

```python
from_scipy_sparse_array(A, parallel_edges=False, create_using=None, edge_attribute='weight')
```

Key parameters:
- Similar to `from_numpy_array`

Sources: [networkx/convert_matrix.py:777-878](), [networkx/tests/test_convert_scipy.py:212-262](), [networkx/convert.py:160-171]()

## Pandas DataFrame Conversions

NetworkX can convert graphs to and from Pandas DataFrames in two formats: adjacency matrices and edge lists.

```mermaid
flowchart TD
    G["NetworkX Graph"]
    
    subgraph "Pandas DataFrame Representations"
        AdjDF["Adjacency DataFrame\n(2D table with nodes as both\nindex and columns)"]
        EdgeDF["Edge List DataFrame\n(table with source, target,\nand edge attributes as columns)"]
    end
    
    G <-->|"to_pandas_adjacency()\nfrom_pandas_adjacency()"| AdjDF
    G <-->|"to_pandas_edgelist()\nfrom_pandas_edgelist()"| EdgeDF
```

Sources: [networkx/convert_matrix.py:45-216](), [networkx/convert_matrix.py:220-486]()

### Adjacency DataFrame Conversions

#### to_pandas_adjacency

Converts a graph to a Pandas DataFrame representing its adjacency matrix.

```python
to_pandas_adjacency(G, nodelist=None, dtype=None, order=None, 
                    multigraph_weight=sum, weight='weight', nonedge=0.0)
```

The resulting DataFrame has:
- Rows and columns labeled with node identifiers
- Cell values representing edge weights or existence

Sources: [networkx/convert_matrix.py:45-150]()

#### from_pandas_adjacency

Creates a graph from a Pandas DataFrame adjacency matrix.

```python
from_pandas_adjacency(df, create_using=None)
```

The DataFrame must have:
- Identical index and column labels (representing nodes)
- Values representing edge weights or existence

Sources: [networkx/convert_matrix.py:154-216](), [networkx/tests/test_convert_pandas.py:208-242]()

### Edge List DataFrame Conversions

#### to_pandas_edgelist

Converts a graph to a Pandas DataFrame representing an edge list.

```python
to_pandas_edgelist(G, source='source', target='target', 
                   nodelist=None, dtype=None, edge_key=None)
```

The resulting DataFrame has:
- One row per edge
- Columns for source node, target node, and edge attributes
- For multigraphs, optional edge key column

Sources: [networkx/convert_matrix.py:220-308]()

#### from_pandas_edgelist

Creates a graph from a Pandas DataFrame edge list.

```python
from_pandas_edgelist(df, source='source', target='target', 
                     edge_attr=None, create_using=None, edge_key=None)
```

Key parameters:
- `df`: Pandas DataFrame with edge information
- `source`: Column name for source nodes
- `target`: Column name for target nodes
- `edge_attr`: Column name(s) to use as edge attributes
- `edge_key`: For multigraphs, column name to use as edge keys

Sources: [networkx/convert_matrix.py:312-486](), [networkx/tests/test_convert_pandas.py:32-312]()

## Internal Conversion Mechanism

NetworkX provides a unified interface for converting various data structures to graphs via the `to_networkx_graph` function.

```mermaid
flowchart TD
    Input["Input Data\n(Various Formats)"]
    TNX["to_networkx_graph()"]
    G["NetworkX Graph"]
    
    Input --> TNX
    TNX --> G
    
    subgraph "Conversion Handlers"
        direction LR
        NX["NetworkX Graph\nHandler"]
        Dict["Dict of Dicts/Lists\nHandler"]
        Edge["Edge List\nHandler"]
        PandasH["Pandas DataFrame\nHandler"]
        NumPyH["NumPy Array\nHandler"]
        SciPyH["SciPy Sparse Array\nHandler"]
    end
    
    TNX --> NX
    TNX --> Dict
    TNX --> Edge
    TNX --> PandasH
    TNX --> NumPyH
    TNX --> SciPyH
```

Sources: [networkx/convert.py:34-183]()

## Matrix Generation from Attributes

For more advanced matrix representations, NetworkX provides functions to construct matrices based on node and edge attributes.

### attr_matrix

Creates a NumPy array where element (i,j) represents some relationship between node attributes i and j.

```python
attr_matrix(G, edge_attr=None, node_attr=None, normalized=False, 
            rc_order=None, dtype=None, order=None)
```

Sources: [networkx/linalg/attrmatrix.py:147-308]()

### attr_sparse_matrix

Similar to `attr_matrix` but returns a SciPy sparse array.

```python
attr_sparse_matrix(G, edge_attr=None, node_attr=None, normalized=False, 
                   rc_order=None, dtype=None)
```

Sources: [networkx/linalg/attrmatrix.py:312-466]()

## Common Usage Examples

### Basic Conversion Example

```python
import networkx as nx
import numpy as np

# Create a simple graph
G = nx.path_graph(4)

# Convert to NumPy array
A = nx.to_numpy_array(G)
print(A)
# Output:
# [[0. 1. 0. 0.]
#  [1. 0. 1. 0.]
#  [0. 1. 0. 1.]
#  [0. 0. 1. 0.]]

# Convert back to graph
H = nx.from_numpy_array(A)
```

### Weighted Graph Conversion

```python
import networkx as nx
import numpy as np

# Create a weighted graph
G = nx.Graph()
G.add_edge(0, 1, weight=3.0)
G.add_edge(1, 2, weight=7.5)
G.add_edge(2, 0, weight=2.0)

# Convert to NumPy array using weights
A = nx.to_numpy_array(G)
print(A)
# Output:
# [[0.  3.  2. ]
#  [3.  0.  7.5]
#  [2.  7.5 0. ]]
```

### Pandas Conversion Example

```python
import networkx as nx
import pandas as pd

# Create a graph
G = nx.Graph()
G.add_edges_from([(0, 1), (1, 2), (2, 3)])
G.add_edge(0, 2, weight=10, cost=5)

# Convert to Pandas edge list
df = nx.to_pandas_edgelist(G)
print(df)
# Output:
#    source  target  weight
# 0       0       1     1.0
# 1       0       2    10.0
# 2       1       2     1.0
# 3       2       3     1.0

# Convert back to graph
H = nx.from_pandas_edgelist(df, edge_attr=True)
```

## Common Parameters

Several parameters appear consistently across conversion functions:

| Parameter | Description |
|-----------|-------------|
| `nodelist` | Specifies order of nodes in the matrix |
| `weight` | Edge attribute to use for weights (default: 'weight') |
| `dtype` | NumPy data type for the matrix |
| `create_using` | Type of graph to create (e.g., `nx.Graph()`, `nx.DiGraph()`) |
| `edge_attr` | Edge attribute(s) to include in conversion |
| `multigraph_weight` | Function to combine weights for multiple edges |
| `nonedge` | Value to use for non-edges in the matrix (default: 0.0) |

## Performance Considerations

- For large, sparse graphs, use SciPy sparse arrays instead of NumPy arrays
- Converting to/from Pandas DataFrames can be memory-intensive for large graphs
- The `nodelist` parameter can be used to work with subgraphs without creating new graph objects

Sources: [networkx/convert_matrix.py:1041-1157](), [networkx/convert_matrix.py:663-667]()

---

# Page: Graph Generation

# Graph Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/generators.rst](doc/reference/generators.rst)
- [networkx/generators/__init__.py](networkx/generators/__init__.py)
- [networkx/generators/classic.py](networkx/generators/classic.py)
- [networkx/generators/degree_seq.py](networkx/generators/degree_seq.py)
- [networkx/generators/duplication.py](networkx/generators/duplication.py)
- [networkx/generators/geometric.py](networkx/generators/geometric.py)
- [networkx/generators/random_clustered.py](networkx/generators/random_clustered.py)
- [networkx/generators/random_graphs.py](networkx/generators/random_graphs.py)
- [networkx/generators/small.py](networkx/generators/small.py)
- [networkx/generators/tests/test_classic.py](networkx/generators/tests/test_classic.py)
- [networkx/generators/tests/test_degree_seq.py](networkx/generators/tests/test_degree_seq.py)
- [networkx/generators/tests/test_duplication.py](networkx/generators/tests/test_duplication.py)
- [networkx/generators/tests/test_geometric.py](networkx/generators/tests/test_geometric.py)
- [networkx/generators/tests/test_random_graphs.py](networkx/generators/tests/test_random_graphs.py)
- [networkx/generators/tests/test_small.py](networkx/generators/tests/test_small.py)

</details>



NetworkX offers a rich collection of graph generation functions that create various types of networks programmatically. The graph generators in this module provide tools for creating random graphs, classic graph structures, degree-sequence-based graphs, geometric graphs, and numerous other specialized network topologies. These generators serve as building blocks for creating both simple test cases and complex network models used in research and applications.

For information about manipulating existing graphs or understanding graph properties, see [Graph Classes](#2) or [Algorithms](#3).

Sources: [networkx/generators/__init__.py](), [doc/reference/generators.rst]()

## Overview of Graph Generation in NetworkX

NetworkX's graph generation capabilities are organized into several categories. The diagram below illustrates the main types of graph generators available:

```mermaid
flowchart TD
    subgraph GraphGeneration["Graph Generation System"]
        RandomGraphs["Random Graph Generators
        - Erdős-Rényi 
        - Barabási-Albert
        - Watts-Strogatz
        - Random Regular"]
        
        ClassicGraphs["Classic Graph Generators
        - Complete graphs
        - Cycle/Path graphs
        - Trees and meshes
        - Grid structures"]
        
        DegreeSeq["Degree Sequence Generators
        - Configuration model
        - Havel-Hakimi algorithm
        - Expected degree graphs"]
        
        GeometricGraphs["Geometric Graph Generators
        - Random geometric graphs
        - Geographical threshold graphs
        - Waxman graphs"]
        
        SmallGraphs["Named Small Graphs
        - Petersen graph
        - Bull graph
        - Chvátal graph"]
        
        OtherGenerators["Other Specialized Generators
        - Duplication models
        - Random clustered graphs
        - Community-based graphs"]
    end
    
    Output["Generated Graph Objects
    (Graph, DiGraph, MultiGraph, MultiDiGraph)"]
    
    RandomGraphs --> Output
    ClassicGraphs --> Output
    DegreeSeq --> Output
    GeometricGraphs --> Output
    SmallGraphs --> Output
    OtherGenerators --> Output
```

Sources: [networkx/generators/__init__.py](), [networkx/generators/random_graphs.py](), [networkx/generators/classic.py](), [networkx/generators/degree_seq.py](), [networkx/generators/geometric.py](), [networkx/generators/small.py]()

## Common Parameters and Return Types

Most graph generators in NetworkX follow a consistent pattern with common parameters and return values:

| Parameter | Description |
|-----------|-------------|
| `n` | Number of nodes (or an iterable of nodes) |
| `create_using` | Graph constructor (default=nx.Graph) |
| `seed` | Random number generator seed (for stochastic generators) |

Graph generators typically return one of the following graph types:
- `Graph` (default): Undirected graph without parallel edges
- `DiGraph`: Directed graph
- `MultiGraph`: Undirected graph with parallel edges allowed
- `MultiDiGraph`: Directed graph with parallel edges allowed

```mermaid
flowchart LR
    subgraph InputParams["Common Input Parameters"]
        NumberOfNodes["n: Number of nodes"]
        EdgeProbability["p, m: Edge probability/count"]
        CreateUsing["create_using: Graph type"]
        RandomSeed["seed: Random seed"]
        ModelParams["Model-specific parameters"]
    end
    
    subgraph Generator["Graph Generator Function"]
        EmptyGraph["Create empty graph"]
        AddNodes["Add nodes"]
        AddEdges["Add edges according to model"]
        SetAttributes["Set attributes (e.g., positions)"]
    end
    
    subgraph ReturnValue["Return Value"]
        GraphObject["NetworkX Graph Object"]
    end
    
    InputParams --> Generator
    Generator --> ReturnValue
```

Sources: [networkx/generators/random_graphs.py:40-118](), [networkx/generators/classic.py:567-596]()

## Random Graph Generators

Random graph generators create graphs based on stochastic processes. These are useful for modeling complex networks, benchmarking algorithms, and analyzing network properties.

### Erdős-Rényi Models

Erdős-Rényi models create random graphs where edges are added randomly:

- `gnp_random_graph(n, p)`: Each pair of nodes is connected with probability `p`
- `gnm_random_graph(n, m)`: Randomly selects exactly `m` edges
- Aliases: `erdos_renyi_graph` and `binomial_graph`

```python
# Create a random graph with 100 nodes, where each edge exists with 10% probability
G = nx.gnp_random_graph(100, 0.1)

# Create a random graph with 100 nodes and exactly 300 edges
G = nx.gnm_random_graph(100, 300)
```

Sources: [networkx/generators/random_graphs.py:40-182](), [networkx/generators/random_graphs.py:255-309]()

### Small-World Models

Small-world models create graphs with high clustering and short average path lengths:

- `watts_strogatz_graph(n, k, p)`: Creates a ring of `n` nodes, each connected to `k` neighbors, with edge rewiring probability `p`
- `newman_watts_strogatz_graph(n, k, p)`: Variant that adds shortcut edges instead of rewiring
- `connected_watts_strogatz_graph(n, k, p, tries)`: Ensures connectivity

```python
# Create a small-world graph with 100 nodes, 4 nearest neighbors, and 10% rewiring
G = nx.watts_strogatz_graph(100, 4, 0.1)
```

Sources: [networkx/generators/random_graphs.py:314-464](), [networkx/generators/tests/test_random_graphs.py:289-302]()

### Preferential Attachment Models

Preferential attachment models generate scale-free networks where new nodes preferentially connect to existing high-degree nodes:

- `barabasi_albert_graph(n, m)`: Creates a scale-free network using preferential attachment
- `dual_barabasi_albert_graph(n, m1, m2, p)`: Variant with two possible attachment parameters
- `extended_barabasi_albert_graph(n, m, p, q)`: Variant with edge addition and rewiring

```python
# Create a scale-free network with 1000 nodes, each adding 2 edges
G = nx.barabasi_albert_graph(1000, 2)
```

Sources: [networkx/generators/random_graphs.py:660-1002](), [networkx/generators/tests/test_random_graphs.py:175-257]()

### Other Random Models

- `random_regular_graph(d, n)`: Random graph where each node has exactly degree `d`
- `powerlaw_cluster_graph(n, m, p)`: Scale-free network with clustering
- `random_shell_graph(constructor)`: Interconnected groups of varying densities

```python
# Create a 3-regular random graph with 100 nodes
G = nx.random_regular_graph(3, 100)
```

Sources: [networkx/generators/random_graphs.py:525-640](), [networkx/generators/random_graphs.py:1007-1106]()

## Classic Graph Generators

Classic graph generators create standard graph structures and patterns widely used in graph theory and applications.

### Basic Structures

- `empty_graph(n)`: Graph with no edges
- `complete_graph(n)`: Graph where all node pairs are connected
- `cycle_graph(n)`: Circular graph
- `path_graph(n)`: Linear graph
- `star_graph(n)`: Central node connected to all others

```python
# Create a complete graph with 5 nodes
G = nx.complete_graph(5)

# Create a cycle with 10 nodes
G = nx.cycle_graph(10)
```

Sources: [networkx/generators/classic.py:316-480](), [networkx/generators/classic.py:766-789](), [networkx/generators/classic.py:793-817]()

### Tree Structures

- `balanced_tree(r, h)`: Tree where each node has `r` children and height `h`
- `full_rary_tree(r, n)`: r-ary tree with `n` nodes
- `binomial_tree(n)`: Binomial tree of order `n`

```python
# Create a balanced binary tree of height 3
G = nx.balanced_tree(2, 3)
```

Sources: [networkx/generators/classic.py:70-201](), [networkx/generators/classic.py:278-312]()

### Specialized Structures

- `barbell_graph(m1, m2)`: Two complete graphs connected by a path
- `lollipop_graph(m, n)`: Complete graph connected to a path
- `wheel_graph(n)`: Cycle with one central node connected to all others
- `ladder_graph(n)`: Two parallel paths with rungs connecting corresponding nodes

```python
# Create a barbell graph with two complete subgraphs of size 5 connected by a path of length 3
G = nx.barbell_graph(5, 3)
```

Sources: [networkx/generators/classic.py:205-273](), [networkx/generators/classic.py:666-752](), [networkx/generators/classic.py:946-976]()

## Degree-Based Generators

Degree-based generators create graphs starting from prescribed degree sequences.

### Configuration Model

- `configuration_model(deg_sequence)`: Random graph with the specified degree sequence
- `directed_configuration_model(in_degree_sequence, out_degree_sequence)`: Directed variant

```python
# Create a random graph with degrees [3, 3, 3, 3, 2, 2, 2, 1, 1]
G = nx.configuration_model([3, 3, 3, 3, 2, 2, 2, 1, 1])
```

Sources: [networkx/generators/degree_seq.py:56-226](), [networkx/generators/degree_seq.py:229-328]()

### Havel-Hakimi Algorithm

- `havel_hakimi_graph(deg_sequence)`: Deterministic graph based on the Havel-Hakimi algorithm
- `directed_havel_hakimi_graph(in_deg_sequence, out_deg_sequence)`: Directed variant

```python
# Create a graph with degrees [3, 3, 3, 3, 2, 2, 2, 1, 1] using the Havel-Hakimi algorithm
G = nx.havel_hakimi_graph([3, 3, 3, 3, 2, 2, 2, 1, 1])
```

Sources: [networkx/generators/degree_seq.py:442-530](), [networkx/generators/degree_seq.py:535-642]()

### Other Degree-Based Models

- `expected_degree_graph(w)`: Random graph where each node has an expected degree
- `degree_sequence_tree(deg_sequence)`: Tree with the given degree sequence
- `random_degree_sequence_graph(sequence)`: Uniform sample from graphs with degree sequence

```python
# Create a random graph where nodes have expected degrees [8, 7, 6, 5, 4, 3, 2, 1]
G = nx.expected_degree_graph([8, 7, 6, 5, 4, 3, 2, 1])
```

Sources: [networkx/generators/degree_seq.py:333-438](), [networkx/generators/degree_seq.py:646-688](), [networkx/generators/degree_seq.py:693-694]()

## Geometric and Spatial Graphs

Geometric graph generators place nodes in a geometric space and connect them based on spatial relationships.

### Random Geometric Graphs

- `random_geometric_graph(n, radius)`: Connects nodes if their distance is less than radius
- `soft_random_geometric_graph(n, radius, p_dist)`: Connects nodes with probability based on distance
- `thresholded_random_geometric_graph(n, theta, seed)`: Distance threshold varies by node

```python
# Create a random geometric graph with 100 nodes, connecting pairs within distance 0.2
G = nx.random_geometric_graph(100, 0.2)
```

Sources: [networkx/generators/geometric.py:116-205](), [networkx/generators/geometric.py:210-329]()

### Geographical and Waxman Graphs

- `geographical_threshold_graph(n, theta)`: Connection probability based on node weights and distance
- `waxman_graph(n, alpha, beta)`: Connection probability decreases exponentially with distance

```python
# Create a Waxman graph with 100 nodes
G = nx.waxman_graph(100, 0.5, 0.1)
```

Sources: [networkx/generators/geometric.py:334-495](), [networkx/generators/geometric.py:501-757]()

## Generator Workflows

The typical workflow for generating and using graphs in NetworkX involves creating, customizing, and analyzing the generated graphs:

```mermaid
flowchart TD
    SelectGenerator["Select appropriate graph generator"]
    SetParameters["Set parameters (n, p, etc.)"]
    ConfigureType["Configure graph type (create_using)"]
    Generate["Generate graph"]
    Customize["Customize graph (add/remove nodes/edges)"]
    SimplifyIfNeeded["Simplify if needed (remove self-loops, etc.)"]
    Analyze["Analyze graph properties"]
    Visualize["Visualize graph"]
    
    SelectGenerator --> SetParameters
    SetParameters --> ConfigureType
    ConfigureType --> Generate
    Generate --> Customize
    Customize --> SimplifyIfNeeded
    SimplifyIfNeeded --> Analyze
    Analyze --> Visualize
```

Sources: [networkx/generators/random_graphs.py:196-215](), [networkx/generators/degree_seq.py:191-212]()

## Random vs. Deterministic Generators

NetworkX provides both random (stochastic) and deterministic generators:

| Random Generators | Deterministic Generators |
|-------------------|--------------------------|
| `gnp_random_graph` | `complete_graph` |
| `barabasi_albert_graph` | `cycle_graph` |
| `watts_strogatz_graph` | `path_graph` |
| `random_geometric_graph` | `star_graph` |
| `configuration_model` | `havel_hakimi_graph` |

Random generators accept a `seed` parameter for reproducibility:

```python
# Create the same random graph twice by using the same seed
G1 = nx.gnp_random_graph(100, 0.1, seed=42)
G2 = nx.gnp_random_graph(100, 0.1, seed=42)
# G1 and G2 will be identical
```

Sources: [networkx/generators/random_graphs.py:40-42](), [networkx/generators/random_graphs.py:121-122](), [networkx/generators/classic.py:316-317]()

## Common Graph Characteristics by Generator Type

Different generators produce graphs with distinctive structural characteristics:

| Generator Type | Typical Properties |
|----------------|---------------------|
| Erdős-Rényi | Random structure, Poisson degree distribution, low clustering |
| Barabási-Albert | Scale-free, power-law degree distribution, hub nodes |
| Watts-Strogatz | Small-world properties, high clustering, low average path length |
| Geometric | Spatial constraints, high clustering, moderate path length |
| k-Regular | Uniform degree, potentially high symmetry |
| Complete | Maximum connectivity, minimum path length |
| Trees | No cycles, exactly n-1 edges for n nodes |

Sources: [networkx/generators/random_graphs.py:151-165](), [networkx/generators/random_graphs.py:395-424](), [networkx/generators/random_graphs.py:695-697]()

## Creating and Modifying Generated Graphs

All generators accept a `create_using` parameter to specify the graph type:

```python
# Create a directed random graph
G = nx.gnp_random_graph(100, 0.1, create_using=nx.DiGraph)

# Create a multigraph version of a complete graph
G = nx.complete_graph(5, create_using=nx.MultiGraph)
```

Sometimes generated graphs have unwanted features (like self-loops or parallel edges) that need to be removed:

```python
# Generate a configuration model graph
G = nx.configuration_model([3, 3, 3, 3, 2, 2, 2, 1, 1])

# Remove self-loops
G.remove_edges_from(nx.selfloop_edges(G))

# Convert to simple graph (removes parallel edges)
G = nx.Graph(G)
```

Sources: [networkx/generators/random_graphs.py:83-84](), [networkx/generators/random_graphs.py:167-184](), [networkx/generators/degree_seq.py:208-213](), [networkx/generators/classic.py:649-662]()

## Conclusion

NetworkX provides a comprehensive suite of graph generators that can create a wide range of network structures, from simple deterministic graphs to complex random networks. These generators serve as the foundation for network analysis, algorithm testing, and modeling of real-world phenomena.

When selecting a generator, consider the structural properties you need (connectivity patterns, degree distribution, clustering, etc.) and whether you need deterministic or stochastic behavior. Most generators allow customization via parameters and the `create_using` argument to fit specific requirements.

For working with graphs after generation, see the [Graph Classes](#2) page for manipulation methods and the [Algorithms](#3) page for analysis tools.

---

# Page: Random Graph Generators

# Random Graph Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/generators.rst](doc/reference/generators.rst)
- [networkx/generators/__init__.py](networkx/generators/__init__.py)
- [networkx/generators/classic.py](networkx/generators/classic.py)
- [networkx/generators/degree_seq.py](networkx/generators/degree_seq.py)
- [networkx/generators/duplication.py](networkx/generators/duplication.py)
- [networkx/generators/geometric.py](networkx/generators/geometric.py)
- [networkx/generators/random_clustered.py](networkx/generators/random_clustered.py)
- [networkx/generators/random_graphs.py](networkx/generators/random_graphs.py)
- [networkx/generators/small.py](networkx/generators/small.py)
- [networkx/generators/tests/test_classic.py](networkx/generators/tests/test_classic.py)
- [networkx/generators/tests/test_degree_seq.py](networkx/generators/tests/test_degree_seq.py)
- [networkx/generators/tests/test_duplication.py](networkx/generators/tests/test_duplication.py)
- [networkx/generators/tests/test_geometric.py](networkx/generators/tests/test_geometric.py)
- [networkx/generators/tests/test_random_graphs.py](networkx/generators/tests/test_random_graphs.py)
- [networkx/generators/tests/test_small.py](networkx/generators/tests/test_small.py)

</details>



This page documents the random graph generators in NetworkX, which create graphs using various randomized algorithms and probability models. These generators are essential for simulating networks with specific structural properties, testing algorithms, and modeling real-world phenomena. For deterministic graph generators like classic graphs or complete graphs, see [Classic Graph Generators](#6.2).

## Overview

NetworkX provides various algorithms to generate random graphs with different characteristics. These generators are grouped into several categories based on their underlying models:

```mermaid
graph TD
    subgraph "Random Graph Models"
        ER["Erdős-Rényi Models"]
        SW["Small-World Models"]
        SF["Scale-Free Models"]
        RG["Random Geometric"]
        RD["Random Degree-Based"]
        RM["Random Miscellaneous"]
    end

    ER --> ER_GNP["G(n,p) Models<br>- gnp_random_graph<br>- fast_gnp_random_graph<br>- erdos_renyi_graph<br>- binomial_graph"]
    ER --> ER_GNM["G(n,m) Models<br>- gnm_random_graph<br>- dense_gnm_random_graph"]
    
    SW --> WS["Watts-Strogatz<br>- watts_strogatz_graph<br>- connected_watts_strogatz_graph"]
    SW --> NWS["Newman-Watts-Strogatz<br>- newman_watts_strogatz_graph"]
    
    SF --> BA["Barabási-Albert<br>- barabasi_albert_graph"]
    SF --> BA_VAR["BA Variants<br>- dual_barabasi_albert_graph<br>- extended_barabasi_albert_graph<br>- powerlaw_cluster_graph"]
    
    RG --> RGG["Random Geometric<br>- random_geometric_graph"]
    
    RD --> RRG["Regular Graphs<br>- random_regular_graph"]
    RD --> RDSG["Degree Sequence<br>- configuration_model"]
    
    RM --> RSG["Random Shell<br>- random_shell_graph"]
    RM --> RLG["Random Lobster<br>- random_lobster"]
    RM --> RPTG["Random Powerlaw Tree<br>- random_powerlaw_tree"]
    RM --> RKG["Random Kernel<br>- random_kernel_graph"]
```

Sources: 
- [networkx/generators/random_graphs.py:1-1000]()
- [networkx/generators/geometric.py:1-100]()
- [networkx/generators/degree_seq.py:1-150]()

## Common Features

All random graph generators in NetworkX share some common features:

1. **Random Seed Control**: Each generator accepts a `seed` parameter to control randomization, enabling reproducible results.
2. **Graph Type Control**: Most generators accept a `create_using` parameter to specify the output graph type.
3. **Decorator Usage**: Most generators use the `@py_random_state` decorator to handle random state and the `@nx._dispatchable` decorator for dispatch functionality.

Sources:
- [networkx/generators/random_graphs.py:40-42]()
- [networkx/generators/random_graphs.py:121-123]()

## Erdős-Rényi Random Graphs

Erdős-Rényi models are the most basic random graph models, based on either fixed probability for each edge (G(n,p)) or fixed number of edges (G(n,m)).

### G(n,p) Models

The G(n,p) model creates a graph with n nodes, and each possible edge is included with probability p, independent of all other edges.

```mermaid
flowchart LR
    subgraph "G(n,p) Model Process"
        start["Start with n<br>isolated nodes"] --> edge["For each node pair i,j"]
        edge --> prob{"Random < p?"}
        prob -->|"Yes"| add["Add edge (i,j)"]
        prob -->|"No"| skip["Skip pair"]
        add --> next["Next pair"]
        skip --> next
        next --> edge
    end
```

#### Key Functions

- **`gnp_random_graph(n, p, seed=None, directed=False)`**: Creates a G(n,p) random graph where each edge has probability p of being created.
- **`fast_gnp_random_graph(n, p, seed=None, directed=False)`**: A faster implementation for sparse graphs (when p is small).
- **`erdos_renyi_graph`** and **`binomial_graph`**: Aliases for `gnp_random_graph`.

#### Implementation Notes

The algorithm for `fast_gnp_random_graph` runs in O(n + m) time, where m is the expected number of edges, making it more efficient for sparse graphs. The standard `gnp_random_graph` runs in O(n²) time.

Sources:
- [networkx/generators/random_graphs.py:40-118]()
- [networkx/generators/random_graphs.py:121-182]()
- [networkx/generators/random_graphs.py:184-188]()

### G(n,m) Models

The G(n,m) model creates a graph with n nodes and exactly m randomly placed edges.

```mermaid
flowchart LR
    subgraph "G(n,m) Model Process"
        start["Start with n<br>isolated nodes"] --> edge["Add m random edges"]
        edge --> dense{"Is graph<br>dense?"}
        dense -->|"Yes"| denseAlg["Use dense algorithm<br>(edge removal)"]
        dense -->|"No"| sparseAlg["Use sparse algorithm<br>(edge addition)"]
    end
```

#### Key Functions

- **`gnm_random_graph(n, m, seed=None, directed=False)`**: Creates a G(n,m) random graph with exactly m edges randomly distributed.
- **`dense_gnm_random_graph(n, m, seed=None)`**: An alternative algorithm that is faster for dense graphs.

#### Implementation Notes

The `dense_gnm_random_graph` algorithm is based on Knuth's Algorithm S (selection sampling) and performs better when the graph is dense (many edges). The standard `gnm_random_graph` is more appropriate for sparse graphs.

Sources:
- [networkx/generators/random_graphs.py:190-253]()
- [networkx/generators/random_graphs.py:255-309]()

## Small-World Networks

Small-world networks model the "six degrees of separation" phenomenon with high clustering and short average path lengths.

```mermaid
flowchart TD
    subgraph "Small-World Model Process"
        start["Create ring of n nodes<br>with k nearest neighbors"] 
        rewire["For each edge (u,v)"]
        prob{"Random < p?"}
        keep["Keep edge"]
        remove["Remove edge (u,v)<br>Add edge (u,w) to<br>random node w"]
        
        start --> rewire
        rewire --> prob
        prob -->|"No"| keep
        prob -->|"Yes"| remove
        keep --> next["Next edge"]
        remove --> next
        next --> rewire
    end
```

### Key Functions

- **`watts_strogatz_graph(n, k, p, seed=None)`**: Creates a Watts-Strogatz small-world graph with n nodes, each connected to k nearest neighbors, and with rewiring probability p.
- **`connected_watts_strogatz_graph(n, k, p, tries=100, seed=None)`**: Ensures the resulting graph is connected by repeatedly generating graphs until a connected one is found.
- **`newman_watts_strogatz_graph(n, k, p, seed=None)`**: A variation that adds edges rather than rewiring them.

### Implementation Notes

In the Watts-Strogatz model, each node is first connected to its k nearest neighbors in a ring topology. Then, with probability p, edges are "rewired" by replacing an edge (u,v) with (u,w) where w is randomly chosen. 

The Newman-Watts-Strogatz variant doesn't remove edges; it only adds shortcuts, ensuring the graph remains connected.

Sources:
- [networkx/generators/random_graphs.py:312-384]()
- [networkx/generators/random_graphs.py:387-464]()
- [networkx/generators/random_graphs.py:467-520]()

## Scale-Free Networks

Scale-free networks have degree distributions that follow a power law, and are often modeled using preferential attachment mechanisms.

```mermaid
flowchart TD
    subgraph "Barabási-Albert Process"
        start["Start with initial<br>small graph"] 
        addnode["Add new node"]
        connect["Connect to m existing<br>nodes with preferential<br>attachment"]
        
        start --> addnode
        addnode --> connect
        connect --> more{"More nodes<br>to add?"}
        more -->|"Yes"| addnode
        more -->|"No"| finish["Finish"]
    end
```

### Key Functions

- **`barabasi_albert_graph(n, m, seed=None, initial_graph=None)`**: Implements the Barabási-Albert preferential attachment model. Starts with a small graph and adds nodes, each connecting to m existing nodes with probability proportional to their degree.
- **`dual_barabasi_albert_graph(n, m1, m2, p, seed=None, initial_graph=None)`**: A variation that attaches new nodes with either m1 edges (probability p) or m2 edges (probability 1-p).
- **`extended_barabasi_albert_graph(n, m, p, q, seed=None)`**: Further extends the model with edge addition and rewiring.
- **`powerlaw_cluster_graph(n, m, p, seed=None)`**: Creates a graph with powerlaw degree distribution and approximate average clustering.

### Implementation Notes

The Barabási-Albert model creates scale-free networks through a "rich get richer" mechanism. Each new node is more likely to connect to existing nodes with high degree, leading to hub formation.

The dual and extended versions add more parameters to control the network formation process, allowing for a wider range of structures.

Sources:
- [networkx/generators/random_graphs.py:658-731]()
- [networkx/generators/random_graphs.py:734-836]()
- [networkx/generators/random_graphs.py:839-1002]()
- [networkx/generators/random_graphs.py:1005-1078]()

## Random Regular Graphs

Random regular graphs have all nodes with the same degree.

```mermaid
flowchart TD
    subgraph "Random Regular Graph Process"
        start["Create n nodes<br>each with d stubs"] 
        connect["Randomly connect<br>stubs in pairs"]
        check{"Valid<br>connections?"}
        restart["Restart process"]
        
        start --> connect
        connect --> check
        check -->|"No"| restart
        restart --> start
        check -->|"Yes"| finish["Return graph"]
    end
```

### Key Function

- **`random_regular_graph(d, n, seed=None)`**: Creates a random d-regular graph with n nodes, where each node has exactly d neighbors.

### Implementation Notes

Creating random regular graphs involves a matching process for "stubs" (half-edges). The algorithm tries to connect these stubs randomly while avoiding self-loops and parallel edges, potentially restarting if it reaches an invalid state.

Sources:
- [networkx/generators/random_graphs.py:523-640]()

## Other Random Graph Models

NetworkX includes several other specialized random graph generators:

### Random Trees and Tree-like Graphs

- **`random_lobster(n, p1, p2, seed=None)`**: Creates a random lobster graph (a tree with a "spine" path where all other nodes are at most 2 edges away).
- **`random_powerlaw_tree(n, gamma, seed=None, tries=100)`**: Creates a random tree with a power-law degree distribution.
- **`random_powerlaw_tree_sequence(n, gamma, seed=None, tries=100)`**: Creates a degree sequence for a power-law tree.

### Random Graphs with Specific Structures

- **`random_shell_graph(constructor, seed=None)`**: Creates a random graph with a shell structure defined by the constructor.
- **`random_kernel_graph(n, kernel_integral, kernel_root, seed=None)`**: Uses a probability kernel function to determine edge creation.

Sources:
- [networkx/generators/random_graphs.py:1200-1300]()
- [networkx/generators/random_graphs.py:1400-1500]()
- [networkx/generators/random_graphs.py:1600-1700]()

## Random Geometric Graphs

Random geometric graphs place nodes randomly in a geometric space and connect nodes based on their distance.

```mermaid
flowchart TD
    subgraph "Random Geometric Graph Process"
        start["Place n nodes at<br>random positions<br>in unit space"] 
        connect["Connect nodes if<br>distance <= radius"]
        
        start --> connect
        connect --> finish["Return graph"]
    end
```

### Key Functions

- **`random_geometric_graph(n, radius, dim=2, pos=None, p=2, seed=None)`**: Places n nodes randomly in a unit cube and connects nodes if their distance is less than radius.
- **`soft_random_geometric_graph(n, radius, dim=2, pos=None, p=2, p_dist=None, seed=None)`**: Similar to random_geometric_graph but edge creation is probabilistic based on distance.

Sources:
- [networkx/generators/geometric.py:116-205]()
- [networkx/generators/geometric.py:210-329]()

## Degree-Based Random Graphs

These generators create random graphs where the degree sequence is specified.

```mermaid
flowchart TD
    subgraph "Configuration Model Process"
        start["Create nodes with<br>specified degrees<br>as 'stubs'"] 
        shuffle["Shuffle stubs"]
        connect["Connect pairs<br>of stubs"]
        
        start --> shuffle
        shuffle --> connect
        connect --> finish["Return graph"]
    end
```

### Key Functions

- **`configuration_model(deg_sequence, create_using=None, seed=None)`**: Creates a random graph with the given degree sequence using the configuration model.
- **`expected_degree_graph(w, seed=None, selfloops=True)`**: Creates a random graph with expected degrees following the given weights.
- **`random_degree_sequence_graph(sequence, seed=None, tries=10)`**: Creates a simple graph with the given degree sequence.

### Implementation Notes

The configuration model connects "stubs" (half-edges) randomly, which can create self-loops and parallel edges. If a simple graph is needed, additional processing may be required.

Sources:
- [networkx/generators/degree_seq.py:127-226]()
- [networkx/generators/degree_seq.py:333-412]()
- [networkx/generators/degree_seq.py:694-738]()

## Usage Examples and Common Patterns

### Basic Usage Pattern

The typical usage pattern for random graph generators is:

```python
# Create a random graph with specific parameters
G = nx.random_graph_function(n, parameter, seed=42)

# Analyze or visualize the graph
avg_clustering = nx.average_clustering(G)
avg_path_length = nx.average_shortest_path_length(G)
nx.draw(G)
```

### Comparison of Common Random Graph Models

| Model | Function | Key Properties | Typical Applications |
|-------|----------|----------------|----------------------|
| Erdős-Rényi | `gnp_random_graph` | Random connections, Poisson degree distribution | Null models, theoretical analysis |
| Watts-Strogatz | `watts_strogatz_graph` | Small-world properties, high clustering | Social networks, neural networks |
| Barabási-Albert | `barabasi_albert_graph` | Scale-free, power-law degree distribution | Internet, citation networks, biological networks |
| Random Geometric | `random_geometric_graph` | Spatial dependencies | Wireless networks, epidemiology |
| Configuration Model | `configuration_model` | Custom degree distributions | Testing degree-based algorithms, replicating empirical degree sequences |

### Controlling the Output Graph Type

Most generators accept a `create_using` parameter to specify the output graph type:

```python
# Create a directed random graph
G = nx.gnp_random_graph(100, 0.1, directed=True)

# Create a multigraph variant
G = nx.barabasi_albert_graph(100, 2, create_using=nx.MultiGraph())
```

## Implementation Architecture

The random graph generators are implemented using common patterns:

```mermaid
classDiagram
    class RandomGraphGenerator {
        +generate(parameters)
        -_create_empty_graph()
        -_add_edges()
    }
    
    class ErdosRenyiGenerator {
        +gnp_random_graph()
        +fast_gnp_random_graph()
        +gnm_random_graph()
    }
    
    class SmallWorldGenerator {
        +watts_strogatz_graph()
        +newman_watts_strogatz_graph()
        +connected_watts_strogatz_graph()
    }
    
    class ScaleFreeGenerator {
        +barabasi_albert_graph()
        +dual_barabasi_albert_graph()
        +extended_barabasi_albert_graph()
    }
    
    RandomGraphGenerator <|-- ErdosRenyiGenerator
    RandomGraphGenerator <|-- SmallWorldGenerator
    RandomGraphGenerator <|-- ScaleFreeGenerator
```

### Common Implementation Patterns

1. **Parameter validation**: Check for valid parameter ranges (probabilities between 0 and 1, etc.)
2. **Graph initialization**: Create an empty graph using `empty_graph` or `create_using`
3. **Random edge generation**: Use the provided random seed consistently
4. **Special cases handling**: Optimize for edge cases (p=0, p=1, etc.)

Sources:
- [networkx/generators/random_graphs.py:40-100]()
- [networkx/generators/random_graphs.py:200-250]()
- [networkx/generators/random_graphs.py:400-450]()

## Best Practices

1. **Always specify a seed for reproducibility** when using random graph generators in research or testing.
2. **Consider graph density** when choosing between different implementations (e.g., `fast_gnp_random_graph` vs. `gnp_random_graph`).
3. **Check for the desired properties** after generation, as some algorithms might create self-loops or parallel edges.
4. **For large graphs**, be aware of memory limitations and algorithm complexity.
5. **When converting to simple graphs**, be aware that removing self-loops and parallel edges may alter the desired degree sequence.

Sources:
- [networkx/generators/random_graphs.py:1-50]()
- [networkx/generators/tests/test_random_graphs.py:1-50]()

---

# Page: Classic Graph Generators

# Classic Graph Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/generators.rst](doc/reference/generators.rst)
- [networkx/generators/__init__.py](networkx/generators/__init__.py)
- [networkx/generators/classic.py](networkx/generators/classic.py)
- [networkx/generators/degree_seq.py](networkx/generators/degree_seq.py)
- [networkx/generators/duplication.py](networkx/generators/duplication.py)
- [networkx/generators/geometric.py](networkx/generators/geometric.py)
- [networkx/generators/random_clustered.py](networkx/generators/random_clustered.py)
- [networkx/generators/random_graphs.py](networkx/generators/random_graphs.py)
- [networkx/generators/small.py](networkx/generators/small.py)
- [networkx/generators/tests/test_classic.py](networkx/generators/tests/test_classic.py)
- [networkx/generators/tests/test_degree_seq.py](networkx/generators/tests/test_degree_seq.py)
- [networkx/generators/tests/test_duplication.py](networkx/generators/tests/test_duplication.py)
- [networkx/generators/tests/test_geometric.py](networkx/generators/tests/test_geometric.py)
- [networkx/generators/tests/test_random_graphs.py](networkx/generators/tests/test_random_graphs.py)
- [networkx/generators/tests/test_small.py](networkx/generators/tests/test_small.py)

</details>



This page documents the classic graph generators in NetworkX, which create deterministic graph structures with well-defined mathematical properties. These generators produce standard graph types that form the building blocks for more complex networks and algorithms.

For random graph generators, see [Random Graph Generators](#6.1). For generators based on degree sequences, see [Degree-Based Generators](#6.3).

## Overview

Classic graph generators create graph structures that are well-studied in graph theory. Unlike random graph generators, classic graph generators produce deterministic graphs with predictable structures and properties. These graphs are often used as test cases for algorithms, as building blocks for more complex networks, or as models for specific real-world networks.

```mermaid
graph TD
    subgraph "Classic Graph Generators"
        Complete["Complete Graph Families
        complete_graph
        complete_multipartite_graph"]
        
        Tree["Tree Structures
        balanced_tree
        full_rary_tree
        binomial_tree"]
        
        Path["Path-based
        path_graph
        cycle_graph
        ladder_graph
        circular_ladder_graph"]
        
        Hybrid["Hybrid Structures
        barbell_graph
        lollipop_graph
        tadpole_graph
        wheel_graph"]
        
        Special["Special Structures
        kneser_graph
        turan_graph
        circulant_graph
        dorogovtsev_goltsev_mendes_graph"]
        
        Empty["Empty Graphs
        empty_graph
        null_graph
        trivial_graph"]
    end
```

Sources: [networkx/generators/classic.py:1-1000](), [doc/reference/generators.rst:20-47]()

## Core Implementation Pattern

Most classic graph generators follow a similar implementation pattern:

1. Take parameters defining the structure (like number of nodes, branching factor, etc.)
2. Create an empty graph using the specified graph type
3. Add edges according to the mathematical definition of the graph
4. Return the completed graph

```mermaid
flowchart LR
    Parameters["Input Parameters
    (size, structure parameters)"]
    
    EmptyGraph["Create empty graph
    (empty_graph function)"]
    
    AddEdges["Add edges according to
    graph definition"]
    
    ReturnGraph["Return completed graph"]
    
    Parameters --> EmptyGraph --> AddEdges --> ReturnGraph
    
    subgraph "Common Arguments"
        CreateUsing["create_using (graph type)"]
        NodeLabels["Nodes (integer or iterable)"]
    end
    
    CreateUsing --> EmptyGraph
    NodeLabels --> EmptyGraph
```

Sources: [networkx/generators/classic.py:50-120](), [networkx/generators/classic.py:560-662]()

## Complete Graph Families

Complete graphs are fully connected graphs where every node is connected to every other node.

### Complete Graph

The complete graph `K_n` has n nodes with edges between all pairs of nodes.

```python
G = nx.complete_graph(5)  # Complete graph with 5 nodes
```

### Complete Multipartite Graph

A complete multipartite graph has its nodes divided into partitions, with edges connecting nodes in different partitions.

```python
G = nx.complete_multipartite_graph(3, 4, 5)  # 3 partitions with 3, 4, and 5 nodes
```

```mermaid
graph TD
    subgraph "Complete Graph K_5"
        A0 --- A1
        A0 --- A2
        A0 --- A3
        A0 --- A4
        A1 --- A2
        A1 --- A3
        A1 --- A4
        A2 --- A3
        A2 --- A4
        A3 --- A4
    end

    subgraph "Complete Bipartite Graph K_3,2"
        B0 --- B3
        B0 --- B4
        B1 --- B3
        B1 --- B4
        B2 --- B3
        B2 --- B4
    end
```

Sources: [networkx/generators/classic.py:315-360](), [networkx/generators/classic.py:980-999]()

## Tree Structures

### Balanced Tree

A balanced tree where each non-leaf node has exactly `r` children and all leaves are at the same distance `h` from the root.

```python
G = nx.balanced_tree(r=2, h=3)  # Binary tree of height 3
```

### Full r-ary Tree

A tree where all non-leaf nodes have exactly `r` children.

```python
G = nx.full_rary_tree(r=3, n=13)  # 3-ary tree with 13 nodes
```

### Binomial Tree

A recursively defined tree structure where a binomial tree of order k consists of two binomial trees of order k-1 with the root of one connected to the root of the other.

```python
G = nx.binomial_tree(n=4)  # Binomial tree of order 4
```

```mermaid
graph TD
    subgraph "Balanced Binary Tree (r=2, h=2)"
        R["0 (root)"] --- A["1"]
        R --- B["2"]
        A --- C["3"]
        A --- D["4"]
        B --- E["5"]
        B --- F["6"]
    end

    subgraph "Binomial Tree (n=3)"
        BT0["0"] --- BT1["1"]
        BT0 --- BT2["2"]
        BT0 --- BT4["4"]
        BT1 --- BT3["3"]
        BT2 --- BT6["6"]
        BT4 --- BT5["5"]
        BT4 --- BT7["7"]
    end
```

Sources: [networkx/generators/classic.py:155-201](), [networkx/generators/classic.py:70-104](), [networkx/generators/classic.py:278-312]()

## Path-based Structures

### Path Graph

A simple path graph with `n` nodes in sequence.

```python
G = nx.path_graph(5)  # Path with 5 nodes
```

### Cycle Graph

A cycle graph with `n` nodes in a ring.

```python
G = nx.cycle_graph(5)  # Cycle with 5 nodes
```

### Ladder Graph

Two path graphs with corresponding nodes connected.

```python
G = nx.ladder_graph(5)  # Ladder with 5 rungs (10 nodes total)
```

### Circular Ladder Graph

A ladder graph with the ends connected to form two concentric cycles.

```python
G = nx.circular_ladder_graph(5)  # Circular ladder with 5 rungs
```

```mermaid
graph TD
    subgraph "Path Graph (n=5)"
        P0 --- P1 --- P2 --- P3 --- P4
    end

    subgraph "Cycle Graph (n=5)"
        C0 --- C1
        C1 --- C2
        C2 --- C3
        C3 --- C4
        C4 --- C0
    end

    subgraph "Ladder Graph (n=4)"
        L0 --- L1 --- L2 --- L3
        L4 --- L5 --- L6 --- L7
        L0 --- L4
        L1 --- L5
        L2 --- L6
        L3 --- L7
    end
```

Sources: [networkx/generators/classic.py:768-789](), [networkx/generators/classic.py:459-487](), [networkx/generators/classic.py:666-685](), [networkx/generators/classic.py:364-380]()

## Hybrid Structures

### Barbell Graph

Two complete graphs connected by a path.

```python
G = nx.barbell_graph(m1=3, m2=2)  # Two K_3 graphs connected by a path of length 2
```

### Lollipop Graph

A complete graph connected to a path.

```python
G = nx.lollipop_graph(m=4, n=3)  # K_4 connected to a path of length 3
```

### Tadpole Graph (Dragon Graph)

A cycle connected to a path.

```python
G = nx.tadpole_graph(m=5, n=2)  # Cycle of size 5 connected to a path of length 2
```

### Wheel Graph

A single hub node connected to all nodes of a cycle.

```python
G = nx.wheel_graph(n=6)  # A center node connected to a cycle of 5 nodes
```

```mermaid
graph TD
    subgraph "Barbell Graph (m1=3, m2=2)"
        B0 --- B1
        B0 --- B2
        B1 --- B2
        B2 --- B3
        B3 --- B4
        B4 --- B5
        B5 --- B6
        B5 --- B7
        B6 --- B7
    end

    subgraph "Lollipop Graph (m=3, n=2)"
        L0 --- L1
        L0 --- L2
        L1 --- L2
        L2 --- L3
        L3 --- L4
    end

    subgraph "Wheel Graph (n=6)"
        W0 --- W1
        W0 --- W2
        W0 --- W3
        W0 --- W4
        W0 --- W5
        W1 --- W2
        W2 --- W3
        W3 --- W4
        W4 --- W5
        W5 --- W1
    end
```

Sources: [networkx/generators/classic.py:205-273](), [networkx/generators/classic.py:690-752](), [networkx/generators/classic.py:833-890](), [networkx/generators/classic.py:946-977]()

## Special Structures

### Circulant Graph

A graph where node i is connected to nodes (i ± j) mod n for each j in a list of offsets.

```python
G = nx.circulant_graph(n=5, offsets=[1, 2])  # 5-node graph with connections at offsets 1 and 2
```

### Dorogovtsev-Goltsev-Mendes Graph

A hierarchically constructed scale-free graph.

```python
G = nx.dorogovtsev_goltsev_mendes_graph(n=3)  # DGM graph of generation 3
```

### Kneser Graph

A graph whose nodes are k-element subsets of an n-element set, with edges connecting disjoint subsets.

```python
G = nx.kneser_graph(n=5, k=2)  # Kneser graph with parameters n=5, k=2
```

### Turan Graph

A complete multipartite graph with r partitions of roughly equal size.

```python
G = nx.turan_graph(n=10, r=3)  # Turan graph with 10 nodes in 3 partitions
```

```mermaid
graph TD
    subgraph "Circulant Graph C_6(1,2)"
        Cr0 --- Cr1
        Cr0 --- Cr2
        Cr0 --- Cr5
        Cr0 --- Cr4
        Cr1 --- Cr2
        Cr1 --- Cr3
        Cr1 --- Cr5
        Cr2 --- Cr3
        Cr2 --- Cr4
        Cr3 --- Cr4
        Cr3 --- Cr5
        Cr4 --- Cr5
    end

    subgraph "Dorogovtsev-Goltsev-Mendes (n=2)"
        D0 --- D1
        D0 --- D2
        D1 --- D2
        D0 --- D3
        D1 --- D4
        D2 --- D5
        D3 --- D4
        D3 --- D5
        D4 --- D5
    end
```

Sources: [networkx/generators/classic.py:384-456](), [networkx/generators/classic.py:492-563](), [networkx/generators/classic.py:108-151](), [networkx/generators/classic.py:907-941]()

## Empty Graphs

### Empty Graph

A graph with n nodes but no edges.

```python
G = nx.empty_graph(n=5)  # 5 isolated nodes
```

### Null Graph

A graph with no nodes and no edges.

```python
G = nx.null_graph()  # Empty graph with no nodes
```

### Trivial Graph

A graph with a single node and no edges.

```python
G = nx.trivial_graph()  # Graph with one node
```

```mermaid
graph TD
    subgraph "Empty Graph (n=5)"
        E0
        E1
        E2
        E3
        E4
    end

    subgraph "Null Graph"
        %% No nodes
    end

    subgraph "Trivial Graph"
        T0
    end
```

Sources: [networkx/generators/classic.py:568-662](), [networkx/generators/classic.py:756-763](), [networkx/generators/classic.py:894-903]()

## Implementation and Usage Notes

### Common Parameters

Most classic graph generators accept the following parameters:

1. `n` - Number of nodes (or specific parameters defining size)
2. `create_using` - Graph type to create (default is `nx.Graph`)

Additionally, many generators support specifying nodes as:
- An integer (generating nodes 0 to n-1)
- An iterable of node labels

### Directed Graph Support

Most classic graph generators raise a `NetworkXError` when attempting to create a directed version, as many classic graph structures are inherently undirected. Notable exceptions include:

- `empty_graph`
- `path_graph`
- `complete_graph`

### Usage Examples

Here are some common usage patterns:

```python
# Basic usage
G = nx.complete_graph(5)                      # Complete graph with 5 nodes
G = nx.path_graph(10)                         # Path with 10 nodes
G = nx.cycle_graph(7)                         # Cycle with 7 nodes

# Custom node labels
G = nx.complete_graph("ABCDE")                # Complete graph with nodes labeled A, B, C, D, E
G = nx.path_graph(["user1", "user2", "user3"]) # Path with custom node labels

# Specifying graph type
G = nx.complete_graph(5, create_using=nx.DiGraph())  # Directed complete graph
```

Sources: [networkx/generators/classic.py:315-360](), [networkx/generators/classic.py:768-789](), [networkx/generators/classic.py:459-487](), [networkx/generators/tests/test_classic.py:147-183](), [networkx/generators/tests/test_classic.py:405-437]()

## Relationship to Other Graph Types

Classic graphs often serve as building blocks for more complex graph generators:

```mermaid
flowchart TD
    subgraph "Classic Graphs"
        Complete["complete_graph()"]
        Empty["empty_graph()"]
        Star["star_graph()"]
        Path["path_graph()"]
        Cycle["cycle_graph()"]
    end
    
    subgraph "Random Graphs"
        Barabasi["barabasi_albert_graph()"]
        WattsStrogatz["watts_strogatz_graph()"]
        RandomRegular["random_regular_graph()"]
    end
    
    subgraph "Community Graphs"
        LFR["LFR_benchmark_graph()"]
        Caveman["caveman_graph()"]
    end
    
    Empty --> Barabasi
    Star --> Barabasi
    
    Cycle --> WattsStrogatz
    
    Complete --> RandomRegular
    Empty --> RandomRegular
    
    Complete --> LFR
    Complete --> Caveman
```

Sources: [networkx/generators/random_graphs.py:660-731](), [networkx/generators/random_graphs.py:387-464](), [networkx/generators/random_graphs.py:525-640]()

## Performance Considerations

- Most classic graph generators have predictable time complexity based on the number of nodes and edges
- For very large graphs, generators that add edges one-by-one can be slower than those using batch edge creation
- Some generators have optimized implementations for special cases (e.g., `complete_graph` for specific values of n)

Sources: [networkx/generators/classic.py:315-360](), [networkx/generators/classic.py:459-487]()

---

# Page: Degree-Based Generators

# Degree-Based Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reference/generators.rst](doc/reference/generators.rst)
- [networkx/generators/__init__.py](networkx/generators/__init__.py)
- [networkx/generators/classic.py](networkx/generators/classic.py)
- [networkx/generators/degree_seq.py](networkx/generators/degree_seq.py)
- [networkx/generators/duplication.py](networkx/generators/duplication.py)
- [networkx/generators/geometric.py](networkx/generators/geometric.py)
- [networkx/generators/random_clustered.py](networkx/generators/random_clustered.py)
- [networkx/generators/random_graphs.py](networkx/generators/random_graphs.py)
- [networkx/generators/small.py](networkx/generators/small.py)
- [networkx/generators/tests/test_classic.py](networkx/generators/tests/test_classic.py)
- [networkx/generators/tests/test_degree_seq.py](networkx/generators/tests/test_degree_seq.py)
- [networkx/generators/tests/test_duplication.py](networkx/generators/tests/test_duplication.py)
- [networkx/generators/tests/test_geometric.py](networkx/generators/tests/test_geometric.py)
- [networkx/generators/tests/test_random_graphs.py](networkx/generators/tests/test_random_graphs.py)
- [networkx/generators/tests/test_small.py](networkx/generators/tests/test_small.py)

</details>



Degree-based generators are specialized graph generators that create graphs based on node degree specifications. Rather than specifying exact edge connections, these generators allow creating graphs with particular degree distributions or sequences, making them valuable for modeling real-world networks with specific connectivity patterns.

For random graphs with arbitrary probabilities or fixed edge counts, see [Random Graph Generators](#6.1). For generators that create classic graph structures like complete graphs or cycles, see [Classic Graph Generators](#6.2).

## Overview and Key Concepts

Degree-based generators create graphs where node connectivity follows specified degree constraints. The fundamental concept in these generators is the **degree sequence** - a list of integers where each entry represents the degree (number of connections) a node should have in the resulting graph.

```mermaid
flowchart LR
    subgraph "Input" 
        DS["Degree Sequence
        [d₁, d₂, ..., dₙ]"]
        InDS["In-Degree Sequence"]
        OutDS["Out-Degree Sequence"]
        JDS["Joint Degree Sequence
        [(indep_edges, triangles)]"]
    end
    
    subgraph "Degree-Based Generators"
        CM["configuration_model()"]
        DCM["directed_configuration_model()"]
        HH["havel_hakimi_graph()"]
        DHH["directed_havel_hakimi_graph()"]
        EDG["expected_degree_graph()"]
        DST["degree_sequence_tree()"]
        RDSG["random_degree_sequence_graph()"]
        RRG["random_regular_graph()"]
        RCG["random_clustered_graph()"]
    end
    
    subgraph "Output Graph Types"
        MG["MultiGraph
        (may have self-loops and 
        parallel edges)"]
        SG["Simple Graph
        (no self-loops or 
        parallel edges)"]
        DG["Directed Graph"]
        T["Tree"]
    end
    
    DS --> CM
    DS --> HH
    DS --> DST
    DS --> RDSG
    DS --> EDG
    DS --> RRG
    
    InDS --> DCM
    OutDS --> DCM
    InDS --> DHH
    OutDS --> DHH
    
    JDS --> RCG
    
    CM --> MG
    DCM --> DG
    HH --> SG
    DHH --> DG
    DST --> T
    RDSG --> SG
    RRG --> SG
    EDG --> SG
    RCG --> MG
```

Sources:
- [networkx/generators/degree_seq.py:126-225]()
- [networkx/generators/degree_seq.py:229-326]()
- [networkx/generators/degree_seq.py:442-530]()
- [networkx/generators/degree_seq.py:534-641]()
- [networkx/generators/degree_seq.py:331-438]()
- [networkx/generators/degree_seq.py:646-689]()
- [networkx/generators/degree_seq.py:692-764]()
- [networkx/generators/random_graphs.py:523-638]()
- [networkx/generators/random_clustered.py:9-117]()

## Understanding Degree Sequences

Before using degree-based generators, it's important to understand whether a degree sequence is **graphical** - meaning it can be realized by a simple graph without self-loops or parallel edges.

```mermaid
flowchart TD
    DS["Degree Sequence
    [d₁, d₂, ..., dₙ]"] --> Check["Is sequence graphical?
    nx.is_graphical()"]
    
    Check -- "Yes" --> Valid["Can create a simple graph
    - havel_hakimi_graph()
    - random_degree_sequence_graph()"]
    
    Check -- "No" --> Invalid["Cannot create a simple graph
    but can create a multigraph
    - configuration_model()"]
    
    DS --> SumCheck["Check sum(sequence)"]
    SumCheck -- "Odd sum" --> Impossible["Impossible:
    Sum of degrees must be even"]
    SumCheck -- "Even sum" --> Possible["Possible:
    Use configuration_model()"]
    
    DS --> TreeCheck["Is it a tree sequence?
    len(sequence) - sum(sequence)/2 = 1"]
    TreeCheck -- "Yes" --> Tree["Use degree_sequence_tree()"]
    TreeCheck -- "No" --> NotTree["Not a tree sequence"]
```

Sources:
- [networkx/generators/degree_seq.py:442-489]()
- [networkx/generators/degree_seq.py:692-724]()
- [networkx/generators/degree_seq.py:126-225]()
- [networkx/generators/degree_seq.py:646-689]()

## Configuration Model

The configuration model is one of the most fundamental degree-based generators. It creates a random graph with a given degree sequence by randomly connecting node "stubs" (half-edges).

```mermaid
sequenceDiagram
    participant User
    participant ConfigModel as configuration_model
    participant InternalFunc as _configuration_model
    participant Graph
    
    User->>ConfigModel: Provide degree sequence [d₁, d₂, ..., dₙ]
    ConfigModel->>ConfigModel: Check if sum is even
    ConfigModel->>InternalFunc: Create stub list where node i appears dᵢ times
    Note over InternalFunc: Create stubs: [0,0,0,1,1,2,3,4] for seq [3,2,1,1,1]
    InternalFunc->>InternalFunc: Randomly shuffle stubs
    InternalFunc->>InternalFunc: Pair stubs to form edges
    InternalFunc->>Graph: Create graph with paired edges
    Graph->>User: Return MultiGraph
    Note right of User: May contain self-loops and parallel edges
```

Key characteristics:
- Creates a pseudograph which may have self-loops and parallel edges
- The sum of degrees must be even
- Computational complexity: O(n + m) where m is the number of edges

Example usage:
```python
import networkx as nx

# Define degree sequence
sequence = [3, 3, 3, 3, 2, 2]

# Create random graph with this degree sequence
G = nx.configuration_model(sequence)

# Optional: Convert to simple graph (removes parallel edges)
G = nx.Graph(G)

# Optional: Remove self-loops
G.remove_edges_from(nx.selfloop_edges(G))
```

For directed graphs, you can use `directed_configuration_model()` which requires both in-degree and out-degree sequences with equal sums.

Sources:
- [networkx/generators/degree_seq.py:56-122]()
- [networkx/generators/degree_seq.py:125-225]()
- [networkx/generators/degree_seq.py:229-326]()

## Havel-Hakimi Graph

The Havel-Hakimi algorithm constructs a simple graph with a given degree sequence if one exists. Unlike the configuration model, this is deterministic and never produces self-loops or parallel edges.

Key characteristics:
- Guaranteed to produce a simple graph if the sequence is graphical
- Deterministic (same sequence produces the same graph)
- Creates graphs with high degree-correlation (high-degree nodes tend to connect to other high-degree nodes)

Example usage:
```python
import networkx as nx

# Define degree sequence
sequence = [3, 3, 3, 3, 2, 2]

# Check if the sequence is graphical
if nx.is_graphical(sequence):
    # Create simple graph with this degree sequence
    G = nx.havel_hakimi_graph(sequence)
else:
    print("Degree sequence is not graphical")
```

For directed graphs, you can use `directed_havel_hakimi_graph()` with in-degree and out-degree sequences.

Sources:
- [networkx/generators/degree_seq.py:442-530]()
- [networkx/generators/degree_seq.py:534-641]()

## Expected Degree Graph

This generator creates a random graph where each node has a specified expected degree rather than an exact degree. Edges are added probabilistically based on node weights.

Key characteristics:
- Node degree will vary from the expected value due to randomness
- Probability of edge (u,v) is proportional to the product of weights w_u * w_v
- Can be configured to allow or disallow self-loops

Example usage:
```python
import networkx as nx

# Define expected degrees
w = [8, 5, 5, 5, 3, 3, 2, 1, 1, 1]

# Create graph with these expected degrees
G = nx.expected_degree_graph(w, selfloops=False)
```

Sources:
- [networkx/generators/degree_seq.py:331-438]()

## Degree Sequence Tree

Creates a tree with the specified degree sequence. Since trees are a special case of graphs, the degree sequence must satisfy the tree condition: `len(sequence) - sum(sequence)/2 = 1`.

Key characteristics:
- Creates a connected acyclic graph (tree)
- Degree sequence must satisfy tree-specific constraints
- Constructs a backbone path with branches attached to it

Example usage:
```python
import networkx as nx

# Define tree degree sequence
# For a tree, sum of degrees = 2*(n-1)
sequence = [3, 2, 2, 1, 1, 1]  # Sum is 10 = 2*(6-1)

# Create tree with this degree sequence
T = nx.degree_sequence_tree(sequence)
```

Sources:
- [networkx/generators/degree_seq.py:646-689]()

## Random Regular Graph

Creates a random d-regular graph where every node has exactly the same degree d.

Key characteristics:
- All nodes have identical degree d
- Produces a simple graph (no self-loops or parallel edges)
- Requires d*n to be even and d < n

Example usage:
```python
import networkx as nx

# Create a 3-regular graph with 10 nodes
G = nx.random_regular_graph(d=3, n=10)
```

Sources:
- [networkx/generators/random_graphs.py:523-638]()

## Random Degree Sequence Graph

Generates a simple random graph with the given degree sequence. Unlike the configuration model, this guarantees no self-loops or parallel edges, but may fail if the sequence is not graphical.

Key characteristics:
- Always produces a simple graph
- Uses sophisticated algorithm to avoid self-loops and parallel edges
- Attempts to generate a graph uniformly from all possible graphs with the given degree sequence

Example usage:
```python
import networkx as nx

# Define degree sequence
sequence = [3, 3, 3, 3, 2, 2]

# Create simple random graph with this sequence
G = nx.random_degree_sequence_graph(sequence)
```

Sources:
- [networkx/generators/degree_seq.py:692-764]()

## Random Clustered Graph

Creates a graph with a specified joint independent edge degree and triangle degree sequence. This allows controlling not just the degree but also the clustering coefficient of nodes.

```mermaid
graph TD
    subgraph "Joint Degree Sequence"
        JDS["[(d₁,i, d₁,t), (d₂,i, d₂,t), ..., (dₙ,i, dₙ,t)]"]
        IE["dᵢ,i = independent edge degree"]
        TD["dᵢ,t = triangle degree"]
    end
    
    JDS --> CheckValid["Check validity:
    - Sum of independent edge degrees is even
    - Sum of triangle degrees is divisible by 3"]
    
    CheckValid --> RCG["random_clustered_graph()"]
    
    RCG --> Process["1. Create independent edge stubs
    2. Create triangle stubs
    3. Randomly match stubs"]
    
    Process --> Result["MultiGraph with specified 
    independent edge and triangle degrees"]
```

Key characteristics:
- Controls both connectivity and clustering
- May produce a multigraph with self-loops and parallel edges
- Each node participates in a specified number of triangles

Example usage:
```python
import networkx as nx

# Define joint degree sequence
# Format: (independent_edges, triangle_participation)
joint_sequence = [(1, 0), (1, 0), (1, 0), (2, 0), (1, 0), (2, 1), (0, 1), (0, 1)]

# Create random clustered graph
G = nx.random_clustered_graph(joint_sequence)

# Optional: Convert to simple graph
G = nx.Graph(G)
```

Sources:
- [networkx/generators/random_clustered.py:9-117]()

## Best Practices and Common Pitfalls

1. **Check if the sequence is graphical**: Use `nx.is_graphical(sequence)` before attempting to create a simple graph.

2. **Handling non-graphical sequences**:
   - Use `configuration_model()` which can handle any sequence with an even sum
   - Post-process by removing self-loops and parallel edges

3. **Understanding output graph types**:
   - `configuration_model()` → MultiGraph (may have self-loops and parallel edges)
   - `havel_hakimi_graph()` → Simple Graph
   - `random_degree_sequence_graph()` → Simple Graph
   - `degree_sequence_tree()` → Tree

4. **Post-processing**:
   ```python
   # Remove parallel edges
   G = nx.Graph(G)
   
   # Remove self-loops
   G.remove_edges_from(nx.selfloop_edges(G))
   ```

5. **Degree sequence constraints**:
   - Sum of degrees must be even for undirected graphs
   - Sum of in-degrees must equal sum of out-degrees for directed graphs
   - For trees: sum(degrees) = 2*(n-1)

Sources:
- [networkx/generators/degree_seq.py:126-225]()
- [networkx/generators/degree_seq.py:442-530]()
- [networkx/generators/degree_seq.py:692-764]()
- [networkx/generators/degree_seq.py:646-689]()

## Common Use Cases

1. **Creating synthetic networks with realistic degree distributions**:
   ```python
   import networkx as nx
   import numpy as np
   
   # Create power-law degree sequence (scale-free network)
   n = 100
   gamma = 2.5  # Power law exponent
   sequence = [max(1, int(np.random.pareto(gamma-1))) for i in range(n)]
   # Ensure even sum
   if sum(sequence) % 2 == 1:
       sequence[0] += 1
   
   # Create graph
   G = nx.configuration_model(sequence)
   G = nx.Graph(G)  # Remove parallel edges
   G.remove_edges_from(nx.selfloop_edges(G))  # Remove self-loops
   ```

2. **Testing graph algorithms on controlled network structures**:
   ```python
   # Create a 3-regular graph for testing
   G = nx.random_regular_graph(3, 100)
   
   # Run your algorithm
   result = my_algorithm(G)
   ```

3. **Creating networks with specific clustering properties**:
   ```python
   # Define joint degrees with high triangle participation
   joint_seq = [(2, 2)] * 50  # Each node has 2 independent edges and is in 2 triangles
   
   # Create graph with high clustering
   G = nx.random_clustered_graph(joint_seq)
   ```

## Summary

Degree-based generators allow creating graphs with specific degree properties, making them essential for modeling real-world networks with particular connectivity patterns. They range from simple deterministic methods like Havel-Hakimi to sophisticated probabilistic models like the configuration model and expected degree graphs.

When selecting a generator, consider whether you need:
- A simple graph (no self-loops or parallel edges)
- A directed or undirected graph
- Control over clustering or other structural properties

Remember that some degree sequences cannot be realized by simple graphs, and post-processing may be necessary to obtain the desired graph structure.

---

# Page: Development and Infrastructure

# Development and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [INSTALL.rst](INSTALL.rst)
- [doc/conf.py](doc/conf.py)
- [doc/developer/about_us.rst](doc/developer/about_us.rst)
- [doc/developer/deprecations.rst](doc/developer/deprecations.rst)
- [doc/developer/new_contributor_faq.rst](doc/developer/new_contributor_faq.rst)
- [doc/developer/nxeps/nxep-0002.rst](doc/developer/nxeps/nxep-0002.rst)
- [doc/developer/nxeps/nxep-0004.rst](doc/developer/nxeps/nxep-0004.rst)
- [doc/developer/projects.rst](doc/developer/projects.rst)
- [doc/developer/release.rst](doc/developer/release.rst)
- [doc/reference/glossary.rst](doc/reference/glossary.rst)
- [doc/reference/readwrite/dot.rst](doc/reference/readwrite/dot.rst)
- [doc/reference/utils.rst](doc/reference/utils.rst)
- [doc/release/migration_guide_from_2.x_to_3.0.rst](doc/release/migration_guide_from_2.x_to_3.0.rst)
- [doc/release/release_2.3.rst](doc/release/release_2.3.rst)
- [doc/release/release_2.7.rst](doc/release/release_2.7.rst)
- [doc/release/release_3.0.rst](doc/release/release_3.0.rst)
- [networkx/conftest.py](networkx/conftest.py)
- [networkx/utils/decorators.py](networkx/utils/decorators.py)
- [networkx/utils/misc.py](networkx/utils/misc.py)
- [networkx/utils/random_sequence.py](networkx/utils/random_sequence.py)
- [networkx/utils/tests/test_decorators.py](networkx/utils/tests/test_decorators.py)
- [networkx/utils/tests/test_misc.py](networkx/utils/tests/test_misc.py)
- [networkx/utils/tests/test_random_sequence.py](networkx/utils/tests/test_random_sequence.py)
- [pyproject.toml](pyproject.toml)
- [requirements/README.md](requirements/README.md)
- [requirements/default.txt](requirements/default.txt)
- [requirements/developer.txt](requirements/developer.txt)
- [requirements/doc.txt](requirements/doc.txt)
- [requirements/extra.txt](requirements/extra.txt)
- [requirements/release.txt](requirements/release.txt)
- [requirements/test-extras.txt](requirements/test-extras.txt)
- [requirements/test.txt](requirements/test.txt)

</details>



This document provides a comprehensive overview of NetworkX's development infrastructure and processes, including the build system, testing framework, contribution guidelines, release management, and backend systems. For more specific information on subsystems, refer to [Backend System](#7.1), [Testing Framework](#7.2), [Release Process](#7.3), and [Contribution Guidelines](#7.4).

## Development Environment and Project Structure

NetworkX follows a standard Python package structure with modular organization of functionality.

### Directory Structure

```mermaid
graph TD
    subgraph "Core Structure"
        Root["networkx/"] --> Algorithms["algorithms/"]
        Root --> Classes["classes/"]
        Root --> Drawing["drawing/"]
        Root --> Generators["generators/"]
        Root --> Linalg["linalg/"]
        Root --> Readwrite["readwrite/"]
        Root --> Utils["utils/"]
        Root --> Tests["tests/"]
    end
    
    subgraph "Build & Documentation"
        ProjectRoot["Project Root"] --> Doc["doc/"]
        ProjectRoot --> Requirements["requirements/"]
        ProjectRoot --> PyProject["pyproject.toml"]
        ProjectRoot --> Contributing["CONTRIBUTING.rst"]
    end
```

Sources: [pyproject.toml](), [CONTRIBUTING.rst]()

### Setting Up a Development Environment

You can use either venv or conda to set up your development environment:

```bash
# Using venv
python -m venv networkx-dev
source networkx-dev/bin/activate
pip install -r requirements/default.txt -r requirements/test.txt -r requirements/developer.txt
pip install -e .

# Using conda
conda create --name networkx-dev
conda activate networkx-dev
conda install -c conda-forge --file requirements/default.txt --file requirements/test.txt --file requirements/developer.txt
pip install -e .
```

It's also recommended to install pre-commit hooks:

```bash
pre-commit install
```

Sources: [CONTRIBUTING.rst:39-86](), [requirements/default.txt](), [requirements/developer.txt](), [requirements/test.txt]()

## Build System

NetworkX uses setuptools as its build backend, configured in `pyproject.toml`.

### Build Configuration

```mermaid
graph TD
    subgraph "Build System Components"
        PyProject["pyproject.toml"] --> BuildSystem["Build Configuration"]
        PyProject --> Metadata["Package Metadata"]
        PyProject --> Dependencies["Dependencies"]
        PyProject --> EntryPoints["Entry Points"]
        PyProject --> ToolConfig["Tool Configuration"]
    end
    
    subgraph "Dependencies"
        OptionalDeps["Optional Dependencies"] --> Default["default"]
        OptionalDeps --> Developer["developer"]
        OptionalDeps --> Doc["doc"]
        OptionalDeps --> Example["example"]
        OptionalDeps --> Extra["extra"]
        OptionalDeps --> Test["test"]
    end
    
    BuildSystem --> PackagingTool["setuptools"]
    Dependencies --> PackagingTool
    EntryPoints --> PackagingTool
    Metadata --> PackagingTool
    PackagingTool --> Distribution["Distribution Packages"]
```

The build configuration includes:
- Package metadata (name, version, authors, description)
- Dependencies (both required and optional)
- Entry points for backend plugins
- Tool configurations (ruff, mypy, etc.)

Sources: [pyproject.toml:1-139](), [requirements/README.md]()

## Development Workflow and Contributing

The development workflow follows standard open-source practices:

```mermaid
graph TD
    subgraph "Development Workflow"
        Fork["Fork Repository"] --> Clone["Clone Locally"]
        Clone --> Setup["Set Up Environment"]
        Setup --> Branch["Create Feature Branch"]
        Branch --> Change["Make Changes"]
        Change --> Test["Run Tests"]
        Test -- "Tests Pass" --> Format["Run Pre-commit Hooks"]
        Test -- "Tests Fail" --> Change
        Format -- "Hooks Pass" --> PR["Submit Pull Request"]
        Format -- "Hooks Fail" --> Fix["Fix Issues"]
        Fix --> Format
        PR --> Review["Code Review"]
        Review -- "Changes Requested" --> Change
        Review -- "Approved" --> Merge["Merge to Main"]
    end
```

Sources: [CONTRIBUTING.rst:13-199](), [.pre-commit-config.yaml:1-59]()

### Pre-commit Hooks

NetworkX uses pre-commit hooks to enforce code quality and standards:

| Hook | Purpose |
|------|---------|
| prettier | Format HTML, Markdown, TOML, YAML files |
| pre-commit-hooks | Basic file checks and formatting |
| ruff | Python linting and formatting |
| generate_requirements.py | Generate requirements files from pyproject.toml |
| check-import-conventions | Enforce import style conventions |

Sources: [.pre-commit-config.yaml:4-59](), [CONTRIBUTING.rst:83-86]()

## Testing Infrastructure

NetworkX uses pytest for testing with comprehensive support for different testing scenarios.

```mermaid
graph TD
    subgraph "Testing Framework"
        TestFiles["Test Files"] --> PyTest["pytest"]
        Conftest["conftest.py"] --> PyTest
        Decorators["Utility Decorators"] --> PyTest
        Source["NetworkX Source"] --> PyTest
        
        PyTest --> Normal["Standard Tests"]
        PyTest --> Coverage["Coverage Reports"]
        PyTest --> DocTests["Doctests"]
        PyTest --> Backend["Backend Tests"]
    end
    
    subgraph "Backend Testing"
        BackendOption["--backend option"] --> BackendConfig["Configure Backend"]
        BackendConfig --> DispatchTest["Test Dispatch"]
        DispatchTest --> BackendImpl["Backend Implementation"]
        DispatchTest --> FallbackImpl["Fallback to NetworkX"]
    end
```

### Running Tests

```bash
# Run all tests
PYTHONPATH=. pytest networkx

# Run tests for specific module
PYTHONPATH=. pytest networkx/algorithms

# Run with coverage
PYTHONPATH=. pytest --cov=networkx networkx

# Run doctests
PYTHONPATH=. pytest --doctest-modules networkx

# Run tests with a specific backend
PYTHONPATH=. pytest --backend=<backend_name> networkx
```

The testing infrastructure includes support for:
- Test discovery and collection
- Fixtures for common testing scenarios
- Dependency handling (skipping tests that require optional dependencies)
- Backend testing with configurable fallback behavior
- Image comparison for visualization tests

Sources: [networkx/conftest.py:1-256](), [CONTRIBUTING.rst:325-384]()

## Documentation System

NetworkX uses Sphinx for documentation, with comprehensive support for API reference, examples, and guides.

```mermaid
graph TD
    subgraph "Documentation System"
        Sources["RST Source Files"] --> Sphinx["Sphinx Builder"]
        Gallery["Example Gallery"] --> Sphinx
        API["API Documentation"] --> Sphinx
        Tutorials["Tutorials"] --> Sphinx
        Config["conf.py"] --> Sphinx
        
        Sphinx --> HTML["HTML Documentation"]
        Sphinx --> PDF["PDF Documentation"]
        Sphinx --> Other["Other Formats"]
    end
    
    subgraph "Extensions"
        SphinxGallery["sphinx-gallery"]
        NumpyDoc["numpydoc"]
        MathJax["mathjax"]
        PyDataTheme["pydata-sphinx-theme"]
        MyST["myst-nb"]
    end
    
    Extensions --> Sphinx
```

### Building Documentation

```bash
cd doc
make html
```

The documentation configuration in `conf.py` includes:
- Extensions for generating API documentation, example gallery, and more
- Theme configuration
- Version information and version switcher
- Intersphinx mappings for cross-referencing external documentation

Sources: [doc/conf.py:1-301](), [requirements/doc.txt](), [CONTRIBUTING.rst:437-467]()

## Release Process

The release process is managed through a series of structured steps:

```mermaid
graph TD
    subgraph "Release Process"
        Variables["Set Release Variables"] --> Notes["Generate Release Notes"]
        Notes --> VersionFile["Update Version Switcher"]
        VersionFile --> IndexUpdate["Update release/index.rst"]
        IndexUpdate --> InitUpdate["Update __version__ in __init__.py"]
        InitUpdate --> Commit["Commit Changes"]
        Commit --> Tag["Tag Release"]
        Tag --> Push["Push to GitHub"]
        Push --> DocUpdate["Update Documentation"]
        DocUpdate --> WebUpdate["Update Website"]
        WebUpdate --> Announce["Post Announcement"]
    end
```

The release process involves:
1. Setting version variables
2. Generating release notes
3. Updating version information in files
4. Committing and tagging the release
5. Pushing to GitHub
6. Updating documentation and website
7. Announcing the release

Sources: [doc/developer/release.rst:1-92]()

## Deprecation Policy

NetworkX follows a structured deprecation policy to ensure smooth transitions during API changes.

A deprecation cycle is necessary for breaking API changes such as:
- Changing argument orders
- Adding new required arguments
- Renaming functions or classes
- Moving functions between modules
- Changing default values

For minor releases, deprecations typically span two releases (e.g., if deprecated in 2.3, removed in 2.5).
For major releases, all removals should have been deprecated in the previous release.

Sources: [doc/developer/deprecations.rst:1-56]()

## Backend System

NetworkX has an extensible backend system that allows dispatching function calls to alternative implementations.

```mermaid
graph TD
    subgraph "Backend System Architecture"
        API["NetworkX API"] --> Decorator["_dispatchable Decorator"]
        Decorator --> Dispatcher["Dispatch Mechanism"]
        
        Dispatcher -- "No Backend Available" --> NXImpl["NetworkX Implementation"]
        Dispatcher -- "Backend Available" --> BackendImpl["Backend Implementation"]
        
        EntryPoints["Python Entry Points"] --> Registry["Backend Registry"]
        Registry --> Dispatcher
        Config["Backend Configuration"] --> Dispatcher
    end
    
    subgraph "Configuration"
        Priority["Backend Priority"]
        Fallback["Fallback Behavior"]
        Testing["Testing Mode"]
    end
    
    Configuration --> Dispatcher
```

### How the Backend System Works

1. Functions that can be dispatched to backends are decorated with the `_dispatchable` decorator
2. Backends register themselves using Python entry points in the "networkx.backends" group
3. When a function is called, the dispatcher determines which implementation to use
4. If a backend implementation is available, the call is routed there
5. Otherwise, it falls back to NetworkX's implementation (if fallback is enabled)

### Configuring the Backend System

The backend system can be configured via:
- Command-line options (`--backend`, `--fallback-to-nx`)
- Environment variables (`NETWORKX_TEST_BACKEND`, `NETWORKX_FALLBACK_TO_NX`)
- Python configuration (`nx.config.backend_priority`, `nx.config.fallback_to_nx`)

Sources: [networkx/conftest.py:23-75](), [pyproject.toml:53-54]()

## Utility Functions and Decorators

NetworkX provides several utility functions and decorators that help with development:

```mermaid
graph TD
    subgraph "Common Utilities"
        Random["Random Number Utilities"] --> NPRandom["np_random_state"]
        Random --> PyRandom["py_random_state"]
        
        Decorators["Decorator Utilities"] --> NotImpl["not_implemented_for"]
        Decorators --> OpenFile["open_file"]
        Decorators --> ArgMap["argmap"]
        
        Misc["Miscellaneous Utilities"] --> Flatten["flatten"]
        Misc --> MakeList["make_list_of_ints"]
        Misc --> Pairwise["pairwise"]
    end
```

These utilities provide:
- Consistent random number handling across NumPy and Python's random
- File handling with graceful cleanup
- Decorators for restricting implementations to certain graph types
- Argument mapping and transformation utilities

Sources: [networkx/utils/decorators.py:1-686](), [networkx/utils/misc.py:1-652](), [doc/reference/utils.rst]()

## Dependencies and Requirements

NetworkX is designed to have minimal dependencies, with optional packages for enhanced functionality:

| Category | Packages | Purpose |
|----------|----------|---------|
| default | numpy, scipy, matplotlib, pandas | Core scientific computing dependencies |
| developer | pre-commit, mypy | Development tools |
| doc | sphinx, pydata-sphinx-theme, etc. | Documentation building |
| example | osmnx, momepy, contextily, etc. | Gallery examples |
| extra | lxml, pygraphviz, pydot, sympy | Optional extended functionality |
| test | pytest, pytest-cov | Testing |
| test-extras | pytest-mpl, pytest-xdist, etc. | Advanced testing |

Sources: [pyproject.toml:56-100](), [requirements/README.md]()

## Continuous Integration and Quality Assurance

NetworkX employs continuous integration for automated testing and quality assurance:

```mermaid
graph TD
    subgraph "CI/QA Process"
        PR["Pull Request"] --> CITrigger["CI Workflow Triggered"]
        CITrigger --> PythonVersions["Test Multiple Python Versions"]
        CITrigger --> Linting["Run Linters"]
        CITrigger --> DocBuild["Build Documentation"]
        
        PythonVersions --> Report["Integration Report"]
        Linting --> Report
        DocBuild --> Report
        
        Report -- "All Checks Pass" --> Ready["Ready for Review"]
        Report -- "Checks Fail" --> FixNeeded["Fixes Needed"]
    end
```

Sources: [CONTRIBUTING.rst:141-147](), [.pre-commit-config.yaml]()

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/benchmarks/benchmark_to_networkx_graph.py](benchmarks/benchmarks/benchmark_to_networkx_graph.py)
- [doc/backends.md](doc/backends.md)
- [doc/developer/nxeps/nxep-0003.rst](doc/developer/nxeps/nxep-0003.rst)
- [doc/index.rst](doc/index.rst)
- [doc/reference/backends.rst](doc/reference/backends.rst)
- [doc/reference/configs.rst](doc/reference/configs.rst)
- [doc/reference/index.rst](doc/reference/index.rst)
- [doc/release/release_3.3.rst](doc/release/release_3.3.rst)
- [doc/release/release_3.4.rst](doc/release/release_3.4.rst)
- [doc/tutorial.md](doc/tutorial.md)
- [examples/3d_drawing/plot_3d_animation_walk.py](examples/3d_drawing/plot_3d_animation_walk.py)
- [examples/algorithms/plot_bipartite_motif_abcore.py](examples/algorithms/plot_bipartite_motif_abcore.py)
- [networkx/algorithms/community/local.py](networkx/algorithms/community/local.py)
- [networkx/classes/tests/dispatch_interface.py](networkx/classes/tests/dispatch_interface.py)
- [networkx/utils/backends.py](networkx/utils/backends.py)
- [networkx/utils/configs.py](networkx/utils/configs.py)
- [networkx/utils/tests/test_backends.py](networkx/utils/tests/test_backends.py)
- [networkx/utils/tests/test_config.py](networkx/utils/tests/test_config.py)

</details>



The NetworkX Backend System allows NetworkX to dispatch function calls to third-party implementations, enabling performance optimizations and additional features while maintaining the familiar NetworkX API. This page explains how the backend system works internally, how dispatch decisions are made, and how the configuration system controls backend behavior. For information on using backends as a user, see the [Backends](#7.4) page.

## Overview

The backend system consists of several core components:

1. The `_dispatchable` decorator that enables function dispatching
2. A configuration system to control backend behavior
3. Backend discovery and loading mechanisms
4. Graph conversion utilities for interoperability

These components work together to allow NetworkX functions to be implemented by external packages while preserving the NetworkX API.

```mermaid
flowchart TD
    subgraph "Backend System Components"
        Dispatcher["_dispatchable Decorator"]
        Config["Configuration System"]
        Discovery["Backend Discovery"]
        Conversion["Graph Conversion"]
    end

    User["User Code"] --> NetworkX["NetworkX API"]
    NetworkX --> Dispatcher
    Dispatcher --> Config
    Dispatcher --> Discovery
    Discovery --> BackendLoading["Backend Loading"]
    Dispatcher --> Conversion
    BackendLoading --> BackendImpl["Backend Implementation"]
    Conversion <--> BackendImpl
```

Sources: [networkx/utils/backends.py:207-466](), [networkx/utils/configs.py:1-40]()

## The `_dispatchable` Decorator

The core of the backend system is the `_dispatchable` decorator, which transforms a regular NetworkX function into one that can dispatch to backend implementations.

### How It Works

When a function decorated with `@_dispatchable` is called:

1. It checks if a specific backend was requested via the `backend` keyword argument
2. It identifies the backend types of any input graphs by looking for `__networkx_backend__` attributes
3. It determines which backend to use based on the requested backend, input graph types, and configuration
4. It handles any necessary graph conversions between NetworkX and backend formats
5. It calls the appropriate backend implementation or falls back to the original NetworkX implementation

```mermaid
flowchart TD
    Start["Function Call"] --> BackendArg{"backend arg\nprovided?"}
    
    BackendArg -->|"Yes"| UseBackend["Use specified backend"]
    BackendArg -->|"No"| InputGraphs{"Input graph\nfrom backend?"}
    
    InputGraphs -->|"Yes"| BackendMatch["Use graph's backend"]
    InputGraphs -->|"No"| ConfigCheck{"backend_priority\nconfigured?"}
    
    ConfigCheck -->|"Yes"| TryBackends["Try backends in priority order"]
    ConfigCheck -->|"No"| UseNX["Use NetworkX implementation"]
    
    UseBackend --> Conversion{"Graph conversion\nneeded?"}
    BackendMatch --> BackendImplements{"Backend implements\nfunction?"}
    
    BackendImplements -->|"Yes"| CallBackend["Call backend implementation"]
    BackendImplements -->|"No"| FallbackCheck{"fallback_to_nx\nenabled?"}
    
    FallbackCheck -->|"Yes"| ConvertToNX["Convert to NetworkX graph"]
    FallbackCheck -->|"No"| RaiseError["Raise NotImplementedError"]
    
    ConvertToNX --> UseNX
    
    Conversion -->|"Yes"| ConvertGraphs["Convert graphs to backend format"]
    Conversion -->|"No"| CallBackend
    
    ConvertGraphs --> CallBackend
    
    TryBackends --> FoundBackend{"Found compatible\nbackend?"}
    FoundBackend -->|"Yes"| Conversion
    FoundBackend -->|"No"| UseNX
```

Sources: [networkx/utils/backends.py:207-466](), [networkx/utils/backends.py:525-789]()

### Decorator Parameters

The `_dispatchable` decorator accepts several parameters to control its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `name` | Name used for dispatching | Function name |
| `graphs` | Names of graph parameters | `"G"` |
| `edge_attrs` | Edge attributes to preserve | `None` |
| `node_attrs` | Node attributes to preserve | `None` |
| `preserve_edge_attrs` | Whether to preserve all edge attributes | `False` |
| `preserve_node_attrs` | Whether to preserve all node attributes | `False` |
| `preserve_graph_attrs` | Whether to preserve all graph attributes | `False` |
| `preserve_all_attrs` | Whether to preserve all attributes | `False` |
| `mutates_input` | Whether the function modifies input graphs | `False` |
| `returns_graph` | Whether the function returns a graph | `False` |
| `implemented_by_nx` | Whether NetworkX implements this function | `True` |

Sources: [networkx/utils/backends.py:210-225]()

### Example Usage

Here's how a function is made dispatchable:

```python
@_dispatchable(
    graphs="G",                  # Name of the graph parameter
    edge_attrs="weight",         # Edge attribute to preserve
    preserve_graph_attrs=True,   # Preserve graph attributes when converting
    mutates_input=False          # Function doesn't modify input graphs
)
def pagerank(G, alpha=0.85, personalization=None, max_iter=100, tol=1.0e-6, nstart=None, weight="weight"):
    """Return the PageRank of the nodes in the graph."""
    # Implementation details...
```

Sources: [networkx/utils/backends.py:323-340]()

## Configuration System

The backend system's behavior is controlled by a configuration system that can be set programmatically or via environment variables.

### NetworkXConfig

The main configuration class is `NetworkXConfig`, which includes the following properties:

| Property | Description | Environment Variable |
|----------|-------------|---------------------|
| `backend_priority` | Priority list of backends to try | `NETWORKX_BACKEND_PRIORITY` |
| `backend_priority.algos` | Backends for algorithms | `NETWORKX_BACKEND_PRIORITY_ALGOS` |
| `backend_priority.generators` | Backends for graph generators | `NETWORKX_BACKEND_PRIORITY_GENERATORS` |
| `backends` | Configuration for each installed backend | N/A |
| `cache_converted_graphs` | Whether to cache converted graphs | `NETWORKX_CACHE_CONVERTED_GRAPHS` |
| `fallback_to_nx` | Whether to fall back to NetworkX | `NETWORKX_FALLBACK_TO_NX` |
| `warnings_to_ignore` | Warnings to suppress | `NETWORKX_WARNINGS_TO_IGNORE` |

Sources: [networkx/utils/configs.py:273-342](), [networkx/utils/backends.py:140-175]()

### Using the Configuration

The configuration can be accessed and modified through the `nx.config` object:

```python
# Setting backend priority
nx.config.backend_priority = ["cugraph", "parallel"]

# Using as a context manager
with nx.config(backend_priority=["cugraph"]):
    result = nx.pagerank(G)
```

Sources: [networkx/utils/configs.py:189-214]()

## Backend Discovery and Loading

NetworkX discovers backends through Python's entry points mechanism.

### Backend Discovery

When NetworkX is imported, it searches for entry points in the `networkx.backends` group. Each entry point refers to a backend interface object that provides the implementation of NetworkX functions.

```mermaid
flowchart TD
    subgraph "Backend Discovery Process"
        ImportNX["Import NetworkX"] --> SearchEntryPoints["Search for entry points"]
        SearchEntryPoints --> BackendEntryPoints["Find networkx.backends entry points"]
        BackendEntryPoints --> StoreBackends["Store in backends dictionary"]
        SearchEntryPoints --> InfoEntryPoints["Find networkx.backend_info entry points"]
        InfoEntryPoints --> StoreInfo["Store in backend_info dictionary"]
    end
```

Sources: [networkx/utils/backends.py:44-88](), [networkx/utils/backends.py:110-177]()

### Backend Loading

Backends are loaded on demand when they are first needed:

```mermaid
flowchart TD
    subgraph "Backend Loading Process"
        NeedBackend["Function needs backend"] --> InCache{"Backend in\n_loaded_backends?"}
        InCache -->|"Yes"| UseCache["Use cached backend"]
        InCache -->|"No"| EntryPoint{"Backend in\nentry points?"}
        EntryPoint -->|"Yes"| LoadBackend["Load backend entry point"]
        LoadBackend --> AddCanRun{"has can_run\nfunction?"}
        AddCanRun -->|"No"| AddDefault["Add default can_run"]
        AddCanRun -->|"Yes"| AddToCache["Add to _loaded_backends cache"]
        AddDefault --> AddToCache
        EntryPoint -->|"No"| RaiseError["Raise ImportError"]
        AddToCache --> ReturnBackend["Return backend interface"]
    end
```

Sources: [networkx/utils/backends.py:190-204]()

## Dispatch Logic

When a decorated function is called, the backend system must decide which implementation to use.

### Decision Flow

The dispatch decision process follows these rules:

1. If `backend` kwarg is provided, use that backend
2. If input graphs are from one backend, try to use that backend
3. If `backend_priority` is configured, try backends in priority order
4. Otherwise, use the NetworkX implementation

Special rules apply for functions that mutate inputs or return graphs, defined by the `mutates_input` and `returns_graph` parameters to `_dispatchable`.

```mermaid
flowchart TD
    Call["Function Call"] --> BackendArg{"backend arg\nprovided?"}
    
    BackendArg -->|"Yes"| Backend["Use specified\nbackend"]
    BackendArg -->|"No"| Mutates{"mutates_input?"}
    
    Mutates -->|"Yes"| MutationLogic["Special mutation logic"]
    Mutates -->|"No"| Graph{"input graph\nfrom backend?"}
    
    Graph -->|"Yes"| GraphBackend["Use graph's backend"]
    Graph -->|"No"| Priority{"backend_priority\nconfigured?"}
    
    Priority -->|"Yes"| PriorityBackend["Try backends in\npriority order"]
    Priority -->|"No"| NetworkX["Use NetworkX\nimplementation"]
    
    Backend --> CanRun{"backend.can_run()?"}
    CanRun -->|"Yes"| Run["Run backend\nimplementation"]
    CanRun -->|"No"| NotImplemented["Raise\nNotImplementedError"]
```

Sources: [networkx/utils/backends.py:525-789]()

### Graph Conversion

When a backend needs to operate on a NetworkX graph, or when NetworkX needs to operate on a backend graph, conversion is necessary:

```mermaid
flowchart TD
    subgraph "Graph Conversion Process"
        NeedConversion["Need to convert graph"] --> Direction{"Direction?"}
        
        Direction -->|"To Backend"| ToBackend["backend.convert_from_nx()"]
        Direction -->|"From Backend"| FromBackend["backend.convert_to_nx()"]
        
        ToBackend --> Attributes{"Attribute\npreservation?"}
        Attributes -->|"Yes"| PreserveAttrs["Copy specified attributes"]
        Attributes -->|"No"| SimpleConvert["Simple structure conversion"]
        
        PreserveAttrs --> CacheCheck{"cache_converted_graphs\nenabled?"}
        SimpleConvert --> CacheCheck
        
        CacheCheck -->|"Yes"| AddCache["Store in graph.__networkx_cache__"]
        CacheCheck -->|"No"| ReturnGraph["Return converted graph"]
        
        AddCache --> ReturnGraph
        FromBackend --> ReturnGraph
    end
```

Sources: [networkx/utils/backends.py:647-679]()

## Backend Implementation Requirements

To create a backend for NetworkX, you need to implement the following:

### Required Components

1. **Backend Interface Object**: An object that provides implementations of NetworkX functions
2. **Entry Points**: Registration in the `networkx.backends` and optionally `networkx.backend_info` entry point groups
3. **Graph Class**: A graph class with a `__networkx_backend__` attribute
4. **Conversion Functions**: `convert_from_nx` and `convert_to_nx` functions

### Example Backend Interface

```python
class MyBackendInterface:
    # Required conversion functions
    def convert_from_nx(self, graph, *, edge_attrs=None, node_attrs=None, 
                        preserve_edge_attrs=False, preserve_node_attrs=False,
                        preserve_graph_attrs=False, name=None, graph_name=None):
        # Convert NetworkX graph to backend graph
        pass
        
    def convert_to_nx(self, obj, *, name=None):
        # Convert backend graph to NetworkX graph
        pass
        
    # Optional helper functions
    def can_run(self, name, args, kwargs):
        # Return True if backend can run function with given args
        pass
        
    def should_run(self, name, args, kwargs):
        # Return True if backend should run function with given args
        pass
        
    # NetworkX function implementations
    def pagerank(self, G, alpha=0.85, personalization=None, max_iter=100, 
                 tol=1.0e-6, nstart=None, weight="weight"):
        # Backend-specific implementation
        pass
```

Sources: [networkx/utils/backends.py:180-188](), [networkx/classes/tests/dispatch_interface.py:52-182]()

### Entry Point Registration

Backends must register entry points in their `pyproject.toml` or `setup.py`:

```
[project.entry-points."networkx.backends"]
backend_name = "your_package.module:backend_interface"

[project.entry-points."networkx.backend_info"]
backend_name = "your_package.module:get_info"
```

The `get_info` function should return a dictionary with metadata about the backend:

```python
def get_info():
    return {
        "backend_name": "your_backend",
        "project": "Your Project",
        "package": "your_package",
        "url": "https://github.com/your/project",
        "short_summary": "A backend for NetworkX that does X",
        "default_config": {},
        "functions": {
            "pagerank": {
                "url": "https://github.com/your/project/blob/main/pagerank.py",
                "additional_docs": "This implementation is faster for large graphs.",
                "additional_parameters": {
                    "num_threads : int (default=4)": "Number of threads to use"
                }
            }
        }
    }
```

Sources: [doc/reference/backends.rst:356-416]()

## Testing Backends

NetworkX provides a mechanism for backends to mark tests as expected to fail:

```python
def on_start_tests(items):
    """Called when NetworkX tests are being run with a backend.
    
    Parameters
    ----------
    items : list
        List of test items discovered by pytest
    """
    for item in items:
        if "test_pagerank" in item.name:
            # Mark test as expected to fail
            item.add_marker(pytest.mark.xfail(reason="Not implemented yet"))
```

Sources: [networkx/utils/backends.py:347-354](), [networkx/classes/tests/dispatch_interface.py:169-178]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/developer/deprecations.rst](doc/developer/deprecations.rst)
- [doc/reference/utils.rst](doc/reference/utils.rst)
- [doc/release/release_2.3.rst](doc/release/release_2.3.rst)
- [networkx/conftest.py](networkx/conftest.py)
- [networkx/utils/decorators.py](networkx/utils/decorators.py)
- [networkx/utils/misc.py](networkx/utils/misc.py)
- [networkx/utils/random_sequence.py](networkx/utils/random_sequence.py)
- [networkx/utils/tests/test_decorators.py](networkx/utils/tests/test_decorators.py)
- [networkx/utils/tests/test_misc.py](networkx/utils/tests/test_misc.py)
- [networkx/utils/tests/test_random_sequence.py](networkx/utils/tests/test_random_sequence.py)

</details>



This document describes the testing infrastructure of NetworkX, including test configuration, utilities, and best practices for writing tests. The testing framework is built on pytest and includes several custom utilities and decorators to facilitate testing graph operations.

## Overview

NetworkX uses pytest as its primary testing framework. The testing infrastructure is designed to ensure the reliability and correctness of the library's graph algorithms and data structures. It includes support for:

- Skipping tests based on available dependencies
- Testing with different backends
- Running randomized tests with reproducible results
- Comparing graph objects for equality

```mermaid
flowchart TD
    subgraph "Testing Framework Components"
        pytest["pytest Core"]
        conftest["conftest.py Configuration"]
        utils["Testing Utilities"]
        decorators["Test Decorators"]
    end

    subgraph "Test Types"
        unit["Unit Tests"]
        functional["Functional Tests"]
        doctests["Doctests"]
        backend["Backend Tests"]
    end

    pytest --> conftest
    conftest --> unit
    conftest --> functional
    conftest --> doctests
    conftest --> backend
    utils --> unit
    utils --> functional
    utils --> doctests
    decorators --> unit
    decorators --> functional
```

Sources: [networkx/conftest.py:1-257](), [networkx/utils/misc.py:489-534]()

## Test Configuration

The core configuration for NetworkX tests is defined in `conftest.py`, which sets up pytest options, markers, and fixtures.

### Command Line Options

The test framework provides custom command line options:

- `--runslow`: Run tests marked as slow (skipped by default)
- `--backend`: Run tests with a specific backend
- `--fallback-to-nx`: Allow falling back to NetworkX implementations when a backend doesn't implement a function

```python
# Example of running tests with options
pytest networkx --runslow
pytest networkx --backend=scipy_backend
```

### Test Markers

Tests can be marked to control their execution:

- `slow`: Tests that take a long time to run (skipped by default)

```python
@pytest.mark.slow
def test_large_graph_algorithm():
    # Test code that takes a long time
    pass
```

### Dependency Detection

The testing framework automatically detects available dependencies and skips tests that require missing packages. This is managed through the `collect_ignore` list in `conftest.py`.

```mermaid
flowchart LR
    conftest["conftest.py"]
    deps["Dependency Detection"]
    skip["Skip Logic"]
    
    subgraph "Optional Dependencies"
        numpy["NumPy"]
        scipy["SciPy"]
        matplotlib["Matplotlib"]
        pandas["Pandas"]
        others["Others..."]
    end
    
    conftest --> deps
    deps --> skip
    numpy --> deps
    scipy --> deps
    matplotlib --> deps
    pandas --> deps
    others --> deps
    
    skip --> |"Missing Dependencies"| test_skip["Skip Tests"]
    skip --> |"Available Dependencies"| test_run["Run Tests"]
```

Sources: [networkx/conftest.py:126-256]()

## Testing Utilities

NetworkX provides several utilities for comparing graphs, nodes, and edges in tests.

### Graph Comparison Functions

These functions are used to check if graphs, nodes, or edges are equal:

- `nodes_equal(nodes1, nodes2)`: Checks if two collections of nodes are equal
- `edges_equal(edges1, edges2)`: Checks if two collections of edges are equal
- `graphs_equal(graph1, graph2)`: Checks if two graph objects are equal

These functions handle the complexities of comparing graph structures, including data attributes and different representations.

```python
# Example of using graph comparison functions in tests
def test_graph_operation():
    G1 = nx.Graph()
    G1.add_edges_from([(1, 2), (2, 3)])
    
    G2 = nx.Graph()
    G2.add_edges_from([(1, 2), (2, 3)])
    
    assert nx.utils.graphs_equal(G1, G2)
```

Sources: [networkx/utils/misc.py:489-590]()

## Random Testing

NetworkX provides utilities for reproducible random testing:

### Random State Decorators

Two decorators are provided for creating reproducible random states:

- `@np_random_state`: Creates a NumPy random state
- `@py_random_state`: Creates a Python random state

These decorators ensure that tests using randomness can be reproduced with the same random seed.

```python
# Example of using random state decorators
@py_random_state(1)  # Parameter 1 will be treated as a random state
def test_random_function(random_state):
    G = nx.gnp_random_graph(10, 0.5, seed=random_state)
    # Test code that uses randomness
```

### Random Sequence Generators

The `random_sequence.py` module provides utilities for generating random sequences with specific distributions, useful for testing algorithms that depend on specific degree distributions:

- `powerlaw_sequence`: Generates a power law sequence
- `discrete_sequence`: Generates a sequence from a discrete distribution
- `zipf_rv`: Generates random values from a Zipf distribution

```python
# Example of generating a random sequence for testing
def test_configuration_model():
    sequence = nx.utils.powerlaw_sequence(100, seed=42)
    G = nx.configuration_model(sequence)
    # Test with the generated graph
```

Sources: [networkx/utils/decorators.py:264-368](), [networkx/utils/random_sequence.py:1-165]()

## Backend Testing

NetworkX supports testing with different backends through a plugin system. This allows testing the same algorithms with different implementations.

### Backend Configuration

The backend testing system is configured in `conftest.py` and enables:

- Testing with a specified backend using `--backend` option
- Auto-converting NetworkX graphs to backend graphs
- Optionally falling back to NetworkX implementations when a backend doesn't support a function

```mermaid
flowchart TD
    test["Test Function"]
    detect["Backend Detection"]
    convert["Graph Conversion"]
    execute["Execute Test"]
    
    test --> detect
    detect --> |"Backend Specified"| convert
    detect --> |"No Backend"| nx["NetworkX Implementation"]
    convert --> backend["Backend Implementation"]
    nx --> execute
    backend --> execute
    
    subgraph "Backends"
        nx_backend["nx_loopback"]
        other_backends["Other Backends..."]
    end
    
    backend --> nx_backend
    backend --> other_backends
```

Sources: [networkx/conftest.py:24-91]()

## Writing Tests

### Best Practices

Based on the configuration in `conftest.py`, the following best practices are recommended for writing tests:

1. Use pytest fixtures over classes with setup methods
2. Use `@pytest.mark.parametrize` for testing multiple cases
3. Use `pytest.importorskip` for tests that need optional dependencies
4. Prefer function-based tests over class-based tests
5. Use the provided comparison functions for graph equality checks

```python
# Example of a well-structured test
import pytest
import networkx as nx

# Skip test if numpy is not available
np = pytest.importorskip("numpy")

@pytest.mark.parametrize("n", [10, 100])
def test_complete_graph_eigenvalues(n):
    G = nx.complete_graph(n)
    eigenvalues = nx.laplacian_spectrum(G)
    # Test assertions
```

### Doctests

NetworkX heavily uses doctests for examples and testing. Doctests always assume `import networkx as nx` has been executed, so this import should not be included in the doctest.

Sources: [networkx/conftest.py:1-13](), [networkx/conftest.py:121-124]()

## Test Execution Workflow

The following diagram illustrates the typical workflow when running NetworkX tests:

```mermaid
flowchart TD
    start["Run pytest"]
    conftest["Load conftest.py"]
    collect["Collect Tests"]
    dependencies["Check Dependencies"]
    markers["Apply Markers"]
    filter["Filter Tests"]
    run["Run Tests"]
    report["Generate Report"]
    
    start --> conftest
    conftest --> collect
    collect --> dependencies
    dependencies --> markers
    markers --> filter
    filter --> run
    run --> report
    
    subgraph "Test Filtering"
        slow["Skip Slow Tests\nif --runslow not set"]
        dep_missing["Skip Tests with\nMissing Dependencies"]
        backend_skip["Apply Backend-specific\nSkip Markers"]
    end
    
    filter --> slow
    filter --> dep_missing
    filter --> backend_skip
```

Sources: [networkx/conftest.py:78-99]()

## Utility Classes for Testing

NetworkX provides several utility classes to assist with testing, particularly for handling random number generation:

- `PythonRandomInterface`: Legacy interface for wrapping NumPy random generators to provide Python's `random` module interface
- `PythonRandomViaNumpyBits`: Modern implementation that wraps NumPy random generators

These classes allow tests to use either Python's random module or NumPy's random generators with a consistent interface, which is useful for testing algorithms that rely on random number generation.

Sources: [networkx/utils/misc.py:275-410]()

## Conclusion

The NetworkX testing framework provides a comprehensive set of tools and utilities for ensuring the correctness and reliability of the library. By following the best practices outlined in this document, developers can write effective tests that work well with the existing test infrastructure.

For information about the backend system that the testing framework interacts with, see [Backend System](#7.1).

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [doc/_static/version_switcher.json](doc/_static/version_switcher.json)
- [doc/developer/about_us.rst](doc/developer/about_us.rst)
- [doc/developer/new_contributor_faq.rst](doc/developer/new_contributor_faq.rst)
- [doc/developer/nxeps/nxep-0002.rst](doc/developer/nxeps/nxep-0002.rst)
- [doc/developer/nxeps/nxep-0004.rst](doc/developer/nxeps/nxep-0004.rst)
- [doc/developer/projects.rst](doc/developer/projects.rst)
- [doc/developer/release.rst](doc/developer/release.rst)
- [doc/reference/glossary.rst](doc/reference/glossary.rst)
- [doc/reference/readwrite/dot.rst](doc/reference/readwrite/dot.rst)
- [doc/release/index.rst](doc/release/index.rst)
- [doc/release/migration_guide_from_2.x_to_3.0.rst](doc/release/migration_guide_from_2.x_to_3.0.rst)
- [doc/release/release_2.7.rst](doc/release/release_2.7.rst)
- [doc/release/release_3.0.rst](doc/release/release_3.0.rst)
- [doc/release/release_3.2.1.rst](doc/release/release_3.2.1.rst)
- [doc/release/release_3.2.rst](doc/release/release_3.2.rst)
- [doc/release/release_3.4.1.rst](doc/release/release_3.4.1.rst)
- [doc/release/release_3.4.2.rst](doc/release/release_3.4.2.rst)
- [networkx/__init__.py](networkx/__init__.py)

</details>



This document outlines the step-by-step process for creating and publishing a new release of NetworkX. It covers everything from preparing release artifacts to deploying documentation and making announcements.

## Overview

The NetworkX release process involves several key steps:
1. Setting release variables
2. Generating release notes
3. Updating documentation and version information
4. Tagging the release in Git
5. Deploying documentation
6. Updating the website
7. Announcing the release

The diagram below shows the high-level workflow:

```mermaid
flowchart TD
    A["Set Release Variables"] --> B["Generate Release Notes"]
    B --> C["Update Version Files"]
    C --> D["Commit Changes"]
    D --> E["Create Git Tag"]
    E --> F["Push to GitHub"]
    F --> G["Update Web Documentation"]
    G --> H["Update Version for Development"]
    H --> I["Update Website"]
    I --> J["Announce Release"]
```

Sources: [doc/developer/release.rst:1-92]()

## Setting Release Variables

The first step is to set environment variables that will be used throughout the release process:

```bash
export VERSION=<version number>
export PREVIOUS=<previous version number>
export ORG="networkx"
export REPO="networkx"
```

For prereleases:
```bash
export NOTES="doc/release/release_dev.rst"
```

For official releases:
```bash
export NOTES="doc/release/release_${VERSION}.rst"
git rm doc/release/release_dev.rst
```

Sources: [doc/developer/release.rst:4-19]()

## Generating Release Notes

Release notes are generated automatically using the `changelist` tool, which extracts and formats changes between versions:

```bash
changelist ${ORG}/${REPO} networkx-${PREVIOUS} main --version ${VERSION} --out ${NOTES} --format rst
changelist ${ORG}/${REPO} networkx-${PREVIOUS} main --version ${VERSION} --out ${VERSION}.md
```

Sources: [doc/developer/release.rst:20-24]()

## Updating Version Information

Several files need to be updated with the new version information:

1. Edit `doc/_static/version_switcher.json` to add the release and move the `"preferred": true` key-value pair to the most recent stable version.

2. Update `doc/release/index.rst` to include the new release notes in the table of contents.

3. Update `__version__` in `networkx/__init__.py`.

```mermaid
graph TD
    subgraph "Version Files"
        init["networkx/__init__.py<br>(__version__ variable)"]
        switch["doc/_static/version_switcher.json<br>(UI version selector)"]
        index["doc/release/index.rst<br>(Release notes TOC)"]
    end
    
    init -- "Points to" --> v["Current Release Version"]
    switch -- "Controls" --> docs["Documentation Version Selector"]
    index -- "Lists" --> notes["Available Release Notes"]
```

Sources: [doc/developer/release.rst:25-30](), [networkx/__init__.py:1-54](), [doc/_static/version_switcher.json:1-39](), [doc/release/index.rst:1-53]()

## Committing and Tagging

Once the version files are updated, commit the changes, create a signed tag, and push to GitHub:

```bash
git add networkx/__init__.py ${NOTES} doc/_static/version_switcher.json doc/release/index.rst
git commit -m "Designate ${VERSION} release"
git tag -s networkx-${VERSION} -m "signed ${VERSION} tag"
git push --tags origin main
```

Review the GitHub release page at https://github.com/networkx/networkx/tags to ensure the tag was correctly created.

Sources: [doc/developer/release.rst:32-51]()

## Deploying Documentation

The documentation is kept in a separate repository: networkx/documentation.

1. Wait for the CI service to deploy to GitHub Pages
2. Sync your branch with the remote repo: `git pull`
3. Copy the documentation built by the CI service:
   ```bash
   cp -a latest ../networkx-${VERSION}
   git reset --hard <commit from last release>
   mv ../networkx-${VERSION} .
   rm -rf stable
   cp -rf networkx-${VERSION} stable
   git add networkx-${VERSION} stable
   git commit -m "Add ${VERSION} docs"
   git push  # force push—be careful!
   ```

Sources: [doc/developer/release.rst:52-69]()

## Post-Release Tasks

After the release is published, there are a few more tasks to complete:

1. Update `__version__` in `networkx/__init__.py` to the next development version (typically with a `.dev0` suffix):
   ```bash
   git add networkx/__init__.py
   git commit -m "Bump release version"
   git push origin main
   ```

2. Update the web frontpage in the networkx/website repository:
   - Sync your branch: `git pull`
   - Update `build/index.html`
   - Edit `build/_static/docversions.js`
   - Deploy using `make github`

3. Post release notes on the mailing list: networkx-discuss@googlegroups.com

Sources: [doc/developer/release.rst:70-92]()

## Versioning Strategy

NetworkX follows a non-standard versioning scheme as described in the documentation:

```mermaid
graph LR
    subgraph "NetworkX Versioning"
        major["Major Version (X.y.z)"] -- "API Breaks<br>(Rare)" --> major2["X+1.0.0"]
        minor["Minor Version (x.Y.z)"] -- "Features &<br>Minor API changes" --> minor2["x.Y+1.0"]
        patch["Patch Version (x.y.Z)"] -- "Bug Fixes" --> patch2["x.y.Z+1"]
    end
```

The first number indicates a major API break (e.g., 1.x to 2.x), which happens rarely. The point releases (e.g., 2.8 to 2.9) may contain minor API breakage, usually after a two-cycle deprecation period.

Sources: [doc/release/index.rst:1-10]()

## Files Involved in Release Process

The release process touches several key files in the repository:

| File | Purpose |
|------|---------|
| `networkx/__init__.py` | Contains the `__version__` variable |
| `doc/release/release_${VERSION}.rst` | Release notes for each version |
| `doc/release/index.rst` | Table of contents for all release notes |
| `doc/_static/version_switcher.json` | Controls version selection in documentation |
| `.pre-commit-config.yaml` | Ensures code quality before commits |

Sources: [networkx/__init__.py:1-54](), [doc/release/index.rst:1-53](), [doc/_static/version_switcher.json:1-39](), [.pre-commit-config.yaml:1-59]()

## Release Quality Control

The NetworkX project uses pre-commit hooks to ensure code quality before release:

```mermaid
graph TD
    subgraph "Quality Control"
        precommit["Pre-commit Hooks"] --> format["Code Formatters<br>(Black, Ruff)"]
        precommit --> check["Code Checks<br>(Style, Imports)"]
        precommit --> test["Test Requirements<br>Generation"]
        
        format --> clean["Clean Code Base"]
        check --> quality["Quality Codebase"]
        test --> deps["Up-to-date Dependencies"]
        
        clean --> release["Ready for Release"]
        quality --> release
        deps --> release
    end
```

Pre-commit hooks run automatically on commit and ensure code formatting, check for common issues, and validate imports follow conventions.

Sources: [CONTRIBUTING.rst:83-86](), [.pre-commit-config.yaml:1-59]()

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [doc/developer/about_us.rst](doc/developer/about_us.rst)
- [doc/developer/new_contributor_faq.rst](doc/developer/new_contributor_faq.rst)
- [doc/developer/nxeps/nxep-0002.rst](doc/developer/nxeps/nxep-0002.rst)
- [doc/developer/nxeps/nxep-0004.rst](doc/developer/nxeps/nxep-0004.rst)
- [doc/developer/projects.rst](doc/developer/projects.rst)
- [doc/developer/release.rst](doc/developer/release.rst)
- [doc/reference/glossary.rst](doc/reference/glossary.rst)
- [doc/reference/readwrite/dot.rst](doc/reference/readwrite/dot.rst)
- [doc/release/migration_guide_from_2.x_to_3.0.rst](doc/release/migration_guide_from_2.x_to_3.0.rst)
- [doc/release/release_2.7.rst](doc/release/release_2.7.rst)
- [doc/release/release_3.0.rst](doc/release/release_3.0.rst)

</details>



This page provides a comprehensive guide on how to contribute to NetworkX, covering the development workflow, coding standards, testing, and documentation. For information about the release process, see [Release Process](#7.3).

## Development Workflow Overview

The following diagram illustrates the typical contribution workflow from forking the repository to getting your pull request merged:

```mermaid
flowchart TD
    subgraph "Setup Phase"
        Fork["Fork Repository<br>on GitHub"] --> Clone["Clone Fork Locally<br>git clone"]
        Clone --> AddRemote["Add Upstream Remote<br>git remote add upstream"]
        AddRemote --> DevEnv["Setup Dev Environment<br>pip install -e ."]
        DevEnv --> PreCommit["Install pre-commit<br>pre-commit install"]
    end
    
    subgraph "Development Phase"
        PreCommit --> PullMain["Update main branch<br>git pull upstream main"]
        PullMain --> CreateBranch["Create Feature Branch<br>git checkout -b feature-name"]
        CreateBranch --> MakeChanges["Make Code Changes"]
        MakeChanges --> RunTests["Run Tests<br>pytest --pyargs networkx"]
        RunTests --> Commit["Commit Changes<br>git commit"]
    end
    
    subgraph "Submission Phase"
        Commit --> Push["Push to Fork<br>git push origin feature-name"]
        Push --> CreatePR["Create Pull Request<br>on GitHub"]
        CreatePR --> CITests["CI Tests Run<br>Automated Checks"]
        CITests --> ReviewProcess["Code Review Process"]
        ReviewProcess --> FixIssues["Address Review Comments"]
        FixIssues --> MergePR["PR Merged by Maintainer"]
    end
```

Sources: [CONTRIBUTING.rst:14-198]()

## First-time Contributor Setup

If you're contributing to NetworkX for the first time:

1. **Fork the repository**: Go to [https://github.com/networkx/networkx](https://github.com/networkx/networkx) and click the "fork" button.
2. **Clone your fork**:
   ```bash
   git clone git@github.com:your-username/networkx.git
   ```
3. **Add the upstream repository**:
   ```bash
   cd networkx
   git remote add upstream git@github.com:networkx/networkx.git
   ```
4. **Set up your build environment** using one of these methods:

<table>
<tr>
<th>Using venv (pip-based)</th>
<th>Using conda</th>
</tr>
<tr>
<td>

```bash
# Create a virtualenv
python -m venv networkx-dev
# Activate it
source networkx-dev/bin/activate
# Install dependencies
pip install -r requirements/default.txt -r requirements/test.txt -r requirements/developer.txt
# Build and install NetworkX
pip install -e .
# Test installation
pytest --pyargs networkx
```

</td>
<td>

```bash
# Create a conda environment
conda create --name networkx-dev
# Activate it
conda activate networkx-dev
# Install dependencies
conda install -c conda-forge --file requirements/default.txt --file requirements/test.txt --file requirements/developer.txt
# Install NetworkX from source
pip install -e .
# Test installation
pytest --pyargs networkx
```

</td>
</tr>
</table>

5. **Install pre-commit hooks**:
   ```bash
   pre-commit install
   ```

Sources: [CONTRIBUTING.rst:17-87]()

## Development Process

Once your environment is set up, follow this process for making contributions:

1. **Pull the latest changes** from upstream:
   ```bash
   git checkout main
   git pull upstream main
   ```

2. **Create a branch** for your feature or bugfix with a descriptive name:
   ```bash
   git checkout -b bugfix-for-issue-1480 main
   ```

3. **Make your changes** and commit them locally:
   ```bash
   # Edit files
   git add modified_files
   git commit
   ```

4. **Run tests** before submitting:
   ```bash
   PYTHONPATH=. pytest networkx
   ```

5. **Ensure code formatting** is correct:
   ```bash
   pre-commit run --all-files
   ```

6. **Push your changes** to your fork:
   ```bash
   git push origin bugfix-for-issue-1480
   ```

7. **Create a pull request** on GitHub.

Sources: [CONTRIBUTING.rst:88-139]()

## Testing Framework

NetworkX has an extensive test suite that must pass before pull requests can be merged.

```mermaid
flowchart TD
    subgraph "NetworkX Test Suite"
        TestCommand["pytest networkx"] --> UnitTests["Unit Tests<br>networkx/*/tests/"]
        TestCommand --> DocTests["Documentation Tests<br>--doctest-modules"]
        TestCommand --> Coverage["Test Coverage<br>--cov=networkx"]
        
        UnitTests --> AlgorithmTests["Algorithm Tests<br>networkx/algorithms/tests/"]
        UnitTests --> GraphTests["Graph Class Tests<br>networkx/classes/tests/"]
        UnitTests --> GeneratorTests["Generator Tests<br>networkx/generators/tests/"]
        
        subgraph "Special Test Types"
            DocTests
            ImageTests["Image Comparison Tests<br>--mpl"]
        end
        
        ImageTests --> BaselineImages["Baseline Images<br>networkx/drawing/tests/baseline/"]
    end
```

### Running Tests

- **All tests**: `PYTHONPATH=. pytest networkx`
- **Specific submodule**: `PYTHONPATH=. pytest networkx/readwrite`
- **Specific file**: `PYTHONPATH=. pytest networkx/readwrite/tests/test_edgelist.py`
- **Single test**: `PYTHONPATH=. pytest networkx/readwrite/tests/test_edgelist.py::test_parse_edgelist_with_data_list`
- **Doctests**: `PYTHONPATH=. pytest --doctest-modules networkx`
- **Test coverage**: `PYTHONPATH=. pytest --cov=networkx networkx`
- **Parallel testing**: `pytest -n auto --doctest-modules --pyargs networkx`

### Adding Tests

All code should be tested. If you're adding new functionality, you should also add tests for it:

```python
def test_my_new_function():
    G = nx.Graph()
    # Test your function
    result = nx.my_new_function(G)
    assert result == expected_result
```

For image comparison tests:

```python
@pytest.mark.mpl_image_compare
def test_my_drawing_function():
    fig = plt.figure()
    G = nx.barbell_graph(4, 6)
    # Fix randomness in layout
    pos = nx.spring_layout(G, seed=42)
    nx.draw(G, pos=pos)
    return fig
```

Then generate a baseline image:
```bash
pytest -k test_my_drawing_function --mpl-generate-path=networkx/drawing/tests/baseline
```

Sources: [CONTRIBUTING.rst:325-435]()

## Documentation Guidelines

Documentation is crucial for NetworkX. All code should be documented to the same standard as NumPy and SciPy.

```mermaid
flowchart TD
    subgraph "Documentation Components"
        DocSources["Documentation Sources"] --> RST["RST Files<br>doc/*.rst"]
        DocSources --> API["API Reference<br>Autogenerated"]
        DocSources --> Tutorials["Tutorials"]
        ExampleSources["Gallery Examples<br>examples/*.py"] --> SphinxGallery["sphinx-gallery"]
        
        RST --> SphinxBuild["sphinx-build"]
        API --> SphinxBuild
        Tutorials --> SphinxBuild
        SphinxGallery --> ExampleGallery["Example Gallery"]
        
        SphinxBuild --> HTMLDocs["HTML Documentation"]
        ExampleGallery --> HTMLDocs
        
        HTMLDocs --> DeployedDocs["Deployed Documentation<br>networkx.org"]
    end
```

### Adding Examples

The gallery examples are Python scripts in the `examples/` directory that are automatically executed when the documentation is built:

1. Create a new `.py` file in the appropriate directory inside `examples/`
2. File name should start with `plot_` (e.g., `plot_new_example.py`)
3. Keep the example simple and focused on one feature
4. Add comments explaining non-obvious aspects

### Adding References

When contributing algorithms, include references to papers or resources in the docstring:

```python
"""
...

References
----------
.. [1] Author, A. "Title of the Paper." Journal Name, vol(issue), year, pp-pp.
       https://doi.org/link
"""
```

For papers, follow the Chicago Citation Style. Use DOI links when available.

### Using Math Formulae

When using math symbols or formulae, use raw strings (`r"""`) and LaTeX formatting:

```python
r"""
.. math::
    Ax = \lambda x
"""
```

Sources: [CONTRIBUTING.rst:436-519]()

## Coding Guidelines

Follow these guidelines for all code contributions:

1. **All code should have tests**
2. **All code should be documented** to the NumPy/SciPy standard
3. **Use these import conventions**:
   ```python
   import numpy as np
   import scipy as sp
   import matplotlib as mpl
   import matplotlib.pyplot as plt
   import pandas as pd
   import networkx as nx
   ```
   
4. **Use decorators** like `not_implemented_for` to handle graph type restrictions:
   ```python
   @nx.not_implemented_for("directed", "multigraph")
   def function_not_for_MultiDiGraph(G, others):
       # function not for graphs that are directed and multigraph
       pass
   ```

5. **Avoid returning NumPy scalars** - convert them to Python types:
   ```python
   def convert_to_python_type():
       # Computation resulting in numpy scalar
       a = np.int64(42)
       # Convert to Python scalar before returning
       return a.item()
   ```

Sources: [CONTRIBUTING.rst:252-324]()

## Review Process

After submitting a PR:

1. **Continuous integration** will run automated tests and checks
2. **Reviewers** will provide feedback on your code
3. **Make changes** as needed based on review feedback
4. If the PR **closes an issue**, include `Fixes #issue_number` in the description
5. Once approved, a maintainer will **merge your PR**

### Handling Merge Conflicts

If your branch can no longer be merged automatically:

1. Merge the main branch into yours:
   ```bash
   git fetch upstream main
   git merge upstream/main
   ```
2. Resolve conflicts and commit your changes
3. Push updates to your branch

Sources: [CONTRIBUTING.rst:140-249]()

## Community Resources

- **Mailing List**: [networkx-discuss@googlegroups.com](http://groups.google.com/group/networkx-discuss)
- **Issues and PRs**: [GitHub Issues](https://github.com/networkx/networkx/issues)
- **Code of Conduct**: All interactions are subject to the [NetworkX Code of Conduct](https://networkx.org/documentation/latest/developer/code_of_conduct.html)
- **New Contributor FAQ**: [FAQ for new contributors](https://networkx.org/documentation/latest/developer/new_contributor_faq.html)
- **Mentored Projects**: Check [Mentored Projects](https://networkx.org/documentation/latest/developer/projects.html) for opportunities

## Pre-Commit Configuration

NetworkX uses pre-commit hooks to ensure code quality. The configuration is defined in `.pre-commit-config.yaml` and includes:

1. **Code formatting** with ruff
2. **Code style checks**
3. **Import convention checks**
4. **File consistency checks** (trailing whitespace, line endings, etc.)

The pre-commit hooks run automatically when you commit changes if you installed them with `pre-commit install`.

Sources: [.pre-commit-config.yaml:1-59]()

## Deprecation Process

When deprecating functionality:

1. Use a deprecation warning:
   ```python
   msg = "function_name is deprecated and will be removed in v3.0. Use new_function() instead."
   warnings.warn(msg, DeprecationWarning)
   ```

2. Add a filter to `networkx/conftest.py`
3. Add a reminder to `doc/developer/deprecations.rst`
4. Add an API label to the PR

Sources: [CONTRIBUTING.rst:170-199]()
<!-- source: DeepWiki mcp.deepwiki.com · repo networkx/networkx · page 1 Overview · fetched 2026-11-19 -->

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


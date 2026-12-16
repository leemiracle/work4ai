<!-- source: DeepWiki mcp.deepwiki.com · repo networkx/networkx · page 2 Graph Classes · fetched 2026-11-19 -->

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


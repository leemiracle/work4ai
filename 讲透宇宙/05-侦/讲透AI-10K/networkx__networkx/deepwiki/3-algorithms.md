<!-- source: DeepWiki mcp.deepwiki.com · repo networkx/networkx · page 3 Algorithms · fetched 2026-11-19 -->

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


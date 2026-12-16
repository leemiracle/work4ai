<!-- source: DeepWiki mcp.deepwiki.com · repo networkx/networkx · page 6 Graph Generation · fetched 2026-11-19 -->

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


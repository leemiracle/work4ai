<!-- source: DeepWiki mcp.deepwiki.com · repo networkx/networkx · page 5 Input/Output · fetched 2026-11-19 -->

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


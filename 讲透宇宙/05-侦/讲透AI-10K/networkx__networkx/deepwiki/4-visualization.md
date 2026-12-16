<!-- source: DeepWiki mcp.deepwiki.com · repo networkx/networkx · page 4 Visualization · fetched 2026-11-19 -->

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


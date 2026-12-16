<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · extra page Graph Rendering and Visualization · fetched 2026-11-13 -->

# Graph Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/runnables/graph.py](libs/core/langchain_core/runnables/graph.py)
- [libs/core/langchain_core/runnables/graph_ascii.py](libs/core/langchain_core/runnables/graph_ascii.py)
- [libs/core/langchain_core/runnables/graph_mermaid.py](libs/core/langchain_core/runnables/graph_mermaid.py)
- [libs/core/langchain_core/runnables/graph_png.py](libs/core/langchain_core/runnables/graph_png.py)
- [libs/core/tests/unit_tests/runnables/__snapshots__/test_graph.ambr](libs/core/tests/unit_tests/runnables/__snapshots__/test_graph.ambr)
- [libs/core/tests/unit_tests/runnables/test_graph.py](libs/core/tests/unit_tests/runnables/test_graph.py)

</details>



The graph rendering and visualization subsystem in `langchain-core` supports the construction, inspection, and visual rendering of execution flows for composed `Runnable` objects (such as chains and workflows). It transforms `Runnable` compositions into graph data structures and renders these graphs using multiple output formats:

- **Mermaid.js syntax** for embedding in Markdown or web-based viewers,
- **ASCII art** for terminal-friendly rendering,
- **PNG images** for high-fidelity rasterized visualization.

This subsystem enables developers to introspect, document, and debug complex `Runnable` workflows with visually structured diagrams.

The key implementation modules are:

- **Core graph data structures and APIs:** `libs/core/langchain_core/runnables/graph.py` for defining `Graph`, `Node`, `Edge` and graph manipulation [libs/core/langchain_core/runnables/graph.py:1-242]()  
- **Mermaid diagram rendering:** `libs/core/langchain_core/runnables/graph_mermaid.py` for Mermaid.js syntax generation with styling, subgraphs, and frontmatter support [libs/core/langchain_core/runnables/graph_mermaid.py:1-215]()  
- **ASCII art rendering:** `libs/core/langchain_core/runnables/graph_ascii.py` for terminal-friendly DAG rendering using the Sugiyama layout algorithm via `grandalf` [libs/core/langchain_core/runnables/graph_ascii.py:1-222]()  
- **PNG raster rendering:** `libs/core/langchain_core/runnables/graph_png.py` for exporting graphs as PNG images with `pygraphviz` and Graphviz integration [libs/core/langchain_core/runnables/graph_png.py:1-215]()  

Sources: [libs/core/langchain_core/runnables/graph.py:1-242](), [libs/core/langchain_core/runnables/graph_mermaid.py:1-215](), [libs/core/langchain_core/runnables/graph_ascii.py:1-222](), [libs/core/langchain_core/runnables/graph_png.py:1-215]()

---

## Core Graph Data Structures (`Graph`, `Node`, `Edge`)

Runnables expose their internal structure through a directed graph representation composed of nodes and edges. This representation is used for visual rendering and further analysis.

### Primary Entities

- **`Edge`**: A directed connection identified by `source` and `target` node IDs. It can optionally carry `data` and a boolean `conditional` flag indicating dynamic branching edges [libs/core/langchain_core/runnables/graph.py:68-95]().

- **`Node`**: Represents an operation or schema barrier, uniquely identified by `id`, contains a `name` for display, and optional `data` which can be a `Runnable` object or a Pydantic model class. It also contains optional metadata [libs/core/langchain_core/runnables/graph.py:98-130]().

- **`Branch`**: Encapsulates branching logic with a predicate function and optional mapping to branch end nodes [libs/core/langchain_core/runnables/graph.py:133-140]().

### Graph Construction

The `Graph` class tracks nodes and edges, offers facilities to add and connect nodes, and to determine special nodes like the first and last node in execution flow.

Runnables generate their graph representation by invoking `.get_graph()`, which yields an instance of `Graph` that models their computational workflow [libs/core/langchain_core/runnables/graph.py:30](), [libs/core/tests/unit_tests/runnables/test_graph.py:27-42]().

### Code Entity to Runtime Graph Mapping Diagram

```mermaid
classDiagram
    class Runnable {
        +get_graph() Graph
    }
    class Graph {
        +dict nodes
        +list edges
        +add_node() Node
        +add_edge() Edge
        +draw_mermaid() str
        +draw_ascii() str
    }
    class Node {
        +str id
        +str name
        +Any data
        +dict metadata
    }
    class Edge {
        +str source
        +str target
        +Any data
        +bool conditional
    }
    Runnable --> Graph : "generates via get_graph()"
    Graph *-- Node : "contains"
    Graph *-- Edge : "contains"
```

Sources: [libs/core/langchain_core/runnables/graph.py:68-140](), [libs/core/langchain_core/runnables/graph.py:30]()

---

## Mermaid Rendering (`draw_mermaid`)

Mermaid is a popular syntax for defining flowcharts in Markdown and web contexts. The `draw_mermaid` function generates Mermaid graph syntax from the `graph` data structures. It supports advanced features such as styling nodes, rendering conditional edges, grouping nodes into hierarchical subgraphs, and customizable frontmatter for Mermaid configurations.

### `draw_mermaid` Functionality

- **Inputs**:  
  - `nodes` and `edges` from the `Graph` object [libs/core/langchain_core/runnables/graph_mermaid.py:86-88]().  
  - Optional parameters like `first_node`, `last_node` to highlight entry and exit nodes [libs/core/langchain_core/runnables/graph_mermaid.py:90-91]().  
  - Customizable `node_styles` for coloring specific node types [libs/core/langchain_core/runnables/graph_mermaid.py:94]().  
  - `curve_style` to define edge curve rendering (e.g., linear, cardinal) [libs/core/langchain_core/runnables/graph_mermaid.py:93]().  
  - `wrap_label_n_words` to format edge labels neatly [libs/core/langchain_core/runnables/graph_mermaid.py:95]().  
  - `frontmatter_config` for injecting Mermaid configuration YAML frontmatter (e.g., setting themes, flowchart options) [libs/core/langchain_core/runnables/graph_mermaid.py:96]().

- **Hierarchy Support**:  
  Nodes with colon (`:`) delimiters in their IDs are parsed into nested subgraphs using Mermaid's `subgraph` constructs, preserving logical grouping and namespace separation in visualization [libs/core/langchain_core/runnables/graph_mermaid.py:157-164]().

- **Node Labeling and Metadata**:  
  Labels sanitize special Markdown characters and optionally embed node metadata as HTML fragments within node boxes [libs/core/langchain_core/runnables/graph_mermaid.py:58-62](), [libs/core/langchain_core/runnables/graph_mermaid.py:173-190]().

- **Output**:  
  Complete Mermaid-formatted graph string ready for rendering in Mermaid-compatible viewers, optionally with YAML frontmatter config blocks [libs/core/langchain_core/runnables/graph_mermaid.py:97-152]().

### Mermaid Rendering Pipeline

```mermaid
graph TD;
    subgraph "libs/core/langchain_core/runnables/"
        G["Graph"]
        DM["draw_mermaid"]
        SC["_to_safe_id"]
        SG["Subgraph_Grouping"]
        OUTPUT["Mermaid_Syntax"]
        G --> DM
        DM --> SC
        SC --> SG
        SG --> OUTPUT
    end
```

Sources: [libs/core/langchain_core/runnables/graph_mermaid.py:58-215]()

---

## ASCII Rendering (`graph_ascii.py`)

When graphical display is impractical, an ASCII art renderer provides a terminal-friendly graph visualization leveraging the `grandalf` library for layout computation.

### Implementation Highlights

- **VertexViewer**:  
  Defines bounding box dimensions for each node to facilitate layout calculations during graph rendering. Vertices have a fixed height and variable width depending on node name length [libs/core/langchain_core/runnables/graph_ascii.py:27-56]().

- **AsciiCanvas**:  
  Implements a mutable 2D grid canvas allowing insertion of character points, horizontal/vertical/diagonal lines, text, and rectangles to draw boxes representing nodes and edges [libs/core/langchain_core/runnables/graph_ascii.py:57-192]().

- **Sugiyama Layout Algorithm**:  
  The `_build_sugiyama_layout` function converts `Graph` nodes and edges into `grandalf` vertices and edges, applies hierarchical Sugiyama layering and edge routing to produce an aesthetically pleasing layout [libs/core/langchain_core/runnables/graph_ascii.py:201-222]().

- **Rendering Output**:  
  The final ASCII diagram uses characters like `+`, `-`, `|`, and `*` to draw node boxes and connecting edges with clear hierarchical flow. This output is suitable for logs, console prints, and quick inspection.

Sources: [libs/core/langchain_core/runnables/graph_ascii.py:1-222]()

---

## PNG Renderer (`PngDrawer`)

The PNG renderer leverages the `pygraphviz` Python bindings and Graphviz layout engines to produce high-resolution visual diagrams saved as PNG files.

### Features and Workflow

- **Initialization**:  
  The `PngDrawer` class can be instantiated with optional font settings and customizable label dictionaries for both nodes and edges. Labels override default names with tailored strings for clarity or branding [libs/core/langchain_core/runnables/graph_png.py:28-53]().

- **Graph Construction**:  
  The `draw` method builds a `pgv.AGraph` directed graph object with customized node separation and rank separation distances [libs/core/langchain_core/runnables/graph_png.py:120-140]().

- **Node and Subgraph Addition**:  
  Nodes are added with filled yellow styling and bold labels. Subgraphs are recursively created via grouping nodes with shared hierarchical prefixes into clustered subgraphs, preserving nested visualization [libs/core/langchain_core/runnables/graph_png.py:160-190]().

- **Edge Addition and Styling**:  
  Edges are added with conditional edges rendered as dotted lines, and labels adjusted via configured overrides [libs/core/langchain_core/runnables/graph_png.py:191-203]().

- **Rendering and Output**:  
  The graph is rendered using the `dot` layout to PNG. The rendered binary data is either saved to disk (if a path is specified) or returned directly as bytes for in-memory usage. Proper cleanup is ensured by closing the `pgv.AGraph` instance [libs/core/langchain_core/runnables/graph_png.py:120-154]().

Sources: [libs/core/langchain_core/runnables/graph_png.py:1-215]()

---

## Summary Diagram: From Natural Language Composition to Graph Visualization

This diagram maps the high-level operational flow from invoking `Runnable` composition in natural language space through to various code entities responsible for graph creation and rendering:

```mermaid
graph TD
    NL["NaturalLanguageInput:ChainOrRunnableComposition"]
    RN["Runnable.get_graph()"]
    G["Graph(nodes: dict, edges: list)"]
    GD["draw_mermaid()"]
    GA["_build_sugiyama_layout()"]
    PG["PngDrawer.draw()"]
    MM["graph_mermaid.py"]
    AA["graph_ascii.py"]
    PP["graph_png.py"]

    NL --> RN
    RN --> G
    G --> GD
    G --> GA
    G --> PG

    GD --> MM
    GA --> AA
    PG --> PP
```

Sources: [libs/core/langchain_core/runnables/graph.py:1-242](), [libs/core/langchain_core/runnables/graph_mermaid.py:1-215](), [libs/core/langchain_core/runnables/graph_ascii.py:1-222](), [libs/core/langchain_core/runnables/graph_png.py:1-215]()

---

## Graph JSON Serialization and Metadata

Nodes support serialization to JSON including:

- Simple identifier strings for schema or unlabeled nodes,
- Runnable-specific metadata with LCID, type,
- Optionally, full Pydantic model schemas embedded in output JSON.

This serialization aids debugging, graph storage, and external tooling integration [libs/core/langchain_core/runnables/graph.py:202-242]().

Sources: [libs/core/langchain_core/runnables/graph.py:202-242]()

---

## Testing and Validation

Unit tests in `libs/core/tests/unit_tests/runnables/test_graph.py` cover key functionalities:

- Graph construction from various `Runnable` components,
- Trimming graph nodes (e.g., first/last nodes),
- Mermaid and ASCII output snapshot testing,
- Complex graph shapes including sequence and nested subgraph cases.

Tests also validate Mermaid output rendering correctness with frontmatter and special character escapes [libs/core/tests/unit_tests/runnables/test_graph.py:27-159]().

Sources: [libs/core/tests/unit_tests/runnables/test_graph.py:27-159](), [libs/core/tests/unit_tests/runnables/__snapshots__/test_graph.ambr:1-141]()

---

# References

- Core Graph Types and Utilities: `libs/core/langchain_core/runnables/graph.py`  
- Mermaid Renderer Implementation: `libs/core/langchain_core/runnables/graph_mermaid.py`  
- ASCII Art Renderer Implementation: `libs/core/langchain_core/runnables/graph_ascii.py`  
- PNG Renderer Implementation: `libs/core/langchain_core/runnables/graph_png.py`  
- Unit Test Examples: `libs/core/tests/unit_tests/runnables/test_graph.py`

Sources: [libs/core/langchain_core/runnables/graph.py:1-242](), [libs/core/langchain_core/runnables/graph_mermaid.py:1-215](), [libs/core/langchain_core/runnables/graph_ascii.py:1-222](), [libs/core/langchain_core/runnables/graph_png.py:1-215](), [libs/core/tests/unit_tests/runnables/test_graph.py:1-159]()

---


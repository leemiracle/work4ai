<!-- source: DeepWiki mcp.deepwiki.com · repo lutzroeder/netron · page 5 Graph Visualization System · fetched 2026-11-19 -->

# Graph Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/armnn-metadata.json](source/armnn-metadata.json)
- [source/caffe2-metadata.json](source/caffe2-metadata.json)
- [source/dagre.js](source/dagre.js)
- [source/dl4j-metadata.json](source/dl4j-metadata.json)
- [source/grapher.css](source/grapher.css)
- [source/grapher.js](source/grapher.js)
- [source/keras-metadata.json](source/keras-metadata.json)
- [source/torch-metadata.json](source/torch-metadata.json)
- [source/worker.js](source/worker.js)

</details>



The Graph Visualization System in Netron is responsible for rendering neural network models as interactive graphs. It converts abstract model representations into visual diagrams that users can explore and analyze. This system handles graph layout, rendering, and user interaction, enabling effective visualization of complex network architectures.

## Architecture Overview

The graph visualization system is built around several key components that work together to transform model representations into interactive diagrams.

```mermaid
flowchart TB
    subgraph "Input"
        ModelGraph["Model Graph Structure"]
    end

    subgraph "Graph Visualization System"
        GrapherJS["grapher.Graph Class"]
        DagreJS["dagre.layout Algorithm"]
        Worker["worker.js Background Worker"]
        SVGRenderer["SVG DOM Elements"]
        
        GrapherJS --> DagreJS
        DagreJS -.-> Worker
        GrapherJS --> SVGRenderer
    end

    subgraph "Output"
        SVG["Interactive SVG Graph"]
        Interaction["User Interaction\n(zoom, pan, select)"]
        
        SVG --> Interaction
        Interaction --> SVG
    end

    ModelGraph --> GrapherJS
```

Sources:
- [source/grapher.js:4-324]()
- [source/dagre.js:2-705]()
- [source/worker.js:1-32]()

## Core Components

### Graph Data Structure

The graph is represented by a custom data structure in the `grapher.Graph` class. This structure maintains collections of nodes and edges and supports compound graphs (graphs where nodes can contain other nodes).

```mermaid
classDiagram
    class "grapher.Graph" {
        -_nodes: Map
        -_edges: Map
        -_focusable: Map
        -_focused: null
        -_children: Map
        -_parent: Map
        +setNode(node)
        +setEdge(edge)
        +setParent(node, parent)
        +nodes()
        +edges()
        +hasNode(key)
        +node(key)
        +edge(v, w)
        +parent(key)
        +children(key)
        +build(document)
        +measure()
        +layout(worker)
        +update()
    }
```

The graph structure supports:
- Nodes with associated labels and attributes
- Edges connecting nodes
- Parent-child relationships for hierarchical graphs
- Focus and interaction states
- Event handling for interactive elements

Sources:
- [source/grapher.js:4-104]()
- [source/grapher.js:106-210]() - Build method
- [source/grapher.js:212-300]() - Layout method
- [source/grapher.js:302-324]() - Update method

### Layout System

The layout system uses the Dagre algorithm to position nodes and edges in a way that effectively visualizes the network structure. Dagre is a JavaScript implementation of a directed graph layout algorithm that produces hierarchical layouts.

```mermaid
flowchart TD
    Input["Input Graph\n(Nodes & Edges)"]
    
    subgraph "Dagre Layout Process"
        Acyclic["acyclic_run\nRemove Cycles"]
        Rank["rank\nAssign Ranks"]
        NestingGraph["nestingGraph_run\nHandle Compound Graphs"]
        RemoveEmptyRanks["removeEmptyRanks"]
        Normalize["normalize\nBreak Long Edges"]
        Position["position\nPosition Nodes"]
        RouteEdges["routeEdges\nRoute Edge Paths"]
        Cleanup["nestingGraph_cleanup\nCleanup"]
    end
    
    Output["Positioned Graph"]
    
    Input --> Acyclic
    Acyclic --> Rank
    Rank --> NestingGraph
    NestingGraph --> RemoveEmptyRanks
    RemoveEmptyRanks --> Normalize
    Normalize --> Position
    Position --> RouteEdges
    RouteEdges --> Cleanup
    Cleanup --> Output
```

The layout algorithm:
1. Removes cycles in the graph (temporarily reverses some edges)
2. Assigns ranks (vertical positions) to nodes using network simplex algorithm
3. Handles compound graphs (clusters) with nesting
4. Removes empty ranks and normalizes the graph
5. Positions nodes within their ranks
6. Routes edges with proper paths and coordinates
7. Restores the original edge directions

For large graphs, the layout process can be offloaded to a background worker thread to maintain UI responsiveness.

Sources:
- [source/dagre.js:8-32]() - Main layout function
- [source/dagre.js:116-159]() - Acyclic processing
- [source/dagre.js:179-517]() - Rank assignment
- [source/dagre.js:591-652]() - Nesting graph handling
- [source/dagre.js:705-1000]() - Position calculation
- [source/worker.js:1-32]() - Worker thread implementation

### Rendering System

The rendering system converts the laid-out graph into SVG elements for display. Different SVG groups are created for various parts of the graph:

```mermaid
flowchart TD
    Origin["SVG #origin Element"]
    Origin --> Clusters["clusters Group"]
    Origin --> EdgePaths["edge-paths Group"]
    Origin --> EdgePathsHitTest["edge-paths-hit-test Group"]
    Origin --> EdgeLabels["edge-labels Group"]
    Origin --> Nodes["nodes Group"]
    
    subgraph "Edge Elements"
        EdgePaths --> EdgePathsDefs["defs Element"]
        EdgePathsDefs --> Markers["Arrow Markers\n(arrowhead, arrowhead-select, arrowhead-hover)"]
        EdgePaths --> Paths["SVG Path Elements\nwith marker-end"]
        EdgeLabels --> Labels["Edge Label Elements"]
    end
    
    subgraph "Node Elements"
        Nodes --> NodeElements["Node Elements"]
        NodeElements --> NodeBorders["Border Paths"]
        NodeElements --> Headers["Node Headers"]
        NodeElements --> ArgumentLists["Argument Lists"]
        Headers --> HeaderEntries["Header Entries\n(type, name, etc.)"]
        ArgumentLists --> Arguments["Arguments\n(inputs, attributes)"]
    end
```

The rendering process:
1. Creates appropriate SVG groups for different graph elements
2. Renders nodes with their headers, borders, and argument lists
3. Renders edges with proper arrow markers and paths
4. Adds hitboxes for user interaction (edge-paths-hit-test)
5. Sets up event handlers for interactive elements
6. Applies CSS styles for different node types and states

Sources:
- [source/grapher.js:106-210]() - Build method
- [source/grapher.js:326-424]() - Node class
- [source/grapher.js:425-575]() - Node.Header class
- [source/grapher.js:577-672]() - ArgumentList class
- [source/grapher.css:1-145]() - Styling for graph elements

### Worker-based Layout

For large graphs, layout calculations can be performance-intensive. The system uses a web worker to perform these calculations in a background thread, preventing UI freezes.

```mermaid
sequenceDiagram
    participant Graph as "grapher.Graph"
    participant Worker as "worker.js"
    participant Dagre as "dagre.layout"
    
    Graph->>Worker: worker.request({type: 'dagre.layout', nodes, edges, layout, state})
    Note right of Worker: Shows progress dialog for large graphs
    Worker->>Dagre: import('./dagre.js')
    Worker->>Dagre: dagre.layout(nodes, edges, layout, state)
    Note over Dagre: Performs layout algorithm in background thread
    Dagre->>Worker: Return positioned nodes and edges
    Worker->>Graph: postMessage with positioned elements
    Graph->>Graph: Update node and edge positions
    Graph->>Graph: Call update() to refresh SVG
```

The worker implementation:
1. Receives graph structure and layout configuration via message
2. Dynamically imports the dagre.js module
3. Performs the layout algorithm in a separate thread
4. Returns the positioned nodes and edges to the main thread
5. Shows a progress dialog for very large graphs (>3000 nodes)

Sources:
- [source/worker.js:1-32]() - Worker implementation
- [source/grapher.js:222-291]() - Layout method with worker handling

## Interaction Model

The graph visualization system includes robust support for user interactions:

### Selection and Focus

Users can select nodes or edges to highlight them and view their properties. The system maintains focus states and provides visual feedback for the selected elements.

```mermaid
stateDiagram-v2
    [*] --> Normal
    Normal --> Hover: pointerover
    Hover --> Selected: click
    Hover --> Normal: pointerleave
    Selected --> Normal: deselect
```

Sources:
- [source/grapher.js:138-163]()
- [source/view.js:264-283]()

### Navigation Controls

The system includes controls for:
- Zooming in and out of the graph
- Panning by dragging
- Automatic scrolling to selected elements

```mermaid
flowchart LR
    subgraph "Zoom Controls"
        ZoomIn["Zoom In Function"]
        ZoomOut["Zoom Out Function"]
        ResetZoom["Reset Zoom Function"]
        MouseWheel["Mouse Wheel Handler"]
        Pinch["Pinch Gesture Handler"]
    end
    
    subgraph "Pan Controls"
        PointerDown["Pointer Down Handler"]
        PointerMove["Pointer Move Handler"]
        PointerUp["Pointer Up Handler"]
    end
    
    subgraph "Navigation"
        ScrollTo["Scroll To Function"]
    end
```

The system supports multiple input methods:
- Mouse wheel for zooming or scrolling (configurable)
- Touch gestures for mobile devices
- Pointer events for dragging/panning

Sources:
- [source/view.js:361-372]()
- [source/view.js:405-426]() - Zoom handling
- [source/view.js:428-485]() - Pointer event handling
- [source/view.js:487-522]() - Touch event handling
- [source/view.js:555-568]() - Mouse wheel handler
- [source/view.js:571-642]() - ScrollTo function

## Styling System

The visualization system uses CSS for styling graph elements, with specialized styles for different node types and states.

```mermaid
flowchart TD
    subgraph "Node Type Styling"
        Function["node-item-function"]
        Type["node-item-type"]
        Layer["node-item-type-layer"]
        Activation["node-item-type-activation"]
        Pool["node-item-type-pool"]
        Normalization["node-item-type-normalization"]
        Dropout["node-item-type-dropout"]
        Shape["node-item-type-shape"]
        Tensor["node-item-type-tensor"]
        Transform["node-item-type-transform"]
        Data["node-item-type-data"]
        Quantization["node-item-type-quantization"]
        Attention["node-item-type-attention"]
    end
    
    subgraph "Element Styling"
        Node["node"]
        NodeItem["node-item"]
        NodeBorder["node-border"]
        NodeArgument["node-argument"]
        NodeArgumentList["node-argument-list"]
        EdgePath["edge-path"]
        EdgeLabel["edge-label"]
        Cluster["cluster"]
    end
    
    subgraph "State Styling"
        Select["select"]
        Hover[":hover"]
        EdgePathControl["edge-path-control-dependency"]
    end
    
    subgraph "Dark Mode Support"
        DarkMode["@media (prefers-color-scheme: dark)"]
    end
```

The styling system includes:

1. **Node Type Styling**:
   - Different colors and styles for various node types (layer, activation, pool, etc.)
   - Special styling for function nodes, input nodes, and constant nodes

2. **Element Styling**:
   - Base styles for nodes, edges, borders, and text elements
   - Argument list and argument styling
   - Edge paths and arrow markers

3. **State Styling**:
   - Selected elements (highlighted with red border)
   - Hover states for interactive elements
   - Special styling for control dependency edges (dashed lines)

4. **Dark Mode Support**:
   - Complete dark mode theme with adjusted colors
   - Maintains readability in both light and dark modes

Sources:
- [source/grapher.css:1-145]()

## Graph Layout Configuration

The layout algorithm can be configured with various parameters to control how the graph is arranged:

| Parameter | Description | Default in Netron |
|-----------|-------------|-------------------|
| `rankdir` | Direction of layout (TB, BT, LR, RL) | `LR` for horizontal layout |
| `ranker` | Ranking algorithm (network-simplex, tight-tree, longest-path) | `network-simplex` (or `longest-path` for large graphs) |
| `nodesep` | Horizontal separation between nodes | 20 pixels |
| `ranksep` | Vertical separation between ranks | 20 pixels |
| `align` | Node alignment within ranks | Not explicitly set |
| `edgesep` | Minimum separation between edges | Not explicitly set |
| `marginx` | Horizontal margin | Not explicitly set |
| `marginy` | Vertical margin | Not explicitly set |

The layout direction is determined by the `direction` option in the graph, with a special case for graphs with no edges:

```javascript
// Determine if the graph should be rotated
const direction = this.options.direction;
const rotate = edges.length === 0 ? direction === 'vertical' : direction !== 'vertical';
if (rotate) {
    layout.rankdir = 'LR';
}
```

For very large graphs (>3000 nodes), Netron automatically switches to the faster `longest-path` ranker:

```javascript
if (nodes.length > 3000) {
    layout.ranker = 'longest-path';
}
```

Sources:
- [source/dagre.js:505-516]() - Ranker selection
- [source/grapher.js:244-257]() - Layout configuration

## Node Structure and Customization

The graph visualization system provides a flexible node structure that can be customized for different types of neural network components.

```mermaid
classDiagram
    class "grapher.Node" {
        -_blocks: Array
        +header()
        +list()
        +canvas()
        +build(document, parent)
        +measure()
        +layout()
        +update()
        +select()
        +deselect()
    }
    
    class "grapher.Node.Header" {
        -_entries: Array
        +add(id, classList, content, tooltip, handler)
        +build(document, parent)
        +measure()
        +layout()
        +update()
    }
    
    class "grapher.Node.Header.Entry" {
        +id: string
        +classList: Array
        +content: string
        +tooltip: string
        +handler: function
        +on(event, callback)
        +emit(event, data)
        +build(document, parent)
        +measure()
        +layout()
    }
    
    class "grapher.ArgumentList" {
        -_items: Array
        +argument(name, value)
        +add(value)
        +on(event, callback)
        +emit(event, data)
        +build(document, parent)
        +measure()
        +layout()
        +update()
    }
    
    class "grapher.Argument" {
        +name: string
        +content: any
        +tooltip: string
        +separator: string
        +type: string
        +build(document, parent)
        +measure()
        +layout()
        +update()
    }
    
    grapher.Node --> grapher.Node.Header : contains
    grapher.Node --> grapher.ArgumentList : contains
    grapher.Node.Header --> grapher.Node.Header.Entry : contains
    grapher.ArgumentList --> grapher.Argument : contains
```

A typical node consists of:

1. **Header**: Contains entries for node type, name, and other key information
   - Each entry can have custom styling, tooltips, and event handlers
   - Headers can be styled differently based on node type

2. **Argument List**: Contains inputs, outputs, and attributes
   - Arguments can be simple values or nested nodes
   - Support for arrays of arguments
   - Custom tooltips and event handlers

3. **Border**: Surrounds the node with rounded corners
   - Styling changes for selection state

This structure allows for consistent visualization of different types of neural network components while maintaining flexibility for specialized node types.

Sources:
- [source/grapher.js:326-424]() - Node class
- [source/grapher.js:425-575]() - Node.Header class
- [source/grapher.js:577-672]() - ArgumentList class
- [source/grapher.js:674-750]() - Argument class

## Edge Representation and Styling

The graph visualization system provides a comprehensive way to represent and style edges between nodes.

```mermaid
flowchart LR
    subgraph "Edge Components"
        Path["edge-path\nSVG Path Element"]
        HitTest["edge-paths-hit-test\nWider Path for Interaction"]
        Label["edge-label\nOptional Text Label"]
        Marker["arrowhead\nSVG Marker Element"]
    end
    
    subgraph "Edge States"
        Normal["Normal State"]
        Selected["Selected State\n.select Class"]
        Hover["Hover State\narrowhead-hover"]
    end
    
    subgraph "Edge Types"
        Standard["Standard Edge"]
        Control["Control Dependency\nedge-path-control-dependency"]
    end
    
    Path --> Marker
    Path --> Normal
    Path --> Selected
    HitTest --> Hover
    Standard --> Path
    Control --> Path
```

Key features of edge representation:

1. **Path Rendering**:
   - SVG path elements with marker-end for arrowheads
   - Path calculation based on Dagre layout algorithm
   - Support for self-edges (loops)

2. **Interaction Support**:
   - Separate hit-test layer with wider paths for easier selection
   - Event handlers for hover and click events
   - Visual feedback for hover and selection states

3. **Edge Labels**:
   - Optional labels positioned along the edge
   - Label positioning based on edge direction and layout

4. **Edge Types**:
   - Standard edges with solid lines
   - Control dependency edges with dashed lines
   - Custom styling for different edge types

5. **Edge States**:
   - Normal state with default styling
   - Selected state with highlighted path and arrowhead
   - Hover state with highlighted path and arrowhead

Sources:
- [source/grapher.js:123-169]() - Edge path and hit test creation
- [source/grapher.css:65-79]() - Edge styling

## Dark Mode Support

The graph visualization system includes comprehensive support for dark mode, ensuring readability in both light and dark environments.

```mermaid
flowchart TD
    subgraph "Light Mode"
        LightNode["Node\nBackground: white\nBorder: #333"]
        LightEdge["Edge\nStroke: #000"]
        LightText["Text\nColor: #000"]
        LightSelect["Selection\nColor: rgba(220, 0, 0, 0.9)"]
    end
    
    subgraph "Dark Mode"
        DarkNode["Node\nBackground: #404040\nBorder: #1d1d1d"]
        DarkEdge["Edge\nStroke: #888"]
        DarkText["Text\nColor: #dfdfdf"]
        DarkSelect["Selection\nColor: rgba(192, 0, 0, 0.8)"]
    end
    
    CSS["@media (prefers-color-scheme: dark)"]
    CSS --> DarkNode
    CSS --> DarkEdge
    CSS --> DarkText
    CSS --> DarkSelect
```

The dark mode implementation:

1. **Media Query Detection**:
   - Uses `@media (prefers-color-scheme: dark)` to detect system preference
   - Automatically switches between light and dark themes

2. **Color Adjustments**:
   - Darker backgrounds for nodes and elements
   - Lighter text colors for readability
   - Adjusted opacity for node type colors
   - Modified selection and hover colors

3. **Consistent Visual Hierarchy**:
   - Maintains the same visual structure in both modes
   - Preserves the distinction between different node types
   - Ensures interactive elements remain discoverable

4. **Edge and Arrow Styling**:
   - Lighter edge colors in dark mode
   - Adjusted arrow markers for visibility
   - Consistent selection highlighting

The dark mode styling ensures that the graph visualization remains effective and readable regardless of the user's system preferences or lighting conditions.

Sources:
- [source/grapher.css:84-145]() - Dark mode styling

## Example Graph Rendering Process

The complete process from model to visualization follows these steps:

```mermaid
sequenceDiagram
    participant Model as "Model Object"
    participant View as "View Controller"
    participant Graph as "grapher.Graph"
    participant Dagre as "dagre.layout"
    participant SVG as "SVG Element"
    
    Model->>View: Load model
    View->>Graph: Create graph from model
    Graph->>Graph: Create nodes and edges
    Graph->>Graph: Measure node dimensions
    Graph->>Dagre: Request layout
    Dagre->>Graph: Return positioned elements
    Graph->>SVG: Render elements
    View->>View: Set up interaction handlers
```

Sources:
- [source/view.js:340-348]()
- [source/grapher.js:219-311]()

---


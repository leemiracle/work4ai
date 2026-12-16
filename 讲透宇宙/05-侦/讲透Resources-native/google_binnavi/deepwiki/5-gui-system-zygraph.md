<!-- source: DeepWiki mcp.deepwiki.com · repo google/binnavi · page 5 GUI System (ZyGraph) · fetched 2026-11-16 -->

# GUI System (ZyGraph)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/main/java/com/google/security/zynamics/binnavi/Gui/MainWindow/ProjectTree/Nodes/ModuleContainer/CModuleContainerNode.java](src/main/java/com/google/security/zynamics/binnavi/Gui/MainWindow/ProjectTree/Nodes/ModuleContainer/CModuleContainerNode.java)
- [src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphDialogs.java](src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphDialogs.java)
- [src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphPrinter.java](src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphPrinter.java)
- [src/main/java/com/google/security/zynamics/zylib/general/Convert.java](src/main/java/com/google/security/zynamics/zylib/general/Convert.java)
- [src/main/java/com/google/security/zynamics/zylib/yfileswrap/gui/zygraph/editmode/actions/CDefaultNodeExitAction.java](src/main/java/com/google/security/zynamics/zylib/yfileswrap/gui/zygraph/editmode/actions/CDefaultNodeExitAction.java)

</details>



## Purpose and Scope

This document describes the GUI System in BinNavi, centered around the ZyGraph component, which is the primary graph visualization framework used throughout the application. ZyGraph provides a wrapper around the commercial yFiles graph library, enabling the visualization and manipulation of disassembled code in graph form. This page focuses on the core components of the GUI system, node types, interaction mechanisms, and integration with other parts of BinNavi.

For information about the database interaction that supplies data to these visualizations, see the Database System (#4). For details on REIL translation that affects what is displayed, see the REIL Translation System (#6).

## Architecture Overview

The ZyGraph system serves as the central visualization component in BinNavi, providing interactive graph views for disassembled code:

```mermaid
graph TD
    subgraph "ZyGraph System"
        ZyGraph["ZyGraph (Main Component)"]
        yFiles["yFiles Library (Commercial)"]
        NodeTypes["Node Types"]
        EventHandling["Event Handling"]
        
        ZyGraph --> yFiles
        ZyGraph --> NodeTypes
        ZyGraph --> EventHandling
    end
    
    subgraph "Supporting UI Components"
        ProjectTree["Project Tree"]
        GraphWindows["Graph Windows"]
        Dialogs["Dialog System"]
        
        ZyGraph --> ProjectTree
        ZyGraph --> GraphWindows
        ZyGraph --> Dialogs
    end
    
    subgraph "Integration Points"
        Database[(Database System)]
        REILTranslation["REIL Translation"]
        
        Database --> ZyGraph
        REILTranslation --> ZyGraph
    end
```

Sources: Overview diagram, GUI Components diagram

## Core Components

### ZyGraph Component

ZyGraph is the central visualization component in BinNavi that wraps around the commercial yFiles graph library. It provides:

1. Graph rendering and manipulation capabilities
2. Node and edge visualization
3. Interactive features (selection, highlighting, tooltips)
4. Customizable visual properties

The component is designed to visualize disassembled code as interactive graphs, where nodes represent code blocks and edges represent control flow between blocks.

```mermaid
classDiagram
    class ZyGraph {
        -Graph2D graph
        -GraphView view
        -GraphSettings settings
        +updateViews()
        +getRawView()
        +getNode()
        +getSettings()
    }
    
    class EditMode {
        +mouseEntered()
        +mouseExited()
        +mouseClicked()
    }
    
    class Highlighter {
        +highlightNode()
        +highlightEdge()
    }
    
    ZyGraph --> EditMode
    ZyGraph --> Highlighter
```

Sources: `src/main/java/com/google/security/zynamics/zylib/yfileswrap/gui/zygraph/editmode/actions/CDefaultNodeExitAction.java`

### Node Types

BinNavi's ZyGraph system supports different types of nodes to represent various program elements:

```mermaid
classDiagram
    class ZyGraphNode {
        +getGraph()
        +getObject()
    }
    
    class CodeNode {
        -INaviCodeNode node
        -List~INaviInstruction~ instructions
        +getInstructions()
    }
    
    class GroupNode {
        -CGroupNode node
        -List~ZyGraphNode~ childNodes
        +getChildNodes()
    }
    
    class TextNode {
        -CTextNode node
        -String text
        +getText()
    }
    
    class FunctionNode {
        -Function function
        +getFunction()
    }
    
    ZyGraphNode <|-- CodeNode
    ZyGraphNode <|-- GroupNode
    ZyGraphNode <|-- TextNode
    ZyGraphNode <|-- FunctionNode
```

1. **CodeNode**: Represents a basic block of disassembled code with one or more instructions
2. **GroupNode**: Represents a collapsible group containing other nodes
3. **TextNode**: Displays text comments or annotations
4. **FunctionNode**: Represents an entire function

Sources: GUI Components diagram, `src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphDialogs.java:77-119`

### Project Tree

The Project Tree provides a hierarchical view of all the elements in a BinNavi project, allowing users to navigate through databases, modules, and functions:

```mermaid
graph TD
    subgraph "Project Tree Structure"
        ProjectTreeRoot["Project Tree Root"]
        ModuleContainerNode["Module Container Node"]
        ModuleNode["Module Node"]
        
        ProjectTreeRoot --> ModuleContainerNode
        ModuleContainerNode --> ModuleNode
    end
```

The `CModuleContainerNode` class manages a collection of modules in the project tree, handling their display and interaction:

- Creates module nodes for each module in the database
- Handles sorting of modules (by name or ID)
- Responds to database changes (adding/removing modules)
- Updates the UI when modules are added or removed

Sources: `src/main/java/com/google/security/zynamics/binnavi/Gui/MainWindow/ProjectTree/Nodes/ModuleContainer/CModuleContainerNode.java`

### Graph Windows

Graph Windows display the actual graphs and provide tools for interacting with them. Key components include:

1. **Graph Dialogs**: Dialog boxes for interacting with graph elements
2. **Graph Printer**: Functionality for printing graphs

#### Graph Dialogs

The following dialog types are supported:

| Dialog Type | Purpose | Target Node |
|-------------|---------|-------------|
| View Description Dialog | Edit view name and description | N/A (view-level) |
| Group Node Comment Dialog | Edit group node comments | Group Node |
| Instruction Comment Dialog | Edit instruction comments | Code Node |
| Text Node Comment Dialog | Edit text node content | Text Node |
| Graph Settings Dialog | Configure graph display settings | N/A (graph-level) |

Sources: `src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphDialogs.java`

#### Graph Printing

The `CGraphPrinter` class provides functionality for printing graphs:

- Configurable options for printing (visible area vs. whole graph)
- Poster mode for large graphs (multiple pages)
- Integration with system print dialogs

Sources: `src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphPrinter.java`

## Event Handling

ZyGraph implements a sophisticated event handling system to manage user interactions with the graph:

### Node and Edge Highlighting

The highlighting system visually emphasizes nodes and edges when the user interacts with them:

```mermaid
sequenceDiagram
    participant User
    participant ZyGraph
    participant CNodeHighlighter
    participant CEdgeHighlighter
    
    User->>ZyGraph: Mouse enters node
    ZyGraph->>CNodeHighlighter: highlightNode(node, true)
    ZyGraph->>CEdgeHighlighter: highlightEdgesOfNode(node, true)
    
    User->>ZyGraph: Mouse exits node
    ZyGraph->>CNodeHighlighter: highlightNode(node, false)
    ZyGraph->>CEdgeHighlighter: highlightEdgesOfNode(node, false)
```

The `CDefaultNodeExitAction` class handles what happens when the mouse cursor exits a node:
- Clears tooltips
- Removes highlighting from the node
- Removes highlighting from connected edges
- Notifies listeners about the event

Sources: `src/main/java/com/google/security/zynamics/zylib/yfileswrap/gui/zygraph/editmode/actions/CDefaultNodeExitAction.java`

### Edit Mode

Edit mode controls how the graph responds to user interactions:

- Node selection and multi-selection
- Dragging and repositioning nodes
- Creation and editing of edges
- Context menu actions
- Double-click behavior

The edit mode system uses a state machine pattern to handle different interaction states like node hover, node selection, edge creation, etc.

Sources: GUI Components diagram

## Integration with Other Components

### Database Integration

ZyGraph integrates with the Database System to visualize stored data:

- Module data is loaded from the database and displayed in the Project Tree
- The Project Tree responds to database events like adding or removing modules
- Graph data (nodes, edges, comments) is loaded from the database when a view is opened

Sources: `src/main/java/com/google/security/zynamics/binnavi/Gui/MainWindow/ProjectTree/Nodes/ModuleContainer/CModuleContainerNode.java:89-100`

### Utility Functions

The ZyGraph system uses various utility functions including conversion utilities from the `Convert` class:

- Converting between different number formats (hex, decimal, ASCII)
- Color format conversions for visualization
- Character validation for user input

Sources: `src/main/java/com/google/security/zynamics/zylib/general/Convert.java`

## Usage Examples

### Common Graph Operations

1. **Navigating the Project Tree**:
   - Navigate through databases, modules, and views
   - Double-click on views to open them in the graph window

2. **Working with Graphs**:
   - Zoom in/out and pan around the graph
   - Select and move nodes to rearrange the layout
   - Highlight nodes and edges to trace execution paths

3. **Adding Comments**:
   - Right-click on a node to add or edit comments
   - Use different comment types for different purposes (function comments, instruction comments)

4. **Printing Graphs**:
   - Configure print options (visible area vs. whole graph)
   - Set up poster layout for large graphs
   - Preview and print the graph

Sources: `src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphDialogs.java`, `src/main/java/com/google/security/zynamics/binnavi/yfileswrap/Gui/GraphWindows/Implementations/CGraphPrinter.java`

---


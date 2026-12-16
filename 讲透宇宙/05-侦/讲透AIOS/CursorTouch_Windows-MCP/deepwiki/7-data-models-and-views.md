<!-- source: DeepWiki mcp.deepwiki.com · repo CursorTouch/Windows-MCP · page 7 Data Models and Views · fetched 2026-11-16 -->

# Data Models and Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/windows_mcp/desktop/views.py](src/windows_mcp/desktop/views.py)
- [src/windows_mcp/tree/views.py](src/windows_mcp/tree/views.py)

</details>



This document provides a comprehensive reference for all data structures used throughout Windows-MCP. These models represent the state captured from Windows UI elements, desktop environments, and automation interactions.

For detailed documentation of specific model categories, see:
- Desktop state models including `DesktopState`, `Window`, and related classes: [Desktop State Models](#7.1)
- Tree state models including `TreeState`, `SemanticNode`, and node types: [Tree State Models](#7.2)

For information about how these models are populated and used by services, see [Core Services](#5).

## Model Organization

Windows-MCP uses two primary model namespaces located in separate modules:

| Module | Purpose | Key Classes |
|--------|---------|-------------|
| `src/windows_mcp/desktop/views.py` | Desktop-level state and window management | `DesktopState`, `Window`, `Status`, `Browser`, `Size` |
| `src/windows_mcp/tree/views.py` | UI element tree structures and spatial data | `TreeState`, `SemanticNode`, `TreeElementNode`, `ScrollElementNode`, `BoundingBox`, `Center` |

The desktop views module imports `TreeState` and `BoundingBox` from tree views, establishing a dependency relationship where desktop state contains tree state as a component [src/windows_mcp/desktop/views.py:1]().

**Sources:** [src/windows_mcp/desktop/views.py:1-94](), [src/windows_mcp/tree/views.py:1-208]()

## Model Hierarchy

The following diagram shows the class relationships and composition structure of all data models in the system, including the hierarchical `SemanticNode` structure:

```mermaid
classDiagram
    class DesktopState {
        +dict active_desktop
        +list~dict~ all_desktops
        +Window active_window
        +list~Window~ windows
        +Image screenshot
        +tuple cursor_position
        +Size screenshot_original_size
        +BoundingBox screenshot_region
        +list~int~ screenshot_displays
        +TreeState tree_state
        +active_desktop_to_string() str
        +desktops_to_string() str
        +active_window_to_string() str
        +windows_to_string() str
    }
    
    class Window {
        +str name
        +bool is_browser
        +int depth
        +Status status
        +BoundingBox bounding_box
        +int handle
        +int process_id
        +to_row() list
    }
    
    class TreeState {
        +bool status
        +TreeElementNode root_node
        +ScrollElementNode dom_node
        +list~TreeElementNode~ interactive_nodes
        +list~ScrollElementNode~ scrollable_nodes
        +list~TextElementNode~ dom_informative_nodes
        +SemanticNode semantic_tree_root
        +semantic_tree_to_string() str
        +interactive_elements_to_string() str
        +scrollable_elements_to_string() str
    }

    class SemanticNode {
        +str control_type
        +str element_type
        +str name
        +str window_name
        +Center center
        +BoundingBox bounding_box
        +dict metadata
        +list~SemanticNode~ children
        +add_child(SemanticNode)
    }
    
    class TreeElementNode {
        +BoundingBox bounding_box
        +Center center
        +str name
        +str control_type
        +str window_name
        +dict metadata
    }
    
    class BoundingBox {
        +int left
        +int top
        +int right
        +int bottom
        +int width
        +int height
        +from_bounding_rectangle(Any) BoundingBox
        +get_center() Center
    }
    
    class Center {
        +int x
        +int y
        +to_string() str
    }
    
    DesktopState "1" *-- "0..1" Window : active_window
    DesktopState "1" *-- "0..*" Window : windows
    DesktopState "1" *-- "0..1" TreeState : tree_state
    
    Window "1" *-- "1" BoundingBox : bounding_box
    
    TreeState "1" *-- "0..1" SemanticNode : semantic_tree_root
    TreeState "1" *-- "0..*" TreeElementNode : interactive_nodes
    
    SemanticNode "1" *-- "0..*" SemanticNode : children
    SemanticNode "1" *-- "0..1" BoundingBox : bounding_box
    SemanticNode "1" *-- "0..1" Center : center
    
    TreeElementNode "1" *-- "1" BoundingBox : bounding_box
    TreeElementNode "1" *-- "1" Center : center
    
    BoundingBox ..> Center : creates
```

**Sources:** [src/windows_mcp/desktop/views.py:28-94](), [src/windows_mcp/tree/views.py:85-208]()

## State Capture Data Flow

This diagram shows how data models are created and populated through the service layer, mapping code entities to their roles in the state capture pipeline:

```mermaid
graph TB
    subgraph "MCP Tools Layer"
        SnapshotTool["Snapshot Tool<br/>(__main__.py:snapshot)"]
    end
    
    subgraph "Desktop Service Layer"
        DesktopService["DesktopService<br/>(desktop/service.py)"]
        GetState["get_state()<br/>Creates DesktopState"]
    end
    
    subgraph "Tree Service Layer"
        TreeService["TreeService<br/>(tree/service.py)"]
        TreeGetState["get_state()<br/>Creates TreeState"]
        SemanticBuilder["build_semantic_tree()<br/>Creates SemanticNode hierarchy"]
    end
    
    subgraph "Data Models Output"
        DesktopStateModel["DesktopState<br/>(desktop/views.py:58)"]
        WindowModel["Window objects<br/>(desktop/views.py:28)"]
        TreeStateModel["TreeState<br/>(tree/views.py:156)"]
        SemanticNodeModel["SemanticNode<br/>(tree/views.py:86)"]
        TreeElementModel["TreeElementNode<br/>(tree/views.py:221)"]
        BoundingBoxModel["BoundingBox<br/>(tree/views.py:185)"]
    end
    
    SnapshotTool --> GetState
    GetState --> TreeGetState
    
    TreeGetState --> SemanticBuilder
    SemanticBuilder --> SemanticNodeModel
    
    GetState --> DesktopStateModel
    GetState --> WindowModel
    
    TreeGetState --> TreeStateModel
    TreeGetState --> TreeElementModel
    
    TreeStateModel --> DesktopStateModel
    WindowModel --> BoundingBoxModel
    SemanticNodeModel --> BoundingBoxModel
    TreeElementModel --> BoundingBoxModel
```

**Sources:** [src/windows_mcp/desktop/views.py:58-94](), [src/windows_mcp/tree/views.py:156-183]()

## Spatial Data Models

Both tree and desktop models use spatial coordinate systems to represent UI element positions and dimensions:

### BoundingBox

The `BoundingBox` class [src/windows_mcp/tree/views.py:185-218]() stores rectangular regions using both edge coordinates (left, top, right, bottom) and dimensions (width, height). 

| Method | Format | Example Output |
|--------|--------|----------------|
| `xywh_to_string()` | (left, top, width, height) | `(100,200,150,75)` |
| `xyxy_to_string()` | (left, top, right, bottom) | `(100,200,250,275)` |
| `get_center()` | Returns `Center` object | `Center(x=175, y=237)` |

The `from_bounding_rectangle()` class method [src/windows_mcp/tree/views.py:194-202]() constructs instances from UIAutomation COM API rectangle objects.

### Center

The `Center` class [src/windows_mcp/tree/views.py:237-243]() represents 2D points, typically used for element centers where input operations should be targeted. The `to_string()` method produces compact coordinate pairs like `(175,237)`.

**Sources:** [src/windows_mcp/tree/views.py:185-243]()

## Model Serialization and Views

All models implement methods to produce human-readable representations for AI agent consumption.

### Tabular Format (Desktop Models)
Desktop state models use the `tabulate` library to generate aligned tables for active windows and desktop lists [src/windows_mcp/desktop/views.py:72-93]().

### Semantic Tree View
The `SemanticNode` hierarchy provides a structural representation of the UI [src/windows_mcp/tree/views.py:86-103](). It classifies nodes into types like `desktop`, `window`, `structural`, `interactive`, and `scrollable` [src/windows_mcp/tree/views.py:89-95](). The `semantic_tree_to_string()` method [src/windows_mcp/tree/views.py:166-171]() renders this as an indented tree with metadata like focused status, values, and suggested actions [src/windows_mcp/tree/views.py:109-121]().

### Linear List View
`TreeState` also maintains flat lists of `interactive_nodes` and `scrollable_nodes` [src/windows_mcp/tree/views.py:160-161](). These are serialized into a multi-line string using `_render_tree` [src/windows_mcp/tree/views.py:61-78](), which groups elements by window and provides coordinates and actions.

**Sources:** [src/windows_mcp/tree/views.py:61-182](), [src/windows_mcp/desktop/views.py:72-93]()

## Enumeration Types

### Status Enum
The `Status` enum [src/windows_mcp/desktop/views.py:20-24]() defines window visibility states: `MAXIMIZED`, `MINIMIZED`, `NORMAL`, and `HIDDEN`.

### Browser Enum
The `Browser` enum [src/windows_mcp/desktop/views.py:8-17]() identifies browser applications (`CHROME`, `EDGE`, `FIREFOX`) for specialized DOM extraction. It includes a `has_process()` helper to check if a process name belongs to a known browser [src/windows_mcp/desktop/views.py:13-17]().

**Sources:** [src/windows_mcp/desktop/views.py:8-24]()

## Metadata and Actions

The system uses a metadata dictionary to store control-specific state and mapping logic to suggest appropriate tool interactions:

- **Action Mapping:** The `_ACTION_MAP` [src/windows_mcp/tree/views.py:7-16]() and `_action_for` function [src/windows_mcp/tree/views.py:19-20]() translate UIAutomation control types (e.g., "combo box") into MCP tool actions (e.g., "select").
- **Metadata Strings:** Functions like `_node_meta_str` [src/windows_mcp/tree/views.py:23-43]() and `_scroll_meta_str` [src/windows_mcp/tree/views.py:46-58]() extract and format properties such as `focused`, `value`, `toggle_state`, and `scroll_percent` for the text-based views.

**Sources:** [src/windows_mcp/tree/views.py:7-60]()

## Related Documentation

For implementation details of how these models are created:
- Desktop Service state capture: [Desktop Service](#5.2)
- Tree Service traversal logic: [Tree Service](#5.3)
- UIAutomation wrapper layer: [UI Automation Core](#6.1)

For specific model details:
- Complete desktop model reference: [Desktop State Models](#7.1)
- Complete tree model reference: [Tree State Models](#7.2)

---


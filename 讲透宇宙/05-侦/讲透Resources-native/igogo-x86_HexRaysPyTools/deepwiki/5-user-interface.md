<!-- source: DeepWiki mcp.deepwiki.com · repo igogo-x86/HexRaysPyTools · page 5 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HexRaysPyTools/forms.py](HexRaysPyTools/forms.py)
- [HexRaysPyTools/settings.py](HexRaysPyTools/settings.py)
- [readme.md](readme.md)

</details>



This document covers the user interface components of HexRaysPyTools. It provides detailed information about the main interface elements available in the plugin, including the Structure Builder, Class Viewer, and Structure Graph Viewer. For information about the underlying architecture, see [Architecture](#2).

## Overview

HexRaysPyTools enhances IDA Pro's interface with several specialized UI components that facilitate structure reconstruction, class analysis, and visualization tasks. The plugin integrates with IDA Pro's interface by adding new views, context menu items, and shortcut keys.

```mermaid
graph TD
    subgraph "IDA Pro Interface"
        A["IDA Main Interface"]
        B["Hex-Rays Decompiler Window"]
    end
    
    subgraph "HexRaysPyTools UI Components"
        C["Structure Builder"]
        D["Class Viewer"]
        E["Structure Graph Viewer"]
        F["Context Menu Extensions"]
    end
    
    A --> F
    B --> F
    F --> C
    F --> D
    F --> E
```

Sources: [readme.md:54-106](), [forms.py:21-108](), [forms.py:114-147](), [forms.py:149-245]()

## Main Components

### Structure Builder

The Structure Builder is the primary interface for reconstructing structures from decompiled code. It displays a table of structure members with their offsets, names, and types, allowing users to edit and manipulate the structure being built.

To access the Structure Builder:
- Press Alt+F8
- Or select View → Open Subview → Structure Builder

```mermaid
classDiagram
    class StructureBuilder {
        +OnCreate(form)
        +init_ui()
        +OnClose(form)
        +Show(caption, options)
    }
    
    class QPushButton {
        +clicked.connect(function)
    }
    
    class QTableView {
        +setModel(model)
        +activated.connect(function)
    }
    
    class StructureModel {
        +finalize()
        +disable_rows(indexes)
        +enable_rows(indexes)
        +set_origin(indexes)
        +make_array(indexes)
        +pack_substructure(indexes)
        +unpack_substructure(indexes)
        +remove_items(indexes)
        +resolve_types()
        +clear()
        +recognize_shape(indexes)
        +activated(index)
    }
    
    StructureBuilder -- QTableView : contains
    StructureBuilder -- QPushButton : contains
    QTableView -- StructureModel : displays
    QPushButton -- StructureModel : triggers actions on
```

Sources: [forms.py:21-108](), [readme.md:55-104]()

#### Structure Builder Interface

The Structure Builder interface consists of:

1. **Structure Members Table** - Displays structure fields with:
   - Offset - Position within the structure
   - Name - Field name
   - Type - Field data type
   - Enabled status - Active fields are shown normally, disabled fields are grayed out

2. **Action Buttons**:

| Button | Shortcut | Function |
|--------|----------|----------|
| Finalize | F | Creates the final structure and applies it to scanned variables |
| Disable | D | Disables selected rows (useful for conflict resolution) |
| Enable | E | Enables previously disabled rows |
| Origin | O | Sets the base offset for new fields |
| Array | A | Converts selected fields into an array |
| Pack | P | Creates a substructure from selected fields |
| Unpack | U | Expands a substructure into individual fields |
| Remove | R | Removes selected items from the builder |
| Resolve | - | Automatically resolves type conflicts |
| Recognize Shape | - | Finds structures with similar shapes |
| Clear | - | Removes all items from the builder |

Sources: [forms.py:42-52](), [forms.py:73-92](), [forms.py:93-104](), [readme.md:78-97]()

### Class Viewer

The Class Viewer displays and manages C++ classes reconstructed from the binary. It shows classes with their virtual function tables in a hierarchical tree view.

To access the Class Viewer:
- Select View → Open Subview → Classes

```mermaid
classDiagram
    class ClassViewer {
        +OnCreate(form)
        +init_ui()
        +OnClose(form)
        +Show(caption, options)
        +show_menu(point)
    }
    
    class QTreeView {
        +setModel(model)
        +activated.connect(function)
        +customContextMenuRequested.connect(function)
    }
    
    class QLineEdit {
        +textChanged.connect(function)
    }
    
    class ProxyModel {
        +setSourceModel(model)
        +set_regexp_filter(text)
        +mapToSource(index)
    }
    
    class ClassModel {
        +open_function(index)
        +set_first_argument_type(indexes)
        +rollback()
        +refresh()
        +commit()
    }
    
    ClassViewer -- QTreeView : contains
    ClassViewer -- QLineEdit : contains
    QTreeView -- ProxyModel : displays
    ProxyModel -- ClassModel : filters
    QLineEdit -- ProxyModel : updates filter
```

Sources: [forms.py:149-245](), [readme.md:220-238]()

#### Class Viewer Interface

The Class Viewer interface consists of:

1. **Class Tree** - A hierarchical view showing:
   - Classes with their names and properties
   - Virtual function tables (shown in bold)
   - Virtual functions with signatures

2. **Filter Bar** - Allows filtering classes by name or function presence
   - Normal text filters by class name
   - Text prefixed with "!" filters by function name

3. **Context Menu Options**:

| Option | Function |
|--------|----------|
| Expand All / Collapse All | Expands or collapses the tree view |
| Refresh | Clears and rescans local types |
| Rollback | Undoes changes |
| Commit | Applies changes to the database |
| Set First Argument Type | Sets the type of the first argument for selected functions |

Sources: [forms.py:174-226](), [readme.md:228-237](), [forms.py:156-162](), [forms.py:210-215]()

### Structure Graph Viewer

The Structure Graph Viewer visualizes relationships between structures, showing how they reference each other. 

To access the Structure Graph Viewer:
1. Open Local Types window in IDA
2. Select one or more structures
3. Right-click and select "Show Graph" (or press "G")

```mermaid
classDiagram
    class StructureGraphViewer {
        +OnRefresh()
        +OnGetText(node_id)
        +OnHint(node_id)
        +OnDblClick(node_id)
        +change_selected(ordinals)
    }
    
    class StructureGraph {
        +get_nodes()
        +get_edges()
        +local_types
        +change_selected(ordinals)
    }
    
    StructureGraphViewer -- StructureGraph : uses
```

Sources: [forms.py:114-147](), [readme.md:239-256]()

#### Structure Graph Display

The Structure Graph shows:
- Nodes representing structures, enums, and unions
- Edges showing relationships between structures
- Type information via tooltips when hovering over nodes

Node representation:
- Regular nodes - structures
- Dark green nodes - unions
- Light green nodes - enums

Double-clicking on a node recalculates the graph with that node as the focus.

Sources: [forms.py:130-146](), [readme.md:242-246](), [readme.md:251-254]()

## Context Menu Extensions

HexRaysPyTools adds numerous context menu items to the IDA Pro interface, providing quick access to the plugin's functionality. These menu items appear when right-clicking in the Pseudocode (decompiler) window.

```mermaid
graph TD
    A["Right-click in Pseudocode Window"]
    
    subgraph "Variable Context Menu"
        B1["Scan Variable"]
        B2["Deep Scan Variable"]
        B3["Recognize Shape"]
        B4["Rename"]
        B5["Name Propagation (P)"]
    end
    
    subgraph "Function Context Menu"
        C1["Deep Scan Returned Value"]
        C2["Remove Return"]
    end
    
    subgraph "Structure Field Context Menu"
        D1["Field Xrefs (Ctrl+X)"]
        D2["Select Containing Structure"]
    end
    
    subgraph "Number Context Menu"
        E1["Structures with this size (W)"]
    end
    
    subgraph "If Statement Context Menu"
        F1["Swap then/else branches"]
    end
    
    A --> B1
    A --> B2
    A --> B3
    A --> B4
    A --> B5
    A --> C1
    A --> C2
    A --> D1
    A --> D2
    A --> E1
    A --> F1
```

Sources: [readme.md:7-14](), [readme.md:57-61](), [readme.md:100-110](), [readme.md:112-115](), [readme.md:158-162](), [readme.md:191-192]()

### Context Menu Actions

The context menu provides the following key actions:

| Context | Action | Function | Shortcut |
|---------|--------|----------|----------|
| Variable | Scan Variable | Collects structure information within the current function | - |
| Variable | Deep Scan Variable | Recursively scans through function calls | - |
| Variable | Recognize Shape | Matches the variable to existing structures | - |
| Variable | Name Propagation | Propagates variable names to related variables | P |
| Function | Deep Scan Returned Value | Analyzes places where function result is used | - |
| Structure Field | Field Xrefs | Shows cross-references to structure fields | Ctrl+X |
| Number | Structures with this size | Finds structures matching a specific size | W |
| If Statement | Swap then/else | Swaps branches of if statement | - |

Sources: [readme.md:58-61](), [readme.md:100-101](), [readme.md:112-114](), [readme.md:186-188](), [readme.md:191-192]()

## User Interface Configuration

The plugin's UI behavior can be configured through the settings file located at `IDADIR\cfg\HexRaysPyTools.cfg`. Several settings affect how the UI behaves:

```mermaid
graph LR
    A["HexRaysPyTools.cfg"]
    A --> B["debug_message_level"]
    A --> C["propagate_through_all_names"]
    A --> D["store_xrefs"]
    A --> E["scan_any_type"]
```

Sources: [settings.py:1-60](), [readme.md:28-36]()

### Configuration Options

| Setting | Description | Default |
|---------|-------------|---------|
| debug_message_level | Controls verbosity of debug messages | 10 |
| propagate_through_all_names | When true, name propagation affects all variables, not just default names | False |
| store_xrefs | Enables storing cross-references to structure fields in the database | True |
| scan_any_type | When true, allows scanning of any variable type (not just basic types) | False |

Sources: [settings.py:13-21](), [readme.md:33-36]()

## Workflow Integration

The UI components work together to provide a seamless workflow for structure reconstruction and code analysis. The typical workflows integrate these components:

```mermaid
sequenceDiagram
    participant User
    participant Decompiler as "Decompiler Window"
    participant StructBld as "Structure Builder"
    participant ClassView as "Class Viewer"
    participant Graph as "Structure Graph"
    
    User->>Decompiler: Right-click on variable
    Decompiler->>User: Show context menu
    User->>Decompiler: Select "Scan Variable"
    Decompiler->>StructBld: Send scan results
    User->>StructBld: Edit structure
    User->>StructBld: Click "Finalize"
    StructBld->>Decompiler: Apply structure type
    
    User->>StructBld: Click "Recognize Shape"
    StructBld->>User: Show matching structures
    
    User->>Decompiler: Right-click on vtable
    User->>ClassView: Open Class Viewer
    User->>ClassView: Edit class information
    User->>ClassView: Click "Commit"
    ClassView->>Decompiler: Update class definitions
    
    User->>Graph: Open Structure Graph
    User->>Graph: Navigate related structures
```

Sources: [readme.md:46-53](), [readme.md:220-237](), [readme.md:239-256]()

---


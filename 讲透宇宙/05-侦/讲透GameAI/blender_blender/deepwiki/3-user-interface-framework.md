<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 3 User Interface Framework · fetched 2026-11-12 -->

# User Interface Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/editors/include/UI_interface_c.hh
- source/blender/editors/include/UI_interface_layout.hh
- source/blender/editors/interface/CMakeLists.txt
- source/blender/editors/interface/buttons/interface_textbox.cc
- source/blender/editors/interface/buttons/interface_textbox.hh
- source/blender/editors/interface/interface.cc
- source/blender/editors/interface/interface_handlers.cc
- source/blender/editors/interface/interface_intern.hh
- source/blender/editors/interface/interface_layout.cc
- source/blender/editors/interface/interface_ops.cc
- source/blender/editors/interface/interface_panel.cc
- source/blender/editors/interface/interface_query.cc
- source/blender/editors/interface/interface_widgets.cc
- source/blender/editors/interface/regions/interface_region_color_picker.cc
- source/blender/editors/interface/regions/interface_region_menu_pie.cc
- source/blender/editors/interface/regions/interface_region_menu_popup.cc
- source/blender/editors/interface/regions/interface_region_popover.cc
- source/blender/editors/interface/regions/interface_region_popup.cc
- source/blender/editors/interface/templates/interface_template_color_picker.cc
- source/blender/editors/interface/templates/interface_template_filepath.cc
- source/blender/makesrna/intern/rna_ui_api.cc

</details>



## Purpose and Scope

This document describes Blender's core User Interface (UI) Framework, the foundation for all interactive UI elements in the application. The framework encompasses the Layout/Block/Button creation system, event handling and state management, screen/window/area organization, and user preferences storage.

For detailed coverage of specific subsystems, see:
- [Layout and Event Handling](#3.1) — Detail the UI widget system (Button, Layout, Block, Panel), tooltips, tree/grid views, event handling pipeline, and how user interactions are processed.
- [GHOST and Window Management](#3.2) — Explain the GHOST abstraction layer for OS-specific windowing, input handling, drag & drop, and the Window Manager's event/operator system.
- [Screen and Area Management](#3.3) — Document the screen layout system (bScreen, ScrArea, ARegion), dynamic splitting/joining, workspaces, and the Outliner/File Browser editors.
- [User Preferences and Themes](#3.4) — Cover the user preferences system (UserDef), theme management, RNA exposure, color/curve widgets, and versioning of settings.

This page provides the architectural overview connecting these subsystems.

---

## Architecture Overview

The UI Framework consists of several interconnected layers that manage the full lifecycle of user interface elements, from Python-defined layouts to GPU-accelerated widget rendering.

### System Architecture

```mermaid
graph TD
    subgraph "Python Layer"
        SpaceScripts["space_userpref.py<br/>USERPREF_PT_navigation_bar"]
        LayoutAPI["UI_interface_layout.hh<br/>layout.prop()"]
    end
    
    subgraph "C++ Interface Core"
        Block["ui::Block<br/>UI_interface_c.hh<br/>Button container"]
        Button["ui::Button<br/>interface_intern.hh<br/>Individual UI element"]
        Layout["ui::Layout<br/>interface_layout.cc<br/>LayoutRow/LayoutColumn"]
        HandleButtonData["HandleButtonData<br/>interface_handlers.cc<br/>Interaction state"]
        WidgetStyle["ui::WidgetStyle<br/>interface_widgets.cc<br/>Visual style"]
    end
    
    subgraph "Screen Management"
        bScreen["bScreen<br/>DNA_screen_types.h"]
        ScrArea["ScrArea<br/>DNA_screen_types.h<br/>Editor Area"]
        ARegion["ARegion<br/>DNA_screen_types.h<br/>UI Region"]
    end
    
    subgraph "Event System"
        GHOST_ISystem["GHOST_ISystem<br/>GHOST_ISystem.hh<br/>OS Abstraction"]
        wmEvent["wmEvent<br/>WM_types.hh<br/>Input Event"]
        WM_api["WM_api.hh<br/>Window Manager API"]
        RegionHandler["handle_region_semi_modal_buttons<br/>interface_handlers.cc"]
    end
    
    subgraph "Data & Preferences"
        UserDef["UserDef<br/>DNA_userdef_types.h<br/>User Preferences"]
        RNA["PointerRNA/PropertyRNA<br/>RNA_access.hh<br/>Data API"]
    end
    
    SpaceScripts -->|defines| LayoutAPI
    LayoutAPI -->|instantiates| Layout
    Layout -->|populates| Block
    Block -->|contains| Button
    Button -->|styled by| WidgetStyle
    
    Button -->|binds to| RNA
    RNA -->|accesses| UserDef
    
    GHOST_ISystem -->|generates| wmEvent
    wmEvent -->|dispatched by| WM_api
    WM_api -->|dispatches to| RegionHandler
    RegionHandler -->|updates| HandleButtonData
    
    bScreen -->|contains| ScrArea
    ScrArea -->|contains| ARegion
    ARegion -->|owns| Block
```

**Figure: UI Framework Architecture** - Core data structures and their relationships. Layouts populate Blocks with Buttons, which bind to RNA data. Events are dispatched through the Window Manager to UI handlers.
Sources: [source/blender/editors/interface/interface_layout.cc:84-124](), [source/blender/editors/interface/interface_intern.hh:195-250](), [source/blender/editors/interface/interface_handlers.cc:163-181](), [source/blender/editors/include/UI_interface_c.hh:84-93](), [source/blender/makesdna/DNA_screen_types.h](), [source/blender/makesdna/DNA_userdef_types.h](), [source/blender/windowmanager/WM_api.hh](), [source/blender/windowmanager/WM_types.hh](), [source/blender/GHOST/GHOST_ISystem.hh](), [source/blender/editors/interface/interface_widgets.cc:75-126]()

---

## Button System

The button system is the fundamental building block of Blender's UI. Every interactive element (buttons, sliders, text fields, etc.) is represented as a `Button` structure contained within a `Block`.

### Core Data Structures

*   **ui::Button**: Represents an individual UI element. It holds information about its type, visual appearance, and associated data or actions.
    *   `type`: An enum `ButtonType` defining the button's visual and functional style (e.g., `BUT_TOGGLE`, `BUT_NUM`, `BUT_MENU`). [source/blender/editors/interface/interface_intern.hh:204]()
    *   `flag`: A bitmask `int64_t` containing various states like `UI_SELECT` (pressed), `UI_HOVER` (mouse over), `UI_HIDDEN`. [source/blender/editors/interface/interface_intern.hh:199](), [source/blender/editors/interface/interface_intern.hh:82-108]()
    *   `rect`: An `rctf` defining the button's bounding box in block-relative coordinates. [source/blender/editors/interface/interface_intern.hh:235]()
    *   `str`: A `std::string` for the button's display text. [source/blender/editors/interface/interface_intern.hh:229]()
    *   `poin`: A `char *` pointer, often to an RNA property, which the button manipulates. [source/blender/editors/interface/interface_intern.hh:237]()
    *   `apply_func`, `func`: Function pointers for custom button behavior. [source/blender/editors/interface/interface_intern.hh:243-250]()

*   **ui::Block**: A container for a group of related `Button`s. It manages the overall behavior and rendering of its contained UI elements.
    *   `flag`: A bitmask `int` with flags like `BLOCK_LOOP` (for modal popups), `BLOCK_KEEP_OPEN`, `BLOCK_MOVEMOUSE_QUIT`. [source/blender/editors/include/UI_interface_c.hh:157-219]()
    *   `buttons`: A `ListBase` of `Button`s. [source/blender/editors/interface/interface_intern.hh:239]()
    *   `winmat`: A 4x4 matrix for coordinate transformations within the block. [source/blender/editors/interface/interface.cc:130]()

*   **ui::Layout**: An abstract base class for organizing UI elements. Concrete implementations like `LayoutRow` and `LayoutColumn` define how child items are arranged.
    *   `type_`: An `ItemType` enum indicating the layout strategy (e.g., `LayoutRow`, `LayoutColumn`, `LayoutOverlap`). [source/blender/editors/interface/interface_layout.cc:104-129]()
    *   `root_`: A pointer to the `LayoutRoot` which holds global layout context. [source/blender/editors/interface/interface_layout.cc:200]()
    *   `items_`: A `Vector<Item *>` of `Item`s (which can be `Button`s or other `Layout`s). [source/blender/editors/interface/interface_layout.cc:130]()

**Sources:** [source/blender/editors/interface/interface_intern.hh:195-250](), [source/blender/editors/interface/interface_layout.cc:84-255](), [source/blender/editors/include/UI_interface_c.hh:93-219](), [source/blender/editors/interface/interface.cc:130]()

### Button Creation Flow

```mermaid
sequenceDiagram
    participant RNA_API as rna_ui_api.cc<br/>rna_uiItemR
    participant Layout as ui::Layout<br/>interface_layout.cc
    participant RNA as RNA_struct_find_property<br/>RNA_access.hh
    participant Block as ui::Block<br/>interface.cc
    participant Button as ui::Button<br/>interface_intern.hh
    
    RNA_API->>Layout: `layout.prop(ptr, propname)` [source/blender/makesrna/intern/rna_ui_api.cc:174-192]()
    Layout->>RNA: Query `PropertyRNA` metadata for `propname` [source/blender/makesrna/intern/rna_ui_api.cc:195]()
    RNA-->>Layout: Returns `PropertyRNA` (type, subtype, min/max, etc.)
    Layout->>Layout: Determines appropriate `ButtonType`
    Layout->>Block: `layout_add_but(layout, but)` [source/blender/editors/interface/interface_layout.cc:179]()
    Block->>Button: Allocates and initializes `ui::Button`
    Button-->>Block: New `ui::Button` instance
    Block-->>Layout: `ui::Button` added to layout's item list
```

**Figure: Button Creation Sequence** - RNA-based creation triggers C++ logic that queries property metadata to instantiate specific button types.
Sources: [source/blender/editors/interface/interface_layout.cc:177-185](), [source/blender/editors/interface/interface.cc:84-93](), [source/blender/makesrna/intern/rna_ui_api.cc](), [source/blender/makesrna/RNA_access.hh]()

---

## Event Handling and Interaction

Button interaction is managed through a semi-modal state machine that handles the lifecycle from mouse hover to value commitment. The `wmEvent` structure carries input data, which is processed by the Window Manager and dispatched to UI handlers.

### Interaction Logic
- **Event Dispatch**: The `wm_event_system.cc` module receives raw events from GHOST and dispatches them. [source/blender/windowmanager/intern/wm_event_system.cc:185-198]()
- **Hovering**: The `UI_HOVER` flag in `ButtonFlagInternal` indicates when a button is under the mouse cursor, triggering visual feedback. [source/blender/editors/interface/interface_intern.hh:93]()
- **Activation**: User interactions (e.g., mouse clicks) are processed by functions like `handle_region_semi_modal_buttons`, which determines the target button and initiates its action. [source/blender/editors/interface/interface_handlers.cc:194]()
- **Editing**: For numerical inputs, features like `USE_DRAG_MULTINUM` allow dragging multiple number buttons simultaneously. Text input fields use `TextEdit` structures for managing cursor position and selection. [source/blender/editors/interface/interface_handlers.cc:106](), [source/blender/editors/interface/interface_handlers.cc:164]()
- **Exit Logic**: The `do_but_EXIT` function is responsible for finalizing button actions, committing values, and cleaning up interaction states. [source/blender/editors/interface/interface_handlers.cc:166]()
- **Modal Behavior**: `Block` flags like `BLOCK_LOOP` and `BLOCK_MOVEMOUSE_QUIT` control the modal behavior of popups and menus, including keyboard navigation and dismissal rules. [source/blender/editors/include/UI_interface_c.hh:157-219]()

**Sources:** [source/blender/editors/interface/interface_handlers.cc:87-217](), [source/blender/editors/interface/interface_intern.hh:82-108](), [source/blender/windowmanager/intern/wm_event_system.cc:185-198](), [source/blender/editors/include/UI_interface_c.hh:157-219]()

---

## Layout Engine

The layout engine automatically positions and sizes UI elements based on hierarchical rules. Layout happens in two phases: estimation (calculate sizes) and resolution (assign positions).

### Layout Types

| Class | ItemType | Description |
|-------|----------|-------------|
| `LayoutRow` | `ItemType::LayoutRow` | Arranges items horizontally. [source/blender/editors/interface/interface_layout.cc:207]() |
| `LayoutColumn` | `ItemType::LayoutColumn` | Stacks items vertically. [source/blender/editors/interface/interface_layout.cc:215]() |
| `LayoutGridFlow` | `ItemType::LayoutGridFlow` | Arranges items in a grid, flowing to new rows/columns as needed. [source/blender/editors/interface/interface_layout.cc:113]() |
| `LayoutOverlap` | `ItemType::LayoutOverlap` | Allows items to be layered on top of each other. [source/blender/editors/interface/interface_layout.cc:228]() |
| `LayoutRadial` | `ItemType::LayoutRadial` | Used for pie menus, arranging items radially. [source/blender/editors/interface/interface_layout.cc:236]()
| `LayoutAbsolute` | `ItemType::LayoutAbsolute` | Positions items using absolute coordinates. [source/blender/editors/interface/interface_layout.cc:112]()

### Resolution Process
1.  **Estimation**: The `estimate_impl()` method for each `Layout` type calculates the minimum required width and height based on its child items. This phase determines the ideal size without committing to final positions. [source/blender/editors/interface/interface_layout.cc:211]()
2.  **Resolution**: The `resolve_impl()` method then takes the estimated sizes and the available space to calculate the final `x`, `y`, `w`, `h` coordinates for all child `Button`s and nested `Layout`s. These coordinates are applied to the `rect` member of each `Button`. [source/blender/editors/interface/interface_layout.cc:212]()

**Sources:** [source/blender/editors/interface/interface_layout.cc:99-255]()

---

## User Preferences and Themes

User settings and visual styles are centralized in the `UserDef` structure and theme definitions, providing a customizable experience.

*   **UserDef**: This is the root structure (`DNA_userdef_types.h`) that holds all user preferences, including interface scaling (`U.widget_unit`), input settings, and a list of available themes. [source/blender/makesdna/DNA_userdef_types.h:31]()
*   **Themes**: Visual themes are managed through `bTheme` structures. Blender includes a versioning system (`versioning_userdef.cc`) to ensure that themes remain compatible and are updated correctly across different Blender versions, handling changes like new color definitions for specific UI elements (e.g., sequencer or node editor). [source/blender/blenloader/intern/versioning_userdef.cc:71-212]()
*   **Preferences UI**: The user preferences interface itself is largely defined in Python scripts (e.g., `bl_ui/space_userpref.py`). These scripts organize settings into logical sections like "Interface", "Viewport", and "System", using the UI layout system to present the `UserDef` properties. [source/blender/scripts/startup/bl_ui/space_userpref.py:23-90]()
*   **RNA Exposure**: All user preferences stored in `UserDef` are exposed to the UI and Python API through Blender's RNA (Runtime New API) system. The `rna_userdef.cc` file defines the RNA properties and structures that allow the UI to read and modify these settings. [source/blender/makesrna/intern/rna_userdef.cc:10]()

**Sources:** [source/blender/makesdna/DNA_userdef_types.h:31](), [source/blender/blenloader/intern/versioning_userdef.cc:71-212](), [source/blender/makesrna/intern/rna_userdef.cc:44-79]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo GNOME/gimp · extra page Tree View Widgets · fetched 2026-11-12 -->

# Tree View Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/actions/actions-types.h
- app/actions/items-actions.c
- app/actions/palettes-commands.c
- app/actions/quick-mask-commands.c
- app/core/gimpdrawable-filters.c
- app/core/gimpdrawable-filters.h
- app/dialogs/channel-options-dialog.c
- app/dialogs/channel-options-dialog.h
- app/dialogs/item-options-dialog.c
- app/dialogs/item-options-dialog.h
- app/dialogs/layer-options-dialog.h
- app/dialogs/path-export-dialog.c
- app/dialogs/path-import-dialog.c
- app/dialogs/path-options-dialog.c
- app/widgets/gimpchanneltreeview.c
- app/widgets/gimpcontainerbox.c
- app/widgets/gimpcontainertreeview-private.h
- app/widgets/gimpcontainertreeview.c
- app/widgets/gimpcontainertreeview.h
- app/widgets/gimpdrawabletreeview-filters.c
- app/widgets/gimpdrawabletreeview.c
- app/widgets/gimpdrawabletreeview.h
- app/widgets/gimpitemtreeview.c
- app/widgets/gimpitemtreeview.h
- app/widgets/gimplayertreeview.c
- app/widgets/gimppathtreeview.c
- libgimpwidgets/gimpcairo-utils.h
- libgimpwidgets/gimpfilechooser.c
- libgimpwidgets/gimpfilechooser.h
- libgimpwidgets/gimppropwidgets.c
- libgimpwidgets/gimppropwidgets.h
- libgimpwidgets/gimpwidgets.def
- libgimpwidgets/gimpwidgets.h
- libgimpwidgets/gimpwidgetstypes.h
- libgimpwidgets/gimpwidgetsutils.c
- libgimpwidgets/gimpwidgetsutils.h

</details>



This page documents the GIMP tree view widget system, which provides hierarchical list views for layers, channels, and paths in the GIMP interface. These specialized tree views are central components in GIMP's dockable panel system, allowing users to visualize, select, and manipulate image components through a consistent interface.

For information about containers in general, see [Core Architecture](#2) and for detailed information about the Item system, see [Image System](#2.1).

## Architecture Overview

The tree view widget system in GIMP follows a layered architecture with interfaces, base implementations, and specialized views. It heavily utilizes the `GimpContainerView` interface to abstract data source management.

### Class Hierarchy and Interfaces

```mermaid
classDiagram
    class GimpContainerView {
        <<interface>>
        +set_container(container)
        +set_context(context)
        +insert_item(viewable, index)
        +remove_item(viewable)
    }
    
    class GimpContainerTreeView {
        -GtkTreeView view
        -GimpContainerTreeStore model
        +drop_possible()
        +drop_viewables()
    }
    
    class GimpItemTreeView {
        -GimpImage image
        -GtkWidget options_box
        -GtkCellRenderer eye_cell
        -GtkCellRenderer lock_cell
        +set_image(image)
        +get_lock_box()
    }
    
    class GimpDrawableTreeView {
        -GtkCellRenderer filters_cell
        +filters_changed()
    }
    
    class GimpLayerTreeView {
        -GtkWidget layer_mode_box
        -GtkAdjustment opacity_adjustment
        -GtkCellRenderer mask_cell
    }
    
    class GimpChannelTreeView {
        -GtkWidget color_tag_combo
    }

    class GimpPathTreeView {
        -GtkWidget to_selection_button
    }
    
    GimpContainerView <|.. GimpContainerTreeView : implements
    GimpContainerTreeView <|-- GimpItemTreeView : extends
    GimpItemTreeView <|-- GimpDrawableTreeView : extends
    GimpDrawableTreeView <|-- GimpLayerTreeView : extends
    GimpItemTreeView <|-- GimpChannelTreeView : extends
    GimpItemTreeView <|-- GimpPathTreeView : extends
```

Sources:
- [app/widgets/gimpcontainerview.h:39-92]()
- [app/widgets/gimpcontainertreeview.h:38-55]()
- [app/widgets/gimpitemtreeview.h:42-65]()
- [app/widgets/gimpdrawabletreeview.h:38-54]()
- [app/widgets/gimplayertreeview.h:38-54]()
- [app/widgets/gimppathtreeview.c:69-72]()

## GimpItemTreeView: The Core Item Manager

`GimpItemTreeView` is the primary base class for managing `GimpItem` objects (Layers, Channels, and Paths). It handles the synchronization between the `GimpImage` state and the UI.

### Key Data Flow: Image Flush
When an image changes (e.g., visibility toggled), the tree view must synchronize. This is handled via `gimp_item_tree_view_image_flush`.

```mermaid
sequenceDiagram
    participant Core as GimpImage
    participant View as GimpItemTreeView
    participant Model as GimpContainerTreeStore

    Core->>View: "flush" signal
    View->>View: gimp_item_tree_view_image_flush()
    View->>View: gimp_item_tree_view_image_flush_idle()
    View->>Model: update cell renderers (eye, lock, color tags)
```

Sources:
- [app/widgets/gimpitemtreeview.c:153-158]()
- [app/widgets/gimpitemtreeview.c:1158-1188]()
- [app/widgets/gimpitemtreeview.c:1200-1234]()

### Model Columns
`GimpItemTreeView` defines several internal columns within the `GtkTreeModel` to track item state independently of the thumbnail.

| Variable Name | Role | File Reference |
| :--- | :--- | :--- |
| `model_column_visible` | Boolean for item visibility (eye icon) | [app/widgets/gimpitemtreeview.c:95]() |
| `model_column_locked` | Boolean for item lock status | [app/widgets/gimpitemtreeview.c:97]() |
| `model_column_color_tag` | Color tag associated with the item | [app/widgets/gimpitemtreeview.c:99]() |

## Specialized Implementations

### GimpLayerTreeView
Specializes in managing `GimpLayer` objects. It introduces specific UI elements for layer compositing.

- **Layer Mode & Opacity**: Managed via `layer_mode_box` and `opacity_adjustment` [app/widgets/gimplayertreeview.c:79-80]().
- **Layer Masks**: Uses `model_column_mask` to display a secondary thumbnail for masks [app/widgets/gimplayertreeview.c:84]().
- **Floating Selections**: Automatically handles the "Anchor" button state based on whether the active layer is a floating selection [app/widgets/gimplayertreeview.c:81]().

### GimpDrawableTreeView & Filter Management
`GimpDrawableTreeView` serves as the base for items that can have non-destructive filters (Layers and Channels).

- **Filter Stack**: It manages the connection to `gimp_drawable_get_filters()` [app/core/gimpdrawable-filters.c:66-71]().
- **Filter Editor Popover**: A specialized UI for managing the GEGL filter stack on a drawable, triggered by clicking the filter column [app/widgets/gimpdrawabletreeview-filters.c:122-180]().

```mermaid
graph LR
    subgraph "Filter Interaction"
        Cell[GtkCellRendererToggle] -- "clicked" --> Callback[gimp_drawable_tree_view_filters_cell_clicked]
        Callback --> Editor[_gimp_drawable_tree_view_filter_editor_show]
        Editor --> Popover[GtkPopover]
    end
    
    subgraph "Core Update"
        Popover -- "Raise/Lower" --> CoreFunc[gimp_drawable_raise_filter]
        CoreFunc -- "Undo Push" --> Undo[gimp_image_undo_push_filter_reorder]
    end
```

Sources:
- [app/widgets/gimpdrawabletreeview.c:115-119]()
- [app/widgets/gimpdrawabletreeview-filters.c:122-134]()
- [app/core/gimpdrawable-filters.c:199-231]()

### GimpPathTreeView
Handles `GimpPath` (vectors). It differs from drawables as it lacks opacity/modes but includes specialized selection logic.

- **Selection Buttons**: Adds `to_selection_button` and `to_path_button` to the editor footer [app/widgets/gimppathtreeview.c:151-172]().
- **SVG Drag and Drop**: Implements `gimp_path_tree_view_drop_svg` to allow importing paths from external SVG data [app/widgets/gimppathtreeview.c:58-62]().

## UI Infrastructure: GimpPropWidgets

The tree view options areas (like layer opacity or lock toggles) use the `GimpPropWidgets` system to bind UI widgets directly to `GObject` properties.

- **Property Binding**: Functions like `gimp_prop_check_button_new` create a widget and use `g_object_bind_property` to keep the UI and core object in sync bidirectionally [libgimpwidgets/gimppropwidgets.c:103-171]().
- **Tooltips**: Automatically fetches tooltips from the property's "blurb" [libgimpwidgets/gimppropwidgets.c:160-162]().

Sources:
- [libgimpwidgets/gimppropwidgets.c:103-171]()
- [libgimpwidgets/gimppropwidgets.h:34-36]()

## Summary of Button Actions

The `GimpItemTreeViewClass` defines a set of action names that are mapped to the buttons in the dockable footer.

| Action Type | Path Tree View Action | Layer Tree View Action |
| :--- | :--- | :--- |
| **New** | `paths-new` | `layers-new` |
| **Raise** | `paths-raise` | `layers-raise` |
| **Lower** | `paths-lower` | `layers-lower` |
| **Duplicate** | `paths-duplicate` | `layers-duplicate` |
| **Delete** | `paths-delete` | `layers-delete` |

Sources:
- [app/widgets/gimppathtreeview.c:97-104]()
- [app/widgets/gimplayertreeview.c:215-225]()
- [app/widgets/gimpitemtreeview.c:89-93]()

---


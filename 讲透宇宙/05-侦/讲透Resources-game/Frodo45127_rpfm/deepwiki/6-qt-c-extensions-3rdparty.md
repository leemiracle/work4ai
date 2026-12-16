<!-- source: DeepWiki mcp.deepwiki.com · repo Frodo45127/rpfm · page 6 Qt C++ Extensions (3rdparty) · fetched 2026-11-16 -->

# Qt C++ Extensions (3rdparty)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/src/qt_rpfm_extensions/include/command_palette.h](3rdparty/src/qt_rpfm_extensions/include/command_palette.h)
- [3rdparty/src/qt_rpfm_extensions/include/extended_q_styled_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/extended_q_styled_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/kcolor_combo.h](3rdparty/src/qt_rpfm_extensions/include/kcolor_combo.h)
- [3rdparty/src/qt_rpfm_extensions/include/kline_edit_custom.h](3rdparty/src/qt_rpfm_extensions/include/kline_edit_custom.h)
- [3rdparty/src/qt_rpfm_extensions/include/kmessage_widget.h](3rdparty/src/qt_rpfm_extensions/include/kmessage_widget.h)
- [3rdparty/src/qt_rpfm_extensions/include/kshortcuts_dialog.h](3rdparty/src/qt_rpfm_extensions/include/kshortcuts_dialog.h)
- [3rdparty/src/qt_rpfm_extensions/include/q_main_window_custom.h](3rdparty/src/qt_rpfm_extensions/include/q_main_window_custom.h)
- [3rdparty/src/qt_rpfm_extensions/include/qt_long_long_spinbox.h](3rdparty/src/qt_rpfm_extensions/include/qt_long_long_spinbox.h)
- [3rdparty/src/qt_rpfm_extensions/include/qt_subclasses_global.h](3rdparty/src/qt_rpfm_extensions/include/qt_subclasses_global.h)
- [3rdparty/src/qt_rpfm_extensions/include/tableview_filter.h](3rdparty/src/qt_rpfm_extensions/include/tableview_filter.h)
- [3rdparty/src/qt_rpfm_extensions/include/tableview_frozen.h](3rdparty/src/qt_rpfm_extensions/include/tableview_frozen.h)
- [3rdparty/src/qt_rpfm_extensions/include/text_editor.h](3rdparty/src/qt_rpfm_extensions/include/text_editor.h)
- [3rdparty/src/qt_rpfm_extensions/include/treeview_filter.h](3rdparty/src/qt_rpfm_extensions/include/treeview_filter.h)
- [3rdparty/src/qt_rpfm_extensions/qt_rpfm_extensions.pro](3rdparty/src/qt_rpfm_extensions/qt_rpfm_extensions.pro)
- [3rdparty/src/qt_rpfm_extensions/src/colour_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/colour_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/command_palette.cpp](3rdparty/src/qt_rpfm_extensions/src/command_palette.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/doublespinbox_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/doublespinbox_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/kshortcuts_dialog.cpp](3rdparty/src/qt_rpfm_extensions/src/kshortcuts_dialog.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/q_main_window_custom.cpp](3rdparty/src/qt_rpfm_extensions/src/q_main_window_custom.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/qstring_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/qstring_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/qt_long_long_spinbox.cpp](3rdparty/src/qt_rpfm_extensions/src/qt_long_long_spinbox.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/spinbox_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/spinbox_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp](3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp](3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tips_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/tips_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tree_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/tree_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/unit_variant_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/unit_variant_item_delegate.cpp)
- [rpfm_ui/build.rs](rpfm_ui/build.rs)
- [rpfm_ui/src/command_palette_ui/mod.rs](rpfm_ui/src/command_palette_ui/mod.rs)
- [rpfm_ui/src/packedfile_views/notes/mod.rs](rpfm_ui/src/packedfile_views/notes/mod.rs)
- [rpfm_ui/src/packedfile_views/unit_variant/mod.rs](rpfm_ui/src/packedfile_views/unit_variant/mod.rs)
- [rpfm_ui/src/views/table/filter/connections.rs](rpfm_ui/src/views/table/filter/connections.rs)
- [rpfm_ui/src/views/table/filter/mod.rs](rpfm_ui/src/views/table/filter/mod.rs)
- [rpfm_ui/src/views/table/filter/slots.rs](rpfm_ui/src/views/table/filter/slots.rs)
- [rpfm_ui/src/views/table/search/mod.rs](rpfm_ui/src/views/table/search/mod.rs)
- [rpfm_ui/ui_templates/table_filter_groupbox.ui](rpfm_ui/ui_templates/table_filter_groupbox.ui)

</details>



The `qt_rpfm_extensions` library is a custom C++ static library that extends the Qt framework to provide specialized UI components and behaviors required by RPFM. Because RPFM is written in Rust, this library serves as a bridge, implementing complex GUI logic—such as frozen table columns and multi-column filtering—that is more performant or idiomatic to implement directly in C++ using Qt's private APIs or complex inheritance.

### Library Architecture and Build System

The library is located in `3rdparty/src/qt_rpfm_extensions` and is managed by a Qt Project file (`.pro`) [3rdparty/src/qt_rpfm_extensions/qt_rpfm_extensions.pro:1-142](). It integrates several **KDE Frameworks (KF6)** components to provide advanced functionality like syntax highlighting and icon management [3rdparty/src/qt_rpfm_extensions/qt_rpfm_extensions.pro:11-13]().

The build process is integrated into the `rpfm_ui` crate via its `build.rs` script. Depending on the operating system, it invokes `nmake` (Windows) or `make` (Linux/macOS) to compile the C++ source into a static library which is then linked into the final Rust binary [rpfm_ui/build.rs:98-120]().

### C++ to Rust FFI Bridge

To allow Rust code to interact with these C++ classes, the library exposes a set of `extern "C"` functions. These functions handle instantiation and provide access to methods that are not easily accessible through standard automated bindings.

**FFI Communication Flow**

```mermaid
graph LR
    subgraph "Rust Space (rpfm_ui)"
        A["ffi/mod.rs"] -- "calls" --> B["extern C functions"]
    end

    subgraph "C++ Space (qt_rpfm_extensions)"
        B -- "instantiates" --> C["QTableViewFrozen"]
        B -- "triggers" --> D["QTableViewSortFilterProxyModel"]
        B -- "wraps" --> E["KActionCollection"]
    end

    C -- "Inherits" --> F["QTableView"]
    D -- "Inherits" --> G["QSortFilterProxyModel"]
```

**Sources:** [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:18-38](), [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:9-40](), [rpfm_ui/src/ffi/mod.rs:1-100]()

---

### Key Components

#### 1. Custom Item Delegates
RPFM utilizes a suite of `QStyledItemDelegate` subclasses to handle the rendering and editing of specific data types within tables (e.g., DB and Loc files). These include specialized editors for foreign keys (comboboxes), numeric ranges (spinboxes), and color pickers.

*   **Extended Delegate:** A base class that adds support for "cell markers" (e.g., modified, added, or error indicators) [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp:1-50]().
*   **Specialized Delegates:** Includes `ComboboxItemDelegate`, `SpinBoxItemDelegate`, `DoubleSpinBoxItemDelegate`, and `TreeItemDelegate`.

For details, see [Custom Item Delegates](#6.1).

#### 2. Table View Extensions
The `QTableViewFrozen` class implements the "Frozen Columns" feature, allowing users to keep specific columns (like keys) visible while scrolling horizontally through large tables [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:45-180](). It achieves this by overlaying a secondary `QTableView` that shares the same data model but only renders the frozen columns.

For details, see [Table View Extensions and FFI Bridge](#6.2).

#### 3. Advanced Table Filtering
The `QTableViewSortFilterProxyModel` extends Qt's standard filtering to support RPFM's multi-column filter UI. It allows for complex logic such as:
*   Regex and Case Sensitivity per column [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:110-112]().
*   "NOT" filters and blank cell matching [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:111-113]().
*   Filtering by row state (e.g., showing only edited cells) [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:49-71]().

For details, see [Table View Extensions and FFI Bridge](#6.2).

#### 4. KDE Integration and Command Palette
The library wraps several KDE Frameworks widgets to enhance the UI:
*   **KBusyIndicatorWidget:** Displayed during long-running operations in the `QMainWindowCustom` [3rdparty/src/qt_rpfm_extensions/src/q_main_window_custom.cpp:26-64]().
*   **KActionCollection:** Used to manage shortcuts and integrate with the `KShortcutsDialog` for user-configurable keybindings [3rdparty/src/qt_rpfm_extensions/src/kshortcuts_dialog.cpp:13-75]().
*   **Command Palette:** A VSCode-style searchable command overlay implemented in `CommandPalette` [3rdparty/src/qt_rpfm_extensions/src/command_palette.cpp:1-100]().

**Entity Association Diagram**

| Code Entity (C++) | Role | Linked Rust Entity |
| :--- | :--- | :--- |
| `QMainWindowCustom` | Main window with drag-drop & busy indicator | `crate::app_ui::AppUI` |
| `QTableViewFrozen` | Table with sticky columns | `crate::views::table::TableView` |
| `QTableViewSortFilterProxyModel` | Complex multi-row/column filter | `crate::views::table::filter::FilterView` |
| `KActionCollection` | Shortcut management | `crate::ffi::shortcut_collection_init` |
| `ExtendedQStyledItemDelegate` | Base for cell markers/styling | `crate::views::table::utils::setup_item_delegates` |

**Sources:** [3rdparty/src/qt_rpfm_extensions/include/q_main_window_custom.h:1-40](), [3rdparty/src/qt_rpfm_extensions/src/kshortcuts_dialog.cpp:5-28](), [rpfm_ui/src/views/table/mod.rs:1-200]()

---

### Build and Initialization
The library must be initialized before the `QApplication` starts, particularly for icon theme management. The `init_icon_theme` function ensures that **Breeze Icons** are correctly loaded and recolored for dark themes [3rdparty/src/qt_rpfm_extensions/src/q_main_window_custom.cpp:14-16]().

**Sources:** [3rdparty/src/qt_rpfm_extensions/src/q_main_window_custom.cpp:14-39](), [rpfm_ui/build.rs:98-119]()

---


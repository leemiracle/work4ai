<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/lighthouse · page 2 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/lighthouse/ui/coverage_overview.py](plugins/lighthouse/ui/coverage_overview.py)
- [plugins/lighthouse/util/qt/util.py](plugins/lighthouse/util/qt/util.py)
- [plugins/lighthouse/util/qt/waitbox.py](plugins/lighthouse/util/qt/waitbox.py)

</details>



This document provides a comprehensive overview of the user interface components in Lighthouse, a code coverage exploration plugin. It explains the architecture of the UI system, key components, their relationships, and how they work together to visualize and manage coverage data. For details about specific UI components like the Coverage Overview Widget or Composing Shell, see their dedicated pages ([Coverage Overview Widget](#2.1), [Composing Shell](#2.3)).

## UI Architecture

The Lighthouse user interface is built using Qt and is designed to provide an intuitive way to explore and analyze code coverage data in disassemblers. The UI integrates with the core Lighthouse engine to visualize coverage information.

```mermaid
graph TB
    subgraph "User Interface Layer"
        Overview["CoverageOverview"]
        TableView["CoverageTableView"]
        TableModel["CoverageTableModel"]
        TableController["CoverageTableController"]
        Shell["ComposingShell"]
        ComboBox["CoverageComboBox"]
        Xref["CoverageXref"]
        Settings["TableSettingsMenu"]
    end
    
    subgraph "Core Layer"
        Core["LighthouseCore"]
        Director["CoverageDirector"]
        Painter["DatabasePainter"]
    end
    
    Overview --> TableView
    Overview --> TableModel
    Overview --> TableController
    Overview --> Shell
    Overview --> ComboBox
    Overview --> Settings
    
    TableView --> TableModel
    TableController --> TableModel
    
    Overview --> Core
    Shell --> Director
    ComboBox --> Director
    
    Core --> Director
    Core --> Painter
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:1-365](). [README.md:1-213]().

### Component Hierarchy

The UI system has a hierarchical structure with the Coverage Overview serving as the main container for other UI components.

```mermaid
graph TD
    subgraph "Coverage Overview Widget"
        Overview["CoverageOverview"]
        Toolbar["QToolBar"]
        TableArea["Table Area"]
    end
    
    subgraph "Toolbar Components"
        Shell["ComposingShell"]
        ComboBox["CoverageComboBox"]
        SettingsBtn["Settings Button"]
    end
    
    subgraph "Table Components"
        TableView["CoverageTableView"]
        TableModel["CoverageTableModel"]
        TableController["CoverageTableController"]
    end
    
    Overview --> Toolbar
    Overview --> TableArea
    
    Toolbar --> Shell
    Toolbar --> ComboBox
    Toolbar --> SettingsBtn
    
    TableArea --> TableView
    TableView --> TableModel
    TableController --> TableModel
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:78-203]().

## Key UI Components

### Coverage Overview

The Coverage Overview is the main UI widget that provides a function-level view of the loaded coverage data. It contains and manages all other UI components, including the coverage table, composing shell, and coverage combo box.

The Overview is responsible for:
- Initializing all UI components
- Laying out the interface elements
- Handling UI events
- Refreshing the display when coverage data changes

The Coverage Overview is implemented in the `CoverageOverview` class, which initializes and manages the other UI components. It connects to the `CoverageDirector` to receive updates when coverage data changes.

Sources: [plugins/lighthouse/ui/coverage_overview.py:20-77]().

### Coverage Table System

The coverage table system consists of three main components:

1. **CoverageTableModel**: Manages the data to be displayed in the table
2. **CoverageTableView**: Visualizes the table data
3. **CoverageTableController**: Handles user interactions with the table

The table displays function-level coverage information, including function names, coverage percentages, and metadata. The table model fetches data from the `CoverageDirector` and formats it for display.

Sources: [plugins/lighthouse/ui/coverage_overview.py:91-97](), [README.md:70-75]().

### Toolbar Components

The toolbar at the bottom of the Coverage Overview contains:

1. **ComposingShell**: A command-line interface for creating coverage compositions using logical operations
2. **CoverageComboBox**: A dropdown for selecting active coverage sets
3. **Settings Button**: Provides access to table settings and preferences

The toolbar elements are laid out horizontally with a splitter between the shell and combobox, allowing users to resize these components as needed.

Sources: [plugins/lighthouse/ui/coverage_overview.py:99-169](), [README.md:105-151]().

## UI Initialization and Lifecycle

The initialization of the UI occurs in several stages, as shown below:

```mermaid
sequenceDiagram
    participant LighthouseCore as "LighthouseCore"
    participant Overview as "CoverageOverview"
    participant UI as "UI Components"
    participant Director as "CoverageDirector"
    
    LighthouseCore->>Overview: create(widget)
    Overview->>Overview: _ui_init()
    Overview->>UI: initialize table, toolbar, signals
    Overview->>Overview: _ui_layout()
    Overview->>Overview: refresh()
    Overview->>Director: register for refreshed signal
    
    Note over Overview: Widget shown to user
    
    Director->>Overview: refreshed signal
    Overview->>UI: refresh()
    
    Note over Overview: Widget being destroyed
    
    Overview->>Overview: terminate()
    Overview->>UI: cleanup references
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:78-203](), [plugins/lighthouse/ui/coverage_overview.py:246-364]().

The UI initialization process involves:

1. Creating the table model, controller, and view
2. Setting up the toolbar with the shell, combobox, and settings button
3. Connecting signals between components
4. Laying out the UI elements using a grid layout
5. Registering for updates from the CoverageDirector

The UI component lifecycle is managed through an event filter that handles events like widget destruction and updates. When the widget is destroyed, the `terminate()` method is called to clean up references to prevent memory leaks.

Sources: [plugins/lighthouse/ui/coverage_overview.py:246-364]().

## UI Utilities

Lighthouse includes several Qt utilities to support the UI components:

### Wait Box

The `WaitBox` is a modal dialog that displays a message to the user while a long operation is in progress. It can optionally include an abort button.

Sources: [plugins/lighthouse/util/qt/waitbox.py:11-103]().

### QMainthread

The `QMainthread` utility ensures that UI operations are executed on the main thread, which is necessary for thread safety in Qt applications. It provides methods to execute functions on the main thread either synchronously or asynchronously.

Sources: [plugins/lighthouse/util/qt/util.py:291-368]().

### Qt Helper Functions

Lighthouse includes various helper functions for common Qt operations:

- **MonospaceFont()**: Creates a monospace font for use in the UI
- **color_text()**: Creates colorized HTML text
- **copy_to_clipboard()**: Copies text to the system clipboard
- **get_qt_icon()**: Retrieves standard Qt icons
- **get_dpi_scale()**: Gets a DPI scaling factor for consistent UI sizing
- **prompt_string()**: Shows a dialog to prompt the user for input

Sources: [plugins/lighthouse/util/qt/util.py:16-133]().

## UI Refresh and Theming

The UI components support theme changes and data refreshes through dedicated methods:

### Refresh

The `refresh()` method updates the UI to reflect the current state of coverage data:

```python
@disassembler.execute_ui
def refresh(self):
    self._table_model.refresh()
    self._shell.refresh()
    self._combobox.refresh()
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:227-234]().

### Theme Refresh

The `refresh_theme()` method updates visual elements when the theme changes:

```python
@disassembler.execute_ui
def refresh_theme(self):
    self._table_view.refresh_theme()
    self._table_model.refresh_theme()
    self._shell.refresh_theme()
    self._combobox.refresh_theme()
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:236-244]().

The UI system supports two default themes (light and dark), with the ability to create custom themes using JSON configuration files.

Sources: [README.md:182-191]().

## Integration with Disassemblers

The UI system is designed to work with both IDA Pro and Binary Ninja. It uses an abstraction layer to handle differences between these disassemblers.

```mermaid
graph TB
    subgraph "UI Components"
        Overview["CoverageOverview"]
        UI["Other UI Components"]
    end
    
    subgraph "Integration Layer"
        Core["LighthouseCore"]
        IDACore["LighthouseIDA"]
        BNCore["LighthouseBinja"]
    end
    
    subgraph "Disassemblers"
        IDA["IDA Pro API"]
        BN["Binary Ninja API"]
    end
    
    Overview --> Core
    UI --> Core
    
    Core --> IDACore
    Core --> BNCore
    
    IDACore --> IDA
    BNCore --> BN
```

Sources: [plugins/lighthouse/ui/coverage_overview.py:287-294](), [README.md:32-47]().

The UI handles disassembler-specific concerns through special cases in the event filter, such as managing widget visibility when switching between reversing and debugging modes in IDA Pro.

Sources: [plugins/lighthouse/ui/coverage_overview.py:287-364]().

---


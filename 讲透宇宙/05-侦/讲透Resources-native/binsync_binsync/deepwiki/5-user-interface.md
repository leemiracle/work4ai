<!-- source: DeepWiki mcp.deepwiki.com · repo binsync/binsync · page 5 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binsync/configuration.py](binsync/configuration.py)
- [binsync/interface_overrides/ida.py](binsync/interface_overrides/ida.py)
- [binsync/ui/config_dialog.py](binsync/ui/config_dialog.py)
- [binsync/ui/panel_tabs/activity_table.py](binsync/ui/panel_tabs/activity_table.py)
- [binsync/ui/panel_tabs/ctx_table.py](binsync/ui/panel_tabs/ctx_table.py)
- [binsync/ui/panel_tabs/functions_table.py](binsync/ui/panel_tabs/functions_table.py)
- [binsync/ui/panel_tabs/globals_table.py](binsync/ui/panel_tabs/globals_table.py)
- [binsync/ui/panel_tabs/table_model.py](binsync/ui/panel_tabs/table_model.py)
- [binsync/ui/panel_tabs/util_panel.py](binsync/ui/panel_tabs/util_panel.py)
- [binsync/ui/utils.py](binsync/ui/utils.py)

</details>



This document covers BinSync's user interface system, including the main control panel, configuration dialogs, data visualization tables, and decompiler-specific UI integrations. The UI is built using Qt and provides a unified interface across all supported decompilers for managing collaborative reverse engineering sessions.

For information about the underlying synchronization mechanisms, see [Core Architecture](#3). For details about how the UI integrates with specific decompilers, see [Decompiler Integration](#4).

## Architecture Overview

BinSync's UI follows a modular, tabbed architecture centered around a main control panel that hosts specialized data tables and utility panels. The system is designed to work consistently across different decompiler environments while adapting to each platform's specific UI constraints.

### Main UI Component Structure

```mermaid
graph TB
    subgraph "Main Control Panel"
        CP["ControlPanel<br/>(QTabWidget)"]
        
        subgraph "Data Tables"
            FT["QFunctionTable<br/>Functions View"]
            GT["QGlobalsTable<br/>Globals View"] 
            AT["QActivityTable<br/>Activity View"]
            CT["QCTXTable<br/>Context View"]
        end
        
        subgraph "Utility Panels"
            UP["QUtilPanel<br/>Settings & Actions"]
            FP["ForcePushUI<br/>Selective Sync"]
        end
    end
    
    subgraph "Configuration System"
        CD["ConfigureBSDialog<br/>Project Setup"]
        CREATE["CreateBSProjectDialog<br/>New Project"]
        OPEN["OpenBSProjectDialog<br/>Open Project"]
    end
    
    subgraph "Table Infrastructure"
        BTM["BinsyncTableModel<br/>Abstract Base"]
        BTV["BinsyncTableView<br/>Abstract Base"]
        FLE["BinsyncTableFilterLineEdit<br/>Search Filter"]
    end
    
    subgraph "Decompiler Integration"
        IDA_UI["IDABSInterface<br/>IDA Pro UI"]
        BN_UI["Binary Ninja Plugin"]
        ANGR_UI["angr-management Plugin"]
    end
    
    CP --> FT
    CP --> GT  
    CP --> AT
    CP --> CT
    CP --> UP
    CP --> FP
    
    CD --> CREATE
    CD --> OPEN
    
    FT --> BTM
    GT --> BTM
    AT --> BTM
    CT --> BTM
    
    FT --> BTV
    GT --> BTV
    AT --> BTV
    CT --> BTV
    
    FT --> FLE
    GT --> FLE
    
    IDA_UI --> CP
    BN_UI --> CP
    ANGR_UI --> CP
```

Sources: [binsync/ui/panel_tabs/util_panel.py:26-31](), [binsync/ui/panel_tabs/globals_table.py:232-251](), [binsync/ui/panel_tabs/functions_table.py:164-181](), [binsync/ui/panel_tabs/activity_table.py:172-187](), [binsync/ui/config_dialog.py:245-257]()

### UI Component Lifecycle and Data Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Config as "ConfigureBSDialog"
    participant Controller as "BSController"
    participant CP as "ControlPanel"
    participant Tables as "Data Tables"
    participant Models as "Table Models"
    
    User->>Config: Launch BinSync
    Config->>Config: Load previous projects
    Config->>Controller: connect()
    Controller->>CP: Initialize control panel
    CP->>Tables: Create table widgets
    Tables->>Models: Initialize table models
    
    loop Background Updates
        Controller->>Models: update_table(states)
        Models->>Models: _update_changed_rows()
        Models->>Tables: emit update_signal
        Tables->>User: Display updated data
    end
    
    User->>Tables: Right-click context menu
    Tables->>Controller: fill_artifact() / sync_all()
    Controller->>Models: Trigger data refresh
```

Sources: [binsync/ui/config_dialog.py:474-495](), [binsync/ui/panel_tabs/table_model.py:157-186](), [binsync/ui/panel_tabs/globals_table.py:64-105]()

## Core UI Components

### Control Panel System

The main UI is organized around a `ControlPanel` that serves as a tabbed container for different data views and utility functions. Each tab provides specialized functionality for different aspects of the collaborative workflow.

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `QFunctionTable` | [binsync/ui/panel_tabs/functions_table.py:164-188]() | Displays function changes across users |
| `QGlobalsTable` | [binsync/ui/panel_tabs/globals_table.py:232-258]() | Shows global variables, structs, enums |
| `QActivityTable` | [binsync/ui/panel_tabs/activity_table.py:172-194]() | User activity and recent changes |
| `QCTXTable` | [binsync/ui/panel_tabs/ctx_table.py:81-129]() | Context-specific function information |
| `QUtilPanel` | [binsync/ui/panel_tabs/util_panel.py:26-165]() | Sync options and developer settings |

### Utility Panel Configuration

The `QUtilPanel` provides comprehensive control over BinSync's behavior through organized setting groups:

**Sync Options Group:**
- Merge level selection (Non-Conflicting, Overwrite, Merge)
- Magic Sync for automated merging
- Force Push for manual artifact selection
- Auto Fast Sync toggle

**Developer Options Group:**
- Debug logging toggle
- Auto-commit/push/pull controls
- Performance and debugging features

**UI Options Group:**
- Table coloring window configuration
- Visual feedback settings

Sources: [binsync/ui/panel_tabs/util_panel.py:37-165]()

## Table System Infrastructure

BinSync implements a sophisticated table system built on Qt's model-view architecture, providing consistent data display and interaction patterns across all table types.

### Table Architecture

```mermaid
graph TD
    subgraph "Abstract Base Classes"
        BTM["BinsyncTableModel<br/>QAbstractTableModel"]
        BTV["BinsyncTableView<br/>QTableView"]
        FLE["BinsyncTableFilterLineEdit<br/>QLineEdit"]
    end
    
    subgraph "Concrete Implementations"
        FTM["FunctionTableModel"]
        GTM["GlobalsTableModel"] 
        ATM["ActivityTableModel"]
        CTM["CTXTableModel"]
        
        FTV["FunctionTableView"]
        GTV["GlobalsTableView"]
        ATV["ActivityTableView"] 
        CTV["QCTXTable"]
    end
    
    subgraph "Qt Infrastructure"
        PROXY["QSortFilterProxyModel"]
        QTM["QAbstractTableModel"]
        QTV["QTableView"]
    end
    
    BTM --> FTM
    BTM --> GTM
    BTM --> ATM
    BTM --> CTM
    
    BTV --> FTV
    BTV --> GTV
    BTV --> ATV
    BTV --> CTV
    
    BTM --> QTM
    BTV --> QTV
    
    FTV --> PROXY
    GTV --> PROXY
    ATV --> PROXY
    CTV --> PROXY
    
    FTV --> FLE
    GTV --> FLE
```

Sources: [binsync/ui/panel_tabs/table_model.py:26-203](), [binsync/ui/panel_tabs/functions_table.py:23-99](), [binsync/ui/panel_tabs/globals_table.py:23-126]()

### Table Model Features

The `BinsyncTableModel` base class provides common functionality for all data tables:

**Data Management:**
- Custom sort/filter roles for proper data type handling
- Background color management for recent changes
- Thread-safe data updates via Qt signals
- Time-based color fading for visual feedback

**Update Mechanism:**
- `_update_changed_rows()` method for efficient updates
- Row coloring based on recency (controlled by `table_coloring_window`)
- Automatic time cell refresh for relative timestamps

Sources: [binsync/ui/panel_tabs/table_model.py:157-198](), [binsync/ui/panel_tabs/table_model.py:187-198]()

### Context Menu System

Each table implements specialized context menus for artifact synchronization:

**Function Table Context Menu:**
- Sync function from current user
- "Sync from..." submenu for other users
- Column visibility controls

**Globals Table Context Menu:**
- Type-specific sync actions (Struct, Variable, Enum, Typedef)
- User selection for global artifacts
- Address-based navigation for variables

Sources: [binsync/ui/panel_tabs/functions_table.py:125-162](), [binsync/ui/panel_tabs/globals_table.py:166-220]()

## Configuration System

BinSync's configuration system provides a multi-dialog approach for project setup and management, with support for both new project creation and existing project access.

### Configuration Dialog Hierarchy

```mermaid
graph TD
    subgraph "Configuration Entry Point"
        CBD["ConfigureBSDialog<br/>Main Configuration"]
    end
    
    subgraph "Project Dialogs"
        BSPD["BSProjectDialog<br/>Base Dialog"]
        CREATE["CreateBSProjectDialog<br/>New Projects"]
        OPEN["OpenBSProjectDialog<br/>Existing Projects"]
    end
    
    subgraph "Configuration Storage"
        CONFIG["BinSyncBSConfig<br/>Settings Storage"]
        PROJ["ProjectData<br/>Project Metadata"]
    end
    
    subgraph "Recent Projects"
        TABLE["QTableWidget<br/>Previous Projects"]
        HASH["Binary Hash Mapping"]
    end
    
    CBD --> CREATE
    CBD --> OPEN
    CBD --> TABLE
    
    BSPD --> CREATE
    BSPD --> OPEN
    
    CREATE --> CONFIG
    OPEN --> CONFIG
    
    CONFIG --> PROJ
    CONFIG --> HASH
    
    TABLE --> PROJ
```

Sources: [binsync/ui/config_dialog.py:245-317](), [binsync/ui/config_dialog.py:34-145](), [binsync/configuration.py:51-95]()

### Project Configuration Options

Both project creation and opening dialogs provide essential configuration options:

**Common Settings:**
- Username specification (cannot be `__root__`)
- Auto-push/pull/commit toggles
- Offline operation support

**Creation-Specific:**
- Save path selection with `.bsproj` extension
- Optional remote URL for Git repository
- Binary path detection and naming

**Opening-Specific:**
- Directory selection for existing projects
- Git repository validation
- Lockfile conflict resolution

Sources: [binsync/ui/config_dialog.py:147-209](), [binsync/ui/config_dialog.py:211-243](), [binsync/ui/config_dialog.py:452-495]()

## Decompiler Integration

The UI system adapts to different decompiler environments while maintaining consistent functionality. Each decompiler requires specific integration approaches due to their unique plugin architectures and UI constraints.

### IDA Pro Integration

IDA Pro integration uses Qt widget wrapping and docking mechanisms to embed BinSync's interface seamlessly:

**Widget Management:**
- `ControlPanelViewWrapper` creates dockable widgets
- Strategic widget attachment to existing IDA views
- Hotkey handling for dialog interactions

**Integration Points:**
- Menu integration under "View/Open subviews"
- Automatic pseudocode window management
- Widget docking preferences (Functions panel priority)

Sources: [binsync/interface_overrides/ida.py:75-177](), [binsync/interface_overrides/ida.py:137-177](), [binsync/interface_overrides/ida.py:178-204]()

### UI Utilities and Helpers

BinSync provides several utility classes to enhance the user experience across all supported decompilers:

**Dialog Components:**
- `QCollapsibleBox` for expandable option groups
- `QProgressBarDialog` for long-running operations
- `BSUIScheduler` for UI thread management

**Data Helpers:**
- `friendly_datetime()` for human-readable timestamps
- `no_concurrent_call` decorator for thread safety
- `QNumericItem` for proper table sorting

Sources: [binsync/ui/utils.py:29-101](), [binsync/ui/utils.py:103-145](), [binsync/ui/utils.py:176-230]()

---


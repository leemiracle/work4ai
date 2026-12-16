<!-- source: DeepWiki mcp.deepwiki.com · repo teriflix/scrite · page 3 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- main.qml
- qml/NotebookView.qml
- qml/ScreenplayEditor.qml
- qml/ScriteMainWindow.qml
- qml/StructureView.qml
- qml/controls/VclDialog.qml
- qml/dialogs/homescreen/EditRecentFilesDialog.qml
- qml/dialogs/homescreen/HomeScreenImpl.qml
- qml/dialogs/homescreen/qmldir
- qml/dialogs/settingsdialog/ApplicationOptionsPage.qml
- qml/globals/Runtime.qml
- qml/tasks/SaveFileTask.qml
- scrite_ui.qrc
- src/core/appwindow.cpp
- src/document/scritefilelistmodel.cpp
- src/document/scritefilelistmodel.h

</details>



This document covers Scrite's QML-based user interface architecture, including the main UI components, dialog system, state management, and file operations. The UI layer serves as the presentation tier that users interact with directly, built entirely in QML with Qt Quick Controls.

For information about the underlying document model that the UI manipulates, see [Document System](#4). For details about text processing and formatting that powers the UI display, see [Text Processing & Formatting](#5).

## UI Architecture Overview

Scrite's user interface follows a component-based QML architecture with a central main window containing tabbed views for different aspects of screenplay writing. The UI is bootstrapped through `main.qml` and managed by `ScriteMainWindow`, with global state handled by the `Runtime` singleton.

### Main UI Component Hierarchy

```mermaid
graph TD
    main["main.qml<br/>Application Bootstrap"]
    smw["ScriteMainWindow<br/>Main Window Container"]
    runtime["Runtime<br/>Global State Singleton"]
    
    subgraph "Primary Views"
        se["ScreenplayEditor<br/>Script Editing Interface"]
        sv["StructureView<br/>Visual Canvas"]
        nv["NotebookView<br/>Notes Management"]
        scrited["ScritedView<br/>Video Synchronization"]
    end
    
    subgraph "Dialog System"
        hs["HomeScreen<br/>File Operations"]
        settings["SettingsDialog<br/>Application Configuration"]
        export["ExportConfigurationDialog<br/>Export Setup"]
        userAccount["UserAccountDialog<br/>User Management"]
    end
    
    subgraph "UI Infrastructure"
        vcldialog["VclDialog<br/>Base Dialog Component"]
        tasks["SaveFileTask<br/>File Operation Tasks"]
        filemodel["ScriteFileListModel<br/>Recent Files Management"]
    end
    
    main --> smw
    main --> runtime
    smw --> se
    smw --> sv
    smw --> nv
    smw --> scrited
    runtime --> se
    runtime --> sv
    runtime --> nv
    vcldialog --> hs
    vcldialog --> settings
    vcldialog --> export
    vcldialog --> userAccount
    tasks --> filemodel
```

**Sources:** [main.qml:1-119](), [qml/ScriteMainWindow.qml:1-890](), [qml/globals/Runtime.qml:1-600]()

### UI Component Data Flow

```mermaid
graph TB
    subgraph "User Interface Layer"
        mainqml["main.qml"]
        scritemainwindow["ScriteMainWindow"]
        runtime["Runtime"]
        
        subgraph "View Components"
            screenplayeditor["ScreenplayEditor"]
            structureview["StructureView"]
            notebookview["NotebookView"]
        end
        
        subgraph "Dialog Components"
            homescreen["HomeScreen"]
            settingsdialog["SettingsDialog"] 
            vcldialog["VclDialog"]
        end
        
        subgraph "Data Adapters"
            screenplayadapter["ScreenplayAdapter"]
            notebookmodel["NotebookModel"]
            scritefilelistmodel["ScriteFileListModel"]
        end
    end
    
    subgraph "Application Core"
        scritedocument["ScriteDocument"]
        undostack["UndoStack"]
        settings["QSettings"]
    end
    
    mainqml --> scritemainwindow
    scritemainwindow --> runtime
    runtime --> screenplayeditor
    runtime --> structureview
    runtime --> notebookview
    
    screenplayeditor --> screenplayadapter
    notebookview --> notebookmodel
    homescreen --> scritefilelistmodel
    
    screenplayadapter --> scritedocument
    notebookmodel --> scritedocument
    runtime --> undostack
    runtime --> settings
    
    vcldialog --> homescreen
    vcldialog --> settingsdialog
```

**Sources:** [qml/ScreenplayEditor.qml:79-84](), [qml/NotebookView.qml:98-124](), [qml/globals/Runtime.qml:314-326]()

## Main UI Components

### ScreenplayEditor

The `ScreenplayEditor` is the primary interface for writing and editing screenplay content. It provides a paginated view of the screenplay with formatting, search capabilities, and scene management.

Key features:
- **Source Management**: Binds to `Runtime.screenplayAdapter.source` for flexible content display [qml/ScreenplayEditor.qml:79-83]()
- **Search Integration**: Built-in `SearchBar` with screenplay-specific search agents [qml/ScreenplayEditor.qml:220-298]()
- **Zoom Control**: Configurable zoom levels with `ZoomSlider` integration [qml/ScreenplayEditor.qml:54-59]()
- **Content View**: `ListView` delegate system for rendering screenplay elements [qml/ScreenplayEditor.qml:617-621]()

```mermaid
graph LR
    subgraph "ScreenplayEditor Components"
        se["ScreenplayEditor"]
        searchbar["SearchBar"]
        contentview["ListView<br/>contentView"]
        zoomslider["ZoomSlider"]
        sidepanels["SidePanel<br/>Scene List"]
    end
    
    subgraph "Data Sources"
        adapter["Runtime.screenplayAdapter"]
        screenplay["Screenplay"]
        currentindex["currentIndex"]
    end
    
    se --> searchbar
    se --> contentview
    se --> zoomslider
    se --> sidepanels
    
    adapter --> se
    screenplay --> adapter
    currentindex --> adapter
```

**Sources:** [qml/ScreenplayEditor.qml:40-83](), [qml/ScreenplayEditor.qml:617-680]()

### StructureView

The `StructureView` provides a visual canvas for organizing scenes and story structure, supporting drag-and-drop operations and layout management.

Key components:
- **Toolbar**: Vertical toolbar with scene creation, annotation, and layout tools [qml/StructureView.qml:38-486]()
- **Canvas**: Scrollable `GridBackground` with interactive scene elements [qml/StructureView.qml:704-726]()
- **Selection System**: Multi-item selection and batch operations [qml/StructureView.qml:159-175]()
- **Beat Board Layout**: Specialized layout mode for story beats [qml/StructureView.qml:218-262]()

### NotebookView

The `NotebookView` manages notes, characters, and related metadata through a tree-based interface with rich text editing capabilities.

Key features:
- **Tree Navigation**: `TreeView` with hierarchical content organization [qml/NotebookView.qml:353-599]()
- **Dynamic Content**: Loader-based content switching for notes, forms, and character data [qml/NotebookView.qml:650-900]()
- **Bookmark System**: Integrated bookmarking for quick access [qml/NotebookView.qml:300-324]()

**Sources:** [qml/StructureView.qml:30-890](), [qml/NotebookView.qml:34-900]()

## State Management and Runtime System

### Runtime Singleton

The `Runtime` singleton serves as the central state management system, providing global access to settings, UI state, and application services.

```mermaid
graph TD
    subgraph "Runtime Singleton"
        runtime["Runtime"]
        
        subgraph "Settings Categories"
            appsettings["applicationSettings"]
            screenplaysettings["screenplayEditorSettings"] 
            structuresettings["structureCanvasSettings"]
            workspacesettings["workspaceSettings"]
            notebooksettings["notebookSettings"]
        end
        
        subgraph "Global State"
            maintab["mainWindowTab"]
            undostack["undoStack"]
            dialogs["dialogs ObjectListModel"]
            colors["colors Palette"]
        end
        
        subgraph "App Features"
            appfeatures["appFeatures"]
            featurescreenplay["screenplay AppFeature"]
            featurestructure["structure AppFeature"]
        end
    end
    
    runtime --> appsettings
    runtime --> screenplaysettings
    runtime --> structuresettings
    runtime --> workspacesettings
    runtime --> notebooksettings
    
    runtime --> maintab
    runtime --> undostack
    runtime --> dialogs
    runtime --> colors
    
    runtime --> appfeatures
    appfeatures --> featurescreenplay
    appfeatures --> featurestructure
```

**Sources:** [qml/globals/Runtime.qml:47-286](), [qml/globals/Runtime.qml:455-496]()

### Settings Persistence

Settings are persisted using Qt's `Settings` component with categorized storage:

| Setting Category | Purpose | Key Properties |
|-----------------|---------|----------------|
| `applicationSettings` | UI themes, animations, rendering | `enableAnimations`, `theme`, `primaryColor` |
| `screenplayEditorSettings` | Editor behavior and display | `displayRuler`, `enableSpellCheck`, `zoomLevelModifiers` |
| `structureCanvasSettings` | Canvas appearance and layout | `showGrid`, `gridColor`, `canvasColor` |
| `workspaceSettings` | Window layout and workspace | `showNotebookInStructure`, `screenplayEditorWidth` |

**Sources:** [qml/globals/Runtime.qml:288-286]()

## Dialog System

### VclDialog Base Component

The `VclDialog` component provides a standardized dialog interface with consistent styling and behavior patterns.

Key features:
- **Lazy Loading**: Content components instantiated only when dialog is visible [qml/controls/VclDialog.qml:132-153]()
- **Modal Behavior**: Centered in overlay with customizable close policies [qml/controls/VclDialog.qml:97-102]()
- **Backdrop Support**: Optional backdrop components for visual effects [qml/controls/VclDialog.qml:205-218]()
- **Title Bar Customization**: Configurable title bar buttons and styling [qml/controls/VclDialog.qml:74-88]()

```mermaid
graph TB
    subgraph "Dialog Architecture"
        vcldialog["VclDialog<br/>Base Dialog"]
        
        subgraph "Dialog Implementations"
            homescreen["HomeScreen"]
            settings["SettingsDialog"]
            exportconfig["ExportConfigurationDialog"]
            useraccount["UserAccountDialog"]
        end
        
        subgraph "Dialog Components"
            content["content Component"]
            backdrop["backdrop Component"]
            titlebar["titleBarButtons Component"]
            bottombar["bottomBar Component"]
        end
        
        subgraph "Infrastructure"
            overlay["Overlay.overlay"]
            loader["Loader Components"]
        end
    end
    
    vcldialog --> homescreen
    vcldialog --> settings
    vcldialog --> exportconfig
    vcldialog --> useraccount
    
    vcldialog --> content
    vcldialog --> backdrop
    vcldialog --> titlebar
    vcldialog --> bottombar
    
    vcldialog --> overlay
    loader --> content
    loader --> backdrop
```

**Sources:** [qml/controls/VclDialog.qml:42-250]()

### HomeScreen Implementation

The `HomeScreen` serves as the primary file management interface, implemented through `HomeScreenImpl` with support for multiple layout modes.

Key components:
- **Layout Adaptation**: Responsive layout switching based on window size [qml/dialogs/homescreen/HomeScreenImpl.qml:46-53]()
- **File Operations**: Integration with `ScriteFileListModel` for recent files [qml/dialogs/homescreen/HomeScreenImpl.qml:563-750]()
- **Template Support**: Dynamic template loading via `LibraryService` [qml/dialogs/homescreen/HomeScreenImpl.qml:39-41]()

**Sources:** [qml/dialogs/homescreen/HomeScreenImpl.qml:28-450]()

## File Operations and Tasks

### Task-Based File Operations

File operations are implemented using a task-based pattern with the `SaveFileTask` singleton providing coordinated save workflows.

```mermaid
graph TD
    subgraph "File Operation Tasks"
        savefiletask["SaveFileTask<br/>Singleton"]
        
        subgraph "Task Components"
            abstracttask["AbstractSaveFileTask"]
            emptyordoc["documentIsEmptyOrHasNoChanges"]
            notsaved["documentNotEvenSavedOnce"]
            saveas["documentSaveAs"]
            autosave["autoSaveIsEnabled"]
            haschanges["documentSavedButHasChanges"]
        end
        
        subgraph "UI Components"
            filedialog["saveFileDialog<br/>VclFileDialog"]
            messagebox["MessageBox"]
        end
    end
    
    savefiletask --> abstracttask
    abstracttask --> emptyordoc
    abstracttask --> notsaved
    abstracttask --> saveas
    abstracttask --> autosave
    abstracttask --> haschanges
    
    notsaved --> filedialog
    saveas --> filedialog
    haschanges --> messagebox
```

**Sources:** [qml/tasks/SaveFileTask.qml:30-240]()

### Recent Files Management

The `ScriteFileListModel` manages recent file access with automatic file system monitoring and metadata extraction.

Key features:
- **File System Monitoring**: `QFileSystemWatcher` integration for live updates [src/document/scritefilelistmodel.cpp:31-32]()
- **Asynchronous Loading**: `QtConcurrent` for non-blocking file info loading [src/document/scritefilelistmodel.cpp:150-158]()
- **Missing File Handling**: Automatic detection and notification of missing files [src/document/scritefilelistmodel.cpp:254-264]()

**Sources:** [src/document/scritefilelistmodel.h:28-112](), [src/document/scritefilelistmodel.cpp:29-338]()

## Window Management

### Application Window

The `AppWindow` class manages the main application window with platform-specific configurations and event handling.

Key responsibilities:
- **Window Initialization**: Platform-specific setup and minimum size configuration [src/core/appwindow.cpp:70-82]()
- **File Name Handling**: Command-line argument processing for file opening [src/core/appwindow.cpp:145-200]()
- **Close Button Control**: Dynamic close button visibility management [src/core/appwindow.cpp:122-135]()

### Main Window Layout

The `ScriteMainWindow` orchestrates the main UI layout with tab management and keyboard shortcuts.

Tab structure:
- **Tab 0**: Screenplay Editor (`Runtime.e_ScreenplayTab`)
- **Tab 1**: Structure View (`Runtime.e_StructureTab`)  
- **Tab 2**: Notebook View (`Runtime.e_NotebookTab`)
- **Tab 3**: Scrited View (`Runtime.e_ScritedTab`) - optional

**Sources:** [src/core/appwindow.cpp:38-201](), [qml/ScriteMainWindow.qml:500-505]()

---


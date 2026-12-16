<!-- source: DeepWiki mcp.deepwiki.com · repo Col-E/Recaf · page 3 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/behavior/PriorityKeys.java](recaf-core/src/main/java/software/coley/recaf/behavior/PriorityKeys.java)
- [recaf-core/src/main/java/software/coley/recaf/behavior/PrioritySortable.java](recaf-core/src/main/java/software/coley/recaf/behavior/PrioritySortable.java)
- [recaf-core/src/main/java/software/coley/recaf/cdi/EagerInitialization.java](recaf-core/src/main/java/software/coley/recaf/cdi/EagerInitialization.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/WorkspaceFieldValueLookup.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/WorkspaceFieldValueLookup.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraphUpdater.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/CallGraphUpdater.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/MethodVertex.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/MethodVertex.java)
- [recaf-core/src/main/java/software/coley/recaf/services/callgraph/MutableMethodVertex.java](recaf-core/src/main/java/software/coley/recaf/services/callgraph/MutableMethodVertex.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/UniqueKeyMappings.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/UniqueKeyMappings.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceCloseCondition.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceCloseCondition.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceCloseListener.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceCloseListener.java)
- [recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceOpenListener.java](recaf-core/src/main/java/software/coley/recaf/services/workspace/WorkspaceOpenListener.java)
- [recaf-core/src/main/java/software/coley/recaf/workspace/model/WorkspaceModificationListener.java](recaf-core/src/main/java/software/coley/recaf/workspace/model/WorkspaceModificationListener.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicClassContextMenuProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicClassContextMenuProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicFieldContextMenuProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicFieldContextMenuProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java](recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java)
- [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java](recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreePane.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreePane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreesPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/graph/MethodCallGraphTreesPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/popup/OpenUrlPopup.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/popup/OpenUrlPopup.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java](recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/docking/EmbeddedBento.java](recaf-ui/src/main/java/software/coley/recaf/ui/docking/EmbeddedBento.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/FileMenu.java](recaf-ui/src/main/java/software/coley/recaf/ui/menubar/FileMenu.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractContentPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractContentPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/TypeTableCell.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/TypeTableCell.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchContextSource.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/search/SearchContextSource.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/ConfigWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/ConfigWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingApplicationWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingApplicationWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingProgressWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/MappingProgressWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/RecafStage.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/RecafStage.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/window/RemoteVirtualMachinesWindow.java](recaf-ui/src/main/java/software/coley/recaf/ui/window/RemoteVirtualMachinesWindow.java)
- [recaf-ui/src/main/java/software/coley/recaf/util/SceneUtils.java](recaf-ui/src/main/java/software/coley/recaf/util/SceneUtils.java)
- [recaf-ui/src/main/resources/style/recaf.css](recaf-ui/src/main/resources/style/recaf.css)
- [recaf-ui/src/main/resources/style/tweaks.css](recaf-ui/src/main/resources/style/tweaks.css)

</details>



This document provides an overview of Recaf's user interface architecture, components, and design patterns. Recaf's UI is built on JavaFX and utilizes the **BentoFX** docking system to provide a flexible, multi-window environment for bytecode analysis and manipulation.

## UI Architecture Overview

Recaf's UI is primarily contained within the `recaf-ui` module and follows a component-based design managed by CDI (Weld). The interface is organized around a central docking system that manages various tool panes and editor windows.

### Main Window and Docking System
The `DockingManager` [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:68-68]() is the central service responsible for managing the layout. It uses BentoFX to handle `Dockable` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/AbstractContentPane.java:15-15]() components, which can be dragged, docked, or floated into separate windows.

*   **Root Layout**: The UI is split into a top region (`layout-root-top`) for primary editors and a bottom region (`layout-root-bottom`) for tools like logging [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:78-80]().
*   **Workspace Explorer**: When a workspace is open, the `WorkspaceExplorerPane` is docked to the left [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:73-74]().
*   **Welcome Screen**: When no workspace is loaded, a `WelcomePane` is displayed [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:60-60]().

### UI Component Relationships

```mermaid
graph TD
    subgraph "Core UI Services"
        WindowManager["WindowManager"]
        DockingManager["DockingManager"]
        Actions["Actions Service"]
    end

    subgraph "Main Components"
        MainMenu["MainMenu"]
        WorkspaceExplorer["WorkspaceExplorerPane"]
        ContentPane["AbstractContentPane"]
    end

    subgraph "Editor Implementation"
        JvmClassPane["JvmClassPane"]
        AndroidClassPane["AndroidClassPane"]
        FilePane["FilePane"]
        AssemblerPane["AssemblerPane"]
    end

    WindowManager --> DockingManager
    DockingManager --> WorkspaceExplorer
    DockingManager --> ContentPane
    
    ContentPane -- "specialized by" --> JvmClassPane
    ContentPane -- "specialized by" --> AndroidClassPane
    ContentPane -- "specialized by" --> FilePane
    
    Actions -- "triggers display in" --> ContentPane
    Actions -- "opens" --> AssemblerPane
```
Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:68-160](), [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:142-160]()

## Core UI Components

### Navigation and Actions
The `Actions` [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:142-142]() service acts as the bridge between the core logic and the UI. It provides high-level methods for common tasks:
*   **Navigation**: `gotoDeclaration` methods for classes and members [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:247-280]().
*   **Editing**: Opening the assembler [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:490-490]() or adding members [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:708-708]().
*   **Search**: Opening various search panes (String, Number, Reference) [recaf-ui/src/main/java/software/coley/recaf/services/navigation/Actions.java:401-440]().

### Menus and Context Menus
Recaf uses a context-aware menu system. The `MainMenu` contains standard categories like `FileMenu` [recaf-ui/src/main/java/software/coley/recaf/ui/menubar/FileMenu.java:51-51](), while specialized factories generate context menus for workspace items.

| Factory Class | Purpose |
| :--- | :--- |
| `BasicClassContextMenuProviderFactory` | Generates menus for JVM and Android classes [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicClassContextMenuProviderFactory.java:40-41]() |
| `BasicMethodContextMenuProviderFactory` | Handles method-specific actions like "Go to declaration" or "Open Assembler" [recaf-ui/src/main/java/software/coley/recaf/services/cell/context/BasicMethodContextMenuProviderFactory.java:43-43]() |
| `BasicFieldContextMenuProviderFactory` | Handles field-specific actions |

### Quick Navigation
The `QuickNavWindow` [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java:83-83]() provides a "Search Everywhere" style interface (typically bound to `Ctrl+G`). It allows for rapid filtering and jumping to classes, members, or files across the entire workspace [recaf-ui/src/main/java/software/coley/recaf/ui/window/QuickNavWindow.java:92-160]().

## Visual Design and Styling

Recaf uses **AtlantaFX** for its modern look and feel, supplemented by custom CSS tweaks.
*   **Theming**: Styles are defined in `recaf.css` and `tweaks.css` [recaf-ui/src/main/resources/style/tweaks.css:1-1]().
*   **Icons**: Recaf uses the **Ikonli** library, specifically the `CarbonIcons` set [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:19-19]().
*   **Fonts**: Monospaced code is rendered using 'JetBrains Mono' [recaf-ui/src/main/resources/style/tweaks.css:41-43]().

### Code-to-UI Mapping

This diagram maps internal code services to the UI components they manage.

```mermaid
graph LR
    subgraph "Backend Services"
        AttachManager["AttachManager"]
        WorkspaceManager["WorkspaceManager"]
        SearchService["SearchService"]
    end

    subgraph "UI Views"
        RemoteVM["RemoteVirtualMachinesPane"]
        Explorer["WorkspaceExplorerPane"]
        SearchPane["AbstractSearchPane"]
    end

    AttachManager -- "feeds data to" --> RemoteVM
    WorkspaceManager -- "structure shown in" --> Explorer
    SearchService -- "results displayed in" --> SearchPane

    RemoteVM -- "managed by" --> RemoteVMWindow["RemoteVirtualMachinesWindow"]
    Explorer -- "docked via" --> DockingManager
```
Sources: [recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java:89-105](), [recaf-ui/src/main/java/software/coley/recaf/ui/docking/DockingManager.java:153-160]()

## Specialized Panes

Recaf includes several highly specialized panes for deep analysis:
*   **Assembler Tools**: The `JvmVariablesPane` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmVariablesPane.java:72-72]() and `JvmStackAnalysisPane` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java:51-51]() provide real-time feedback during bytecode assembly, showing local variable states and stack frames at the current caret position [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/JvmStackAnalysisPane.java:107-150]().
*   **Remote VM Attach**: The `RemoteVirtualMachinesPane` [recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java:89-89]() allows users to attach Recaf to running JVM processes via the Attach API [recaf-ui/src/main/java/software/coley/recaf/ui/pane/RemoteVirtualMachinesPane.java:124-160]().

---

## Child Pages

For more detailed information on specific UI subsystems, refer to the following pages:

- [Editing System](#3.1) — Details on the rich text `Editor`, decompiler panes, and how class/file content is displayed and modified.
- [Internationalization](#3.2) — Information on the `.lang` file format and the `Lang` utility for multi-language support.
- [Workspace Tree and Navigation](#3.3) — How the workspace is represented as a tree and the logic behind the `NavigationManager`.
- [Search UI](#3.4) — A deep dive into the various search panes and the Quick Nav system.

---


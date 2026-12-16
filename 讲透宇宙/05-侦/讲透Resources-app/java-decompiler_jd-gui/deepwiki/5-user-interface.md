<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-gui · page 5 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/org/jd/gui/App.java](app/src/main/java/org/jd/gui/App.java)
- [app/src/main/java/org/jd/gui/controller/MainController.java](app/src/main/java/org/jd/gui/controller/MainController.java)
- [app/src/main/java/org/jd/gui/view/AboutView.java](app/src/main/java/org/jd/gui/view/AboutView.java)
- [app/src/main/java/org/jd/gui/view/GoToView.java](app/src/main/java/org/jd/gui/view/GoToView.java)
- [app/src/main/java/org/jd/gui/view/MainView.java](app/src/main/java/org/jd/gui/view/MainView.java)
- [app/src/main/java/org/jd/gui/view/OpenTypeHierarchyView.java](app/src/main/java/org/jd/gui/view/OpenTypeHierarchyView.java)
- [app/src/main/java/org/jd/gui/view/OpenTypeView.java](app/src/main/java/org/jd/gui/view/OpenTypeView.java)
- [app/src/main/java/org/jd/gui/view/PreferencesView.java](app/src/main/java/org/jd/gui/view/PreferencesView.java)
- [app/src/main/java/org/jd/gui/view/SaveAllSourcesView.java](app/src/main/java/org/jd/gui/view/SaveAllSourcesView.java)
- [app/src/main/java/org/jd/gui/view/SearchInConstantPoolsView.java](app/src/main/java/org/jd/gui/view/SearchInConstantPoolsView.java)
- [app/src/main/java/org/jd/gui/view/SelectLocationView.java](app/src/main/java/org/jd/gui/view/SelectLocationView.java)
- [app/src/main/resources/org/jd/gui/images/jd_icon_32.png](app/src/main/resources/org/jd/gui/images/jd_icon_32.png)

</details>



This page documents the user interface components and architecture of JD-GUI. It covers the main window layout, dialog systems, and how user interactions are processed within the application. For information about code viewing components specifically, see [Code Viewing Components](#5.1).

## Main Window Architecture

The JD-GUI main window is built following the Model-View-Controller (MVC) pattern. The `MainView` class creates and manages all UI components, while the `MainController` handles user actions and business logic.

```mermaid
classDiagram
    class "MainController" {
        -MainView mainView
        -Configuration configuration
        -History history
        +openFile()
        +openURI()
        +onFind()
        +onOpenType()
        +onSaveSource()
    }
    class "MainView" {
        -JFrame mainFrame
        -JMenuBar menuBar
        -JToolBar toolBar
        -MainTabbedPanel mainTabbedPanel
        -Box findPanel
        +showFindPanel()
        +updateHistoryActions()
        +addMainPanel()
    }
    class "App" {
        +main()
    }
    class "JFrame" {
    }
    
    App --> "MainController" : creates
    "MainController" --> "MainView" : creates and configures
    "MainView" ..> "JFrame" : creates mainFrame
    "MainController" -- "MainView" : callbacks
```

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:56-86](), [app/src/main/java/org/jd/gui/view/MainView.java:41-57](), [app/src/main/java/org/jd/gui/App.java:60-62]()

## Main Window Components

The JD-GUI main window consists of several key components:

```mermaid
flowchart TD
    subgraph "MainFrame"
        MenuBar["MenuBar (File, Edit, Navigation, etc.)"]
        ToolBar["ToolBar (Open, Search, Navigate, etc.)"]
        MainPanels["MainTabbedPanel (displays content)"]
        FindPanel["FindPanel (search in current panel)"]
    end
    
    MenuBar --> Actions["Action Callbacks"]
    ToolBar --> Actions
    Actions --> MainController["MainController"]
    MainController --> Open["Open Files/Types"]
    MainController --> Search["Search Operations"]
    MainController --> Navigation["Navigation Actions"]
    MainController --> ContentOps["Content Operations"]
```

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:90-246](), [app/src/main/java/org/jd/gui/view/MainView.java:248-336]()

### Menu Bar and Toolbar

The menu bar provides access to all application functions, organized into logical groups:

- **File Menu**: Open, Close, Save, Save All Sources, Recent Files
- **Edit Menu**: Copy, Paste, Select All, Find
- **Navigation Menu**: Open Type, Type Hierarchy, Go To Line, Back/Forward
- **Search Menu**: Search in Constant Pools
- **Help Menu**: JD Website, Issues, Preferences, About

The toolbar provides quick access to frequently used functions:

- Open File
- Open Type
- Search
- Navigation (Back/Forward)

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:174-246](), [app/src/main/java/org/jd/gui/view/MainView.java:248-261]()

### Find Panel

The Find Panel appears when the user initiates a search within a document. It includes:

- Text input field with history dropdown
- Case sensitivity toggle
- Next/Previous navigation buttons
- Close button

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:95-171](), [app/src/main/java/org/jd/gui/controller/MainController.java:302-318]()

## Dialog Windows

JD-GUI employs several dialog windows for specialized functions:

### Search and Navigation Dialogs

```mermaid
flowchart LR
    subgraph "Dialog System"
        OpenType["OpenTypeView"]
        OpenTypeHierarchy["OpenTypeHierarchyView"]
        SearchInConstantPools["SearchInConstantPoolsView"]
        GoTo["GoToView"]
    end
    
    MainController --> OpenType
    MainController --> OpenTypeHierarchy
    MainController --> SearchInConstantPools
    MainController --> GoTo
    
    OpenType --> TypeSelection["Type Selection"]
    OpenTypeHierarchy --> HierarchyDisplay["Hierarchy Tree"]
    SearchInConstantPools --> SearchResults["Search Results"]
    GoTo --> LineInput["Line Number Entry"]
    
    TypeSelection --> NavAction["Navigation Action"]
    HierarchyDisplay --> NavAction
    SearchResults --> NavAction
    LineInput --> NavAction
    
    NavAction --> MainController
```

Sources: [app/src/main/java/org/jd/gui/view/OpenTypeView.java](), [app/src/main/java/org/jd/gui/view/OpenTypeHierarchyView.java](), [app/src/main/java/org/jd/gui/view/SearchInConstantPoolsView.java](), [app/src/main/java/org/jd/gui/view/GoToView.java]()

### Utility Dialogs

- **About Dialog**: Displays version information and credits
- **Preferences Dialog**: Allows customization of application settings
- **Save All Sources Dialog**: Shows progress when saving multiple source files

Sources: [app/src/main/java/org/jd/gui/view/AboutView.java](), [app/src/main/java/org/jd/gui/view/PreferencesView.java](), [app/src/main/java/org/jd/gui/view/SaveAllSourcesView.java]()

## User Interaction Flow

The main interaction flow demonstrates how user actions are processed through the UI system:

```mermaid
sequenceDiagram
    participant User
    participant MainView
    participant MainController
    participant Services

    User->>MainView: Clicks UI element (menu/button)
    MainView->>MainController: Invokes action callback
    MainController->>Services: Calls appropriate service
    Services-->>MainController: Returns result
    MainController-->>MainView: Updates UI
    MainView-->>User: Sees updated content

    User->>MainView: Opens file
    MainView->>MainController: onOpen() callback
    MainController->>Services: Loads file via FileLoaderService
    Services-->>MainController: Returns loaded content
    MainController->>MainView: addPanel() with content
    MainView-->>User: Sees decompiled code
```

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:171-202](), [app/src/main/java/org/jd/gui/controller/MainController.java:433-459]()

## UI Creation and Initialization

JD-GUI's UI is initialized in a specific sequence that ensures proper component setup:

1. The `App` class creates a `MainController` instance
2. `MainController` creates a `MainView` instance
3. `MainView` builds all UI components and registers callbacks
4. `MainController.show()` displays the main window
5. Background service initialization occurs after the UI is visible

```mermaid
flowchart TD
    App["App.main()"] --> CreateController["Create MainController"]
    CreateController --> InitController["Initialize Controller"]
    InitController --> CreateView["Create MainView"]
    CreateView --> SetupView["Setup UI Components"]
    SetupView --> RegisterCallbacks["Register Action Callbacks"]
    RegisterCallbacks --> ShowUI["Show Main Window"]
    ShowUI --> InitServices["Initialize Background Services"]
    
    subgraph "Background Services Initialization"
        InitServices --> UriLoader["UriLoaderService"]
        InitServices --> FileLoader["FileLoaderService"]
        InitServices --> Container["ContainerFactoryService"]
        InitServices --> Indexer["IndexerService"]
        InitServices --> TreeNode["TreeNodeFactoryService"]
        InitServices --> Type["TypeFactoryService"]
    end
```

Sources: [app/src/main/java/org/jd/gui/App.java:60-62](), [app/src/main/java/org/jd/gui/controller/MainController.java:76-116](), [app/src/main/java/org/jd/gui/controller/MainController.java:119-168]()

## UI Component Creation Process

JD-GUI's UI components are created using a consistent pattern:

1. Class constructor receives references to required dependencies
2. Component creation is delegated to Swing's event dispatch thread via `SwingUtil.invokeLater()`
3. UI components are assembled with appropriate listeners and layout managers
4. Final setup (like dialog pack and position) is performed

This approach ensures thread safety when working with Swing components.

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:57-336](), [app/src/main/java/org/jd/gui/view/AboutView.java:28-126]()

## Platform-Specific Adaptations

JD-GUI adapts its UI for different platforms:

- **macOS**: Special handling for application menu, dialog borders, and window management
- **Linux**: Workarounds for GTK look and feel issues
- **All Platforms**: Native look and feel with fallback mechanisms

```mermaid
flowchart TD
    PlatformCheck["PlatformService.getInstance().isXXX()"]
    
    PlatformCheck --> IsMac{"Is macOS?"}
    PlatformCheck --> IsLinux{"Is Linux?"}
    
    IsMac -->|Yes| MacOSAdjustments["Apply macOS UI Adjustments"]
    IsLinux -->|Yes| LinuxAdjustments["Apply GTK Workarounds"]
    
    MacOSAdjustments --> AdjustBorders["Adjust Dialog Borders"]
    MacOSAdjustments --> SkipExitMenu["Skip Exit Menu"]
    MacOSAdjustments --> SkipAboutMenu["Skip About Menu"]
    
    LinuxAdjustments --> GTKPopupFix["Install GTK Popup Bug Workaround"]
```

Sources: [app/src/main/java/org/jd/gui/controller/MainController.java:80-82](), [app/src/main/java/org/jd/gui/view/MainView.java:163-171](), [app/src/main/java/org/jd/gui/view/MainView.java:209-212](), [app/src/main/java/org/jd/gui/view/MainView.java:242-245]()

## UI Icons and Resources

JD-GUI uses various icons to improve visual recognition of UI elements:

1. Application icons in multiple sizes (32px, 64px, 128px)
2. Toolbar and menu action icons
3. Type-specific icons in search and navigation views

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:91](), [app/src/main/resources/org/jd/gui/images/jd_icon_32.png]()

## Event Handling and Action Callbacks

JD-GUI uses a callback-based approach for handling user actions:

1. UI components are configured with anonymous ActionListener implementations
2. These listeners invoke corresponding methods in the MainController
3. Controller methods process the action and update the UI accordingly

This separation of concerns keeps UI code focused on presentation while business logic remains in the controller.

Sources: [app/src/main/java/org/jd/gui/view/MainView.java:57-85](), [app/src/main/java/org/jd/gui/controller/MainController.java:171-397]()

---


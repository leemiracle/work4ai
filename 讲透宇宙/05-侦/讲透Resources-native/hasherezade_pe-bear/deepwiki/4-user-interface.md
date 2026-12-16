<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-bear · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe-bear/gui/DetailsTab.cpp](pe-bear/gui/DetailsTab.cpp)
- [pe-bear/gui/windows/MainWindow.cpp](pe-bear/gui/windows/MainWindow.cpp)
- [pe-bear/gui/windows/MainWindow.h](pe-bear/gui/windows/MainWindow.h)

</details>



This page describes the PE-bear user interface components, their organization, and how they work together to provide a comprehensive environment for PE file analysis. This document covers the main application window, its layout components, and the various specialized views and windows that make up the complete interface.

For information about specific analysis features like disassembly or signature detection, see [PE File Analysis](#3).

## Main Window Layout

PE-bear uses a split-pane interface with a file navigation tree on the left side and detailed analysis views on the right. This design allows users to maintain context while diving into specific PE file components.

```mermaid
graph TB
    subgraph "MainWindow"
        MWin["MainWindow"]
        MSplitter["mainSplitter"]
        SBar["StatusBar"]
        MBar["MenuBar"]
        
        subgraph "Left Panel"
            SecTree["sectionsTree\n(PEStructureView)"]
        end
        
        subgraph "Right Panel"
            RPanels["rightPanel\n(PEViewsManager)"]
            DetailTabs["PEDockedWidget\n(per loaded file)"]
        end
        
        MWin --- MBar
        MWin --- MSplitter
        MWin --- SBar
        
        MSplitter --- SecTree
        MSplitter --- RPanels
        RPanels --- DetailTabs
    end
```

The main window is implemented as a standard `QMainWindow` with:
- Menu bar with File, Settings, View, and other dropdown menus
- Main content area split into left and right panels
- Status bar showing messages and a URL for updates

The window layout is initialized in `setupLayout()` and `setupWidgets()` methods, which configure the splitters and create the tree model.

Sources: [pe-bear/gui/windows/MainWindow.cpp:233-260](), [pe-bear/gui/windows/MainWindow.cpp:244-259]()

## Menu Bar Structure

PE-bear's menu bar provides access to all major application features:

```mermaid
graph LR
    MenuBar["Menu Bar"]
    
    FileMenu["File Menu"]
    SettingsMenu["Settings Menu"]
    ViewMenu["View Menu"]
    SignaturesMenu["Signatures Menu"]
    
    MenuBar --- FileMenu
    MenuBar --- SettingsMenu
    MenuBar --- ViewMenu
    SettingsMenu --- SignaturesMenu
    
    FileMenu --- FM1["New Instance"]
    FileMenu --- FM2["Load PEs"]
    FileMenu --- FM3["Unload All"]
    FileMenu --- FM4["From all loaded..."]
    
    SettingsMenu --- SM1["Add to Explorer"]
    SettingsMenu --- SM2["Configure..."]
    
    ViewMenu --- VM1["Zoom"]
    ViewMenu --- VM2["Font"]
    ViewMenu --- VM3["Style"]
    
    SignaturesMenu --- SigM1["List"]
    SignaturesMenu --- SigM2["Load"]
```

The menu structure is created in the `createMenus()` method, which adds the various menu actions and connects them to handler methods.

Sources: [pe-bear/gui/windows/MainWindow.cpp:374-441]()

## PE File Tree View

The left panel displays a hierarchical tree view of all loaded PE files. This is implemented using the `PEFileTreeModel` and `PEStructureView` classes. The tree allows users to:

- Navigate between multiple loaded PE files
- Select specific PE components for analysis
- Access context menu options for the selected item

When a user selects an item in the tree, the `onHandlerSelected()` slot is triggered, updating the right panel to display the appropriate content.

Sources: [pe-bear/gui/windows/MainWindow.cpp:463-495](), [pe-bear/gui/windows/MainWindow.cpp:244-259]()

## Detail Tabs Panel

The right panel contains detailed views of the selected PE file component organized into tabs. Each tab specializes in displaying a different aspect of the PE file.

```mermaid
graph TB
    subgraph "DetailsTab Hierarchy"
        MainTab["DetailsTab\n(QTabWidget)"]
        
        GeneralTab["General Tab"]
        DisasmTab["Disasm Tab"]
        StringsTab["Strings Tab"]
        DOSHdrTab["DOS Hdr Tab"]
        RichHdrTab["Rich Hdr Tab"]
        FileHdrTab["File Hdr Tab"]
        OptHdrTab["Optional Hdr Tab"]
        SecHdrTab["Section Hdrs Tab"]
        
        DataDirTabs["Data Directory Tabs\n(Dynamic)"]
        DDImports["Imports"]
        DDExports["Exports"]
        DDTLS["TLS"]
        DDResources["Resources"]
        DDReloc["BaseReloc"]
        DDDebug["Debug"]
        DDNET["NET Hdr"]
        
        MainTab --- GeneralTab
        MainTab --- DisasmTab
        MainTab --- StringsTab
        MainTab --- DOSHdrTab
        MainTab --- RichHdrTab
        MainTab --- FileHdrTab
        MainTab --- OptHdrTab
        MainTab --- SecHdrTab
        
        MainTab --- DataDirTabs
        DataDirTabs --- DDImports
        DataDirTabs --- DDExports
        DataDirTabs --- DDTLS
        DataDirTabs --- DDResources
        DataDirTabs --- DDReloc
        DataDirTabs --- DDDebug
        DataDirTabs --- DDNET
    end
```

The tabs are dynamically managed based on the PE file structure. For example:
- The Rich Header tab is only shown if a Rich Header is detected in the PE file
- Data Directory tabs are shown or hidden based on the directories present in the PE file

Each tab has one or more specialized models and views that handle the display and editing of specific PE structures.

Sources: [pe-bear/gui/DetailsTab.cpp:9-46](), [pe-bear/gui/DetailsTab.cpp:77-229](), [pe-bear/gui/DetailsTab.cpp:484-581]()

## Context Menus

PE-bear provides context-sensitive menus throughout the interface for quick access to relevant actions:

1. **Sections Tree Menu**: Accessed by right-clicking in the tree view, provides options like:
   - Add a new section
   - Dump all sections
   - Save the executable
   - Find signature
   - Reload/Unload

2. **Section-specific Menu**: When a section is selected, provides section-specific editing options

These context menus are created in `createTreeActions()` and connected to handler methods that process the selected actions.

Sources: [pe-bear/gui/windows/MainWindow.cpp:263-301]()

## Toolbars

Various specialized toolbars appear throughout the interface to provide quick access to common operations:

1. **Sections Toolbar**: Provides actions for section management like:
   - Add a section
   - Copy virtual offsets/sizes as raw
   - Resize to fit sections

2. **Imports Toolbar**: Provides actions for import manipulation:
   - Add a library
   - Add a function to the library
   - Add imports via wizard

These toolbars are created and configured in the `setupSectionsToolbar()` and `setupImportsToolbar()` methods.

Sources: [pe-bear/gui/DetailsTab.cpp:403-443]()

## Special Purpose Windows

PE-bear includes several specialized windows for specific tasks:

```mermaid
graph LR
    MainWin["MainWindow"]
    
    DiffWin["DiffWindow\n(Compare PE files)"]
    SignWin["SignaturesBrowseWindow\n(View/Edit signatures)"]
    PatternWin["PatternSearchWindow\n(Find patterns)"]
    SecAddWin["SectionAddWindow\n(Add PE sections)"]
    UserConfigWin["UserConfigWindow\n(Settings)"]
    
    MainWin --- DiffWin
    MainWin --- SignWin
    MainWin --- PatternWin
    MainWin --- SecAddWin
    MainWin --- UserConfigWin
```

These windows are initialized in the MainWindow constructor and shown in response to menu or toolbar actions:

1. **DiffWindow**: Allows comparison between PE files
2. **SignaturesBrowseWindow**: Shows and manages PE signatures for detection
3. **PatternSearchWindow**: Searches for byte patterns in PE files
4. **SectionAddWindow**: Interface for adding new sections to PE files
5. **UserConfigWindow**: Manages application settings

Sources: [pe-bear/gui/windows/MainWindow.cpp:41-87](), [pe-bear/gui/windows/MainWindow.cpp:1198-1205]()

## File Visualization Components

PE-bear provides visual representations of PE file structures to help understand their layout:

1. **SectionsDiagram**: Shows graphical representation of PE sections in both raw and virtual layouts
   - Raw diagram shows the on-disk layout of sections
   - Virtual diagram shows how sections would be mapped in memory

These visualizations are configured in the DetailsTab constructor and displayed in the Section Headers tab.

Sources: [pe-bear/gui/DetailsTab.cpp:69-75](), [pe-bear/gui/DetailsTab.cpp:139-147]()

## Customization Options

PE-bear offers several options for customizing the user interface:

1. **Font Settings**:
   - Global font affects the entire application
   - HexView font for hex editors
   - DisasmView font for disassembly views
   - Font zooming is available through keyboard shortcuts or menu

2. **Style Settings**:
   - Multiple UI styles available through the View menu
   - Styles affect colors, borders, and other visual elements

3. **Configuration Dialog**:
   - Accessed via Settings → Configure...
   - Provides options for user data directory, automatic behavior, etc.

These customization options are managed by the `GuiSettings` class and can be accessed through the View menu or dedicated keyboard shortcuts.

Sources: [pe-bear/gui/windows/MainWindow.cpp:855-909](), [pe-bear/gui/windows/MainWindow.cpp:374-410]()

## File Operation Flow

The typical file operation workflow in PE-bear is:

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant PeHandlersManager
    participant FileView
    participant PeHandler
    participant SectionsTree
    
    User->>MainWindow: Drop file/Select Open
    MainWindow->>FileView: Create view from file
    MainWindow->>PeHandlersManager: openExe(filename)
    PeHandlersManager->>PeHandler: Create handler
    PeHandlersManager->>MainWindow: exeHandlerAdded signal
    MainWindow->>SectionsTree: Add to tree model
    MainWindow->>PeHandler: Load tags/signatures
    MainWindow->>SectionsTree: selectHandler
    SectionsTree->>MainWindow: handlerSelected signal
    MainWindow->>User: Show PE details
```

The file loading process involves several steps:
1. Receiving the file name from user action
2. Checking if the file exists and is a valid PE
3. Creating a new PeHandler to manage the file
4. Adding the handler to the tree view
5. Loading any associated tags or signatures
6. Selecting the new handler to display its contents

Sources: [pe-bear/gui/windows/MainWindow.cpp:506-1068]()

## Auto-Reload Functionality

PE-bear monitors loaded files for changes and provides options for handling modifications:

- Periodically checks if loaded files have been modified or deleted
- Can be configured to automatically reload, ask for confirmation, or ignore changes
- Offers different behavior for file modification versus file deletion

This functionality is implemented through the `checkFileChanges()` method and timer-based monitoring.

Sources: [pe-bear/gui/windows/MainWindow.cpp:125-207](), [pe-bear/gui/windows/MainWindow.cpp:443-461]()

---


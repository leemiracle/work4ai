<!-- source: DeepWiki mcp.deepwiki.com · repo UE-Explorer/UE-Explorer · page 3 Application Lifecycle · fetched 2026-11-16 -->

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/Program.cs](UE Explorer/Program.cs)
- [UE Explorer/UI/Main/ProgramForm.Designer.cs](UE Explorer/UI/Main/ProgramForm.Designer.cs)
- [UE Explorer/UI/Main/ProgramForm.cs](UE Explorer/UI/Main/ProgramForm.cs)
- [UE Explorer/UI/Main/ProgramForm.nl.resx](UE Explorer/UI/Main/ProgramForm.nl.resx)
- [UE Explorer/UI/Main/ProgramForm.resx](UE Explorer/UI/Main/ProgramForm.resx)
- [UE Explorer/UI/Tabs/UC_Options.Designer.cs](UE Explorer/UI/Tabs/UC_Options.Designer.cs)
- [UE Explorer/UI/Tabs/UC_Options.cs](UE Explorer/UI/Tabs/UC_Options.cs)
- [UE Explorer/UI/Tabs/UC_Options.nl.resx](UE Explorer/UI/Tabs/UC_Options.nl.resx)
- [UE Explorer/UI/Tabs/UC_Options.resx](UE Explorer/UI/Tabs/UC_Options.resx)

</details>



## Purpose and Scope

This document describes the application lifecycle of UE Explorer, from program entry to shutdown. It covers the startup sequence, main window initialization, menu system, status bar management, and cleanup procedures. For information about tab management and the specific tab types (Package Explorer, Hex Viewer, etc.), see [Tab Management](#8). For configuration persistence details, see [Configuration System](#7).

---

## Application Entry Point

UE Explorer begins execution in `Program.Main()`, which sets up logging, processes command-line arguments, and initializes the Windows Forms application context.

```mermaid
flowchart TD
    Entry["Program.Main()"]
    StartLog["LogManager.StartLogStream()"]
    ProcessArgs["Process Command-Line Arguments"]
    CheckConsole{"Contains '-console'?"}
    CheckNewWindow{"Contains '-newwindow'?"}
    SingleInst["Create SingleInstanceApplication"]
    ProgramConsole["Launch ProgramConsole"]
    NewWindow["Launch New ProgramForm"]
    RunApp["app.Run()"]
    Exception["Exception Handler"]
    EndLog["LogManager.EndLogStream()"]
    
    Entry --> StartLog
    StartLog --> ProcessArgs
    ProcessArgs --> CheckConsole
    CheckConsole -->|Yes| ProgramConsole
    CheckConsole -->|No| CheckNewWindow
    CheckNewWindow -->|Yes| NewWindow
    CheckNewWindow -->|No| SingleInst
    SingleInst --> RunApp
    ProgramConsole --> EndLog
    NewWindow --> EndLog
    RunApp --> EndLog
    Entry -.->|try/catch| Exception
    Exception --> EndLog
```

**Sources:** [UE Explorer/Program.cs:26-66]()

### Single Instance Behavior

The `SingleInstanceApplication` class (derived from `Microsoft.VisualBasic.ApplicationServices.WindowsFormsApplicationBase`) enforces single-instance behavior. When a second instance is launched with file arguments, those files are passed to the existing instance rather than creating a new window.

| Class | Property | Purpose |
|-------|----------|---------|
| `SingleInstanceApplication` | `IsSingleInstance = true` | Ensures only one application instance runs |
| `OnCreateMainForm()` | Creates `ProgramForm` | Instantiates main window |
| `OnStartupNextInstance()` | Processes `CommandLine` args | Forwards files to existing instance |
| `OnUnhandledException()` | Shows `ExceptionDialog` | Global exception handler |

**Sources:** [UE Explorer/Program.cs:82-113]()

### Logging System

The `LogManager` static class redirects `Console.Out` to a timestamped log file in the application data directory. If the primary log file is locked, it creates numbered variants (Log1.txt, Log2.txt, etc.).

**Sources:** [UE Explorer/Program.cs:115-153]()

---

## Startup Sequence

The following diagram shows the complete initialization flow from application launch to a ready-to-use window:

```mermaid
sequenceDiagram
    participant Main as Program.Main
    participant SIA as SingleInstanceApplication
    participant PF as ProgramForm
    participant Config as Program.LoadConfig
    participant Tabs as TabsCollection
    participant UC as UC_Default
    
    Main->>Main: StartLogStream()
    Main->>SIA: new SingleInstanceApplication()
    Main->>SIA: Run()
    SIA->>PF: OnCreateMainForm()
    SIA->>PF: Show()
    
    Note over PF: Constructor
    PF->>PF: InitializeComponent()
    PF->>Settings: Restore WindowState/Size/Location
    
    Note over PF: ProgramForm_Load Event
    PF->>Config: InitializeConfig()
    Config->>Config: Deserialize UEExplorerConfig.xml
    Config->>UnrealConfig: Apply settings
    
    PF->>PF: InitializeUI()
    PF->>ProgressStatus: Status = progressStatusLabel
    PF->>ProgressStatus: Loading = loadingProgressBar
    PF->>PF: Set NTL dropdown text
    PF->>PF: Set platform dropdown text
    
    PF->>Tabs: new TabsCollection()
    PF->>UC: InsertTab(typeof(UC_Default))
    
    PF->>Environment: GetCommandLineArgs()
    loop For Each File Arg
        PF->>PF: BeginInvoke(LoadFromFile)
    end
    
    Note over PF: ProgramForm_Shown Event
    PF->>AutoUpdater: CheckForUpdates()
```

**Sources:** [UE Explorer/Program.cs:26-66](), [UE Explorer/UI/Main/ProgramForm.cs:25-55]()

### Initialization Steps

1. **Logging Initialization** - `LogManager.StartLogStream()` creates a log file and redirects console output
2. **Application Instance** - `SingleInstanceApplication` checks for existing instances
3. **Window Construction** - `ProgramForm` constructor restores window state from `Settings.Default`
4. **Configuration Loading** - `Program.LoadConfig()` deserializes `UEExplorerConfig.xml` and applies settings to `UnrealConfig`
5. **UI Initialization** - `InitializeUI()` binds status bar controls and sets dropdown values
6. **Tab System** - `TabsCollection` is created and homepage tab (`UC_Default`) is inserted
7. **File Processing** - Command-line file arguments are queued for loading via `BeginInvoke(LoadFromFile)`
8. **Update Check** - `AutoUpdater.Start()` checks for available updates

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:36-55]()

---

## Main Window (ProgramForm)

`ProgramForm` is the primary application window, containing the menu strip, tab container, and status bar. It coordinates all major subsystems and manages the lifetime of tab components.

```mermaid
graph TB
    ProgramForm["ProgramForm (Form)"]
    
    subgraph "Top Region"
        MainMenu["mainMenuStrip (MenuStrip)"]
        FileMenu["File Menu"]
        EditMenu["Edit Menu"]
        ToolsMenu["Tools Menu"]
        OptionsMenu["Options Menu"]
        HelpMenu["Help Menu"]
    end
    
    subgraph "Center Region"
        Container["containerPanel (Panel)"]
        TabStrip["TabComponentsStrip (TabStrip)"]
        TabItems["Tab Items (TabStripItem)"]
        TabContent["UserControl_Tab Components"]
    end
    
    subgraph "Bottom Region"
        StatusBar["mainStatusStrip (StatusStrip)"]
        ProgressLabel["progressStatusLabel"]
        ProgressBar["loadingProgressBar"]
        NTLDropdown["nativeTableDropDownButton"]
        PlatformDropdown["platformMenuItem"]
    end
    
    ProgramForm --> MainMenu
    ProgramForm --> Container
    ProgramForm --> StatusBar
    
    MainMenu --> FileMenu
    MainMenu --> EditMenu
    MainMenu --> ToolsMenu
    MainMenu --> OptionsMenu
    MainMenu --> HelpMenu
    
    Container --> TabStrip
    TabStrip --> TabItems
    TabItems --> TabContent
    
    StatusBar --> ProgressLabel
    StatusBar --> ProgressBar
    StatusBar --> NTLDropdown
    StatusBar --> PlatformDropdown
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.Designer.cs:38-198]()

### Key Properties and Fields

| Member | Type | Purpose |
|--------|------|---------|
| `Tabs` | `TabsCollection` | Manages all open tabs |
| `TabComponentsStrip` | `TabStrip` | Visual tab strip control |
| `mainMenuStrip` | `MenuStrip` | Application menu bar |
| `mainStatusStrip` | `StatusStrip` | Bottom status bar |
| `progressStatusLabel` | `ToolStripStatusLabel` | Status text display |
| `loadingProgressBar` | `ToolStripProgressBar` | Progress indicator |
| `nativeTableDropDownButton` | `ToolStripDropDownButton` | NTL file selector |
| `platformMenuItem` | `ToolStripDropDownButton` | Platform selector (PC/Console/Auto) |

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:20-23](), [UE Explorer/UI/Main/ProgramForm.Designer.cs:442-454]()

### Window State Persistence

The window size, location, and state (maximized/normal) are persisted across sessions using `Settings.Default`:

- **On Construction** - `WindowState`, `Size`, and `Location` are restored from settings
- **On Closing** - `OnClosing()` saves current bounds to settings, normalizing minimized state

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:25-32](), [UE Explorer/UI/Main/ProgramForm.cs:252-268]()

---

## Menu System

The menu system provides access to file operations, tools, configuration, and help resources. Extensions are loaded lazily when the Tools menu is first opened.

### Menu Structure

```mermaid
graph LR
    MenuBar["Menu Bar"]
    
    File["File"]
    Open["Open File (Ctrl+O)"]
    Save["Save File"]
    Recent["Recent Files"]
    Exit["Exit (Alt+F4)"]
    
    Edit["Edit"]
    Find["Find (Ctrl+F)"]
    
    Tools["Tools"]
    Extensions["Extensions"]
    CacheExtractor["Cache Extractor"]
    ColorGen["Color Generator"]
    Registry["Registry Features"]
    
    Options["Options"]
    
    Help["Help"]
    Issue["Report an Issue"]
    Updates["Check for Updates"]
    Website["Home"]
    Forum["Forums"]
    Donate["Donate"]
    Contact["Contact"]
    Social["Social (Facebook)"]
    About["About"]
    
    MenuBar --> File
    MenuBar --> Edit
    MenuBar --> Tools
    MenuBar --> Options
    MenuBar --> Help
    
    File --> Open
    File --> Save
    File --> Recent
    File --> Exit
    
    Edit --> Find
    
    Tools --> Extensions
    Tools --> CacheExtractor
    Tools --> ColorGen
    Tools --> Registry
    
    Help --> Issue
    Help --> Updates
    Help --> Website
    Help --> Forum
    Help --> Donate
    Help --> Contact
    Help --> Social
    Help --> About
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.Designer.cs:199-391]()

### File Menu Operations

| Menu Item | Shortcut | Handler | Action |
|-----------|----------|---------|--------|
| Open File | Ctrl+O | `OpenFileMenuItem_Click` | Shows OpenFileDialog, calls `LoadFromFile()` |
| Save File | - | `SaveFileToolMenu` | Calls `TabsSelectedComponent.TabSave()` |
| Recent Files | - | `mostRecentMenuItem_DropDownOpening` | Rebuilds list from `UserHistory.Default.RecentFiles` |
| Exit | Alt+F4 | `ExitMenuItem_Click` | Calls `Application.Exit()` |

The `LoadFromFile()` method determines file type by extension and creates appropriate tabs:
- `.uc` or `.uci` files → `UC_UClassFile` (script editor)
- All other files → `UC_PackageExplorer` (package browser)

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:176-205](), [UE Explorer/UI/Main/ProgramForm.cs:302-322]()

### Recent Files Management

Recent files are tracked in `UserHistory.Default.RecentFiles` (limited to 15 entries). When a file is loaded:
1. Remove existing entry if present
2. Add file path to end of list (most recent position)
3. Remove oldest entry if count exceeds 15
4. Save to `UserHistory.xml`

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:69-82]()

### Tools Menu and Extension Loading

Extensions are loaded lazily on first Tools menu opening via `InitializeExtensions()`:

```mermaid
flowchart TD
    MenuOpen["ToolsMenuItem_DropDownOpening"]
    CheckEnabled{"menuItem13.Enabled?"}
    AlreadyLoaded["Extensions Already Loaded"]
    InitExt["InitializeExtensions()"]
    ScanDir["Scan 'Extensions' Directory"]
    LoadDLL["Load Each .dll File"]
    FindInterface["Find IExtension Types"]
    CreateInstance["Activator.CreateInstance()"]
    Initialize["ext.Initialize(this)"]
    GetAttr["GetCustomAttribute<ExtensionTitleAttribute>()"]
    AddMenuItem["Add to menuItem13.DropDownItems"]
    BindEvent["item.Click += ext.OnActivate"]
    EnableMenu["menuItem13.Enabled = true"]
    
    MenuOpen --> CheckEnabled
    CheckEnabled -->|true| AlreadyLoaded
    CheckEnabled -->|false| InitExt
    InitExt --> ScanDir
    ScanDir --> LoadDLL
    LoadDLL --> FindInterface
    FindInterface --> CreateInstance
    CreateInstance --> Initialize
    Initialize --> GetAttr
    GetAttr --> AddMenuItem
    AddMenuItem --> BindEvent
    BindEvent --> EnableMenu
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:164-174](), [UE Explorer/UI/Main/ProgramForm.cs:86-141]()

Extension DLLs must:
- Implement `IExtension` interface
- Have `ExtensionTitleAttribute` on the implementation class
- Reside in the `Extensions` subdirectory

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:86-141]()

### Options Menu

Clicking Options opens or focuses the `UC_Options` tab using `TabsInsertTab()`, which ensures only one instance exists.

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:228-229]()

---

## Status Bar (ProgressStatus)

The `ProgressStatus` static class provides centralized access to status bar controls throughout the application. It exposes thread-safe methods for updating status text and progress indicators.

```mermaid
classDiagram
    class ProgressStatus {
        <<static>>
        +ToolStripProgressBar Loading
        +ToolStripStatusLabel Status
        -string _SavedStatus
        +SetStatus(status)
        +SaveStatus()
        +ResetStatus()
        +IncrementValue()
        +ResetValue()
        +GetProgress() int
        +SetMaxProgress(max)
        +Reset()
        +Dispose()
    }
    
    class ProgramForm {
        -ToolStripProgressBar loadingProgressBar
        -ToolStripStatusLabel progressStatusLabel
    }
    
    class PackageExplorer {
    }
    
    class HexViewer {
    }
    
    ProgramForm --> ProgressStatus : "InitializeUI()"
    PackageExplorer ..> ProgressStatus : "Uses"
    HexViewer ..> ProgressStatus : "Uses"
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:496-556]()

### Status Bar API

| Method | Purpose |
|--------|---------|
| `SetStatus(string)` | Updates status label text and refreshes display |
| `SaveStatus()` | Stores current status text in `_SavedStatus` |
| `ResetStatus()` | Restores status text from `_SavedStatus` |
| `IncrementValue()` | Increments progress bar by 1 |
| `SetMaxProgress(int)` | Sets progress bar maximum value |
| `ResetValue()` | Hides progress bar and resets to 0 |
| `Reset()` | Resets both status and progress |
| `Dispose()` | Cleans up references |

Typical usage pattern during package loading:
```
ProgressStatus.SaveStatus()
ProgressStatus.SetMaxProgress(objectCount)
for each object:
    ProgressStatus.SetStatus("Processing object...")
    ProgressStatus.IncrementValue()
ProgressStatus.Reset()
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:496-556]()

### Native Table and Platform Dropdowns

The status bar includes two configuration dropdowns:

**Native Table Dropdown** (`nativeTableDropDownButton`):
- Displays current NTL file name from `Program.Options.NTLPath`
- Rebuilt on opening from files in "Native Tables" directory
- Selection updates `Program.Options.NTLPath` and calls `Program.SaveConfig()`

**Platform Dropdown** (`platformMenuItem`):
- Options: Auto, PC, Console
- Updates `Program.Options.Platform` and calls `Program.SaveConfig()`

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:143-162](), [UE Explorer/UI/Main/ProgramForm.cs:235-240]()

---

## Drag-and-Drop Support

`ProgramForm` implements full drag-and-drop support for Unreal Engine files:

```mermaid
sequenceDiagram
    participant User
    participant OS as Operating System
    participant PF as ProgramForm
    participant Filter as Extension Filter
    participant Load as LoadFromFile
    
    User->>OS: Drag Files Over Window
    OS->>PF: DragEnter Event
    PF->>PF: Check DataFormats.FileDrop
    PF-->>OS: Set Effect = Link
    
    User->>OS: Continue Dragging
    OS->>PF: DragOver Event
    PF->>PF: Check DataFormats.FileDrop
    PF-->>OS: Set Effect = Link
    
    User->>OS: Drop Files
    OS->>PF: DragDrop Event
    PF->>Filter: Check Extension Valid
    Filter->>Filter: .u, .uc, .uci, .upk, etc.
    loop For Each Valid File
        Filter->>Load: BeginInvoke(LoadFromFile)
    end
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:361-391]()

The allowed extensions are obtained from `UnrealExtensions.FormatUnrealExtensionsAsFilter()` with script extensions (`.uc`, `.uci`) added explicitly.

---

## Configuration System Integration

`ProgramForm` interacts with configuration at two levels:

### Application-Level Settings

`Settings.Default` (auto-generated from App.config) stores:
- `WindowState` - Window maximized/normal state
- `WindowSize` - Window dimensions
- `WindowLocation` - Window position

These are persisted automatically via `Settings.Default.Save()` on window close.

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:252-268]()

### XML Configuration

`Program.LoadConfig()` deserializes `UEExplorerConfig.xml` into `Program.Options` (type `XMLSettings`), which includes:
- Native table path (`NTLPath`)
- Platform setting (`Platform`)
- Decompiler output settings
- Variable type definitions
- Init flags for package loading

These settings are applied to `UnrealConfig` static properties for use throughout the application.

**Sources:** [UE Explorer/Program.cs:165-223]()

---

## Shutdown Sequence

Application shutdown follows this sequence:

```mermaid
flowchart TD
    UserExit["User Triggers Exit"]
    FormClosing["FormClosing Event (OnClosing)"]
    CheckState{"WindowState?"}
    SaveRestoreBounds["Save RestoreBounds"]
    SaveCurrentBounds["Save Current Location/Size"]
    NormalizeState["Normalize Minimized to Normal"]
    SaveSettings["Settings.Default.Save()"]
    FormClosed["FormClosed Event (OnClosed)"]
    EndLog["LogManager.EndLogStream()"]
    DisposeTabs["Tabs.Dispose()"]
    DisposeProgress["ProgressStatus.Dispose()"]
    DisposeComponents["components.Dispose()"]
    Exit["Application Exits"]
    
    UserExit --> FormClosing
    FormClosing --> CheckState
    CheckState -->|"Not Normal"| SaveRestoreBounds
    CheckState -->|"Normal"| SaveCurrentBounds
    SaveRestoreBounds --> NormalizeState
    SaveCurrentBounds --> NormalizeState
    NormalizeState --> SaveSettings
    SaveSettings --> FormClosed
    FormClosed --> EndLog
    FormClosing --> DisposeTabs
    DisposeTabs --> DisposeProgress
    DisposeProgress --> DisposeComponents
    DisposeComponents --> Exit
```

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:250-289]()

### Cleanup Details

1. **Window State** - `OnClosing()` saves window bounds and state, converting minimized to normal
2. **Logging** - `OnClosed()` calls `LogManager.EndLogStream()` to flush and close log file
3. **Resources** - `Dispose()` cleans up `ProgressStatus`, `components`, and `Tabs` collection

If tabs hold unsaved changes, the disposal may trigger save prompts (implementation in specific tab types).

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:250-289]()

---

## Context Menu and Tab Interaction

The tab strip has a context menu (`tabsContextMenuStrip`) with tab-specific actions:

| Menu Item | Shortcut | Handler | Condition |
|-----------|----------|---------|-----------|
| Open in File Explorer | Ctrl+K | `openInFileExplorerToolStripMenuItem_Click` | Only enabled for `UC_PackageExplorer` tabs |

The menu opening event (`tabsContextMenuStrip_Opening`) checks the selected tab type and enables/disables items accordingly.

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:464-493]()

### Tab Tooltips

Temporary solution for displaying full tab names on hover:
- `TabStripItemMouseEnter` - Shows tooltip with tab's `Name` property
- `TabStripItemMouseLeave` - Hides tooltip

**Sources:** [UE Explorer/UI/Main/ProgramForm.cs:444-461]()

---

## Summary

The application lifecycle centers around `ProgramForm` as the primary coordinator. Key lifecycle phases:

1. **Startup** - `Program.Main` → `SingleInstanceApplication` → `ProgramForm.Load`
2. **Initialization** - Config load → UI setup → Tab system → Homepage display
3. **Runtime** - Event-driven menu/toolbar/drag-drop interactions
4. **Shutdown** - State persistence → Resource cleanup → Log closure

The architecture separates concerns cleanly:
- `Program` class handles entry point, configuration, and registry
- `ProgramForm` manages UI lifecycle and coordinates subsystems
- `ProgressStatus` provides thread-safe status bar access
- `TabsCollection` manages tab instances and lifecycle (see [Tab Management](#8))

**Sources:** [UE Explorer/Program.cs:1-456](), [UE Explorer/UI/Main/ProgramForm.cs:1-557]()

---


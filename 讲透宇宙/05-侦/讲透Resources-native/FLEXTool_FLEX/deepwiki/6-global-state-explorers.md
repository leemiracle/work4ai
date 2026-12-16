<!-- source: DeepWiki mcp.deepwiki.com · repo FLEXTool/FLEX · page 6 Global State Explorers · fetched 2026-11-16 -->

# Global State Explorers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.h](Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.h)
- [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m](Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m)
- [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m](Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m)
- [Classes/Utility/Runtime/Objc/FLEXRuntimeSafety.m](Classes/Utility/Runtime/Objc/FLEXRuntimeSafety.m)
- [Classes/Utility/Runtime/flex_fishhook.c](Classes/Utility/Runtime/flex_fishhook.c)
- [Classes/Utility/Runtime/flex_fishhook.h](Classes/Utility/Runtime/flex_fishhook.h)
- [Classes/ViewHierarchy/SnapshotExplorer/FHSRangeSlider.m](Classes/ViewHierarchy/SnapshotExplorer/FHSRangeSlider.m)
- [Classes/ViewHierarchy/SnapshotExplorer/FHSSnapshotView.m](Classes/ViewHierarchy/SnapshotExplorer/FHSSnapshotView.m)
- [Classes/ViewHierarchy/SnapshotExplorer/FHSView.m](Classes/ViewHierarchy/SnapshotExplorer/FHSView.m)

</details>



## Purpose and Scope

Global State Explorers are specialized FLEX tools designed to examine application-wide state that exists outside the UI hierarchy. These explorers provide deep inspection capabilities for the file system, system logs, databases, and other persistent or global application state.

Unlike the general object exploration system, Global State Explorers are purpose-built for specific types of application-wide data, offering specialized interfaces and functionality tailored to each data type's unique characteristics.

## Architecture Overview

Global State Explorers consist of specialized view controllers that implement the `FLEXGlobalsEntry` protocol, allowing them to be integrated into FLEX's exploration interface while providing focused functionality for specific data types.

```mermaid
graph TD
    FLEXGlobalsViewController["FLEXGlobalsViewController"] --> FLEXFileBrowserController["FLEXFileBrowserController"]
    FLEXGlobalsViewController --> FLEXSystemLogViewController["FLEXSystemLogViewController"]
    FLEXGlobalsViewController --> FLEXDatabaseManager["FLEXDatabaseManager"]
    
    FLEXFileBrowserController --> NSFileManager["NSFileManager"]
    FLEXFileBrowserController --> FLEXFileBrowserSearchOperation["FLEXFileBrowserSearchOperation"]
    FLEXFileBrowserController --> FLEXWebViewController["FLEXWebViewController"]
    FLEXFileBrowserController --> FLEXImagePreviewViewController["FLEXImagePreviewViewController"]
    
    FLEXSystemLogViewController --> FLEXASLLogController["FLEXASLLogController"]
    FLEXSystemLogViewController --> FLEXOSLogController["FLEXOSLogController"]
    FLEXSystemLogViewController --> flex_fishhook["flex_fishhook"]
    
    FLEXDatabaseManager --> FLEXSQLiteDatabaseManager["FLEXSQLiteDatabaseManager"]
    FLEXDatabaseManager --> FLEXRealmDatabaseManager["FLEXRealmDatabaseManager"]
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.h:12-17](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:22-27]()

### Core Components

Global State Explorers extend the base `FLEXTableViewController` and implement the `FLEXGlobalsEntry` protocol to integrate with FLEX's exploration interface:

```mermaid
classDiagram
    class FLEXTableViewController {
        +showsSearchBar BOOL
        +searchBarDebounceInterval NSTimeInterval
        +updateSearchResults(NSString)
        +reloadData()
    }
    
    class FLEXGlobalsEntry {
        <<protocol>>
        +globalsEntryTitle(FLEXGlobalsRow) NSString
        +globalsEntryViewController(FLEXGlobalsRow) UIViewController
    }
    
    class FLEXFileBrowserController {
        -NSString path
        -NSArray~NSString~ childPaths
        -NSArray~NSString~ searchPaths
        -NSOperationQueue operationQueue
        +initWithPath(NSString)
        +sortWithAttribute(FLEXFileBrowserSortAttribute)
    }
    
    class FLEXSystemLogViewController {
        -FLEXMutableListSection~FLEXSystemLogMessage~ logMessages
        -id~FLEXLogController~ logController
        +handleUpdateWithNewMessages(NSArray)
        +showLogSettings()
    }
    
    FLEXFileBrowserController --|> FLEXTableViewController
    FLEXSystemLogViewController --|> FLEXTableViewController
    FLEXFileBrowserController ..|> FLEXGlobalsEntry
    FLEXSystemLogViewController ..|> FLEXGlobalsEntry
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.h:12-17](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:22-27](), [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:29-40]()

## Types of Global State Explorers

FLEX provides specialized explorers for different types of application-wide state:

### File System Explorer

The `FLEXFileBrowserController` provides comprehensive file system navigation and manipulation capabilities:

| Feature | Implementation |
|---------|----------------|
| Directory browsing | `childPaths` array with `NSFileManager` integration |
| File operations | Rename, delete, copy path, share via context menus |
| Search functionality | `FLEXFileBrowserSearchOperation` with debounced search |
| Sorting | By name, creation date, or default order |
| File preview | Integration with `FLEXWebViewController`, `FLEXImagePreviewViewController` |
| Archive support | NSKeyedUnarchiver for `.plist`, `.json`, and archived objects |

The file browser supports both bundle directory (`NSBundle.mainBundle.bundlePath`) and container directory (`NSHomeDirectory()`) exploration.

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:44-85](), [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:131-145](), [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:234-340]()

### System Log Explorer

The `FLEXSystemLogViewController` captures and displays system log messages with advanced filtering and configuration:

| Feature | Implementation |
|---------|----------------|
| Log capture | Dual support for ASL (`FLEXASLLogController`) and os_log (`FLEXOSLogController`) |
| System hooking | `flex_fishhook` for `os_log_shim_enabled` function replacement |
| Real-time updates | Live log streaming with automatic scroll-to-bottom |
| Search filtering | Text-based filtering with highlighting |
| Log settings | Toggle between ASL/os_log, persistent logging configuration |

The system log viewer handles iOS version differences by detecting os_log availability and falling back to ASL when necessary.

Sources: [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:44-88](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:104-131](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:201-236]()

### Database Explorer

Database exploration provides specialized interfaces for SQLite and Realm databases, offering table browsing, query execution, and data inspection capabilities. This system uses a protocol-based approach with `FLEXDatabaseManager` implementations for different database types.

Sources: Referenced in architecture overview, detailed in section 6.2

## Implementation Patterns

Global State Explorers follow consistent implementation patterns that provide specialized functionality while integrating with FLEX's navigation system.

### FLEXGlobalsEntry Protocol Implementation

```mermaid
sequenceDiagram
    participant User
    participant GlobalsVC as "FLEXGlobalsViewController"
    participant FileBrowser as "FLEXFileBrowserController"
    participant SystemLog as "FLEXSystemLogViewController"
    
    User->>GlobalsVC: Select "Browse Bundle Directory"
    GlobalsVC->>FileBrowser: globalsEntryViewController(FLEXGlobalsRowBrowseBundle)
    FileBrowser->>FileBrowser: initWithPath(NSBundle.mainBundle.bundlePath)
    FileBrowser-->>GlobalsVC: Return configured controller
    GlobalsVC-->>User: Push file browser
    
    User->>GlobalsVC: Select "System Log"
    GlobalsVC->>SystemLog: globalsEntryViewController(FLEXGlobalsRowSystemLog)
    SystemLog->>SystemLog: init + configure log controller
    SystemLog-->>GlobalsVC: Return log viewer
    GlobalsVC-->>User: Push system log viewer
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:131-145](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:241-247]()

### Search and Filtering Architecture

Both file browser and system log implement sophisticated search capabilities:

```mermaid
graph LR
    SearchBar["UISearchController"] --> DebounceTimer["Search Debounce Timer"]
    DebounceTimer --> UpdateResults["updateSearchResults:"]
    
    subgraph "FLEXFileBrowserController"
        UpdateResults --> SearchOperation["FLEXFileBrowserSearchOperation"]
        SearchOperation --> FileResults["searchPaths + searchPathsSize"]
    end
    
    subgraph "FLEXSystemLogViewController"
        UpdateResults --> LogFilter["FLEXMutableListSection filterMatcher"]
        LogFilter --> FilteredLogs["filteredList with highlighted text"]
    end
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:92-100](), [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:149-167](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:152-156]()

## Advanced Features

### File Browser File Type Handling

The file browser provides intelligent handling for different file types through a sophisticated preview system:

```mermaid
flowchart TD
    FileSelection["File Selected"] --> FileExists{"File Exists?"}
    FileExists -->|No| ShowError["Show 'File Not Found' Alert"]
    FileExists -->|Yes| CheckType{"File Type?"}
    
    CheckType -->|Directory| NewFileBrowser["Create new FLEXFileBrowserController"]
    CheckType -->|Image| ImagePreview["FLEXImagePreviewViewController"]
    CheckType -->|JSON| JSONPretty["FLEXUtility.prettyJSONStringFromData"]
    CheckType -->|Archive| KeyedUnarchiver["NSKeyedUnarchiver + FLEXObjectExplorerFactory"]
    CheckType -->|Mach-O| MachOClasses["Extract classes via objc_copyClassNamesForImage"]
    CheckType -->|Web Content| WebView["FLEXWebViewController"]
    CheckType -->|Database| TableList["FLEXTableListViewController"]
    CheckType -->|Other| ShareSheet["UIDocumentInteractionController"]
    
    JSONPretty --> WebView
    KeyedUnarchiver --> ObjectExplorer["FLEXObjectExplorerViewController"]
    MachOClasses --> ObjectExplorer
```

Sources: [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:234-340](), [Classes/GlobalStateExplorers/FileBrowser/FLEXFileBrowserController.m:266-316]()

### System Log OS Version Compatibility

The system log viewer handles iOS version differences through a sophisticated hooking mechanism:

```mermaid
graph TD
    AppLaunch["App Launch"] --> CheckSetting{"flex_disableOSLog Setting?"}
    CheckSetting -->|Enabled| HookAttempt["Attempt os_log_shim_enabled Hook"]
    CheckSetting -->|Disabled| RuntimeCheck["Runtime OS Version Check"]
    
    HookAttempt --> FishHook["flex_rebind_symbols for os_log_shim_enabled"]
    HookAttempt --> SubstrateCheck["Check for MSHookFunction in libsubstrate.dylib"]
    
    FishHook --> HookTest{"Hook Working?"}
    SubstrateCheck --> MSHook["MSHookFunction fallback"]
    MSHook --> HookTest
    
    HookTest -->|Yes| ASLController["Use FLEXASLLogController"]
    HookTest -->|No| OSLogController["Use FLEXOSLogController"]
    RuntimeCheck --> OSLogController
```

Sources: [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:44-88](), [Classes/GlobalStateExplorers/SystemLog/FLEXSystemLogViewController.m:108-112](), [Classes/Utility/Runtime/flex_fishhook.c:272-290]()

## Adding Custom Global State Explorers

FLEX allows for adding custom global entries to the Global State Explorers menu. Custom entries appear in their own "Custom Additions" section at the top of the Globals menu.

To add a custom entry, a class must implement the `FLEXGlobalsEntry` protocol, which requires:

1. A title method that returns the display name for the menu item
2. Either a view controller provider method or a row action method that defines what happens when the entry is selected

The `FLEXGlobalsEntry` protocol is defined as:

```objc
@protocol FLEXGlobalsEntry <NSObject>

+ (NSString *)globalsEntryTitle:(FLEXGlobalsRow)row;

@optional
+ (nullable UIViewController *)globalsEntryViewController:(FLEXGlobalsRow)row;
+ (nullable FLEXGlobalsEntryRowAction)globalsEntryRowAction:(FLEXGlobalsRow)row;

@end
```

Sources: [Classes/GlobalStateExplorers/Globals/FLEXGlobalsEntry.h:66-79]()

## Global State Explorers and Object Exploration

Global State Explorers serve as entry points to the more detailed Object Exploration system. When a global object is selected, FLEX uses the `FLEXObjectExplorerFactory` to create an appropriate explorer view controller for that object type.

The factory determines the type of the selected global object and creates a specialized view controller with custom sections and shortcuts relevant to that object type. This provides a seamless transition from exploring global state to examining the specific properties, methods, and capabilities of individual objects.

For example, selecting "User Defaults" in the Globals menu will create an explorer for the `NSUserDefaults.standardUserDefaults` object with a custom section for displaying the defaults contents.

Sources: [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:67-109](), [Classes/ObjectExplorers/FLEXObjectExplorerFactory.m:165-207]()

## Summary

Global State Explorers provide a structured way to access and inspect application-wide state and system objects. By organizing explorers into logical categories and providing a consistent interface for navigation, FLEX makes it easy to discover and examine global state during debugging sessions.

The system is extensible through the `FLEXGlobalsEntry` protocol, allowing developers to add custom global explorers for their application-specific needs. The integration with the Object Exploration system ensures that global objects can be inspected with the same detailed capabilities as objects found through the UI hierarchy.

---


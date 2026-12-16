<!-- source: DeepWiki mcp.deepwiki.com · repo lmparppei/Beat · page 5 BeatPlugins Framework · fetched 2026-11-12 -->

# BeatPlugins Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Frameworks/BeatPlugins/BeatPlugins.xcodeproj/project.pbxproj
- [Frameworks/BeatPlugins/BeatPlugins/API object wrappers/BeatPluginTimer.h](Frameworks/BeatPlugins/BeatPlugins/API object wrappers/BeatPluginTimer.h)
- Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h
- Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m
- Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.h
- Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m
- Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift)

</details>



## Purpose and Scope

The BeatPlugins framework provides a comprehensive JavaScript-based extensibility system for Beat, enabling users and developers to extend the application with custom functionality without modifying the core codebase. This framework handles plugin discovery, installation, execution, and UI presentation across both macOS and iOS platforms.

This document covers the plugin system architecture, JavaScript execution environment, UI components, and management infrastructure. For information about how plugins interact with document content, see [BeatCore Framework](#3). For details on the parsing API exposed to plugins, see [BeatParsing Framework](#2).

---

## System Architecture

The plugin framework is built on three foundational layers: **management** (discovery and lifecycle), **execution** (JavaScript runtime), and **presentation** (UI components). Plugins run in isolated `JSVirtualMachine` contexts and can display UI through native controls or HTML-based `WKWebView` panels.

**Architecture Overview**

```mermaid
graph TB
    subgraph "Plugin Sources"
        AppBundle["App Bundle<br/>Built-in Plugins<br/>.beatPlugin files"]
        UserPlugins["User Directory<br/>~/Library/.../Beat/Plugins<br/>Installed Plugins"]
        RemoteRepo["GitHub Repository<br/>lmparppei/BeatPlugins<br/>Beat Plugins.json"]
    end
    
    subgraph "Management Layer"
        PluginManager["BeatPluginManager<br/>Singleton<br/>Discovery & Installation"]
        PluginInfo["BeatPluginInfo Objects<br/>Metadata Cache"]
        PluginData["BeatPluginData<br/>Script & Files"]
    end
    
    subgraph "Per-Document Layer"
        PluginAgent["BeatPluginAgent<br/>Document-specific<br/>Plugin Registry"]
        Document["Document<br/>BeatEditorDelegate"]
    end
    
    subgraph "Execution Layer"
        PluginInstance["BeatPlugin Instance<br/>JavaScript Bridge"]
        VM["JSVirtualMachine<br/>Isolated Context"]
        Context["JSContext<br/>Beat API Exposure"]
    end
    
    subgraph "UI Layer"
        HTMLPanel["BeatPluginHTMLPanel<br/>Modal HTML View"]
        HTMLWindow["BeatPluginHTMLWindow<br/>Floating HTML Window"]
        Container["BeatPluginContainerView<br/>Embedded Plugin View"]
        WebView["BeatPluginWebView<br/>WKWebView + Bridge"]
    end
    
    AppBundle --> PluginManager
    UserPlugins --> PluginManager
    RemoteRepo --> PluginManager
    
    PluginManager --> PluginInfo
    PluginInfo --> PluginData
    
    Document --> PluginAgent
    PluginAgent --> PluginInstance
    PluginManager --> PluginData
    PluginData --> PluginInstance
    
    PluginInstance --> VM
    VM --> Context
    
    PluginInstance --> HTMLPanel
    PluginInstance --> HTMLWindow
    PluginInstance --> Container
    HTMLPanel --> WebView
    HTMLWindow --> WebView
    Container --> WebView
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:1-426](), [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.h:1-106]()

**Key Design Principles:**

| Principle | Implementation | Benefit |
|-----------|---------------|---------|
| **Isolation** | Each plugin runs in its own `JSVirtualMachine` | Prevents plugins from interfering with each other; crashes contained |
| **Protocol-Based API** | `BeatPluginExports` protocol defines JS API | Type-safe bridge between Objective-C and JavaScript |
| **Per-Document Instances** | `BeatPluginAgent` manages plugins per document | Plugins can maintain document-specific state |
| **Cross-Platform UI** | `BeatHTMLView` protocol abstracts platform differences | Single plugin works on macOS and iOS |
| **Security Boundary** | Plugins access documents through `BeatEditorDelegate` | Limited API surface prevents malicious operations |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:113-133](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:26-37]()

---

## Plugin Management

### BeatPluginManager

`BeatPluginManager` is a singleton responsible for discovering, cataloging, and installing plugins from multiple sources. It maintains a registry of all available plugins and handles updates from the remote repository.

**Plugin Discovery Flow**

```mermaid
flowchart TD
    Start["BeatPluginManager.init"]
    
    Start --> LoadLocal["loadPlugins<br/>Scan Local Sources"]
    
    LoadLocal --> ScanBundle["Scan App Bundle<br/>Built-in .beatPlugin files"]
    LoadLocal --> ScanUser["Scan User Directory<br/>~/Library/.../Beat/Plugins"]
    LoadLocal --> ScanStyles["Scan Styles Directory<br/>~/Library/.../Beat/Styles"]
    
    ScanBundle --> CreateInfo["Create BeatPluginInfo<br/>Parse Metadata"]
    ScanUser --> CreateInfo
    ScanStyles --> CreateInfo
    
    CreateInfo --> CheckFolder{"Plugin is<br/>Folder?"}
    
    CheckFolder -->|Yes| FindMain["Find Main Script<br/>plugin.js or Name.js"]
    CheckFolder -->|No| ParseScript["Parse Script File<br/>Extract Metadata"]
    
    FindMain --> ParseScript
    
    ParseScript --> ExtractMeta["Extract from Comments<br/>Version, Description, Type"]
    ExtractMeta --> CheckCompat["Check Compatibility<br/>Beat Version"]
    
    CheckCompat --> StoreLocal["Store in _plugins<br/>Dictionary"]
    
    StoreLocal --> CheckUpdate{"Check for<br/>Updates?"}
    
    CheckUpdate -->|Yes| FetchRemote["Fetch GitHub JSON<br/>getPluginLibraryWithCallback"]
    CheckUpdate -->|No| Done["Available Plugins Ready"]
    
    FetchRemote --> CompareVersions["Compare Versions<br/>Mark Updates Available"]
    CompareVersions --> Done
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:325-337](), [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:577-605]()

**BeatPluginInfo Structure**

`BeatPluginInfo` objects encapsulate all metadata about a plugin:

| Property | Type | Description |
|----------|------|-------------|
| `name` | `NSString*` | Plugin identifier (filename without extension) |
| `type` | `BeatPluginType` | Tool, Import, Export, Standalone, Internal, or Style |
| `version` | `NSString*` | Version string (compared for updates) |
| `installed` | `BOOL` | Whether plugin is locally available |
| `compatible` | `BOOL` | Whether plugin works with current Beat version |
| `localURL` | `NSURL*` | Path to plugin file or folder |
| `bundleURL` | `NSURL*` | Path to plugin bundle (if folder-based) |
| `updateAvailable` | `NSString*` | New version number if update exists |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.h:23-46]()

**Plugin Metadata Extraction**

Plugin metadata is extracted from specially-formatted comments in the JavaScript file:

```javascript
/*
Version: 1.2.3
Copyright: Author Name
Description: Brief description of plugin functionality
Type: tool
Image: screenshot.png
Compatibility: 1.5.0+
<Description>
    <p>Detailed HTML description</p>
</Description>
*/
```

The manager uses regex patterns to parse these fields from the script:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:138-188]()

**Plugin Download and Installation**

Remote plugins are downloaded from the GitHub repository and installed into the user directory:

```mermaid
sequenceDiagram
    participant UI as Plugin Library UI
    participant PM as BeatPluginManager
    participant Net as NSURLSession
    participant FS as FileManager
    participant UZK as UnzipKit
    
    UI->>PM: downloadPlugin(name, callback)
    PM->>Net: Download .zip from GitHub
    Net-->>PM: Data
    PM->>FS: Write to temp file
    PM->>UZK: extractFilesTo(pluginFolder)
    UZK->>FS: Extract files
    FS-->>PM: Success
    PM->>PM: loadPlugins() (refresh)
    PM->>UI: callback(pluginName)
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:660-729]()

### BeatPluginAgent

Each document maintains its own `BeatPluginAgent` to manage plugin instances specific to that document. This allows plugins to maintain per-document state and ensures proper cleanup when documents close.

**Per-Document Plugin Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Registered: runPluginWithName()
    
    Registered --> Creating: Load plugin data
    Creating --> Running: Execute script
    
    Running --> Resident: makeResident()
    Running --> Terminated: end()
    
    Resident --> Running: Document active
    Resident --> Paused: Document inactive
    Paused --> Running: Document active again
    
    Resident --> Terminated: forceEnd() or document closes
    Terminated --> [*]
    
    note right of Registered
        Plugin name stored in
        _registeredPlugins dictionary
    end note
    
    note right of Running
        Plugin instance in
        _runningPlugins dictionary
    end note
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginAgent.m:1-192]()

The agent maintains two dictionaries:
- **`runningPlugins`**: Currently active plugin instances `[pluginName: BeatPlugin]`
- **`registeredPlugins`**: Resident plugins that should persist `[pluginName: BeatPlugin]`

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginAgent.h:1-38]()

---

## JavaScript Execution Environment

### BeatPlugin Instance

Each `BeatPlugin` instance represents a single executing plugin with its own isolated JavaScript context. The instance bridges between JavaScript and native code through the `BeatPluginExports` protocol.

**Plugin Initialization and VM Setup**

```mermaid
sequenceDiagram
    participant Agent as BeatPluginAgent
    participant Plugin as BeatPlugin
    participant VM as JSVirtualMachine
    participant Context as JSContext
    participant Delegate as BeatEditorDelegate
    
    Agent->>Plugin: withName(name, delegate)
    Plugin->>Plugin: init()
    Plugin->>VM: alloc initWithVM
    Plugin->>Context: initWithVirtualMachine(vm)
    Plugin->>Context: setExceptionHandler
    Plugin->>Plugin: setupRequire()
    Plugin->>Context: setObject(self, "Beat")
    Plugin->>Agent: Load plugin script
    Agent-->>Plugin: BeatPluginData
    Plugin->>Context: evaluateScript(script)
    Context->>Plugin: Invoke JS functions
    Plugin->>Delegate: Access document via protocol
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:78-121](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:123-133]()

**JavaScript API Surface**

The `BeatPluginExports` protocol defines the API available to JavaScript:

| Category | Methods | Description |
|----------|---------|-------------|
| **Plugin Control** | `end()`, `restart()`, `makeResident()` | Lifecycle management |
| **Document Access** | `getText()`, `setText()`, `getHTML()` | Content manipulation (via delegate) |
| **Editor State** | `selectedRange()`, `getCursorPosition()` | Selection and cursor |
| **Parsing** | `parse()`, `lines()`, `scenes()` | Access parsed document structure |
| **Settings** | `getDocumentSetting()`, `setDocumentSetting()` | Persistent configuration |
| **UI Creation** | `htmlPanel()`, `htmlWindow()`, `modal()` | Display user interfaces |
| **Listeners** | `onTextChange()`, `onSelectionChange()` | Event callbacks |
| **Pagination** | `pagination()`, `currentPagination()` | Page layout access |
| **Utilities** | `log()`, `localize()`, `screen()` | Helper functions |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:71-225]()

**Require System for Module Loading**

Plugins can import additional JavaScript modules using a `require()` function, similar to Node.js:

```javascript
// Load module from plugin bundle
require('helpers.js');

// Load Beat-bundled library
require('moment'); // Loads moment.js from app bundle
```

Implementation creates a closure in JavaScript context that resolves paths relative to the plugin bundle:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:159-199]()

**Error Handling and Console Integration**

JavaScript exceptions are caught and logged to `BeatConsole`:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:138-153]()

### Plugin Categories and Extensions

The `BeatPlugin` class is organized into multiple Objective-C categories to separate concerns:

| Category | Purpose | Key Methods |
|----------|---------|-------------|
| **BeatPlugin+Editor** | Text manipulation | `addString()`, `replaceRange()`, `scroll()` |
| **BeatPlugin+Parser** | Parsing access | `getCurrentParser()`, `parse()` |
| **BeatPlugin+HTMLViews** | HTML UI creation | `htmlPanel()`, `htmlWindow()` |
| **BeatPlugin+Modals** | Native dialogs | `alert()`, `confirm()`, `prompt()` |
| **BeatPlugin+Listeners** | Event subscriptions | `onTextChange()`, `onSceneIndexUpdate()` |
| **BeatPlugin+Windows** | Window management | Window creation, positioning |
| **BeatPlugin+Menus** | Menu items | `addMenuItem()`, `clearMenus()` |
| **BeatPlugin+Timer** | Scheduled tasks | `setTimer()`, `setTimeout()` |
| **BeatPlugin+FileIO** | File operations | `openFile()`, `saveFile()` |
| **BeatPlugin+Printing** | Print functions | `printHTML()`, `printPDF()` |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:21-45]()

---

## Plugin UI System

Plugins can create user interfaces through three primary mechanisms: HTML panels/windows, native modals, and embedded container views. All HTML-based UIs use `WKWebView` with a JavaScript-to-native message passing bridge.

### HTML Panel and Window Architecture

**Component Hierarchy**

```mermaid
graph TB
    BeatPlugin["BeatPlugin Instance<br/>Owns UI Components"]
    
    subgraph "macOS UI"
        HTMLPanel["BeatPluginHTMLPanel<br/>NSPanel (Modal)"]
        HTMLWindow["BeatPluginHTMLWindow<br/>NSWindow (Floating)"]
    end
    
    subgraph "iOS UI"
        HTMLViewController["BeatPluginHTMLViewController<br/>UIViewController"]
    end
    
    subgraph "Shared Components"
        WebView["BeatPluginWebView<br/>WKWebView + Bridge"]
        Template["BeatPluginHTMLTemplate<br/>Injects Beat API"]
    end
    
    BeatPlugin --> HTMLPanel
    BeatPlugin --> HTMLWindow
    BeatPlugin --> HTMLViewController
    
    HTMLPanel --> WebView
    HTMLWindow --> WebView
    HTMLViewController --> WebView
    
    WebView --> Template
    
    Template --> InjectedJS["Injected JavaScript<br/>• sendBeatData()<br/>• window.Beat.call()<br/>• window.Beat.log()"]
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:38-91](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift:15-116]()

**BeatPluginWebView - JavaScript Bridge**

`BeatPluginWebView` extends `WKWebView` with message handlers that enable bidirectional communication:

| Message Handler | Direction | Purpose |
|-----------------|-----------|---------|
| `call` | JS → Native | Execute Beat API method and discard result |
| `callAndWait` | JS → Native | Execute Beat API method and return result to JS |
| `sendData` | JS → Native | Send form data from HTML panel |
| `log` | JS → Native | Write to Beat console |

Implementation registers these handlers with `WKUserContentController`:

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:48-76]()

**HTML Template Injection**

When a plugin displays HTML, `BeatPluginHTMLTemplate` wraps the content with Beat-specific JavaScript:

```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <!-- User-provided headers -->
    <script>
        // Beat API bridge functions
        window.Beat = {
            call: function(method, ...args) { 
                webkit.messageHandlers.call.postMessage([method, args]);
            },
            log: function(msg) {
                webkit.messageHandlers.log.postMessage(msg);
            }
        };
        
        function sendBeatData() {
            // Collect form inputs and send to native side
            webkit.messageHandlers.sendData.postMessage(data);
        }
    </script>
</head>
<body>
    <!-- User-provided content -->
</body>
</html>
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginHTMLTemplate.swift:1-100]()

**Platform-Specific Panel Implementations**

On **macOS**, `BeatPluginHTMLPanel` presents as a modal sheet:

```mermaid
sequenceDiagram
    participant Plugin as BeatPlugin
    participant Panel as BeatPluginHTMLPanel
    participant Window as Document Window
    participant WebView as BeatPluginWebView
    
    Plugin->>Panel: init(html, width, height)
    Panel->>WebView: create(html, host)
    WebView->>WebView: setHTML (inject template)
    Panel->>Panel: Add OK/Cancel buttons
    Plugin->>Window: beginSheet(panel)
    Window-->>Panel: Display as modal sheet
    
    Note over Panel: User interacts with HTML
    
    Panel->>WebView: sendBeatData() (JS)
    WebView->>Plugin: WKScriptMessageHandler
    Plugin->>Plugin: Process data
    Plugin->>Panel: closePanel()
    Panel->>Window: endSheet()
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift:22-116]()

On **iOS**, `BeatPluginHTMLViewController` presents modally or in a navigation stack:

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift:10-81]()

### Container Views

`BeatPluginContainerView` allows plugins to be embedded directly into the application UI (e.g., in sidebars or split views).

**Container Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> IBOutlet: Created in XIB/Storyboard
    IBOutlet --> Setup: awakeFromNib()
    Setup --> LoadPlugin: load()
    LoadPlugin --> DisplayHTML: setupWebView()
    DisplayHTML --> Running
    
    Running --> Hidden: containerViewDidHide()
    Hidden --> Running: viewWillDraw()
    
    Running --> Unload: deinit
    Unload --> [*]
    
    note right of Setup
        Creates BeatPlugin instance
        Registers with document
    end note
    
    note right of DisplayHTML
        Creates BeatPluginWebView
        Loads plugin script
    end note
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift:44-187]()

Container views conform to the `BeatPluginContainer` protocol, which extends `BeatHTMLView` with container-specific methods:

| Property/Method | Purpose |
|-----------------|---------|
| `pluginName` | Name of plugin to load |
| `pluginOptions` | Configuration dictionary |
| `displayed` | Whether container is currently visible |
| `onViewWillDraw` | JavaScript callback when shown |
| `onViewDidHide` | JavaScript callback when hidden |
| `load()` | Loads and starts the plugin |
| `unload()` | Cleans up plugin and web view |

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift:29-42]()

---

## Plugin Types and Use Cases

Plugins are categorized by type, which determines their behavior and integration points:

| Type | Enum Value | Description | Activation | Example Use Cases |
|------|-----------|-------------|------------|-------------------|
| **Tool** | `ToolPlugin` | One-shot operations | Menu item | Statistics, formatting, scene renumbering |
| **Import** | `ImportPlugin` | File format converters | Import menu | FDX import, Highland converter |
| **Export** | `ExportPlugin` | Custom export formats | Export menu | Screenplay Markdown, custom PDF styles |
| **Standalone** | `StandalonePlugin` | Independent utilities | Menu item, no document required | Plugin manager, settings editor |
| **Resident** | (via `makeResident()`) | Background services | Runs continuously | Auto-save, live preview, sync services |
| **Style** | `StylePlugin` | CSS-like formatting | Applied to document | Custom fonts, color schemes |
| **Internal** | `InternalPlugin` | Built-in extensions | Not user-visible | Core features implemented as plugins |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.h:14-21](), [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:174-187]()

**Plugin Type Detection**

The type is determined by the `Type:` field in plugin comments. If omitted, defaults to `ToolPlugin`:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:174-187]()

**Resident Plugins**

Tool plugins typically run and terminate immediately. To keep a plugin alive in the background, call `Beat.makeResident()`:

```javascript
Beat.makeResident(); // Plugin stays loaded until document closes

Beat.onTextChange(function(change) {
    // React to every text modification
});
```

Resident plugins are stored in `BeatPluginAgent._registeredPlugins` and automatically reloaded when documents reopen (if `restorable = true`):

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:393-398]()

**Import/Export Plugin Flow**

Import and export plugins register callbacks rather than executing immediately:

```javascript
// Export plugin
Beat.registerExportCallback(["md"], function(path) {
    // Called when user chooses to export to .md
    let screenplay = Beat.lines();
    let markdown = convertToMarkdown(screenplay);
    Beat.writeToFile(path, markdown);
});

// Import plugin
Beat.registerImportCallback(["fountain", "fadein"], function(path) {
    let content = Beat.readFromFile(path);
    let converted = convertToFountain(content);
    Beat.newDocument(converted);
});
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:376-402]()

---

## Event System and Listeners

Plugins can subscribe to document events through listener methods. Each listener is a `JSValue` callback stored in the plugin instance.

**Available Listeners**

| Listener Method | Trigger Condition | Arguments Passed |
|-----------------|-------------------|------------------|
| `onTextChange(callback)` | Text modified in editor | `{ string, indices, newText }` |
| `onSelectionChange(callback)` | Cursor or selection moved | `{ position, length }` |
| `onOutlineChange(callback)` | Document structure changed | `[scenes]` |
| `onSceneIndexUpdate(callback)` | Scene numbering recalculated | `[scenes]` |
| `onPreviewFinish(callback)` | Pagination completed | `pagination` object |
| `documentDidBecomeMain(callback)` | Document becomes active | None |
| `documentDidSave(callback)` | Document saved to disk | None |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:399-408]()

**Listener Implementation Pattern**

Listeners are disabled by default to avoid performance overhead. Setting a listener enables it:

```javascript
Beat.onTextChange(function(change) {
    // change.string: full text
    // change.indices: changed line indices
    // change.newText: inserted/modified text
    console.log("Text changed at lines:", change.indices);
});
```

On the native side, the document controller checks for registered listeners and invokes them:

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin API extensions/BeatPlugin+Listeners.m:1-150]()

**Disabling Listeners**

Plugins can temporarily disable listeners to avoid recursive calls:

```javascript
Beat.onTextChangeDisabled = true;
Beat.setText("New content"); // Won't trigger onTextChange
Beat.onTextChangeDisabled = false;
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:119-124]()

---

## Cross-Platform Considerations

The plugin framework is designed to work on both macOS and iOS with minimal platform-specific code.

**Platform Abstraction Strategy**

| Component | macOS | iOS | Abstraction Method |
|-----------|-------|-----|-------------------|
| **HTML Panels** | `BeatPluginHTMLPanel` (NSPanel) | `BeatPluginHTMLViewController` (UIViewController) | `BeatHTMLView` protocol |
| **Windows** | `BeatPluginHTMLWindow` (NSWindow) | Not available | Conditional compilation |
| **Containers** | `BeatPluginContainerView` (NSView) | `BeatPluginContainerView` (UIView) | `BeatPluginContainer` protocol |
| **Menus** | `NSMenuItem` | Not available | Conditional compilation |
| **File Dialogs** | `NSSavePanel`/`NSOpenPanel` | `UIDocumentPickerViewController` | Different implementations |

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:12-19](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift:189-267]()

**Conditional Compilation Blocks**

Platform-specific features are wrapped in `#if TARGET_OS_OSX` or `#if TARGET_OS_IOS` blocks:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:48-52]()

**Platform Detection in JavaScript**

Plugins can detect the platform at runtime:

```javascript
if (Beat.iOS()) {
    // iOS-specific behavior
} else if (Beat.macOS()) {
    // macOS-specific behavior
}
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:802-820]()

---

## Development Tools

### BeatConsole

`BeatConsole` is a singleton REPL (Read-Eval-Print Loop) for plugin development and debugging. It creates a minimal resident plugin called "Console" that executes arbitrary JavaScript in the context of the active document.

**Console Architecture**

```mermaid
graph TB
    Console["BeatConsole<br/>Singleton Panel"]
    TextField["NSTextField<br/>Command Input"]
    TextView["NSTextView<br/>Output Log"]
    
    Documents["Open Documents<br/>NSDocumentController"]
    CurrentDoc["Current Document<br/>BeatEditorDelegate"]
    ConsolePlugin["Console Plugin<br/>Resident BeatPlugin"]
    JSContext["JSContext<br/>Document Context"]
    
    Console --> TextField
    Console --> TextView
    Console --> Documents
    Documents --> CurrentDoc
    
    CurrentDoc --> ConsolePlugin
    ConsolePlugin --> JSContext
    
    TextField -->|runCommand:| Console
    Console -->|call:| ConsolePlugin
    ConsolePlugin -->|evaluateScript:| JSContext
    JSContext -->|return value| Console
    Console -->|log| TextView
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m:1-394]()

**Console Plugin Creation**

When a document becomes active in the console, a minimal plugin is created:

Sources: [Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m:304-316]()

**Logging from Plugins**

All plugins can write to the console using `Beat.log()`:

```javascript
Beat.log("Debug message");
Beat.log({ key: "value", array: [1, 2, 3] });
```

The console maintains separate log buffers for each document:

Sources: [Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m:112-165]()

**Error Reporting**

JavaScript exceptions are automatically logged to the console with stack traces:

Sources: [Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m:167-203]()

---

## Plugin Lifecycle and Memory Management

**Complete Plugin Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Discovery: BeatPluginManager.loadPlugins()
    Discovery --> Metadata: Create BeatPluginInfo
    Metadata --> Available: Add to availablePlugins
    
    Available --> Requested: User selects plugin
    Requested --> DataLoading: Create BeatPluginData
    DataLoading --> Instantiation: BeatPlugin.withName()
    
    Instantiation --> VMSetup: Create JSVirtualMachine
    VMSetup --> ContextSetup: Create JSContext
    ContextSetup --> APIExposure: Set Beat object
    APIExposure --> ScriptExecution: evaluateScript()
    
    ScriptExecution --> ActiveOneShot: Tool Plugin
    ScriptExecution --> ActiveResident: Resident Plugin
    ScriptExecution --> CallbackRegistered: Import/Export Plugin
    
    ActiveOneShot --> Cleanup: No UI, no callbacks
    CallbackRegistered --> Cleanup: Callback stored
    
    ActiveResident --> BackgroundActive: Running in background
    BackgroundActive --> BackgroundActive: Event callbacks
    BackgroundActive --> Cleanup: forceEnd() or doc close
    
    Cleanup --> WindowCleanup: Close all windows
    WindowCleanup --> TimerCleanup: Invalidate timers
    TimerCleanup --> ListenerCleanup: Clear callbacks
    ListenerCleanup --> VMDestroy: Nullify VM & Context
    VMDestroy --> Deregistration: Remove from agent
    Deregistration --> [*]
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:323-365]()

**Memory Management Rules**

| Scenario | Cleanup Trigger | Actions |
|----------|----------------|---------|
| **One-shot tool** | Script completes, no UI/callbacks | Immediate `end()` |
| **Modal panel** | Panel closed | Wait for callback, then `end()` |
| **Floating window** | Window closed | Run callback, `end()` unless `stayInMemory` |
| **Resident plugin** | `forceEnd()` or document closes | Stop timers, clear listeners, `end()` |
| **Callback pending** | `end()` called while callback running | Set `terminateAfterCallback`, wait for completion |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:236-241](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:367-384]()

**Callback Management**

Plugins track outstanding callbacks to prevent premature termination:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:367-384]()

**Timer Cleanup**

All `BeatPluginTimer` instances are tracked and invalidated on plugin termination:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:309-319]()

---

## Summary

The BeatPlugins framework provides a complete extensibility architecture built on JavaScriptCore and WKWebKit. Key characteristics include:

- **Isolated execution**: Each plugin runs in its own `JSVirtualMachine` with separate `JSContext`
- **Protocol-based bridge**: `BeatPluginExports` and `BeatEditorDelegate` define clean API boundaries
- **Flexible UI**: HTML panels, floating windows, and embedded containers via `WKWebView`
- **Per-document scope**: `BeatPluginAgent` manages document-specific plugin instances
- **Remote management**: Automatic discovery and updates from GitHub repository
- **Cross-platform**: Works on macOS and iOS with minimal conditional code
- **Event-driven**: Listener system for text changes, selection, pagination, and document lifecycle

The framework balances power and safety—plugins have extensive access to document content and UI presentation, but execute in sandboxed contexts with controlled API exposure.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo ReClassNET/ReClass.NET · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Forms/MainForm.Designer.cs](ReClass.NET/Forms/MainForm.Designer.cs)
- [ReClass.NET/Forms/MainForm.Functions.cs](ReClass.NET/Forms/MainForm.Functions.cs)
- [ReClass.NET/Forms/MainForm.cs](ReClass.NET/Forms/MainForm.cs)
- [ReClass.NET/Forms/SettingsForm.Designer.cs](ReClass.NET/Forms/SettingsForm.Designer.cs)
- [ReClass.NET/Forms/SettingsForm.cs](ReClass.NET/Forms/SettingsForm.cs)
- [ReClass.NET/Program.cs](ReClass.NET/Program.cs)
- [ReClass.NET/UI/DpiUtil.cs](ReClass.NET/UI/DpiUtil.cs)
- [ReClass.NET/UI/LinkedWindowFeatures.cs](ReClass.NET/UI/LinkedWindowFeatures.cs)
- [ReClass.NET_Tests/UI/DpiUtilTest.cs](ReClass.NET_Tests/UI/DpiUtilTest.cs)

</details>



This page provides an overview of the ReClass.NET user interface layer: the forms, controls, and supporting infrastructure that make up the application's visible surface. It covers `MainForm` as the top-level orchestrator, `MemoryViewControl` as the primary editing surface, `ProjectView` as the class/enum tree, `SettingsForm` for configuration, and the cross-window utility classes `LinkedWindowFeatures` and `DpiUtil`.

For startup sequencing and the `Program` class, see page [4.1](#4.1). For `MainForm` internals and menu handlers in depth, see page [4.2](#4.2). For `MemoryViewControl`'s rendering pipeline and HotSpot system, see page [4.3](#4.3). For the memory scanner UI, see page [4.4](#4.4). For enum management dialogs, see page [4.5](#4.5).

---

## Application Layout

`MainForm` is the root Windows Form. It owns two child panels inside a `SplitContainer`:

- **Left panel** — `ProjectView` control, showing the class and enum tree for the current project.
- **Right panel** — `MemoryViewControl`, the scrollable, rendered view of a selected `ClassNode`'s memory fields.

Above these panels sit a `MenuStrip` and a `ToolStrip`. Below them is a `StatusStrip` with two labels: `processInfoToolStripStatusLabel` (current attached process) and `infoToolStripStatusLabel` (async task status such as symbol loading progress).

**Figure: MainForm Layout**

```mermaid
graph TD
    MF["MainForm (IconForm)"]
    MS["mainMenuStrip (MenuStrip)"]
    TS["toolStrip (ToolStrip)"]
    SC["splitContainer (SplitContainer)"]
    PV["projectView (ProjectView)"]
    MVC["memoryViewControl (MemoryViewControl)"]
    SS["statusStrip (StatusStrip)"]
    P1["processInfoToolStripStatusLabel"]
    P2["infoToolStripStatusLabel"]

    MF --> MS
    MF --> TS
    MF --> SC
    MF --> SS
    SC --> PV
    SC --> MVC
    SS --> P1
    SS --> P2
```

Sources: [ReClass.NET/Forms/MainForm.Designer.cs:192-210](), [ReClass.NET/Forms/MainForm.Designer.cs:129-131]()

---

## Key Forms

The following table catalogs all modal and modeless forms in the application, along with the code location where they are instantiated from `MainForm`.

| Form Class | Type | Purpose | Opened from |
|---|---|---|---|
| `SettingsForm` | Modal | Application settings (display, colors, C++ type names) | `settingsToolStripMenuItem_Click` |
| `ProcessBrowserForm` | Modal | Browse and select a running process | `attachToProcessToolStripSplitButton_ButtonClick` |
| `ScannerForm` | Modeless | Memory scanner | `memorySearcherToolStripMenuItem_Click` |
| `ProcessInfoForm` | Modeless | Raw memory viewer for a process | `memoryViewerToolStripMenuItem_Click` |
| `NamedAddressesForm` | Modeless | Named address management | `namedAddressesToolStripMenuItem_Click` |
| `CodeForm` | Modeless | C++ / C# code generation output | `ShowCodeGeneratorForm` |
| `PluginForm` | Modal | Plugin manager | `pluginsToolStripButton_Click` |
| `ClassSelectionForm` | Modal | Choose a `ClassNode` from the project | `memoryViewControl_ChangeClassTypeClick` |
| `EnumSelectionForm` | Modal | Choose an `EnumDescription` | `memoryViewControl_ChangeEnumTypeClick` |
| `EnumListForm` / `EnumEditorForm` | Modal | Edit enum definitions | `editEnumsToolStripMenuItem_Click` |
| `InputBytesForm` | Modal | Enter a byte count for add/insert operations | `AskAddOrInsertBytes` |
| `AboutForm` | Modal | Application about dialog | `aboutToolStripMenuItem_Click` |

Sources: [ReClass.NET/Forms/MainForm.cs:323-427](), [ReClass.NET/Forms/MainForm.Functions.cs:24-45]()

---

## Component Relationships

**Figure: MainForm and its principal collaborators**

```mermaid
graph LR
    Program["Program (static)"]
    RemoteProcess["RemoteProcess"]
    Settings["Settings"]
    MainForm["MainForm"]
    ProjectView["ProjectView"]
    MVC["MemoryViewControl"]
    PluginManager["PluginManager"]
    RCProject["ReClassNetProject"]
    LinkedWF["LinkedWindowFeatures (static)"]
    GlobalWM["GlobalWindowManager (static)"]

    Program --> RemoteProcess
    Program --> Settings
    Program --> MainForm
    MainForm --> ProjectView
    MainForm --> MVC
    MainForm --> PluginManager
    MainForm --> RCProject
    MainForm --> LinkedWF
    MainForm --> GlobalWM
    LinkedWF --> Program
```

Sources: [ReClass.NET/Forms/MainForm.cs:28-98](), [ReClass.NET/Program.cs:19-100](), [ReClass.NET/UI/LinkedWindowFeatures.cs:1-133]()

---

## MainForm as Orchestrator

`MainForm` acts as the central coordinator for all UI activity. It does not directly read memory or mutate nodes — instead it delegates to the appropriate subsystems and wires events together.

### Key Properties

| Property | Type | Role |
|---|---|---|
| `CurrentProject` | `ReClassNetProject` | The active project; classes and enums come from here |
| `CurrentClassNode` | `ClassNode` | The class whose fields are rendered in `MemoryViewControl` |
| `ProjectView` | `ProjectView` | Exposes the left-panel tree control to external callers |
| `MainMenu` | `MenuStrip` | Exposes the menu bar so plugins can add items |

Sources: [ReClass.NET/Forms/MainForm.cs:33-60]()

### Process Update Timer

A `System.Windows.Forms.Timer` named `processUpdateTimer` fires every 5000 ms. Its tick handler calls `Program.RemoteProcess.UpdateProcessInformationsAsync()` to refresh module and section data, but only if the previous task has completed.

Sources: [ReClass.NET/Forms/MainForm.Designer.cs:186-188](), [ReClass.NET/Forms/MainForm.cs:786-794]()

### SetProject

`SetProject(ReClassNetProject)` wires event handlers so that when `ClassNode.ClassCreated` fires, the new class is added to `currentProject`. It also populates `ProjectView` with all existing classes and enums, and sets `CurrentClassNode` to the first class in the project.

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:76-116]()

### AttachToProcess

`AttachToProcess(ProcessInfo)` calls `RemoteProcess.Close()`, then `RemoteProcess.Open(info)`, and immediately calls `UpdateProcessInformations()` synchronously. The process name is saved to `Program.Settings.LastProcess` for the re-attach shortcut.

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:62-72]()

### ReplaceSelectedNodesWithType

`ReplaceSelectedNodesWithType(Type)` is the entry point for the toolbar node-type buttons. It groups selected `HotSpot`s by their parent container and by contiguous offset ranges, then replaces each with a new instance of the requested type using `BaseContainerNode.ReplaceChildNode`.

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:283-344]()

---

## General Interaction Model

**Figure: User action flow from toolbar click to MemoryViewControl update**

```mermaid
sequenceDiagram
    participant User
    participant ToolStrip
    participant MainForm
    participant MemoryViewControl
    participant BaseContainerNode

    User->>ToolStrip: "Click node type button"
    ToolStrip->>MainForm: "ReplaceSelectedNodesWithType(type)"
    MainForm->>MemoryViewControl: "GetSelectedNodes()"
    MemoryViewControl-->>MainForm: "List<SelectedNodeInfo>"
    MainForm->>BaseContainerNode: "ReplaceChildNode(oldNode, newNode)"
    MainForm->>MemoryViewControl: "ClearSelection() / SetSelectedNodes()"
    MemoryViewControl->>MemoryViewControl: "Invalidate()"
```

Sources: [ReClass.NET/Forms/MainForm.Functions.cs:283-344](), [ReClass.NET/Forms/MainForm.cs:786-794]()

### Node Context Menu

Right-clicking in `MemoryViewControl` opens `selectedNodeContextMenuStrip`. Its `Opening` handler (`selectedNodeContextMenuStrip_Opening`) evaluates the current selection and enables or disables menu items based on node type. Key conditions:

- `addBytesToolStripMenuItem` — enabled when the node has a parent container, or is itself a container.
- `changeTypeToolStripMenuItem` — enabled when at least one non-`ClassNode` is selected.
- `createClassFromNodesToolStripMenuItem` — enabled when selected nodes are non-class and share a `ClassNode` parent.
- `searchForEqualValuesToolStripMenuItem` — enabled only for a single selected node of a numeric or text type.
- `pasteNodesToolStripMenuItem` — enabled for a single selection and when `ReClassClipboard.ContainsNodes` is true.

Sources: [ReClass.NET/Forms/MainForm.cs:467-519]()

### DrawContext Handoff

When `MemoryViewControl` needs to render, it raises `DrawContextRequested`. `MainForm` handles this event (`memoryViewControl_DrawContextRequested`) by:

1. Computing `classNode.MemorySize` and sizing `memoryViewBuffer` accordingly.
2. Parsing `classNode.AddressFormula` via `Program.RemoteProcess.ParseAddress`.
3. Calling `memoryViewBuffer.UpdateFrom(process, address)` to fill the buffer from live process memory.
4. Populating `DrawContextRequestEventArgs` with `Settings`, `IconProvider`, `Process`, `Memory`, `Node`, and `BaseAddress`.

Sources: [ReClass.NET/Forms/MainForm.cs:1026-1053]()

---

## ProjectView Integration

`ProjectView` is the tree control in the left panel. It displays `ClassNode` and `EnumDescription` entries from the current project. When the user selects a class, `SelectionChanged` fires and `MainForm.classesView_ClassSelected` sets `CurrentClassNode`, which resets `MemoryViewControl` and triggers a redraw.

Project context menus on the class list and individual classes are separate strips:

- `projectClassesContextMenuStrip` — right-click on the classes section header: hierarchy view toggle, expand/collapse all, add new class.
- `projectClassContextMenuStrip` — right-click on an individual class: delete, remove unused, show C++ code.
- `projectEnumsContextMenuStrip` / `projectEnumContextMenuStrip` — similar patterns for enums.

Sources: [ReClass.NET/Forms/MainForm.cs:796-799](), [ReClass.NET/Forms/MainForm.Designer.cs:199-358]()

---

## SettingsForm

`SettingsForm` is a tabbed modal dialog bound directly to `Program.Settings` and `CurrentProject.TypeMapping` via `DataBindings`.

| Tab | Backing Object | Key Settings |
|---|---|---|
| **General** | `Settings` | `StayOnTop`, `ShowNodeAddress`, `ShowNodeOffset`, `ShowNodeText`, `HighlightChangedValues`, comment toggles (`ShowCommentFloat`, `ShowCommentInteger`, etc.), `RunAsAdmin`, `RandomizeWindowTitle` |
| **Colors** | `Settings` | `BackgroundColor`, per-element colors (`SelectedColor`, `HiddenColor`, `AddressColor`, `OffsetColor`, `HexColor`, `TypeColor`, `NameColor`, `ValueColor`, etc.) |
| **C++ Types** | `CppTypeMapping` | Type name strings for `TypeBool`, `TypeInt8`…`TypeInt64`, `TypeFloat`, `TypeDouble`, vector/matrix types, text types, `TypeFunctionPtr` |

All bindings use `DataSourceUpdateMode.OnPropertyChanged` so changes apply immediately without a separate "OK" button. The `StayOnTop` checkbox additionally updates `TopMost` on all tracked windows via `GlobalWindowManager`.

Sources: [ReClass.NET/Forms/SettingsForm.cs:80-155]()

---

## DpiUtil

`DpiUtil` is a static utility class in `ReClassNET.UI` that handles high-DPI scaling. It is called during `Program.Main` before any forms are created.

| Method | Purpose |
|---|---|
| `ConfigureProcess()` | Calls `NativeMethods.SetProcessDpiAwareness()` to set the process DPI awareness mode |
| `TrySetDpiFromCurrentDesktop()` | Creates a temporary `Graphics` context to read the current desktop DPI and calls `SetDpi` |
| `SetDpi(int x, int y)` | Stores DPI values and computes `scaleX`/`scaleY` as ratios against the default 96 DPI |
| `ScaleIntX(int)` / `ScaleIntY(int)` | Multiply an integer pixel value by the horizontal/vertical scale factor |
| `ScaleImage(Image)` | Returns a scaled `Bitmap`; returns the original if no scaling is needed; uses `NearestNeighbor` for integer multiples and `HighQualityBicubic` otherwise |

The monospace font used throughout the memory view is created at startup using `DpiUtil.ScaleIntX(13)` for the font size and `ScaleIntX(8)` / `ScaleIntY(16)` for the character cell dimensions.

Sources: [ReClass.NET/UI/DpiUtil.cs:1-134](), [ReClass.NET/Program.cs:54-59]()

---

## LinkedWindowFeatures

`LinkedWindowFeatures` is a static helper that coordinates actions spanning multiple windows without tightly coupling the involved forms.

| Method | Purpose |
|---|---|
| `CreateClassAtAddress(IntPtr, bool)` | Creates a new `ClassNode` at the given address, optionally adds default bytes, and selects it in `ProjectView` |
| `CreateDefaultClass()` | Calls `CreateClassAtAddress` using the start of the main module (or `ClassNode.DefaultAddress` if no process is attached) |
| `SetCurrentClassAddress(IntPtr)` | Updates `AddressFormula` on the currently selected class in `ProjectView` |
| `FindWhatInteractsWithAddress(IntPtr, int, bool)` | Attaches the debugger (prompting the user if needed) and starts a hardware breakpoint watch for reads or writes |
| `StartMemoryScan(IScanComparer)` | Finds or creates a `ScannerForm`, maps the comparer type to a `ScanValueType`, and calls `ExcuteScan` |

Sources: [ReClass.NET/UI/LinkedWindowFeatures.cs:1-133]()

---

## GlobalWindowManager

`GlobalWindowManager` (referenced but not shown in the provided files) maintains a list of all open `Form` instances. `MainForm` and `SettingsForm` register and unregister themselves in `OnLoad` / `OnFormClosed`. The `StayOnTop` checkbox in `SettingsForm` iterates over `GlobalWindowManager.Windows` to apply `TopMost` globally.

Sources: [ReClass.NET/Forms/MainForm.cs:104-146](), [ReClass.NET/Forms/SettingsForm.cs:57-68](), [ReClass.NET/Forms/SettingsForm.cs:90-93]()

---

## Subpages

| Page | Coverage |
|---|---|
| [4.1 — Application Startup and Settings](#4.1) | `Program.Main` sequence, `DpiUtil`, `SettingsForm` property binding detail |
| [4.2 — Main Window](#4.2) | `MainForm` menu/toolbar handlers, `SetProject`, `AttachToProcess`, `ReplaceSelectedNodesWithType` in full |
| [4.3 — Memory View Control](#4.3) | `MemoryViewControl` rendering pipeline, HotSpot lifecycle, `HotSpotTextBox`, `NodeTypesBuilder`, `ClassNodeView` |
| [4.4 — Memory Scanner UI](#4.4) | `ScannerForm`, `InputCorrelatorForm`, scan result display |
| [4.5 — Enum Management UI](#4.5) | `EnumEditorForm`, `EnumSelectionForm` |

---


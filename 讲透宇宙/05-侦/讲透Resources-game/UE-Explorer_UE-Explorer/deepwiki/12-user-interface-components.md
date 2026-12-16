<!-- source: DeepWiki mcp.deepwiki.com · repo UE-Explorer/UE-Explorer · page 12 User Interface Components · fetched 2026-11-16 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.resx)

</details>



This page documents the user interface components that comprise the Package Explorer's visual structure. It covers the main layout, navigation panels, tree views, data grids, and toolbars that allow users to browse and inspect Unreal Engine packages. For information about how packages are loaded and initialized, see [Package Loading and Initialization](#4.1). For details on the decompilation system that generates the content displayed in the text editor, see [Decompilation System](#4.3).

## Main Layout Structure

The Package Explorer uses a two-panel split container layout defined in the `UC_PackageExplorer` control:

```mermaid
graph TB
    UC_PackageExplorer["UC_PackageExplorer<br/>Main Container"]
    splitContainer1["splitContainer1<br/>SplitContainer"]
    
    Panel_Main["Panel_Main<br/>Navigation Panel<br/>(Left Side)"]
    Panel_Content["Panel_Content<br/>Content Display Panel<br/>(Right Side)"]
    
    panel1["panel1<br/>Tab Container"]
    panel2["panel2<br/>Toolbar Container"]
    ToolStrip_Main["ToolStrip_Main<br/>Search and Tools"]
    
    panel3["panel3<br/>Content Toolbar"]
    panel4["panel4<br/>Editor Container"]
    ToolStrip_Content["ToolStrip_Content<br/>Navigation Bar"]
    WPFHost["WPFHost<br/>ElementHost"]
    TextEditorPanel["TextEditorPanel<br/>AvalonEdit (WPF)"]
    
    TabControl_General["TabControl_General<br/>Main Tab Control"]
    
    UC_PackageExplorer --> splitContainer1
    splitContainer1 --> Panel_Main
    splitContainer1 --> Panel_Content
    
    Panel_Main --> panel1
    Panel_Main --> panel2
    panel1 --> TabControl_General
    panel2 --> ToolStrip_Main
    
    Panel_Content --> panel3
    Panel_Content --> panel4
    panel3 --> ToolStrip_Content
    panel4 --> WPFHost
    WPFHost --> TextEditorPanel
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:28-105](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:58-92]()

The split container is initialized with `FixedPanel.Panel1`, meaning the left navigation panel has a fixed width while the right content panel resizes. The splitter distance is restored from user settings via `Settings.Default.PackageExplorer_SplitterDistance`.

## Navigation Panel: Tab Control Structure

The left panel contains `TabControl_General`, which organizes package information into six primary tabs:

```mermaid
graph TD
    TabControl_General["TabControl_General"]
    
    TabPage_Package["TabPage_Package<br/>Icon: Package (42)"]
    TabPage_Classes["TabPage_Classes<br/>Icon: UClass (39)"]
    TabPage_Content["TabPage_Content<br/>Icon: Content (18)"]
    TabPage_Deps["TabPage_Deps<br/>Icon: DependancyGraph (44)"]
    TabPage_Chunks["TabPage_Chunks<br/>Icon: Chunks (24)"]
    TabPage_Tables["TabPage_Tables<br/>Icon: Table (19)"]
    
    TabControl_General --> TabPage_Package
    TabControl_General --> TabPage_Classes
    TabControl_General --> TabPage_Content
    TabControl_General --> TabPage_Deps
    TabControl_General --> TabPage_Chunks
    TabControl_General --> TabPage_Tables
    
    PackageMeta["Package Metadata Display"]
    ClassTree["TreeView_Classes"]
    ContentTree["TreeView_Content"]
    DepsTree["TreeView_Deps"]
    ChunksGrid["DataGridView_Chunks"]
    TablesNested["TabControl_Tables<br/>(Nested)"]
    
    TabPage_Package --> PackageMeta
    TabPage_Classes --> ClassTree
    TabPage_Content --> ContentTree
    TabPage_Deps --> DepsTree
    TabPage_Chunks --> ChunksGrid
    TabPage_Tables --> TablesNested
    
    NameTable["TabPage_Names<br/>DataGridView_NameTable"]
    ExportTable["TabPage_Exports<br/>TreeView_Exports"]
    ImportTable["TabPage_Imports<br/>TreeView_Imports"]
    GenTable["TabPage_Generations<br/>DataGridView_GenerationsTable"]
    
    TablesNested --> NameTable
    TablesNested --> ExportTable
    TablesNested --> ImportTable
    TablesNested --> GenTable
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:265-276](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:522-571]()

Tabs use lazy loading—content is populated only when the tab is first selected, triggered by the `TabControl_General_Selecting` event handler at [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:679-715](). Some tabs are conditionally removed if the package lacks corresponding data (e.g., `TabPage_Deps` is removed if there are no imports).

## Package Metadata Display

The **Package** tab displays package header information and flags in a static layout:

| Component | Purpose | Data Source |
|-----------|---------|-------------|
| `Label_GUID` | Package unique identifier | `_UnrealPackage.Summary.Guid` |
| `VersionValue` | Package format version | `_UnrealPackage.Version` |
| `LicenseeValue` | Licensee version number | `_UnrealPackage.LicenseeVersion` |
| `FlagsValue` | Hexadecimal flag representation | `_UnrealPackage.Summary.PackageFlags` |
| `BuildValue` | Detected Unreal build | `_UnrealPackage.Build.Name` |
| `EngineValue` | Engine version (optional) | `_UnrealPackage.Summary.EngineVersion` |
| `CookerValue` | Cooker version (optional) | `_UnrealPackage.Summary.CookerVersion` |
| `FolderValue` | Package folder (optional) | `_UnrealPackage.Summary.FolderName` |
| `DataGridView_Flags` | Individual flag breakdown | Enumerated from `PackageFlags` |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:270-322]()

Two numeric up-down controls (`Num_ObjectIndex`, `Num_NameIndex`) allow users to look up objects and names by index, triggering searches via `Num_ObjectIndex_ValueChanged` and `Num_NameIndex_ValueChanged` handlers.

## TreeView Components

### Classes TreeView

The `TreeView_Classes` displays all `UClass` objects in the package as a filterable tree:

```mermaid
graph LR
    TreeView_Classes["TreeView_Classes"]
    ObjectNode["ObjectNode<br/>Custom TreeNode"]
    UObject["UObject Reference"]
    
    classesFilterTextBox["classesFilterTextBox<br/>Filter Input"]
    checkBoxDeepFiltering["checkBoxDeepFiltering<br/>Deep Filter Toggle"]
    _CheckBox_ToggleHierachy["_CheckBox_ToggleHierachy<br/>Hierarchy Toggle"]
    
    TreeView_Classes --> ObjectNode
    ObjectNode --> UObject
    
    classesFilterTextBox -.->|Filters| TreeView_Classes
    checkBoxDeepFiltering -.->|Recursive Filter| TreeView_Classes
    _CheckBox_ToggleHierachy -.->|Flat/Hierarchy| TreeView_Classes
    
    BeforeExpand["BeforeExpand Event<br/>_OnClassesNodeExpand"]
    AfterSelect["AfterSelect Event<br/>_OnClassesNodeSelected"]
    NodeMouseClick["NodeMouseClick Event<br/>TreeView_Classes_NodeMouseClick"]
    
    TreeView_Classes --> BeforeExpand
    TreeView_Classes --> AfterSelect
    TreeView_Classes --> NodeMouseClick
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:621-677](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1022-1025](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1047-1067]()

The tree is populated asynchronously using `Task.Factory.StartNew` to sort and create nodes on a background thread, then populated via `BeginInvoke` on the UI thread. Each node is an `ObjectNode` containing a reference to its `UObject`. Nodes initially contain a placeholder "DUMMYNODE" that is replaced with child nodes when expanded.

**Node Initialization Flow:**

1. `CreateClassesList` method builds sorted list of `UClass` objects
2. Parallel node creation with image keys based on `obj.GetImageName()`
3. Dummy nodes added to expandable items
4. Color coding applied: red for errors, gray for hidden/deprecated classes
5. Expansion triggers `InitializeNodes` on the UObject to populate children

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:621-677]()

### Content TreeView

The `TreeView_Content` displays the package's export hierarchy organized by outer relationships:

```mermaid
graph TD
    TreeView_Content["TreeView_Content"]
    RootNodes["Root Export Objects<br/>(OuterIndex.IsNull)"]
    ObjectNode2["ObjectNode<br/>(Tag = UExportTableItem)"]
    
    contentFilterTextBox["contentFilterTextBox<br/>Filter Input"]
    Button_Export["Button_Export<br/>Export Selected"]
    
    TreeView_Content --> RootNodes
    RootNodes --> ObjectNode2
    
    contentFilterTextBox -.->|Filters| TreeView_Content
    Button_Export -.->|Triggers| Button_Export_Click
    
    BeforeExpand2["BeforeExpand Event<br/>TreeView_Content_BeforeExpand"]
    AfterSelect2["AfterSelect Event<br/>TreeView_Content_AfterSelect"]
    NodeMouseClick2["NodeMouseClick Event<br/>TreeView_Content_NodeMouseClick"]
    
    TreeView_Content --> BeforeExpand2
    TreeView_Content --> AfterSelect2
    TreeView_Content --> NodeMouseClick2
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:886-932](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:839-884]()

Unlike the classes tree, the content tree uses lazy recursive loading. The `CreateContentNodesFor` method only creates immediate children, adding "DUMMYNODE" placeholders to any node that has children. When the user expands a node, `TreeView_Content_BeforeExpand` removes the dummy and populates the actual children.

**Node Color Coding:**

- **CadetBlue**: Object constructed from an archetype
- **DarkOrange**: Class type not supported by deserializer
- **Red**: Deserialization error occurred

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:764-805]()

### Dependencies TreeView

The `TreeView_Deps` displays imported packages and their nested imports:

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:717-748](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:750-762]()

The tree is built by filtering imports with `OuterIndex.IsNull` and `ClassName == "Package"`, then recursively calling `GetDependencyOn` to build the hierarchy. Each node's tooltip displays the import's class name.

## Data Grid Components

### Flags Grid

`DataGridView_Flags` displays package flags as a two-column table:

| Column | Description |
|--------|-------------|
| **Flag** | Enumerated flag name from `PackageFlag` enum |
| **Condition** | Always "True" for set flags |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:310-321]()

Flags are extracted by calling `EnumerateFlags()` on the package flags value, converting indices to enum names.

### Name Table Grid

`DataGridView_NameTable` displays the package's name table:

| Column | Description |
|--------|-------------|
| **Name** | String value from `UNameTableItem.Name` |
| **Flags** | Hexadecimal representation of name flags |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:575-593]()

Populated asynchronously via `AddNameNodeAsync` which uses `Invoke` to safely add rows from a background thread.

### Generations Table Grid

`DataGridView_GenerationsTable` displays package generation history:

| Column | Description |
|--------|-------------|
| **Names** | `gen.NameCount` - Number of names in generation |
| **Exports** | `gen.ExportCount` - Number of exports in generation |
| **Net Objects** | `gen.NetObjectCount` - Number of networked objects |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:818-824]()

### Chunks Grid

`DataGridView_Chunks` displays compressed chunk information for cooked packages:

| Column | Description |
|--------|-------------|
| **Uncompressed Offset** | Offset in uncompressed data |
| **Uncompressed Size** | Size when decompressed |
| **Compressed Offset** | Offset in compressed file |
| **Compressed Size** | Size in compressed form |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:826-837]()

## Content Display Panel

The right panel displays decompiled code and object information:

```mermaid
graph TD
    Panel_Content["Panel_Content"]
    panel3["panel3<br/>Top Section"]
    panel4["panel4<br/>Main Editor"]
    
    ToolStrip_Content["ToolStrip_Content<br/>Navigation Toolbar"]
    WPFHost["WPFHost<br/>ElementHost Container"]
    TextEditorPanel["TextEditorPanel<br/>WPF Control"]
    
    Panel_Content --> panel3
    Panel_Content --> panel4
    panel3 --> ToolStrip_Content
    panel4 --> WPFHost
    WPFHost --> TextEditorPanel
    
    PrevButton["PrevButton<br/>Back Navigation"]
    NextButton["NextButton<br/>Forward Navigation"]
    recentToolStripDropDownButton["Recent History"]
    ExportButton["ExportButton<br/>Save as .uc"]
    SearchBox["SearchBox<br/>Find in Document"]
    FindButton["FindButton<br/>Execute Search"]
    Label_ObjectName["Label_ObjectName<br/>Current Object Path"]
    ViewTools["ViewTools<br/>Context Actions"]
    
    ToolStrip_Content --> PrevButton
    ToolStrip_Content --> NextButton
    ToolStrip_Content --> recentToolStripDropDownButton
    ToolStrip_Content --> ExportButton
    ToolStrip_Content --> SearchBox
    ToolStrip_Content --> FindButton
    ToolStrip_Content --> Label_ObjectName
    ToolStrip_Content --> ViewTools
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:102-119]()

### Text Editor Panel

The `TextEditorPanel` is a WPF control hosted via `ElementHost`, using the AvalonEdit library for syntax highlighting:

**Initialization Steps:**

1. Folding manager installed for code block collapsing ([UE Explorer/UI/Tabs/UC_PackageExplorer.cs:63-65]())
2. UnrealScript syntax highlighting loaded from `Config/UnrealScript.xshd` ([UE Explorer/UI/Tabs/UC_PackageExplorer.cs:67-77]())
3. Context menu event handlers attached ([UE Explorer/UI/Tabs/UC_PackageExplorer.cs:79-84]())

**Context Menu Actions:**

- **Search Wiki**: Opens UnrealWiki search for selected text
- **Search Document**: Finds next occurrence in current document
- **Search Package**: Searches across all classes
- **Search Object**: Searches by object group

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:99-150]()

### Navigation History

Navigation buttons maintain a history stack of viewed objects:

- `PrevButton`: Dropdown showing previous objects, clicking navigates back
- `NextButton`: Returns to next object after going back
- `recentToolStripDropDownButton`: Shows complete recent history

The history is managed via `_RecentHistory` list and `_HistoryPosition` index in the code.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1405-1504]()

## Filter and Search Components

### TreeView Filters

Both `TreeView_Classes` and `TreeView_Content` have filter text boxes that dynamically hide/show nodes:

```mermaid
graph LR
    FilterTextBox["Filter TextBox"]
    TextChanged["TextChanged Event"]
    FilterTree["FilterTreeNodes Method"]
    DeepFilter["checkBoxDeepFiltering<br/>Recursive Search"]
    
    FilterTextBox --> TextChanged
    TextChanged --> FilterTree
    DeepFilter -.->|Enables| FilterTree
    
    MatchLogic["Node.Text.Contains(filter)<br/>Case-insensitive"]
    HideNode["Node.Remove() from Parent"]
    ShowNode["Re-add Node to Parent"]
    
    FilterTree --> MatchLogic
    MatchLogic -->|No Match| HideNode
    MatchLogic -->|Match| ShowNode
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1645-1734]()

The deep filtering option, when enabled, recursively searches child nodes and shows parent nodes if any descendant matches.

### Search by Object Group

The `SearchObjectTextBox` in the main toolbar allows searching for objects by group (class name):

```mermaid
graph LR
    SearchObjectTextBox["SearchObjectTextBox<br/>Group Filter"]
    SearchByObjectGroupButton["SearchByObjectGroupButton<br/>Execute"]
    
    DoSearchObjectByGroup["DoSearchObjectByGroup Method"]
    
    SearchByObjectGroupButton --> DoSearchObjectByGroup
    SearchObjectTextBox -.->|Text Value| DoSearchObjectByGroup
    
    FilterExports["Filter _UnrealPackage.Exports<br/>By ClassName"]
    PopulateTree["Populate TreeView_Exports"]
    SwitchTab["Switch to TabPage_Exports"]
    
    DoSearchObjectByGroup --> FilterExports
    FilterExports --> PopulateTree
    PopulateTree --> SwitchTab
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1568-1643]()

The method filters the package's export table by matching the `ClassName` against the search term, then displays results in the Exports sub-tab.

## Main Toolbar Components

The `ToolStrip_Main` at the top of the navigation panel provides package-level actions:

| Component | Purpose | Handler Method |
|-----------|---------|----------------|
| `SearchByObjectGroupButton` | Trigger object group search | Button click executes search |
| `SearchObjectTextBox` | Input for object group name | Text used by search |
| `_Tools_StripDropDownButton` | Dropdown menu for tools | Contains sub-items |
| `exportDecompiledClassesToolStripMenuItem` | Export all classes | `_OnExportClassesClick` |
| `exportScriptClassesToolStripMenuItem` | Export scripts only | `_OnExportScriptsClick` |
| `findNextToolStripMenuItem` | Find next in document | Keyboard shortcut: F3 |
| `findInDocumentToolStripMenuItem` | Search document | Keyboard shortcut: Ctrl+F |
| `findInClassesToolStripMenuItem` | Search classes | Keyboard shortcut: Ctrl+Shift+F |
| `viewBufferToolStripMenuItem` | Open hex viewer | Keyboard shortcut: Ctrl+B |
| `ReloadButton` | Reload package | Closes and reopens file |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:90-101](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:43-52]()

Keyboard shortcuts are loaded from the resource file and stored in private fields (`_FindNextShortcutKeys`, etc.) during component initialization.

## Node Context Menu System

All tree views support right-click context menus built dynamically based on the selected node's object type:

```mermaid
graph TD
    NodeMouseClick["TreeNodeMouseClick Event"]
    CheckButton["Check MouseButtons.Right"]
    ShowNodeContextMenuStrip["ShowNodeContextMenuStrip Method"]
    
    NodeMouseClick --> CheckButton
    CheckButton -->|Right Click| ShowNodeContextMenuStrip
    
    BuildItemNodes["BuildItemNodes Method"]
    ContextMenuStrip["Create ContextMenuStrip"]
    
    ShowNodeContextMenuStrip --> ContextMenuStrip
    ShowNodeContextMenuStrip --> BuildItemNodes
    
    CheckInterfaces["Check Object Interfaces"]
    AddViewObject["View Object (IUnrealDecompilable)"]
    AddViewOuter["View Outer (obj.Outer != null)"]
    AddViewSuper["View Parent (UStruct.Super != null)"]
    AddViewTokens["View Tokens (ByteCodeManager != null)"]
    AddViewBuffer["View Buffer (IBuffered interface)"]
    
    BuildItemNodes --> CheckInterfaces
    CheckInterfaces --> AddViewObject
    CheckInterfaces --> AddViewOuter
    CheckInterfaces --> AddViewSuper
    CheckInterfaces --> AddViewTokens
    CheckInterfaces --> AddViewBuffer
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1102-1122](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1124-1233]()

The `BuildItemNodes` method dynamically adds menu items based on:

- **IUnrealDecompilable**: Adds "View Object" to display decompiled code
- **obj.Outer**: Adds "View Outer" to navigate to containing object
- **UStruct.Super**: Adds "View Parent" for class inheritance navigation
- **UStruct.ByteCodeManager**: Adds "View Tokens", "View Disassembled Tokens", "View Replication"
- **UStruct.ScriptText/ProcessedText/CppText**: Adds options to view raw script text
- **IBuffered**: Adds "View Buffer in Hex" to open hex viewer
- **IUnrealViewable**: Adds options to open in UModel viewer (if configured)

## UI State Persistence

The Package Explorer saves UI state per-file using the `_State` object:

**Persisted State:**

- `SearchObjectValue`: Last search term in SearchObjectTextBox
- Splitter distance: `Settings.Default.PackageExplorer_SplitterDistance`

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:85](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:512-519](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1782-1785]()

The state is loaded from `Program.Options.GetState(FileName)` during initialization and updated via `_State.Update()` whenever values change.

## Visual Styling

All UI components use consistent theming:

- **TreeViews**: Windows Explorer theme applied via `SetWindowTheme` ([UE Explorer/UI/Tabs/UC_PackageExplorer.cs:87-91]())
- **Background Colors**: White (`Color.White`) for main areas, light gray (`Color.FromArgb(247, 247, 247)`) for inputs
- **Grid Lines**: Light gray (`Color.FromArgb(237, 237, 237)`)
- **Icons**: Shared `VSIcons` ImageList with 45 icons for different object types

The icon system uses string keys like "UClass", "UFunction", "UProperty" that map to object types via the `GetImageName()` extension method on UObject.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:183-232]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo UE-Explorer/UE-Explorer · page 4 Package Explorer · fetched 2026-11-16 -->

# Package Explorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.cs](UE Explorer/UI/Tabs/UC_PackageExplorer.cs)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.nl.resx)
- [UE Explorer/UI/Tabs/UC_PackageExplorer.resx](UE Explorer/UI/Tabs/UC_PackageExplorer.resx)

</details>



## Purpose and Scope

The Package Explorer is the primary user interface component for browsing and analyzing Unreal Engine package files (`.upk`, `.u`). It provides comprehensive visualization of package structure, including class hierarchies, content objects, dependencies, and internal data tables. The explorer enables decompilation of UnrealScript classes, navigation through object relationships, and export of package contents.

For information about the binary data inspection features, see [Hex Viewer System](#5). For script file editing, see [Script Editor](#6). For details on the underlying package parsing engine, see [Architecture and Design](#2).

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1-100]()

---

## Component Architecture

The Package Explorer is implemented as `UC_PackageExplorer`, a WinForms UserControl that manages multiple sub-components for different views of package data. It integrates with the UELib parsing engine and coordinates between data sources and presentation layers.

```mermaid
graph TB
    subgraph "UC_PackageExplorer Component"
        Main["UC_PackageExplorer<br/>UserControl_Tab"]
        UnrealPkg["_UnrealPackage<br/>UnrealPackage"]
        ClassesList["_ClassesList<br/>List&lt;UClass&gt;"]
        State["_State<br/>XMLSettings.State"]
    end
    
    subgraph "UI Panels - Left Side"
        TabControl["TabControl_General<br/>TabControl"]
        PackageTab["TabPage_Package<br/>Metadata Display"]
        ClassesTab["TabPage_Classes<br/>Class Hierarchy"]
        ContentTab["TabPage_Content<br/>Content Objects"]
        DepsTab["TabPage_Deps<br/>Dependencies"]
        TablesTab["TabPage_Tables<br/>Raw Tables"]
        ChunksTab["TabPage_Chunks<br/>Compression Info"]
    end
    
    subgraph "UI Panels - Right Side"
        ContentPanel["Panel_Content"]
        Toolbar["ToolStrip_Content<br/>Navigation Controls"]
        TextPanel["TextEditorPanel<br/>WPF AvalonEdit"]
        WPFHost["ElementHost<br/>WPF Integration"]
    end
    
    subgraph "Data Trees"
        TreeClasses["TreeView_Classes<br/>Class Nodes"]
        TreeContent["TreeView_Content<br/>Object Nodes"]
        TreeDeps["TreeView_Deps<br/>Import Packages"]
        TreeImports["TreeView_Imports<br/>Import Table"]
        TreeExports["TreeView_Exports<br/>Export Table"]
    end
    
    subgraph "Data Grids"
        GridFlags["DataGridView_Flags<br/>Package Flags"]
        GridNames["DataGridView_NameTable<br/>Name Table"]
        GridGens["DataGridView_GenerationsTable<br/>Generations"]
        GridChunks["DataGridView_Chunks<br/>Compressed Chunks"]
    end
    
    Main --> UnrealPkg
    Main --> ClassesList
    Main --> State
    Main --> TabControl
    Main --> ContentPanel
    
    TabControl --> PackageTab
    TabControl --> ClassesTab
    TabControl --> ContentTab
    TabControl --> DepsTab
    TabControl --> TablesTab
    TabControl --> ChunksTab
    
    PackageTab --> GridFlags
    ClassesTab --> TreeClasses
    ContentTab --> TreeContent
    DepsTab --> TreeDeps
    TablesTab --> GridNames
    TablesTab --> TreeImports
    TablesTab --> TreeExports
    TablesTab --> GridGens
    ChunksTab --> GridChunks
    
    ContentPanel --> Toolbar
    ContentPanel --> WPFHost
    WPFHost --> TextPanel
```

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:29-92](), [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:28-153]()

---

## Core Data Structures

The Package Explorer maintains several key data structures that bridge the UELib package model with the user interface:

| Field | Type | Purpose |
|-------|------|---------|
| `_UnrealPackage` | `UnrealPackage` | Primary package object from UELib |
| `_ClassesList` | `List<UClass>` | Cached list of class objects for the Classes tab |
| `_State` | `XMLSettings.State` | Persisted UI state (search text, filters) |
| `FileName` | `string` | Full path to the loaded package file |
| `_CancellationTokenSource` | `CancellationTokenSource` | Manages async operation cancellation |

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:31-42](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:440](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:152]()

---

## Package Loading Pipeline

```mermaid
flowchart TD
    Start["InitializeFromFile(filePath)"] --> SaveStatus["ProgressStatus.SaveStatus()"]
    SaveStatus --> LoadPkg["LoadPackage()"]
    
    LoadPkg --> SuspendLayout["SuspendLayout()"]
    SuspendLayout --> CheckOverrides["Apply Version/Licensee Overrides"]
    CheckOverrides --> ReadSig["Read File Signature<br/>(4 bytes)"]
    
    ReadSig --> ValidateSig{"Validate Signature<br/>0x9E2A83C1?"}
    ValidateSig -->|Invalid| ShowWarning["MessageBox: Unknown Signature"]
    ShowWarning -->|User Cancels| CloseTab["Close Tab"]
    ShowWarning -->|User Continues| SuppressSig["UnrealConfig.SuppressSignature = true"]
    ValidateSig -->|Valid| SuppressSig
    
    SuppressSig --> LoadUnreal["UnrealLoader.LoadPackage(FileName)"]
    LoadUnreal --> CheckCompressed{"Compressed Chunks?"}
    
    CheckCompressed -->|Yes| RemoveTabs["Remove Classes/Content/Deps/Tables"]
    RemoveTabs --> InitMeta1["InitializeMetaInfo()"]
    InitMeta1 --> InitUI1["InitializeUI()"]
    InitUI1 --> ShowCompMsg["Show Decompression Message"]
    ShowCompMsg --> EndCompressed["Return (Limited Mode)"]
    
    CheckCompressed -->|No| RemoveChunks["Remove Chunks Tab"]
    RemoveChunks --> LoadNTL["Load Native Table List<br/>(NTLPath + .NTL)"]
    LoadNTL --> InitMeta2["InitializeMetaInfo()"]
    InitMeta2 --> InitPkg["InitializePackage()"]
    
    InitPkg --> SetupEvents["Setup Package Events<br/>NotifyPackageEvent<br/>NotifyObjectAdded"]
    SetupEvents --> CalcProgress["Calculate Progress Max<br/>(Construct + Deserialize + Link)"]
    CalcProgress --> SetPlatform["Set CookerPlatform<br/>from platformMenuItem"]
    SetPlatform --> CallInit["_UnrealPackage.InitializePackage<br/>(Program.Options.InitFlags)"]
    CallInit --> ReadMeta["ReadMetaInfo()"]
    ReadMeta --> CleanupEvents["Remove Event Handlers"]
    CleanupEvents --> InitUI2["InitializeUI()"]
    InitUI2 --> ShowMeta{"ONLOAD_MESSAGE?"}
    ShowMeta -->|Yes| ShowMsg["MessageBox: Metadata Message"]
    ShowMeta -->|No| Complete["ResumeLayout()"]
    ShowMsg --> Complete
    
    Complete --> ResetStatus["ProgressStatus.ResetStatus()"]
```

**Key Signature Validation Logic:**

The loader checks for known package signatures to identify valid Unreal packages. Supported signatures include:
- `0x9E2A83C1` - Standard Unreal Package
- `0x9E2A83C2` - Killing Floor variant
- `0xEA31928C` - Hawken variant
- `0xA1B2C93F` - ArcticCombat variant

If an unknown signature is detected, the user is prompted to continue or abort.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:154-170](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:172-268](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:324-379]()

---

## Metadata Initialization

The `InitializeMetaInfo()` method populates the Package tab with summary information extracted from the package header:

```mermaid
graph LR
    subgraph "Package Summary Data"
        Version["Version"]
        Licensee["LicenseeVersion"]
        Flags["PackageFlags"]
        GUID["Guid"]
        Engine["EngineVersion"]
        Cooker["CookerVersion"]
        Folder["FolderName"]
        Build["Build.Name"]
    end
    
    subgraph "UI Labels (TabPage_Package)"
        VersionValue["VersionValue.Text"]
        LicenseeValue["LicenseeValue.Text"]
        FlagsValue["FlagsValue.Text"]
        LabelGUID["Label_GUID.Text"]
        EngineValue["EngineValue.Text"]
        CookerValue["CookerValue.Text"]
        FolderValue["FolderValue.Text"]
        BuildValue["BuildValue.Text"]
    end
    
    subgraph "Package Flags Grid"
        FlagsGrid["DataGridView_Flags"]
        FlagRows["Flag Name | Condition"]
    end
    
    Version --> VersionValue
    Licensee --> LicenseeValue
    Flags --> FlagsValue
    Flags --> FlagsGrid
    GUID --> LabelGUID
    Engine --> EngineValue
    Cooker --> CookerValue
    Folder --> FolderValue
    Build --> BuildValue
    
    FlagsGrid --> FlagRows
```

**Flag Enumeration Process:**

The package flags are enumerated using `EnumerateFlags()` extension method and displayed in a DataGridView with two columns: Flag name and "True" condition. The `Protected` flag is filtered out from display.

**Embedded Metadata Support:**

The system reads developer-embedded metadata from special `UConst` objects prefixed with `META_DECOMPILER_`:
- `META_DECOMPILER_VAR_AUTHOR` → Displays author information
- `META_DECOMPILER_VAR_COPYRIGHT` → Displays copyright notice
- `META_DECOMPILER_EVENT_ONLOAD_MESSAGE` → Shows popup message when package loads

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:270-322](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:383-421]()

---

## Tab-Based Navigation System

The Package Explorer uses lazy loading for tab content to optimize initial load times. Content is only populated when a tab is first selected:

```mermaid
stateDiagram-v2
    [*] --> TabControl_Loaded
    TabControl_Loaded --> TabPage_Package : Default Selection
    
    state "Tab Selection Event" as TabSelecting {
        [*] --> CheckTabType
        CheckTabType --> TabPage_Classes : Classes Tab
        CheckTabType --> TabPage_Content : Content Tab
        CheckTabType --> TabPage_Deps : Dependencies Tab
        CheckTabType --> TabPage_Tables : Tables Tab
        
        TabPage_Classes --> CheckClassesEmpty{"TreeView_Classes<br/>Nodes.Count == 0?"}
        CheckClassesEmpty --> CreateClassesList : Yes
        CheckClassesEmpty --> [*] : No (Already Loaded)
        
        TabPage_Content --> CheckContentEmpty{"TreeView_Content<br/>Nodes.Count == 0?"}
        CheckContentEmpty --> CreateContentList : Yes
        CheckContentEmpty --> [*] : No (Already Loaded)
        
        TabPage_Deps --> CheckDepsEmpty{"TreeView_Deps<br/>Nodes.Count == 0?"}
        CheckDepsEmpty --> CreateDependenciesList : Yes
        CheckDepsEmpty --> [*] : No (Already Loaded)
        
        TabPage_Tables --> CheckNamesEmpty{"DataGridView_NameTable<br/>Rows.Count == 0?"}
        CheckNamesEmpty --> AddNameNodeAsync : Yes
        CheckNamesEmpty --> [*] : No (Already Loaded)
    }
```

**Tab Validation Logic:**

Before tabs are displayed, `ValidateTabs()` removes tabs that don't have applicable data:
- Removes `TabPage_Classes` if no classes exist in `_ClassesList`
- Removes `TabPage_Deps` if `Imports` table is empty
- Removes `TabPage_Content` if no root-level exports exist
- Removes `TabPage_Generations` if no generation data exists
- Removes `TabPage_Chunks` if no compressed chunks exist

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:679-715](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:537-571]()

---

## Classes Tab: Hierarchical Class View

The Classes tab displays all `UClass` objects in the package, organized in a sortable tree structure with lazy-loading child nodes.

```mermaid
graph TB
    subgraph "Classes Tab Population"
        NotifyObjectAdded["NotifyObjectAdded Event<br/>(During Package Init)"]
        CheckClassIndex{"ExportTable.ClassIndex == 0<br/>AND Name != 'none'?"}
        AddToList["_ClassesList.Add((UClass)obj)"]
        
        NotifyObjectAdded --> CheckClassIndex
        CheckClassIndex -->|Yes| AddToList
    end
    
    subgraph "UI Construction (Async)"
        TabSelected["User Selects Classes Tab"]
        DisableFilter["classesFilterTextBox.Enabled = false"]
        SortList["_ClassesList.Sort() by Name"]
        BuildNodes["Task: Build ObjectNode Tree<br/>Parallel Iteration"]
        AddDummy["Add 'DUMMYNODE' for Expandable"]
        ApplyColors["Set ForeColor:<br/>Red if Errorlized<br/>Gray if Hidden+Deprecated"]
        PopulateTree["TreeView_Classes.Nodes.AddRange()"]
        EnableFilter["classesFilterTextBox.Enabled = true"]
        
        TabSelected --> DisableFilter
        DisableFilter --> SortList
        SortList --> BuildNodes
        BuildNodes --> AddDummy
        AddDummy --> ApplyColors
        ApplyColors --> PopulateTree
        PopulateTree --> EnableFilter
    end
    
    subgraph "Node Expansion"
        UserExpands["User Expands Node"]
        CheckInitialized{"!HasInitializedNodes?"}
        RemoveDummy["Remove 'DUMMYNODE'"]
        InitNodes["UObject.InitializeNodes(node)"]
        
        UserExpands --> CheckInitialized
        CheckInitialized -->|Yes| RemoveDummy
        RemoveDummy --> InitNodes
    end
```

**Node Visual Indicators:**

- **Red text**: Object failed deserialization (`ObjectState.Errorlized`)
- **Gray text**: Class is both `Hidden` and `Deprecated`
- **Icon**: Determined by `UObject.GetImageName()` (e.g., "UClass", "UClass-Abstract", "UClass-Within")

**Filtering Mechanism:**

The `classesFilterTextBox` supports real-time filtering. When text changes, it triggers node visibility updates based on name matching. The `checkBoxDeepFiltering` option enables recursive filtering through child nodes.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:613-619](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:621-677](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1047-1067]()

---

## Content Tab: Object Hierarchy View

The Content tab displays all root-level exported objects with their nested children, representing the package's content structure.

```mermaid
graph TB
    subgraph "Content List Population"
        FilterExports["Filter Exports:<br/>OuterIndex.IsNull<br/>AND ClassIndex NOT Null"]
        BuildHash["Build HashSet of<br/>Outer Indices"]
        ParallelBuild["Parallel.For:<br/>Create ObjectNode[]"]
        CheckExpandable{"Export has children?<br/>(index in HashSet)"}
        AddDummyContent["Add 'DUMMYNODE'"]
        SetTreeRoot["TreeView_Content.Nodes<br/>.AddRange(root)"]
        
        FilterExports --> BuildHash
        BuildHash --> ParallelBuild
        ParallelBuild --> CheckExpandable
        CheckExpandable -->|Yes| AddDummyContent
        CheckExpandable -->|No| SetTreeRoot
        AddDummyContent --> SetTreeRoot
    end
    
    subgraph "Lazy Child Loading"
        BeforeExpand["TreeView_Content.BeforeExpand"]
        CheckDummyContent{"Node contains<br/>'DUMMYNODE'?"}
        RemoveDummyContent["Remove 'DUMMYNODE'"]
        CreateContentNodesFor["CreateContentNodesFor()<br/>Recursive Build"]
        FindChildren["Find all Exports where<br/>OuterIndex == parent.Index"]
        
        BeforeExpand --> CheckDummyContent
        CheckDummyContent -->|Yes| RemoveDummyContent
        RemoveDummyContent --> CreateContentNodesFor
        CreateContentNodesFor --> FindChildren
        CheckDummyContent -->|No| BeforeExpand
    end
```

**Node Coloring Logic:**

The `InitializeObjectNode()` method applies semantic colors to nodes:
- **CadetBlue**: Object constructed from an archetype
- **DarkOrange**: Object's class type is not supported by the package
- **Red**: Deserialization error occurred

**Special Icon Handling:**

- Forced exports in cooked packages display "Package" icon
- Import objects that are packages display "Package" icon

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:886-932](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:839-859](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:862-884](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:764-805]()

---

## Dependencies Tab: Import Package Tree

The Dependencies tab visualizes the package's external dependencies by organizing import table entries in a hierarchical structure by package name.

```mermaid
graph TB
    subgraph "Dependencies Tree Construction"
        FilterPackages["Filter Imports:<br/>OuterIndex.IsNull<br/>AND ClassName == 'Package'"]
        CreateRootNodes["Create TreeNode for<br/>Each Package Import"]
        GetDependencyOn["GetDependencyOn()<br/>Recursive Method"]
        FindChildImports["Find all Imports where<br/>OuterIndex == parent"]
        RecurseChildren["Recursively call<br/>GetDependencyOn()"]
        SetToolTip["Set ToolTipText = ClassName"]
        InitObjectNode["InitializeObjectNode()<br/>Set Icon & Color"]
        
        FilterPackages --> CreateRootNodes
        CreateRootNodes --> GetDependencyOn
        GetDependencyOn --> FindChildImports
        FindChildImports --> RecurseChildren
        RecurseChildren --> SetToolTip
        SetToolTip --> InitObjectNode
    end
    
    subgraph "Visual Properties"
        IconMapping["Icon from Object.GetImageName()"]
        ColorMapping["Color from Object State"]
        ToolTipInfo["ToolTip = Import.ClassName"]
    end
    
    InitObjectNode --> IconMapping
    InitObjectNode --> ColorMapping
    InitObjectNode --> ToolTipInfo
```

**Async Population:**

Like other tabs, the dependencies list is constructed asynchronously using `Task.Factory.StartNew()` with `TaskCreationOptions.LongRunning` to avoid blocking the UI thread during deep hierarchy traversal.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:717-748](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:750-762]()

---

## Tables Tab: Raw Data Inspection

The Tables tab provides direct access to the package's internal data structures through four sub-tabs:

```mermaid
graph TB
    subgraph "Tables Tab Structure"
        TabControl_Tables["TabControl_Tables"]
        
        TabPage_Names["TabPage_Names<br/>DataGridView_NameTable"]
        TabPage_Exports["TabPage_Exports<br/>TreeView_Exports"]
        TabPage_Imports["TabPage_Imports<br/>TreeView_Imports"]
        TabPage_Generations["TabPage_Generations<br/>DataGridView_GenerationsTable"]
        
        TabControl_Tables --> TabPage_Names
        TabControl_Tables --> TabPage_Exports
        TabControl_Tables --> TabPage_Imports
        TabControl_Tables --> TabPage_Generations
    end
    
    subgraph "Name Table Display"
        NameTableData["_UnrealPackage.Names<br/>List&lt;UNameTableItem&gt;"]
        NameGridRow["Name | Flags (Hex)"]
        
        NameTableData --> NameGridRow
    end
    
    subgraph "Export Table Display"
        ExportTableData["_UnrealPackage.Exports<br/>List&lt;UExportTableItem&gt;"]
        ExportTree["Hierarchical TreeView<br/>by OuterIndex"]
        
        ExportTableData --> ExportTree
    end
    
    subgraph "Import Table Display"
        ImportTableData["_UnrealPackage.Imports<br/>List&lt;UImportTableItem&gt;"]
        ImportTree["Hierarchical TreeView<br/>by OuterIndex"]
        
        ImportTableData --> ImportTree
    end
    
    subgraph "Generations Table"
        GenData["_UnrealPackage.Summary<br/>.Generations"]
        GenGrid["NameCount | ExportCount | NetObjectCount"]
        
        GenData --> GenGrid
    end
```

**Name Table Format:**

Each row displays a `UNameTableItem` with:
- **Name**: The string value (Column1)
- **Flags**: Hexadecimal representation of name flags (Column2)

The name table is populated on-demand via `AddNameNodeAsync()` which uses `Invoke()` for cross-thread updates.

**Export/Import Trees:**

These views use `UTableNode` objects (or similar node types) to represent table entries in a hierarchical TreeView, allowing users to explore object relationships through `OuterIndex` references.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:575-593](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:819-837]()

---

## Decompilation and Display System

When a user selects a node that implements `IUnrealDecompilable`, the Package Explorer decompiles the object and displays the result in the TextEditorPanel.

```mermaid
flowchart TD
    NodeSelect["TreeView Node Selected<br/>(Classes or Exports)"]
    OutputNode["OutputNodeObject(treeNode)"]
    
    OutputNode --> CheckDecompilable{"Is IUnrealDecompilable?"}
    CheckDecompilable -->|No| Return["Return"]
    CheckDecompilable -->|Yes| Decompile["unrealDecompilable.Decompile()"]
    
    Decompile --> SetText["SetContentText(obj, text)"]
    SetText --> CheckObject{"Is IDecompilableObject?"}
    
    CheckObject -->|Yes| GetObject["Get UObject from node"]
    GetObject --> BuildTitle["newTitle = obj.GetOuterGroup()"]
    BuildTitle --> SetTitle["SetContentTitle(newTitle)"]
    SetTitle --> CheckError{"obj.DeserializationState<br/>has Errorlized?"}
    CheckError -->|Yes| InitError["InitializeNodeError()<br/>Set Red Color, Tooltip"]
    CheckError -->|No| Complete
    
    CheckObject -->|No| SimpleTitle["newTitle = node.Text<br/>(or parent.Text + '.' + node.Text)"]
    SimpleTitle --> Complete["Display Complete"]
    
    InitError --> Complete
```

**Decompilation Text Output:**

The `SetContentText()` method updates the `TextEditorPanel.TextEditor.Text` property with the decompiled UnrealScript code. The AvalonEdit control applies syntax highlighting based on `UnrealScript.xshd` definition loaded during initialization.

**Error Display:**

When decompilation errors occur:
- Node foreground color set to `Color.Red`
- Tooltip displays exception message with:
  - Exception message text
  - Position where error occurred: `ExceptionPosition / SerialSize`
  - Full stack trace

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:971-1020](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1022-1025](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1027-1040]()

---

## Context Menu System

The Package Explorer provides dynamic context menus for nodes, with options that vary based on the object type and its properties.

```mermaid
graph TB
    subgraph "Context Menu Trigger"
        RightClick["TreeNode Right-Click"]
        ShowNodeMenu["ShowNodeContextMenuStrip()"]
        SelectNode["Set TreeView.SelectedNode"]
        BuildItems["BuildItemNodes()"]
        
        RightClick --> ShowNodeMenu
        ShowNodeMenu --> SelectNode
        SelectNode --> BuildItems
    end
    
    subgraph "Menu Item Construction"
        CheckType["Check node/object type"]
        
        AddDecompile["OBJECT: View Object<br/>(IUnrealDecompilable)"]
        AddOuter["VIEW_OUTER: View Outer<br/>(obj.Outer != null)"]
        AddSuper["VIEW_SUPER: View Parent<br/>(UStruct.Super != null)"]
        AddWithin["VIEW_WITHIN: View Within<br/>(UClass.IsClassWithin())"]
        AddReplication["REPLICATION: View Replication<br/>(UClass with ByteCodeManager)"]
        AddTokens["TOKENS: View Tokens<br/>(ByteCodeManager != null)"]
        AddDisasm["TOKENS_DISASSEMBLE: Disassembled<br/>(ByteCodeManager != null)"]
        AddScript["SCRIPT: View Script<br/>(ScriptText != null)"]
        AddProcessed["PROCESSEDSCRIPT: Processed Script<br/>(ProcessedText != null)"]
        AddCpp["CPPSCRIPT: View CPP Text<br/>(CppText != null)"]
        AddDefProps["DEFAULTPROPERTIES: View Defaults<br/>(Properties.Any())"]
        AddViewable["OPEN_UEMODELVIEWER: Open in UModel<br/>(IUnrealViewable)"]
        AddMetadata["USED_TAGS: View Used Tags<br/>(UMetaData)"]
        AddBuffer["VIEW_BUFFER: View Buffer<br/>(IBuffered)"]
        
        CheckType --> AddDecompile
        CheckType --> AddOuter
        CheckType --> AddSuper
        CheckType --> AddWithin
        CheckType --> AddReplication
        CheckType --> AddTokens
        CheckType --> AddDisasm
        CheckType --> AddScript
        CheckType --> AddProcessed
        CheckType --> AddCpp
        CheckType --> AddDefProps
        CheckType --> AddViewable
        CheckType --> AddMetadata
        CheckType --> AddBuffer
    end
```

**Menu Item Action Handling:**

Each menu item is assigned a string `Name` (e.g., "OBJECT", "VIEW_OUTER") that identifies the action. When clicked, the `PerformNodeAction()` method uses a large switch statement to route the action:

- **OBJECT**: Calls `OutputNodeObject()` to decompile
- **VIEW_BUFFER**: Opens `HexViewerForm` with object's buffer
- **VIEW_OUTER**: Navigates to outer object
- **VIEW_SUPER**: Navigates to parent struct/class
- **TOKENS**: Displays bytecode tokens
- **DEFAULTPROPERTIES**: Shows default property values
- And many more specialized actions...

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1102-1122](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1124-1241](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1243-1460]()

---

## Search and Navigation Features

The Package Explorer provides multiple search mechanisms for locating objects and navigating through the package structure.

### Search by Object Group

```mermaid
flowchart LR
    Input["SearchObjectTextBox"]
    Trigger["SearchByObjectGroupButton<br/>Click or Enter Key"]
    DoSearch["DoSearchObjectByGroup(text)"]
    
    ShowDialog["Show SearchObjectGroupDialog<br/>(Modal)"]
    UserSelect["User Selects Object"]
    Navigate["Navigate to Object"]
    
    Input --> Trigger
    Trigger --> DoSearch
    DoSearch --> ShowDialog
    ShowDialog --> UserSelect
    UserSelect --> Navigate
```

**Object Group Dialog:**

The `SearchObjectGroupDialog` presents a list of objects matching the search criteria, organized by type (exports, imports, names, etc.). Users can select an item to navigate directly to it.

### Find in Document

The "Find in Document" feature searches within the currently displayed decompiled text:

```mermaid
graph LR
    SearchBox["SearchBox.Text"]
    FindButton["FindButton.Click"]
    ExecuteFind["ExecuteSearch()"]
    TextEditor["TextEditorPanel.TextEditor"]
    FindNext["Find Next Occurrence"]
    Highlight["Highlight Match"]
    
    SearchBox --> FindButton
    FindButton --> ExecuteFind
    ExecuteFind --> TextEditor
    TextEditor --> FindNext
    FindNext --> Highlight
```

Keyboard shortcut: `F3` (findNextToolStripMenuItem)

### Find in Classes

The "Find in Classes" feature searches across all class names in the Classes tab:

```mermaid
graph LR
    ClassesFilter["classesFilterTextBox"]
    FilterLogic["Filter TreeView_Classes Nodes"]
    HideNonMatch["Hide Non-Matching Nodes"]
    DeepFilter{"checkBoxDeepFiltering?"}
    RecursiveHide["Recursively Filter Children"]
    
    ClassesFilter --> FilterLogic
    FilterLogic --> HideNonMatch
    HideNonMatch --> DeepFilter
    DeepFilter -->|Yes| RecursiveHide
```

The class filter supports real-time filtering as the user types.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1462-1475](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1477-1499](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1620-1686]()

---

## Navigation History System

The Package Explorer maintains a navigation history allowing users to move backward and forward through viewed objects.

```mermaid
stateDiagram-v2
    [*] --> HistoryStack
    
    state HistoryStack {
        [*] --> Current
        Current --> ViewObject : User Selects New Object
        ViewObject --> PushHistory : AddToHistory(obj)
        PushHistory --> Current : Set new Current
        
        Current --> PrevButton : User Clicks Previous
        PrevButton --> PopHistory : Remove from Stack
        PopHistory --> RestoreView : Navigate to Previous
        RestoreView --> Current
        
        Current --> NextButton : User Clicks Next
        NextButton --> ForwardStack : Move Forward
        ForwardStack --> Current
    }
```

**History Implementation:**

The history is managed through:
- `PrevButton` (ToolStripDropDownButton): Shows previous items as dropdown menu
- `NextButton` (ToolStripButton): Navigates forward in history
- `recentToolStripDropDownButton`: Shows recent history list

Each history entry stores a reference to the viewed object, allowing quick restoration of the view state.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:1501-1535](), [UE Explorer/UI/Tabs/UC_PackageExplorer.Designer.cs:108-110]()

---

## Export Functionality

The Package Explorer provides multiple export options for extracting package contents to disk.

### Export Single Class

```mermaid
flowchart TD
    ToolButton["ExportButton (ToolStrip)"]
    ShowDialog["SaveFileDialog<br/>Filter: *.uc"]
    UserSave["User Specifies File"]
    WriteFile["File.WriteAllText()<br/>TextEditorPanel.TextEditor.Text"]
    
    ToolButton --> ShowDialog
    ShowDialog --> UserSave
    UserSave --> WriteFile
```

Exports the currently displayed decompiled class to a `.uc` file.

### Export All Classes

```mermaid
flowchart TD
    MenuItem["exportDecompiledClassesToolStripMenuItem"]
    CallExport["DoExportPackageClasses(false)"]
    
    CallExport --> ExportMethod["_UnrealPackage.ExportPackageClasses()"]
    ExportMethod --> CreateDir["Create Directory:<br/>PackageName/Classes/"]
    CreateDir --> IterateClasses["For Each UClass"]
    IterateClasses --> Decompile["Decompile to .uc"]
    Decompile --> WriteFile["Write to File"]
    WriteFile --> ShowResult["MessageBox: Export Complete"]
    ShowResult --> OfferOpen{"User Clicks Yes?"}
    OfferOpen -->|Yes| OpenFolder["Process.Start(exportPath)"]
```

### Export Scripts

The `exportScriptClassesToolStripMenuItem` exports raw script bytecode or script text (if available) instead of decompiled source. This is useful for preserving the original compiled form.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:423-438](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:934-960]()

---

## UI State Persistence

The Package Explorer persists user preferences and UI state through the `XMLSettings.State` object:

| Persisted State | Property | Usage |
|-----------------|----------|-------|
| Search Object Value | `_State.SearchObjectValue` | Restores last search text in SearchObjectTextBox |
| Splitter Distance | `Settings.Default.PackageExplorer_SplitterDistance` | Restores left/right panel split position |

**State Synchronization:**

The state is automatically updated when relevant controls change:
```csharp
SearchObjectTextBox.TextChanged += (e, sender) =>
{
    _State.SearchObjectValue = SearchObjectTextBox.Text;
    _State.Update();
};
```

The state is loaded from `Program.Options.GetState(FileName)` during initialization and persisted back to XML configuration when modified.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:85](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:512-519](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:58-60]()

---

## Async Operations and Threading

The Package Explorer uses asynchronous patterns to keep the UI responsive during long-running operations:

```mermaid
graph TB
    subgraph "UI Thread"
        TabSelect["Tab Selection Event"]
        BeginInvoke["BeginInvoke()"]
        UpdateUI["Update TreeView/Grid"]
    end
    
    subgraph "Background Thread"
        TaskFactory["Task.Factory.StartNew()"]
        LongRunning["TaskCreationOptions.LongRunning"]
        BuildData["Build Node/Row Data"]
        SortFilter["Sort and Filter"]
    end
    
    subgraph "Synchronization"
        UIScheduler["TaskScheduler.FromCurrentSynchronizationContext()"]
        ContinueWith["ContinueWith(result, uiScheduler)"]
    end
    
    TabSelect --> TaskFactory
    TaskFactory --> LongRunning
    LongRunning --> BuildData
    BuildData --> SortFilter
    SortFilter --> ContinueWith
    ContinueWith --> UIScheduler
    UIScheduler --> BeginInvoke
    BeginInvoke --> UpdateUI
```

**Cancellation Support:**

All async operations use `_CancellationTokenSource` to allow cancellation when the tab is closed or disposed:
```csharp
Task.Factory.StartNew(() => { ... }, 
    _CancellationTokenSource.Token, 
    TaskCreationOptions.LongRunning, 
    TaskScheduler.Default)
```

**Progress Reporting:**

Long operations report progress through `ProgressStatus` static class:
- `ProgressStatus.SetStatus(message)` - Updates status text
- `ProgressStatus.SetMaxProgress(max)` - Sets progress bar maximum
- `ProgressStatus.IncrementValue()` - Increments progress bar

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:629-676](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:719-747](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:891-931]()

---

## Package Reload Functionality

The Package Explorer supports reloading the current package without closing the tab:

```mermaid
flowchart LR
    ReloadButton["ReloadButton<br/>(ToolStripMenuItem)"]
    GetPath["filePath = _UnrealPackage<br/>.FullPackageName"]
    CloseTab["ParentForm.Tabs<br/>.CloseTab(this)"]
    LoadNew["ParentForm<br/>.LoadFromFile(filePath)"]
    
    ReloadButton --> GetPath
    GetPath --> CloseTab
    CloseTab --> LoadNew
```

This is useful when the package file has been modified externally or when the user wants to reset the view state.

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:962-969]()

---

## Disposal and Cleanup

The Package Explorer implements proper resource disposal to prevent memory leaks:

```mermaid
flowchart TD
    Dispose["Dispose(disposing)"]
    ResetProgress["ProgressStatus.ResetStatus()<br/>ProgressStatus.ResetValue()"]
    
    CheckDisposing{"disposing?"}
    DisposePens["_BorderPen.Dispose()<br/>_LinePen.Dispose()"]
    DisposeWPF["WPFHost.Dispose()"]
    DisposePackage["_UnrealPackage?.Dispose()"]
    DisposeComponents["components?.Dispose()"]
    
    CancelToken["_CancellationTokenSource.Cancel()"]
    DisposeToken["_CancellationTokenSource.Dispose()"]
    
    BaseDispose["base.Dispose(disposing)"]
    
    Dispose --> ResetProgress
    ResetProgress --> CheckDisposing
    CheckDisposing -->|True| DisposePens
    DisposePens --> DisposeWPF
    DisposeWPF --> DisposePackage
    DisposePackage --> DisposeComponents
    CheckDisposing -->|False| CancelToken
    DisposeComponents --> CancelToken
    CancelToken --> DisposeToken
    DisposeToken --> BaseDispose
```

**Key Resources Disposed:**
- `_BorderPen`, `_LinePen` - GDI+ drawing resources
- `WPFHost` - WPF ElementHost for AvalonEdit
- `_UnrealPackage` - UELib package object
- `_CancellationTokenSource` - Async operation cancellation

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:446-476]()

---

## Integration with UELib

The Package Explorer acts as the primary consumer of the UELib parsing engine. Key integration points:

| UELib Component | Usage in Package Explorer |
|-----------------|---------------------------|
| `UnrealLoader.LoadPackage()` | Initial package loading |
| `UnrealPackage.InitializePackage()` | Package object construction and linking |
| `UnrealPackage.NotifyPackageEvent` | Progress reporting during initialization |
| `UnrealPackage.NotifyObjectAdded` | Populating `_ClassesList` during construction |
| `IUnrealDecompilable.Decompile()` | Generating UnrealScript source code |
| `NativesTablePackage` | Native function name resolution for decompilation |
| `UObject.InitializeNodes()` | Lazy loading of object child nodes in trees |

**Package Initialization Flags:**

The initialization process is controlled by `Program.Options.InitFlags` which can include:
- `UnrealPackage.InitFlags.Construct` - Construct object instances
- `UnrealPackage.InitFlags.Deserialize` - Deserialize object data
- `UnrealPackage.InitFlags.Link` - Link object references
- `UnrealPackage.InitFlags.Import` - Import external objects (typically disabled)

**Sources:** [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:223](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:327-370](), [UE Explorer/UI/Tabs/UC_PackageExplorer.cs:256-263]()

---


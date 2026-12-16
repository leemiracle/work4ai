<!-- source: DeepWiki mcp.deepwiki.com · repo UE-Explorer/UE-Explorer · page 11 Data Export and Table Nodes · fetched 2026-11-16 -->

# Data Export and Table Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/ExportHelpers.cs](UE Explorer/ExportHelpers.cs)
- [UE Explorer/Properties/UserHistory.Designer.cs](UE Explorer/Properties/UserHistory.Designer.cs)
- [UE Explorer/UI/Nodes/TableNodes.cs](UE Explorer/UI/Nodes/TableNodes.cs)

</details>



## Purpose and Scope

This document covers two related systems in UE Explorer that enable package data manipulation and display:

1. **Export System** - The `ExportHelpers` class provides batch export functionality to write decompiled UnrealScript classes and package metadata to the file system.
2. **Table Node System** - Tree node implementations (`UTableNode`, `UExportNode`, `UImportNode`) that represent UE package table entries in the user interface with lazy-loaded metadata.

For information about the user-facing export features and UI workflows, see [Export Features](#4.5). For details on how decompilation works, see [Decompilation System](#4.3). For the broader UI component architecture, see [User Interface Components](#4.2).

---

## System Overview

The export and table node systems work together to transform in-memory package representations into persistent files and visual tree structures. The export system writes decompiled content to disk in batch operations, while table nodes provide interactive UI representations of package metadata with on-demand expansion.

**Export System Architecture**

```mermaid
graph TB
    subgraph "Input"
        Package["UnrealPackage<br/>In-Memory Package"]
        NTL["NativesTablePackage<br/>Function Mappings"]
    end
    
    subgraph "ExportHelpers Static Methods"
        Init["InitializeExportDirectory()<br/>Creates folder structure"]
        Export["ExportPackageClasses()<br/>Main export orchestrator"]
        UPKG["CreateUPKGFile()<br/>Writes package flags"]
    end
    
    subgraph "Processing"
        Load["Load Native Table<br/>From NTLPath"]
        Filter["Filter UClass objects<br/>With ExportTable"]
        Decompile["Decompile each UClass<br/>or ScriptText"]
        Write["Write .uc files<br/>ANSI encoding"]
    end
    
    subgraph "Output"
        Dir["AppData/Exported/<br/>PackageName/Classes/"]
        UCFiles["*.uc files<br/>One per class"]
        UPKGFile["*.upkg file<br/>Package flags"]
    end
    
    Package --> Export
    Export --> Init
    Init --> Dir
    Export --> Load
    Load --> NTL
    Load --> Filter
    Filter --> Package
    Filter --> Decompile
    Decompile --> Write
    Write --> UCFiles
    Export --> UPKG
    UPKG --> UPKGFile
```

**Table Node Type Hierarchy**

```mermaid
graph TB
    TreeNode["TreeNode<br/>.NET WinForms Base"]
    IContainsTable["IContainsTable<br/>Table property"]
    IDecompilable["IDecompilableObject<br/>Decompile method"]
    
    UTableNode["UTableNode<br/>Abstract base class"]
    UExportNode["UExportNode<br/>Export table representation"]
    UImportNode["UImportNode<br/>Import table representation"]
    
    UObjectTableItem["UObjectTableItem<br/>UELib table entry"]
    UExportTableItem["UExportTableItem<br/>Export metadata"]
    UImportTableItem["UImportTableItem<br/>Import metadata"]
    
    TreeNode --> UTableNode
    IContainsTable --> UTableNode
    IDecompilable --> UTableNode
    UTableNode --> UExportNode
    UTableNode --> UImportNode
    
    UObjectTableItem -.->|"Stored in"| UTableNode
    UExportTableItem -.->|"Specialized in"| UExportNode
    UImportTableItem -.->|"Specialized in"| UImportNode
```

Sources: [UE Explorer/ExportHelpers.cs:1-86](), [UE Explorer/UI/Nodes/TableNodes.cs:1-166]()

---

## ExportHelpers Class

The `ExportHelpers` static class provides methods for exporting package contents to the file system. All exports are written to a centralized location under the application data directory.

### Directory Structure

| Constant | Value | Purpose |
|----------|-------|---------|
| `ExportedDir` | `"Exported"` | Top-level export directory name |
| `ClassesDir` | `"Classes"` | Subdirectory for .uc files |
| `PackageExportPath` | `{AppData}/Exported` | Base path for all exports |

The export directory structure follows this pattern:

```
{AppData}/
└── Exported/
    └── {PackageName}/
        ├── Classes/
        │   ├── ClassName1.uc
        │   ├── ClassName2.uc
        │   └── ...
        └── {PackageName}.upkg
```

**InitializeExportDirectory Method**

```mermaid
flowchart TD
    Start["InitializeExportDirectory(package)"]
    BuildPath["Build path:<br/>PackageExportPath + PackageName"]
    CheckExists{"Directory<br/>exists?"}
    GetFiles["Get all files in directory"]
    DeleteLoop["Delete each file"]
    CreateClasses["Create Classes subdirectory"]
    Return["Return classPath"]
    
    Start --> BuildPath
    BuildPath --> CheckExists
    CheckExists -->|Yes| GetFiles
    CheckExists -->|No| CreateClasses
    GetFiles --> DeleteLoop
    DeleteLoop --> CreateClasses
    CreateClasses --> Return
```

The method ensures a clean export directory by deleting existing files before creating the `Classes` subdirectory. This prevents stale files from previous exports.

Sources: [UE Explorer/ExportHelpers.cs:19-33]()

---

### Package Export Process

The `ExportPackageClasses()` method orchestrates the complete export workflow for a package.

**Export Process Flow**

```mermaid
sequenceDiagram
    participant Client
    participant ExportHelpers
    participant Program
    participant FileSystem
    participant UELib
    participant UClass
    
    Client->>ExportHelpers: ExportPackageClasses(package, exportScripts)
    ExportHelpers->>Program: LoadConfig()
    Program-->>ExportHelpers: Configuration loaded
    
    ExportHelpers->>ExportHelpers: InitializeExportDirectory()
    ExportHelpers->>FileSystem: Create directory structure
    
    ExportHelpers->>FileSystem: Open NTL file (NTLPath)
    FileSystem-->>ExportHelpers: NTL file stream
    ExportHelpers->>UELib: NativesTablePackage.Deserialize()
    UELib-->>ExportHelpers: package.NTLPackage
    
    loop For each UClass object
        ExportHelpers->>UClass: Check ExportTable != null
        alt exportScripts && ScriptText != null
            ExportHelpers->>UClass: ScriptText.Decompile()
        else
            ExportHelpers->>UClass: Decompile()
        end
        UClass-->>ExportHelpers: exportContent string
        ExportHelpers->>FileSystem: WriteAllText(ClassName.uc, ANSI)
    end
    
    ExportHelpers->>ExportHelpers: CreateUPKGFile(package, exportPath)
    ExportHelpers->>FileSystem: Write .upkg file
    ExportHelpers-->>Client: Return exportPath
```

**Key Implementation Details**

| Aspect | Implementation |
|--------|----------------|
| Configuration Loading | Calls `Program.LoadConfig()` to ensure current settings |
| Native Table Loading | Reads from `{StartupPath}/Native Tables/{NTLPath}.NTL` |
| Object Filtering | `Objects.Where(o => o is UClass && o.ExportTable != null)` |
| Script vs Class Export | `exportScripts` parameter controls whether to use `ScriptText` or full class decompilation |
| Encoding | All .uc files written with `UnrealEncoding.ANSI` |
| Error Handling | Exceptions logged to console, export continues with remaining classes |

Sources: [UE Explorer/ExportHelpers.cs:50-84]()

---

### UPKG File Generation

The `.upkg` file stores package-level metadata in INI format. This file accompanies exported classes to preserve package flags.

**CreateUPKGFile Method**

The method writes a simple INI-formatted file with package flags extracted from the `PackageSummary`:

```mermaid
graph LR
    Package["UnrealPackage<br/>package.Summary.PackageFlags"]
    Extract["Extract boolean flags:<br/>AllowDownload<br/>ClientOptional<br/>ServerSideOnly"]
    Format["Format as INI:<br/>[Flags]<br/>Key=Value pairs"]
    Write["File.WriteAllLines()<br/>PackageName.upkg"]
    
    Package --> Extract
    Extract --> Format
    Format --> Write
```

**UPKG File Format**

```ini
[Flags]
AllowDownload=True
ClientOptional=False
ServerSideOnly=False
```

Each flag corresponds to a `PackageFlag` enumeration value checked against the package's `PackageFlags` property. The file extension is defined by `UnrealExtensions.UnrealFlagsExt`.

Sources: [UE Explorer/ExportHelpers.cs:35-48]()

---

## Table Node System

The table node classes provide tree view representations of UE package table entries (exports and imports). These nodes implement lazy loading to improve UI performance when displaying large packages.

### UTableNode Abstract Base

`UTableNode` serves as the abstract base class for all table item nodes, implementing common interfaces and defining the contract for derived classes.

**Class Structure**

| Member | Type | Purpose |
|--------|------|---------|
| `Table` | `UObjectTableItem` | Reference to underlying UELib table entry |
| `Object` | `IUnrealDecompilable` | Property exposing `Table.Object` |
| `_IsInitialized` | `bool` | Tracks whether child nodes have been built |
| `Expanded()` | `abstract void` | Called when node is expanded in tree view |
| `Selected()` | `abstract void` | Called when node is selected (unused in current implementation) |
| `Decompile()` | `abstract string` | Returns decompiled representation of table entry |

**Interface Implementations**

- `IContainsTable`: Provides access to the `UObjectTableItem` table entry
- `IDecompilableObject`: Exposes the `Decompile()` method for text generation

Sources: [UE Explorer/UI/Nodes/TableNodes.cs:8-20]()

---

### UExportNode Implementation

`UExportNode` represents an export table entry, displaying rich metadata about objects defined within the package.

**Lazy Loading Pattern**

```mermaid
stateDiagram-v2
    [*] --> Created: Constructor
    Created --> Placeholder: Add "Loading..." dummy node
    Placeholder --> Expanded: User expands node
    Expanded --> BuildChildren: First expansion
    BuildChildren --> Initialized: _IsInitialized = true
    Initialized --> Expanded: Subsequent expansions
    Expanded --> Expanded: No-op if initialized
```

**Child Node Structure**

When expanded, `UExportNode` builds child nodes displaying export metadata:

```mermaid
graph TD
    Root["UExportNode<br/>Export table entry"]
    
    Flags["ObjectFlags:XXXXXXXX<br/>Tooltip shows flag names"]
    ExportFlags["Export Flags:<br/>Flag string"]
    Object["Object:<br/>Table.ToString()"]
    Class["Class:<br/>Table.Class"]
    Super["Super:<br/>Table.Super"]
    Outer["Outer:<br/>Table.Outer"]
    Archetype["Archetype:<br/>Table.Archetype"]
    Components["Components<br/>Component list"]
    PackageFlags["PackageFlags:<br/>Value"]
    PackageGuid["PackageGuid:<br/>GUID value"]
    Size["Object Size:<br/>SerialSize bytes"]
    Offset["Object Offset:<br/>SerialOffset"]
    
    Root --> Flags
    Root --> ExportFlags
    Root --> Object
    Root --> Class
    Root --> Super
    Root --> Outer
    Root --> Archetype
    Root --> Components
    Root --> PackageFlags
    Root --> PackageGuid
    Root --> Size
    Root --> Offset
```

**Conditional Node Creation**

Child nodes are only created if the corresponding data exists:

| Condition | Node Created |
|-----------|--------------|
| `ObjectFlags != 0` | ObjectFlags node with hex value and tooltip |
| `ExportFlags != 0` | Export Flags node with string representation |
| Always | Object node showing table string |
| `ClassIndex != 0` | Class node |
| `SuperIndex != 0` | Super node |
| `OuterIndex != 0` | Outer node |
| `ArchetypeIndex != 0` | Archetype node |
| `ComponentMap.Count > 0` | Components parent with child entries |
| `PackageFlags != 0` | PackageFlags node |
| `PackageGuid != Guid.Empty` | PackageGuid node |
| `SerialSize > 0` | Object Size and Object Offset nodes |

**Decompile Method**

The `Decompile()` method returns a combined string representation:

```
{Table.ToString(true)}

{Object.Decompile()}
```

This includes both the table entry metadata and the decompiled object content (if the object implements `IUnrealDecompilable`).

Sources: [UE Explorer/UI/Nodes/TableNodes.cs:22-120]()

---

### UImportNode Implementation

`UImportNode` represents an import table entry, which references objects defined in external packages. Imports have simpler metadata than exports.

**Child Node Structure**

```mermaid
graph TD
    Root["UImportNode<br/>Import table entry"]
    
    Object["Object:<br/>Table.ToString()"]
    Class["Class:<br/>Table.ClassName"]
    Package["Package:<br/>Table.ClassPackageName"]
    Outer["Outer:<br/>Table.Outer"]
    
    Root --> Object
    Root --> Class
    Root --> Package
    Root --> Outer
```

**Child Nodes**

| Node | Source | Condition |
|------|--------|-----------|
| Object | `Table.ToString()` | Always |
| Class | `Table.ClassName` | Always |
| Package | `Table.ClassPackageName` | Always |
| Outer | `Table.Outer` | `OuterIndex != 0` |

**Decompile Method**

Import nodes return only the table entry string representation:

```
{Table.ToString(true)}
```

Unlike exports, imports don't have decompilable object content since they reference external definitions.

Sources: [UE Explorer/UI/Nodes/TableNodes.cs:122-165]()

---

## Integration Points

The export and table node systems integrate with other UE Explorer components:

**Export System Integration**

```mermaid
graph TB
    subgraph "User Interface"
        PackageExplorer["UC_PackageExplorer<br/>Export menu commands"]
        ContextMenu["Context menus<br/>Export selected items"]
    end
    
    subgraph "ExportHelpers"
        Export["ExportPackageClasses()"]
        Init["InitializeExportDirectory()"]
        UPKG["CreateUPKGFile()"]
    end
    
    subgraph "Configuration"
        Program["Program.cs<br/>LoadConfig()"]
        Options["Program.Options<br/>NTLPath property"]
    end
    
    subgraph "UELib"
        Package["UnrealPackage<br/>Objects collection"]
        NTL["NativesTablePackage<br/>Deserialization"]
        Decompiler["IUnrealDecompilable<br/>Decompile()"]
    end
    
    subgraph "File System"
        AppData["AppData directory"]
        NTLFiles["Native Tables/*.NTL"]
        Output["Exported/PackageName/"]
    end
    
    PackageExplorer --> Export
    ContextMenu --> Export
    Export --> Program
    Export --> Init
    Export --> UPKG
    Program --> Options
    Export --> NTLFiles
    NTLFiles --> NTL
    Export --> Package
    Package --> Decompiler
    Init --> AppData
    Export --> Output
```

**Table Node Integration**

```mermaid
graph TB
    subgraph "Package Explorer UI"
        TreeView["TreeView controls<br/>Dependencies, Content"]
        Selection["TreeView.SelectedNode"]
    end
    
    subgraph "Table Nodes"
        UTableNode["UTableNode base"]
        UExportNode["UExportNode"]
        UImportNode["UImportNode"]
    end
    
    subgraph "UELib Tables"
        ExportTable["List&lt;UExportTableItem&gt;"]
        ImportTable["List&lt;UImportTableItem&gt;"]
    end
    
    subgraph "Display Components"
        TextEditor["TextEditorPanel<br/>Decompiled output"]
        PropertyGrid["Property displays<br/>Metadata"]
    end
    
    TreeView --> UTableNode
    UTableNode --> UExportNode
    UTableNode --> UImportNode
    
    UExportNode -.->|"References"| ExportTable
    UImportNode -.->|"References"| ImportTable
    
    Selection --> TextEditor
    UTableNode --> TextEditor
    UExportNode --> PropertyGrid
    UImportNode --> PropertyGrid
```

Sources: [UE Explorer/ExportHelpers.cs:1-86](), [UE Explorer/UI/Nodes/TableNodes.cs:1-166]()

---

## Usage Patterns

### Exporting a Package

The typical usage pattern for exporting a package programmatically:

```csharp
// Called from Package Explorer UI
string exportPath = package.ExportPackageClasses(exportScripts: false);

// Export path format: {AppData}/Exported/{PackageName}/Classes/
// Files created:
// - {PackageName}/Classes/*.uc (one per UClass)
// - {PackageName}/{PackageName}.upkg (package flags)
```

The `exportScripts` parameter controls whether to export:
- `false`: Full class decompilation via `UClass.Decompile()`
- `true`: Script text only via `UClass.ScriptText.Decompile()` (if available)

### Creating Table Nodes

Table nodes are typically created when populating tree views:

```csharp
// Create export node
var exportNode = new UExportNode();
exportNode.Table = exportTableItem;  // UExportTableItem from UELib
exportNode.Text = exportTableItem.ObjectName;
treeView.Nodes.Add(exportNode);

// Create import node
var importNode = new UImportNode();
importNode.Table = importTableItem;  // UImportTableItem from UELib
importNode.Text = importTableItem.ObjectName;
treeView.Nodes.Add(importNode);
```

Both node types add a dummy "Loading..." child node in their constructors to enable the expand icon. The actual child nodes are built lazily when `Expanded()` is called.

### Accessing Node Data

Components can access table node data through interfaces:

```csharp
// Via IContainsTable interface
if (selectedNode is IContainsTable tableNode)
{
    UObjectTableItem table = tableNode.Table;
    // Access table metadata
}

// Via IDecompilableObject interface
if (selectedNode is IDecompilableObject decompilableNode)
{
    string decompiledText = decompilableNode.Decompile();
    // Display in text editor
}

// Direct casting for type-specific operations
if (selectedNode is UExportNode exportNode)
{
    UExportTableItem exportTable = exportNode.Table;
    // Access export-specific properties
}
```

Sources: [UE Explorer/ExportHelpers.cs:50-84](), [UE Explorer/UI/Nodes/TableNodes.cs:8-20]()

---


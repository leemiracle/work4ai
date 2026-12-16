<!-- source: DeepWiki mcp.deepwiki.com · repo lucasg/Dependencies · page 4 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dependencies/Program.cs](Dependencies/Program.cs)
- [DependenciesGui/App.xaml.cs](DependenciesGui/App.xaml.cs)
- [DependenciesGui/DependencyModuleList.xaml](DependenciesGui/DependencyModuleList.xaml)
- [DependenciesGui/DependencyModuleList.xaml.cs](DependenciesGui/DependencyModuleList.xaml.cs)
- [DependenciesGui/DependencyWindow.xaml](DependenciesGui/DependencyWindow.xaml)
- [DependenciesGui/DependencyWindow.xaml.cs](DependenciesGui/DependencyWindow.xaml.cs)
- [DependenciesGui/Images/Reference.png](DependenciesGui/Images/Reference.png)
- [DependenciesGui/Models/ModuleInfo.cs](DependenciesGui/Models/ModuleInfo.cs)
- [DependenciesGui/Shell32IconExtractor.cs](DependenciesGui/Shell32IconExtractor.cs)
- [DependenciesLib/BinaryCache.cs](DependenciesLib/BinaryCache.cs)

</details>



This document provides an overview of the user interfaces available in the Dependencies project. Dependencies offers two main interfaces for analyzing PE (Portable Executable) file dependencies: a command-line interface (CLI) and a graphical user interface (GUI). Both interfaces leverage the same core analysis engine but present results in different ways suited to different use cases.

For information about the core analysis components, see [PE Analysis Core](#2.3). For details on the native bridge that enables PE file analysis, see [Native Bridge](#2.4).

## 1. Interface Overview

Dependencies provides two distinct user interface options:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Dependencies.exe\nCommand-Line Interface"]
        GUI["DependenciesGui.exe\nWPF Application"]
    end
    
    subgraph "Core Functionality"
        DL["DependenciesLib\nAnalysis Engine"]
        BC["BinaryCache\nPE File Handler"]
        FR["File Resolution"]
    end
    
    CLI --> DL
    GUI --> DL
    DL --> BC
    DL --> FR
    
    subgraph "User Settings"
        S1["Tree Building Mode"]
        S2["Binary Cache Option"]
        S3["Path Display Format"]
    end
    
    S1 --> DL
    S2 --> BC
    S3 --> |"Affects display in"| CLI
    S3 --> |"Affects display in"| GUI
```

The diagram illustrates how both interfaces connect to the same core functionality while providing different user experiences.

Sources: [Dependencies/Program.cs:693-891](), [DependenciesGui/App.xaml.cs:17-170]()

## 2. Command-Line Interface

The CLI (`Dependencies.exe`) is designed for scripting, automation, and quick analysis of PE files. It offers various commands to extract specific information from binaries.

### 2.1 Command Structure and Options

```mermaid
flowchart LR
    subgraph "Dependencies.exe"
        CmdParser["Command Parser\n(NDesk.Options)"]
    end
    
    subgraph "Commands"
        K["knowndll\nList Known DLLs"]
        A["apisets\nList API Set Redirections"]
        M["manifest\nShow PE Manifest"]
        S["sxsentries\nShow SxS Dependencies"]
        I["imports\nList Module Imports"]
        E["exports\nList Module Exports"]
        AR["assemblyrefs\nShow Assembly References"]
        MR["modulerefs\nShow Module References"]
        C["chain\nFull Dependency Chain"]
        ML["modules\nList Resolved Modules"]
    end
    
    subgraph "Global Options"
        J["json\nJSON Output Format"]
        CA["cache\nUse Binary Cache"]
        D["depth\nLimit Recursion Depth"]
    end
    
    CmdParser --> K
    CmdParser --> A
    CmdParser --> M
    CmdParser --> S
    CmdParser --> I
    CmdParser --> E
    CmdParser --> AR
    CmdParser --> MR
    CmdParser --> C
    CmdParser --> ML
    
    CmdParser --> J
    CmdParser --> CA
    CmdParser --> D
```

All commands operate on a target PE file, except for `knowndll` and `apisets`, which display system-wide information.

Sources: [Dependencies/Program.cs:783-807](), [Dependencies/Program.cs:821-889]()

### 2.2 Available Commands and Examples

| Command | Description | Example |
|---------|-------------|---------|
| `-knowndll` | Lists all known DLLs registered in the system | `Dependencies.exe -knowndll` |
| `-apisets` | Lists all API set schema redirections | `Dependencies.exe -apisets` |
| `-manifest` | Shows the embedded manifest of a PE file | `Dependencies.exe -manifest sample.dll` |
| `-sxsentries` | Shows all Side-by-Side assembly dependencies | `Dependencies.exe -sxsentries app.exe` |
| `-imports` | Lists all imports of a module | `Dependencies.exe -imports kernel32.dll` |
| `-exports` | Lists all exports of a module | `Dependencies.exe -exports ntdll.dll` |
| `-chain` | Displays the full dependency chain | `Dependencies.exe -chain -depth=2 app.exe` |
| `-modules` | Lists all resolved modules | `Dependencies.exe -modules app.exe` |

Sources: [Dependencies/Program.cs:694-780]()

### 2.3 Output Formats

The CLI supports two output formats:

1. **Text Output** (default): Human-readable format with descriptive headers and formatting
2. **JSON Output** (with `-json` flag): Machine-readable JSON format suitable for parsing

```
# Text output example (simplified)
[-] Import listing for file : C:\Windows\System32\kernel32.dll
Import from module ntdll.dll :
	Function NtCreateFile
	Function NtOpenFile
	...

# JSON output would structure the same data in JSON format
```

Sources: [Dependencies/Program.cs:695-709]()

## 3. Graphical User Interface

The GUI (`DependenciesGui.exe`) provides an interactive environment for analyzing dependencies visually, with multiple synchronized views of the module information.

### 3.1 Main Window and Layout

```mermaid
classDiagram
    class MainWindow {
        +OpenNewDependencyWindow(string)
        +PopulateRecentFilesMenuItems()
    }
    
    class DependencyWindow {
        +PE Pe
        +DllTreeView TreeView
        +ModulesList ModulesView
        +ImportList ImportsView
        +ExportList ExportsView
        +ConstructDependencyTree()
    }
    
    class ModuleTreeViewItem {
        +DisplayModuleInfo ModuleInfo
        +bool HasErrors
        +bool HasChildErrors
    }
    
    class DisplayModuleInfo {
        +string ModuleName
        +string Filepath
        +ModuleFlag Flags
        +List~PeImport~ Imports
        +List~PeExport~ Exports
    }
    
    MainWindow "1" *-- "*" DependencyWindow : contains
    DependencyWindow "1" *-- "1" DllTreeView : contains
    DependencyWindow "1" *-- "1" DependencyModuleList : contains as ModulesList
    DependencyWindow "1" *-- "1" DependencyImportList : contains as ImportList
    DependencyWindow "1" *-- "1" DependencyExportList : contains as ExportList
    DllTreeView "1" *-- "*" ModuleTreeViewItem : contains
    ModuleTreeViewItem "1" --> "1" DisplayModuleInfo : references
```

The GUI layout is divided into several panels:
- Tree View (left): Hierarchical view of the dependency tree
- Import/Export Lists (right top/bottom): Details of imports and exports
- Module List (bottom): Tabular view of all resolved modules

Sources: [DependenciesGui/DependencyWindow.xaml:1-226](), [DependenciesGui/DependencyWindow.xaml.cs:509-570]()

### 3.2 Dependency Tree View

The tree view displays the hierarchical structure of module dependencies, starting from the root PE file.

```mermaid
graph TD
    Root["Root Module"] --> Dep1["Dependency 1"]
    Root --> Dep2["Dependency 2"]
    Dep1 --> SubDep1["Sub-Dependency 1.1"]
    Dep1 --> SubDep2["Sub-Dependency 1.2"]
    Dep2 --> SubDep3["Sub-Dependency 2.1"]
    
    style Root fill:white,stroke:black
    style Dep1 fill:white,stroke:black
    style Dep2 fill:white,stroke:black
    style SubDep1 fill:white,stroke:black
    style SubDep2 fill:white,stroke:black
    style SubDep3 fill:white,stroke:black
```

Each node in the tree represents a module (DLL or EXE) and uses visual indicators to show:
- Module type (icon based on file type)
- Error status (red overlay for not found modules)
- Warning status (orange overlay for modules with children errors)
- Special indicators (delay-load DLLs, API sets)

Sources: [DependenciesGui/DependencyWindow.xaml.cs:226-507](), [DependenciesGui/Shell32IconExtractor.cs:134-171]()

### 3.3 Module List View

The module list provides a tabular view of all modules involved in the dependency tree.

Columns include:
- Module name/path
- CPU architecture (x86, x64, ARM)
- Module type (DLL, EXE)
- File size
- Image base
- Entry point
- Checksum information

Users can sort by any column and filter the list to find specific modules.

Sources: [DependenciesGui/DependencyModuleList.xaml:1-119](), [DependenciesGui/DependencyModuleList.xaml.cs:59-123]()

### 3.4 Import and Export Views

When a module is selected in either the tree view or module list:
- Import List: Shows all functions imported by the selected module
- Export List: Shows all functions exported by the selected module

These lists help identify specific function dependencies between modules.

Sources: [DependenciesGui/DependencyWindow.xaml.cs:190-202]()

## 4. Shared Behavior and Configuration

Both interfaces share several configuration options that affect analysis behavior.

### 4.1 Tree Building Behavior

Controls how deeply dependencies are analyzed, configured via:
- In GUI: Settings menu
- In CLI: `-depth` parameter

```mermaid
flowchart TD
    TB["Tree Building Options"] --> CH["Child Only\nOnly direct dependencies"]
    TB --> RD["Recursive on Direct Imports\nRecursive for direct imports only"]
    TB --> RF["Recursive\nFull recursive analysis"]
    
    subgraph "Memory vs Depth Trade-off"
        CH --> |"Low Memory\nLimited Depth"| LM["👍"]
        RF --> |"High Memory\nFull Depth"| HM["👍"]
    end
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:48-101]()

### 4.2 Binary Cache Option

Controls how PE files are loaded to prevent file locking issues:

```mermaid
flowchart LR
    BC["Binary Cache Option"] --> YC["Yes (Default)\nCopy to temp location\nPrevents file locking"]
    BC --> NC["No\nAccess files directly\nFaster but locks files"]
```

This option is particularly important when analyzing files that might be in use by other processes.

Sources: [DependenciesLib/BinaryCache.cs:38-54](), [DependenciesGui/DependencyWindow.xaml.cs:108-159]()

### 4.3 Path Display Option

Controls how module paths are displayed throughout the UI:
- Full paths: Complete file system path
- Filenames only: Just the filename portion

This setting is applied consistently across both interfaces.

Sources: [DependenciesGui/Models/ModuleInfo.cs:204-255]()

## 5. UI Process Flow

The following diagram illustrates how user actions in the interfaces flow through to the core analysis components:

```mermaid
sequenceDiagram
    participant User
    participant UI as "CLI/GUI Interface"
    participant DL as "DependenciesLib"
    participant BC as "BinaryCache"
    participant PR as "PE Resolution"
    
    User->>UI: Open PE File
    UI->>DL: Request Analysis
    DL->>BC: Load PE File
    
    alt BinaryCache Enabled
        BC->>BC: Copy to Cache Directory
    else BinaryCache Disabled
        BC->>BC: Access File Directly
    end
    
    BC-->>DL: Return PE Object
    DL->>PR: Resolve Dependencies
    PR-->>DL: Return Resolved Modules
    
    loop For Each Dependency
        DL->>BC: Load Dependency
        BC-->>DL: Return Dependency PE
        DL->>DL: Process Recursively (Based on Tree Building Option)
    end
    
    DL-->>UI: Return Analysis Results
    UI-->>User: Display Results
```

Sources: [DependenciesGui/DependencyWindow.xaml.cs:924-990](), [DependenciesLib/BinaryCache.cs:402-457]()

## 6. User Interface Features

### 6.1 Contextual Actions

Both interfaces provide contextual actions for working with modules:

In the GUI:
- Find module in tree/list
- Open module in separate instance
- Open in external PE viewer
- Copy module path to clipboard
- View module search order

Sources: [DependenciesGui/DependencyWindow.xaml.cs:432-497](), [DependenciesGui/Models/ModuleInfo.cs:367-472]()

### 6.2 Visual Indicators

The GUI uses visual indicators to highlight issues:

- Red overlay: Module not found or has missing imports
- Orange overlay: Module has a child with errors
- Clock icon: Delay-loaded module
- Reference icon: CLR reference

These indicators help quickly identify problematic areas in the dependency tree.

Sources: [DependenciesGui/Shell32IconExtractor.cs:134-171](), [DependenciesGui/DependencyWindow.xaml:104-155]()

## 7. Error Handling and Edge Cases

Both interfaces handle various error conditions:

- Not found modules
- Invalid PE files
- Missing imports
- API set redirections
- SxS assembly resolution failures
- CLR assembly resolution issues

The interfaces provide appropriate error messages and visual indicators to help diagnose these issues.

Sources: [DependenciesGui/DependencyWindow.xaml.cs:550-571](), [DependenciesGui/DependencyWindow.xaml.cs:675-691]()

---


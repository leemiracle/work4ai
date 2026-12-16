# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of HexRaysCodeXplorer, an advanced IDA Pro plugin designed for automated reverse engineering of C++ applications and complex malware. This overview covers the plugin's purpose, architecture, core capabilities, and integration approach with the IDA Pro ecosystem.

For detailed usage instructions, see [User Guide](#2). For technical implementation details, see [Architecture](#3) and [Developer Guide](#4).

## Purpose and Scope

HexRaysCodeXplorer is a Hex-Rays Decompiler plugin that automates the reconstruction and analysis of C++ code structures during reverse engineering processes. The plugin addresses the complexity of analyzing modern C++ applications and sophisticated malware by providing automated type reconstruction, object exploration, and advanced code visualization capabilities.

**Primary Goals:**
- Automate C++ object type reconstruction from binary code
- Provide comprehensive virtual table (VTBL) and RTTI analysis
- Enable advanced code navigation and visualization
- Support batch processing for large-scale malware analysis
- Integrate seamlessly with IDA Pro's existing workflows

**Target Applications:**
- Complex malware analysis (Stuxnet, Flame, Equation, Animal Farm)
- C++ application reverse engineering
- Large-scale automated analysis scenarios
- Security research and vulnerability analysis

Sources: [README.md:16-18](), [README.md:40-42]()

## Plugin Architecture Overview

HexRaysCodeXplorer implements a modular architecture that integrates deeply with IDA Pro's plugin system and the Hex-Rays Decompiler SDK. The plugin consists of several specialized analysis engines that work together to provide comprehensive reverse engineering capabilities.

### System Integration Architecture

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro Core"]
        HexRays["Hex-Rays Decompiler"]
        UI["IDA User Interface"]
        DB["IDA Database"]
    end
    
    subgraph "HexRaysCodeXplorer Plugin"
        CodeXplorer["CodeXplorer.cpp<br/>Main Plugin Controller"]
        TypeRecon["TypeReconstructor<br/>Type Analysis Engine"]
        ObjectExplorer["ObjectExplorer<br/>VTBL/RTTI Analysis"]
        MicroExtract["MicrocodeExtractor<br/>Microcode Analysis"]
        CtreeExtract["CtreeExtractor<br/>C-tree Analysis"]
    end
    
    subgraph "Analysis Components"
        GCCParser["GCCTypeInfo<br/>GCCVtableInfo"]
        MSVCParser["MSVCObjectParser<br/>RTTICompleteObjectLocator"]
        Common["Common.h<br/>SDK Integration"]
    end
    
    IDA --> CodeXplorer
    HexRays --> CodeXplorer
    UI --> CodeXplorer
    DB --> CodeXplorer
    
    CodeXplorer --> TypeRecon
    CodeXplorer --> ObjectExplorer
    CodeXplorer --> MicroExtract
    CodeXplorer --> CtreeExtract
    
    TypeRecon --> GCCParser
    ObjectExplorer --> MSVCParser
    TypeRecon --> Common
    ObjectExplorer --> Common
    MicroExtract --> Common
    CtreeExtract --> Common
```

Sources: Based on architectural analysis from provided diagrams

### Core Processing Pipeline

```mermaid
flowchart TD
    BinaryLoad["Binary Loaded in IDA"] --> PluginInit["Plugin Initialization<br/>CodeXplorer.cpp"]
    PluginInit --> UserAction{"User Action<br/>Context Menu/Shortcut"}
    
    UserAction -->|"REconstruct Type"| TypeRecon["TypeReconstructor Engine"]
    UserAction -->|"Object Explorer"| ObjExplorer["ObjectExplorer Analysis"]
    UserAction -->|"Extract Ctrees"| CtreeExt["CtreeExtractor"]
    UserAction -->|"Microcode Analysis"| MicroExt["MicrocodeExtractor"]
    
    TypeRecon --> FormatDetect{"Compiler Format Detection"}
    ObjExplorer --> FormatDetect
    
    FormatDetect -->|"GCC"| GCCParse["GCCTypeInfo<br/>GCCVtableInfo"]
    FormatDetect -->|"MSVC"| MSVCParse["MSVCObjectParser<br/>RTTICompleteObjectLocator"]
    
    GCCParse --> StructBuild["Structure Building<br/>ReconstructableType"]
    MSVCParse --> StructBuild
    
    StructBuild --> IDASync["IDA Database Sync<br/>Local Types Update"]
    CtreeExt --> FileExport["File Export<br/>Batch Processing"]
    MicroExt --> Visualization["Microcode Visualization"]
    
    IDASync --> UIUpdate["UI Updates<br/>Output Window"]
```

Sources: [README.md:42-48](), [README.md:97-104]()

## Core Capabilities

### Automatic Type Reconstruction

The plugin's primary feature is automated reconstruction of C++ object types from binary code. This capability analyzes decompiled code to identify object instances and automatically generates corresponding C structures.

**Key Components:**
- `TypeReconstructor` - Main analysis engine
- `ReconstructableType` - Internal type representation
- Format-specific parsers (`GCCTypeInfo`, `MSVCObjectParser`)
- Integration with IDA's local type storage

**Process Flow:**
1. User selects variable holding object pointer
2. Plugin analyzes memory layout and virtual function references
3. Automatically generates C structures
4. Updates IDA's local type database
5. Enables enhanced code navigation

Sources: [README.md:42-50]()

### Virtual Function Table Analysis

HexRaysCodeXplorer provides comprehensive VTBL identification and analysis through the Object Explorer interface.

**Features:**
- Automatic VTBL structure generation
- RTTI object parsing and analysis
- Cross-reference tracking
- Navigation support for virtual function calls

**Implementation:**
- `ObjectExplorer` - Main VTBL analysis engine
- `VTBL_info_t` - Virtual table information storage
- Custom IDA view window for results display
- Support for both GCC and MSVC RTTI formats

Sources: [README.md:52-54](), [README.md:78-95]()

### Advanced Code Analysis and Visualization

The plugin extends IDA Pro's analysis capabilities with specialized code visualization and extraction features.

**C-tree Analysis:**
- `CtreeExtractor` - Processes Hex-Rays C-tree representations
- Interactive graph visualization of decompiled code structure
- Position-synchronized highlighting with pseudocode window
- Batch extraction with SHA1 hashing for large-scale analysis

**Microcode Analysis:**
- `MicrocodeExtractor` - Processes Hex-Rays microcode representations
- Low-level intermediate representation analysis
- Specialized viewer for microcode inspection

Sources: [README.md:56-68]()

## Integration with IDA Pro

### Plugin System Integration

```mermaid
graph LR
    subgraph "IDA Plugin Framework"
        PluginEntry["Plugin Entry Point<br/>PLUGIN object"]
        ActionSys["IDA Action System<br/>Context Menus"]
        EventSys["Event Handling<br/>IDA Callbacks"]
    end
    
    subgraph "UI Integration"
        ContextMenu["Right-click Context Menu<br/>Pseudocode Window"]
        CustomViews["Custom View Windows<br/>Object Explorer"]
        OutputWindow["Output Window<br/>Results Display"]
        GraphView["Graph Visualization<br/>C-tree Display"]
    end
    
    subgraph "Data Integration"
        LocalTypes["IDA Local Types<br/>Structure Storage"]
        Database["IDA Database<br/>Analysis Results"]
        CrossRefs["Cross-References<br/>Navigation Support"]
    end
    
    PluginEntry --> ContextMenu
    ActionSys --> ContextMenu
    EventSys --> CustomViews
    
    ContextMenu --> LocalTypes
    CustomViews --> Database
    GraphView --> CrossRefs
```

Sources: [README.md:36-38](), [README.md:70-76]()

### Batch Processing Support

The plugin supports automated batch processing for large-scale analysis scenarios, particularly valuable for malware research involving thousands of samples.

**Batch Mode Features:**
- Command-line interface integration
- Automated type and C-tree extraction
- Configurable processing filters (function name prefixes)
- File output for analysis results
- Non-interactive operation mode

**Usage Example:**
```
idaq.exe -OHexRaysCodeXplorer:dump_types:dump_ctrees:CRYPTOcrypto_path_to_idb
```

Sources: [README.md:97-104]()

## Platform and Compatibility

HexRaysCodeXplorer supports comprehensive cross-platform deployment with build systems for Windows, Linux, and macOS environments.

**Supported Platforms:**
- Windows (x86/x64) - Visual Studio project
- Linux (x86/x64) - Makefile-based build
- macOS (x86/x64) - Xcode project and Makefile
- CMake cross-platform build system

**IDA Pro Integration:**
- Focuses on latest IDA Pro and Hex-Rays Decompiler versions
- C/C++ implementation for stability and performance
- Direct SDK integration for optimal compatibility

Sources: [README.md:30-34](), [README.md:106-131]()

## Key Use Cases

### Malware Analysis
- Automated analysis of sophisticated malware families
- C++ object reconstruction in packed/obfuscated code
- Large-scale campaign analysis using batch processing
- RTTI-based malware family classification

### Application Reverse Engineering
- Commercial C++ application analysis
- Library and framework understanding
- Vulnerability research and exploit development
- Code quality assessment and security auditing

### Research and Education
- Decompiler technology research
- C++ reverse engineering methodology development
- Security conference presentations and demonstrations
- Academic research in program analysis

Sources: [README.md:16-18](), [README.md:134-142]()

---

# Page: Features

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/HexRaysCodeXplorer/CodeXplorer.cpp](src/HexRaysCodeXplorer/CodeXplorer.cpp)

</details>



This document provides a comprehensive overview of the HexRaysCodeXplorer plugin's capabilities and feature set. The plugin extends IDA Pro's Hex-Rays Decompiler with advanced reverse engineering tools focused on C++ object analysis, type reconstruction, and code visualization.

For detailed usage instructions of individual features, see [User Guide](#2). For technical architecture details, see [Architecture](#3).

## Core Analysis Features

HexRaysCodeXplorer provides automated analysis capabilities that enhance reverse engineering workflows by reconstructing high-level program structures from binary code.

### Type Reconstruction System

The plugin's primary feature automatically reconstructs C++ class structures and object types through the `TypeReconstructor` engine. The system analyzes binary patterns, RTTI structures, and virtual table layouts to infer original source code structures.

```mermaid
graph TB
    subgraph "Type Reconstruction Pipeline"
        UserSelection["User selects variable/object"]
        ReconstructAction["reconstruct_type_cb()"]
        TypeReconstructor["TypeReconstructor class"]
        FormatParser["IObjectFormatParser"]
        MSVCParser["MSVCObjectFormatParser"]
        GCCParser["GCCObjectFormatParser"]
    end
    
    subgraph "Analysis Components"
        RTTIAnalysis["RTTI Structure Analysis"]
        VTBLAnalysis["Virtual Table Analysis"]
        TypeBuilding["ReconstructableType building"]
    end
    
    subgraph "Output Generation"
        IDATypes["IDA Local Types"]
        StructureDisplay["Structure Display"]
        VTBLStructures["VTBL C-structures"]
    end
    
    UserSelection --> ReconstructAction
    ReconstructAction --> TypeReconstructor
    TypeReconstructor --> FormatParser
    FormatParser --> MSVCParser
    FormatParser --> GCCParser
    
    MSVCParser --> RTTIAnalysis
    GCCParser --> RTTIAnalysis
    TypeReconstructor --> VTBLAnalysis
    RTTIAnalysis --> TypeBuilding
    VTBLAnalysis --> TypeBuilding
    
    TypeBuilding --> IDATypes
    TypeBuilding --> StructureDisplay
    VTBLAnalysis --> VTBLStructures
```

The reconstruction process supports both MSVC and GCC object formats through specialized parsers that handle compiler-specific RTTI and vtable layouts.

**Sources:** [README.md:42-51](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:696](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:557-568]()

### Object Format Parsing

HexRaysCodeXplorer implements a pluggable parser architecture through the `IObjectFormatParser` interface, with concrete implementations for major compiler toolchains:

| Parser Class | Compiler Support | Key Features |
|-------------|------------------|--------------|
| `MSVCObjectFormatParser` | Microsoft Visual C++ | MSVC RTTI parsing, `RTTICompleteObjectLocator` analysis |
| `GCCObjectFormatParser` | GNU Compiler Collection | GCC vtable parsing, `GCCTypeInfo`/`GCCVtableInfo` extraction |

The parser selection occurs automatically during initialization through `init_object_format_parser()` based on detected compiler signatures.

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:553-568](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:49]()

### Virtual Function Table Analysis

The plugin automatically identifies and analyzes virtual function tables during type reconstruction. When vtable references are detected, the system generates corresponding C-structures with names following the pattern `struct_<basename>_VTABLE_<offset>`.

**Sources:** [README.md:52-54](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:578]()

## Visualization and Navigation Features

### C-tree Graph Visualization

The `display_ctree_graph()` function creates interactive graph representations of decompiled functions using the Hex-Rays C-tree intermediate representation. The graph nodes correspond to `citem_t` elements from the decompiler's internal structure.

```mermaid
graph TB
    subgraph "C-tree Graph System"
        UserAction["User triggers Ctrl-Alt-T"]
        DisplayFunction["display_ctree_graph()"]
        GraphBuilder["graph_builder_t"]
        CallGraph["callgraph_t"]
    end
    
    subgraph "Graph Components"
        CtreeItems["citem_t nodes"]
        GraphNodes["Interactive graph nodes"]
        EdgeConnections["Parent-child edges"]
    end
    
    subgraph "User Interaction"
        GraphViewer["create_graph_viewer()"]
        CallbackHandler["gr_callback()"]
        NodeHighlight["Cursor position highlighting"]
    end
    
    UserAction --> DisplayFunction
    DisplayFunction --> GraphBuilder
    GraphBuilder --> CallGraph
    
    GraphBuilder --> CtreeItems
    CtreeItems --> GraphNodes
    GraphBuilder --> EdgeConnections
    
    CallGraph --> GraphViewer
    GraphViewer --> CallbackHandler
    CallbackHandler --> NodeHighlight
```

The graph visualization supports interactive navigation with double-click functionality to jump to corresponding assembly addresses and real-time highlighting synchronized with cursor position in the pseudocode window.

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:326-359](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:84-136](), [README.md:56-58]()

### Object Explorer Interface

The Object Explorer provides a dedicated interface for navigating virtual table structures through `display_vtbl_objects()`. The system calls `search_objects()` to locate vtables and presents them in a custom IDA view with the following capabilities:

- Automatic VTBL structure generation in IDA local types
- Interactive navigation with jump-to-address functionality  
- Cross-reference analysis via "Show XREFS to VTBL"
- RTTI object parsing and display

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:573-582](), [README.md:78-95]()

### Navigation Enhancements

#### Virtual Function Call Navigation
After type reconstruction, virtual function calls become navigable structure fields, enabling direct mouse-click navigation to target functions.

#### Jump to Disassembly
The `decompiled_line_to_disasm_cb()` function provides seamless navigation from pseudocode lines to corresponding assembly instructions through the `ctree_to_disasm()` API.

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:516-525](), [README.md:70-76]()

## Data Extraction Features

### Ctree Extraction System

HexRaysCodeXplorer provides comprehensive ctree extraction capabilities through multiple interfaces:

```mermaid
graph LR
    subgraph "Ctree Extraction Methods"
        ItemView["show_current_citem_in_custom_view()"]
        FileExtract["extract_all_ctrees()"]
        BatchDump["dump_funcs_ctree()"]
    end
    
    subgraph "Processing Components"
        CtreeDumper["ctree_dumper_t"]
        SHA1Hash["SHA1 hash calculation"]
        FileOutput["File output generation"]
    end
    
    subgraph "Output Formats"
        CustomView["Custom view display"]
        ExtractedFiles["Extracted ctree files"]
        BatchFiles["Batch processed files"]
    end
    
    ItemView --> CtreeDumper
    FileExtract --> SHA1Hash
    BatchDump --> FileOutput
    
    CtreeDumper --> CustomView
    SHA1Hash --> ExtractedFiles
    FileOutput --> BatchFiles
```

The extraction system supports both interactive single-item viewing and bulk processing modes with SHA1 hash calculation for content verification.

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:529-549](), [README.md:60-66]()

### Type Information Export

The `extract_all_types()` function provides comprehensive type information export, including both original IDA types and reconstructed structures generated by the plugin.

**Sources:** [README.md:68](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:697]()

### Microcode Analysis

The plugin includes microcode extraction and visualization through `display_micvrocode_explorer()`, which interfaces with the `MicrocodeExtractor` component to provide low-level intermediate representation analysis.

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:587-593](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:700]()

## Batch Processing Features

HexRaysCodeXplorer supports automated batch processing for large-scale analysis workflows through command-line parameter parsing.

### Batch Mode Configuration

The plugin accepts colon-separated parameters through `parse_plugin_options()`:

| Parameter | Function | Description |
|-----------|----------|-------------|
| `dump_types` | Enables type extraction | Exports all type information to files |
| `dump_ctrees` | Enables ctree extraction | Exports function ctrees with SHA1 hashes |
| `CRYPTO<prefix>` | Sets function filter | Processes only functions matching the specified prefix |

### Batch Execution Flow

```mermaid
sequenceDiagram
    participant "IDA CLI" as CLI
    participant "Plugin Init" as Init  
    participant "Option Parser" as Parser
    participant "Type Extractor" as TypeExt
    participant "Ctree Extractor" as CtreeExt
    participant "File System" as FS
    
    CLI->>Init: Launch with options
    Init->>Parser: parse_plugin_options()
    Parser->>Init: Return parsed flags
    
    alt dump_types enabled
        Init->>TypeExt: extract_all_types()
        TypeExt->>FS: Write type data
        TypeExt->>FS: Create "codexplorer_types_done"
    end
    
    alt dump_ctrees enabled  
        Init->>CtreeExt: dump_funcs_ctree()
        CtreeExt->>FS: Write ctree data
        CtreeExt->>FS: Create "codexplorer_ctrees_done"
    end
    
    Init->>CLI: Exit after processing
```

The batch mode creates completion marker files (`codexplorer_types_done`, `codexplorer_ctrees_done`) to indicate successful processing completion.

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:634-659](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:791-813](), [README.md:97-104]()

## User Interface Integration

### Context Menu System

HexRaysCodeXplorer integrates with IDA's pseudocode window through the `hxe_populating_popup` event handler, which attaches plugin actions to the right-click context menu:

```mermaid
graph TB
    subgraph "Action Registration System"
        ActionDescs["k_action_descs[]"]
        ActionHandlers["menu_action_handler instances"]
        HotkeyConfig["Hotkey configuration"]
    end
    
    subgraph "Context Menu Actions"
        CtreeGraph["Display Ctree Graph (Ctrl-Alt-T)"]
        ObjectExplorer["Object Explorer (O)"]
        ReconstructType["REconstruct Type (R)"]
        ExtractTypes["Extract Types to File (S)"]
        ExtractCtrees["Extract Ctrees to File (C)"]
        CtreeItemView["Ctree Item View (V)"]
        MicrocodeView["Microcode View (Ctrl-Shift-M)"]
        JumpDisasm["Jump to Disasm (J)"]
        ShowOffset["Show/Copy item offset (Q)"]
        RenameVars["Rename vars (E)"]
    end
    
    subgraph "Handler Functions"
        DisplayCtreeGraph["display_ctree_graph()"]
        DisplayVtblObjects["display_vtbl_objects()"]
        ReconstructTypeCb["reconstruct_type_cb()"]
        ExtractAllTypes["extract_all_types()"]
        ExtractAllCtrees["extract_all_ctrees()"]
    end
    
    ActionDescs --> ActionHandlers
    ActionHandlers --> CtreeGraph
    ActionHandlers --> ObjectExplorer
    ActionHandlers --> ReconstructType
    ActionHandlers --> ExtractTypes
    ActionHandlers --> ExtractCtrees
    ActionHandlers --> CtreeItemView
    ActionHandlers --> MicrocodeView
    ActionHandlers --> JumpDisasm
    ActionHandlers --> ShowOffset
    ActionHandlers --> RenameVars
    
    CtreeGraph --> DisplayCtreeGraph
    ObjectExplorer --> DisplayVtblObjects
    ReconstructType --> ReconstructTypeCb
    ExtractTypes --> ExtractAllTypes
    ExtractCtrees --> ExtractAllCtrees
```

Each action includes configurable hotkey assignments loaded from the `codeexplorer.cfg` configuration file through the `g_opts[]` array.

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:602-621](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:705-716](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:719-731]()

### Additional Utility Features

#### WinDbg Integration
The `show_offset_in_windbg_format()` function generates WinDbg-compatible offset strings in the format `modulename+0xoffset` and copies them to the system clipboard for debugging workflows.

#### Variable Renaming
The `rename_simple_expr()` function implements automatic variable renaming to resolve naming conflicts by applying numeric postfixes (`_2`, `_3`, etc.) to duplicate variable names through the `renamer_t` visitor class.

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:465-512](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:448-462](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:142-212]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/HexRaysCodeXplorer.sln](src/HexRaysCodeXplorer.sln)
- [src/HexRaysCodeXplorer.xcodeproj/project.pbxproj](src/HexRaysCodeXplorer.xcodeproj/project.pbxproj)
- [src/HexRaysCodeXplorer/HexRaysCodeXplorer.vcxproj](src/HexRaysCodeXplorer/HexRaysCodeXplorer.vcxproj)
- [src/HexRaysCodeXplorer/Makefile.osx](src/HexRaysCodeXplorer/Makefile.osx)
- [src/HexRaysCodeXplorer/ObjectExplorer.h](src/HexRaysCodeXplorer/ObjectExplorer.h)
- [src/HexRaysCodeXplorer/makefile.lnx](src/HexRaysCodeXplorer/makefile.lnx)
- [src/HexRaysCodeXplorer/makefile.mac](src/HexRaysCodeXplorer/makefile.mac)
- [src/HexRaysCodeXplorer/makefile7.mac](src/HexRaysCodeXplorer/makefile7.mac)
- [src/cmake/FindIdaSdk.cmake](src/cmake/FindIdaSdk.cmake)

</details>



This document provides comprehensive instructions for building, installing, and configuring the HexRaysCodeXplorer plugin across all supported platforms. The material covers prerequisite setup, platform-specific compilation procedures, installation steps, and initial configuration.

For information about using the plugin's features after installation, see [User Guide](#2). For details about the internal architecture, see [Architecture](#3).

## Prerequisites

Before building HexRaysCodeXplorer, you must obtain and configure the required development dependencies. The plugin requires both the IDA Pro SDK and Hex-Rays Decompiler SDK.

### Required Components

| Component | Purpose | Location |
|-----------|---------|----------|
| IDA Pro SDK | Core IDA integration APIs | `$IDADIR/idasdk/` or separate directory |
| Hex-Rays SDK | Decompiler integration APIs | `$IDADIR/plugins/hexrays_sdk/` |
| C++ Compiler | Platform-specific build tools | Visual Studio, GCC, or Clang |

### SDK Configuration

The build system expects the Hex-Rays SDK to be located at `$IDADIR/plugins/hexrays_sdk` by default. If your setup differs, you'll need to specify custom paths during the build process.

**Dependency Relationships:**
```mermaid
graph TD
    HRC["HexRaysCodeXplorer Plugin"]
    IDA_SDK["IDA Pro SDK"]
    HEXRAYS_SDK["Hex-Rays Decompiler SDK"] 
    IDA_CORE["IDA Pro Installation"]
    COMPILER["C++ Compiler"]
    
    HRC --> IDA_SDK
    HRC --> HEXRAYS_SDK
    HEXRAYS_SDK --> IDA_CORE
    IDA_SDK --> IDA_CORE
    HRC --> COMPILER
    
    IDA_SDK -.-> |"Headers: pro.h, ida.hpp"| HRC
    HEXRAYS_SDK -.-> |"Headers: hexrays.hpp"| HRC
```

Sources: [README.md:108-111](), [src/HexRaysCodeXplorer/HexRaysCodeXplorer.vcxproj:112-113](), [src/HexRaysCodeXplorer/makefile.lnx:10-11]()

## Platform-Specific Build Instructions

### Windows (Visual Studio)

The Windows build uses Visual Studio with a custom property sheet for SDK path configuration.

#### Build Steps

1. **Configure SDK Paths**: Edit `src/HexRaysCodeXplorer/PropertySheet.props` and update the `IDADIR` and `IDASDK` variables:
   ```xml
   <PropertyGroup>
     <IDADIR>C:\Program Files\IDA Pro 7.x</IDADIR>
     <IDASDK>C:\idasdk</IDASDK>
   </PropertyGroup>
   ```

2. **Open Solution**: Load `src/HexRaysCodeXplorer.sln` in Visual Studio

3. **Build Configurations**: Build both 32-bit and 64-bit variants:
   - `Release | x64` → `HexRaysCodeXplorer.dll`
   - `Release x64 | x64` → `HexRaysCodeXplorer64.dll`

The Visual Studio project automatically handles compiler flags, library linking, and output directory configuration.

**Visual Studio Build Configuration:**
```mermaid
graph LR
    SOLUTION["HexRaysCodeXplorer.sln"]
    PROJECT["HexRaysCodeXplorer.vcxproj"]
    PROPS["PropertySheet.props"]
    
    CONFIG32["Release | x64"]
    CONFIG64["Release x64 | x64"]
    
    OUTPUT32["HexRaysCodeXplorer.dll"]
    OUTPUT64["HexRaysCodeXplorer64.dll"]
    
    SOLUTION --> PROJECT
    PROJECT --> PROPS
    PROJECT --> CONFIG32
    PROJECT --> CONFIG64
    
    CONFIG32 --> OUTPUT32
    CONFIG64 --> OUTPUT64
    
    PROPS -.-> |"IDADIR, IDASDK"| CONFIG32
    PROPS -.-> |"IDADIR, IDASDK"| CONFIG64
```

Sources: [README.md:108-111](), [src/HexRaysCodeXplorer.sln](), [src/HexRaysCodeXplorer/HexRaysCodeXplorer.vcxproj:58-70]()

### Linux

The Linux build uses traditional makefiles with environment variable configuration.

#### Build Commands

```bash
cd src/HexRaysCodeXplorer/

# Set environment variables
export IDA_DIR="/path/to/ida"
export IDA_SDK="/path/to/idasdk" 

# Build 32-bit version
EA64=0 make -f makefile.lnx

# Build 64-bit version  
EA64=1 make -f makefile.lnx

# Install to IDA plugins directory
EA64=0 make -f makefile.lnx install
EA64=1 make -f makefile.lnx install
```

The makefile automatically detects the build target based on the `EA64` environment variable and links against the appropriate IDA libraries (`lida` or `lida64`).

Sources: [README.md:113-116](), [src/HexRaysCodeXplorer/makefile.lnx:36-45](), [src/HexRaysCodeXplorer/makefile.lnx:58-59]()

### macOS

macOS supports both traditional makefile builds and Xcode project builds.

#### Makefile Build (Recommended)

```bash
cd src/HexRaysCodeXplorer/

# Set environment variables
export IDA_DIR="/Applications/IDA Pro 7.0/ida.app/Contents/MacOS"
export IDA_SDK="/Applications/IDA Pro 7.0/ida.app/Contents/MacOS/idasdk"

# Build both variants
make -f makefile7.mac

# Install
make -f makefile7.mac install
```

#### Xcode Build (Alternative)

Open `HexRaysCodeXplorer.xcodeproj` in Xcode and build the targets directly.

The macOS build outputs `.dylib` files (IDA 7.0+) instead of the older `.pmc` format.

Sources: [README.md:118-124](), [src/HexRaysCodeXplorer/makefile7.mac:29-42](), [src/HexRaysCodeXplorer.xcodeproj/project.pbxproj]()

### CMake (Cross-Platform)

The CMake build system provides a unified interface across all platforms with automatic SDK detection.

#### Build Steps

```bash
cd src/HexRaysCodeXplorer/
mkdir build && cd build

# Configure with SDK paths
cmake .. \
  -DIdaSdk_ROOT_DIR="/path/to/idasdk" \
  -DHexRaysSdk_ROOT_DIR="/path/to/hexrays_sdk"

# Build
cmake --build . --config Release
```

The CMake system uses custom find modules to locate and configure the IDA and Hex-Rays SDKs automatically.

**CMake Build Flow:**
```mermaid
graph TD
    CMAKE_CONFIG["cmake .. -DIdaSdk_ROOT_DIR=... -DHexRaysSdk_ROOT_DIR=..."]
    FIND_IDA["FindIdaSdk.cmake"]
    FIND_HEXRAYS["FindHexRaysSdk.cmake"]
    
    PLATFORM_DETECT["Platform Detection"]
    TARGET_CONFIG["Target Configuration"]
    
    BUILD_32["32-bit Target"]
    BUILD_64["64-bit Target"]
    
    OUTPUT_32["HexRaysCodeXplorer.dll/.so/.dylib"]
    OUTPUT_64["HexRaysCodeXplorer64.dll/.so/.dylib"]
    
    CMAKE_CONFIG --> FIND_IDA
    CMAKE_CONFIG --> FIND_HEXRAYS
    
    FIND_IDA --> PLATFORM_DETECT
    FIND_HEXRAYS --> PLATFORM_DETECT
    
    PLATFORM_DETECT --> TARGET_CONFIG
    TARGET_CONFIG --> BUILD_32
    TARGET_CONFIG --> BUILD_64
    
    BUILD_32 --> OUTPUT_32
    BUILD_64 --> OUTPUT_64
```

Sources: [README.md:126-130](), [src/cmake/FindIdaSdk.cmake:59-76](), [src/cmake/FindIdaSdk.cmake:220-229]()

## Installation Process

After building the plugin binaries, they must be installed in IDA Pro's plugins directory for automatic loading.

### Installation Locations

| Platform | Plugin Directory | File Extensions |
|----------|------------------|-----------------|
| Windows | `%IDADIR%\plugins\` | `.dll` |
| Linux | `$IDA_DIR/plugins/` | `.so` |
| macOS | `$IDA_DIR/plugins/` | `.dylib` |

### Manual Installation

Copy the built plugin files to the appropriate directory:

```bash
# Windows
copy HexRaysCodeXplorer.dll "%IDADIR%\plugins\"
copy HexRaysCodeXplorer64.dll "%IDADIR%\plugins\"

# Linux/macOS  
cp HexRaysCodeXplorer.so $IDA_DIR/plugins/
cp HexRaysCodeXplorer64.so $IDA_DIR/plugins/
```

### Automated Installation

Most build systems include install targets:

```bash
# Linux makefile
make -f makefile.lnx install

# macOS makefile  
make -f makefile7.mac install

# CMake
cmake --build . --target install
```

**Installation Architecture:**
```mermaid
graph LR
    BUILD_OUTPUT["Build Output"]
    PLUGINS_DIR["IDA Plugins Directory"]
    IDA_STARTUP["IDA Startup Process"]
    PLUGIN_LOAD["Plugin Loading"]
    
    BUILD_OUTPUT --> |"Copy/Install"| PLUGINS_DIR
    
    PLUGINS_DIR --> |"Scan *.dll/*.so/*.dylib"| IDA_STARTUP
    IDA_STARTUP --> |"PLUGIN export"| PLUGIN_LOAD
    
    BUILD_OUTPUT -.-> |"HexRaysCodeXplorer.dll"| PLUGINS_DIR
    BUILD_OUTPUT -.-> |"HexRaysCodeXplorer64.dll"| PLUGINS_DIR
```

Sources: [src/HexRaysCodeXplorer/makefile.lnx:58-59](), [src/HexRaysCodeXplorer/makefile7.mac:40-42](), [src/HexRaysCodeXplorer/HexRaysCodeXplorer.vcxproj:79-88]()

## Verification and Testing

### Plugin Loading Verification

1. **Start IDA Pro**: Launch IDA and load any binary file
2. **Check Plugin Menu**: Verify that HexRaysCodeXplorer appears in the plugins menu
3. **Test Context Menu**: Right-click in the Hex-Rays pseudocode window to confirm the plugin's context menu items appear

### Common Issues

| Issue | Cause | Solution |
|-------|--------|----------|
| Plugin not loading | Missing dependencies | Verify IDA SDK and Hex-Rays SDK versions match IDA installation |
| Build errors | Wrong SDK paths | Update `PropertySheet.props` or environment variables |
| Architecture mismatch | Wrong binary bitness | Ensure 32-bit IDA uses 32-bit plugin, 64-bit IDA uses 64-bit plugin |

### Debug Configuration

For development builds, use debug configurations that include symbol information and additional debugging features. Debug builds link against debug versions of the IDA libraries when available.

Sources: [src/HexRaysCodeXplorer/HexRaysCodeXplorer.vcxproj:105-122](), [src/HexRaysCodeXplorer/makefile.lnx:61-70]()

## Configuration Options

The plugin supports several configuration options through environment variables and command-line parameters for batch processing scenarios.

### Batch Mode Configuration

The plugin supports automated batch processing through command-line arguments:

```bash
idaq.exe -OHexRaysCodeXplorer:dump_types:dump_ctrees:CRYPTOcrypto_path_to_idb
```

This configuration enables automatic type dumping and C-tree extraction for functions matching specified prefixes.

Sources: [README.md:101-104]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/HexRaysCodeXplorer/CodeXplorer.cpp](src/HexRaysCodeXplorer/CodeXplorer.cpp)

</details>



This document provides comprehensive guidance for using the HexRaysCodeXplorer plugin within IDA Pro for reverse engineering tasks. It covers the primary user workflows and interface interactions for C++ code analysis, type reconstruction, and advanced decompilation features.

For detailed installation and build instructions, see [Installation and Setup](#1.2). For in-depth coverage of specific analysis techniques, refer to the specialized guides: [Type Reconstruction](#2.1), [Object Explorer](#2.2), [Microcode Analysis](#2.3), [C-tree Analysis and Visualization](#2.4), and [Batch Processing](#2.5).

## Plugin Access and Interface Integration

The HexRaysCodeXplorer plugin integrates seamlessly with IDA Pro's Hex-Rays Decompiler through context menus and keyboard shortcuts. All plugin functionality is accessible through the right-click context menu in the Pseudocode window.

### Context Menu Actions

```mermaid
flowchart TD
    A["Pseudocode Window"] --> B["Right-click Context Menu"]
    B --> C["display_ctree_graph<br/>Ctrl-Alt-T"]
    B --> D["object_explorer<br/>O"]
    B --> E["reconstruct_type<br/>R"]
    B --> F["extract_types_to_file<br/>S"]
    B --> G["extract_ctrees_to_file<br/>C"]
    B --> H["ctree_item_view<br/>V"]
    B --> I["microcode_view<br/>Ctrl-Shift-M"]
    B --> J["jump_to_disasm<br/>J"]
    B --> K["show_copy_item_offset<br/>Q"]
    B --> L["rename_vars<br/>E"]
```

**Plugin Action Integration Workflow**

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:602-620](), [README.md:36-41]()

### Keyboard Shortcuts

The plugin registers the following keyboard shortcuts for quick access:

| Action | Shortcut | Function |
|--------|----------|----------|
| Display Ctree Graph | `Ctrl-Alt-T` | `display_ctree_graph` |
| Object Explorer | `O` | `display_vtbl_objects` |
| REconstruct Type | `R` | `reconstruct_type_cb` |
| Jump to Disasm | `J` | `decompiled_line_to_disasm_cb` |
| Extract Types to File | `S` | `extract_all_types` |
| Extract Ctrees to File | `C` | `extract_all_ctrees` |
| Ctree Item View | `V` | `show_current_citem_in_custom_view` |
| Microcode View | `Ctrl-Shift-M` | `display_micvrocode_explorer` |
| Show/Copy Item Offset | `Q` | `show_offset_in_windbg_format` |
| Rename Variables | `E` | `rename_simple_expr` |

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:64-76](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:705-716]()

## Primary Analysis Workflows

### Type Analysis and Reconstruction Workflow

```mermaid
flowchart TD
    A["Select Variable/Object in Pseudocode"] --> B["Right-click → REconstruct Type"]
    B --> C["TypeReconstructor.analyze()"]
    C --> D{"Compiler Format Detection"}
    D -->|MSVC| E["MSVCObjectFormatParser"]
    D -->|GCC| F["GCCObjectFormatParser"]
    E --> G["Parse RTTI Structures"]
    F --> G
    G --> H["Extract Type Information"]
    H --> I["Build ReconstructableType"]
    I --> J["Update IDA Local Types"]
    J --> K["Display Results in Output Window"]
```

**Automatic Type Reconstruction Process**

The type reconstruction feature analyzes selected variables to automatically infer C++ class structures, virtual function tables, and inheritance relationships. Users select a variable holding a pointer to an object instance and invoke the reconstruction process.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:553-568](), [README.md:42-49]()

### Object and VTBL Analysis Workflow

```mermaid
flowchart TD
    A["Right-click → Object Explorer"] --> B["search_objects()"]
    B --> C["object_explorer_form_init()"]
    C --> D["Scan Binary Segments"]
    D --> E["Identify VTBL Structures"]
    E --> F["Parse RTTI Information"]
    F --> G["Generate C-Structures"]
    G --> H["Display in Custom View Window"]
    H --> I["Navigate VTBL List"]
    I --> J["Show Cross-References"]
    I --> K["Jump to Assembly View"]
```

**Object Explorer Navigation Interface**

The Object Explorer provides a specialized interface for navigating virtual function tables and RTTI structures. It automatically generates corresponding C-structures for identified virtual tables and provides navigation capabilities.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:573-582](), [README.md:78-96]()

## Advanced Analysis Features

### C-tree Visualization and Navigation

The plugin provides sophisticated C-tree visualization capabilities through the `display_ctree_graph` function. This feature creates an interactive graph representing the decompiled routine in `citem_t` terms.

```mermaid
graph TD
    A["Current Function in Pseudocode"] --> B["display_ctree_graph()"]
    B --> C["graph_builder_t.apply_to()"]
    C --> D["Build Interactive Graph"]
    D --> E["Create Graph Viewer Widget"]
    E --> F["Highlight Current Cursor Position"]
    F --> G["Enable Node Navigation"]
    G --> H["Support Double-click Jump to Assembly"]
```

**C-tree Graph Generation and Display**

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:326-359](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:84-136]()

### Microcode Analysis Interface

The microcode analysis feature provides access to the internal microcode representation used by the Hex-Rays decompiler, accessible through `display_micvrocode_explorer`.

```mermaid
flowchart LR
    A["Pseudocode Window"] --> B["microcode_view Action"]
    B --> C["clear_cached_cfuncs()"]
    C --> D["show_microcode_explorer()"]
    D --> E["Microcode Viewer Window"]
    E --> F["Low-level IR Analysis"]
```

**Microcode Explorer Access Flow**

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:587-593]()

### Variable Renaming and Code Navigation

The plugin includes utilities for automatic variable renaming and code navigation:

- **Variable Renaming**: The `rename_simple_expr` function automatically renames duplicating variables with `_2`, `_3` postfixes
- **Disassembly Navigation**: The `decompiled_line_to_disasm_cb` function jumps from pseudocode lines to corresponding assembly code
- **Offset Display**: The `show_offset_in_windbg_format` function displays addresses in WinDbg-compatible format

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:448-462](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:516-525](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:465-512]()

## Batch Processing and Automation

The plugin supports non-interactive batch processing through command-line parameters. This feature enables automated analysis of multiple binary files without user interaction.

### Batch Mode Command Structure

```bash
idaq.exe -OHexRaysCodeXplorer:dump_types:dump_ctrees:CRYPTOcrypto_path_to_idb
```

**Batch Processing Parameters**

```mermaid
flowchart TD
    A["Command Line Options"] --> B["parse_plugin_options()"]
    B --> C{"Parameter Type"}
    C -->|dump_types| D["extract_all_types()"]
    C -->|dump_ctrees| E["dump_funcs_ctree()"]
    C -->|CRYPTO prefix| F["Filter Functions by Prefix"]
    D --> G["Create codexplorer_types_done marker"]
    E --> H["Create codexplorer_ctrees_done marker"]
    F --> I["Process Matching Functions Only"]
```

**Batch Mode Parameter Processing**

The batch mode supports three primary parameters:
- `dump_types`: Extracts all type information to files
- `dump_ctrees`: Dumps C-tree representations to files  
- `CRYPTO<prefix>`: Processes only functions with specified name prefix

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:634-659](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:791-813](), [README.md:97-104]()

## File Export and Analysis Output

The plugin provides comprehensive export capabilities for analysis results:

- **Type Export**: `extract_all_types` exports reconstructed type information and IDA local types
- **C-tree Export**: `extract_all_ctrees` dumps C-tree representations with SHA1 hashes
- **Custom Views**: Results are displayed in specialized IDA custom view windows

These export features enable integration with external analysis tools and support for large-scale malware analysis workflows.

Sources: [README.md:64-68](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:697-698]()

---

# Page: Type Reconstruction

# Type Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/HexRaysCodeXplorer/TypeExtractor.cpp](src/HexRaysCodeXplorer/TypeExtractor.cpp)
- [src/HexRaysCodeXplorer/TypeReconstructor.cpp](src/HexRaysCodeXplorer/TypeReconstructor.cpp)

</details>



Type Reconstruction is the core automated analysis feature of HexRaysCodeXplorer that automatically infers C++ class structures from decompiled code patterns. This system analyzes how variables are accessed and used within functions to reconstruct their underlying data structures, creating IDA local types that can be applied to improve code readability and navigation.

For information about analyzing existing RTTI structures, see [Object Explorer](#2.2). For batch processing of type extraction across multiple functions, see [Batch Processing](#2.5).

## Purpose and User Interface

The Type Reconstruction system allows reverse engineers to automatically generate structure definitions for C++ objects by analyzing their usage patterns in decompiled code. Users can trigger reconstruction by right-clicking on a variable in the Hex-Rays pseudocode window and selecting "REconstruct Type" from the context menu.

```mermaid
flowchart TD
    A["User selects variable in pseudocode"] --> B["Right-click context menu"]
    B --> C["Select 'REconstruct Type'"]
    C --> D["reconstruct_type_cb() invoked"]
    D --> E["type_builder_t analyzes C-tree"]
    E --> F["Structure definition created"]
    F --> G["Type applied to variable"]
    G --> H["Pseudocode refreshed"]
```

**Reconstruction Process Overview**

Sources: [src/HexRaysCodeXplorer/TypeReconstructor.cpp:617-690](), [README.md:42-48]()

## Core Components

The type reconstruction system consists of several key classes and structures that work together to analyze code patterns and build type definitions.

### type_reference Structure

The `type_reference` struct represents a single field reference discovered during analysis, tracking offset, size, and type information.

| Field | Purpose |
|-------|---------|
| `type` | IDA type information (`tinfo_t`) |
| `hlpr_off` | Offset from helper function analysis |
| `hlpr_size` | Size from helper function analysis |
| `final_off` | Calculated final field offset |
| `final_size` | Calculated final field size |
| `is_pointer` | Whether field is a pointer type |

Sources: [src/HexRaysCodeXplorer/TypeReconstructor.cpp:43-76]()

### type_builder_t Class

The main analysis engine extends `ctree_parentee_t` to traverse the decompiled function's C-tree structure and identify field access patterns.

```mermaid
classDiagram
    class type_builder_t {
        +std::set~qstring~ expression_to_match
        +std::map~int, struct_filed~ structure
        +visit_expr(cexpr_t* e) int
        +get_structure(qstring name) tid_t
        +check_memptr(struct_filed& str_fld) bool
        +check_ptr(cexpr_t* e, struct_filed& str_fld) bool
        +check_idx(struct_filed& str_fld) bool
        +check_helper(citem_t* parent, int& offs, int& size) bool
    }
    
    class ctree_parentee_t {
        +parents: qvector~citem_t*~
        +apply_to(citem_t* item, citem_t* parent)
    }
    
    type_builder_t --|> ctree_parentee_t
```

**Key Analysis Methods**

Sources: [src/HexRaysCodeXplorer/TypeReconstructor.cpp:148-181](), [src/HexRaysCodeXplorer/TypeReconstructor.cpp:470-501]()

## Pattern Recognition System

The reconstruction engine identifies several types of field access patterns in the decompiled C-tree to determine structure layout.

### Memory Pointer Access (`check_memptr`)

Detects direct memory access patterns like `variable->field` where the offset is explicitly calculated.

### Pointer Arithmetic (`check_ptr`) 

Analyzes complex pointer arithmetic expressions including:
- Addition operations (`cot_add`)
- Type casting (`cot_cast`) 
- Pointer dereferencing (`cot_ptr`)
- Helper function calls (LOBYTE, HIBYTE, etc.)

### Array Indexing (`check_idx`)

Identifies array-style access patterns `variable[index]` to determine field positions.

```mermaid
flowchart LR
    A["cexpr_t* expression"] --> B{"Expression Type?"}
    B -->|"cot_var"| C["check_ptr()"]
    B -->|"cot_memptr"| D["check_memptr()"]
    B -->|"cot_idx"| E["check_idx()"]
    
    C --> F["Analyze parent chain"]
    D --> G["Extract offset/size"]
    E --> H["Calculate array index"]
    
    F --> I["struct_filed entry"]
    G --> I
    H --> I
    I --> J["structure map"]
```

**Pattern Analysis Flow**

Sources: [src/HexRaysCodeXplorer/TypeReconstructor.cpp:315-426](), [src/HexRaysCodeXplorer/TypeReconstructor.cpp:251-295](), [src/HexRaysCodeXplorer/TypeReconstructor.cpp:428-464]()

## Structure Generation Process

Once field patterns are identified, the system generates IDA structure definitions and integrates them with the local type system.

### Virtual Function Table Detection

The system automatically detects virtual function table assignments and creates corresponding VTBL structures when analyzing assignment expressions.

```mermaid
sequenceDiagram
    participant TB as type_builder_t
    participant VT as VTBL Detection
    participant IDA as IDA Type System
    participant UI as User Interface
    
    TB->>VT: get_vftbl(assignment_expr)
    VT->>VT: Validate VTBL address
    VT->>TB: Return VTBL EA
    TB->>IDA: create_vtbl_struct()
    IDA->>IDA: Generate VTBL structure
    TB->>IDA: add_struc_member() with VTBL type
    IDA->>UI: Update structure display
```

**VTBL Integration Process**

### Structure Creation Workflow

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `get_structure(name)` | Create new IDA structure |
| 2 | `add_struc_member()` | Add each discovered field |
| 3 | `create_typedef()` | Generate type definition |
| 4 | `set_lvar_type()` | Apply type to variable |
| 5 | `refresh_ctext()` | Update pseudocode display |

Sources: [src/HexRaysCodeXplorer/TypeReconstructor.cpp:520-602](), [src/HexRaysCodeXplorer/TypeReconstructor.cpp:297-313]()

## Entry Points and Integration

The type reconstruction system provides multiple entry points for different use cases within the plugin architecture.

### Interactive Reconstruction

The primary user interface is through the context menu callback `reconstruct_type_cb()` which handles user-initiated reconstruction from the pseudocode window.

### Programmatic Interface

The system also provides programmatic interfaces for batch processing:

```cpp
bool reconstruct_type(cfuncptr_t cfunc, const qstring& var_name, const qstring& type_name)
bool reconstruct_type(const reconstruct_type_params_t& params)
```

### Helper Function Detection

The system includes specialized logic for handling IDA's helper functions like `LOBYTE`, `HIBYTE`, `LOWORD`, and `HIWORD` which are commonly used for accessing parts of larger data types.

```mermaid
graph TB
    A["Helper Function Call"] --> B{"Helper Type?"}
    B -->|"LOBYTE"| C["offset=0, size=1"]
    B -->|"HIBYTE"| D["offset=3, size=1"] 
    B -->|"BYTE1"| E["offset=1, size=1"]
    B -->|"BYTE2"| F["offset=2, size=1"]
    B -->|"LOWORD"| G["offset=0, size=2"]
    B -->|"HIWORD"| H["offset=2, size=2"]
    
    C --> I["Update field reference"]
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
```

**Helper Function Offset Calculation**

Sources: [src/HexRaysCodeXplorer/TypeReconstructor.cpp:198-249](), [src/HexRaysCodeXplorer/TypeReconstructor.cpp:617-690](), [src/HexRaysCodeXplorer/TypeReconstructor.cpp:692-741]()

## Type System Integration

The reconstructed types are fully integrated with IDA Pro's type system, allowing them to be used throughout the analysis workflow. The system creates proper `tinfo_t` objects and registers them in IDA's local type storage, making them available for manual editing and reuse across functions.

All generated structures follow IDA's naming conventions and include proper member flags for different data types (byte, word, dword, qword) and pointer references, ensuring compatibility with IDA's analysis and display systems.

Sources: [src/HexRaysCodeXplorer/TypeReconstructor.cpp:659-672](), [src/HexRaysCodeXplorer/TypeExtractor.cpp:188-232]()

---

# Page: Object Explorer

# Object Explorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/HexRaysCodeXplorer/ObjectExplorer.cpp](src/HexRaysCodeXplorer/ObjectExplorer.cpp)

</details>



The Object Explorer is a specialized interface within HexRaysCodeXplorer that provides comprehensive analysis and navigation capabilities for virtual function tables (VTBLs) and Runtime Type Information (RTTI) structures found in compiled C++ binaries. This component automates the discovery, parsing, and visualization of object-oriented programming constructs that are typically difficult to analyze manually in reverse engineering workflows.

For information about automatic type reconstruction using identified objects, see [Type Reconstruction](#2.1). For broader code analysis features, see [C-tree Analysis and Visualization](#2.4).

## Core Functionality

The Object Explorer performs two primary analysis modes: automated scanning of binary segments to locate virtual function tables, and RTTI-based object discovery. The system maintains persistent lists of discovered objects and provides interactive navigation through a custom IDA Pro viewer interface.

### Virtual Table Discovery

The Object Explorer implements a multi-pass scanning strategy to identify virtual function tables across different binary segments:

```mermaid
flowchart TD
    A["search_objects()"] --> B["find_vtables_rtti()"]
    A --> C["find_vtables()"]
    
    B --> D["object_format_parser.get_rtti_info()"]
    D --> E["rtti_vftables map"]
    
    C --> F["scan .rdata segment"]
    C --> G["scan .data segment"]
    C --> H["scan other data segments"]
    
    F --> I["process_vtbl()"]
    G --> I
    H --> I
    
    I --> J["get_vtbl_info()"]
    J --> K["VTBL_info_t structure"]
    
    E --> L["vtbl_t_list"]
    K --> L
    L --> M["object_explorer_form_init()"]
```

The discovery process prioritizes RTTI-based detection when available, falling back to heuristic-based scanning of data segments. Each identified virtual table is validated through cross-reference analysis and instruction pattern matching.

Sources: [src/HexRaysCodeXplorer/ObjectExplorer.cpp:276-396]()

### Data Structure Management

The Object Explorer maintains several key data structures to track discovered objects:

| Structure | Type | Purpose |
|-----------|------|---------|
| `vtbl_t_list` | `qvector<VTBL_info_t>` | Master list of discovered virtual tables |
| `vtbl_list` | `qvector<qstring>` | Display strings for UI presentation |
| `rtti_vftables` | `std::unordered_map<ea_t, VTBL_info_t>` | RTTI-discovered virtual tables |
| `VTBL_info_t` | struct | Individual virtual table metadata |

The `VTBL_info_t` structure contains essential metadata including start address (`ea_begin`), end address (`ea_end`), method count (`methods`), and associated name (`vtbl_name`).

Sources: [src/HexRaysCodeXplorer/ObjectExplorer.cpp:45-49]()

## User Interface Components

### Main Explorer Window

The Object Explorer presents discovered virtual tables through a custom IDA Pro viewer window created by `object_explorer_form_init()`. The interface displays a formatted list of virtual tables with their address ranges, names, and method counts.

```mermaid
graph TD
    A["object_explorer_form_init()"] --> B["create_empty_widget()"]
    B --> C["object_explorer_info_t"]
    C --> D["create_custom_viewer()"]
    D --> E["create_code_viewer()"]
    
    F["Custom Viewer Handlers"] --> G["ct_object_explorer_keyboard()"]
    F --> H["ct_object_explorer_dblclick()"]
    F --> I["ui_object_explorer_callback()"]
    
    G --> J["Key 'S': make_vtbl_struct_cb()"]
    G --> K["Key 'X': show_vtbl_xrefs_window_cb()"]
    G --> L["ESC: close_widget()"]
    
    H --> M["jumpto() vtbl address"]
    I --> N["Context menu popup"]
    I --> O["Hint generation"]
```

### Interactive Features

The Object Explorer supports multiple interaction modes:

**Keyboard Shortcuts:**
- `S`: Generate IDA structure for selected virtual table
- `X`: Display cross-references to selected virtual table  
- `ESC`: Close the Object Explorer window

**Mouse Operations:**
- Double-click: Navigate to virtual table address in IDA View
- Hover: Display detailed virtual table contents as hint

**Context Menu Actions:**
- "Make VTBL_Struct": Create corresponding IDA local type
- "Show all XREFS to VTBL": Open cross-reference analysis window

Sources: [src/HexRaysCodeXplorer/ObjectExplorer.cpp:490-512](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:515-528]()

### Cross-Reference Analysis

The cross-reference functionality provides detailed analysis of virtual table usage throughout the binary:

```mermaid
flowchart LR
    A["show_vtbl_xrefs_window_cb()"] --> B["get_xrefs_to_vtbl()"]
    B --> C["get_first_dref_to()"]
    C --> D["get_next_dref_to()"]
    D --> E["xref_addr vector"]
    D --> F["xref_list strings"]
    
    E --> G["create_custom_viewer()"]
    F --> G
    G --> H["ct_vtbl_xrefs_window_dblclick()"]
    H --> I["jumpto() reference location"]
```

Sources: [src/HexRaysCodeXplorer/ObjectExplorer.cpp:420-434](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:455-484]()

## Virtual Table Analysis Workflow

### Detection Process

The virtual table detection implements a sophisticated validation system that examines both structural characteristics and usage patterns:

```mermaid
flowchart TD
    A["process_vtbl()"] --> B["get_vtbl_info()"]
    B --> C{"has_xref() && has_any_name()"}
    C -->|No| D["ea_sect += EA_SIZE"]
    C -->|Yes| E["get_first_dref_to()"]
    
    E --> F["check_vtable_load_instruction()"]
    F --> G{"Valid mov/lea instruction?"}
    G -->|No| H["get_next_dref_to()"]
    G -->|Yes| I["Validate vtable structure"]
    
    I --> J["Scan method pointers"]
    J --> K{"is_code() at target?"}
    K -->|No| L["Break scan"]
    K -->|Yes| M["ea_address += EA_SIZE"]
    M --> N{"has_xref() at new address?"}
    N -->|Yes| L
    N -->|No| J
    
    L --> O{"methods > 1?"}
    O -->|Yes| P["Add to vtbl_t_list"]
    O -->|No| D
```

This process ensures that identified virtual tables contain valid function pointers and exhibit expected cross-reference patterns characteristic of C++ vtable usage.

Sources: [src/HexRaysCodeXplorer/ObjectExplorer.cpp:89-145](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:150-181]()

### Structure Generation

When users request structure creation via the 'S' key or context menu, the Object Explorer generates corresponding IDA local types through `create_vtbl_struct()`:

```mermaid
graph LR
    A["make_vtbl_struct_cb()"] --> B["create_vtbl_struct()"]
    B --> C["add_struc()"]
    C --> D["Parse method addresses"]
    D --> E["add_struc_member()"]
    E --> F["set_member_name()"]
    F --> G["Generated structure in IDA"]
    
    H["VTBL_info_t"] --> I["ea_begin"]
    H --> J["ea_end"] 
    H --> K["vtbl_name"]
    I --> B
    J --> B
    K --> B
```

The generated structures include proper member names derived from function names when available, creating meaningful C-style representations of the virtual function tables.

Sources: [src/HexRaysCodeXplorer/ObjectExplorer.cpp:206-273](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:405-413]()

## Integration Architecture

### Object Format Parser Integration

The Object Explorer integrates with the broader HexRaysCodeXplorer architecture through the object format parser system:

```mermaid
graph TB
    A["Object Explorer"] --> B["object_format_parser"]
    B --> C["GCCObjectFormatParser"]
    B --> D["MSVCObjectParser"]
    
    C --> E["GCC RTTI Structures"]
    D --> F["MSVC RTTI Structures"]
    
    E --> G["rtti_vftables map"]
    F --> G
    
    G --> H["vtbl_t_list integration"]
    H --> I["UI Display Lists"]
    
    J["IDA Pro SDK"] --> K["Custom Viewer API"]
    J --> L["Structure API"]
    J --> M["Cross-reference API"]
    
    K --> A
    L --> A
    M --> A
```

This architecture allows the Object Explorer to leverage compiler-specific RTTI parsing while maintaining a unified interface for virtual table analysis across different object formats.

Sources: [src/HexRaysCodeXplorer/ObjectExplorer.cpp:276-303](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:26-31]()

### IDA Pro Integration Points

The Object Explorer utilizes multiple IDA Pro SDK subsystems to provide seamless integration with the reverse engineering workflow:

| Integration Point | SDK Components | Purpose |
|------------------|----------------|---------|
| Custom Viewer | `create_custom_viewer()`, `simpleline_place_t` | Primary interface display |
| Structure System | `add_struc()`, `add_struc_member()` | Local type generation |
| Navigation | `jumpto()`, `get_custom_viewer_place()` | Address navigation |
| Cross-references | `get_first_dref_to()`, `get_next_dref_to()` | Usage analysis |
| UI Notifications | `hook_to_notification_point()` | Event handling |

Sources: [src/HexRaysCodeXplorer/ObjectExplorer.cpp:644-688](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:564-613]()

---

# Page: Microcode Analysis

# Microcode Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer/CMakeLists.txt](src/HexRaysCodeXplorer/CMakeLists.txt)
- [src/HexRaysCodeXplorer/Compat.cpp](src/HexRaysCodeXplorer/Compat.cpp)
- [src/HexRaysCodeXplorer/Compat.h](src/HexRaysCodeXplorer/Compat.h)
- [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp](src/HexRaysCodeXplorer/MicrocodeExtractor.cpp)
- [src/HexRaysCodeXplorer/MicrocodeExtractor.h](src/HexRaysCodeXplorer/MicrocodeExtractor.h)
- [src/HexRaysCodeXplorer/ReconstructableType.h](src/HexRaysCodeXplorer/ReconstructableType.h)
- [src/HexRaysCodeXplorer/gcc_rtti_til.h](src/HexRaysCodeXplorer/gcc_rtti_til.h)
- [src/HexRaysCodeXplorer/reconstructed_place_t.cpp](src/HexRaysCodeXplorer/reconstructed_place_t.cpp)

</details>



The microcode analysis subsystem provides advanced visualization and exploration capabilities for Hex-Rays decompiler microcode. This system allows reverse engineers to examine the low-level intermediate representation generated by the decompiler at various optimization stages, providing deep insights into code structure and behavior.

For information about C-tree analysis and visualization, see [C-tree Analysis and Visualization](#2.4). For batch processing of microcode extraction, see [Batch Processing](#2.5).

## Overview

The microcode analysis system extracts and visualizes the microcode intermediate representation (IR) generated by IDA Pro's Hex-Rays decompiler. Microcode is a platform-independent representation that sits between assembly code and high-level C code, providing a structured view of program logic at different optimization maturity levels.

**Key Features:**
- Interactive microcode text viewer with syntax highlighting
- Control flow graph visualization of microcode blocks  
- Individual microinstruction dependency graphs
- Support for multiple microcode maturity levels
- Keyboard-driven navigation and exploration

**Sources:** [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:1-596](), [src/HexRaysCodeXplorer/MicrocodeExtractor.h:1-218]()

## System Architecture

The microcode analysis system consists of several interconnected components that handle extraction, processing, and visualization of microcode data.

```mermaid
graph TD
    subgraph "User Interface Layer"
        UI_Explorer["show_microcode_explorer()"]
        UI_Maturity["ask_desired_maturity()"]
        UI_Keyboard["ct_keyboard()"]
    end
    
    subgraph "Data Management"
        Sample["sample_info_t"]
        MBA["mbl_array_t*"]
        Dumper["mblock_dumper_t"]
    end
    
    subgraph "Visualization Components"
        TextViewer["Custom Text Viewer"]
        BlockGraph["microcode_graph_container"]
        InstGraph["microcode_instruction_graph_container"]
    end
    
    subgraph "Graph Building"
        MicroGraph["microcode_instruction_graph"]
        GraphBuilder["Graph Builder Logic"]
    end
    
    subgraph "Hex-Rays Integration"
        GenMicro["gen_microcode()"]
        PrintMicro["mba->print()"]
        MaturityLevels["Maturity Levels"]
    end
    
    UI_Explorer --> UI_Maturity
    UI_Explorer --> GenMicro
    GenMicro --> MBA
    MBA --> Sample
    MBA --> PrintMicro
    PrintMicro --> Dumper
    Sample --> TextViewer
    UI_Keyboard --> BlockGraph
    UI_Keyboard --> InstGraph
    BlockGraph --> GraphBuilder
    InstGraph --> MicroGraph
    UI_Maturity --> MaturityLevels
```

**Sources:** [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:549-596](), [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:106-114]()

## Core Data Structures

The system uses several key data structures to manage microcode data and coordinate between different visualization components.

### sample_info_t Structure

The `sample_info_t` structure serves as the central data container, holding all information needed for microcode analysis and visualization.

```mermaid
classDiagram
    class sample_info_t {
        +TWidget* cv
        +mblock_dumper_t md
        +shared_mbl_array_t mba
        +mba_maturity_t mat
    }
    
    class mblock_dumper_t {
        +strvec_t lines
        +int nline
        +int serial
        +add_line(qstring& qs)
        +print(int indent, char* format)
    }
    
    class shared_mbl_array_t {
        +mbl_array_t* ptr
    }
    
    sample_info_t --> mblock_dumper_t
    sample_info_t --> shared_mbl_array_t
    sample_info_t --> TWidget
```

**Sources:** [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:106-114](), [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:95-104]()

### Virtual Dumper Hierarchy

The system employs a virtual dumper pattern to handle different output formats for microcode text.

**Sources:** [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:38-104]()

## Microcode Processing Pipeline

The microcode analysis follows a structured pipeline from function selection to interactive visualization.

```mermaid
flowchart TD
    Start["User Invokes show_microcode_explorer()"] --> CheckFunc["get_func(get_screen_ea())"]
    CheckFunc --> ValidFunc{"Function Found?"}
    ValidFunc -->|No| Error1["Display Warning"]
    ValidFunc -->|Yes| SelectMaturity["ask_desired_maturity()"]
    
    SelectMaturity --> MaturityDialog["Display Maturity Selection Dialog"]
    MaturityDialog --> MaturitySelected{"Maturity Selected?"}
    MaturitySelected -->|No| End1["Return"]
    MaturitySelected -->|Yes| GenMicrocode["gen_microcode(pfn, &hf, nullptr, 0, mmat)"]
    
    GenMicrocode --> GenSuccess{"Generation Success?"}
    GenSuccess -->|No| Error2["Display Error Message"]
    GenSuccess -->|Yes| CreateSample["Create sample_info_t"]
    
    CreateSample --> DumpMicrocode["mba->print(si->md)"]
    DumpMicrocode --> CreateViewer["create_custom_viewer()"]
    CreateViewer --> SetupHandlers["Setup Keyboard Handlers"]
    SetupHandlers --> DisplayViewer["display_widget()"]
    
    DisplayViewer --> UserInteraction["User Interaction"]
    UserInteraction --> KeyPress{"Key Press?"}
    KeyPress -->|G| ShowBlockGraph["Create microcode_graph_container"]
    KeyPress -->|I| ShowInstGraph["Create microcode_instruction_graph_container"]
    KeyPress -->|ESC| CloseViewer["close_widget()"]
    
    ShowBlockGraph --> GraphDisplay["Display Block Graph"]
    ShowInstGraph --> InstGraphDisplay["Display Instruction Graph"]
    GraphDisplay --> UserInteraction
    InstGraphDisplay --> UserInteraction
    CloseViewer --> Cleanup["Cleanup Resources"]
```

**Sources:** [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:549-596](), [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:531-547]()

## Maturity Level System

The microcode analysis system supports eight different maturity levels, each representing a different stage of optimization in the Hex-Rays decompiler pipeline.

| Maturity Level | Description | Internal Constant |
|---|---|---|
| MMAT_GENERATED | Initial microcode generation | `MMAT_GENERATED` |
| MMAT_PREOPTIMIZED | Pre-optimization phase | `MMAT_PREOPTIMIZED` |  
| MMAT_LOCOPT | Local optimization | `MMAT_LOCOPT` |
| MMAT_CALLS | Call analysis | `MMAT_CALLS` |
| MMAT_GLBOPT1 | Global optimization pass 1 | `MMAT_GLBOPT1` |
| MMAT_GLBOPT2 | Global optimization pass 2 | `MMAT_GLBOPT2` |
| MMAT_GLBOPT3 | Global optimization pass 3 | `MMAT_GLBOPT3` |
| MMAT_LVARS | Local variables analysis | `MMAT_LVARS` |

**Sources:** [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:519-529](), [src/HexRaysCodeXplorer/MicrocodeExtractor.h:145-161]()

## Graph Visualization System

The system provides two types of graph visualization: microcode block graphs and individual microinstruction dependency graphs.

### Microcode Block Graph

The `microcode_graph_container` class manages the visualization of control flow between microcode blocks.

```mermaid
graph TD
    subgraph "microcode_graph_container"
        Container["microcode_graph_container"]
        MBA_Ref["shared_mbl_array_t m_mba"]
        Dumper["mblock_qstring_dumper_t m_mqd"]
        Title["qstring m_title"]
        ViewerName["qstring m_gv_name"]
    end
    
    subgraph "Graph Callback System"
        Callback["mgr_callback()"]
        Refresh["grcode_user_refresh"]
        GetText["grcode_user_text"]
    end
    
    subgraph "IDA Graph Integration"
        GraphViewer["create_graph_viewer()"]
        InteractiveGraph["interactive_graph_t"]
        Edges["mg->add_edge()"]
    end
    
    Container --> MBA_Ref
    Container --> Dumper
    Container --> GraphViewer
    Callback --> Refresh
    Callback --> GetText
    Refresh --> InteractiveGraph
    InteractiveGraph --> Edges
    GetText --> Dumper
```

**Sources:** [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:327-353](), [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:355-409]()

### Microinstruction Dependency Graph

The `microcode_instruction_graph` class builds dependency graphs for individual microinstructions, showing how operands flow between instructions.

**Sources:** [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:116-267](), [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:149-177]()

## Keyboard Interface System

The microcode explorer provides a keyboard-driven interface for navigation and visualization control.

| Key | Function | Implementation |
|---|---|---|
| `G` | Show microcode block graph | Creates `microcode_graph_container` |
| `I` | Show instruction dependency graph | Creates `microcode_instruction_graph_container` |
| `ESC` | Close current viewer | Calls `close_widget()` |

The keyboard handler parses the current line to extract block and instruction numbers for the `I` command, using the format `[block].[instruction]`.

**Sources:** [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:411-486](), [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:488-497]()

## Utility Functions

The system includes several utility functions for microcode analysis and string representation.

### Microcode Type Utilities

The `mopt_t_to_string()` function provides string representations for microcode operand types, supporting all operand types from `mop_z` (none) to `mop_sc` (stack call).

### Microcode Instruction Utilities  

The `mcode_t_to_string()` function generates brief representations of microinstructions, including operand type information for debugging and analysis.

### Operand Comparison

The `equal_mops_ignore_size()` function performs size-agnostic comparison of microcode operands, essential for pattern matching and optimization analysis.

**Sources:** [src/HexRaysCodeXplorer/MicrocodeExtractor.h:37-60](), [src/HexRaysCodeXplorer/MicrocodeExtractor.h:64-142](), [src/HexRaysCodeXplorer/MicrocodeExtractor.h:167-217]()

## Integration with IDA Pro

The microcode analysis system integrates deeply with IDA Pro's user interface and notification systems.

```mermaid
flowchart LR
    subgraph "IDA Pro Systems"
        UI["IDA UI System"]
        HexRays["Hex-Rays Decompiler"]
        Widgets["Widget System"]
        Notifications["Notification System"]
    end
    
    subgraph "Microcode System"
        Explorer["Microcode Explorer"]
        Viewers["Custom Viewers"]
        Graphs["Graph Viewers"]
        Callbacks["UI Callbacks"]
    end
    
    UI --> Explorer
    HexRays --> Explorer
    Explorer --> Viewers
    Viewers --> Widgets
    Graphs --> Widgets
    Callbacks --> Notifications
    Notifications --> UI
```

The system hooks into IDA Pro's notification system through `ui_callback()` to handle widget lifecycle events and resource cleanup.

**Sources:** [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:499-517](), [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:582-595]()

---

# Page: C-tree Analysis and Visualization

# C-tree Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/HexRaysCodeXplorer/CtreeExtractor.cpp](src/HexRaysCodeXplorer/CtreeExtractor.cpp)
- [src/HexRaysCodeXplorer/CtreeGraphBuilder.cpp](src/HexRaysCodeXplorer/CtreeGraphBuilder.cpp)
- [src/HexRaysCodeXplorer/CtreeGraphBuilder.h](src/HexRaysCodeXplorer/CtreeGraphBuilder.h)
- [src/HexRaysCodeXplorer/Utility.cpp](src/HexRaysCodeXplorer/Utility.cpp)

</details>



This document covers the C-tree analysis and visualization features of HexRaysCodeXplorer, which provide deep insights into the Hex-Rays decompiler's internal representation of decompiled code. These features allow reverse engineers to understand how the decompiler processes and represents code structures, making it easier to analyze complex decompiled functions.

For information about general type reconstruction and object analysis, see [Type Reconstruction](#2.1) and [Object Explorer](#2.2). For microcode analysis features, see [Microcode Analysis](#2.3).

## Overview

The C-tree (short for "C tree") is the Hex-Rays decompiler's internal tree-like representation of decompiled code, expressed in terms of `citem_t` structures. Each node in the tree represents a specific code construct (expressions, statements, control flow elements) with associated metadata like addresses, types, and relationships.

HexRaysCodeXplorer provides three main C-tree analysis capabilities:

| Feature | Purpose | Access Method |
|---------|---------|--------------|
| C-tree Graph Visualization | Interactive tree visualization of function structure | Right-click → "Show C-tree Graph" |
| C-tree Item View | Detailed inspection of individual ctree elements | Right-click → "Show Ctree Item" |
| Batch C-tree Extraction | Export ctrees from multiple functions for analysis | Right-click → "Extract Ctrees to File" |

## C-tree Graph Visualization

The graph visualization feature creates an interactive tree diagram showing the hierarchical structure of a decompiled function's C-tree representation.

### Graph Structure and Navigation

```mermaid
graph TD
    Function["Function Entry Point"] --> CTreeRoot["C-tree Root"]
    CTreeRoot --> Block1["Block Statement"]
    CTreeRoot --> Block2["Block Statement"]
    
    Block1 --> Expr1["Expression"]
    Block1 --> Call1["Function Call"]
    Block2 --> If1["If Statement"]
    Block2 --> Return1["Return Statement"]
    
    Expr1 --> Var1["Variable Reference"]
    Expr1 --> Num1["Numeric Constant"]
    Call1 --> CallTarget["Call Target"]
    Call1 --> Args["Arguments"]
    
    If1 --> Condition["Condition Expression"]
    If1 --> ThenBranch["Then Branch"]
    If1 --> ElseBranch["Else Branch"]
```

**C-tree Graph Node Types and Visualization**

The graph uses different visual indicators for different node types:

- **Expression nodes** (`cit_expr`): Displayed with dark blue background
- **Block statements** (`cit_block`): Displayed with blue background  
- **Current cursor position**: Highlighted with special coloring (color value 2000)
- **Other nodes**: Default coloring based on node type

Each node displays:
- C-tree element type name (e.g., `cot_call`, `cot_var`, `cit_if`)
- Associated address (`ea`)
- Type information for typed expressions
- Additional context (function names, member offsets, sizes)

**Sources:** [src/HexRaysCodeXplorer/CtreeGraphBuilder.cpp:55-150](), [src/HexRaysCodeXplorer/CtreeGraphBuilder.h:33-96]()

### Interactive Features

The graph visualization provides several interactive capabilities:

1. **Cursor Synchronization**: The graph highlights the node corresponding to the current cursor position in the Hex-Rays pseudocode window
2. **Node Navigation**: Clicking on nodes provides detailed information about that C-tree element
3. **Multiple Instances**: Multiple graph windows can be opened for the same function, each numbered sequentially

```mermaid
flowchart LR
    Pseudocode["Hex-Rays Pseudocode Window"] --> CursorMove["User Moves Cursor"]
    CursorMove --> UpdateGraph["Graph Highlights Corresponding Node"]
    UpdateGraph --> NodeInfo["Display Node Details"]
    
    GraphNode["User Clicks Graph Node"] --> ShowDetails["Show Node Information"]
    ShowDetails --> NodeData["citem_t details, address, type info"]
```

**Sources:** [src/HexRaysCodeXplorer/CtreeGraphBuilder.cpp:257-294]()

## C-tree Item Inspection

The C-tree Item View feature provides detailed examination of individual ctree elements, displaying their internal structure and metadata.

### Item View Components

When you select "Show Ctree Item" from the context menu, the plugin creates a custom viewer displaying:

```mermaid
graph LR
    SelectedItem["Selected C-tree Item"] --> Parser["ctree_dumper_t"]
    Parser --> ItemInfo["Item Information"]
    
    ItemInfo --> TypeName["C-tree Type Name"]
    ItemInfo --> Address["Memory Address"]
    ItemInfo --> TypeInfo["Type Information"]
    ItemInfo --> Context["Context Data"]
    
    Context --> FuncName["Function Names"]
    Context --> MemberOffset["Member Offsets"]
    Context --> RefWidth["Reference Width"]
    Context --> PtrSize["Pointer Size"]
```

### Information Display Format

The item view displays information in a structured format:

| Component | Description | Example |
|-----------|-------------|---------|
| Element Type | C-tree operation type | `cot_call`, `cot_var`, `cit_if` |
| Address | Memory address of the element | `ea->0x401000` |
| Type Information | Expression type in readable form | `int *`, `struct MyClass *` |
| Context Data | Additional details based on element type | Function names, offsets, sizes |

**Sources:** [src/HexRaysCodeXplorer/CtreeExtractor.cpp:419-442](), [src/HexRaysCodeXplorer/CtreeExtractor.cpp:99-189]()

## Batch C-tree Extraction

The batch extraction feature allows exporting C-tree data from multiple functions to files for offline analysis, particularly useful for malware analysis and research.

### Extraction Process

```mermaid
flowchart TD
    Start["Extract Ctrees to File"] --> GetPrefix["User Enters Function Name Prefix"]
    GetPrefix --> ScanFunctions["Scan All Functions in Binary"]
    
    ScanFunctions --> FilterFuncs["Apply Filtering Criteria"]
    FilterFuncs --> SizeFilter["Size > MIN_FUNC_SIZE_DUMP (0x60)"]
    FilterFuncs --> PrefixFilter["Matches Crypto Prefix"]
    FilterFuncs --> LibFilter["Skip Library Functions"]
    
    SizeFilter --> ProcessFunc["Process Each Function"]
    PrefixFilter --> ProcessFunc
    LibFilter --> ProcessFunc
    
    ProcessFunc --> Decompile["Decompile Function"]
    Decompile --> BuildCtree["Build C-tree Representation"]
    BuildCtree --> GenerateHash["Generate SHA1 Hashes"]
    
    GenerateHash --> HashForStructure["Hash of C-tree Structure"]
    GenerateHash --> HashForContent["Hash of C-tree Content"]
    
    HashForStructure --> OutputFile["Write to ctrees.txt"]
    HashForContent --> OutputFile
```

### Extraction Criteria and Limits

The extraction process applies several filtering and limiting criteria:

| Criteria | Value | Purpose |
|----------|-------|---------|
| `MIN_FUNC_SIZE_DUMP` | 0x60 bytes | Skip very small functions |
| `MIN_HEURISTIC_FUNC_SIZE_DUMP` | 0x160 bytes | Mark large functions for heuristic analysis |
| `N_FUNCS_TO_DUMP` | 40 | Minimum functions to extract |
| `N_HEUR_FUNCS_TO_DUMP` | 60 | Maximum heuristic functions |
| `N_CRYPTO_FUNCS_TO_DUMP` | 30 | Maximum crypto-prefixed functions |

**Sources:** [src/HexRaysCodeXplorer/CtreeExtractor.cpp:36-44](), [src/HexRaysCodeXplorer/CtreeExtractor.cpp:301-384]()

### Output Format

The extracted data is written to `ctrees.txt` with the following format:

```
<structure_hash>;<content_hash>;<ctree_dump>;<func_depth>;<func_start>;<func_end>;<crypto_flag>;<heuristic_flag>
```

Where:
- `structure_hash`: SHA1 hash of the filtered C-tree structure
- `content_hash`: SHA1 hash of the complete C-tree dump
- `ctree_dump`: Human-readable C-tree representation
- `func_depth`: Function call depth (currently set to -1)
- `func_start/func_end`: Function address boundaries
- `crypto_flag`: 'E' if function matches crypto prefix, 'N' otherwise
- `heuristic_flag`: 'H' if triggered by size heuristic, 'N' otherwise

**Sources:** [src/HexRaysCodeXplorer/CtreeExtractor.cpp:237-284]()

## Understanding C-tree Structure

### C-tree Element Types

The C-tree uses specific element types to represent different code constructs:

```mermaid
graph TD
    CItem["citem_t (Base)"] --> CExpr["cexpr_t (Expressions)"]
    CItem --> CInsn["cinsn_t (Statements)"]
    
    CExpr --> CotCall["cot_call (Function Calls)"]
    CExpr --> CotVar["cot_var (Variables)"]
    CExpr --> CotNum["cot_num (Numbers)"]
    CExpr --> CotPtr["cot_ptr (Pointers)"]
    CExpr --> CotMemref["cot_memref (Member Access)"]
    
    CInsn --> CitBlock["cit_block (Code Blocks)"]
    CInsn --> CitIf["cit_if (If Statements)"]
    CInsn --> CitGoto["cit_goto (Goto Statements)"]
    CInsn --> CitReturn["cit_return (Return Statements)"]
```

### Element Processing and Filtering

The C-tree dumper applies filtering to focus on the most relevant elements:

**Filtered Elements** (excluded from hash calculation):
- `cot_cast` - Type casts
- `cot_helper` - Helper expressions  
- `cot_postinc`, `cot_preinc`, `cot_postdec`, `cot_predec` - Increment/decrement operators
- `cot_idx` and higher - Array indexing and complex operations
- `cit_expr` - Expression statements

**Sources:** [src/HexRaysCodeXplorer/CtreeExtractor.cpp:46-64](), [src/HexRaysCodeXplorer/CtreeExtractor.cpp:66-72]()

## Usage Examples

### Basic C-tree Graph Visualization

1. Open a function in the Hex-Rays decompiler
2. Right-click in the pseudocode window
3. Select "Show C-tree Graph"
4. Navigate the tree structure to understand function flow
5. Move cursor in pseudocode to see corresponding graph nodes highlight

### Detailed Element Inspection

1. Position cursor on specific code element in pseudocode
2. Right-click and select "Show Ctree Item"  
3. Review detailed C-tree information in the custom viewer
4. Analyze type information and structural relationships

### Batch Analysis for Research

1. Right-click and select "Extract Ctrees to File"
2. Enter function name prefix (e.g., "crypto_" for cryptographic functions)
3. Wait for processing to complete
4. Analyze the generated `ctrees.txt` file with external tools
5. Use SHA1 hashes to identify similar function structures

**Sources:** [README.md:56-66](), [src/HexRaysCodeXplorer/CtreeExtractor.cpp:386-405]()

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/HexRaysCodeXplorer/CodeXplorer.cpp](src/HexRaysCodeXplorer/CodeXplorer.cpp)

</details>



This document covers the automated batch processing capabilities of HexRaysCodeXplorer, which enable unattended analysis of multiple binary files for large-scale reverse engineering operations. For interactive analysis features, see [Type Reconstruction](#2.1), [Object Explorer](#2.2), and [C-tree Analysis and Visualization](#2.4).

## Overview

The batch processing functionality allows HexRaysCodeXplorer to automatically extract types and C-trees from IDA Pro databases without user interaction. This feature was developed for processing large datasets, including the analysis of 2 million samples during Black Hat research in 2015. The system operates through command-line parameters passed to IDA Pro and supports filtering by function name prefixes.

## Command Line Syntax

The batch processing mode is activated by passing options to IDA Pro using the `-O` parameter with the HexRaysCodeXplorer plugin name:

```
idaq.exe -OHexRaysCodeXplorer:option1:option2:option3 path_to_idb
```

### Available Options

| Option | Description | Example |
|--------|-------------|---------|
| `dump_types` | Extract all type information to file | `-OHexRaysCodeXplorer:dump_types` |
| `dump_ctrees` | Extract C-tree representations to file | `-OHexRaysCodeXplorer:dump_ctrees` |
| `CRYPTOprefix` | Filter functions by name prefix | `-OHexRaysCodeXplorer:CRYPTOcrypto_` |

Sources: [README.md:97-104](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:634-659]()

## Batch Processing Flow

```mermaid
flowchart TD
    A["IDA Pro Start"] --> B["Plugin Initialization"]
    B --> C["parse_plugin_options()"]
    C --> D{"Batch Options Detected?"}
    D -->|No| E["Interactive Mode"]
    D -->|Yes| F["auto_wait()"]
    F --> G["Database Fully Loaded"]
    G --> H{"dump_types?"}
    H -->|Yes| I["extract_all_types()"]
    H -->|No| J{"dump_ctrees?"}
    I --> J
    J -->|Yes| K["dump_funcs_ctree()"]
    J -->|No| L["Create Completion Markers"]
    K --> L
    L --> M["Plugin Exit"]
```

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:791-813]()

## Implementation Architecture

```mermaid
flowchart LR
    subgraph "Command Line Interface"
        CLI["IDA Pro -O Arguments"]
        OPTS["Plugin Options String"]
    end
    
    subgraph "Option Parsing"
        PARSER["parse_plugin_options()"]
        FLAGS["dump_types, dump_ctrees"]
        PREFIX["crypto_prefix"]
    end
    
    subgraph "Batch Execution Engine"
        WAIT["auto_wait()"]
        TYPE_EXT["extract_all_types()"]
        CTREE_EXT["dump_funcs_ctree()"]
    end
    
    subgraph "Output Files"
        TYPE_FILE["Types Output File"]  
        CTREE_FILE["C-trees Output File"]
        DONE_TYPES["codexplorer_types_done"]
        DONE_CTREES["codexplorer_ctrees_done"]
    end
    
    CLI --> OPTS
    OPTS --> PARSER
    PARSER --> FLAGS
    PARSER --> PREFIX
    FLAGS --> WAIT
    WAIT --> TYPE_EXT
    WAIT --> CTREE_EXT
    TYPE_EXT --> TYPE_FILE
    TYPE_EXT --> DONE_TYPES
    CTREE_EXT --> CTREE_FILE
    CTREE_EXT --> DONE_CTREES
```

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:634-659](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:791-813]()

## Option Parsing Implementation

The `parse_plugin_options` function processes the colon-separated parameter string from the command line:

```mermaid
flowchart TD
    A["options string"] --> B["split_qstring()"]
    B --> C["Parameter Vector"]
    C --> D{"For each param"}
    D --> E{"param == 'dump_types'?"}
    E -->|Yes| F["dump_types = true"]
    E -->|No| G{"param == 'dump_ctrees'?"}
    G -->|Yes| H["dump_ctrees = true"]
    G -->|No| I{"param starts with 'CRYPTO'?"}
    I -->|Yes| J["Extract prefix suffix"]
    I -->|No| K["Log invalid argument"]
    F --> D
    H --> D
    J --> D
    K --> D
    D -->|End| L["Return parsed flags"]
```

The function uses the constant `k_crypto_prefix_param` with value `"CRYPTO"` to identify prefix parameters. When a parameter begins with `CRYPTO`, the remaining characters become the function name prefix filter.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:634-659](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:78]()

## Batch Execution Process

The batch processing execution occurs during plugin initialization when batch options are detected:

```mermaid
sequenceDiagram
    participant INIT as "init()"
    participant PARSER as "parse_plugin_options()"
    participant IDA as "IDA Database"
    participant TYPE_EXT as "extract_all_types()"
    participant CTREE_EXT as "dump_funcs_ctree()"
    participant FS as "File System"
    
    INIT->>PARSER: Parse command line options
    PARSER-->>INIT: dump_types, dump_ctrees, crypto_prefix
    
    alt Batch mode detected
        INIT->>IDA: auto_wait()
        Note over IDA: Wait for complete database loading
        
        alt dump_types == true
            INIT->>TYPE_EXT: extract_all_types(nullptr)
            TYPE_EXT->>FS: Write types to file
            INIT->>FS: Create "codexplorer_types_done"
        end
        
        alt dump_ctrees == true
            INIT->>CTREE_EXT: dump_funcs_ctree(nullptr, crypto_prefix)
            CTREE_EXT->>FS: Write C-trees to file
            INIT->>FS: Create "codexplorer_ctrees_done"
        end
        
        INIT->>INIT: Exit plugin
    end
```

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:791-813]()

## Output Files and Completion Markers

The batch processing system creates several output files:

### Type Extraction Output
When `dump_types` is specified, the system calls `extract_all_types()` which generates type information files. Upon completion, a marker file `codexplorer_types_done` is created to signal successful completion.

### C-tree Extraction Output  
When `dump_ctrees` is specified, the system calls `dump_funcs_ctree()` with the optional crypto prefix filter. This generates C-tree representation files for matching functions. Upon completion, a marker file `codexplorer_ctrees_done` is created.

### Completion Marker Files
The completion marker files serve as signals for batch processing systems to detect when analysis is complete:
- `codexplorer_types_done` - Created after type extraction completion
- `codexplorer_ctrees_done` - Created after C-tree extraction completion

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:798-810]()

## Usage Examples

### Extract Types Only
```bash
idaq.exe -OHexRaysCodeXplorer:dump_types sample.idb
```

### Extract C-trees Only
```bash
idaq.exe -OHexRaysCodeXplorer:dump_ctrees sample.idb
```

### Extract Both Types and C-trees
```bash
idaq.exe -OHexRaysCodeXplorer:dump_types:dump_ctrees sample.idb
```

### Extract C-trees for Crypto Functions
```bash
idaq.exe -OHexRaysCodeXplorer:dump_ctrees:CRYPTOcrypto_ sample.idb
```

This example filters functions whose names begin with `crypto_` and extracts only their C-tree representations.

Sources: [README.md:102-103]()

## Integration with Large-Scale Analysis

The batch processing functionality is designed for integration with automated analysis pipelines. The completion marker files enable external systems to:

1. Monitor processing status without polling IDA Pro directly
2. Chain multiple analysis steps in sequence
3. Handle failures and retries in distributed processing environments
4. Scale analysis across multiple machines and IDA Pro instances

The system's ability to process millions of samples makes it suitable for malware research, vulnerability analysis, and large-scale reverse engineering projects.

Sources: [README.md:99](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:791-813]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer/CodeXplorer.cpp](src/HexRaysCodeXplorer/CodeXplorer.cpp)
- [src/HexRaysCodeXplorer/Common.h](src/HexRaysCodeXplorer/Common.h)

</details>



This document provides a technical overview of the HexRaysCodeXplorer plugin's internal architecture and design patterns. It covers the core structural components, their relationships, and how the plugin integrates with the IDA Pro environment.

For information about using the plugin's features, see [User Guide](#2). For details about building and extending the plugin, see [Developer Guide](#4).

## System Overview

HexRaysCodeXplorer is implemented as a multi-component IDA Pro plugin that extends the Hex-Rays decompiler with advanced reverse engineering capabilities. The architecture follows a modular design with clear separation between UI integration, analysis engines, and format-specific parsers.

## Core Plugin Architecture

The plugin follows IDA Pro's standard plugin architecture with several key design patterns:

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA_CORE["IDA Pro Core"]
        HEXRAYS_SDK["Hex-Rays Decompiler SDK"]
        IDA_UI["IDA User Interface System"]
    end
    
    subgraph "Plugin Entry Point"
        PLUGIN_T["plugin_t PLUGIN"]
        INIT_FUNC["init()"]
        CODEXPLORER_CTX["codexplorer_ctx_t"]
    end
    
    subgraph "Core Controller"
        CALLBACK_HANDLER["callback()"]
        MENU_HANDLERS["menu_action_handler"]
        HOTKEY_SYSTEM["Hotkey Management"]
    end
    
    subgraph "Analysis Engines"
        TYPE_RECON["TypeReconstructor"]
        OBJECT_EXPLORER["ObjectExplorer"]  
        MICROCODE_EXT["MicrocodeExtractor"]
        CTREE_EXT["CtreeExtractor"]
    end
    
    subgraph "Format Parsers"
        IPARSER["IObjectFormatParser"]
        MSVC_PARSER["MSVCObjectFormatParser"]
        GCC_PARSER["GCCObjectFormatParser"]
    end
    
    IDA_CORE --> PLUGIN_T
    HEXRAYS_SDK --> INIT_FUNC
    IDA_UI --> MENU_HANDLERS
    
    PLUGIN_T --> INIT_FUNC
    INIT_FUNC --> CODEXPLORER_CTX
    INIT_FUNC --> CALLBACK_HANDLER
    
    CALLBACK_HANDLER --> MENU_HANDLERS
    MENU_HANDLERS --> TYPE_RECON
    MENU_HANDLERS --> OBJECT_EXPLORER
    MENU_HANDLERS --> MICROCODE_EXT
    MENU_HANDLERS --> CTREE_EXT
    
    OBJECT_EXPLORER --> IPARSER
    IPARSER --> MSVC_PARSER
    IPARSER --> GCC_PARSER
```

**Plugin Architecture Pattern**

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:829-841](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:736-749](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:761-819]()

## Component Integration Model

The plugin uses a callback-driven architecture that integrates deeply with IDA Pro's event system:

```mermaid
graph LR
    subgraph "Hex-Rays Event System"
        HXE_POPUP["hxe_populating_popup"]
        HXE_DBLCLICK["hxe_double_click"]
        HEXRAYS_CB["hexrays_callback_t"]
    end
    
    subgraph "Action Management"
        ACTION_DESC["action_desc_t[]"]
        ACTION_HANDLER["menu_action_handler"]
        REGISTER_ACTION["register_action()"]
    end
    
    subgraph "UI Integration Points"
        POPUP_MENU["TPopupMenu"]
        VDUI_T["vdui_t"]
        WIDGET_SYSTEM["TWidget System"]
    end
    
    subgraph "Function Handlers"
        DISPLAY_CTREE["display_ctree_graph()"]
        DISPLAY_VTBL["display_vtbl_objects()"]
        RECONSTRUCT_TYPE["reconstruct_type_cb()"]
        EXTRACT_TYPES["extract_all_types()"]
        SHOW_MICRO["display_micvrocode_explorer()"]
    end
    
    HEXRAYS_CB --> HXE_POPUP
    HEXRAYS_CB --> HXE_DBLCLICK
    
    HXE_POPUP --> ACTION_DESC
    ACTION_DESC --> ACTION_HANDLER
    ACTION_HANDLER --> REGISTER_ACTION
    
    ACTION_HANDLER --> DISPLAY_CTREE
    ACTION_HANDLER --> DISPLAY_VTBL
    ACTION_HANDLER --> RECONSTRUCT_TYPE
    ACTION_HANDLER --> EXTRACT_TYPES
    ACTION_HANDLER --> SHOW_MICRO
    
    POPUP_MENU --> VDUI_T
    VDUI_T --> WIDGET_SYSTEM
```

**Event-Driven UI Integration**

The plugin registers a primary callback function that handles Hex-Rays events and dispatches them to appropriate handlers. Each analysis feature is implemented as a separate action with its own handler and keyboard shortcut.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:598-632](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:663-716](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:705-716]()

## Analysis Engine Architecture

The core analysis functionality is distributed across specialized engines:

```mermaid
graph TB
    subgraph "TypeReconstructor Engine"
        RECON_TYPE_CB["reconstruct_type_cb()"]
        RECON_PARAMS["reconstruct_type_params_t"]
        TYPE_SCANNING["Type Pattern Scanning"]
    end
    
    subgraph "ObjectExplorer Engine" 
        SEARCH_OBJECTS["search_objects()"]
        OBJECT_FORM["object_explorer_form_init()"]
        RETYPES_FORM["re_types_form_init()"]
        FORMAT_PARSER["object_format_parser"]
    end
    
    subgraph "MicrocodeExtractor Engine"
        CLEAR_CFUNCS["clear_cached_cfuncs()"]
        SHOW_MICRO_EXP["show_microcode_explorer()"]
        MICRO_ANALYSIS["Microcode Processing"]
    end
    
    subgraph "CtreeExtractor Engine"
        GRAPH_BUILDER["graph_builder_t"]
        CALLGRAPH_T["callgraph_t"]
        CTREE_VISITOR["ctree_visitor_t"]
        CTREE_DUMPER["ctree_dumper_t"]
    end
    
    subgraph "Common Infrastructure"
        INIT_PARSER["init_object_format_parser()"]
        COMPILER_DETECT["compilerIs()"]
        UTILITY_FUNCS["Utility Functions"]
    end
    
    RECON_TYPE_CB --> RECON_PARAMS
    RECON_PARAMS --> TYPE_SCANNING
    
    SEARCH_OBJECTS --> FORMAT_PARSER
    FORMAT_PARSER --> INIT_PARSER
    INIT_PARSER --> COMPILER_DETECT
    
    GRAPH_BUILDER --> CALLGRAPH_T
    CTREE_VISITOR --> CTREE_DUMPER
    
    COMPILER_DETECT --> UTILITY_FUNCS
```

**Multi-Engine Analysis Architecture**

Each engine operates independently but shares common infrastructure for compiler detection and utility functions. The `graph_builder_t` class demonstrates the plugin's approach to extending Hex-Rays visitor patterns.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:84-136](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:553-568](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:573-582](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:587-593]()

## Data Flow and Processing Pipeline

The plugin implements a multi-stage processing pipeline for different analysis types:

```mermaid
flowchart TD
    subgraph "Input Sources"
        BINARY["Binary File in IDA"]
        DECOMPILED["Decompiled Functions"]
        USER_ACTION["User Menu Selection"]
    end
    
    subgraph "Processing Dispatch"
        CALLBACK_FUNC["callback(hexrays_event_t)"]
        ACTION_ACTIVATE["action_handler_t::activate()"]
        VDUI_CONTEXT["vdui_t context"]
    end
    
    subgraph "Analysis Routing"
        TYPE_ROUTE["Type Reconstruction Path"]
        OBJECT_ROUTE["Object Explorer Path"] 
        MICRO_ROUTE["Microcode Analysis Path"]
        CTREE_ROUTE["C-tree Analysis Path"]
    end
    
    subgraph "Format-Specific Processing"
        COMPILER_CHECK["compilerIs() Detection"]
        MSVC_PATH["MSVCObjectFormatParser"]
        GCC_PATH["GCCObjectFormatParser"]
    end
    
    subgraph "Output Generation"
        IDA_INTEGRATION["IDA Database Updates"]
        UI_DISPLAY["Custom UI Windows"]
        FILE_EXPORT["File Extraction"]
    end
    
    BINARY --> CALLBACK_FUNC
    DECOMPILED --> VDUI_CONTEXT
    USER_ACTION --> ACTION_ACTIVATE
    
    CALLBACK_FUNC --> TYPE_ROUTE
    ACTION_ACTIVATE --> OBJECT_ROUTE
    ACTION_ACTIVATE --> MICRO_ROUTE
    ACTION_ACTIVATE --> CTREE_ROUTE
    
    TYPE_ROUTE --> COMPILER_CHECK
    OBJECT_ROUTE --> COMPILER_CHECK
    COMPILER_CHECK --> MSVC_PATH
    COMPILER_CHECK --> GCC_PATH
    
    MSVC_PATH --> IDA_INTEGRATION
    GCC_PATH --> IDA_INTEGRATION
    MICRO_ROUTE --> UI_DISPLAY
    CTREE_ROUTE --> UI_DISPLAY
    TYPE_ROUTE --> FILE_EXPORT
```

**Processing Pipeline Architecture**

The plugin uses a dispatch-based architecture where user actions trigger specific analysis paths. Format detection occurs early in the pipeline to route processing to appropriate parsers.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:598-632](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:553-568](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:679-688]()

## Configuration and Extension Points

The plugin provides multiple configuration and extension mechanisms:

| Component | Configuration Method | Extension Point |
|-----------|---------------------|-----------------|
| Hotkeys | `cfgopt_t g_opts[]` array | [src/HexRaysCodeXplorer/CodeXplorer.cpp:719-731]() |
| Actions | `action_desc_t k_action_descs[]` | [src/HexRaysCodeXplorer/CodeXplorer.cpp:705-716]() |
| Format Parsers | `IObjectFormatParser` interface | Interface-based extension |
| Command Line | `parse_plugin_options()` | [src/HexRaysCodeXplorer/CodeXplorer.cpp:634-659]() |

The plugin supports runtime configuration through IDA's configuration system and command-line parameters for batch processing modes.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:719-731](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:634-659](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:779-779]()

## Cross-Platform Integration

The architecture handles platform differences through the `Common.h` abstraction layer:

```mermaid
graph TB
    subgraph "Platform Abstraction"
        COMMON_H["Common.h"]
        DLLEXPORT["DLLEXPORT Macros"]
        PLATFORM_INCLUDES["Platform-Specific Includes"]
    end
    
    subgraph "Windows Support"
        WINDOWS_H["windows.h"]
        TCHAR_H["tchar.h"] 
        CLIPBOARD["Clipboard Integration"]
    end
    
    subgraph "Unix Support"
        LINUX_H["Linux.h"]
        GCC_PRAGMA["GCC Diagnostic Pragmas"]
        POSIX_COMPAT["POSIX Compatibility"]
    end
    
    subgraph "SDK Compatibility"
        IDA_SDK_VERSION["IDA_SDK_VERSION Checks"]
        PRINT1_WRAPPER["print1wrapper Template"]
        EA_SIZE_MACRO["EA_SIZE Macro"]
    end
    
    COMMON_H --> DLLEXPORT
    COMMON_H --> PLATFORM_INCLUDES
    
    PLATFORM_INCLUDES --> WINDOWS_H
    PLATFORM_INCLUDES --> LINUX_H
    
    WINDOWS_H --> CLIPBOARD
    LINUX_H --> GCC_PRAGMA
    
    COMMON_H --> IDA_SDK_VERSION
    IDA_SDK_VERSION --> PRINT1_WRAPPER
    IDA_SDK_VERSION --> EA_SIZE_MACRO
```

**Cross-Platform Abstraction Layer**

The `Common.h` header provides a unified interface that abstracts platform and SDK version differences, enabling the same core logic to work across Windows, Linux, and macOS with different IDA SDK versions.

Sources: [src/HexRaysCodeXplorer/Common.h:30-54](), [src/HexRaysCodeXplorer/Common.h:100-135](), [src/HexRaysCodeXplorer/Common.h:43-98]()

---

# Page: Plugin System and Integration

# Plugin System and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer/CodeXplorer.cpp](src/HexRaysCodeXplorer/CodeXplorer.cpp)
- [src/HexRaysCodeXplorer/Common.h](src/HexRaysCodeXplorer/Common.h)

</details>



This document covers how HexRaysCodeXplorer integrates with IDA Pro and the Hex-Rays decompiler, including plugin lifecycle management, action system integration, event handling, and UI integration mechanisms.

For information about the core analysis engines that this plugin system orchestrates, see [Analysis Engines](#3.2). For details about the build system that produces the plugin binary, see [Build System](#4.1).

## Plugin Architecture Overview

The HexRaysCodeXplorer plugin integrates with IDA Pro through multiple well-defined interfaces, creating a cohesive system that extends IDA's reverse engineering capabilities.

```mermaid
graph TB
    subgraph "IDA Pro Core"
        IDA_KERNEL["IDA Kernel"]
        IDA_UI["IDA UI System"]
        IDA_ACTIONS["IDA Action System"]
        IDA_CONFIG["IDA Config System"]
    end
    
    subgraph "Hex-Rays Decompiler"
        HEXRAYS_CORE["Hex-Rays Core"]
        HEXRAYS_EVENTS["Hex-Rays Event System"]
        HEXRAYS_UI["Decompiler UI"]
    end
    
    subgraph "HexRaysCodeXplorer Plugin"
        PLUGIN_DESC["PLUGIN descriptor"]
        PLUGIN_CTX["codexplorer_ctx_t"]
        INIT_FUNC["init() function"]
        CALLBACK_FUNC["callback() function"]
        ACTION_HANDLERS["menu_action_handler instances"]
        CONFIG_OPTS["g_opts configuration"]
    end
    
    subgraph "Plugin Components"
        TYPE_RECON["TypeReconstructor"]
        OBJ_EXPLORER["ObjectExplorer"] 
        MICRO_EXTRACT["MicrocodeExtractor"]
        CTREE_EXTRACT["CtreeExtractor"]
    end
    
    IDA_KERNEL --> PLUGIN_DESC
    PLUGIN_DESC --> INIT_FUNC
    INIT_FUNC --> PLUGIN_CTX
    
    IDA_ACTIONS --> ACTION_HANDLERS
    ACTION_HANDLERS --> TYPE_RECON
    ACTION_HANDLERS --> OBJ_EXPLORER
    ACTION_HANDLERS --> MICRO_EXTRACT
    ACTION_HANDLERS --> CTREE_EXTRACT
    
    HEXRAYS_EVENTS --> CALLBACK_FUNC
    CALLBACK_FUNC --> HEXRAYS_UI
    
    IDA_CONFIG --> CONFIG_OPTS
    CONFIG_OPTS --> ACTION_HANDLERS
    
    IDA_UI --> HEXRAYS_UI
```

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:829-841](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:761-818](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:736-757]()

## Plugin Lifecycle Management

The plugin follows IDA's standard plugin lifecycle, implemented through the `PLUGIN` descriptor and associated functions.

### Plugin Descriptor

The core plugin registration occurs through the `PLUGIN` structure:

| Field | Value | Purpose |
|-------|-------|---------|
| `IDP_INTERFACE_VERSION` | Standard version | Ensures compatibility with IDA |
| `PLUGIN_HIDE \| PLUGIN_MULTI` | Plugin flags | Hidden from plugin menu, supports multiple instances |
| `init` | Initialization function | Called when plugin loads |
| `wanted_name` | "HexRaysCodeXplorer by @REhints" | Plugin identifier for options |

### Plugin Context Management

The plugin uses the `codexplorer_ctx_t` class to manage its lifecycle:

```mermaid
flowchart TD
    START["Plugin Load"] --> INIT_CHECK["init() called"]
    INIT_CHECK --> HEX_CHECK{"Hex-Rays Available?"}
    HEX_CHECK -->|No| FAIL["Return nullptr"]
    HEX_CHECK -->|Yes| CREATE_CTX["Create codexplorer_ctx_t"]
    
    CREATE_CTX --> PARSE_OPTS["Parse plugin options"]
    PARSE_OPTS --> READ_CONFIG["Read config file"]
    READ_CONFIG --> REG_ACTIONS["Register actions"]
    REG_ACTIONS --> INSTALL_CB["Install hex-rays callback"]
    
    INSTALL_CB --> BATCH_CHECK{"Batch mode?"}
    BATCH_CHECK -->|Yes| BATCH_PROC["Process batch operations"]
    BATCH_CHECK -->|No| READY["Plugin ready"]
    
    BATCH_PROC --> EXIT["Exit after batch"]
    READY --> RUNTIME["Runtime operations"]
    
    RUNTIME --> UNLOAD["Plugin unload"]
    UNLOAD --> CLEANUP["~codexplorer_ctx_t()"]
    CLEANUP --> REMOVE_CB["Remove callbacks"]
    REMOVE_CB --> TERM["term_hexrays_plugin()"]
```

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:761-818](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:736-757]()

## Action System Integration

The plugin registers multiple actions with IDA's action system to provide user interface functionality through menus and hotkeys.

### Action Handler Architecture

The `menu_action_handler` class serves as a bridge between IDA's action system and plugin functionality:

```cpp
class menu_action_handler final : public action_handler_t
{
    typedef std::function<bool(void*)> handler_t;
    handler_t handler_;
    bool is_enabled;
};
```

### Registered Actions

| Action ID | Description | Handler Function | Default Hotkey |
|-----------|-------------|------------------|----------------|
| `codexplorer::display_ctree_graph` | Display Ctree Graph | `display_ctree_graph` | Ctrl-Alt-T |
| `codexplorer::object_explorer` | Object Explorer | `display_vtbl_objects` | O |
| `codexplorer::reconstruct_type` | REconstruct Type | `reconstruct_type_cb` | R |
| `codexplorer::extract_types_to_file` | Extract Types to File | `extract_all_types` | S |
| `codexplorer::extract_ctrees_to_file` | Extract Ctrees to File | `extract_all_ctrees` | C |
| `codexplorer::ctree_item_view` | Ctree Item View | `show_current_citem_in_custom_view` | V |
| `codexplorer::microcode_view` | Microcode View | `display_micvrocode_explorer` | Ctrl-Shift-M |
| `codexplorer::jump_to_disasm` | Jump to Disasm | `decompiled_line_to_disasm_cb` | J |
| `codexplorer::show_copy_item_offset` | Show/Copy item offset | `show_offset_in_windbg_format` | Q |
| `codexplorer::rename_vars` | Rename vars | `rename_simple_expr` | E |

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:705-716](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:663-692]()

## Event Handling System

The plugin integrates with Hex-Rays through the event callback system to respond to decompiler events.

### Hex-Rays Event Callback

The main event handler `callback()` processes two primary events:

```mermaid
flowchart TD
    HEX_EVENT["Hex-Rays Event"] --> EVENT_TYPE{"Event Type"}
    
    EVENT_TYPE -->|hxe_populating_popup| POPUP_HANDLER["Populate context menu"]
    EVENT_TYPE -->|hxe_double_click| CLICK_HANDLER["Handle double-click"]
    EVENT_TYPE -->|Other| IGNORE["Ignore"]
    
    POPUP_HANDLER --> ATTACH_ACTIONS["attach_action_to_popup()"]
    ATTACH_ACTIONS --> ADD_GRAPH["Add 'Display Ctree Graph'"]
    ADD_GRAPH --> ADD_EXPLORER["Add 'Object Explorer'"]
    ADD_EXPLORER --> ADD_RECON["Add 'REconstruct Type'"]
    ADD_RECON --> ADD_MORE["Add remaining actions"]
    
    CLICK_HANDLER --> DECOMPILE["decompile_func()"]
    DECOMPILE --> NAVIGATE["Navigate to function"]
```

### Context Menu Integration  

The plugin adds its actions to the Hex-Rays decompiler context menu during the `hxe_populating_popup` event:

```cpp
attach_action_to_popup(vu.ct, popup, "codexplorer::display_ctree_graph");
attach_action_to_popup(vu.ct, popup, "codexplorer::object_explorer");
attach_action_to_popup(vu.ct, popup, "codexplorer::reconstruct_type");
// ... additional actions
```

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:598-632](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:608-620]()

## UI Integration

The plugin creates custom UI components that integrate seamlessly with IDA's interface.

### Custom Viewers and Windows

The plugin creates several types of custom UI elements:

```mermaid
graph TB
    subgraph "IDA UI Framework"
        WIDGET_SYS["Widget System"]
        VIEWER_SYS["Viewer System"] 
        GRAPH_SYS["Graph System"]
    end
    
    subgraph "Plugin UI Components"
        CTREE_GRAPH["Ctree Graph Viewer"]
        OBJ_EXPLORER_UI["Object Explorer Form"]
        MICRO_VIEWER["Microcode Viewer"]
        CUSTOM_VIEWS["Custom Text Views"]
    end
    
    subgraph "UI Integration Functions"
        CREATE_WIDGET["create_empty_widget()"]
        CREATE_GRAPH["create_graph_viewer()"]
        SHOW_CUSTOM["show_string_in_custom_view()"]
        FIND_WIDGET["find_widget()"]
    end
    
    WIDGET_SYS --> CREATE_WIDGET
    GRAPH_SYS --> CREATE_GRAPH
    VIEWER_SYS --> SHOW_CUSTOM
    
    CREATE_WIDGET --> CTREE_GRAPH
    CREATE_GRAPH --> CTREE_GRAPH
    SHOW_CUSTOM --> CUSTOM_VIEWS
    
    CTREE_GRAPH --> OBJ_EXPLORER_UI
    OBJ_EXPLORER_UI --> MICRO_VIEWER
    MICRO_VIEWER --> CUSTOM_VIEWS
```

### Graph Visualization

The plugin implements custom graph viewers with specialized callbacks:

- **Graph Callback**: `gr_callback()` handles graph events including refresh, text retrieval, hints, and double-clicks
- **Graph Builder**: `graph_builder_t` constructs graph representations from ctree structures
- **Node Management**: Custom node creation and edge management for visualizing code structure

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:224-322](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:84-136](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:326-359]()

## Configuration Management

The plugin supports customizable configuration through multiple mechanisms.

### Configuration Options

The plugin defines configurable options in the `g_opts` array:

| Option Name | Purpose | Default Value |
|-------------|---------|---------------|
| `HOTKEY_DISPLAY_GRAPH` | Ctree graph hotkey | Ctrl-Alt-T |
| `HOTKEY_OBJECT_EXPLORER` | Object explorer hotkey | O |
| `HOTKEY_RECONSTRUCT_TYPE` | Type reconstruction hotkey | R |
| `HOTKEY_JUMP_TO_DISASM` | Jump to disasm hotkey | J |
| `HOTKEY_EXTRACT_TYPES` | Extract types hotkey | S |
| `HOTKEY_EXTRACT_CTREE` | Extract ctree hotkey | C |
| `HOTKEY_CTREE_EXPLORER` | Ctree explorer hotkey | V |
| `HOTKEY_MICROCODE_EXPLORER` | Microcode explorer hotkey | Ctrl-Shift-M |
| `HOTKEY_SHOW_COPY_ITEM_OFFSET` | Show/copy offset hotkey | Q |
| `HOTKEY_RENAME_VARS` | Rename variables hotkey | E |

### Plugin Options Parsing

The plugin supports command-line options through the `parse_plugin_options()` function:

```mermaid
flowchart TD
    PLUGIN_OPTS["Plugin Options String"] --> SPLIT["split_qstring()"]
    SPLIT --> PARAMS["Parameter Vector"]
    
    PARAMS --> PARAM_CHECK{"Check Parameter"}
    PARAM_CHECK -->|"dump_types"| SET_DUMP_TYPES["Enable type dumping"]
    PARAM_CHECK -->|"dump_ctrees"| SET_DUMP_CTREES["Enable ctree dumping"] 
    PARAM_CHECK -->|"CRYPTO*"| SET_CRYPTO["Set crypto prefix"]
    PARAM_CHECK -->|Invalid| LOG_ERROR["Log invalid parameter"]
    
    SET_DUMP_TYPES --> BATCH_MODE["Batch mode enabled"]
    SET_DUMP_CTREES --> BATCH_MODE
    SET_CRYPTO --> BATCH_MODE
    LOG_ERROR --> CONTINUE["Continue processing"]
    CONTINUE --> PARAM_CHECK
```

### Configuration File Support

The plugin reads configuration from `codeexplorer.cfg` using IDA's `read_config_file()` function, allowing users to customize hotkeys and other settings persistently.

Sources: [src/HexRaysCodeXplorer/CodeXplorer.cpp:719-731](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:634-659](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:779]()

---

# Page: Analysis Engines

# Analysis Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer/CMakeLists.txt](src/HexRaysCodeXplorer/CMakeLists.txt)
- [src/HexRaysCodeXplorer/Compat.cpp](src/HexRaysCodeXplorer/Compat.cpp)
- [src/HexRaysCodeXplorer/Compat.h](src/HexRaysCodeXplorer/Compat.h)
- [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp](src/HexRaysCodeXplorer/MicrocodeExtractor.cpp)
- [src/HexRaysCodeXplorer/ObjectExplorer.cpp](src/HexRaysCodeXplorer/ObjectExplorer.cpp)
- [src/HexRaysCodeXplorer/TypeReconstructor.cpp](src/HexRaysCodeXplorer/TypeReconstructor.cpp)

</details>



This document covers the core analysis engines that power HexRaysCodeXplorer's reverse engineering capabilities. These engines process binary code, RTTI structures, and decompiled representations to extract meaningful information about program structure and types.

For information about the object format parsers that feed data to these engines, see [Format Parsers](#3.3). For details about the UI components that present analysis results, see [Type System](#3.4).

## Core Engine Architecture

The HexRaysCodeXplorer plugin implements four primary analysis engines that work together to reconstruct program semantics:

```mermaid
graph TB
    subgraph "Analysis Input Sources"
        HexRays["Hex-Rays Decompiler"]
        Binary["Binary Segments"]
        RTTI["RTTI Structures"]
        IDADb["IDA Database"]
    end
    
    subgraph "Core Analysis Engines"
        TypeRecon["TypeReconstructor"]
        ObjectExpl["ObjectExplorer"] 
        MicroExt["MicrocodeExtractor"]
        CtreeExt["CtreeExtractor"]
    end
    
    subgraph "Analysis Outputs"
        LocalTypes["IDA Local Types"]
        VTBLStructs["VTBL Structures"]
        Graphs["Analysis Graphs"]
        Reports["Analysis Reports"]
    end
    
    HexRays --> TypeRecon
    HexRays --> MicroExt
    HexRays --> CtreeExt
    Binary --> ObjectExpl
    RTTI --> ObjectExpl
    IDADb --> TypeRecon
    
    TypeRecon --> LocalTypes
    ObjectExpl --> VTBLStructs
    MicroExt --> Graphs
    CtreeExt --> Graphs
    
    TypeRecon --> Reports
    ObjectExpl --> Reports
```

Sources: [src/HexRaysCodeXplorer/TypeReconstructor.cpp:1-741](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:1-689](), [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:1-596]()

## TypeReconstructor Engine

The `TypeReconstructor` engine automatically infers C++ class structures from decompiled code by analyzing memory access patterns and field references.

### Core Components

The type reconstruction system consists of three main components:

```mermaid
graph LR
    subgraph "Type Reference Analysis"
        TypeRef["type_reference"]
        TypeBuilder["type_builder_t"]
        StructField["struct_filed"]
    end
    
    subgraph "Pattern Matching"
        ExprMatch["expression_to_match"]
        MemPtr["check_memptr()"]
        PtrCheck["check_ptr()"]
        IdxCheck["check_idx()"]
    end
    
    subgraph "Structure Creation"
        GetStruct["get_structure()"]
        CreateVTBL["create_vtbl_struct()"]
        IDATypes["IDA Local Types"]
    end
    
    TypeRef --> TypeBuilder
    TypeBuilder --> StructField
    TypeBuilder --> ExprMatch
    ExprMatch --> MemPtr
    ExprMatch --> PtrCheck  
    ExprMatch --> IdxCheck
    PtrCheck --> GetStruct
    GetStruct --> CreateVTBL
    CreateVTBL --> IDATypes
```

Sources: [src/HexRaysCodeXplorer/TypeReconstructor.cpp:43-76](), [src/HexRaysCodeXplorer/TypeReconstructor.cpp:148-181]()

### Type Reference Tracking

The `type_reference` struct tracks type information as expressions are analyzed:

| Field | Purpose | Source Location |
|-------|---------|-----------------|
| `type` | Current tinfo_t type | [TypeReconstructor.cpp:44]() |
| `hlpr_off` | Helper offset for LOBYTE/HIBYTE | [TypeReconstructor.cpp:47]() |
| `final_off` | Final calculated offset | [TypeReconstructor.cpp:53]() |
| `is_pointer` | Pointer-to-pointer detection | [TypeReconstructor.cpp:59]() |

The engine implements sophisticated offset calculation logic in [TypeReconstructor.cpp:117-122]() that handles pointer arithmetic and array indexing.

### Structure Field Detection

The `type_builder_t` class extends `ctree_parentee_t` to traverse the C-tree and identify structure members:

```mermaid
flowchart TD
    VisitExpr["visit_expr()"] --> VarCheck["cot_var check"]
    VarCheck --> ExprMatch{"Match target expression?"}
    ExprMatch -->|Yes| CheckPtr["check_ptr()"]
    ExprMatch -->|No| Continue["Continue traversal"]
    
    CheckPtr --> ParentAnalysis["Analyze parent chain"]
    ParentAnalysis --> Addition["cot_add: offset calculation"]
    ParentAnalysis --> Cast["cot_cast: type updates"]  
    ParentAnalysis --> Pointer["cot_ptr: dereference"]
    ParentAnalysis --> MemPtr["cot_memptr: member access"]
    
    Addition --> UpdateOffset["update_offset()"]
    Cast --> UpdateType["update_type()"]
    Pointer --> UpdateSize["update_size()"]
    MemPtr --> UpdateSize
    
    UpdateOffset --> BuildField["Build struct_filed"]
    UpdateType --> BuildField
    UpdateSize --> BuildField
    BuildField --> StoreField["Store in structure map"]
```

Sources: [src/HexRaysCodeXplorer/TypeReconstructor.cpp:470-501](), [src/HexRaysCodeXplorer/TypeReconstructor.cpp:315-426]()

## ObjectExplorer Engine

The `ObjectExplorer` engine discovers and analyzes C++ virtual function tables (VTBLs) and RTTI structures throughout the binary.

### VTBL Discovery Process

The engine implements a multi-stage discovery process to locate virtual tables:

```mermaid
sequenceDiagram
    participant SE as "search_objects()"
    participant RV as "find_vtables_rtti()"
    participant FV as "find_vtables()"
    participant PV as "process_vtbl()"
    
    SE->>RV: First: RTTI-based search
    RV->>RV: object_format_parser->get_rtti_info()
    RV->>SE: Populate rtti_vftables map
    
    SE->>FV: Second: Pattern-based search
    FV->>FV: Scan .rdata segment
    FV->>PV: For each potential VTBL
    PV->>PV: get_vtbl_info()
    PV->>FV: Validate and store
    
    FV->>FV: Scan .data segment
    FV->>FV: Scan remaining data segments
    FV->>SE: Populate vtbl_t_list
```

### VTBL Validation Logic

The `get_vtbl_info()` function implements strict validation criteria in [ObjectExplorer.cpp:89-145]():

| Validation Check | Purpose | Implementation |
|------------------|---------|----------------|
| `has_xref(flags)` | Must have cross-references | Line 92 |
| `has_any_name(flags)` | Must be named symbol | Line 92 |
| `check_vtable_load_instruction()` | Verify mov/lea instructions | Lines 98, 71-84 |
| Method pointer validation | Ensure functions are valid | Lines 127-129 |

### Global Data Structures

The engine maintains several global collections:

```mermaid
graph TD
    subgraph "Global VTBL Storage"
        VtblTList["vtbl_t_list<br/>qvector<VTBL_info_t>"]
        VtblList["vtbl_list<br/>qvector<qstring>"]  
        RttiVftables["rtti_vftables<br/>unordered_map<ea_t, VTBL_info_t>"]
    end
    
    subgraph "VTBL_info_t Structure"
        EaBegin["ea_begin"]
        EaEnd["ea_end"] 
        Methods["methods count"]
        VtblName["vtbl_name"]
    end
    
    VtblTList --> EaBegin
    VtblTList --> EaEnd
    VtblTList --> Methods
    VtblTList --> VtblName
    
    RttiVftables --> VtblTList
    VtblList --> VtblTList
```

Sources: [src/HexRaysCodeXplorer/ObjectExplorer.cpp:45-49](), [src/HexRaysCodeXplorer/ObjectExplorer.h]()

## MicrocodeExtractor Engine

The `MicrocodeExtractor` engine provides deep analysis of Hex-Rays microcode at various maturity levels, enabling low-level optimization analysis and instruction flow visualization.

### Microcode Analysis Pipeline

```mermaid
flowchart TB
    ShowExplorer["show_microcode_explorer()"] --> GetFunc["get_func()"]
    GetFunc --> AskMaturity["ask_desired_maturity()"]
    AskMaturity --> GenMicrocode["gen_microcode()"]
    
    GenMicrocode --> CreateSample["new sample_info_t"]
    CreateSample --> DumpMicrocode["mba->print(si->md)"]
    DumpMicrocode --> CreateViewer["create_custom_viewer()"]
    
    CreateViewer --> KeyHandler["Keyboard handlers"]
    KeyHandler --> GraphMode["'G': Block Graph"]
    KeyHandler --> InstMode["'I': Instruction Graph"]
    
    GraphMode --> MicrocodeGraph["microcode_graph_container"]
    InstMode --> InstructionGraph["microcode_instruction_graph_container"]
```

### Maturity Level Selection

The engine supports all microcode maturity levels defined in [MicrocodeExtractor.cpp:519-529]():

| Maturity Level | Purpose | Usage |
|----------------|---------|-------|
| `MMAT_GENERATED` | Raw microcode | Initial generation |
| `MMAT_PREOPTIMIZED` | Pre-optimization | Before optimizations |
| `MMAT_LOCOPT` | Local optimization | After local opts |
| `MMAT_CALLS` | Call analysis | After call analysis |
| `MMAT_GLBOPT1-3` | Global optimization phases | Progressive optimization |
| `MMAT_LVARS` | Local variables | Final form |

### Graph Generation Components

The engine implements two specialized graph builders:

```mermaid
graph TB
    subgraph "Block-Level Analysis"
        MicrocodeGraph["microcode_graph_container"]
        MgrCallback["mgr_callback()"]
        BlockText["Block text generation"]
    end
    
    subgraph "Instruction-Level Analysis"  
        InstructionGraph["microcode_instruction_graph"]
        MigrCallback["migr_callback()"]
        InstText["Instruction text generation"]
    end
    
    subgraph "Shared Infrastructure"
        CustomViewer["Custom Viewer"]
        GraphViewer["Graph Viewer"]
        KeyboardHandler["Keyboard Handler"]
    end
    
    MicrocodeGraph --> MgrCallback
    InstructionGraph --> MigrCallback
    MgrCallback --> CustomViewer
    MigrCallback --> GraphViewer
    CustomViewer --> KeyboardHandler
    GraphViewer --> KeyboardHandler
```

Sources: [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:327-353](), [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:115-178]()

## Engine Integration and Data Flow

The analysis engines work together through shared data structures and interfaces:

```mermaid
graph TB
    subgraph "Shared Infrastructure"
        Common["Common.h"]
        Debug["Debug.h"]
        Utility["Utility.h"]
        Compat["Compat.h"]
    end
    
    subgraph "Engine Coordination"
        TypeRecon["TypeReconstructor"] --> Common
        ObjectExpl["ObjectExplorer"] --> Common
        MicroExt["MicrocodeExtractor"] --> Common
        
        TypeRecon --> Debug
        ObjectExpl --> Debug
        MicroExt --> Debug
        
        TypeRecon --> Compat
        ObjectExpl --> Compat
        
        ObjectExpl --> Utility
        TypeRecon --> Utility
    end
    
    subgraph "Cross-Engine Data Sharing"
        VTBLInfo["VTBL_info_t structures"]
        TypeInfo["tinfo_t type data"]
        IDAStructs["IDA structure database"]
    end
    
    ObjectExpl --> VTBLInfo
    TypeRecon --> VTBLInfo
    TypeRecon --> TypeInfo
    ObjectExpl --> IDAStructs
    TypeRecon --> IDAStructs
```

Sources: [src/HexRaysCodeXplorer/TypeReconstructor.cpp:26-33](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:26-32](), [src/HexRaysCodeXplorer/MicrocodeExtractor.cpp:31-32]()

The engines implement a layered architecture where higher-level semantic analysis (TypeReconstructor) builds upon lower-level structural analysis (ObjectExplorer), while specialized analysis (MicrocodeExtractor) provides detailed implementation insights. All engines share common infrastructure for IDA integration, debugging, and cross-platform compatibility.

---

# Page: Format Parsers

# Format Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp](src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp)
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.h](src/HexRaysCodeXplorer/GCCObjectFormatParser.h)
- [src/HexRaysCodeXplorer/GCCTypeInfo.cpp](src/HexRaysCodeXplorer/GCCTypeInfo.cpp)
- [src/HexRaysCodeXplorer/GCCVtableInfo.cpp](src/HexRaysCodeXplorer/GCCVtableInfo.cpp)
- [src/HexRaysCodeXplorer/GCCVtableInfo.h](src/HexRaysCodeXplorer/GCCVtableInfo.h)
- [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp](src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp)
- [src/HexRaysCodeXplorer/MSVCObjectFormatParser.h](src/HexRaysCodeXplorer/MSVCObjectFormatParser.h)
- [src/HexRaysCodeXplorer/Utility.h](src/HexRaysCodeXplorer/Utility.h)

</details>



The Format Parsers subsystem provides compiler-specific RTTI (Run-Time Type Information) parsing capabilities for different object formats. This system extracts type information, virtual function tables, and class hierarchies from binaries compiled with different toolchains, enabling accurate type reconstruction and object analysis.

For information about how parsed data is used to reconstruct types, see [Type System](#3.4). For details on the analysis engines that consume this parsed information, see [Analysis Engines](#3.2).

## Architecture Overview

The Format Parsers implement a plugin-based architecture using the `IObjectFormatParser` interface to support multiple compiler formats. Currently, the system supports GCC and MSVC object formats, each with distinct RTTI structure layouts and parsing strategies.

### Parser Interface Design

```mermaid
classDiagram
    class IObjectFormatParser {
        <<interface>>
        +get_rtti_info()
        +clear_info()
    }
    
    class GCCObjectFormatParser {
        +collect_info_vtbls(bool force)
        +scanSeg4Vftables(segment_t* seg)
        +get_rtti_info()
        +clear_info()
    }
    
    class MSVCObjectFormatParser {
        +get_rtti_info()
        +clear_info()
    }
    
    IObjectFormatParser <|-- GCCObjectFormatParser
    IObjectFormatParser <|-- MSVCObjectFormatParser
    
    GCCObjectFormatParser --> GCCTypeInfo : "parses"
    GCCObjectFormatParser --> GCCVtableInfo : "creates"
    MSVCObjectFormatParser --> "RTTI::type_info" : "parses"
    MSVCObjectFormatParser --> "vftable::vtinfo" : "creates"
```

Sources: [src/HexRaysCodeXplorer/GCCObjectFormatParser.h:150-174](), [src/HexRaysCodeXplorer/MSVCObjectFormatParser.h:157-165]()

### Data Flow Architecture

```mermaid
flowchart TD
    A["Binary Segments"] --> B["Format Detection"]
    B --> C{Compiler Format?}
    
    C -->|GCC| D["GCCObjectFormatParser"]
    C -->|MSVC| E["MSVCObjectFormatParser"]
    
    D --> F["scanSeg4Vftables()"]
    D --> G["collect_info_vtbls()"]
    
    E --> H["findCols()"]
    E --> I["findVftables()"]
    
    F --> J["GCCTypeInfo::parseTypeInfo()"]
    F --> K["GCCVtableInfo::parseVtableInfo()"]
    
    H --> L["RTTI::_RTTICompleteObjectLocator::isValid()"]
    I --> M["RTTI::processVftable()"]
    
    J --> N["g_KnownTypes"]
    K --> O["g_KnownVtables"]
    L --> P["colList"]
    M --> Q["rtti_vftables"]
    
    N --> R["buildReconstructableTypes()"]
    O --> R
    P --> R
    Q --> R
    
    R --> S["ReconstructableType instances"]
```

Sources: [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:204-226](), [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:978-986]()

## GCC Format Parser

The `GCCObjectFormatParser` handles binaries compiled with GCC and compatible compilers that use the Itanium C++ ABI for RTTI structures.

### GCC RTTI Structure Definitions

The parser recognizes several key RTTI structure types defined in the `GCC_RTTI` namespace:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `__vtable_info` | Virtual table header | `ptrdiff`, `type_info` |
| `type_info` | Base type information | `__type_info_vtable`, `__type_info_name` |
| `__class_type_info` | Simple class info | Inherits from `type_info` |
| `__si_class_type_info` | Single inheritance | `base` pointer |
| `__vmi_class_type_info` | Multiple/virtual inheritance | `vmi_flags`, `vmi_base_count`, `vmi_bases[]` |

Sources: [src/HexRaysCodeXplorer/GCCObjectFormatParser.h:33-148]()

### GCC Parsing Workflow

```mermaid
flowchart TD
    A["get_rtti_info()"] --> B["collect_info_vtbls()"]
    B --> C["Search for RTTI vtables"]
    C --> D["_ZTVN10__cxxabiv117__class_type_infoE"]
    C --> E["_ZTVN10__cxxabiv120__si_class_type_infoE"] 
    C --> F["_ZTVN10__cxxabiv121__vmi_class_type_infoE"]
    
    D --> G["class_type_info_vtbl"]
    E --> H["si_class_type_info_vtbl"]
    F --> I["vmi_class_type_info_vtbl"]
    
    G --> J["Scan data segments"]
    H --> J
    I --> J
    
    J --> K["scanSeg4Vftables()"]
    K --> L["GCCTypeInfo::parseTypeInfo()"]
    K --> M["GCCVtableInfo::parseVtableInfo()"]
    
    L --> N["g_KnownTypes map"]
    M --> O["g_KnownVtables map"]
    
    N --> P["buildReconstructableTypes()"]
    O --> P
```

Sources: [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:152-226](), [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:447-465]()

### GCC Type Information Parsing

The `GCCTypeInfo` class handles parsing of different inheritance patterns:

```mermaid
flowchart TD
    A["GCCTypeInfo::parseTypeInfo()"] --> B{Check vtable type}
    
    B -->|class_type_info_vtbl| C["Simple class"]
    B -->|si_class_type_info_vtbl| D["Single inheritance"]  
    B -->|vmi_class_type_info_vtbl| E["Multiple/virtual inheritance"]
    
    C --> F["Create basic GCCTypeInfo"]
    
    D --> G["Parse __si_class_type_info"]
    G --> H["Set single parent"]
    H --> I["parentsCount = 1"]
    
    E --> J["Parse __vmi_class_type_info"]
    J --> K["Parse vmi_base_count"]
    K --> L["Parse vmi_bases array"]
    L --> M["Create GCCParentType array"]
    
    F --> N["Store in g_KnownTypes"]
    I --> N
    M --> N
```

Sources: [src/HexRaysCodeXplorer/GCCTypeInfo.cpp:31-189]()

## MSVC Format Parser

The `MSVCObjectFormatParser` handles binaries compiled with Microsoft Visual C++ and uses Microsoft-specific RTTI structures.

### MSVC RTTI Structures

The MSVC parser works with structures in the `RTTI` namespace:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `type_info` | Type descriptor | `vfptr`, `_M_data`, `_M_d_name` |
| `_RTTICompleteObjectLocator` | Object locator | `signature`, `offset`, `typeDescriptor`, `classDescriptor` |
| `_RTTIClassHierarchyDescriptor` | Inheritance hierarchy | `attributes`, `numBaseClasses`, `baseClassArray` |
| `_RTTIBaseClassDescriptor` | Base class info | `typeDescriptor`, `numContainedBases`, `pmd`, `attributes` |

Sources: [src/HexRaysCodeXplorer/MSVCObjectFormatParser.h:54-143]()

### MSVC Parsing Workflow  

```mermaid
flowchart TD
    A["get_rtti_info()"] --> B["findCols()"]
    B --> C["scanSeg4Cols()"]
    C --> D["Search .rdata/.data segments"]
    
    D --> E["type_info::isValid()"]
    E --> F["_RTTICompleteObjectLocator::isValid2()"]
    F --> G["colList"]
    
    G --> H["findVftables()"]
    H --> I["scanSeg4Vftables()"]
    I --> J["Match COL with vftable"]
    
    J --> K["RTTI::processVftable()"]
    K --> L["vftable::getTableInfo()"]
    K --> M["getBCDInfo()"]
    
    L --> N["Extract method count"]
    M --> O["Parse inheritance hierarchy"]
    
    N --> P["rtti_vftables map"]
    O --> P
```

Sources: [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:807-860](), [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:906-967]()

### MSVC Inheritance Handling

The MSVC parser supports complex inheritance patterns through detailed BCD (Base Class Descriptor) analysis:

```mermaid
flowchart TD
    A["getBCDInfo()"] --> B["Get classDescriptor from COL"]
    B --> C["Read numBaseClasses"]
    C --> D["Parse baseClassArray"]
    
    D --> E{For each BCD}
    E --> F["Read typeDescriptor"]
    E --> G["Read PMD info"]
    E --> H["Read attributes"]
    
    F --> I["Extract class name"]
    G --> J["mdisp, pdisp, vdisp offsets"]
    H --> K["Inheritance flags"]
    
    I --> L["bcdList entry"]
    J --> L
    K --> L
    
    L --> M{More BCDs?}
    M -->|Yes| E
    M -->|No| N["Complete hierarchy info"]
```

Sources: [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:410-489]()

## Global Data Storage

Both parsers maintain global maps for efficient data access and cross-referencing:

### GCC Parser Storage

| Global Variable | Type | Purpose |
|----------------|------|---------|
| `g_KnownVtables` | `std::unordered_map<ea_t, GCCVtableInfo*>` | Address to vtable info mapping |
| `g_KnownTypes` | `std::unordered_map<ea_t, GCCTypeInfo*>` | Address to type info mapping |
| `g_KnownVtableNames` | `std::unordered_map<std::string, GCCVtableInfo*>` | Name to vtable mapping |
| `g_KnownTypeNames` | `std::unordered_map<std::string, GCCTypeInfo*>` | Name to type mapping |
| `rtti_vftables` | `std::unordered_map<ea_t, VTBL_info_t>` | Processed vtable information |

Sources: [src/HexRaysCodeXplorer/GCCObjectFormatParser.h:179-188](), [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:49-52]()

### MSVC Parser Storage

The MSVC parser uses working data structures that are cleared after processing:

| Structure | Purpose |
|-----------|---------|
| `colList` | List of Complete Object Locator addresses |
| `rtti_vftables` | Map of processed vftable information |
| `stringCache` | Cached string data for performance |
| `tdSet`, `chdSet`, `bcdSet` | Sets tracking validated RTTI structures |

Sources: [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:151-163](), [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:661-663]()

## Integration with Type System

Both parsers feed into the `buildReconstructableTypes()` function, which converts parsed RTTI data into `ReconstructableType` instances used throughout the plugin:

```mermaid
flowchart LR
    A["GCC Parser Data"] --> C["buildReconstructableTypes()"]
    B["MSVC Parser Data"] --> C
    
    C --> D["ReconstructableType instances"]
    C --> E["ReconstructableTypeVtable instances"]
    
    D --> F["g_ReconstractedTypes map"]
    E --> F
    
    F --> G["Type System"]
    F --> H["Object Explorer"]
```

Sources: [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:292-465]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer/MicrocodeExtractor.h](src/HexRaysCodeXplorer/MicrocodeExtractor.h)
- [src/HexRaysCodeXplorer/ReconstructableType.cpp](src/HexRaysCodeXplorer/ReconstructableType.cpp)
- [src/HexRaysCodeXplorer/ReconstructableType.h](src/HexRaysCodeXplorer/ReconstructableType.h)
- [src/HexRaysCodeXplorer/gcc_rtti_til.h](src/HexRaysCodeXplorer/gcc_rtti_til.h)
- [src/HexRaysCodeXplorer/reconstructed_place_t.cpp](src/HexRaysCodeXplorer/reconstructed_place_t.cpp)

</details>



The Type System is the core component responsible for representing, managing, and synchronizing reconstructed C++ class structures within HexRaysCodeXplorer. It provides an internal representation of types discovered through binary analysis and maintains their relationships, members, and synchronization with IDA Pro's type system.

For information about the analysis engines that populate the type system, see [Analysis Engines](#3.2). For details about the UI components that display types, see [Type System](#3.4).

## Overview

The Type System manages reconstructed types through a hierarchy of classes that represent C++ structures, their members, inheritance relationships, and integration with IDA Pro's type database. The system supports both automatic type discovery from RTTI analysis and manual type editing through interactive UI components.

```mermaid
graph TB
    subgraph "Core Type Classes"
        ReconstructableType["ReconstructableType<br/>Base type representation"]
        ReconstructableMember["ReconstructableMember<br/>Class member"]
        ReconstructedMemberType["ReconstructedMemberType<br/>Abstract member type"]
    end
    
    subgraph "Member Type Implementations"
        ReconstructedMemberReType["ReconstructedMemberReType<br/>Reference to other type"]
        MemberTypeIDATypeInfoGate["MemberTypeIDATypeInfoGate<br/>IDA type wrapper"]
        MemberTypePointer["MemberTypePointer<br/>Pointer type"]
    end
    
    subgraph "Specialized Types"
        ReconstructableTypeVtable["ReconstructableTypeVtable<br/>Virtual table type"]
    end
    
    subgraph "Global Storage"
        g_ReconstractedTypes["g_ReconstractedTypes<br/>Global type registry"]
    end
    
    ReconstructableType --> ReconstructableMember
    ReconstructableMember --> ReconstructedMemberType
    ReconstructedMemberType --> ReconstructedMemberReType
    ReconstructedMemberType --> MemberTypeIDATypeInfoGate
    ReconstructedMemberType --> MemberTypePointer
    ReconstructableType --> ReconstructableTypeVtable
    g_ReconstractedTypes --> ReconstructableType
```

Sources: [src/HexRaysCodeXplorer/ReconstructableType.h:142-196](), [src/HexRaysCodeXplorer/ReconstructableType.cpp:37]()

## Type Representation

### ReconstructableType Class

The `ReconstructableType` class is the foundation of the type system, representing a single reconstructed C++ class or structure. Each type maintains collections of members, inheritance relationships, and synchronization state with IDA Pro.

| Component | Description | Storage |
|-----------|-------------|---------|
| Own Members | Direct members of this type | `std::map<unsigned int, ReconstructableMember*> ownMembers` |
| Derived Members | Members inherited from parent types | `std::map<unsigned int, ReconstructableMember*> derivedMembers` |
| Parent Types | Types this type inherits from | `std::set<ReconstructableType*> parentTypes` |
| Children Types | Types that inherit from this type | `std::set<ReconstructableType*> childrenTypes` |

```mermaid
graph LR
    subgraph "ReconstructableType Structure"
        RT["ReconstructableType"]
        OM["ownMembers<br/>map&lt;offset, member&gt;"]
        DM["derivedMembers<br/>map&lt;offset, member&gt;"]
        PT["parentTypes<br/>set&lt;type*&gt;"]
        CT["childrenTypes<br/>set&lt;type*&gt;"]
    end
    
    RT --> OM
    RT --> DM
    RT --> PT
    RT --> CT
    
    subgraph "Member Details"
        RM["ReconstructableMember"]
        Offset["offset: unsigned long"]
        Name["name: string"]
        MemberType["memberType: ReconstructedMemberType*"]
    end
    
    OM --> RM
    DM --> RM
    RM --> Offset
    RM --> Name
    RM --> MemberType
```

Sources: [src/HexRaysCodeXplorer/ReconstructableType.h:142-196](), [src/HexRaysCodeXplorer/ReconstructableType.cpp:70-77]()

### Member Type System

The type system supports different kinds of member types through a polymorphic hierarchy rooted at `ReconstructedMemberType`. This allows members to reference other reconstructed types, IDA types, or specialized constructs like pointers.

```mermaid
graph TB
    subgraph "Member Type Hierarchy"
        RMT["ReconstructedMemberType<br/>(Abstract Base)"]
        
        subgraph "Concrete Implementations"
            RMRT["ReconstructedMemberReType<br/>References another ReconstructableType"]
            MTITG["MemberTypeIDATypeInfoGate<br/>Wraps IDA tinfo_t"]
            MTP["MemberTypePointer<br/>Pointer to named type"]
            MTIFTG["MemberTypeIDAFlagsTGate<br/>Legacy IDA flags wrapper"]
        end
    end
    
    RMT --> RMRT
    RMT --> MTITG
    RMT --> MTP
    RMT --> MTIFTG
    
    subgraph "Type Operations"
        GetSize["getSize(): unsigned long"]
        GetTypeString["getTypeString(): string"]
        GetTInfo["get_idaapi_tinfo(tinfo_t*)"]
        Clone["clone(): ReconstructedMemberType*"]
    end
    
    RMT --> GetSize
    RMT --> GetTypeString
    RMT --> GetTInfo
    RMT --> Clone
```

Sources: [src/HexRaysCodeXplorer/ReconstructableType.h:51-128](), [src/HexRaysCodeXplorer/ReconstructableType.cpp:943-1103]()

## Type Management

### Global Type Registry

All reconstructed types are stored in the global registry `g_ReconstractedTypes`, which provides centralized access and prevents duplicate type creation. The registry uses type names as keys and maintains type instances throughout the plugin's lifetime.

```mermaid
graph LR
    subgraph "Type Creation and Access"
        GetType["getReconstructableType(name)"]
        Registry["g_ReconstractedTypes<br/>map&lt;string, ReconstructableType*&gt;"]
        Factory["Type Factory Logic"]
    end
    
    GetType --> Factory
    Factory --> Registry
    Registry --> Factory
    
    subgraph "Type Lifecycle"
        Create["Create if not exists"]
        Lookup["Return existing instance"]
        Manage["Manage relationships"]
    end
    
    Factory --> Create
    Factory --> Lookup
    Registry --> Manage
```

Sources: [src/HexRaysCodeXplorer/ReconstructableType.cpp:485-493](), [src/HexRaysCodeXplorer/ReconstructableType.h:219]()

### Inheritance Management

The type system handles C++ inheritance by maintaining parent-child relationships and copying inherited members to derived types. When a type inherits from another, it automatically incorporates the parent's members with adjusted offsets and naming.

| Operation | Method | Purpose |
|-----------|--------|---------|
| Add inheritance | `AddDerivedMember()` | Establish parent-child relationship |
| Copy members | `CopyMembersToOther()` | Propagate parent members to children |
| Update children | `AddSubType()` | Register child type with parent |
| Cascade changes | Upcast methods | Propagate member changes through hierarchy |

Sources: [src/HexRaysCodeXplorer/ReconstructableType.cpp:192-228](), [src/HexRaysCodeXplorer/ReconstructableType.cpp:353-375]()

## IDA Pro Integration

### Type Synchronization

The type system maintains bidirectional synchronization with IDA Pro's type database through the `SyncTypeInfo()` mechanism. This ensures that reconstructed types appear as native IDA structures and can be applied to binary data.

```mermaid
flowchart TD
    subgraph "Synchronization Process"
        ChangeDetection["Member Changes Detected"]
        SyncTrigger["SyncTypeInfo() Called"]
        CreateStruct["Create/Update IDA Structure"]
        AddMembers["Add Structure Members"]
        SetTypes["Apply Member Types"]
        UpdateUI["Refresh UI Views"]
    end
    
    ChangeDetection --> SyncTrigger
    SyncTrigger --> CreateStruct
    CreateStruct --> AddMembers
    AddMembers --> SetTypes
    SetTypes --> UpdateUI
    
    subgraph "IDA API Integration"
        get_struc_id["Compat::get_struc_id()"]
        add_struc["Compat::add_struc()"]
        add_struc_member["Compat::add_struc_member()"]
        set_member_tinfo["Compat::set_member_tinfo()"]
    end
    
    CreateStruct --> get_struc_id
    CreateStruct --> add_struc
    AddMembers --> add_struc_member
    SetTypes --> set_member_tinfo
```

Sources: [src/HexRaysCodeXplorer/ReconstructableType.cpp:377-456](), [src/HexRaysCodeXplorer/ReconstructableType.cpp:42-44]()

### Event Handling

The type system implements IDA database event hooks to maintain consistency when users modify types through IDA's native interfaces. This bidirectional integration ensures changes flow correctly between the plugin and IDA's type system.

| Event | Handler | Purpose |
|-------|---------|---------|
| `local_types_changed` | Track type additions/deletions | Sync type registry with IDA |
| `lt_udt_expanded` | Validate type expansions | Prevent corruption of reconstructed data |
| `lt_udm_created` | Handle member additions | Update reconstructed type members |
| `lt_udm_deleted` | Handle member deletions | Remove members from reconstructed types |
| `lt_udm_renamed` | Handle member renames | Update member names |
| `lt_udm_changed` | Handle member modifications | Update member types and properties |

Sources: [src/HexRaysCodeXplorer/ReconstructableType.cpp:683-869]()

## Virtual Table Support

### ReconstructableTypeVtable Class

The `ReconstructableTypeVtable` class extends `ReconstructableType` to provide specialized handling for C++ virtual tables. It maintains the association between virtual table entries and their corresponding methods, enabling function naming and navigation.

```mermaid
graph TB
    subgraph "VTable Type Structure"
        RTVT["ReconstructableTypeVtable"]
        VTAddr["vtable_address: ea_t"]
        Methods["VTable Methods<br/>as ReconstructableMembers"]
    end
    
    subgraph "VTable Operations"
        SetMethodName["SetMemberName()<br/>Updates function names"]
        ToEA["to_ea(offset)<br/>Converts offset to EA"]
        GetVTable["get_reconstructable_type_vtable()<br/>Factory method"]
    end
    
    RTVT --> VTAddr
    RTVT --> Methods
    RTVT --> SetMethodName
    RTVT --> ToEA
    RTVT --> GetVTable
    
    subgraph "Integration"
        FuncNaming["Automatic Function Naming"]
        Navigation["UI Navigation Support"]
        Analysis["RTTI Analysis Integration"]
    end
    
    SetMethodName --> FuncNaming
    ToEA --> Navigation
    GetVTable --> Analysis
```

Sources: [src/HexRaysCodeXplorer/ReconstructableType.h:198-214](), [src/HexRaysCodeXplorer/ReconstructableType.cpp:1105-1163]()

## User Interface Components

### Reconstructed Types Viewer

The type system provides a custom IDA viewer for browsing and editing reconstructed types. The viewer implements a place-based navigation system that allows users to explore type hierarchies, members, and relationships interactively.

```mermaid
graph TB
    subgraph "UI Architecture"
        Widget["Reconstructed Types Widget"]
        CustomViewer["Custom Viewer<br/>reconstructed_types_info_t"]
        PlaceSystem["reconstructed_place_t<br/>Navigation System"]
    end
    
    subgraph "User Interactions"
        KeyHandlers["Keyboard Handlers"]
        DoubleClick["Double-click Navigation"]
        ContextMenu["Context Menu Actions"]
    end
    
    subgraph "View States"
        TypeOverview["REPLACE_CLASSNAME_*"]
        ParentView["REPLACE_PARENTS"]
        ChildrenView["REPLACE_CHILDREN"]
        MemberView["REPLACE_MEMBERS"]
    end
    
    Widget --> CustomViewer
    CustomViewer --> PlaceSystem
    PlaceSystem --> ViewStates
    KeyHandlers --> ViewStates
    DoubleClick --> ViewStates
    ContextMenu --> ViewStates
```

Sources: [src/HexRaysCodeXplorer/ReconstructableType.cpp:871-931](), [src/HexRaysCodeXplorer/reconstructed_place_t.cpp:440-531]()

### Interactive Editing

The viewer supports interactive editing operations through keyboard shortcuts, allowing users to modify type definitions directly within the plugin interface.

| Key | Operation | Description |
|-----|-----------|-------------|
| `S` | Sync Type | Force synchronization with IDA's type system |
| `N` | Rename Member | Change member name |
| `D` | Add Member | Add new member at current position |
| `Y` | Change Type | Modify member type |
| `G` | Navigate | Jump to type or offset |

Sources: [src/HexRaysCodeXplorer/ReconstructableType.cpp:497-610]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer/Common.h](src/HexRaysCodeXplorer/Common.h)
- [src/HexRaysCodeXplorer/Makefile.osx](src/HexRaysCodeXplorer/Makefile.osx)
- [src/HexRaysCodeXplorer/makefile.lnx](src/HexRaysCodeXplorer/makefile.lnx)
- [src/HexRaysCodeXplorer/makefile.mac](src/HexRaysCodeXplorer/makefile.mac)
- [src/HexRaysCodeXplorer/makefile7.mac](src/HexRaysCodeXplorer/makefile7.mac)

</details>



This document provides essential information for developers who want to understand, modify, or extend the HexRaysCodeXplorer plugin. It covers the development environment setup, core development infrastructure, platform abstraction mechanisms, and build system overview.

For detailed information about specific development topics, see:
- Build system configuration and compilation: [Build System](#4.1)
- Core APIs and class interfaces: [Core Components and APIs](#4.2) 
- Utility functions and platform support: [Utilities and Platform Support](#4.3)
- Adding new features and parsers: [Extending the Plugin](#4.4)

## Development Environment Requirements

The plugin requires a properly configured development environment with access to the IDA Pro SDK and Hex-Rays Decompiler SDK. The codebase supports multiple platforms and architectures through a sophisticated build system.

### Platform Support Matrix

| Platform | Architecture | Compiler | Output Extension |
|----------|-------------|----------|------------------|
| Windows | 32-bit | MSVC | `.dll` |
| Windows | 64-bit | MSVC | `.dll` |
| Linux | 32-bit | GCC | `.so` |
| Linux | 64-bit | GCC | `.so` |
| macOS | 32-bit | Clang | `.pmc` / `.dylib` |
| macOS | 64-bit | Clang | `.pmc64` / `.dylib` |

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        DevEnv[Developer Workstation]
        IDA_SDK[IDA Pro SDK]
        HEXRAYS_SDK[Hex-Rays Decompiler SDK]
        BuildTools[Platform Build Tools]
    end
    
    subgraph "Platform Abstraction Layer"
        Common["Common.h"]
        Linux["Linux.h"]
        PlatformMacros["Platform Macros"]
    end
    
    subgraph "SDK Integration Layer"
        IDAHeaders["IDA SDK Headers"]
        HexRaysHeaders["Hex-Rays Headers"]
        SDKWrapper["SDK Version Compatibility"]
    end
    
    subgraph "Build System"
        CMake["CMakeLists.txt"]
        LinuxMake["makefile.lnx"]
        MacMake["makefile7.mac"]
        OSXMake["Makefile.osx"]
    end
    
    DevEnv --> IDA_SDK
    DevEnv --> HEXRAYS_SDK
    DevEnv --> BuildTools
    
    IDA_SDK --> Common
    HEXRAYS_SDK --> Common
    
    Common --> IDAHeaders
    Common --> HexRaysHeaders
    Common --> SDKWrapper
    Common --> Linux
    Common --> PlatformMacros
    
    BuildTools --> CMake
    BuildTools --> LinuxMake
    BuildTools --> MacMake
    BuildTools --> OSXMake
```

Sources: [src/HexRaysCodeXplorer/Common.h:1-154](), [src/HexRaysCodeXplorer/makefile.lnx:1-72](), [src/HexRaysCodeXplorer/makefile7.mac:1-53]()

## Platform Abstraction Infrastructure

The plugin uses a comprehensive platform abstraction system centered around `Common.h`, which handles compiler differences, SDK integration, and cross-platform compatibility.

### Platform Detection and Configuration

```mermaid
flowchart TD
    Compile[Compilation Start] --> PlatformCheck{Platform Detection}
    
    PlatformCheck -->|Windows| WinConfig["Windows Configuration"]
    PlatformCheck -->|Linux| LinuxConfig["Linux Configuration"]  
    PlatformCheck -->|macOS| MacConfig["macOS Configuration"]
    
    WinConfig --> WinMacros["__NT__, DLLEXPORT"]
    LinuxConfig --> LinuxMacros["__LINUX__, GCC diagnostics"]
    MacConfig --> MacMacros["__MAC__, Clang diagnostics"]
    
    WinMacros --> SDKIncludes["SDK Header Includes"]
    LinuxMacros --> SDKIncludes
    MacMacros --> SDKIncludes
    
    SDKIncludes --> IDAHeaders["ida.hpp, hexrays.hpp, etc."]
    SDKIncludes --> VersionCheck["SDK Version Compatibility"]
    
    VersionCheck --> TemplateGen["Template Code Generation"]
    TemplateGen --> CompilerWarnings["Warning Suppression"]
    CompilerWarnings --> Build["Plugin Build"]
```

The platform abstraction handles:

- **Compiler-specific warnings**: Lines [src/HexRaysCodeXplorer/Common.h:44-47]() suppress deprecated declaration warnings for GCC
- **DLL export macros**: [src/HexRaysCodeXplorer/Common.h:30-38]() define platform-specific export declarations
- **SDK version compatibility**: [src/HexRaysCodeXplorer/Common.h:100-104]() handle changes between IDA SDK versions
- **Template compatibility**: [src/HexRaysCodeXplorer/Common.h:106-135]() provide version-agnostic API wrappers

Sources: [src/HexRaysCodeXplorer/Common.h:30-135]()

## SDK Integration and Compatibility Layer

The plugin integrates extensively with both the IDA Pro SDK and Hex-Rays Decompiler SDK through a carefully managed header inclusion system.

### SDK Integration Architecture

```mermaid
graph LR
    subgraph "IDA Pro SDK"
        ida_hpp["ida.hpp"]
        idp_hpp["idp.hpp"] 
        kernwin_hpp["kernwin.hpp"]
        graph_hpp["graph.hpp"]
        loader_hpp["loader.hpp"]
        typeinf_hpp["typeinf.hpp"]
    end
    
    subgraph "Hex-Rays SDK"
        hexrays_hpp["hexrays.hpp"]
        ctree["C-tree APIs"]
        microcode["Microcode APIs"]
    end
    
    subgraph "Common.h Integration"
        PragmaSection["Compiler Pragmas"]
        HeaderIncludes["Header Includes"]
        VersionMacros["Version Macros"]
        TemplateWrappers["Template Wrappers"]
    end
    
    subgraph "Plugin Components"
        CodeXplorer["CodeXplorer.cpp"]
        TypeReconstructor["TypeReconstructor"]
        ObjectExplorer["ObjectExplorer"]
        MicrocodeExtractor["MicrocodeExtractor"]
    end
    
    ida_hpp --> HeaderIncludes
    idp_hpp --> HeaderIncludes
    kernwin_hpp --> HeaderIncludes
    graph_hpp --> HeaderIncludes
    loader_hpp --> HeaderIncludes
    typeinf_hpp --> HeaderIncludes
    hexrays_hpp --> HeaderIncludes
    
    PragmaSection --> HeaderIncludes
    HeaderIncludes --> VersionMacros
    VersionMacros --> TemplateWrappers
    
    TemplateWrappers --> CodeXplorer
    TemplateWrappers --> TypeReconstructor
    TemplateWrappers --> ObjectExplorer
    TemplateWrappers --> MicrocodeExtractor
```

Key integration points include:

- **Warning management**: [src/HexRaysCodeXplorer/Common.h:56-69]() and [src/HexRaysCodeXplorer/Common.h:93-98]() handle compiler-specific warnings from IDA SDK
- **Version compatibility**: The `EA_SIZE` macro [src/HexRaysCodeXplorer/Common.h:100-104]() adapts to SDK version changes
- **Template wrappers**: The `print1wrapper` template [src/HexRaysCodeXplorer/Common.h:116-135]() provides compatibility across SDK versions

Sources: [src/HexRaysCodeXplorer/Common.h:56-152]()

## Development Workflow Overview

The development process follows a cross-platform build workflow that accommodates different development environments and target platforms.

### Build Process Flow

```mermaid
flowchart TD
    EnvSetup["Environment Setup"] --> EnvCheck{"Environment Validation"}
    
    EnvCheck -->|Missing SDK| Error["Error: SDK Paths Required"]
    EnvCheck -->|Valid| PlatformSelect{"Platform Selection"}
    
    PlatformSelect -->|Linux| LinuxBuild["Linux Build Process"]
    PlatformSelect -->|macOS| MacBuild["macOS Build Process"] 
    PlatformSelect -->|Windows| WinBuild["Windows Build Process"]
    
    LinuxBuild --> LinuxCompile["g++ with -fPIC -D__LINUX__"]
    MacBuild --> MacCompile["clang++ with -D__MAC__"]
    WinBuild --> WinCompile["MSVC with Windows flags"]
    
    LinuxCompile --> ArchSelect{"Architecture Selection"}
    MacCompile --> ArchSelect
    WinCompile --> ArchSelect
    
    ArchSelect -->|32-bit| Build32["32-bit Build"]
    ArchSelect -->|64-bit| Build64["64-bit Build"]
    
    Build32 --> Link32["Link with -lida"]
    Build64 --> Link64["Link with -lida64"]
    
    Link32 --> Output32["Output Plugin (.so/.pmc/.dll)"]
    Link64 --> Output64["Output Plugin (.so/.pmc64/.dll)"]
    
    Output32 --> Install["Install to IDA plugins/"]
    Output64 --> Install
```

The build system performs several validation steps:

- **Environment validation**: [src/HexRaysCodeXplorer/makefile.lnx:61-71]() checks for required `IDA_SDK`, `IDA_DIR`, and `EA64` variables
- **Architecture selection**: [src/HexRaysCodeXplorer/makefile.lnx:36-45]() conditionally includes 64-bit flags and libraries
- **Compiler configuration**: Platform-specific compiler flags and library linking

Sources: [src/HexRaysCodeXplorer/makefile.lnx:1-72](), [src/HexRaysCodeXplorer/makefile7.mac:1-53](), [src/HexRaysCodeXplorer/Makefile.osx:1-54]()

## Core Source File Organization

The plugin is organized into discrete functional modules, each handling specific aspects of the reverse engineering process.

### Source File Dependencies

```mermaid
graph TD
    subgraph "Core Plugin Files"
        CodeXplorer["CodeXplorer.cpp"]
        Common["Common.h"]
    end
    
    subgraph "Analysis Engines"
        TypeReconstructor["TypeReconstructor.cpp"]
        ObjectExplorer["ObjectExplorer.cpp"]
        MicrocodeExtractor["MicrocodeExtractor.cpp"]
        CtreeExtractor["CtreeExtractor.cpp"]
    end
    
    subgraph "Format Parsers"
        GCCObjectFormatParser["GCCObjectFormatParser.cpp"]
        MSVCObjectFormatParser["MSVCObjectFormatParser.cpp"]
        IObjectFormatParser["IObjectFormatParser.cpp"]
        GCCTypeInfo["GCCTypeInfo.cpp"]
        GCCVtableInfo["GCCVtableInfo.cpp"]
    end
    
    subgraph "Visualization"
        CtreeGraphBuilder["CtreeGraphBuilder.cpp"]
    end
    
    subgraph "Support Infrastructure"
        TypeExtractor["TypeExtractor.cpp"]
        ReconstructableType["ReconstructableType.cpp"]
        ReconstructedPlace["reconstructed_place_t.cpp"]
        Utility["Utility.cpp"]
        Debug["Debug.cpp"]
    end
    
    Common --> CodeXplorer
    Common --> TypeReconstructor
    Common --> ObjectExplorer
    Common --> MicrocodeExtractor
    Common --> CtreeExtractor
    Common --> GCCObjectFormatParser
    Common --> MSVCObjectFormatParser
    
    CodeXplorer --> TypeReconstructor
    CodeXplorer --> ObjectExplorer
    CodeXplorer --> MicrocodeExtractor
    CodeXplorer --> CtreeExtractor
    
    ObjectExplorer --> GCCObjectFormatParser
    ObjectExplorer --> MSVCObjectFormatParser
    ObjectExplorer --> IObjectFormatParser
    
    GCCObjectFormatParser --> GCCTypeInfo
    GCCObjectFormatParser --> GCCVtableInfo
    
    CtreeExtractor --> CtreeGraphBuilder
    
    TypeReconstructor --> TypeExtractor
    TypeReconstructor --> ReconstructableType
    
    ObjectExplorer --> ReconstructedPlace
    
    CodeXplorer --> Utility
    CodeXplorer --> Debug
```

Each source file serves a specific purpose:

- **CodeXplorer.cpp**: Main plugin entry point and IDA integration
- **Analysis engines**: Core functionality for type reconstruction, object analysis, and code analysis
- **Format parsers**: Handle compiler-specific RTTI and object format parsing
- **Support infrastructure**: Utility functions, debugging, and data structures

Sources: [src/HexRaysCodeXplorer/makefile.lnx:14-29](), [src/HexRaysCodeXplorer/makefile7.mac:9-24]()

## Development Best Practices

When developing with HexRaysCodeXplorer, several key principles should be followed:

### Code Organization Principles

1. **Platform abstraction**: All platform-specific code should go through the abstraction layer in `Common.h`
2. **SDK compatibility**: Use the template wrappers for cross-version compatibility
3. **Modular design**: Keep analysis engines, parsers, and UI components separate
4. **Error handling**: Leverage the Debug infrastructure for consistent error reporting

### Environment Variables Required

| Variable | Purpose | Example |
|----------|---------|---------|
| `IDA_SDK` | Path to IDA Pro SDK | `/opt/ida-sdk` |
| `IDA_DIR` | Path to IDA Pro installation | `/opt/ida-pro` |
| `EA64` | Architecture selection (Linux) | `0` for 32-bit, `1` for 64-bit |

The build system enforces these requirements through validation checks in each makefile.

Sources: [src/HexRaysCodeXplorer/makefile.lnx:62-70](), [src/HexRaysCodeXplorer/makefile7.mac:44-50]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer.sln](src/HexRaysCodeXplorer.sln)
- [src/HexRaysCodeXplorer.xcodeproj/project.pbxproj](src/HexRaysCodeXplorer.xcodeproj/project.pbxproj)
- [src/HexRaysCodeXplorer/HexRaysCodeXplorer.vcxproj](src/HexRaysCodeXplorer/HexRaysCodeXplorer.vcxproj)
- [src/HexRaysCodeXplorer/Makefile.osx](src/HexRaysCodeXplorer/Makefile.osx)
- [src/HexRaysCodeXplorer/ObjectExplorer.h](src/HexRaysCodeXplorer/ObjectExplorer.h)
- [src/HexRaysCodeXplorer/makefile.lnx](src/HexRaysCodeXplorer/makefile.lnx)
- [src/HexRaysCodeXplorer/makefile.mac](src/HexRaysCodeXplorer/makefile.mac)
- [src/HexRaysCodeXplorer/makefile7.mac](src/HexRaysCodeXplorer/makefile7.mac)
- [src/cmake/FindIdaSdk.cmake](src/cmake/FindIdaSdk.cmake)

</details>



The HexRaysCodeXplorer build system provides comprehensive cross-platform compilation support for creating IDA Pro plugin binaries on Windows, Linux, and macOS. The system handles both 32-bit and 64-bit architectures and manages integration with the IDA Pro SDK and Hex-Rays decompiler SDK dependencies.

For information about extending the plugin's functionality, see [Extending the Plugin](#4.4). For core component documentation, see [Core Components and APIs](#4.2).

## Build System Architecture

The build system supports multiple build environments through platform-specific configurations:

```mermaid
graph TD
    subgraph "Build Targets"
        Win32["Windows 32-bit<br/>HexRaysCodeXplorer.dll"]
        Win64["Windows 64-bit<br/>HexRaysCodeXplorer64.dll"]
        Linux32["Linux 32-bit<br/>HexRaysCodeXplorer.so"]
        Linux64["Linux 64-bit<br/>HexRaysCodeXplorer64.so"]
        Mac32["macOS 32-bit<br/>HexRaysCodeXplorer.dylib"]
        Mac64["macOS 64-bit<br/>HexRaysCodeXplorer64.dylib"]
    end
    
    subgraph "Build Systems"
        VS["Visual Studio<br/>HexRaysCodeXplorer.vcxproj"]
        LinuxMake["Linux Makefile<br/>makefile.lnx"]
        MacMake7["macOS Makefile<br/>makefile7.mac"]
        MacMakeOSX["macOS Makefile<br/>Makefile.osx"]
        CMakeFind["CMake Module<br/>FindIdaSdk.cmake"]
    end
    
    subgraph "Dependencies"
        IDASDK["IDA Pro SDK<br/>$(IDA_SDK)"]
        HEXRAYSSDK["Hex-Rays SDK<br/>$(HEXRAYS_SDK)"]
        IDADIR["IDA Installation<br/>$(IDA_DIR)"]
    end
    
    VS --> Win32
    VS --> Win64
    LinuxMake --> Linux32
    LinuxMake --> Linux64
    MacMake7 --> Mac32
    MacMake7 --> Mac64
    MacMakeOSX --> Mac32
    MacMakeOSX --> Mac64
    
    IDASDK --> VS
    IDASDK --> LinuxMake
    IDASDK --> MacMake7
    IDASDK --> MacMakeOSX
    HEXRAYSSDK --> VS
    HEXRAYSSDK --> LinuxMake
    HEXRAYSSDK --> MacMake7
    HEXRAYSSDK --> MacMakeOSX
    IDADIR --> VS
    IDADIR --> LinuxMake
    IDADIR --> MacMake7
    IDADIR --> MacMakeOSX
```

Sources: [src/HexRaysCodeXplorer/HexRaysCodeXplorer.vcxproj:1-227](), [src/HexRaysCodeXplorer/makefile.lnx:1-72](), [src/HexRaysCodeXplorer/makefile7.mac:1-53](), [src/HexRaysCodeXplorer/Makefile.osx:1-54]()

## Source Files and Compilation Units

All build configurations compile the same set of source files into the plugin binary:

| Component | Source File | Purpose |
|-----------|-------------|---------|
| Main Plugin | `CodeXplorer.cpp` | Plugin entry point and IDA integration |
| Type Analysis | `TypeReconstructor.cpp`, `TypeExtractor.cpp` | C++ type reconstruction engine |
| Object Analysis | `ObjectExplorer.cpp` | VTBL and RTTI analysis |
| Format Parsers | `GCCObjectFormatParser.cpp`, `MSVCObjectFormatParser.cpp` | Compiler-specific format handling |
| Type Info | `GCCTypeInfo.cpp`, `GCCVtableInfo.cpp` | GCC RTTI parsing |
| Parser Interface | `IObjectFormatParser.cpp` | Abstract parser interface |
| Data Structures | `ReconstructableType.cpp`, `reconstructed_place_t.cpp` | Type system data structures |
| Code Analysis | `CtreeExtractor.cpp`, `CtreeGraphBuilder.cpp` | C-tree analysis and visualization |
| Microcode | `MicrocodeExtractor.cpp` | Hex-Rays microcode processing |
| Utilities | `Debug.cpp`, `Utility.cpp` | Common utility functions |

Sources: [src/HexRaysCodeXplorer/makefile.lnx:14-29](), [src/HexRaysCodeXplorer/HexRaysCodeXplorer.vcxproj:187-203](), [src/HexRaysCodeXplorer/makefile7.mac:9-24]()

## Platform-Specific Build Systems

### Windows Build (Visual Studio)

The Windows build uses a Visual Studio 2019 project with multiple configurations:

```mermaid
graph LR
    subgraph "Visual Studio Configurations"
        DebugConfig["Debug|x64<br/>32-bit EA addresses"]
        Debug64Config["Debug x64|x64<br/>64-bit EA addresses"]
        ReleaseConfig["Release|x64<br/>32-bit EA addresses"]
        Release64Config["Release x64|x64<br/>64-bit EA addresses"]
    end
    
    subgraph "Preprocessor Definitions"
        Debug32Defs["__MAKEDLL__<br/>__NT__<br/>__IDP__<br/>__X64__<br/>WIN32<br/>_DEBUG"]
        Debug64Defs["__MAKEDLL__<br/>__NT__<br/>__IDP__<br/>__EA64__<br/>__X64__<br/>WIN32<br/>_DEBUG"]
        Release32Defs["__MAKEDLL__<br/>__NT__<br/>__IDP__<br/>__X64__<br/>WIN32<br/>NDEBUG"]
        Release64Defs["__MAKEDLL__<br/>__NT__<br/>__IDP__<br/>__EA64__<br/>__X64__<br/>WIN32<br/>NDEBUG"]
    end
    
    subgraph "Output"
        Win32DLL["HexRaysCodeXplorer.dll<br/>$(IDADIR)\\plugins\\"]
        Win64DLL["HexRaysCodeXplorer64.dll<br/>$(IDADIR)\\plugins\\"]
    end
    
    DebugConfig --> Debug32Defs
    Debug64Config --> Debug64Defs
    ReleaseConfig --> Release32Defs
    Release64Config --> Release64Defs
    
    DebugConfig --> Win32DLL
    ReleaseConfig --> Win32DLL
    Debug64Config --> Win64DLL
    Release64Config --> Win64DLL
```

Key Visual Studio settings:
- **Include Directories**: `$(IDASDK)\include`, `$(IDADIR)\plugins\hexrays_sdk\include`
- **Library Directories**: `$(IDASDK)\lib\x64_win_vc_32` (32-bit), `$(IDASDK)\lib\x64_win_vc_64` (64-bit)  
- **Additional Dependencies**: `ida.lib`, `user32.lib`
- **Export Symbol**: `/EXPORT:PLUGIN`

Sources: [src/HexRaysCodeXplorer/HexRaysCodeXplorer.vcxproj:105-186](), [src/HexRaysCodeXplorer.sln:1-40]()

### Linux Build (Makefile)

The Linux build system uses GNU Make with conditional compilation:

```mermaid
graph TD
    subgraph "Environment Variables"
        IDASDK_ENV["IDA_SDK<br/>Path to IDA SDK"]
        IDADIR_ENV["IDA_DIR<br/>IDA installation directory"]
        EA64_ENV["EA64<br/>0=32-bit, 1=64-bit"]
    end
    
    subgraph "Compiler Configuration"
        GCC_64["g++ -m64<br/>64-bit compilation"]
        CFLAGS_64["-fPIC -D__LINUX__<br/>-D__PLUGIN__ -std=c++11<br/>-D__X64__ -D_GLIBCXX_USE_CXX11_ABI=0"]
        LDFLAGS_64["-shared -m64<br/>-static-libgcc -static-libstdc++"]
    end
    
    subgraph "Conditional Linking"
        EA64_CHECK{"EA64=1?"}
        LIB32["-lida<br/>HexRaysCodeXplorer.so"]
        LIB64["-lida64<br/>-D__EA64__<br/>HexRaysCodeXplorer64.so"]
    end
    
    IDASDK_ENV --> GCC_64
    IDADIR_ENV --> GCC_64
    EA64_ENV --> EA64_CHECK
    GCC_64 --> CFLAGS_64
    CFLAGS_64 --> LDFLAGS_64
    EA64_CHECK -->|No| LIB32
    EA64_CHECK -->|Yes| LIB64
```

Build commands:
```bash
# 32-bit build
make EA64=0 IDA_SDK=/path/to/sdk IDA_DIR=/path/to/ida

# 64-bit build  
make EA64=1 IDA_SDK=/path/to/sdk IDA_DIR=/path/to/ida

# Install to IDA plugins directory
make install
```

Sources: [src/HexRaysCodeXplorer/makefile.lnx:1-72]()

### macOS Build (Makefile)

The macOS build system provides support for both newer (Clang) and older (GCC) toolchains:

```mermaid
graph LR
    subgraph "macOS Build Variants"
        Modern["makefile7.mac<br/>Clang++ with dylib"]
        Legacy["Makefile.osx<br/>GCC with pmc"]
        Deprecated["makefile.mac<br/>Mixed configuration"]
    end
    
    subgraph "Modern Build (makefile7.mac)"
        ClangCXX["clang++"]
        MacSDK["$(shell xcrun --show-sdk-path)"]
        DylibOut[".dylib output"]
        BothArch["32-bit and 64-bit targets"]
    end
    
    subgraph "Legacy Build (Makefile.osx)"
        GccCXX["g++"]
        PmcOut[".pmc/.pmc64 output"] 
        ProLib["libpro.a linking"]
    end
    
    Modern --> ClangCXX
    ClangCXX --> MacSDK
    MacSDK --> DylibOut
    DylibOut --> BothArch
    
    Legacy --> GccCXX  
    GccCXX --> ProLib
    ProLib --> PmcOut
```

Modern macOS build (recommended):
```bash
# Build both 32-bit and 64-bit
make -f makefile7.mac IDA_SDK=/path/to/sdk IDA_DIR=/path/to/ida

# Install
make -f makefile7.mac install
```

Compiler flags for modern build:
- **CXXFLAGS**: `-m64 -fPIC -shared -D__PLUGIN__ -D__X64__ -std=c++11 -static-libstdc++`
- **SDK**: Automatically detected via `xcrun --show-sdk-path --sdk macosx`
- **Libraries**: `-lc -lpthread -ldl -lc++ -liconv`

Sources: [src/HexRaysCodeXplorer/makefile7.mac:1-53](), [src/HexRaysCodeXplorer/Makefile.osx:1-54](), [src/HexRaysCodeXplorer/makefile.mac:1-83]()

## CMake Integration

The build system includes a comprehensive CMake module for IDA SDK integration:

```mermaid
graph TD
    subgraph "CMake Functions"
        FindIda["find_package(IdaSdk)"]
        AddPlugin["add_ida_plugin(name)"]
        AddLoader["add_ida_loader(name)"]
        AddLibrary["add_ida_library(name)"]
    end
    
    subgraph "Platform Detection"
        PlatformCheck{"Platform?"}
        MacPlatform["IdaSdk_PLATFORM = __MAC__"]
        LinuxPlatform["IdaSdk_PLATFORM = __LINUX__"]
        WindowsPlatform["IdaSdk_PLATFORM = __NT__"]
    end
    
    subgraph "Architecture Support"
        ArchCheck{"Architecture?"}
        EA32["EA32: 32-bit addresses"]
        EA64["EA64: 64-bit addresses<br/>__EA64__ define"]
    end
    
    subgraph "Common Definitions"
        CommonDefs["__X64__<br/>__IDP__<br/>USE_DANGEROUS_FUNCTIONS<br/>USE_STANDARD_FILE_FUNCTIONS"]
    end
    
    FindIda --> PlatformCheck
    PlatformCheck -->|Apple| MacPlatform
    PlatformCheck -->|Unix| LinuxPlatform  
    PlatformCheck -->|Win32| WindowsPlatform
    
    AddPlugin --> ArchCheck
    AddLoader --> ArchCheck
    AddLibrary --> ArchCheck
    ArchCheck --> EA32
    ArchCheck --> EA64
    
    MacPlatform --> CommonDefs
    LinuxPlatform --> CommonDefs
    WindowsPlatform --> CommonDefs
```

CMake usage example:
```cmake
find_package(IdaSdk REQUIRED)
add_ida_plugin(HexRaysCodeXplorer 
    CodeXplorer.cpp
    TypeReconstructor.cpp
    ObjectExplorer.cpp
    # ... other sources
)
```

Key CMake functions:
- **`_ida_common_target_settings()`**: Applies common compiler definitions and include paths
- **`_ida_plugin()`**: Creates plugin targets with proper linking and export symbols
- **`ida_target_link_libraries()`**: Platform-agnostic library linking for both EA32/EA64 targets

Sources: [src/cmake/FindIdaSdk.cmake:1-313]()

## Dependency Management

The build system requires specific environment variables and SDK configurations:

| Dependency | Environment Variable | Purpose |
|------------|---------------------|---------|
| IDA Pro SDK | `IDA_SDK` or `IDASDK` | Headers and import libraries |
| IDA Installation | `IDA_DIR` or `IDADIR` | Runtime libraries and plugin directory |
| Hex-Rays SDK | `$(IDA_DIR)/plugins/hexrays_sdk` | Decompiler API headers |

**Required IDA SDK Structure**:
```
$(IDA_SDK)/
├── include/           # IDA Pro headers (pro.h, ida.hpp, etc.)
└── lib/
    ├── x64_win_vc_32/ # Windows 32-bit libraries
    ├── x64_win_vc_64/ # Windows 64-bit libraries  
    ├── x64_linux_gcc_32/ # Linux 32-bit libraries
    ├── x64_linux_gcc_64/ # Linux 64-bit libraries
    ├── x86_mac_gcc_32/   # macOS 32-bit libraries
    └── x64_mac_clang_64/ # macOS 64-bit libraries
```

**Required Hex-Rays SDK Structure**:
```
$(IDA_DIR)/plugins/hexrays_sdk/
└── include/           # Hex-Rays decompiler headers
    ├── hexrays.hpp
    ├── frame.hpp
    └── typeinf.hpp
```

Sources: [src/HexRaysCodeXplorer/makefile.lnx:62-70](), [src/HexRaysCodeXplorer/makefile7.mac:44-50](), [src/cmake/FindIdaSdk.cmake:62-76]()

## Build Configuration Matrix

The build system supports multiple configuration combinations across platforms:

| Platform | Architecture | Output File | Preprocessor Defines |
|----------|--------------|-------------|---------------------|
| Windows | 32-bit EA | `HexRaysCodeXplorer.dll` | `__NT__`, `__X64__`, `__IDP__` |
| Windows | 64-bit EA | `HexRaysCodeXplorer64.dll` | `__NT__`, `__EA64__`, `__X64__`, `__IDP__` |
| Linux | 32-bit EA | `HexRaysCodeXplorer.so` | `__LINUX__`, `__X64__`, `__PLUGIN__` |
| Linux | 64-bit EA | `HexRaysCodeXplorer64.so` | `__LINUX__`, `__EA64__`, `__X64__`, `__PLUGIN__` |
| macOS | 32-bit EA | `HexRaysCodeXplorer.dylib` | `__MAC__`, `__PLUGIN__` |
| macOS | 64-bit EA | `HexRaysCodeXplorer64.dylib` | `__MAC__`, `__EA64__`, `__PLUGIN__` |

All configurations link against:
- Standard libraries: `libc`, `libpthread`
- IDA libraries: `lida` (32-bit EA) or `lida64` (64-bit EA)
- Platform-specific system libraries

The build system automatically installs compiled plugins to the appropriate IDA plugins directory (`$(IDA_DIR)/plugins/`) for immediate use.

Sources: [src/HexRaysCodeXplorer/makefile.lnx:36-45](), [src/HexRaysCodeXplorer/HexRaysCodeXplorer.vcxproj:73-104](), [src/HexRaysCodeXplorer/makefile7.mac:31-35]()

---

# Page: Core Components and APIs

# Core Components and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer/CodeXplorer.cpp](src/HexRaysCodeXplorer/CodeXplorer.cpp)
- [src/HexRaysCodeXplorer/ObjectExplorer.cpp](src/HexRaysCodeXplorer/ObjectExplorer.cpp)
- [src/HexRaysCodeXplorer/TypeReconstructor.cpp](src/HexRaysCodeXplorer/TypeReconstructor.cpp)

</details>



This document provides technical reference for the core components, classes, and APIs that make up the HexRaysCodeXplorer plugin. It covers the primary architectural elements that developers need to understand when working with or extending the plugin codebase.

For information about the overall system architecture, see [Architecture](#3). For build system details, see [Build System](#4.1). For extending functionality, see [Extending the Plugin](#4.4).

## Plugin Core Architecture

The HexRaysCodeXplorer plugin is built around several interconnected core components that integrate with IDA Pro's hexrays decompiler. The main entry point coordinates these components through a unified callback and action system.

```mermaid
graph TB
    subgraph "Plugin Core"
        PluginEntry["codexplorer_ctx_t"]
        ActionHandler["menu_action_handler"]
        CallbackRouter["callback()"]
    end
    
    subgraph "Analysis Engines"
        TypeRecon["type_builder_t"]
        ObjectExplorer["search_objects()"]
        GraphBuilder["graph_builder_t"]
    end
    
    subgraph "UI Integration"
        MenuActions["Action Descriptors"]
        CustomViewers["Custom Viewers"]
        PopupMenus["Popup Menus"]
    end
    
    subgraph "IDA SDK Integration"
        HexraysAPI["Hexrays SDK"]
        IDASDK["IDA SDK"]
        WidgetSystem["Widget System"]
    end
    
    PluginEntry --> ActionHandler
    PluginEntry --> CallbackRouter
    ActionHandler --> TypeRecon
    ActionHandler --> ObjectExplorer
    ActionHandler --> GraphBuilder
    CallbackRouter --> MenuActions
    MenuActions --> CustomViewers
    CustomViewers --> PopupMenus
    
    TypeRecon --> HexraysAPI
    ObjectExplorer --> IDASDK
    GraphBuilder --> HexraysAPI
    CustomViewers --> WidgetSystem
```

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:736-819]()

## Type Reconstruction Engine

The type reconstruction system analyzes decompiled code to automatically infer and create structure definitions. The core implementation revolves around the `type_builder_t` class which traverses ctree structures to identify field accesses and build type information.

### Core Type System Classes

```mermaid
classDiagram
    class type_reference {
        +tinfo_t type
        +int hlpr_off
        +int hlpr_size
        +int final_off
        +int final_size
        +bool is_pointer
        +init(cexpr_t* e)
        +update_type(cexpr_t* e)
        +update_offset(int offset)
        +get_offset()
    }
    
    class type_builder_t {
        +std::set~qstring~ expression_to_match
        +std::map~int, struct_filed~ structure
        +visit_expr(cexpr_t* e)
        +get_structure(qstring name)
        +check_ptr(cexpr_t* e, struct_filed& str_fld)
        +check_memptr(struct_filed& str_fld)
    }
    
    class struct_filed {
        +int offset
        +int size
        +ea_t vftbl
        +bool is_pointer
    }
    
    type_builder_t --> struct_filed : manages
    type_builder_t --> type_reference : uses
    type_reference --> struct_filed : populates
```

**Sources:** [src/HexRaysCodeXplorer/TypeReconstructor.cpp:43-76](), [src/HexRaysCodeXplorer/TypeReconstructor.cpp:148-181](), [src/HexRaysCodeXplorer/TypeReconstructor.cpp:152-158]()

### Type Reconstruction API

The primary API functions provide both interactive and programmatic type reconstruction capabilities:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `reconstruct_type_cb(void* ud)` | Interactive type reconstruction from UI | `vdui_t*` user data |
| `reconstruct_type(cfuncptr_t cfunc, qstring& var_name, qstring& type_name)` | Programmatic type reconstruction | Function pointer, variable name, type name |
| `reconstruct_type(reconstruct_type_params_t& params)` | Batch reconstruction with parameters | Parameters structure |

The reconstruction process follows this workflow:

```mermaid
flowchart TD
    Start["reconstruct_type_cb()"] --> GetItem["Get Current Item"]
    GetItem --> ValidateVar["Validate Local Variable"]
    ValidateVar --> CreateBuilder["Create type_builder_t"]
    CreateBuilder --> TraverseTree["Apply to Ctree Body"]
    TraverseTree --> CheckFields["Check Structure Fields"]
    CheckFields --> PromptName["Prompt for Type Name"]
    PromptName --> CreateStruct["Create IDA Structure"]
    CreateStruct --> SetVarType["Set Variable Type"]
    SetVarType --> RefreshUI["Refresh UI"]
```

**Sources:** [src/HexRaysCodeXplorer/TypeReconstructor.cpp:617-690](), [src/HexRaysCodeXplorer/TypeReconstructor.cpp:692-740]()

## Object Explorer System

The Object Explorer provides VTBL and RTTI analysis capabilities through a comprehensive object detection and visualization system. It identifies virtual tables in binary segments and presents them through custom UI components.

### Virtual Table Detection

The core object detection revolves around `VTBL_info_t` structures and segment analysis:

```mermaid
graph TD
    SearchEntry["search_objects()"] --> InitParser["init_object_format_parser()"]
    InitParser --> RTTISearch["find_vtables_rtti()"]
    InitParser --> VTBLSearch["find_vtables()"]
    
    RTTISearch --> ParseRTTI["object_format_parser.get_rtti_info()"]
    VTBLSearch --> ScanSegments["Scan .rdata/.data segments"]
    
    ParseRTTI --> PopulateLists["Populate vtbl_t_list"]
    ScanSegments --> ProcessVTBL["process_vtbl()"]
    ProcessVTBL --> GetVTBLInfo["get_vtbl_info()"]
    GetVTBLInfo --> PopulateLists
    
    PopulateLists --> UpdateGlobals["Update Global Lists"]
```

**Sources:** [src/HexRaysCodeXplorer/ObjectExplorer.cpp:380-396](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:276-303](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:309-371]()

### Virtual Table Data Structures

```mermaid
classDiagram
    class VTBL_info_t {
        +ea_t ea_begin
        +ea_t ea_end
        +qstring vtbl_name
        +uval_t methods
    }
    
    class object_explorer_info_t {
        +TWidget* widget
        +TWidget* cv
        +TWidget* codeview
        +strvec_t sv
    }
    
    VTBL_info_t --> "stored in" vtbl_t_list
    object_explorer_info_t --> "displays" vtbl_t_list
```

**Sources:** [src/HexRaysCodeXplorer/ObjectExplorer.cpp:45-48]()

### Object Explorer API Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `search_objects(bool b_force)` | Main object discovery entry point | `void` |
| `get_vbtbl_by_ea(ea_t vtbl_addr, VTBL_info_t& vtbl)` | Retrieve VTBL info by address | `bool` |
| `create_vtbl_struct(ea_t vtbl_addr, ea_t vtbl_addr_end, qstring& vtbl_name, uval_t idx)` | Create IDA structure from VTBL | `tid_t` |
| `object_explorer_form_init()` | Initialize Object Explorer UI | `void` |

**Sources:** [src/HexRaysCodeXplorer/ObjectExplorer.cpp:380-396](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:186-201](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:206-273](), [src/HexRaysCodeXplorer/ObjectExplorer.cpp:644-688]()

## Graph Builder System

The graph builder creates visual representations of ctree structures through the `graph_builder_t` class, which inherits from `ctree_parentee_t` to traverse code trees.

### Graph Construction Pipeline

```mermaid
flowchart LR
    CtreeInput["Ctree Structure"] --> GraphBuilder["graph_builder_t"]
    GraphBuilder --> AddNodes["add_node()"]
    GraphBuilder --> ProcessItems["process()"]
    AddNodes --> CreateEdges["create_edge()"]
    ProcessItems --> ReverseMap["reverse mapping"]
    CreateEdges --> CallGraph["callgraph_t"]
    ReverseMap --> CallGraph
    CallGraph --> Visualization["Graph Visualization"]
```

The `graph_builder_t` class provides these key methods:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `add_node(citem_t* i)` | Add ctree item as graph node | Ctree item pointer |
| `process(citem_t* i)` | Process item and create edges | Ctree item pointer |
| `visit_insn(cinsn_t* i)` | Visit instruction nodes | Instruction pointer |
| `visit_expr(cexpr_t* e)` | Visit expression nodes | Expression pointer |

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:84-136]()

## Action and Menu System

The plugin integrates with IDA's action system through a unified handler architecture that manages menu items, keyboard shortcuts, and context-sensitive commands.

### Action Registration Architecture

```mermaid
graph TB
    subgraph "Action Descriptors"
        ActionDescs["k_action_descs[]"]
        DisplayGraph["display_ctree_graph"]
        ObjectExplorer["object_explorer"]
        ReconstructType["reconstruct_type"]
        ExtractTypes["extract_types_to_file"]
        MicrocodeView["microcode_view"]
    end
    
    subgraph "Handler System"
        MenuHandler["menu_action_handler"]
        HandlerFunc["handler_t function"]
        ActivateMethod["activate()"]
        UpdateMethod["update()"]
    end
    
    subgraph "Integration Points"
        PopupMenus["Popup Menus"]
        Hotkeys["Keyboard Shortcuts"]
        ContextMenus["Context Menus"]
    end
    
    ActionDescs --> MenuHandler
    MenuHandler --> HandlerFunc
    HandlerFunc --> ActivateMethod
    HandlerFunc --> UpdateMethod
    ActivateMethod --> PopupMenus
    UpdateMethod --> Hotkeys
    PopupMenus --> ContextMenus
```

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:705-716](), [src/HexRaysCodeXplorer/CodeXplorer.cpp:663-692]()

### Core Action Handlers

The plugin defines several specialized action handlers:

| Handler | Function | Hotkey | Purpose |
|---------|----------|--------|---------|
| `k_display_ctree_graph_handler` | `display_ctree_graph` | `Ctrl-Alt-T` | Show ctree graph visualization |
| `k_object_explorer_handler` | `display_vtbl_objects` | `O` | Launch Object Explorer |
| `k_reconstruct_type_handler` | `reconstruct_type_cb` | `R` | Trigger type reconstruction |
| `k_show_microcode_explorer_view` | `display_micvrocode_explorer` | `Ctrl-Shift-M` | Show microcode analysis |

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:694-703]()

## Plugin Lifecycle Management

The plugin follows IDA's standard plugin architecture with initialization, event handling, and cleanup phases managed through the `codexplorer_ctx_t` context class.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "init()"
    participant HexRays as "Hexrays SDK"
    participant Actions as "Action System"
    participant UI as "UI Integration"
    
    IDA->>Plugin: Load Plugin
    Plugin->>HexRays: init_hexrays_plugin()
    Plugin->>Plugin: parse_plugin_options()
    Plugin->>Actions: register_action() for each
    Plugin->>HexRays: install_hexrays_callback()
    Plugin->>UI: Setup UI integration
    Plugin->>IDA: Return codexplorer_ctx_t
```

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:761-818]()

### Event Callback System

The plugin handles hexrays events through a centralized callback dispatcher:

```mermaid
graph TD
    HexRaysEvent["hexrays_event_t"] --> CallbackRouter["callback()"]
    CallbackRouter --> PopulatingPopup["hxe_populating_popup"]
    CallbackRouter --> DoubleClick["hxe_double_click"]
    
    PopulatingPopup --> AttachActions["attach_action_to_popup()"]
    DoubleClick --> DecompileFunc["decompile_func()"]
    
    AttachActions --> ContextMenu["Context Menu Items"]
    DecompileFunc --> FunctionNavigation["Function Navigation"]
```

**Sources:** [src/HexRaysCodeXplorer/CodeXplorer.cpp:598-632]()

---

# Page: Utilities and Platform Support

# Utilities and Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer/Common.h](src/HexRaysCodeXplorer/Common.h)
- [src/HexRaysCodeXplorer/CtreeGraphBuilder.cpp](src/HexRaysCodeXplorer/CtreeGraphBuilder.cpp)
- [src/HexRaysCodeXplorer/CtreeGraphBuilder.h](src/HexRaysCodeXplorer/CtreeGraphBuilder.h)
- [src/HexRaysCodeXplorer/Debug.cpp](src/HexRaysCodeXplorer/Debug.cpp)
- [src/HexRaysCodeXplorer/Linux.h](src/HexRaysCodeXplorer/Linux.h)
- [src/HexRaysCodeXplorer/Utility.cpp](src/HexRaysCodeXplorer/Utility.cpp)

</details>



This document covers the foundational utility systems, platform abstraction layers, and support infrastructure that enable HexRaysCodeXplorer to operate across multiple platforms and integrate seamlessly with the IDA Pro SDK. This includes cross-platform compatibility helpers, common utility functions, debugging infrastructure, and build system support.

For information about the core analysis engines and their functionality, see [Analysis Engines](#3.2). For details about the plugin's integration with IDA Pro's action and UI systems, see [Plugin System and Integration](#3.1).

## Platform Abstraction Layer

The plugin provides a comprehensive platform abstraction layer to ensure consistent operation across Windows, Linux, and macOS platforms. The abstraction is primarily implemented through preprocessor macros and conditional compilation.

### Windows-Specific Support

On Windows platforms, the system provides DLL export/import mechanisms and handles Visual Studio-specific compiler warnings:

```mermaid
flowchart TD
    Windows["Windows Platform"] --> DLLEXPORT["DLLEXPORT Macro"]
    Windows --> WindowsH["windows.h Include"]
    Windows --> TCHAR["TCHAR Support"]
    
    DLLEXPORT --> MakeDLL["__makedll__ Check"]
    MakeDLL --> Export["__declspec(dllexport)"]
    MakeDLL --> Import["__declspec(dllimport)"]
    
    WindowsH --> WinAPI["Windows API Access"]
    TCHAR --> Unicode["Unicode Support"]
    
    Warnings["Warning Suppression"] --> W4996["4996: Deprecated"]
    Warnings --> W4800["4800: Bool Conversion"]
```

**Sources:** [src/HexRaysCodeXplorer/Common.h:30-38](), [src/HexRaysCodeXplorer/Common.h:43-47]()

### Unix Platform Support

For Linux and macOS platforms, the system provides Windows API compatibility through type definitions and macro mappings:

| Windows Type | Unix Equivalent | Purpose |
|--------------|-----------------|---------|
| `UINT` | `uint32_t` | 32-bit unsigned integer |
| `DWORD` | `uint32_t` | Double word |
| `BOOL` | `bool` | Boolean type |
| `LPCSTR` | `const char*` | Constant string pointer |
| `TCHAR` | `uint8_t` | Generic character type |

The Unix compatibility layer also provides function mapping for common Windows API calls:

```mermaid
graph LR
    WindowsAPI["Windows API Calls"] --> Macros["Compatibility Macros"]
    
    Macros --> ZeroMemory["ZeroMemory → memset"]
    Macros --> sprintf_s["sprintf_s → snprintf"]  
    Macros --> _snprintf["_snprintf → snprintf"]
    
    Annotations["Visual Studio Annotations"] --> Ignore["Safely Ignored"]
    Annotations --> IN["IN"]
    Annotations --> OUT["OUT"]
    Annotations --> __bcount["__bcount"]
```

**Sources:** [src/HexRaysCodeXplorer/Linux.h:31-61]()

### Compiler-Specific Handling

The platform layer includes sophisticated compiler detection and warning suppression for different toolchains:

```mermaid
flowchart TD
    Compiler["Compiler Detection"] --> GCC["GCC/Clang"]
    Compiler --> MSVC["Microsoft Visual C++"]
    
    GCC --> GCCWarnings["GCC Warning Suppression"]
    GCCWarnings --> Deprecated["-Wdeprecated-declarations"]
    
    MSVC --> MSVCWarnings["MSVC Warning Suppression"]  
    MSVCWarnings --> W4309["4309: Constant Truncation"]
    MSVCWarnings --> W4244["4244: Conversion Loss"]
    MSVCWarnings --> W4267["4267: Size Conversion"]
    
    Clang["Clang-Specific"] --> ClangWarnings["Clang Warning Suppression"]
    ClangWarnings --> SignCompare["-Wsign-compare"]
    ClangWarnings --> Varargs["-Wvarargs"] 
    ClangWarnings --> LogicalOp["-Wlogical-op-parentheses"]
    ClangWarnings --> UnusedField["-Wunused-private-field"]
```

**Sources:** [src/HexRaysCodeXplorer/Common.h:63-69](), [src/HexRaysCodeXplorer/Common.h:45-47]()

## SDK Integration and Compatibility

The plugin provides extensive integration with the IDA Pro SDK through carefully managed includes and compatibility shims for different SDK versions.

### SDK Version Handling

The system adapts to different IDA SDK versions through conditional compilation:

```mermaid
graph TD
    SDKVersion["IDA SDK Version Check"] --> SDK800["SDK >= 8.0"]
    SDKVersion --> LegacySDK["SDK < 8.0"]
    
    SDK800 --> EAH["EAH.ea_size"]
    LegacySDK --> EASize["sizeof(ea_t)"]
    
    EAH --> EA_SIZE_Modern["EA_SIZE Macro"]
    EASize --> EA_SIZE_Legacy["EA_SIZE Macro"]
```

The `EA_SIZE` macro provides a unified interface across SDK versions, abstracting away the differences in how effective address sizes are determined.

**Sources:** [src/HexRaysCodeXplorer/Common.h:100-104]()

### Template-Based API Compatibility

A sophisticated template system handles API changes between SDK versions, particularly for the `print1` method signatures:

```mermaid
flowchart TD
    print1wrapper["print1wrapper Template"] --> SFINAE["SFINAE Detection"]
    
    SFINAE --> Modern["Modern API (qstring*)"]
    SFINAE --> Legacy["Legacy API (char*, size_t)"]
    
    Modern --> print1_accepts_qstring["print1_accepts_qstring<T>::value"]
    Legacy --> CharBuffer["Character Buffer Handling"]
    
    print1_accepts_qstring --> TrueType["std::true_type"]
    CharBuffer --> FalseType["std::false_type"]
    
    TrueType --> DirectCall["e->print1(qbuf, func)"]
    FalseType --> BufferConversion["Buffer → qstring Conversion"]
```

**Sources:** [src/HexRaysCodeXplorer/Common.h:106-135]()

## Common Utility Functions

The utility system provides essential helper functions for string manipulation, data processing, and IDA database operations.

### Compiler Detection

The `compilerIs` function provides runtime compiler detection:

```mermaid
graph LR
    compilerIs["compilerIs(name)"] --> default_compiler["default_compiler()"]
    default_compiler --> get_compiler_abbr["get_compiler_abbr()"]
    get_compiler_abbr --> Compare["String Comparison"]
    Compare --> Result["Boolean Result"]
```

**Sources:** [src/HexRaysCodeXplorer/Utility.cpp:35-44]()

### String Processing

The utility system includes robust string manipulation functions:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `split_qstring` | Tokenize strings | `qstring`, delimiter | `qvector<qstring>` |
| `show_string_in_custom_view` | Display text in IDA | Title, content | Custom viewer |

The `split_qstring` function handles edge cases like empty tokens and boundary conditions:

```mermaid
flowchart TD
    Input["Input String & Delimiter"] --> FindNext["Find Next Delimiter"]
    FindNext --> Found["Delimiter Found?"]
    
    Found -->|Yes| CheckEmpty["Empty Token?"]
    Found -->|No| AddFinal["Add Final Token"]
    
    CheckEmpty -->|No| AddToken["Add Token"]
    CheckEmpty -->|Yes| Skip["Skip Empty"]
    
    AddToken --> UpdatePos["Update Position"]
    Skip --> UpdatePos
    UpdatePos --> FindNext
    
    AddFinal --> Complete["Return Result"]
```

**Sources:** [src/HexRaysCodeXplorer/Utility.cpp:62-80]()

### IDA Database Manipulation

Core functions for manipulating the IDA database:

```mermaid
graph TD
    DatabaseOps["Database Operations"] --> setUnknown["setUnknown(ea, size)"]
    DatabaseOps --> MakeName["MakeName(ea, name, prefix, postfix)"]
    DatabaseOps --> MakeArray["MakeArray(ea, nitems)"]
    
    setUnknown --> del_items["del_items() Loop"]
    
    MakeName --> NameProcessing["Name Processing"]
    NameProcessing --> Replace["Character Replacement"]
    Replace --> set_name["set_name()"]
    
    MakeArray --> TypeDetection["Type Detection"]
    TypeDetection --> create_data["create_data()"]
```

The `MakeName` function performs character sanitization for IDA-compatible names:

| Original Character | Replacement | Reason |
|-------------------|-------------|---------|
| ` ` (space) | `_` | IDA name restrictions |
| `*` | `_` | Pointer indicator cleanup |
| `,` | `_` | Parameter separator cleanup |
| `<` | `_lt` | Template bracket cleanup |
| `>` | `_ge` | Template bracket cleanup |

**Sources:** [src/HexRaysCodeXplorer/Utility.cpp:289-345]()

## Debug and Logging System

The plugin includes a comprehensive debugging and logging infrastructure that supports different output channels and logging levels.

### Debug Architecture

```mermaid
flowchart TD
    logmsg["logmsg(level, fmt, ...)"] --> LevelCheck["Level Check"]
    
    LevelCheck --> CurrentLevel["CURRENT_DEBUG_LEVEL"]
    LevelCheck -->|Pass| OutputSwitch["Output Switch"]
    LevelCheck -->|Fail| Discard["Discard Message"]
    
    OutputSwitch --> OUTPUT["OUTPUT Level"]
    OutputSwitch --> ERROR["ERROR Level"]  
    OutputSwitch --> Default["Default (IDA)"]
    
    OUTPUT --> OutputFile["codexplorer_output.txt"]
    ERROR --> ErrorFile["codexplorer_error.txt"]
    Default --> vmsg["vmsg() - IDA Console"]
    
    OutputFile --> print_to_output_file["print_to_output_file()"]
    ErrorFile --> print_to_error_file["print_to_error_file()"]
```

### File-Based Logging

The logging system creates dedicated files for different message types:

| Log Level | File | Purpose |
|-----------|------|---------|
| `OUTPUT` | `codexplorer_output.txt` | General output messages |
| `ERROR` | `codexplorer_error.txt` | Error messages and diagnostics |
| Default | IDA Console | Standard debug messages |

Both file logging functions follow a consistent pattern:
1. Attempt to open existing file in append mode
2. Create new file if opening fails
3. Write message content
4. Close file handle
5. Handle fatal errors by logging to IDA console

**Sources:** [src/HexRaysCodeXplorer/Debug.cpp:29-86]()

## Cryptographic Utilities  

The utility system includes a complete SHA1 implementation for generating cryptographic hashes of data structures and analysis results.

### SHA1 Implementation Architecture

```mermaid
flowchart TD
    SHA1Context["SHA1Context Structure"] --> SHA1Reset["SHA1Reset()"]
    SHA1Reset --> SHA1Input["SHA1Input()"]
    SHA1Input --> SHA1ProcessMessageBlock["SHA1ProcessMessageBlock()"]
    SHA1ProcessMessageBlock --> SHA1PadMessage["SHA1PadMessage()"]
    SHA1PadMessage --> SHA1Result["SHA1Result()"]
    
    SHA1Result --> MessageDigest["Message Digest Array"]
    MessageDigest --> SHA1MessageDigestToString["SHA1MessageDigestToString()"]
    SHA1MessageDigestToString --> HexString["Hex String Output"]
```

The SHA1 context structure maintains state across multiple input blocks:

| Field | Purpose |
|-------|---------|
| `Length_Low`/`Length_High` | 64-bit message length |
| `Message_Block_Index` | Current position in message block |
| `Intermediate_Hash[5]` | SHA1 hash state (160 bits) |
| `Computed` | Computation completion flag |
| `Corrupted` | Error state flag |

**Sources:** [src/HexRaysCodeXplorer/Utility.cpp:83-287]()

## Build System Integration

While the detailed build system documentation is covered in [Build System](#4.1), the utilities provide essential support for cross-platform compilation.

### Platform Detection Macros

The utility headers define the primary platform detection macros used throughout the build system:

```mermaid
graph TD
    PlatformMacros["Platform Detection"] --> __LINUX__["__LINUX__"]
    PlatformMacros --> __MAC__["__MAC__"]
    PlatformMacros --> __NT__["__NT__"]
    
    __LINUX__ --> LinuxSpecific["Linux-specific Code"]
    __MAC__ --> MacSpecific["macOS-specific Code"]  
    __NT__ --> WindowsSpecific["Windows-specific Code"]
    
    LinuxSpecific --> LinuxH["Linux.h Include"]
    MacSpecific --> LinuxH
    WindowsSpecific --> WindowsH["windows.h Include"]
```

These macros enable conditional compilation across the entire codebase, ensuring platform-appropriate code paths are selected at build time.

**Sources:** [src/HexRaysCodeXplorer/Common.h:30-54]()

---

# Page: Extending the Plugin

# Extending the Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexRaysCodeXplorer/Common.h](src/HexRaysCodeXplorer/Common.h)
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp](src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp)
- [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp](src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp)
- [src/HexRaysCodeXplorer/MSVCObjectFormatParser.h](src/HexRaysCodeXplorer/MSVCObjectFormatParser.h)
- [src/HexRaysCodeXplorer/Utility.h](src/HexRaysCodeXplorer/Utility.h)

</details>



This document provides guidance for developers who want to extend HexRaysCodeXplorer with new functionality, including support for additional object formats, analysis engines, UI components, and platform-specific features. This page focuses on the extensibility architecture and implementation patterns.

For information about the core components and APIs, see [Core Components and APIs](#4.2). For build system configuration, see [Build System](#4.1).

## Extension Points Overview

HexRaysCodeXplorer provides several well-defined extension points that allow developers to add new functionality without modifying the core plugin architecture.

```mermaid
graph TB
    subgraph "Core Plugin System"
        CorePlugin["CodeXplorer.cpp<br/>Main Controller"]
        ActionSystem["IDA Action System<br/>Integration"]
        UISystem["IDA UI System<br/>Integration"]
    end
    
    subgraph "Extension Points"
        FormatParsers["IObjectFormatParser<br/>Interface"]
        AnalysisEngines["Analysis Engine<br/>Extensions"]
        UIComponents["Custom UI<br/>Components"]
        TypeSystem["Type System<br/>Extensions"]
        PlatformSupport["Platform<br/>Support"]
    end
    
    subgraph "Concrete Extensions"
        GCCParser["GCCObjectFormatParser"]
        MSVCParser["MSVCObjectFormatParser"] 
        CustomViewers["Custom Viewers<br/>string_view_form_info_t"]
        ReconstructableTypes["ReconstructableType<br/>System"]
        BuildConfigs["CMake Platform<br/>Configurations"]
    end
    
    CorePlugin --> FormatParsers
    CorePlugin --> AnalysisEngines
    CorePlugin --> UIComponents
    CorePlugin --> TypeSystem
    CorePlugin --> PlatformSupport
    
    FormatParsers --> GCCParser
    FormatParsers --> MSVCParser
    UIComponents --> CustomViewers
    TypeSystem --> ReconstructableTypes
    PlatformSupport --> BuildConfigs
```

Sources: [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:1-466](), [src/HexRaysCodeXplorer/MSVCObjectFormatParser.h:25-166](), [src/HexRaysCodeXplorer/Common.h:25-154](), [src/HexRaysCodeXplorer/Utility.h:25-149]()

## Adding Object Format Parsers

The most common extension is adding support for new object formats or compilers. The plugin uses the `IObjectFormatParser` interface to abstract different RTTI and vtable formats.

### Parser Interface Implementation

New object format parsers must implement the `IObjectFormatParser` interface with two key methods:

| Method | Purpose | Implementation Requirements |
|--------|---------|---------------------------|
| `get_rtti_info()` | Parse and collect RTTI structures | Populate global `rtti_vftables` map with discovered vtables |
| `clear_info()` | Clean up parser state | Free working data and clear internal caches |

```mermaid
graph LR
    subgraph "Parser Interface"
        IParser["IObjectFormatParser"]
    end
    
    subgraph "Existing Implementations"
        GCC["GCCObjectFormatParser<br/>get_rtti_info()<br/>clear_info()"]
        MSVC["MSVCObjectFormatParser<br/>get_rtti_info()<br/>clear_info()"]
    end
    
    subgraph "Extension Pattern"
        NewParser["YourObjectFormatParser<br/>get_rtti_info()<br/>clear_info()"]
        SegmentScanner["scanSeg4Vftables()"]
        TypeBuilder["buildReconstructableTypes()"]
        DataStructures["Parser-specific<br/>Data Structures"]
    end
    
    IParser --> GCC
    IParser --> MSVC
    IParser --> NewParser
    
    NewParser --> SegmentScanner
    NewParser --> TypeBuilder  
    NewParser --> DataStructures
```

### GCC Parser Implementation Pattern

The GCC parser demonstrates the typical implementation pattern:

**Initialization and Discovery** - The parser first locates RTTI vtables by scanning exports and symbol names:
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:152-202]() - `collect_info_vtbls()` locates key RTTI vtables
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:102-150]() - `find_vtbls_by_names()` searches symbol tables

**Segment Scanning** - The parser scans data segments for vtable and type_info structures:
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:228-281]() - `scanSeg4Vftables()` processes data segments
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:49-52]() - Global data structures for caching discovered types

**Type Reconstruction** - The parser builds reconstructable types from discovered RTTI:
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:292-436]() - `buildReconstructableTypesRecursive()` creates type hierarchies
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:447-465]() - `buildReconstructableTypes()` coordinates the process

### MSVC Parser Implementation Pattern

The MSVC parser shows an alternative approach for different RTTI formats:

**COL Discovery** - Complete Object Locator scanning:
- [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:773-805]() - `scanSeg4Cols()` finds COL structures
- [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:808-860]() - `findCols()` coordinates COL discovery

**Vtable Processing** - Links COLs to vtables:
- [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:863-904]() - `scanSeg4Vftables()` matches COLs to vtables
- [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:493-648]() - `RTTI::processVftable()` extracts vtable information

Sources: [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:60-466](), [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:47-992](), [src/HexRaysCodeXplorer/MSVCObjectFormatParser.h:157-166]()

## Extending Analysis Engines

Analysis engines can be extended to support new types of code analysis beyond the existing type reconstruction, microcode extraction, and C-tree analysis.

### Analysis Engine Integration Points

```mermaid
graph TD
    subgraph "Core Analysis Framework"
        AnalysisController["Analysis Controller<br/>Coordinates engines"]
        SegmentIterator["Segment Iterator<br/>Process binary sections"]
        ResultAggregator["Result Aggregator<br/>Collect findings"]
    end
    
    subgraph "Existing Engines"
        TypeReconstructor["TypeReconstructor<br/>RTTI analysis"]
        ObjectExplorer["ObjectExplorer<br/>VTBL analysis"]
        MicrocodeExtractor["MicrocodeExtractor<br/>Microcode analysis"]
        CtreeExtractor["CtreeExtractor<br/>C-tree analysis"]
    end
    
    subgraph "Extension Pattern"
        NewEngine["YourAnalysisEngine"]
        EngineInit["Engine initialization"]
        DataProcessor["Data processing logic"]
        ResultFormatter["Result formatting"]
        UIIntegration["UI integration"]
    end
    
    AnalysisController --> TypeReconstructor
    AnalysisController --> ObjectExplorer
    AnalysisController --> MicrocodeExtractor
    AnalysisController --> CtreeExtractor
    AnalysisController --> NewEngine
    
    NewEngine --> EngineInit
    NewEngine --> DataProcessor
    NewEngine --> ResultFormatter
    NewEngine --> UIIntegration
```

### Data Processing Patterns

Analysis engines typically follow these patterns for processing binary data:

**Segment-based Processing** - Iterate through relevant segments:
```cpp
// Pattern from GCC parser
int segCount = get_segm_qty();
for (int i = 0; i < segCount; i++) {
    if (segment_t *seg = getnseg(i)) {
        if (seg->type == SEG_DATA) {
            processSegment(seg);
        }
    }
}
```

**Address-aligned Scanning** - Process data at appropriate alignments:
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:233-236]() - Address alignment for vtable scanning
- [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:780-781]() - DWORD-aligned COL scanning

**Validation and Verification** - Verify discovered structures:
- [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:271-289]() - COL validation in `isValid()`
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:255-271]() - Type info validation

Sources: [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:213-226](), [src/HexRaysCodeXplorer/MSVCObjectFormatParser.cpp:773-858]()

## Custom UI Components  

The plugin provides infrastructure for adding custom UI components that integrate with IDA Pro's interface system.

### Custom Viewer Framework

The plugin includes a framework for creating custom viewers using the `string_view_form_info_t` structure:

```mermaid
graph LR
    subgraph "UI Infrastructure"
        StringViewForm["string_view_form_info_t<br/>widget, cv, codeview<br/>sv (string vector)"]
        CustomViewAPI["show_string_in_custom_view()"]
        IDAUIIntegration["IDA UI Integration<br/>TWidget management"]
    end
    
    subgraph "Extension Points"
        CustomViewers["Custom Viewers"]
        ActionHandlers["Action Handlers"] 
        ContextMenus["Context Menus"]
        GraphWindows["Graph Windows"]
    end
    
    subgraph "Implementation Components"
        ViewerInit["Viewer initialization"]
        DataFormatting["Data formatting"]
        EventHandling["Event handling"]
        WindowManagement["Window management"]
    end
    
    StringViewForm --> CustomViewAPI
    CustomViewAPI --> IDAUIIntegration
    
    CustomViewers --> ViewerInit
    ActionHandlers --> EventHandling
    ContextMenus --> EventHandling
    GraphWindows --> WindowManagement
    
    ViewerInit --> DataFormatting
    EventHandling --> WindowManagement
```

### Custom Viewer Structure

The framework defines a standard structure for custom forms:
- [src/HexRaysCodeXplorer/Utility.h:35-42]() - `string_view_form_info_t` definition with widget management
- [src/HexRaysCodeXplorer/Utility.h:44]() - `show_string_in_custom_view()` function declaration

### UI Integration Patterns

Custom UI components should follow these integration patterns:

**Widget Management** - Proper TWidget lifecycle management for IDA Pro integration
**String Vector Display** - Use `strvec_t` for displaying formatted text content  
**Code View Integration** - Link custom viewers to code view synchronization
**Form Lifecycle** - Handle form initialization, display, and cleanup properly

Sources: [src/HexRaysCodeXplorer/Utility.h:35-44]()

## Type System Extensions

The type system can be extended to support new kinds of reconstructable types and member type representations.

### Type System Architecture

```mermaid
graph TB
    subgraph "Core Type System"
        ReconstructableType["ReconstructableType<br/>Base type class"]
        MemberTypes["Member Type<br/>Abstractions"]
        TypeSync["Type Synchronization<br/>with IDA"]
    end
    
    subgraph "Member Type Implementations"
        IDATypeGate["MemberTypeIDATypeInfoGate<br/>IDA type integration"]
        PointerType["MemberTypePointer<br/>Pointer members"]
        ReTypeMembers["ReconstructedMemberReType<br/>Recursive types"]
    end
    
    subgraph "Specialized Types"
        VtableType["ReconstructableTypeVtable<br/>Virtual table types"]
        GlobalTypes["Global Type Maps<br/>g_ReconstractedTypes"]
        TypeHierarchy["Type Hierarchy<br/>Parent-child relationships"]
    end
    
    subgraph "Extension Points"
        CustomMemberTypes["Custom Member Types"]
        SpecializedReconstructors["Specialized<br/>Reconstructors"]
        TypeValidation["Type Validation<br/>Extensions"]
    end
    
    ReconstructableType --> MemberTypes
    ReconstructableType --> TypeSync
    
    MemberTypes --> IDATypeGate
    MemberTypes --> PointerType  
    MemberTypes --> ReTypeMembers
    MemberTypes --> CustomMemberTypes
    
    ReconstructableType --> VtableType
    ReconstructableType --> SpecializedReconstructors
    
    GlobalTypes --> TypeHierarchy
    TypeSync --> TypeValidation
```

### Type Construction Patterns

The GCC parser demonstrates sophisticated type construction:

**Hierarchical Type Building** - Build types respecting inheritance relationships:
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:292-436]() - `buildReconstructableTypesRecursive()` handles inheritance
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:296-302]() - Parent type processing first

**Member Addition Patterns** - Add different kinds of members to types:
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:362-392]() - Vtable method member addition
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:395-399]() - Vtable pointer member addition
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:429-434]() - Parent class member addition

**Type Synchronization** - Keep types synchronized with IDA's type system:
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:311]() - `SyncTypeInfo()` calls
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:461]() - Final synchronization pass

Sources: [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:292-465]()

## Platform Extensions

Platform support can be extended by adding new build configurations and platform-specific code paths.

### Platform Abstraction Patterns

The codebase uses several patterns for platform abstraction:

**Conditional Compilation** - Platform-specific includes and definitions:
- [src/HexRaysCodeXplorer/Common.h:30-38]() - Platform-specific DLL export definitions
- [src/HexRaysCodeXplorer/Common.h:43-54]() - Platform-specific includes and pragmas
- [src/HexRaysCodeXplorer/Common.h:49-54]() - Windows vs Linux/Mac header selection

**Architecture-specific Code** - Handle different processor architectures:
- [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:372-373]() - ARM-specific address masking
- [src/HexRaysCodeXplorer/Common.h:100-104]() - SDK version compatibility handling

### Platform Extension Points

```mermaid
graph TD
    subgraph "Platform Abstraction Layer"
        CommonHeader["Common.h<br/>Platform definitions"]
        CompilerFlags["Compiler-specific<br/>flags and pragmas"]
        SDKIntegration["IDA SDK<br/>compatibility layer"]
    end
    
    subgraph "Existing Platform Support"
        Windows["Windows<br/>MSVC/MinGW"]
        Linux["Linux<br/>GCC/Clang"]
        MacOS["macOS<br/>Clang/Xcode"]
    end
    
    subgraph "Extension Points"
        NewPlatform["New Platform"]
        PlatformHeaders["Platform-specific<br/>headers"]
        BuildConfig["Build system<br/>configuration"]
        CompilerSupport["Compiler-specific<br/>support"]
    end
    
    subgraph "Implementation Requirements"
        HeaderIncludes["Header includes<br/>and definitions"]
        CompilerPragmas["Compiler pragmas<br/>and warnings"]
        LibraryLinking["Library linking<br/>requirements"]
        TestingSetup["Testing and<br/>validation setup"]
    end
    
    CommonHeader --> Windows
    CommonHeader --> Linux
    CommonHeader --> MacOS
    CommonHeader --> NewPlatform
    
    NewPlatform --> PlatformHeaders
    NewPlatform --> BuildConfig
    NewPlatform --> CompilerSupport
    
    PlatformHeaders --> HeaderIncludes
    BuildConfig --> LibraryLinking
    CompilerSupport --> CompilerPragmas
    CompilerSupport --> TestingSetup
```

### Build System Integration

New platforms require integration with the CMake-based build system:

**CMake Configuration** - Add platform-specific build targets and configurations
**Compiler Detection** - Add support for platform-specific compilers and toolchains  
**Library Dependencies** - Handle platform-specific IDA SDK and system library dependencies
**Testing Framework** - Ensure new platforms are covered by automated testing

Sources: [src/HexRaysCodeXplorer/Common.h:30-104](), [src/HexRaysCodeXplorer/GCCObjectFormatParser.cpp:372-374]()

## Build System Integration

Extensions must be properly integrated into the build system to ensure they compile and link correctly across all supported platforms.

### Extension Build Requirements

| Component | Requirements | Configuration Files |
|-----------|-------------|-------------------|
| Object Format Parsers | Source files, headers, dependencies | CMakeLists.txt updates |
| Analysis Engines | Integration with core plugin | Link specifications |
| UI Components | IDA SDK GUI dependencies | Platform-specific flags |
| Platform Support | Toolchain configurations | Cross-platform testing |

### Integration Checklist

When adding new extensions, ensure:

1. **Source Organization** - Place new files in appropriate subdirectories
2. **Header Dependencies** - Update include paths and dependency declarations  
3. **Platform Compatibility** - Test on all supported platforms (Windows, Linux, macOS)
4. **SDK Compatibility** - Verify compatibility with different IDA SDK versions
5. **Build Configuration** - Update CMake files and platform-specific build scripts

The build system automatically handles most integration through the existing CMake configuration, but extensions may require additional build target definitions or dependency specifications.

Sources: [src/HexRaysCodeXplorer/Common.h:100-104]()
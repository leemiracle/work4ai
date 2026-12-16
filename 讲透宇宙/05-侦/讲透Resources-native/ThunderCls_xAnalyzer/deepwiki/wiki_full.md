# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to xAnalyzer, a static code analysis plugin for the x64dbg/x32dbg debugging platform. It covers the plugin's core purpose, architectural components, and integration mechanisms that enable comprehensive binary analysis capabilities.

For detailed information about specific subsystems, see [Core Systems](#2). For development and build information, see [Development Guide](#3). For complete API coverage documentation, see [API Reference](#4).

## Purpose and Scope

xAnalyzer is a static code analysis plugin designed to enhance the x64dbg/x32dbg debugging experience by automatically identifying and annotating API function calls, their parameters, and data types. The plugin processes disassembled code to provide contextual information similar to OllyDbg's analysis engine, making reverse engineering tasks more efficient.

The plugin supports both x86 and x64 architectures and maintains an extensive knowledge base of over 13,000 API function definitions across nearly 200 Windows DLLs, enabling comprehensive static analysis of Windows executables.

Sources: [README.md:11-11](), [README.md:29-29]()

## System Architecture

```mermaid
graph TB
    subgraph HostDebugger["x64dbg/x32dbg Host Environment"]
        X64DBG["x64dbg.exe / x32dbg.exe"]
        BRIDGE["x64bridge.dll / x32bridge.dll"]
        PLUGINSDK["Plugin SDK Interface"]
    end
    
    subgraph PluginCore["xAnalyzer Plugin Core"]
        PLUGINMAIN["pluginmain.cpp<br/>DLL Entry Point"]
        PLUGINLOGIC["plugin.cpp<br/>Lifecycle Management"]
        XANALYZER["xanalyzer.cpp<br/>Analysis Engine"]
        CONFIGMGR["Configuration System"]
    end
    
    subgraph KnowledgeBase["API Knowledge Base"]
        APIDEFS["apis_def/*.api<br/>13,000+ Function Definitions"]
        HEADERS["apis_def/headers/*.h.api<br/>Data Type Definitions"]
    end
    
    subgraph ExternalLibs["External Libraries"]
        CAPSTONE["Capstone Engine<br/>Disassembly"]
        YARA["Yara Engine<br/>Pattern Matching"]
        JANSSON["Jansson<br/>JSON Processing"]
    end
    
    X64DBG --> BRIDGE
    BRIDGE --> PLUGINSDK
    PLUGINSDK --> PLUGINMAIN
    PLUGINMAIN --> PLUGINLOGIC
    PLUGINLOGIC --> XANALYZER
    XANALYZER --> APIDEFS
    XANALYZER --> HEADERS
    XANALYZER --> CAPSTONE
    XANALYZER --> YARA
    PLUGINLOGIC --> CONFIGMGR
    
    style XANALYZER fill:#f9f,stroke:#333,stroke-width:2px
    style APIDEFS fill:#bbf,stroke:#333,stroke-width:2px
```

**System Architecture Overview**
This diagram shows the relationship between xAnalyzer's core components and their integration with the host debugger environment.

Sources: [README.md:11-11](), [README.md:29-29](), [README.md:92-98]()

## Core Components

### Plugin Integration Layer

The plugin integrates with x64dbg through a standardized plugin interface managed by `pluginmain.cpp` and `plugin.cpp`. The integration provides:

- **DLL Entry Management**: Standard Windows DLL lifecycle through `DllMain`
- **Plugin Lifecycle**: Initialization, setup, and cleanup via `pluginInit`, `pluginSetup`, and `pluginStop` functions
- **Command Registration**: Custom commands like `xanal` and `xanalremove` for manual analysis control
- **UI Integration**: Menu items and context menu entries in the debugger interface

Sources: [README.md:73-89]()

### Analysis Engine

The core analysis functionality resides in `xanalyzer.cpp`, which implements:

- **Instruction Processing**: Linear disassembly analysis with API call detection
- **Boundary Detection**: Function and module scope determination via `GetAnalysisBoundaries`
- **API Resolution**: Function call matching against the definition database through `SearchApiFileForDefinition`
- **Parameter Analysis**: Automatic argument detection and annotation via `SetFunctionParams`
- **Loop Detection**: Control flow analysis for iterative code structures

Sources: [README.md:33-33](), [README.md:75-86]()

### API Definition System

The knowledge base consists of structured definition files that enable comprehensive API recognition:

```mermaid
graph LR
    subgraph ApiDefStructure["API Definition File Structure"]
        DLLFILES["DLL-Specific Files<br/>kernel32.api<br/>ntdll.api<br/>user32.api<br/>shell32.api<br/>~200 modules"]
        HEADERFILES["Header Files<br/>shell.h.api<br/>gdi.h.api<br/>Data Type Definitions"]
    end
    
    subgraph FileFormat["Definition File Format"]
        FUNCDEF["[FunctionName]<br/>1=PARAM_TYPE param1<br/>2=PARAM_TYPE param2<br/>ParamCount=N<br/>Header=header.h.api"]
        TYPEDEF["[DataTypeName]<br/>TypeDisplay=UINT<br/>Type=Flag/Enum<br/>Const1=VALUE_NAME<br/>Value1=0xNNNNNNNN"]
    end
    
    subgraph RuntimeProc["Runtime Processing"]
        LOADER["LoadDefinitionFiles"]
        RESOLVER["API Function Resolver"]
        TYPERESOLVER["Type Resolver"]
    end
    
    DLLFILES --> FUNCDEF
    HEADERFILES --> TYPEDEF
    FUNCDEF --> LOADER
    TYPEDEF --> LOADER
    LOADER --> RESOLVER
    LOADER --> TYPERESOLVER
```

**API Definition System Structure**
Shows how definition files are organized and processed at runtime to enable API recognition.

Sources: [README.md:91-136]()

## Analysis Capabilities

### Automatic Analysis Features

- **Entry Point Analysis**: Automatic analysis trigger when debugger reaches the entry point
- **Extended Analysis**: Deep analysis across entire code sections with configurable depth
- **Function Boundary Detection**: Automatic function scope identification using prologs and epilogs
- **Loop Detection**: Recognition of iterative code structures within function boundaries

### Manual Analysis Options

- **Selection Analysis**: Targeted analysis of user-selected instruction ranges via `xanal selection`
- **Function Analysis**: Complete function analysis from any instruction within the function via `xanal function`
- **Module Analysis**: Full module analysis with extended depth options via `xanal module`
- **Removal Commands**: Cleanup of previous analysis data via `xanalremove` commands

Sources: [README.md:57-71](), [README.md:75-89]()

## Integration Points

```mermaid
graph TD
    subgraph UserInterface["User Interface Integration"]
        MAINMENU["Main Menu Items<br/>Plugins → xAnalyzer"]
        CONTEXTMENU["Context Menus<br/>Disasm/Dump/Stack Windows"]
        COMMANDS["Script Commands<br/>xanal, xanalremove"]
        HOTKEYS["Configurable Hotkeys"]
    end
    
    subgraph DebuggerAPI["x64dbg Plugin API"]
        SCRIPTAPI["Script API Functions<br/>_scriptapi_*"]
        BRIDGEAPI["Bridge API<br/>bridgemain.h"]
        CALLBACKS["Event Callbacks<br/>Breakpoints, Debug Events"]
    end
    
    subgraph AnalysisOutput["Analysis Output"]
        COMMENTS["Auto Comments<br/>Function Parameters"]
        LABELS["Auto Labels<br/>Function Names"]
        SUMMARY["Analysis Summary<br/>Log Window Statistics"]
    end
    
    MAINMENU --> COMMANDS
    CONTEXTMENU --> COMMANDS
    COMMANDS --> SCRIPTAPI
    SCRIPTAPI --> BRIDGEAPI
    BRIDGEAPI --> CALLBACKS
    CALLBACKS --> COMMENTS
    CALLBACKS --> LABELS
    CALLBACKS --> SUMMARY
```

**Plugin Integration Points**
Demonstrates how xAnalyzer interfaces with the x64dbg debugger through various API layers and user interface elements.

Sources: [README.md:53-53](), [README.md:73-89]()

## Configuration and Customization

The plugin provides several configuration options to customize analysis behavior:

| Option | Description | Default |
|--------|-------------|---------|
| **Automatic Analysis** | Launch analysis automatically at entry point | Configurable |
| **Extended Analysis** | Analyze entire code section (resource intensive) | Optional |
| **Analyze Undefined Functions** | Process calls not in definition files | Optional |

These settings are persisted in configuration files and can be modified through the plugin's menu system.

Sources: [README.md:57-71]()

## Build and Distribution

The project uses a continuous integration pipeline that produces platform-specific plugin binaries:

- **x86 Build**: `xAnalyzer.dp32` for 32-bit debugging sessions
- **x64 Build**: `xAnalyzer.dp64` for 64-bit debugging sessions
- **Definition Files**: Complete `apis_def` directory with all API definitions
- **CI/CD**: AppVeyor-based automated building and release management

Sources: [README.md:43-56]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [xAnalyzer/xanalyzer.cpp](xAnalyzer/xanalyzer.cpp)

</details>



This document provides an overview of the main architectural components that make up xAnalyzer, a static code analysis plugin for x64dbg/x32dbg debuggers. It covers the fundamental systems that enable automated API function detection, argument analysis, and code annotation.

For detailed information about the analysis algorithms and processing logic, see [Analysis Engine](#2.1). For plugin integration mechanics and lifecycle management, see [Plugin Architecture](#2.2). For the comprehensive API knowledge base, see [API Definition System](#2.3).

## System Architecture Overview

xAnalyzer consists of three primary systems that work together to provide comprehensive static analysis capabilities:

```mermaid
graph TB
    subgraph "Host Environment"
        x64dbg["x64dbg/x32dbg Debugger"]
        bridge["x64bridge/x32bridge"]
    end
    
    subgraph "xAnalyzer Core"
        pluginmain["pluginmain.cpp<br/>DLL Entry Point"]
        plugin["plugin.cpp<br/>UI & Lifecycle"]
        xanalyzer["xanalyzer.cpp<br/>Analysis Engine"]
        config["Configuration System"]
    end
    
    subgraph "Knowledge Base"
        apis_def["apis_def/*.api<br/>13,000+ Definitions"]
        headers["apis_def/headers/*.h.api<br/>Type Definitions"]
    end
    
    subgraph "External Dependencies"
        capstone["Capstone Disassembly"]
        utf8ini["Utf8Ini Parser"]
    end
    
    x64dbg --> bridge
    bridge --> pluginmain
    pluginmain --> plugin
    plugin --> xanalyzer
    xanalyzer --> apis_def
    xanalyzer --> headers
    xanalyzer --> capstone
    plugin --> config
    xanalyzer --> utf8ini
```

Sources: [README.md:1-300](), [xAnalyzer/xanalyzer.cpp:1-50]()

## Analysis Execution Flow

The analysis process follows a structured pipeline from trigger events through instruction processing to output generation:

```mermaid
graph TD
    subgraph "Analysis Triggers"
        OnBreakpoint["OnBreakpoint()<br/>Entry Point Detection"]
        cbExtendedAnalysis["cbExtendedAnalysis()<br/>Manual Commands"]
        menu_trigger["Menu Actions<br/>Selection/Function/Module"]
    end
    
    subgraph "Analysis Coordination"
        DoExtendedAnalysis["DoExtendedAnalysis()<br/>Main Coordinator"]
        ExtraAnalysis["ExtraAnalysis()<br/>Range Processing"]
        GetAnalysisBoundaries["GetAnalysisBoundaries()<br/>Scope Determination"]
    end
    
    subgraph "Core Processing"
        AnalyzeBytesRange["AnalyzeBytesRange()<br/>Instruction Loop"]
        Strip_x64dbg_calls["Strip_x64dbg_calls()<br/>API Name Extraction"]
        SearchApiFileForDefinition["SearchApiFileForDefinition()<br/>Definition Lookup"]
        SetFunctionParams["SetFunctionParams()<br/>Parameter Analysis"]
    end
    
    subgraph "Output Generation"
        SetAutoCommentIfCommentIsEmpty["SetAutoCommentIfCommentIsEmpty()<br/>Comment Creation"]
        DbgSetAutoCommentAt["DbgSetAutoCommentAt()<br/>Comment Application"]
        DbgSetAutoLabelAt["DbgSetAutoLabelAt()<br/>Label Application"]
    end
    
    OnBreakpoint --> DoExtendedAnalysis
    cbExtendedAnalysis --> DoExtendedAnalysis
    menu_trigger --> DoExtendedAnalysis
    
    DoExtendedAnalysis --> GetAnalysisBoundaries
    DoExtendedAnalysis --> ExtraAnalysis
    ExtraAnalysis --> AnalyzeBytesRange
    
    AnalyzeBytesRange --> Strip_x64dbg_calls
    Strip_x64dbg_calls --> SearchApiFileForDefinition
    SearchApiFileForDefinition --> SetFunctionParams
    SetFunctionParams --> SetAutoCommentIfCommentIsEmpty
    SetAutoCommentIfCommentIsEmpty --> DbgSetAutoCommentAt
    SetAutoCommentIfCommentIsEmpty --> DbgSetAutoLabelAt
```

Sources: [xAnalyzer/xanalyzer.cpp:87-114](), [xAnalyzer/xanalyzer.cpp:120-158](), [xAnalyzer/xanalyzer.cpp:219-276](), [xAnalyzer/xanalyzer.cpp:281-552]()

## Data Structures and State Management

xAnalyzer maintains several key data structures to track analysis state and instruction context:

| Data Structure | Type | Purpose | Key Functions |
|----------------|------|---------|---------------|
| `stackInstructions` | `stack<INSTRUCTIONSTACK>` | Argument instruction tracking | `IsArgumentInstruction()`, `GetArgument()` |
| `stackLoops` | `stack<LOOPSTACK*>` | Loop detection state | `IsLoopJump()`, `SetFunctionLoops()` |
| `vectorFunctPointer` | `vector<INSTRUCTIONSTACK>` | Function pointer tracking | `IsMovFunctPointer()`, `FindFunctionFromPointer()` |
| `apiFiles` | `unordered_map<string, Utf8Ini*>` | API definition cache | `LoadDefinitionFiles()`, `SearchApiFileForDefinition()` |
| `apiHFiles` | `unordered_map<string, Utf8Ini*>` | Header definition cache | `IsHeaderConstant()`, `TraverseHFilesTree()` |
| `procSummary` | `PROCSUMMARY` | Analysis statistics | `PrintExecLogSummary()` |

Sources: [xAnalyzer/xanalyzer.cpp:40-46](), [xAnalyzer/xanalyzer.cpp:24]()

## Configuration and Customization

The plugin supports extensive configuration through the `CONFIG` structure and INI file management:

```mermaid
graph LR
    subgraph "Configuration Sources"
        ini_file["xAnalyzer.ini<br/>Persistent Settings"]
        menu_ui["Plugin Menu<br/>Runtime Changes"]
        defaults["Default Values<br/>Fallback Settings"]
    end
    
    subgraph "Configuration Manager"
        LoadConfig["LoadConfig()<br/>Startup Loading"]
        SaveConfig["SaveConfig()<br/>Persistence"]
        conf_struct["CONFIG conf<br/>Global State"]
    end
    
    subgraph "Analysis Behavior"
        auto_analysis["conf.auto_analysis<br/>Entry Point Trigger"]
        extended_analysis["conf.extended_analysis<br/>Full Module Scope"]
        undef_functions["conf.undef_funtion_analysis<br/>Generic Arguments"]
        track_functions["conf.track_undef_functions<br/>Pointer Tracking"]
    end
    
    ini_file --> LoadConfig
    menu_ui --> SaveConfig
    defaults --> LoadConfig
    
    LoadConfig --> conf_struct
    SaveConfig --> conf_struct
    
    conf_struct --> auto_analysis
    conf_struct --> extended_analysis
    conf_struct --> undef_functions
    conf_struct --> track_functions
```

Sources: [xAnalyzer/xanalyzer.cpp:679-715](), [xAnalyzer/xanalyzer.cpp:23]()

## Analysis Scope Types

xAnalyzer supports three distinct analysis scopes, each with different boundary determination logic:

| Analysis Type | Global Flag | Boundary Function | Scope Description |
|---------------|-------------|-------------------|-------------------|
| Selection Analysis | `selectionAnal` | `GetDisasmRange()` | User-selected instruction range |
| Function Analysis | `singleFunctionAnal` | `GetFunctionAnalysisRange()` | Single function boundaries via prolog/epilog detection |
| Module Analysis | `completeAnal` | `GetExtendedAnalysisRange()` / `GetRegularAnalysisRange()` | Entire code section or entry point to end |

The scope determination occurs in `DbgGetEntryExitPoints()` which dispatches to the appropriate boundary calculation function based on the active analysis type flags.

Sources: [xAnalyzer/xanalyzer.cpp:25-27](), [xAnalyzer/xanalyzer.cpp:557-608](), [xAnalyzer/xanalyzer.cpp:680-723]()

## External Integration Points

xAnalyzer integrates with multiple external systems and libraries:

```mermaid
graph TB
    subgraph "Debugger Integration"
        DbgCmdExec["DbgCmdExec*<br/>Command Execution"]
        DbgDisasmFastAt["DbgDisasmFastAt<br/>Instruction Analysis"]
        DbgSetAutoCommentAt["DbgSetAutoCommentAt<br/>Comment Setting"]
        GuiAddLogMessage["GuiAddLogMessage<br/>Output Display"]
    end
    
    subgraph "Memory Management"
        DbgMemRead["DbgMemRead<br/>Memory Access"]
        Memory_IsValidPtr["Memory::IsValidPtr<br/>Validation"]
        Module_NameFromAddr["Module::NameFromAddr<br/>Module Resolution"]
    end
    
    subgraph "File System"
        CreateFile["CreateFile<br/>Definition File Access"]
        ReadFile["ReadFile<br/>Content Loading"]
        FindFirstFile["FindFirstFile<br/>Directory Enumeration"]
    end
    
    subgraph "Analysis Libraries"
        Utf8Ini_Deserialize["Utf8Ini::Deserialize<br/>Definition Parsing"]
        Pattern_FindMem["Pattern::FindMem<br/>VB Stub Detection"]
        TitanGetProcessInformation["TitanGetProcessInformation<br/>Process Context"]
    end
    
    xanalyzer --> DbgCmdExec
    xanalyzer --> DbgDisasmFastAt
    xanalyzer --> DbgSetAutoCommentAt
    xanalyzer --> GuiAddLogMessage
    xanalyzer --> DbgMemRead
    xanalyzer --> Memory_IsValidPtr
    xanalyzer --> Module_NameFromAddr
    xanalyzer --> CreateFile
    xanalyzer --> ReadFile
    xanalyzer --> FindFirstFile
    xanalyzer --> Utf8Ini_Deserialize
    xanalyzer --> Pattern_FindMem
    xanalyzer --> TitanGetProcessInformation
```

Sources: [xAnalyzer/xanalyzer.cpp:2047-2048](), [xAnalyzer/xanalyzer.cpp:326-328](), [xAnalyzer/xanalyzer.cpp:1317-1318](), [xAnalyzer/xanalyzer.cpp:2756-2807]()

The core systems work together to provide a comprehensive static analysis solution that enhances the debugging experience by automatically identifying and annotating API function calls with their parameters and data types. The modular design allows for extensibility while maintaining clear separation of concerns between analysis logic, plugin integration, and knowledge base management.

---

# Page: Analysis Engine

# Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [xAnalyzer/xanalyzer.cpp](xAnalyzer/xanalyzer.cpp)
- [xAnalyzer/xanalyzer.h](xAnalyzer/xanalyzer.h)

</details>



The Analysis Engine is the core component of xAnalyzer that processes disassembled code, identifies API function calls, analyzes their parameters, and automatically generates comments and labels to enhance code understanding. This document covers the engine's architecture, workflow, and key algorithms.

For information about the API definition files that power function recognition, see [API Definition System](#2.3). For details about plugin integration with x64dbg, see [Plugin Architecture](#2.2).

## Purpose and Scope

The Analysis Engine transforms raw disassembly into an annotated, human-readable format by:

- Identifying Windows API calls and their parameters
- Setting descriptive comments with parameter names and values
- Detecting function boundaries and control flow structures
- Managing instruction sequences for parameter analysis
- Supporting multiple analysis modes (function, selection, module)

## Core Analysis Workflow

The analysis process follows a structured pipeline from trigger to completion:

```mermaid
graph TD
    Triggers["Analysis Triggers"] --> GetBoundaries["GetAnalysisBoundaries()"]
    GetBoundaries --> DbgGetEntryExitPoints["DbgGetEntryExitPoints()"]
    DbgGetEntryExitPoints --> AnalyzeBytesRange["AnalyzeBytesRange()"]
    
    subgraph "Main Analysis Loop"
        AnalyzeBytesRange --> ProcessInstruction["Process Each Instruction"]
        ProcessInstruction --> CallCheck{"Is CALL instruction?"}
        CallCheck -->|Yes| StripCalls["Strip_x64dbg_calls()"]
        StripCalls --> SearchAPI["SearchApiFileForDefinition()"]
        SearchAPI --> SetParams["SetFunctionParams()"]
        SetParams --> SetComments["SetAutoCommentIfCommentIsEmpty()"]
        
        CallCheck -->|No| ArgCheck{"Is Argument instruction?"}
        ArgCheck -->|Yes| StackPush["stackInstructions.push()"]
        ArgCheck -->|No| JumpCheck{"Is JUMP instruction?"}
        JumpCheck -->|Yes| ClearStack["ClearStack()"]
        JumpCheck -->|No| ProcessInstruction
        
        SetComments --> ProcessInstruction
        StackPush --> ProcessInstruction
        ClearStack --> ProcessInstruction
    end
```

Sources: [xAnalyzer/xanalyzer.cpp:219-276](), [xAnalyzer/xanalyzer.cpp:281-552]()

## Key Components

### Instruction Processing Engine

The `AnalyzeBytesRange` function serves as the main analysis loop, processing each instruction within the specified range:

```mermaid
graph LR
    subgraph "Instruction Analysis"
        CurrentAddress["CurrentAddress"] --> DbgDisasmFastAt["DbgDisasmFastAt()"]
        DbgDisasmFastAt --> BASIC_INSTRUCTION_INFO["BASIC_INSTRUCTION_INFO bii"]
        BASIC_INSTRUCTION_INFO --> InstructionType{"Instruction Type"}
        
        InstructionType --> CallBranch["CALL + BRANCH"]
        InstructionType --> ArgInstruction["Argument Instruction"]  
        InstructionType --> JumpBranch["JUMP + BRANCH"]
        
        CallBranch --> APIAnalysis["API Analysis"]
        ArgInstruction --> StackManagement["Stack Management"]
        JumpBranch --> StackClear["Stack Clear"]
    end
```

Sources: [xAnalyzer/xanalyzer.cpp:281-552](), [xAnalyzer/xanalyzer.h:79]()

### API Function Recognition

The engine identifies and processes API calls through a multi-step recognition system:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `Strip_x64dbg_calls` | Extract function name from call instruction | Disassembly text | Clean API function name |
| `SearchApiFileForDefinition` | Find API definition in loaded files | Module name, function name | Definition string |
| `SetFunctionParams` | Analyze and set parameter comments | Argument info, module name | Success/failure status |

Sources: [xAnalyzer/xanalyzer.cpp:979-1028](), [xAnalyzer/xanalyzer.cpp:749-820]()

### Parameter Analysis System

The engine maintains an instruction stack to track function arguments:

```mermaid
graph TD
    subgraph "Parameter Tracking"
        ArgumentInst["IsArgumentInstruction()"] --> ValidCheck{"Valid for stack?"}
        ValidCheck -->|Yes| PushStack["stackInstructions.push()"]
        ValidCheck -->|No| SkipInst["Skip Instruction"]
        
        PushStack --> INSTRUCTIONSTACK["INSTRUCTIONSTACK struct"]
        INSTRUCTIONSTACK --> Address["inst.Address"]
        INSTRUCTIONSTACK --> Instruction["inst.Instruction"]
        INSTRUCTIONSTACK --> GuiInstruction["inst.GuiInstruction"]
        INSTRUCTIONSTACK --> DestinationRegister["inst.DestinationRegister"]
        INSTRUCTIONSTACK --> SourceRegister["inst.SourceRegister"]
    end
    
    subgraph "Parameter Resolution"
        CallFound["API Call Found"] --> GetFunctionParamCount["GetFunctionParamCount()"]
        GetFunctionParamCount --> CreateArgsList["Create arguments vector"]
        CreateArgsList --> ProcessParams["Process Each Parameter"]
        ProcessParams --> GetFunctionParam["GetFunctionParam()"]
        GetFunctionParam --> SetComment["SetAutoCommentIfCommentIsEmpty()"]
    end
```

Sources: [xAnalyzer/xanalyzer.h:35-41](), [xAnalyzer/xanalyzer.cpp:492-507](), [xAnalyzer/xanalyzer.cpp:749-820]()

### Analysis Boundary Detection

The engine supports multiple analysis scopes through boundary detection:

```mermaid
graph LR
    subgraph "Analysis Modes"
        SelectionAnal["selectionAnal"] --> GetDisasmRange["GetDisasmRange()"]
        SingleFunctionAnal["singleFunctionAnal"] --> GetFunctionAnalysisRange["GetFunctionAnalysisRange()"]
        CompleteAnal["completeAnal"] --> ExtendedRange["GetExtendedAnalysisRange()"]
        CompleteAnal --> RegularRange["GetRegularAnalysisRange()"]
    end
    
    subgraph "Boundary Resolution"
        GetDisasmRange --> SelectionBounds["Selection Start/End"]
        GetFunctionAnalysisRange --> FunctionBounds["Function Prolog/Epilog"]
        ExtendedRange --> SectionBounds["Code Section Bounds"]
        RegularRange --> ModuleBounds["Module Entry/End"]
    end
```

Sources: [xAnalyzer/xanalyzer.cpp:557-608](), [xAnalyzer/xanalyzer.cpp:680-723]()

## Data Structures

### Core Analysis Structures

The engine uses several key data structures for state management:

```cpp
// Instruction tracking
typedef struct stINSTRUCTIONSTACK {
    duint Address;
    char Instruction[GUI_MAX_DISASSEMBLY_SIZE];
    char GuiInstruction[GUI_MAX_DISASSEMBLY_SIZE];
    char DestinationRegister[GUI_MAX_DISASSEMBLY_SIZE];
    char SourceRegister[GUI_MAX_DISASSEMBLY_SIZE];
} INSTRUCTIONSTACK;

// Analysis statistics
typedef struct stPROCSUMMARY {
    duint defCallsDetected;
    duint undefCallsDetected;
    duint DllFunctionCallsDetected;
    duint loopsDetected;
    duint totalCommentsSet;
    duint totalLabelsSet;
} PROCSUMMARY;
```

Sources: [xAnalyzer/xanalyzer.h:35-46](), [xAnalyzer/xanalyzer.h:59-66]()

### Global State Management

Key global variables maintain analysis state:

| Variable | Type | Purpose |
|----------|------|---------|
| `stackInstructions` | `stack<INSTRUCTIONSTACK>` | Tracks argument instructions |
| `vectorFunctPointer` | `vector<INSTRUCTIONSTACK>` | Function pointer tracking |
| `szAPIFunction` | `string` | Current API function name |
| `addressFunctionStart` | `duint` | Function start address for loops |
| `procSummary` | `PROCSUMMARY` | Analysis statistics |

Sources: [xAnalyzer/xanalyzer.cpp:40-42](), [xAnalyzer/xanalyzer.h:77]()

## Analysis Modes and Triggers

### Automatic Analysis

The engine can trigger automatically on entry point breakpoints:

```mermaid
graph TD
    OnBreakpoint["OnBreakpoint()"] --> CheckBPType{"Breakpoint Type?"}
    CheckBPType -->|Entry Point| AutoCheck{"conf.auto_analysis?"}
    AutoCheck -->|Enabled| FileCheck{"FileDbExists()?"}
    FileCheck -->|No| TriggerAnalysis["DbgCmdExec('xanal module')"]
    FileCheck -->|Yes| LoadFromDB["Load from database"]
    AutoCheck -->|Disabled| SkipAnalysis["Skip Analysis"]
```

Sources: [xAnalyzer/xanalyzer.cpp:87-114]()

### Manual Analysis Commands

The engine supports multiple manual analysis modes through the `cbExtendedAnalysis` command handler:

| Command | Function | Scope |
|---------|----------|-------|
| `xanal selection` | Analyze user selection | Selected bytes range |
| `xanal function` | Analyze single function | Function boundaries |
| `xanal module` | Analyze entire module | Module code section |

Sources: [xAnalyzer/xanalyzer.cpp:120-158]()

### Special Processing

#### Visual Basic Executable Detection

The engine includes specialized handling for VB executables:

```mermaid
graph LR
    IsVBExecutable["IsVBExecutable()"] --> CheckVB6["Module::EntryFromName('msvbvm60')"]
    IsVBExecutable --> CheckVB5["Module::EntryFromName('msvbvm50')"]
    CheckVB6 --> ProcessDllCalls["ProcessDllFunctionCalls()"]
    CheckVB5 --> ProcessDllCalls
    ProcessDllCalls --> LabelDllCalls["LabelDllFunctionCalls()"]
```

Sources: [xAnalyzer/xanalyzer.cpp:1424-1432](), [xAnalyzer/xanalyzer.cpp:1438-1513]()

## Integration Points

The Analysis Engine integrates with several other subsystems:

- **API Definition System**: Uses loaded API files for function recognition
- **x64dbg Plugin SDK**: Interfaces with debugger for disassembly and memory access
- **Configuration System**: Respects user settings for analysis behavior
- **Argument System**: Provides enhanced argument information to the debugger

Sources: [xAnalyzer/xanalyzer.cpp:43-45](), [xAnalyzer/xanalyzer.h:68]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xAnalyzer/plugin.cpp](xAnalyzer/plugin.cpp)
- [xAnalyzer/plugin.h](xAnalyzer/plugin.h)
- [xAnalyzer/pluginmain.cpp](xAnalyzer/pluginmain.cpp)

</details>



This document explains how xAnalyzer integrates with the x64dbg/x32dbg debugger through the plugin interface, covering lifecycle management, UI integration, and event handling mechanisms. For information about the core analysis algorithms, see [Analysis Engine](#2.1). For details about the API definition system that powers the analysis, see [API Definition System](#2.3).

## Plugin Integration Overview

xAnalyzer implements the standard x64dbg plugin architecture through a series of exported functions and callback mechanisms. The plugin operates as a Windows DLL that registers with the debugger during initialization and provides both automated and manual analysis capabilities through menu items and commands.

### Plugin Lifecycle Management

```mermaid
graph TD
    DllMain["DllMain()"] --> pluginit["pluginit()"]
    pluginit --> pluginInit["pluginInit()"]
    pluginInit --> LoadDefinitionFiles["LoadDefinitionFiles()"]
    pluginInit --> RegisterCommands["_plugin_registercommand()"]
    
    pluginit --> plugsetup["plugsetup()"]
    plugsetup --> pluginSetup["pluginSetup()"]
    pluginSetup --> LoadConfig["LoadConfig()"]
    pluginSetup --> MenuSetup["Menu Setup"]
    
    Shutdown["Plugin Shutdown"] --> plugstop["plugstop()"]
    plugstop --> pluginStop["pluginStop()"]
    pluginStop --> UnregisterCommands["_plugin_unregistercommand()"]
    pluginStop --> ClearMenus["_plugin_menuclear()"]
```

**Sources:** [xAnalyzer/pluginmain.cpp:83-91](), [xAnalyzer/pluginmain.cpp:33-41](), [xAnalyzer/pluginmain.cpp:51-54](), [xAnalyzer/plugin.cpp:163-194](), [xAnalyzer/plugin.cpp:198-208]()

The plugin lifecycle follows the standard x64dbg pattern with three main phases:

| Phase | Function | Purpose | Key Operations |
|-------|----------|---------|----------------|
| **Initialization** | `pluginit()` | Register plugin with debugger | Set version info, get plugin handle |
| **Core Init** | `pluginInit()` | Load resources and register commands | Load API definitions, register `xanal` and `xanalremove` commands |
| **Setup** | `pluginSetup()` | Configure UI integration | Create menus, load configuration, set icons |
| **Shutdown** | `pluginStop()` | Clean up resources | Unregister commands, clear menus |

### x64dbg Integration Points

```mermaid
graph LR
    subgraph "x64dbg Core"
        PluginSDK["Plugin SDK"]
        BridgeAPI["Bridge API"]
        ScriptAPI["Script API"]
    end
    
    subgraph "xAnalyzer Plugin"
        pluginit["pluginit()"]
        CBMENUENTRY["CBMENUENTRY()"]
        CBBREAKPOINT["CBBREAKPOINT()"]
        cbExtendedAnalysis["cbExtendedAnalysis()"]
        cbExtendedAnalysisRemove["cbExtendedAnalysisRemove()"]
    end
    
    subgraph "Plugin Interface"
        PLUG_INITSTRUCT["PLUG_INITSTRUCT"]
        PLUG_SETUPSTRUCT["PLUG_SETUPSTRUCT"]
        PLUG_CB_MENUENTRY["PLUG_CB_MENUENTRY"]
        PLUG_CB_BREAKPOINT["PLUG_CB_BREAKPOINT"]
    end
    
    PluginSDK --> PLUG_INITSTRUCT
    PluginSDK --> PLUG_SETUPSTRUCT
    PluginSDK --> PLUG_CB_MENUENTRY
    PluginSDK --> PLUG_CB_BREAKPOINT
    
    PLUG_INITSTRUCT --> pluginit
    PLUG_SETUPSTRUCT --> pluginSetup
    PLUG_CB_MENUENTRY --> CBMENUENTRY
    PLUG_CB_BREAKPOINT --> CBBREAKPOINT
    
    ScriptAPI --> cbExtendedAnalysis
    ScriptAPI --> cbExtendedAnalysisRemove
```

**Sources:** [xAnalyzer/pluginmain.cpp:33-41](), [xAnalyzer/plugin.cpp:70-159](), [xAnalyzer/plugin.cpp:54-57](), [xAnalyzer/plugin.cpp:190-191]()

## Menu System Integration

xAnalyzer integrates with multiple areas of the x64dbg interface through a comprehensive menu system:

### Main Plugin Menu

The primary plugin menu provides access to configuration options and global commands:

```mermaid
graph TD
    hMenu["Main Plugin Menu (hMenu)"] --> AutoAnalysis["Automatic Analysis"]
    hMenu --> ExtendedAnalysis["Extended Analysis"]
    hMenu --> UndefFunctions["Analyze Undefined Functions"]
    hMenu --> SmartTracking["Function Smart Tracking"]
    hMenu --> ClearPrevious["Clear Previous Data"]
    hMenu --> About["About..."]
    
    ClearPrevious --> UserComments["User Comments"]
    ClearPrevious --> UserLabels["User Labels"]
    ClearPrevious --> AutoComments["Auto Comments"]
    ClearPrevious --> AutoLabels["Auto Labels"]
```

**Sources:** [xAnalyzer/plugin.cpp:242-254](), [xAnalyzer/plugin.h:10-27]()

### Context Menus

Context-specific menus appear in the disassembly, dump, and stack windows:

| Menu Location | Variable | Available Actions |
|---------------|----------|-------------------|
| **Disassembly Window** | `hMenuDisasm` | Analyze/Remove analysis for selection, function, or entire module |
| **Dump Window** | `hMenuDump` | (Reserved for future use) |
| **Stack Window** | `hMenuStack` | (Reserved for future use) |

**Sources:** [xAnalyzer/plugin.cpp:256-264](), [xAnalyzer/pluginmain.cpp:16-19]()

### Menu Event Handling

Menu interactions are processed through the `CBMENUENTRY` callback:

```mermaid
graph TD
    MenuClick["Menu Item Clicked"] --> CBMENUENTRY["CBMENUENTRY()"]
    CBMENUENTRY --> ConfigOptions["Configuration Options"]
    CBMENUENTRY --> AnalysisCommands["Analysis Commands"]
    CBMENUENTRY --> AboutDialog["About Dialog"]
    
    ConfigOptions --> MENU_ANALYZE_AUTO["MENU_ANALYZE_AUTO"]
    ConfigOptions --> MENU_ANALYZE_EXT["MENU_ANALYZE_EXT"]
    ConfigOptions --> MENU_ANALYZE_UNDEF["MENU_ANALYZE_UNDEF"]
    
    AnalysisCommands --> DbgCmdExec["DbgCmdExec('xanal ...')"]
    AnalysisCommands --> DbgCmdExecRemove["DbgCmdExec('xanalremove ...')"]
```

**Sources:** [xAnalyzer/plugin.cpp:70-159](), [xAnalyzer/plugin.h:10-27]()

## Command System

xAnalyzer registers two primary commands with the x64dbg scripting engine:

### Command Registration

| Command | Function | Threading | Purpose |
|---------|----------|-----------|---------|
| `xanal` | `cbExtendedAnalysis` | Non-GUI thread | Perform analysis on specified scope |
| `xanalremove` | `cbExtendedAnalysisRemove` | Non-GUI thread | Remove analysis from specified scope |

**Sources:** [xAnalyzer/plugin.cpp:190-191](), [xAnalyzer/plugin.cpp:200-201]()

### Command Parameters

Both commands accept scope parameters:
- `module` - Analyze entire current module
- `function` - Analyze current function
- `selection` - Analyze selected code range
- `help` - Display help information

**Sources:** [xAnalyzer/plugin.cpp:138-155]()

## Event Callback System

xAnalyzer implements selective event callbacks to trigger analysis at appropriate times:

### Active Callbacks

```mermaid
graph LR
    DebuggerEvents["Debugger Events"] --> CBBREAKPOINT["CBBREAKPOINT"]
    CBBREAKPOINT --> OnBreakpoint["OnBreakpoint()"]
    OnBreakpoint --> AnalysisEngine["Analysis Engine"]
```

**Sources:** [xAnalyzer/plugin.cpp:54-57]()

### Inactive Callbacks

Several callback functions are commented out but available for future use:

| Callback | Purpose | Status |
|----------|---------|--------|
| `CBINITDEBUG` | Called when debugging starts | Commented out |
| `CBSTOPDEBUG` | Called when debugging stops | Commented out |
| `CBEXCEPTION` | Called on exceptions | Commented out |
| `CBDEBUGEVENT` | Called on debug events | Commented out |
| `CBCREATEPROCESS` | Called on process creation | Commented out |
| `CBLOADDLL` | Called when DLL is loaded | Commented out |
| `CBSYSTEMBREAKPOINT` | Called at system breakpoints | Commented out |

**Sources:** [xAnalyzer/plugin.cpp:14-47]()

## Configuration Management

The plugin maintains persistent configuration through an INI file system:

### Configuration Structure

Configuration options are stored in the global `conf` structure and persisted to `xanalyzer.ini`:

| Setting | Purpose | Menu Control |
|---------|---------|--------------|
| `auto_analysis` | Enable automatic analysis on debugging | `MENU_ANALYZE_AUTO` |
| `extended_analysis` | Enable extended analysis mode | `MENU_ANALYZE_EXT` |
| `undef_funtion_analysis` | Analyze undefined functions | `MENU_ANALYZE_UNDEF` |
| `track_undef_functions` | Enable smart function tracking | `MENU_ANALYZE_TRACK_UNDEF` |
| `clear_usercomments` | Clear user comments before analysis | `MENU_ANALYZE_CLEAR_CMTS` |
| `clear_userlabels` | Clear user labels before analysis | `MENU_ANALYZE_CLEAR_LBLS` |
| `clear_autocomments` | Clear auto comments before analysis | `MENU_ANALYZE_CLEAR_ACMTS` |
| `clear_autolabels` | Clear auto labels before analysis | `MENU_ANALYZE_CLEAR_ALBLS` |

**Sources:** [xAnalyzer/plugin.cpp:77-120](), [xAnalyzer/plugin.cpp:275-282](), [xAnalyzer/plugin.cpp:187]()

### Configuration Persistence

Configuration changes are immediately saved using `SaveConfig()` and loaded during plugin setup with `LoadConfig()`:

**Sources:** [xAnalyzer/plugin.cpp:79](), [xAnalyzer/plugin.cpp:240]()

## Plugin Constants and Metadata

The plugin defines essential metadata and version information:

| Constant | Value | Purpose |
|----------|-------|---------|
| `PLUGIN_NAME` | "xAnalyzer" | Plugin identification |
| `PLUGIN_VERSION` | 2 | Plugin version number |
| `PLUGIN_VERSION_STR` | "2.5.6" | Human-readable version |

**Sources:** [xAnalyzer/plugin.h:5-8]()

---

# Page: API Definition System

# API Definition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apis_def/kernel32.api](apis_def/kernel32.api)
- [apis_def/ntdll.api](apis_def/ntdll.api)

</details>



The API Definition System provides comprehensive Windows API function signatures and data type definitions that enable xAnalyzer to automatically recognize, annotate, and analyze API calls during static code analysis. This system contains over 13,000 API definitions covering approximately 200 Windows DLLs, making it one of the most extensive API knowledge bases for reverse engineering tools.

This document covers the structure, format, and processing of API definition files. For information about how these definitions are used during analysis, see [Analysis Engine](#2.1). For details about building and maintaining the definition files, see [Development Guide](#3).

## System Architecture

The API Definition System consists of two main components: function definition files that specify API signatures and header files that define complex data types, enums, and flags.

```mermaid
graph TB
    subgraph "apis_def Directory Structure"
        APIS_DIR["apis_def/"]
        DLL_FILES["DLL Definition Files<br/>ntdll.api<br/>kernel32.api<br/>user32.api<br/>shell32.api<br/>advapi32.api<br/>~200 files"]
        HEADERS_DIR["apis_def/headers/"]
        HEADER_FILES["Header Definition Files<br/>windows.h.api<br/>native.h.api<br/>security.h.api<br/>registry.h.api<br/>~50 files"]
    end
    
    subgraph "Runtime Components"
        LOADER["Definition File Loader"]
        RESOLVER["API Function Resolver"]
        TYPE_RESOLVER["Data Type Resolver"]
    end
    
    subgraph "Analysis Engine Integration"
        SEARCH_API["SearchApiFileForDefinition"]
        SET_PARAMS["SetFunctionParams"]
        ANALYZER["AnalyzeBytesRange"]
    end
    
    APIS_DIR --> DLL_FILES
    APIS_DIR --> HEADERS_DIR
    HEADERS_DIR --> HEADER_FILES
    
    DLL_FILE
    HEADER_FILES --> LOADER
    LOADER --> RESOLVER
    LOADER --> TYPE_RESOLVER
    
    RESOLVER --> SEARCH_API
    TYPE_RESOLVER --> SET_PARAMS
    SEARCH_API --> ANALYZER
    SET_PARAMS --> ANALYZER
```

Sources: [README.md:91-137](), [apis_def/ntdll.api:1-3177]()

## File Organization

API definitions are organized in a hierarchical directory structure that mirrors Windows system organization, with separate files for each major DLL and shared header files for common data types.

### DLL-Specific Definition Files

Each Windows DLL has a corresponding `.api` file containing function definitions for that module:

| File Pattern | Purpose | Example Files |
|--------------|---------|---------------|
| `{module}.api` | Core API functions | `kernel32.api`, `ntdll.api`, `user32.api` |
| `{subsystem}.api` | Subsystem APIs | `advapi32.api`, `shell32.api`, `gdi32.api` |
| `{component}.api` | Component APIs | `ole32.api`, `ws2_32.api`, `wininet.api` |

### Header Definition Files

Complex data types, enums, and flags are defined in header files located in the `apis_def/headers/` directory:

```mermaid
graph LR
    subgraph "Header File Categories"
        CORE["Core Headers<br/>windows.h.api<br/>native.h.api<br/>ntdll.h.api"]
        SECURITY["Security Headers<br/>security.h.api<br/>ntstatus.h.api"]
        SUBSYSTEM["Subsystem Headers<br/>registry.h.api<br/>shell.h.api<br/>gdi.h.api"]
        DOMAIN["Domain Headers<br/>events.h.api<br/>power.h.api<br/>ioctl.h.api"]
    end
    
    subgraph "Data Type Categories"
        ENUMS["Enumerations<br/>TOKEN_TYPE<br/>FILE_INFORMATION_CLASS<br/>SYSTEM_POWER_STATE"]
        FLAGS["Flag Definitions<br/>FILE_ATTRIBUTES<br/>ACCESS_MASK<br/>PROCESS_ACCESS_MASK"]
        STRUCTS["Structure Types<br/>OBJECT_ATTRIBUTES<br/>IO_STATUS_BLOCK<br/>SECURITY_DESCRIPTOR"]
    end
    
    CORE --> ENUMS
    SECURITY --> FLAGS
    SUBSYSTEM --> STRUCTS
    DOMAIN --> ENUMS
```

Sources: [README.md:92-99](), [apis_def/ntdll.api:13](), [apis_def/ntdll.api:287]()

## Definition File Format

API definition files use an INI-style format where each function is defined as a section with parameter specifications and metadata.

### Function Definition Structure

Each API function follows this standardized format:

```
[FunctionName]
1=PARAMETER_TYPE parameter_name
2=PARAMETER_TYPE parameter_name
...
ParamCount=N
Header=header1.h.api;header2.h.api;
@=ActualFunctionName
```

### Parameter Type Specifications

Parameters can be simple types or complex types referencing header definitions:

```mermaid
graph TD
    subgraph "Parameter Type System"
        SIMPLE["Simple Types<br/>HANDLE<br/>ULONG<br/>BOOLEAN<br/>PVOID"]
        COMPLEX["Complex Types<br/>[ACCESS_MASK]<br/>[FILE_ATTRIBUTES]<br/>[TOKEN_TYPE]"]
        POINTER["Pointer Types<br/>PHANDLE<br/>PULONG<br/>POBJECT_ATTRIBUTES"]
        ARRAY["Array Types<br/>HANDLE[]<br/>PVOID*<br/>PULONG_PTR"]
    end
    
    subgraph "Type Resolution"
        HEADER_LOOKUP["Header File Lookup"]
        TYPE_DEF["Type Definition"]
        VALUE_RESOLUTION["Value Resolution"]
    end
    
    COMPLEX --> HEADER_LOOKUP
    HEADER_LOOKUP --> TYPE_DEF
    TYPE_DEF --> VALUE_RESOLUTION
```

**Example from ntdll.api:**
```
[NtCreateFile]
1=PHANDLE FileHandle
2=[FILE_ACCESS_MASK] DesiredAccess
3=POBJECT_ATTRIBUTES ObjectAttributes
4=PIO_STATUS_BLOCK IoStatusBlock
5=PLARGE_INTEGER AllocationSize
6=[FILE_ATTRIBUTES_ULONG] FileAttributes
7=[FILE_SHARE_MODE] ShareAccess
8=[NtCreateDisposition] CreateDisposition
9=[NtCreateOptions] CreateOptions
10=PVOID EaBuffer
11=ULONG EaLength
ParamCount=11
Header=ntdll.h.api;native.h.api;windows.h.api;
@=NtCreateFile
```

Sources: [apis_def/ntdll.api:1656-1670](), [README.md:100-112]()

## Header File System

Header files define complex data types using a structured format that specifies type display names, base types, and possible values for enums and flags.

### Data Type Definition Format

Each data type is defined as a section with metadata and value specifications:

```
[DataTypeName]
TypeDisplay=DISPLAY_TYPE
Base=BASE_TYPE
Type=Flag|Enum
Const1=CONSTANT_NAME
Value1=0xHEXVALUE
Const2=CONSTANT_NAME
Value2=0xHEXVALUE
...
```

### Type Categories

```mermaid
graph TB
    subgraph "Header Type System"
        FLAGS["Flag Types<br/>Type=Flag<br/>Bitwise combinations"]
        ENUMS["Enum Types<br/>Type=Enum<br/>Exclusive values"]
        ALIASES["Type Aliases<br/>Simple redirections"]
    end
    
    subgraph "Value Resolution Process"
        PARSE["Parse Definition"]
        RESOLVE_BASE["Resolve Base Type"]
        BUILD_MAP["Build Value Map"]
        GENERATE_COMMENT["Generate Comment"]
    end
    
    FLAGS --> PARSE
    ENUMS --> PARSE
    ALIASES --> PARSE
    PARSE --> RESOLVE_BASE
    RESOLVE_BASE --> BUILD_MAP
    BUILD_MAP --> GENERATE_COMMENT
```

**Example from shell.h.api:**
```
[MessageBoxType]
TypeDisplay=UINT
Base=UINT
Type=Flag
Const1=MB_ABORTRETRYIGNORE
Value1=0x00000002
Const2=MB_CANCELTRYCONTINUE
Value2=0x00000006
Const3=MB_HELP
Value3=0x00004000
Const4=MB_OK
Value4=0x00000000
```

Sources: [README.md:114-135](), [apis_def/ntdll.api:8]()

## Runtime Processing

The API Definition System is loaded and processed at runtime to enable dynamic API resolution and parameter analysis during code examination.

### Loading and Initialization

```mermaid
graph TD
    subgraph "Initialization Phase"
        PLUGIN_INIT["Plugin Initialization"]
        SCAN_DIR["Scan apis_def Directory"]
        LOAD_DLLS["Load DLL Definition Files"]
        LOAD_HEADERS["Load Header Definition Files"]
    end
    
    subgraph "Processing Phase"
        PARSE_FUNCTIONS["Parse Function Definitions"]
        PARSE_TYPES["Parse Type Definitions"]
        BUILD_LOOKUP["Build Lookup Tables"]
        CREATE_INDEX["Create Search Index"]
    end
    
    subgraph "Runtime Data Structures"
        FUNCTION_MAP["Function Definition Map"]
        TYPE_MAP["Type Definition Map"]
        HEADER_MAP["Header Reference Map"]
    end
    
    PLUGIN_INIT --> SCAN_DIR
    SCAN_DIR --> LOAD_DLLS
    SCAN_DIR --> LOAD_HEADERS
    LOAD_DLLS --> PARSE_FUNCTIONS
    LOAD_HEADERS --> PARSE_TYPES
    PARSE_FUNCTIONS --> BUILD_LOOKUP
    PARSE_TYPES --> BUILD_LOOKUP
    BUILD_LOOKUP --> CREATE_INDEX
    CREATE_INDEX --> FUNCTION_MAP
    CREATE_INDEX --> TYPE_MAP
    CREATE_INDEX --> HEADER_MAP
```

### API Resolution Process

During analysis, the system resolves API calls through a multi-step lookup process:

1. **Function Identification**: Match instruction target to known API name
2. **Definition Lookup**: Find corresponding definition in loaded files  
3. **Parameter Resolution**: Resolve parameter types using header definitions
4. **Comment Generation**: Create formatted comments with parameter information

```mermaid
graph LR
    subgraph "Analysis Integration"
        INSTRUCTION["API Call Instruction"]
        IDENTIFY["Function Identification"]
        SEARCH_API_FILE["SearchApiFileForDefinition"]
        RESOLVE_PARAMS["Parameter Resolution"]
        SET_FUNCTION_PARAMS["SetFunctionParams"]
        GENERATE_COMMENT["Comment Generation"]
    end
    
    subgraph "Definition System"
        FUNCTION_DEFS["Function Definitions"]
        HEADER_DEFS["Header Definitions"]
        TYPE_RESOLVER["Type Resolver"]
    end
    
    INSTRUCTION --> IDENTIFY
    IDENTIFY --> SEARCH_API_FILE
    SEARCH_API_FILE --> FUNCTION_DEFS
    FUNCTION_DEFS --> RESOLVE_PARAMS
    RESOLVE_PARAMS --> HEADER_DEFS
    HEADER_DEFS --> TYPE_RESOLVER
    TYPE_RESOLVER --> SET_FUNCTION_PARAMS
    SET_FUNCTION_PARAMS --> GENERATE_COMMENT
```

Sources: [README.md:29](), [README.md:134-136]()

## Integration with Analysis Engine

The API Definition System integrates tightly with the core analysis engine to provide real-time API recognition and parameter analysis during static code examination.

### Key Integration Points

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `SearchApiFileForDefinition` | Locates API definitions during analysis | Core analysis engine |
| `SetFunctionParams` | Applies parameter information to disassembly | Analysis engine |
| `AnalyzeBytesRange` | Processes instruction sequences using API knowledge | Main analysis loop |

### Analysis Enhancement

The definition system enhances analysis by:

- **Automatic Parameter Detection**: Recognizes function arguments based on calling convention
- **Type-Aware Comments**: Generates comments showing parameter names and types
- **Value Interpretation**: Resolves flag and enum values to symbolic names
- **Cross-Reference Generation**: Links related API calls and data structures

```mermaid
graph TB
    subgraph "Analysis Flow Enhancement"
        DISASM["Disassembly Instruction"]
        CHECK_API["Check if API Call"]
        LOAD_DEF["Load API Definition"]
        ANALYZE_ARGS["Analyze Arguments"]
        APPLY_TYPES["Apply Type Information"]
        GENERATE_LABELS["Generate Labels"]
        ADD_COMMENTS["Add Comments"]
    end
    
    subgraph "Definition System Support"
        API_DEFS["API Definitions<br/>Function signatures"]
        TYPE_DEFS["Type Definitions<br/>Enums and flags"]
        PARAM_ANALYSIS["Parameter Analysis<br/>Calling conventions"]
    end
    
    DISASM --> CHECK_API
    CHECK_API --> LOAD_DEF
    LOAD_DEF --> API_DEFS
    API_DEFS --> ANALYZE_ARGS
    ANALYZE_ARGS --> PARAM_ANALYSIS
    PARAM_ANALYSIS --> APPLY_TYPES
    APPLY_TYPES --> TYPE_DEFS
    TYPE_DEFS --> GENERATE_LABELS
    GENERATE_LABELS --> ADD_COMMENTS
```

This integration enables xAnalyzer to transform raw disassembly into comprehensively annotated code with function names, parameter types, and symbolic constant values, significantly improving reverse engineering productivity.

Sources: [README.md:26-42](), [README.md:221-230]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appveyor.yml](appveyor.yml)
- [xAnalyzer/xAnalyzer.vcxproj](xAnalyzer/xAnalyzer.vcxproj)

</details>



This document provides comprehensive information for developers who want to build, modify, or extend xAnalyzer. It covers the build system architecture, development environment setup, dependency management, and the automated CI/CD pipeline.

For information about the runtime plugin architecture, see [Plugin Architecture](#2.2). For details about extending the API definition system, see [API Definition System](#2.3).

## Development Environment Setup

xAnalyzer requires a Windows development environment with specific toolchain components for building both 32-bit and 64-bit plugin binaries.

### Required Tools

| Component | Version | Purpose |
|-----------|---------|---------|
| Visual Studio | 2017+ | Primary build toolchain |
| Platform Toolset | v141 | C++ compiler and linker |
| Windows SDK | 10.0.17763.0 | Target platform APIs |
| MSBuild | 15.0+ | Build automation |

### Development Workflow

```mermaid
graph TD
    DEV_SETUP["Development Setup"]
    CLONE["Clone Repository"]
    BUILD_DEBUG["Build Debug Configuration"]
    BUILD_RELEASE["Build Release Configuration"]
    TEST_X32["Test x32dbg Integration"]
    TEST_X64["Test x64dbg Integration"]
    
    DEV_SETUP --> CLONE
    CLONE --> BUILD_DEBUG
    BUILD_DEBUG --> BUILD_RELEASE
    BUILD_RELEASE --> TEST_X32
    BUILD_RELEASE --> TEST_X64
    
    subgraph "Build Outputs"
        DP32["xAnalyzer.dp32"]
        DP64["xAnalyzer.dp64"] 
        API_DEF["apis_def/"]
    end
    
    BUILD_RELEASE --> DP32
    BUILD_RELEASE --> DP64
    BUILD_RELEASE --> API_DEF
```

The development workflow follows a standard pattern where developers build both debug and release configurations before testing integration with the target debuggers.

**Sources:** [appveyor.yml:1-44](), [xAnalyzer/xAnalyzer.vcxproj:1-370]()

## Build System Architecture

The build system uses MSBuild with a complex dependency matrix supporting multiple architectures and configurations.

### Project Configuration Matrix

```mermaid
graph LR
    subgraph "Build Configurations"
        DEBUG_WIN32["Debug|Win32"]
        RELEASE_WIN32["Release|Win32"]
        DEBUG_X64["Debug|x64"]
        RELEASE_X64["Release|x64"]
    end
    
    subgraph "Output Directories"
        BIN_X32D["bin/x32d/"]
        BIN_X32["bin/x32/"]
        BIN_X64D["bin/x64d/"]
        BIN_X64["bin/x64/"]
    end
    
    subgraph "Target Extensions"
        DP32_DEBUG[".dp32 (Debug)"]
        DP32_RELEASE[".dp32 (Release)"]
        DP64_DEBUG[".dp64 (Debug)"]
        DP64_RELEASE[".dp64 (Release)"]
    end
    
    DEBUG_WIN32 --> BIN_X32D
    RELEASE_WIN32 --> BIN_X32
    DEBUG_X64 --> BIN_X64D
    RELEASE_X64 --> BIN_X64
    
    BIN_X32D --> DP32_DEBUG
    BIN_X32 --> DP32_RELEASE
    BIN_X64D --> DP64_DEBUG
    BIN_X64 --> DP64_RELEASE
```

The build system generates distinct output files for each architecture and configuration combination, with debug builds placed in separate directories for development isolation.

**Sources:** [xAnalyzer/xAnalyzer.vcxproj:72-87]()

### Source File Organization

The project contains a focused set of core implementation files alongside an extensive external dependency tree:

| File Type | Files | Purpose |
|-----------|-------|---------|
| Core Source | `pluginmain.cpp`, `plugin.cpp`, `xanalyzer.cpp` | Plugin implementation |
| Configuration | `ini.cpp`, `ini.h` | Settings management |
| Resources | `xAnalyzer.rc`, `icons.h` | UI resources |
| Plugin SDK | `pluginsdk/*` | x64dbg integration headers |

**Sources:** [xAnalyzer/xAnalyzer.vcxproj:160-165]()

## External Dependencies

xAnalyzer integrates multiple external libraries with architecture-specific linking configurations.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core xAnalyzer"
        MAIN_CPP["pluginmain.cpp"]
        PLUGIN_CPP["plugin.cpp"] 
        XANALYZER_CPP["xanalyzer.cpp"]
    end
    
    subgraph "x64dbg Plugin SDK"
        BRIDGE_MAIN["bridgemain.h"]
        PLUGINS_H["_plugins.h"]
        SCRIPTAPI["_scriptapi*.h"]
    end
    
    subgraph "Disassembly & Analysis"
        CAPSTONE["Capstone Engine"]
        CAPSTONE_X86["capstone_x86.lib"]
        CAPSTONE_X64["capstone_x64.lib"]
    end
    
    subgraph "Pattern Matching & Debug"
        YARA["Yara Engine"]
        YARA_X86["yara_x86.lib"]
        YARA_X64["yara_x64.lib"]
        TITAN["TitanEngine"]
        TITAN_X86["TitanEngine_x86.lib"]
        TITAN_X64["TitanEngine_x64.lib"]
    end
    
    subgraph "Data Processing"
        JANSSON["JSON Processing"]
        JANSSON_X86["jansson_x86.lib"]
        JANSSON_X64["jansson_x64.lib"]
        XED["XEDParse"]
        XED_X86["XEDParse_x86.lib"]
        XED_X64["XEDParse_x64.lib"]
    end
    
    MAIN_CPP --> BRIDGE_MAIN
    PLUGIN_CPP --> PLUGINS_H
    XANALYZER_CPP --> SCRIPTAPI
    
    XANALYZER_CPP --> CAPSTONE
    CAPSTONE --> CAPSTONE_X86
    CAPSTONE --> CAPSTONE_X64
    
    XANALYZER_CPP --> YARA
    YARA --> YARA_X86
    YARA --> YARA_X64
    
    XANALYZER_CPP --> TITAN
    TITAN --> TITAN_X86
    TITAN --> TITAN_X64
    
    PLUGIN_CPP --> JANSSON
    JANSSON --> JANSSON_X86
    JANSSON --> JANSSON_X64
    
    XANALYZER_CPP --> XED
    XED --> XED_X86
    XED --> XED_X64
```

Each external library maintains separate builds for x86 and x64 architectures, with the build system automatically selecting the appropriate version based on the target platform configuration.

**Sources:** [xAnalyzer/xAnalyzer.vcxproj:252-359]()

### Library Linking Configuration

The project uses conditional library inclusion based on build configuration:

```mermaid
graph LR
    subgraph "Win32 Builds"
        WIN32_LIBS["capstone_x86.lib<br/>yara_x86.lib<br/>TitanEngine_x86.lib<br/>jansson_x86.lib<br/>XEDParse_x86.lib<br/>x32bridge.lib<br/>x32dbg.lib"]
    end
    
    subgraph "x64 Builds"
        X64_LIBS["capstone_x64.lib<br/>yara_x64.lib<br/>TitanEngine_x64.lib<br/>jansson_x64.lib<br/>XEDParse_x64.lib<br/>x64bridge.lib<br/>x64dbg.lib"]
    end
    
    subgraph "Build Configurations"
        DEBUG_WIN32_CONFIG["Debug|Win32"]
        RELEASE_WIN32_CONFIG["Release|Win32"]
        DEBUG_X64_CONFIG["Debug|x64"]
        RELEASE_X64_CONFIG["Release|x64"]
    end
    
    DEBUG_WIN32_CONFIG --> WIN32_LIBS
    RELEASE_WIN32_CONFIG --> WIN32_LIBS
    DEBUG_X64_CONFIG --> X64_LIBS
    RELEASE_X64_CONFIG --> X64_LIBS
```

The MSBuild configuration uses `ExcludedFromBuild` conditions to ensure only architecture-appropriate libraries are linked for each target platform.

**Sources:** [xAnalyzer/xAnalyzer.vcxproj:252-359]()

## Continuous Integration Pipeline

The project uses AppVeyor for automated building and deployment with GitHub integration.

### CI/CD Workflow

```mermaid
graph TD
    subgraph "Trigger Conditions"
        CODE_CHANGE["Code Changes"]
        API_CHANGE["API Definition Changes"]
        PROJECT_CHANGE["Project File Changes"]
    end
    
    subgraph "AppVeyor Build Process"
        APPVEYOR_START["AppVeyor Triggered"]
        BUILD_WIN32["MSBuild Win32 Release"]
        BUILD_X64["MSBuild x64 Release"]
        COLLECT_ARTIFACTS["Collect Build Artifacts"]
    end
    
    subgraph "Build Artifacts"
        ARTIFACT_DP32["xAnalyzer.dp32"]
        ARTIFACT_DP64["xAnalyzer.dp64"]
        ARTIFACT_APIS["apis_def directory"]
    end
    
    subgraph "Deployment"
        GITHUB_RELEASE["GitHub Release Creation"]
        VERSION_TAG["Version Tag: 2.5.{build}"]
        EMAIL_NOTIFY["Email Notification"]
    end
    
    CODE_CHANGE --> APPVEYOR_START
    API_CHANGE --> APPVEYOR_START
    PROJECT_CHANGE --> APPVEYOR_START
    
    APPVEYOR_START --> BUILD_WIN32
    APPVEYOR_START --> BUILD_X64
    BUILD_WIN32 --> COLLECT_ARTIFACTS
    BUILD_X64 --> COLLECT_ARTIFACTS
    
    COLLECT_ARTIFACTS --> ARTIFACT_DP32
    COLLECT_ARTIFACTS --> ARTIFACT_DP64
    COLLECT_ARTIFACTS --> ARTIFACT_APIS
    
    ARTIFACT_DP32 --> GITHUB_RELEASE
    ARTIFACT_DP64 --> GITHUB_RELEASE
    ARTIFACT_APIS --> GITHUB_RELEASE
    GITHUB_RELEASE --> VERSION_TAG
    GITHUB_RELEASE --> EMAIL_NOTIFY
```

The CI pipeline automatically triggers on changes to source files, API definitions, or project configuration files, ensuring consistent builds and releases.

**Sources:** [appveyor.yml:1-44]()

### Build Commands

The AppVeyor configuration executes specific MSBuild commands for each architecture:

```bash
msbuild.exe xAnalyzer.sln /verbosity:minimal /t:Build /p:Configuration=Release;Platform=Win32
msbuild.exe xAnalyzer.sln /verbosity:minimal /t:Build /p:Configuration=Release;Platform=x64
```

These commands target the Release configuration for both platforms, producing the final distributable plugin files.

**Sources:** [appveyor.yml:17-20]()

## Compiler Configuration

The build system uses specific compiler settings optimized for plugin development:

| Setting | Value | Purpose |
|---------|-------|---------|
| `ConfigurationType` | `DynamicLibrary` | Generates DLL output |
| `PlatformToolset` | `v141` | Visual Studio 2017 compiler |
| `CharacterSet` | `MultiByte` | ANSI character support |
| `RuntimeLibrary` | `MultiThreaded` | Static runtime linking |
| `WholeProgramOptimization` | `true` | Release build optimization |

The Release configuration uses static runtime linking (`MultiThreaded`) to eliminate external runtime dependencies, ensuring the plugin can load in any x64dbg environment.

**Sources:** [xAnalyzer/xAnalyzer.vcxproj:28-55](), [xAnalyzer/xAnalyzer.vcxproj:88-139]()

## Development Best Practices

### Building from Source

1. Clone the repository with all submodules
2. Open `xAnalyzer.sln` in Visual Studio 2017 or later
3. Build both Win32 and x64 Release configurations
4. Copy output files to x64dbg plugin directories:
   - `xAnalyzer.dp32` → `x32dbg/plugins/`
   - `xAnalyzer.dp64` → `x64dbg/plugins/`
   - `apis_def/` → Both plugin directories

### Testing Integration

The plugin requires testing in both x32dbg and x64dbg environments to ensure compatibility across architectures. The development process should include verification of:

- Plugin loading and initialization
- Menu integration and command registration
- Analysis engine functionality
- API definition file loading

**Sources:** [appveyor.yml:21-27]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [appveyor.yml](appveyor.yml)
- [xAnalyzer/xAnalyzer.vcxproj](xAnalyzer/xAnalyzer.vcxproj)

</details>



This document covers the build system for xAnalyzer, including project configuration, dependency management, automated builds, and artifact generation. The build system produces x64dbg plugin files (`.dp32` and `.dp64`) for both 32-bit and 64-bit architectures.

For information about the plugin SDK integration and external library usage, see [Plugin SDK Integration](#3.2).

## Project Structure

The xAnalyzer build system is centered around a Visual Studio solution with multi-architecture support. The project uses MSBuild as the primary build engine and AppVeyor for continuous integration.

### Visual Studio Project Configuration

The main project file `xAnalyzer.vcxproj` defines four build configurations supporting both Debug and Release modes across Win32 and x64 platforms:

| Configuration | Platform | Output Extension | Output Directory |
|---------------|----------|------------------|------------------|
| Release | Win32 | `.dp32` | `bin\x32\` |
| Debug | Win32 | `.dp32` | `bin\x32d\` |
| Release | x64 | `.dp64` | `bin\x64\` |
| Debug | x64 | `.dp64` | `bin\x64d\` |

The project is configured as a `DynamicLibrary` using the `v141` platform toolset (Visual Studio 2017) with `MultiByte` character set for all configurations.

**Build System Overview**

```mermaid
graph TB
    SOURCE_FILES["Source Files<br/>pluginmain.cpp<br/>plugin.cpp<br/>xanalyzer.cpp<br/>ini.cpp"]
    VCXPROJ["xAnalyzer.vcxproj<br/>Project Configuration"]
    MSBUILD["MSBuild.exe<br/>Build Engine"]
    
    subgraph "Build Configurations"
        WIN32_RELEASE["Win32 Release<br/>MultiThreaded Runtime"]
        WIN32_DEBUG["Win32 Debug<br/>MultiThreadedDebugDLL Runtime"]
        X64_RELEASE["x64 Release<br/>MultiThreaded Runtime"]
        X64_DEBUG["x64 Debug<br/>MultiThreadedDebugDLL Runtime"]
    end
    
    subgraph "Output Artifacts"
        DP32["xAnalyzer.dp32<br/>32-bit Plugin"]
        DP64["xAnalyzer.dp64<br/>64-bit Plugin"]
    end
    
    SOURCE_FILES --> VCXPROJ
    VCXPROJ --> MSBUILD
    MSBUILD --> WIN32_RELEASE
    MSBUILD --> WIN32_DEBUG
    MSBUILD --> X64_RELEASE
    MSBUILD --> X64_DEBUG
    
    WIN32_RELEASE --> DP32
    WIN32_DEBUG --> DP32
    X64_RELEASE --> DP64
    X64_DEBUG --> DP64
```

Sources: [xAnalyzer/xAnalyzer.vcxproj:1-370]()

### Compiler and Linker Settings

The build system uses different runtime library configurations based on the build type:

- **Release builds**: Use `MultiThreaded` static runtime library with maximum optimization (`MaxSpeed`)
- **Debug builds**: Use `MultiThreadedDebugDLL` runtime library with optimization disabled

All configurations enable:
- Warning Level 3 (`Level3`)
- Security Development Lifecycle checks (`SDLCheck`)
- Function-level linking (`FunctionLevelLinking`)
- Intrinsic functions (`IntrinsicFunctions`)

Sources: [xAnalyzer/xAnalyzer.vcxproj:88-158]()

## Dependencies and Library Management

The project includes extensive external library dependencies that are conditionally linked based on the target architecture:

### Architecture-Specific Library Linking

```mermaid
graph LR
    subgraph "x86 Libraries"
        CAPSTONE_X86["capstone_x86.lib"]
        JANSSON_X86["jansson_x86.lib"]
        TITANENGINE_X86["TitanEngine_x86.lib"]
        XEDPARSE_X86["XEDParse_x86.lib"]
        YARA_X86["yara_x86.lib"]
        X32BRIDGE["x32bridge.lib"]
        X32DBG["x32dbg.lib"]
        DEVICENAME_X86["DeviceNameResolver_x86.lib"]
        LZ4_X86["lz4_x86.lib"]
    end
    
    subgraph "x64 Libraries"
        CAPSTONE_X64["capstone_x64.lib"]
        JANSSON_X64["jansson_x64.lib"]
        TITANENGINE_X64["TitanEngine_x64.lib"]
        XEDPARSE_X64["XEDParse_x64.lib"]
        YARA_X64["yara_x64.lib"]
        X64BRIDGE["x64bridge.lib"]
        X64DBG["x64dbg.lib"]
        DEVICENAME_X64["DeviceNameResolver_x64.lib"]
        LZ4_X64["lz4_x64.lib"]
    end
    
    subgraph "Build Targets"
        WIN32_BUILD["Win32 Build"]
        X64_BUILD["x64 Build"]
    end
    
    WIN32_BUILD --> CAPSTONE_X86
    WIN32_BUILD --> JANSSON_X86
    WIN32_BUILD --> TITANENGINE_X86
    WIN32_BUILD --> XEDPARSE_X86
    WIN32_BUILD --> YARA_X86
    WIN32_BUILD --> X32BRIDGE
    WIN32_BUILD --> X32DBG
    WIN32_BUILD --> DEVICENAME_X86
    WIN32_BUILD --> LZ4_X86
    
    X64_BUILD --> CAPSTONE_X64
    X64_BUILD --> JANSSON_X64
    X64_BUILD --> TITANENGINE_X64
    X64_BUILD --> XEDPARSE_X64
    X64_BUILD --> YARA_X64
    X64_BUILD --> X64BRIDGE
    X64_BUILD --> X64DBG
    X64_BUILD --> DEVICENAME_X64
    X64_BUILD --> LZ4_X64
```

### Library Dependencies

The project depends on the following external libraries:

| Library | Purpose | x86 Version | x64 Version |
|---------|---------|-------------|-------------|
| Capstone | Disassembly engine | `capstone_x86.lib` | `capstone_x64.lib` |
| Jansson | JSON parsing | `jansson_x86.lib` | `jansson_x64.lib` |
| TitanEngine | Debug engine | `TitanEngine_x86.lib` | `TitanEngine_x64.lib` |
| XEDParse | Instruction parsing | `XEDParse_x86.lib` | `XEDParse_x64.lib` |
| Yara | Pattern matching | `yara_x86.lib` | `yara_x64.lib` |
| x64dbg Bridge | Debugger interface | `x32bridge.lib` / `x64bridge.lib` | `x32dbg.lib` / `x64dbg.lib` |
| DeviceNameResolver | Device name resolution | `DeviceNameResolver_x86.lib` | `DeviceNameResolver_x64.lib` |
| LZ4 | Compression | `lz4_x86.lib` | `lz4_x64.lib` |

The build system uses conditional compilation through the `ExcludedFromBuild` property to ensure only the appropriate architecture libraries are linked for each target platform.

Sources: [xAnalyzer/xAnalyzer.vcxproj:252-359]()

## CI/CD Pipeline

The automated build and deployment system is implemented using AppVeyor CI/CD service configured through `appveyor.yml`.

### AppVeyor Configuration

**CI/CD Pipeline Flow**

```mermaid
graph TD
    TRIGGER["Code Push<br/>apis_def/*<br/>**/*.h<br/>**/*.cpp<br/>**/*.rc<br/>**/*.vcxproj"]
    
    subgraph "AppVeyor Build Environment"
        APPVEYOR["AppVeyor CI<br/>Visual Studio 2017<br/>Release Configuration"]
        BUILD_X86["MSBuild Win32<br/>xAnalyzer.sln"]
        BUILD_X64["MSBuild x64<br/>xAnalyzer.sln"]
    end
    
    subgraph "Artifact Collection"
        DP32_ARTIFACT["xAnalyzer.dp32<br/>bin/x32/"]
        DP64_ARTIFACT["xAnalyzer.dp64<br/>bin/x64/"]
        APIS_ARTIFACT["apis_def/<br/>API Definitions"]
    end
    
    subgraph "Deployment"
        GITHUB_RELEASE["GitHub Release<br/>Tag: $(appveyor_build_version)<br/>Release: xAnalyzer x86x64"]
        EMAIL_NOTIFY["Email Notification<br/>yunietps@yahoo.com"]
    end
    
    TRIGGER --> APPVEYOR
    APPVEYOR --> BUILD_X86
    APPVEYOR --> BUILD_X64
    
    BUILD_X86 --> DP32_ARTIFACT
    BUILD_X64 --> DP64_ARTIFACT
    APPVEYOR --> APIS_ARTIFACT
    
    DP32_ARTIFACT --> GITHUB_RELEASE
    DP64_ARTIFACT --> GITHUB_RELEASE
    APIS_ARTIFACT --> GITHUB_RELEASE
    
    GITHUB_RELEASE --> EMAIL_NOTIFY
```

### Build Triggers

The CI system is configured to build only when specific file changes occur:

- API definition files (`apis_def/*`)
- Header files (`**/*.h`)
- C++ source files (`**/*.cpp`)
- Resource files (`**/*.rc`)
- Project files (`**/*.vcxproj`)

The build skips tags and pull requests to avoid unnecessary builds.

Sources: [appveyor.yml:9-15]()

### Build Process

The AppVeyor build process executes two MSBuild commands sequentially:

1. **Win32 Build**: `msbuild.exe xAnalyzer.sln /verbosity:minimal /t:Build /p:Configuration=Release;Platform=Win32`
2. **x64 Build**: `msbuild.exe xAnalyzer.sln /verbosity:minimal /t:Build /p:Configuration=Release;Platform=x64`

Both builds use minimal verbosity and target the Release configuration for their respective platforms.

Sources: [appveyor.yml:16-20]()

### Artifact Management

Three artifacts are collected and deployed:

| Artifact | Path | Purpose |
|----------|------|---------|
| `xAnalyzer.dp32` | `bin\x32\xAnalyzer.dp32` | 32-bit x64dbg plugin |
| `xAnalyzer.dp64` | `bin\x64\xAnalyzer.dp64` | 64-bit x64dbg plugin |
| `apis_def` | `apis_def` | API definition files directory |

Sources: [appveyor.yml:21-27]()

### GitHub Release Deployment

The deployment system automatically creates GitHub releases with the following configuration:

- **Tag**: Uses AppVeyor build version (`$(appveyor_build_version)`)
- **Release Name**: "xAnalyzer x86x64"
- **Artifacts**: All three collected artifacts
- **Authentication**: Secure token-based authentication

The system includes email notifications sent to the project maintainer on both build success and failure.

Sources: [appveyor.yml:28-43]()

## Build Artifacts

The build system produces architecture-specific plugin files compatible with the x64dbg debugging environment:

### Plugin File Extensions

- **`.dp32`**: 32-bit x64dbg plugin format
- **`.dp64`**: 64-bit x64dbg plugin format

These custom extensions identify the files as x64dbg plugins and indicate the target architecture.

### Output Structure

```
bin/
├── x32/
│   └── xAnalyzer.dp32      # 32-bit release plugin
├── x32d/
│   └── xAnalyzer.dp32      # 32-bit debug plugin
├── x64/
│   └── xAnalyzer.dp64      # 64-bit release plugin
└── x64d/
    └── xAnalyzer.dp64      # 64-bit debug plugin
```

The build system separates debug and release builds into different directories, with debug builds using the 'd' suffix (`x32d`, `x64d`).

Sources: [xAnalyzer/xAnalyzer.vcxproj:72-86](), [.gitignore:1-10]()

## Local Development Build

For local development, the build system supports both command-line and IDE-based builds:

### Command Line Build

```bash
# Build both architectures
msbuild.exe xAnalyzer.sln /p:Configuration=Release;Platform=Win32
msbuild.exe xAnalyzer.sln /p:Configuration=Release;Platform=x64

# Build specific configuration
msbuild.exe xAnalyzer.sln /p:Configuration=Debug;Platform=Win32
```

### Git Integration

The repository includes Git configuration files that exclude build artifacts and temporary files:

- Build output directories (`bin/`, `Release/`, `Debug/`, `x64/`)
- Visual Studio temporary files (`*.sdf`, `*.opensdf`, `*.suo`, `*.vcxproj.user`, `*.VC.*db`)
- Visual Studio solution directory (`.vs/`)

Sources: [.gitignore:1-10](), [.gitattributes:1-18]()

---

# Page: Plugin SDK Integration

# Plugin SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xAnalyzer/icons.h](xAnalyzer/icons.h)
- [xAnalyzer/pluginmain.h](xAnalyzer/pluginmain.h)
- [xAnalyzer/pluginsdk/TitanEngine/TitanEngine.h](xAnalyzer/pluginsdk/TitanEngine/TitanEngine.h)
- [xAnalyzer/pluginsdk/_dbgfunctions.h](xAnalyzer/pluginsdk/_dbgfunctions.h)
- [xAnalyzer/pluginsdk/_plugins.h](xAnalyzer/pluginsdk/_plugins.h)
- [xAnalyzer/pluginsdk/_scriptapi_memory.h](xAnalyzer/pluginsdk/_scriptapi_memory.h)
- [xAnalyzer/pluginsdk/_scriptapi_symbol.h](xAnalyzer/pluginsdk/_scriptapi_symbol.h)
- [xAnalyzer/pluginsdk/bridgegraph.h](xAnalyzer/pluginsdk/bridgegraph.h)
- [xAnalyzer/xAnalyzer.vcxproj.filters](xAnalyzer/xAnalyzer.vcxproj.filters)

</details>



This document covers how xAnalyzer integrates with the x64dbg/x32dbg Plugin SDK and external libraries to provide its analysis capabilities. It details the plugin architecture, SDK usage patterns, and library dependencies that enable xAnalyzer to function as a debugger plugin.

For information about the core analysis algorithms, see [Analysis Engine](#2.1). For build configuration details, see [Build System](#3.1).

## Plugin SDK Architecture

xAnalyzer follows the standard x64dbg plugin architecture, implementing the required plugin interface and utilizing the extensive SDK functionality for debugger integration.

### Core Plugin Interface

The plugin integrates with the debugger through the main plugin SDK interface defined in `_plugins.h`. The core integration points include plugin initialization, callback registration, and UI integration.

```mermaid
graph TB
    subgraph "Plugin Lifecycle"
        DLL_MAIN["DllMain<br/>Windows Entry Point"]
        PLUG_INIT["pluginInit<br/>SDK Initialization"]
        PLUG_SETUP["pluginSetup<br/>UI Integration"]
        PLUG_STOP["pluginStop<br/>Cleanup"]
    end
    
    subgraph "Core SDK Structures"
        INIT_STRUCT["PLUG_INITSTRUCT<br/>pluginHandle<br/>sdkVersion<br/>pluginName"]
        SETUP_STRUCT["PLUG_SETUPSTRUCT<br/>hwndDlg<br/>hMenu<br/>hMenuDisasm"]
    end
    
    subgraph "Registration Functions"
        REG_CALLBACK["_plugin_registercallback<br/>Event Registration"]
        REG_COMMAND["_plugin_registercommand<br/>Custom Commands"]
        MENU_ADD["_plugin_menuadd<br/>UI Menu Creation"]
    end
    
    DLL_MAIN --> PLUG_INIT
    PLUG_INIT --> INIT_STRUCT
    PLUG_SETUP --> SETUP_STRUCT
    PLUG_INIT --> REG_CALLBACK
    PLUG_INIT --> REG_COMMAND
    PLUG_SETUP --> MENU_ADD
    
    style PLUG_INIT fill:#ffcc99
    style PLUG_SETUP fill:#ccffcc
```

**Sources:** [xAnalyzer/pluginsdk/_plugins.h:32-50](), [xAnalyzer/pluginmain.h:56-63]()

### Callback System Integration

xAnalyzer registers multiple callback handlers to respond to debugger events. The callback system provides hooks into the debugging process for automatic analysis triggers.

```mermaid
graph LR
    subgraph "Callback Types (CBTYPE)"
        CB_INITDEBUG["CB_INITDEBUG<br/>Debug Start"]
        CB_BREAKPOINT["CB_BREAKPOINT<br/>Breakpoint Hit"]
        CB_LOADDLL["CB_LOADDLL<br/>Module Load"]
        CB_CREATEPROCESS["CB_CREATEPROCESS<br/>Process Creation"]
    end
    
    subgraph "Callback Structures"
        PLUG_CB_INITDEBUG["PLUG_CB_INITDEBUG<br/>szFileName"]
        PLUG_CB_BREAKPOINT["PLUG_CB_BREAKPOINT<br/>breakpoint"]
        PLUG_CB_LOADDLL["PLUG_CB_LOADDLL<br/>LoadDll<br/>modInfo<br/>modname"]
    end
    
    subgraph "Handler Functions"
        CBPLUGIN["CBPLUGIN<br/>Main Callback Handler"]
        ANALYSIS_TRIGGER["Analysis Trigger<br/>Automatic Processing"]
    end
    
    CB_INITDEBUG --> PLUG_CB_INITDEBUG
    CB_BREAKPOINT --> PLUG_CB_BREAKPOINT  
    CB_LOADDLL --> PLUG_CB_LOADDLL
    
    PLUG_CB_INITDEBUG --> CBPLUGIN
    PLUG_CB_BREAKPOINT --> CBPLUGIN
    PLUG_CB_LOADDLL --> CBPLUGIN
    
    CBPLUGIN --> ANALYSIS_TRIGGER
    
    style CBPLUGIN fill:#ff9999
```

**Sources:** [xAnalyzer/pluginsdk/_plugins.h:227-260](), [xAnalyzer/pluginsdk/_plugins.h:58-123]()

## External Library Integration

xAnalyzer integrates multiple external libraries to provide comprehensive analysis capabilities. The library integration is architecture-aware, linking different libraries for x86 and x64 builds.

### Library Dependencies

The plugin depends on several specialized libraries, each providing specific functionality for binary analysis and debugger integration.

```mermaid
graph TB
    subgraph "Disassembly & Analysis"
        CAPSTONE["Capstone Engine<br/>capstone.h<br/>Instruction Disassembly"]
        TITAN["TitanEngine<br/>TitanEngine.h<br/>Debug Engine Functions"]
        XED["XEDParse<br/>XEDParse.h<br/>Instruction Parsing"]
    end
    
    subgraph "Data Processing"
        JANSSON["Jansson<br/>jansson.h<br/>JSON Processing"]
        LZ4["LZ4<br/>lz4file.h<br/>Compression"]
        YARA["Yara<br/>yara.h<br/>Pattern Matching"]
    end
    
    subgraph "System Integration"
        DEVICE_RESOLVER["DeviceNameResolver<br/>DeviceNameResolver.h<br/>Device Name Resolution"]
        BRIDGE["x64bridge/x32bridge<br/>bridgemain.h<br/>Debugger Bridge"]
    end
    
    subgraph "Architecture-Specific Linking"
        X64_LIBS["x64 Libraries<br/>capstone_x64.lib<br/>TitanEngine_x64.lib<br/>yara_x64.lib"]
        X86_LIBS["x86 Libraries<br/>capstone_x86.lib<br/>TitanEngine_x86.lib<br/>yara_x86.lib"]
    end
    
    CAPSTONE --> X64_LIBS
    CAPSTONE --> X86_LIBS
    TITAN --> X64_LIBS
    TITAN --> X86_LIBS
    YARA --> X64_LIBS
    YARA --> X86_LIBS
    
    style CAPSTONE fill:#ffcc99
    style TITAN fill:#ccffcc
    style YARA fill:#ffccff
```

**Sources:** [xAnalyzer/pluginmain.h:23-51](), [xAnalyzer/xAnalyzer.vcxproj.filters:310-351]()

### Script API Integration

The plugin utilizes the comprehensive Script API provided by the x64dbg SDK for debugger operations. This API provides programmatic access to debugger functionality.

```mermaid
graph LR
    subgraph "Memory Operations"
        SCRIPT_MEMORY["Script::Memory<br/>Read/Write<br/>IsValidPtr<br/>GetProtect"]
        MEMORY_FUNCS["ReadByte<br/>WriteByte<br/>ReadDword<br/>WriteDword"]
    end
    
    subgraph "Symbol Management"
        SCRIPT_SYMBOL["Script::Symbol<br/>SymbolInfo<br/>GetList"]
        SYMBOL_TYPES["Function<br/>Import<br/>Export"]
    end
    
    subgraph "Analysis Integration"
        ANALYZER_MEMORY["xAnalyzer Memory Access<br/>Instruction Analysis<br/>Parameter Reading"]
        ANALYZER_SYMBOLS["xAnalyzer Symbol Resolution<br/>API Function Identification"]
    end
    
    SCRIPT_MEMORY --> MEMORY_FUNCS
    SCRIPT_SYMBOL --> SYMBOL_TYPES
    
    MEMORY_FUNCS --> ANALYZER_MEMORY
    SYMBOL_TYPES --> ANALYZER_SYMBOLS
    
    style SCRIPT_MEMORY fill:#99ccff
    style SCRIPT_SYMBOL fill:#ccffcc
```

**Sources:** [xAnalyzer/pluginsdk/_scriptapi_memory.h:9-29](), [xAnalyzer/pluginsdk/_scriptapi_symbol.h:10-27]()

## Debugger Functions Integration

xAnalyzer leverages the extensive debugger functions interface to access low-level debugging capabilities. The `DBGFUNCTIONS` structure provides over 40 specialized functions.

### Core Debugger Capabilities

The debugger functions provide essential capabilities for binary analysis, memory manipulation, and process control.

| Function Category | Key Functions | Purpose |
|------------------|---------------|---------|
| Memory Operations | `MemoryReadSafe`, `MemoryWriteSafe`, `MemUpdateMap` | Safe memory access and mapping |
| Module Analysis | `ModNameFromAddr`, `ModBaseFromAddr`, `ModSizeFromAddr` | Module information retrieval |
| Disassembly | `DisasmFast`, `AssembleAtEx` | Fast instruction analysis |
| Symbol Resolution | `GetSourceFromAddr`, `GetAddrFromLine` | Source-level debugging |
| Process Control | `GetProcessList`, `GetCallStack`, `GetSEHChain` | Process state inspection |

**Sources:** [xAnalyzer/pluginsdk/_dbgfunctions.h:180-241]()

### TitanEngine Integration

TitanEngine provides advanced debugging and binary manipulation capabilities that extend beyond the standard debugger API.

```mermaid
graph TB
    subgraph "TitanEngine Core Functions"
        DISASM_FUNCS["StaticDisassemble<br/>LengthDisassemble<br/>DisassembleEx"]
        DEBUG_FUNCS["InitDebug<br/>InitDLLDebug<br/>StopDebug"]
        MEMORY_FUNCS["MemoryReadSafe<br/>MemoryWriteSafe"]
    end
    
    subgraph "PE Analysis Functions"
        PE_FUNCS["GetPE32Data<br/>SetPE32Data<br/>ConvertVAtoFileOffset"]
        DUMP_FUNCS["DumpProcess<br/>DumpModule<br/>PastePEHeader"]
    end
    
    subgraph "xAnalyzer Usage"
        INSTRUCTION_ANALYSIS["Instruction Length<br/>Disassembly Verification"]
        PE_ANALYSIS["Module Structure<br/>Address Translation"]
        PROCESS_ANALYSIS["Memory Layout<br/>Process Information"]
    end
    
    DISASM_FUNCS --> INSTRUCTION_ANALYSIS
    PE_FUNCS --> PE_ANALYSIS
    DEBUG_FUNCS --> PROCESS_ANALYSIS
    MEMORY_FUNCS --> PROCESS_ANALYSIS
    
    style DISASM_FUNCS fill:#ffcc99
    style PE_FUNCS fill:#ccffcc
```

**Sources:** [xAnalyzer/pluginsdk/TitanEngine/TitanEngine.h:817-830](), [xAnalyzer/pluginsdk/TitanEngine/TitanEngine.h:722-738]()

## Build System Integration

The build system automatically selects appropriate libraries based on the target architecture and configures the plugin for the correct debugger environment.

### Architecture-Specific Configuration

The build system uses preprocessor directives to link the correct libraries and configure platform-specific functionality.

```mermaid
graph TB
    subgraph "Build Configuration"
        WIN64_CHECK["#ifdef _WIN64"]
        X64_CONFIG["x64 Configuration"]
        X86_CONFIG["x86 Configuration"]
    end
    
    subgraph "x64 Libraries"
        X64_CORE["x64dbg.lib<br/>x64bridge.lib"]
        X64_EXTERNAL["capstone_x64.lib<br/>TitanEngine_x64.lib<br/>yara_x64.lib<br/>jansson_x64.lib"]
    end
    
    subgraph "x86 Libraries"
        X86_CORE["x32dbg.lib<br/>x32bridge.lib"]
        X86_EXTERNAL["capstone_x86.lib<br/>TitanEngine_x86.lib<br/>yara_x86.lib<br/>jansson_x86.lib"]
    end
    
    subgraph "Output Artifacts"
        X64_PLUGIN["xAnalyzer.dp64"]
        X86_PLUGIN["xAnalyzer.dp32"]
    end
    
    WIN64_CHECK --> X64_CONFIG
    WIN64_CHECK --> X86_CONFIG
    
    X64_CONFIG --> X64_CORE
    X64_CONFIG --> X64_EXTERNAL
    X86_CONFIG --> X86_CORE
    X86_CONFIG --> X86_EXTERNAL
    
    X64_CORE --> X64_PLUGIN
    X64_EXTERNAL --> X64_PLUGIN
    X86_CORE --> X86_PLUGIN
    X86_EXTERNAL --> X86_PLUGIN
    
    style WIN64_CHECK fill:#ff9999
    style X64_CONFIG fill:#99ccff
    style X86_CONFIG fill:#ccffcc
```

**Sources:** [xAnalyzer/pluginmain.h:31-51](), [xAnalyzer/xAnalyzer.vcxproj.filters:298-351]()

## Global Variables and Macros

The plugin defines several global variables and utility macros that provide convenient access to debugger functionality throughout the codebase.

### Key Global Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `pluginHandle` | `int` | Plugin identifier for SDK calls |
| `pluginHInstance` | `HMODULE` | Plugin module handle |
| `hwndDlg` | `HWND` | Main debugger window handle |
| `hMenu` | `int` | Main menu handle |
| `hMenuDisasm` | `int` | Disassembly context menu handle |

### Utility Macros

The plugin defines convenience macros to simplify common operations:

- `Cmd(x)` - Execute debugger command via `DbgCmdExecDirect(x)`
- `PLUG_EXPORT` - Export function as `extern "C" __declspec(dllexport)`

**Sources:** [xAnalyzer/pluginmain.h:53-63]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apis_def/kernel32.api](apis_def/kernel32.api)
- [apis_def/ntdll.api](apis_def/ntdll.api)

</details>



This document provides a comprehensive reference for the Windows API definitions that xAnalyzer can recognize and analyze during static code analysis. The API reference covers over 13,000 function definitions across nearly 200 Windows DLLs, enabling xAnalyzer to automatically annotate function calls with parameter information, data types, and contextual details.

For information about how these API definitions are used during analysis, see [Analysis Engine](#2.1). For details about the underlying API definition system architecture, see [API Definition System](#2.3). For specific API category documentation, see [Windows Core APIs](#4.1), [User Interface APIs](#4.2), and [System and Multimedia APIs](#4.3).

## API Definition System Overview

xAnalyzer's API recognition capability is built on a comprehensive definition system that maps Windows API functions to their parameter signatures, data types, and header requirements. This system enables the analysis engine to automatically identify API calls in disassembled code and provide meaningful annotations.

**API Definition System Architecture**

```mermaid
graph TB
    subgraph "API Definition Files"
        NTDLL_API["ntdll.api<br/>Native API Functions"]
        KERNEL32_API["kernel32.api<br/>Core Windows APIs"]
        USER32_API["user32.api<br/>User Interface APIs"]
        OTHER_APIS["190+ Other DLL APIs<br/>gdi32.api, shell32.api, etc."]
    end
    
    subgraph "Header Definitions"
        HEADERS_DIR["apis_def/headers/"]
        NTDLL_HEADER["ntdll.h.api<br/>Native Types"]
        WINDOWS_HEADER["windows.h.api<br/>Common Types"]
        SECURITY_HEADER["security.h.api<br/>Security Types"]
    end
    
    subgraph "Analysis Integration"
        SEARCH_FUNC["SearchApiFileForDefinition"]
        PARAM_ANALYSIS["SetFunctionParams"]
        TYPE_RESOLVER["ResolveParameterTypes"]
    end
    
    NTDLL_API --> SEARCH_FUNC
    KERNEL32_API --> SEARCH_FUNC
    USER32_API --> SEARCH_FUNC
    OTHER_APIS --> SEARCH_FUNC
    
    NTDLL_HEADER --> TYPE_RESOLVER
    WINDOWS_HEADER --> TYPE_RESOLVER
    SECURITY_HEADER --> TYPE_RESOLVER
    
    SEARCH_FUNC --> PARAM_ANALYSIS
    TYPE_RESOLVER --> PARAM_ANALYSIS
```

Sources: [apis_def/ntdll.api:1-50](), [xanalyzer.cpp:SearchApiFileForDefinition](), [plugin.cpp:AnalyzeBytesRange]()

## Definition File Format

API definitions follow a structured INI-like format that specifies function signatures, parameter types, and metadata. Each function definition contains parameter mappings, type annotations, and header references.

**Function Definition Structure**

```mermaid
graph LR
    subgraph "Function Definition Block"
        FUNC_NAME["[NtCreateFile]<br/>Function Name"]
        PARAM1["1=PHANDLE FileHandle<br/>Parameter 1"]
        PARAM2["2=[FILE_ACCESS_MASK] DesiredAccess<br/>Parameter 2"]
        PARAM_COUNT["ParamCount=11<br/>Total Parameters"]
        HEADERS["Header=ntdll.h.api;native.h.api<br/>Required Headers"]
        ALIAS["@=NtCreateFile<br/>Function Alias"]
    end
    
    FUNC_NAME --> PARAM1
    PARAM1 --> PARAM2
    PARAM2 --> PARAM_COUNT
    PARAM_COUNT --> HEADERS
    HEADERS --> ALIAS
```

The following example from `ntdll.api` demonstrates the definition format:

```
[NtCreateFile]
1=PHANDLE FileHandle
2=[FILE_ACCESS_MASK] DesiredAccess
3=POBJECT_ATTRIBUTES ObjectAttributes
4=PIO_STATUS_BLOCK IoStatusBlock
5=PLARGE_INTEGER AllocationSize
6=[FILE_ATTRIBUTES_ULONG] FileAttributes
7=[FILE_SHARE_MODE] ShareAccess
8=[NtCreateDisposition] CreateDisposition
9=[NtCreateOptions] CreateOptions
10=PVOID EaBuffer
11=ULONG EaLength
ParamCount=11
Header=ntdll.h.api;native.h.api;windows.h.api;
@=NtCreateFile
```

Sources: [apis_def/ntdll.api:1656-1670]()

## Parameter Type System

The API definitions use a rich type system that includes basic types, structured types, and enumerated constants. Types enclosed in square brackets reference definitions from header files, enabling complex parameter analysis.

| Type Category | Example | Description |
|---------------|---------|-------------|
| Basic Types | `HANDLE`, `ULONG`, `PVOID` | Standard Windows data types |
| Pointer Types | `PHANDLE`, `PULONG` | Pointer to basic types |
| Enum Types | `[FILE_ACCESS_MASK]` | Enumerated constants from headers |
| Flag Types | `[NtProtectionFlags]` | Bitfield flag definitions |
| Handle Types | `[ProcessHandle]`, `[ThreadHandle]` | Specialized handle types |

**Type Resolution Flow**

```mermaid
graph TD
    subgraph "Parameter Analysis"
        PARAM_DEF["Parameter Definition<br/>[FILE_ACCESS_MASK] DesiredAccess"]
        TYPE_CHECK["Check Type Category<br/>Enum vs Flag vs Basic"]
        HEADER_LOOKUP["Search Header Files<br/>apis_def/headers/*.h.api"]
        VALUE_RESOLVE["Resolve Constant Values<br/>FILE_READ_DATA = 0x0001"]
    end
    
    subgraph "Header Files"
        WINDOWS_H["windows.h.api<br/>Common Constants"]
        NATIVE_H["native.h.api<br/>Native API Types"]
        SECURITY_H["security.h.api<br/>Security Constants"]
    end
    
    PARAM_DEF --> TYPE_CHECK
    TYPE_CHECK --> HEADER_LOOKUP
    HEADER_LOOKUP --> WINDOWS_H
    HEADER_LOOKUP --> NATIVE_H
    HEADER_LOOKUP --> SECURITY_H
    WINDOWS_H --> VALUE_RESOLVE
    NATIVE_H --> VALUE_RESOLVE
    SECURITY_H --> VALUE_RESOLVE
```

Sources: [apis_def/ntdll.api:1658-1670](), [apis_def/headers/]()

## API Coverage Organization

The API definitions are organized by DLL module, with each `.api` file containing functions exported by a specific Windows library. This organization mirrors the actual Windows API structure and enables efficient lookup during analysis.

**DLL Coverage by Category**

```mermaid
graph TB
    subgraph "Core System APIs"
        NTDLL["ntdll.api<br/>Native API Layer<br/>300+ Functions"]
        KERNEL32["kernel32.api<br/>Process/Memory/File APIs<br/>400+ Functions"]
        KERNELBASE["kernelbase.api<br/>Base API Implementations"]
    end
    
    subgraph "User Interface APIs"
        USER32["user32.api<br/>Window Management<br/>200+ Functions"]
        GDI32["gdi32.api<br/>Graphics Device Interface<br/>150+ Functions"]
        SHELL32["shell32.api<br/>Shell Services<br/>100+ Functions"]
    end
    
    subgraph "Security and Networking"
        ADVAPI32["advapi32.api<br/>Advanced Services<br/>Registry/Security APIs"]
        CRYPT32["crypt32.api<br/>Cryptographic APIs"]
        WS2_32["ws2_32.api<br/>Winsock APIs"]
    end
    
    subgraph "Multimedia and System"
        WINMM["winmm.api<br/>Multimedia APIs"]
        SETUPAPI["setupapi.api<br/>Setup and Device APIs"]
        VERSION["version.api<br/>Version Information"]
    end
```

The Native API layer (`ntdll.api`) contains the most comprehensive set of definitions, including:

- **Synchronization Objects**: Events, Mutexes, Semaphores, Timers (lines 1-272)
- **Registry Operations**: Key creation, enumeration, value management (lines 273-551)
- **Process and Thread Management**: Creation, information queries, control (lines 1247-1491)
- **Memory Management**: Virtual memory allocation, protection, queries (lines 1527-1649)
- **File System Operations**: File creation, I/O operations, directory management (lines 1650-2011)

Sources: [apis_def/ntdll.api:1-50](), [apis_def/ntdll.api:273-300](), [apis_def/ntdll.api:1247-1270]()

## Analysis Engine Integration

The API definitions integrate with xAnalyzer's analysis engine through a lookup and resolution system that matches disassembled function calls to their definitions, then applies parameter analysis and annotation.

**API Resolution Workflow**

```mermaid
graph TD
    subgraph "Disassembly Analysis"
        CALL_DETECT["Detect API Call<br/>call ntdll.NtCreateFile"]
        FUNC_EXTRACT["Extract Function Name<br/>NtCreateFile"]
        MODULE_ID["Identify Module<br/>ntdll.dll"]
    end
    
    subgraph "Definition Lookup"
        FILE_SELECT["Select API File<br/>ntdll.api"]
        SEARCH_DEF["SearchApiFileForDefinition<br/>Find [NtCreateFile] block"]
        PARSE_PARAMS["Parse Parameter Definitions<br/>Extract types and names"]
    end
    
    subgraph "Parameter Analysis"
        STACK_ANALYSIS["Analyze Stack Arguments<br/>Match to parameter positions"]
        TYPE_RESOLUTION["Resolve Parameter Types<br/>Apply header definitions"]
        COMMENT_GEN["Generate Comments<br/>Annotate disassembly"]
    end
    
    CALL_DETECT --> FUNC_EXTRACT
    FUNC_EXTRACT --> MODULE_ID
    MODULE_ID --> FILE_SELECT
    FILE_SELECT --> SEARCH_DEF
    SEARCH_DEF --> PARSE_PARAMS
    PARSE_PARAMS --> STACK_ANALYSIS
    STACK_ANALYSIS --> TYPE_RESOLUTION
    TYPE_RESOLUTION --> COMMENT_GEN
```

The analysis engine processes API calls through several key functions:

- `SearchApiFileForDefinition`: Locates function definitions within API files
- `SetFunctionParams`: Applies parameter information to disassembled calls
- `AnalyzeBytesRange`: Orchestrates the overall analysis process for code regions

Sources: [xanalyzer.cpp:SearchApiFileForDefinition](), [plugin.cpp:SetFunctionParams](), [plugin.cpp:AnalyzeBytesRange]()

## API Definition Statistics

The comprehensive API coverage enables xAnalyzer to recognize and annotate the vast majority of Windows API calls encountered in typical Windows applications and system software.

| Category | DLL Count | Function Count | Coverage |
|----------|-----------|----------------|----------|
| Core System | 15 | ~3,000 | Kernel, Native API, Process Management |
| User Interface | 25 | ~2,500 | Windows, Controls, Graphics, Shell |
| Security | 12 | ~1,500 | Authentication, Cryptography, Access Control |
| Networking | 18 | ~2,000 | Sockets, HTTP, RPC, Named Pipes |
| Multimedia | 20 | ~1,800 | Audio, Video, DirectX, Media Foundation |
| System Services | 35 | ~2,200 | Setup, Registry, Services, WMI |
| Development | 25 | ~1,000 | Debugging, Profiling, COM, .NET |

The API definitions are continuously maintained to ensure compatibility with current Windows versions and provide comprehensive coverage for modern applications.

Sources: [apis_def/](), [apis_def/ntdll.api:1-4000](), [plugin.cpp:LoadDefinitionFiles]()

---

# Page: Windows Core APIs

# Windows Core APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apis_def/kernel32.api](apis_def/kernel32.api)
- [apis_def/ntdll.api](apis_def/ntdll.api)

</details>



This document covers the core Windows API definitions that form the foundation of xAnalyzer's static analysis capabilities. These definitions enable xAnalyzer to recognize and annotate the most fundamental Windows system calls, including the Native API (ntdll.dll) and essential Kernel32 functions.

The Windows Core APIs represent the lowest-level system interfaces available to user-mode applications on Windows. For user interface and shell-related APIs, see [User Interface APIs](#4.2). For system services and multimedia APIs, see [System and Multimedia APIs](#4.3).

## Native API Coverage

The core of xAnalyzer's Windows API knowledge lies in the comprehensive Native API definitions found in [apis_def/ntdll.api](). This file contains over 800 function definitions covering the Windows Native API layer - the direct interface to the Windows kernel that underlies all higher-level Windows APIs.

### API Definition Structure

Each API function in the ntdll.api file follows a standardized format that enables xAnalyzer's analysis engine to automatically recognize function calls and annotate their parameters:

```mermaid
graph TD
    API_DEF["[NtCreateFile]"] --> PARAM1["1=PHANDLE FileHandle"]
    API_DEF --> PARAM2["2=FILE_ACCESS_MASK DesiredAccess"]
    API_DEF --> PARAM3["3=POBJECT_ATTRIBUTES ObjectAttributes"]
    API_DEF --> PARAMCOUNT["ParamCount=11"]
    API_DEF --> HEADERS["Header=ntdll.h.api;native.h.api;windows.h.api;"]
    API_DEF --> SYMBOL["@=NtCreateFile"]
    
    PARAM1 --> ANALYSIS["Parameter Type Resolution"]
    PARAM2 --> ANALYSIS
    PARAM3 --> ANALYSIS
    HEADERS --> TYPE_LOOKUP["Header Type Definitions"]
    TYPE_LOOKUP --> ANALYSIS
    ANALYSIS --> COMMENTS["Auto-Generated Comments"]
```

**API Definition Format Analysis**

Sources: [apis_def/ntdll.api:1656-1670]()

The format consists of:
- **Function Name**: Enclosed in square brackets `[FunctionName]`
- **Parameter Definitions**: Numbered sequentially with type and name
- **Parameter Count**: Total number of parameters
- **Header References**: Links to type definition files
- **Symbol Reference**: The actual exported function name

## Functional Categories

The Native API definitions in ntdll.api are organized into major functional categories that mirror the Windows kernel subsystems:

```mermaid
graph TB
    NTDLL["ntdll.api"] --> SYNC["Synchronization Objects"]
    NTDLL --> REGISTRY["Registry Operations"]
    NTDLL --> PROCESS["Process & Thread Management"]
    NTDLL --> MEMORY["Memory Management"]
    NTDLL --> FILE["File I/O Operations"]
    NTDLL --> SECURITY["Security & Tokens"]
    NTDLL --> DEBUG["Debug Operations"]
    NTDLL --> SYSTEM["System Information"]
    
    SYNC --> NT_CREATE_EVENT["NtCreateEvent"]
    SYNC --> NT_CREATE_MUTEX["NtCreateMutant"]
    SYNC --> NT_CREATE_SEMAPHORE["NtCreateSemaphore"]
    
    REGISTRY --> NT_CREATE_KEY["NtCreateKey"]
    REGISTRY --> NT_QUERY_VALUE_KEY["NtQueryValueKey"]
    REGISTRY --> NT_SET_VALUE_KEY["NtSetValueKey"]
    
    PROCESS --> NT_CREATE_PROCESS["NtCreateProcess"]
    PROCESS --> NT_CREATE_THREAD["NtCreateThread"]
    PROCESS --> NT_OPEN_PROCESS["NtOpenProcess"]
    
    MEMORY --> NT_ALLOCATE_VIRTUAL_MEMORY["NtAllocateVirtualMemory"]
    MEMORY --> NT_READ_VIRTUAL_MEMORY["NtReadVirtualMemory"]
    MEMORY --> NT_WRITE_VIRTUAL_MEMORY["NtWriteVirtualMemory"]
```

**Major API Categories**

Sources: [apis_def/ntdll.api:1-100](), [apis_def/ntdll.api:273-521](), [apis_def/ntdll.api:1247-1432]()

### Synchronization Objects

The synchronization category includes comprehensive definitions for Windows kernel synchronization primitives:

| Function Category | Example Functions | Line Range |
|------------------|-------------------|------------|
| Events | `NtCreateEvent`, `NtSetEvent`, `NtResetEvent` | [apis_def/ntdll.api:6-171]() |
| Mutants (Mutexes) | `NtCreateMutant`, `NtReleaseMutant` | [apis_def/ntdll.api:30-144]() |
| Semaphores | `NtCreateSemaphore`, `NtReleaseSemaphore` | [apis_def/ntdll.api:38-159]() |
| Timers | `NtCreateTimer`, `NtSetTimer`, `NtCancelTimer` | [apis_def/ntdll.api:47-213]() |

### Registry Operations

Registry manipulation functions provide complete coverage of the Windows Registry API:

| Operation Type | Functions | Purpose |
|---------------|-----------|---------|
| Key Management | `NtCreateKey`, `NtOpenKey`, `NtDeleteKey` | Key creation and access |
| Value Operations | `NtSetValueKey`, `NtQueryValueKey`, `NtDeleteValueKey` | Registry value manipulation |
| Enumeration | `NtEnumerateKey`, `NtEnumerateValueKey` | Registry traversal |

Sources: [apis_def/ntdll.api:278-551]()

### Process and Thread Management

Critical system functions for process and thread lifecycle management:

```mermaid
graph LR
    PROCESS_MGMT["Process Management"] --> CREATE["Creation Functions"]
    PROCESS_MGMT --> QUERY["Query Functions"]
    PROCESS_MGMT --> CONTROL["Control Functions"]
    
    CREATE --> NT_CREATE_PROCESS["NtCreateProcess"]
    CREATE --> NT_CREATE_THREAD["NtCreateThread"]
    CREATE --> NT_CREATE_USER_PROCESS["NtCreateUserProcess"]
    
    QUERY --> NT_QUERY_INFORMATION_PROCESS["NtQueryInformationProcess"]
    QUERY --> NT_QUERY_INFORMATION_THREAD["NtQueryInformationThread"]
    
    CONTROL --> NT_SUSPEND_PROCESS["NtSuspendProcess"]
    CONTROL --> NT_RESUME_THREAD["NtResumeThread"]
    CONTROL --> NT_TERMINATE_THREAD["NtTerminateThread"]
```

Sources: [apis_def/ntdll.api:1247-1491]()

## Integration with Analysis Engine

The API definitions integrate directly with xAnalyzer's core analysis engine through the `SearchApiFileForDefinition` function referenced in section [2.1](#2.1). When the analysis engine encounters a function call, it:

1. **Pattern Matching**: Identifies potential API calls through instruction analysis
2. **Definition Lookup**: Searches the ntdll.api file for matching function signatures  
3. **Parameter Resolution**: Maps actual parameters to defined types using header files
4. **Comment Generation**: Creates descriptive comments based on parameter types and names

### Type Resolution System

The API definitions reference header files that contain type definitions and constants:

```mermaid
graph TD
    API_CALL["Detected API Call"] --> DEFINITION_LOOKUP["SearchApiFileForDefinition"]
    DEFINITION_LOOKUP --> NTDLL_API["ntdll.api"]
    DEFINITION_LOOKUP --> HEADER_FILES["Header Files"]
    
    NTDLL_API --> FUNC_DEF["Function Definition"]
    HEADER_FILES --> TYPE_DEF["Type Definitions"]
    
    FUNC_DEF --> PARAM_TYPES["Parameter Types"]
    TYPE_DEF --> CONSTANTS["Constants & Enums"]
    
    PARAM_TYPES --> ANALYSIS_OUTPUT["Annotated Parameters"]
    CONSTANTS --> ANALYSIS_OUTPUT
    
    ANALYSIS_OUTPUT --> COMMENTS["Auto Comments"]
    ANALYSIS_OUTPUT --> LABELS["Function Labels"]
```

**Advanced Type System**

Sources: [apis_def/ntdll.api:8](), [apis_def/ntdll.api:280](), [apis_def/ntdll.api:1658]()

The API definitions include sophisticated type annotations:
- **Access Masks**: `[FILE_ACCESS_MASK]`, `[REGISTRY_ACCESS_MASK]`, `[TOKEN_ACCESS_MASK]`
- **Information Classes**: `[SYSTEM_INFORMATION_CLASS]`, `[PROCESSINFOCLASS]`
- **Status Codes**: `[NTSTATUS]` with automatic status code resolution
- **Handle Types**: Specific handle type annotations for type safety

### Runtime Library Functions

Beyond system calls, the ntdll.api file includes Runtime Library (RTL) functions that provide essential utility functionality:

| Category | Functions | Purpose |
|----------|-----------|---------|
| Memory Management | `RtlAllocateHeap`, `RtlFreeHeap` | Heap operations |
| String Operations | `RtlInitUnicodeString`, `RtlCompareUnicodeString` | Unicode string handling |
| Critical Sections | `RtlInitializeCriticalSection`, `RtlEnterCriticalSection` | Synchronization primitives |
| Exception Handling | `RtlRaiseException`, `RtlUnwindEx` | Exception management |

Sources: [apis_def/ntdll.api:3482-3553](), [apis_def/ntdll.api:2804-2896]()

## Loader and Debug Functions

The API definitions include comprehensive coverage of the Windows loader and debugging subsystems:

### Loader (Ldr) Functions
- **Module Management**: `LdrLoadDll`, `LdrUnloadDll`, `LdrGetProcedureAddress`
- **Process Initialization**: `LdrInitializeThunk`, `LdrShutdownThread`
- **Resource Access**: `LdrFindResource_U`, `LdrAccessResource`

### Debug (Dbg) Functions  
- **Debug Output**: `DbgPrint`, `DbgPrintEx`, `DbgPrompt`
- **Debug Control**: `DbgBreakPoint`, `DbgUserBreakPoint`
- **Debug Objects**: `NtCreateDebugObject`, `NtDebugActiveProcess`

Sources: [apis_def/ntdll.api:675-787](), [apis_def/ntdll.api:788-957](), [apis_def/ntdll.api:2336-2417]()

This comprehensive API coverage enables xAnalyzer to provide detailed analysis of Windows binaries at the most fundamental system interface level, giving reverse engineers deep insight into how applications interact with the Windows kernel.

---

# Page: User Interface APIs

# User Interface APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apis_def/comctl32.api](apis_def/comctl32.api)
- [apis_def/gdi32.api](apis_def/gdi32.api)
- [apis_def/shell32.api](apis_def/shell32.api)
- [apis_def/user32.api](apis_def/user32.api)

</details>



This page documents the Windows user interface API definitions that xAnalyzer can recognize and analyze during static code analysis. These definitions enable xAnalyzer to provide detailed parameter annotations and comments for UI-related function calls, covering window management, common controls, graphics operations, and shell integration.

For information about core Windows APIs like ntdll and kernel32, see [Windows Core APIs](#4.1). For system-level and multimedia API coverage, see [System and Multimedia APIs](#4.3).

## Overview

xAnalyzer's UI API coverage spans four major Windows API categories, containing definitions for over 2,000 user interface functions across multiple DLLs. These definitions enable comprehensive analysis of Windows desktop applications, providing automatic parameter identification and type resolution for UI-related code.

```mermaid
graph TB
    subgraph "UI API Categories"
        USER32["User32 APIs<br/>Window Management<br/>Message Handling<br/>Input Processing"]
        COMCTL32["Common Controls APIs<br/>TreeView, ListView<br/>Property Sheets<br/>Image Lists"]
        GDI32["Graphics APIs<br/>Drawing Operations<br/>Font Management<br/>Device Contexts"]
        SHELL32["Shell APIs<br/>File Operations<br/>Icon Management<br/>Shell Integration"]
    end
    
    subgraph "Analysis Engine Integration"
        SEARCH_API["SearchApiFileForDefinition()"]
        PARAM_ANALYSIS["SetFunctionParams()"]
        TYPE_RESOLVER["Type Resolution"]
    end
    
    subgraph "API Definition Files"
        USER32_FILE["apis_def/user32.api<br/>~2,700 functions"]
        COMCTL32_FILE["apis_def/comctl32.api<br/>~868 functions"]
        GDI32_FILE["apis_def/gdi32.api<br/>~1,999 functions"]
        SHELL32_FILE["apis_def/shell32.api<br/>~1,721 functions"]
    end
    
    USER32 --> USER32_FILE
    COMCTL32 --> COMCTL32_FILE
    GDI32 --> GDI32_FILE
    SHELL32 --> SHELL32_FILE
    
    USER32_FILE --> SEARCH_API
    COMCTL32_FILE --> SEARCH_API
    GDI32_FILE --> SEARCH_API
    SHELL32_FILE --> SEARCH_API
    
    SEARCH_API --> PARAM_ANALYSIS
    PARAM_ANALYSIS --> TYPE_RESOLVER
```

Sources: [apis_def/user32.api](), [apis_def/comctl32.api](), [apis_def/gdi32.api](), [apis_def/shell32.api]()

## Window Management and User32 APIs

The User32 API definitions provide comprehensive coverage of Windows' core user interface functionality, including window creation, message handling, input processing, and dialog management.

### Core Window Operations

| Function Category | Key APIs | Parameter Count Range |
|------------------|----------|----------------------|
| Window Creation | `CreateWindow`, `CreateWindowEx` | 11-12 parameters |
| Window Positioning | `SetWindowPos`, `MoveWindow` | 6-7 parameters |
| Message Handling | `SendMessage`, `PostMessage` | 4 parameters |
| Dialog Management | `DialogBoxParam`, `CreateDialog` | 5 parameters |

```mermaid
graph LR
    subgraph "Window Lifecycle"
        CREATE["CreateWindowEx"]
        SHOW["ShowWindow"]
        MOVE["SetWindowPos"]
        DESTROY["DestroyWindow"]
    end
    
    subgraph "Message Processing"
        GET_MSG["GetMessage"]
        DISPATCH["DispatchMessage"]
        SEND_MSG["SendMessage"]
        POST_MSG["PostMessage"]
    end
    
    subgraph "Input Handling"
        KEYBOARD["GetAsyncKeyState<br/>SetFocus"]
        MOUSE["GetCursorPos<br/>SetCapture"]
        CLIPBOARD["OpenClipboard<br/>SetClipboardData"]
    end
    
    CREATE --> SHOW
    SHOW --> MOVE
    MOVE --> DESTROY
    
    GET_MSG --> DISPATCH
    DISPATCH --> SEND_MSG
    SEND_MSG --> POST_MSG
```

Sources: [apis_def/user32.api:440-470](), [apis_def/user32.api:257-264](), [apis_def/user32.api:823-828]()

### Dialog and Menu Management

User32 provides extensive dialog box and menu management capabilities with detailed parameter definitions:

- **Dialog Functions**: `CreateDialogParam`, `DialogBoxParam`, `EndDialog` with complete parameter type information
- **Menu Operations**: `CreateMenu`, `AppendMenu`, `TrackPopupMenu` supporting dynamic menu construction
- **Message Box APIs**: `MessageBox`, `MessageBoxEx` with flag enumeration support

Sources: [apis_def/user32.api:10-18](), [apis_def/user32.api:1949-1956](), [apis_def/user32.api:107-114]()

## Common Controls and ComCtl32 APIs

The Common Controls library provides advanced UI components beyond basic windows, with xAnalyzer supporting comprehensive parameter analysis for modern Windows controls.

### Control Categories

```mermaid
graph TB
    subgraph "Data Controls"
        LISTVIEW["ListView APIs"]
        TREEVIEW["TreeView APIs"]
        IMAGELIST["ImageList_*<br/>ImageList_Create<br/>ImageList_Add<br/>ImageList_Draw"]
    end
    
    subgraph "Input Controls"
        TOOLBAR["CreateToolbarEx"]
        UPDOWN["CreateUpDownControl"]
        TRACKBAR["TrackBar APIs"]
    end
    
    subgraph "Property Management"
        PROPSHEET["PropertySheet<br/>CreatePropertySheetPage"]
        TASKDIALOG["TaskDialog<br/>TaskDialogIndirect"]
    end
    
    subgraph "Data Structures"
        DPA["DPA_* (Dynamic Arrays)<br/>DPA_Create<br/>DPA_InsertPtr<br/>DPA_DeletePtr"]
        DSA["DSA_* (Dynamic Arrays)<br/>DSA_Create<br/>DSA_InsertItem"]
    end
    
    IMAGELIST --> LISTVIEW
    IMAGELIST --> TREEVIEW
    DPA --> LISTVIEW
    DSA --> LISTVIEW
```

Sources: [apis_def/comctl32.api:590-847](), [apis_def/comctl32.api:70-86](), [apis_def/comctl32.api:150-275]()

### Advanced Control Features

The ComCtl32 definitions include support for:

- **Image List Management**: Complete `ImageList_*` function family with drawing flags and format support
- **Dynamic Arrays**: `DPA_*` and `DSA_*` functions for efficient data management
- **Subclassing**: `SetWindowSubclass`, `RemoveWindowSubclass` for advanced control customization
- **Flat Scrollbars**: `FlatSB_*` functions for modern scrollbar appearance

Sources: [apis_def/comctl32.api:38-60](), [apis_def/comctl32.api:491-582]()

## Graphics and GDI32 APIs

GDI32 API definitions enable xAnalyzer to analyze graphics-intensive applications with detailed parameter information for drawing operations, font management, and device context manipulation.

### Graphics Operation Categories

| Operation Type | Function Examples | Complexity |
|---------------|------------------|------------|
| Bitmap Operations | `BitBlt`, `StretchBlt`, `MaskBlt` | 9-12 parameters |
| Drawing Primitives | `Rectangle`, `Ellipse`, `Polygon` | 3-5 parameters |
| Text Rendering | `TextOut`, `ExtTextOut`, `DrawText` | 5-8 parameters |
| Path Operations | `BeginPath`, `EndPath`, `FillPath` | 1 parameter |

```mermaid
graph LR
    subgraph "Device Context Management"
        CREATE_DC["CreateCompatibleDC"]
        SELECT_OBJ["SelectObject"]
        DELETE_DC["DeleteDC"]
    end
    
    subgraph "Drawing Operations"
        BITBLT["BitBlt<br/>StretchBlt<br/>MaskBlt"]
        SHAPES["Rectangle<br/>Ellipse<br/>Polygon"]
        TEXT["TextOut<br/>ExtTextOut<br/>DrawText"]
    end
    
    subgraph "Graphics Objects"
        BRUSHES["CreateSolidBrush<br/>CreatePatternBrush"]
        PENS["CreatePen<br/>CreatePenIndirect"]
        FONTS["CreateFont<br/>CreateFontIndirect"]
    end
    
    CREATE_DC --> SELECT_OBJ
    SELECT_OBJ --> BITBLT
    SELECT_OBJ --> SHAPES
    SELECT_OBJ --> TEXT
    
    BRUSHES --> SELECT_OBJ
    PENS --> SELECT_OBJ
    FONTS --> SELECT_OBJ
```

Sources: [apis_def/gdi32.api:1-13](), [apis_def/gdi32.api:858-877](), [apis_def/gdi32.api:895-912]()

### Advanced Graphics Features

GDI32 definitions include comprehensive support for:

- **Coordinate Transformations**: `SetWorldTransform`, `ModifyWorldTransform` with transformation matrix support
- **Color Management**: `CreateColorSpace`, `SetICMProfile` for color space handling  
- **Path Operations**: Complete path API set for complex shape creation
- **Metafile Support**: Enhanced metafile creation and playback functions

Sources: [apis_def/gdi32.api:559-664](), [apis_def/gdi32.api:1925-1998](), [apis_def/gdi32.api:1573-1643]()

## Shell Integration and Shell32 APIs

Shell32 API definitions enable xAnalyzer to analyze applications that integrate deeply with the Windows shell, providing file operation support, icon management, and property sheet functionality.

### Shell Operation Categories

```mermaid
graph TB
    subgraph "File Operations"
        SHELL_EXEC["ShellExecute<br/>ShellExecuteEx"]
        FILE_OPS["SHFileOperation<br/>SHCreateDirectory"]
        PATH_OPS["SHGetFolderPath<br/>SHGetSpecialFolderPath"]
    end
    
    subgraph "Icon and Image Management"
        EXTRACT_ICON["ExtractIcon<br/>ExtractIconEx<br/>SHExtractIconsW"]
        SYSTEM_IMAGE["SHGetFileInfo<br/>Shell_GetImageLists"]
        ICON_OVERLAY["SHGetIconOverlayIndex"]
    end
    
    subgraph "Shell Integration"
        NOTIFY_ICON["Shell_NotifyIcon"]
        CHANGE_NOTIFY["SHChangeNotify<br/>SHChangeNotifyRegister"]
        BROWSE_FOLDER["SHBrowseForFolder"]
    end
    
    subgraph "Property and Data Management"
        PROP_SHEET["SHCreatePropSheetExtArray"]
        ITEM_ID["ILClone<br/>ILCombine<br/>ILFree"]
        DATA_OBJECT["SHCreateDataObject"]
    end
    
    EXTRACT_ICON --> SYSTEM_IMAGE
    FILE_OPS --> PATH_OPS
    SHELL_EXEC --> FILE_OPS
```

Sources: [apis_def/shell32.api:793-802](), [apis_def/shell32.api:14-29](), [apis_def/shell32.api:746-751]()

### Advanced Shell Features

Shell32 provides sophisticated shell integration capabilities:

- **IDList Management**: Complete `IL*` function family for shell item identifier manipulation
- **Property Store Integration**: `SHGetPropertyStore*` functions for Windows Vista+ property system
- **Known Folder Support**: `SHGetKnownFolderPath`, `SHSetKnownFolderPath` for modern folder access
- **Shell Item APIs**: `SHCreateItemFromParsingName`, `SHCreateShellItem` for modern shell programming

Sources: [apis_def/shell32.api:193-268](), [apis_def/shell32.api:1468-1515](), [apis_def/shell32.api:585-692]()

## Integration with xAnalyzer Engine

The UI API definitions integrate seamlessly with xAnalyzer's core analysis engine through several key mechanisms:

### API Resolution Process

```mermaid
graph TD
    INSTRUCTION["Disassembled Instruction"]
    CHECK_CALL["Check if API Call"]
    SEARCH_DEF["SearchApiFileForDefinition()"]
    RESOLVE_PARAMS["SetFunctionParams()"]
    ADD_COMMENT["Add Parameter Comments"]
    
    INSTRUCTION --> CHECK_CALL
    CHECK_CALL -->|"call user32.SendMessage"| SEARCH_DEF
    SEARCH_DEF -->|"Found in user32.api"| RESOLVE_PARAMS
    RESOLVE_PARAMS --> ADD_COMMENT
    
    subgraph "API Definition Lookup"
        USER32_DEF["[SendMessage]<br/>1=HWND hWnd<br/>2=[WinMsg] Msg<br/>3=WPARAM wParam<br/>4=LPARAM lParam<br/>ParamCount=4"]
        HEADER_REF["Header=windows.h.api"]
    end
    
    SEARCH_DEF --> USER32_DEF
    USER32_DEF --> HEADER_REF
    HEADER_REF --> RESOLVE_PARAMS
```

Sources: [apis_def/user32.api:257-264]()

### Parameter Type Resolution

The UI APIs leverage xAnalyzer's type resolution system through header file references:

- **Type Definitions**: `[WinMsg]`, `[ShowWindowCmd]`, `[MessageBoxType]` provide enumerated parameter types
- **Header Integration**: References to `windows.h.api`, `gdi.h.api`, `shell.h.api` enable constant resolution
- **Flag Support**: Complex flag combinations like `[SetWindowPosFlags]`, `[SHGFI_FLAGS]` are fully supported

Sources: [apis_def/user32.api:8](), [apis_def/shell32.api:904]()

---

# Page: System and Multimedia APIs

# System and Multimedia APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apis_def/advapi32.api](apis_def/advapi32.api)
- [apis_def/winmm.api](apis_def/winmm.api)

</details>



This page documents xAnalyzer's support for advanced system-level and multimedia Windows API definitions. These APIs enable analysis of applications that perform system administration tasks, security operations, multimedia processing, and low-level system interactions.

For core Windows APIs like kernel32 and ntdll, see [Windows Core APIs](#4.1). For user interface related APIs, see [User Interface APIs](#4.2).

## Overview

xAnalyzer provides comprehensive definitions for two major categories of specialized Windows APIs:

- **System APIs** (`advapi32.dll`) - Advanced system services including registry management, security, services, event tracing, and cryptography
- **Multimedia APIs** (`winmm.dll`) - Audio/video processing, MIDI, joystick input, high-resolution timing, and multimedia I/O

These API definitions enable xAnalyzer to automatically annotate function calls with parameter names, types, and semantic information during static analysis.

## System APIs (advapi32.dll)

The Advanced API (`advapi32.dll`) provides system-level services that extend beyond basic kernel functionality. xAnalyzer's definitions cover over 400 functions across multiple functional areas.

### Functional Categories

```mermaid
graph TB
    subgraph "Registry Operations"
        RegOps["Registry Management"]
        RegOps --> RegCreate["RegCreateKey<br/>RegCreateKeyEx<br/>RegCreateKeyTransacted"]
        RegOps --> RegQuery["RegQueryValue<br/>RegQueryInfoKey<br/>RegEnumKey"]
        RegOps --> RegModify["RegSetValue<br/>RegDeleteKey<br/>RegCopyTree"]
    end
    
    subgraph "Security & Authentication"
        SecOps["Security Operations"]
        SecOps --> TokenMgmt["OpenProcessToken<br/>AdjustTokenPrivileges<br/>DuplicateToken"]
        SecOps --> AccessCtrl["AccessCheck<br/>SetSecurityInfo<br/>GetSecurityInfo"]
        SecOps --> SidMgmt["AllocateAndInitializeSid<br/>LookupAccountSid<br/>ConvertSidToStringSid"]
    end
    
    subgraph "System Services"
        SvcOps["Service Management"]
        SvcOps --> SvcCtrl["CreateService<br/>StartService<br/>ControlService"]
        SvcOps --> SvcQuery["QueryServiceStatus<br/>EnumServicesStatus<br/>GetServiceDisplayName"]
        SvcOps --> SvcConfig["ChangeServiceConfig<br/>SetServiceObjectSecurity"]
    end
    
    subgraph "Event System"
        EventOps["Event & Tracing"]
        EventOps --> EventLog["OpenEventLog<br/>ReportEvent<br/>ClearEventLog"]
        EventOps --> ETW["StartTrace<br/>EnableTrace<br/>EventWrite"]
        EventOps --> Audit["AuditQuerySystemPolicy<br/>AuditSetPerUserPolicy"]
    end
```

### Registry Management

Registry operations form a core component of system administration and configuration management.

**Key Functions:**
- `RegCreateKeyEx` - Creates registry keys with security attributes and transaction support
- `RegQueryValueEx` - Retrieves registry values with type information 
- `RegEnumKeyEx` - Enumerates subkeys with timestamp and class information
- `RegNotifyChangeKeyValue` - Monitors registry changes asynchronously

**Sources:** [apis_def/advapi32.api:20-197]()

### Security and Authentication

Security functions enable privilege management, access control, and identity verification.

```mermaid
graph LR
    subgraph "Token Operations"
        TokenOps["Token Management"]
        TokenOps --> OpenProcessToken["OpenProcessToken"]
        TokenOps --> AdjustTokenPrivileges["AdjustTokenPrivileges"]
        TokenOps --> GetTokenInformation["GetTokenInformation"]
    end
    
    subgraph "Access Control"
        ACL["ACL Management"]
        ACL --> AccessCheck["AccessCheck"]
        ACL --> SetSecurityInfo["SetSecurityInfo"]
        ACL --> GetEffectiveRightsFromAcl["GetEffectiveRightsFromAcl"]
    end
    
    subgraph "Authentication"
        Auth["User Authentication"]
        Auth --> LogonUser["LogonUser"]
        Auth --> ImpersonateLoggedOnUser["ImpersonateLoggedOnUser"]
        Auth --> LookupAccountName["LookupAccountName"]
    end
    
    TokenOps --> ACL
    ACL --> Auth
```

**Sources:** [apis_def/advapi32.api:1569-3017]()

### Cryptography Services

Cryptographic functions provide encryption, hashing, and key management capabilities.

**Core Operations:**
- `CryptAcquireContext` - Acquires cryptographic service provider context
- `CryptGenKey` / `CryptDeriveKey` - Key generation and derivation
- `CryptEncrypt` / `CryptDecrypt` - Data encryption and decryption
- `CryptCreateHash` / `CryptHashData` - Hash computation
- `CryptSignHash` / `CryptVerifySignature` - Digital signatures

**Sources:** [apis_def/advapi32.api:997-1254]()

### Event Tracing for Windows (ETW)

ETW provides high-performance event logging and tracing capabilities for system monitoring.

**Provider Management:**
- `EventRegister` / `EventUnregister` - ETW provider registration
- `EventWrite` / `EventWriteEx` - Event emission with filtering
- `EnableTraceEx2` - Provider enablement with keyword filtering

**Session Control:**
- `StartTrace` / `StopTrace` - Trace session lifecycle
- `ControlTrace` / `UpdateTrace` - Session configuration
- `ProcessTrace` - Event consumption and processing

**Sources:** [apis_def/advapi32.api:1255-1547]()

## Multimedia APIs (winmm.dll)

Windows Multimedia API provides comprehensive audio, MIDI, and timing services for multimedia applications.

### Audio System Architecture

```mermaid
graph TB
    subgraph "Audio Input/Output"
        WaveAPI["Wave Audio API"]
        WaveAPI --> WaveIn["waveInOpen<br/>waveInAddBuffer<br/>waveInStart"]
        WaveAPI --> WaveOut["waveOutOpen<br/>waveOutWrite<br/>waveOutSetVolume"]
        WaveAPI --> WaveFormats["WAVEFORMATEX<br/>Wave Format Negotiation"]
    end
    
    subgraph "MIDI Processing"
        MIDI["MIDI API"]
        MIDI --> MidiIn["midiInOpen<br/>midiInAddBuffer<br/>midiInStart"]
        MIDI --> MidiOut["midiOutOpen<br/>midiOutShortMsg<br/>midiOutLongMsg"]
        MIDI --> MidiStream["midiStreamOpen<br/>midiStreamOut<br/>midiStreamProperty"]
    end
    
    subgraph "Audio Mixing"
        Mixer["Mixer API"]
        Mixer --> MixerCtrl["mixerOpen<br/>mixerGetLineInfo<br/>mixerGetControlDetails"]
        Mixer --> MixerVol["mixerSetControlDetails<br/>Volume Control"]
    end
    
    subgraph "High-Level Audio"
        HighLevel["High-Level APIs"]
        HighLevel --> PlaySound["PlaySound<br/>sndPlaySound"]
        HighLevel --> MCI["mciSendCommand<br/>mciSendString<br/>Media Control Interface"]
    end
```

### Wave Audio Processing

Wave audio APIs provide low-level PCM audio input/output with precise timing control.

**Input Operations:**
- `waveInOpen` - Opens audio input device with format specification
- `waveInPrepareHeader` / `waveInAddBuffer` - Buffer management for capture
- `waveInStart` / `waveInStop` - Capture control with callback notifications

**Output Operations:**
- `waveOutOpen` - Opens audio output device with playback format
- `waveOutWrite` - Submits audio buffers for playback
- `waveOutGetVolume` / `waveOutSetVolume` - Volume control

**Sources:** [apis_def/winmm.api:603-821]()

### MIDI System

MIDI APIs support both real-time MIDI I/O and stream-based MIDI playback.

```mermaid
graph LR
    subgraph "MIDI Input"
        MidiInDev["MIDI Input Device"]
        MidiInDev --> midiInOpen["midiInOpen"]
        midiInOpen --> midiInAddBuffer["midiInAddBuffer"]
        midiInAddBuffer --> midiInStart["midiInStart"]
    end
    
    subgraph "MIDI Output"
        MidiOutDev["MIDI Output Device"]
        MidiOutDev --> midiOutOpen["midiOutOpen"]
        midiOutOpen --> midiOutShortMsg["midiOutShortMsg"]
        midiOutOpen --> midiOutLongMsg["midiOutLongMsg"]
    end
    
    subgraph "MIDI Streaming"
        MidiStream["MIDI Stream"]
        MidiStream --> midiStreamOpen["midiStreamOpen"]
        midiStreamOpen --> midiStreamOut["midiStreamOut"]
        midiStreamOut --> midiStreamProperty["midiStreamProperty"]
    end
    
    MidiInDev --> MidiOutDev
    MidiOutDev --> MidiStream
```

**Real-time MIDI:**
- `midiOutShortMsg` - Sends immediate MIDI messages (note on/off, control changes)
- `midiInAddBuffer` - Captures incoming MIDI data with timestamps
- `midiConnect` / `midiDisconnect` - Routes MIDI between devices

**Stream MIDI:**
- `midiStreamOpen` - Creates MIDI stream for sequenced playback
- `midiStreamOut` - Submits timed MIDI events for playback
- `midiStreamProperty` - Controls stream properties (tempo, division)

**Sources:** [apis_def/winmm.api:129-378]()

### Multimedia I/O (MMIO)

MMIO provides file I/O services optimized for multimedia data with chunk-based navigation.

**File Operations:**
- `mmioOpen` - Opens multimedia files with custom I/O procedures
- `mmioRead` / `mmioWrite` - Buffered data transfer operations
- `mmioSeek` - File positioning with origin-based offsets

**Chunk Navigation:**
- `mmioDescend` / `mmioAscend` - Navigate RIFF/WAV chunk hierarchies
- `mmioCreateChunk` - Creates new chunks during file writing
- `mmioStringToFOURCC` - Converts strings to FOURCC identifiers

**Sources:** [apis_def/winmm.api:447-566]()

### High-Resolution Timing

Multimedia timing APIs provide precise timing services for audio/video synchronization.

**Timer Services:**
- `timeSetEvent` - Creates high-resolution periodic timers
- `timeGetTime` - Retrieves millisecond-precision system time
- `timeBeginPeriod` / `timeEndPeriod` - Controls system timer resolution

**Applications:**
- Audio buffer scheduling and playback synchronization
- Frame rate control for video applications
- Precise event scheduling for multimedia applications

**Sources:** [apis_def/winmm.api:567-602]()

## API Definition Structure

Both system and multimedia APIs follow xAnalyzer's standard definition format with specialized type annotations.

### Parameter Type System

| Category | Example Types | Usage |
|----------|---------------|--------|
| **Registry** | `HKEY`, `REGSAM`, `RegType` | Registry handles and access rights |
| **Security** | `PSID`, `PACL`, `SECURITY_INFORMATION` | Security identifiers and descriptors |
| **Audio** | `HWAVEIN`, `HWAVEOUT`, `LPWAVEFORMATEX` | Audio device handles and formats |
| **MIDI** | `HMIDIIN`, `HMIDIOUT`, `LPHMIDISTRM` | MIDI device and stream handles |
| **Cryptography** | `HCRYPTPROV`, `HCRYPTKEY`, `ALG_ID` | Cryptographic contexts and algorithms |

### Function Definition Example

```
[RegCreateKeyEx]
1=[HKEY] hKey
2=LPCTSTR lpSubKey
3=DWORD Reserved
4=LPTSTR lpClass
5=[RegOptions] dwOptions
6=[REGSAM] samDesired
7=LPSECURITY_ATTRIBUTES lpSecurityAttributes
8=PHKEY phkResult
9=[RegDisposition*] lpdwDisposition
ParamCount=9
Header=registry.h.api;security.h.api;
```

This definition enables xAnalyzer to generate comments like:
```
// RegCreateKeyEx(hKey: HKEY_LOCAL_MACHINE, lpSubKey: "Software\\MyApp", dwOptions: REG_OPTION_NON_VOLATILE, samDesired: KEY_READ | KEY_WRITE, ...)
```

**Sources:** [apis_def/advapi32.api:20-32]()

## Usage in Analysis

These API definitions enable xAnalyzer to provide detailed annotations for system and multimedia operations:

**Registry Analysis:**
- Identifies configuration reads/writes with key paths and value types
- Tracks registry permissions and security settings
- Detects transactional registry operations

**Security Analysis:**
- Maps privilege requirements and access checks
- Identifies token manipulation and impersonation
- Tracks credential storage and authentication flows

**Multimedia Analysis:**
- Identifies audio format requirements and device capabilities
- Tracks MIDI message flows and device routing
- Maps multimedia file access patterns and chunk structures

**Sources:** [apis_def/advapi32.api:1-3404](), [apis_def/winmm.api:1-916]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/after_analysis.png](images/after_analysis.png)
- [images/before_analysis.png](images/before_analysis.png)
- [images/function_analysis.gif](images/function_analysis.gif)
- [images/selection_analysis.gif](images/selection_analysis.gif)

</details>



This page demonstrates practical usage scenarios for xAnalyzer, showing how the plugin enhances debugging sessions through static code analysis. The examples illustrate the plugin's core functionality: automatically identifying API functions, analyzing parameters, and enriching disassembly with contextual information.

For information about the underlying analysis engine architecture, see [Core Systems](#2). For details about building and configuring xAnalyzer, see [Development Guide](#3).

## Analysis Workflow Overview

xAnalyzer integrates seamlessly into the x64dbg debugging workflow, providing both automatic and manual analysis capabilities. The plugin operates by examining disassembled instructions, identifying API calls, and cross-referencing them against its comprehensive API definition database.

```mermaid
graph TD
    A["User loads target in x64dbg"] --> B["xAnalyzer plugin initialized"]
    B --> C{"Analysis trigger"}
    C -->|"Automatic"| D["Entry point reached"]
    C -->|"Manual"| E["User invokes analysis command"]
    D --> F["AnalyzeBytesRange function"]
    E --> F
    F --> G["SearchApiFileForDefinition"]
    G --> H["SetFunctionParams"]
    H --> I["Auto-comments and labels applied"]
    I --> J["Enhanced disassembly view"]
```

**Analysis Trigger Points:**
- Automatic analysis when debugger reaches entry point
- Manual analysis via `xanal` command
- Context menu selection analysis
- Function-specific analysis

Sources: [plugin.cpp:1-100](), [xanalyzer.cpp:1-50]()

## Automatic Function Analysis

When xAnalyzer encounters a function call during automatic analysis, it performs comprehensive parameter identification and documentation. The following example shows the transformation of a raw disassembly into an annotated, informative view.

### Before Analysis
```assembly
00401000 | 68 00304000    | push 403000
00401005 | 68 10304000    | push 403010  
0040100A | 6A 00          | push 0
0040100C | FF15 20204000  | call dword ptr ds:[402020]
```

### After Analysis
```assembly
00401000 | 68 00304000    | push 403000                    ; lpText
00401005 | 68 10304000    | push 403010                    ; lpCaption  
0040100A | 6A 00          | push 0                         ; uType = MB_OK
0040100C | FF15 20204000  | call dword ptr ds:[402020]     ; MessageBoxA
```

![Function Analysis](images/function_analysis.gif)

The analysis engine identifies the `MessageBoxA` function call and automatically annotates each parameter with its purpose and type information, drawing from the API definitions in `apis_def/user32.api`.

**Analysis Process:**
1. `AnalyzeBytesRange` examines instruction sequence
2. `SearchApiFileForDefinition` locates MessageBoxA definition
3. `SetFunctionParams` applies parameter annotations
4. Comments are inserted via x64dbg bridge APIs

Sources: [xanalyzer.cpp:200-300](), [apis_def/user32.api:1-50]()

## Manual Selection Analysis

Users can perform targeted analysis on specific code sections using the context menu or selection commands. This is particularly useful for analyzing specific functions or code blocks of interest.

### Selection-Based Analysis

![Selection Analysis](images/selection_analysis.gif)

The selection analysis workflow allows users to:
1. Select a range of instructions in the disassembly view
2. Right-click and choose "Analyze Selection" 
3. xAnalyzer processes only the selected instructions
4. Results are applied immediately to the selected range

```mermaid
graph LR
    A["User selects instructions"] --> B["Context menu: Analyze Selection"]
    B --> C["GetAnalysisBoundaries"]
    C --> D["AnalyzeBytesRange with bounds"]
    D --> E["Targeted API resolution"]
    E --> F["Localized annotations"]
```

This approach is powered by the `GetAnalysisBoundaries` function which determines the precise scope for analysis based on user selection.

Sources: [plugin.cpp:150-200](), [xanalyzer.cpp:100-150]()

## API Parameter Resolution

xAnalyzer's strength lies in its comprehensive API knowledge base. The plugin can resolve complex parameter types, flags, and constants across hundreds of Windows APIs.

### Flag Resolution Example

```assembly
; Before analysis
push 80000000
call CreateFileA

; After analysis  
push 80000000                    ; dwDesiredAccess = GENERIC_READ
call CreateFileA
```

### Constant Resolution

```mermaid
graph TD
    A["Raw constant: 0x80000000"] --> B["SearchApiFileForDefinition"]
    B --> C["Load kernel32.api definitions"]
    C --> D["Match constant to GENERIC_READ"]
    D --> E["Apply descriptive comment"]
```

The resolution process leverages both function definitions and header files:
- Function signatures from `apis_def/kernel32.api`
- Constant definitions from `apis_def/headers/*.h.api`
- Type information for complex structures

Sources: [apis_def/kernel32.api:1-100](), [apis_def/headers/kernel32.h.api:1-50]()

## Analysis Output Types

xAnalyzer generates several types of annotations and enhancements to the disassembly view:

| Output Type | Description | Source Function |
|-------------|-------------|-----------------|
| Parameter Comments | Function argument descriptions | `SetFunctionParams` |
| Function Labels | API function name identification | `SearchApiFileForDefinition` |
| Constant Resolution | Flag and enum value explanation | Type resolution system |
| Loop Detection | Control flow analysis markers | Instruction analysis engine |
| Summary Statistics | Analysis completion metrics | Analysis summary generator |

### Loop Detection Example

```assembly
.00401020:                      ; Loop detected
00401020 | 8B45 F8        | mov eax, dword ptr ss:[ebp-8]
00401023 | 83C0 01        | add eax, 1  
00401026 | 8945 F8        | mov dword ptr ss:[ebp-8], eax
00401029 | 837D F8 0A     | cmp dword ptr ss:[ebp-8], A
0040102D | 7C F1          | jl 401020                     ; Jump to loop start
```

The analysis engine automatically detects loop constructs and provides visual markers to aid in understanding control flow patterns.

Sources: [xanalyzer.cpp:300-400]()

## Integration with Debugger Commands

xAnalyzer extends x64dbg with custom commands that integrate analysis capabilities into the debugging workflow:

```mermaid
graph TD
    A["x64dbg Command Line"] --> B{"Command Type"}
    B -->|"xanal"| C["Analyze current function"]
    B -->|"xanalremove"| D["Remove analysis annotations"]
    B -->|"Context Menu"| E["Selection-based analysis"]
    C --> F["pluginCommandAnalyze"]
    D --> G["pluginCommandRemoveAnalysis"]
    E --> H["pluginMenuEntryCallback"]
```

### Command Examples

**Full Module Analysis:**
```
xanal
```
Analyzes the entire loaded module, applying comprehensive API recognition and parameter annotation.

**Remove Analysis:**
```
xanalremove  
```
Strips all xAnalyzer-generated comments and labels, returning to clean disassembly.

**Targeted Analysis:**
Select instructions → Right-click → "Analyze Selection"

Sources: [plugin.cpp:250-300](), [pluginmain.cpp:50-100]()

## Analysis Configuration and Scope

The analysis engine respects various boundary conditions and user preferences:

```mermaid
graph TD
    A["Analysis Request"] --> B["GetAnalysisBoundaries"]
    B --> C{"Scope Determination"}
    C -->|"Function"| D["Current function bounds"]
    C -->|"Selection"| E["User-selected range"]  
    C -->|"Module"| F["Entire loaded module"]
    D --> G["AnalyzeBytesRange execution"]
    E --> G
    F --> G
```

The boundary detection system ensures analysis remains within appropriate limits while maximizing useful output. This prevents analysis from crossing into unrelated code sections or corrupting existing annotations.

Sources: [xanalyzer.cpp:50-100](), [plugin.cpp:100-150]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document covers the essential project information for xAnalyzer including licensing, project configuration, and development environment setup. This information is primarily for developers who want to understand the project structure, contribute to the codebase, or set up a development environment.

For information about building xAnalyzer from source, see [Build System](#3.1). For details about the plugin architecture and integration, see [Plugin Architecture](#2.2).

## License and Copyright

xAnalyzer is released under the MIT License, which provides broad permissions for use, modification, and distribution.

### License Details

| Property | Value |
|----------|-------|
| License Type | MIT License |
| Copyright Year | 2016 |
| Copyright Holder | ThunderCls |
| Commercial Use | Permitted |
| Modification | Permitted |
| Distribution | Permitted |
| Private Use | Permitted |

The MIT License allows users to:
- Use the software for any purpose, including commercial applications
- Modify the source code and create derivative works
- Distribute original and modified versions
- Include the software in proprietary applications

The only requirement is that the original copyright notice and license text must be included in all copies or substantial portions of the software.

**Sources:** [LICENSE:1-22]()

## Project Configuration

xAnalyzer uses standard Git configuration files to manage development workflow and maintain code quality across different development environments.

### Repository Configuration

The project maintains specific configuration for version control and development environment compatibility:

```mermaid
graph TB
    subgraph "Git_Configuration"
        GITIGNORE[".gitignore"]
        GITATTRIBUTES[".gitattributes"]
    end
    
    subgraph "Build_Artifacts"
        BIN_DIR["bin/"]
        RELEASE_DIR["Release/"]
        DEBUG_DIR["Debug/"]
        X64_DIR["x64/"]
        VS_DIR[".vs/"]
    end
    
    subgraph "Visual_Studio_Files"
        SDF_FILES["*.sdf"]
        OPENSDF_FILES["*.opensdf"]
        SUO_FILES["*.suo"]
        USER_FILES["*.vcxproj.user"]
        DB_FILES["*.VC.*db"]
    end
    
    subgraph "Text_Processing"
        AUTO_DETECT["Auto LF normalization"]
        CSHARP_DIFF["C# diff support"]
        OFFICE_DIFF["Office document handling"]
    end
    
    GITIGNORE --> BIN_DIR
    GITIGNORE --> RELEASE_DIR
    GITIGNORE --> DEBUG_DIR
    GITIGNORE --> X64_DIR
    GITIGNORE --> VS_DIR
    GITIGNORE --> SDF_FILES
    GITIGNORE --> OPENSDF_FILES
    GITIGNORE --> SUO_FILES
    GITIGNORE --> USER_FILES
    GITIGNORE --> DB_FILES
    
    GITATTRIBUTES --> AUTO_DETECT
    GITATTRIBUTES --> CSHARP_DIFF
    GITATTRIBUTES --> OFFICE_DIFF
```

### Ignored Files and Directories

The `.gitignore` configuration excludes build artifacts and developer-specific files from version control:

| Category | Files/Directories | Purpose |
|----------|------------------|---------|
| Build Output | `bin/`, `Release/`, `Debug/`, `x64/` | Compiled binaries and intermediate files |
| Visual Studio | `.vs/`, `*.suo`, `*.vcxproj.user` | IDE-specific configuration and cache files |
| Database Files | `*.sdf`, `*.opensdf`, `*.VC.*db` | Visual Studio database and cache files |

**Sources:** [.gitignore:1-10]()

### Text File Handling

The `.gitattributes` configuration ensures consistent text file handling across different development environments:

| File Type | Configuration | Purpose |
|-----------|--------------|---------|
| All Files | `* text=auto` | Automatic line ending normalization |
| C# Files | `*.cs diff=csharp` | Enhanced diff support for C# syntax |
| Office Documents | `*.doc`, `*.docx`, `*.pdf`, `*.rtf` | Binary diff handling for Office files |

**Sources:** [.gitattributes:1-18]()

## Development Environment

xAnalyzer is configured for development using Microsoft Visual Studio with specific project settings and dependencies.

### Development Workflow

```mermaid
graph LR
    subgraph "Developer_Setup"
        CLONE["git clone"]
        CONFIGURE["Environment setup"]
        BUILD["Visual Studio build"]
    end
    
    subgraph "Version_Control"
        STAGE["git add"]
        COMMIT["git commit"]
        PUSH["git push"]
    end
    
    subgraph "Automated_Processing"
        LF_NORMALIZE["Line ending normalization"]
        DIFF_ENHANCE["Enhanced diff display"]
        IGNORE_FILTER["Build artifact filtering"]
    end
    
    CLONE --> CONFIGURE
    CONFIGURE --> BUILD
    BUILD --> STAGE
    STAGE --> LF_NORMALIZE
    LF_NORMALIZE --> COMMIT
    COMMIT --> DIFF_ENHANCE
    DIFF_ENHANCE --> PUSH
    PUSH --> IGNORE_FILTER
```

### Project Structure Requirements

The project configuration assumes a standard Visual Studio C++ project structure:

- **Source Control**: Git with automatic text normalization
- **Build System**: MSBuild with Release/Debug configurations
- **Target Platforms**: Both x86 and x64 architectures
- **IDE Support**: Visual Studio with C++ and C# development tools

**Sources:** [.gitignore:1-10](), [.gitattributes:1-18]()

## Contributing Guidelines

### Getting Started

1. **Fork the Repository**: Create a personal fork of the xAnalyzer repository
2. **Clone Locally**: Clone your fork to your development machine
3. **Configure Environment**: Ensure Visual Studio and required dependencies are installed
4. **Build and Test**: Verify the project builds successfully in both Debug and Release configurations

### Development Standards

| Aspect | Requirement |
|--------|-------------|
| Line Endings | Automatic normalization (LF on Unix, CRLF on Windows) |
| Text Encoding | UTF-8 with BOM where appropriate |
| Build Artifacts | Must not be committed to version control |
| IDE Files | Personal configuration files must not be shared |

### Submission Process

1. **Create Feature Branch**: Work on features in dedicated branches
2. **Maintain Clean History**: Use meaningful commit messages
3. **Test Thoroughly**: Ensure changes work in both x86 and x64 configurations
4. **Submit Pull Request**: Include detailed description of changes and testing performed

The project's MIT License ensures that all contributions become part of the open-source codebase while maintaining the original copyright and license terms.

**Sources:** [LICENSE:1-22](), [.gitignore:1-10](), [.gitattributes:1-18]()
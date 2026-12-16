<!-- source: DeepWiki mcp.deepwiki.com · repo ThunderCls/xAnalyzer · page 2 Core Systems · fetched 2026-11-16 -->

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


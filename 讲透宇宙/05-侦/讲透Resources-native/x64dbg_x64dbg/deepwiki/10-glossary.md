<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/x64dbg · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bridge/bridgemain.cpp](src/bridge/bridgemain.cpp)
- [src/bridge/bridgemain.h](src/bridge/bridgemain.h)
- [src/dbg/_exports.cpp](src/dbg/_exports.cpp)
- [src/dbg/_global.cpp](src/dbg/_global.cpp)
- [src/dbg/_global.h](src/dbg/_global.h)
- [src/dbg/commands/cmd-analysis.cpp](src/dbg/commands/cmd-analysis.cpp)
- [src/dbg/commands/cmd-analysis.h](src/dbg/commands/cmd-analysis.h)
- [src/dbg/commands/cmd-debug-control.cpp](src/dbg/commands/cmd-debug-control.cpp)
- [src/dbg/commands/cmd-gui.cpp](src/dbg/commands/cmd-gui.cpp)
- [src/dbg/commands/cmd-gui.h](src/dbg/commands/cmd-gui.h)
- [src/dbg/commands/cmd-tracing.cpp](src/dbg/commands/cmd-tracing.cpp)
- [src/dbg/commands/cmd-undocumented.cpp](src/dbg/commands/cmd-undocumented.cpp)
- [src/dbg/commands/cmd-undocumented.h](src/dbg/commands/cmd-undocumented.h)
- [src/dbg/commands/cmd-user-database.h](src/dbg/commands/cmd-user-database.h)
- [src/dbg/debugger.cpp](src/dbg/debugger.cpp)
- [src/dbg/debugger.h](src/dbg/debugger.h)
- [src/dbg/disasm_fast.cpp](src/dbg/disasm_fast.cpp)
- [src/dbg/disasm_fast.h](src/dbg/disasm_fast.h)
- [src/dbg/module.cpp](src/dbg/module.cpp)
- [src/dbg/module.h](src/dbg/module.h)
- [src/dbg/msdia/dia2.h](src/dbg/msdia/dia2.h)
- [src/dbg/pdbdiafile.cpp](src/dbg/pdbdiafile.cpp)
- [src/dbg/pdbdiafile.h](src/dbg/pdbdiafile.h)
- [src/dbg/pdbdiatypes.h](src/dbg/pdbdiatypes.h)
- [src/dbg/symbolinfo.cpp](src/dbg/symbolinfo.cpp)
- [src/dbg/symbolinfo.h](src/dbg/symbolinfo.h)
- [src/dbg/symbolsourcebase.cpp](src/dbg/symbolsourcebase.cpp)
- [src/dbg/symbolsourcebase.h](src/dbg/symbolsourcebase.h)
- [src/dbg/symbolsourcedia.cpp](src/dbg/symbolsourcedia.cpp)
- [src/dbg/symbolsourcedia.h](src/dbg/symbolsourcedia.h)
- [src/dbg/x64dbg.cpp](src/dbg/x64dbg.cpp)
- [src/gui/Src/Bridge/Bridge.cpp](src/gui/Src/Bridge/Bridge.cpp)
- [src/gui/Src/Bridge/Bridge.h](src/gui/Src/Bridge/Bridge.h)
- [src/gui/Src/Bridge/BridgeResult.cpp](src/gui/Src/Bridge/BridgeResult.cpp)
- [src/gui/Src/Gui/MainWindow.cpp](src/gui/Src/Gui/MainWindow.cpp)
- [src/gui/Src/Gui/MainWindow.h](src/gui/Src/Gui/MainWindow.h)
- [src/gui/Src/Gui/MainWindow.ui](src/gui/Src/Gui/MainWindow.ui)
- [src/gui/resource.qrc](src/gui/resource.qrc)
- [src/zydis_wrapper/zydis_wrapper.cpp](src/zydis_wrapper/zydis_wrapper.cpp)
- [src/zydis_wrapper/zydis_wrapper.h](src/zydis_wrapper/zydis_wrapper.h)

</details>



This page provides a comprehensive technical glossary of codebase-specific terms, abbreviations, data structures, and domain concepts used throughout x64dbg. It serves as a definitive reference bridging architectural concepts to their actual implementations in C++ and Qt across the `src/dbg`, `src/bridge`, and `src/gui` layers.

---

## Core Debugger Types

### duint / dsint
The fundamental unsigned and signed integer types used across the codebase for memory addresses, register values, and sizes. These types automatically adapt to the target architecture's pointer size.
*   **Implementation**: `unsigned long long` / `signed long long` on x64; `unsigned long` / `signed long` on x86.
*   **Sources**: [src/bridge/bridgemain.h:22-28]()

### DBGSTATE
An enumeration representing the high-level operational state of the debugging engine (`initialized`, `paused`, `running`, `stopped`).
*   **Sources**: [src/bridge/bridgemain.h:208-214]()

### String / WString
Type aliases representing UTF-8 (`std::string`) and UTF-16 (`std::wstring`) strings used extensively within the debugger engine and bridge communication.
*   **Sources**: [src/dbg/_global.h:10-11]()

### CookieQuery
A structure used to manage debugger "cookies" and validation states for anti-debugging or initialization checks.
*   **Sources**: [src/dbg/debugger.cpp:78]()

Sources: [src/bridge/bridgemain.h:22-28](), [src/bridge/bridgemain.h:208-214](), [src/dbg/_global.h:10-11](), [src/dbg/debugger.cpp:78]()

---

## Memory and Modules

### MEMMAP / MEMPAGE
Data structures representing the virtual memory layout of the debugged process. `MEMMAP` contains a collection of `MEMPAGE` structs, each detailing attributes such as base address, region size, protection rights, and allocation type.
*   **Data Flow**: The DBG engine queries the OS memory map, stores the pages, and serializes them through `_dbg_memmap` for consumption by the GUI and background threads.
*   **Key Functions**: `_dbg_memmap` [src/dbg/_exports.cpp:62-83](), `memMapThread` [src/dbg/debugger.cpp:201-220](), `MemUpdateMapAsync` [src/dbg/debugger.cpp:213]().
*   **Sources**: [src/dbg/_exports.cpp:62-83](), [src/dbg/debugger.cpp:201-220]()

### MODINFO
A structure holding metadata for a loaded PE module, including its base address, image size, entry point, export directory, and import tables.
*   **Storage**: Tracked in the global `modinfo` map.
*   **Sources**: [src/dbg/module.cpp:19-20]()

### RVA (Relative Virtual Address)
An address expressed as an offset relative to the base address of a module.
*   **Logic**: Computed as `VirtualAddress - ModuleBase`.
*   **Key Functions**: `ModRvaToOffset` [src/dbg/module.cpp:120-156](), `ModOffsetToRva` [src/dbg/module.cpp:158-179]().
*   **Sources**: [src/dbg/module.cpp:120-179]()

### VA (Virtual Address)
An absolute memory address within the virtual address space of the target process.

Sources: [src/dbg/_exports.cpp:62-83](), [src/dbg/debugger.cpp:201-220](), [src/dbg/module.cpp:19-20](), [src/dbg/module.cpp:120-179]()

---

## Breakpoint System

### BPXTYPE
An enumeration categorizing breakpoints by their technical implementation layer:
*   `bp_none`: No breakpoint.
*   `bp_normal`: Software `INT3` (0xCC) breakpoint.
*   `bp_hardware`: CPU debug register-based breakpoint (`DR0`-`DR3`).
*   `bp_memory`: Page-level memory protection breakpoint (`VirtualProtect`).
*   **Sources**: [src/bridge/bridgemain.h:246-252]()

### ExceptionFilter
A structure configuring how specific exception codes are intercepted, logged, or dispatched to the debuggee.
*   **Sources**: [src/dbg/debugger.cpp:64]()

Sources: [src/bridge/bridgemain.h:246-252](), [src/dbg/debugger.cpp:64]()

---

## Execution Control and Tracing

### Debug Loop
The core execution thread (`hDebugLoopThread`) in the DBG engine responsible for waiting on and dispatching OS-level debugging events via TitanEngine.
*   **Sources**: [src/dbg/debugger.cpp:112]()

### TraceState
A class/structure that tracks conditional tracing parameters, step counters, evaluation expressions, and log files during automated stepping operations.
*   **Sources**: [src/dbg/debugger.cpp:46](), [src/dbg/debugger.cpp:137-161]()

### Step Party
A subsystem managing specialized stepping directives (e.g., stepping until user code is reached), utilizing custom step callbacks like `gStepIntoPartyCallback`.
*   **Sources**: [src/dbg/debugger.cpp:112-113](), [src/dbg/debugger.cpp:174-177]()

Sources: [src/dbg/debugger.cpp:46](), [src/dbg/debugger.cpp:112-113](), [src/dbg/debugger.cpp:137-161](), [src/dbg/debugger.cpp:174-177]()

---

## GUI Components and Messaging

### Bridge
The thread-safe communication middleware linking the DBG engine and the Qt GUI via asynchronous message passing (`GUIMSG`) and invocation slots.
*   **Initialization**: `BridgeInit` [src/bridge/bridgemain.cpp:167-184]()
*   **Sources**: [src/bridge/bridgemain.cpp:167-184]()

### MainWindow
The primary Qt container window hosting docking areas, tab widgets, and subordinate views.
*   **Sources**: [src/gui/Src/Gui/MainWindow.cpp:62-66]()

### Time Wasted Counter
A background monitoring thread tracking cumulative active debugging duration.
*   **Sources**: [src/dbg/debugger.cpp:232-248]()

Sources: [src/bridge/bridgemain.cpp:167-184](), [src/gui/Src/Gui/MainWindow.cpp:62-66](), [src/dbg/debugger.cpp:232-248]()

---

## System Integration Diagrams

### Command Execution Flow
This diagram illustrates the bridge between natural language user input in the GUI and the execution of command handlers in the DBG engine.

Title: "Command Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Types 'bp 0x401000'"]
    end

    subgraph "CodeEntitySpace"
        CommandLineEdit["CommandLineEdit (src/gui/Src/Gui/MainWindow.cpp)"]
        DbgCmdExecDirect["DbgCmdExecDirect (src/dbg/x64dbg.cpp)"]
        registercommands["registercommands (src/dbg/x64dbg.cpp)"]
        cbDebugSetBPX["cbDebugSetBPX (src/dbg/commands/cmd-debug-control.cpp)"]
        TitanEngine["TitanEngine (TitanEngine.dll)"]

        CommandLineEdit -->|text| DbgCmdExecDirect
        DbgCmdExecDirect -->|string| registercommands
        registercommands -->|dispatch| cbDebugSetBPX
        cbDebugSetBPX -->|APICall| TitanEngine
    end

    User --> CommandLineEdit
```
Sources: [src/dbg/x64dbg.cpp:105-182](), [src/dbg/debugger.cpp:11-16](), [src/gui/Src/Gui/MainWindow.cpp:23]()

### Disassembly Pipeline
This diagram traces the flow from raw memory bytes to structured tokenized views in the disassembly window.

Title: "Disassembly Pipeline"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        InstructionText["mov eax, 1"]
    end

    subgraph "CodeEntitySpace"
        MemRead["_dbg_memread (src/dbg/_exports.cpp)"]
        Zydis["Zydis (src/dbg/_exports.cpp)"]
        QZydis["QZydis (src/gui/Src/Bridge/Bridge.cpp)"]
        CPUDisassembly["CPUDisassembly (src/gui/Src/Gui/MainWindow.h)"]

        MemRead -->|RawBytes| Zydis
        Zydis -->|instruction_t| QZydis
        QZydis -->|Tokens| CPUDisassembly
    end

    CPUDisassembly --> InstructionText
```
Sources: [src/gui/Src/Gui/MainWindow.h:162](), [src/dbg/_exports.cpp:52-55](), [src/dbg/_exports.cpp:100-126](), [src/gui/Src/Bridge/Bridge.cpp:208-209]()

### Trace Recording and Playback
This diagram illustrates the process of recording execution traces and their subsequent display in the Trace Browser.

Title: "Trace Recording and Playback"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Starts/Stops Trace Recording"]
        TraceData["Recorded Execution Data"]
        TraceView["Trace Browser Display"]
    end

    subgraph "CodeEntitySpace"
        toggleTraceRecording["TraceBrowser::toggleTraceRecording (src/gui/Src/Tracer/TraceBrowser.cpp)"]
        DbgCmdExecDirect["DbgCmdExecDirect (src/dbg/x64dbg.cpp)"]
        StartTraceRecording["StartTraceRecording (src/dbg/commands/cmd-tracing.cpp)"]
        StopTraceRecording["StopTraceRecording (src/dbg/commands/cmd-tracing.cpp)"]
        TraceState["TraceState (src/dbg/debugger.cpp)"]
        TraceFileReader["TraceFileReader (src/gui/Src/Tracer/TraceFileReader.cpp)"]
        TraceBrowser["TraceBrowser (src/gui/Src/Tracer/TraceBrowser.cpp)"]
        updateTraceBrowser["Bridge::updateTraceBrowser (src/gui/Src/Bridge/Bridge.cpp)"]

        User -- "Start/Stop" --> toggleTraceRecording
        toggleTraceRecording -- "StartTraceRecording/StopTraceRecording" --> DbgCmdExecDirect
        DbgCmdExecDirect -- "Command" --> StartTraceRecording
        DbgCmdExecDirect -- "Command" --> StopTraceRecording
        StartTraceRecording --> TraceState
        StopTraceRecording --> TraceState
        TraceState -- "Records" --> TraceFileReader
        TraceFileReader -- "Reads" --> TraceBrowser
        TraceBrowser -- "Updates" --> updateTraceBrowser
        updateTraceBrowser -- "Signal" --> TraceView
    end

    TraceData --> TraceFileReader
    TraceView --> User
```
Sources: [src/gui/Src/Tracer/TraceBrowser.cpp:74-104](), [src/dbg/x64dbg.cpp:97](), [src/dbg/debugger.cpp:46](), [src/dbg/debugger.cpp:137-161](), [src/gui/Src/Tracer/TraceFileReader.cpp](), [src/gui/Src/Tracer/TraceBrowser.cpp:16](), [src/gui/Src/Bridge/Bridge.cpp:181]()

---

## Miscellaneous Definitions and Buffer Limits

| Term / Constant | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CIP** | Current Instruction Pointer (`EIP`/`RIP`), denoting the address of the next instruction to execute. | [src/dbg/_exports.cpp:43]() |
| **Mnemonic Brief** | A short contextual description of an assembly instruction's purpose. | [src/gui/Src/Tracer/TraceBrowser.cpp:45]() |
| **Token** | A parsed semantic component of an instruction (e.g., register, immediate value, mnemonic). | [src/gui/Src/Tracer/TraceBrowser.cpp:156]() |
| **INIT_STRUCT** | Parameter structure used when spawning or attaching to a debuggee process. | [src/dbg/debugger.h:35-46]() |
| **MAX_LABEL_SIZE** | Maximum length for user-defined label strings (256). | [src/bridge/bridgemain.h:186]() |
| **MAX_COMMENT_SIZE** | Maximum length for disassembly/dump comments (512). | [src/bridge/bridgemain.h:187]() |
| **MAX_MODULE_SIZE** | Maximum length for module identifiers (256). | [src/bridge/bridgemain.h:188]() |
| **MAX_BREAKPOINT_SIZE** | Maximum length for breakpoint strings (256). | [src/bridge/bridgemain.h:190]() |
| **MAX_CONDITIONAL_EXPR_SIZE** | Maximum length for conditional breakpoint expressions (256). | [src/bridge/bridgemain.h:191]() |
| **MAX_CONDITIONAL_TEXT_SIZE** | Maximum length for conditional log/command text payloads (256). | [src/bridge/bridgemain.h:192]() |
| **MAX_SCRIPT_LINE_SIZE** | Maximum length for an individual script command line (2048). | [src/bridge/bridgemain.h:193]() |
| **MAX_THREAD_NAME_SIZE** | Maximum length for thread display names (256). | [src/bridge/bridgemain.h:194]() |
| **MAX_WATCH_NAME_SIZE** | Maximum length for watch expression names (256). | [src/bridge/bridgemain.h:195]() |
| **MAX_STRING_SIZE** | General-purpose string buffer limit (512). | [src/bridge/bridgemain.h:196]() |
| **MAX_ERROR_SIZE** | Maximum length for engine error message buffers (512). | [src/bridge/bridgemain.h:197]() |
| **RIGHTS_STRING_SIZE** | Buffer size for memory protection strings (e.g., `"ERWCG"`). | [src/bridge/bridgemain.h:198]() |
| **MAX_SECTION_SIZE** | Maximum length for PE section header names (10). | [src/bridge/bridgemain.h:199]() |
| **MAX_COMMAND_LINE_SIZE** | Maximum length for debuggee command line arguments (256). | [src/bridge/bridgemain.h:200]() |
| **MAX_MNEMONIC_SIZE** | Maximum buffer size for instruction mnemonics (64). | [src/bridge/bridgemain.h:201]() |

Sources: [src/dbg/_exports.cpp:43](), [src/gui/Src/Tracer/TraceBrowser.cpp:45](), [src/gui/Src/Tracer/TraceBrowser.cpp:156](), [src/dbg/debugger.h:35-46](), [src/bridge/bridgemain.h:186-201]()
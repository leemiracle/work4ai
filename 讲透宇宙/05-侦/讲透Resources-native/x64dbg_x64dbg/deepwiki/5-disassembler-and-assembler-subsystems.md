<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/x64dbg · page 5 Disassembler and Assembler Subsystems · fetched 2026-11-16 -->

# Disassembler and Assembler Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/addrinfo.cpp](src/dbg/addrinfo.cpp)
- [src/dbg/addrinfo.h](src/dbg/addrinfo.h)
- [src/dbg/assemble.cpp](src/dbg/assemble.cpp)
- [src/dbg/assemble.h](src/dbg/assemble.h)
- [src/dbg/commands/cmd-analysis.cpp](src/dbg/commands/cmd-analysis.cpp)
- [src/dbg/commands/cmd-analysis.h](src/dbg/commands/cmd-analysis.h)
- [src/dbg/commands/cmd-gui.cpp](src/dbg/commands/cmd-gui.cpp)
- [src/dbg/commands/cmd-gui.h](src/dbg/commands/cmd-gui.h)
- [src/dbg/commands/cmd-undocumented.cpp](src/dbg/commands/cmd-undocumented.cpp)
- [src/dbg/commands/cmd-undocumented.h](src/dbg/commands/cmd-undocumented.h)
- [src/dbg/commands/cmd-user-database.h](src/dbg/commands/cmd-user-database.h)
- [src/dbg/disasm_fast.cpp](src/dbg/disasm_fast.cpp)
- [src/dbg/disasm_fast.h](src/dbg/disasm_fast.h)
- [src/zydis_wrapper/zydis_wrapper.cpp](src/zydis_wrapper/zydis_wrapper.cpp)
- [src/zydis_wrapper/zydis_wrapper.h](src/zydis_wrapper/zydis_wrapper.h)

</details>



The Disassembler and Assembler subsystems provide the core engine for interpreting binary machine code into human-readable mnemonics and converting user-input assembly strings back into executable bytes. x64dbg primarily utilizes **Zydis** for high-performance disassembly and a combination of **XEDParse** and **AsmJit** for assembly tasks [src/zydis_wrapper/zydis_wrapper.cpp:57-63](), [src/dbg/assemble.cpp:16-28]().

### Architecture Overview

The disassembly pipeline is centered around a wrapper for the Zydis library, which is consumed by both the debugger engine (`src/dbg`) for analysis and the GUI (`src/gui`) for rich-text rendering via the `ZydisTokenizer`. The assembly pipeline provides a unified interface to multiple backends, allowing the user to choose between different assembly syntaxes and engines [src/zydis_wrapper/zydis_wrapper.cpp:57-75](), [src/dbg/assemble.cpp:16-28]().

#### System Relationship Diagram
This diagram shows how the disassembly and assembly entities bridge the gap between raw memory bytes and the user interface.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AssembleDialogGUI["AssembleDialog GUI"]
        CPUDisassemblyWidget["CPUDisassembly Widget"]
        RichTextColoredTokens["RichText Colored Tokens"]
        LocalVariablesView["Local Variables View"]
    end

    subgraph "Code_Entity_Space"
        ZydisWrapper["Zydis (zydis_wrapper.cpp)"]
        ZydisTokenizer["ZydisTokenizer (ZydisTokenizer.cpp)"]
        AssembleAPI["assemble (assemble.cpp)"]
        XEDParse["XEDParse (XEDParse.h)"]
        AsmJit["asmjit::XEDParseAssemble (assemble.cpp)"]
        LocalVars["LocalVarsView (LocalVarsView.cpp)"]
    end

    CPUDisassemblyWidget --> ZydisTokenizer
    ZydisTokenizer --> ZydisWrapper
    ZydisTokenizer --> RichTextColoredTokens
    AssembleDialogGUI --> AssembleAPI
    AssembleAPI --> XEDParse
    AssembleAPI --> AsmJit
    LocalVariablesView --> LocalVars
    LocalVars --> ZydisWrapper
```
Sources: [src/zydis_wrapper/zydis_wrapper.cpp:57-63](), [src/dbg/assemble.cpp:16-28]()

---

### Disassembly Pipeline

x64dbg uses a custom `Zydis` wrapper class to manage the lifecycle of the Zydis decoder and formatter [src/zydis_wrapper/zydis_wrapper.h:18-135](). This wrapper simplifies common tasks such as rebasing relative addresses and identifying branch types.

*   **Zydis Wrapper**: Encapsulates `ZydisDecoder` and `ZydisFormatter` [src/zydis_wrapper/zydis_wrapper.cpp:57-75](). It provides helper methods like `IsBranchType` [src/zydis_wrapper/zydis_wrapper.h:107]() and `ResolveOpValue` [src/zydis_wrapper/zydis_wrapper.h:53]() to determine the semantic meaning of instructions and calculate effective addresses.
*   **Instruction Handling**: The `Zydis::Disassemble` method [src/zydis_wrapper/zydis_wrapper.cpp:82-131]() handles the core decoding logic, including manual rebasing of relative immediates and memory displacements to absolute addresses [src/zydis_wrapper/zydis_wrapper.cpp:114-127]().
*   **Instruction Semantic Helpers**: The wrapper provides semantic queries such as `IsFilling` (for NOPs/INT3) [src/zydis_wrapper/zydis_wrapper.cpp:218-230]() and branch execution prediction based on EFLAGS [src/zydis_wrapper/zydis_wrapper.h:53-56]().

For details, see [Zydis Disassembler Integration](#5.1).

Sources: [src/zydis_wrapper/zydis_wrapper.cpp:57-131](), [src/zydis_wrapper/zydis_wrapper.h:18-135]()

---

### Assembly Pipeline

The assembly subsystem allows users to modify code by writing assembly instructions directly into the debugged process memory.

*   **Unified Interface**: The assembly logic is exposed via `assemble` and `assembleat` functions implemented in `src/dbg/assemble.cpp` [src/dbg/assemble.cpp:41-102](). This interface takes a virtual address, an instruction string, and writes the resulting opcodes.
*   **Backend Selection**: The `assemblerEngine` global variable supports multiple backends including `XEDParse`, `Keystone`, and `asmjit` [src/dbg/assemble.cpp:6-16]().
*   **Patching Logic**: The `assembleat` function calculates required padding sizes and performs memory patching using `MemPatch`, optionally filling remaining space with `NOP` instructions [src/dbg/assemble.cpp:101-162]().

For details, see [Assembler Integration (XEDParse / AsmJit)](#5.2).

Sources: [src/dbg/assemble.cpp:6-16](), [src/dbg/assemble.cpp:41-162]()

---

### Integration and Compatibility

The disassembler and assembler are tightly integrated with other debugger subsystems:

| Component | Integration Point | Purpose |
| :--- | :--- | :--- |
| **Analysis** | `cbInstrAnalyse` | Uses linear analysis to identify instructions and set markers in the disassembly [src/dbg/commands/cmd-analysis.cpp:21-32](). |
| **GUI View Navigation** | `cbDebugDisasm` | Updates the GUI to show disassembly at a specific address (CIP by default) [src/dbg/commands/cmd-gui.cpp:32-48](). |
| **Control Flow Graph** | `cbInstrGraph` | Uses `RecursiveAnalysis` and `Zydis` to build function graphs [src/dbg/commands/cmd-gui.cpp:122-188](). |

Sources: [src/dbg/commands/cmd-analysis.cpp:21-32](), [src/dbg/commands/cmd-gui.cpp:32-188]()

#### Data Flow: Disassembly to UI
This diagram illustrates how raw bytes are transformed into decoded instruction information for the UI layer.

```mermaid
graph LR
    subgraph "Debugger_Engine"
        MemBytes["Memory Bytes"] --> ZydisWrapperEngine["Zydis (zydis_wrapper.cpp)"]
    end
    subgraph "GUI_Layer"
        ZydisWrapperEngine --> ZydisTokenizer["ZydisTokenizer"]
        ZydisTokenizer --> CPUDisassemblyWidget["CPUDisassembly Widget"]
    end
```
Sources: [src/zydis_wrapper/zydis_wrapper.cpp:133-139]()

---

### Child Pages
- [Zydis Disassembler Integration](#5.1) — Detailed look at `ZydisWrapper`, token types, and the instruction structure.
- [Assembler Integration (XEDParse / AsmJit)](#5.2) — Technical details on the assembly backends, the `assembleat` logic, and the GUI patching workflow.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo HackOvert/GhidraSnippets · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides definitions for codebase-specific terms, Ghidra API class names, and technical jargon used throughout the `GhidraSnippets` repository. It serves as a reference for onboarding engineers to understand the data structures and interfaces involved in Ghidra scripting.

## Core API Tiers

Ghidra provides different levels of abstraction for interacting with program data. The snippets in this repository transition between these tiers depending on the complexity of the task.

| Term | Definition | Key Classes |
| :--- | :--- | :--- |
| **Flat API** | A set of convenience wrappers providing stable, high-level access to Ghidra features. Designed for ease of use in scripts. | `FlatProgramAPI`, `FlatDecompilerAPI`, `FlatDebuggerAPI` |
| **Complex API** | The full Ghidra Java class hierarchy. Provides granular control but requires deeper knowledge of Ghidra's internal data models. | `ProgramDB`, `FunctionManager`, `DecompInterface` |

### API Hierarchy Mapping
The following diagram illustrates how the simplified Flat APIs relate to the underlying Complex API entities.

**Diagram: API Tier Relationship**
```mermaid
graph TD
    subgraph "Flat API Space"
        FP["FlatProgramAPI"]
        FD["FlatDecompilerAPI"]
    end

    subgraph "Complex API Space"
        PDB["ProgramDB (Program)"]
        DI["DecompInterface"]
        FM["FunctionManager"]
        L["Listing"]
    end

    FP -->|wraps| PDB
    FP -->|provides access| FM
    FP -->|provides access| L
    FD -->|requires| FP
    FD -->|uses| DI
```
**Sources:** [README.md:2-4](), [README.md:121-125](), [README.md:167-175]()

---

## Program and Project Entities

Terms related to how Ghidra organizes files and memory.

*   **Project**: A container for multiple programs and version control information.
    *   **Class**: `ghidra.framework.model.Project`
    *   **Reference**: [README.md:27-30]()
*   **Program**: A specific binary file being analyzed.
    *   **Class**: `ghidra.program.database.ProgramDB`
    *   **Reference**: [README.md:36-39]()
*   **Memory Block**: A contiguous section of memory in the program (e.g., `.text`, `.data`).
    *   **Class**: `ghidra.program.model.mem.MemoryBlock`
    *   **Reference**: [README.md:39]()

---

## Function Analysis and Decompilation

Definitions for entities encountered when analyzing code flow and high-level logic.

*   **High Function**: The decompiler's representation of a function, including recovered variables and P-Code AST.
    *   **Class**: `ghidra.program.model.pcode.HighFunction`
    *   **Reference**: [README.md:84](), [README.md:102]()
*   **Varnode**: A formal representation of a value in Ghidra (a triple of Address Space, Offset, and Size). `VarnodeAST` is the version used within the decompiler's syntax tree.
    *   **Class**: `ghidra.program.model.pcode.Varnode`, `ghidra.program.model.pcode.VarnodeAST`
    *   **Reference**: [README.md:75]()
*   **PcodeOp**: A single P-Code operation (e.g., `INT_ADD`, `CALL`, `LOAD`). `PcodeOpAST` represents an operation within the decompiler's syntax tree.
    *   **Class**: `ghidra.program.model.pcode.PcodeOp`, `ghidra.program.model.pcode.PcodeOpAST`
    *   **Reference**: [README.md:76](), [README.md:101-102]()
*   **Basic Block**: A sequence of instructions with one entry point and one exit point.
    *   **Class**: `ghidra.program.model.block.CodeBlock` (via `BasicBlockModel`)
    *   **Reference**: [README.md:57-60]()

### Code Entity Space Mapping
This diagram maps natural language analysis concepts to the specific Ghidra classes used in the snippets.

**Diagram: Analysis Concept to Code Entity**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        CF["Control Flow"]
        DF["Data Flow"]
        SC["Source Code"]
        XR["Cross References"]
    end

    subgraph "Code Entity Space"
        BBM["BasicBlockModel"]
        VNA["VarnodeAST"]
        POA["PcodeOpAST"]
        HF["HighFunction"]
        REF["ReferenceManager.getReferencesTo()"]
    end

    CF --- BBM
    DF --- VNA
    DF --- POA
    SC --- HF
    XR --- REF
```
**Sources:** [README.md:49](), [README.md:57-60](), [README.md:75-76](), [README.md:84](), [README.md:101-103]()

---

## Low-Level Analysis and Emulation

*   **Mnemonic**: The human-readable string representing a machine instruction (e.g., `MOV`, `PUSH`).
    *   **Method**: `Instruction.getMnemonicString()`
    *   **Reference**: [README.md:68]()
*   **EmulatorHelper**: A utility class used to emulate P-Code execution for a program.
    *   **Class**: `ghidra.app.emulator.EmulatorHelper`
    *   **Reference**: [README.md:100]()
*   **Program Slice**: A subset of a program's instructions that affect (or are affected by) a specific value at a specific point.
    *   **Utility**: `ghidra.app.plugin.core.decompile.actions.DecompilerUtils`
    *   **Reference**: [README.md:117]()

---

## Reference Table of Key API Entry Points

| Object | Source | Description |
| :--- | :--- | :--- |
| `currentProgram` | `getState().getCurrentProgram()` | The active program in the Ghidra tool. |
| `monitor` | Script Global Variable | A `TaskMonitor` used to check for cancellation and update progress. |
| `listing` | `currentProgram.getListing()` | Entry point for accessing instructions, data, and comments. |
| `fm` | `currentProgram.getFunctionManager()` | Entry point for iterating and searching functions. |

**Sources:** [README.md:130-132](), [README.md:154-156](), [README.md:174-175]()
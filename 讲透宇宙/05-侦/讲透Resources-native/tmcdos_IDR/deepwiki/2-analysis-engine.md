<!-- source: DeepWiki mcp.deepwiki.com · repo tmcdos/IDR · page 2 Analysis Engine · fetched 2026-11-16 -->

# Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Decompiler.pas](Decompiler.pas)
- [Disasm.pas](Disasm.pas)
- [Infos.pas](Infos.pas)

</details>



The Analysis Engine forms the core processing pipeline of IDR (Interactive Delphi Reconstructor). Its primary purpose is to ingest compiled PE binaries, perform instruction disassembly, extract metadata, RTTI, and resources, apply heuristic pattern matching against compiler idioms, leverage the knowledge base for known RTL/VCL signatures, and translate raw x86 machine code into structured, high-level Pascal constructs via the decompiler.

As this is a parent page, this document provides a high-level overview of the pipeline components. For detailed technical specifications, refer to the linked child sections.

```mermaid
graph TD
    Binary["PEBinaryStream"] --> Disassembler["Disasm.pas:TDIS"]
    Disassembler --> Pipeline["AnalysisPipeline"]
    Pipeline --> InfoExtraction["Infos.pas:InfoRec"]
    Pipeline --> Heuristics["HeuristicEngine"]
    InfoExtraction --> Decompiler["Decompiler.pas:TDecompiler"]
    Heuristics --> Decompiler
    Decompiler --> KB["KnowledgeBase.pas:TKnowledgeBase"]
    
    subgraph "Code Entity Space"
        Disassembler
        InfoExtraction
        Decompiler
        KB
    end
```
Sources: `[Decompiler.pas:1-168](), [Disasm.pas:1-175](), [Infos.pas:1-79]()`

---

## 2.1 Disassembler Layer

The disassembler layer serves as the low-level instruction decoding foundation for IDR. It wraps the external `dis.dll` engine using Delphi wrapper classes such as `TDIS` and helper structures defined in `Disasm.pas` and `Def_disasm` [Disasm.pas:1-175](). It handles opcode tables, register enumerations (`REGA`), operand types (`OPRNDT`), and instruction termination categories (`TRMTA`) [Disasm.pas:25-94]().

For detailed information on opcode tables, register mapping, `TDisInfo` structures, and operand formatting, see [Disassembler Layer](#2.1).

Sources: `[Disasm.pas:1-175]()`

---

## 2.2 Decompiler

The decompiler translates x86 instruction streams into readable, structured Pascal source code [Decompiler.pas:1-168](). Centered around the `TDecompiler` and `TDecompileEnv` classes, it simulates register contexts, FPU stacks, local variables, and high-level language patterns [Decompiler.pas:38-167]().

```mermaid
graph TD
    Env["Decompiler.pas:TDecompileEnv"] --> Context["TDecompileEnv.Regs/FStack"]
    Dec["Decompiler.pas:TDecompiler"] --> Env
    Dec --> Flow["ControlFlowAnalysis"]
    Dec --> Sim["Register&StackSimulation"]
    Flow --> BJL["BJLSeq/BJLlist"]
    Sim --> RTL["SimulateSysCall"]

    subgraph "Decompilation Engine"
        Env
        Context
        Dec
        Flow
        Sim
        BJL
        RTL
    end
```
Sources: `[Decompiler.pas:38-167]()`

### 2.2.1 Control Flow Reconstruction (BJL, Loops, Case, Try)
The decompiler reconstructs high-level control structures from raw jump and branch instructions using BJL (Branch/Jump/Loop) analysis [Decompiler.pas:66-70](). It detects `for`, `while`, `repeat` loops via `TLoopInfo` and `TForInfo` structures, reconstructs `case` statement jump tables, and parses structured exception handling blocks (`try/finally`, `try/except`) [Decompiler.pas:9-36, 120-122]().

Sources: `[Decompiler.pas:9-36, 66-70, 85-101, 120-122]()`

### 2.2.2 Register, Stack and RTL Call Simulation
During the analysis pass, the decompiler tracks the state of general-purpose registers and the floating-point stack (`FStack`) [Decompiler.pas:63-64](). It maps local variables via offsets from the base pointer (`BpBased`), simulates push/pop operations, and recognizes Delphi Run-Time Library (RTL) helper calls, translating them into standard Pascal operators and functions [Decompiler.pas:56-64, 133-167]().

Sources: `[Decompiler.pas:56-64, 133-167]()`

For full details on the translation pipeline, see [Decompiler](#2.2).

---

## 2.3 Heuristic Pattern Matching

IDR uses heuristic pattern matching to recognize common compiler-generated idioms that do not map directly to standard metadata [Decompiler.pas:117-122](). This includes identifying `try` frame prologues, inline `div`/`mod` optimizations for 64-bit integers, stack initialization loops, and Borland Package Library (BPL) export stubs [Decompiler.pas:117-122]().

For more information on idiom rules and matching algorithms, see [Heuristic Pattern Matching](#2.3).

Sources: `[Decompiler.pas:117-122]()`

---

## 2.4 Binary Info Extraction and Resources

Metadata extraction is managed by `Infos.pas`, which defines foundational records like `InfoRec`, `InfoProcInfo`, and `InfoVmtInfo` [Infos.pas:8-57](). These structures maintain procedure prototypes, argument lists, local variables, VMT method tables, and field offsets [Infos.pas:8-43](). Additionally, PE resource parsers reconstruct Delphi form files (`.dfm`) and component hierarchies [Infos.pas:1-79]().

For details on RTTI parsing and resource extraction, see [Binary Info Extraction and Resources](#2.4).

Sources: `[Infos.pas:1-79]()`

---

## 2.5 Knowledge Base

The Knowledge Base (`KnowledgeBase.pas`) provides signature databases and type definitions that allow IDR to automatically identify standard Delphi RTL/VCL functions, classes, and library calls [Infos.pas:5](). It supports fuzzy matching and predefined definitions (`Def_know`) to label unnamed library procedures and reconstruct standard class hierarchies [Infos.pas:5-51]().

For more information on signature storage and matching, see [Knowledge Base](#2.5).

Sources: `[Infos.pas:5-51]()`

---

## 2.6 Background Threads

To keep the user interface responsive during intensive binary analysis passes, IDR offloads work to background worker threads managed via `Threads.pas` and `Def_thread` definitions [Decompiler.pas:68-70](). These threads coordinate decompilation, heuristic scans, and database lookups while reporting real-time progress back to the VCL front end [Decompiler.pas:68-70]().

For details on thread synchronization and progress reporting, see [Background Threads](#2.6).

Sources: `[Decompiler.pas:68-70]()`

---


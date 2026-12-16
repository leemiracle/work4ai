<!-- source: DeepWiki mcp.deepwiki.com · repo SourMesen/Mesen · page 4 Debugger Suite · fetched 2026-11-16 -->

# Debugger Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/Debugger.cpp](Core/Debugger.cpp)
- [Core/Debugger.h](Core/Debugger.h)
- [Core/DebuggerTypes.h](Core/DebuggerTypes.h)
- [Core/MemoryDumper.cpp](Core/MemoryDumper.cpp)
- [Core/MemoryDumper.h](Core/MemoryDumper.h)
- [GUI.NET/Config/DebugInfo.cs](GUI.NET/Config/DebugInfo.cs)
- [GUI.NET/Debugger/frmDebugger.Designer.cs](GUI.NET/Debugger/frmDebugger.Designer.cs)
- [GUI.NET/Debugger/frmDebugger.cs](GUI.NET/Debugger/frmDebugger.cs)
- [InteropDLL/DebugWrapper.cpp](InteropDLL/DebugWrapper.cpp)

</details>



## Purpose and Scope

Mesen's Debugger Suite provides a comprehensive debugging and analysis framework for NES/Famicom emulation. It bridges the C++ emulation core—managed by `Debugger` in [Core/Debugger.h:40-160]()—and the C# WinForms graphical frontend, hosted primarily within `frmDebugger` in [GUI.NET/Debugger/frmDebugger.cs:20-141](). The debugging subsystem supports real-time execution interception, conditional breakpoints, memory dumping and modification, graphics and event inspection, symbol/label management, and low-level trace logging.

As a parent overview page, this document outlines the architecture of the debugging subsystem and links to its specialized child pages for deep technical details.

```mermaid
graph TD
    UI["frmDebugger.cs"] --> Interop["InteropEmu / DebugWrapper.cpp"]
    Interop --> CoreDbg["Debugger.cpp"]
    CoreDbg --> MemDump["MemoryDumper.cpp"]
    CoreDbg --> Disasm["Disassembler.cpp"]
    CoreDbg --> CDL["CodeDataLogger.cpp"]
    CoreDbg --> Evaluator["ExpressionEvaluator.cpp"]

    subgraph "GUI Layer"
        UI
    end
    subgraph "Interop Layer"
        Interop
    end
    subgraph "Core Debugger Layer"
        CoreDbg
        MemDump
        Disasm
        CDL
        Evaluator
    end
```
*Sources: [Core/Debugger.cpp:38-65](), [GUI.NET/Debugger/frmDebugger.cs:20-74](), [InteropDLL/DebugWrapper.cpp:22-55]()*

---

## 4.1 Debugger Core and Breakpoints

The debugger core initializes state monitoring, CPU/PPU step controls, call stack tracking, and condition evaluators. Execution interception is handled through `Debugger::ProcessBreakpoints` in [Core/Debugger.h:146](), evaluating triggers such as memory access operations, CPU cycles, and custom expression rules via `ExpressionEvaluator`. 

For complete details on execution hooks, breakpoint types, expression parsing, code/data logging (CDL), and memory access counters, see [Debugger Core and Breakpoints](#4.1).

*Sources: [Core/Debugger.cpp:38-128](), [Core/Debugger.h:40-160]()*

---

## 4.2 Disassembly and Code Viewers

Disassembly is driven by `Disassembler` [Core/Debugger.cpp:52]() working alongside `DisassemblyInfo`, translating raw PRG ROM bytes into structured 6502 assembly instructions. In the GUI layer, the `ctrlTextbox` rendering engine and code viewers (`ctrlDebuggerCode`, `ctrlSourceViewer`) render instructions, handle zoom levels, display effective addresses, and support inline tooltips and go-to-all searches.

For detailed information on the disassembler engine, code rendering, and viewers, see [Disassembly and Code Viewers](#4.2).

*Sources: [Core/Debugger.cpp:52](), [GUI.NET/Debugger/frmDebugger.Designer.cs:30-41]()*

---

## 4.3 Memory and Watch Tools

Memory inspection and manipulation are centralized in `MemoryDumper` [Core/MemoryDumper.cpp:13](), which handles state reading and writing across CPU memory, PPU memory, VRAM, OAM, palette RAM, and mapper-controlled banks. The frontend interfaces with these through hex views, watch windows, and byte color providers configured in `DebugInfo` [GUI.NET/Config/DebugInfo.cs:117]().

For detailed documentation on memory viewing, `HexBox`, workspaces, and profiling tools, see [Memory and Watch Tools](#4.3).

*Sources: [Core/MemoryDumper.cpp:13-54](), [GUI.NET/Config/DebugInfo.cs:117-155]()*

---

## 4.4 Graphics and Event Debugging

Graphics debugging inspects PPU state, including nametables, pattern tables (CHR ROM/RAM), OAM sprites, and palettes via methods exported in `DebugWrapper.cpp` [InteropDLL/DebugWrapper.cpp:78-83](). Concurrently, the event viewer tracks PPU register writes, mapper register accesses, IRQ/NMI events, and sprite zero hits across frames.

For comprehensive coverage of the PPU viewer, event viewer, APU viewer, and console status, see [Graphics and Event Debugging](#4.4).

*Sources: [InteropDLL/DebugWrapper.cpp:78-83](), [GUI.NET/Config/DebugInfo.cs:155-200]()*

---

## 4.5 Symbols, Labels and Assembler

Symbol management is handled by `LabelManager` [Core/Debugger.cpp:50]() and `Assembler` [Core/Debugger.cpp:51](), enabling the import and export of debugging symbols (such as DBG and NESASM formats), custom Mesen label files, and inline assembly edits that automatically update PRG ROM caches.

For details on symbol importers, label managers, and the built-in assembler, see [Symbols, Labels and Assembler](#4.5).

*Sources: [Core/Debugger.cpp:50-51](), [InteropDLL/DebugWrapper.cpp:58-60]()*

---

## 4.6 Trace Logger and Text Hooker

The `TraceLogger` class [Core/Debugger.cpp:61]() formats instruction traces, register states, CPU/PPU cycles, and memory values into log files or real-time viewing windows. This subsystem also integrates text hookers and character mapping utilities for translating game text output.

For further details on trace formatting, trace log windows, and text hookers, see [Trace Logger and Text Hooker](#4.6).

*Sources: [Core/Debugger.cpp:61](), [GUI.NET/Config/DebugInfo.cs:95-116]()*

---

```mermaid
graph TD
    Dbg["Debugger (Core/Debugger.cpp)"] --> Mem["MemoryDumper (Core/MemoryDumper.cpp)"]
    Dbg --> Dis["Disassembler (Core/Disassembler.cpp)"]
    Dbg --> Lab["LabelManager (Core/LabelManager.cpp)"]
    Dbg --> Asm["Assembler (Core/Assembler.cpp)"]
    Dbg --> Trc["TraceLogger (Core/TraceLogger.cpp)"]
    
    Mem --> MemMgr["MemoryManager"]
    Mem --> Map["BaseMapper"]
    Dis --> MemMgr
    Asm --> Lab

    subgraph "Core Emulation and Debugging Entities"
        Dbg
        Mem
        Dis
        Lab
        Asm
        Trc
        MemMgr
        Map
    end
```
*Sources: [Core/Debugger.cpp:38-65](), [Core/MemoryDumper.cpp:13-21]()*

---


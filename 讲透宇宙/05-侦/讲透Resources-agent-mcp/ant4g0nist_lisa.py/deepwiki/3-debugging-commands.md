<!-- source: DeepWiki mcp.deepwiki.com · repo ant4g0nist/lisa.py · page 3 Debugging Commands · fetched 2026-11-16 -->

# Debugging Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lisa.py](lisa.py)

</details>



The `lisa.py` extension enriches LLDB with a comprehensive suite of interactive debugging commands tailored for exploit development, binary auditing, and reverse engineering [README.md:1-12](), [lisa.py:1-43](). These commands bridge the gap between low-level system states and human-readable analysis by integrating register views, memory inspection, Mach-O binary parsing [lisa.py:1-243](), heuristic crash classification, and offline instruction reference databases. 

As a parent overview, this page categorizes the interactive commands added by `lisa.py` into four main functional areas. Detailed technical breakdowns, output formats, and internal parsing routines are delegated to the respective child pages.

---

## 3.1. Context, Registers, and Memory Views

During iterative debugging and crash analysis, maintaining visibility over the target's execution state is critical. `lisa.py` provides specialized inspection commands that display unified context frames, register banks, stack contents, and memory ranges. These commands format raw LLDB target data into structured, color-coded visual layouts that highlight stack pointers, frame pointers, return addresses, and memory permissions.

The core commands in this category include `context` for a full-state snapshot, `rr` for register inspection, `pstack` and `rstack` for stack visualization, `pmem` and `rmem` for raw memory dumping, and `pbt` for enhanced backtracing. 

For full technical details, output formats, and implementation routines, see [Context, Registers, and Memory Views](#3.1).

```mermaid
graph TD
    UserCmd["User Command Input"] --> Dispatch["LLDB Command Dispatcher"]
    Dispatch --> ContextCmd["context [lisa.py:1-243]()"]
    Dispatch --> RegCmd["rr [lisa.py:1-243]()"]
    Dispatch --> StackCmd["pstack / rstack [lisa.py:1-243]()"]
    Dispatch --> MemCmd["pmem / rmem [lisa.py:1-243]()"]
    
    ContextCmd --> SBTarget["SBTarget & SBFrame State"]
    RegCmd --> SBTarget
    StackCmd --> SBTarget
    MemCmd --> SBTarget
```

Sources: [README.md:1-12](), [lisa.py:1-243]()

---

## 3.2. Binary Inspection Commands

Before and during execution, auditing target binaries for security mitigations and structural properties is essential for exploit development. `lisa.py` embeds robust inspection utilities that analyze Mach-O binaries, load commands, header flags, and security hardening features directly inside LLDB without relying on external tools.

Key utilities include `checksec` for verifying mitigations like PIE, stack canaries, ARC, and NX; `show_header` and `show_lc` for Mach-O header inspection; `aslr` for address space layout randomization status; and `csdis` for Capstone-backed disassembly integration.

For details on the Mach-O parser backends, load command structures, and Capstone integration, see [Binary Inspection Commands](#3.2).

```mermaid
graph TD
    BinaryFile["Target Binary / Mach-O"] --> Parser["Mach-O Parser Backend"]
    Parser --> Checksec["checksec [lisa.py:1-243]()"]
    Parser --> Header["show_header / show_lc [lisa.py:1-243]()"]
    Parser --> Disasm["csdis / Capstone [lisa.py:1-243]()"]
    
    Checksec --> Mitigations["PIE, Canary, ARC, NX Audit"]
    Header --> LoadCommands["Segment & Section Mapping"]
    Disasm --> InstructionDecoder["Architecture Instruction Stream"]
```

Sources: [README.md:1-12](), [lisa.py:1-243]()

---

## 3.3. Exploitability Analysis

Automated crash triage is a cornerstone of vulnerability research and fuzzing campaigns. `lisa.py` implements an automated crash classification engine via the `exploitable` command, adapting established heuristics to evaluate whether a program crash represents a security-relevant vulnerability or a benign fault.

The engine parses stop descriptions, inspects register states and faulting instruction operands, detects memory access types (read vs. write vs. execute), and assesses stack suspicion to categorize crashes into classifications such as *exploitable*, *probably exploitable*, or *not exploitable*.

For deep dives into classification heuristics, `parse_stopDescription`, `is_stack_suspicious`, and access-type detection logic, see [Exploitability Analysis](#3.3).

```mermaid
graph TD
    CrashEvent["Target Crash / EXC_BAD_ACCESS"] --> StopDesc["parse_stopDescription [lisa.py:1-243]()"]
    StopDesc --> Heuristics["Exploitability Heuristics Engine"]
    
    Heuristics --> StackCheck["is_stack_suspicious [lisa.py:1-243]()"]
    Heuristics --> AccessType["Access-Type Detection (Read/Write/Exec)"]
    
    AccessType --> Classification["Crash Classification (Exploitable / Benign)"]
    StackCheck --> Classification
```

Sources: [README.md:1-12](), [lisa.py:1-243]()

---

## 3.4. Instruction Reference (man) and SQL Databases

To assist reverse engineers and exploit developers in understanding architecture-specific instruction semantics without leaving the debugger, `lisa.py` includes an offline instruction manual command (`man`). 

The `man` command queries embedded SQLite instruction reference databases (`resources/archs/arm.sql` and `resources/archs/x86_64.sql`) to retrieve syntax, operand descriptions, flags affected, and behavioral summaries for target instructions.

For information on database schemas, query mechanisms, and instruction coverage, see [Instruction Reference (man) and SQL Databases](#3.4).

```mermaid
graph TD
    UserQuery["man instruction_name"] --> ManCmd["man Command Handler [lisa.py:1-243]()"]
    ManCmd --> SQLiteConn["sqlite3 Database Connection"]
    
    SQLiteConn --> ArmDB["arm.sql"]
    SQLiteConn --> X86DB["x86_64.sql"]
    
    ArmDB --> InstructionDetails["Instruction Syntax, Flags & Semantics"]
    X86DB --> InstructionDetails
```

Sources: [README.md:1-12](), [lisa.py:1-243]()

---


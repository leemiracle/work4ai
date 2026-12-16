<!-- source: DeepWiki mcp.deepwiki.com · repo bdcht/amoco · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/core.py](amoco/arch/core.py)
- [amoco/cas/expressions.py](amoco/cas/expressions.py)
- [amoco/system/core.py](amoco/system/core.py)
- [amoco/ui/render.py](amoco/ui/render.py)
- [amoco/ui/views.py](amoco/ui/views.py)
- [tests/test_arch_x86.py](tests/test_arch_x86.py)

</details>



## Purpose and Scope

This page provides precise technical definitions and code pointers for core `amoco`-specific terms, data structures, classes, and architectural concepts across the framework. It bridges natural language descriptions with their corresponding implementations in the codebase.

Sources: `[amoco/cas/expressions.py:1-12]`, `[amoco/system/core.py:7-15]`, `[amoco/arch/core.py:4-16]()`

---

## 1. Computer Algebra System (CAS) and Expressions

Amoco relies on a symbolic Computer Algebra System (CAS) to represent program states, register contents, and memory values.

*   **`exp`**: The core base class for all symbolic and concrete expressions in amoco, defining attributes like `size`, `sf` (sign flag), and methods for evaluation, substitution, and pretty printing `[amoco/cas/expressions.py:107-123]()`.
*   **`cst`**: Constant expression class representing literal integer values of a specific bit-width `[amoco/cas/expressions.py:50-58]()`.
*   **`slc` (Slicer)**: An expression type representing a bit-slice extraction from another expression (e.g., extracting bits `[7:0]` from a 32-bit register) `[amoco/cas/expressions.py:61-78]()`, `[amoco/cas/expressions.py:227-228]()`.
*   **`vec` (Vector)**: Vector expression type used for SIMD/GPU/multimedia register representations `[amoco/cas/expressions.py:97]()`.
*   **`top`**: Represents an unconstrained, unknown, or top lattice value of a given bit size, returned during abstract evaluation when precise state cannot be determined `[amoco/cas/expressions.py:151-152]()`.
*   **`mapper`**: A mapping object that associates memory locations, registers, or variables with symbolic expressions, tracking program state changes `[amoco/system/core.py:50]()`, `[amoco/system/core.py:74-78]()`.
*   **`fmap` (Functional Map)**: A functional representation mapping instruction effects over machine states (registers and memory) during symbolic execution and static analysis.

```mermaid
graph TD
  subgraph Natural_Language_Space
    A["Base Expression"]
    B["Constant Literal"]
    C["Bit-Slice"]
    D["Vector SIMD"]
    E["Unknown/Top State"]
    F["State Mapper"]
  end
  subgraph Code_Entity_Space
    A -->|"class exp"| AC["amoco/cas/expressions.py:107"]
    B -->|"class cst"| BC["amoco/cas/expressions.py:53"]
    C -->|"slicer / __getitem__"| CC["amoco/cas/expressions.py:227"]
    D -->|"et_vec"| DC["amoco/cas/expressions.py:97"]
    E -->|"top()"| EC["amoco/cas/expressions.py:151"]
    F -->|"class mapper"| FC["amoco/cas/mapper.py"]
  end
```

Sources: `[amoco/cas/expressions.py:50-152]`, `[amoco/cas/expressions.py:227-228]`, `[amoco/system/core.py:50]`, `[amoco/system/core.py:74-78]()`

---

## 2. Architecture and Disassembly

*   **`ispec`**: A function decorator and specification building block used to define instruction decoding patterns, bit-field extraction rules, and operand parsing `[amoco/arch/core.py:11-14]()`.
*   **`ISPECS`**: Collections or lists of compiled instruction specifications evaluated sequentially or via lookup trees by the disassembler to decode raw byte streams.
*   **`uarch` (Microarchitecture)**: A dictionary mapping instruction semantics handlers (`i_*` functions) to instruction mnemonics, defining how each instruction updates the `fmap` or CPU state `[amoco/arch/core.py:53-55]()`, `[amoco/arch/core.py:120-142]()`.
*   **`ModRM`**: The x86 architectural byte field governing memory addressing modes and register operands (`Mod` and `R/M` fields combined with `Reg/Opcode`).
*   **`REX`**: The x86-64 instruction prefix byte used to specify 64-bit operand sizes, extended registers (`r8`-`r15`), and control flags.
*   **`ISPEC directives`**: Declarative syntax rules embedded within architecture definition files to match bit patterns (e.g., `imm`, `reg`, fields).

```mermaid
graph TD
  subgraph Natural_Language_Space
    N1["Instruction Decoder Spec"]
    N2["Microarchitecture Semantics"]
    N3["x86 Addressing Byte"]
    N4["x86-64 Extension Prefix"]
  end
  subgraph Code_Entity_Space
    N1 -->|"ispec decorator"| C1["amoco/arch/core.py:11"]
    N2 -->|"CPU.uarch"| C2["amoco/arch/core.py:53"]
    N3 -->|"ModRM parser"| C3["amoco/arch/x86/"]
    N4 -->|"REX prefix"| C4["amoco/arch/x86/"]
  end
```

Sources: `[amoco/arch/core.py:11-14]`, `[amoco/arch/core.py:53-55]`, `[amoco/arch/core.py:120-142]()`

---

## 3. Memory and System Layer

*   **`MemoryZone`**: Contiguous blocks or segments of virtual memory managed by the memory subsystem, storing raw bytes or symbolic expressions.
*   **`datadiv`**: Data division structures that organize memory zones into logical sections (code, data, BSS, heap, stack).
*   **`CoreExec`**: The foundational task/process base class representing a memory-mapped binary executable program, providing instruction/data fetchers and execution state management `[amoco/system/core.py:28-54]()`.
*   **`EmuData`**: Emulator persistence data structures used to store execution traces, snapshots, and database-backed states (`db.py` ORM).

Sources: `[amoco/system/core.py:28-54]`, `[amoco/system/memory.py:1-18]()`

---

## 4. User Interface and Rendering

*   **`vltable` (Variable Length Table)**: A tabulated data container that utilizes Pygments tokens to structure multi-row, multi-column text representations for terminal and graphical rendering `[amoco/ui/render.py:69-95]()`.
*   **`token`**: A basic render tuple `(TokenType, string)` representing styled lexical units in output streams `[amoco/ui/render.py:16]()`.

Sources: `[amoco/ui/render.py:16]`, `[amoco/ui/render.py:69-95]()`

---

## 5. Static Analysis and Disassembly Strategies

*   **`lsweep` (Linear Sweep)**: A disassembly strategy that decodes instructions sequentially from a starting address to an ending address without following control-flow branches.
*   **`fforward` (Forward Recursive Descent)**: A control-flow-aware disassembly strategy that recursively follows taken and fall-through branches from discovered basic blocks.
*   **`lbackward` (Backward Analysis)**: A solver-assisted backward slicing or analysis strategy used to resolve indirect jumps and complex control-flow targets.

Sources: `[amoco/sa/]`, `[amoco/cfg.py]()`
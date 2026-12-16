<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/ghidra-nanomips · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/languages/nanomips.cspec](data/languages/nanomips.cspec)
- [data/languages/nanomips.pspec](data/languages/nanomips.pspec)
- [data/languages/nanomips.sinc](data/languages/nanomips.sinc)
- [data/languages/nanomips.slaspec](data/languages/nanomips.slaspec)

</details>



## Purpose and Scope

This section provides comprehensive technical definitions for key terms, architectural concepts, and file formats specific to the `ghidra-nanomips` module. It covers Ghidra framework entities, SLEIGH specification constructs, nanoMIPS-specific hardware features (such as CP0 and MT ASE), and compiler conventions used throughout the repository.

---

## 1. Architectural and Framework Terms

### SLEIGH
Ghidra's internal specification language and domain-specific translation engine used to describe processor instruction sets. SLEIGH compiles human-readable instruction descriptions, bitfield tokens, and register definitions into compiled automata that decode raw binary machine code into Ghidra's intermediate representation (p-code).

Sources: `README.md:1-3`()

### slaspec
The primary SLEIGH specification file for a target architecture. For nanoMIPS, `nanomips.slaspec` establishes the endianness, memory spaces, preprocessor macros (such as `REGSIZE`), and includes modular `.sinc` files for token definitions and instruction semantics.

Sources: `data/languages/nanomips.slaspec:1-11`()

### sinc
A modular SLEIGH include file (`.sinc`) used to partition large instruction-set definitions into logical components. In `ghidra-nanomips`, `nanomips.sinc` contains token definitions, variable attachments, and instruction semantics, keeping the main `slaspec` clean.

Sources: `data/languages/nanomips.sinc:1-2`()

### pspec
The Processor Specification XML file (`.pspec`) that configures runtime processor attributes for Ghidra, most notably designating the program counter register (`pc`).

Sources: `data/languages/nanomips.pspec:1-7`()

### cspec
The Compiler Specification XML file (`.cspec`) that defines data organization (such as pointer size), stack pointer designation, return address registers, global memory ranges, and function calling conventions.

Sources: `data/languages/nanomips.cspec:1-72`()

### ldefs
The language definition file (`.ldefs`) that registers processor modules with Ghidra, mapping architecture identifiers, instruction set variants, and processor descriptions to their respective `.pspec`, `.cspec`, and `.sla` compiled binaries.

Sources: `README.md:1-17`()

### opinion
ELF mapping rules or configuration files that instruct Ghidra's binary loader how to match ELF machine header flags and attributes to the correct language definition in `nanomips.ldefs`.

Sources: `README.md:1-17`()

---

## 2. Representation and Hardware Models

### p-code
Ghidra's Register-Transfer Language (RTL) intermediate representation. Instruction semantics written in SLEIGH emit sequences of p-code operations (such as `LOAD`, `STORE`, `BRANCH`, and binary arithmetic ops), which enable platform-agnostic data-flow analysis and decompilation.

Sources: `data/languages/nanomips.sinc:1-2`()

### CP0
Coprocessor 0 (CP0), the privileged resource architecture subsystem in MIPS and nanoMIPS processors. Managed via dedicated system control registers mapped into the register space starting at offset `0x200`.

Sources: `data/languages/nanomips.slaspec:27-51`()

### EVA
Enhanced Virtual Addressing, an architecture extension providing specialized memory segment translation and user/kernel address space mapping modes in MIPS/nanoMIPS implementations.

Sources: `README.md:19-27`()

### MT ASE
Multithreading Application Specific Extension (MT ASE), which adds hardware multithreading support, virtual processing elements (VPEs), and thread contexts (TCs) to the core processor architecture.

Sources: `README.md:19-27`()

---

## 3. SLEIGH Grammar and Implementation Constructs

### context register
A specialized register or state variable within SLEIGH used to store decoding context (such as execution modes or instruction length indicators) that persists across instruction boundaries or dictates how subsequent bits are parsed.

Sources: `data/languages/nanomips.sinc:1-50`()

### reglist
A collection or bitfield grouping of general-purpose registers used in bulk load and store operations (such as SAVE/RESTORE sequences). Register lists map encoded bit values to specific register attachments.

Sources: `data/languages/nanomips.sinc:218-230`()

### REGSIZE
A SLEIGH preprocessor macro defined in the main specification file that sets the default byte-width of general-purpose registers (set to `4` for 32-bit nanoMIPS).

Sources: `data/languages/nanomips.slaspec:3-3`()

### token
A SLEIGH declaration (`define token`) that defines a fixed-width binary word (e.g., 16 bits) and maps named bit ranges to opcode fields, immediate values, or register selectors.

Sources: `data/languages/nanomips.sinc:3-22`(), `data/languages/nanomips.sinc:121-121`(), `data/languages/nanomips.sinc:208-208`()

### constructor
A pattern-matching production rule in SLEIGH grammar that associates a specific instruction bit pattern (built from tokens) with semantic actions that generate p-code.

Sources: `data/languages/nanomips.sinc:1-2`()

---

## 4. Compiler and Calling Convention Elements

### pentry
A parameter entry (`<pentry>`) XML tag inside a compiler specification (`.cspec`) that specifies how function arguments or return values are mapped to registers (such as `a0`-`a7`) or stack offsets.

Sources: `data/languages/nanomips.cspec:21-48`()

### __stdcall
The default function calling convention prototype defined in `nanomips.cspec`, specifying register-based argument passing (`a0` through `a7`), stack-based overflow handling, and registers preserved across calls.

Sources: `data/languages/nanomips.cspec:19-70`()

### load_multiple_base
Internal offset and base register handling logic utilized during multi-register memory load and store instructions.

Sources: `data/languages/nanomips.sinc:1-2`()

---

## 5. System Architecture & Code Mapping Diagrams

The following diagram bridges the high-level architecture specifications to their corresponding codebase entities within `ghidra-nanomips`.

Diagram: System Architecture to Code Entities
```mermaid
graph TD
    ProcessorSpec["Processor Specification"] --> PSpecFile["data/languages/nanomips.pspec"]
    CompilerSpec["Compiler Specification"] --> CSpecFile["data/languages/nanomips.cspec"]
    MainSLEIGH["Main SLEIGH Spec"] --> SlaSpecFile["data/languages/nanomips.slaspec"]
    InstructionSemantics["Instruction Semantics"] --> SincFile["data/languages/nanomips.sinc"]

    PSpecFile --> GhidraEngine["Ghidra Core Engine"]
    CSpecFile --> GhidraEngine
    SlaSpecFile --> GhidraEngine
    SincFile --> GhidraEngine
```
Sources: `data/languages/nanomips.pspec:1-7`(), `data/languages/nanomips.cspec:1-72`(), `data/languages/nanomips.slaspec:1-11`(), `data/languages/nanomips.sinc:1-2`()

The next diagram illustrates how binary instruction tokens flow through the SLEIGH parsing pipeline into p-code generation.

Diagram: Instruction Parsing and Translation Pipeline
```mermaid
graph TD
    RawBinary["Raw Binary Instruction"] --> TokenParsing["Token Definitions nanomips.sinc"]
    TokenParsing --> ConstructorMatching["SLEIGH Constructor Match"]
    ConstructorMatching --> PCodeGeneration["P-Code Emission"]
    PCodeGeneration --> DecompilerAnalysis["Ghidra Decompiler Analysis"]
```
Sources: `data/languages/nanomips.sinc:3-22`(), `data/languages/nanomips.slaspec:1-11`()
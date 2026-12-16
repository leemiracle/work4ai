<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/ghidra-nanomips · page 3 SLEIGH Instruction Semantics · fetched 2026-11-16 -->

# SLEIGH Instruction Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/languages/nanomips.sinc](data/languages/nanomips.sinc)

</details>



## Purpose and Scope

This page provides an architectural overview of instruction decoding and p-code generation for the nanoMIPS processor module in Ghidra. The SLEIGH specification language bridges raw instruction binary data and Ghidra's intermediate language (p-code). The core instruction semantics are primarily implemented in `data/languages/nanomips.sinc` [data/languages/nanomips.sinc:1-298] and related extension include files. 

As a parent page, this document outlines the high-level concepts of token parsing, core semantics, register-list block operations, and multithreading extensions. For deep technical details, refer to the respective child pages.

Sources: `data/languages/nanomips.sinc:1-298`

---

## 3.1 Instruction Decoding: Tokens, Pools, Operands

Instruction decoding in nanoMIPS relies on defining fixed-width token structures—specifically `instrhi`, `instrlo`, and `data16`—each representing 16-bit chunks of instruction stream data [data/languages/nanomips.sinc:3-216]. Because nanoMIPS features variable-length instructions (16-bit, 32-bit, and 48-bit), the decoding architecture uses hierarchical opcode pools (`hi_pool10_6`, `lo_pool15_1`, etc.) to route bit patterns to specific constructors.

Register fields often have complex or disjointed encodings due to the dense packing of the nanoMIPS instruction set architecture (ISA). To handle this, `nanomips.sinc` attaches variables to specialized register lists (e.g., `rt_att`, `rs_att`, `rd3`, and split-bit groups like `rd2_msb0` and `rd2_msb1`) mapping raw bitfields directly to architecture GPRs and zero-registers [data/languages/nanomips.sinc:218-298].

```mermaid
graph TD
    subcode["Natural Language Space"] --> CodeSpace["Code Entity Space"]
    
    subcode -->|"Major Opcode / Pool"| C1["hi_pool10_6 (10, 15)"]
    subcode -->|"Register Target Field"| C2["rt_att (5, 9)"]
    subcode -->|"Disjointed Register MSB"| C3["rd2_msb0 (8, 8)"]
    
    C1 --> SINC1["data/languages/nanomips.sinc:5"]
    C2 --> SINC2["data/languages/nanomips.sinc:35"]
    C3 --> SINC3["data/languages/nanomips.sinc:52"]
    
    SINC2 --> ATTACH["attach variables [...] [ zero at ... ]"]
    ATTACH --> SINC4["data/languages/nanomips.sinc:218-230"]
```

For detailed information on bitfields, token definitions, opcode routing, and disjoint register sub-constructors, see [Instruction Decoding: Tokens, Pools, Operands](#3.1).

Sources: `data/languages/nanomips.sinc:3-298`

---

## 3.2 Core Instruction Semantics

Core instruction semantics map nanoMIPS operations into Ghidra p-code primitives (`INT_ADD`, `INT_AND`, `BRANCH`, `LOAD`, `STORE`, etc.). The language module implements standard arithmetic, bit-manipulation, shifts, conditional branches, and load/store operations within the primary sinc framework. 

System-level instructions, such as Coprocessor 0 (`CP0`) register accesses (e.g., `MFC0`, `MTC0`), are also defined using specialized operand constructors that interact with the processor state spaces declared in the register model.

For detailed breakdown of arithmetic, logic, branching, load/store implementations, and intrinsic p-code transformations, see [Core Instruction Semantics](#3.2).

Sources: `data/languages/nanomips.sinc:1-298`

---

## 3.3 SAVE/RESTORE and Load/Store Multiple

nanoMIPS includes compact function prologue and epilogue instructions (`SAVE`, `RESTORE`, and multi-register load/store variants) to optimize code size. These instructions manipulate register lists simultaneously using specialized bitfield encoders.

In the SLEIGH implementation, these are handled via dedicated register-list constructors such as `reglist_lwm`, `reglist_swm`, and compact size variants (`reglist_sv16`, `rs16`, `sv32`, `rs32`). They rely heavily on base address tracking via `load_multiple_base` semantics to correctly execute sequential memory operations and stack adjustments.

For detailed coverage of register-list constructors and block memory access patterns, see [SAVE/RESTORE and Load/Store Multiple](#3.3).

Sources: `data/languages/nanomips.sinc:1-298`

---

## 3.4 Multithreading Extension (`nanomips_mt.sinc`)

The nanoMIPS Multithreading Application Specific Extension (MT ASE) introduces instructions for thread management, synchronization, and virtual processor control. These instructions are separated into an extension file (`nanomips_mt.sinc`) which is included directly by the primary specification file.

```mermaid
graph TD
    MTConcept["Multithreading ASE Spec"] --> File["nanomips_mt.sinc"]
    File --> MainSinc["nanomips.slaspec include directive"]
    
    subgraph "Code Entity Space"
        MTConcept --> T1["Thread Control Instructions"]
        MTConcept --> T2["Synchronization Primitives"]
        T1 --> E1["MT ASE Constructors"]
        T2 --> E2["P-code generation for TC/VP state"]
    end
```

For detailed specifications of MT ASE instructions, multi-threaded context handling, and integration syntax, see [Multithreading Extension (nanomips_mt.sinc)](#3.4).

Sources: `data/languages/nanomips.sinc:1-298`

---


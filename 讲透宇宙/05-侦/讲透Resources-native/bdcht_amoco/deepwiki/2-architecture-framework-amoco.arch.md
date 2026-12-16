<!-- source: DeepWiki mcp.deepwiki.com · repo bdcht/amoco · page 2 Architecture Framework (amoco.arch) · fetched 2026-11-16 -->

# Architecture Framework (amoco.arch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/arch/avr/cpu.py](amoco/arch/avr/cpu.py)
- [amoco/arch/core.py](amoco/arch/core.py)
- [amoco/arch/io.py](amoco/arch/io.py)
- [tests/test_arch_x86.py](tests/test_arch_x86.py)

</details>



## Purpose and Scope

The `amoco.arch` package provides a generic, instruction set architecture (ISA)-agnostic abstraction framework for binary analysis in Amoco. It defines the core abstractions required to decode, represent, format, parse, and execute instructions across a wide variety of processor architectures. 

The framework centers around key classes such as `CPU`, `disassembler`, `instruction` (extending `icore`), `ispec`, and `Formatter` [amoco/arch/core.py:7-16](). Per-architecture subpackages implement concrete instruction specifications (`spec`), register environments (`env`), microarchitecture semantics (`asm`), pretty-printing formats (`formats`), and assembly parsers.

As a parent page, this section offers a high-level overview of the architectural framework. Detailed technical specifications are documented in the respective child pages linked below.

---

## Architectural Overview and Core Classes

The core decoding and execution pipeline relies on several foundational entities working together:
- `CPU`: Binds an architecture's register environment (`env`), microarchitecture instruction handlers (`asm`), disassembler engine, and program counter expression [amoco/arch/core.py:44-71]().
- `disassembler`: Parses raw byte streams against a tree of `ispec` instruction specifications to instantiate concrete instruction objects.
- `instruction` / `icore`: Represents a decoded instruction, storing its raw bytes, mnemonic, operands, type classification, and providing methods to invoke its semantics [amoco/arch/core.py:92-166]().
- `Formatter`: Transforms instruction objects into formatted strings or token lists for user interfaces.

### Core Architecture Component Relationship

```mermaid
classDiagram
    direction TB
    class CPU {
        +object env
        +dict uarch
        +disassembler disassemble
        +getPC(state)
        +get_data_endian()
    }
    class disassembler {
        +list specs
        +class iclass
        +__call__(istr)
    }
    class instruction {
        +bytes bytes
        +int type
        +ispec spec
        +str mnemonic
        +list operands
        +dict misc
        +address address
        +toks()
    }
    class icore {
        +typename()
        +__call__(fmap)
    }
    class ispec {
        +str format
        +dict fields
    }
    
    CPU --> disassembler : "uses"
    disassembler --> instruction : "instantiates"
    instruction --|> icore : "inherits"
    instruction --> ispec : "references"
```
*Sources: [amoco/arch/core.py:44-166]()*

---

## Instruction Decoding and Execution Flow

When raw bytes are passed to a `CPU` instance, the `disassembler` matches the bit patterns against instruction specifications (`ispec`), constructing an `instruction` object. Invoking the instruction with a functional map (`fmap`) dispatches execution to the corresponding microarchitecture handler (`i_mnemonic`) defined in the architecture's `asm` module [amoco/arch/core.py:128-142]().

### Decoding and Semantics Dispatch Flow

```mermaid
sequenceDiagram
    autonumber
    participant Binary as "BinaryStream"
    participant CPU as "cpu"
    participant Disasm as "disassembler"
    participant Inst as "instruction"
    participant Uarch as "asm (uarch)"

    Binary->>CPU: "disassemble(stream)"
    CPU->>Disasm: "disassemble(istr)"
    Disasm->>Inst: "instantiate (mnemonic, operands)"
    Disasm-->>CPU: "return instruction object"
    CPU->>Inst: "instruction(fmap)"
    Inst->>Uarch: "i_mnemonic(self, fmap)"
    Uarch-->>CPU: "updates fmap state"
```
*Sources: [amoco/arch/core.py:44-142](), [amoco/arch/avr/cpu.py:1-19]()*

---

## Child Pages & Architecture Submodules

The `amoco.arch` package is organized into several core engine components and numerous target-specific architecture backends:

- **2.1 Core Decoding Engine**: [Core Decoding Engine: ispec, instruction, disassembler](#2.1) — Detailed examination of `ispec` format strings, specs trees, prefix handling, preconditions, and microarchitecture semantics binding in `amoco/arch/core.py`.
- **2.2 Formatters and Assembly Parsers**: [Formatters and Assembly Parsers](#2.2) — Token-based pretty printers (Intel, AT&T, binutils, macOS) and `pyparsing`-based assembly parsers across architectures.
- **2.3 x86 and x86-64 Backends**: [x86 and x86-64 Backends](#2.3) — Comprehensive coverage of IA-32 and Intel 64 instruction specifications, ModRM/REX decoding, instruction semantics (`asm.py`), FPU, and SSE/MMX extensions [tests/test_arch_x86.py:1-259]().
- **2.4 ARM Backends (v7/Thumb and v8/AArch64)**: [ARM Backends (v7/Thumb and v8/AArch64)](#2.4) — ARMv7 ARM/Thumb/Thumb2 specifications, formats, and semantics, along with the ARMv8 64-bit AArch64 backend.
- **2.5 SPARC, MIPS and PowerPC Backends**: [SPARC, MIPS and PowerPC Backends](#2.5) — SPARC v8 spec/format/synthetic renaming, MIPS R3000, and PPC32 e200 architecture backends.
- **2.6 Microcontroller, VM and Misc Backends**: [Microcontroller, VM and Misc Backends](#2.6) — Embedded and alternative architecture implementations including MSP430, AVR [amoco/arch/avr/cpu.py:1-19](), PIC, Z80/GameBoy, TriCore, V850, w65c02, SuperH, RISC-V, eBPF, WASM, DWARF expression machine, and IO port abstractions [amoco/arch/io.py:9-49]().

---
*Sources: [amoco/arch/core.py:1-166](), [amoco/arch/avr/cpu.py:1-19](), [amoco/arch/io.py:9-49](), [tests/test_arch_x86.py:1-259]()*

---


<!-- source: DeepWiki mcp.deepwiki.com · repo NaC-L/Mergen · page 2 Core Lifting System · fetched 2026-11-16 -->

# Core Lifting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake.toml](cmake.toml)
- [lifter/core/LifterClass.hpp](lifter/core/LifterClass.hpp)
- [lifter/core/LifterStages.hpp](lifter/core/LifterStages.hpp)

</details>



This document describes the core binary lifting process in Mergen: how x86/x86-64 machine code is transformed into LLVM IR. It covers the entry points, lifting loop, instruction processing pipeline, and the template-based lifter architecture.

For information about the lifter entry points and orchestration, see [Lifter Entry Points](#2.1). For details on the template-based architecture and state management, see [lifterClass Architecture](#2.2). For specific instruction semantics, see [Instruction Semantics](#2.3). For disassembler backend details, see [Disassembler Backends](#2.4). For binary file parsing and PE integration, see [Binary File Parsing](#2.5).

## Overview

The core lifting system orchestrates the conversion of binary instructions into LLVM IR through a multi-stage pipeline:

```mermaid
graph TD
    MAIN["main()"]
    APP["LifterApplication::run()"]
    PIPE["runLifterPipeline()"]
    LIFTBB["liftBasicBlockFromAddress()"]
    LIFTADDR["liftAddress()"]
    DISASM["runDisassembler()"]
    LIFTSEM["liftInstructionSemantics()"]
    IR["LLVM IR"]
    
    MAIN --> |"instantiates"| APP
    APP --> PIPE
    PIPE --> |"for each unvisited block"| LIFTBB
    LIFTBB --> |"while !finished"| LIFTADDR
    LIFTADDR --> DISASM
    DISASM --> |"MergenDisassembledInstruction"| LIFTSEM
    LIFTSEM --> |"generates"| IR
    
    PIPE --> |"configures"| POLICY["MemoryPolicy"]
    PIPE --> |"loads"| FILE["FileReader"]
    
    style MAIN fill:#f9f9f9
    style LIFTSEM fill:#f9f9f9
    style IR fill:#f9f9f9
```

**Diagram: Core Lifting Pipeline**

The pipeline begins with `main()`, which initializes the `LifterApplication` and invokes the lifting pipeline. The pipeline processes each basic block by iteratively lifting instructions until control flow changes. Each instruction is disassembled, semantically lifted to LLVM IR, and architectural state is updated accordingly.

Sources: [lifter/core/Lifter.cpp:21-48](), [lifter/core/LifterApplication.hpp:51-95](), [lifter/core/LifterPipeline.hpp:14-55]()

## Entry Points

### Lifter Orchestration

The system entry point is located in `lifter/core/Lifter.cpp`, which utilizes `LifterApplication` to handle command-line argument parsing and execution flow.

| Component | File | Responsibility |
|-----------|------|----------------|
| **main()** | [lifter/core/Lifter.cpp:21-48]() | Entry point, initializes `LifterApplication`. |
| **LifterApplication** | [lifter/core/LifterApplication.hpp:20-100]() | Orchestrates the lifter execution, manages global state, and handles CLI. |
| **runLifterPipeline** | [lifter/core/LifterPipeline.hpp:14-55]() | The primary driver function that executes the lifting stages. |

For details, see [Lifter Entry Points](#2.1).

## Lifter Class Architecture

### Template-Based Design

Mergen uses a CRTP (Curiously Recurring Template Pattern) for its lifter implementation to achieve compile-time polymorphism without virtual function overhead.

```mermaid
graph TD
    BASE["lifterClassBase&lt;Derived, Mnemonic, Register, DisassemblerBase&gt;"]
    CON["lifterConcolic&lt;&gt;"]
    SYM["lifterSymbolic&lt;&gt;"]
    
    CONCEPT["lifterConcept"]
    
    BASE --> |"CRTP inheritance"| CON
    BASE --> |"CRTP inheritance"| SYM
    CONCEPT -.-> |"validates"| BASE
    
    DISASM1["ZydisDisassembler"]
    DISASM2["IcedDisassembler"]
    
    BASE --> |"template param"| DISASM1
    BASE --> |"template param"| DISASM2
    
    style BASE fill:#f9f9f9
```

**Diagram: Lifter Class Hierarchy**

The base class `lifterClassBase` [lifter/core/LifterClass.hpp:227-260]() defines the common interface, while `lifterConcolic` and `lifterSymbolic` provide specific implementations for state management and control flow exploration.

For details, see [lifterClass Architecture](#2.2).

## Instruction Processing

### Semantic Lifting

Instructions are decoded into a `MergenDisassembledInstruction` format and then dispatched to semantic lifting functions. Mergen supports over 140 x86-64 opcodes, organized by category:

- **Arithmetic**: `add`, `sub`, `mul`, `div` [lifter/semantics/Semantics_Arithmetic.ipp:1-200]()
- **Bitwise**: `and`, `or`, `xor`, `shl`, `shr` [lifter/semantics/Semantics_Bitwise.ipp:1-150]()
- **Control Flow**: `jmp`, `call`, `ret`, `jcc` [lifter/semantics/Semantics_ControlFlow.ipp:1-300]()

The dispatch mechanism uses the `x86_64_opcodes.x` macro system to map mnemonics to `lift_` functions [lifter/core/Semantics.h:1-50]().

For details, see [Instruction Semantics](#2.3).

## Disassembler Backends

Mergen abstracts the underlying disassembly engine through the `CommonDisassembler` interface [lifter/disasm/CommonDisassembler.hpp:10-45](). It supports two primary backends:

1. **Zydis**: High-performance x86/x86-64 disassembler [lifter/disasm/ZydisDisassembler.hpp:15-80]().
2. **Iced**: Modern x86/x86-64 disassembler, integrated via a Rust FFI layer (`icpped_rust`) [lifter/disasm/IcedDisassembler.hpp:12-75]().

For details, see [Disassembler Backends](#2.4).

## Binary File Parsing

Binary analysis begins with parsing the input PE file. Mergen uses the `linux-pe` library to navigate headers and sections.

- **FileReader**: Handles raw file I/O and RVA-to-offset mapping [lifter/memory/FileReader.hpp:10-60]().
- **RuntimeImageContext**: Manages the virtual memory layout of the loaded image [lifter/core/RuntimeImageContext.hpp:15-55]().
- **Auto-Outlining**: PE exports and `.pdata` exception directories are parsed to automatically configure the function inlining policy [lifter/core/LifterStages.hpp:35-147]().

For details, see [Binary File Parsing](#2.5).

Sources: [lifter/core/LifterClass.hpp:227-260](), [lifter/core/LifterStages.hpp:35-147](), [lifter/core/LifterPipeline.hpp:14-55](), [lifter/disasm/CommonDisassembler.hpp:10-45](), [lifter/memory/FileReader.hpp:10-60]()

---


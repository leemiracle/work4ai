<!-- source: DeepWiki mcp.deepwiki.com · repo revng/revng · page 4 Binary Lifting · fetched 2026-11-16 -->

# Binary Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Lift/Lift.h](include/revng/Lift/Lift.h)
- [include/revng/Support/IRHelpers.h](include/revng/Support/IRHelpers.h)
- [lib/Lift/CodeGenerator.cpp](lib/Lift/CodeGenerator.cpp)
- [lib/Lift/DropHelperCallsPass.h](lib/Lift/DropHelperCallsPass.h)
- [lib/Lift/InstructionTranslator.cpp](lib/Lift/InstructionTranslator.cpp)
- [lib/Lift/JumpTargetManager.cpp](lib/Lift/JumpTargetManager.cpp)
- [lib/Lift/JumpTargetManager.h](lib/Lift/JumpTargetManager.h)
- [lib/Lift/Lift.cpp](lib/Lift/Lift.cpp)
- [lib/Lift/RootAnalyzer.cpp](lib/Lift/RootAnalyzer.cpp)
- [lib/Lift/VariableManager.cpp](lib/Lift/VariableManager.cpp)
- [lib/Support/IRHelpers.cpp](lib/Support/IRHelpers.cpp)

</details>



Binary lifting is the foundational process of translating machine code instructions from an input binary into LLVM IR using LibTcg. This page provides a high-level overview of the lifting architecture, orchestration, jump target management, instruction translation, and state management.

For details on preceding steps, see [Binary Import and Analysis](#3). For subsequent processing, see [Early Function Analysis and Isolation](#5).

Sources: [lib/Lift/CodeGenerator.cpp:1-61](), [include/revng/Support/IRHelpers.h:1-36]()

---

## 4.1. Code Generation Overview

The code generation subsystem is responsible for orchestrating the overall translation process. The core component, `CodeGenerator`, initializes the target LLVM module, sets up architecture-specific data layouts, and links both the declarative helper modules (`HelpersModule`) and early-linked modules (`EarlyLinkedModule`) into the translation context [lib/Lift/CodeGenerator.cpp:153-191]().

```mermaid
graph TB
    subgraph "Orchestration"
        CG["CodeGenerator [lib/Lift/CodeGenerator.cpp:153-191]()"]
    end
    
    subgraph "Support Modules"
        HLP["HelpersModule [lib/Lift/CodeGenerator.cpp:169-171]()"]
        EARLY["EarlyLinkedModule [lib/Lift/CodeGenerator.cpp:173-181]()"]
    end
    
    CG --> HLP
    CG --> EARLY

    style CG fill:#f9f9f9
    style HLP fill:#f9f9f9
    style EARLY fill:#f9f9f9
```

For details, see [Code Generation Overview](#4.1).

Sources: [lib/Lift/CodeGenerator.cpp:153-191]()

---

## 4.2. Jump Target Management and CFG Discovery

Discovering control flow entry points and structuring basic blocks is managed by `JumpTargetManager` and `RootAnalyzer`. They track known jump targets via `JumpTargetReason` flags, manage dispatchers, and resolve indirect branches utilizing value materialization and static data analysis [lib/Lift/JumpTargetManager.h:156-219](), [lib/Lift/RootAnalyzer.cpp:44-46]().

```mermaid
graph TB
    subgraph "Control Flow Discovery"
        JTM["JumpTargetManager [lib/Lift/JumpTargetManager.h:156-219]()"]
        RA["RootAnalyzer [lib/Lift/RootAnalyzer.cpp:44-46]()"]
    end
    
    JTM --> RA

    style JTM fill:#f9f9f9
    style RA fill:#f9f9f9
```

For details, see [Jump Target Management and CFG Discovery](#4.2).

Sources: [lib/Lift/JumpTargetManager.h:156-219](), [lib/Lift/RootAnalyzer.cpp:44-46]()

---

## 4.3. Instruction Translation

The `InstructionTranslator` component handles the core translation of LibTcg intermediate instructions into equivalent LLVM IR operations [lib/Lift/InstructionTranslator.cpp:43-51](). It maps arithmetic, logical, and memory access opcodes while emitting instruction-boundary markers (`newpc`) for tracking and disassembly [lib/Lift/InstructionTranslator.cpp:46-139]().

```mermaid
graph TB
    subgraph "Translation Unit"
        IT["InstructionTranslator [lib/Lift/InstructionTranslator.cpp:43-51]()"]
        TCG["LibTcg Instruction Stream"]
    end
    
    TCG --> IT

    style IT fill:#f9f9f9
    style TCG fill:#f9f9f9
```

For details, see [Instruction Translation](#4.3).

Sources: [lib/Lift/InstructionTranslator.cpp:43-51]()

---

## 4.4. Variable and State Management

CPU registers and temporary variables are managed by `VariableManager`, which maps offsets within QEMU's CPU state structures to LLVM global variables known as CPU State Variables (CSVs) [lib/Lift/VariableManager.cpp:144-185](). It also handles QEMU helper function calls, tracking register reads and writes across helper boundaries.

```mermaid
graph TB
    subgraph "State Layer"
        VM["VariableManager [lib/Lift/VariableManager.cpp:144-185]()"]
    end

    style VM fill:#f9f9f9
```

For details, see [Variable and State Management](#4.4).

Sources: [lib/Lift/VariableManager.cpp:144-185]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo dmaivel/libdecomp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [include/libdecomp/libdecomp.h](include/libdecomp/libdecomp.h)
- [libdecomp/version.c](libdecomp/version.c)

</details>



`libdecomp` is a library designed to transform multi-architecture bytecode into high-level source code. It provides a modular pipeline that separates instruction decoding (backends) from the structural reconstruction of logic and the final source code generation (formatters).

The library is written in C and supports X86, X86-64, and ARM64 architectures through built-in integrations with the Capstone and Zydis disassembly frameworks.

### System Architecture

The core of `libdecomp` is the `DCProgram` structure [include/libdecomp/libdecomp.h:226-241](), which manages the lifecycle of a decompilation session. The process is divided into three primary layers:

1.  **Native Layer**: Discovery of routines and basic blocks from raw instructions.
2.  **IL Layer**: Lifting of native instructions into a platform-agnostic Intermediate Language (`DCLangInstruction`) [include/libdecomp/libdecomp.h:153-162]().
3.  **Control Layer**: Reconstruction of high-level control flow structures (IF, WHILE, etc.) into a `DCControlNode` tree [include/libdecomp/libdecomp.h:175-187]().

#### Data Flow and Code Entity Mapping

The following diagram illustrates how high-level decompilation concepts map to specific structures and functions within the codebase.

**Decompilation Pipeline Mapping**
```mermaid
graph TD
    subgraph "Native Space"
        A["Raw Instructions"] --> B["DC_ProgramSetImage"]
        B --> C["split_routines"]
        C --> D["DCNativeRoutine"]
        D --> E["DCNativeBasicBlock"]
    end

    subgraph "Intermediate Representation"
        E --> F["lift_instruction (Backend VTable)"]
        F --> G["DCLangRoutine"]
        G --> H["DCLangBasicBlock"]
        H --> I["DCLangInstruction"]
    end

    subgraph "Structural Analysis"
        I --> J["dc_traverse"]
        J --> K["DCControlNode (CFG)"]
        K --> L["dc_optimizer_copy_propagation"]
    end

    subgraph "Output Generation"
        L --> M["DC_ProgramDecompile"]
        M --> N["DCFormatterImplementation"]
        N --> O["Source Code (C, Zig, etc.)"]
    end
```
Sources: [include/libdecomp/libdecomp.h:226-241](), [include/libdecomp/libdecomp.h:175-187](), [include/libdecomp/libdecomp.h:189-201]().

### Core Components

#### Disassembler Backends
`libdecomp` uses a pluggable backend system defined by the `DCDisassemblerBackend` interface. This allows the library to remain architecture-agnostic while leveraging specialized disassemblers like Capstone or Zydis for instruction semantics.
*   For details, see [Disassembler Backends](#3).

#### Optimization Pipeline
The library includes an optimizer that operates on the IL layer. It handles tasks such as copy propagation and dead code elimination to produce cleaner, more readable output. The optimization intensity is controlled via `DC_ProgramSetOptimizationLevel` [include/libdecomp/libdecomp.h:303-306]().
*   For details, see [Optimization Passes](#2.4).

#### Formatter System
The final stage of the pipeline uses the `DCFormatterContext` [include/libdecomp/libdecomp.h:255]() to emit code in various programming languages. Built-in support is provided for C, Zig, Python, and a simplified expression format.
*   For details, see [Formatter System](#4).

### Integration Overview

Integrating `libdecomp` into an application typically involves initializing a `DCProgram`, configuring its backend and formatter, and providing a query callback to access instruction data.

**Library Entry Point Association**
```mermaid
graph LR
    subgraph "User Application"
        Init["DC_ProgramCreate"]
        Config["DC_ProgramSetBackend"]
        Image["DC_ProgramSetImage"]
    end

    subgraph "libdecomp Internals"
        Init --> P["DCProgram Struct"]
        Config --> B["DCDisassemblerBackend"]
        Image --> Q["DCProgramQueryInstructionCallback"]
    end

    subgraph "Execution"
        Run["DC_ProgramDecompile"]
        Run --> Pipe["Internal Pipeline"]
    end
```
Sources: [include/libdecomp/libdecomp.h:272-306](), [include/libdecomp/libdecomp.h:11]().

### Next Steps

To begin using or contributing to `libdecomp`, refer to the following child pages:

*   **[Getting Started](#1.1)**: Instructions for building the library and running the provided examples.
*   **[Public API Reference](#1.2)**: Detailed documentation of the `DC_` prefixed functions used to interface with the library.
*   **[Core Architecture and Decompilation Pipeline](#2)**: A deep dive into the transformation pipeline from bytes to nodes.

---


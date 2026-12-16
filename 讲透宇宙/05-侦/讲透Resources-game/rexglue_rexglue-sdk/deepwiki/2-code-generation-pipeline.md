<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · page 2 Code Generation Pipeline · fetched 2026-11-16 -->

# Code Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/codegen/codegen_context.h](include/rex/codegen/codegen_context.h)
- [include/rex/codegen/config.h](include/rex/codegen/config.h)
- [include/rex/codegen/function_graph.h](include/rex/codegen/function_graph.h)
- [include/rex/codegen/function_node.h](include/rex/codegen/function_node.h)
- [include/rex/codegen/function_scanner.h](include/rex/codegen/function_scanner.h)
- [src/codegen/analyze.cpp](src/codegen/analyze.cpp)
- [src/codegen/builders/builder_context.h](src/codegen/builders/builder_context.h)
- [src/codegen/builders/context.cpp](src/codegen/builders/context.cpp)
- [src/codegen/codegen.cpp](src/codegen/codegen.cpp)
- [src/codegen/codegen_context.cpp](src/codegen/codegen_context.cpp)
- [src/codegen/config.cpp](src/codegen/config.cpp)
- [src/codegen/function_graph.cpp](src/codegen/function_graph.cpp)
- [src/codegen/function_scanner.cpp](src/codegen/function_scanner.cpp)
- [src/codegen/phase_discover.cpp](src/codegen/phase_discover.cpp)
- [src/codegen/phase_gapfill.cpp](src/codegen/phase_gapfill.cpp)
- [src/codegen/phase_helpers.h](src/codegen/phase_helpers.h)
- [src/codegen/phase_merge.cpp](src/codegen/phase_merge.cpp)
- [src/codegen/phase_register.cpp](src/codegen/phase_register.cpp)
- [src/codegen/phase_scan.cpp](src/codegen/phase_scan.cpp)
- [src/codegen/phase_validate.cpp](src/codegen/phase_validate.cpp)

</details>



## Overview

The Code Generation Pipeline transforms Xbox 360 PowerPC binaries (commonly in XEX format) into portable C++ source code through a structured static recompilation process. This transformation involves multiple phases that analyze the binary’s executable regions, discover function boundaries, construct a detailed function dependency graph, translate PowerPC instructions to high-level C++ constructs, and finally emit organized C++ source code suitable for compilation.

Central to this pipeline is the `CodegenContext` which consolidates binary data, decoded instructions, function analysis, and configuration. The pipeline advances in sequential phases, each focusing on a distinct aspect of code recovery and generation.

The process supports manual configuration overrides, exception handling, and maintains correctness and completeness through iterative analysis and resolution.

This page provides a high-level summary of the pipeline’s stages and core components, linking to detailed child pages for each aspect.

---

## Complete Pipeline Architecture

The pipeline operates as a series of interconnected phases organized around core data structures and orchestrated through the `Analyze` function. The stages transform raw binary input plus configuration into final emitted C++ source output.

### Pipeline Flow Diagram

```mermaid
graph TB
    subgraph "Input Space"
        XEX["XEX Binary"]
        Config["RecompilerConfig<br/>(TOML)"]
    end
    
    subgraph "Phase 1: Analysis [analyze.cpp]"
        Register["phases::Register<br/>Imports/Exports"]
        Scan["phases::Scan<br/>Code/Data regions"]
        Discover["phases::Discover<br/>FunctionScanner"]
        GapFill["phases::GapFill<br/>Uncovered regions"]
    end
    
    subgraph "Phase 2: Graph [function_graph.cpp]"
        FGraph["FunctionGraph"]
        FNode["FunctionNode"]
        Merge["phases::Merge<br/>Resolve Jumps"]
        Validate["phases::Validate"]
    end
    
    subgraph "Phase 3: Codegen [instruction_dispatch.cpp,recompiler.cpp]"
        Dispatch["InstructionDispatch<br/>(DispatchInstruction)"]
        Builders["Instruction Builders<br/>(builders/ *.cpp)"]
        Emitter["BuilderContext & CodeEmitter"]
    end
    
    subgraph "Phase 4: Output [codegen_writer.cpp]"
        Templates["TemplateRegistry<br/>(Inja templating)"]
        Writer["CodegenWriter"]
        CPP["C++ Source (*.cpp, *.h)"]
    end
    
    XEX --> Register
    Config --> Register
    Register --> Scan
    Scan --> Discover
    Discover --> GapFill
    GapFill --> FGraph
    FGraph --> Merge
    Merge --> Validate
    Validate --> Dispatch
    Dispatch --> Builders
    Builders --> Emitter
    Emitter --> Writer
    Writer --> Templates
    Templates --> CPP
```

This diagram illustrates the linear progression beginning with raw binary and configuration input, moving through analysis and function graph construction, instruction translation, and culminating with the generation of C++ source files.

**Sources:**  
[src/codegen/analyze.cpp:26-89](),  
[src/codegen/codegen.cpp:21-92]()

---

## Core Components

| Component                | Class / Namespace              | Role                                                                                              |
|-------------------------|-------------------------------|--------------------------------------------------------------------------------------------------|
| **Context**             | `CodegenContext`              | Central container holding the loaded `BinaryView`, decoded instructions (`DecodedBinary`), the `FunctionGraph`, and configuration options. Manages pipeline state. <br/>[src/codegen/codegen_context.cpp:26-82]() |
| **Binary Access**       | `BinaryView`                  | Provides memory section lookup, address translation, and raw binary access within loaded modules. <br/>[src/codegen/binary_view.cpp:1-40]() |
| **Disassembly**         | `DecodedBinary`               | Caches PowerPC instruction decodings across binary for scan and discovery phases. <br/>[src/codegen/decoded_binary.cpp:1-50]() |
| **Function Scanner**    | `FunctionScanner`              | Implements recursive, heuristic-driven discovery of functions and basic blocks, including jump table detection. <br/>[src/codegen/function_scanner.cpp:33-171]() |
| **Function Graph**      | `FunctionGraph`, `FunctionNode` | Manages function lifecycle states (registered, discovered, sealed), unresolved jumps, merging and final validation of function boundaries. <br/>[src/codegen/function_graph.cpp:40-160]() |
| **Instruction Dispatch**| `DispatchInstruction`           | Maps PowerPC opcodes to their corresponding builder functions for instruction translation. Reports unimplemented instructions. <br/>[src/codegen/instruction_dispatch.cpp:1-60]() |
| **Instruction Builders**| Multiple builder modules        | Contains logic for translating instruction categories (memory operations, branches, arithmetic, floating point, vector) into C++ instructions. <br/>[src/codegen/builders/arithmetic.cpp:10-80]() |
| **Code Generator**      | `BuilderContext`, `CodegenWriter` | Coordinates emitting fully formed C++ translation units, manages local variables, and writes output files using the Inja templating system. <br/>[src/codegen/codegen_writer.cpp:140-210]() |
| **Configuration**       | `RecompilerConfig`              | TOML-driven layered configuration supporting manual overrides for functions, jump tables, mid-asm hooks, and codegen options. <br/>[include/rex/codegen/config.h:60-155](), [src/codegen/config.cpp:14-175]() |

---

## Phase 1: Binary Analysis & Block Discovery

This phase inspects the binary's executable sections and applies heuristics to find function start points as well as basic blocks within each function.

- **Register:** Add imports, declared helpers, and manual config hints as root entry points in the function graph, priming the discovery phase. Implements `phases::Register`. [src/codegen/phase_register.cpp:1-40]()
- **Scan:** Decode the entire binary to differentiate code and data regions through linear sweep and heuristics around invalid instruction density. This is handled by `phases::Scan`. [src/codegen/phase_scan.cpp:1-60]()
- **Discover:** Use `FunctionScanner` to recursively trace function control flow, detect jump tables, and identify call targets. This phase builds up `FunctionBlocks` containing discovered blocks, instructions, jump tables, and outgoing calls. [src/codegen/phase_discover.cpp:30-190]()

Iterative exploration continues until all executable areas are covered. This provides a robust foundation for building a function-level map of the code.

For details, see [Binary Analysis & Block Discovery](#2.1).

---

## Phase 2: Function Graph & Resolution

This stage constructs a comprehensive function call graph, resolves indirect jumps and calls, merges function chunks, and validates function boundaries.

- **Merge:** Resolves all outstanding unresolved jumps by comparing known functions, imports, and labels. Performs iterative passes until no further changes occur. Seals functions that have all branches resolved. [src/codegen/phase_merge.cpp:30-80]()
- **GapFill:** Detects and incorporates any uncovered code regions as additional functions, typically filling holes missed by discovery, while filtering out exception handler data patterns. [src/codegen/phase_gapfill.cpp:30-170]()
- **Validate:** Ensures functions have valid sizes and addresses, flags warnings for anomalies like discontinuous functions or unimplemented instructions, preparing for code emission. [src/codegen/phase_validate.cpp:30-100]()

The `FunctionGraph` manages `FunctionNode`s’ lifecycle states:  
- `kRegistered` (discovered but not yet decoded),  
- `kDiscovered` (with blocks and instructions known), and  
- `kSealed` (fully resolved and ready for generation).

For more, see [Function Graph & Resolution](#2.2).

---

## Phase 3: Instruction Translation

This phase converts PowerPC machine instructions into a high-level intermediate representation, eventually emitting C++ source.

- **Instruction Dispatch System:** The `DispatchInstruction` system performs static dispatch of over 600 PowerPC opcodes to dedicated specialized builder functions. It ensures efficient per-instruction decoding and handles reporting of unsupported instructions to improve coverage. [src/codegen/instruction_dispatch.cpp:1-60]()
- **Instruction Builders:** The translation is modularized into seven major builder categories, including:  
  - Memory & Load/Store builders  
  - Control Flow & Branch builders  
  - Arithmetic & Logical builders  
  - Floating Point & Vector builders  
Each builder uses the `BuilderContext` which tracks registers, local variables, CSR state, and active jump tables, assisting in generating optimal C++ code. The builder architecture emphasizes maintainability and extensibility. [src/codegen/builders/builder_context.cpp:1-211](), [src/codegen/builders/builder_context.h:1-212]()

- **Register localization:** Configuration flags in `RecompilerConfig` enable promotion of some guest registers (GPRs, CRs, CTR, XER) to local C++ variables for cleaner, more efficient code. [include/rex/codegen/config.h:90-115]()

For details, see [Instruction Dispatch System](#2.3) and [Instruction Builders](#2.4).

---

## Phase 4: Code Emission & Output Generation

In the final phase, the translated intermediate representation is emitted into output C++ source files, organized per project conventions.

- **CodegenWriter:** Handles output directory management, file generation, incremental writes, cleanup of stale files, and batching of multiple functions per output module. [src/codegen/codegen_writer.cpp:140-210]()
- **Template Registry:** Uses the Inja templating system to produce flexible and readable C++ headers, source files, and build configurations based on project templates. This allows customization and incremental enhancements to output formatting and structure. [src/codegen/template_registry.cpp:15-75]()
- **rexcrt mapping:** Maps guest CRT function names to their addresses in the binary, enabling generation of shim functions or direct calls in emitted code. [src/codegen/config.cpp:150-180]()

This step also performs optimization such as local variable allocation for registers, and generates metadata for exception handling.

See [Code Emission & Output Generation](#2.5) for comprehensive details.

---

## Configuration & Manual Overrides

`RecompilerConfig` is a layered, TOML-driven configuration system allowing manual control and tuning of codegen behavior.

- Supports explicit function entry points and chunk declarations to handle discontinuous functions.
- Allows overriding or hinting jump table addresses and structures.
- Supports mid-assembly hooks for injection of custom assembly within emitted code.
- Provides flags for register promotion, exception handler generation, and DLL module marking.
- `rexcrt` section maps known CRT APIs to addresses, integrating guest runtime support.
- Supports recursive inclusion of config files with predictable merge semantics (scalars last-wins, tables additive).
- Validates configuration correctness before starting pipeline.

For full config details, see [Codegen Configuration](#2.6).

---

## Bridging Concepts: From Pipeline Space to Code Entities

These diagrams help relate the natural language phases of the pipeline to specific code entities and source files, assisting developers in navigating and extending the SDK.

### Diagram: Analysis Pipeline and Function Graph Components

```mermaid
classDiagram
    class CodegenContext {
        +config: RecompilerConfig
        +binary: BinaryView
        +graph: FunctionGraph
        +decoded: DecodedBinary
    }
    class AnalyzePhases {
        <<namespace>>
        +Register()
        +Scan()
        +Discover()
        +GapFill()
        +Merge()
        +Validate()
    }
    class FunctionScanner {
        +discoverBlocks(entry_point, pdata_size)
        +detect_jump_table(bctr_addr)
    }
    class FunctionGraph {
        +addFunction(...)
        +tryResolveFunction(...)
        +sealAllReady()
    }
    class FunctionNode {
        +base()
        +size()
        +discover(...)
        +seal()
    }

    CodegenContext --> FunctionGraph : owns
    CodegenContext --> FunctionScanner : uses
    AnalyzePhases ..> CodegenContext : modifies
    AnalyzePhases ..> FunctionScanner : calls
    AnalyzePhases ..> FunctionGraph : calls
    FunctionGraph "1" --> "*" FunctionNode : manages
```

### Diagram: Instruction Translation & Emission Components

```mermaid
classDiagram
    class DispatchInstruction {
        +opcode_table[600+]
        +dispatch(instruction)
    }
    class BuilderContext {
        +emitCode(...)
        +registerHelpers
    }
    class InstructionBuilders {
        +MemoryBuilders
        +BranchBuilders
        +ArithmeticBuilders
        +VectorBuilders
    }
    class CodegenWriter {
        +write(force)
    }
    class TemplateRegistry {
        +render(template_name, json_data)
    }

    DispatchInstruction --> BuilderContext : invokes
    BuilderContext --> InstructionBuilders : groups of builder functions
    BuilderContext --> CodegenWriter : generates code strings
    CodegenWriter --> TemplateRegistry : uses to render files
```

---

## Summary

The ReXGlue SDK's Code Generation Pipeline converts raw Xbox 360 binary PowerPC code into portable and maintainable C++ through a rigorously phased approach. Starting from binary analysis and block discovery, progressing through function graph resolution and instruction dispatch, and culminating in efficient code emission powered by templating and configuration, this pipeline forms the foundation of static recompilation for the platform.

Each stage is designed for extensibility, correctness, and transparency, with manual override capabilities and robust validation ensuring quality output.

For full technical depth, refer to the child pages documenting each phase in detail.

---

## Related Pages

- [Binary Analysis & Block Discovery](#2.1)  
- [Function Graph & Resolution](#2.2)  
- [Instruction Dispatch System](#2.3)  
- [Instruction Builders](#2.4)  
- [Code Emission & Output Generation](#2.5)  
- [Codegen Configuration](#2.6)  

---

**Sources:**  
[src/codegen/analyze.cpp:26-89](),  
[src/codegen/codegen.cpp:21-92](),  
[src/codegen/function_scanner.cpp:33-171](),  
[src/codegen/phase_discover.cpp:30-190](),  
[src/codegen/phase_merge.cpp:30-80](),  
[src/codegen/phase_gapfill.cpp:30-170](),  
[src/codegen/codegen_context.cpp:26-82](),  
[include/rex/codegen/config.h:60-155](),  
[src/codegen/config.cpp:14-175]()

---


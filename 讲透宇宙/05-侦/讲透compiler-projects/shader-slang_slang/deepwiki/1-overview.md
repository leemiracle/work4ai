<!-- source: DeepWiki mcp.deepwiki.com · repo shader-slang/slang · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [cmake/FetchDXC.cmake](cmake/FetchDXC.cmake)
- [cmake/FetchedSharedLibrary.cmake](cmake/FetchedSharedLibrary.cmake)
- [cmake/GitHubRelease.cmake](cmake/GitHubRelease.cmake)
- [cmake/Glob.cmake](cmake/Glob.cmake)
- [docs/README.md](docs/README.md)
- [docs/nvapi-support.md](docs/nvapi-support.md)
- [docs/shader-playground.md](docs/shader-playground.md)
- [docs/user-guide/00-introduction.md](docs/user-guide/00-introduction.md)
- [docs/user-guide/01-get-started.md](docs/user-guide/01-get-started.md)
- [docs/user-guide/02-conventional-features.md](docs/user-guide/02-conventional-features.md)
- [docs/user-guide/03-convenience-features.md](docs/user-guide/03-convenience-features.md)
- [docs/user-guide/04-modules-and-access-control.md](docs/user-guide/04-modules-and-access-control.md)
- [docs/user-guide/05-capabilities.md](docs/user-guide/05-capabilities.md)
- [docs/user-guide/06-interfaces-generics.md](docs/user-guide/06-interfaces-generics.md)
- [docs/user-guide/07-autodiff.html](docs/user-guide/07-autodiff.html)
- [docs/user-guide/07-autodiff.md](docs/user-guide/07-autodiff.md)
- [docs/user-guide/08-compiling.md](docs/user-guide/08-compiling.md)
- [docs/user-guide/09-reflection.md](docs/user-guide/09-reflection.md)
- [docs/user-guide/09-targets.md](docs/user-guide/09-targets.md)
- [docs/user-guide/10-link-time-specialization.md](docs/user-guide/10-link-time-specialization.md)
- [docs/user-guide/toc.html](docs/user-guide/toc.html)
- [examples/README.md](examples/README.md)
- [examples/cpu-shader-llvm/CMakeLists.txt](examples/cpu-shader-llvm/CMakeLists.txt)
- [source/core/slang-builtin-module-cache.cpp](source/core/slang-builtin-module-cache.cpp)
- [source/core/slang-builtin-module-cache.h](source/core/slang-builtin-module-cache.h)
- [source/standard-modules/experimental/CMakeLists.txt](source/standard-modules/experimental/CMakeLists.txt)
- [source/standard-modules/neural/CMakeLists.txt](source/standard-modules/neural/CMakeLists.txt)
- [tests/neural/neural-import-smoke.slang](tests/neural/neural-import-smoke.slang)
- [tools/render-test/CMakeLists.txt](tools/render-test/CMakeLists.txt)
- [tools/slang-unit-test/unit-test-function-reflection.cpp](tools/slang-unit-test/unit-test-function-reflection.cpp)

</details>



## Purpose and Scope

Slang is a shading language and compiler system designed to simplify building and maintaining large shader codebases in a modular, extensible manner while achieving high performance across modern GPUs and graphics APIs [README.md:6-12]().

The Slang compiler extends HLSL with modern language features such as generics, interfaces, modules, and automatic differentiation, while also offering compatibility with GLSL [README.md:33-46](). It supports multi-target compilation producing code suitable for SPIR-V, DXIL, Metal, CUDA, C++, and WGSL targets [README.md:20-22]().

For more detailed topics, refer to the following child pages:
- **[Getting Started](#1.1)** — Setup, installation, configuration, and first steps for new users and contributors: building from source, CMake presets, running tests, hello-world [README.md:52-62](), [docs/user-guide/08-compiling.md:11-12]().
- **[Examples & Tutorials](#1.2)** — Guide to example programs in `examples/`: hello-world, shader-object, ray-tracing, GPU printing, autodiff-texture, WebAssembly/WGPU, MLP training, shader coverage, reflection examples, and use of the `gfx` abstraction layer [README.md:70-78]().

---

## System Architecture

The Slang compiler architecture is organized as a pipeline that transforms high-level Slang source code through multiple phases into platform-specific target code, including intermediate representations and optimization passes.

### Component Overview: Language Concepts to Code Entities

This diagram maps major compiler subsystems and interfaces between the natural language concepts and their corresponding implementation entities.

```mermaid
graph TB
    subgraph "Public Interface & Session"
        Global["spCreateSession<br/>(slang.cpp)"]
        Session["ISession<br/>(slang.h)"]
        Module["IModule<br/>(slang.h)"]
    end
    
    subgraph "Front-End (AST Space)"
        Parser["Parser<br/>(slang-parser.cpp)"]
        Sema["SemanticsVisitor<br/>(slang-check.cpp)"]
        AST["AST Nodes<br/>(slang-ast-generated.h)"]
    end
    
    subgraph "Middle-End (IR Space)"
        Lower["IRGenContext<br/>(slang-lower-to-ir.cpp)"]
        IRMod["IRModule<br/>(slang-ir.h)"]
        Inst["Inst (SSA Form)<br/>(slang-ir-insts.h)"]
    end
    
    subgraph "Back-End (Emitter Space)"
        Emit["CLikeSourceEmitter<br/>(slang-emit-source-writer.cpp)"]
        SPIRV["SPIRVEmitContext<br/>(slang-emit-spirv.cpp)"]
        CUDA["CUDASourceEmitter<br/>(slang-emit-cuda.cpp)"]
    end

    Global --> Session
    Session --> Module
    Module --> Parser
    Parser --> AST
    AST --> Sema
    Sema --> Lower
    Lower --> IRMod
    IRMod --> Inst
    Inst --> Emit
    Inst --> SPIRV
    Inst --> CUDA
```

This flow moves from user-facing creation of compiler sessions (`spCreateSession`) which wrap invocation handles (`ISession`, `IModule`), through parsing (`Parser`), semantic analysis (`SemanticsVisitor`), IR generation and representation (`IRGenContext`, `IRModule`, `Inst`), and finally to diverse back-end emitters targeting various shading languages and environments.

Sources: [source/slang/slang-check.cpp:1-20](), [source/slang/slang-ir.h:1-30](), [docs/user-guide/08-compiling.md:96-102](), [source/slang/slang-emit-cuda.cpp:1-20]()

---

## Key Capabilities

### Multi-Target Compilation

Slang compiles a single source into multiple target languages and shading systems transparently, including D3D12 (DXIL), Vulkan (SPIR-V), Metal (MSL), CUDA, C++ (for CPU), and WGSL for web GPU [README.md:20-22](). It handles target-specific platform details such as profile/version resolution and feature gating, ensuring portable, optimized shader generation [docs/user-guide/08-compiling.md:83-95]().

### Automatic Differentiation

Slang integrates automatic differentiation into the language, offering first-class support to automatically generate both forward and backward derivative propagation code for arbitrary functions with complex control flow and dynamic dispatch [README.md:29-31]().

- It exposes `fwd_diff` and `bwd_diff` transforms and the generic `DifferentialPair<T>` type to manage derivatives [docs/user-guide/07-autodiff.md:12-13]().

This feature enables differentiable graphics, neural rendering, and seamless integration with frameworks such as PyTorch via `slangtorch`.

### Generics and Interfaces

Slang introduces statically-checked generics (type and value parameters) with interface constraints that ensure early error detection and ergonomic generic programming [README.md:37-40]().

- Interfaces declare required methods a type must implement [docs/user-guide/06-interfaces-generics.md:10-21]().

- The compiler supports link-time specialization of generics to produce optimized code without the complexity or compilation blowup of traditional templates [docs/user-guide/toc.html:60-66]().

### Capability System

Slang enforces capability requirements to ensure that shader source code only uses language features and platform extensions available on the selected target [README.md:24-27](). The system models capabilities as atoms and checks their validity during type checking to prevent invalid feature use [docs/user-guide/toc.html:68-79]().

Sources: [README.md:20-40](), [docs/user-guide/07-autodiff.md:12-13](), [docs/user-guide/06-interfaces-generics.md:10-21]()

---

## Compilation Pipeline

The Slang compilation pipeline processes shader source in stages from raw text to highly optimized IR, and finally to target machine code or source code suitable for various backends.

### Data Flow & Major Compiler Entities

The following diagram outlines the primary flow of data and transformation phases along with exemplary files implementing stages.

```mermaid
graph LR
    Source["Source Units<br/>(Files/Strings)"]
    
    subgraph "Front-End"
        Lexer["Lexer<br/>(slang-lexer.cpp)"]
        AST["AST<br/>(slang-parser.cpp)"]
        Check["Semantics<br/>(slang-check.cpp)"]
    end
    
    subgraph "IR Transformation"
        RawIR["Raw IR<br/>(slang-lower-to-ir.cpp)"]
        OptIR["Optimized IR<br/>(slang-ir-optimize.cpp)"]
    end
    
    subgraph "Emission"
        Artifact["IArtifact<br/>(slang-artifact.h)"]
        Final["Target Code<br/>(SPIR-V/DXIL/CUDA)"]
    end

    Source --> Lexer
    Lexer -- "Tokens" --> AST
    AST -- "Type Check" --> Check
    Check -- "IRGen" --> RawIR
    RawIR -- "Opt Passes" --> OptIR
    OptIR -- "Emitter" --> Artifact
    Artifact --> Final
```

- The **Front-End** isolates lexical analysis, parsing, and semantic validation.

- Next, AST lowering produces an *SSA form* intermediate representation (IR), which undergoes optimization passes.

- The **Back-End** emits the final shader code or binary form for the specified target.

Sources: [docs/user-guide/08-compiling.md:20-31](), [docs/user-guide/08-compiling.md:97-102](), [source/slang/slang-lexer.cpp:1-20]()

---

## Language Features Overview

Slang maintains deep compatibility with HLSL semantics while adding modern language convenience and expressiveness:

- **Type Layout:** Advanced control over memory layouts tailored to various targets including HLSL, Vulkan (std140/std430), CUDA, and CPU [docs/user-guide/08-compiling.md:107-120]().

- **Namespaces:** Support for nested namespaces and concise `using` syntax for symbol management [docs/user-guide/03-convenience-features.md:40-49]().

- **Reflection:** Metadata APIs expose rich reflection information, allowing shader parameters, types, and resource bindings to be inspected at runtime for flexible binding and tooling [docs/user-guide/08-compiling.md:109-110]().

- **Modules:** Formal module system enabling decoupled development with separate compilation, offline IR serialization, and runtime linking [docs/user-guide/08-compiling.md:29-35]().

Sources: [docs/user-guide/03-convenience-features.md:40-49](), [docs/user-guide/08-compiling.md:29-120]()

---

## Project Structure

- **`source/slang/`** — Core compiler implementation files including the lexer, parser, semantic analysis, IR construction, and backend emitters.

- **`include/slang.h`** — Primary C API header for integrating the Slang compiler into applications [README.md:59]().

- **`source/core/`** — Core utility libraries for strings, IO, containers, platform abstractions.

- **`docs/`** — Documentation and user guides describing language features, compiler architecture, and usage [README.md:68-74]().

- **`examples/`** — Code examples demonstrating integration and advanced Slang features utilizing the now-deprecated `gfx` abstraction layer [README.md:75-78]().

Sources: [README.md:52-81](), [docs/user-guide/toc.html:1-100]()

---


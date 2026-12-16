# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cmake-options-matrix.json](.github/cmake-options-matrix.json)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [cmake/CompilerFlags.cmake](cmake/CompilerFlags.cmake)
- [cmake/FetchDXC.cmake](cmake/FetchDXC.cmake)
- [cmake/FetchedSharedLibrary.cmake](cmake/FetchedSharedLibrary.cmake)
- [cmake/GitHubRelease.cmake](cmake/GitHubRelease.cmake)
- [cmake/Glob.cmake](cmake/Glob.cmake)
- [cmake/SlangTarget.cmake](cmake/SlangTarget.cmake)
- [docs/README.md](docs/README.md)
- [docs/building.md](docs/building.md)
- [docs/nvapi-support.md](docs/nvapi-support.md)
- [docs/shader-playground.md](docs/shader-playground.md)
- [docs/user-guide/07-autodiff.html](docs/user-guide/07-autodiff.html)
- [examples/README.md](examples/README.md)
- [examples/cpu-shader-llvm/CMakeLists.txt](examples/cpu-shader-llvm/CMakeLists.txt)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [source/core/slang-builtin-module-cache.cpp](source/core/slang-builtin-module-cache.cpp)
- [source/core/slang-builtin-module-cache.h](source/core/slang-builtin-module-cache.h)
- [source/core/slang-platform.cpp](source/core/slang-platform.cpp)
- [source/core/slang-platform.h](source/core/slang-platform.h)
- [source/slang-glslang/CMakeLists.txt](source/slang-glslang/CMakeLists.txt)
- [source/slang/CMakeLists.txt](source/slang/CMakeLists.txt)
- [source/slang/slang-mimalloc.cpp](source/slang/slang-mimalloc.cpp)
- [source/standard-modules/experimental/CMakeLists.txt](source/standard-modules/experimental/CMakeLists.txt)
- [source/standard-modules/neural/CMakeLists.txt](source/standard-modules/neural/CMakeLists.txt)
- [tests/neural/neural-import-smoke.slang](tests/neural/neural-import-smoke.slang)
- [tests/spvdb/CMakeLists.txt](tests/spvdb/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/render-test/CMakeLists.txt](tools/render-test/CMakeLists.txt)
- [tools/slang-unit-test/unit-test-unclosable-shared-library.cpp](tools/slang-unit-test/unit-test-unclosable-shared-library.cpp)

</details>



This page provides comprehensive instructions for setting up, building, configuring, and running the Slang shader compiler system. It covers source fetching, environment prerequisites, CMake build presets, toolchain code generation, running tests, and a walk-through of a minimal compilation workflow.

---

## Prerequisites

Before building Slang from source, ensure the following tools and dependencies are installed:

- **CMake**: Version 3.22 or higher (3.26+ recommended) [docs/building.md:12-12]().
- **C++ Compiler**: Must support C++17; MSVC (Visual Studio 2019+), GCC, and Clang are supported [docs/building.md:13-13]().
- **Python 3**: Required for building `spirv-tools` [docs/building.md:15-15]().
- **Git**: For cloning the repository recursively with submodules [docs/building.md:34-35]().

### Optional Dependencies

These dependencies are required only for specific backend tests, graphics interop features, or cross-compilation targets:

- **CUDA / OptiX**: Enables CUDA backend compilation and OptiX ray-tracing integration [CMakeLists.txt:87-112]().
- **NVAPI**: NVIDIA proprietary extension support on Windows [CMakeLists.txt:113-116]().
- **Emscripten SDK (EMSDK)**: Required for compiling to WebAssembly (`slang-wasm`) [docs/building.md:124-174]().
- **Android NDK**: Required for Android cross-compilation toolchains (`android-arm64`, `android-x86_64`) [CMakePresets.json:124-162]().

Sources: [docs/building.md:10-23](), [CMakeLists.txt:87-116](), [CMakePresets.json:124-162]()

---

## Building from Source

Slang uses CMake presets (`CMakePresets.json`) to streamline configuration across Windows, Linux, and macOS.

### Fetch the Repository

Clone the repository **with submodules** to retrieve required third-party dependencies (e.g., `lz4`, `miniz`, `spirv-headers`) [docs/building.md:34-35](). If you are working from a forked repository, you must explicitly fetch tags from the upstream repository, as Slang's versioning and build system rely on git tags [docs/building.md:37-45](), [CONTRIBUTING.md:64-70]():

```bash
git clone https://github.com/shader-slang/slang --recursive
cd slang
git remote add upstream https://github.com/shader-slang/slang.git
git fetch --tags upstream
```

Sources: [docs/building.md:33-45](), [CONTRIBUTING.md:64-70]()

---

### Configuration and Build Presets

Common configuration presets defined in `CMakePresets.json` include:

| Preset Name | Generator | Description |
|---|---|---|
| `default` | Ninja Multi-Config | Default cross-platform Ninja build [CMakePresets.json:10-12]() |
| `emscripten` | Ninja Multi-Config | Emscripten-based WebAssembly build [CMakePresets.json:21-23]() |
| `vs2022` | Visual Studio 17 2022 | Visual Studio 2022 solution target [CMakePresets.json:67-70]() |
| `vs2022-dev` | Visual Studio 17 2022 | VS 2022 with debug-assisting features (`SLANG_ENABLE_IR_BREAK_ALLOC`) [CMakePresets.json:73-80]() |
| `generators` | Ninja Multi-Config | Builds code-generation tools for host platform [CMakePresets.json:106-114]() |
| `coverage` | Ninja Multi-Config | Builds with code coverage instrumentation [CMakePresets.json:116-122]() |

Sources: [CMakePresets.json:1-163]()

---

### Standard Build Workflow

To configure and build a release configuration with debug information using the default Ninja preset:

```bash
# Configure the build tree
cmake --preset default

# Build the release-with-debug-info configuration
cmake --build --preset releaseWithDebugInfo
```

For Visual Studio users on Windows:

```bash
cmake --preset vs2022
start devenv ./build/slang.sln
cmake --build --preset releaseWithDebugInfo
```

Sources: [docs/building.md:53-67]()

---

## Build-Time Code Generation and Toolchain Bootstrap

Slang compiles several specialized tool executables at build time to generate source code for capability definitions, diagnostic message tables, and SPIR-V/GLSL lookup tables.

Key generator tools:
- `slang-fiddle`: Processes Lua scripts and C++ headers to emit code transformations [source/slang/CMakeLists.txt:44-55]().
- `slang-capability-generator`: Compiles `.capdef` files into capability query structures [source/slang/CMakeLists.txt:119-129]().
- `slang-lookup-generator`: Generates lookup tables from grammar files [source/slang/CMakeLists.txt:166-174]().
- `slang-bootstrap`: A bootstrap compiler executable utilized during core module embedding [tools/CMakeLists.txt:124-137]().

### Diagram: Build-Time Toolchain Code Generation Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Generator Definitions"
        CapDef["slang-capability-generator (*.capdef)"]
        FiddleLua["slang-fiddle (*.lua, *.h)"]
        GrammarJSON["slang-lookup-generator (grammar.json)"]
    end

    subgraph "CodeEntitySpace: Build-Time Executables"
        CapBin["slang-capability-generator"]
        FiddleBin["slang-fiddle"]
        LookupBin["slang-lookup-generator"]
    end

    subgraph "Generated Artifacts"
        CapOut["slang-generated-capability-defs.h"]
        FiddleOut["slang-fiddle-output (.fiddle)"]
        LookupOut["slang-lookup-GLSLstd450.cpp"]
    end

    CapDef --> CapBin --> CapOut
    FiddleLua --> FiddleBin --> FiddleOut
        GrammarJSON --> LookupBin --> LookupOut

    CapOut --> LibSlang["slang target"]
    FiddleOut --> LibSlang
    LookupOut --> LibSlang
```

Sources: [source/slang/CMakeLists.txt:44-143](), [tools/CMakeLists.txt:59-137]()

---

## Running the Compiler

The standalone compiler executable `slangc` exposes Slang's compilation pipeline from the command line [README.md:55-56]().

### Basic Usage

```bash
# Compile a compute shader to a SPIR-V binary
slangc compute.slang -target spirv -entry main -stage compute -o compute.spv

# Compile a shader to HLSL target profile sm_6_0
slangc shader.slang -target hlsl -profile sm_6_0 -o shader.hlsl
```

Sources: [README.md:55-62]()

---

## Compiler Session & API Hierarchy

Embedding Slang programmatically requires navigating its core session management interfaces (`IGlobalSession`, `ISession`, `IModule`, `IComponentType`).

### Diagram: API Session to Implementation Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace: Public API"
        API_GS["IGlobalSession"]
        API_S["ISession"]
        API_M["IModule"]
        API_EP["IEntryPoint"]
        API_C["IComponentType"]
    end

    subgraph "CodeEntitySpace: Internal Implementation"
        Code_GS["slang-global-session.cpp"]
        Code_S["slang-session.cpp"]
        Code_M["slang-compiler-req.cpp"]
        Code_AST["slang-parser.cpp"]
    end

    API_GS -.-> Code_GS
    API_S -.-> Code_S
    API_M -.-> Code_M
    API_EP -.-> Code_AST

    API_GS -->|createSession| API_S
    API_S -->|loadModule| API_M
    API_M -->|findEntryPointByName| API_EP
    API_EP -->|link| API_C
```

Sources: [source/core/slang-platform.cpp:31-61](), [CMakePresets.json:1-18]()

---

## Testing Infrastructure

Slang includes an extensive test suite executed via the `slang-test` binary. Testing is enabled by default in CMake configurations (`SLANG_ENABLE_TESTS=ON`).

To run the full test suite after building:

```bash
./build/release/bin/slang-test
```

Or target a specific configuration:

```bash
./build/release/bin/slang-test -config release
```

Sources: [CMakeLists.txt:190-211]()

---

## Summary Table: Setup & Execution Commands

| Operation | Command | Description |
|---|---|---|
| Clone Repository | `git clone https://github.com/shader-slang/slang --recursive` | Fetch repository with submodules [docs/building.md:34-35]() |
| Configure Build | `cmake --preset default` | Configure project via Ninja Multi-Config [docs/building.md:55-55]() |
| Compile Binaries | `cmake --build --preset releaseWithDebugInfo` | Build compiler and tools [docs/building.md:56-56]() |
| Run Test Suite | `./build/Release/bin/slang-test` | Execute regression and unit tests [CMakeLists.txt:190-211]() |
| Standalone Compilation | `slangc input.slang -target spirv -o output.spv` | Compile shader via CLI [README.md:55-58]() |

Sources: [docs/building.md:33-57](), [README.md:55-58](), [CMakeLists.txt:190-211]()

---

# Page: Examples & Tutorials

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-examples.sh](.github/workflows/ci-examples.sh)
- [examples/autodiff-texture/main.cpp](examples/autodiff-texture/main.cpp)
- [examples/example-base/example-base.cpp](examples/example-base/example-base.cpp)
- [examples/example-base/example-base.h](examples/example-base/example-base.h)
- [examples/example-base/test-base.cpp](examples/example-base/test-base.cpp)
- [examples/example-base/test-base.h](examples/example-base/test-base.h)
- [examples/gpu-printing/main.cpp](examples/gpu-printing/main.cpp)
- [examples/hello-world/main.cpp](examples/hello-world/main.cpp)
- [examples/model-viewer/main.cpp](examples/model-viewer/main.cpp)
- [examples/nv-aftermath-example/main.cpp](examples/nv-aftermath-example/main.cpp)
- [examples/platform-test/main.cpp](examples/platform-test/main.cpp)
- [examples/ray-tracing-pipeline/main.cpp](examples/ray-tracing-pipeline/main.cpp)
- [examples/ray-tracing/main.cpp](examples/ray-tracing/main.cpp)
- [examples/shader-coverage-backends/CMakeLists.txt](examples/shader-coverage-backends/CMakeLists.txt)
- [examples/shader-coverage-backends/README.md](examples/shader-coverage-backends/README.md)
- [examples/shader-coverage-backends/main.cpp](examples/shader-coverage-backends/main.cpp)
- [examples/shader-coverage-bvh-traversal/CMakeLists.txt](examples/shader-coverage-bvh-traversal/CMakeLists.txt)
- [examples/shader-coverage-bvh-traversal/README.md](examples/shader-coverage-bvh-traversal/README.md)
- [examples/shader-coverage-bvh-traversal/main.cpp](examples/shader-coverage-bvh-traversal/main.cpp)
- [examples/shader-coverage-common/coverage-counters.h](examples/shader-coverage-common/coverage-counters.h)
- [examples/shader-coverage-common/vk_compute_demo.cpp](examples/shader-coverage-common/vk_compute_demo.cpp)
- [examples/shader-coverage-common/vk_compute_demo.h](examples/shader-coverage-common/vk_compute_demo.h)
- [examples/shader-coverage-image-pipeline/CMakeLists.txt](examples/shader-coverage-image-pipeline/CMakeLists.txt)
- [examples/shader-coverage-image-pipeline/README.md](examples/shader-coverage-image-pipeline/README.md)
- [examples/shader-coverage-image-pipeline/main.cpp](examples/shader-coverage-image-pipeline/main.cpp)
- [examples/shader-object/main.cpp](examples/shader-object/main.cpp)
- [examples/shader-toy/main.cpp](examples/shader-toy/main.cpp)
- [examples/triangle/main.cpp](examples/triangle/main.cpp)
- [tests/expected-example-failure-github.txt](tests/expected-example-failure-github.txt)

</details>



This page provides a technical guide to the example programs located in the `examples/` directory. These examples demonstrate the Slang compiler's capabilities, ranging from basic shader compilation to advanced features like automatic differentiation, ray tracing, GPU printing, WebAssembly integration, neural network training, shader coverage analysis, reflection, and the graphics abstraction layer.

Many examples utilize the `slang-rhi` graphics abstraction layer (formerly known as `gfx`) to provide a uniform platform-agnostic API across multiple backends (Vulkan, D3D12, CUDA, etc.), and to leverage Slang's advanced shader object model for structured specialization and binding.

---

## Graphics Integration (GFX / slang-rhi)

Most examples rely on the `slang-rhi` graphics API abstraction layer to bridge between platform-specific GPU APIs and Slang's shader compilation. This layer manages devices, pipelines, command buffers, and shader objects in a unified way.

### Key Concepts and Classes

| Concept / Role           | Code Entity / Type                | Description                                                       |
|-------------------------|---------------------------------|------------------------------------------------------------------|
| Graphics Device          | `rhi::IDevice`                  | Represents the rendering device (e.g., Vulkan/D3D12 device).     |
| Slang Compilation Scope  | `slang::ISession`                | Manages shader compilation state and code loading.               |
| Shader Module            | `slang::IModule`                 | Encapsulates a compiled Slang module loaded from source.         |
| Entry Point Shader       | `slang::IEntryPoint`             | Represents a specialized shader entry function.                  |
| Composite Shader Program | `slang::IComponentType`          | Represents composition of modules and entry points linked together. |
| Shader Program           | `rhi::IShaderProgram`            | Graphics abstraction for the linked shader pipeline program.    |
| Compute Pipeline         | `rhi::IComputePipeline`          | Compute pipeline state object for dispatch.                      |
| Graphics Pipeline        | `rhi::IGraphicsPipeline`         | Graphics pipeline state object for rasterization.                |
| Shader Resource Binding  | `rhi::ShaderCursor`              | Helper utility for setting resources in shader parameters.      |
| Command Buffer & Queue   | `rhi::ICommandBuffer`, `ICommandQueue` | Command recording and submission interfaces.                     |

### Data Flow & Code Entity Mapping

This diagram bridges natural language concepts to exact C++ code entities within the Slang API and `slang-rhi` layer during compilation and pipeline initialization.

```mermaid
graph TD
    GlobalSession["slang::createGlobalSession()"] -->|Returns| IGs["ComPtr<slang::IGlobalSession>"]
    IGs -->|Calls createSession()| ISessionObj["slang::ISession"]
    ISessionObj -->|Calls loadModule()| IMod["slang::IModule*"]
    IMod -->|Calls findEntryPointByName()| EntryPt["slang::IEntryPoint"]
    ISessionObj -->|Calls createCompositeComponentType()| CompProg["slang::IComponentType (Linked Program)"]
    CompProg -->|Calls getLayout()| Reflection["slang::ProgramLayout*"]
    CompProg -->|Passed via ProgramProgramDesc| ShaderProg["rhi::IShaderProgram (device->createShaderProgram)"]
    ShaderProg -->|Used in ComputePipelineDesc| Pipeline["rhi::IComputePipeline (device->createComputePipeline)"]
```

Sources: [examples/hello-world/main.cpp:115-186](), [examples/shader-object/main.cpp:28-131](), [examples/shader-toy/main.cpp:90-160]()

---

## Hello World Examples

### `hello-world` (Vulkan Compute)

- Demonstrates using raw Vulkan together with Slang's API.
- Implements the compute pipeline setup manually without `slang-rhi`.
- Builds a Vulkan device, command pool, descriptor set layout, and dispatches a compute shader compiled to SPIR-V via Slang.
- Key Slang API usage:
  - Create global session: `slang::createGlobalSession()` [examples/hello-world/main.cpp:116-117]()
  - Create session with `SLANG_SPIRV` target [examples/hello-world/main.cpp:120-132]()
  - Load shader module from file path with `loadModule()` [examples/hello-world/main.cpp:148-150]()
  - Find entry point by name via `IModule::findEntryPointByName()` [examples/hello-world/main.cpp:165-166]()
  - Link component types into a composite component for pipeline creation [examples/hello-world/main.cpp:176-193]()

### `triangle`

- Basic graphics example showing vertex and fragment shader compilation.
- Uses `gfx` abstraction to create pipeline, load shader module, and bind resources.
- Demonstrates a simple triangle rendering with vertex color interpolation.
- Uses Slang's composite module and entry point linking pattern.
- Shows explicit creation of vertex buffer, pipeline creation, and command encoding [examples/triangle/main.cpp:90-160]().

Sources: [examples/hello-world/main.cpp:1-193](), [examples/triangle/main.cpp:90-160]()

---

## Shader Object & Interface Examples

### `shader-object`

- Demonstrates the use of Slang's structural shader objects and interface-typed parameters.
- Shows how to load a module, find entry points, and create shader programs and pipelines through the `slang-rhi` layer.
- Uses `ShaderCursor` for binding resources, notably shader objects implementing interfaces.
- Demonstrates linking pipelines and dispatching compute shaders.
- This example highlights Slang's ability to specialize shaders structurally instead of relying on dynamic dispatch or pure external reflection [examples/shader-object/main.cpp:7-122]().

### `shader-toy`

- Implements a rasterization-based full-screen shader toy demo using `WindowedAppBase` [examples/shader-toy/main.cpp:62-82]().
- Uses `slangession->loadModule()` to load `shader-toy.slang` (imported as `shader_toy`) [examples/shader-toy/main.cpp:90-114]().
- Binds uniform inputs such as `iMouse`, `iResolution`, and `iTime` via `ShaderCursor` [examples/shader-toy/main.cpp:76-81]().

Sources: [examples/shader-object/main.cpp:7-132](), [examples/shader-toy/main.cpp:62-114]()

---

## Ray Tracing Examples

### `ray-tracing`

- Implements basic hardware ray tracing using Slang and the `slang-rhi` graphics API abstraction layer.
- Defines geometry buffers, scene data, camera properties, and shader resource bindings.
- Presents example usage of ray generation, miss, closest hit shaders via linked entry points in a ray tracing pipeline.
- Demonstrates compiling shader modules, creating programs, and assembling pipelines for ray tracing [examples/ray-tracing/main.cpp:150-210]().

### `ray-tracing-pipeline`

- Extends the ray tracing example by fully using the ray tracing pipeline stages: ray generation, miss, closest hit, and shadow ray hit.
- Shows loading modules, finding multiple entry points, and creating a composite component type that includes all relevant shaders.
- Uses `slang-rhi` constructs to create and dispatch ray tracing pipelines [examples/ray-tracing-pipeline/main.cpp:160-193]().

Sources: [examples/ray-tracing/main.cpp:150-210](), [examples/ray-tracing-pipeline/main.cpp:160-193]()

---

## GPU Printing Example

### `gpu-printing`

- Demonstrates GPU-side printing capabilities via a special print buffer encoded by GPU instructions.
- Uses a `GPUPrinting` helper class to decode the print commands emitted from the GPU.
- Loads a compute shader module, creates a pipeline, sets up the print buffer as an unordered access resource.
- Dispatches compute and then reads back the buffer for printing on the CPU [examples/gpu-printing/main.cpp:80-200]().

Sources: [examples/gpu-printing/main.cpp:80-200]()

---

## Automatic Differentiation Example

### `autodiff-texture`

- Demonstrates Slang's built-in support for automatic differentiation.
- Uses `[Differentiable]` attributes to mark functions for differentiation.
- Implements forward and backward mode differentiation for texture operations.
- Illustrates how Slang can generate derivative propagation code automatically, enabling new classes of numerical algorithms for shaders [examples/autodiff-texture/main.cpp:1-50]().

Sources: [examples/autodiff-texture/main.cpp:1-50]()

---

## WebAssembly / WGPU Example

- The `slang-wasm` target allows Slang to be compiled to WebAssembly.
- Provides JavaScript and TypeScript bindings to use the Slang API in web browsers.
- Manages lifetime of global sessions, compilation sessions, and child objects explicitly to avoid GC issues.
- Supports loading Slang source at runtime and generating backend code such as WGSL or SPIR-V [source/slang-wasm/slang-wasm-bindings.cpp:8-43](), [source/slang-wasm/slang-wasm.cpp:100-135]().

### WASM Binding Architecture & Code Mapping

```mermaid
graph TD
    JSClient["JavaScriptHostEnvironment"] -->|Calls Emscripten Export| WASMBindings["source/slang-wasm/slang-wasm-bindings.cpp"]
    WASMBindings -->|Invokes C++ API| WasmSession["slang::IGlobalSession / ISession"]
    WasmSession -->|Executes loadModule()| WasmModule["slang::IModule*"]
    WasmModule -->|Queries getLayout()| WasmReflection["slang::ProgramLayout*"]
    WasmReflection -->|Exposes types| JSClient
```

Sources: [source/slang-wasm/slang-wasm-bindings.cpp:8-43](), [source/slang-wasm/slang-wasm.cpp:100-135]()

---

## Neural Network & MLP Training Examples

- These examples demonstrate using Slang's neural standard module for training multi-layer perceptrons (MLP).
- They exploit Slang's accelerated cooperative matrix/vector operations.
- Show how Slang can represent layers and network computations using interface-based abstraction and bindless resource storage.
- Highlight Slang's strengths in combining high-performance GPU code with flexibility of abstraction for ML workloads [source/standard-modules/neural/accelerate-vector-coopmat.slang:1-20]().

Sources: [source/standard-modules/neural/accelerate-vector-coopmat.slang:1-20]()

---

## Shader Coverage Examples

- Used for testing backend support of various hardware shader capabilities.
- Include:
  - `shader-coverage-image-pipeline`: tests image format features and sampling on compute pipelines [examples/shader-coverage-image-pipeline/main.cpp:1-65]().
  - `shader-coverage-bvh-traversal`: tests hardware ray traversal support [examples/shader-coverage-bvh-traversal/main.cpp:1-60]().
  - `shader-coverage-backends`: verifies backend implementations by executing compute shaders and comparing outputs [examples/shader-coverage-backends/main.cpp:1-50]().
- Utilize Vulkan compute dispatch and reflect results using Slang APIs.
- Provide critical testing infrastructure for validating support on new hardware and APIs.

Sources: [examples/shader-coverage-image-pipeline/main.cpp:1-65](), [examples/shader-coverage-bvh-traversal/main.cpp:1-60](), [examples/shader-coverage-backends/main.cpp:1-50]()

---

## Reflection API Example

### `reflection-api`

- Demonstrates how to use Slang's reflection API to traverse parameters and types in shader programs.
- Access the `ProgramLayout` via `IShaderProgram::getLayout()` to query variable and type reflection.
- Use `VariableReflection` and `TypeReflection` to inspect metadata such as names, types, structure, array element counts etc.
- Enables runtime introspection necessary for dynamic resource binding or tooling integration.

| API Feature       | Code Entity / Method                 | Description                                |
|-------------------|-----------------------------------|--------------------------------------------|
| Program Reflection | `IShaderProgram::getLayout()`     | Retrieves program reflection info.         |
| Variables         | `VariableReflection::getName()`   | Retrieves a variable's name.                 |
| Type Info         | `TypeReflection::getKind()`       | Gets enum kind of type (Scalar, Struct, etc.) |
| Array Size        | `TypeReflection::getElementCount()` | Number of elements in array types.           |

Sources: [examples/triangle/main.cpp:90-120](), [examples/shader-object/main.cpp:115-125]()

---

## Summary Table of Examples

| Example                      | Purpose                                | Key APIs / Concepts                                    |
|------------------------------|--------------------------------------|-------------------------------------------------------|
| `hello-world`                | Basic Vulkan Compute pipeline        | `IGlobalSession`, `ISession`, `loadModule()`, `SPIRV` |
| `shader-object`              | Interface specialization & shader objects | `IComponentType`, `ShaderCursor`, `slang-rhi`       |
| `ray-tracing`                | Basic hardware ray tracing            | RayGen, Miss, ClosestHit shaders, Composition          |
| `ray-tracing-pipeline`       | Advanced ray tracing pipeline stages  | Multiple entries for RTP pipeline                      |
| `gpu-printing`               | GPU-side debug printing               | Print buffers, GPUPrinting utility                      |
| `autodiff-texture`           | Automatic differentiation in shaders | `[Differentiable]` attribute, `DifferentialPair`       |
| `shader-toy`                 | Rasterization-based shader demo       | Full-screen triangle rendering, `ShaderCursor`         |
| `shader-coverage-*`          | Shader backend feature testing        | Compute shader tests for backend validation            |
| WebAssembly / WGPU (slang-wasm) | Run Slang in browser with WASM      | WASM bindings, lifetime management                      |
| Neural & MLP training         | Neural network inference & training  | Neural standard modules, cooperative vector operations  |

Sources: [examples/hello-world/main.cpp](), [examples/shader-object/main.cpp](), [examples/shader-toy/main.cpp](), [examples/ray-tracing/main.cpp](), [examples/ray-tracing-pipeline/main.cpp](), [examples/gpu-printing/main.cpp](), [examples/autodiff-texture/main.cpp](), [source/slang-wasm/slang-wasm-bindings.cpp]()

---

# Page: Compiler Architecture

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/slang/core.meta.slang](source/slang/core.meta.slang)
- [source/slang/glsl.meta.slang](source/slang/glsl.meta.slang)
- [source/slang/hlsl.meta.slang](source/slang/hlsl.meta.slang)
- [source/slang/slang-ast-base.h](source/slang/slang-ast-base.h)
- [source/slang/slang-ast-decl.h](source/slang/slang-ast-decl.h)
- [source/slang/slang-ast-dump.cpp](source/slang/slang-ast-dump.cpp)
- [source/slang/slang-ast-modifier.h](source/slang/slang-ast-modifier.h)
- [source/slang/slang-ast-support-types.h](source/slang/slang-ast-support-types.h)
- [source/slang/slang-capabilities.capdef](source/slang/slang-capabilities.capdef)
- [source/slang/slang-check-conformance.cpp](source/slang/slang-check-conformance.cpp)
- [source/slang/slang-check-constraint.cpp](source/slang/slang-check-constraint.cpp)
- [source/slang/slang-check-conversion.cpp](source/slang/slang-check-conversion.cpp)
- [source/slang/slang-check-decl.cpp](source/slang/slang-check-decl.cpp)
- [source/slang/slang-check-expr.cpp](source/slang/slang-check-expr.cpp)
- [source/slang/slang-check-impl.h](source/slang/slang-check-impl.h)
- [source/slang/slang-check-modifier.cpp](source/slang/slang-check-modifier.cpp)
- [source/slang/slang-check-overload.cpp](source/slang/slang-check-overload.cpp)
- [source/slang/slang-emit-c-like.cpp](source/slang/slang-emit-c-like.cpp)
- [source/slang/slang-emit-c-like.h](source/slang/slang-emit-c-like.h)
- [source/slang/slang-emit-glsl.cpp](source/slang/slang-emit-glsl.cpp)
- [source/slang/slang-emit-glsl.h](source/slang/slang-emit-glsl.h)
- [source/slang/slang-emit-hlsl.cpp](source/slang/slang-emit-hlsl.cpp)
- [source/slang/slang-emit-hlsl.h](source/slang/slang-emit-hlsl.h)
- [source/slang/slang-emit-spirv.cpp](source/slang/slang-emit-spirv.cpp)
- [source/slang/slang-emit.cpp](source/slang/slang-emit.cpp)
- [source/slang/slang-ir-glsl-legalize.cpp](source/slang/slang-ir-glsl-legalize.cpp)
- [source/slang/slang-ir-insts-stable-names.lua](source/slang/slang-ir-insts-stable-names.lua)
- [source/slang/slang-ir-insts.h](source/slang/slang-ir-insts.h)
- [source/slang/slang-ir-insts.lua](source/slang/slang-ir-insts.lua)
- [source/slang/slang-ir-lower-buffer-element-type.cpp](source/slang/slang-ir-lower-buffer-element-type.cpp)
- [source/slang/slang-ir-spirv-legalize.cpp](source/slang/slang-ir-spirv-legalize.cpp)
- [source/slang/slang-ir-util.cpp](source/slang/slang-ir-util.cpp)
- [source/slang/slang-ir-util.h](source/slang/slang-ir-util.h)
- [source/slang/slang-ir.cpp](source/slang/slang-ir.cpp)
- [source/slang/slang-ir.h](source/slang/slang-ir.h)
- [source/slang/slang-lookup.cpp](source/slang/slang-lookup.cpp)
- [source/slang/slang-lookup.h](source/slang/slang-lookup.h)
- [source/slang/slang-lower-to-ir.cpp](source/slang/slang-lower-to-ir.cpp)
- [source/slang/slang-parser.cpp](source/slang/slang-parser.cpp)
- [source/slang/slang-syntax.cpp](source/slang/slang-syntax.cpp)
- [source/slang/slang-syntax.h](source/slang/slang-syntax.h)

</details>



This document describes the overall architecture of the Slang shading language compiler, covering the multi-stage compilation pipeline from source code through intermediate representations to target-specific code generation. It focuses on the high-level organization of compiler components and their relationships.

For details about specific language features and capabilities, see [Language Features](#4). For information about the public compilation API and session management, see [Session Management & Compilation API](#3).

## Overview

The Slang compiler implements a traditional multi-stage architecture that transforms source code through several distinct intermediate representations before generating platform-specific output. The pipeline consists of five major stages: front-end parsing and semantic analysis, IR lowering, IR optimization and specialization, backend selection, and code emission.

### Compilation Pipeline Stages

The following diagram shows the complete compilation flow from source files to target code with key system components identified by their code entities and filenames:

```mermaid
flowchart LR
    subgraph Stage1["Stage 1: Front-End"]
        Source["Source Files<br/>(.slang, .hlsl)"] --> Lexer["TokenReader (tokenReader)<br/>source/slang/slang-parser.cpp:133"]
        Lexer --> Parser["Parser (Parser class)<br/>source/slang/slang-parser.cpp:109-235"]
        Parser --> AST["AST Nodes<br/>(Decl, Expr, Stmt)<br/>source/slang/slang-ast-decl.h"]
        AST --> SemCheck["SemanticsVisitor (slang-check-*.cpp)<br/>source/slang/slang-check-decl.cpp:1-179, slang-check-expr.cpp:1-184"]
        SemCheck --> TypedAST["Typed AST"]
    end
    
    subgraph Stage2["Stage 2: IR Lowering"]
        TypedAST --> IRGen["lowerDeclToIR() & IRGenContext<br/>source/slang/slang-lower-to-ir.cpp:52-170"]
        IRGen --> IRModule["IRModule (SSA Form)<br/>source/slang/slang-ir.cpp:1-280"]
        IRModule --> IRPass["IR Passes (e.g. SCCP, DCE, Inline)<br/>source/slang/slang-lower-to-ir.cpp,#slang-emit.cpp"]
    end
    
    subgraph Stage3["Stage 3: Specialization"]
        IRPass --> Link["linkIR(), specializeIRForEntryPoint()<br/>source/slang/slang-lower-to-ir.cpp"]
        Link --> SpecIR["Specialized IR"]
    end
    
    subgraph Stage4["Stage 4: Backend Selection"]
        SpecIR --> Select["CodeGenTarget enum<br/>source/slang/slang-emit.cpp"]
    end
    
    subgraph Stage5["Stage 5: Code Emission"]
        Select --> SPIRV["SPIRVEmitContext<br/>source/slang/slang-emit-spirv.cpp:1-160"]
        Select --> HLSL["HLSLSourceEmitter<br/>source/slang/slang-emit-hlsl.cpp"]
        Select --> GLSL["GLSLSourceEmitter<br/>source/slang/slang-emit-glsl.cpp"]
        Select --> Metal["MetalSourceEmitter<br/>source/slang/slang-emit-metal.cpp"]
        Select --> CPP["CPPSourceEmitter<br/>source/slang/slang-emit-cpp.cpp"]
        Select --> CUDA["CUDASourceEmitter<br/>source/slang/slang-emit-cuda.cpp"]
        Select --> WGSL["WGSLSourceEmitter<br/>source/slang/slang-emit-wgsl.cpp"]
    end
```

| Stage | Key Components | Output |
|-------|----------------|--------|
| Front-End | `Parser` (source/slang/slang-parser.cpp), `SemanticsVisitor` (source/slang/slang-check-decl.cpp, slang-check-expr.cpp) | Typed AST with resolved types and symbols |
| IR Lowering | `IRGenContext`, `LoweredValInfo` (source/slang/slang-lower-to-ir.cpp) | SSA-form `IRModule` (source/slang/slang-ir.cpp) |
| Specialization | `linkIR()`, `specializeIRForEntryPoint()` (source/slang/slang-lower-to-ir.cpp) | Specialized IR with resolved generics |
| Backend Selection | `CodeGenTarget` enumeration (source/slang/slang-emit.cpp) | Selected emitter for target platform |
| Code Emission | Emitter classes such as `SPIRVEmitContext` (source/slang/slang-emit-spirv.cpp) and `CLikeSourceEmitter` (source/slang/slang-emit-c-like.cpp) | Platform-specific shader code (SPIR-V, HLSL, GLSL, Metal, C++, CUDA, WGSL) |

Sources:  
[source/slang/slang-lower-to-ir.cpp:52-170](), [source/slang/slang-emit.cpp:1-140](), [source/slang/slang-check-decl.cpp:1-179](), [source/slang/slang-check-expr.cpp:1-184](), [source/slang/slang-parser.cpp:109-235](), [source/slang/slang-ir.cpp:1-280](), [source/slang/slang-emit-spirv.cpp:1-160]()

---

## Front-End: Parsing and Semantic Analysis

The front-end transforms source text into a typed Abstract Syntax Tree (AST) through lexical analysis, parsing, and multi-pass semantic checking. It produces a fully typed AST with resolved declarations, types, and semantic information.

For detailed coverage, see the child pages: [Front-End: Parsing & AST Construction](#2.1) and [Semantic Analysis & Type Checking](#2.2).

### Parser Architecture

The `Parser` class (defined in `source/slang/slang-parser.cpp`) reads tokens from a `TokenReader` and builds the AST via the `ASTBuilder`. It maintains parsing state including the current scope and error diagnostics [source/slang/slang-parser.cpp:109-235]().

```mermaid
flowchart TD
    Source["Source Text"] --> TokenReader["TokenReader (tokenReader)<br/>source/slang/slang-parser.cpp:133"]
    TokenReader --> Parser["Parser class<br/>source/slang/slang-parser.cpp:109-235"]
    Parser --> ASTBuilder["ASTBuilder (astBuilder)"]
    ASTBuilder --> Decls["Declarations<br/>(FuncDecl, VarDecl, AggTypeDecl)"]
    ASTBuilder --> Exprs["Expressions<br/>(InvokeExpr, VarExpr, MemberExpr)"]
    ASTBuilder --> Stmts["Statements<br/>(BlockStmt, IfStmt, ForStmt)"]
    Decls --> ModuleDecl["ModuleDecl"]
    Exprs --> ModuleDecl
    Stmts --> ModuleDecl
```

Key fields in `Parser` include:  
- `TokenReader tokenReader` — token stream reader [source/slang/slang-parser.cpp:133]()  
- `ASTBuilder* astBuilder` — factory for AST nodes [source/slang/slang-parser.cpp:114]()  
- `Scope* currentScope` — current declaration context [source/slang/slang-parser.cpp:134]()  
- `DiagnosticSink* sink` — error reporting sink [source/slang/slang-parser.cpp:211]()  

### Semantic Analysis Passes

Semantic analysis is performed by the `SemanticsVisitor`, implemented across files such as `slang-check-decl.cpp` and `slang-check-expr.cpp`. Semantic passes progressively resolve modifiers, attributes, declaration headers, base types, and then bodies.

```mermaid
flowchart LR
    AST["Raw AST"] --> Modifiers["Check Modifiers"]
    Modifiers --> Attributes["Check Attributes"]
    Attributes --> Header["Check Headers"]
    Header --> Bases["Resolve Base Types"]
    Bases --> TypeRes["Resolve Types"]
    TypeRes --> Body["Check Bodies"]
    Body --> TypedAST["Fully Typed AST"]
```

Declarations go through various validation steps, ensuring legal nesting, type resolution, and overload resolution. Semantic logic includes handling interfaces, existence opening, and complex expressions [source/slang/slang-check-decl.cpp:1-179](), [source/slang/slang-check-expr.cpp:1-184]().

Sources:  
[source/slang/slang-parser.cpp:109-235](), [source/slang/slang-check-decl.cpp:1-179](), [source/slang/slang-check-expr.cpp:1-184]()

---

## Intermediate Representation (IR)

Slang uses a typed Static Single Assignment (SSA) intermediate representation (IR) to represent code at a lower level than the AST, preparing for optimization and backend code generation.

### IR Instruction Hierarchy

The IR instruction class hierarchy is centered on the base class `IRInst` (defined in `source/slang/slang-ir.cpp`). Subtypes represent constants, types, global values, functions, and decorations [source/slang/slang-ir.cpp:1-280]():

```mermaid
flowchart TD
    IRInst["IRInst<br/>(base class)"] --> IRConstant["IRConstant<br/>(IntLit, FloatLit, StringLit)"]
    IRInst --> IRType["IRType<br/>(IRBasicType, IRPtrType, etc)"]
    IRInst --> IRGlobalValue["IRGlobalValue"]
    IRInst --> IRDecoration["IRDecoration<br/>(IRLinkageDecoration, etc)"]
    IRGlobalValue --> IRFunc["IRFunc"]
    IRGlobalValue --> IRGlobalVar["IRGlobalVar"]
    IRGlobalValue --> IRGlobalParam["IRGlobalParam"]
    IRGlobalValue --> IRStructType["IRStructType"]
    IRFunc --> IRBlock["IRBlock<br/>(basic blocks)"]
    IRBlock --> IRParam["IRParam"]
    IRBlock --> IRInsts["Instructions<br/>(IRCall, IRLoad, IRStore, IRAdd, IRMul, etc)"]
```

### IR Use-Def Chain

The IR uses a use-def chain to track all references to each instruction. `IRUse` objects form a linked list of all uses pointing back to an `IRInst`.

```mermaid
flowchart LR
    IRInst1["IRInst"] --> firstUse["firstUse:<br/>IRUse*"]
    firstUse --> Use1["IRUse"]
    Use1 --> nextUse1["nextUse"]
    nextUse1 --> Use2["IRUse"]
    Use2 --> nextUse2["nextUse"]
    nextUse2 --> UseN["..."]
    Use1 --> user1["user:<br/>IRInst*"]
    Use2 --> user2["user:<br/>IRInst*"]
```

This structure enables efficient def-use queries and transformations during later passes [source/slang/slang-ir.cpp:136-180](). Decorations (`IRDecoration`s) provide metadata and instructions annotations [source/slang/slang-ir-insts.h:35-40]().

Sources:  
[source/slang/slang-ir.cpp:1-280](), [source/slang/slang-ir-insts.h:1-218]()

---

## IR Lowering: AST to IR Translation

The front-end typed AST is lowered to the SSA-form IR by traversing declarations, statements, and expressions and emitting IR instructions.

### Lowering Context

The `IRGenContext` class tracks the current insertion point in the IR and holds context objects needed for lowering, such as `ASTBuilder*` and `IRBuilder*` [source/slang/slang-lower-to-ir.cpp:52-83]().

```mermaid
flowchart TD
    IRGenContext["IRGenContext<br/>(main context)"] --> astBuilder["astBuilder:<br/>ASTBuilder*"]
    IRGenContext --> shared["shared:<br/>SharedIRGenContext*"]
    IRGenContext --> env["env:<br/>IRGenEnv*"]
    IRGenContext --> irBuilder["irBuilder:<br/>IRBuilder*"]
    IRGenContext --> thisVal["thisVal:<br/>LoweredValInfo"]
```

### LoweredValInfo Value Flavors

Because Slang supports complex l-values like swizzles and subscripts, lowering expressions returns a `LoweredValInfo` rather than a single IR value pointer. This struct tracks the flavor of value it represents, such as simple r-value, pointer l-value, bound member, or subscripts [source/slang/slang-lower-to-ir.cpp:120-170]():

```mermaid
flowchart TD
    LoweredValInfo["LoweredValInfo"] --> Flavor["Flavor enum"]
    Flavor --> None["None<br/>(no value)"]
    Flavor --> Simple["Simple<br/>(IRInst* val)"]
    Flavor --> Ptr["Ptr<br/>(pointer to l-value)"]
    Flavor --> BoundMember["BoundMember<br/>(Member + this object)"]
    Flavor --> Subscript["Subscript<br/>(SubscriptDecl ref)"]
    Flavor --> BoundStorage["BoundStorage<br/>(property/subscript + args)"]
    Flavor --> SwizzledLValue["SwizzledLValue<br/>(base + element indices)"]
    Flavor --> ExtractedExistential["ExtractedExistential<br/>(extracted value + witness)"]
```

Lowering handles both r-values and l-values, including splitting types not representable natively in the IR, such as mixed ordinary/resource structs or complex l-values [source/slang/slang-lower-to-ir.cpp:66-81]().

Sources:  
[source/slang/slang-lower-to-ir.cpp:52-203]()

---

## IR Transformation and Optimization

Once the IR is generated, it undergoes a series of transformation and optimization passes. These improve performance, legalize constructs for target backends, and prepare the IR for specialization and code emission.

### Pass Phases and Examples

```mermaid
flowchart LR
    subgraph Early["Early Passes"]
        Link["linkIR()<br/>source/slang/slang-lower-to-ir.cpp"]
        Inline["Early Inlining"]
        Generic["Lower Generics"]
    end
    
    subgraph Middle["Middle Passes"]
        SCCP["performSCCP()<br/>Sparse Conditional Constant Propagation"]
        DCE["eliminateDeadCode()"]
        SSA["constructSSA()"]
        Spec["specializeIRForEntryPoint()"]
    end
    
    subgraph Late["Late/Target Passes"]
        Legal["Target Legalization Passes"]
        GLSL["GLSL Legalization"]
        SPIRV["SPIR-V Legalization"]
        TypeLegal["Type Legalization"]
    end
    
    Early --> Middle
    Middle --> Late
```

Common passes include:  
- `performSCCP()` for constant propagation [source/slang/slang-lower-to-ir.cpp:33]()  
- Dead code elimination (DCE) [source/slang/slang-lower-to-ir.cpp:18]()  
- SSA construction and simplification  
- Backend-specific legalization for SPIR-V, GLSL, etc. [source/slang/slang-emit-spirv.cpp:1-160](), [source/slang/slang-emit.cpp:1-171]()

Sources:  
[source/slang/slang-lower-to-ir.cpp:1-47](), [source/slang/slang-emit.cpp:1-171]()

---

## Code Generation Backends

The backend generates target-specific output code from the optimized IR. The architecture uses a common emitter interface with subclasses per target language or binary format.

### Emitter Class Hierarchy

Key code generation classes are organized as follows [source/slang/slang-emit-c-like.cpp:104-118](), [source/slang/slang-emit-spirv.cpp:120-135]():

```mermaid
flowchart TD
    SourceEmitterBase["SourceEmitterBase"]
    SourceEmitterBase --> CLikeSourceEmitter["CLikeSourceEmitter<br/>source/slang/slang-emit-c-like.cpp:104-118"]
    SourceEmitterBase --> SPIRVEmitContext["SPIRVEmitContext<br/>source/slang/slang-emit-spirv.cpp:120-135"]
    
    CLikeSourceEmitter --> GLSLSourceEmitter["GLSLSourceEmitter<br/>source/slang/slang-emit-glsl.cpp"]
    CLikeSourceEmitter --> HLSLSourceEmitter["HLSLSourceEmitter<br/>source/slang/slang-emit-hlsl.cpp"]
    CLikeSourceEmitter --> CPPSourceEmitter["CPPSourceEmitter<br/>source/slang/slang-emit-cpp.cpp"]
    CLikeSourceEmitter --> MetalSourceEmitter["MetalSourceEmitter<br/>source/slang/slang-emit-metal.cpp"]
    CLikeSourceEmitter --> WGSLSourceEmitter["WGSLSourceEmitter<br/>source/slang/slang-emit-wgsl.cpp"]
```

### SPIR-V Module Generation

The SPIR-V backend uses `SPIRVEmitContext` to organize instructions into logically ordered sections mandated by the SPIR-V spec, including capabilities, entry points, debug info, types, variables, and functions [source/slang/slang-emit-spirv.cpp:77-94]().

```mermaid
flowchart TD
    SpvLogicalSectionID["SpvLogicalSectionID<br/>source/slang/slang-emit-spirv.cpp:77-94"] --> Capabilities["Capabilities"]
    SpvLogicalSectionID --> Extensions["Extensions"]
    SpvLogicalSectionID --> MemoryModel["MemoryModel"]
    SpvLogicalSectionID --> EntryPoints["EntryPoints"]
    SpvLogicalSectionID --> DebugNames["DebugNames"]
    SpvLogicalSectionID --> ConstantsAndTypes["ConstantsAndTypes"]
    SpvLogicalSectionID --> GlobalVariables["GlobalVariables"]
    SpvLogicalSectionID --> FunctionDefinitions["FunctionDefinitions"]
```

SPIR-V instructions are represented in an intermediate linked structure (`SpvInst`) that aids with ordering and modularization [source/slang/slang-emit-spirv.cpp:115-132]().

Sources:  
[source/slang/slang-emit-spirv.cpp:1-160](), [source/slang/slang-emit.cpp:1-171](), [source/slang/slang-emit-c-like.cpp:104-118]()

---

## Compilation Session Management

Slang’s compilation state and procedures are managed by a session system that establishes contexts for modules, types, and program layouts.

### Session Hierarchy and Program Layout

The session system defines:  
- **GlobalSession**: compiler-wide state and shared resources  
- **ISession/IModule/IComponentType**: abstraction of compilation contexts, modules, and composed program entities  
- **ProgramLayout**: resource binding layout information for entry points [source/slang/slang-emit.cpp:158-171]()

Entry points’ profiles and target capabilities are resolved by combining module, program, and target constraints to determine the effective compilation configuration.

Sources:  
[source/slang/slang-emit.cpp:1-171]()

---

This parent page outlines the major components of the Slang shader compiler architecture. Each stage and subsystem is covered in depth across its respective child pages, as listed below:

- [Front-End: Parsing & AST Construction](#2.1)  
- [Semantic Analysis & Type Checking](#2.2)  
- [Intermediate Representation (IR)](#2.3)  
- [IR Lowering & Value Translation](#2.4)  
- [IR Transformations & Optimization](#2.5)  
- [Code Generation Backends](#2.6)  
- [Slang VM & Bytecode Interpreter](#2.7)  

For deeper technical details of each subsystem, please refer to the corresponding pages.

---

Sources:  
[source/slang/slang-lower-to-ir.cpp](), [source/slang/slang-check-decl.cpp](), [source/slang/slang-check-expr.cpp](), [source/slang/slang-parser.cpp](), [source/slang/slang-ir.cpp](), [source/slang/slang-ir-insts.h](), [source/slang/slang-emit-spirv.cpp](), [source/slang/slang-emit.cpp](), [source/slang/slang-emit-c-like.cpp]()

---

# Page: Front-End: Parsing & AST Construction

# Front-End: Parsing & AST Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/compiler-core/slang-lexer-diagnostic-defs.h](source/compiler-core/slang-lexer-diagnostic-defs.h)
- [source/compiler-core/slang-lexer.cpp](source/compiler-core/slang-lexer.cpp)
- [source/compiler-core/slang-lexer.h](source/compiler-core/slang-lexer.h)
- [source/compiler-core/slang-source-loc.cpp](source/compiler-core/slang-source-loc.cpp)
- [source/compiler-core/slang-source-loc.h](source/compiler-core/slang-source-loc.h)
- [source/compiler-core/windows/slang-win-visual-studio-util.cpp](source/compiler-core/windows/slang-win-visual-studio-util.cpp)
- [source/core/slang-char-encode.cpp](source/core/slang-char-encode.cpp)
- [source/core/slang-char-encode.h](source/core/slang-char-encode.h)
- [source/core/slang-char-util.h](source/core/slang-char-util.h)
- [source/core/slang-std-writers.cpp](source/core/slang-std-writers.cpp)
- [source/core/slang-std-writers.h](source/core/slang-std-writers.h)
- [source/core/slang-test-tool-util.cpp](source/core/slang-test-tool-util.cpp)
- [source/core/slang-test-tool-util.h](source/core/slang-test-tool-util.h)
- [source/slang/slang-ast-builder.cpp](source/slang/slang-ast-builder.cpp)
- [source/slang/slang-ast-builder.h](source/slang/slang-ast-builder.h)
- [source/slang/slang-ast-type.cpp](source/slang/slang-ast-type.cpp)
- [source/slang/slang-ast-type.h](source/slang/slang-ast-type.h)
- [source/slang/slang-ast-val.cpp](source/slang/slang-ast-val.cpp)
- [source/slang/slang-ast-val.h](source/slang/slang-ast-val.h)
- [source/slang/slang-ir-obfuscate-loc.cpp](source/slang/slang-ir-obfuscate-loc.cpp)
- [source/slang/slang-preprocessor.cpp](source/slang/slang-preprocessor.cpp)
- [source/slang/slang-preprocessor.h](source/slang/slang-preprocessor.h)
- [source/slangc/main.cpp](source/slangc/main.cpp)
- [tests/bugs/gh-11858-malformed-utf8.slang](tests/bugs/gh-11858-malformed-utf8.slang)
- [tests/diagnostics/end-of-input.slang](tests/diagnostics/end-of-input.slang)
- [tests/diagnostics/float-literal-bad-numbers.slang](tests/diagnostics/float-literal-bad-numbers.slang)
- [tests/diagnostics/float-literal-bad-suffixes.slang](tests/diagnostics/float-literal-bad-suffixes.slang)
- [tests/diagnostics/float-literal-overflow.slang](tests/diagnostics/float-literal-overflow.slang)
- [tests/diagnostics/int-literal-errors.slang](tests/diagnostics/int-literal-errors.slang)
- [tests/diagnostics/int-literal-errors.slang.expected](tests/diagnostics/int-literal-errors.slang.expected)
- [tests/front-end/char-literal.slang](tests/front-end/char-literal.slang)
- [tests/front-end/float-literal-values-rounding-dec-compute.slang](tests/front-end/float-literal-values-rounding-dec-compute.slang)
- [tests/front-end/float-literal-values-rounding-dec.slang](tests/front-end/float-literal-values-rounding-dec.slang)
- [tests/front-end/raw-string-literal.slang](tests/front-end/raw-string-literal.slang)
- [tests/front-end/raw-string-literal.slang.expected](tests/front-end/raw-string-literal.slang.expected)
- [tools/platform/windows/win-window.cpp](tools/platform/windows/win-window.cpp)
- [tools/slang-test/slangc-tool.cpp](tools/slang-test/slangc-tool.cpp)
- [tools/slang-unit-test/unit-test-source-file-set-contents.cpp](tools/slang-unit-test/unit-test-source-file-set-contents.cpp)

</details>



This document details the front-end parsing phase of the Slang compiler, encompassing tokenization via the lexer, preprocessing of tokens, and the construction of the Abstract Syntax Tree (AST). The contents chiefly concern the implementation and interplay of files like `slang-lexer.cpp`, `slang-preprocessor.cpp`, `slang-parser.cpp`, and the AST-related files, including AST node hierarchy and the `ASTBuilder`/`Val`/`Type` constructs.

---

## Purpose and Scope

Parsing transforms raw text source code into an organized, hierarchical representation—the AST—that subsequent compiler phases analyze and transform. Key front-end components covered here include:

- Lexer: Scans input characters and produces tokens.
- Preprocessor: Handles directives, macros, and token stream transformations.
- Parser: Consumes tokens and produces the AST.
- AST Infrastructure: AST node definitions, builder patterns, and type/value representation.

Sources: `source/compiler-core/slang-lexer.cpp`, `source/slang/slang-preprocessor.cpp`, `source/slang/slang-parser.cpp`

---

## Lexical Analysis: Lexer and Tokens

### Overview

The lexer transforms raw byte streams from source files into a well-defined sequence of tokens such as identifiers, literals, keywords, and operators. Tokens carry semantic information and source location metadata.

### Implementation Highlights

- The `Lexer` class serves as the core tokenizer, initialized with a `SourceView`, diagnostic sink for error reporting, a `NamePool` for identifier interning, and a memory arena for allocations [source/compiler-core/slang-lexer.cpp:101-127]().
- Tokens are represented by the `Token` class, embedding:
  - `TokenType type`: Enum describing the token kind (identifier, keyword, literal, operator, end-of-file, etc.).
  - `SourceLoc loc`: Source location for precise error messages [source/compiler-core/slang-source-loc.h:130-153]().
  - Token flags for lexical context (start of line, after whitespace, etc.) [source/compiler-core/slang-lexer.cpp:125-126]().
  - Content accessible as an `UnownedStringSlice`.
  
- The lexer is designed to read characters while handling source- and token-specific idioms such as escaped newlines, Unicode code points, and multi-byte sequences [source/compiler-core/slang-lexer.cpp:200-260]().

- `TokenReader` wraps token sequences, providing a cursor and lookahead, facilitating the parser’s need to peek and consume tokens reliably [source/compiler-core/slang-lexer.cpp:40-75]().

### Lexer Data Flow Diagram (Natural Language to Code Entity Space)

```mermaid
flowchart LR
    SourceView["SourceView (slang-source-loc.h)"] --> Lexer["Lexer (slang-lexer.cpp)"]
    DiagnosticSink["DiagnosticSink"] --> Lexer
    NamePool["NamePool"] --> Lexer
    MemoryArena["MemoryArena"] --> Lexer

    Lexer --> Token["Token (slang-lexer.h)"]
    Token --> TokenReader["TokenReader (slang-lexer.cpp)"]
    TokenReader --> Parser["Parser (slang-parser.cpp)"]

    subgraph TokenType Enum
        Identifier["Identifier"]
        IntegerLiteral["IntegerLiteral"]
        StringLiteral["StringLiteral"]
        Keyword["Keyword"]
        Operator["Operator"]
        EndOfFile["EndOfFile"]
    end

    Token --> Identifier
    Token --> IntegerLiteral
    Token --> StringLiteral
    Token --> Keyword
    Token --> Operator
    Token --> EndOfFile
```

Sources: `source/compiler-core/slang-lexer.cpp`, `source/compiler-core/slang-source-loc.h`

---

## Preprocessor: Macro Handling and Token Stream Transformation

### Overview

Slang’s preprocessor processes tokens from the lexer to handle directives like `#define`, `#if`, and macro expansions, transforming token streams for the parser input. It behaves similarly to a C/C++-style preprocessor but operates directly on the same token stream used by the compiler rather than separate lexical phases [source/slang/slang-preprocessor.cpp:3-50]().

### Key Preprocessor Components

- **InputStream**: Abstracts a token stream source, helping to unify input from files, macro expansions, and other contexts [source/slang/slang-preprocessor.cpp:152-178]().

- **Environment**: Maintains mapping from macro names to macro definitions, supporting nested scopes of macros [source/slang/slang-preprocessor.cpp:117-130]().

- **Conditionals**: Support for `#if`/`#elif`/`#else`/`#endif` conditions is tracked using a `Conditional` structure, managing nesting and active/inactive states for token skipping [source/slang/slang-preprocessor.cpp:70-115]().

- The preprocessor reads tokens, applies macro expansions inline, and manages conditional skipping, producing a final token stream for syntax parsing.

### Preprocessor Token Flow

```mermaid
flowchart LR
    Lexer["Lexer (slang-lexer.cpp)"] --> Preprocessor["Preprocessor (slang-preprocessor.cpp)"]
    Preprocessor --> TokenStreamOut["Output Token Stream"]
    TokenStreamOut --> Parser["Parser (slang-parser.cpp)"]

    Preprocessor --> Environment["Environment"]
    Preprocessor --> ConditionalStack["Conditional Stack"]

    Environment --> MacroDefinition["MacroDefinition"]
    ConditionalStack --> Conditional["Conditional"]
```

Sources: `source/slang/slang-preprocessor.cpp`

---

## Parser: Syntax Tree Construction

### Overview

The `Parser` consumes the preprocessed token stream to build the AST. It features:

- Recursive-descent parsing with predictive lookahead.
- Use of `ASTBuilder` to allocate and reuse AST nodes (`Decl`, `Stmt`, `Expr`) [source/slang/slang-ast-builder.h:15-152]().
- Handling of parsing stages (`ParsingStage` enum) to distinguish between declarations and bodies.
- Recovery modes to handle unexpected tokens without cascading errors.
- Maintenance of scopes for symbol resolution during parsing.

### Core Data Structures

- **Parser State:**
  - `ASTBuilder* m_astBuilder`: For AST node allocation.
  - `TokenReader m_tokenReader`: Provides tokens with lookahead.
  - `NamePool* m_namePool`: For identifier interning and fast comparisons.
  - `Scope* m_currentScope`: Tracks current symbol scope.
  - `ModuleDecl* m_moduleDecl`: Top-level module being parsed.
  - `ParsingStage m_parsingStage`: To separate declaration parsing from body parsing.
  - `bool m_recovering`: Whether the parser is in error recovery mode.

- **Parsing Functions:**
  - `parseSourceFile(ContainerDecl* containerDecl)`: Parses the entire translation unit/module.
  - `ParseDecl()`: Parse a single declaration.
  - `ParseStatement()`: Parse a statement.
  - `ParseExpression()`: Parse expressions with precedence climbing.
  - `ParseType()`: Parse type expressions.

### Parser Core Diagram

```mermaid
classDiagram
    class Parser {
        +ASTBuilder* m_astBuilder
        +TokenReader m_tokenReader
        +NamePool* m_namePool
        +Scope* m_currentScope
        +ModuleDecl* m_moduleDecl
        +ParsingStage m_parsingStage
        +bool m_recovering
        +parseSourceFile(container: ContainerDecl*)
        +ParseDecl() Decl*
        +ParseStatement() Stmt*
        +ParseExpression() Expr*
        +ParseType() Type*
    }

    class ASTBuilder {
        +create<T>() T*
    }

    class Scope {
        +ContainerDecl* containerDecl
        +Scope* parent
    }

    Parser --> ASTBuilder
    Parser --> TokenReader
    Parser --> Scope
```

Sources: `source/slang/slang-parser.cpp`

---

## AST Node Hierarchy and Builder

### Overview

The AST represents the program syntactically as a hierarchy with nodes for declarations (e.g., functions, structs), statements (e.g., if statements, blocks), and expressions (variables, literals, operators).

Key concepts:
- Nodes are allocated via `ASTBuilder` to support memory arena allocation and deduplication.
- Specialized `Val` and `Type` nodes encapsulate compile-time known values and types [source/slang/slang-ast-val.cpp:36-100](), [source/slang/slang-ast-type.cpp:50-75]().
- Each node stores source location information for diagnostics.

### AST Core Types

| Category        | Example Classes            | Role                                          |
|-----------------|---------------------------|-----------------------------------------------|
| **NodeBase**    | Base class for all AST nodes | Holds common data such as source location.   |
| **Decl**        | `ModuleDecl`, `StructDecl`, `VarDecl` | Represents named program constructs.          |
| **ContainerDecl** | `ModuleDecl`, `StructDecl`, etc. | Decl nodes that own other declarations.     |
| **Stmt**        | `BlockStmt`, `IfStmt`, `ForStmt`     | Represent executable statements.              |
| **Expr**        | `InvokeExpr`, `VarExpr`, `LiteralExpr` | Represent computed values.                     |
| **Val** & **Type**| `ConstantIntVal`, `DeclRefType`  | Compile-time values and types layered over AST.|

### Memory Management

`ASTBuilder` manages allocation blocks and provides creation methods that reuse or cache nodes when possible for efficiency [source/slang/slang-ast-builder.cpp:14-40]().

### Sample AST Hierarchy Diagram

```mermaid
classDiagram
    class NodeBase {
        +SourceLoc loc
    }
    class Decl {
        +Modifier* modifiers
        +Name* name
        +ContainerDecl* parent
    }
    class ContainerDecl {
        +List<Decl*> members
        +Scope* ownedScope
    }
    class Stmt {}
    class Expr {
        +Type* type
    }

    NodeBase <|-- Decl
    Decl <|-- ContainerDecl
    NodeBase <|-- Stmt
    NodeBase <|-- Expr
    Decl <|-- VarDecl
    ContainerDecl <|-- StructDecl
    ContainerDecl <|-- ModuleDecl
```

Sources: `source/slang/slang-ast-builder.cpp`, `source/slang/slang-ast-builder.h`, `source/slang/slang-ast-val.cpp`, `source/slang/slang-ast-type.cpp`

---

## Expression Parsing and Precedence

### Expression Parsing Overview

Expressions are parsed using a precedence climbing algorithm, structured by operator binding strengths (such as assignment, logical operations, relational operators, additive, multiplicative, prefix, and postfix operators).

### Parsing Process

- The parser starts from expression parsing routines and recursively parses sub-expressions respecting operator precedence.
- Leaf expressions include literals, identifiers, and parenthesized expressions.
- Postfix operators (function calls, member accesses) are parsed iteratively.
- Prefix operators are parsed before other binary operators.

Sources: `source/slang/slang-parser.cpp`

---

## Meta-programming and Built-in Types

Slang embeds language features using `.meta.slang` files parsed during the front-end phase. These describe types, interfaces, and intrinsic operations recognized by the compiler:

- `core.meta.slang` defines fundamental types and interfaces (`IArithmetic`, `IComparable`).
- `hlsl.meta.slang` defines HLSL-specific types and intrinsic magic types (`ByteAddressBuffer`, `RWStructuredBuffer`) with annotations for compiler support.

These meta declarations integrate tightly into type and value representations during parsing and semantic analysis.

Sources: `source/slang/slang-preprocessor.cpp`

---

## Diagnostics Integration

- The parser and lexer report errors and warnings via a diagnostic infrastructure based on `DiagnosticSink`.
- Source locations (`SourceLoc`) embedded in tokens and AST nodes enable precise pinpointing of issues [source/compiler-core/slang-source-loc.h:20-51]().
- The parser supports error recovery to suppress repeated diagnostics during faulty parsing contexts.

Sources: `source/compiler-core/slang-source-loc.h`

---

## Name Pool and Identifier Management

- The `NamePool` provides atomized storage and lookup of identifiers, enabling $O(1)$ comparison by pointer rather than string [source/slang/slang-ast-builder.cpp:16-40]().
- The parser uses the pooled names to track declarations and scopes efficiently.

Sources: `source/slang/slang-ast-builder.cpp`

---

# Summary Diagram: From Source Text to AST (Natural Language to Code Entity Space)

```mermaid
flowchart LR
    SrcText["Source Text"] --> Lexer["Lexer (slang-lexer.cpp)"]
    Lexer --> Preprocessor["Preprocessor (slang-preprocessor.cpp)"]
    Preprocessor --> TokenStream["TokenStream"]
    TokenStream --> Parser["Parser (slang-parser.cpp)"]

    Parser --> ASTBuilder["ASTBuilder (slang-ast-builder.cpp)"]
    ASTBuilder --> AST["AST Nodes (slang-ast-builder.h)"]
    AST --> ValType["Val & Type (slang-ast-val.cpp, slang-ast-type.cpp)"]

    subgraph Front-End Pipeline
        Lexer
        Preprocessor
        Parser
        ASTBuilder
        AST
        ValType
    end
```

Sources: `source/compiler-core/slang-lexer.cpp`, `source/slang/slang-preprocessor.cpp`, `source/slang/slang-parser.cpp`, `source/slang/slang-ast-builder.cpp`, `source/slang/slang-ast-val.cpp`, `source/slang/slang-ast-type.cpp`

---

# References

| Topic                      | File(s)                              |
|----------------------------|------------------------------------|
| Lexer                      | `source/compiler-core/slang-lexer.cpp` |
| Preprocessor               | `source/slang/slang-preprocessor.cpp`  |
| Parser & Token Management  | `source/slang/slang-parser.cpp`          |
| ASTBuilder and Nodes       | `source/slang/slang-ast-builder.cpp` and `.h` |
| Compile-time Values and Types | `source/slang/slang-ast-val.cpp`, `source/slang/slang-ast-type.cpp`  |
| Source Location Tracking   | `source/compiler-core/slang-source-loc.h` |

Sources: `source/compiler-core/slang-lexer.cpp`, `source/slang/slang-preprocessor.cpp`, `source/slang/slang-parser.cpp`, `source/slang/slang-ast-builder.cpp`, `source/slang/slang-ast-val.cpp`, `source/slang/slang-ast-type.cpp`, `source/compiler-core/slang-source-loc.h`

---

# Page: Semantic Analysis & Type Checking

# Semantic Analysis & Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/slang/slang-ast-stmt.h](source/slang/slang-ast-stmt.h)
- [source/slang/slang-check-inheritance.cpp](source/slang/slang-check-inheritance.cpp)
- [source/slang/slang-check-stmt.cpp](source/slang/slang-check-stmt.cpp)
- [source/slang/slang-check-type.cpp](source/slang/slang-check-type.cpp)
- [source/slang/slang-check.cpp](source/slang/slang-check.cpp)

</details>



This document covers the semantic analysis and type checking phases of the Slang compiler pipeline. This phase validates the semantic correctness of parsed AST nodes, resolves type information, performs overload resolution, and validates interface constraints, capability requirements, inheritance, statement correctness, and lookup. For information about AST construction, see [Front-End: Parsing & AST Construction](#2.1). For information about the IR representation that results from lowering analyzed ASTs, see [Intermediate Representation (IR)](#2.3).

## Overview

Semantic analysis in Slang involves multiple passes over the parsed AST to progressively check for semantic correctness, enrich declarations with type information, validate inheritance and conformance, check statements, resolve overloads, and perform type resolution. The primary implementation is centered around the visitor pattern, most notably the `SemanticsVisitor` class, and specialized visitors such as `SemanticsStmtVisitor` and declaration visitors (`SemanticsDeclModifiersVisitor`, `SemanticsDeclBasesVisitor`, etc.).

The multi-pass checking strategy leverages a carefully controlled state progression model for declarations using the `DeclCheckState` enumeration. This enables on-demand checking and ensures that declarations are incrementally processed to their required level of semantic validation.

Sources: [source/slang/slang-check-decl.cpp:90-177](), [source/slang/slang-check-impl.h:8-10]()

---

## Multi-Pass Semantic Checking Architecture

The semantic analysis phase is structured as multiple visitor passes that extend the `SemanticsVisitorBase` classes. Declarations progress through a pipeline of check states, each representing a semantic validation milestone.

Title: "Multi-Pass Semantic Checking Pipeline"
```mermaid
flowchart TD
    AST["Parsed AST ModuleDecl"] --> ModifierCheck["SemanticsDeclModifiersVisitor"]
    ModifierCheck --> ScopeWiring["SemanticsDeclScopeWiringVisitor"]
    ScopeWiring --> Attributes["SemanticsDeclAttributesVisitor"]
    Attributes --> Header["SemanticsDeclHeaderVisitor"]
    
    Header --> Redecl["SemanticsDeclRedeclarationVisitor"]
    Redecl --> Bases["SemanticsDeclBasesVisitor"]
    Bases --> TypeRes["SemanticsDeclTypeResolutionVisitor"]
    TypeRes --> Body["SemanticsDeclBodyVisitor"]
    
    Body --> Reference["SemanticsDeclReferenceVisitor"]
    Reference --> ValidatedAST["Fully Checked AST"]
    
    ValidatedAST --> IRLower["IR Lowering lowerToIR"]

    subgraph Visitor_Implementation_Space
        SemanticsVisitor["SemanticsVisitor slang-check.cpp"]
        SemanticsDeclVisitorBase["SemanticsDeclVisitorBase slang-check-decl.cpp"]
    end
```

Each `Decl` instance moves through semantic states tracked by `DeclCheckState`:
- `Unchecked`
- `ModifiersChecked`
- `AttributesChecked`
- `ReadyForLookup`
- `ReadyForReference`
- `ReadyForConformances`
- `TypesFullyResolved`
- `DefinitionChecked`
- `FullyChecked`

The `ensureDecl()` function is the main driver advancing a declaration to a target semantic state, invoking the relevant visitors for each stage.

Sources: [source/slang/slang-check-decl.cpp:90-156](), [source/slang/slang-check-decl.cpp:164-177](), [source/slang/slang-check-impl.h:8-10]()

---

## Statement Semantics: Checking and Lookup Context

Statements are checked using the `SemanticsStmtVisitor` subclass, which extends `SemanticsVisitor` with facilities for managing nested statement contexts, statement labels, and control flow targets (`break`, `continue`).

- **Outer Statements Stack**: The visitor maintains a linked list stack of outer statements (`OuterStmtInfo`) via `WithOuterStmt` RAII blocks [source/slang/slang-check-stmt.cpp:12-34](). This allows validation of control flow jumps targeting labeled statements or enclosing `break`-able statements.
- **Statement Kinds**: The visitor handles statements defined in [source/slang/slang-ast-stmt.h:10-291](), including `DeclStmt`, `BlockStmt`, `SeqStmt`, `LabelStmt`, `BreakStmt`, and `ContinueStmt`.

Title: "Statement Checking and Control Flow Flowchart"
```mermaid
flowchart TD
    StmtVisitor["SemanticsStmtVisitor"] --> OuterStack["OuterStmtInfo Stack"]
    OuterStack --> ControlFlow["Manage Control Flow Targets"]
    StmtVisitor --> checkStmt["SemanticsVisitor::checkStmt"]
    checkStmt --> visitBlockStmt["visitBlockStmt"]
    checkStmt --> visitDeclStmt["visitDeclStmt"]
    checkStmt --> visitSeqStmt["visitSeqStmt"]
    checkStmt --> visitBreakStmt["visitBreakStmt"]
```

Sources: [source/slang/slang-check-stmt.cpp:12-207](), [source/slang/slang-ast-stmt.h:10-291]()

---

## Type Checking and Type Resolution

Types in Slang are represented by an extensible AST-level and semantic-level type hierarchy. The process of semantic type checking involves translating type representation expressions (`TypeRepr`) into semantic `Type` objects, resolving associated type arguments, and handling implicit dereferences.

The `SemanticsVisitor` class provides key methods for type checking [source/slang/slang-check-type.cpp:41-229]():
- `TranslateTypeNode(Expr*)`: Resolves a syntactic type expression into a semantic `Type`.
- `ExpectAType(Expr*)`: Validates that an expression resolves to a proper type or emits diagnostics.
- `ExtractTypeFromTypeRepr(Expr*)`: Extracts the underlying semantic `Type` from a type representation expression.
- `getConstantBufferType(Type* elementType, Type* layoutType)`: Constructs structured buffer types with compliance checking.

Title: "Type Resolution Pipeline"
```mermaid
flowchart TD
    TypeReprExpr["TypeRepr Expr"] --> TranslateTypeNode["SemanticsVisitor::TranslateTypeNode"]
    TranslateTypeNode --> ExpectATypeRepr["ExpectATypeRepr"]
    ExpectATypeRepr --> ExtractTypeFromTypeRepr["ExtractTypeFromTypeRepr"]
    ExtractTypeFromTypeRepr --> SemanticType["Type*"]
```

Sources: [source/slang/slang-check-type.cpp:41-229]()

---

## Inheritance and Conformance Checking

Slang performs elaborate inheritance analysis during semantic checking to compute linearized inheritance information, including facets and interface conformances via `SharedSemanticsContext` [source/slang/slang-check-inheritance.cpp:1-198]().

- **InheritanceInfo Cache**: Maintains computed base sets and facets with dependency epoch stamps.
- **Cache Invalidation**: Uses `DeclExtensionEpoch` values to track mutations and purge stale cached results [source/slang/slang-check-inheritance.cpp:11-40]().
- **Subtype Witness Cache**: Maps type pairs `(sub, sup)` to conformance witnesses, keyed by generation stamps [source/slang/slang-check-inheritance.cpp:95-137]().

Title: "Inheritance Information and Subtype Witness Caching"
```mermaid
flowchart TD
    TypeOrDecl["Type or DeclRef"] --> getInheritanceInfo["SharedSemanticsContext::getInheritanceInfo"]
    getInheritanceInfo --> CheckCache["Check Cached Entry Validity"]
    CheckCache -->|Valid| ReturnCachedInfo["Return Cached InheritanceInfo"]
    CheckCache -->|Invalid| ComputeInfo["Compute InheritanceInfo"]
    ComputeInfo --> CacheNewInfo["Cache Result with Epoch Stamps"]

    subgraph Subtype_Witness_Cache
        CacheNewInfo --> CacheWitness["cacheSubtypeWitness"]
        QueryWitness["tryGetSubtypeWitnessFromCache"] --> CacheWitness
    end
```

Sources: [source/slang/slang-check-inheritance.cpp:1-198]()

---

## Overload Resolution

Slang implements overload resolution to select the best matching function or operator candidate based on argument types, conversion costs, and constraints.

Title: "Overload Resolution Flow"
```mermaid
flowchart TD
    InvokeExpr["InvokeExpr"] --> ResolveInvoke["ResolveInvoke"]
    ResolveInvoke --> GatherCandidates["AddOverloadCandidates"]
    GatherCandidates --> FilterApplicable["TryCheckOverloadCandidate"]
    FilterApplicable --> ValidCandidates["Valid Candidates List"]
    ValidCandidates --> RankByCost["Compare Conversion Costs"]
    RankByCost --> BestMatch["Select Best Candidate"]
    BestMatch -->|Unique| SelectedCandidate["CompleteOverloadCandidate"]
    BestMatch -->|Multiple| AmbiguousError["Diagnose Ambiguity"]
```

Sources: [source/slang/slang-check-overload.cpp:26-70](), [source/slang/slang-check-impl.h:191-207]()

---

## Conformance and Constraint Solving in Generics

Generics in Slang leverage a constraint-solving system to infer types and check interface conformances during specialization. `GenericInferenceContext` manages generic parameter solving and the state of argument mappings. Existential types can be opened during semantic checking to extract their concrete underlying type and associated witness.

Sources: [source/slang/slang-check-constraint.cpp:1-50](), [source/slang/slang-check-expr.cpp:159-198]()

---

## Memory Layout & Buffer Type Representation

Memory layout validation during semantic analysis uses the `IBufferDataLayout` interface to represent and check buffer types under different layout rules:

| Layout Type | Intrinsic IR Op | Applicable Targets |
|---|---|---|
| `Std140DataLayout` | `kIROp_Std140BufferLayoutType` | `spirv`, `glsl` |
| `Std430DataLayout` | `kIROp_Std430BufferLayoutType` | `spirv`, `glsl`, `llvm` |
| `CDataLayout` | `kIROp_CBufferLayoutType` | `spirv`, `llvm`, `cpp`, `cuda` |

Sources: [source/slang/hlsl.meta.slang:41-71]()

---

## L-Value Lowering and Value Tracking

When lowering AST nodes to IR, the compiler tracks expressions as values or L-values using `LoweredValInfo`. Flavors include `Simple`, `Ptr`, `Swizzle`, and `Subscript`.

Title: "L-Value Flavors and Lowering"
```mermaid
flowchart LR
    ASTExpr["AST Expression"] --> LowerToIR["lowerToIR slang-lower-to-ir.cpp"]
    LowerToIR --> LValInfo["LoweredValInfo"]
    
    subgraph L_Value_Flavors
        LValInfo --> Simple["Simple IRInst*"]
        LValInfo --> Ptr["Ptr Pointer to IRInst"]
        LValInfo --> Swizzle["SwizzledLValue"]
        LValInfo --> Subscript["BoundStorage Subscript"]
    end
```

Sources: [source/slang/slang-lower-to-ir.cpp:54-82](), [source/slang/slang-lower-to-ir.cpp:125-158]()

---

# Bridging Natural Language Space to Code Entity Space

### Semantic Checking Pipeline: Natural Language to Code Entities

Title: "Semantic Checking Natural Language to Code Entities"
```mermaid
flowchart TD
    NL_AST["Parsed Source Code AST"] --> P_Code["ModuleDecl slang-ast.cpp"]
    P_Code --> VisitorStages["Visitor Stages"]
    
    VisitorStages --> |Modifiers Pass| MCode["SemanticsDeclModifiersVisitor slang-check-decl.cpp"]
    VisitorStages --> |Inheritance Pass| ICode["SemanticsDeclBasesVisitor slang-check-inheritance.cpp"]
    VisitorStages --> |Type Resolution| TCode["SemanticsDeclTypeResolutionVisitor slang-check-type.cpp"]
    VisitorStages --> |Statement Checking| SCode["SemanticsStmtVisitor slang-check-stmt.cpp"]
    VisitorStages --> |Overload Resolution| OCode["ResolveInvoke slang-check-overload.cpp"]
    
    SCode --> |Control Flow Resolution| ControlFlow["OuterStmtInfo Stack slang-check-stmt.cpp"]
    OCode --> |Candidate Ranking| OverloadCache["OperatorOverloadCache slang-check-impl.h"]
```

Sources: [source/slang/slang-check-stmt.cpp:12-34](), [source/slang/slang-check-inheritance.cpp:1-198](), [source/slang/slang-check-type.cpp:41-68]()

### Expression Type Checking: Natural Language to Code Entities

Title: "Expression Type Checking Natural Language to Code Entities"
```mermaid
flowchart TD
    NL_Expr["Source Expression"] --> AST_Expr["Expr node slang-ast-expr.h"]
    AST_Expr --> Semantics["SemanticsVisitor::CheckExpr slang-check-expr.cpp"]
    
    Semantics --> ResolveOverload["ResolveInvoke overload resolution slang-check-overload.cpp"]
    Semantics --> ConstFold["Constant Folding Val extraction slang-check-type.cpp"]
    
    ResolveOverload --> Conversion["Type Conversion slang-check-conversion.cpp"]
    Conversion --> TypedExpr["Typed and Checked Expr Expr*"]
```

Sources: [source/slang/slang-check-type.cpp:177-229](), [source/slang/slang-check-expr.cpp:159-198]()

---

# Summary

Semantic analysis in Slang is a multi-stage, visitor-driven process that validates declarations, expressions, and statements. Type checking integrates tightly with overload resolution and constraint solving for generics. The system incorporates caching and epoch-based invalidation for efficient inheritance and conformance checking. Control flow checking uses a stack of outer statements to enforce valid usage of statements like `break` and `continue`.

Sources: [source/slang/slang-check-stmt.cpp:1-207](), [source/slang/slang-check-inheritance.cpp:1-198](), [source/slang/slang-check-type.cpp:1-229]()

---

# Page: Intermediate Representation (IR)

# Intermediate Representation (IR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/slang/core.meta.slang](source/slang/core.meta.slang)
- [source/slang/glsl.meta.slang](source/slang/glsl.meta.slang)
- [source/slang/hlsl.meta.slang](source/slang/hlsl.meta.slang)
- [source/slang/slang-ast-base.h](source/slang/slang-ast-base.h)
- [source/slang/slang-ast-decl.h](source/slang/slang-ast-decl.h)
- [source/slang/slang-ast-dump.cpp](source/slang/slang-ast-dump.cpp)
- [source/slang/slang-ast-modifier.h](source/slang/slang-ast-modifier.h)
- [source/slang/slang-ast-support-types.h](source/slang/slang-ast-support-types.h)
- [source/slang/slang-capabilities.capdef](source/slang/slang-capabilities.capdef)
- [source/slang/slang-check-conformance.cpp](source/slang/slang-check-conformance.cpp)
- [source/slang/slang-check-constraint.cpp](source/slang/slang-check-constraint.cpp)
- [source/slang/slang-check-conversion.cpp](source/slang/slang-check-conversion.cpp)
- [source/slang/slang-check-decl.cpp](source/slang/slang-check-decl.cpp)
- [source/slang/slang-check-expr.cpp](source/slang/slang-check-expr.cpp)
- [source/slang/slang-check-impl.h](source/slang/slang-check-impl.h)
- [source/slang/slang-check-modifier.cpp](source/slang/slang-check-modifier.cpp)
- [source/slang/slang-check-overload.cpp](source/slang/slang-check-overload.cpp)
- [source/slang/slang-emit-c-like.cpp](source/slang/slang-emit-c-like.cpp)
- [source/slang/slang-emit-c-like.h](source/slang/slang-emit-c-like.h)
- [source/slang/slang-emit-glsl.cpp](source/slang/slang-emit-glsl.cpp)
- [source/slang/slang-emit-glsl.h](source/slang/slang-emit-glsl.h)
- [source/slang/slang-emit-hlsl.cpp](source/slang/slang-emit-hlsl.cpp)
- [source/slang/slang-emit-hlsl.h](source/slang/slang-emit-hlsl.h)
- [source/slang/slang-emit-spirv.cpp](source/slang/slang-emit-spirv.cpp)
- [source/slang/slang-emit.cpp](source/slang/slang-emit.cpp)
- [source/slang/slang-ir-glsl-legalize.cpp](source/slang/slang-ir-glsl-legalize.cpp)
- [source/slang/slang-ir-insts-stable-names.lua](source/slang/slang-ir-insts-stable-names.lua)
- [source/slang/slang-ir-insts.h](source/slang/slang-ir-insts.h)
- [source/slang/slang-ir-insts.lua](source/slang/slang-ir-insts.lua)
- [source/slang/slang-ir-lower-buffer-element-type.cpp](source/slang/slang-ir-lower-buffer-element-type.cpp)
- [source/slang/slang-ir-spirv-legalize.cpp](source/slang/slang-ir-spirv-legalize.cpp)
- [source/slang/slang-ir-util.cpp](source/slang/slang-ir-util.cpp)
- [source/slang/slang-ir-util.h](source/slang/slang-ir-util.h)
- [source/slang/slang-ir-validate.cpp](source/slang/slang-ir-validate.cpp)
- [source/slang/slang-ir-validate.h](source/slang/slang-ir-validate.h)
- [source/slang/slang-ir.cpp](source/slang/slang-ir.cpp)
- [source/slang/slang-ir.h](source/slang/slang-ir.h)
- [source/slang/slang-lookup.cpp](source/slang/slang-lookup.cpp)
- [source/slang/slang-lookup.h](source/slang/slang-lookup.h)
- [source/slang/slang-lower-to-ir.cpp](source/slang/slang-lower-to-ir.cpp)
- [source/slang/slang-mangle.cpp](source/slang/slang-mangle.cpp)
- [source/slang/slang-parser.cpp](source/slang/slang-parser.cpp)
- [source/slang/slang-syntax.cpp](source/slang/slang-syntax.cpp)
- [source/slang/slang-syntax.h](source/slang/slang-syntax.h)

</details>



## Purpose and Scope

The Slang Intermediate Representation (IR) is a typed, Static Single Assignment (SSA) form intermediate language serving as the central data structure between front-end semantic analysis and back-end code generation. It provides a low-level, target-independent representation of shader programs suitable for optimization, specialization, and transformation passes.

This page details the internal structure of the IR, including the instruction (`IRInst`) hierarchy, module organization, cloning and validation techniques, and the Lua-based meta-programming system used for defining IR instructions. For information about lowering from AST to IR, consult `source/slang/slang-lower-to-ir.cpp` [source/slang/slang-lower-to-ir.cpp:1-81](). For IR optimizations and transformations, see `source/slang/slang-emit.cpp` [source/slang/slang-emit.cpp:1-172]().

---

## IR in the Compilation Pipeline

The IR represents the core mid-level representation in the compiler pipeline. ASTs are lowered to IR after semantic analysis, and IR is optimized and consumed by backend emitters (e.g., SPIR-V, HLSL) to produce target code.

Title: "Compiler Pipeline Data Flow and Code Entities"
```mermaid
graph LR
    subgraph "Front-End"
    AST["ASTDeclNode (slang-ast-decl.h)"]
    SemCheck["SemanticsVisitor (slang-check-expr.cpp)"]
    end

    subgraph "IR Layer"
    IRGen["IRGenContext (slang-lower-to-ir.cpp)"]
    IRMod["IRModule (slang-ir.h)"]
    IRPasses["IRPassWrapper (slang-emit.cpp)"]
    end

    subgraph "Back-End"
    Emitters["CLikeSourceEmitter (slang-emit-c-like.cpp)"]
    TargetCode["TargetArtifact (compiler-core)"]
    end

    AST --> SemCheck
    SemCheck --> IRGen
    IRGen --> IRMod
    IRMod --> IRPasses
    IRPasses --> Emitters
    Emitters --> TargetCode
```
Sources: [source/slang/slang-lower-to-ir.cpp:1-81](), [source/slang/slang-emit.cpp:1-172](), [source/slang/slang-emit-c-like.cpp:37-122]()

---

## Core IR Components

### IRInst Hierarchy

All IR values and instructions are instances of the `IRInst` class, defined in `source/slang/slang-ir.h` [source/slang/slang-ir.h:237-248](). The IR uses an extensive hierarchy of instruction types, generated and managed via a Lua-based "Fiddle" system which simplifies the definition and extension of instruction types and opcodes.

Title: "IR Instruction Hierarchy and Code Classes"
```mermaid
graph TB
    IRInst["IRInst (source/slang/slang-ir.h)"]
    IRType["IRType (source/slang/slang-ir.h)"]
    IRDecoration["IRDecoration (source/slang/slang-ir-insts.h)"]
    IRParent["IRParentInst (source/slang/slang-ir.h)"]

    IRInst --> IRType
    IRInst --> IRDecoration
    IRInst --> IRParent

    IRParent --> IRModule["IRModule (source/slang/slang-ir.h)"]
    IRParent --> IRFunc["IRFunc (source/slang/slang-ir.h)"]
    IRParent --> IRBlock["IRBlock (source/slang/slang-ir.h)"]

    IRDecoration --> IRNameHint["IRNameHintDecoration (slang-ir-insts.h)"]
    IRDecoration --> IRLinkage["IRLinkageDecoration (slang-ir.h)"]
    IRDecoration --> IRTargetIntrinsic["IRTargetIntrinsicDecoration (slang-ir-insts.h)"]
```
- `IRInst` represents a general instruction or value with an opcode.
- `IRType` represents type entities (types themselves inherit from `IRInst`).
- `IRDecoration` is metadata attached to instructions.
- `IRParent` represents IR entities that can contain child instructions (modules, functions, blocks).

Sources: [source/slang/slang-ir.h:237-248](), [source/slang/slang-ir-insts.h:27-51]()

---

### IRInst - The Base Instruction Class

Each IR instruction (`IRInst`) holds:

| Field       | Accessor             | Description                                         |
|-------------|----------------------|-----------------------------------------------------|
| `op`        | `getOp()`            | The opcode enum identifying instruction type (e.g., `kIROp_Add`) [source/slang/slang-ir.h:67-71]() |
| `typeUse`   | `getFullType()`      | The IR type of the instruction's value [source/slang/slang-ir.h:249-251]() |
| `parent`    | `parent`             | The container instruction (block/function/module) [source/slang/slang-ir.cpp:21-26]() |
| `next`, `prev` | `next`, `prev`     | Linked list pointers for siblings in a container [source/slang/slang-ir.h:145-158]() |
| `firstUse`  | `firstUse`           | Head of the use-def chain of `IRUse` operands [source/slang/slang-ir.h:129-131]() |
| `sourceLoc` | `sourceLoc`          | Source code location for diagnostics [source/slang/slang-ir.cpp:19-24]() |

Operands of instructions are represented by an array of `IRUse` structures following the `IRInst` layout in memory [source/slang/slang-ir.cpp:241-251]().

Sources: [source/slang/slang-ir.h:113-183](), [source/slang/slang-ir.cpp:19-55]()

---

### IRModule - The Top-Level Container

The `IRModule` represents a complete unit of IR including all global declarations and functions. It manages a global ordered list of instructions, and acts as the root container for the IR tree structure [source/slang/slang-ir.h:37-43]().

Sources: [source/slang/slang-ir.h:37-43]()

---

## SSA Form and Use-Def Chains

Slang IR follows strict SSA form. Definitions are unique, and uses of values are tracked with fully linked use-def chains for efficient query and replacement via `IRUse` [source/slang/slang-ir.h:129-178]().

Each `IRInst` keeps a pointer to the list of its uses as `IRUse* firstUse`. Each use is represented by an `IRUse` struct that links back to the user instruction and the operand slot [source/slang/slang-ir.cpp:136-178]().

Title: "SSA Use-Def Chain Structure and Classes"
```mermaid
graph LR
    subgraph "Defining Instruction"
    Def["IRInst (source/slang/slang-ir.h)"]
    FirstUse["firstUse (IRUse*)"]
    end

    subgraph "Using Instructions"
    UserB["IRInst (User B)"]
    OpB["IRUse (source/slang/slang-ir.h)"]
    UserC["IRInst (User C)"]
    OpC["IRUse (source/slang/slang-ir.h)"]
    end

    Def --> FirstUse
    FirstUse --> OpB
    OpB --> UserB
    FirstUse --> OpC
    OpC --> UserC

    OpB -.->|"usedValue"| Def
    OpC -.->|"usedValue"| Def
```

### Use Management Functions

- `IRUse::init(user, usedValue)`: Initializes a use linking `user` to `usedValue` and inserts it at the head of the use-list for `usedValue` [source/slang/slang-ir.cpp:159-175]().
- `IRUse::set(newValue)`: Changes the operand's used value atomically, updating the use chain [source/slang/slang-ir.cpp:181-187]().
- `IRUse::clear()`: Removes this use from the use chain of its used value [source/slang/slang-ir.cpp:189-217]().

Sources: [source/slang/slang-ir.cpp:136-217]()

---

## Instruction Types and Opcodes

The IR supports a variety of instructions defined by opcode enums (`IROp`) and corresponding classes generated by a Lua-based intrinsic definition system (`slang-ir-insts.lua` and `slang-ir-insts.h.fiddle`). The opcodes cover arithmetic, control flow, memory access, and metadata annotations [source/slang/slang-ir-insts.h:18-20]().

Examples of opcode categories:

| Category         | Examples                         | Functionality                                |
|------------------|---------------------------------|----------------------------------------------|
| Arithmetic       | `kIROp_Add`, `kIROp_Mul`         | Mathematical and logical operations          |
| Control Flow     | `kIROp_Branch`, `kIROp_Return`  | Control flow constructs and terminators      |
| Logical          | `kIROp_And`, `kIROp_Or`          | Bitwise and logical operators                 |
| Resource Access  | `kIROp_FieldAddress`, `kIROp_GetElementPtr` | Buffer and structure indexing and addressing |
| Decorations      | `kIROp_NameHintDecoration`       | Metadata and annotation instructions          |

Metadata on opcodes is accessible via `getIROpInfo(IROp op)`, which provides information such as operand counts, whether an instruction is hoistable, side-effecting, or a terminator.

Sources: [source/slang/slang-ir.cpp:87-125](), [source/slang/slang-ir.h:67-111]()

---

## Decorations and Metadata

Instructions can have zero or more decorations attached, represented as linked `IRDecoration` instructions. Decorations carry metadata such as debug names, linkage, interpolation modes, and target-specific requirements [source/slang/slang-ir.cpp:252-260]().

### Common Decoration Types

- **IRNameHintDecoration**  
  Provides a string name to aid debug info or code generation symbol naming [source/slang/slang-ir-insts.h:216-222]().  
  Accessor: `getName()` [source/slang/slang-ir-insts.h:221]()

- **IRTargetIntrinsicDecoration**  
  Defines that the instruction maps to a target-specific intrinsic or built-in [source/slang/slang-ir-insts.h:122-127]().  
  Accessor: `getDefinition()` [source/slang/slang-ir-insts.h:126]()

- **IRLoopControlDecoration**  
  Provides loop unrolling or looping hints (`Unroll` or `Loop`) to codegen [source/slang/slang-ir-insts.h:53-65]().  
  Accessor: `getMode()` [source/slang/slang-ir-insts.h:64]()

Decorations are searched via `IRInst::findDecorationImpl(IROp op)` [source/slang/slang-ir.cpp:253-260]().

Sources: [source/slang/slang-ir-insts.h:35-143](), [source/slang/slang-ir.cpp:31-55]()

---

## Type System in IR

Types are first-class values represented by `IRType` instructions, derived from `IRInst`. The IR contains built-in scalar and vector types (e.g., `float`, `int`, `vector<float>`), matrix types, and specialized magic types representing buffer layouts and resource types.

### Builtin Types and Layouts

Types like `Std140DataLayout`, `Std430DataLayout`, or `ScalarDataLayout` correspond to memory layouts used in Vulkan/SPIR-V backends for structured buffers and uniforms. These are defined intrinsically in meta programs such as `source/slang/hlsl.meta.slang` [source/slang/hlsl.meta.slang:41-61]().

Specialized resource types include generic buffer types like `AppendStructuredBuffer<T,L>` with associated intrinsic operations such as `Append()` and `GetDimensions()` [source/slang/hlsl.meta.slang:121-145]().

Sources: [source/slang/core.meta.slang:1-175](), [source/slang/hlsl.meta.slang:1-160]()

---

## IR Cloning and Validation

### Cloning

Cloning IR instructions involves duplicating instructions and remapping all of their operands and uses. The function `cloneGlobalValueWithLinkage` handles cloning global-value instructions with linkage, preserving semantic links during module transformations [source/slang/slang-ir.cpp:129-132]().

### Validation

IR validation occurs by checking use chains, operand counts, and instruction lists integrity. The method `IRUse::debugValidate()` traverses the user links to ensure correctness in debug builds [source/slang/slang-ir.cpp:137-157]().

Sources: [source/slang/slang-ir.cpp:128-217]()

---

## Lua-Based Instruction Definition System ("Fiddle")

The IR uses a Lua-powered meta-programming system to define instruction types, properties, and opcode enums. This system integrates into code generation through `.fiddle` headers such as `source/slang/slang-ir-insts.h.fiddle` and Lua scripts in `source/slang/` [source/slang/slang-ir-insts.h:18-20]().

The Fiddle system automates:
- Defining `IROp` enums and their intrinsic properties.
- Generating C++ classes for IR instructions (`IRInst` and subclasses).
- Handling operand metadata and linking to semantic categories.

Sources: [source/slang/slang-ir-insts.h:18-20](), [source/slang/slang-ir-insts.lua]()

---

Sources:
- [source/slang/slang-ir.h:1-265]()
- [source/slang/slang-ir.cpp:19-260]()
- [source/slang/slang-ir-insts.h:27-276]()
- [source/slang/slang-lower-to-ir.cpp:1-203]()
- [source/slang/slang-emit.cpp:1-172]()
- [source/slang/slang-emit-spirv.cpp:24-152]()
- [source/slang/hlsl.meta.slang:1-160]()
- [source/slang/core.meta.slang:1-175]()
- [source/slang/slang-ir-insts.h.fiddle:18-20]()
- [source/slang/slang-ir-insts.lua]()
- [source/slang/slang-emit-c-like.cpp:37-122]()

---

# Page: IR Lowering & Value Translation

# IR Lowering & Value Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/slang/core.meta.slang](source/slang/core.meta.slang)
- [source/slang/glsl.meta.slang](source/slang/glsl.meta.slang)
- [source/slang/hlsl.meta.slang](source/slang/hlsl.meta.slang)
- [source/slang/slang-ast-base.h](source/slang/slang-ast-base.h)
- [source/slang/slang-ast-decl.h](source/slang/slang-ast-decl.h)
- [source/slang/slang-ast-dump.cpp](source/slang/slang-ast-dump.cpp)
- [source/slang/slang-ast-modifier.h](source/slang/slang-ast-modifier.h)
- [source/slang/slang-ast-support-types.h](source/slang/slang-ast-support-types.h)
- [source/slang/slang-capabilities.capdef](source/slang/slang-capabilities.capdef)
- [source/slang/slang-check-conformance.cpp](source/slang/slang-check-conformance.cpp)
- [source/slang/slang-check-constraint.cpp](source/slang/slang-check-constraint.cpp)
- [source/slang/slang-check-conversion.cpp](source/slang/slang-check-conversion.cpp)
- [source/slang/slang-check-decl.cpp](source/slang/slang-check-decl.cpp)
- [source/slang/slang-check-expr.cpp](source/slang/slang-check-expr.cpp)
- [source/slang/slang-check-impl.h](source/slang/slang-check-impl.h)
- [source/slang/slang-check-modifier.cpp](source/slang/slang-check-modifier.cpp)
- [source/slang/slang-check-overload.cpp](source/slang/slang-check-overload.cpp)
- [source/slang/slang-emit-c-like.cpp](source/slang/slang-emit-c-like.cpp)
- [source/slang/slang-emit-c-like.h](source/slang/slang-emit-c-like.h)
- [source/slang/slang-emit-glsl.cpp](source/slang/slang-emit-glsl.cpp)
- [source/slang/slang-emit-glsl.h](source/slang/slang-emit-glsl.h)
- [source/slang/slang-emit-hlsl.cpp](source/slang/slang-emit-hlsl.cpp)
- [source/slang/slang-emit-hlsl.h](source/slang/slang-emit-hlsl.h)
- [source/slang/slang-emit-spirv.cpp](source/slang/slang-emit-spirv.cpp)
- [source/slang/slang-emit.cpp](source/slang/slang-emit.cpp)
- [source/slang/slang-ir-entry-point-uniforms.cpp](source/slang/slang-ir-entry-point-uniforms.cpp)
- [source/slang/slang-ir-glsl-legalize.cpp](source/slang/slang-ir-glsl-legalize.cpp)
- [source/slang/slang-ir-insts-stable-names.lua](source/slang/slang-ir-insts-stable-names.lua)
- [source/slang/slang-ir-insts.h](source/slang/slang-ir-insts.h)
- [source/slang/slang-ir-insts.lua](source/slang/slang-ir-insts.lua)
- [source/slang/slang-ir-lower-buffer-element-type.cpp](source/slang/slang-ir-lower-buffer-element-type.cpp)
- [source/slang/slang-ir-spirv-legalize.cpp](source/slang/slang-ir-spirv-legalize.cpp)
- [source/slang/slang-ir-util.cpp](source/slang/slang-ir-util.cpp)
- [source/slang/slang-ir-util.h](source/slang/slang-ir-util.h)
- [source/slang/slang-ir.cpp](source/slang/slang-ir.cpp)
- [source/slang/slang-ir.h](source/slang/slang-ir.h)
- [source/slang/slang-lookup.cpp](source/slang/slang-lookup.cpp)
- [source/slang/slang-lookup.h](source/slang/slang-lookup.h)
- [source/slang/slang-lower-to-ir.cpp](source/slang/slang-lower-to-ir.cpp)
- [source/slang/slang-parser.cpp](source/slang/slang-parser.cpp)
- [source/slang/slang-syntax.cpp](source/slang/slang-syntax.cpp)
- [source/slang/slang-syntax.h](source/slang/slang-syntax.h)

</details>



This page describes the details of lowering Slang’s high-level Abstract Syntax Tree (AST) constructs into the intermediate SSA-form IR, focusing especially on the `LoweredValInfo` abstraction and the lowering context `IRGenContext`. The lowering process is implemented primarily in `source/slang/slang-lower-to-ir.cpp`.

For background on the IR itself and its instructions, see [Intermediate Representation (IR)](2.3). For downstream IR transformations, optimizations, and legalization passes see [IR Transformations & Optimization](2.5).

---

## Purpose and Scope

IR lowering is a crucial compilation stage that converts semantic-checked AST constructs (declarations, expressions, statements) into a reduced and more explicit IR form that supports subsequent optimization and code generation.

There are several key challenges and motivations in this lowering:

- **Handling complex l-values and r-values:** Slang and HLSL allow complex l-values such as swizzles (e.g., `someVector.zxy`), property accesses, and subscripts that cannot be expressed by a simple pointer or single IR value [source/slang/slang-lower-to-ir.cpp:71-76]().

- **Supporting types that cannot be natively represented in IR:** For example, structures mixing ordinary fields and resource-type fields may require split representations [source/slang/slang-lower-to-ir.cpp:66-69]().

- **Mapping high-level declarative constructs into one or more IR values:** This includes `this` values, bound members, bound storage for properties/subscripts, and existential types [source/slang/slang-lower-to-ir.cpp:57-61]().

Because of these complexities, lowering expressions returns a richer structure, `LoweredValInfo`, instead of a simple `IRInst*` representing a value.

Sources: [source/slang/slang-lower-to-ir.cpp:54-83]()

---

## Lowering Architecture Overview

The translation from AST to IR is orchestrated by several key entities:

| Conceptual Component         | Code Symbol        | Description                            | Code Location                     |
|-----------------------------|--------------------|------------------------------------|----------------------------------|
| Lowering Controller         | `IRGenContext`     | Maintains insertion point and lowering state | [source/slang/slang-lower-to-ir.cpp:576-661]() |
| Value Representation        | `LoweredValInfo`   | Tagged union abstraction of lowered values | [source/slang/slang-lower-to-ir.cpp:120-259]()  |
| Extended Value Data         | `ExtendedValueInfo` hierarchy | Heap-allocated payloads for complex values | [source/slang/slang-lower-to-ir.cpp:91-115]()  |
| Environment/Mapping         | `IRGenEnv`         | Maps declarations to lowered IR values | [source/slang/slang-lower-to-ir.cpp:458-465]()  |
| Instruction Builder         | `IRBuilder`        | Emits actual IR instructions at insertion point | [source/slang/slang-ir.h:41]()  |
| Semantic Info Provider      | `SemanticsVisitor` | Provides semantic checking and resolution services | [source/slang/slang-check-impl.h:10]() |

### Data Flow During Lowering

Diagram: IR Lowering Data Flow
```mermaid
graph TB
    AST["AST Nodes (Expr, Stmt, Decl)"]
    LowerFuncs["Lowering Functions (lowerRValueExpr, lowerLValueExpr, lowerStmt)"]
    IRGenCtx["IRGenContext (CurrentBlock, IRBuilder, Env, ThisVal)"]
    ValInfo["LoweredValInfo (Tagged union)"]
    ExtInfo["ExtendedValueInfo"]
    IRInst["IR Instructions (SSA form)"]
    IRBuilder["IRBuilder"]
    Env["IRGenEnv"]

    AST --> LowerFuncs
    LowerFuncs --> IRGenCtx
    IRGenCtx --> ValInfo
    ValInfo -->|Simple pointer| IRInst
    ValInfo -->|Uses| ExtInfo
    ExtInfo --> ValInfo
    IRGenCtx --> IRBuilder
    IRBuilder --> IRInst
    IRGenCtx --> Env
```

Sources: [source/slang/slang-lower-to-ir.cpp:1-100](), [source/slang/slang-lower-to-ir.cpp:576-661]()

---

## LoweredValInfo: Intermediate Value Representation

Instead of returning a simple IR instruction pointer (`IRInst*`) to represent expressions, lowering returns the `LoweredValInfo` struct that tracks rich kinds of values in the lowering phase.

### Structure and Flavors

`LoweredValInfo` is a compact tagged union with a pointer and a flavor enum to distinguish several cases:

| Flavor                 | Description                                           | Details / Example                                | Code Reference                      |
|------------------------|-------------------------------------------------------|-------------------------------------------------|-----------------------------------|
| **None**               | No value (null/none)                                  | Default uninitialized                            | `Flavor::None` [source/slang/slang-lower-to-ir.cpp:127]()      |
| **Simple**             | Normal IR value (r-value)                             | Most expressions producing direct IR values     | `Flavor::Simple` [source/slang/slang-lower-to-ir.cpp:130]()    |
| **Ptr**                | Pointer to a memory location (l-value)               | Variables / fields where address representation is possible | `Flavor::Ptr` [source/slang/slang-lower-to-ir.cpp:133]()       |
| **BoundMember**        | A member declaration bound to a `this` object        | For accessing members via `this`                 | `Flavor::BoundMember` [source/slang/slang-lower-to-ir.cpp:137]() |
| **Subscript**          | Reference to an AST-level subscript declaration      | e.g. array indexing operator                      | `Flavor::Subscript` [source/slang/slang-lower-to-ir.cpp:140]()  |
| **BoundStorage**       | A subscript or property bound with object and args  | Property access that requires method calls       | `Flavor::BoundStorage` [source/slang/slang-lower-to-ir.cpp:143]() |
| **SwizzledLValue**     | Vector swizzling applied to an l-value               | e.g. `vec.xyzw` rearrangement                    | `Flavor::SwizzledLValue` [source/slang/slang-lower-to-ir.cpp:148]() |
| **SwizzledMatrixLValue** | Matrix swizzling                                   | Matrix element rearrangements                      | `Flavor::SwizzledMatrixLValue` [source/slang/slang-lower-to-ir.cpp:151]() |
| **ExtractedExistential** | Value extracted from an existential type           | Opening of interface existential                   | `Flavor::ExtractedExistential` [source/slang/slang-lower-to-ir.cpp:154]() |
| **ImplicitCastedLValue** | L-value with implicit cast applied                  | e.g. cast of l-value for compatibility             | `Flavor::ImplicitCastedLValue` [source/slang/slang-lower-to-ir.cpp:157]() |

Diagram: LoweredValInfo Flavors
```mermaid
graph TB
    LVI["LoweredValInfo (union + Flavor tag)"]

    LVI --> None["None: no value"]
    LVI --> Simple["Simple: IRInst* value (r-value)"]
    LVI --> Ptr["Ptr: IRInst* pointer (l-value)"]
    LVI --> BoundMember["BoundMember: member + base"]
    LVI --> Subscript["Subscript: AST subscript"]
    LVI --> BoundStorage["BoundStorage: bound subscript/property"]
    LVI --> SwizzledLValue["SwizzledLValue: vector swizzle"]
    LVI --> SwizzledMatrix["SwizzledMatrixLValue: matrix swizzle"]
    LVI --> ExtractExistential["ExtractedExistential: opened existential"]
    LVI --> ImplicitCasted["ImplicitCastedLValue: casted l-value"]
```

Sources: [source/slang/slang-lower-to-ir.cpp:120-158]()

---

## Extended Value Info: Complex Value Payloads

Some `LoweredValInfo` flavors require additional data that cannot fit in a single pointer. These involve heap-allocated subclasses of `ExtendedValueInfo` derived from `RefObject`:

| Class                       | Description                                    | Content Highlights                               | Code Reference                 |
|-----------------------------|------------------------------------------------|--------------------------------------------------|-----------------------------|
| `SubscriptInfo`              | Represents reference to an AST-level subscript declaration | Stores `DeclRef<SubscriptDecl>`                  | [source/slang/slang-lower-to-ir.cpp:98-101]()            |
| `BoundStorageInfo`           | Bound subscript/property with base and args   | `LoweredValInfo` for base object + arg list    | [source/slang/slang-lower-to-ir.cpp:108]()               |
| `BoundMemberInfo`            | Bound member with a base object                 | `LoweredValInfo` for base + member `DeclRef`   | [source/slang/slang-lower-to-ir.cpp:109]()               |
| `SwizzledLValueInfo`         | Vector swizzle L-value info                     | Base `LoweredValInfo` + swizzle element indices | [source/slang/slang-lower-to-ir.cpp:110]()               |
| `SwizzledMatrixLValueInfo`   | Matrix swizzle l-value info                      | Base + element coordinates                        | [source/slang/slang-lower-to-ir.cpp:111]()               |
| `ExtractedExistentialValInfo`| Extract-opened existential type values          | Existential value + extracted value              | [source/slang/slang-lower-to-ir.cpp:113]()               |
| `ImplicitCastLValueInfo`     | L-value carrying an implicit cast               | Base `LoweredValInfo`                             | [source/slang/slang-lower-to-ir.cpp:114]()               |

Diagram: ExtendedValueInfo Hierarchy
```mermaid
graph TB
    ExtInfo["ExtendedValueInfo (RefObject base)"]
    ExtInfo --> SubscriptInfo["SubscriptInfo (DeclRef SubscriptDecl)"]
    ExtInfo --> BoundStorageInfo["BoundStorageInfo (base: LoweredValInfo + args)"]
    ExtInfo --> BoundMemberInfo["BoundMemberInfo (base: LoweredValInfo + member DeclRef)"]
    ExtInfo --> SwizzledLValueInfo["SwizzledLValueInfo (base: LoweredValInfo + elementIndices)"]
    ExtInfo --> SwizzledMatrixLValueInfo["SwizzledMatrixLValueInfo (base: LoweredValInfo + elementCoords)"]
    ExtInfo --> ExtractedExistentialValInfo["ExtractedExistentialValInfo (extractedVal + existentialVal)"]
    ExtInfo --> ImplicitCastLValueInfo["ImplicitCastLValueInfo (base LoweredValInfo)"]
```

Sources: [source/slang/slang-lower-to-ir.cpp:91-115](), [source/slang/slang-lower-to-ir.cpp:260-391]()

---

## IRGenContext: The Lowering Context

`IRGenContext` is the core class maintaining the state during lowering. It keeps track of:

- Current IR insertion point (basic block)
- The `IRBuilder` used for emitting IR instructions
- Mapping environment `IRGenEnv` (AST decl → lowered IR)
- The current `this` value for member access
- Types for `this` and return destination (used in non-copyable returns)
- The function being lowered and its semantic function declaration
- Shadow instruction for the current lifting scope
- Control flow blocks such as the scope end block for defer statements

### Key Fields Summary

| Field               | Type          | Description                             | Code Location                      |
|---------------------|---------------|-------------------------------------|-----------------------------------|
| `irBuilder`         | `IRBuilder*`  | Instruction insertion & creation     | [source/slang/slang-lower-to-ir.cpp:588]()                     |
| `env`               | `IRGenEnv*`   | AST declaration to IR value mapping  | [source/slang/slang-lower-to-ir.cpp:584]()                     |
| `thisVal`            | `LoweredValInfo` | Current `this` value                   | [source/slang/slang-lower-to-ir.cpp:592]()                     |
| `thisType`           | `AstOrIRType` | Type of `this` (AST or IR)             | [source/slang/slang-lower-to-ir.cpp:596]()                     |
| `returnDestination`  | `LoweredValInfo` | Target for non-copyable returns        | [source/slang/slang-lower-to-ir.cpp:603]()                     |
| `funcDecl`           | `FunctionDeclBase*` | AST declaration of current function       | [source/slang/slang-lower-to-ir.cpp:610]()                     |
| `scopeEndBlock`      | `IRBlock*`    | Target basic block for `defer` statements | [source/slang/slang-lower-to-ir.cpp:633]()                     |

The `IRGenContext` is used throughout lowering routines (`lowerExpr`, `lowerStmt`, etc.) to emit instructions in proper insertion points and to access lowering environment state.

Sources: [source/slang/slang-lower-to-ir.cpp:576-661]()

---

## Semantic Checking Utilities Supporting Lowering

Lowering relies on semantic information and helpers that prepare the AST for IR lowering. For instance, method templates such as `moveTemp` and `maybeMoveTemp` manage expression temporaries efficiently to preserve identity and avoid unnecessary allocations, especially for existential types.

- `moveTemp`: Moves an expression into a temporary variable and invokes a callback on it [source/slang/slang-check-expr.cpp:67-109]().

- `maybeMoveTemp`: Reuses immutable variable references directly or moves the expression into a temporary if necessary; also annotates variables marked as opened existentials to ensure consistent type opening [source/slang/slang-check-expr.cpp:132-158]().

- `openExistential`: Transforms a value of an existential interface type into the underlying concrete value with witness. Returns an expression typed as the concrete type but marked with the interface [source/slang/slang-check-expr.cpp:178-185]().

| Function          | Purpose                                         | Code Reference                    |
|-------------------|-------------------------------------------------|---------------------------------|
| `moveTemp`        | Create a temp var for an expression             | [source/slang/slang-check-expr.cpp:67-109]() |
| `maybeMoveTemp`   | Conditionally reuse var or create temp          | [source/slang/slang-check-expr.cpp:132-158]()|
| `openExistential` | Open existential interface type values          | [source/slang/slang-check-expr.cpp:178-185]()|

Sources: [source/slang/slang-check-expr.cpp:67-185]()

---

## Integration with Metadata and Intrinsics

Slang’s metadata files (`hlsl.meta.slang`, `core.meta.slang`, etc.) define intrinsic operations and type mappings used during lowering and later code emission.

For example, in `hlsl.meta.slang`, types such as `AppendStructuredBuffer` and its associated `Append` method map to IR intrinsic opcodes:

| Slang Type / Method                | Corresponding IR Opcode                        | Metadata Location               |
|----------------------------------|-----------------------------------------------|--------------------------------|
| `AppendStructuredBuffer`          | `kIROp_HLSLAppendStructuredBufferType`        | [source/slang/hlsl.meta.slang:121-126]() |
| `AppendStructuredBuffer.Append()` | `kIROp_StructuredBufferAppend`                 | [source/slang/hlsl.meta.slang:127-130]() |
| `IArithmetic.add()`                | Corresponding arithmetic requirement methods  | [source/slang/core.meta.slang:140-175]() |
| `IBufferDataLayout`               | `kIROp_IBufferDataLayoutType`                   | [source/slang/hlsl.meta.slang:23-26]() |

This mapping enables the lowering phase to emit IR instructions representing HLSL-like intrinsic calls and type layouts.

Sources: [source/slang/hlsl.meta.slang:23-128](), [source/slang/core.meta.slang:140-175]()

---

## Appendix: Key Classes and Structures

Diagram: Lowering Subsystems and Code Entities
```mermaid
graph TD
    AST["AST Node Types (Expr, Stmt, Decl)"] -->|Lowering Calls| LoweringFns["lowerRValueExpr, lowerStmt, lowerDecl"]
    LoweringFns --> IRGenCtx["IRGenContext (builder, current block, this/env, return dest)"]
    IRGenCtx --> Env["IRGenEnv (Decl to Value Map)"]
    IRGenCtx --> IRBuilder["IRBuilder (Emit IRInsts)"]
    IRBuilder --> IRInst["IRInst (SSA Instructions)"]
    IRGenCtx --> LoweredVal["LoweredValInfo (Tagged union)"]
    LoweredVal --> ExtVal["ExtendedValueInfo hierarchy (BoundStorage, BoundMember, SwizzledLValue, etc.)"]

    subgraph SemanticChecking
        Semantics["SemanticsVisitor and utils"] -.-> IRGenCtx
        Semantics -.-> LoweredVal
    end

    subgraph Meta
        MetaFiles["Meta Files (hlsl.meta.slang, core.meta.slang)"] -.-> IRGenCtx
        MetaFiles -.-> IRBuilder
    end
```

Sources: [source/slang/slang-lower-to-ir.cpp:1-661](), [source/slang/slang-check-expr.cpp:67-185](), [source/slang/hlsl.meta.slang:121-130]()

---

## References

- `source/slang/slang-lower-to-ir.cpp` main lowering implementation and data structure definitions
- `source/slang/slang-check-expr.cpp` semantic helpers for temporaries and existential openings
- `source/slang/hlsl.meta.slang` and `source/slang/core.meta.slang` for metadata-guided IR intrinsic mappings
- `source/slang/slang-ir.h` and `source/slang/slang-ir-insts.h` for IR builder and instruction interfaces

Sources: [source/slang/slang-lower-to-ir.cpp:1-203](), [source/slang/slang-lower-to-ir.cpp:576-661](), [source/slang/slang-check-expr.cpp:67-185](), [source/slang/hlsl.meta.slang:23-130](), [source/slang/core.meta.slang:140-175](), [source/slang/slang-ir.h:40-41]()

---

# Page: IR Transformations & Optimization

# IR Transformations & Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/core/slang-array-view.h](source/core/slang-array-view.h)
- [source/slang/slang-ir-any-value-marshalling.cpp](source/slang/slang-ir-any-value-marshalling.cpp)
- [source/slang/slang-ir-any-value-marshalling.h](source/slang/slang-ir-any-value-marshalling.h)
- [source/slang/slang-ir-byte-address-legalize.cpp](source/slang/slang-ir-byte-address-legalize.cpp)
- [source/slang/slang-ir-byte-address-legalize.h](source/slang/slang-ir-byte-address-legalize.h)
- [source/slang/slang-ir-cleanup-void.cpp](source/slang/slang-ir-cleanup-void.cpp)
- [source/slang/slang-ir-dce.cpp](source/slang/slang-ir-dce.cpp)
- [source/slang/slang-ir-dce.h](source/slang/slang-ir-dce.h)
- [source/slang/slang-ir-defer-buffer-load.cpp](source/slang/slang-ir-defer-buffer-load.cpp)
- [source/slang/slang-ir-eliminate-phis.cpp](source/slang/slang-ir-eliminate-phis.cpp)
- [source/slang/slang-ir-eliminate-phis.h](source/slang/slang-ir-eliminate-phis.h)
- [source/slang/slang-ir-extract-value-from-type.cpp](source/slang/slang-ir-extract-value-from-type.cpp)
- [source/slang/slang-ir-float-non-uniform-resource-index.cpp](source/slang/slang-ir-float-non-uniform-resource-index.cpp)
- [source/slang/slang-ir-inline.cpp](source/slang/slang-ir-inline.cpp)
- [source/slang/slang-ir-inline.h](source/slang/slang-ir-inline.h)
- [source/slang/slang-ir-layout.cpp](source/slang/slang-ir-layout.cpp)
- [source/slang/slang-ir-layout.h](source/slang/slang-ir-layout.h)
- [source/slang/slang-ir-legalize-binary-operator.cpp](source/slang/slang-ir-legalize-binary-operator.cpp)
- [source/slang/slang-ir-legalize-matrix-types.cpp](source/slang/slang-ir-legalize-matrix-types.cpp)
- [source/slang/slang-ir-legalize-matrix-types.h](source/slang/slang-ir-legalize-matrix-types.h)
- [source/slang/slang-ir-legalize-types.cpp](source/slang/slang-ir-legalize-types.cpp)
- [source/slang/slang-ir-link.cpp](source/slang/slang-ir-link.cpp)
- [source/slang/slang-ir-liveness.cpp](source/slang/slang-ir-liveness.cpp)
- [source/slang/slang-ir-liveness.h](source/slang/slang-ir-liveness.h)
- [source/slang/slang-ir-lower-bit-cast.cpp](source/slang/slang-ir-lower-bit-cast.cpp)
- [source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp](source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp)
- [source/slang/slang-ir-lower-dynamic-dispatch-insts.h](source/slang/slang-ir-lower-dynamic-dispatch-insts.h)
- [source/slang/slang-ir-lower-reinterpret.cpp](source/slang/slang-ir-lower-reinterpret.cpp)
- [source/slang/slang-ir-lower-reinterpret.h](source/slang/slang-ir-lower-reinterpret.h)
- [source/slang/slang-ir-optix-entry-point-uniforms.cpp](source/slang/slang-ir-optix-entry-point-uniforms.cpp)
- [source/slang/slang-ir-peephole.cpp](source/slang/slang-ir-peephole.cpp)
- [source/slang/slang-ir-redundancy-removal.cpp](source/slang/slang-ir-redundancy-removal.cpp)
- [source/slang/slang-ir-redundancy-removal.h](source/slang/slang-ir-redundancy-removal.h)
- [source/slang/slang-ir-sccp.cpp](source/slang/slang-ir-sccp.cpp)
- [source/slang/slang-ir-sccp.h](source/slang/slang-ir-sccp.h)
- [source/slang/slang-ir-specialize-function-call.cpp](source/slang/slang-ir-specialize-function-call.cpp)
- [source/slang/slang-ir-specialize-resources.cpp](source/slang/slang-ir-specialize-resources.cpp)
- [source/slang/slang-ir-specialize-resources.h](source/slang/slang-ir-specialize-resources.h)
- [source/slang/slang-ir-specialize.cpp](source/slang/slang-ir-specialize.cpp)
- [source/slang/slang-ir-ssa-simplification.cpp](source/slang/slang-ir-ssa-simplification.cpp)
- [source/slang/slang-ir-ssa-simplification.h](source/slang/slang-ir-ssa-simplification.h)
- [source/slang/slang-ir-translate.cpp](source/slang/slang-ir-translate.cpp)
- [source/slang/slang-ir-translate.h](source/slang/slang-ir-translate.h)
- [source/slang/slang-ir-typeflow-set.cpp](source/slang/slang-ir-typeflow-set.cpp)
- [source/slang/slang-ir-typeflow-specialize.cpp](source/slang/slang-ir-typeflow-specialize.cpp)
- [source/slang/slang-ir-use-uninitialized-values.cpp](source/slang/slang-ir-use-uninitialized-values.cpp)
- [source/slang/slang-legalize-types.cpp](source/slang/slang-legalize-types.cpp)
- [source/slang/slang-legalize-types.h](source/slang/slang-legalize-types.h)
- [tests/autodiff/force-unroll-late-specialization.slang](tests/autodiff/force-unroll-late-specialization.slang)
- [tests/autodiff/interface-param-loop-backward.slang](tests/autodiff/interface-param-loop-backward.slang)
- [tests/bugs/byte-address-buffer-interface-load-store.slang](tests/bugs/byte-address-buffer-interface-load-store.slang)
- [tests/bugs/gh-13012-defer-buffer-load-cache-smoke.slang](tests/bugs/gh-13012-defer-buffer-load-cache-smoke.slang)
- [tests/bugs/gh-7499.slang](tests/bugs/gh-7499.slang)
- [tests/bugs/gh-7499.slang.expected](tests/bugs/gh-7499.slang.expected)
- [tests/bugs/gh-9849.slang](tests/bugs/gh-9849.slang)
- [tests/compute/nonuniformres-array-of-textures.slang](tests/compute/nonuniformres-array-of-textures.slang)
- [tests/compute/nonuniformres-atomic.slang](tests/compute/nonuniformres-atomic.slang)
- [tests/compute/nonuniformres-nested-rwstructuredbuf.slang](tests/compute/nonuniformres-nested-rwstructuredbuf.slang)
- [tests/diagnostics/nested-func.slang](tests/diagnostics/nested-func.slang)
- [tests/diagnostics/no-type-conformance-helper-dispatch.slang](tests/diagnostics/no-type-conformance-helper-dispatch.slang)
- [tests/diagnostics/no-type-conformance-nested-interface.slang](tests/diagnostics/no-type-conformance-nested-interface.slang)
- [tests/diagnostics/rich-diag-no-source.slang](tests/diagnostics/rich-diag-no-source.slang)
- [tests/diagnostics/uninitialized-fields-delegated.slang](tests/diagnostics/uninitialized-fields-delegated.slang)
- [tests/diagnostics/uninitialized-fields.slang](tests/diagnostics/uninitialized-fields.slang)
- [tests/diagnostics/uninitialized-generic.slang](tests/diagnostics/uninitialized-generic.slang)
- [tests/diagnostics/uninitialized-globals.slang](tests/diagnostics/uninitialized-globals.slang)
- [tests/diagnostics/uninitialized-local-variables.slang](tests/diagnostics/uninitialized-local-variables.slang)
- [tests/diagnostics/uninitialized-loop-carried.slang](tests/diagnostics/uninitialized-loop-carried.slang)
- [tests/diagnostics/uninitialized-out-parameters.slang](tests/diagnostics/uninitialized-out-parameters.slang)
- [tests/diagnostics/uninitialized-struct-from-constructor.slang](tests/diagnostics/uninitialized-struct-from-constructor.slang)
- [tests/diagnostics/uninitialized-use-functions.slang](tests/diagnostics/uninitialized-use-functions.slang)
- [tests/language-feature/descriptor-handle/desc-handle-3.slang](tests/language-feature/descriptor-handle/desc-handle-3.slang)
- [tests/language-feature/dynamic-dispatch/array-from-element-interface.slang](tests/language-feature/dynamic-dispatch/array-from-element-interface.slang)
- [tests/language-feature/dynamic-dispatch/array-of-interfaces-4.slang](tests/language-feature/dynamic-dispatch/array-of-interfaces-4.slang)
- [tests/language-feature/dynamic-dispatch/array-of-interfaces-interproc.slang](tests/language-feature/dynamic-dispatch/array-of-interfaces-interproc.slang)
- [tests/language-feature/dynamic-dispatch/assoc-types.slang](tests/language-feature/dynamic-dispatch/assoc-types.slang)
- [tests/language-feature/dynamic-dispatch/buffer-address-ref.slang](tests/language-feature/dynamic-dispatch/buffer-address-ref.slang)
- [tests/language-feature/dynamic-dispatch/dependent-assoc-types-1.slang](tests/language-feature/dynamic-dispatch/dependent-assoc-types-1.slang)
- [tests/language-feature/dynamic-dispatch/dependent-assoc-types-2.slang](tests/language-feature/dynamic-dispatch/dependent-assoc-types-2.slang)
- [tests/language-feature/dynamic-dispatch/derived-interface.slang](tests/language-feature/dynamic-dispatch/derived-interface.slang)
- [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-in-struct.slang](tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-in-struct.slang)
- [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-param.slang](tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-param.slang)
- [tests/language-feature/dynamic-dispatch/diagnose-entry-point-multi-interface-param.slang](tests/language-feature/dynamic-dispatch/diagnose-entry-point-multi-interface-param.slang)
- [tests/language-feature/dynamic-dispatch/diagnose-interface-upcast.slang](tests/language-feature/dynamic-dispatch/diagnose-interface-upcast.slang)
- [tests/language-feature/dynamic-dispatch/entry-point-interface-param.slang](tests/language-feature/dynamic-dispatch/entry-point-interface-param.slang)
- [tests/language-feature/dynamic-dispatch/interface-ptr-deref-via-buffer-address.slang](tests/language-feature/dynamic-dispatch/interface-ptr-deref-via-buffer-address.slang)
- [tests/language-feature/dynamic-dispatch/interface-to-interface-upcast.slang](tests/language-feature/dynamic-dispatch/interface-to-interface-upcast.slang)
- [tests/language-feature/dynamic-dispatch/many-impls.slang](tests/language-feature/dynamic-dispatch/many-impls.slang)
- [tests/language-feature/dynamic-dispatch/nested-existential-in-buffer.slang](tests/language-feature/dynamic-dispatch/nested-existential-in-buffer.slang)
- [tests/language-feature/error-handling/throws-with-params.slang](tests/language-feature/error-handling/throws-with-params.slang)
- [tests/language-feature/matrix/int-matrix-buffer-layout.slang](tests/language-feature/matrix/int-matrix-buffer-layout.slang)
- [tests/language-feature/matrix/int-matrix-buffer-whole-struct-glsl.slang](tests/language-feature/matrix/int-matrix-buffer-whole-struct-glsl.slang)
- [tests/metal/empty-struct-remove.slang](tests/metal/empty-struct-remove.slang)
- [tests/metal/packed-vector-element-extract.slang](tests/metal/packed-vector-element-extract.slang)
- [tests/optimization/buffer-load-defer-aliasing-2.slang](tests/optimization/buffer-load-defer-aliasing-2.slang)
- [tests/reflection/int-matrix-buffer-layout.slang](tests/reflection/int-matrix-buffer-layout.slang)
- [tests/spirv/debug-extension-method-name.slang](tests/spirv/debug-extension-method-name.slang)
- [tests/spirv/debug-var-void-argument.slang](tests/spirv/debug-var-void-argument.slang)
- [tests/spirv/debug-var-void-variable.slang](tests/spirv/debug-var-void-variable.slang)
- [tests/spirv/nonuniform-arithmetic-index.slang](tests/spirv/nonuniform-arithmetic-index.slang)
- [tests/spirv/resource-selection-array.slang](tests/spirv/resource-selection-array.slang)
- [tests/spirv/resource-selection-buffer-array.slang](tests/spirv/resource-selection-buffer-array.slang)
- [tests/spirv/resource-selection-buffer.slang](tests/spirv/resource-selection-buffer.slang)
- [tests/spirv/resource-selection-heap.slang](tests/spirv/resource-selection-heap.slang)
- [tests/spirv/resource-selection-independent-loops.slang](tests/spirv/resource-selection-independent-loops.slang)
- [tests/spirv/resource-selection-loop.slang](tests/spirv/resource-selection-loop.slang)
- [tests/spirv/resource-selection-mixed-indices.slang](tests/spirv/resource-selection-mixed-indices.slang)
- [tests/spirv/resource-selection-nested.slang](tests/spirv/resource-selection-nested.slang)
- [tests/wgsl/bit-cast-half-vector.slang](tests/wgsl/bit-cast-half-vector.slang)
- [tests/wgsl/byte-address-buffer-load-half-exec.slang](tests/wgsl/byte-address-buffer-load-half-exec.slang)
- [tests/wgsl/byte-address-buffer-load-half.slang](tests/wgsl/byte-address-buffer-load-half.slang)
- [tests/wgsl/byte-address-buffer-sub-word-store.slang](tests/wgsl/byte-address-buffer-sub-word-store.slang)
- [tests/wgsl/switch-case.slang](tests/wgsl/switch-case.slang)
- [tools/slang-unit-test/unit-test-spirv-interface-default-init-validation.cpp](tools/slang-unit-test/unit-test-spirv-interface-default-init-validation.cpp)

</details>



This document describes the IR transformation and optimization infrastructure in the Slang compiler. These passes operate on the SSA-form IR after it has been generated from the AST but before final code generation.

For information about the IR structure itself, see [Intermediate Representation (IR)](2.3). For the lowering process from AST to IR, see [IR Lowering & Value Translation](2.4). For the final code generation step, see [Code Generation Backends](2.6).

## Purpose and Architecture

IR transformations serve multiple purposes in the compilation pipeline:

1. **General optimization** - improving code quality through standard compiler optimizations like Sparse Conditional Constant Propagation (SCCP) and Dead Code Elimination (DCE).
2. **Legalization** - converting high-level IR constructs (such as interface types, complex composite types, and byte-address buffers) into lowered representations better suited to various targets.
3. **Specialization** - resolving generics, interface dispatch, resource parameters, and typeflow paths into monomorphic concrete code.
4. **Target preparation** - adapting IR to meet explicit platform constraints (SPIR-V, HLSL, WGSL, Metal, etc.).

### Position in Compilation Pipeline

```mermaid
graph LR
    AST["Typed AST"] --> IRGen["IR Lowering<br/>(slang-lower-to-ir.cpp)"]
    IRGen --> IRModule["IR Module<br/>(SSA Form)"]
    IRModule --> Transforms["IR Transformations<br/>& Optimization"]
    Transforms --> Legalize["Legalization Passes<br/>(slang-ir-legalize-types.cpp)"]
    Legalize --> Specialize["Specialization<br/>(slang-ir-specialize.cpp)"]
    Specialize --> Backend["Backend Selection"]
    Backend --> CodeGen["Code Emission"]
```

Sources: [source/slang/slang-ir-specialize.cpp:22-41](), [source/slang/slang-ir-legalize-types.cpp:3-11]()

---

## Core Optimization Passes

### Sparse Conditional Constant Propagation (SCCP)

SCCP combines constant propagation with conditional branch pruning by symbolically executing a function and tracking constant values and unreachable instructions.

- Each instruction's value is abstracted on a lattice with three states: `None`, `Constant`, and `Any`.
- The lattice value is stored in a structure `LatticeVal` which tracks flavor and associated IR constant instructions.
- Only a subset of instructions considered *evaluable* are subjected to constant folding (arithmetic, logical, casts, selects) identified by `isEvaluableOpCode`.
- The SCCP context iteratively propagates values through the control flow graph, marking instructions live or dead, and simplifying where possible.

Sources: [source/slang/slang-ir-sccp.cpp:13-197]()

### Peephole Optimizations

Peephole passes focus on local, pattern-based IR simplifications such as folding trivial arithmetic and removing redundant element extract/store operations.

- Folds arithmetic identities and constants: e.g., `x + 0` → `x`, `const + const` → folded constant.
- Optimizes access chains via `tryFoldElementExtractFromUpdateInst`: folding `element_extract` after `update_element` to directly extract the replaced value [source/slang/slang-ir-peephole.cpp:35-128]().
- Flattens nested packs and simplifies arithmetic using `tryOptimizeArithmeticInst` [source/slang/slang-ir-peephole.cpp:167-191]().

Sources: [source/slang/slang-ir-peephole.cpp:12-205]()

### Redundancy Removal & Loop-Invariant Code Motion (LICM)

This pass removes duplicate instructions and hoists instructions outside loops when possible using a dominator tree (`IRDominatorTree`) computed over each function [source/slang/slang-ir-redundancy-removal.cpp:10-109](). It deduplicates identical instructions within dominance frontiers and attempts to hoist instructions to the outermost loop where their operands dominate.

Sources: [source/slang/slang-ir-redundancy-removal.cpp:10-109](), [source/slang/slang-ir-redundancy-removal.cpp:111-195]()

### Dead Code Elimination (DCE)

DCE removes instructions that do not affect observable program behavior using a mark-and-sweep style algorithm (`markInstAsLive`) [source/slang/slang-ir-dce.cpp:10-181](). It uses an `undef` poison value to replace dead uses safely and supports weak reference operands.

Sources: [source/slang/slang-ir-dce.cpp:10-181](), [source/slang/slang-ir-dce.h]()

### SSA Simplification & Loop Unrolling

- **SSA Simplification**: Simplifies phi nodes, removes redundant moves, and cleans up trivial SSA structures (`source/slang/slang-ir-ssa-simplification.cpp`).
- **Loop Unrolling**: Identifies bounded loops and unrolls them based on trip count analysis to expose constant propagation and vectorization opportunities (`source/slang/slang-ir-loop-unroll.h`).

Sources: [source/slang/slang-ir-ssa-simplification.cpp](), [source/slang/slang-loop-unroll.h]()

---

## Function Inlining

Inlining replaces call instructions with the body of the called function, increasing opportunities for downstream optimization.

- `InliningPassBase` provides the core framework for managing the module and modified functions set [source/slang/slang-ir-inline.cpp:29-41]().
- `CallSiteInfo` gathers call site data, including the call instruction, callee function, and generic specialization metadata [source/slang/slang-ir-inline.cpp:111-132]().
- `considerAllCallSites` recursively scans functions and call instructions to evaluate inlining eligibility via `canInline()` and `shouldInline()` [source/slang/slang-ir-inline.cpp:43-171]().

Sources: [source/slang/slang-ir-inline.cpp:29-171](), [source/slang/slang-ir-inline.h]()

---

## Specialization & Typeflow Analysis

### Generic & Interface Specialization

Specialization (monomorphization) generates concrete, monomorphic versions of generic functions and types based on actual call-site types and values.

- `SpecializationContext` manages worklists, active generic specializations, and target program options [source/slang/slang-ir-specialize.cpp:52-74]().
- Instantiates specialized copies of generics and resolves witness-table lookups directly to concrete values [source/slang/slang-ir-specialize.cpp:22-41]().

Sources: [source/slang/slang-ir-specialize.cpp:22-77](), [source/slang/slang-ir-specialize.cpp:162-203]()

### Resource & Typeflow Specialization

- **Resource Specialization**: Converts resource-typed function parameters (`ConstantBuffer<T>`, structured buffers, and textures) into target-legal forms [source/slang/slang-ir-specialize-resources.cpp:14-88](). Controlled by `ResourceParameterSpecializationCondition` [source/slang/slang-ir-specialize-resources.cpp:106-160]().
- **Typeflow Specialization**: Propagates concrete types and interface specializations through control flow using `InstWithContext` tuples to track propagation under specific contexts (such as `IRFunc`, `IRSpecialize`, or `IRModuleInst`) [source/slang/slang-ir-typeflow-specialize.cpp:61-145]().

Sources: [source/slang/slang-ir-specialize-resources.cpp:14-168](), [source/slang/slang-ir-typeflow-specialize.cpp:20-145]()

### Bridge Diagram: Specialization Code Entities

```mermaid
graph TD
    SC["SpecializationContext<br/>(slang-ir-specialize.cpp)"] --> WorkList["workList & activeGenericSpecializations"]
    SC --> SpecGen["specializeGenericImpl()"]
    
    RSC["ResourceParameterSpecializationCondition<br/>(slang-ir-specialize-resources.cpp)"] --> CheckParam["doesParamWantSpecialization()"]
    
    IWC["InstWithContext<br/>(slang-ir-typeflow-specialize.cpp)"] --> CtxValid["validateInstWithContext()"]
```

Sources: [source/slang/slang-ir-specialize.cpp:52-74](), [source/slang/slang-ir-specialize-resources.cpp:106-160](), [source/slang/slang-ir-typeflow-specialize.cpp:61-145]()

---

## Legalization Passes

### Type Legalization

Post-specialization, complex or unsupported IR types are rewritten to forms accepted by downstream targets.

- `IRTypeLegalizationContext` manages target requirements, builder state, and value mappings [source/slang/slang-ir-legalize-types.cpp:96-110]().
- `legalizeOperand` and `legalizeType` decompose complex aggregate structures into legal primitives or tuples (`LegalVal::tuple`, `LegalVal::pair`, `LegalVal::wrappedBuffer`) [source/slang/slang-ir-legalize-types.cpp:27-92](), [source/slang/slang-legalize-types.cpp:11-80]().

Sources: [source/slang/slang-ir-legalize-types.cpp:96-205](), [source/slang/slang-legalize-types.cpp:11-80]()

### Byte-Address Buffer Legalization

- `ByteAddressBufferLegalizationContext` processes byte-address buffer load and store operations (`IRByteAddressBufferLoad`, `IRByteAddressBufferStore`) to translate them into target-legal structured buffer or scalar operations [source/slang/slang-ir-byte-address-legalize.cpp:25-70]().
- Replaces unsupported parameter types and cleans up dead parameter references [source/slang/slang-ir-byte-address-legalize.cpp:46-70]().

Sources: [source/slang/slang-ir-byte-address-legalize.cpp:25-171]()

### Bridge Diagram: Legalization Code Entities

```mermaid
graph TD
    TLC["IRTypeLegalizationContext<br/>(slang-ir-legalize-types.cpp)"] --> MapVal["mapValToLegalVal"]
    TLC --> LegalOp["legalizeOperand()"]
    
    BBC["ByteAddressBufferLegalizationContext<br/>(slang-ir-byte-address-legalize.cpp)"] --> ProcMod["processModule()"]
    BBC --> ProcLoad["processLoad()"]
    BBC --> ProcStore["processStore()"]
```

Sources: [source/slang/slang-ir-legalize-types.cpp:96-110](), [source/slang/slang-ir-byte-address-legalize.cpp:25-70]()

---

## Advanced IR Transformations

### Any-Value Marshalling

- `AnyValueMarshallingContext` manages packing and unpacking functions for existential `AnyValue` containers [source/slang/slang-ir-any-value-marshalling.cpp:35-50]().
- Ensures `AnyValue<N>` struct types are generated via `ensureAnyValueType` and replaces `IRPackAnyValue` / `IRUnpackAnyValue` instructions with explicit marshalling calls [source/slang/slang-ir-any-value-marshalling.cpp:101-128]().

Sources: [source/slang/slang-ir-any-value-marshalling.cpp:35-128]()

### Uninitialized-Value Checks & Liveness

- **Uninitialized-Value Checks**: Diagnoses reads that may observe uninitialized variables or undef values (`isUninitializedValue`, `isPotentiallyUnintended`) [source/slang/slang-ir-use-uninitialized-values.cpp:28-97](). Propagates uninitialized states across CFG boundaries to catch uninitialized local variables and parameter usages.
- **Liveness Analysis**: Computes live ranges for variables and SSA values to assist with register allocation and dead store elimination (`source/slang/slang-ir-liveness.cpp`).

Sources: [source/slang/slang-ir-use-uninitialized-values.cpp:28-185](), [source/slang/slang-ir-liveness.cpp]()

---

# Summary Diagram: IR Passes & Their Code Entities

```mermaid
graph TD
    IRGen["IR Generation<br/>slang-lower-to-ir.cpp"] --> IRModule["IR Module (SSA Form)"]
    IRModule --> SCCP["SCCP Pass<br/>slang-ir-sccp.cpp"]
    IRModule --> DCE["Dead Code Elimination<br/>slang-ir-dce.cpp"]
    IRModule --> Inline["Inlining<br/>slang-ir-inline.cpp"]
    IRModule --> Peephole["Peephole Optimizations<br/>slang-ir-peephole.cpp"]
    IRModule --> RedundancyRemoval["Redundancy Removal<br/>slang-ir-redundancy-removal.cpp"]
    IRModule --> Specialize["Specialization<br/>slang-ir-specialize.cpp"]
    IRModule --> ResourceSpecialize["Resource Specialization<br/>slang-ir-specialize-resources.cpp"]
    IRModule --> Legalize["Type Legalization<br/>slang-ir-legalize-types.cpp"]
    IRModule --> ByteAddr["Byte Address Legalization<br/>slang-ir-byte-address-legalize.cpp"]
    IRModule --> AnyVal["Any-Value Marshalling<br/>slang-ir-any-value-marshalling.cpp"]

    Specialize --> Legalize
    Legalize --> ByteAddr
    SCCP --> DCE
    Inline --> RedundancyRemoval
    Peephole --> RedundancyRemoval
```

Sources: See all cited source line ranges.

---

# References

- [source/slang/slang-ir-link.cpp]()
- [source/slang/slang-ir-specialize.cpp]()
- [source/slang/slang-ir-legalize-types.cpp]()
- [source/slang/slang-ir-peephole.cpp]()
- [source/slang/slang-ir-typeflow-specialize.cpp]()
- [source/slang/slang-ir-specialize-resources.cpp]()
- [source/slang/slang-ir-byte-address-legalize.cpp]()
- [source/slang/slang-ir-use-uninitialized-values.cpp]()
- [source/slang/slang-ir-layout.cpp]()
- [source/slang/slang-ir-any-value-marshalling.cpp]()
- [source/slang/slang-ir-inline.cpp]()
- [source/slang/slang-legalize-types.cpp]()
- [source/slang/slang-ir-sccp.cpp]()
- [source/slang/slang-ir-dce.cpp]()
- [source/slang/slang-ir-redundancy-removal.cpp]()
- [source/slang/slang-ir-ssa-simplification.cpp]()

---

# Page: Code Generation Backends

# Code Generation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/stdlib-intrinsics.md](docs/design/stdlib-intrinsics.md)
- [source/slang/core.meta.slang](source/slang/core.meta.slang)
- [source/slang/glsl.meta.slang](source/slang/glsl.meta.slang)
- [source/slang/hlsl.meta.slang](source/slang/hlsl.meta.slang)
- [source/slang/slang-ast-base.h](source/slang/slang-ast-base.h)
- [source/slang/slang-ast-decl.h](source/slang/slang-ast-decl.h)
- [source/slang/slang-ast-dump.cpp](source/slang/slang-ast-dump.cpp)
- [source/slang/slang-ast-modifier.h](source/slang/slang-ast-modifier.h)
- [source/slang/slang-ast-support-types.h](source/slang/slang-ast-support-types.h)
- [source/slang/slang-capabilities.capdef](source/slang/slang-capabilities.capdef)
- [source/slang/slang-check-conformance.cpp](source/slang/slang-check-conformance.cpp)
- [source/slang/slang-check-constraint.cpp](source/slang/slang-check-constraint.cpp)
- [source/slang/slang-check-conversion.cpp](source/slang/slang-check-conversion.cpp)
- [source/slang/slang-check-decl.cpp](source/slang/slang-check-decl.cpp)
- [source/slang/slang-check-expr.cpp](source/slang/slang-check-expr.cpp)
- [source/slang/slang-check-impl.h](source/slang/slang-check-impl.h)
- [source/slang/slang-check-modifier.cpp](source/slang/slang-check-modifier.cpp)
- [source/slang/slang-check-overload.cpp](source/slang/slang-check-overload.cpp)
- [source/slang/slang-core-module-textures.cpp](source/slang/slang-core-module-textures.cpp)
- [source/slang/slang-emit-c-like.cpp](source/slang/slang-emit-c-like.cpp)
- [source/slang/slang-emit-c-like.h](source/slang/slang-emit-c-like.h)
- [source/slang/slang-emit-glsl.cpp](source/slang/slang-emit-glsl.cpp)
- [source/slang/slang-emit-glsl.h](source/slang/slang-emit-glsl.h)
- [source/slang/slang-emit-hlsl.cpp](source/slang/slang-emit-hlsl.cpp)
- [source/slang/slang-emit-hlsl.h](source/slang/slang-emit-hlsl.h)
- [source/slang/slang-emit-spirv.cpp](source/slang/slang-emit-spirv.cpp)
- [source/slang/slang-emit.cpp](source/slang/slang-emit.cpp)
- [source/slang/slang-intrinsic-expand.cpp](source/slang/slang-intrinsic-expand.cpp)
- [source/slang/slang-intrinsic-expand.h](source/slang/slang-intrinsic-expand.h)
- [source/slang/slang-ir-glsl-legalize.cpp](source/slang/slang-ir-glsl-legalize.cpp)
- [source/slang/slang-ir-insts-stable-names.lua](source/slang/slang-ir-insts-stable-names.lua)
- [source/slang/slang-ir-insts.h](source/slang/slang-ir-insts.h)
- [source/slang/slang-ir-insts.lua](source/slang/slang-ir-insts.lua)
- [source/slang/slang-ir-lower-buffer-element-type.cpp](source/slang/slang-ir-lower-buffer-element-type.cpp)
- [source/slang/slang-ir-restructure-scoping.cpp](source/slang/slang-ir-restructure-scoping.cpp)
- [source/slang/slang-ir-restructure-scoping.h](source/slang/slang-ir-restructure-scoping.h)
- [source/slang/slang-ir-spirv-legalize.cpp](source/slang/slang-ir-spirv-legalize.cpp)
- [source/slang/slang-ir-util.cpp](source/slang/slang-ir-util.cpp)
- [source/slang/slang-ir-util.h](source/slang/slang-ir-util.h)
- [source/slang/slang-ir.cpp](source/slang/slang-ir.cpp)
- [source/slang/slang-ir.h](source/slang/slang-ir.h)
- [source/slang/slang-lookup.cpp](source/slang/slang-lookup.cpp)
- [source/slang/slang-lookup.h](source/slang/slang-lookup.h)
- [source/slang/slang-lower-to-ir.cpp](source/slang/slang-lower-to-ir.cpp)
- [source/slang/slang-parser.cpp](source/slang/slang-parser.cpp)
- [source/slang/slang-syntax.cpp](source/slang/slang-syntax.cpp)
- [source/slang/slang-syntax.h](source/slang/slang-syntax.h)
- [tests/bugs/gh-11669.slang](tests/bugs/gh-11669.slang)
- [tests/bugs/gh-13273-scoping.slang](tests/bugs/gh-13273-scoping.slang)
- [tests/bugs/gh-13273.slang](tests/bugs/gh-13273.slang)
- [tests/bugs/gh-13548.slang](tests/bugs/gh-13548.slang)
- [tests/bugs/gh-5518.slang](tests/bugs/gh-5518.slang)
- [tests/compute/texture-get-dimensions-cuda.slang](tests/compute/texture-get-dimensions-cuda.slang)
- [tests/compute/texture-get-dimensions-cuda.slang.expected.txt](tests/compute/texture-get-dimensions-cuda.slang.expected.txt)
- [tests/compute/texture-sampling-no-1d-arrays.slang](tests/compute/texture-sampling-no-1d-arrays.slang)
- [tests/compute/texture-sampling-no-1d-arrays.slang.expected.txt](tests/compute/texture-sampling-no-1d-arrays.slang.expected.txt)
- [tests/compute/unbounded-array-of-array-syntax.slang](tests/compute/unbounded-array-of-array-syntax.slang)
- [tests/cross-compile/geometry-shader-global-array-12169.slang](tests/cross-compile/geometry-shader-global-array-12169.slang)
- [tests/cross-compile/vk-sampler-getdimension.slang](tests/cross-compile/vk-sampler-getdimension.slang)
- [tests/diagnostics/cuda-texture-get-dimensions-mip.slang](tests/diagnostics/cuda-texture-get-dimensions-mip.slang)
- [tests/pipeline/ray-tracing/texture-get-dimensions-cuda.slang](tests/pipeline/ray-tracing/texture-get-dimensions-cuda.slang)
- [tests/pipeline/ray-tracing/texture-get-dimensions-cuda.slang.expected.txt](tests/pipeline/ray-tracing/texture-get-dimensions-cuda.slang.expected.txt)
- [tests/spirv/internal-spirv-asm-opname-prefix.slang](tests/spirv/internal-spirv-asm-opname-prefix.slang)
- [tests/type/texture-sampler/texture-sampler-2d.slang](tests/type/texture-sampler/texture-sampler-2d.slang)
- [tests/type/texture-sampler/texture-sampler-2d.slang.expected.txt](tests/type/texture-sampler/texture-sampler-2d.slang.expected.txt)

</details>



This document covers the code generation backend system in Slang, which transforms the intermediate representation (IR) into target-specific shader code. The backends support multiple output languages including HLSL, GLSL, SPIR-V, C++, CUDA, Metal, and WGSL.

For information about IR structure and operations, see [Intermediate Representation (IR)](#2.3). For details on IR transformations and optimization passes, see [IR Transformations & Optimization](#2.5).

## Architecture Overview

Slang's code generation system uses a multi-stage pipeline that transforms IR through legalization passes before final code emission. The architecture is built around a common base class for source-generating backends with target-specific specializations.

```mermaid
graph TD
    IR["IRModule"] --> Legalize["IR Legalization Passes"]
    Legalize --> Dispatch["Target Dispatch"]
    
    Dispatch --> HLSL["HLSLSourceEmitter"]
    Dispatch --> GLSL["GLSLSourceEmitter"] 
    Dispatch --> CPP["CPPSourceEmitter"]
    Dispatch --> CUDA["CUDASourceEmitter"]
    Dispatch --> Metal["MetalSourceEmitter"]
    Dispatch --> WGSL["WGSLSourceEmitter"]
    Dispatch --> SPIRV["SPIRVEmitContext"]
    
    HLSL --> HLSLOut["HLSL Code"]
    GLSL --> GLSLOut["GLSL Code"]
    CPP --> CPPOut["C++ Code"]
    CUDA --> CUDAOut["CUDA Code"] 
    Metal --> MetalOut["Metal Code"]
    WGSL --> WGSLOut["WGSL Code"]
    SPIRV --> SPIRVOut["SPIR-V Binary"]
```

*Code Generation Backend Architecture*

Sources: [source/slang/slang-emit-c-like.h:17-50](), [source/slang/slang-emit-c-like.cpp:31-117](), [source/slang/slang-emit-glsl.cpp:1-213](), [source/slang/slang-emit-cuda.cpp:1-140]()

## Emitter Class Hierarchy

The code generation backends follow an object-oriented design with a base class providing common functionality and target-specific derived classes handling language differences.

```mermaid
classDiagram
    class SourceEmitterBase {
        +emitModule()
        +emitSimpleType()
        +emitVal()
    }
    
    class CLikeSourceEmitter {
        +emitFrontMatter()
        +emitDeclarator() 
        +emitSimpleTypeImpl()
        +emitFuncDecl()
        #m_sourceLanguage
        #m_target
    }
    
    class HLSLSourceEmitter {
        +emitModuleImpl()
        +emitFuncDecl()
        +emitSimpleTypeImpl()
        -_emitHLSLParameterGroup()
    }
    
    class GLSLSourceEmitter {
        +emitLayoutSemantics()
        +emitVectorTypeNameImpl()
        -_requireGLSLExtension()
    }
    
    class CPPSourceEmitter {
        +emitSimpleTypeImpl()
        +emitFuncDecl()
        -_getTypeName()
        -m_typeNameMap
    }
    
    class CUDASourceEmitter {
        +emitTempModifiers()
        +emitSemanticsImpl()
        +calcTypeName()
        -m_extensionTracker
    }
    
    class SPIRVEmitContext {
        +emitModule()
        +emitInst()
        -m_mapIRInstToSpvInst
        -m_sections[]
    }
    
    SourceEmitterBase <|-- CLikeSourceEmitter
    SourceEmitterBase <|-- SPIRVEmitContext
    CLikeSourceEmitter <|-- HLSLSourceEmitter  
    CLikeSourceEmitter <|-- GLSLSourceEmitter
    CLikeSourceEmitter <|-- CPPSourceEmitter
    CPPSourceEmitter <|-- CUDASourceEmitter
    CLikeSourceEmitter <|-- MetalSourceEmitter
    CLikeSourceEmitter <|-- WGSLSourceEmitter
```

*Emitter Class Inheritance Structure*

Sources: [source/slang/slang-emit-c-like.h:17-181](), [source/slang/slang-emit-c-like.cpp:31-117](), [source/slang/slang-emit-hlsl.cpp:14-22](), [source/slang/slang-emit-glsl.cpp:1-213](), [source/slang/slang-emit-cpp.h:10-169](), [source/slang/slang-emit-cuda.h:44-139]()

## Base Emission Infrastructure

### CLikeSourceEmitter

The `CLikeSourceEmitter` class forms the core of the common code emission infrastructure for all C-style source generation targets including HLSL, GLSL, C++, CUDA, Metal, and WGSL. It encapsulates shared logic related to handling:

- **Source language identification:** The constructor uses the target format to determine the source language family (e.g., GLSL, HLSL, C, CUDA) [source/slang/slang-emit-c-like.cpp:47-102,104-117]().
- **Declarator emission:** C-like languages require handling declarator syntax that includes pointers, arrays, references, and attributes chained on types. `emitDeclaratorImpl` handles recursive emission of these declarator forms to properly express complex types [source/slang/slang-emit-c-like.cpp:157-240]().
- **Prelude handling:** Types that require specific prelude code (like includes or type definitions) are tracked and emitted once in `emitPreModuleImpl` [source/slang/slang-emit-c-like.cpp:133-140]().
- **Front matter emission:** Emits header guards or `#pragma once` directives if headers only should be generated [source/slang/slang-emit-c-like.cpp:124-131]().

The base supports a concept of "emit actions" which are planned operations such as forward declarations or definitions to be performed for an IR instruction. The computation and invocation of these emit actions structure emission of complex IR constructs in multiple passes.

```mermaid
classDiagram
    class CLikeSourceEmitter {
        -m_writer : SourceWriter*
        -m_sourceLanguage : SourceLanguage
        -m_target : CodeGenTarget
        -m_codeGenContext : CodeGenContext*
        -m_requiredPreludes : List<IRStringLit*>
        
        +CLikeSourceEmitter(desc : Desc)
        +init() : SlangResult
        +emitFrontMatterImpl(targetReq : TargetRequest*)
        +emitPreModuleImpl()
        +emitDeclaratorImpl(declarator : DeclaratorInfo*)
        +ensureTypePrelude(type : IRType*)
    }
```

*Key `CLikeSourceEmitter` Data and Methods*

Sources: [source/slang/slang-emit-c-like.cpp:31-117,124-155,157-240](), [source/slang/slang-emit-c-like.h:17-190]()

### Data Flow in Code Generation

The code generation flow begins with an IR module and targets a specific `CodeGenTarget`. The backend adapts to the target through specialized emitters derived from `CLikeSourceEmitter` (or other base emitters such as `SPIRVEmitContext` for SPIR-V).

1. **Setup:** The emitter is initialized with the `Desc` specifying the codegen context, stage, profile, and source writer.
2. **Prelude emission:** Emit any required prelude code (headers, includes).
3. **Forward declarations:** Emit forward declarations for types and functions referenced in the IR.
4. **Definition emission:** Emit full definitions of variables, functions, types in order.
5. **Entry point emission:** Special handling to emit entry point function signatures and bodies.
6. **Finalize and flush output:** Ensure all source is properly emitted and flushed to the output.

This process can be diagrammed as follows:

```mermaid
graph LR
    IRModule["Input IRModule"]
    Init["Initialize Emitter Desc"]
    Prelude["Emit Required Preludes"]
    ForwardDecl["Emit Forward Declarations"]
    Defs["Emit Definitions (Vars, Funcs, Types)"]
    EntryPoint["Emit Entry Point(s)"]
    Output["Output Source Code"]
    
    IRModule --> Init --> Prelude --> ForwardDecl --> Defs --> EntryPoint --> Output
```

*Code Emission Dataflow*

Sources: [source/slang/slang-emit-c-like.cpp:104-117,124-140]() 

## Target Selection and Dispatch

Code generation begins by resolving the effective profile for the target and entry point, followed by dispatching to the specific emitter. Slang uses a dispatch function that examines the `CodeGenTarget` and routes IR emission to the appropriate emitter. This is coordinated from the compiler core during the final codegen phase.

```mermaid
graph LR
    EntryPointProfile["getEffectiveProfile()"]
    TargetCheck{"Match TargetFormat"}
    TargetCheck -->|SPIRV| SPIRVEmit["SPIRVEmitContext::emitModule()"]
    TargetCheck -->|HLSL| HLSLEmit["HLSLSourceEmitter"]
    TargetCheck -->|GLSL| GLSLEmit["GLSLSourceEmitter"] 
    TargetCheck -->|C++| CPPEmit["CPPSourceEmitter"]
    TargetCheck -->|CUDA| CUDAEmit["CUDASourceEmitter"]
    TargetCheck -->|Metal| MetalEmit["MetalSourceEmitter"]
    TargetCheck -->|WGSL| WGSLEmit["WGSLSourceEmitter"]
    
    SPIRVEmit --> SPIRVOutput["SPIR-V Binary"]
    HLSLEmit --> HLSLOutput["HLSL Source"]
    GLSLEmit --> GLSLOutput["GLSL Source"]
    CPPEmit --> CPPOutput["C++ Source"]
    CUDAEmit --> CUDAOutput["CUDA Source"]
    MetalEmit --> MetalOutput["Metal Source"] 
    WGSLEmit --> WGSLOutput["WGSL Source"]
```

*Target Selection and Backend Dispatch*

Sources: [source/slang/slang-emit.cpp:153-182]()

## Target-Specific Backends

### HLSL Backend

The `HLSLSourceEmitter` generates Microsoft HLSL shader code with Direct3D-specific features.

It specializes the base emitter by:

- Emitting HLSL-specific register binding semantics.
- Translating IR buffer and texture types to HLSL equivalents.
- Emitting entry point decorations related to HLSL semantics.
- Implementing target-specific intrinsics.

HLSL backend also leverages metadata on the IR representing HLSL-specific intrinsic expansions and buffer layout expectations.

Sources: [source/slang/slang-emit-hlsl.cpp:14-22](), [source/slang/hlsl.meta.slang:1-180]()

### GLSL Backend

The `GLSLSourceEmitter` handles legalization and emission for OpenGL/Vulkan GLSL targets. It includes:

- Managing GLSL extensions and requiring them based on shader capabilities and stage.
- Handling entry-point specific decorations such as reconvergence and derivative requirements.
- Emitting layout qualifiers for GLSL storage buffers, input/output parameters, and addressing HLSL-to-GLSL incompatibilities.
- Subpass input and image format modifiers.

The backend coordinates closely with a `ShaderExtensionTracker` to track and emit GLSL version and extension prerequisites.

Sources: [source/slang/slang-emit-glsl.cpp:1-213](), [source/slang/hlsl.meta.slang:41-118]()

### SPIR-V Backend

The SPIR-V backend generates binary instructions according to the logical layout of a SPIR-V module:

- IR instructions are mapped to SPIR-V instructions (`SpvInst`) and linked to module sections (`SpvLogicalSectionID`).
- The SPIR-V module is built in sections like `Capabilities`, `Extensions`, `EntryPoints`, and `FunctionDefinitions`.
- SPIR-V instruction words store opcode and operands formatted for final binary output.

This backend differs from source string emitters by emitting binary code, using a distinct IR-to-SPIRV translation and serialization infrastructure.

Sources: [source/slang/slang-emit-spirv.cpp:77-196](), [source/slang/slang-ir-spirv-legalize.cpp:38-183]()

### C++ and CUDA Backends

`CPPSourceEmitter` emits C++ source code representing shader logic intended for CPU execution or integration with host code. It implements:

- Syntax for C++ types and templates.
- Helper functions to convert IR types into C++ types.
- Emission of witness tables, interfaces, and built-in types.
- Parameter group and entry point specializations to model uniform and varying inputs.

`CUDASourceEmitter` inherits from `CPPSourceEmitter` with CUDA-specific augmentations:

- Adjusts type names to CUDA conventions.
- Emits CUDA-specific extensions and intrinsic usages.
- Manages CUDA SM (streaming multiprocessor) version and feature requirements.
- Handles CUDA warp sizes and cooperative matrix types.

Sources: [source/slang/slang-emit-cpp.cpp:1-210](), [source/slang/slang-emit-cuda.cpp:1-140](), [prelude/slang-cuda-prelude.h:1-200]()

## Summary Table of Key Classes

| Emitter Class       | Base Class          | Output Format           | Key Responsibilities                              |
|---------------------|---------------------|------------------------|---------------------------------------------------|
| `CLikeSourceEmitter`| `SourceEmitterBase` | Text (C-like languages) | Base class for C-style source code emitters       |
| `HLSLSourceEmitter` | `CLikeSourceEmitter`| HLSL                   | Emits D3D-specific HLSL shaders                    |
| `GLSLSourceEmitter` | `CLikeSourceEmitter`| GLSL                   | Emits GLSL for Vulkan/OpenGL                       |
| `CPPSourceEmitter`  | `CLikeSourceEmitter`| C++                    | Emits C++ sources for CPU or host programs        |
| `CUDASourceEmitter` | `CPPSourceEmitter`  | CUDA C/C++             | Emits CUDA-specific source including intrinsics   |
| `SPIRVEmitContext`  | `SourceEmitterBase` | SPIR-V Binary          | Emits SPIR-V binary blobs                           |

Sources: [source/slang/slang-emit-c-like.h:17-190](), [source/slang/slang-emit-cpp.h:12-167](), [source/slang/slang-emit-cuda.h:10-139](), [source/slang/slang-emit-spirv.cpp:40-190]()

---

# Appendix: Declarator Syntax in CLikeSourceEmitter

To generate code for types with complex declarations in C-like languages, `CLikeSourceEmitter` uses a recursive `DeclaratorInfo` structure that encodes declarator flavors such as:

- `Name`: A simple identifier.
- `Ptr`: Pointer declarator (e.g., `*`).
- `Ref`: Reference declarator (e.g., `&`).
- `SizedArray`: Array with size expression (e.g., `[n]`).
- `UnsizedArray`: Array with unspecified size (e.g., `[]`).
- `LiteralSizedArray`: Array with compile-time known size.
- `Attributed`: Declarator annotated with attributes.

During emission, the `emitDeclaratorImpl` method recursively emits each layer, for example emitting the pointer `*` before recursing to the next declarator, and arrays after the nested declarator.

```mermaid
flowchart TD
    Declarator["DeclaratorInfo*"] -->|Flavor| Flavor
    Flavor -->|Name| EmitName[/"emitName(name)" /]
    Flavor -->|Ptr| EmitPtr["emit '*'"]
    Flavor -->|Ref| EmitRef["emit '&'"]
    Flavor -->|SizedArray| EmitSizeArray["emit nested + '[' expr ']'"]
    Flavor -->|UnsizedArray| EmitUnsizedArray["emit nested + '[]'"]
    Flavor -->|Attributed| EmitAttributed["emit attributed declarator"]

    EmitPtr --> Declarator
    EmitRef --> Declarator
    EmitSizeArray --> Declarator
    EmitUnsizedArray --> Declarator
    EmitAttributed --> Declarator
```

*Declarator Emission Recursive Flow*

Sources: [source/slang/slang-emit-c-like.cpp:157-240](), [source/slang/slang-emit-c-like.h:54-166]()

---

# Summary

The code generation backends of Slang form a robust and extensible infrastructure to transform IR into a variety of target shading and compute languages. The shared base emitter `CLikeSourceEmitter` provides core infrastructure for C-like textual backends, with derived classes implementing target-specific details, including HLSL, GLSL, C++, CUDA, Metal, and WGSL. For binary targets like SPIR-V, a distinct emitter constructs the binary module.

This modular design eases supporting new targets and sharing common code generation logic while enabling each backend to handle language and platform-specific nuances.

---

Sources:  
[source/slang/slang-emit-c-like.cpp:31-117,124-140,157-240](),  
[source/slang/slang-emit-c-like.h:17-190](),  
[source/slang/slang-emit-glsl.cpp:1-213](),  
[source/slang/slang-emit-hlsl.cpp:14-22](),  
[source/slang/slang-emit-cpp.cpp:1-210](),  
[source/slang/slang-emit-cpp.h:12-167](),  
[source/slang/slang-emit-cuda.cpp:1-140](),  
[source/slang/slang-emit-cuda.h:10-139](),  
[prelude/slang-cuda-prelude.h:1-200]()

---

# Page: Slang VM & Bytecode Interpreter

# Slang VM & Bytecode Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/slang/slang-vm-bytecode.cpp](source/slang/slang-vm-bytecode.cpp)
- [source/slang/slang-vm-bytecode.h](source/slang/slang-vm-bytecode.h)
- [source/slang/slang-vm-inst-impl.cpp](source/slang/slang-vm-inst-impl.cpp)
- [source/slang/slang-vm.cpp](source/slang/slang-vm.cpp)
- [source/slang/slang-vm.h](source/slang/slang-vm.h)
- [tests/autodiff/cuda-autodiff-capture-values.slang](tests/autodiff/cuda-autodiff-capture-values.slang)
- [tests/byte-code/autodiff-native-string.slang](tests/byte-code/autodiff-native-string.slang)
- [tests/byte-code/autodiff-user-ifloat-neg.slang](tests/byte-code/autodiff-user-ifloat-neg.slang)
- [tests/byte-code/bwd-diff-call-arg-oob.slang](tests/byte-code/bwd-diff-call-arg-oob.slang)
- [tests/byte-code/cast-signed-int.slang](tests/byte-code/cast-signed-int.slang)
- [tests/byte-code/printf-string-literal.slang](tests/byte-code/printf-string-literal.slang)
- [tools/slang-unit-test/unit-test-slang-vm.cpp](tools/slang-unit-test/unit-test-slang-vm.cpp)

</details>



This page provides a detailed technical overview of the Slang virtual machine (VM) and its bytecode interpreter. It covers the core components responsible for the compilation target that generates bytecode executed by the Slang VM, including bytecode emission, the interpreter’s architecture, implementation details, instruction handling, and the bytecode format. It also explains the `slangi` interpreter used primarily for the `INTERPRET` testing mode, illustrating how Slang supports testing and debugging directly at the bytecode level.

---

## Purpose and Scope

The Slang VM is a custom virtual machine designed as a backend target for the Slang compiler, translating high-level shader code into portable, efficient bytecode. This enables interpreting and executing shader programs entirely in software for correctness validation, debugging, and platform-agnostic testing without requiring native GPU drivers or hardware.

The bytecode interpreter executes instructions encoded by a dedicated emitter (`slang-emit-vm.cpp`) into a compact binary format validated and run by the interpreter (`source/slang/slang-vm.cpp` and its instruction implementations in `source/slang/slang-vm-inst-impl.cpp`). This VM infrastructure serves as a key tool for:

- Running `INTERPRET` tests in the Slang test suite (`tests/byte-code/`).
- Providing a fast compilation target for CPU execution.
- Facilitating debugging and correctness checks by tracing at the bytecode instruction level.

Sources: `source/slang/slang-vm.cpp:1-241` [source/slang/slang-vm.cpp](), `source/slang/slang-vm-inst-impl.cpp:1-190` [source/slang/slang-vm-inst-impl.cpp]()

---

## 1. Bytecode Format and Module Layout

The bytecode format used by the Slang VM is a structured binary layout designed for efficient loading and execution. Bytecode modules consist of several named sections and data segments organized as follows:

- **Header & Magic:** A FourCC marker `kSlangByteCodeFourCC` (`'SVMC'`) followed by a version number (`kSlangByteCodeVersion`) [source/slang/slang-vm-bytecode.h:53-55]().
- **Function Section:** Contains a count of functions (`kSlangByteCodeFunctionsFourCC`), followed by offsets and metadata (`VMFuncHeader`) for each function that includes working set size, parameter sizes, code size, and string references [source/slang/slang-vm-bytecode.h:19-36]().
- **Kernel Blob:** Raw data blob (`kSlangByteCodeKernelBlobFourCC`), reserved for kernel-specific binary payloads [source/slang/slang-vm-bytecode.h:37-40]().
- **Constants Section:** Encodes constant data (`kSlangByteCodeConstantsFourCC`), including literals and strings with offset tables [source/slang/slang-vm-bytecode.h:42-50]().
- **Strings Table:** Offsets into the constants section for null-terminated UTF8 strings used in debugging and names [source/slang/slang-vm-bytecode.h:45-47]().

The bytecode reader, implemented in `initVMModule` within `source/slang/slang-vm-bytecode.cpp`, loads this structured data from a buffer, validates alignment, size bounds, and overall integrity to establish a `VMModuleView` pointing to all components required for execution [source/slang/slang-vm-bytecode.cpp:61-164]().

```mermaid
flowchart TD
    CodeBuffer[""Bytecode Blob (code buffer)""]
    Header[""Magic + Version (kSlangByteCodeFourCC)""]
    FunctionSection[""Function Section (kSlangByteCodeFunctionsFourCC)\n- Count\n- Function Offsets\n- VMFuncHeader(s)""]
    KernelBlob[""Kernel Blob (kSlangByteCodeKernelBlobFourCC)""]
    ConstantsSection[""Constants Section (kSlangByteCodeConstantsFourCC)\n- Literals\n- String Data""]
    StringOffsets[""String Offsets (index table)""]

    CodeBuffer --> Header
    CodeBuffer --> FunctionSection
    CodeBuffer --> KernelBlob
    CodeBuffer --> ConstantsSection
    CodeBuffer --> StringOffsets
```
Sources: `source/slang/slang-vm-bytecode.cpp:61-164` [source/slang/slang-vm-bytecode.cpp](), `source/slang/slang-vm-bytecode.h:12-51` [source/slang/slang-vm-bytecode.h]()

---

## 2. Bytecode Emission

The compiler component that produces bytecode from the IR (Intermediate Representation) is implemented in `slang-emit-vm.cpp`. The core class is `ByteCodeEmitter`, which:

- Maintains mappings between IR instructions and VM operands.
- Allocates memory locations within the working set for instructions' results.
- Deduplicates constants and string literals.
- Builds bytecode structures that collect constant sections, instruction encodings, and function headers.

Key methods and functions coordinate symbol naming, register allocation, working set sizing, and constant pooling during the lowering phase from Slang IR.

```mermaid
flowchart TD
    IRInst[""IR Instruction (IRInst)""]
    Emitter[""ByteCodeEmitter (slang-emit-vm.cpp)""]
    WorkingSet[""Working Set Memory (per function)""]
    ConstPool[""Constants Pool""]
    ByteCodeBuilder[""VMByteCodeBuilder / FunctionBuilder""]

    IRInst --> Emitter
    Emitter --> WorkingSet
    Emitter --> ConstPool
    Emitter --> ByteCodeBuilder
```
Sources: `source/slang/slang-emit-vm.cpp:1-193` []()

---

## 3. Virtual Machine Structure

### 3.1 Core Interpreter Class: `ByteCodeInterpreter`

- Implements `IByteCodeRunner` interface for executing compiled bytecode [source/slang/slang-vm.h:72-76]().
- Manages:
  - Loaded bytecode module view (`VMModuleView`) [source/slang/slang-vm.h:79]().
  - Compiled executable functions (`ExecutableFunction`) [source/slang/slang-vm.h:82]().
  - A runtime working set buffer (`m_workingSetBuffer`) holding temporaries and parameters as opaque bytes [source/slang/slang-vm.h:90]().
  - A call stack (`m_stack`) of `StackFrame`s preserving function state [source/slang/slang-vm.h:91]().
- Provides memory safety checks during validation and execution (`validateCurrentInstruction`) [source/slang/slang-vm.h:156]().
- Sends error diagnostics via an internal error builder (`m_errorBuilder`) [source/slang/slang-vm.h:81]().
- Supports an extensible set of external instruction handlers via `m_extInstHandlers` [source/slang/slang-vm.h:83]().

### 3.2 Executable Functions

- `ExecutableFunction` represents the relocated and linked function bytecode ready for execution [source/slang/slang-vm.h:27-28]().
- Contains:
  - Raw 64-bit aligned instruction buffer (`m_codeBuffer`) [source/slang/slang-vm.h:31]().
  - Instruction offsets and opcode arrays for quick indexing (`m_instOffsets`, `m_opcodes`) [source/slang/slang-vm.h:34-35]().
  - Parameter offsets (`m_parameterOffsets`) to manage argument passing with byte-size granularity [source/slang/slang-vm.h:33]().
- Enforces padding and size rules for arguments via `getCallArgumentCopySize` to avoid out-of-bounds memory reads/writes during calls [source/slang/slang-vm.h:56-60]().

### 3.3 Stack Frames

- Maintain interpreter state for each function invocation via `StackFrame` (`source/slang/slang-vm.h:63-70`), including:
  - Current instruction pointer (`m_currentInst`) [source/slang/slang-vm.h:65]().
  - Function code pointer (`m_currentFuncCode`) [source/slang/slang-vm.h:66]().
  - Working set memory bounds (`m_currentWorkingSetSizeInBytes`) [source/slang/slang-vm.h:69]().
  - Offset into the global working set buffer (`m_workingSetOffset`) [source/slang/slang-vm.h:68]().

---

### Class Relationships and Execution Flow

```mermaid
classDiagram
    class ByteCodeInterpreter {
        +VMModuleView m_moduleView
        +List<ExecutableFunction> m_functions
        +List<StackFrame> m_stack
        +List<uint64_t> m_workingSetBuffer
        +List<uint8_t> m_returnRegister
        +bool m_executionFailed
        +prepareModuleForExecution()
        +validateFunctionForExecution()
    }
    class ExecutableFunction {
        +List<uint64_t> m_codeBuffer
        +VMFuncHeader* m_header
        +List<uint32_t> m_parameterOffsets
        +List<uint32_t> m_instOffsets
        +List<VMOp> m_opcodes
        +getCallArgumentCopySize(paramIndex, argOperand)
    }
    class StackFrame {
        +VMExecInstHeader* m_currentInst
        +void* m_currentFuncCode
        +ExecutableFunction* m_currentFunction
        +size_t m_workingSetOffset
        +uint32_t m_currentWorkingSetSizeInBytes
    }
    ByteCodeInterpreter --> ExecutableFunction : ""manages""
    ByteCodeInterpreter --> StackFrame : ""call stack frames""
    ByteCodeInterpreter o-- "working set memory"
```
Sources: `source/slang/slang-vm.h:27-96` [source/slang/slang-vm.h](), `source/slang/slang-vm.cpp:72-153` [source/slang/slang-vm.cpp]()

---

## 4. Instruction Handling and Implementation

Instruction implementations for the bytecode VM reside primarily in `source/slang/slang-vm-inst-impl.cpp`. The VM’s instructions cover primitive arithmetic, logical operations, comparison, branching, function calls, and data movements adapted to support generic scalar and vectorized types [source/slang/slang-vm-bytecode.h:68-108]().

### 4.1 Scalar Arithmetic Templates

- Macro-generated structs (`SIMPLE_BINARY_SCALAR_FUNC`) implement binary operators for scalar types (`AddScalarFunc`, `SubScalarFunc`, etc.) [source/slang/slang-vm-inst-impl.cpp:14-46]().
- Specializations handle type-specific behavior, e.g., float modulus uses `fmodf` or `fmod` [source/slang/slang-vm-inst-impl.cpp:54-64]().
- Template functions like `binaryArithmeticInstHandler` resolve instruction handler functions for vectors of various lengths (scalars, 2-, 3-, 4-, 6-, 8-, 9-, 10-, 12-, 16-elements) [source/slang/slang-vm-inst-impl.cpp:125-153]().
- The system supports arithmetic on all Slang basic types, including signed/unsigned ints (`int8_t` to `int64_t`), floats, and booleans [source/slang/slang-vm-inst-impl.cpp:162-190]().

### 4.2 Vector Instructions

- Apply scalar operations element-wise on vectors via templates `BinaryVectorFunc` and `GeneralBinaryVectorFunc` [source/slang/slang-vm-inst-impl.cpp:88-122]().
- The operand pointers come from `VMExecInstHeader` instruction data [source/slang/slang-vm-inst-impl.cpp:95-97]().
- Handles arbitrary vector sizes either by compile-time unrolling for common sizes or by a general loop for others [source/slang/slang-vm-inst-impl.cpp:127-152]().

### 4.3 Extensible Operation Handlers

- `ByteCodeInterpreter` maintains a map `m_extInstHandlers` to implement extensible VM instructions beyond the hardcoded set [source/slang/slang-vm.h:83]().
- External handlers support driving built-in functions and more complex operations implemented outside the core bytecode.

```mermaid
flowchart TD
    VMInst[""VMInstHeader""]
    OperandPtrs[""Operands ptrs (dst, src1, src2)""]
    ScalarFunc[""ScalarFunc (AddScalarFunc, SubScalarFunc, ...)""]
    VectorFunc[""BinaryVectorFunc (element-wise calls)""]
    ExtHandlers[""m_extInstHandlers (external ops)""]
    ByteCodeInterpreter[""ByteCodeInterpreter""]

    VMInst --> OperandPtrs
    OperandPtrs --> ScalarFunc
    OperandPtrs --> VectorFunc
    VectorFunc --> ByteCodeInterpreter
    ExtHandlers --> ByteCodeInterpreter
```
Sources: `source/slang/slang-vm-inst-impl.cpp:1-190` [source/slang/slang-vm-inst-impl.cpp](), `source/slang/slang-vm.h:83` [source/slang/slang-vm.h]()

---

## 5. Validation and Safety

The interpreter includes optional validation checks compiled in if `SLANG_ENABLE_VALIDATION_VM_BYTECODE` is enabled [source/slang/slang-vm.cpp:18-241](). These cover:

- Instruction boundaries validation (`validateFunctionForExecution`) [source/slang/slang-vm.cpp:204-241]().
- Memory access bounds checks on operands (`validateOperandAccess`) [source/slang/slang-vm.h:157-161]().
- Correctness of function parameter offsets [source/slang/slang-vm.cpp:219-230]().
- Branch target validation (`validateControlFlowTarget`) to ensure jump destinations are valid instructions [source/slang/slang-vm.cpp:169-191]().

This makes the VM robust enough for running untrusted or malformed bytecode during testing and interpreter diagnostics.

Sources: `source/slang/slang-vm.cpp:18-241` [source/slang/slang-vm.cpp](), `source/slang/slang-vm.h:155-179` [source/slang/slang-vm.h]()

---

## 6. Example Use: `slangi` Interpreter and INTERPRET Tests

Within the Slang testing infrastructure, the `slangi` interpreter executes Slang bytecode (published as `.slang` tests with `INTERPRET` mode, e.g., `tests/byte-code/bwd-diff-call-arg-oob.slang` and `tests/byte-code/autodiff-native-string.slang`). This enables:

- Running unit and integration tests that evaluate Slang functions without compiling to downstream targets.
- Precise debugging at instruction granularity.
- Verification of features like automatic differentiation, casting (`tests/byte-code/cast-signed-int.slang`), and resource handling in a CPU-executable environment.

Sources: `tests/byte-code/bwd-diff-call-arg-oob.slang:1-58` [tests/byte-code/bwd-diff-call-arg-oob.slang](), `tests/byte-code/autodiff-native-string.slang:1-40` [tests/byte-code/autodiff-native-string.slang]()

---

## 7. Summary Diagram: From IR to Execution

```mermaid
flowchart TD
    IR[""Slang IR""]
    ByteCodeEmitter[""ByteCodeEmitter (slang-emit-vm.cpp)""]
    VMByteCode[""VM Bytecode Format (uint8_t array)""]
    ByteCodeInterpreter[""ByteCodeInterpreter (slang-vm.cpp)""]
    ExecutableFunction[""ExecutableFunction (slang-vm.h)""]
    StackFrame[""StackFrame (slang-vm.h)""]
    WorkingSet[""Working Set Memory (m_workingSetBuffer)""]
    ExtHandlers[""m_extInstHandlers (custom ops)""]

    IR --> ByteCodeEmitter
    ByteCodeEmitter --> VMByteCode
    VMByteCode --> ByteCodeInterpreter
    ByteCodeInterpreter --> ExecutableFunction
    ByteCodeInterpreter --> StackFrame
    StackFrame --> WorkingSet
    ByteCodeInterpreter --> ExtHandlers
```
Sources: `source/slang/slang-vm.cpp:1-241` [source/slang/slang-vm.cpp](), `source/slang/slang-vm.h:1-179` [source/slang/slang-vm.h]()

---

## References and Further Exploration

- `source/slang/slang-vm-bytecode.cpp` and `.h` for bytecode reading and validation.
- `source/slang/slang-emit-vm.cpp` for bytecode generation and IR lowering.
- `source/slang/slang-vm.cpp` for the interpreter’s lifecycle and validation.
- `source/slang/slang-vm-inst-impl.cpp` for instruction implementation detail.
- Tests under `tests/byte-code/` that exercise the interpreter and validate correctness.

---

# Summary Table of Core Virtual Machine Components

| Component              | Description                                                    | Lifetime       | Main File(s)                          |
|------------------------|----------------------------------------------------------------|----------------|-------------------------------------|
| `VMModuleView`         | Data structure representing loaded bytecode sections          | Load time      | `source/slang/slang-vm-bytecode.cpp`|
| `ByteCodeEmitter`      | Converts IR instructions to VM bytecode encoding               | Compile time   | `source/slang/slang-emit-vm.cpp`    |
| `ExecutableFunction`   | Relocated, runnable VM function with metadata and code         | Runtime        | `source/slang/slang-vm.h`, `source/slang/slang-vm.cpp` |
| `ByteCodeInterpreter`  | Executes bytecode instructions, manages state and call stack   | Runtime        | `source/slang/slang-vm.cpp`         |
| `StackFrame`           | Stores execution state for invocation frames                   | Runtime (call) | `source/slang/slang-vm.h`           |
| Instruction Handlers   | Template-based implementations of arithmetic and logical ops   | Runtime        | `source/slang/slang-vm-inst-impl.cpp` |

Sources: `source/slang/slang-vm-bytecode.cpp:61-164` [source/slang/slang-vm-bytecode.cpp](), `source/slang/slang-vm.h:27-96` [source/slang/slang-vm.h](), `source/slang/slang-vm-inst-impl.cpp:1-190` [source/slang/slang-vm-inst-impl.cpp]()

---

# Page: Session Management & Compilation API

# Session Management & Compilation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/command-line-slangc-reference.md](docs/command-line-slangc-reference.md)
- [include/slang-deprecated.h](include/slang-deprecated.h)
- [include/slang.h](include/slang.h)
- [source/core/slang-type-text-util.cpp](source/core/slang-type-text-util.cpp)
- [source/core/slang-type-text-util.h](source/core/slang-type-text-util.h)
- [source/slang/slang-check-shader.cpp](source/slang/slang-check-shader.cpp)
- [source/slang/slang-compiler-options.cpp](source/slang/slang-compiler-options.cpp)
- [source/slang/slang-compiler-options.h](source/slang/slang-compiler-options.h)
- [source/slang/slang-compiler.cpp](source/slang/slang-compiler.cpp)
- [source/slang/slang-compiler.h](source/slang/slang-compiler.h)
- [source/slang/slang-diagnostics.lua](source/slang/slang-diagnostics.lua)
- [source/slang/slang-options.cpp](source/slang/slang-options.cpp)
- [source/slang/slang-parameter-binding.cpp](source/slang/slang-parameter-binding.cpp)
- [source/slang/slang-reflection-api.cpp](source/slang/slang-reflection-api.cpp)
- [source/slang/slang-type-layout.cpp](source/slang/slang-type-layout.cpp)
- [source/slang/slang-type-layout.h](source/slang/slang-type-layout.h)
- [source/slang/slang.cpp](source/slang/slang.cpp)
- [tests/reflection/content-var-layout.slang](tests/reflection/content-var-layout.slang)
- [tests/spirv/cmd-arg-debug-info.slang](tests/spirv/cmd-arg-debug-info.slang)
- [tools/slang-static-unit-test/unit-test-downstream-args.cpp](tools/slang-static-unit-test/unit-test-downstream-args.cpp)
- [tools/slang-unit-test/unit-test-content-var-layout-reflection.cpp](tools/slang-unit-test/unit-test-content-var-layout-reflection.cpp)

</details>



## Purpose and Scope

This document provides a high-level overview of the public API for managing Slang compilation sessions, modules, and compilation requests. It focuses on key abstractions and workflow concepts: compiler sessions, module management, component types, and the compilation request model. Details on specific subsystems such as module loading, program composition, type layout, and reflection are deferred to dedicated child pages.

For comprehensive coverage of the compilation pipeline itself (parsing, semantic analysis, IR generation, optimization, and code generation), refer to [Compiler Architecture](#2). For backend-specific code generation details, see [Target Platforms & Code Generation](#5).

The API is declared primarily in [include/slang.h:1-250]() and implemented in [source/slang/slang.cpp:1-188](), [source/slang/slang-compiler.cpp:1-48](), and related files.

---

## API Architecture Overview

The Slang compilation API is organized around a hierarchical set of core interface types that represent the state and products of compilation. The hierarchy consists of:

- **Global Session Layer:** Represents the global compiler environment and entry point.
- **Session Layer:** Represents a compilation context (a linkage) managing loaded modules and code generation targets.
- **Component Layer:** Represents compilable entities such as modules, entry points, and compositions.

Below is a high-level diagram illustrating this arrangement and the relationships between key interfaces:

```mermaid
%% Diagram: Session and Component Type Hierarchy
graph TB
    subgraph "Global_Layer"
        IGlobalSession["IGlobalSession (include/slang.h)"]
    end
    
    subgraph "Session_Layer"
        ISession["ISession / Linkage (source/slang/slang-compiler.h)"]
        IModule["IModule (source/slang/slang-compiler.h)"]
    end
    
    subgraph "Component_Layer"
        IComponentType["IComponentType (include/slang.h)"]
        IEntryPoint["IEntryPoint (include/slang.h)"]
        ICompositeComponentType["ICompositeComponentType (include/slang.h)"]
    end
    
    subgraph "Compilation_Products"
        IArtifact["IArtifact (compiler-core/slang-artifact-impl.h)"]
        ProgramLayout["ProgramLayout (source/slang/slang-compiler.h)"]
    end
    
    IGlobalSession --> ISession
    ISession --> IModule
    ISession --> IEntryPoint
    
    IComponentType <|-- IModule
    IComponentType <|-- IEntryPoint
    IComponentType <|-- ICompositeComponentType
    
    ICompositeComponentType --> IComponentType
    
    IComponentType --> IArtifact
    IComponentType --> ProgramLayout
```
Sources: [include/slang.h:1-250](), [source/slang/slang-compiler.h:40-58](), [source/slang/slang.cpp:73-74]()

The API interfaces use COM-style reference counting and inheritance from `ISlangUnknown`. Sessions manage loaded modules and requests, while modules and entry points expose component-level interfaces for linking and reflection.

**Typical Workflow:**
1. Create a global compiler session via `spCreateSession()` or the `IGlobalSession` interface.
2. Use the global session to create a compilation session (`ISession` / linkage).
3. Load source modules and standard library modules into the session.
4. Create or discover entry points.
5. Compose multiple components together if needed.
6. Link and generate code for chosen target platforms.

---

## Global Session Management

### IGlobalSession Interface

The `IGlobalSession` interface represents the global state of the Slang compiler instance. It serves as the starting point for all compiler API interactions.

```mermaid
%% Diagram: Global Session Initialization
graph LR
    App["Application"] --> |"spCreateSession"| IGlobalSession["IGlobalSession"]
    IGlobalSession --> |"createSession"| ISession1["ISession"]
    IGlobalSession --> |"loadBuiltinModule"| BuiltinMod["Builtin Module Cache"]
    
    IGlobalSession --> FileSystem["ISlangFileSystem"]
    IGlobalSession --> DownstreamCompilers["IDownstreamCompiler (compiler-core/slang-downstream-compiler.h)"]
```
Sources: [source/slang/slang-compiler.h:45-58](), [source/slang/slang.cpp:57-79]()

The global session:
- Manages initialization and shutdown of global compiler resources.
- Provides creation of new compiler sessions (`ISession`) to host compilation contexts.
- Manages loading of built-in standard library modules.
- Manages filesystem abstractions and any configured downstream compilers (e.g., DXC for DXIL).

It tracks build version information via build tags [source/slang/slang.cpp:57-79](). Diagnostic reporting is channeled through a global sink [source/slang/slang-compiler.h:219-222]().

| Key Method                     | Purpose                                            |
|-------------------------------|---------------------------------------------------|
| `createSession()`              | Creates a new `ISession` compilation context.     |
| `loadBuiltinModule()`          | Loads the standard core/built-in module.          |
| `setDownstreamCompilerPath()` | Configures paths to external compilers like DXC. |
| `checkCompileTargetSupport()` | Checks if a compilation target (e.g. SPIR-V) is supported. |

Sources: [source/slang/slang-compiler.h:45-58](), [source/slang/slang.cpp:57-79]()

### Session Creation and Configuration

A session (`ISession`, concretely `Linkage`) represents a compilation context with its own loaded modules and configured targets [source/slang/slang-compiler.h:142-143]().

- The session maintains loaded modules and manages compilation requests.
- Targets are represented by `TargetRequest` objects describing output format and profile information (e.g., HLSL, SPIRV, CUDA) [source/slang/slang-compiler.h:71-72]().
- Compiler options control aspects such as optimization level, debug info, and language version.

Sessions provide an environment where code can be parsed, specialized, linked, and compiled to various targets in isolation from other sessions.

Sources: [source/slang/slang-compiler.h:41-58](), [source/slang/slang-compiler.h:142-143]()

---

## Component Type Model

### IComponentType Hierarchy

The core concept to represent compilable entities is `IComponentType`. This interface is the common abstraction for:
- **Modules (`IModule`)** — compiled translation units.
- **Entry Points (`IEntryPoint`)** — single shader/function entry points.
- **Composite Components (`ICompositeComponentType`)** — linked/combined programs.

All component types support operations like reflection, specialization, and linking.

| Operation          | Functionality                                               |
|--------------------|-------------------------------------------------------------|
| `getLayout()`      | Returns reflection data as a `ProgramLayout` object [source/slang/slang-compiler.h:68]() |
| `link()`           | Resolves references and prepares the component for codegen  |
| `specialize()`     | Creates a specialized variant with concrete generic parameters |

Component types allow uniform handling of simple or complex compilation results, enabling linking and further composition.

Sources: [source/slang/slang-compiler.h:48-55](), [source/slang/slang-compiler.h:68]()

### Module Loading and Management

Modules (`IModule`) encapsulate compiled units, including source or precompiled `.slang-module` files.

The session maintains loaded module records and supports:
1. **Module Search:** Searching for modules by name and path among search directories.
2. **Module Reuse:** Avoiding redundant module loading via caching [source/slang/slang-compiler.h:202-204]().
3. **Semantic Validation:** Validating module contents using functions like `checkTranslationUnit` [source/slang/slang-compiler.h:202-204]().

Modules form the base for constructing higher-level components like programs or entry points.

Sources: [source/slang/slang-compiler.h:202-218]()

---

## Type Layout and Parameter Binding

### Type Layout System

Type layout defines how data types are represented in memory: size, alignment, and offsets.
- Slang supports multiple `LayoutRules` sets customized for HLSL, std140, std430, CPU memory, etc. [source/slang/slang-type-layout.cpp:194-222]()
- `LayoutSize` represents finite, infinite, or invalid sizes [source/slang/slang-type-layout.h:41-82]().
- `LayoutOffset` tracks valid or invalid offsets.
- Matrix types have layout modes for row-major vs. column-major storage [source/slang/slang-compiler.h:104-108]().

This system ensures consistent packing rules across shader languages and hardware platforms.

Sources: [source/slang/slang-type-layout.cpp:194-222](), [source/slang/slang-type-layout.h:41-300](), [source/slang/slang-compiler.h:99-108]()

### Parameter Binding

Slang implements a robust parameter binding system for allocating resource slots (registers, descriptor indices) during shader compilation.
- The system tracks `UsedRange` objects to detect overlapping resource assignments [source/slang/slang-parameter-binding.cpp:19-52]().
- Slang maps AST types to specific `ShaderParameterKind` such as `Texture`, `SamplerState`, `RawBuffer`, or `StructuredBuffer` based on their resource usage [source/slang/slang-type-layout.cpp:106-190]().
- Binding is performed with semantic checking to ensure resource conflicts are caught and reported.

Sources: [source/slang/slang-parameter-binding.cpp:19-52](), [source/slang/slang-type-layout.cpp:106-190](), [source/slang/slang-reflection-api.cpp:216-245]()

---

## Profile and Target Resolution

During compilation, the effective profile (shader model or language version) is resolved by merging settings from the entry point and the target request.
- The function `getEffectiveProfile` evaluates these inputs and applies target-specific defaults and constraints. For example, SPIR-V targets force GLSL-family profiles; DXIL targets default to shader model 6.0 or 6.3 when whole-program compilation is enabled [source/slang/slang.cpp:81-200]().
- This profile resolution ensures code generation is consistent with target capabilities and user expectations.

Sources: [source/slang/slang.cpp:81-200](), [source/slang/slang-compiler.h:165-178]()

---

## Child Pages

Detailed coverage of subsystems within the Session Management & Compilation API is available in these child pages:

- [Session & Module System](#3.1) — Covers `ISession`, `IModule`, module lifecycle, precompilation, the `GlobalSession`, module discovery, and module serialization.
- [ComponentType & Composition](#3.2) — Explores the `IComponentType` hierarchy, program composition and linking, shader entry points, type conformances, and linking internals.
- [Type Layout System](#3.3) — Details on `TypeLayout`, `LayoutRules` implementations for different targets, size and alignment computation, and matrix layout options.
- [Parameter Binding & Reflection](#3.4) — Discusses parameter binding strategies, resource assignment, reflection APIs (`spReflection*`), JSON serialization of reflection data, and bindless descriptor heaps.
- [Profile & Target Resolution](#3.5) — Examination of the profile system, shader model selection, capability matching, and target resolution logic.
- [Record & Replay System](#3.6) — Infrastructure for API call recording and replay to facilitate debugging and regression testing.

Sources: [source/slang/slang.cpp](), [source/slang/slang-compiler.h](), [include/slang.h]()

---

# Page: Session & Module System

# Session & Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/backwards-compat-for-ir-modules.md](docs/design/backwards-compat-for-ir-modules.md)
- [docs/design/ir-instruction-definition.md](docs/design/ir-instruction-definition.md)
- [docs/design/serialization.md](docs/design/serialization.md)
- [source/core/slang-byte-encode-util.cpp](source/core/slang-byte-encode-util.cpp)
- [source/core/slang-byte-encode-util.h](source/core/slang-byte-encode-util.h)
- [source/slang-record-replay/replay-handlers.cpp](source/slang-record-replay/replay-handlers.cpp)
- [source/slang/slang-global-session.cpp](source/slang/slang-global-session.cpp)
- [source/slang/slang-global-session.h](source/slang/slang-global-session.h)
- [source/slang/slang-serialize-ast.cpp](source/slang/slang-serialize-ast.cpp)
- [source/slang/slang-serialize-container.cpp](source/slang/slang-serialize-container.cpp)
- [source/slang/slang-serialize-container.h](source/slang/slang-serialize-container.h)
- [source/slang/slang-serialize-ir-types.h](source/slang/slang-serialize-ir-types.h)
- [source/slang/slang-serialize-ir.cpp](source/slang/slang-serialize-ir.cpp)
- [source/slang/slang-serialize-ir.h](source/slang/slang-serialize-ir.h)
- [source/slang/slang-serialize-source-loc.cpp](source/slang/slang-serialize-source-loc.cpp)
- [source/slang/slang-serialize-source-loc.h](source/slang/slang-serialize-source-loc.h)
- [source/slang/slang-serialize-types.h](source/slang/slang-serialize-types.h)
- [source/slang/slang-serialize.h](source/slang/slang-serialize.h)
- [source/slang/slang-session.cpp](source/slang/slang-session.cpp)
- [source/slang/slang-session.h](source/slang/slang-session.h)
- [tests/modules/simple-module-debug-info.slang](tests/modules/simple-module-debug-info.slang)
- [tests/modules/simple-module-impl.slang](tests/modules/simple-module-impl.slang)
- [tests/modules/simple-module.slang](tests/modules/simple-module.slang)
- [tests/spirv/debug-line-before-declare.slang](tests/spirv/debug-line-before-declare.slang)
- [tests/spirv/include-debug-function-definition-impl.slang](tests/spirv/include-debug-function-definition-impl.slang)
- [tests/spirv/include-debug-function-definition.slang](tests/spirv/include-debug-function-definition.slang)
- [tools/slang-static-unit-test/unit-test-module-version.cpp](tools/slang-static-unit-test/unit-test-module-version.cpp)
- [tools/slang-unit-test/unit-test-byte-encode.cpp](tools/slang-unit-test/unit-test-byte-encode.cpp)
- [tools/slang-unit-test/unit-test-create-blob.cpp](tools/slang-unit-test/unit-test-create-blob.cpp)
- [tools/slang-unit-test/unit-test-experimental-module-import.cpp](tools/slang-unit-test/unit-test-experimental-module-import.cpp)
- [tools/slang-unit-test/unit-test-load-module-from-source.cpp](tools/slang-unit-test/unit-test-load-module-from-source.cpp)
- [tools/slang-unit-test/unit-test-load-module-name-collision.cpp](tools/slang-unit-test/unit-test-load-module-name-collision.cpp)

</details>



The purpose and scope of this page is to detail the architecture and implementation of Slang's session management, module discovery, loading, precompilation, and serialization systems. It covers core interfaces like `ISession` and `IModule`, the `Linkage` class implementation, global session handling, and the RIFF-based container format used for serializing compiled modules.

Sources: [source/slang/slang-session.h:1-20](), [source/slang/slang-serialize-container.h:1-63]()

## Overview

The Session & Module System consists of three main layers:

1.  **Global Session** (`IGlobalSession`) - A singleton-like factory for creating compilation sessions and managing global state like target capabilities, standard library modules, and built-in linkages [source/slang/slang-global-session.cpp:59-88]().
2.  **Session** (`ISession`, implemented by `Linkage`) - A specific compilation context containing search paths, target platform configurations, compiler options, and a cache of loaded modules [source/slang/slang-session.h:91-105]().
3.  **Modules** (`IModule`, implemented by `Module`) - The unit of compilation and distribution, representing a collection of code that has been parsed and checked.

### Session & Module Entity Map

This diagram bridges the natural language concepts of sessions and modules to the actual code entities and factory functions:

```mermaid
graph TD
    subgraph "Natural Language Space"
        GS_Concept["Global Session"]
        S_Concept["Compilation Session"]
        M_Concept["Code Module"]
    end

    subgraph "Code Entity Space"
        GS_Class["IGlobalSession / GlobalSession"]
        S_Class["ISession / Linkage"]
        M_Class["IModule / Module"]
        
        CreateGS["slang_createGlobalSession()"]
        CreateS["IGlobalSession::createSession()"]
        LoadM["ISession::loadModule()"]
    end

    GS_Concept -.-> GS_Class
    S_Concept -.-> S_Class
    M_Concept -.-> M_Class

    CreateGS --> GS_Class
    GS_Class -->|"createSession()"| S_Class
    S_Class -->|"loadModule()"| M_Class
    
    style GS_Class stroke-dasharray: 5 5
    style S_Class stroke-dasharray: 5 5
    style M_Class stroke-dasharray: 5 5
```

Sources: [source/slang/slang-compiler.h:44-58](), [source/slang/slang-session.cpp:63-127](), [source/slang/slang-session.cpp:28-28]()

---

## Global Session & Builtin Modules

The **Global Session** represents the highest-level compiler runtime context and manages global compiler state:
- The target capability database used across all sessions [source/slang/slang-global-session.cpp:130-131]().
- Access to standard library modules such as the "core" module [source/slang/slang-global-session.cpp:158-167]().
- Loading and caching of precompiled builtin modules, optimizing startup times.

### Builtin Module Loading Logic

The Slang compiler attempts to load builtin modules in a cascading manner:
1. **Disk Cache**: Checks for a precompiled module binary file (`*.slang-module`) in a versioned directory co-located with the Slang shared library under `SLANG_STANDARD_MODULE_DIR_NAME` [source/slang/slang-session.cpp:37-49]().
2. **On-demand Compilation**: As a fallback, the module is compiled from embedded source code or standard library definitions [source/slang/slang-global-session.cpp:97-98]().

Sources: [source/slang/slang-session.cpp:24-52](), [source/slang/slang-global-session.cpp:94-98]()

---

## Session Management (`Linkage` Implementation)

The `Linkage` class is the internal core implementation of the `ISession` interface [source/slang/slang-session.cpp:63-127](). It encapsulates the state needed to perform a shader compilation task, including:
- An `ASTBuilder` for constructing parsed abstract syntax trees [source/slang/slang-session.cpp:63-70]().
- A `SourceManager` managing source code files and macro expansions [source/slang/slang-session.cpp:63-76]().
- Search directories used to resolve `import` directives [source/slang/slang-session.cpp:149-159]().
- A module map caching loaded modules to avoid redundant parsing and checking [source/slang/slang-session.cpp:80-86]().
- Targets describing backend code generation options [source/slang/slang-session.cpp:180-194]().

### Key Responsibilities of `Linkage`
- **Module Loading & Caching**: Maintains a map from module names to loaded `Module` instances [source/slang/slang-session.cpp:80-86]().
- **Target Management**: Supports multiple targets with `CompilerOptionSet` inheritance and profile configurations [source/slang/slang-session.cpp:180-194]().
- **Semantic Reflection Context**: Lazily creates and caches a `SharedSemanticsContext` for reflection querying [source/slang/slang-session.cpp:88-106]().

Sources: [source/slang/slang-session.cpp:63-194](), [source/slang/slang-session.h:91-105]()

---

## Module Discovery and Loading

Modules can be loaded either from source files or from precompiled `.slang-module` binaries via methods on `ISession` / `Linkage` (`loadModule`, `loadModuleFromSource`, `loadModuleFromIRBlob`) [source/slang/slang-session.h:110-122]().

### Module Discovery Flow
1. **Check Cache**: The session checks if the module is already loaded by name and source digest.
2. **Search Filesystem**: If not cached, the session searches configured directories for source files (`*.slang`) or precompiled module files (`*.slang-module`).
3. **Module Parsing or Deserialization**:
   - If source code is found, it is parsed and checked [source/slang/slang-session.h:128-132]().
   - If a precompiled module is found, it is deserialized including IR and AST data [source/slang/slang-serialize-ir.cpp:26-30](), [source/slang/slang-serialize-container.h:33-45]().
4. **Cache Management**: The module is stored in the module cache to prevent inconsistencies.

### Data Flow Diagram of Module Loading

```mermaid
graph TD
    Start["loadModule(moduleName)"] --> CheckCache["Check Module Cache"]
    CheckCache -->|Hit| ReturnModule["Return Cached Module"]
    CheckCache -->|Miss| SearchFS["Search Filesystem via SearchDirectoryList"]
    SearchFS -->|Source File| Parse["Parse & Check to AST"]
    SearchFS -->|Precompiled Module| Deserialize["readSerializedModuleIR()"]
    Parse --> CreateModule["Create & Cache Module Object"]
    Deserialize --> CreateModule
    CreateModule --> ReturnModule
    SearchFS -->|Not Found| Fail["Return Null / Diagnostic"]
```

Sources: [source/slang/slang-session.h:110-137](), [source/slang/slang-serialize-ir.h:26-30](), [source/slang/slang-serialize-container.h:33-45]()

---

## Module Serialization & Precompilation

Slang supports serializing compiled modules into a binary container format (`.slang-module`) based on RIFF chunks for efficient storage and reuse [source/slang/slang-serialize-container.cpp:18-69]().

### Serialization Format & Components
- **Container Chunk** (`kContainerFourCc`): Wraps the entire serialization payload [source/slang/slang-serialize-types.h:125]().
- **Module List** (`kModuleListFourCc`): Contains serialized modules for translation units [source/slang/slang-serialize-container.cpp:50-61]().
- **IR Module Chunk** (`IRModule` / `i r  `): Encodes the SSA-form IR representation using flat instruction tables and fossilized structures [source/slang/slang-serialize-ir.cpp:33-113](), [source/slang/slang-serialize-types.h:114-117]().
- **AST Module Chunk** (`ASTModule` / `ast `): Serializes AST nodes with support for on-demand deserialization [source/slang/slang-serialize-ast.cpp:17-44](), [source/slang/slang-serialize-types.h:105-111]().
- `ModuleEncodingContext`: Manages encoding state, string pools, and RIFF chunk building [source/slang/slang-serialize-container.cpp:18-49]().

### Summary Diagram of Module Serialization

```mermaid
graph LR
    subgraph "Binary Container (RIFF)"
        Container["kContainerFourCc"]
        ModuleList["kModuleListFourCc"]
        Module["kModuleFourCC"]
        IRChunk["IRModule Chunk"]
        ASTChunk["AST Data Chunk"]
    end

    subgraph "Serialization Code"
        EncodeCtx["ModuleEncodingContext"]
        IRWriter["writeSerializedModuleIR()"]
    end

    EncodeCtx -->|"Encodes Container"| Container
    Container --> ModuleList
    ModuleList --> Module
    Module --> IRChunk
    Module --> ASTChunk
    IRWriter --> IRChunk
```

Sources: [source/slang/slang-serialize-container.cpp:18-147](), [source/slang/slang-serialize-ir.cpp:33-113](), [source/slang/slang-serialize-types.h:100-179]()

---

## Module Loading Name Collision Handling

Slang enforces module uniqueness by source content and module name. Re-loading a module with identical name and source returns the cached instance, whereas a name collision with differing source content triggers a diagnostic error [source/slang/slang-session.h:33-66]().

Sources: [source/slang/slang-session.h:33-66](), [tools/slang-unit-test/unit-test-load-module-name-collision.cpp:1-153]()

---

## References by File with Key Line Ranges

| File | Lines | Description |
|-------|--------|-------------|
| source/slang/slang-session.cpp | 1-194 | Implementation of `Linkage` as `ISession`, module caching, standard module path discovery |
| source/slang/slang-session.h | 91-170 | Declaration of `Linkage` class and `ISession` interface methods |
| source/slang/slang-global-session.cpp | 26-132 | `Session` / `IGlobalSession` initialization, built-in module setup |
| source/slang/slang-serialize-container.cpp | 18-147 | Module container serialization, RIFF chunk management |
| source/slang/slang-serialize-ir.cpp | 33-113 | Flat instruction tables and IR serialization structures |
| source/slang/slang-serialize-ast.cpp | 17-60 | AST serialization framework and on-demand deserialization |

Sources: All above files

---

# Page: ComponentType & Composition

# ComponentType & Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/slang-record-replay/proxy/proxy-component-type.h](source/slang-record-replay/proxy/proxy-component-type.h)
- [source/slang/slang-end-to-end-request.cpp](source/slang/slang-end-to-end-request.cpp)
- [source/slang/slang-entry-point.cpp](source/slang/slang-entry-point.cpp)
- [source/slang/slang-entry-point.h](source/slang/slang-entry-point.h)
- [source/slang/slang-linkable-impls.cpp](source/slang/slang-linkable-impls.cpp)
- [source/slang/slang-linkable-impls.h](source/slang/slang-linkable-impls.h)
- [source/slang/slang-linkable.cpp](source/slang/slang-linkable.cpp)
- [source/slang/slang-linkable.h](source/slang/slang-linkable.h)
- [source/slang/slang-module.cpp](source/slang/slang-module.cpp)
- [source/slang/slang-module.h](source/slang/slang-module.h)
- [source/slang/slang-target-program.cpp](source/slang/slang-target-program.cpp)
- [source/slang/slang-target-program.h](source/slang/slang-target-program.h)
- [source/slang/slang-target.cpp](source/slang/slang-target.cpp)
- [tests/cuda/nvrtc-architecture-override.slang](tests/cuda/nvrtc-architecture-override.slang)
- [tests/diagnostics/capability-check-sv-barycentrics.slang](tests/diagnostics/capability-check-sv-barycentrics.slang)
- [tests/diagnostics/command-line/x-arg-trailing-x.slang](tests/diagnostics/command-line/x-arg-trailing-x.slang)
- [tests/diagnostics/container-output-write-failure.slang](tests/diagnostics/container-output-write-failure.slang)
- [tools/slang-unit-test/unit-test-generic-entrypoint.cpp](tools/slang-unit-test/unit-test-generic-entrypoint.cpp)
- [tools/slang-unit-test/unit-test-get-layout-after-error.cpp](tools/slang-unit-test/unit-test-get-layout-after-error.cpp)
- [tools/slang-unit-test/unit-test-get-result-as-file-system-shared-artifact.cpp](tools/slang-unit-test/unit-test-get-result-as-file-system-shared-artifact.cpp)
- [tools/slang-unit-test/unit-test-glsl-compile.cpp](tools/slang-unit-test/unit-test-glsl-compile.cpp)

</details>



## Purpose and Scope

This document provides an in-depth technical overview of the `IComponentType` hierarchy and the composition and linking mechanisms used in Slang. The `IComponentType` abstraction represents units of code (modules, entry points, composites, specialized variants) that can be incrementally composed, specialized, and linked into final executable shader programs. It covers the implementation details in `slang-linkable.cpp` and `slang-linkable-impls.cpp`, including composite component types, entry point management, dependency tracking, and linking strategies.

For related details, see:
- Session & Module System [source/slang/slang-module.h:1-49]() for module loading and session creation.
- Type Layout System [source/slang/slang-target-program.h:45-56]() for type layout computations post-composition.
- Parameter Binding & Reflection [source/slang/slang-module.cpp:45-48]() for reflection and parameter binding.

Sources:
[source/slang/slang-linkable.cpp:1-117](),
[source/slang/slang-module.h:1-49]()

---

## IComponentType Hierarchy

The `IComponentType` interface and its derived interfaces form the backbone of Slang's compositional model for shader program units.

### Interface and Implementation Mapping

Title: Component Type Hierarchy and Interface Mapping

```mermaid
graph TB
    subgraph "Public Interfaces"
        IComponentType["slang::IComponentType (slang.h)"]
        IModule["slang::IModule (slang.h)"]
        IEntryPoint["slang::IEntryPoint (slang.h)"]
        IComponentType2["slang::IComponentType2 (slang.h)"]
        IModulePrecompile["slang::IModulePrecompileService_Experimental (slang.h)"]
    end

    subgraph "Internal Classes"
        ComponentType["Slang::ComponentType (slang-linkable.h)"]
        Module["Slang::Module (slang-module.h)"]
        EntryPoint["Slang::EntryPoint (slang-entry-point.h)"]
        CompositeComponentType["Slang::CompositeComponentType (slang-linkable-impls.h)"]
        SpecializedComponentType["Slang::SpecializedComponentType (slang-linkable-impls.h)"]
    end

    IComponentType --> IModule
    IComponentType --> IEntryPoint
    IComponentType --> IComponentType2

    ComponentType -- "implements" --> IComponentType
    ComponentType -- "implements" --> IComponentType2
    ComponentType -- "implements" --> IModulePrecompile

    Module -- "inherits" --> ComponentType
    EntryPoint -- "inherits" --> ComponentType
    CompositeComponentType -- "inherits" --> ComponentType
    SpecializedComponentType -- "inherits" --> ComponentType

    Module -- "implements" --> IModule
    EntryPoint -- "implements" --> IEntryPoint
```

Sources:
[source/slang/slang-linkable.h:98-102](),
[source/slang/slang-module.h:48-49](),
[source/slang/slang-entry-point.h:38-39]()

### Key Types

| Type Name                  | Code Entity                         | Description                                                                                 |
|----------------------------|-----------------------------------|---------------------------------------------------------------------------------------------|
| **Module**                 | `Slang::Module`                   | Represents a compiled translation unit that gathers multiple Slang source files. Supports AST, IR, and linking features. [source/slang/slang-module.h:17-48]() |
| **EntryPoint**             | `Slang::EntryPoint`               | Encapsulates a specific shader entry point function, including specialized generics and metadata. [source/slang/slang-entry-point.h:38-39]() |
| **CompositeComponentType** | `Slang::CompositeComponentType`   | Aggregates multiple component types to enable program linking and composition of multiple modules and entry points. [source/slang/slang-linkable-impls.h:24-50]() |
| **SpecializedComponentType** | `Slang::SpecializedComponentType` | Wraps another component type specialized with concrete generic arguments or existential substitutions. [source/slang/slang-linkable-impls.h:101-130]() |

Sources:
[source/slang/slang-module.h:17-49](),
[source/slang/slang-entry-point.h:38-39](),
[source/slang/slang-linkable-impls.h:24-130]()

---

## Composition and Linking

### Composition of Component Types

Composition allows multiple `IComponentType` instances to be merged into a single composite, representing a linked program unit with combined entry points and shader parameters.

- The factory function `CompositeComponentType::create` creates a composite from a list of child `ComponentType` objects, returning the single child directly if only one is given. [source/slang/slang-linkable-impls.cpp:14-45]()
- The constructor of `CompositeComponentType` gathers flattened lists of entry points, entry point mangled names, shader parameters, specialization parameters, requirements, module dependencies, and source file dependencies. [source/slang/slang-linkable-impls.cpp:48-101]()

Title: Composite Component Construction Data Flow

```mermaid
graph TD
    A["CompositeComponentType::create()"] --> B["CompositeComponentType Constructor"]

    subgraph AggregationPhase["During Construction"]
        B --> EP["Add child entry points"]
        B --> MN["Add entry point mangled names"]
        B --> MPO["Add entry point name overrides"]
        B --> SP["Concatenate shader parameters"]
        B --> SCP["Concatenate specialization parameters"]
        B --> MD["Add module dependencies"]
        B --> FD["Add file dependencies"]
        B --> RQ["Add requirements unique"]
    end

    EP --> C["CompositeComponentType instance"]
    RQ --> C
    MD --> C
    FD --> C
    SP --> C
    SCP --> C
```

Sources:
[source/slang/slang-linkable-impls.cpp:14-101](),
[source/slang/slang-linkable-impls.h:24-98]()

### Linking Process

- Linking is initiated via `ComponentType::link` and `linkWithOptions`, which produces a linked component representing a fully linked program. [source/slang/slang-linkable.h:152-174]()
- IR-level linking involves combining IR modules from multiple component types, resolving symbols, and ensuring type conformance.
- The process distinguishes between `prelinkIR`, which prepares the IR by linking modules, and the final `linkIR` which performs codegen-ready transformations and optimizations. [source/slang/slang-ir-link.cpp:50-93]()

Sources:
[source/slang/slang-linkable.h:152-174](),
[source/slang/slang-ir-link.cpp:50-93]()

### Specialization

- Specialization converts generic component types into concrete instantiations by applying type arguments or witnesses, producing specialized variants.
- The `SpecializationContext` maintains state during specialization, processing a worklist of IR instructions to enable bottom-up specialization and reuse of already specialized instructions. [source/slang/slang-ir-specialize.cpp:22-71]()

Sources:
[source/slang/slang-linkable-impls.h:101-180](),
[source/slang/slang-ir-specialize.cpp:22-71]()

---

## Dependency Management & Result Handling

### Dependency Tracking

- `ModuleDependencyList` keeps an ordered list of modules a component depends on, recursively adding dependencies of dependent modules first so that the resulting list is topological. [source/slang/slang-linkable.cpp:22-40]()
- `FileDependencyList` tracks unique source files in a component's dependency tree using a hash set. [source/slang/slang-linkable.cpp:60-75]()

Sources:
[source/slang/slang-linkable.cpp:22-75]()

### Compilation Result Management

- Compiled output and intermediate results are stored and managed as `IArtifact` objects. [source/slang/slang-linkable.cpp:134-165]()
- `ComponentType::getResultAsFileSystem` returns a virtual file system containing the compiled code, diagnostics, and source maps for a specific entry point and target. [source/slang/slang-linkable.cpp:167-229]()

Sources:
[source/slang/slang-linkable.cpp:134-229]()

---

## Key Functions and Methods

| Function / Method                            | Purpose                                                   | Location                            |
|---------------------------------------------|-----------------------------------------------------------|-----------------------------------|
| `ComponentType::link`                       | Link a component type into a linked component type         | [source/slang/slang-linkable.h:152-154]() |
| `ComponentType::getLayout`                  | Retrieve reflection info (`ProgramLayout`) for a target    | [source/slang/slang-linkable.cpp:119-132]() |
| `ComponentType::getEntryPointCode`          | Get compiled code for an entry point and a target          | [source/slang/slang-linkable.h:118-122]() |
| `CompositeComponentType::create`            | Compose child components into a composite                   | [source/slang/slang-linkable-impls.cpp:14-45]() |
| `SpecializedComponentType::getBaseComponentType` | Get the original unspecialized component                   | [source/slang/slang-linkable-impls.h:113]() |

Sources:
[source/slang/slang-linkable.h:118-174](),
[source/slang/slang-linkable.cpp:119-132](),
[source/slang/slang-linkable-impls.cpp:14-45](),
[source/slang/slang-linkable-impls.h:113]()

---

## Summary

The Slang `IComponentType` and its hierarchy model the modular units of shader programs, from individual modules or entry points to composites and specialized instantiations. Composition merges these units into aggregate programs, flattening out required entry points, parameters, and dependencies. Linking resolves symbols across these boundaries and produces executable outputs, enabling modular shader program construction and deployment.

Sources:
[source/slang/slang-linkable.h:1-193](),
[source/slang/slang-linkable.cpp:1-229]()

---

# Page: Type Layout System

# Type Layout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/command-line-slangc-reference.md](docs/command-line-slangc-reference.md)
- [include/slang-deprecated.h](include/slang-deprecated.h)
- [include/slang.h](include/slang.h)
- [source/core/slang-type-text-util.cpp](source/core/slang-type-text-util.cpp)
- [source/core/slang-type-text-util.h](source/core/slang-type-text-util.h)
- [source/slang/slang-check-shader.cpp](source/slang/slang-check-shader.cpp)
- [source/slang/slang-compiler-options.cpp](source/slang/slang-compiler-options.cpp)
- [source/slang/slang-compiler-options.h](source/slang/slang-compiler-options.h)
- [source/slang/slang-compiler.cpp](source/slang/slang-compiler.cpp)
- [source/slang/slang-compiler.h](source/slang/slang-compiler.h)
- [source/slang/slang-diagnostics.lua](source/slang/slang-diagnostics.lua)
- [source/slang/slang-hlsl-to-vulkan-layout-options.cpp](source/slang/slang-hlsl-to-vulkan-layout-options.cpp)
- [source/slang/slang-hlsl-to-vulkan-layout-options.h](source/slang/slang-hlsl-to-vulkan-layout-options.h)
- [source/slang/slang-options.cpp](source/slang/slang-options.cpp)
- [source/slang/slang-parameter-binding.cpp](source/slang/slang-parameter-binding.cpp)
- [source/slang/slang-reflection-api.cpp](source/slang/slang-reflection-api.cpp)
- [source/slang/slang-type-layout.cpp](source/slang/slang-type-layout.cpp)
- [source/slang/slang-type-layout.h](source/slang/slang-type-layout.h)
- [source/slang/slang.cpp](source/slang/slang.cpp)
- [tests/bindings/hlsl-to-vulkan-array.hlsl.expected](tests/bindings/hlsl-to-vulkan-array.hlsl.expected)
- [tests/bindings/hlsl-to-vulkan-combined.hlsl.expected](tests/bindings/hlsl-to-vulkan-combined.hlsl.expected)
- [tests/bindings/hlsl-to-vulkan-global.hlsl.expected](tests/bindings/hlsl-to-vulkan-global.hlsl.expected)
- [tests/bindings/hlsl-to-vulkan-shift-implicit.hlsl.expected](tests/bindings/hlsl-to-vulkan-shift-implicit.hlsl.expected)
- [tests/bindings/hlsl-to-vulkan-shift.hlsl](tests/bindings/hlsl-to-vulkan-shift.hlsl)
- [tests/bindings/hlsl-to-vulkan-shift.hlsl.expected](tests/bindings/hlsl-to-vulkan-shift.hlsl.expected)
- [tests/cpp-compiler/c-compile-pass-through-shared-library.c](tests/cpp-compiler/c-compile-pass-through-shared-library.c)
- [tests/cpp-compiler/c-compile-shared-library.c](tests/cpp-compiler/c-compile-shared-library.c)
- [tests/cpp-compiler/cpp-compile-shared-library.cpp](tests/cpp-compiler/cpp-compile-shared-library.cpp)
- [tests/cross-compile/cpp-resource-reflection.slang](tests/cross-compile/cpp-resource-reflection.slang)
- [tests/cross-compile/cpp-resource-reflection.slang.32.expected](tests/cross-compile/cpp-resource-reflection.slang.32.expected)
- [tests/cross-compile/cpp-resource-reflection.slang.64.expected](tests/cross-compile/cpp-resource-reflection.slang.64.expected)
- [tests/cross-compile/cpp-resource.slang](tests/cross-compile/cpp-resource.slang)
- [tests/reflection/binding-gl.hlsl.expected](tests/reflection/binding-gl.hlsl.expected)
- [tests/reflection/binding-push-constant-gl.hlsl.expected](tests/reflection/binding-push-constant-gl.hlsl.expected)
- [tests/reflection/content-var-layout.slang](tests/reflection/content-var-layout.slang)
- [tests/reflection/cross-compile.slang.expected](tests/reflection/cross-compile.slang.expected)
- [tests/reflection/default-space.slang](tests/reflection/default-space.slang)
- [tests/reflection/default-space.slang.expected](tests/reflection/default-space.slang.expected)
- [tests/reflection/explicit-register-space.slang.expected](tests/reflection/explicit-register-space.slang.expected)
- [tests/reflection/parameter-block.slang.1.expected](tests/reflection/parameter-block.slang.1.expected)
- [tests/reflection/parameter-block.slang.2.expected](tests/reflection/parameter-block.slang.2.expected)
- [tests/reflection/parameter-block.slang.expected](tests/reflection/parameter-block.slang.expected)
- [tests/reflection/structured-buffer.slang](tests/reflection/structured-buffer.slang)
- [tests/reflection/thread-group-size.hlsl.expected](tests/reflection/thread-group-size.hlsl.expected)
- [tests/reflection/unbounded-arrays.hlsl.1.expected](tests/reflection/unbounded-arrays.hlsl.1.expected)
- [tests/slang-extension/dynamic-resource-gl.slang.1.expected](tests/slang-extension/dynamic-resource-gl.slang.1.expected)
- [tests/spirv/cmd-arg-debug-info.slang](tests/spirv/cmd-arg-debug-info.slang)
- [tools/slang-static-unit-test/unit-test-downstream-args.cpp](tools/slang-static-unit-test/unit-test-downstream-args.cpp)
- [tools/slang-unit-test/unit-test-content-var-layout-reflection.cpp](tools/slang-unit-test/unit-test-content-var-layout-reflection.cpp)

</details>



## Purpose and Scope

The Type Layout System manages the calculation of memory layouts, resource consumption, and packing rules for types used in Slang shaders across various target platforms and runtime environments. It computes size, alignment, stride, and resource usage per type, which is critical for shader parameter binding, reflection, and cross-API translation.

Key responsibilities include:
- Calculating size, alignment, and stride of data types based on target layout rules.
- Allocating and tracking register and binding resource slots.
- Supporting special types such as unbounded arrays, nested structures, parameter groups, and sequences.
- Implementing target-specific packing semantics (HLSL, std140, std430, CPU, CUDA).
- Exposing layout metadata via the reflection subsystem.
- Handling HLSL-to-Vulkan layout translation options.

Sources: [source/slang/slang-type-layout.cpp:1-13](), [source/slang/slang-type-layout.h:1-15]()

---

## Core Data Structures

### LayoutSize Representation

`LayoutSize` is a lightweight struct that encapsulates type size information capable of representing finite byte counts, infinite sizes (for unbounded arrays), or invalid states. It relies on sentinel raw values (`-1` for infinite, `-2` for invalid) internally.

Key behaviors:
- Arithmetic operations handle infinite and invalid operand propagation.
- Comparison operations use `std::partial_ordering`, treating infinite sizes as greater than any finite value.

```mermaid
graph TB
    LayoutSize["LayoutSize"]
    LayoutSize --> |"raw == s_infiniteValue"| Infinite["Infinite/Unbounded Size"]
    LayoutSize --> |"raw == s_invalidValue"| Invalid["Invalid Size"]
    LayoutSize --> |"raw <= s_maxFiniteValue"| Finite["Finite Size (Bytes)"]

    Operations["Operators"]
    Operations --> Add["Addition: infinite + x = infinite"]
    Operations --> Mul["Multiplication: infinite * nonzero = infinite"]
    Operations --> Div["Division & Subtraction with overflow checks"]
```
Sources: [source/slang/slang-type-layout.h:41-253]()

### Resource Categories

`LayoutResourceKind` enumerates resource and slot categories consumed by types, mapping directly to `SlangParameterCategory`:
- `Uniform`: Uniform buffer bytes.
- `ConstantBuffer`: HLSL constant buffer register slots (`cb`).
- `ShaderResource`: Shader resource view slots (`t`).
- `UnorderedAccess`: Unordered access view slots (`u`).
- `SamplerState`: Sampler state slots (`s`).
- `DescriptorTableSlot`: Vulkan descriptor set slots.
- `RegisterSpace`: HLSL register spaces or Vulkan sets.
- `VaryingInput` / `VaryingOutput`: Shader stage input/output slots.
- `PushConstantBuffer`: Vulkan push constant bytes.

Sources: [source/slang/slang-reflection-api.cpp:216-225](), [source/slang/slang-type-layout.h:19-25]()

---

## Class Hierarchy and Data Flow

- `TypeLayout`: Base class representing the layout of a specific AST/IR `Type*`. Tracks resource usage by kind.
- `VarLayout`: Represents layout information for a variable or field, linking a `DeclRef<Decl>` to a `TypeLayout` and assigned bindings.
- Composite layouts:
  - `StructTypeLayout`: Manages a list of `VarLayout*` fields.
  - `ArrayTypeLayout`: Handles fixed-length arrays.
  - `SequenceTypeLayout`: Handles unbounded or runtime sequences.
  - `ParameterGroupTypeLayout`: Manages constant buffers and parameter blocks.
  - `StructuredBufferTypeLayout`: Handles structured buffers.

Sources: [source/slang/slang-type-layout.h:17-75](), [source/slang/slang-compiler.h:68-73]()

---

## Layout Rules Implementations and Target Packing

Layout rules execute size, alignment, and stride computations. All concrete rules inherit from `SimpleLayoutRulesImpl`.

```mermaid
graph TB
    SimpleLayoutRulesImpl["SimpleLayoutRulesImpl"]
    DefaultLayoutRulesImpl["DefaultLayoutRulesImpl"]
    GLSLBaseLayoutRulesImpl["GLSLBaseLayoutRulesImpl"]
    Std140LayoutRulesImpl["Std140LayoutRulesImpl"]
    HLSLConstantBufferLayoutRulesImpl["HLSLConstantBufferLayoutRulesImpl"]
    CPULayoutRulesImpl["CPULayoutRulesImpl"]
    CUDALayoutRulesImpl["CUDALayoutRulesImpl"]

    SimpleLayoutRulesImpl --> DefaultLayoutRulesImpl
    DefaultLayoutRulesImpl --> GLSLBaseLayoutRulesImpl
    GLSLBaseLayoutRulesImpl --> Std140LayoutRulesImpl
    DefaultLayoutRulesImpl --> HLSLConstantBufferLayoutRulesImpl
    DefaultLayoutRulesImpl --> CPULayoutRulesImpl
    CPULayoutRulesImpl --> CUDALayoutRulesImpl
```
Sources: [source/slang/slang-type-layout.cpp:195-230](), [source/slang/slang-type-layout.h:200-214]()

### Packing Rule Differences

| Rule Set | Bool Size | Array Alignment Behavior | Struct Size Rounding |
|----------|-----------|--------------------------|----------------------|
| `DefaultLayoutRulesImpl` | 4 bytes | Element alignment | None |
| `Std140LayoutRulesImpl` | 4 bytes | Minimum 16-byte alignment | Round up to alignment |
| `HLSLConstantBufferLayoutRulesImpl` | 4 bytes | Minimum 16-byte alignment (no straddle) | None |
| `CPULayoutRulesImpl` | 1 byte | Element alignment | Round up to alignment |
| `CUDALayoutRulesImpl` | 1 byte | Element alignment | Round up to alignment |

Sources: [source/slang/slang-type-layout.cpp:195-230](), [source/slang/slang-type-layout.h:200-214]()

---

## Profile-Driven Defaults and HLSL-to-Vulkan Options

Layout rules are selected based on the effective compilation profile computed via `getEffectiveTargetProfile`. For instance, DXIL targets default to Shader Model 6.0/6.3, while SPIR-V targets default to GLSL profiles.

Cross-compilation from HLSL to Vulkan is supported through `HLSLToVulkanLayoutOptions`, which handles packing rule adjustments, matrix transposition handling, and descriptor set mapping while preserving HLSL semantics.

Sources: [source/slang/slang.cpp:81-193](), [source/slang/slang-compiler.h:168-193](), [source/slang/slang-hlsl-to-vulkan-layout-options.cpp]()

---

## Used Range Management in Parameter Binding

To prevent register and binding slot collisions, `UsedRanges` tracks assigned intervals using `UsedRange` descriptors.

```mermaid
graph TD
    Add["UsedRanges::Add(UsedRange)"] --> ExistingRanges["List<UsedRange> ranges"]
    ExistingRanges --> OverlapCheck["rangesOverlap(UsedRange, UsedRange)"]
    OverlapCheck --> ConflictCheck["existingRange.parameter != newParam"]
    ConflictCheck --> ReportError["Report Parameter Collision"]
    ConflictCheck --> MergeOrSplit["Re-establish Invariant"]
```
Sources: [source/slang/slang-parameter-binding.cpp:19-192]()

---

## Reflection API and Layout Queries

The layout system exposes internal layouts to downstream clients via the reflection API. `SlangReflectionTypeLayout` maps to `TypeLayout*`, and `SlangReflectionVariableLayout` maps to `VarLayout*`. Modifier wrappers such as `ModifiedType` are unwrapped during reflection queries. Functions like `maybeRemapParameterCategory` remap user-queried categories to platform-specific bindings.

Sources: [source/slang/slang-reflection-api.cpp:1-224]()

---

# Page: Parameter Binding & Reflection

# Parameter Binding & Reflection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/reflection-api/README.md](examples/reflection-api/README.md)
- [examples/reflection-api/compute-simple.slang](examples/reflection-api/compute-simple.slang)
- [examples/reflection-api/main.cpp](examples/reflection-api/main.cpp)
- [examples/reflection-api/raster-simple.slang](examples/reflection-api/raster-simple.slang)
- [source/compiler-core/slang-artifact-associated-impl.cpp](source/compiler-core/slang-artifact-associated-impl.cpp)
- [source/compiler-core/slang-artifact-associated-impl.h](source/compiler-core/slang-artifact-associated-impl.h)
- [source/compiler-core/slang-artifact-associated.h](source/compiler-core/slang-artifact-associated.h)
- [source/slang/slang-ir-lower-dynamic-resource-heap.cpp](source/slang/slang-ir-lower-dynamic-resource-heap.cpp)
- [source/slang/slang-ir-metadata.cpp](source/slang/slang-ir-metadata.cpp)
- [source/slang/slang-ir-metadata.h](source/slang/slang-ir-metadata.h)
- [source/slang/slang-reflection-json.cpp](source/slang/slang-reflection-json.cpp)
- [tests/bugs/gh-5372.slang](tests/bugs/gh-5372.slang)
- [tests/diagnostics/attribute-error.slang](tests/diagnostics/attribute-error.slang)
- [tests/language-feature/descriptor-handle/parameter-block-bindless-handles.slang](tests/language-feature/descriptor-handle/parameter-block-bindless-handles.slang)
- [tests/language-feature/descriptor-handle/parameter-block-nested-bindless-handles.slang](tests/language-feature/descriptor-handle/parameter-block-nested-bindless-handles.slang)
- [tests/reflection/attribute.slang](tests/reflection/attribute.slang)
- [tests/reflection/attribute.slang.expected](tests/reflection/attribute.slang.expected)
- [tests/reflection/mesh-thread-group-size.slang](tests/reflection/mesh-thread-group-size.slang)
- [tests/reflection/ptr/ptr-generic.slang.expected](tests/reflection/ptr/ptr-generic.slang.expected)
- [tests/reflection/ptr/ptr-global.slang.expected](tests/reflection/ptr/ptr-global.slang.expected)
- [tests/reflection/ptr/ptr-revisit.slang](tests/reflection/ptr/ptr-revisit.slang)
- [tests/reflection/ptr/ptr-revisit.slang.expected](tests/reflection/ptr/ptr-revisit.slang.expected)
- [tests/reflection/ptr/ptr-self-reference.slang.expected](tests/reflection/ptr/ptr-self-reference.slang.expected)
- [tests/reflection/ptr/ptr-struct.slang.expected](tests/reflection/ptr/ptr-struct.slang.expected)
- [tests/reflection/used-parameters.slang.expected](tests/reflection/used-parameters.slang.expected)
- [tests/spirv/descriptor-heap-space.slang](tests/spirv/descriptor-heap-space.slang)
- [tests/workgraphs/reflection-thread-group-size.slang](tests/workgraphs/reflection-thread-group-size.slang)
- [tools/slang-reflection-test/slang-reflection-test-main.cpp](tools/slang-reflection-test/slang-reflection-test-main.cpp)
- [tools/slang-unit-test/unit-test-parameter-usage-reflection.cpp](tools/slang-unit-test/unit-test-parameter-usage-reflection.cpp)
- [tools/slang-unit-test/unit-test-vtable-stability.cpp](tools/slang-unit-test/unit-test-vtable-stability.cpp)

</details>





## Purpose and Scope

This document details the parameter binding and reflection subsystems within the Slang compiler. Parameter binding is responsible for assigning shader parameters (such as uniforms, textures, buffers, and samplers) to target-specific register locations or binding slots according to platform conventions. Reflection exposes metadata about compiled shader programs in a runtime-accessible manner, enabling applications to query type layouts, parameter bindings, and other information.

For related topics, see:
- [Type Layout System](#3.3) for type layout computation rules.
- [Semantic Analysis & Type Checking](#2.2) for parameter declaration and validation details.

## Overview

Parameter binding occurs after IR generation and prior to code emission, ensuring that all parameters are laid out correctly for the target platform and that resource usage conflicts are avoided. It also generates comprehensive reflection metadata.

### Core Binding Flow

```mermaid
graph TB
    subgraph "Input"
        IR["IR Module<br/>(IRGlobalParam, IRGlobalVar)"]
        Target["TargetRequest<br/>(CodeGenTarget, Profile)"]
    end
    
    subgraph "Parameter Binding"
        Context["ParameterBindingContext"]
        Rules["LayoutRulesImpl<br/>(std140, std430, HLSL, etc.)"]
        UsedRanges["UsedRanges<br/>(Track allocated registers)"]
        Binder["completeBindingsForGlobalScopeLayout"]
    end
    
    subgraph "Output"
        ProgramLayout["ProgramLayout"]
        VarLayout["VarLayout<br/>(ResourceInfo: space, index)"]
        TypeLayout["TypeLayout<br/>(size, alignment, stride)"]
    end
    
    subgraph "Reflection API"
        ReflAPI["SlangReflection*<br/>(spReflection* functions)"]
    end
    
    IR --> Context
    Target --> Context
    Context --> Rules
    Context --> UsedRanges
    Context --> Binder
    Binder --> ProgramLayout
    ProgramLayout --> VarLayout
    VarLayout --> TypeLayout
    ProgramLayout --> ReflAPI
```

Inputs include the IR representing global parameters and the target compilation request. The `ParameterBindingContext` manages the state of allocation with the help of specific `LayoutRulesImpl` implementations (such as std140, std430, or HLSL layouts). As parameters are bound, their associated ranges of registers are tracked using `UsedRanges` to prevent conflicts. The final output is a `ProgramLayout` that includes detailed `VarLayout` and `TypeLayout` metadata, which can be accessed at runtime via the reflection API.

Sources: [source/slang/slang-parameter-binding.cpp:1-200](), [source/slang/slang-type-layout.h:1-100](), [source/slang/slang-reflection-api.cpp:1-50]()

## Resource Kinds and Parameter Categories

Slang handles multiple distinct resource/parameter categories that correspond to different hardware binding spaces or descriptor sets. Each category tracks usage independently.

### Resource Kind Taxonomy

```mermaid
graph LR
    subgraph "Primary Categories"
        Uniform["Uniform<br/>(bytes in constant buffers)"]
        CB["ConstantBuffer<br/>(t-registers)"]
        SR["ShaderResource<br/>(t-registers)"]
        UA["UnorderedAccess<br/>(u-registers)"]
        Sampler["SamplerState<br/>(s-registers)"]
    end
    
    subgraph "Descriptor Scheme"
        DescSlot["DescriptorTableSlot<br/>(Vulkan binding)"]
        Space["RegisterSpace<br/>(Vulkan set)"]
    end
    
    subgraph "Varying Parameters"
        VaryIn["VaryingInput<br/>(stage inputs)"]
        VaryOut["VaryingOutput<br/>(stage outputs)"]
    end
    
    subgraph "Specialization"
        SpecConst["SpecializationConstant<br/>(SPIR-V specialization)"]
        ExistType["ExistentialTypeParam"]
        ExistObj["ExistentialObjectParam"]
    end
    
    subgraph "Target-Specific"
        MetalBuf["MetalBuffer"]
        MetalTex["MetalTexture"]
        MetalArg["MetalArgumentBufferElement"]
    end
```

The categories map to the internal `LayoutResourceKind` enumeration, defining independent binding spaces or types of parameter information. This separation reflects hardware and API conventions for binding various resource types.

Sources: [include/slang.h:242-279](), [source/slang/slang-type-layout.h:242-299]()

### Resource Kind Mapping by Parameter Type

The compiler distinguishes types to assign an appropriate resource kind. The function `_getShaderParameterKindForResourceType` inspects types like `TextureType`, `SamplerStateType`, or `HLSLStructuredBufferType`, returning a `ShaderParameterKind` that drives the binding categorization.

```mermaid
graph TD
    Type["Parameter Type"]
    
    Type --> Struct["struct S {...}"]
    Type --> CBuf["ConstantBuffer<T>"]
    Type --> Tex["Texture2D<T>"]
    Type --> RWTex["RWTexture2D<T>"]
    Type --> SBuf["StructuredBuffer<T>"]
    Type --> RWSBuf["RWStructuredBuffer<T>"]
    Type --> Samp["SamplerState"]
    
    Struct --> Uniform1["LayoutResourceKind::Uniform"]
    CBuf --> CB1["LayoutResourceKind::ConstantBuffer"]
    CBuf --> Uniform2["LayoutResourceKind::Uniform<br/>(element layout)"]
    Tex --> SR1["LayoutResourceKind::ShaderResource"]
    RWTex --> UA1["LayoutResourceKind::UnorderedAccess"]
    SBuf --> SR2["LayoutResourceKind::ShaderResource"]
    RWSBuf --> UA2["LayoutResourceKind::UnorderedAccess"]
    Samp --> Samp1["LayoutResourceKind::SamplerState"]
```

Sources: [source/slang/slang-type-layout.cpp:107-191](), [source/slang/slang-type-layout.cpp:768-799]()

## Parameter Binding Context and Process

### Core Data Structures

Parameter binding logic is encapsulated in the `ParameterBindingContext` and related classes under the `Slang` namespace. The shared context (`SharedParameterBindingContext`) tracks global state during binding including `TargetRequest`, `ProgramLayout`, default layout rules, and used register ranges.

```mermaid
classDiagram
    class SharedParameterBindingContext {
        +TargetRequest* targetRequest
        +ProgramLayout* programLayout
        +LayoutRulesImpl* defaultLayoutRules
        +Dictionary~UInt, UsedRangeSet~ globalSpaceUsedRangeSets
        +UsedRanges usedSpaces
        +UInt defaultSpace
    }
    
    class ParameterBindingContext {
        +SharedParameterBindingContext* shared
        +TypeLayoutContext layoutContext
        +Stage stage
        +EntryPointLayout* entryPointLayout
    }
    
    class UsedRangeSet {
        +UsedRanges usedResourceRanges[kLayoutResourceKindCount]
    }
    
    class UsedRanges {
        +List~UsedRange~ ranges
        +VarLayout* Add(UsedRange range)
        +UInt Allocate(VarLayout* parameter, UInt count)
    }
    
    class UsedRange {
        +VarLayout* parameter
        +UInt begin
        +UInt end
    }
    
    ParameterBindingContext --> SharedParameterBindingContext
    SharedParameterBindingContext --> UsedRangeSet
    UsedRangeSet --> UsedRanges
    UsedRanges --> UsedRange
```

These data structures track which register ranges are allocated and help allocate new register slots respecting explicit user bindings and preventing conflicts.

Sources: [source/slang/slang-parameter-binding.cpp:19-108](), [source/slang/slang-parameter-binding.cpp:373-460]()

### Register Allocation Algorithm

The resource allocation proceeds roughly as follows:

1.  **Explicit Bindings**: For parameters annotated with explicit register bindings (e.g., `register(t3, space1)`), the range is attempted to be claimed directly by calling `UsedRanges::Add()`. The method detects overlaps with existing ranges and reports conflicts if necessary.
2.  **Conflict Detection**: The helper function `rangesOverlap` checks whether two register ranges intersect, ensuring allocated ranges remain disjoint.
3.  **Automatic Allocation**: When no explicit binding is supplied, the allocator scans for the first free range available within the `UsedRanges::ranges` list to assign to the parameter.
4.  **Range Tracking**: The `UsedRanges` holds a sorted list of non-overlapping `UsedRange` entries. Adding a new range merges or extends these intervals while maintaining invariants for efficiency.

```mermaid
flowchart LR
    start("Parameter requires binding") --> checkExplicit{"Has explicit register binding?"}
    checkExplicit -- Yes --> tryAddUsedRange["UsedRanges::Add() attempts to claim range"]
    tryAddUsedRange --> conflict?{"Conflict with existing ranges?"}
    conflict? -- Yes --> error["Issue error diagnostic"]
    conflict? -- No --> done
    checkExplicit -- No --> findFreeRange["Search for first free register range"]
    findFreeRange --> assignRange["Assign register range to parameter"]
    assignRange --> done
    done("Parameter bound successfully")
```

Sources: [source/slang/slang-parameter-binding.cpp:19-215]()

## Type Layout System

### Layout Rules Overview

Different platforms enforce different layout rules: HLSL constant buffers require the "no-straddle" rule, GLSL uses std140 or std430 standards, and CPU code may have simple rules. Slang encodes these as implementations of `LayoutRulesImpl`.

```mermaid
graph TD
    Base["LayoutRulesImpl<br/>(abstract base)"]
    
    SimpleBase["SimpleLayoutRulesImpl"]
    ObjectBase["ObjectLayoutRulesImpl"]
    
    Default["DefaultLayoutRulesImpl<br/>(C-like layout)"]
    
    GLSLBase["GLSLBaseLayoutRulesImpl<br/>(vector alignment basics)"]
    Std430["Std430LayoutRulesImpl"]
    Std140["Std140LayoutRulesImpl<br/>(16-byte struct/array align)"]
    
    HLSLCB["HLSLConstantBufferLayoutRulesImpl<br/>(no-straddle rule on cbuffer)"]
    
    CPU["CPULayoutRulesImpl<br/>(size = alignment)"]
    CUDA["CUDALayoutRulesImpl<br/>(adjusted vector alignment)"]
    Metal["MetalLayoutRulesImpl"]
    
    Base --> SimpleBase
    Base --> ObjectBase
    SimpleBase --> Default
    Default --> GLSLBase
    GLSLBase --> Std430
    GLSLBase --> Std140
    Default --> HLSLCB
    Default --> CPU
    CPU --> CUDA
    CPU --> Metal
```

This class hierarchy allows the binding system to apply target-appropriate memory layout and alignment constraints for types and variables.

Sources: [source/slang/slang-type-layout.cpp:195-250](), [source/slang/slang-type-layout.h:35-253]()

### Metadata Structures: TypeLayout and VarLayout

Key structures store metadata about how types and variables are laid out and bound:

```mermaid
classDiagram
    class TypeLayout {
        +Type* type
        +LayoutRulesImpl* rules
        +List~ResourceInfo~ resourceInfos
        +UInt uniformAlignment
        +ResourceInfo* FindResourceInfo(LayoutResourceKind kind)
    }
    
    class VarLayout {
        +DeclRef~Decl~ varDecl
        +RefPtr~TypeLayout~ typeLayout
        +Stage stage
        +List~ResourceInfo~ resourceInfos
    }
    
    class ResourceInfo {
        +LayoutResourceKind kind
        +UInt space
        +UInt index
    }
    
    VarLayout --> TypeLayout
    VarLayout --> ResourceInfo
    TypeLayout --> ResourceInfo
```

`VarLayout` captures binding information like register space and index for a given variable, while `TypeLayout` stores size, alignment, and type structure info.

`LayoutSize` and `LayoutOffset` assist in representing sizes/offsets, including special states like infinite or invalid sizes.

Sources: [source/slang/slang-type-layout.h:391-701]()

## Reflection API

The reflection API provides runtime-accessible metadata for compiled shader programs, enabling inspection of parameters, types, and layouts. It is exposed via a C-based API prefix `spReflection*`, and can also be serialized/deserialized in JSON format.

### Reflection API Structure and Key Interfaces

```mermaid
graph TB
    subgraph "Entry Points"
        GetProgramLayout["spGetReflection()"]
    end
    
    subgraph "Program Level"
        ProgramRefl["SlangReflection<br/>(ProgramLayout*)"]
        GlobalParams["spReflection_GetGlobalParamsVarLayout"]
        EntryCount["spReflection_getEntryPointCount"]
        EntryPoint["spReflection_getEntryPointByIndex"]
    end
    
    subgraph "Variable Level"
        VarRefl["SlangReflectionVariable<br/>(DeclRef~Decl~)"]
        VarName["spReflectionVariable_GetName"]
        VarType["spReflectionVariable_GetType"]
        VarLayoutRefl["SlangReflectionVariableLayout<br/>(VarLayout*)"]
    end
    
    subgraph "Type Level"
        TypeRefl["SlangReflectionType<br/>(Type*)"]
        TypeKind["spReflectionType_GetKind"]
        TypeLayoutRefl["SlangReflectionTypeLayout<br/>(TypeLayout*)"]
        GetSize["spReflectionTypeLayout_GetSize"]
    end
    
    GetProgramLayout --> ProgramRefl
    ProgramRefl --> EntryPoint
    EntryPoint --> VarRefl
    VarRefl --> VarType
    VarType --> TypeRefl
    VarRefl --> VarLayoutRefl
    TypeRefl --> TypeLayoutRefl
```

This hierarchy lets clients traverse from the program reflection root down to individual entry points, then variables, and finally to detailed type and layout info.

Sources: [examples/reflection-api/main.cpp:174-191](), [source/slang/slang-reflection-api.cpp:28-145](), [source/slang/slang-reflection-api.cpp:1430-1500]()

### JSON Serialization of Reflection Data

Slang can serialize reflection information to JSON for external tools and debugging. The serialization is implemented in `slang-reflection-json.cpp` and includes:

-   Variable info (name, type, decoration).
-   Type layouts and sizes.
-   Binding info including resource kind, register indices, spaces, and counts.

The function `emitReflectionVarInfoJSON` serializes variable metadata, and `emitReflectionTypeLayoutJSON` covers type structures. A helper `emitReflectionSize` converts `LayoutSize` to JSON values, handling special sentinel values like `SLANG_UNBOUNDED_SIZE`.

```cpp
// Simplified for illustrative purposes
void emitReflectionSize(PrettyWriter& writer, size_t size)
{
    size == SLANG_UNBOUNDED_SIZE ? writer << "\"unbounded\""
    : size == SLANG_UNKNOWN_SIZE ? writer << "\"unknown\""
                                 : writer << (uint64_t)size;
}
```

This enables comprehensive export of the reflection state for downstream consumption. The `slang-reflection-test` tool uses `spReflection_ToJson` to output this JSON data.

Sources: [source/slang/slang-reflection-json.cpp:92-97](), [source/slang/slang-reflection-json.cpp:78-89](), [source/slang/slang-reflection-json.cpp:57-231](), [tools/slang-reflection-test/slang-reflection-test-main.cpp:17-25]()

### Attribute Reflection

User-defined attributes on declarations are retrievable via reflection. Internally, attributes are stored as `Attribute*` nodes. Functions like:

-   `getUserAttributeCount(Decl* decl)` count attributes.
-   `getUserAttributeByIndex(Decl* decl, unsigned int index)` access specific attribute instances.

Attributes are wrapped into `SlangReflectionUserAttribute*` for public API use, allowing applications to inspect attributes used in shader code.

Modifier information is preserved through unwrapping layered `ModifiedType` constructs in `convert(Type*)` methods, ensuring reflection exposes accurate type info despite wrappers.

An example of attribute reflection can be seen in `tests/reflection/attribute.slang` and its expected JSON output `tests/reflection/attribute.slang.expected`.

Sources: [source/slang/slang-reflection-api.cpp:29-36](), [source/slang/slang-reflection-api.cpp:46-69](), [source/slang/slang-reflection-api.cpp:174-211](), [tests/reflection/attribute.slang:23-29](), [tests/reflection/attribute.slang.expected:37-44]()

## Metadata and Bindless Descriptor Heaps

The compiler collects metadata about resource usage, including bindless descriptor heaps. This information is crucial for runtime systems to manage descriptor tables and resource bindings efficiently.

### `ShaderBindingRange` for Tracking Resource Usage

The `ShaderBindingRange` struct, defined in [source/compiler-core/slang-artifact-associated-impl.h:99-175](), is used to track ranges of shader bindings. It stores the `category`, `spaceIndex`, `registerIndex`, and `registerCount` for a given resource. This allows for efficient checking of whether a binding is contained within a range, if two ranges intersect, or if they are adjacent.

The `_insertBinding` function in [source/slang/slang-ir-metadata.cpp:94-120]() inserts a single resource binding into a list of `ShaderBindingRange`s, merging adjacent ranges to keep the list compact.

```mermaid
classDiagram
    class ShaderBindingRange {
        +slang::ParameterCategory category
        +UInt spaceIndex
        +UInt registerIndex
        +UInt registerCount
        +bool isInfinite()
        +bool containsBinding(slang::ParameterCategory, UInt, UInt)
        +bool intersectsWith(const ShaderBindingRange&)
        +bool adjacentTo(const ShaderBindingRange&)
        +void mergeWith(const ShaderBindingRange)
        +static bool isUsageTracked(slang::ParameterCategory)
    }
```

Sources: [source/compiler-core/slang-artifact-associated-impl.h:99-175](), [source/slang/slang-ir-metadata.cpp:94-120]()

### Bindless Descriptor Heap Handling

Slang supports bindless descriptor heaps, which are represented by `kIROp_GetDynamicResourceHeap` instructions in the IR. The `lowerDynamicResourceHeap` pass in [source/slang/slang-ir-lower-dynamic-resource-heap.cpp:48-94]() replaces these intrinsics with synthetic global parameters. These parameters are assigned to a reserved bindless space index, which is obtained from the `ProgramLayout` via `getBindlessSpaceIndex`.

The `_isBindlessResourceHeapGlobalParam` and `_instUsesBindlessResourceHeap` functions in [source/slang/slang-ir-metadata.cpp:122-190]() are used to identify global parameters or IR instructions that represent or use a bindless resource heap. This is important for collecting metadata about which resources are part of the bindless heap.

The `lowerUntypedResourceHandleToUInt` pass in [source/slang/slang-ir-lower-dynamic-resource-heap.cpp:96-148]() converts untyped resource handles to `uint` types, simplifying the IR for code generation.

Sources: [source/slang/slang-ir-lower-dynamic-resource-heap.cpp:17-27](), [source/slang/slang-ir-lower-dynamic-resource-heap.cpp:48-94](), [source/slang/slang-ir-lower-dynamic-resource-heap.cpp:96-148](), [source/slang/slang-ir-metadata.cpp:122-190]()

### Parameter Usage Reflection

The `IMetadata::isParameterLocationUsed` API allows querying whether a specific parameter location (category, space, index) is actually used by the compiled shader. This is crucial for optimizing resource allocation and avoiding unnecessary bindings at runtime.

The `unit-test-parameter-usage-reflection.cpp` demonstrates the usage of this API, checking if various texture and constant buffer parameters are marked as used or unused after compilation. For instance, a `Texture2D tex2` within a `ParameterBlock` might be declared but not accessed, leading to `isParameterLocationUsed` returning `false` for its binding location.

```mermaid
graph TD
    A[Shader Source] --> B{Compile and Link}
    B --> C[Get IMetadata]
    C --> D{Call isParameterLocationUsed(category, space, index)}
    D -- Used --> E[Application binds resource]
    D -- Not Used --> F[Application skips binding]
```

Sources: [tools/slang-unit-test/unit-test-parameter-usage-reflection.cpp:16-38](), [tools/slang-unit-test/unit-test-parameter-usage-reflection.cpp:85-108](), [tools/slang-unit-test/unit-test-parameter-usage-reflection.cpp:176-199]()

---

# Summary

This page described the comprehensive mechanism in Slang for parameter binding — associating shader parameters with hardware binding slots — and the reflection API that exposes layout and binding metadata to host applications. It covered the resource kind system, parameter-to-kind mapping, the core binding data structures and allocation algorithm, the various target-specific layout rules, and the reflection API including JSON serialization and attribute querying. It also detailed how metadata is collected for bindless descriptor heaps and how parameter usage can be queried.

These systems enable downstream renderers and tools to query shader parameters dynamically, configure resource bindings consistently, and adapt to diverse target platforms’ requirements.

# Sources
- examples/reflection-api/main.cpp:174-191
- source/compiler-core/slang-artifact-associated-impl.h:99-175
- source/slang/slang-ir-lower-dynamic-resource-heap.cpp:17-27, 48-94, 96-148
- source/slang/slang-ir-metadata.cpp:94-120, 122-190
- source/slang/slang-parameter-binding.cpp:1-215, 350-460
- source/slang/slang-reflection-api.cpp:1-50, 28-145, 174-211, 1430-1500
- source/slang/slang-reflection-json.cpp:57-231, 78-89, 92-97
- source/slang/slang-type-layout.cpp:100-250, 107-191, 768-799
- source/slang/slang-type-layout.h:35-253, 391-701
- tests/reflection/attribute.slang:23-29
- tests/reflection/attribute.slang.expected:37-44
- tools/slang-reflection-test/slang-reflection-test-main.cpp:17-25
- tools/slang-unit-test/unit-test-parameter-usage-reflection.cpp:16-38, 85-108, 176-199

---

# Page: Profile & Target Resolution

# Profile & Target Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/command-line-slangc-reference.md](docs/command-line-slangc-reference.md)
- [include/slang-deprecated.h](include/slang-deprecated.h)
- [include/slang.h](include/slang.h)
- [source/core/slang-type-text-util.cpp](source/core/slang-type-text-util.cpp)
- [source/core/slang-type-text-util.h](source/core/slang-type-text-util.h)
- [source/slang/slang-check-shader.cpp](source/slang/slang-check-shader.cpp)
- [source/slang/slang-compiler-options.cpp](source/slang/slang-compiler-options.cpp)
- [source/slang/slang-compiler-options.h](source/slang/slang-compiler-options.h)
- [source/slang/slang-compiler.cpp](source/slang/slang-compiler.cpp)
- [source/slang/slang-compiler.h](source/slang/slang-compiler.h)
- [source/slang/slang-diagnostics.lua](source/slang/slang-diagnostics.lua)
- [source/slang/slang-options.cpp](source/slang/slang-options.cpp)
- [source/slang/slang-parameter-binding.cpp](source/slang/slang-parameter-binding.cpp)
- [source/slang/slang-profile-defs.h](source/slang/slang-profile-defs.h)
- [source/slang/slang-reflection-api.cpp](source/slang/slang-reflection-api.cpp)
- [source/slang/slang-type-layout.cpp](source/slang/slang-type-layout.cpp)
- [source/slang/slang-type-layout.h](source/slang/slang-type-layout.h)
- [source/slang/slang.cpp](source/slang/slang.cpp)
- [tests/cpu-program/class-com.slang](tests/cpu-program/class-com.slang)
- [tests/cpu-program/class.slang](tests/cpu-program/class.slang)
- [tests/cpu-program/gfx-smoke.slang](tests/cpu-program/gfx-smoke.slang)
- [tests/cpu-program/gfx-smoke.slang.expected](tests/cpu-program/gfx-smoke.slang.expected)
- [tests/cpu-program/pointer-basics.slang](tests/cpu-program/pointer-basics.slang)
- [tests/cpu-program/pointer-deref.slang](tests/cpu-program/pointer-deref.slang)
- [tests/reflection/content-var-layout.slang](tests/reflection/content-var-layout.slang)
- [tests/spirv/cmd-arg-debug-info.slang](tests/spirv/cmd-arg-debug-info.slang)
- [tools/gfx/cuda/cuda-command-encoder.cpp](tools/gfx/cuda/cuda-command-encoder.cpp)
- [tools/gfx/cuda/cuda-command-encoder.h](tools/gfx/cuda/cuda-command-encoder.h)
- [tools/gfx/d3d12/d3d12-command-encoder.cpp](tools/gfx/d3d12/d3d12-command-encoder.cpp)
- [tools/gfx/d3d12/d3d12-command-encoder.h](tools/gfx/d3d12/d3d12-command-encoder.h)
- [tools/gfx/debug-layer/debug-command-encoder.cpp](tools/gfx/debug-layer/debug-command-encoder.cpp)
- [tools/gfx/debug-layer/debug-command-encoder.h](tools/gfx/debug-layer/debug-command-encoder.h)
- [tools/gfx/gfx.slang](tools/gfx/gfx.slang)
- [tools/gfx/vulkan/vk-command-encoder.cpp](tools/gfx/vulkan/vk-command-encoder.cpp)
- [tools/gfx/vulkan/vk-command-encoder.h](tools/gfx/vulkan/vk-command-encoder.h)
- [tools/slang-static-unit-test/unit-test-downstream-args.cpp](tools/slang-static-unit-test/unit-test-downstream-args.cpp)
- [tools/slang-unit-test/unit-test-content-var-layout-reflection.cpp](tools/slang-unit-test/unit-test-content-var-layout-reflection.cpp)

</details>



## Purpose and Scope

The profile and target resolution system in Slang determines the *effective* shader profile used during code generation for a particular entry point and target platform. This process reconciles possibly conflicting profile specifications derived from:

- The entry point function's declared profile (shader stage and version),
- The target code generation request (e.g., HLSL, GLSL, DXIL),
- Compiler options that may specify explicit profiles or influence defaults.

The goal is to compute a single consistent profile that respects all constraints, enabling correct and valid shader model selection and code generation behavior.

This page details the implementation of this system, highlighting key data flows, decision points, and interactions with the capability system and target backend selection.

---

## Profile System Components

Slang models a shader profile as a combination of three core elements: 

- **Language Family** (e.g., HLSL, GLSL, DXIL, Metal),
- **Profile Version** (e.g., Shader Model 5.1, GLSL 450),
- **Pipeline Stage** (e.g., vertex, fragment, compute).

These components are declared and enumerated as macros in the header `slang-profile-defs.h`. These macros are expanded in the preprocessor to generate enumeration constants, mapping tables, and lookup functions.

| Component     | Description                                   | Macro in `slang-profile-defs.h`           | Examples                          |
|---------------|-----------------------------------------------|-------------------------------------------|----------------------------------|
| **Language**  | Shader language or platform family             | `LANGUAGE(TAG, NAME)`                      | `HLSL`, `GLSL`, `SPIRV`, `METAL`|
| **Version**   | Specific version within a family                | `PROFILE_VERSION(TAG, FAMILY)`             | `DX_6_3` (SM 6.3), `GLSL_450`    |
| **Stage**     | Shader pipeline stage                            | `PROFILE_STAGE(TAG, NAME, VAL)`            | `Vertex`, `Fragment`, `Compute`  |

From these base macros, full `Profile` macros are defined which combine a stage, family, and version. For example, `PROFILE(DX_Compute_6_0, cs_6_0, Compute, DX_6_0)` defines a compute shader profile at SM 6.0.

Internally, these profiles correspond to unique `CapabilityAtom` identifiers managed by Slang's capability system, which allows fine-grained control and validation of feature enablement based on profiles and stages.

### Relationship Between Concepts and Code Entities

```mermaid
graph LR
  subgraph Code_Entity_Space
    LANGUAGE["LANGUAGE(TAG, NAME)"]
    VERSION["PROFILE_VERSION(TAG, FAMILY)"]
    STAGE["PROFILE_STAGE(TAG, NAME, VAL)"]
    PROFILE["PROFILE(DX_Compute_6_0, cs_6_0, Compute, DX_6_0)"]
  end

  subgraph Natural_Language_Concepts
    Target["Target Platform"]
    Ver["Version Requirement"]
    StageNL["Pipeline Stage"]
    ProfileNL["Named Profile (e.g. SM 6.0)"]
  end

  Target -.-> LANGUAGE
  Ver -.-> VERSION
  StageNL -.-> STAGE
  ProfileNL -.-> PROFILE
```

Sources: [source/slang/slang-profile-defs.h]()

---

## Effective Profile Resolution

The fundamental logic for computing the effective profile in Slang lives in `source/slang/slang.cpp`, particularly in these functions:

- `getEffectiveTargetProfile(TargetRequest*, CompilerOptionSet&)` [source/slang/slang.cpp:81-157]()
- `getEffectiveTargetProfile(TargetRequest*)` [source/slang/slang.cpp:159-162]()
- `getEffectiveProfile(EntryPoint*, TargetRequest*)` [source/slang/slang.cpp:164-193]()

These functions are responsible for applying *target-format-specific default profiles*, reconciling any discrepancies between the entry point's declared profile and the target's requested profile, and enforcing minimum profile versions based on the pipeline stage.

### Target-Specific Default Profiles

`getEffectiveTargetProfile` extracts the requested profile from a `TargetRequest`'s option set and applies fallback rules depending on the target code generation backend (`CodeGenTarget`) [source/slang/slang.cpp:81-157]():

- **SPIR-V / GLSL**: If the requested profile family is not GLSL, it defaults to GLSL 1.50 (`GLSL_150`) [source/slang/slang.cpp:103-110]().
- **HLSL / DX Bytecode**: Defaults to Shader Model 5.1 (`DX_5_1`) [source/slang/slang.cpp:112-119]().
- **DXIL (Modern DirectX Intermediate Language)**: Requires Shader Model 6.0 or later [source/slang/slang.cpp:121-145]().
  - Special case: when whole-program generation is enabled via `CompilerOptionName::GenerateWholeProgram`, defaults to SM 6.3 to comply with DXC library restrictions [source/slang/slang.cpp:128-134]().
- **Metal**: Defaults to Metal 2.3 [source/slang/slang.cpp:146-154]().

This logic ensures sensible defaults when the user does not explicitly specify a profile for the target.

### Merging Entry Point and Target Profiles

`getEffectiveProfile(EntryPoint*, TargetRequest*)` reconciles profiles for code generation by [source/slang/slang.cpp:164-193]():

1. Taking the **stage** from the entry point profile (shader stage is always authoritative from the entry point since targets may not specify it).
2. Comparing the profile **family** and **version** between the entry point and target [source/slang/slang.cpp:176-185]():
   - If they are from the same family or differ, checking version precedence and target overriding semantics.
3. Returning the computed profile as the *effective* profile for compilation and code emission.

### Data Flow Diagram for Resolution

```mermaid
graph TD
  subgraph Resolution_Flow
    GETP["getEffectiveTargetProfile(TargetRequest*)"]
    GEP["getEffectiveProfile(EntryPoint*, TargetRequest*)"]
    Merge["Merge profiles: family, version"]
    StageUpgrade["Apply stage-specific minimum version"]
  end

  subgraph Inputs
    EP["EntryPoint Profile"]
    TR["TargetRequest Options"]
  end

  TR --> GETP
  GETP --> GEP
  EP --> GEP
  GEP --> Merge
  Merge --> StageUpgrade
  StageUpgrade --> Final["Final Effective Profile"]
```

Sources: [source/slang/slang.cpp:81-193](), [source/slang/slang-compiler.h:165-193]()

---

## Capability System Integration

The profile resolution system integrates tightly with Slang's **capability system**. Profiles, stages, and versions correspond to *capability atoms* which can be combined logically.

- Profiles like `cs_6_0` correspond internally to a set of capability atoms: one for the `Compute` stage, one for the DX/HLSL family, and one for the SM 6.0 version.
- The capability system enables validation of feature support, ensuring that profile constraints properly gate language features and code generation capabilities.
- The result is a capability set representative of all required features implied by the effective profile.

### Semantic Validation with Profiles

Within the compiler, system value semantics (e.g., semantics like `SV_Position`) are validated against the effective profile and usage stage by:

- Checking that the semantic is permitted on the given pipeline stage and direction (input vs output) [source/slang/slang-check-shader.cpp:38-91]().
- Ensuring type compatibility with the expected signature using shape and scalar category checks [source/slang/slang-check-shader.cpp:175-183]().
- These validations ensure semantic correctness across profile boundaries.

Sources: [source/slang/slang-check-shader.cpp:38-91](), [source/slang/slang-check-shader.cpp:175-183]()

---

## Implementation Details

### Profile Resolution Functions

- `getEffectiveTargetProfile(TargetRequest*, CompilerOptionSet&)` reads the target's option set, retrieves the profile, checks if it is valid and explicit, and falls back on global options if unknown. Then it applies defaults based on the target backend (GLSL, DXIL, Metal, etc.) [source/slang/slang.cpp:81-157]().

- `getEffectiveProfile(EntryPoint*, TargetRequest*)` obtains the entry point's declared profile and merges it with the target's effective profile, making version upgrades as required by the shader stage [source/slang/slang.cpp:164-193]().

### Impact on Type Layout and Parameter Binding

The resolved profile determines:

- How base types are laid out in memory, e.g., layout rules for scalars and vectors may vary for certain profiles [source/slang/slang-type-layout.cpp:207-213]().
- Which `SlangParameterCategory` a resource or variable may be assigned, including remapping rules during reflection to align with target capabilities [source/slang/slang-reflection-api.cpp:216-224]().

### Command Line Interface (CLI) Support

The Slang command-line tool `slangc` supports profile selection with the `-profile` option, allowing explicit specification of shader models or stages (e.g., `sm_6_4` or `vs_5_0`) [docs/command-line-slangc-reference.md:188-207]().

Users can append capabilities to profiles using the `+` syntax (e.g., `sm_6_0+raytracing`) to enable additional target-specific features.

Sources: [source/slang/slang.cpp:81-193](), [source/slang/slang-type-layout.cpp:207-213](), [source/slang/slang-reflection-api.cpp:216-224](), [docs/command-line-slangc-reference.md:188-207]()

---

## Summary Diagram: Profile & Target Resolution in Slang

```mermaid
flowchart TB
  User["User Input: EntryPoint Profile, Target Options"]
  CmdLine["-profile, -target CLI options"]
  TargetRequest["TargetRequest::getOptionSet()"]
  EntryPoint["EntryPoint::getProfile()"]
  
  GETP["getEffectiveTargetProfile(TargetRequest*)"]
  GEP["getEffectiveProfile(EntryPoint*, TargetRequest*)"]
  CapabilitySet["CapabilitySet (stage, family, version atoms)"]
  BackendSelect["Choose CodeGen Backend & Shader Model"]
  
  User --> EntryPoint
  User --> CmdLine --> TargetRequest
  TargetRequest --> GETP
  EntryPoint --> GEP
  GETP --> GEP
  GEP --> CapabilitySet
  CapabilitySet --> BackendSelect
```

Sources: [source/slang/slang.cpp:81-193]()

---

# References & Sources

- Profile macros and capability definitions: [source/slang/slang-profile-defs.h]()
- Core profile resolution implementations: [source/slang/slang.cpp:81-193]()
- Compiler header declarations: [source/slang/slang-compiler.h:165-193]()
- Type layout influences: [source/slang/slang-type-layout.cpp:207-213]()
- Reflection API parameter category remapping: [source/slang/slang-reflection-api.cpp:216-224]()
- Semantic checks related to profile: [source/slang/slang-check-shader.cpp:38-91](), [source/slang/slang-check-shader.cpp:175-183]()
- CLI profile option documentation: [docs/command-line-slangc-reference.md:188-207]()

---

# Page: Record & Replay System

# Record & Replay System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/expected-sanitizer-findings.txt](cmake/expected-sanitizer-findings.txt)
- [docs/replays.md](docs/replays.md)
- [source/core/slang-offset-container.cpp](source/core/slang-offset-container.cpp)
- [source/core/slang-offset-container.h](source/core/slang-offset-container.h)
- [source/slang-record-replay/proxy/proxy-base.cpp](source/slang-record-replay/proxy/proxy-base.cpp)
- [source/slang-record-replay/proxy/proxy-base.h](source/slang-record-replay/proxy/proxy-base.h)
- [source/slang-record-replay/proxy/proxy-global-session.h](source/slang-record-replay/proxy/proxy-global-session.h)
- [source/slang-record-replay/proxy/proxy-macros.h](source/slang-record-replay/proxy/proxy-macros.h)
- [source/slang-record-replay/proxy/proxy-session.h](source/slang-record-replay/proxy/proxy-session.h)
- [source/slang-record-replay/replay-context.cpp](source/slang-record-replay/replay-context.cpp)
- [source/slang-record-replay/replay-context.h](source/slang-record-replay/replay-context.h)
- [source/slang-record-replay/replay-stream.cpp](source/slang-record-replay/replay-stream.cpp)
- [source/slang-record-replay/replay-stream.h](source/slang-record-replay/replay-stream.h)
- [source/slang/slang-api.cpp](source/slang/slang-api.cpp)
- [source/slang/slang-repro-validator.cpp](source/slang/slang-repro-validator.cpp)
- [source/slang/slang-repro-validator.h](source/slang/slang-repro-validator.h)
- [source/slang/slang-repro.cpp](source/slang/slang-repro.cpp)
- [source/slang/slang-repro.h](source/slang/slang-repro.h)
- [source/slang/slang-translation-unit.cpp](source/slang/slang-translation-unit.cpp)
- [source/slang/slang-translation-unit.h](source/slang/slang-translation-unit.h)
- [tests/diagnostics/macro-wrong-argument-count.slang](tests/diagnostics/macro-wrong-argument-count.slang)
- [tools/slang-unit-test/scoped-env-var.h](tools/slang-unit-test/scoped-env-var.h)
- [tools/slang-unit-test/unit-test-offset-container.cpp](tools/slang-unit-test/unit-test-offset-container.cpp)
- [tools/slang-unit-test/unit-test-replay-filesystem.cpp](tools/slang-unit-test/unit-test-replay-filesystem.cpp)
- [tools/slang-unit-test/unit-test-replay-handles.cpp](tools/slang-unit-test/unit-test-replay-handles.cpp)
- [tools/slang-unit-test/unit-test-replay-integration.cpp](tools/slang-unit-test/unit-test-replay-integration.cpp)
- [tools/slang-unit-test/unit-test-replay-modes.cpp](tools/slang-unit-test/unit-test-replay-modes.cpp)
- [tools/slang-unit-test/unit-test-replay-playback.cpp](tools/slang-unit-test/unit-test-replay-playback.cpp)
- [tools/slang-unit-test/unit-test-replay-record.cpp](tools/slang-unit-test/unit-test-replay-record.cpp)
- [tools/slang-unit-test/unit-test-replay-serialization.cpp](tools/slang-unit-test/unit-test-replay-serialization.cpp)
- [tools/slang-unit-test/unit-test-replay-shutdown-leak.cpp](tools/slang-unit-test/unit-test-replay-shutdown-leak.cpp)
- [tools/slang-unit-test/unit-test-replay-uninitialized-output.cpp](tools/slang-unit-test/unit-test-replay-uninitialized-output.cpp)
- [tools/slang-unit-test/unit-test-repro-validator.cpp](tools/slang-unit-test/unit-test-repro-validator.cpp)

</details>



The Slang Record & Replay system provides an API call recording and replay infrastructure designed for debugging, regression testing, and capturing reproducible compiler states. It enables intercepting, serializing, and deserializing calls made to Slang compiler interfaces, allowing exact replay of operations for diagnostic purposes `[source/slang-record-replay/replay-context.h:1-20]()`.

This system is essential for reproducing hard-to-catch bugs, non-deterministic behavior, or complex application interactions without relying on the live host environment. It works transparently through proxy objects and records user API requests, handles, and returns into a structured binary stream `[source/slang-record-replay/proxy/proxy-global-session.h:67-151]()`.

---

## System Architecture

The system wraps Slang interface objects behind proxy objects that intercept API method calls. These proxies serialize method invocations—including the function signature, input parameters, output parameters, return values, and returned interface pointers—into a `ReplayStream` in recording mode. Later, the recorded stream can be loaded and replayed to invoke the same calls in the same order and with the same data `[source/slang-record-replay/replay-context.h:8-9](), [source/slang-record-replay/proxy/proxy-macros.h:27-36]()`.

### Main Components and Their Roles

| Component                | Role                                                                                                 |
|-------------------------|----------------------------------------------------------------------------------------------------|
| **SlangRecord namespace** | Core namespace encapsulating recording, replay, handle management, and stream serialization logic `[source/slang-record-replay/replay-context.h:20-21]()` |
| **Proxy Objects**         | Implement Slang interfaces (e.g., `GlobalSessionProxy`) to wrap real objects, intercept calls, and record or replay them `[source/slang-record-replay/proxy/proxy-global-session.h:67-151]()` |
| **ReplayContext**         | Singleton context that manages the current recording/replaying mode, I/O streams, object handle maps, and synchronization `[source/slang-record-replay/replay-context.h:135-141]()` |
| **ReplayStream**          | Low-level binary reader/writer for the serialized call data `[source/slang-record-replay/replay-context.h:8-9]()` |
| **Replay Handlers**       | Registered functions that "play back" recorded calls by invoking matching real API calls `[tools/slang-unit-test/unit-test-replay-playback.cpp:192-200]()` |
| **Repro Capture Utility** | Captures and serializes the full compiler state (source files, compilation options) in a reproducible binary format for debugging or sharing `[source/slang/slang-repro.h:17-22]()` |

### Data Flow in Recording Mode

Intercepted calls flow as follows:

Diagram: Record Mode Call Sequence
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Proxy as "GlobalSessionProxy"
    participant Context as "ReplayContext"
    participant Impl as "GlobalSessionImpl"

    User->>Proxy: "createSession(desc, outSession)"
    Proxy->>Context: "RECORD_CALL()"
    Proxy->>Context: "RECORD_INPUT(desc)"
    Proxy->>Impl: "createSession(desc2, outSession)"
    Impl-->>Proxy: "result, sessionPtr"
    Proxy->>Context: "RECORD_COM_OUTPUT(outSession)"
    Proxy->>Context: "RECORD_RETURN(result)"
    Proxy-->>User: "result"
```
Sources: `[source/slang-record-replay/proxy/proxy-global-session.h:107-116](), [source/slang-record-replay/proxy/proxy-macros.h:27-55]()`

---

## ReplayContext and Operating Modes

At the heart of the system is the `ReplayContext`, a singleton managing recording/replaying state and data `[source/slang-record-replay/replay-context.cpp:142-148]()`. It supports several operating modes (defined by `enum class Mode`) `[source/slang-record-replay/replay-context.h:135-141]()`:

| Mode      | Description                                                                              |
|-----------|------------------------------------------------------------------------------------------|
| `Idle`    | No capture is performed, calls execute normally `[source/slang-record-replay/replay-context.h:137]()` |
| `Record`  | Calls and parameters are serialized into the recording stream `[source/slang-record-replay/replay-context.h:138]()` |
| `Sync`    | Calls are recorded and simultaneously verified byte-for-byte against a reference `[source/slang-record-replay/replay-context.h:139]()` |
| `Playback`| Calls are deserialized from the recording and dispatched to real APIs via replay handlers `[source/slang-record-replay/replay-context.h:140]()` |

Sources: `[source/slang-record-replay/replay-context.h:135-141](), [source/slang-record-replay/replay-context.cpp:142-148]()`

---

## Handle Tracking

The system uses 64-bit `uint64_t` handles to represent object identities. Raw pointers cannot be reliably serialized because addresses differ between processes or runs `[source/slang-record-replay/replay-context.h:51-57]()`.

| Handle Constant            | Meaning                                         |
|---------------------------|-------------------------------------------------|
| `kNullHandle` (0)          | Null pointer `[source/slang-record-replay/replay-context.h:52]()` |
| `kCustomFileSystemHandle` (2)     | User-provided custom file system placeholder `[source/slang-record-replay/replay-context.h:53-54]()` |
| `kDefaultFileSystemHandle` (3)    | OS file system proxy handle `[source/slang-record-replay/replay-context.h:55]()` |
| `kFirstValidHandle` (0x100)  | First handle value for tracked Slang interfaces `[source/slang-record-replay/replay-context.h:57]()` |

Diagram: Handle Mapping Architecture
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        Obj["ISlangUnknown* (Real Object)"]
        Proxy["ProxyBase* (Proxy Object)"]
    end
    
    subgraph "ReplayContextMaps"
        M1["m_objectToHandle : Object -> Handle"]
        M2["m_handleToObject : Handle -> Object"]
        M3["m_proxyToImpl : Proxy -> Impl"]
    end

    Obj --> M1
    M1 --> Handle["uint64_t Handle"]
    Handle --> M2
    M2 --> Obj
    Proxy --> M3
    M3 --> Obj
```
Sources: `[source/slang-record-replay/replay-context.h:51-57](), [source/slang-record-replay/proxy/proxy-global-session.h:67-151]()`

---

## Serialization and Type Safety

The replay stream format uses tagged serialization of values, beginning each value with a `TypeId` enum `[source/slang-record-replay/replay-context.h:171-191]()`. This ensures that only correctly-typed data is deserialized, and mismatches generate explicit exceptions.

Supported `TypeId` values include:
- **Primitive Types:** `Int8`, `Int16`, `Int32`, `Int64`, `UInt8`, `UInt16`, `UInt32`, `UInt64`, `Float32`, `Float64`, `Bool` `[source/slang-record-replay/replay-context.h:172-183]()`
- **Complex Types:** `String`, `Blob`, `Array` `[source/slang-record-replay/replay-context.h:184-186]()`
- **Slang Specific:** `ObjectHandle`, `Null`, `TypeReflectionRef` `[source/slang-record-replay/replay-context.h:187-190]()`

Sources: `[source/slang-record-replay/replay-context.h:171-191](), [source/slang-record-replay/replay-context.cpp:62-103]()`

---

## Proxy Implementation and Lifetime Management

Proxy objects wrap Slang interfaces, forward calls to their real implementation, and record parameters using helper macros (`RECORD_INPUT`, `RECORD_OUTPUT`, `RECORD_RETURN`) `[source/slang-record-replay/proxy/proxy-macros.h:27-141]()`.

Temporary outputs (especially COM blobs like `ISlangBlob*`) are managed via `BlobOutputTempReleaser` and `PREPARE_POINTER_OUTPUT` to ensure resources are correctly reclaimed and avoid memory leaks during playback `[source/slang-record-replay/proxy/proxy-macros.h:77-116]()`.

Sources: `[source/slang-record-replay/proxy/proxy-macros.h:27-141](), [cmake/expected-sanitizer-findings.txt:69-74]()`

---

## Repro Capture System: `.slang-repro` Files

To capture a full, reproducible compiler invocation, including sources and options, Slang uses the `ReproUtil` system `[source/slang/slang-repro.h:17-22]()`. It serializes compiler session states into a RIFF-based `OffsetContainer` with offsets relative to contiguous memory rather than raw pointers, ensuring relocatability `[source/slang/slang-repro.h:5-13]()`.

Diagram: Repro State Structures
```mermaid
classDiagram
    class RequestState {
        +Offset32Array files
        +SlangCompileFlags compileFlags
        +Offset32Array targetRequests
        +Offset32Array translationUnits
    }
    class TargetRequestState {
        +CodeGenTarget target
        +Profile profile
        +Offset32Array outputStates
    }
    class TranslationUnitRequestState {
        +SourceLanguage language
        +Offset32Array sourceFiles
    }
    RequestState *-- TargetRequestState
    RequestState *-- TranslationUnitRequestState
```
Sources: `[source/slang/slang-repro.h:16-180](), [source/core/slang-offset-container.h:1-42]()`

---

## Validation, Testing & Regression Safeguards

The system is tested extensively through unit test suites targeting record/playback, mode transitions, and serialization boundaries:
- **Replay Playback Tests:** Exercises handler registrations and method call playback `[tools/slang-unit-test/unit-test-replay-playback.cpp:141-205]()`.
- **Mode Unit Tests:** Verifies `Idle`, `Record`, `Sync`, and `Playback` state switches `[tools/slang-unit-test/unit-test-replay-modes.cpp:16-182]()`.
- **Integration Tests:** Captures real compiler session calls and validates the exact byte-stream output `[tools/slang-unit-test/unit-test-replay-integration.cpp:70-138]()`.

Sources: `[tools/slang-unit-test/unit-test-replay-playback.cpp:1-205](), [tools/slang-unit-test/unit-test-replay-modes.cpp:1-182](), [tools/slang-unit-test/unit-test-replay-integration.cpp:1-138]()`

---

Diagram: Record and Replay System Components
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserCalls["User Calls API"]
        ProxyLayer["Proxy Objects (GlobalSessionProxy, etc.)"]
        Recording["Recording & Playback Logic (ReplayContext)"]
        BinaryStream["Binary Replay Stream (ReplayStream)"]
        PlaybackHandlers["Replay Handlers (registered functions)"]
        ReproCapture["Repro Capture Utility (.slang-repro files)"]
    end

    subgraph "CodeEntitySpace"
        ProxyBase["ProxyBase<T> class"]
        GlobalSessionProxy["GlobalSessionProxy : ProxyBase<IGlobalSession> [proxy-global-session.h]"]
        ReplayContextClass["ReplayContext singleton class [replay-context.h]"]
        ReplayStreamClass["ReplayStream (binary IO) [replay-context.h]"]
        Macros["Recording macros (RECORD_INPUT, RECORD_CALL, etc.) [proxy-macros.h]"]
        ReproUtilClass["ReproUtil: serialization of compiler state [slang-repro.h]"]
        ReplayHandlersCode["Replay handler functions [unit-test-replay-playback.cpp]"]
    end

    UserCalls --> ProxyLayer
    ProxyLayer -->|Uses| Macros
    ProxyLayer --> GlobalSessionProxy
    ProxyLayer --> ReplayContextClass
    ReplayContextClass --> ReplayStreamClass
    ReplayContextClass --> ProxyBase
    ReplayContextClass --> PlaybackHandlers
    ReplayHandlers --> GlobalSessionProxy
    ProxyLayer --> Recording
    ReplayStreamClass --> BinaryStream
    ReproCapture --> ReproUtilClass
```
Sources: `[source/slang-record-replay/replay-context.h:1-20](), [source/slang-record-replay/proxy/proxy-global-session.h:67-151](), [source/slang/slang-repro.h:17-22]()`

---

# Page: Language Features

# Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user-guide/00-introduction.md](docs/user-guide/00-introduction.md)
- [docs/user-guide/01-get-started.md](docs/user-guide/01-get-started.md)
- [docs/user-guide/02-conventional-features.md](docs/user-guide/02-conventional-features.md)
- [docs/user-guide/03-convenience-features.md](docs/user-guide/03-convenience-features.md)
- [docs/user-guide/04-modules-and-access-control.md](docs/user-guide/04-modules-and-access-control.md)
- [docs/user-guide/05-capabilities.md](docs/user-guide/05-capabilities.md)
- [docs/user-guide/06-interfaces-generics.md](docs/user-guide/06-interfaces-generics.md)
- [docs/user-guide/07-autodiff.md](docs/user-guide/07-autodiff.md)
- [docs/user-guide/08-compiling.md](docs/user-guide/08-compiling.md)
- [docs/user-guide/09-reflection.md](docs/user-guide/09-reflection.md)
- [docs/user-guide/09-targets.md](docs/user-guide/09-targets.md)
- [docs/user-guide/10-link-time-specialization.md](docs/user-guide/10-link-time-specialization.md)
- [docs/user-guide/toc.html](docs/user-guide/toc.html)
- [tools/slang-unit-test/unit-test-function-reflection.cpp](tools/slang-unit-test/unit-test-function-reflection.cpp)

</details>



## Purpose and Scope

This page provides a high-level overview of Slang's advanced language features that extend beyond basic shader programming constructs. These features facilitate enhanced productivity, expressiveness, and cross-platform shader development by enabling modular compilation, type-safe polymorphism, automatic differentiation, and fine-grained capability management.

Slang maintains strong compatibility with HLSL while integrating modern programming paradigms inspired by languages such as Swift, Rust, and C#. The compiler lowers high-level AST constructs into a strictly-typed SSA-form intermediate representation (IR), where many language features are elaborated and optimized before backend code generation.

For deep technical details, see the child pages:
- [Automatic Differentiation](#4.1)
- [Capabilities System](#4.2)
- [Interfaces & Generics](#4.3)
- [Module System & Link-Time Specialization](#4.4)
- [Built-in Types & Meta Programming](#4.5)
- [Neural & Standard Modules](#4.6)

---

## Language Feature Categories

Slang's advanced language features broadly fall into several interrelated categories:

| Category           | Purpose                                   | Key Constructs                         |
|--------------------|-------------------------------------------|--------------------------------------|
| **Type System**    | Polymorphism and type-level computation    | `interface`, `extension`, `associatedtype` |
| **Generics**       | Parameterized types and values              | `GenericDecl`, type and value parameters, `where` constraints |
| **Automatic Differentiation** | First-class support for derivative computations | `[Differentiable]`, `DifferentialPair<T>`, `fwd_diff` and `bwd_diff` operators |
| **Modules**        | Separate compilation and modularity         | `module`, `import`, `export`, access control |
| **Capabilities**   | Target and stage feature gating             | `CapabilityAtom`, `[require(...)]` attributes, `CapabilitySet` |
| **Built-ins and Meta Programming** | Meta-programmed built-in types and intrinsic expansions | `core.meta.slang`, `hlsl.meta.slang`, intrinsic op declarations |
| **Neural and Standard Modules** | Higher-level domain-specific modules       | `ILayer`, `FFLayer`, cooperative matrix/vector acceleration |

Sources: [docs/user-guide/00-introduction.md:1-96](), [docs/user-guide/toc.html:1-94]()

---

## Type System and Interfaces

Slang's type system extends traditional shader types with a rich hierarchy of interfaces enabling generic and modular shader code organization. For detailed mechanics on witness tables, existential types, and dynamic dispatch, see [Interfaces & Generics](#4.3).

### Core Interface Hierarchy

```mermaid
graph TB
    IComparable["IComparable"]
    IArithmetic["IArithmetic"]
    ILogical["ILogical"]
    IRangedValue["IRangedValue"]
    IDefaultInitializable["IDefaultInitializable"]
    
    IArithmetic --> IComparable
    ILogical --> IComparable
    
    BuiltinArith["ScalarTypes"]
    
    BuiltinArith -.conformance.-> IArithmetic
    BuiltinArith -.conformance.-> ILogical
    BuiltinArith -.conformance.-> IRangedValue
    BuiltinArith -.conformance.-> IDefaultInitializable
```

Sources: [source/slang/core.meta.slang:139-175](), [docs/user-guide/06-interfaces-generics.md:10-73]()

### Interface Declaration and Conformance

A Slang `interface` declares required methods and associated types, and concrete types declare conformance through inheritance syntax or `extension` blocks. The compiler checks conformance during semantic analysis via visitors like `SemanticsVisitor` [source/slang/slang-check-decl.cpp:104-114]().

Sources: [source/slang/slang-check-decl.cpp:100-114](), [docs/user-guide/06-interfaces-generics.md:10-73]()

---

## Generics and Specialization

Slang generics enable writing parameterized code with compile-time type and value parameters, constrained by interface conformance. For details on generics lowering and any-value marshalling, see [Interfaces & Generics](#4.3).

### Generic Declaration Structure

```mermaid
graph TB
    GenericDecl["GenericDecl"]
    GenericTypeParam["GenericTypeParamDecl"]
    GenericValueParam["GenericValueParamDecl"]
    InnerDecl["InnerDecl"]
    
    GenericDecl --> GenericTypeParam
    GenericDecl --> GenericValueParam
    GenericDecl --> InnerDecl
```

Sources: [source/slang/slang-check-decl.cpp:169-172](), [docs/user-guide/06-interfaces-generics.md:74-135]()

---

## Automatic Differentiation

Slang offers first-class language and compiler support for automatic differentiation, critical for differentiable rendering and machine learning applications. For forward- and backward-mode specifics, `DifferentialPair<T>`, transcribers, and primal hoisting, see [Automatic Differentiation](#4.1).

Sources: [docs/user-guide/07-autodiff.md:1-89](), [source/slang/core.meta.slang:130-138]()

---

## Module System and Capabilities

### Module Organization and Link-Time Specialization

Slang organizes code into named modules (e.g., `core`, `hlsl`), supporting separate compilation, semantic isolation, and binary serialization in a RIFF-based format. For precompilation, extern/export declarations, and link-time constant/type specialization, see [Module System & Link-Time Specialization](#4.4).

Sources: [docs/user-guide/10-link-time-specialization.md:1-118](), [source/slang/core.meta.slang:1-2]()

### Capabilities System

Capabilities indicate explicitly which features, target platforms, or shader model extensions are required or available during compilation. For capability atoms, `CapabilitySet`, target/stage management, and `slang-capabilities.capdef`, see [Capabilities System](#4.2).

Sources: [source/slang/slang-ir-insts.h:250-260](), [source/slang/hlsl.meta.slang:40-72]()

---

## Built-in Types and Meta Programming

Slang's standard library relies on meta-programming definitions (`core.meta.slang`, `hlsl.meta.slang`) and intrinsic expansions. For details on texture type generation (`slang-core-module-textures.cpp`) and the FIDDLE meta-programming system, see [Built-in Types & Meta Programming](#4.5).

Sources: [source/slang/core.meta.slang:1-200](), [source/slang/hlsl.meta.slang:1-72]()

---

## Neural and Standard Modules

Specialized domain libraries such as the neural standard module (`source/standard-modules/neural/`) provide abstractions like `ILayer`, `FFLayer`, cooperative matrix/vector acceleration, and bindless storage. For details on their build and deployment pipeline, see [Neural & Standard Modules](#4.6).

Sources: [docs/user-guide/toc.html:1-94]()

---

## Cross-Space Reference Diagrams

### 1. Natural Language Features to Slang Code Entities

```mermaid
graph TD
    NLTypeSystem["NaturalLanguageTypeSystem"]
    NLGenerics["NaturalLanguageGenerics"]
    NLAutodiff["NaturalLanguageAutomaticDifferentiation"]
    NLModules["NaturalLanguageModuleSystem"]
    NLCapabilities["NaturalLanguageCapabilities"]

    SlangInterfaces["InterfaceDecl"]
    SlangGenerics["GenericDecl"]
    SlangAutoDiff["DifferentialPair"]
    SlangModules["ModuleDecl"]
    SlangCapabilities["CapabilitySet"]

    NLTypeSystem --> SlangInterfaces
    NLGenerics --> SlangGenerics
    NLAutodiff --> SlangAutoDiff
    NLModules --> SlangModules
    NLCapabilities --> SlangCapabilities
```

Sources: [source/slang/slang-check-decl.cpp:100-123](), [source/slang/slang-ir-insts.h:250-260]()

### 2. Slang Modules and Capabilities to IR Entities

```mermaid
graph LR
    IRModule["IRModule"]
    IRCapabilities["IRRequireCapabilityAtomDecoration"]
    IRInterfaces["WitnessTable"]
    IRGenericDecl["IRGenericDecl"]

    ModuleSystem["ModuleSystem"]
    CapabilitySystem["CapabilitySystem"]
    InterfaceGenerics["InterfaceAndGenerics"]
    AutoDiffSystem["AutoDiffSystem"]

    ModuleSystem --> IRModule
    CapabilitySystem --> IRCapabilities
    InterfaceGenerics --> IRInterfaces
    InterfaceGenerics --> IRGenericDecl
    AutoDiffSystem --> IRModule
    AutoDiffSystem --> IRCapabilities
```

Sources: [source/slang/slang-ir-insts.h:250-260](), [source/slang/slang-lower-to-ir.cpp:11-83]()

---

## Child Pages

- [Automatic Differentiation](#4.1)
- [Capabilities System](#4.2)
- [Interfaces & Generics](#4.3)
- [Module System & Link-Time Specialization](#4.4)
- [Built-in Types & Meta Programming](#4.5)
- [Neural & Standard Modules](#4.6)

---

## Sources

- [source/slang/hlsl.meta.slang:1-72]()
- [source/slang/core.meta.slang:1-200]()
- [source/slang/slang-check-decl.cpp:100-123, 169-172]()
- [source/slang/slang-check-expr.cpp:28-42, 178-185]()
- [source/slang/slang-lower-to-ir.cpp:11-83]()
- [source/slang/slang-ir-insts.h:250-260]()
- [source/slang/slang-parser.cpp:100-105]()
- [docs/user-guide/06-interfaces-generics.md:10-135]()
- [docs/user-guide/07-autodiff.md:1-89]()
- [docs/user-guide/10-link-time-specialization.md:1-118]()

---

# Page: Automatic Differentiation

# Automatic Differentiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/slang/diff.meta.slang](source/slang/diff.meta.slang)
- [source/slang/slang-ir-autodiff-cfg-norm.cpp](source/slang/slang-ir-autodiff-cfg-norm.cpp)
- [source/slang/slang-ir-autodiff-fwd.cpp](source/slang/slang-ir-autodiff-fwd.cpp)
- [source/slang/slang-ir-autodiff-fwd.h](source/slang/slang-ir-autodiff-fwd.h)
- [source/slang/slang-ir-autodiff-primal-hoist.cpp](source/slang/slang-ir-autodiff-primal-hoist.cpp)
- [source/slang/slang-ir-autodiff-primal-hoist.h](source/slang/slang-ir-autodiff-primal-hoist.h)
- [source/slang/slang-ir-autodiff-rev.cpp](source/slang/slang-ir-autodiff-rev.cpp)
- [source/slang/slang-ir-autodiff-rev.h](source/slang/slang-ir-autodiff-rev.h)
- [source/slang/slang-ir-autodiff-transpose.h](source/slang/slang-ir-autodiff-transpose.h)
- [source/slang/slang-ir-autodiff-unzip.cpp](source/slang/slang-ir-autodiff-unzip.cpp)
- [source/slang/slang-ir-autodiff-unzip.h](source/slang/slang-ir-autodiff-unzip.h)
- [source/slang/slang-ir-autodiff.cpp](source/slang/slang-ir-autodiff.cpp)
- [source/slang/slang-ir-autodiff.h](source/slang/slang-ir-autodiff.h)
- [source/slang/slang-ir-check-differentiability.cpp](source/slang/slang-ir-check-differentiability.cpp)
- [source/slang/slang-ir-eliminate-multilevel-break.cpp](source/slang/slang-ir-eliminate-multilevel-break.cpp)
- [source/slang/slang-ir-loop-unroll.cpp](source/slang/slang-ir-loop-unroll.cpp)
- [source/slang/slang-ir-loop-unroll.h](source/slang/slang-ir-loop-unroll.h)
- [source/slang/slang-ir-simplify-cfg.cpp](source/slang/slang-ir-simplify-cfg.cpp)
- [tests/bugs/nested-switch-continue-in-loop.slang](tests/bugs/nested-switch-continue-in-loop.slang)
- [tests/bugs/nested-switch-continue.slang](tests/bugs/nested-switch-continue.slang)
- [tests/bugs/nested-switch-continue.slang.expected.txt](tests/bugs/nested-switch-continue.slang.expected.txt)

</details>



Purpose and scope: This leaf wiki page documents the automatic differentiation (autodiff) subsystem of the Slang shader compiler. It covers forward- and backward-mode automatic differentiation, the representation of `DifferentialPair`, transcribers, `AutoDiffSharedContext`, primal hoisting, differentiability checking, and custom derivative attributes defined in `diff.meta.slang`.

---

## System Overview

The autodiff system transforms Slang Intermediate Representation (IR) programs to compute derivatives automatically. It implements both forward-mode Jacobian-vector products and backward-mode vector-Jacobian products via transcription and IR transformation passes.

### Overall Data Flow

```mermaid
graph TB
    subgraph "Language Features"
        Attr["[Differentiable] attribute\n[source/slang/diff.meta.slang:1]()"]
        FwdOp["fwd_diff(func)"]
        BwdOp["bwd_diff(func)"]
        Pair["DifferentialPair<T>"]
    end
    
    subgraph "Compiler IR Space"
        IRFwd["IRForwardDifferentiate\nkIROp_ForwardDifferentiate\n[source/slang/slang-ir-check-differentiability.cpp:40]()"]
        IRBwd["IRBackwardDifferentiate\nkIROp_BackwardDifferentiate\n[source/slang/slang-ir-check-differentiability.cpp:43]()"]
        PairType["IRDifferentialPairType\nkIROp_DifferentialPairType"]
        
        SharedCtx["AutoDiffSharedContext\n[source/slang/slang-ir-autodiff.h:48]()"]
        FwdTCxt["ForwardDiffTranslationContext\n[source/slang/slang-ir-autodiff-fwd.cpp:110]()"]
        BwdTCxt["BackwardDiffTranslationContext\n[source/slang/slang-ir-autodiff-rev.cpp:182]()"]
    end
    
    Attr --> SharedCtx
    FwdOp --> IRFwd
    BwdOp --> IRBwd
    Pair --> PairType
    
    IRFwd --> FwdTCxt
    IRBwd --> BwdTCxt
```

**Sources:**  
[source/slang/slang-ir-autodiff.h:48-129](),  
[source/slang/slang-ir-autodiff-fwd.cpp:110-147](),  
[source/slang/slang-ir-autodiff-rev.cpp:182-191](),  
[source/slang/slang-ir-check-differentiability.cpp:40-43](),  
[source/slang/diff.meta.slang:1-5]()

---

## Core Architecture & Shared Context

### AutoDiffSharedContext

The `AutoDiffSharedContext` struct is defined in [source/slang/slang-ir-autodiff.h:48-129](). It aggregates references to compiler state, target programs, and core interfaces required during differentiation:

- `differentiableInterfaceType`: Reference to the built-in `IDifferentiable` interface type [source/slang/slang-ir-autodiff.h:58]().
- `forwardDifferentiableInterfaceType` and `backwardDifferentiableInterfaceType`: Generic interfaces for differentiable callables [source/slang/slang-ir-autodiff.h:60-64]().
- `differentialAssocTypeStructKey`: Built-in requirement key for the `Differential` associated type inside `IDifferentiable` [source/slang/slang-ir-autodiff.h:75]().
- `zeroMethodStructKey`, `addMethodStructKey`: Keys used to look up `zero()` and `add()` implementations [source/slang/slang-ir-autodiff.h:82-93]().

**Witness Lookup**  
The function `_lookupWitness` [source/slang/slang-ir-autodiff.h:17-54]() performs interface witness lookups to retrieve associated differential types or methods for a given concrete witness table, interface type, or existential witness.

### DifferentiableTypeConformanceContext

Managed via `DifferentiableTypeConformanceContext` [source/slang/slang-ir-autodiff.h:131-142](), this structure tracks type conformances to `IDifferentiable` and resolves associated differential pair types during IR rewriting.

**Sources:**  
[source/slang/slang-ir-autodiff.cpp:17-90](),  
[source/slang/slang-ir-autodiff.h:48-142]()

---

## Forward-Mode Differentiation

Forward-mode automatic differentiation propagates derivatives alongside primal values, computing Jacobian-vector products.

### ForwardDiffTranslationContext

Managed by `ForwardDiffTranslationContext` [source/slang/slang-ir-autodiff-fwd.cpp:110-147]():
- `instMapD`: A dictionary mapping primal values to their corresponding differential shadow values [source/slang/slang-ir-autodiff-fwd.cpp:114]().
- `cloneEnv`: Cloning environment mapping old to new primal instructions [source/slang/slang-ir-autodiff-fwd.cpp:121]().
- `differentiateFunctionType(...)`: Replaces parameters and return types with their corresponding `DifferentialPair` types [source/slang/slang-ir-autodiff-fwd.cpp:159-180]().

Higher-order differentiation is supported recursively via `maybeAddTypeAnnotationsForHigherOrderDiff` [source/slang/slang-ir-autodiff-fwd.cpp:54-107](), which ensures nested differential types satisfy `IDifferentiable`.

**Sources:**  
[source/slang/slang-ir-autodiff-fwd.cpp:23-180](),  
[source/slang/slang-ir-autodiff-fwd.h:1-18]()

---

## Backward-Mode Differentiation & Differentiability Checking

Backward-mode (reverse-mode) differentiation computes gradients of scalar outputs with respect to multiple inputs by propagating adjoints backward through the control flow graph.

### The Backward Differentiation Pipeline

1. **Preparation:** `prepareFuncForBackwardDiff` performs CFG normalization, forces inlining, single-return conversion, and break elimination [source/slang/slang-ir-autodiff-rev.cpp:128-163]().
2. **Unzipping:** `unzipDiffInsts` [source/slang/slang-ir-autodiff-unzip.h:16]() splits basic blocks containing both primal and differential instructions into distinct primal and differential blocks [source/slang/slang-ir-autodiff-unzip.cpp:35-149]().
3. **Primal Hoisting & Recomputation:** `createPrimalRecomputeBlocks` [source/slang/slang-ir-autodiff-primal-hoist.cpp:72-118]() manages the balance between saving checkpointed values and recomputing pure expressions.
4. **Transposition:** `transposeDiffBlocksInFunc` [source/slang/slang-ir-autodiff-transpose.h:9]() reverses control flow and transposes operations to accumulate gradients.

### Differentiability Checking

The pass `CheckDifferentiabilityPassContext` [source/slang/slang-ir-check-differentiability.cpp:12-30]() inspects call graphs and user annotations (`[Differentiable]`, `[no_diff]`) to verify that operations inside differentiated scopes satisfy differentiability requirements, issuing diagnostics via `DiagnosticSink` when violations occur [source/slang/slang-ir-check-differentiability.cpp:15]().

**Sources:**  
[source/slang/slang-ir-autodiff-rev.cpp:128-163](),  
[source/slang/slang-ir-autodiff-unzip.cpp:35-149](),  
[source/slang/slang-ir-autodiff-primal-hoist.cpp:72-118](),  
[source/slang/slang-ir-autodiff-transpose.h:7-10](),  
[source/slang/slang-ir-check-differentiability.cpp:12-88]()

---

## DifferentialPair and Custom Derivatives (`diff.meta.slang`)

### DifferentialPair<T>

`DifferentialPair<T>` pairs a primal value of type `T` with its differential shadow value. At the IR level, it is represented by `IRDifferentialPairType` (`kIROp_DifferentialPairType`).

### Custom Derivative Attributes

Slang provides attribute specifications in [source/slang/diff.meta.slang]() that allow users to override synthesized derivative generation:

| Attribute | Target | Purpose | Source Citation |
|-----------|--------|---------|-----------------|
| `[ForwardDerivative(function)]` | `FunctionDeclBase` | Attaches a custom forward-mode derivative implementation. | [source/slang/diff.meta.slang:43-44]() |
| `[BackwardDerivative(function)]` | `FunctionDeclBase` | Attaches a custom backward-mode derivative implementation. | [source/slang/diff.meta.slang:82-83]() |
| `[PrimalSubstitute(function)]` | `FunctionDeclBase` | Specifies a substitute primal function to use during differentiation. | [source/slang/diff.meta.slang:131-132]() |
| `[ForwardDerivativeOf(fn)]` | `FunctionDeclBase` | Back-reference attribute declaring a forward derivative. | [source/slang/diff.meta.slang:142-143]() |

**Sources:**  
[source/slang/diff.meta.slang:1-146]()

---

# Summary

The automatic differentiation subsystem in Slang provides a robust infrastructure for transforming shader IR for both forward- and backward-mode differentiation. Through shared contexts (`AutoDiffSharedContext`), translation passes (`ForwardDiffTranslationContext`, `BackwardDiffTranslationContext`), unzipping, primal hoisting, and custom attribute metadata (`diff.meta.slang`), Slang enables seamless differentiable programming.

**Sources:**  
[source/slang/slang-ir-autodiff-fwd.cpp:1-180](),  
[source/slang/diff.meta.slang:1-146](),  
[source/slang/slang-ir-autodiff.cpp:1-196](),  
[source/slang/slang-ir-autodiff-rev.cpp:1-200](),  
[source/slang/slang-ir-autodiff-unzip.cpp:1-196](),  
[source/slang/slang-ir-check-differentiability.cpp:1-216](),  
[source/slang/slang-ir-autodiff-primal-hoist.cpp:1-192](),  
[source/slang/slang-ir-autodiff-transpose.h:1-10](),  
[source/slang/slang-ir-autodiff.h:1-184](),  
[source/slang/slang-ir-autodiff-fwd.h:1-34]()

---

# Page: Capabilities System

# Capabilities System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/core/slang-uint-set.cpp](source/core/slang-uint-set.cpp)
- [source/core/slang-uint-set.h](source/core/slang-uint-set.h)
- [source/slang/slang-capability.cpp](source/slang/slang-capability.cpp)
- [source/slang/slang-capability.h](source/slang/slang-capability.h)
- [source/slang/slang-code-gen.cpp](source/slang/slang-code-gen.cpp)
- [tests/language-feature/capability/profile-implicitly-upgraded.slang](tests/language-feature/capability/profile-implicitly-upgraded.slang)
- [tools/slang-capability-generator/capability-generator-main.cpp](tools/slang-capability-generator/capability-generator-main.cpp)
- [tools/slang-capability-generator/slang-capability-diagnostic-defs.h](tools/slang-capability-generator/slang-capability-diagnostic-defs.h)
- [tools/slang-static-unit-test/unit-test-cuda-sm-capability-mapping.cpp](tools/slang-static-unit-test/unit-test-cuda-sm-capability-mapping.cpp)
- [tools/slang-unit-test/unit-test-capability-generator.cpp](tools/slang-unit-test/unit-test-capability-generator.cpp)

</details>



## Purpose and Scope

The Capabilities System enables Slang to manage and validate feature requirements across diverse compilation targets, shader stages, and platform-specific extensions. It provides a declarative mechanism for specifying which language features, intrinsics, and operations are available on different platforms (HLSL, SPIR-V, Metal, CUDA, etc.) and shader stages (vertex, fragment, compute, etc.).

This system ensures that if a shader uses a feature like `RayQuery`, the compiler can verify the target (e.g., `spirv` or `hlsl`) supports it at the required version level (e.g., `_spirv_1_4` or `sm_6_5`).

## System Overview

The capability system operates both at build-time (via a capability generator tool) and compile-time (via semantic checking and IR passes).

```mermaid
graph TB
    subgraph "BuildTime" ["Build Time (slang-capability-generator)"]
        CapDef["slang-capabilities.capdef"]
        Generator["CapabilityGenerator (capability-generator-main.cpp)"]
        GeneratedH["slang-generated-capability-defs.h"]
        GeneratedImpl["slang-generated-capability-defs-impl.h"]
    end
    
    subgraph "CompileTime" ["Compile Time (slangc / libslang)"]
        Checker["SemanticsVisitor (slang-check-decl.cpp)"]
        CapSet["CapabilitySet (slang-capability.h)"]
        Target["TargetRequest (slang-compiler.h)"]
        Validation["Capability Validation"]
        IRDecor["IRRequireCapabilityAtomDecoration (slang-ir-insts.h)"]
    end
    
    CapDef --> Generator
    Generator --> GeneratedH
    Generator --> GeneratedImpl
    GeneratedH --> CapSet
    GeneratedImpl --> CapSet
    
    Checker --> CapSet
    Target --> CapSet
    CapSet --> Validation
    Validation --> IRDecor
```

Sources: [source/slang/slang-capabilities.capdef:1-12](), [tools/slang-capability-generator/capability-generator-main.cpp:1-22](), [source/slang/slang-ir-insts.h:250-255]()

---

## Capability Atoms

A **capability atom** represents an atomic, indivisible unit of functionality that a target or feature might support or require. These atoms are declared in the file `slang-capabilities.capdef` and grouped into several categories:

| Category    | Examples                                         | Purpose                             |
|-------------|------------------------------------------------|-----------------------------------|
| **Targets** | `hlsl`, `spirv`, `glsl`, `cuda`, `metal`, `wgsl` | Indicate code generation targets. |
| **Stages**  | `vertex`, `fragment`, `compute`, `hull`, `domain` | Represent shader pipeline stages. |
| **Versions**| `_sm_6_0`, `_spirv_1_5`, `_GLSL_400`           | Specify target version levels.    |
| **Extensions** | `SPV_KHR_ray_tracing`, `GL_EXT_mesh_shader` | Represent platform-specific extensions. |

### Capability Atom Flavors

Capability atoms have three distinct flavors, implemented as the enum `CapabilityNameFlavor`:

1. **Concrete**: A feature directly supported by a target. For example, a specific OpenGL extension or a shader model version.
2. **Abstract**: Represents classes of features where multiple concrete implementations may exist. These define *keyholes*—unique categories where only one concrete atom can be selected per keyhole, such as `target` or `stage`.
3. **Alias**: Acts as an alias for a conjunction (AND) of capability atoms. For example, the capability atom `ps_5_1` is an alias for `fragment` *and* `sm_5_1`.

These are defined in `CapabilityNameFlavor` enum in [source/slang/slang-capability.cpp:22-48]() and metadata for each atom is stored in `CapabilityAtomInfo`.

```mermaid
graph LR
    subgraph "NaturalLanguageConcepts" ["Natural Language Concepts"]
        TargetConcept["Target Platform (e.g. spirv, hlsl)"]
        StageConcept["Shader Stage (vertex, fragment)"]
        FeatureConcept["Language Feature / Extension"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        AtomEnum["CapabilityAtom (enum)"]
        NameEnum["CapabilityName (enum)"]
        InfoStruct["CapabilityAtomInfo (struct)"]
        FlavorEnum["CapabilityNameFlavor (enum)"]
    end

    TargetConcept -.->|mapped_to| NameEnum
    StageConcept -.->|mapped_to| NameEnum
    FeatureConcept -.->|mapped_to| AtomEnum
    
    AtomEnum -->|indexed_in| InfoStruct
    NameEnum -->|indexed_in| InfoStruct
    InfoStruct -->|contains| FlavorEnum
```

Sources: [source/slang/slang-capability.cpp:54-70](), [source/slang/slang-capability.h:34-48]()

### Abstract Capabilities and Keyholes

Abstract atoms correspond to *keyholes*, which enforce that only one concrete capability per keyhole exists in a particular conjunction. The rules for keyholes:

- Each conjunction in a capability set can only contain one atom per keyhole (e.g., one shader stage or one target).
- Combining sets with conflicting keyholes via addition (`+`) results in an invalid capability.
- Combining via union (`|`) creates a disjunction of capability sets.

These semantics allow the system to express complex capability requirements as logical combinations of atoms.

---

## Capability Set Representation

The capability system represents feature sets using two main data structures: `CapabilityAtomSet` and `CapabilitySet`.

### CapabilityAtomSet – Conjunction

`CapabilityAtomSet` is a set of compatible, conjunctive atoms. It inherits from `UIntSet` for efficient bitset storage and operations [source/slang/slang-capability.h:60-69]().

- Represents a *single* conjunction (AND) of capability atoms.
- Supports fast union, intersection, and subset checks to verify capability satisfaction.
- Includes logic to *normalize* sets by removing implied atoms (`newSetWithoutImpliedAtoms()`).

### CapabilitySet – Disjunction of Conjunctions (DNF)

`CapabilitySet` is a collection of `CapabilityAtomSet`s that form a disjunction (OR) [source/slang/slang-capability.h:172-185]().

- Represents a Disjunctive Normal Form (DNF): a set of possible conjunctions, any one of which satisfies the requirement.
- Allows expressing complex capabilities like "Requires (hlsl + sm_6_0) OR (spirv + SPV_KHR_ray_tracing)".
- Supports operators to join, merge, union, intersect, subtract capabilities considering keyhole constraints.

### Target and Stage Capability Management

Special interest structures manage capabilities scoped to targets and stages:

- **CapabilityStageSet**: Aggregates the capabilities enabled for a particular shader stage on a target. It contains a stage atom and 0 or more `CapabilityAtomSet`s [source/slang/slang-capability.h:78-103]().
  
- **CapabilityTargetSet**: Maps a target capability atom to a set of `CapabilityStageSet`s, covering all relevant shader stages and extensions used on that target [source/slang/slang-capability.h:107-152]().

These allow fine-grained analysis and merging of capabilities by stage and target.

---

## Build-Time: The Capability Generator Tool

The capability system relies on a bootstrap code-generation step driven by the `slang-capability-generator` tool, implemented in `capability-generator-main.cpp`.

### Role of the Generator Tool

- Parses the `slang-capabilities.capdef` input file, which declares capabilities using an expressive domain-specific language.
- Converts capability definitions, including inheritance, aliases, abstract categories, and canonical representations, into static C++ data structures and enums.
- Emits:
  - `slang-generated-capability-defs.h` (enums and declarations)
  - `slang-generated-capability-defs-impl.h` (definition of static arrays and canonical data)
- Ensures correctness and diagnostics on invalid definitions (e.g., missing external/internal pairings of atoms).

### Generator Workflow Highlights

- **Parsing and Expression Trees**: Capability conjunction and disjunction expressions are handled by building trees of `CapabilityConjunctionExpr` and `CapabilityDisjunctionExpr` [tools/slang-capability-generator/capability-generator-main.cpp:32-41]().
- **Canonicalization**: The tool computes canonical representations of alias atoms by expanding them into the base atoms and extracting shared key atoms. 
- **Documentation Metadata**: Supports header grouping and automatic documentation comments associated with atoms.
- **Diagnostic Support**: Built-in diagnostics allow the generator to detect errors in capability definitions and abort generation. For example, `DIAGNOSTIC(20007, Error, missingExternalInternalAtomPair, ...)` is triggered if an internal `_atom` lacks a corresponding external `atom` [tools/slang-capability-generator/slang-capability-diagnostic-defs.h:87-89](). This ensures that all internal capabilities have a public-facing counterpart for user interaction.

### Header Groupings for Documentation

The generator uses `AutoDocHeaderGroup` enums to group capabilities for documentation, such as *Targets*, *Stages*, *Versions*, *Extensions*, and *Compound* capabilities (combinations).

```mermaid
graph TB
    TextCfg["slang-capabilities.capdef (Capability Definitions)"] --> Parse["CapabilityGenerator parsing"]
    Parse --> Canonicalize["Canonicalization & Validation"]
    Canonicalize --> CodeGen["Generate C++ Source"]
    CodeGen --> GenHeader["slang-generated-capability-defs.h"]
    CodeGen --> GenImpl["slang-generated-capability-defs-impl.h"]
```

Sources: [tools/slang-capability-generator/capability-generator-main.cpp:1-211](), [tools/slang-capability-generator/slang-capability-diagnostic-defs.h:1-90]()

---

## Runtime Capability Management and Feature Gating

### Checking Capability Requirements at Compile Time

The compiler models requirements as capability sets attached to declarations or IR instructions. Checking whether a target can run a function or utilize a feature involves verifying that the target's capability set is a superset of the feature's required `CapabilitySet`.

This check returns one of:

| Result                              | Description                                      |
|-----------------------------------|------------------------------------------------|
| `AvailableIsASuperSetToRequired`  | The target has all required capabilities.      |
| `AvailableIsNotASuperSetToRequired` | Missing some required capabilities.            |
| `RequiredIsMissingAbstractAtoms`  | Target set lacks necessary abstract atoms (keyholes); only with strict option.|

These are defined as `CheckCapabilityRequirementResult` in [source/slang/slang-capability.h:160-170]().

### Capability Gating in Language Features

Capabilities gate language features via metadata annotations in the core standard modules. For example, in `hlsl.meta.slang`:

- `Std140DataLayout` requires a `spirv` or `glsl` capability.  
- `ByteAddressBuffer` requires the `byteaddressbuffer` capability atom.
- Structured buffers must only be used with targets that support them (e.g., not supported on all backends).

These requirements use the `[require(...)]` attribute mechanism checked during semantic analysis by `SemanticsVisitor` [source/slang/slang-check-decl.cpp:151-153]().

---

## Capability Tracking in the IR

At IR level, requirements are encoded using decorations to guide code generation and optimization:

- **IRCapabilitySet**: A decoration that records the sets of capabilities linked to an IR instruction or function [source/slang/slang-ir-insts.h:27-32]().
- **IRRequireCapabilityAtomDecoration**: Denotes that an IR entity requires a specific capability atom [source/slang/slang-ir-insts.h:250-255]().
- **IRTargetSpecificDecoration**: Marks IR with target-specific capabilities for selective emitting [source/slang/slang-ir-insts.h:76-83]().
- **IRIntrinsicOpDecoration**: Associates an IR instruction with an intrinsic opcode for backend emission [source/slang/slang-ir-insts.h:138-143]().

These decorations provide a uniform mechanism to propagate capability constraints deep into the compilation pipeline.

---

## Key Functions and Data Structures

| Entity                          | Location                                     | Description                                                                                       |
|--------------------------------|----------------------------------------------|---------------------------------------------------------------------------------------------------|
| `CapabilityAtom`                | [source/slang/slang-generated-capability-defs.h:1-1]()   | Enum representing each atomic capability.                                                        |
| `CapabilityName`                | [source/slang/slang-generated-capability-defs.h:1-1]()   | Enum including aliases and abstract names, corresponds to source-level names.                     |
| `CapabilityAtomInfo`            | [source/slang/slang-capability.cpp:54-70]() | Metadata struct holding atom name, flavor, rank, and canonical representation.                    |
| `CapabilitySet`                 | [source/slang/slang-capability.h:172-185]() | Primary runtime class representing sets of capabilities as DNF.                                   |
| `CapabilityAtomSet`             | [source/slang/slang-capability.h:60-70]()   | Represents a conjunction of capability atoms; extends efficient bitset implementation.            |
| `isCapabilityDerivedFrom`       | [source/slang/slang-capability.cpp:207-222]() | Checks inheritance or implication relations between atoms.                                       |
| `findCapabilityName`            | [source/slang/slang-capability.cpp:163-169]() | Lookup from string to `CapabilityName`.                                                          |
| `diagnoseCapabilityErrors`      | [source/slang/slang-check-impl.h:18-28]()       | Emits capability-related diagnostic messages during compilation.                                  |
| `CapabilityGenerator`           | [tools/slang-capability-generator/capability-generator-main.cpp:1-211]() | Tool for generating capability enum and metadata source from `.capdef` files.                     |
| `CapabilityStageSet`            | [source/slang/slang-capability.h:77-103]()  | Aggregates capabilities for a single shader stage on a specific target.                           |
| `CapabilityTargetSet`           | [source/slang/slang-capability.h:107-152]() | Holds all stage capability sets for a particular target.                                         |

---

## Additional Details

- The system's core bitset mechanics are built on top of `UIntSet`, a specialized data structure designed for efficient storage and operations on sets of unsigned integers ([source/core/slang-uint-set.h:1-206](), [source/core/slang-uint-set.cpp:1-213]()).
- Capability atoms for different targets (e.g., CUDA `sm_` versions, SPIR-V versions, Metal versions) have helper functions that identify and discriminate their family [source/slang/slang-capability.cpp:86-212](). For instance, `getCUDASMVersionForAtom` maps `_cuda_sm_X_Y` atoms to `SemanticVersion` objects, which is validated by unit tests to prevent discrepancies between atom names and their mapped versions [source/slang/slang-capability.cpp:86-115](), [tools/slang-static-unit-test/unit-test-cuda-sm-capability-mapping.cpp:18-65]().

---

# Summary

The Slang Capabilities System is a comprehensive framework to declaratively specify and check which platform, shader stages, extensions, and feature versions are enabled or required by code. It is tightly integrated with both build-time tooling and runtime compiler semantics, enabling robust feature gating and targeted code emission.

---

Sources:  
[source/slang/slang-capability.cpp:1-215](), [source/slang/slang-capability.h:1-174](), [tools/slang-capability-generator/capability-generator-main.cpp:1-211](), [tools/slang-capability-generator/slang-capability-diagnostic-defs.h:1-90](), [source/slang/slang-ir-insts.h:27-143](), [source/slang/slang-check-decl.cpp:151-153](), [source/slang/hlsl.meta.slang:40-160](), [source/slang/slang-check-impl.h:18-28](), [source/core/slang-uint-set.h:1-206](), [source/core/slang-uint-set.cpp:1-213](), [tools/slang-static-unit-test/unit-test-cuda-sm-capability-mapping.cpp:18-65]()

---

# Page: Interfaces & Generics

# Interfaces & Generics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/slang/slang-ir-any-value-marshalling.cpp](source/slang/slang-ir-any-value-marshalling.cpp)
- [source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp](source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp)
- [source/slang/slang-ir-lower-dynamic-dispatch-insts.h](source/slang/slang-ir-lower-dynamic-dispatch-insts.h)
- [source/slang/slang-ir-optix-entry-point-uniforms.cpp](source/slang/slang-ir-optix-entry-point-uniforms.cpp)
- [source/slang/slang-ir-typeflow-specialize.cpp](source/slang/slang-ir-typeflow-specialize.cpp)
- [tests/autodiff/interface-param-loop-backward.slang](tests/autodiff/interface-param-loop-backward.slang)
- [tests/diagnostics/no-type-conformance-helper-dispatch.slang](tests/diagnostics/no-type-conformance-helper-dispatch.slang)
- [tests/diagnostics/no-type-conformance-nested-interface.slang](tests/diagnostics/no-type-conformance-nested-interface.slang)
- [tests/language-feature/dynamic-dispatch/assoc-types.slang](tests/language-feature/dynamic-dispatch/assoc-types.slang)
- [tests/language-feature/dynamic-dispatch/buffer-address-ref.slang](tests/language-feature/dynamic-dispatch/buffer-address-ref.slang)
- [tests/language-feature/dynamic-dispatch/dependent-assoc-types-1.slang](tests/language-feature/dynamic-dispatch/dependent-assoc-types-1.slang)
- [tests/language-feature/dynamic-dispatch/dependent-assoc-types-2.slang](tests/language-feature/dynamic-dispatch/dependent-assoc-types-2.slang)
- [tests/language-feature/dynamic-dispatch/derived-interface.slang](tests/language-feature/dynamic-dispatch/derived-interface.slang)
- [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-in-struct.slang](tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-in-struct.slang)
- [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-param.slang](tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-param.slang)
- [tests/language-feature/dynamic-dispatch/diagnose-entry-point-multi-interface-param.slang](tests/language-feature/dynamic-dispatch/diagnose-entry-point-multi-interface-param.slang)
- [tests/language-feature/dynamic-dispatch/diagnose-interface-upcast.slang](tests/language-feature/dynamic-dispatch/diagnose-interface-upcast.slang)
- [tests/language-feature/dynamic-dispatch/entry-point-interface-param.slang](tests/language-feature/dynamic-dispatch/entry-point-interface-param.slang)
- [tests/language-feature/dynamic-dispatch/interface-ptr-deref-via-buffer-address.slang](tests/language-feature/dynamic-dispatch/interface-ptr-deref-via-buffer-address.slang)
- [tests/language-feature/dynamic-dispatch/interface-to-interface-upcast.slang](tests/language-feature/dynamic-dispatch/interface-to-interface-upcast.slang)
- [tests/language-feature/dynamic-dispatch/nested-existential-in-buffer.slang](tests/language-feature/dynamic-dispatch/nested-existential-in-buffer.slang)
- [tests/wgsl/switch-case.slang](tests/wgsl/switch-case.slang)

</details>



## Purpose and Scope

This document covers Slang's implementation of interfaces and generics, focusing on how interface definitions, witness tables, generic functions and type constraints are represented and lowered in the compiler IR. It details the handling of existential types, dynamic dispatch mechanisms, and the any-value marshalling technique used for value abstraction. The goal is to provide a comprehensive technical understanding of the data flow, key classes/functions, and the lowering transformations employed by the Slang compiler to support interface and generic constructs.

---

## Interface Declarations

### Overview

Interfaces in Slang specify contracts: sets of method requirements and associated types that conforming types must implement. Interfaces enable polymorphic code by allowing variables to hold any type that satisfies the interface constraints. At the IR level, interfaces are recognized by methods and associated types declarations, and the compiler synthesizes witness tables to resolve dynamic dispatch calls.

---

### Key Semantic Entities

- **InterfaceDecl**: Represents an interface definition with required methods and associated types.
- **Method Requirements (FuncDecl)**: Method prototypes or definitions the interface expects conforming types to implement.
- **Associated types**: Types abstracted within interfaces to express relationships; resolved during semantic analysis.
- **Inheritance**: Interface inheritance links to base interfaces.
- **ThisTypeDecl**: The special `This` type within interface scopes referring to the concrete implementing type.

The compiler classifies interface declarations under a specific nesting category during semantic checks and validates interface member declarations accordingly [source/slang/slang-check-decl.cpp:44-111]().

```mermaid
graph TB
    subgraph AST_Entities
        InterfaceDecl["InterfaceDecl"]
        MethodDecl["Method Requirements (FuncDecl)"]
        AssocTypeDecl["AssociatedTypeDecl"]
        InheritanceDecl["InheritanceDecl"]
        ThisTypeDecl["ThisTypeDecl"]
    end

    subgraph SemanticRelations
        InterfaceDecl --> MethodDecl
        InterfaceDecl --> AssocTypeDecl
        InterfaceDecl --> InheritanceDecl
        InterfaceDecl --> ThisTypeDecl
        
        MethodDecl --> BuiltinRequirements["BuiltinRequirementModifier?"]
        MethodDecl --> UserBodies["User-defined Implementations (optional)"]
    end
```

Sources:
- [source/slang/slang-check-decl.cpp:44-111]()

---

### Associated Types

Associated types declared inside interfaces abstract over concrete subtypes related to a conforming type. During semantic analysis, these associated types are resolved through a lookup mechanism allowing generic code to use `T.Assoc` without knowing the concrete type until specialization or dynamic dispatch.

The lowering of associated types to existential and witness table forms uses `ExtractExistentialType` and related IR constructs to maintain safety and correctness when the concrete implementation is not yet known [source/slang/slang-check-expr.cpp:159-176]().

Sources:
- [source/slang/slang-check-expr.cpp:159-176]()

---

### Built-in Interfaces

Slang core standard modules define primitive interfaces modeling arithmetic, logical operations, comparability, buffer layouts, and other fundamental concepts, forming the foundation for extensible type behaviors [source/slang/core.meta.slang:99-193](), [source/slang/hlsl.meta.slang:24-61]().

Sources:
- [source/slang/core.meta.slang:99-193]()
- [source/slang/hlsl.meta.slang:24-61]()

---

## Generic Programming

### Generic Parameters and Constraints

Generics enable writing polymorphic code parameterized over types or values with constraints ensuring correctness. Slang supports:

- **Generic Type Parameters** (e.g., `T` in `struct Foo<T>`).
- **Generic Value Parameters** (e.g., `int N` in `struct Foo<N>`).
- **Type Constraints** via `where` clauses or inline syntax to express interface conformance or value relations.
- **Variadic generic parameters** (type/value packs) with special constraints like `NonEmptyPackConstraintDecl`.

```mermaid
graph LR
    subgraph GenericDeclaration
        GenericDecl["GenericDecl"]
        TypeParamDecl["GenericTypeParamDecl"]
ValueParamDecl["GenericValueParamDecl"]
        ConstraintDecl["GenericTypeConstraintDecl"]
        TypePackDecl["GenericTypePackParamDecl"]
        InnerDecl["Inner Decls (Func, Struct, etc.)"]
    end

    GenericDecl --> TypeParamDecl
    GenericDecl --> ValueParamDecl
    GenericDecl --> ConstraintDecl
    GenericDecl --> TypePackDecl
    GenericDecl --> InnerDecl
    ConstraintDecl --> TypeParamDecl
```

Semantic checks validate arities, these parameters, and constraints during overload resolution and generic applications [source/slang/slang-check-overload.cpp:72-105]().

Sources:
- [source/slang/slang-check-overload.cpp:72-105]()

---

### Constraint Solving & Inference

Constraints are solved using a `GenericInferenceContext` that performs unification to verify if provided types satisfy constraints such as interface conformance (`T : IArithmetic`) or pack constraints for variadic parameters [source/slang/slang-check-decl.cpp:31-33]().

This system affects specialization, code generation, and error reporting when applications do not meet requirements.

Sources:
- [source/slang/slang-check-decl.cpp:31-33]()

---

## Existential Types and Dynamic Dispatch

### Representing Existential Types

- **Existentials** are interface-typed values that may hold any concrete implementing type.
- These are lowered internally by packing their value, witness table, and type info into a unified representation.
- The IR uses special instructions and types to represent existential openings and witness table lookups.

### Opening Existentials for Access

Existentials are "opened" when a concrete operation on them is needed:

- The compiler forces the expression into a temporary variable to guarantee stable lifetime and immutability during access (`maybeMoveTemp`) [source/slang/slang-check-expr.cpp:178-187]().
- This ensures consistent associated type resolution for multiple property accesses on the same existential variable, as reassignments invalidate the stable binding [source/slang/slang-check-expr.cpp:111-130]().

If a variable is reassigned, it gets a `VarReassignedModifier` applied to prevent reuse [source/slang/slang-check-expr.cpp:148-154]().

Sources:
- [source/slang/slang-check-expr.cpp:111-130]()
- [source/slang/slang-check-expr.cpp:148-154]()
- [source/slang/slang-check-expr.cpp:178-187]()

---

### Lowering Dynamic Dispatch Calls

Dynamic dispatch is lowered into calls through:

- **Witness Tables**: The compiler generates tables mapping interface methods to concrete implementations.
- **Wrapper Functions**: These wrappers take interface-typed arguments (`AnyValue`s), unpack them, and call the underlying concrete implementation function [source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp:143-156]().

The wrapping handles argument conversion, packing/unpacking, and adjusting for `inout` or `out` parameters [source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp:20-122](). The wrappers guarantee that calls respecting the interface method signature correctly map to the concrete function calls.

Sources:
- [source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp:20-122]()
- [source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp:143-156]()

---

### AnyValue Marshalling System

To support dynamic dispatch on arbitrary types efficiently, Slang uses an **AnyValue** system:

- Packs polymorphic values into fixed-size byte buffers (`AnyValue<N>` structs).
- Generates packing and unpacking functions for each required `AnyValue` size and original type.
- Replaces `IRPackAnyValue` and `IRUnpackAnyValue` with these generated functions for runtime marshalling [source/slang/slang-ir-any-value-marshalling.cpp:15-200]().

#### Marshalling Details

- Only certain scalar leaf types like `int`, `float`, `uint` are directly copied [source/slang/slang-ir-any-value-marshalling.cpp:18-29]().
- Padding and alignment are enforced so the buffer layout matches the source type layout.
- The marshalling context tracks offsets and nesting to maintain correctness.
- Descriptor and resource handles are marshalled according to target capabilities (e.g., bindless support) [source/slang/slang-ir-any-value-marshalling.cpp:130-181]().

```mermaid
graph TD
    AnyValueMarshallingContext["AnyValueMarshallingContext"]
    IRModule["IRModule"]
    TargetProgram["TargetProgram"]
    WorkList["Work List of IRInst for lowering"]
    GeneratedTypes["Generated AnyValue Struct Types"]
    MarshallingFuncs["Packing/Unpacking Functions"]

    AnyValueMarshallingContext --> IRModule
    AnyValueMarshallingContext --> TargetProgram
    AnyValueMarshallingContext --> WorkList
    AnyValueMarshallingContext --> GeneratedTypes
    AnyValueMarshallingContext --> MarshallingFuncs
```

Sources:
- [source/slang/slang-ir-any-value-marshalling.cpp:15-200]()
- [source/slang/slang-ir-any-value-marshalling.cpp:18-29]()
- [source/slang/slang-ir-any-value-marshalling.cpp:130-181]()

---

### Lowered Value Information in AST to IR

During lowering, expressions produce `LoweredValInfo` structures which encode the kind of value:

- Concrete values.
- Extracted existentials (interface values with hidden concrete parts).
- Others as needed for generics and dynamic dispatch.

This abstraction enables generic code lowering and witness table handling [source/slang/slang-lower-to-ir.cpp:120-158]().

Sources:
- [source/slang/slang-lower-to-ir.cpp:120-158]()

---

## Validation and Diagnostics

The Slang compiler enforces strict rules around generics and interfaces:

- Validates correct generic arity and argument counts [source/slang/slang-check-overload.cpp:145-212]().
- Ensures dynamic dispatch implementations can be packed into bytes for marshalling; emits errors if atomic, runtime-sized arrays, or unsupported types appear in interface implementations [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-in-struct.slang:14-36](), [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-param.slang:13-29]().
- Enforces address space constraints for pointers in interface impls, forbidding groupshared or non-device address pointers [tests/language-feature/dynamic-dispatch/buffer-address-ref.slang:23-30]().
- Produces diagnostics for missing type conformances required for dynamic dispatch [tests/diagnostics/no-type-conformance-nested-interface.slang:67-72](), [tests/diagnostics/no-type-conformance-nested-interface.slang:70-72](), [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-param.slang:36-38]().

Sources:
- [source/slang/slang-check-overload.cpp:145-212]()
- [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-in-struct.slang:14-36]()
- [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-param.slang:13-29]()
- [tests/language-feature/dynamic-dispatch/buffer-address-ref.slang:23-30]()
- [tests/diagnostics/no-type-conformance-nested-interface.slang:67-72]()
- [tests/diagnostics/no-type-conformance-nested-interface.slang:70-72]()
- [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-param.slang:36-38]()

---

## Summary Diagram: Natural Language to Code Entity Space for Interfaces & Generics

```mermaid
graph LR
    NL_Interfaces["'Interface' constructs"]
    NL_Generics["'Generic' Function/Type constructs"]
    NL_Existentials["Existential types & dynamic dispatch"]
    NL_AnyValue["AnyValue 'packing' marshalling"]

    Code_InterfaceDecl["InterfaceDecl (IR)"]
    Code_WitnessTable["IRWitnessTable"]
    Code_GenericDecl["GenericDecl"]
    Code_Specialize["IRSpecialize"]
    Code_Lowering["lower-generics passes & specializations"]
    Code_ExistentialOpen["openExistential() & LoweredValInfo (AST to IR)"]
    Code_AnyValueMarshalling["AnyValueMarshallingContext & generated pack/unpack funcs"]

    NL_Interfaces --> Code_InterfaceDecl
    Code_InterfaceDecl --> Code_WitnessTable
    NL_Generics --> Code_GenericDecl
    Code_GenericDecl --> Code_Specialize
    Code_Specialize --> Code_Lowering
    NL_Existentials --> Code_ExistentialOpen
    NL_AnyValue --> Code_AnyValueMarshalling
```

Sources:
- [source/slang/slang-ir-typeflow-specialize.cpp:20-55]()
- [source/slang/slang-ir-any-value-marshalling.cpp:35-49]()
- [source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp:1-12]()

---

## Summary Diagram: Dynamic Dispatch Data Flow in IR Lowering

```mermaid
flowchart TD
    SourceIR["IR with Dynamic Dispatch Calls"]
    LoweringPass["LowerDynamicDispatchInsts Pass"]
    WrapperFuncsCreated["Create Witness Table Wrapper Functions"]
    AnyValueMarshal["Generate AnyValue Pack/Unpack Functions"]
    CallSites["Replace Dynamic Dispatch Calls"]
    ConcreteCalls["Concrete Calls with Unpacked Args"]

    SourceIR --> LoweringPass
    LoweringPass --> WrapperFuncsCreated
    WrapperFuncsCreated --> AnyValueMarshal
    AnyValueMarshal --> CallSites
    CallSites --> ConcreteCalls
```

Sources:
- [source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp:1-12]()
- [source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp:143-156]()
- [source/slang/slang-ir-any-value-marshalling.cpp:35-49]()

---

## Sources

- [source/slang/slang-check-decl.cpp:31-33]()
- [source/slang/slang-check-decl.cpp:44-111]()
- [source/slang/slang-check-expr.cpp:111-130]()
- [source/slang/slang-check-expr.cpp:148-154]()
- [source/slang/slang-check-expr.cpp:159-176]()
- [source/slang/slang-check-expr.cpp:178-187]()
- [source/slang/slang-check-overload.cpp:72-105]()
- [source/slang/slang-check-overload.cpp:145-212]()
- [source/slang/slang-ir-any-value-marshalling.cpp:10-191]()
- [source/slang/slang-ir-any-value-marshalling.cpp:15-200]()
- [source/slang/slang-ir-any-value-marshalling.cpp:18-29]()
- [source/slang/slang-ir-any-value-marshalling.cpp:35-49]()
- [source/slang/slang-ir-any-value-marshalling.cpp:130-181]()
- [source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp:1-12]()
- [source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp:20-122]()
- [source/slang/slang-ir-lower-dynamic-dispatch-insts.cpp:143-156]()
- [source/slang/slang-ir-typeflow-specialize.cpp:20-55]()
- [source/slang/slang-lower-to-ir.cpp:120-158]()
- [source/slang/core.meta.slang:99-193]()
- [source/slang/hlsl.meta.slang:24-61]()
- [tests/diagnostics/no-type-conformance-nested-interface.slang:67-72]()
- [tests/diagnostics/no-type-conformance-nested-interface.slang:70-72]()
- [tests/language-feature/dynamic-dispatch/buffer-address-ref.slang:23-30]()
- [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-in-struct.slang:14-36]()
- [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-param.slang:13-29]()
- [tests/language-feature/dynamic-dispatch/diagnose-entry-point-interface-param.slang:36-38]()

---

# Page: Module System & Link-Time Specialization

# Module System & Link-Time Specialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/serialization.md](docs/design/serialization.md)
- [source/core/slang-byte-encode-util.cpp](source/core/slang-byte-encode-util.cpp)
- [source/core/slang-byte-encode-util.h](source/core/slang-byte-encode-util.h)
- [source/core/slang-riff.cpp](source/core/slang-riff.cpp)
- [source/core/slang-riff.h](source/core/slang-riff.h)
- [source/slang/slang-serialize-ast.cpp](source/slang/slang-serialize-ast.cpp)
- [source/slang/slang-serialize-container.cpp](source/slang/slang-serialize-container.cpp)
- [source/slang/slang-serialize-container.h](source/slang/slang-serialize-container.h)
- [source/slang/slang-serialize-ir-types.h](source/slang/slang-serialize-ir-types.h)
- [source/slang/slang-serialize-ir.cpp](source/slang/slang-serialize-ir.cpp)
- [source/slang/slang-serialize-ir.h](source/slang/slang-serialize-ir.h)
- [source/slang/slang-serialize-source-loc.cpp](source/slang/slang-serialize-source-loc.cpp)
- [source/slang/slang-serialize-source-loc.h](source/slang/slang-serialize-source-loc.h)
- [source/slang/slang-serialize-types.h](source/slang/slang-serialize-types.h)
- [source/slang/slang-serialize.h](source/slang/slang-serialize.h)
- [tools/slang-unit-test/unit-test-byte-encode.cpp](tools/slang-unit-test/unit-test-byte-encode.cpp)

</details>





## Purpose and Scope

This page details the design and implementation of Slang's module system and link-time specialization. It focuses on how Slang supports:

- **Module Precompilation**: Compiling shader source into reusable binary modules stored in a RIFF-based container format.
- **Extern/Export Declarations**: Mechanisms to declare interfaces and constants for external specialization.
- **Link-Time Constant and Type Specialization**: Deferral of generic, interface, and constant specialization until link time to enable composable modules.
- **Serialization & Deserialization**: Efficient encoding of AST and IR representations in the compact "fossil" format, enabling on-demand loading and reuse.

These features collectively enable scalable, modular shader development and accelerated compile cycles through precompiled modules.

---

## Core Concepts

### Module

A **Module** in Slang corresponds to a compiled translation unit, encapsulating the AST and IR. It acts as a reusable compilation unit that can be serialized, linked with other modules, and specialized [source/slang/slang-serialize-container.cpp:184-187]().

### Link-Time Specialization

Slang supports polymorphic shader code by deferring specialization of generics, constant values, and interface types to link time. This allows separate compilation of modules containing generic declarations, followed by final monomorphization when linked with concrete parameters and constants [source/slang/slang-serialize-container.cpp:100-109]().

### Serialization and the RIFF Container

Modules are serialized into a binary blob organized as a RIFF (Resource Interchange File Format) container. This chunk-based format supports extensibility and hierarchical organization of data, ideal for complex shader module contents including AST, IR, and debug information [source/slang/slang-serialize-container.cpp:18-41](), [source/core/slang-riff.h:18-210]().

The **Fossil Format** underpins Slang's serialization approach, enabling:

- Memory-mappable data aligned for natural access.
- Relative pointers for safe referencing within the blob.
- On-demand deserialization of AST nodes for faster startup [source/slang/slang-serialize-ast.cpp:18-45](), [docs/design/serialization.md:8-123]().

---

## Module Serialization & RIFF Container

### ModuleEncodingContext

Serialization is orchestrated by the `ModuleEncodingContext` class which manages the construction of the RIFF container for module data. It maintains a global string pool to de-duplicate string data across the entire container and uses a `SerialSourceLocWriter` to serialize source location info when available [source/slang/slang-serialize-container.cpp:18-48]().

### Container Structure Overview

The RIFF container for a Slang module consists of nested chunks identified by FourCC codes:

```mermaid
graph TD
    subgraph SerialContainer
        Root["RIFF Container (SerialBinary::kContainerFourCc)"]
        Root --> ModuleList["Module List (SerialBinary::kModuleListFourCc)"]
        ModuleList --> Module["Module (SerialBinary::kModuleFourCC)"]

        Module --> ModuleName["Name (SerialBinary::kNameFourCC)"]
        Module --> ASTChunk["AST Data (PropertyKeys<Module>::ASTModule)"]
        Module --> IRChunk["IR Data (PropertyKeys<IRModule>::IRModule)"]

        subgraph IRData ["IR Data (FlatInstTable)"]
            IRChunk --> InstAlloc["InstAllocInfo List"]
            IRChunk --> ChildCounts["childCounts List"]
            IRChunk --> OperandIndices["operandIndices List"]
            IRChunk --> Literals["literals List"]
            IRChunk --> StringChars["stringChars List"]
        end
    end
```

- **Module List** chunk contains encoded modules for all translation units.
- **AST Chunk** stores serialized AST data using the Fossil format with optional on-demand deserialization.
- **IR Chunk** contains the flattened Slang IR instructions (`FlatInstTable`), optimized to place literals and strings at the end for better deserialization branch prediction.

### FourCC Codes

Serialization chunks are distinguished using FourCC codes as defined in `SerialBinary` (e.g., `kContainerFourCc`, `kModuleFourCC`, `kEntryPointFourCc`) which encapsulate different data pieces [source/slang/slang-serialize-types.h:120-179]().

### Serialization Functions

- `ModuleEncodingContext::encode(EndToEndCompileRequest*)` encodes the full pipeline output: modules, targets, and entry points into the container, writing IR for target programs and entry point metadata [source/slang/slang-serialize-container.cpp:71-127]().
- `writeSerializedModuleIR` handles IR module flattening and emits the `FlatInstTable` structure into the RIFF stream [source/slang/slang-serialize-ir.h:21-24]().

---

## Data Flow: From AST & IR to Serialized Module Blob

The serialization process transforms parsed and checked source code into a binary blob through these stages:

```mermaid
graph LR
    SF["Source Files"] --> PR["slang-parser.h: Parser"]
    PR --> SEM["slang-check.h: SemanticsVisitor"]
    SEM --> AST["Abstract Syntax Tree (AST)"]

    AST --> SerializeAST["Fossil serialization (slang-serialize-ast.cpp)"]
    SEM --> IRGen["IR Generation"]
    IRGen --> IR["SSA-form IR (Intermediate Representation)"]

    IR --> ReorderIR["traverseInstsInSerializationOrder (slang-serialize-ir.h)"]
    ReorderIR --> FlattenIR["FlatInstTable (slang-serialize-ir.cpp)"]
    FlattenIR --> SerializeIR["IR serialization"]

    SerializeAST --> RIFFWriter["ModuleEncodingContext: RIFF chunk encoding (slang-serialize-container.cpp)"]
    SerializeIR --> RIFFWriter
    RIFFWriter --> ModuleBlob[".slang-module RIFF binary blob"]
```

### Key Implementation Notes

- **Instruction Reordering:** IR instructions are serialized via a preorder traversal that defers literals and strings to the end of the instruction stream. This is implemented by `traverseInstsInSerializationOrder` which improves deserialization branch predictability [source/slang/slang-serialize-ir.h:49-96]().

- **String Pooling:** All strings within the entire container share a global string pool (`StringSlicePool`), minimizing duplication and enabling efficient storage [source/slang/slang-serialize-container.cpp:23-32]().

- **On-Demand AST Deserialization:** By default, AST nodes are lazily loaded from the fossilized data to reduce startup costs. This behavior can be disabled via the `SLANG_DISABLE_ON_DEMAND_AST_DESERIALIZATION` macro to force upfront deserialization of all declarations [source/slang/slang-serialize-ast.cpp:42-45]().

- **Target-Specific IR Serialization:** When serializing an `EndToEndCompileRequest`, IR modules for each code-generation target are serialized to support multi-target compilation [source/slang/slang-serialize-container.cpp:98-146]().

- **Dependency Tracking:** Module dependencies are tracked through containers to ensure all transitive dependencies are linked and available at runtime, enforced by `ModuleDependencyList` and `Linkage` [source/slang-linkable.cpp:22-40]().

---

## Link-Time Specialization Details

Slang enables compositionality by postponing specialization until linkage:

- **Generics & Polymorphism:** Generic functions, types, and interface witness tables are represented in IR as generic parameters. Specialization is performed at link-time to produce a fully concrete executable.

- **Extern & Export Declarations:** `extern` declarations declare interface or constant dependencies, while `export` declarations mark interface implementations or constants that can be specialized at link-time.

- **Component Types:** The `IComponentType` hierarchy manages the combination of modules, entry points, and specialization parameters, culminating in a specialized global+entry-points component representing the fully linked shader program [source/slang-serialize-container.cpp:100-109]().

- **Link-Time Constant Resolution:** Constants declared `extern static const` are resolved during linkage to unify constant values across modules.

- **Parallel Specialization:** Slang provides infrastructure to parallelize the specialization and compilation of generic entry points per target, validated by unit tests [tools/slang-unit-test/unit-test-multi-file-module-cache.cpp]() and [unit-test-generic-entrypoint.cpp:153-179]().

---

## Important Data Structures & Classes

| Class/Struct                | Responsibility & Role                                                                                 | Defined in                                 |
|----------------------------|-----------------------------------------------------------------------------------------------------|--------------------------------------------|
| `ModuleEncodingContext`     | High-level encoder managing RIFF structure, string pooling, and chunk writing                        | `slang-serialize-container.cpp:18-48`     |
| `SerialSourceLocWriter`     | Serializes source location information for diagnostics fidelity                                     | `slang-serialize-source-loc.h`           |
| `IRModule`                  | Holds IR representation for a module, facilitating IR emission and serialization                    | `slang-ir.h`                               |
| `FlatInstTable`             | Flattened form of IR instructions with parallel arrays of opcodes, operands, and payloads for serial | `slang-serialize-ir.cpp:63-110`             |
| `FrontEndCompileRequest`    | Represents parsed and semantically checked shader source                                             | `slang-compiler.h`                          |
| `EndToEndCompileRequest`    | Orchestrates the full compilation flow including linkage, specialization, and code generation       | `slang-serialize-container.cpp:71-127`    |
| `RIFF::Builder`             | Helper for creating RIFF files and chunks                                                          | `core/slang-riff.h`                         |

---

## Summary of Key Functions

| Function                                        | Description                                                                                                | Location                                      |
|------------------------------------------------|------------------------------------------------------------------------------------------------------------|-----------------------------------------------|
| `ModuleEncodingContext::encode(EndToEndCompileRequest*)` | Encodes entire module container: modules, IR for targets, and entry points in RIFF container                  | `slang-serialize-container.cpp:71-127`       |
| `writeSerializedModuleIR`                       | Serializes the IR representation of a target program into RIFF chunks                                       | `slang-serialize-ir.h:21-24`                   |
| `traverseInstsInSerializationOrder`            | Preorder tree traversal that moves literals and string instructions to the end for serialization efficiency | `slang-serialize-ir.h:48-106`                  |
| `readSerializedModuleIR`                        | Reads IR data from serialized form inside a RIFF chunk                                                     | `slang-serialize-ir.h:26-30`                   |
| `SerialStringTableUtil::encodeStringTable`     | Encodes string pools to binary blobs for efficient reuse                                                   | `slang-serialize-types.h:29-58`                 |

---

## Reference Diagram: Terminology Bridging Natural Language & Code Entities

```mermaid
graph TD
    NatLangModule["Module (Concept)"]
    CodeModule["Class: Module"]
    CodeEncodingCtx["Class: ModuleEncodingContext"]
    CodeEndToEnd["Class: EndToEndCompileRequest"]
    CodeRIFF["RIFF::Builder / Chunk"]
    CodeFossil["Format: Fossil (AST/IR Serialization)"]
    CodeIR["Struct: IRModule & FlatInstTable"]
    CodeAST["AST Serialization (Fossil)"]
    CodeLinkage["Class: Linkage / ComponentType"]

    NatLangModule --> CodeModule
    CodeModule --> CodeEncodingCtx
    CodeEncodingCtx --> CodeRIFF
    CodeEncodingCtx --> CodeFossil
    CodeRIFF --> CodeIR
    CodeFossil --> CodeAST
    CodeEndToEnd --> CodeEncodingCtx
    CodeEndToEnd --> CodeLinkage
    CodeLinkage --> CodeModule
```

This mapping links the high-level concepts in the Slang module system to the primary classes, data structures, and formats implemented in the codebase.

---

## References

| File                                | Description                                           |
|------------------------------------|-------------------------------------------------------|
| `source/slang/slang-serialize-container.cpp` | Core implementation of module serialization and encoding context. |
| `source/slang/slang-serialize-ast.cpp`       | AST serialization and deserialization system using fossil format. |
| `source/slang/slang-serialize-ir.cpp`        | IR serialization logic and flat instruction table.  |
| `source/slang/slang-serialize-ir.h`          | IR serialization utilities and traversal functions. |
| `source/slang/slang-serialize-types.h`       | FourCC codes and serialization type metadata.       |
| `source/core/slang-riff.h`                    | RIFF file format reading/writing abstractions.       |
| `source/slang/slang-serialize-source-loc.h`| Serialization of source location info for diagnostics.|
| `source/slang/slang-linkable.cpp`             | Management of linkage, component types, and dependency tracking. |
| `docs/design/serialization.md`                 | High-level documentation on fossil serialization format. |

---

Sources:  
[source/slang/slang-serialize-container.cpp:1-191](), [source/slang/slang-serialize-ast.cpp:18-45](), [source/slang/slang-serialize-ir.cpp:63-110](), [source/slang/slang-serialize-ir.h:44-106](), [source/slang/slang-serialize-types.h:120-179](), [source/core/slang-riff.h:18-210](), [source/slang/slang-linkable.cpp:22-40](), [docs/design/serialization.md:8-123](), [source/slang/slang-serialize-source-loc.h]()

---

# Page: Built-in Types & Meta Programming

# Built-in Types & Meta Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-options-build-container.yml](.github/workflows/cmake-options-build-container.yml)
- [.github/workflows/cmake-options-build.yml](.github/workflows/cmake-options-build.yml)
- [docs/design/stdlib-intrinsics.md](docs/design/stdlib-intrinsics.md)
- [external/README.md](external/README.md)
- [prelude/CMakeLists.txt](prelude/CMakeLists.txt)
- [source/compiler-core/CMakeLists.txt](source/compiler-core/CMakeLists.txt)
- [source/core/CMakeLists.txt](source/core/CMakeLists.txt)
- [source/core/slang-dictionary.h](source/core/slang-dictionary.h)
- [source/core/slang-hash.h](source/core/slang-hash.h)
- [source/slang-core-module/CMakeLists.txt](source/slang-core-module/CMakeLists.txt)
- [source/slang-core-module/slang-embedded-core-module-source.cpp](source/slang-core-module/slang-embedded-core-module-source.cpp)
- [source/slang-core-module/slang-embedded-core-module.cpp](source/slang-core-module/slang-embedded-core-module.cpp)
- [source/slang-glsl-module/CMakeLists.txt](source/slang-glsl-module/CMakeLists.txt)
- [source/slang-glsl-module/slang-embedded-glsl-module.cpp](source/slang-glsl-module/slang-embedded-glsl-module.cpp)
- [source/slang-rt/CMakeLists.txt](source/slang-rt/CMakeLists.txt)
- [source/slang/slang-container-pool.h](source/slang/slang-container-pool.h)
- [source/slang/slang-core-module-textures.cpp](source/slang/slang-core-module-textures.cpp)
- [source/slang/slang-intrinsic-expand.cpp](source/slang/slang-intrinsic-expand.cpp)
- [source/slang/slang-intrinsic-expand.h](source/slang/slang-intrinsic-expand.h)
- [source/slangc/CMakeLists.txt](source/slangc/CMakeLists.txt)
- [tests/autodiff/unary-plus-diff.slang](tests/autodiff/unary-plus-diff.slang)
- [tests/bugs/gh-11669.slang](tests/bugs/gh-11669.slang)
- [tests/bugs/gh-5518.slang](tests/bugs/gh-5518.slang)
- [tests/compute/texture-get-dimensions-cuda.slang](tests/compute/texture-get-dimensions-cuda.slang)
- [tests/compute/texture-get-dimensions-cuda.slang.expected.txt](tests/compute/texture-get-dimensions-cuda.slang.expected.txt)
- [tests/compute/texture-sampling-no-1d-arrays.slang](tests/compute/texture-sampling-no-1d-arrays.slang)
- [tests/compute/texture-sampling-no-1d-arrays.slang.expected.txt](tests/compute/texture-sampling-no-1d-arrays.slang.expected.txt)
- [tests/cross-compile/vk-sampler-getdimension.slang](tests/cross-compile/vk-sampler-getdimension.slang)
- [tests/diagnostics/cuda-texture-get-dimensions-mip.slang](tests/diagnostics/cuda-texture-get-dimensions-mip.slang)
- [tests/hlsl-intrinsic/clip-distance-input.slang](tests/hlsl-intrinsic/clip-distance-input.slang)
- [tests/language-feature/const-eval/unary-plus-fold.slang](tests/language-feature/const-eval/unary-plus-fold.slang)
- [tests/pipeline/ray-tracing/texture-get-dimensions-cuda.slang](tests/pipeline/ray-tracing/texture-get-dimensions-cuda.slang)
- [tests/pipeline/ray-tracing/texture-get-dimensions-cuda.slang.expected.txt](tests/pipeline/ray-tracing/texture-get-dimensions-cuda.slang.expected.txt)
- [tests/spirv/internal-spirv-asm-opname-prefix.slang](tests/spirv/internal-spirv-asm-opname-prefix.slang)
- [tests/type/texture-sampler/texture-sampler-2d.slang](tests/type/texture-sampler/texture-sampler-2d.slang)
- [tests/type/texture-sampler/texture-sampler-2d.slang.expected.txt](tests/type/texture-sampler/texture-sampler-2d.slang.expected.txt)
- [tools/slang-embed/slang-embed.cpp](tools/slang-embed/slang-embed.cpp)
- [tools/slang-fiddle/slang-fiddle-scrape.h](tools/slang-fiddle/slang-fiddle-scrape.h)
- [tools/slang-fiddle/slang-fiddle-script.cpp](tools/slang-fiddle/slang-fiddle-script.cpp)
- [tools/slang-fiddle/slang-fiddle-script.h](tools/slang-fiddle/slang-fiddle-script.h)
- [tools/slang-unit-test/unit-test-container-pool.cpp](tools/slang-unit-test/unit-test-container-pool.cpp)
- [tools/slang-unit-test/unit-test-slang-embed.cpp](tools/slang-unit-test/unit-test-slang-embed.cpp)

</details>



## Purpose and scope

This page describes how Slang’s built-in types and meta-programming machinery connect standard-module declarations to generated module source and target-specific intrinsic emission. It focuses on the `.meta.slang` model, compact C++-driven generation of core declarations, generated texture operations, intrinsic expansion, and the build path that embeds the core module. The supplied implementation excerpts do not expose the definitions of `core.meta.slang`, `hlsl.meta.slang`, or FIDDLE’s parser and runtime, so this page limits claims about those areas to what the available documentation and build rules establish. [docs/design/stdlib-intrinsics.md:12-24](), [source/slang-core-module/slang-embedded-core-module-source.cpp:12-17](), [source/slang-core-module/CMakeLists.txt:12-49]()

Sources: [docs/design/stdlib-intrinsics.md:12-24](), [source/slang-core-module/slang-embedded-core-module-source.cpp:12-17](), [source/slang-core-module/CMakeLists.txt:12-49]()

## The Meta.Slang System

The core module is authored as a set of Slang source files, including `core.meta.slang`, `hlsl.meta.slang`, and `diff.meta.slang`. These files look largely like Slang source but can include C++ sections delimited by `${{{{` and `}}}}`; values computed in those sections can be substituted into Slang text using `$()`. The design document describes these mechanisms as implementation features that are subject to change, not as stable public APIs. [docs/design/stdlib-intrinsics.md:4-10](), [docs/design/stdlib-intrinsics.md:12-24]()

The build system discovers `*.meta.slang` files under `source/slang`, invokes `slang-generate` to produce headers, and uses those generated headers in the embedded core-module source target. A subsequent `slang-bootstrap` invocation compiles the core module and writes both a RIFF/LZ4 archive and generated binary-source headers. [source/slang-core-module/CMakeLists.txt:12-49](), [source/slang-core-module/CMakeLists.txt:51-84](), [source/slang-core-module/CMakeLists.txt:92-174]()

**Diagram: Meta-module sources mapped to build entities**

```mermaid
flowchart LR
    CoreMeta["core.meta.slang"]
    HlslMeta["hlsl.meta.slang"]
    DiffMeta["diff.meta.slang"]
    MetaGlob["core_module_meta_source"]
    SlangGenerate["slang-generate"]
    GeneratedHeaders["core_module_meta_generated_headers"]
    EmbeddedSource["slang-embedded-core-module-source.cpp"]
    Bootstrap["slang-bootstrap"]
    Archive["slang-core-module-without-timestamp.bin"]
    GeneratedHeader["slang-core-module-generated.h"]

    CoreMeta --> MetaGlob
    HlslMeta --> MetaGlob
    DiffMeta --> MetaGlob
    MetaGlob --> SlangGenerate
    SlangGenerate --> GeneratedHeaders
    GeneratedHeaders --> EmbeddedSource
    EmbeddedSource --> Bootstrap
    Bootstrap --> Archive
    Bootstrap --> GeneratedHeader
```

Sources: [docs/design/stdlib-intrinsics.md:12-24](), [source/slang-core-module/CMakeLists.txt:12-49](), [source/slang-core-module/CMakeLists.txt:51-84](), [source/slang-core-module/CMakeLists.txt:92-165]()

### Intrinsic declarations and target-specific behavior

The design documentation describes `__target_intrinsic(target, expansion)` as a declaration-level mechanism for specifying target-specific emission. An intrinsic can be associated with an emitter target or a capability atom. Where a declaration has both an intrinsic and a body, the body is used on targets without a matching intrinsic. The expansion can be an identifier or a string; string expansions support `$` substitutions for arguments, types, specialization values, and texture/sampler handling. [docs/design/stdlib-intrinsics.md:68-104]()

The documentation also identifies `__intrinsic_op`, `__intrinsic_type`, and `__magic_type` as meta-module mechanisms, but the supplied excerpts do not include their declarations or the compiler implementation that interprets them. Treat these as internal facilities: the design document explicitly warns that the mechanisms described are unstable. [docs/design/stdlib-intrinsics.md:4-10](), [docs/design/stdlib-intrinsics.md:68-104]()

Sources: [docs/design/stdlib-intrinsics.md:4-10](), [docs/design/stdlib-intrinsics.md:68-104]()

## Type System Architecture

The core-module source generator uses a table of `BaseTypeConversionInfo` records to associate built-in type names and `BaseType` tags with operation-category flags, conversion kinds, and conversion ranks. The included entries cover `void`, `bool`, signed and unsigned integer types, pointer-sized integer types, and floating-point types. The source comments explain that the table supports generation of declarations and systematic conversion-cost calculation. [source/slang-core-module/slang-embedded-core-module-source.cpp:33-72](), [source/slang-core-module/slang-embedded-core-module-source.cpp:73-155]()

The table’s category masks distinguish signed, unsigned, floating-point, Boolean-result, and Boolean categories. Conversion kinds classify types as signed, unsigned, float, or error; ranks represent logical size, with a distinct rank for pointer-sized types. [source/slang-core-module/slang-embedded-core-module-source.cpp:19-60]()

**Diagram: Built-in type metadata mapped to generator entities**

```mermaid
flowchart TB
    BaseTypeInfo["BaseTypeConversionInfo"]
    BaseTypes["kBaseTypes"]
    CategoryMasks["SINT_MASK FLOAT_MASK BOOL_MASK UINT_MASK"]
    ConversionKind["BaseTypeConversionKind"]
    ConversionRank["BaseTypeConversionRank"]
    CostFunction["getBaseTypeConversionCost"]
    GeneratedDecls["Generated core-module declarations"]

    BaseTypeInfo --> BaseTypes
    CategoryMasks --> BaseTypeInfo
    ConversionKind --> BaseTypeInfo
    ConversionRank --> BaseTypeInfo
    BaseTypes --> GeneratedDecls
    BaseTypeInfo --> CostFunction
    ConversionKind --> CostFunction
    ConversionRank --> CostFunction
```

Sources: [source/slang-core-module/slang-embedded-core-module-source.cpp:19-72](), [source/slang-core-module/slang-embedded-core-module-source.cpp:73-155](), [source/slang-core-module/slang-embedded-core-module-source.cpp:158-204]()

### Conversion cost calculation

`getBaseTypeConversionCost` first treats equal conversion kind and rank as the same type. Within one conversion kind, a move to a higher rank is a rank promotion; a move to a lower rank is a general conversion. It gives Boolean-to-`int` a dedicated cost. For unsigned-to-signed conversions, the shown implementation recognizes a lossless promotion only when the destination rank is larger and neither side is pointer-sized, reflecting the possibility that pointer width may be 32 bits. [source/slang-core-module/slang-embedded-core-module-source.cpp:158-204]()

These rules are part of the generator-side support for the core type declarations. The excerpt does not show the remainder of the conversion-cost function, so this description is limited to the visible branches. [source/slang-core-module/slang-embedded-core-module-source.cpp:158-204]()

Sources: [source/slang-core-module/slang-embedded-core-module-source.cpp:158-204]()

## Arithmetic and Logical Type Interfaces

The supplied design document identifies `core.meta.slang` as one of the core-module source files and describes the `.meta.slang` format, but it does not include the interface declarations themselves. Consequently, this page does not enumerate interface names, requirements, or conformance relationships from `core.meta.slang`; those details require the source file. [docs/design/stdlib-intrinsics.md:12-24]()

The available C++ generator excerpt does establish that core declarations are generated from built-in type metadata, including category flags for signed integers, unsigned integers, floating-point types, and Boolean types. It describes a compact type table used to generate declarations rather than a hard-coded list of every operation for every type. [source/slang-core-module/slang-embedded-core-module-source.cpp:12-17](), [source/slang-core-module/slang-embedded-core-module-source.cpp:19-31](), [source/slang-core-module/slang-embedded-core-module-source.cpp:62-76]()

Sources: [docs/design/stdlib-intrinsics.md:12-24](), [source/slang-core-module/slang-embedded-core-module-source.cpp:12-17](), [source/slang-core-module/slang-embedded-core-module-source.cpp:19-31](), [source/slang-core-module/slang-embedded-core-module-source.cpp:62-76]()

## Buffer and Resource Types

`hlsl.meta.slang` is identified as a core-module source file, and the design document describes the core module as a major user of target-specific intrinsic mechanisms. The supplied excerpts do not include the buffer declarations in `hlsl.meta.slang`; therefore, concrete buffer-type names, layout parameters, and their operation mappings are not asserted here. [docs/design/stdlib-intrinsics.md:12-20]()

A related, directly visible resource-generation path handles texture types. `TextureTypeInfo` carries a base texture shape and Boolean shape properties (`isArray`, `isMultisample`, and `isShadow`) and writes generated functions into a `StringBuilder`. Its function-body writer emits a `__target_switch` with target branches for C++, HLSL, GLSL, CUDA, Metal, SPIR-V, and WGSL when corresponding expansion strings are supplied. [source/slang/slang-core-module-textures.cpp:50-65](), [source/slang/slang-core-module-textures.cpp:67-136]()

Sources: [docs/design/stdlib-intrinsics.md:12-20](), [source/slang/slang-core-module-textures.cpp:50-65](), [source/slang/slang-core-module-textures.cpp:67-136]()

### Texture type and function generation

`TextureTypeInfo::writeFuncWithSig` emits optional `[__readNone]` and `[ForceInline]` attributes, writes a supplied signature, then delegates the body to `writeFuncBody`. `writeFunc` builds a signature from return type, function name, and parameter text before calling that routine. The target-specific bodies are emitted as generated Slang source, including `__intrinsic_asm` definitions. [source/slang/slang-core-module-textures.cpp:138-181]()

The SPIR-V branch has distinct handling when both default and combined-sampler expansions are present. It selects read-write/write-only behavior using `access`, handles combined resources by extracting the image with `__extractImage(this)`, and otherwise emits the default SPIR-V assembly expansion. [source/slang/slang-core-module-textures.cpp:102-128]()

Texture-dimension attributes require target-specific type conversion for WGSL: unsigned values pass through, float values are wrapped in `f32(...)`, and signed values are converted with `bitcast<i32>(...)`. `writeGetDimensionFunctions` begins the dimension-function generation path; the supplied excerpt shows its setup but not the full function body. [source/slang/slang-core-module-textures.cpp:193-231](), [source/slang/slang-core-module-textures.cpp:233-239]()

**Diagram: Texture function generation and target dispatch**

```mermaid
flowchart LR
    Shape["BaseTextureShapeInfo"]
    TextureInfo["TextureTypeInfo"]
    Signature["writeFunc or writeFuncWithSig"]
    Body["writeFuncBody"]
    TargetSwitch["__target_switch"]
    CppHlsl["cpp and hlsl"]
    Glsl["glsl"]
    Cuda["cuda"]
    Metal["metal"]
    Spirv["spirv"]
    Wgsl["wgsl"]
    GeneratedText["StringBuilder output"]

    Shape --> TextureInfo
    TextureInfo --> Signature
    Signature --> Body
    Body --> TargetSwitch
    TargetSwitch --> CppHlsl
    TargetSwitch --> Glsl
    TargetSwitch --> Cuda
    TargetSwitch --> Metal
    TargetSwitch --> Spirv
    TargetSwitch --> Wgsl
    CppHlsl --> GeneratedText
    Glsl --> GeneratedText
    Cuda --> GeneratedText
    Metal --> GeneratedText
    Spirv --> GeneratedText
    Wgsl --> GeneratedText
```

Sources: [source/slang/slang-core-module-textures.cpp:50-65](), [source/slang/slang-core-module-textures.cpp:67-136](), [source/slang/slang-core-module-textures.cpp:138-181]()

## Meta Programming and FIDDLE

The files provided identify FIDDLE-related build inputs and targets, including `slang-fiddle-output` as a dependency of the embedded core-module source target. The additional-file list names `tools/slang-fiddle/slang-fiddle-script.cpp`, `slang-fiddle-script.h`, and `slang-fiddle-scrape.h`, but their contents are not included here. The supplied evidence therefore supports FIDDLE’s presence in the build graph, but not detailed claims about its syntax, macro expansion, generated AST/IR code, or runtime behavior. [source/slang-core-module/CMakeLists.txt:55-76]()

Separately, the design document describes C++ sections embedded in `.meta.slang` files and `$()` substitutions as a way to calculate and insert generated source text. This is a documented meta-source mechanism; it should not be conflated with unshown details of the FIDDLE implementation. [docs/design/stdlib-intrinsics.md:24-40]()

Sources: [source/slang-core-module/CMakeLists.txt:55-76](), [docs/design/stdlib-intrinsics.md:24-40]()

## Intrinsic Expansion

`IntrinsicExpandContext::emit` receives a call instruction, argument uses and count, intrinsic text, and the matched intrinsic instruction. It records that state, then scans the expansion text. Ordinary spans are copied to the writer; a `$` starts special handling through `_emitSpecial`. Non-void return expressions are parenthesized, and outstanding parentheses are closed after expansion. [source/slang/slang-intrinsic-expand.cpp:52-63](), [source/slang/slang-intrinsic-expand.cpp:104-152]()

Before normal expansion, the implementation detects known unsupported-intrinsic placeholder strings, including text beginning with `<invalid intrinsic`, `invalid texture shape`, and `<Not supported>`. For these cases it reports `UnsupportedTargetIntrinsic` using a name hint resolved from the called function, then emits a target-appropriate placeholder expression for non-void calls so the surrounding output remains syntactically manageable while the diagnostic causes compilation output to be rejected. [source/slang/slang-intrinsic-expand.cpp:11-30](), [source/slang/slang-intrinsic-expand.cpp:32-50](), [source/slang/slang-intrinsic-expand.cpp:65-102]()

The intrinsic-expansion documentation lists substitution families such as `$0-9` for arguments, `$T0-9` for argument types, `$TR` for the return type, `$G0-9` for generic specialization values, `$S0-9` for generic scalar types, and texture-related `$p` and `$q` markers. The implementation excerpt confirms that special sequences are dispatched from the `$` character, but does not include the implementation of `_emitSpecial`; detailed per-marker behavior here is based on the design documentation. [docs/design/stdlib-intrinsics.md:92-104](), [source/slang/slang-intrinsic-expand.cpp:113-145]()

**Diagram: Intrinsic declarations mapped to compiler expansion entities**

```mermaid
flowchart LR
    MetaDeclaration["__target_intrinsic(target, expansion)"]
    ExpansionText["intrinsicText"]
    Call["IRCall"]
    Context["IntrinsicExpandContext::emit"]
    Special["IntrinsicExpandContext::_emitSpecial"]
    PlaceholderCheck["_isUnsupportedIntrinsicPlaceholder"]
    NameHint["_getIntrinsicOperationName"]
    Diagnostic["UnsupportedTargetIntrinsic"]
    Writer["m_writer"]

    MetaDeclaration --> ExpansionText
    ExpansionText --> Context
    Call --> Context
    Context --> PlaceholderCheck
    PlaceholderCheck --> NameHint
    NameHint --> Diagnostic
    Context --> Special
    Special --> Writer
```

Sources: [docs/design/stdlib-intrinsics.md:68-104](), [source/slang/slang-intrinsic-expand.cpp:11-50](), [source/slang/slang-intrinsic-expand.cpp:52-102](), [source/slang/slang-intrinsic-expand.cpp:113-145]()

## Core Module Build and Embedding

The CMake configuration has separate embedded and non-embedded core-module source targets. It first generates headers from the discovered `.meta.slang` sources, then builds the source objects with those generated headers available. The embedded source target links `slang-fiddle-output`, while the corresponding non-embedded target omits the generated meta headers from its explicit sources. [source/slang-core-module/CMakeLists.txt:12-49](), [source/slang-core-module/CMakeLists.txt:55-90]()

The `generate_core_module` target invokes `slang-bootstrap -compile-core-module`, saves the archive using `riff-lz4`, and writes generated binary-source headers for the core and GLSL modules. Downstream targets depend on the generation target to avoid duplicate generation caused by file-level byproduct dependencies in Visual Studio builds. [source/slang-core-module/CMakeLists.txt:92-109](), [source/slang-core-module/CMakeLists.txt:141-188]()

**Diagram: Build-time meta source to embedded core module**

```mermaid
flowchart TB
    MetaSources["source/slang/*.meta.slang"]
    GenerateHeaders["slang-generate"]
    MetaHeaders["core-module-meta/*.meta.slang.h"]
    SourceTarget["slang-embedded-core-module-source"]
    Bootstrap["slang-bootstrap -compile-core-module"]
    CoreArchive["slang-core-module-without-timestamp.bin"]
    CoreHeader["slang-core-module-generated.h"]
    GlslHeader["slang-glsl-module-generated.h"]
    GenerateTarget["generate_core_module"]

    MetaSources --> GenerateHeaders
    GenerateHeaders --> MetaHeaders
    MetaHeaders --> SourceTarget
    SourceTarget --> Bootstrap
    Bootstrap --> CoreArchive
    Bootstrap --> CoreHeader
    Bootstrap --> GlslHeader
    CoreArchive --> GenerateTarget
    CoreHeader --> GenerateTarget
    GlslHeader --> GenerateTarget
```

Sources: [source/slang-core-module/CMakeLists.txt:12-49](), [source/slang-core-module/CMakeLists.txt:55-90](), [source/slang-core-module/CMakeLists.txt:92-109](), [source/slang-core-module/CMakeLists.txt:141-188]()

## Summary: Natural Language Concepts to Code Entities

The core-module and intrinsic systems connect several distinct kinds of source and implementation entity: `.meta.slang` files provide declarations, `slang-core-module-textures.cpp` generates target-switched texture functions, and `slang-intrinsic-expand.cpp` expands intrinsic text at call sites. The diagram maps those concepts to identifiers visible in the supplied code. [docs/design/stdlib-intrinsics.md:12-24](), [source/slang/slang-core-module-textures.cpp:67-136](), [source/slang/slang-intrinsic-expand.cpp:52-63]()

```mermaid
flowchart LR
    CoreModuleSource["core.meta.slang and hlsl.meta.slang"]
    MetaGeneration["slang-generate"]
    MetaHeaders["core_module_meta_generated_headers"]
    TextureGenerator["TextureTypeInfo::writeFuncBody"]
    TargetBranches["__target_switch target branches"]
    IntrinsicText["intrinsicText"]
    Expansion["IntrinsicExpandContext::emit"]
    SpecialSequences["IntrinsicExpandContext::_emitSpecial"]
    Output["m_writer"]

    CoreModuleSource --> MetaGeneration
    MetaGeneration --> MetaHeaders
    MetaHeaders --> TextureGenerator
    TextureGenerator --> TargetBranches
    TargetBranches --> IntrinsicText
    IntrinsicText --> Expansion
    Expansion --> SpecialSequences
    SpecialSequences --> Output
```

Sources: [docs/design/stdlib-intrinsics.md:12-24](), [source/slang-core-module/CMakeLists.txt:12-49](), [source/slang/slang-core-module-textures.cpp:67-136](), [source/slang/slang-intrinsic-expand.cpp:52-63](), [source/slang/slang-intrinsic-expand.cpp:113-145]()

## Stability and implementation boundaries

The intrinsic design document explicitly cautions that the documented features are unstable and may change between Slang versions. It also notes that target-specific support often involves standard-module changes but may require compiler changes as well. Treat internal attributes, intrinsic syntax, and meta-source constructs as implementation interfaces rather than stable user-facing contracts. [docs/design/stdlib-intrinsics.md:4-10]()

Sources: [docs/design/stdlib-intrinsics.md:4-10]()

---

# Page: Neural & Standard Modules

# Neural & Standard Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-options.yml](.github/workflows/cmake-options.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [cmake/FetchDXC.cmake](cmake/FetchDXC.cmake)
- [cmake/FetchedSharedLibrary.cmake](cmake/FetchedSharedLibrary.cmake)
- [cmake/GitHubRelease.cmake](cmake/GitHubRelease.cmake)
- [cmake/Glob.cmake](cmake/Glob.cmake)
- [docs/README.md](docs/README.md)
- [docs/nvapi-support.md](docs/nvapi-support.md)
- [docs/shader-playground.md](docs/shader-playground.md)
- [docs/user-guide/07-autodiff.html](docs/user-guide/07-autodiff.html)
- [examples/README.md](examples/README.md)
- [examples/cpu-shader-llvm/CMakeLists.txt](examples/cpu-shader-llvm/CMakeLists.txt)
- [source/core/slang-builtin-module-cache.cpp](source/core/slang-builtin-module-cache.cpp)
- [source/core/slang-builtin-module-cache.h](source/core/slang-builtin-module-cache.h)
- [source/standard-modules/CMakeLists.txt](source/standard-modules/CMakeLists.txt)
- [source/standard-modules/README.md](source/standard-modules/README.md)
- [source/standard-modules/experimental/CMakeLists.txt](source/standard-modules/experimental/CMakeLists.txt)
- [source/standard-modules/functional/CMakeLists.txt](source/standard-modules/functional/CMakeLists.txt)
- [source/standard-modules/functional/functional.slang](source/standard-modules/functional/functional.slang)
- [source/standard-modules/neural/CMakeLists.txt](source/standard-modules/neural/CMakeLists.txt)
- [source/standard-modules/slang-standard-module-config.h.in](source/standard-modules/slang-standard-module-config.h.in)
- [tests/functional/codegen.slang](tests/functional/codegen.slang)
- [tests/functional/experimental-feature-required.slang](tests/functional/experimental-feature-required.slang)
- [tests/functional/import-required.slang](tests/functional/import-required.slang)
- [tests/functional/numerics-interoperability.slang](tests/functional/numerics-interoperability.slang)
- [tests/functional/runtime-values.slang](tests/functional/runtime-values.slang)
- [tests/functional/unsized-array.slang](tests/functional/unsized-array.slang)
- [tests/neural/neural-import-smoke.slang](tests/neural/neural-import-smoke.slang)
- [tools/render-test/CMakeLists.txt](tools/render-test/CMakeLists.txt)

</details>



The Slang standard library includes a specialized set of modules located in `source/standard-modules/neural/` designed to facilitate the implementation and execution of neural network layers directly in shaders. These modules leverage Slang's advanced language features such as interfaces, generics, and automatic differentiation to provide a high-performance framework optimized for on-GPU inference and training.

---

## Neural Module Architecture

The neural framework is structured around a hierarchical interface system that abstracts neural network components. This design enables modular construction of networks, allowing layers to be interchangeable regardless of their underlying implementation, ranging from standard floating-point math to GPU cooperative matrix acceleration.

### Core Interfaces and Layers

Below are key interfaces and data abstractions used in the neural modules:

| Interface / Struct | Description | Location (lines) |
|---|---|---|
| `IVector<T>` | Abstraction for vectors with compile-time fixed `Size`, supporting differentiability and linear transforms. | [source/standard-modules/neural/ivector.slang:15-102]() |
| `IPointerLikeAddress<T>` | A `[sealed]` interface abstracting memory access for standard pointers, bindless buffers, or `TensorView`s; offers atomic add and offset calculation. | [source/standard-modules/neural/istorages.slang:48-113]() |
| `IActivation<T>` | Defines differentiable activation functions which support vector-wide evaluation (ReLU, Sigmoid, etc.). | [source/standard-modules/neural/iactivation.slang:11-21]() |
| `IStorageLayout` | Internal marker interface tagging weight storage layouts such as `LinearLayout` and `OptimalLayout`. | [source/standard-modules/neural/istorages.slang:9-12]() |
| `IEncoder<T, int N>` | Interface for feature encoders such as Hash Grid or Permutohedral lattice encoders; transforms inputs into features. | [source/standard-modules/neural/iencoder.slang:8-14]() |

These interfaces provide a flexible foundation for building neural layers where vector operations, memory accesses, activations, and data encodings are uniformly abstracted to enable performance tuning and backend specialization.

---

### System Entity Mapping

The figure below maps common neural concepts in natural language to their corresponding Slang code entities in the neural modules:

```mermaid
%% Neural Framework Entity Map
graph TD
    subgraph "Natural Language Space"
        A["Neural Vector"]
        B["Weight Storage"]
        C["Matrix Math"]
        D["Activation Function"]
        E["Feature Encoder"]
    end

    subgraph "Code Entity Space"
        A --> F["interface IVector"]
        F --> G["struct InlineVector"]
        B --> H["interface IPointerLikeAddress"]
        H --> I["struct BindlessAddress"]
        C --> J["Cooperative Matrix"]
        J --> K["struct WaveTangledVector"]
        D --> L["interface IActivation"]
        L --> M["struct ReLU"]
        E --> N["interface IEncoder"]
        N --> O["struct PermutoEncoder"]
    end

    classDef codefont font-family:monospace;
    class F,G,H,I,K,L,M,N,O codefont;
```
This mapping demonstrates how the Slang neural standard modules organize the abstractions for vectors, storage, accelerated matrix math, activations, and data encoding.

Sources:
[source/standard-modules/neural/ivector.slang:15-20](), [source/standard-modules/neural/inline-vector.slang:10-20](), [source/standard-modules/neural/istorages.slang:48-52](), [source/standard-modules/neural/iactivation.slang:11-15](), [source/standard-modules/neural/activations.slang:27-32](), [source/standard-modules/neural/accelerate-vector-coopmat.slang:21-30](), [source/standard-modules/neural/iencoder.slang:8-10](), [source/standard-modules/neural/permuto-encoder.slang:12-20]()

---

## High-Performance Acceleration

The neural modules utilize hardware-specific acceleration, focusing on matrix-vector multiplications via Slang's cooperative matrix abstractions.

### Cooperative Matrix & Vector Acceleration

*   **`WaveTangledVector`**: This struct emulates a cooperative vector by partitioning computation across a GPU subgroup (warp), leveraging `cooperative_matrix` features. It requires capabilities `cuda_metal_spirv`, `cooperative_matrix`, and `subgroup_basic`. This enables efficient cross-lane data-parallel matrix multiplications on CUDA, Metal, and SPIR-V targets.

*   **Linear Transform Functions**:
    *   `linearTransformOnTarget`: Dispatches computation to either tiled MMA (`TiledMMAHelper`) or standard MMA (`MMAHelper`) implementations depending on storage layout (`OptimalLayout` or not).
    *   `linearTransformBwdOnTarget`: Implements the backward pass of the linear transform, computing gradients of weights and biases efficiently with matrix math.

*   **`OptimalLayout`**: A specialized layout for weight storage where weight matrices are pre-tiled (e.g., into 16x16 tiles), allowing direct loading of weight tiles for MMA operations without intermediate shared memory staging.

All these constructs enable performant GPU execution of core linear algebra operations integral to neural network layers.

### Summarized Data Flow in Acceleration
```mermaid
flowchart TD

    A["Input Vector"]
    B["Weight Matrix (OptimalLayout or LinearLayout)"]
    C["linearTransformOnTarget"]
    D["Output Vector"]

    A --> C
    B --> C
    C --> D
```

This illustrates the high-level dispatch of linear transformations on input vectors and weight matrices inside the accelerated compute kernels.

Sources:
[source/standard-modules/neural/accelerate-vector-coopmat.slang:20-36](), [source/standard-modules/neural/accelerate-vector-coopmat.slang:111-136](), [source/standard-modules/neural/accelerate-vector-coopmat.slang:139-184](), [source/standard-modules/neural/istorages.slang:30-33]()

---

## Storage and Bindless Support

The neural modules support a variety of storage abstractions to facilitate flexible memory access and management:

*   The `IPointerLikeAddress` interface encapsulates different address models such as normal pointers, bindless buffer handles, or wrapped views like `TensorView`. This abstraction carries methods like `atomicAdd` (for accumulating gradients) and `getOffset` (for indexing) to support GPU and runtime-specific memory semantics.

*   Bindless storage utilization is common in training scenarios where weight sets exceed fixed descriptor counts. `IPointerLikeAddress` and its implementations provide this bindless access while preserving atomicity and differentiation support.

*   The interface requires atomic operations on both scalar elements and 2-element vectors, aiding efficient gradient accumulation.

Sources: [source/standard-modules/neural/istorages.slang:48-113]()

---

## Standard Module Build and Deployment Pipeline

The `neural` module is a standard module within Slang, compiled ahead of time as a `.slang-module` for efficiency and distribution.

### Build Process

*   The neural shaders (`*.slang` files) are collected and copied to the build output directory under `slang/` to support the import pattern `import slang.neural;`. [source/standard-modules/neural/CMakeLists.txt:19-31]()
*   Unit tests (`unit-test/*.slang`) are included but not copied; instead, they are resolved via include paths during compile time. [source/standard-modules/neural/CMakeLists.txt:7-8](), [source/standard-modules/neural/CMakeLists.txt:68-69]()
*   Slang uses the `slang-bootstrap` compiler tool to compile neural shaders into the module archive. [source/standard-modules/neural/CMakeLists.txt:43-44]()
*   The core module archive `slang-core-module-without-timestamp.bin` is loaded as a dependency to support core types and capabilities. [source/standard-modules/neural/CMakeLists.txt:53]()

### Build and Deployment Flow Diagram

```mermaid
graph LR
    subgraph "Source Space"
        S1["neural.slang"]
        S2["*.meta.slang"]
        S3["istorages.slang"]
        S4["unit-test/*.slang"]
    end

    subgraph "Build Process (CMake)"
        SG["slang-generate"]
        SB["slang-bootstrap"]
        FID["slang-fiddle"]
        CMAKELISTS["source/standard-modules/neural/CMakeLists.txt"]
    end

    subgraph "Deployment"
        NEURAL_OUTPUT_DIR["${slang_BINARY_DIR}/$<CONFIG>/${slang_library_dir}/${SLANG_STANDARD_MODULE_DIR_NAME}/slang"]
        NEURAL_MODULE_FILE["neural.slang-module"]
    end

    S1 -- "Copied to" --> NEURAL_OUTPUT_DIR
    S3 -- "Copied to" --> NEURAL_OUTPUT_DIR
    S4 -- "Included via -I" --> SB
    CMAKELISTS -- "Defines build steps" --> SB
    SB -- "Outputs" --> NEURAL_MODULE_FILE
    NEURAL_MODULE_FILE -- "Installed to" --> NEURAL_OUTPUT_DIR
    NEURAL_OUTPUT_DIR -- "Contains" --> NEURAL_MODULE_FILE
```

This pipeline illustrates how the neural shaders are compiled into binary modules with `slang-bootstrap` and deployed to the standard module directory. The `CMakeLists.txt` orchestrates the copying of source files and the compilation process.

Sources:
[source/standard-modules/neural/CMakeLists.txt:5-93](), [source/standard-modules/CMakeLists.txt:28-32]()

---

## Shared Library Loading Infrastructure

Although not directly tied to the neural module source code, Slang's runtime includes a shared library loading system that supports module management and downstream compiler integration:

*   **`DefaultSharedLibraryLoader`** singleton implements `ISlangSharedLibraryLoader` to load platform-specific shared libraries by path.
*   **`SharedLibraryUtils`** provides utilities to obtain platform-specific dynamic library names and timestamps for versioning and cache validation.

These support the broader modularity and deployment strategy of Slang, including neural module loading.

Sources:
[source/core/slang-shared-library.h:16-49](), [source/core/slang-shared-library.cpp:131-179]()

---

## Testing and Validation

The neural module has comprehensive tests to validate functionality and automatic differentiation correctness. Some key test files include:

| Test File | Purpose |
|---|---|
| `tests/neural/vector-autodiff-subscript.slang` | Validates forward and backward differentiation through `IVector` subscripts. |
| `source/standard-modules/neural/accelerate-vector-coopmat.slang` | Contains internal unit-test mode enabled by `-DUNIT_TEST` for accelerated vector computations. |
| `tests/neural/permuto-encoder-test-backward.slang` | Tests backward differentiation of the Permutohedral encoder module. |
| `tests/neural/neural-import-smoke.slang` | Smoke test for importing the `neural` module and basic functionality. |

Sources:
[tests/neural/vector-autodiff-subscript.slang:1-80](), [source/standard-modules/neural/accelerate-vector-coopmat.slang:1-3](), [tests/neural/permuto-encoder-test-backward.slang:1-50](), [tests/neural/neural-import-smoke.slang:1-9]()

---

By leveraging Slang's interfaces, generics, and cooperative matrix hardware features, the neural standard modules enable both efficient GPU inference and training-stage differentiation directly in shaders, integrated tightly with the Slang compilation and deployment system.

---

# Page: Target Platforms & Code Generation

# Target Platforms & Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cuda-target.md](docs/cuda-target.md)
- [docs/shader-execution-reordering.md](docs/shader-execution-reordering.md)
- [docs/target-compatibility.md](docs/target-compatibility.md)
- [docs/user-guide/a4-02-reference-capability-atoms.md](docs/user-guide/a4-02-reference-capability-atoms.md)
- [prelude/slang-cpp-prelude.h](prelude/slang-cpp-prelude.h)
- [prelude/slang-cpp-scalar-intrinsics.h](prelude/slang-cpp-scalar-intrinsics.h)
- [prelude/slang-cuda-prelude.h](prelude/slang-cuda-prelude.h)
- [source/slang/slang-emit-cpp.cpp](source/slang/slang-emit-cpp.cpp)
- [source/slang/slang-emit-cpp.h](source/slang/slang-emit-cpp.h)
- [source/slang/slang-emit-cuda.cpp](source/slang/slang-emit-cuda.cpp)
- [source/slang/slang-emit-cuda.h](source/slang/slang-emit-cuda.h)
- [tests/cuda/optix-geometry-index.slang](tests/cuda/optix-geometry-index.slang)
- [tests/cuda/optix-intrinsics-comprehensive.slang](tests/cuda/optix-intrinsics-comprehensive.slang)
- [tests/diagnostics/cuda-half-texture-sample-grad.slang](tests/diagnostics/cuda-half-texture-sample-grad.slang)
- [tests/diagnostics/cuda-half-texture-sample-level.slang](tests/diagnostics/cuda-half-texture-sample-level.slang)
- [tests/diagnostics/cuda-sample-grad-unsupported-overloads.slang](tests/diagnostics/cuda-sample-grad-unsupported-overloads.slang)
- [tests/glsl-intrinsic/raytracing/ser-ext-triangle-vertex-positions-spirv.slang](tests/glsl-intrinsic/raytracing/ser-ext-triangle-vertex-positions-spirv.slang)
- [tests/hlsl-intrinsic/shader-execution-reordering/hit-object-get-object-ray.slang](tests/hlsl-intrinsic/shader-execution-reordering/hit-object-get-object-ray.slang)
- [tests/hlsl-intrinsic/shader-execution-reordering/hit-object-get-triangle-vertex-positions.slang](tests/hlsl-intrinsic/shader-execution-reordering/hit-object-get-triangle-vertex-positions.slang)
- [tests/hlsl-intrinsic/shader-execution-reordering/hit-object-invoke-2arg-spirv.slang](tests/hlsl-intrinsic/shader-execution-reordering/hit-object-invoke-2arg-spirv.slang)
- [tests/hlsl-intrinsic/texture-sample-grad-cuda.slang](tests/hlsl-intrinsic/texture-sample-grad-cuda.slang)

</details>



## Purpose and Scope

This parent page maps Slang’s target-platform and code-generation topics to their backend child pages. It summarizes the target families and how target choice relates to generated code and downstream compilation; backend implementation details belong in the child pages. The capability reference names targets including `cpp`, `cuda`, `glsl`, `hlsl`, `llvm`, `metal`, `slangvm`, `spirv`, and `wgsl`.[docs/user-guide/a4-02-reference-capability-atoms.md:17-52]()

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:17-52]()

## Supported Target Platforms

The target families include graphics and shading-language outputs, CPU-oriented targets, and intermediate or runtime formats. The compatibility reference compares selected features across D3D11, D3D12, Vulkan, CUDA, Metal, and CPU, and notes that OpenGL is not an officially supported target.[docs/target-compatibility.md:1-10]()

The table provides navigation rather than a complete support matrix. Capabilities, shader stages, and target versions are distinct concepts in Slang’s capability reference; actual feature availability can vary by target and version.[docs/user-guide/a4-02-reference-capability-atoms.md:17-56][docs/target-compatibility.md:9-10]()

| Target family | Examples | Child page |
|---|---|---|
| Vulkan and SPIR-V | `spirv` | [SPIR-V & Vulkan](#5.1) |
| DirectX | `hlsl`, DXIL/DXBC | [DXIL/DXBC & DirectX](#5.2) |
| C++ and CPU | `cpp`, `llvm` | [C++ & CPU Targets](#5.3) |
| NVIDIA GPU | `cuda` | [CUDA & NVRTC](#5.4) |
| PyTorch bindings | Generated C++ bindings | [PyTorch C++ Bindings](#5.5) |
| Apple and WebGPU languages | `metal`, `wgsl` | [Metal & WGSL](#5.6) |
| External toolchains | Downstream compilers | [Downstream Compiler Integration](#5.7) |
| WebAssembly | Emscripten and web bindings | [WebAssembly Target](#5.8) |

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:17-52][docs/target-compatibility.md:1-10]()

### From target names to code entities

The following map connects target names used in the capability reference to backend entities explicitly present in the supplied code. It shows the CUDA and C++ emitters; it is not a complete inventory of backend implementation classes.

**Target names and emitter entities**

```mermaid
flowchart LR
    cuda["cuda"] --> CUDASourceEmitter["CUDASourceEmitter"]
    CUDASourceEmitter --> CPPSourceEmitter["CPPSourceEmitter"]
    cpp["cpp"] --> CPPSourceEmitter
    CUDAExtensionTracker["CUDAExtensionTracker"] --> CUDASourceEmitter
```

`CUDASourceEmitter` derives from `CPPSourceEmitter`, and its extension tracker is obtained through the code-generation context.[source/slang/slang-emit-cuda.h:44-72] The capability reference identifies `cuda` and `cpp` as target names.[docs/user-guide/a4-02-reference-capability-atoms.md:21-28]()

Sources: [source/slang/slang-emit-cuda.h:44-72][docs/user-guide/a4-02-reference-capability-atoms.md:21-28]()

### Target selection and generated artifacts

CUDA illustrates how a target can name either source output or a compiled artifact: the CUDA target is `SLANG_CUDA_SOURCE`, PTX is `SLANG_PTX`, and NVRTC is identified as a pass-through compiler. The CUDA emitter also uses `CUDAExtensionTracker` to record requirements such as a minimum SM version.[docs/cuda-target.md:29-39][source/slang/slang-emit-cuda.h:10-35]()

**CUDA target names and compiler entities**

```mermaid
flowchart LR
    SLANG_CUDA_SOURCE["SLANG_CUDA_SOURCE"] --> CUDASourceEmitter["CUDASourceEmitter"]
    CUDASourceEmitter --> CUDA_source["CUDA source"]
    CUDA_source --> SLANG_PASS_THROUGH_NVRTC["SLANG_PASS_THROUGH_NVRTC"]
    SLANG_PASS_THROUGH_NVRTC --> SLANG_PTX["SLANG_PTX"]
    CUDAExtensionTracker["CUDAExtensionTracker"] --> SM_version["Required CUDA SM version"]
```

The CUDA documentation describes NVRTC use for PTX generation and the pass-through route from CUDA source to PTX.[docs/cuda-target.md:29-39]() `CUDAExtensionTracker::requireSMVersion` records a required minimum version, while `finalize` applies a minimum SM version when half support is required.[source/slang/slang-emit-cuda.h:28-35][source/slang/slang-emit-cuda.cpp:101-111]()

Sources: [docs/cuda-target.md:29-39][source/slang/slang-emit-cuda.h:28-35][source/slang/slang-emit-cuda.cpp:101-111]()

## Code Generation Pipeline Architecture

At a high level, target-specific code generation maps Slang constructs to target-language or artifact conventions. The supplied C++ emitter defines target-specific type-name mapping, while the CUDA emitter specializes that emitter for CUDA syntax and types.[source/slang/slang-emit-cpp.h:12-16][source/slang/slang-emit-cpp.cpp:73-115][source/slang/slang-emit-cuda.h:44-60][source/slang/slang-emit-cuda.cpp:114-169]()

The CUDA path can produce CUDA source or PTX through NVRTC; other targets and their legalization and emission details are covered by the child pages.[docs/cuda-target.md:29-39]()

**High-level target output relationships**

```mermaid
flowchart LR
    Slang["Slang program"] --> Target["Selected target"]
    Target --> Source["Target source output"]
    Target --> Artifact["Target artifact"]
    Source --> DownstreamCompiler["Downstream compiler integration"]
    Artifact --> Runtime["Target runtime or platform"]
```

This is a conceptual overview, not a claim that every target follows the same compilation route. CUDA’s documented route uses NVRTC for PTX, while the capability reference lists multiple target languages and formats.[docs/cuda-target.md:29-39][docs/user-guide/a4-02-reference-capability-atoms.md:17-52]()

Sources: [docs/cuda-target.md:29-39][docs/user-guide/a4-02-reference-capability-atoms.md:17-52]()

## Source Emitter Class Hierarchy

The supplied source defines `CPPSourceEmitter` as a subclass of `CLikeSourceEmitter` and `CUDASourceEmitter` as a subclass of `CPPSourceEmitter`. The CUDA emitter overrides target-specific emission behavior and provides CUDA built-in type mappings.[source/slang/slang-emit-cpp.h:12-16][source/slang/slang-emit-cuda.h:44-60][source/slang/slang-emit-cuda.h:74-106][source/slang/slang-emit-cuda.cpp:114-169]()

**Emitter inheritance shown by supplied code**

```mermaid
classDiagram
    class CLikeSourceEmitter
    class CPPSourceEmitter
    class CUDASourceEmitter
    CLikeSourceEmitter <|-- CPPSourceEmitter
    CPPSourceEmitter <|-- CUDASourceEmitter
```

Sources: [source/slang/slang-emit-cpp.h:12-16][source/slang/slang-emit-cuda.h:44-60]()

## Target-Specific IR Legalization

Target compatibility is not uniform: the compatibility reference lists differing feature support across D3D11, D3D12, Vulkan, CUDA, Metal, and CPU. It also notes that feature support may depend on target-specific extensions, shader models, or other conditions.[docs/target-compatibility.md:9-47]()

For details on individual backend transformations and constraints, see the relevant child pages: [SPIR-V & Vulkan](#5.1), [DXIL/DXBC & DirectX](#5.2), [C++ & CPU Targets](#5.3), [CUDA & NVRTC](#5.4), and [Metal & WGSL](#5.6).

Sources: [docs/target-compatibility.md:9-47]()

### SPIR-V & Vulkan

The capability reference lists `spirv` as a code-generation target and enumerates SPIR-V version capabilities. For backend emission, legalization, descriptor sets, and Vulkan-specific behavior, see [SPIR-V & Vulkan](#5.1). [docs/user-guide/a4-02-reference-capability-atoms.md:45-47][docs/user-guide/a4-02-reference-capability-atoms.md:197-219]()

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:45-47][docs/user-guide/a4-02-reference-capability-atoms.md:197-219]()

### DXIL/DXBC & DirectX

The compatibility reference distinguishes D3D11 and D3D12 support and describes shader-model-dependent feature availability. For HLSL emission, DXIL/DXBC, compiler integration, and DirectX-specific targeting, see [DXIL/DXBC & DirectX](#5.2). [docs/target-compatibility.md:3-10][docs/target-compatibility.md:61-77]()

Sources: [docs/target-compatibility.md:3-10][docs/target-compatibility.md:61-77]()

### C++ & CPU Targets

The `CPPSourceEmitter` is a `CLikeSourceEmitter` subclass. Its source includes an ABI discussion that distinguishes varying entry-point parameters, uniforms, thread-shared values, and thread-local values; its header also declares witness-table emission.[source/slang/slang-emit-cpp.h:12-16][source/slang/slang-emit-cpp.h:78-82][source/slang/slang-emit-cpp.cpp:14-63]()

For the C++ prelude, host code generation, witness tables, and LLVM-based CPU execution, see [C++ & CPU Targets](#5.3).

Sources: [source/slang/slang-emit-cpp.h:12-16][source/slang/slang-emit-cpp.h:78-82][source/slang/slang-emit-cpp.cpp:14-63]()

### CUDA & NVRTC

`CUDASourceEmitter` specializes `CPPSourceEmitter`, and `CUDAExtensionTracker` records type and SM-version requirements.[source/slang/slang-emit-cuda.h:10-35][source/slang/slang-emit-cuda.h:44-72]() The CUDA documentation describes CUDA source and PTX targets and NVRTC pass-through compilation.[docs/cuda-target.md:29-39]()

For source emission, prelude behavior, NVRTC, PTX, and OptiX support, see [CUDA & NVRTC](#5.4).

Sources: [source/slang/slang-emit-cuda.h:10-35][source/slang/slang-emit-cuda.h:44-72][docs/cuda-target.md:29-39]()

### PyTorch C++ Bindings

PyTorch C++ bindings are a separate topic in this section’s child-page structure. For binding generation and its associated implementation details, see [PyTorch C++ Bindings](#5.5).

Sources: [source/slang/slang-emit-cpp.h:12-16]()

### Metal & WGSL

The capability reference lists `metal` and `wgsl` as code-generation targets.[docs/user-guide/a4-02-reference-capability-atoms.md:39-52]() For their emitters, legalization, and varying-parameter handling, see [Metal & WGSL](#5.6).

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:39-52]()

## Prelude and Meta-Language Integration

The supplied CUDA prelude defines CUDA-oriented types and macros, including `FixedArray`, `Array`, texture and sampler placeholders, and optional includes for half, FP8, BF16, and OptiX support.[prelude/slang-cuda-prelude.h:21-44][prelude/slang-cuda-prelude.h:141-197]() The C++ prelude contains compiler and platform detection and establishes common export and platform macros.[prelude/slang-cpp-prelude.h:32-52][prelude/slang-cpp-prelude.h:65-117][prelude/slang-cpp-prelude.h:119-168]()

For the broader prelude system and its use in host and target code generation, see [C++ & CPU Targets](#5.3) and [CUDA & NVRTC](#5.4).

**Prelude examples and their target contexts**

```mermaid
flowchart LR
    cpp["cpp"] --> slang_cpp_prelude_h["slang-cpp-prelude.h"]
    cuda["cuda"] --> slang_cuda_prelude_h["slang-cuda-prelude.h"]
    slang_cpp_prelude_h --> PlatformMacros["Compiler and platform macros"]
    slang_cuda_prelude_h --> CUDA_types["CUDA types and macros"]
```

Sources: [prelude/slang-cpp-prelude.h:32-52][prelude/slang-cpp-prelude.h:65-117][prelude/slang-cpp-prelude.h:119-168][prelude/slang-cuda-prelude.h:21-44][prelude/slang-cuda-prelude.h:141-197]()

## Target-Specific Type Mappings

Backend type mappings adapt Slang types to target-language forms. For example, `CPPSourceEmitter::getBuiltinTypeName` maps IR types to C++ spellings, while `CUDASourceEmitter::getBuiltinTypeName` maps CUDA types such as half, FP8, and BF16 to CUDA spellings.[source/slang/slang-emit-cpp.cpp:73-115][source/slang/slang-emit-cuda.cpp:114-169]()

For backend-specific mappings and resource representations, see the corresponding child pages.

Sources: [source/slang/slang-emit-cpp.cpp:73-115][source/slang/slang-emit-cuda.cpp:114-169]()

### Declarator Management

`CPPSourceEmitter` overrides C-like emitter methods for types, parameters, operands, and declarations, and exposes helpers for entry-point signatures and prototypes.[source/slang/slang-emit-cpp.h:57-76][source/slang/slang-emit-cpp.h:118-141]() The details of declarator construction are covered in [C++ & CPU Targets](#5.3).

Sources: [source/slang/slang-emit-cpp.h:57-76][source/slang/slang-emit-cpp.h:118-141]()

### Memory Qualifiers

Memory qualifiers and their target-specific interpretation are backend details. For platform-specific resource and qualifier behavior, see [SPIR-V & Vulkan](#5.1), [DXIL/DXBC & DirectX](#5.2), and [Metal & WGSL](#5.6).

Sources: [docs/target-compatibility.md:9-10]()

## Downstream Compiler Integration

Some targets involve a downstream compiler step. The CUDA documentation specifically describes NVRTC as the pass-through compiler for producing PTX from CUDA source and notes that NVRTC must be available to Slang.[docs/cuda-target.md:29-39]() For the compiler interface, discovery, loading, and other toolchains, see [Downstream Compiler Integration](#5.7).

Sources: [docs/cuda-target.md:29-39]()

## WebAssembly Target

WebAssembly and Emscripten are covered by the [WebAssembly Target](#5.8) child page, which details the build target, bindings, and web examples.

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:17-52]()

## Summary Table of Target Backends and Related Files

| Target area | Code entities or target names evidenced here | Child page |
|---|---|---|
| SPIR-V | `spirv` | [SPIR-V & Vulkan](#5.1) |
| DirectX | `hlsl`; D3D11 and D3D12 compatibility | [DXIL/DXBC & DirectX](#5.2) |
| C++ / CPU | `cpp`; `CPPSourceEmitter` | [C++ & CPU Targets](#5.3) |
| CUDA | `cuda`; `CUDASourceEmitter`; `CUDAExtensionTracker` | [CUDA & NVRTC](#5.4) |
| PyTorch | C++ bindings | [PyTorch C++ Bindings](#5.5) |
| Metal / WGSL | `metal`; `wgsl` | [Metal & WGSL](#5.6) |
| Downstream compilers | NVRTC pass-through documented for CUDA-to-PTX | [Downstream Compiler Integration](#5.7) |
| WebAssembly | Child-page topic | [WebAssembly Target](#5.8) |

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:17-52][docs/target-compatibility.md:1-10][source/slang/slang-emit-cpp.h:12-16][source/slang/slang-emit-cuda.h:10-35][source/slang/slang-emit-cuda.h:44-72][docs/cuda-target.md:29-39]()

This page is an entry point to Slang’s target-specific code-generation topics. Use the child pages for backend implementation details, constraints, and toolchain behavior.

Sources: [docs/user-guide/a4-02-reference-capability-atoms.md:17-52][docs/target-compatibility.md:1-10]

---

# Page: SPIR-V & Vulkan

# SPIR-V & Vulkan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-container-consistency.yml](.github/workflows/check-container-consistency.yml)
- [.github/workflows/check-formatting.yml](.github/workflows/check-formatting.yml)
- [.github/workflows/check-spirv-generated.yml](.github/workflows/check-spirv-generated.yml)
- [.github/workflows/check-toc.yml](.github/workflows/check-toc.yml)
- [docs/build_toc.sh](docs/build_toc.sh)
- [docs/update_spirv.md](docs/update_spirv.md)
- [external/glslang-generated/glslang/build_info.h](external/glslang-generated/glslang/build_info.h)
- [external/spirv-tools-generated/build-version.inc](external/spirv-tools-generated/build-version.inc)
- [external/spirv-tools-generated/core_tables_body.inc](external/spirv-tools-generated/core_tables_body.inc)
- [external/spirv-tools-generated/core_tables_header.inc](external/spirv-tools-generated/core_tables_header.inc)
- [external/spirv-tools-generated/generators.inc](external/spirv-tools-generated/generators.inc)
- [external/spirv-tools-generated/options-pinned.h](external/spirv-tools-generated/options-pinned.h)
- [extras/check-spirv-generated.sh](extras/check-spirv-generated.sh)
- [extras/claude.md](extras/claude.md)
- [extras/claude.sh](extras/claude.sh)
- [extras/repro-remix.md](extras/repro-remix.md)
- [extras/repro-remix.sh](extras/repro-remix.sh)
- [extras/update-spirv-tools.sh](extras/update-spirv-tools.sh)
- [source/slang/slang-emit-spirv-ops-debug-info-ext.h](source/slang/slang-emit-spirv-ops-debug-info-ext.h)
- [source/slang/slang-emit-spirv-ops.h](source/slang/slang-emit-spirv-ops.h)
- [source/slang/slang-ir-insert-debug-value-store.cpp](source/slang/slang-ir-insert-debug-value-store.cpp)
- [source/slang/slang-ir-insert-debug-value-store.h](source/slang/slang-ir-insert-debug-value-store.h)
- [tests/bugs/spirv-debug-info.slang](tests/bugs/spirv-debug-info.slang)
- [tests/bugs/spirv-opt-SROA-of-globals.slang](tests/bugs/spirv-opt-SROA-of-globals.slang)
- [tests/bugs/vk-structured-buffer-load.hlsl](tests/bugs/vk-structured-buffer-load.hlsl)
- [tests/bugs/vk-structured-buffer-load.hlsl.glsl](tests/bugs/vk-structured-buffer-load.hlsl.glsl)
- [tests/glsl-intrinsic/debug-printf.slang](tests/glsl-intrinsic/debug-printf.slang)
- [tests/hlsl-intrinsic/wave-multi/wave-multi-prefix.slang](tests/hlsl-intrinsic/wave-multi/wave-multi-prefix.slang)
- [tests/hlsl/debug-levels-dxc.slang](tests/hlsl/debug-levels-dxc.slang)
- [tests/language-feature/let-debug-info.slang](tests/language-feature/let-debug-info.slang)
- [tests/language-feature/overload-resolution.slang](tests/language-feature/overload-resolution.slang)
- [tests/optimization/arrray-storage-lowering.slang](tests/optimization/arrray-storage-lowering.slang)
- [tests/spirv/address-space-specialize.slang](tests/spirv/address-space-specialize.slang)
- [tests/spirv/debug-info-enum.slang](tests/spirv/debug-info-enum.slang)
- [tests/spirv/debug-info.slang](tests/spirv/debug-info.slang)
- [tests/spirv/debug-levels.slang](tests/spirv/debug-levels.slang)
- [tests/spirv/debug-printf.slang](tests/spirv/debug-printf.slang)
- [tests/spirv/debug-resource-aliases.slang](tests/spirv/debug-resource-aliases.slang)
- [tests/spirv/debug-type-pointer-2.slang](tests/spirv/debug-type-pointer-2.slang)
- [tests/spirv/debug-type-pointer.slang](tests/spirv/debug-type-pointer.slang)
- [tests/spirv/debug-value-dynamic-index.slang](tests/spirv/debug-value-dynamic-index.slang)
- [tests/spirv/debug-value-unsupported-operand.slang](tests/spirv/debug-value-unsupported-operand.slang)
- [tests/spirv/debug-variable-scope.slang](tests/spirv/debug-variable-scope.slang)
- [tests/spirv/explicit-context-validation-builtin-compute-glsl.slang](tests/spirv/explicit-context-validation-builtin-compute-glsl.slang)
- [tests/spirv/explicit-context-validation-builtin-compute-hlsl.slang](tests/spirv/explicit-context-validation-builtin-compute-hlsl.slang)
- [tests/spirv/explicit-context-validation-builtin-vertex-glsl.slang](tests/spirv/explicit-context-validation-builtin-vertex-glsl.slang)
- [tests/spirv/explicit-context-validation-groupshared.slang](tests/spirv/explicit-context-validation-groupshared.slang)
- [tests/spirv/explicit-context-validation-raytracing-glsl.slang](tests/spirv/explicit-context-validation-raytracing-glsl.slang)
- [tests/spirv/i64-structured-buffer.slang](tests/spirv/i64-structured-buffer.slang)
- [tests/spirv/infinite-loop.slang](tests/spirv/infinite-loop.slang)
- [tests/spirv/subgroup-size-2.slang](tests/spirv/subgroup-size-2.slang)
- [tests/spirv/subgroup-size.slang](tests/spirv/subgroup-size.slang)
- [tests/spirv/tessellation.slang](tests/spirv/tessellation.slang)
- [tests/vkray/builtin-volatile-semantics.slang](tests/vkray/builtin-volatile-semantics.slang)
- [tests/vkray/miss.slang.glsl](tests/vkray/miss.slang.glsl)

</details>



## Purpose and Scope

This page describes the SPIR-V-related code and supporting artifacts visible in the supplied source excerpts. It focuses on SPIR-V instruction construction, non-semantic debug instructions, generated SPIRV-Tools tables, and the documented workflow for updating and validating generated SPIR-V files. The available excerpts do not expose the implementation details for descriptor-set assignment, push constants, inline `spirv-asm`, or the SPIR-V legalization and varying-parameter legalization passes; those topics are identified below without inferring their behavior.

Sources: [source/slang/slang-emit-spirv-ops.h:1-20](), [source/slang/slang-emit-spirv-ops-debug-info-ext.h:1-15](), [docs/update_spirv.md:1-13]()

---

## SPIR-V Emission and Module Instructions

The supplied SPIR-V operation helpers construct instructions through `emitInst` or `emitInstMemoized`. The helpers cover module-level operations such as `OpExtension`, `OpExtInstImport`, `OpMemoryModel`, `OpEntryPoint`, and `OpCapability`, as well as type instructions such as `OpTypeVoid`, `OpTypeBool`, `OpTypeInt`, `OpTypeFloat`, and `OpTypeVector`. The entry-point helper accepts an execution model, entry-point operand, name, and interface list; the type helpers place memoized types in `SpvLogicalSectionID::ConstantsAndTypes`. [source/slang/slang-emit-spirv-ops.h:35-75](), [source/slang/slang-emit-spirv-ops.h:78-149]()

### From operation names to helper entities

This diagram associates SPIR-V concepts with the helper functions present in `slang-emit-spirv-ops.h`.

```mermaid
flowchart LR
    "Declare capability" --> "emitOpCapability"
    "Declare extension" --> "emitOpExtension"
    "Import extended instruction set" --> "emitOpExtInstImport"
    "Set address and memory models" --> "emitOpMemoryModel"
    "Declare shader entry point" --> "emitOpEntryPoint"
    "Create memoized scalar and vector types" --> "emitOpTypeVoid / emitOpTypeBool / emitOpTypeInt / emitOpTypeFloat / emitOpTypeVector"
    "emitOpCapability" --> "emitInst"
    "emitOpExtension" --> "emitInst"
    "emitOpExtInstImport" --> "emitInst"
    "emitOpMemoryModel" --> "emitInst"
    "emitOpEntryPoint" --> "emitInst"
    "emitOpTypeVoid / emitOpTypeBool / emitOpTypeInt / emitOpTypeFloat / emitOpTypeVector" --> "emitInstMemoized"
```

Sources: [source/slang/slang-emit-spirv-ops.h:35-75](), [source/slang/slang-emit-spirv-ops.h:78-149]()

### Instruction helper patterns

| Helper pattern | Role shown in the supplied code |
|---|---|
| `emitOpExtension` | Emits `SpvOpExtension` with a supplied extension name. [source/slang/slang-emit-spirv-ops.h:35-39]() |
| `emitOpExtInstImport` | Emits `SpvOpExtInstImport` with a result ID and supplied instruction-set name. [source/slang/slang-emit-spirv-ops.h:41-45]() |
| `emitOpMemoryModel` | Emits `SpvOpMemoryModel` with addressing and memory models. [source/slang/slang-emit-spirv-ops.h:47-55]() |
| `emitOpEntryPoint` | Emits `SpvOpEntryPoint`; compile-time checks require a singular entry-point operand and plural interface operands. [source/slang/slang-emit-spirv-ops.h:57-70]() |
| `emitOpCapability` | Emits `SpvOpCapability` with a `SpvCapability`. [source/slang/slang-emit-spirv-ops.h:72-76]() |
| `emitOpType*` scalar/vector helpers | Use `emitInstMemoized` and the `ConstantsAndTypes` logical section. [source/slang/slang-emit-spirv-ops.h:78-149]() |

Sources: [source/slang/slang-emit-spirv-ops.h:35-149]()

---

## Vulkan Resources, Descriptor Sets, and Push Constants

Descriptor-set and binding assignment, push-constant lowering, and the relationship between Slang layout data and SPIR-V decorations are within this page’s intended scope. The supplied excerpts do not include the relevant implementation or call sites, so no specific mapping rules or function names can be established here.

The test fixture demonstrates a Vulkan-oriented SPIR-V assembly target for a ray-tracing shader: its test directive requests `-target spirv-assembly`, specifies the `closesthit` stage, and selects `glsl_460+GL_NV_ray_tracing`. The fixture also checks for an `OpEntryPoint` in SPIR-V output. [tests/bugs/vk-structured-buffer-load.hlsl:1-6]() Its expected GLSL output includes a `std430` buffer declaration at `binding = 1`, a ray payload input, and a hit-attribute declaration. [tests/bugs/vk-structured-buffer-load.hlsl.glsl:1-25]()

| Visible example | Evidence in supplied fixture |
|---|---|
| SPIR-V assembly target | The test uses `-target spirv-assembly`. [tests/bugs/vk-structured-buffer-load.hlsl:1]() |
| Ray-tracing stage/profile | The test specifies `-stage closesthit` and `glsl_460+GL_NV_ray_tracing`. [tests/bugs/vk-structured-buffer-load.hlsl:1]() |
| Structured-buffer GLSL output | The expected output declares `layout(std430, binding = 1) readonly buffer`. [tests/bugs/vk-structured-buffer-load.hlsl.glsl:5-7]() |
| Ray-tracing GLSL interface variables | The expected output declares a ray payload input and hit attribute. [tests/bugs/vk-structured-buffer-load.hlsl.glsl:13-25]() |

Sources: [tests/bugs/vk-structured-buffer-load.hlsl:1-6](), [tests/bugs/vk-structured-buffer-load.hlsl.glsl:1-25]()

---

## SPIR-V Legalization and Varying Parameters

SPIR-V legalization and varying-parameter legalization are named areas of this page, but their implementations and pass ordering are not present in the supplied file excerpts. Accordingly, this page does not assert which transformations those passes perform or how they are scheduled.

The supplied test shows one SPIR-V-related test path: `vk-structured-buffer-load.hlsl` has both a SPIR-V compilation check and a cross-compile directive that targets SPIR-V assembly. [tests/bugs/vk-structured-buffer-load.hlsl:1-6]() It does not, by itself, identify the legalization functions or establish their behavior.

### Concept-to-code mapping available from the supplied excerpts

```mermaid
flowchart TB
    "Vulkan ray-tracing shader test" --> "tests/bugs/vk-structured-buffer-load.hlsl"
    "SPIR-V output check" --> "SPV: OpEntryPoint"
    "SPIR-V assembly cross-compile" --> "-target spirv-assembly"
    "Expected GLSL rendering of resource and ray interfaces" --> "tests/bugs/vk-structured-buffer-load.hlsl.glsl"
    "SPIR-V legalization implementation" -. "not shown in supplied excerpts" .-> "implementation details unavailable"
    "Varying parameter legalization implementation" -. "not shown in supplied excerpts" .-> "implementation details unavailable"
```

Sources: [tests/bugs/vk-structured-buffer-load.hlsl:1-6](), [tests/bugs/vk-structured-buffer-load.hlsl.glsl:1-25]()

---

## Capabilities, Extensions, and Generated SPIR-V Metadata

The operation helpers expose construction of `OpCapability` and `OpExtension` instructions. `emitOpCapability` accepts a `SpvCapability`; `emitOpExtension` accepts an extension name. [source/slang/slang-emit-spirv-ops.h:35-39](), [source/slang/slang-emit-spirv-ops.h:72-76]()

Generated SPIRV-Tools files provide metadata used by the external tools integration. The generated header excerpt defines `PrintingClass` and an `Extension` enumeration containing extension identifiers, including `kSPV_KHR_cooperative_matrix` and `kSPV_INTEL_inline_assembly`. [external/spirv-tools-generated/core_tables_header.inc:1-30](), [external/spirv-tools-generated/core_tables_header.inc:129-164]() The generated body excerpt maps extension enum values to string-table ranges through `ExtensionToIndexRange`. [external/spirv-tools-generated/core_tables_body.inc:1-10]()

The generated version include identifies the bundled generated SPIRV-Tools version as `v2026.4` and gives its associated version string. [external/spirv-tools-generated/build-version.inc:1]()

Sources: [source/slang/slang-emit-spirv-ops.h:35-39](), [source/slang/slang-emit-spirv-ops.h:72-76](), [external/spirv-tools-generated/core_tables_header.inc:1-30](), [external/spirv-tools-generated/core_tables_header.inc:129-164](), [external/spirv-tools-generated/core_tables_body.inc:1-10](), [external/spirv-tools-generated/build-version.inc:1]()

---

## Inline SPIR-V Assembly

The generated SPIRV-Tools extension metadata includes `kSPV_INTEL_inline_assembly`. [external/spirv-tools-generated/core_tables_header.inc:125-131]() That identifier is metadata for an extension; the supplied excerpts do not show Slang’s `spirv-asm` source syntax, parser, IR representation, or emission path. Therefore, the presence of the generated extension identifier should not be taken as evidence of how Slang inline assembly is implemented.

Sources: [external/spirv-tools-generated/core_tables_header.inc:125-131]()

---

## Debug Information

The SPIR-V debug helper header implements non-semantic debug instructions by emitting `SpvOpExtInst` operations with a supplied instruction-set operand and numeric instruction opcode. For example, `emitOpDebugCompilationUnit` uses opcode `1`, `emitOpDebugSource` uses opcode `35`, and `emitOpDebugLine` uses opcode `103`. [source/slang/slang-emit-spirv-ops-debug-info-ext.h:15-40](), [source/slang/slang-emit-spirv-ops-debug-info-ext.h:42-74](), [source/slang/slang-emit-spirv-ops-debug-info-ext.h:88-115]()

The helper set also includes operations for debug functions and their definitions, lexical blocks, and function types. [source/slang/slang-emit-spirv-ops-debug-info-ext.h:117-197](), [source/slang/slang-emit-spirv-ops-debug-info-ext.h:199-249]()

### Debug-value support in IR

`DebugValueStoreContext::isDebuggableType` classifies several IR types for debug support. The shown cases include structs whose fields are all debuggable, arrays whose element types are debuggable, vectors, matrices, pointers, generic parameters, enums based on their tag type, and basic types. [source/slang/slang-ir-insert-debug-value-store.cpp:22-104]()

The same file separately recognizes leaf texture and sampler-state types as supported opaque debug handles. Its comment distinguishes these from the broader resource-type legalization classifier and notes that such handles do not have a backing `OpVariable`. [source/slang/slang-ir-insert-debug-value-store.cpp:106-124]()

`insertDebugValueStore` starts from a function’s first block, requires a function debug location, obtains the associated debug function decoration, and iterates over block parameters to prepare parameter debug variables. [source/slang/slang-ir-insert-debug-value-store.cpp:127-169]()

### Debug-information data flow

```mermaid
flowchart LR
    "IR function parameters and type information" --> "DebugValueStoreContext::insertDebugValueStore"
    "DebugValueStoreContext::isDebuggableType" --> "Debug variable eligibility"
    "DebugValueStoreContext::isDebugVarTypeSupported" --> "Debug variable eligibility including texture and sampler handles"
    "DebugValueStoreContext::insertDebugValueStore" --> "IR debug variables and parameter mapping"
    "NonSemantic.Shader.DebugInfo instruction helpers" --> "emitOpDebugCompilationUnit / emitOpDebugSource / emitOpDebugLine"
    "emitOpDebugCompilationUnit / emitOpDebugSource / emitOpDebugLine" --> "SpvOpExtInst"
```

Sources: [source/slang/slang-ir-insert-debug-value-store.cpp:22-24](), [source/slang/slang-ir-insert-debug-value-store.cpp:106-169](), [source/slang/slang-emit-spirv-ops-debug-info-ext.h:15-40](), [source/slang/slang-emit-spirv-ops-debug-info-ext.h:42-74](), [source/slang/slang-emit-spirv-ops-debug-info-ext.h:88-115]()

---

## Updating and Validating SPIR-V Dependencies

The repository documentation identifies three SPIR-V-related external directories: `external/spirv-headers`, `external/spirv-tools`, and `external/spirv-tools-generated`. [docs/update_spirv.md:3-9]() The update procedure synchronizes SPIRV-Tools and SPIRV-Headers, builds SPIRV-Tools to generate files, copies generated headers and include files into `external/spirv-tools-generated`, then builds Slang and runs `slang-test`. [docs/update_spirv.md:11-39](), [docs/update_spirv.md:70-103]()

The documentation warns not to name the SPIRV-Tools CMake build directory `build`, because the dependency synchronization step uses that directory for Chromium build files; mixing those files with generated outputs could cause orphaned-file validation failures. [docs/update_spirv.md:52-57]()

The described CI check runs when relevant SPIR-V submodules, generated files, or check machinery change. It verifies that the SPIRV-Headers commit matches the revision expected by SPIRV-Tools and compares regenerated files against committed generated files. [docs/update_spirv.md:126-163]()

### Dependency update and verification flow

```mermaid
flowchart TB
    "external/spirv-tools and external/spirv-headers" --> "Build SPIRV-Tools in build-generated"
    "Build SPIRV-Tools in build-generated" --> "Generated headers and include files"
    "Generated headers and include files" --> "external/spirv-tools-generated"
    "Updated SPIR-V dependencies" --> "Build Slang"
    "Build Slang" --> "slang-test with SPIR-V validation enabled"
    "Changed SPIR-V dependencies or generated files" --> "Check SPIRV Generated Files CI"
    "Check SPIRV Generated Files CI" --> "Regenerate and compare generated outputs"
```

Sources: [docs/update_spirv.md:3-9](), [docs/update_spirv.md:36-39](), [docs/update_spirv.md:52-57](), [docs/update_spirv.md:70-103](), [docs/update_spirv.md:126-163]()

---

## Summary: Code Entities and Concepts

```mermaid
flowchart LR
    "SPIR-V module instruction construction" --> "source/slang/slang-emit-spirv-ops.h"
    "Module and type operation helpers" --> "emitOpCapability / emitOpExtension / emitOpMemoryModel / emitOpEntryPoint / emitOpType*"
    "Non-semantic debug instruction construction" --> "source/slang/slang-emit-spirv-ops-debug-info-ext.h"
    "Debug instruction helpers" --> "emitOpDebugCompilationUnit / emitOpDebugSource / emitOpDebugLine / emitOpDebugFunction"
    "IR debug-value eligibility and insertion" --> "source/slang/slang-ir-insert-debug-value-store.cpp"
    "Debug-value classifier" --> "DebugValueStoreContext::isDebuggableType / isDebugVarTypeSupported"
    "Generated SPIRV-Tools metadata" --> "external/spirv-tools-generated/core_tables_header.inc"
    "SPIR-V dependency update procedure" --> "docs/update_spirv.md"
    "Vulkan ray-tracing SPIR-V test" --> "tests/bugs/vk-structured-buffer-load.hlsl"
```

Sources: [source/slang/slang-emit-spirv-ops.h:35-149](), [source/slang/slang-emit-spirv-ops-debug-info-ext.h:15-40](), [source/slang/slang-emit-spirv-ops-debug-info-ext.h:42-115](), [source/slang/slang-emit-spirv-ops-debug-info-ext.h:117-197](), [source/slang/slang-ir-insert-debug-value-store.cpp:22-24](), [source/slang/slang-ir-insert-debug-value-store.cpp:106-169](), [external/spirv-tools-generated/core_tables_header.inc:1-30](), [docs/update_spirv.md:1-13](), [tests/bugs/vk-structured-buffer-load.hlsl:1-6]()

---

## References

- `source/slang/slang-emit-spirv-ops.h` — SPIR-V operation construction helpers. [source/slang/slang-emit-spirv-ops.h:35-149]()
- `source/slang/slang-emit-spirv-ops-debug-info-ext.h` — Non-semantic debug instruction helpers. [source/slang/slang-emit-spirv-ops-debug-info-ext.h:15-249]()
- `source/slang/slang-ir-insert-debug-value-store.cpp` — IR debug type classification and debug-value-store insertion. [source/slang/slang-ir-insert-debug-value-store.cpp:22-169]()
- `external/spirv-tools-generated/core_tables_header.inc` — Generated SPIR-V extension and printing-class identifiers. [external/spirv-tools-generated/core_tables_header.inc:1-30](), [external/spirv-tools-generated/core_tables_header.inc:125-164]()
- `external/spirv-tools-generated/core_tables_body.inc` — Generated extension-name lookup table. [external/spirv-tools-generated/core_tables_body.inc:1-10]()
- `external/spirv-tools-generated/build-version.inc` — Generated SPIRV-Tools version information. [external/spirv-tools-generated/build-version.inc:1]()
- `docs/update_spirv.md` — Dependency update, generated-file synchronization, and validation workflow. [docs/update_spirv.md:1-13](), [docs/update_spirv.md:70-103](), [docs/update_spirv.md:126-163]()
- `tests/bugs/vk-structured-buffer-load.hlsl` — SPIR-V and SPIR-V-assembly ray-tracing test directives. [tests/bugs/vk-structured-buffer-load.hlsl:1-6]()
- `tests/bugs/vk-structured-buffer-load.hlsl.glsl` — Expected GLSL resource and ray-tracing declarations. [tests/bugs/vk-structured-buffer-load.hlsl.glsl:1-25]()

---

# Page: DXIL/DXBC & DirectX

# DXIL/DXBC & DirectX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/compiler-core/slang-artifact.h](source/compiler-core/slang-artifact.h)
- [source/compiler-core/slang-downstream-compiler.cpp](source/compiler-core/slang-downstream-compiler.cpp)
- [source/compiler-core/slang-downstream-compiler.h](source/compiler-core/slang-downstream-compiler.h)
- [source/compiler-core/slang-dxc-compiler.cpp](source/compiler-core/slang-dxc-compiler.cpp)
- [source/compiler-core/slang-fxc-compiler.cpp](source/compiler-core/slang-fxc-compiler.cpp)
- [source/compiler-core/slang-gcc-compiler-util.cpp](source/compiler-core/slang-gcc-compiler-util.cpp)
- [source/compiler-core/slang-glslang-compiler.cpp](source/compiler-core/slang-glslang-compiler.cpp)
- [source/compiler-core/slang-nvrtc-compiler.cpp](source/compiler-core/slang-nvrtc-compiler.cpp)
- [source/compiler-core/slang-visual-studio-compiler-util.cpp](source/compiler-core/slang-visual-studio-compiler-util.cpp)
- [source/core/slang-writer.cpp](source/core/slang-writer.cpp)
- [source/core/slang-writer.h](source/core/slang-writer.h)
- [source/slang-glslang/slang-glslang.cpp](source/slang-glslang/slang-glslang.cpp)
- [source/slang-glslang/slang-glslang.h](source/slang-glslang/slang-glslang.h)
- [tests/cuda/optix-cluster.slang](tests/cuda/optix-cluster.slang)
- [tests/cuda/optix-coopvec.slang](tests/cuda/optix-coopvec.slang)
- [tests/cuda/optix-hit-attributes.slang](tests/cuda/optix-hit-attributes.slang)
- [tests/cuda/optix-ser.slang](tests/cuda/optix-ser.slang)
- [tests/hlsl-intrinsic/ray-tracing/rt-pipeline-intrinsics-ahit.slang](tests/hlsl-intrinsic/ray-tracing/rt-pipeline-intrinsics-ahit.slang)
- [tests/hlsl-intrinsic/ray-tracing/rt-pipeline-intrinsics-chit.slang](tests/hlsl-intrinsic/ray-tracing/rt-pipeline-intrinsics-chit.slang)
- [tests/hlsl-intrinsic/ray-tracing/rt-pipeline-intrinsics-int.slang](tests/hlsl-intrinsic/ray-tracing/rt-pipeline-intrinsics-int.slang)
- [tests/hlsl-intrinsic/ray-tracing/rt-pipeline-intrinsics-miss.slang](tests/hlsl-intrinsic/ray-tracing/rt-pipeline-intrinsics-miss.slang)
- [tests/hlsl-intrinsic/ray-tracing/rt-pipeline-intrinsics-rgen.slang](tests/hlsl-intrinsic/ray-tracing/rt-pipeline-intrinsics-rgen.slang)
- [tests/nv-extensions/nv-ray-tracing-motion-blur.slang](tests/nv-extensions/nv-ray-tracing-motion-blur.slang)
- [tests/vkray/anyhit.slang](tests/vkray/anyhit.slang)
- [tests/vkray/callable.slang](tests/vkray/callable.slang)
- [tests/vkray/closesthit.slang](tests/vkray/closesthit.slang)
- [tests/vkray/entry-point-params.slang](tests/vkray/entry-point-params.slang)
- [tests/vkray/intersection.slang](tests/vkray/intersection.slang)
- [tests/vkray/raygen-trace-ray-param-non-struct.slang](tests/vkray/raygen-trace-ray-param-non-struct.slang)
- [tests/vkray/raygen-trace-ray-param-struct.slang](tests/vkray/raygen-trace-ray-param-struct.slang)
- [tests/vkray/raygen.slang](tests/vkray/raygen.slang)
- [tests/vkray/rayquery-compute.slang](tests/vkray/rayquery-compute.slang)
- [tools/slang-test/parse-diagnostic-util.cpp](tools/slang-test/parse-diagnostic-util.cpp)
- [tools/slang-test/parse-diagnostic-util.h](tools/slang-test/parse-diagnostic-util.h)

</details>



## Purpose and Scope

This page describes the DirectX-related code entities supported by the provided source excerpts: artifact representations for HLSL, DXIL, and DXBC; downstream compiler abstractions; and the visible DXC and FXC integration points. The excerpts do not include the HLSL source emitter, DirectX-specific IR legalization, shader-model profile resolution, or NVAPI implementation, so those implementation details are not specified here. [source/compiler-core/slang-artifact.h:160-187]()

Sources: [source/compiler-core/slang-artifact.h:160-187](), [source/compiler-core/slang-dxc-compiler.cpp:1-40](), [source/compiler-core/slang-fxc-compiler.cpp:1-38]()

## DirectX Artifacts and Compilation Flow

Slang’s artifact model names `HLSL`, `DXIL`, and `DXBC` as distinct payloads. These payload names identify representation kinds; the shown artifact declarations do not, by themselves, define which compiler or shader model produces each one. [source/compiler-core/slang-artifact.h:160-187]()

The visible downstream interfaces expose compilation through `IDownstreamCompiler::compile` and describe compiler identity using `DownstreamCompilerDesc`, which stores a pass-through compiler type and version. `DownstreamCompileOptions` is a versioned structure intended to cross shared-library boundaries; its flags include optimization/debug-related configuration and options for floating-point types and logging. [source/compiler-core/slang-downstream-compiler.h:21-54](), [source/compiler-core/slang-downstream-compiler.h:143-195]()

### DirectX Compilation Flow

The following diagram shows only relationships supported by the excerpts: artifact payload names, downstream compiler classes, and the FXC source/target restriction visible in its compile implementation. It does not assert an HLSL emitter path that is not present in the supplied files. [source/compiler-core/slang-artifact.h:160-187](), [source/compiler-core/slang-fxc-compiler.cpp:111-139](), [source/compiler-core/slang-fxc-compiler.cpp:194-216]()

```mermaid
flowchart LR
    "HLSL_artifact_payload"["ArtifactPayload::HLSL"]
    "FXCDownstreamCompiler"["FXCDownstreamCompiler"]
    "DXBC_artifact_payload"["ArtifactPayload::DXBC"]
    "DXCDownstreamCompiler"["DXCDownstreamCompiler"]
    "DXIL_artifact_payload"["ArtifactPayload::DXIL"]

    "HLSL_artifact_payload" --> "FXCDownstreamCompiler"
    "FXCDownstreamCompiler" --> "DXBC_artifact_payload"
    "DXCDownstreamCompiler" --> "DXIL_artifact_payload"
```

**Important qualification:** The FXC implementation explicitly rejects compile options unless the source language is HLSL and the target type is DXBC. The supplied DXC excerpt establishes the existence of `DXCDownstreamCompiler` and DXIL support configuration, but does not show its `compile` implementation or its complete input/output validation. [source/compiler-core/slang-fxc-compiler.cpp:204-216](), [source/compiler-core/slang-dxc-compiler.cpp:20-40](), [source/compiler-core/slang-dxc-compiler.cpp:61-64]()

Sources: [source/compiler-core/slang-artifact.h:160-187](), [source/compiler-core/slang-fxc-compiler.cpp:111-139](), [source/compiler-core/slang-fxc-compiler.cpp:194-216](), [source/compiler-core/slang-dxc-compiler.cpp:20-40]()

### Natural Language to Code Entity Map: DirectX Compilation

This map connects common DirectX compilation concepts to the symbols present in the supplied files. The arrow from FXC to the DXBC payload is grounded in the explicit HLSL-to-DXBC restriction; DXC’s output relationship is indicated by the DXIL support naming and artifact payload, but its compile-body behavior is not shown. [source/compiler-core/slang-fxc-compiler.cpp:204-216](), [source/compiler-core/slang-dxc-compiler.cpp:20-40](), [source/compiler-core/slang-artifact.h:168-187]()

```mermaid
flowchart TD
    "Request_to_compile_HLSL_for_DXBC"["Request: compile HLSL to DXBC"]
    "CompileOptions"["CompileOptions"]
    "FXCDownstreamCompiler_compile"["FXCDownstreamCompiler::compile"]
    "ArtifactPayload_DXBC"["ArtifactPayload::DXBC"]

    "Request_to_compile_HLSL_for_DXBC" --> "CompileOptions"
    "CompileOptions" --> "FXCDownstreamCompiler_compile"
    "FXCDownstreamCompiler_compile" --> "ArtifactPayload_DXBC"
```

Sources: [source/compiler-core/slang-fxc-compiler.cpp:194-216](), [source/compiler-core/slang-artifact.h:168-187]()

## Downstream Compiler Abstraction

`DownstreamCompilerBase` provides common `IDownstreamCompiler` behavior. Its base `convert` implementation returns `SLANG_E_NOT_AVAILABLE`; its interface-query logic exposes `IDownstreamCompiler`, while the path-provider capability is made available through `getObject`. `getPathFromSymbol` resolves a compiler library path from a symbol in that library. [source/compiler-core/slang-downstream-compiler.cpp:23-75]()

`CommandLineDownstreamCompiler::compile` checks whether the incoming versioned compile options are compatible, makes a compatible local copy, creates a result artifact and diagnostics early, calculates arguments, and gathers compile products. Those mechanics describe the generic command-line path, not the specific DXC or FXC in-process implementations. [source/compiler-core/slang-downstream-compiler.cpp:78-104](), [source/compiler-core/slang-downstream-compiler.cpp:105-179]()

`DownstreamCompilerDesc` represents compiler type and version and provides equality/hash and version-query helpers. `DownstreamCompileOptions` documents its binary-compatibility constraints and defines flags including exception handling, verbosity, security checks, float16/float8/bfloat16, and logging. [source/compiler-core/slang-downstream-compiler.h:21-54](), [source/compiler-core/slang-downstream-compiler.h:143-195]()

Sources: [source/compiler-core/slang-downstream-compiler.cpp:23-75](), [source/compiler-core/slang-downstream-compiler.cpp:78-179](), [source/compiler-core/slang-downstream-compiler.h:21-54](), [source/compiler-core/slang-downstream-compiler.h:143-195]()

## DXC Integration

`slang-dxc-compiler.cpp` enables DXIL support by default unless overridden, except on Apple-family builds, where its default is disabled. The shown file includes the DXC API only when DXIL support is enabled. [source/compiler-core/slang-dxc-compiler.cpp:20-59]()

Within the enabled section, `DxcBlob` adapts an `IDxcBlob` to Slang’s `ISlangBlob` interface by forwarding buffer-pointer and buffer-size accessors while retaining a COM reference to the DXC blob. The comments explain that this adapter avoids an unsafe reinterpret-cast for that direction of conversion. [source/compiler-core/slang-dxc-compiler.cpp:64-123]()

`DxcIncludeHandler` implements `IDxcIncludeHandler`; its `LoadSource` implementation begins by converting the requested wide-character path and handling a leading `./` path prefix. The supplied excerpt ends before the complete include-loading behavior, so no further path-resolution details are asserted here. [source/compiler-core/slang-dxc-compiler.cpp:169-202]()

The file’s comments identify remaining `IDxcBlob`/`ISlangBlob` reinterpret-cast sites in include loading and library-linking paths, and explicitly note that those casts remain technically undefined behavior. These comments are implementation cautions, not a description of the full DXC compile flow. [source/compiler-core/slang-dxc-compiler.cpp:84-95]()

Sources: [source/compiler-core/slang-dxc-compiler.cpp:20-59](), [source/compiler-core/slang-dxc-compiler.cpp:64-123](), [source/compiler-core/slang-dxc-compiler.cpp:169-202](), [source/compiler-core/slang-dxc-compiler.cpp:84-95]()

## FXC Integration

`FXCDownstreamCompiler` is compiled under `SLANG_ENABLE_DXBC_SUPPORT`. On Windows, the implementation includes `d3dcompiler.h` and declares fallback values for two `D3DCOMPILE_*` constants when they are absent from the SDK header. [source/compiler-core/slang-fxc-compiler.cpp:4-38]()

`FXCDownstreamCompiler::init` loads `D3DCompile` and `D3DDisassemble` from an `ISlangSharedLibrary`. Initialization fails if either function pointer is unavailable; otherwise it retains the library and records a descriptor using `SLANG_PASS_THROUGH_FXC` and `D3D_COMPILER_VERSION`. [source/compiler-core/slang-fxc-compiler.cpp:111-157]()

The FXC compile implementation checks version compatibility, obtains a compatible `CompileOptions` copy, and requires exactly one source artifact. It then verifies that the source language is HLSL and the requested target type is DXBC; other combinations fail. [source/compiler-core/slang-fxc-compiler.cpp:194-216]()

`FxcIncludeHandler` implements `ID3DInclude`. Its `Open` method uses `IncludeSystem` to find and load an include, starting from the root path and, when possible, deriving the parent source path by looking up the parent text in the source manager. [source/compiler-core/slang-fxc-compiler.cpp:50-109]()

The FXC wrapper parses diagnostic lines into artifact diagnostics: it extracts path/location information, severity and diagnostic code, and the message text. [source/compiler-core/slang-fxc-compiler.cpp:159-192]()

Sources: [source/compiler-core/slang-fxc-compiler.cpp:4-38](), [source/compiler-core/slang-fxc-compiler.cpp:50-109](), [source/compiler-core/slang-fxc-compiler.cpp:111-157](), [source/compiler-core/slang-fxc-compiler.cpp:159-216]()

## DirectX Targeting and Shader Models

The supplied excerpts establish the artifact payload names `DXIL` and `DXBC`, and show FXC’s required HLSL-to-DXBC input/target combination. They do not show the profile definitions, effective-profile resolution, shader-model selection logic, DXC target-profile construction, or a DXIL shader-model minimum. Consequently, shader-model ranges and profile-to-compiler routing cannot be documented from these files. [source/compiler-core/slang-artifact.h:168-187](), [source/compiler-core/slang-fxc-compiler.cpp:204-216](), [source/compiler-core/slang-dxc-compiler.cpp:20-40]()

| Concern | What the provided code establishes |
|---|---|
| DXIL/DXBC artifact identity | `ArtifactPayload::DXIL` and `ArtifactPayload::DXBC` are declared payload values. [source/compiler-core/slang-artifact.h:168-187]() |
| FXC input and target | FXC accepts only HLSL source language targeting DXBC in the shown compile path. [source/compiler-core/slang-fxc-compiler.cpp:204-216]() |
| DXC enablement | DXIL support defaults to enabled except on Apple-family builds, unless the macro is supplied externally. [source/compiler-core/slang-dxc-compiler.cpp:20-27]() |
| Shader-model profile mapping | Not shown in the provided excerpts. |

Sources: [source/compiler-core/slang-artifact.h:168-187](), [source/compiler-core/slang-fxc-compiler.cpp:204-216](), [source/compiler-core/slang-dxc-compiler.cpp:20-27]()

## HLSL Emission, IR Legalization, and NVAPI

The available files identify `ArtifactPayload::HLSL`, but do not include the HLSL source emitter or code-generation pipeline. They therefore do not establish emitter class names, register/space syntax generation, system-value mappings, or DirectX-specific IR legalization passes. [source/compiler-core/slang-artifact.h:168-187]()

The provided excerpts also do not show `RequiresNVAPIDecoration`, NVAPI headers or intrinsics, or any NVAPI-specific emission or compiler option handling. NVAPI behavior cannot be described from the source material available for this page. [source/compiler-core/slang-artifact.h:168-187]()

Sources: [source/compiler-core/slang-artifact.h:168-187]()

## Natural Language to Code Entity Map: Tool Integration

This diagram associates practical tasks with the exact wrapper and interface symbols visible in the code. The FXC path shown is the in-process `D3DCompile`/`D3DDisassemble` integration; the DXC path includes the visible blob adapter and include-handler entities. [source/compiler-core/slang-fxc-compiler.cpp:111-157](), [source/compiler-core/slang-dxc-compiler.cpp:64-123](), [source/compiler-core/slang-dxc-compiler.cpp:169-202](), [source/compiler-core/slang-downstream-compiler.h:21-54]()

```mermaid
flowchart LR
    "Find_FXC_functions"["Find FXC functions"]
    "FXCDownstreamCompiler_init"["FXCDownstreamCompiler::init"]
    "D3DCompile"["D3DCompile"]
    "D3DDisassemble"["D3DDisassemble"]

    "Adapt_DXC_blob"["Adapt DXC blob"]
    "DxcBlob_create"["DxcBlob::create"]
    "IDxcBlob"["IDxcBlob"]
    "ISlangBlob"["ISlangBlob"]

    "Resolve_DXC_include"["Resolve DXC include"]
    "DxcIncludeHandler_LoadSource"["DxcIncludeHandler::LoadSource"]
    "IDxcIncludeHandler"["IDxcIncludeHandler"]

    "Find_FXC_functions" --> "FXCDownstreamCompiler_init"
    "FXCDownstreamCompiler_init" --> "D3DCompile"
    "FXCDownstreamCompiler_init" --> "D3DDisassemble"

    "Adapt_DXC_blob" --> "DxcBlob_create"
    "DxcBlob_create" --> "IDxcBlob"
    "DxcBlob_create" --> "ISlangBlob"

    "Resolve_DXC_include" --> "DxcIncludeHandler_LoadSource"
    "DxcIncludeHandler_LoadSource" --> "IDxcIncludeHandler"
```

Sources: [source/compiler-core/slang-fxc-compiler.cpp:111-157](), [source/compiler-core/slang-dxc-compiler.cpp:64-123](), [source/compiler-core/slang-dxc-compiler.cpp:169-202]()

## Summary

The shown DirectX implementation surface consists of artifact payload identifiers, a shared downstream compiler abstraction, a DXC integration guarded by DXIL-support configuration, and an FXC integration guarded by DXBC support. The visible FXC compile path validates HLSL-to-DXBC options; the DXC excerpts cover configuration, blob adaptation, and part of include handling. HLSL emission, shader-model selection, DirectX legalization, and NVAPI details are outside the supplied source excerpts. [source/compiler-core/slang-artifact.h:160-187](), [source/compiler-core/slang-downstream-compiler.h:21-54](), [source/compiler-core/slang-dxc-compiler.cpp:20-40](), [source/compiler-core/slang-fxc-compiler.cpp:194-216]()

Sources: [source/compiler-core/slang-artifact.h:160-187](), [source/compiler-core/slang-downstream-compiler.h:21-54](), [source/compiler-core/slang-dxc-compiler.cpp:20-40](), [source/compiler-core/slang-fxc-compiler.cpp:194-216]()

---

# Page: C++ & CPU Targets

# C++ & CPU Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/LLVM.cmake](cmake/LLVM.cmake)
- [docs/cpu-target.md](docs/cpu-target.md)
- [docs/design/shader-coverage-counter-placement.md](docs/design/shader-coverage-counter-placement.md)
- [docs/design/shader-coverage-host-interface.md](docs/design/shader-coverage-host-interface.md)
- [docs/design/shader-coverage.md](docs/design/shader-coverage.md)
- [docs/user-guide/a3-01-shader-coverage.md](docs/user-guide/a3-01-shader-coverage.md)
- [prelude/slang-cpp-types.h](prelude/slang-cpp-types.h)
- [source/slang-llvm/slang-llvm-builder.cpp](source/slang-llvm/slang-llvm-builder.cpp)
- [source/slang-llvm/slang-llvm-builder.h](source/slang-llvm/slang-llvm-builder.h)
- [source/slang-llvm/slang-llvm-jit-shared-library.cpp](source/slang-llvm/slang-llvm-jit-shared-library.cpp)
- [source/slang-llvm/slang-llvm-jit-shared-library.h](source/slang-llvm/slang-llvm-jit-shared-library.h)
- [source/slang-llvm/slang-llvm.cpp](source/slang-llvm/slang-llvm.cpp)
- [source/slang/slang-emit-llvm.cpp](source/slang/slang-emit-llvm.cpp)
- [source/slang/slang-ir-coverage-instrument.cpp](source/slang/slang-ir-coverage-instrument.cpp)
- [source/slang/slang-ir-coverage-instrument.h](source/slang/slang-ir-coverage-instrument.h)
- [source/slang/slang-ir-lower-cpu-resource-types.cpp](source/slang/slang-ir-lower-cpu-resource-types.cpp)
- [source/slang/slang-ir-lower-cpu-resource-types.h](source/slang/slang-ir-lower-cpu-resource-types.h)
- [tests/autodiff/atomic-in-differentiable-function.slang](tests/autodiff/atomic-in-differentiable-function.slang)
- [tests/autodiff/float-atomic-in-differentiable-function.slang](tests/autodiff/float-atomic-in-differentiable-function.slang)
- [tests/autodiff/high-order-backward-diff-3.slang.expected.txt](tests/autodiff/high-order-backward-diff-3.slang.expected.txt)
- [tests/autodiff/interlocked-in-differentiable-function.slang](tests/autodiff/interlocked-in-differentiable-function.slang)
- [tests/bugs/generic-groupshared.slang](tests/bugs/generic-groupshared.slang)
- [tests/bugs/generic-groupshared.slang.expected.txt](tests/bugs/generic-groupshared.slang.expected.txt)
- [tests/bugs/llvm-debug-data-recursion.slang](tests/bugs/llvm-debug-data-recursion.slang)
- [tests/compute/half-rw-texture-convert.slang](tests/compute/half-rw-texture-convert.slang)
- [tests/compute/half-rw-texture-convert2.slang](tests/compute/half-rw-texture-convert2.slang)
- [tests/compute/half-rw-texture-simple.slang](tests/compute/half-rw-texture-simple.slang)
- [tests/compute/half-rw-texture-simple.slang.expected.txt](tests/compute/half-rw-texture-simple.slang.expected.txt)
- [tests/compute/half-texture-simple.slang](tests/compute/half-texture-simple.slang)
- [tests/compute/rw-texture-simple.slang](tests/compute/rw-texture-simple.slang)
- [tests/compute/rw-texture-simple.slang.expected.txt](tests/compute/rw-texture-simple.slang.expected.txt)
- [tests/compute/texture-simple.slang](tests/compute/texture-simple.slang)
- [tests/compute/texture-simple.slang.expected.txt](tests/compute/texture-simple.slang.expected.txt)
- [tests/compute/texture-subscript-cuda.slang](tests/compute/texture-subscript-cuda.slang)
- [tests/compute/texture-subscript-cuda.slang.expected.txt](tests/compute/texture-subscript-cuda.slang.expected.txt)
- [tests/compute/texture-subscript-uint-cuda.slang](tests/compute/texture-subscript-uint-cuda.slang)
- [tests/language-feature/capability/capability-invalid-fragment-in-compute.slang](tests/language-feature/capability/capability-invalid-fragment-in-compute.slang)
- [tests/language-feature/coverage/coverage-autodiff.slang](tests/language-feature/coverage/coverage-autodiff.slang)
- [tests/language-feature/coverage/coverage-branch-expression-scope.slang](tests/language-feature/coverage/coverage-branch-expression-scope.slang)
- [tests/llvm/float-not-equal-nan.slang](tests/llvm/float-not-equal-nan.slang)
- [tests/llvm/jit-teardown-debug-info.slang](tests/llvm/jit-teardown-debug-info.slang)
- [tests/llvm/resource-type-lowering.slang](tests/llvm/resource-type-lowering.slang)
- [tools/shader-coverage/README.md](tools/shader-coverage/README.md)
- [tools/shader-coverage/slang-coverage-to-lcov.py](tools/shader-coverage/slang-coverage-to-lcov.py)
- [tools/shader-coverage/test_slang_coverage_to_lcov.py](tools/shader-coverage/test_slang_coverage_to_lcov.py)
- [tools/slang-unit-test/unit-test-coverage-cpu-runtime.cpp](tools/slang-unit-test/unit-test-coverage-cpu-runtime.cpp)
- [tools/slang-unit-test/unit-test-coverage-tracing-metadata.cpp](tools/slang-unit-test/unit-test-coverage-tracing-metadata.cpp)

</details>



## Purpose and Scope

This page describes Slang’s C++ source target and CPU execution paths. Slang can emit C++ source, produce CPU binaries through a downstream compiler, or use `slang-llvm` to compile and execute code without requiring a separately installed C++ compiler. CPU support is preliminary and includes both shader-style compute execution and host-style scalar execution. [docs/cpu-target.md:1-11]()

The focus here is the public target model, CPU prelude types, and LLVM implementation. The supplied source excerpts do not include the C++ emitter implementation or its host-code and witness-table emission paths, so those internals are not detailed below.

Sources: [docs/cpu-target.md:1-11]()

---

## CPU Target Model

Slang distinguishes emitted source from compiled CPU artifacts. Source targets include C, C++, C++ headers, and host-style C++; binary targets include executables, shared libraries, host-callable code, and object code. The documentation notes that C source output is not currently supported, despite the target being listed. [docs/cpu-target.md:41-71]()

| Target category | Documented targets | Notes |
|---|---|---|
| Source | `SLANG_C_SOURCE`, `SLANG_CPP_SOURCE`, `SLANG_CPP_HEADER`, `SLANG_HOST_CPP_SOURCE` | C source output is currently unsupported. [docs/cpu-target.md:45-61]() |
| Binary | `SLANG_EXECUTABLE`, `SLANG_SHADER_SHARED_LIBRARY`, `SLANG_SHADER_HOST_CALLABLE`, `SLANG_HOST_HOST_CALLABLE`, `SLANG_OBJECT_CODE` | These represent CPU binaries or directly callable code. [docs/cpu-target.md:63-71]() |
| Pass-through compiler | Clang, Visual Studio, GCC, LLVM, generic C/C++ | The generic option chooses a compiler likely to be binary-compatible with the Slang distribution. [docs/cpu-target.md:27-39]() |

### Compilation styles

The `shader` style targets kernel-like execution and currently has no reference counting; its available functionality is limited to the Slang core module, built-in HLSL, and supplied COM interfaces. The documentation states that `slang-llvm` supports this style. [docs/cpu-target.md:87-96]()

The `host` style is scalar CPU code. It typically links with `slang-rt`, supports `new` and reference-counted classes, and treats COM interfaces as reference-counted. The styles are represented by `SLANG_SHADER_HOST_CALLABLE` and `SLANG_HOST_HOST_CALLABLE`. [docs/cpu-target.md:98-116]()

**Diagram: CPU target names mapped to target and compiler entities**

```mermaid
flowchart LR
    Source["C++ source output"] --> CPP["SLANG_CPP_SOURCE"]
    Source --> Header["SLANG_CPP_HEADER"]
    Source --> HostSource["SLANG_HOST_CPP_SOURCE"]
    CPP --> Pass["SLANG_PASS_THROUGH_GENERIC_C_CPP"]
    Pass --> Clang["SLANG_PASS_THROUGH_CLANG"]
    Pass --> VS["SLANG_PASS_THROUGH_VISUAL_STUDIO"]
    Pass --> GCC["SLANG_PASS_THROUGH_GCC"]
    Pass --> LLVM["SLANG_PASS_THROUGH_LLVM"]
    LLVM --> Module["slang-llvm"]
    Module --> Artifact["CPU binary or callable artifact"]
```

Sources: [docs/cpu-target.md:27-52]()

### Host-callable execution

Host-callable targets make compiled code available for direct CPU execution. The documentation describes support when either `slang-llvm` or a regular C/C++ compiler is available. Shader-style callable code corresponds to `SLANG_SHADER_HOST_CALLABLE`; scalar host-style callable code corresponds to `SLANG_HOST_HOST_CALLABLE`. [docs/cpu-target.md:120-125]()

For shader-like code, values passed to the entry point require binding according to the CPU ABI. Although functions can be executed directly, the documentation cautions that exports and context threading must be handled appropriately. [docs/cpu-target.md:81-85]()

**Diagram: CPU execution paths mapped to compiler entities**

```mermaid
flowchart TD
    Slang["Slang source"] --> SourceTarget["SLANG_CPP_SOURCE"]
    Slang --> CallableTarget["SLANG_SHADER_HOST_CALLABLE"]
    Slang --> HostCallable["SLANG_HOST_HOST_CALLABLE"]
    SourceTarget --> Downstream["IDownstreamCompiler pass-through"]
    Downstream --> CompilerChoice["Clang / Visual Studio / GCC"]
    Downstream --> LLVMCompiler["SLANG_PASS_THROUGH_LLVM"]
    LLVMCompiler --> LLVMModule["slang-llvm"]
    CallableTarget --> CPUABI["CPU ABI and entry-point binding"]
    HostCallable --> CPUABI
    LLVMModule --> Callable["Host-callable CPU code"]
    CompilerChoice --> Callable
    CPUABI --> Callable
```

Sources: [docs/cpu-target.md:27-43](), [docs/cpu-target.md:63-85](), [docs/cpu-target.md:106-125]()

---

## C++ Source Emission and `CPPSourceEmitter`

The documented C++ source target is selected as `SLANG_CPP_SOURCE` (for example, with the `cpp` target spelling). C++ source emission is distinct from requesting a CPU binary: a binary request uses a downstream C/C++ compiler or `slang-llvm` to compile code for the host. [docs/cpu-target.md:27-43]()

The provided source excerpts do not include `CPPSourceEmitter` declarations or definitions. Consequently, details such as its base class, instruction-emission methods, parameter-group generation, and witness-table emission cannot be verified from the available material. The documented target behavior and limitations are:

- A C/C++ compiler is not required when `slang-llvm` is available. [docs/cpu-target.md:8-10]()
- C++ output requires a compiler supporting partial specialization. [docs/cpu-target.md:23-23]()
- A CPU pass-through compilation currently requires an entry point, even though the entry point is effectively ignored in that mode. [docs/cpu-target.md:41-43]()
- Entry points must not be named `main`, because a downstream C++ compiler may expect a regular program `main`. [docs/cpu-target.md:17-21]()

Sources: [docs/cpu-target.md:8-10](), [docs/cpu-target.md:17-23](), [docs/cpu-target.md:27-43]()

---

## C++ Prelude and CPU Resource Types

`prelude/slang-cpp-types.h` provides CPU-side definitions for shader-style types and resources. It includes `slang-cpp-types-core.h`, defines common vector aliases such as `float2`, `int3`, and `uint4`, and maps `NonUniformResourceIndex` to `size_t`, with a comment explaining that CPU accesses need no special non-uniform-index handling. [prelude/slang-cpp-types.h:9-29]()

The visible resource wrappers model buffers as pointer-and-count pairs. `StructuredBuffer<T>` and `RWStructuredBuffer<T>` provide indexed access, `Load`, and `GetDimensions`; `Buffer<T>` and `RWBuffer<T>` provide corresponding read-only or read-write access. These accessors use the prelude’s bound-check macros. [prelude/slang-cpp-types.h:31-119]()

`ByteAddressBuffer` and `RWByteAddressBuffer` expose byte-offset loads, with the read-write form also providing stores. Their typed load operations check the requested byte range, and the underlying byte-address buffer stores data as a `uint32_t` pointer with a byte-size field. The visible comments note that atomic operations and load-with-status support are missing from `RWByteAddressBuffer`. [prelude/slang-cpp-types.h:121-157](), [prelude/slang-cpp-types.h:159-224]()

| Prelude entity | CPU representation or role |
|---|---|
| `float2`, `float3`, `float4` | `Vector<float, N>` aliases. [prelude/slang-cpp-types.h:13-17]() |
| `int2`–`int4`, `uint2`–`uint4` | `Vector<int32_t, N>` and `Vector<uint32_t, N>` aliases. [prelude/slang-cpp-types.h:19-25]() |
| `StructuredBuffer<T>`, `RWStructuredBuffer<T>` | `T* data` plus `size_t count`, with checked indexing and dimension queries. [prelude/slang-cpp-types.h:36-80]() |
| `Buffer<T>`, `RWBuffer<T>` | `T* data` plus `size_t count`, with checked indexing and dimension queries. [prelude/slang-cpp-types.h:83-119]() |
| `ByteAddressBuffer`, `RWByteAddressBuffer` | Raw byte-address access represented by word storage and `sizeInBytes`. [prelude/slang-cpp-types.h:121-157](), [prelude/slang-cpp-types.h:159-224]() |

**Diagram: CPU prelude resource entities**

```mermaid
flowchart LR
    Types["slang-cpp-types.h"] --> Vectors["Vector<float, N> / Vector<int32_t, N>"]
    Types --> Structured["StructuredBuffer<T>"]
    Types --> RWStructured["RWStructuredBuffer<T>"]
    Types --> Buffer["Buffer<T>"]
    Types --> RWBuffer["RWBuffer<T>"]
    Types --> ByteAddress["ByteAddressBuffer"]
    Types --> RWByteAddress["RWByteAddressBuffer"]
    Structured --> PointerCount["T* data + size_t count"]
    RWStructured --> PointerCount
    Buffer --> PointerCount
    RWBuffer --> PointerCount
    ByteAddress --> ByteAccess["checked byte-offset loads"]
    RWByteAddress --> ByteAccess
    RWByteAddress --> Stores["Store / Store2 / Store3 / Store4"]
```

Sources: [prelude/slang-cpp-types.h:13-29](), [prelude/slang-cpp-types.h:31-119](), [prelude/slang-cpp-types.h:121-224]()

---

## LLVM CPU Backend

The LLVM path has two visible responsibilities in the supplied source. `source/slang/slang-emit-llvm.cpp` translates a Slang IR module into LLVM IR and can optionally optimize it and generate object code. It uses the `ILLVMBuilder` interface rather than exposing LLVM’s `IRBuilder` directly in the emitter. [source/slang/slang-emit-llvm.cpp:16-19]()

The translation design separates LLVM representations into value types, storage types, and debug types. Memory-related operations use byte-oriented addressing with alignment annotations; this gives Slang control over memory layout instead of relying on LLVM’s struct-layout decisions. Structs and arrays are generally passed as pointers to memory rather than LLVM aggregate values; concrete aggregate types are needed for global constants. [source/slang/slang-emit-llvm.cpp:21-60]()

### `LLVMTypeTranslator`

`LLVMTypeTranslator` is the type-conversion helper in `slang-emit-llvm.cpp`. Its documented interfaces distinguish SSA value types from debugger-facing types, and its state includes mappings from Slang IR types to LLVM value types and debug nodes. [source/slang/slang-emit-llvm.cpp:151-179]()

### `LLVMBuilder` and `slang-llvm`

`LLVMBuilder` in `slang-llvm-builder.cpp` implements `ILLVMBuilder` and owns the LLVM context, module, linker, IR-builder variants, target machine, data layout, and debug builder. It also tracks global constructors and external built-ins. [source/slang-llvm/slang-llvm-builder.cpp:102-156]()

The `slang-llvm` module implements `LLVMDownstreamCompiler`, which provides the `IDownstreamCompiler` interface and reports the `SLANG_PASS_THROUGH_LLVM` compiler identity. The implementation includes LLVM ORC JIT facilities, including `LLJIT`, in its compilation unit. [source/slang-llvm/slang-llvm.cpp:39-59](), [source/slang-llvm/slang-llvm.cpp:105-177]()

The builder’s `BinaryLLVMOutputStream` adapts LLVM’s `raw_pwrite_stream` to Slang’s `List<uint8_t>`, allowing LLVM output to be accumulated in memory. [source/slang-llvm/slang-llvm-builder.cpp:47-73]()

**Diagram: Slang IR to LLVM CPU artifact**

```mermaid
flowchart LR
    IR["Slang IR module"] --> Emit["slang-emit-llvm.cpp"]
    Emit --> TypeMap["LLVMTypeTranslator"]
    Emit --> BuilderInterface["ILLVMBuilder"]
    BuilderInterface --> Builder["LLVMBuilder"]
    Builder --> LLVMModule["llvm::Module"]
    LLVMModule --> Optimize["LLVM optimization / finalization"]
    Optimize --> Downstream["LLVMDownstreamCompiler"]
    Downstream --> ORC["LLVM ORC / LLJIT"]
    Downstream --> Object["Object or binary artifact"]
    ORC --> Callable["In-process CPU execution"]
```

Sources: [source/slang/slang-emit-llvm.cpp:16-19](), [source/slang/slang-emit-llvm.cpp:47-60](), [source/slang/slang-emit-llvm.cpp:151-179](), [source/slang-llvm/slang-llvm-builder.cpp:47-73](), [source/slang-llvm/slang-llvm-builder.cpp:102-156](), [source/slang-llvm/slang-llvm.cpp:39-59](), [source/slang-llvm/slang-llvm.cpp:105-177]()

### Build and distribution

CMake can fetch a prebuilt `slang-llvm` binary or build the module against system LLVM and Clang. In the system-LLVM configuration, `fetch_or_build_slang_llvm` finds Clang, defines the `slang-llvm` module target, and links the LLVM components including ORC JIT and code generation. [cmake/LLVM.cmake:20-74]()

Sources: [cmake/LLVM.cmake:20-74]()

---

## Limitations and Test Coverage

The CPU-target documentation lists the following limitations for C++ transpilation:

- Barriers are unsupported; making them work would require an ABI change. [docs/cpu-target.md:13-21]()
- User-code atomics are unsupported; the C++ backend implements only 32- and 64-bit integer atomic add for compiler-generated uses such as shader coverage counters. [docs/cpu-target.md:17-19]()
- Out-of-bounds handling is limited. [docs/cpu-target.md:17-20]()
- Entry points cannot be named `main`, and `float16_t` is currently unsupported. [docs/cpu-target.md:17-21]()

The compute test `texture-simple.slang` has a CPU test configuration, while its comments explicitly disable the LLVM test path because textures are not currently available in LLVM. This is a concrete example of a capability difference between CPU backends and other targets. [tests/compute/texture-simple.slang:1-16]()

Sources: [docs/cpu-target.md:13-23](), [tests/compute/texture-simple.slang:1-16]()

---

## Summary

Slang’s CPU support has two main user-facing routes: emit C++ source or request CPU code through a downstream compiler, including `slang-llvm`. The C++ prelude supplies CPU representations for vectors and buffer-like resources. The LLVM implementation translates Slang IR using explicit value, storage, and debug type paths, with `LLVMBuilder` providing the LLVM construction interface and `LLVMDownstreamCompiler` integrating the LLVM toolchain. [docs/cpu-target.md:4-11](), [prelude/slang-cpp-types.h:13-29](), [source/slang/slang-emit-llvm.cpp:16-60](), [source/slang-llvm/slang-llvm-builder.cpp:102-156](), [source/slang-llvm/slang-llvm.cpp:105-177]()

The supplied material does not expose the C++ emitter implementation or witness-table and host-code generation details. Those topics require the corresponding emitter and ABI source files to document at implementation level.

Sources: [docs/cpu-target.md:4-11](), [prelude/slang-cpp-types.h:13-29](), [source/slang/slang-emit-llvm.cpp:16-60](), [source/slang-llvm/slang-llvm-builder.cpp:102-156](), [source/slang-llvm/slang-llvm.cpp:105-177]()

---

# Page: CUDA & NVRTC

# CUDA & NVRTC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cuda-target.md](docs/cuda-target.md)
- [docs/shader-execution-reordering.md](docs/shader-execution-reordering.md)
- [docs/target-compatibility.md](docs/target-compatibility.md)
- [docs/user-guide/a4-02-reference-capability-atoms.md](docs/user-guide/a4-02-reference-capability-atoms.md)
- [prelude/slang-cpp-prelude.h](prelude/slang-cpp-prelude.h)
- [prelude/slang-cpp-scalar-intrinsics.h](prelude/slang-cpp-scalar-intrinsics.h)
- [prelude/slang-cuda-prelude.h](prelude/slang-cuda-prelude.h)
- [source/slang/slang-emit-cpp.cpp](source/slang/slang-emit-cpp.cpp)
- [source/slang/slang-emit-cpp.h](source/slang/slang-emit-cpp.h)
- [source/slang/slang-emit-cuda.cpp](source/slang/slang-emit-cuda.cpp)
- [source/slang/slang-emit-cuda.h](source/slang/slang-emit-cuda.h)
- [tests/cuda/optix-geometry-index.slang](tests/cuda/optix-geometry-index.slang)
- [tests/cuda/optix-intrinsics-comprehensive.slang](tests/cuda/optix-intrinsics-comprehensive.slang)
- [tests/diagnostics/cuda-half-texture-sample-grad.slang](tests/diagnostics/cuda-half-texture-sample-grad.slang)
- [tests/diagnostics/cuda-half-texture-sample-level.slang](tests/diagnostics/cuda-half-texture-sample-level.slang)
- [tests/diagnostics/cuda-sample-grad-unsupported-overloads.slang](tests/diagnostics/cuda-sample-grad-unsupported-overloads.slang)
- [tests/glsl-intrinsic/raytracing/ser-ext-triangle-vertex-positions-spirv.slang](tests/glsl-intrinsic/raytracing/ser-ext-triangle-vertex-positions-spirv.slang)
- [tests/hlsl-intrinsic/shader-execution-reordering/hit-object-get-object-ray.slang](tests/hlsl-intrinsic/shader-execution-reordering/hit-object-get-object-ray.slang)
- [tests/hlsl-intrinsic/shader-execution-reordering/hit-object-get-triangle-vertex-positions.slang](tests/hlsl-intrinsic/shader-execution-reordering/hit-object-get-triangle-vertex-positions.slang)
- [tests/hlsl-intrinsic/shader-execution-reordering/hit-object-invoke-2arg-spirv.slang](tests/hlsl-intrinsic/shader-execution-reordering/hit-object-invoke-2arg-spirv.slang)
- [tests/hlsl-intrinsic/texture-sample-grad-cuda.slang](tests/hlsl-intrinsic/texture-sample-grad-cuda.slang)

</details>



## Purpose and Scope

This page describes Slang’s CUDA source target and its documented NVRTC pass-through path for producing PTX. It covers the CUDA-specific emitter and extension tracker, the CUDA prelude’s visible runtime support, CUDA resource and entry-point conventions, and OptiX-related emission evidence in the supplied code and tests. CUDA support is described as preliminary in the target documentation. [docs/cuda-target.md:1-4]()

Sources: [docs/cuda-target.md:1-4]()

---

## System Architecture and Data Flow

Slang’s documented CUDA workflow has two target outputs: CUDA source (`SLANG_CUDA_SOURCE`) and PTX (`SLANG_PTX`). The documentation describes PTX production as a pass-through compilation of CUDA source through NVRTC; NVRTC must be available as a shared library for this path. [docs/cuda-target.md:29-39]()

`CUDASourceEmitter` derives from `CPPSourceEmitter`, and its constructor obtains a `CUDAExtensionTracker` from the code-generation context. The emitter therefore provides the CUDA-specific source-generation layer, while the documented NVRTC pass-through compiles CUDA source to PTX. The supplied files do not include the NVRTC compiler implementation, so details of its internal loading, API calls, or artifact handling are not specified here. [source/slang/slang-emit-cuda.h:44-72](), [docs/cuda-target.md:31-39]()

### CUDA Compilation Pipeline

```mermaid
flowchart LR
    "Slang IRModule" --> "CUDASourceEmitter"
    "CUDAExtensionTracker" --> "CUDASourceEmitter"
    "CUDASourceEmitter" --> "CUDA source"
    "slang-cuda-prelude.h" --> "CUDA source environment"
    "CUDA source" --> "SLANG_PASS_THROUGH_NVRTC"
    "NVRTC" --> "PTX"
```

Sources: [source/slang/slang-emit-cuda.h:44-72](), [source/slang/slang-emit-cuda.cpp:77-112](), [prelude/slang-cuda-prelude.h:1-19](), [docs/cuda-target.md:29-39]()

### Natural-Language-to-Code-Entity Map: CUDA Source and PTX

| System concept | Code entity or target name | Role |
|---|---|---|
| CUDA source emission | `CUDASourceEmitter` | CUDA-specific emitter derived from `CPPSourceEmitter`. [source/slang/slang-emit-cuda.h:44-48]() |
| Emitter feature tracking | `CUDAExtensionTracker` | Tracks base-type flags and required SM version. [source/slang/slang-emit-cuda.h:10-41]() |
| CUDA prelude support | `prelude/slang-cuda-prelude.h` | Defines CUDA-related macros, types, and helper templates. [prelude/slang-cuda-prelude.h:1-19](), [prelude/slang-cuda-prelude.h:141-197]() |
| CUDA source target | `SLANG_CUDA_SOURCE` / `-target cuda` | Selects CUDA source output. [docs/cuda-target.md:33-35]() |
| PTX target | `SLANG_PTX` / `-target ptx` | Selects PTX output through the NVRTC pass-through. [docs/cuda-target.md:33-35]() |
| NVRTC pass-through | `SLANG_PASS_THROUGH_NVRTC` | Identifies the downstream compiler path in the documentation. [docs/cuda-target.md:33-39]() |

Sources: [source/slang/slang-emit-cuda.h:10-41](), [source/slang/slang-emit-cuda.h:44-72](), [prelude/slang-cuda-prelude.h:1-19](), [docs/cuda-target.md:29-39]()

---

## CUDA Source Emitter

### Class Hierarchy and Role

`CUDASourceEmitter` derives from `CPPSourceEmitter`, which itself derives from `CLikeSourceEmitter`. The CUDA class overrides emission hooks for CUDA-specific front matter, types, entry-point attributes, parameter groups, function signatures, semantics, intrinsics, and module emission. It also overrides `calcTypeName`, allowing CUDA-specific type naming while retaining the C++ emitter’s shared mechanisms. [source/slang/slang-emit-cuda.h:44-48](), [source/slang/slang-emit-cuda.h:74-130](), [source/slang/slang-emit-cpp.h:12-16]()

```mermaid
flowchart TB
    "CLikeSourceEmitter" --> "CPPSourceEmitter"
    "CPPSourceEmitter" --> "CUDASourceEmitter"
    "CUDASourceEmitter" --> "CUDA-specific emission hooks"
    "CUDASourceEmitter" --> "CUDAExtensionTracker"
```

Sources: [source/slang/slang-emit-cpp.h:12-16](), [source/slang/slang-emit-cuda.h:44-48](), [source/slang/slang-emit-cuda.h:74-139]()

### Type Name Generation

`getBuiltinTypeName` maps Slang IR scalar types to CUDA spellings. The visible cases include C/CUDA scalar spellings such as `char`, `short`, `int`, `longlong`, `uchar`, `ushort`, `uint`, and `ulonglong`; pointer-sized integers depend on the target pointer size. Half, FP8, and bfloat16 map to `__half`, `__nv_fp8_e4m3` / `__nv_fp8_e5m2`, and `__nv_bfloat16`, respectively. [source/slang/slang-emit-cuda.cpp:114-169]()

The class also declares `getVectorPrefix` and overrides vector type emission. CUDA texture type naming is delegated to `_calcCUDATextureTypeName`; the supplied excerpt does not show the implementation of that function, so the exact emitted spelling for each texture shape is not detailed here. [source/slang/slang-emit-cuda.h:60-62](), [source/slang/slang-emit-cuda.h:99-133]()

| Slang IR type | CUDA spelling visible in emitter |
|---|---|
| `kIROp_Int8Type` | `char` [source/slang/slang-emit-cuda.cpp:123-126]() |
| `kIROp_Int16Type` | `short` [source/slang/slang-emit-cuda.cpp:123-126]() |
| `kIROp_IntType` | `int` [source/slang/slang-emit-cuda.cpp:127-130]() |
| `kIROp_Int64Type` | `longlong` [source/slang/slang-emit-cuda.cpp:127-130]() |
| `kIROp_UInt8Type` / `kIROp_UInt16Type` | `uchar` / `ushort` [source/slang/slang-emit-cuda.cpp:132-135]() |
| `kIROp_UIntType` / `kIROp_UInt64Type` | `uint` / `ulonglong` [source/slang/slang-emit-cuda.cpp:136-139]() |
| `kIROp_HalfType` | `__half` [source/slang/slang-emit-cuda.cpp:153-155]() |
| `kIROp_FloatE4M3Type` / `kIROp_FloatE5M2Type` | `__nv_fp8_e4m3` / `__nv_fp8_e5m2` [source/slang/slang-emit-cuda.cpp:160-163]() |
| `kIROp_BFloat16Type` | `__nv_bfloat16` [source/slang/slang-emit-cuda.cpp:164-165]() |

Sources: [source/slang/slang-emit-cuda.cpp:114-169](), [source/slang/slang-emit-cuda.h:60-62](), [source/slang/slang-emit-cuda.h:99-133]()

### Entry Points and CUDA Kernel Model

The CUDA emitter declares overrides for entry-point attributes, entry-point name generation, function preambles, and parameter emission. The CUDA target documentation describes compute-style entry points as `extern "C" __global__` functions receiving pointers to generated uniform parameter and uniform state structures. It also states that CUDA launch dimensions are selected by the caller: `[numthreads]` is available through reflection and may appear as a source comment, but does not generate varying code. [source/slang/slang-emit-cuda.h:84-94](), [source/slang/slang-emit-cuda.h:105-109](), [docs/cuda-target.md:66-109]()

The available emitter excerpt does not show the implementation of `generateEntryPointNameImpl` or `emitEntryPointAttributesImpl`; therefore, it does not support enumerating emitted OptiX stage prefixes from those functions. [source/slang/slang-emit-cuda.h:84-109]()

Sources: [source/slang/slang-emit-cuda.h:84-109](), [docs/cuda-target.md:66-109]()

---

## CUDA Prelude (`slang-cuda-prelude.h`)

The CUDA prelude establishes compile-time configuration for CUDA and NVRTC. It sets `SLANG_CUDA_RTC` according to `__CUDACC_RTC__`; standard C++ headers shown in the excerpt are included only when not compiling in RTC mode. Optional feature macros control inclusion of CUDA headers for half, FP8, bfloat16, and OptiX. [prelude/slang-cuda-prelude.h:1-44]()

### Visible Prelude Facilities

| Facility | Behavior |
|---|---|
| `SLANG_CUDA_RTC` | Set to `1` when `__CUDACC_RTC__` is defined, otherwise `0`. [prelude/slang-cuda-prelude.h:6-19]() |
| Optional numeric headers | `SLANG_CUDA_ENABLE_HALF`, `SLANG_CUDA_ENABLE_FP8`, and `SLANG_CUDA_ENABLE_BF16` enable their corresponding CUDA headers. [prelude/slang-cuda-prelude.h:21-40]() |
| Optional OptiX header | `SLANG_CUDA_ENABLE_OPTIX` enables `<optix.h>`. [prelude/slang-cuda-prelude.h:42-44]() |
| Offset and infinity macros | Defines `SLANG_OFFSET_OF` when not already defined and supplies `SLANG_INFINITY` if absent. [prelude/slang-cuda-prelude.h:46-54]() |
| Assertions and warp constants | Prelude assertions expand to nothing; default warp size is 32, with associated mask macros. [prelude/slang-cuda-prelude.h:56-65]() |
| CUDA call and inline macros | Defines `SLANG_CUDA_CALL` as `__device__` and provides inline macros. [prelude/slang-cuda-prelude.h:67-73]() |
| Bounds handling | Defines assertion/check macros and optional index-zeroing behavior controlled by `SLANG_ENABLE_BOUND_ZERO_INDEX`. [prelude/slang-cuda-prelude.h:76-119]() |
| Boundary mode defaults | Defaults CUDA boundary mode to `cudaBoundaryModeZero` and the PTX boundary-mode string to `"zero"`. [prelude/slang-cuda-prelude.h:121-139]() |
| Array wrappers | `FixedArray<T, SIZE>` and `Array<T>` perform indexed access through the prelude’s bounds-check macros. [prelude/slang-cuda-prelude.h:141-181]() |
| Texture and surface handles | Defines `CUtexObject` and `CUsurfObject` as unsigned-long-long aliases. [prelude/slang-cuda-prelude.h:183-185]() |
| Sampler placeholders | Declares placeholder pointer types for `SamplerState` and `SamplerComparisonState`. [prelude/slang-cuda-prelude.h:187-197]() |

The prelude comments explain that CUDA texture objects combine texture and sampler state, while the placeholder sampler types simplify code generation; the target documentation similarly states that separate samplers are effectively ignored for CUDA. [prelude/slang-cuda-prelude.h:187-197](), [docs/cuda-target.md:17-23]()

Sources: [prelude/slang-cuda-prelude.h:1-19](), [prelude/slang-cuda-prelude.h:21-73](), [prelude/slang-cuda-prelude.h:76-139](), [prelude/slang-cuda-prelude.h:141-197](), [docs/cuda-target.md:17-23]()

---

## NVRTC Integration and PTX Generation

The CUDA target documentation identifies NVRTC as the compiler used to produce PTX from CUDA source. The pass-through compiler is named `SLANG_PASS_THROUGH_NVRTC`; the documented Slang targets are `SLANG_CUDA_SOURCE` and `SLANG_PTX`, corresponding to `-target cuda` and `-target ptx`. [docs/cuda-target.md:29-39]()

NVRTC must be loadable as a shared library. The documentation describes `-nvrtc-path` as a way to specify a library path or name on the command line, and also documents API routes through `spProcessCommandLineArguments` / `processCommandLineArguments` or `setDownstreamCompilerPath` with `SLANG_PASS_THROUGH_NVRTC`. If a path or name is provided, the documentation says it is the only version searched for; otherwise, Slang attempts to load a library named `nvrtc`, with additional Windows search behavior described in the same document. [docs/cuda-target.md:31-61]()

The supplied source excerpts do not include the NVRTC downstream compiler implementation. Consequently, this page does not attribute particular NVRTC API calls, compiler-option translation details, or internal PTX artifact construction to Slang’s implementation. [docs/cuda-target.md:29-39]()

### Natural-Language-to-Code-Entity Map: NVRTC and PTX

```mermaid
flowchart LR
    "CUDA source" --> "SLANG_PASS_THROUGH_NVRTC"
    "SLANG_PASS_THROUGH_NVRTC" --> "NVRTC shared library"
    "NVRTC shared library" --> "PTX output"
    "SLANG_CUDA_SOURCE" --> "CUDA source"
    "SLANG_PTX" --> "SLANG_PASS_THROUGH_NVRTC"
    "-nvrtc-path" --> "NVRTC library selection"
```

Sources: [docs/cuda-target.md:29-39](), [docs/cuda-target.md:41-61]()

Sources: [docs/cuda-target.md:29-61]()

---

## CUDAExtensionTracker

`CUDAExtensionTracker` derives from `ExtensionTracker`. It stores a bitset of required base types, flags for bfloat16 and FP8, and an SM version. `requireSMVersion` retains the greater of the existing and requested versions; `finalize` is declared as the point to run before reading out values. [source/slang/slang-emit-cuda.h:10-41]()

The CUDA implementation’s `_findBaseTypesUsed` scans the module’s global-scope children for `IRBasicType` instructions and sets a bit corresponding to each basic type found. `CUDAExtensionTracker::finalize` raises the minimum SM requirement to 6.0 when the half base type is required. The implementation comment states that this version is used because a lower version indicated by the CUDA half header did not work with NVRTC builtins. [source/slang/slang-emit-cuda.cpp:77-99](), [source/slang/slang-emit-cuda.cpp:101-112]()

`CUDASourceEmitter` obtains the tracker from `desc.codeGenContext->getExtensionTracker()` and asserts that the cast succeeded. The tracker is thus available through the emitter’s `getExtensionTracker()` override. [source/slang/slang-emit-cuda.h:63-72]()

| Tracker operation | Implementation detail |
|---|---|
| Record a base type | `requireBaseType` sets the flag associated with a `BaseType`; `requireBaseTypes` ORs in a flag set. [source/slang/slang-emit-cuda.h:13-26]() |
| Require FP8 or bfloat16 | `requireFp8` and `requireBfloat16` set corresponding booleans. [source/slang/slang-emit-cuda.h:17-25]() |
| Require an SM version | `requireSMVersion` stores the maximum requested version. [source/slang/slang-emit-cuda.h:28-32]() |
| Finalize half requirements | `finalize` calls `requireSMVersion(SemanticVersion(6, 0))` when half is required. [source/slang/slang-emit-cuda.cpp:101-112]() |
| Inspect module base types | `_findBaseTypesUsed` collects global-scope `IRBasicType` base-type flags. [source/slang/slang-emit-cuda.cpp:77-99]() |

Sources: [source/slang/slang-emit-cuda.h:10-41](), [source/slang/slang-emit-cuda.cpp:77-112]()

---

## Resource Binding and ABI Model in CUDA

### Uniform State and Entry-Point Parameters

The CUDA target documentation gives an example mapping for a compute entry point. Uniform entry-point parameters are grouped in a `UniformEntryPointParams` structure, while ordinary global resource bindings are represented in `UniformState`. The generated kernel signature takes pointers to these structures. The documentation says reflection can be used to determine where specific bindings and parameters are located. [docs/cuda-target.md:66-109]()

| Slang resource or parameter | Documented CUDA representation |
|---|---|
| Uniform entry-point parameters | Members of `UniformEntryPointParams`, passed to the entry point through a pointer. [docs/cuda-target.md:86-105]() |
| Uniform globals and resources | Members of `UniformState`. [docs/cuda-target.md:95-105]() |
| `StructuredBuffer<T>` / `RWStructuredBuffer<T>` | A data pointer and element count. [docs/cuda-target.md:109-116]() |
| `ByteAddressBuffer` / `RWByteAddressBuffer` | A `uint32_t` data pointer and byte size. [docs/cuda-target.md:118-123]() |
| Constant buffers | Pointers to their represented struct types in the documented example. [docs/cuda-target.md:95-101]() |

The prelude excerpt defines `Array<T>` as a pointer plus count, matching the documented pointer-and-size model for unsized arrays. It does not show the complete definitions of structured-buffer or byte-address-buffer wrapper types, so no additional implementation details for those wrappers are asserted here. [prelude/slang-cuda-prelude.h:163-181](), [docs/cuda-target.md:109-123]()

### Textures and Samplers

Read-only CUDA textures are documented as opaque `CUtexObject` handles that combine texture and sampler state. CUDA samplers are not separate objects in this model; the prelude’s `SamplerState` and `SamplerComparisonState` are placeholder pointer types. Read-write textures use CUDA surfaces, and the prelude defines the opaque `CUsurfObject` handle. [docs/cuda-target.md:17-23](), [docs/cuda-target.md:125-131](), [prelude/slang-cuda-prelude.h:183-197]()

The target documentation lists limitations: CUDA support uses texture-object-style binding; texture-array sample layer indices are treated as integers; and some resource types and methods remain unsupported or in progress. [docs/cuda-target.md:17-27]()

Sources: [docs/cuda-target.md:17-27](), [docs/cuda-target.md:66-123](), [docs/cuda-target.md:125-131](), [prelude/slang-cuda-prelude.h:163-197]()

---

## OptiX Stages and Ray-Tracing Integration

The CUDA emitter contains OptiX-related support code. In the supplied excerpt, `getOptixCoopVecComponentTypeName` maps supported cooperative-vector scalar types to OptiX component-type names, and `getOptixCoopVecMatrixLayoutName` maps cooperative-vector matrix layouts to OptiX layout names. The emitter header also declares `emitWMMAFragmentType` for cooperative matrix types. [source/slang/slang-emit-cuda.cpp:25-65](), [source/slang/slang-emit-cuda.h:132-139]()

OptiX-specific target behavior is also exercised by `tests/cuda/optix-intrinsics-comprehensive.slang`. The test checks CUDA source for OptiX ray-query, hit-object, control-flow, transform, and SBT-related names, and checks PTX output for corresponding OptiX PTX instruction names. The test includes `closesthit` and `anyhit` shader declarations and exercises intrinsics such as `HitKind`, `InstanceIndex`, `WorldRayOrigin`, `ObjectRayOrigin`, and `AcceptHitAndEndSearch`. [tests/cuda/optix-intrinsics-comprehensive.slang:1-59](), [tests/cuda/optix-intrinsics-comprehensive.slang:129-203]()

The supplied evidence establishes these OptiX stages and test mappings, but does not provide the complete stage-name generation implementation. It therefore does not justify a complete table of all emitted OptiX entry-point prefixes. [source/slang/slang-emit-cuda.h:84-109](), [tests/cuda/optix-intrinsics-comprehensive.slang:129-203]()

### OptiX Source-to-PTX Test Map

```mermaid
flowchart LR
    "Slang closesthit and anyhit" --> "CUDA source checks"
    "CUDA source checks" --> "optixGetHitKind and optixTraverse"
    "Slang closesthit and anyhit" --> "PTX target checks"
    "PTX target checks" --> "_optix_get_hit_kind and _optix_terminate_ray"
```

Sources: [tests/cuda/optix-intrinsics-comprehensive.slang:1-59](), [tests/cuda/optix-intrinsics-comprehensive.slang:129-203]()

The broader target documentation describes CUDA OptiX ray-tracing support in terms of feature and version constraints for Shader Execution Reordering: ordinary `TraceRay` remains available with OptiX 7.x, while the described SER functionality requires OptiX 8.0 or 8.1 depending on the operation. [docs/shader-execution-reordering.md:24-36]()

Sources: [source/slang/slang-emit-cuda.cpp:25-65](), [source/slang/slang-emit-cuda.h:132-139](), [tests/cuda/optix-intrinsics-comprehensive.slang:1-59](), [tests/cuda/optix-intrinsics-comprehensive.slang:129-203](), [docs/shader-execution-reordering.md:24-36]()

---

## Support Boundaries

The CUDA target documentation labels support preliminary and lists compute-style shaders, CUDA source generation, a bindless CPU-like model, and CUDA-to-PTX compilation through pass-through as features. It also documents limitations around separate samplers, texture-array sampling, resource coverage, and wave intrinsics whose behavior depends on the launch configuration. [docs/cuda-target.md:1-27]()

The compatibility table marks CUDA support for several scalar types and features, but also identifies partial or conditional areas such as half, `tex.GetDimensions`, wave intrinsics, and buffer bounds. Its accompanying text specifies that CUDA half support requires NVRTC to be able to include `cuda_fp16.h` and related files. [docs/target-compatibility.md:9-37](), [docs/target-compatibility.md:49-56]()

Sources: [docs/cuda-target.md:1-27](), [docs/target-compatibility.md:9-37](), [docs/target-compatibility.md:49-56]()

---

## Summary

The visible CUDA backend uses `CUDASourceEmitter`, derived from `CPPSourceEmitter`, to specialize C-like source generation for CUDA. `CUDAExtensionTracker` records type and SM requirements, including a minimum SM 6.0 requirement when half is used. `slang-cuda-prelude.h` provides RTC configuration, optional CUDA feature headers, bounds macros, arrays, and opaque texture/surface and sampler types. Slang’s documentation describes PTX generation through the `SLANG_PASS_THROUGH_NVRTC` path, while CUDA/OptiX tests verify selected source-level and PTX-level intrinsic names. [source/slang/slang-emit-cuda.h:10-72](), [source/slang/slang-emit-cuda.cpp:77-112](), [prelude/slang-cuda-prelude.h:1-19](), [prelude/slang-cuda-prelude.h:76-197](), [docs/cuda-target.md:29-39](), [tests/cuda/optix-intrinsics-comprehensive.slang:1-59]()

Sources: [source/slang/slang-emit-cuda.h:10-72](), [source/slang/slang-emit-cuda.cpp:77-112](), [prelude/slang-cuda-prelude.h:1-19](), [prelude/slang-cuda-prelude.h:76-197](), [docs/cuda-target.md:29-39](), [tests/cuda/optix-intrinsics-comprehensive.slang:1-59]()

---

# Page: PyTorch C++ Bindings

# PyTorch C++ Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prelude/slang-torch-prelude.h](prelude/slang-torch-prelude.h)
- [source/slang/slang-emit-torch.cpp](source/slang/slang-emit-torch.cpp)
- [source/slang/slang-ir-pytorch-cpp-binding.cpp](source/slang/slang-ir-pytorch-cpp-binding.cpp)
- [source/slang/slang-ir-pytorch-cpp-binding.h](source/slang/slang-ir-pytorch-cpp-binding.h)
- [tests/autodiff/hlsl-torch-cross-compile.slang](tests/autodiff/hlsl-torch-cross-compile.slang)
- [tests/autodiff/torch-entrypoint-bodyless.slang](tests/autodiff/torch-entrypoint-bodyless.slang)
- [tests/reflection/tensorview-layout.slang](tests/reflection/tensorview-layout.slang)

</details>



## Purpose and Scope

This page describes the PyTorch-oriented C++ emission and IR transformation entry points visible in the supplied code: `TorchCppSourceEmitter`, `TensorView` conversion, CUDA launch and allocation emission, and the declared binding-generation passes. The available source establishes how these pieces represent and emit PyTorch-facing operations, but does not include the implementation of PyBind11 module registration or the full IR transformation pipeline. [source/slang/slang-emit-torch.cpp:11-209]() [source/slang/slang-ir-pytorch-cpp-binding.h:8-14]() [prelude/slang-torch-prelude.h:70-180]()

Sources: [source/slang/slang-emit-torch.cpp:11-209]() [source/slang/slang-ir-pytorch-cpp-binding.h:8-14]() [prelude/slang-torch-prelude.h:70-180]()

---

## System Overview

The Torch-specific emitter handles IR operations for tensor views, tensor allocation, CUDA stream access, and CUDA kernel launches. The prelude supplies the PyTorch headers and `TensorView` conversion helper that generated code can call. The binding header declares several IR transformation entry points, including `generatePyTorchCppBinding` and `generateHostFunctionsForAutoBindCuda`; their implementations are not shown in the available excerpts. [source/slang/slang-emit-torch.cpp:64-187]() [prelude/slang-torch-prelude.h:1-11] [prelude/slang-torch-prelude.h:70-180]() [source/slang/slang-ir-pytorch-cpp-binding.h:8-14]()

### From Slang Concepts to Code Entities

This diagram associates the PyTorch-binding concepts with the code entities available in the supplied files. It depicts declared transformation entry points and emitter cases, not an inferred call sequence between those components. [source/slang/slang-ir-pytorch-cpp-binding.h:8-14]() [source/slang/slang-emit-torch.cpp:64-187]() [prelude/slang-torch-prelude.h:70-180]()

**Diagram: Binding Concepts and Their Code Entities**

```mermaid
flowchart LR
    AutoPyBindCUDA["AutoPyBindCUDA attribute"]
    HostGeneration["generateHostFunctionsForAutoBindCuda"]
    BindingGeneration["generatePyTorchCppBinding"]
    KernelRemoval["removeTorchKernels"]
    EntryPointRemoval["removeTorchAndCUDAEntryPoints"]
    TorchEmitter["TorchCppSourceEmitter"]
    TensorViewIR["kIROp_MakeTensorView"]
    TensorViewHelper["make_tensor_view"]
    LaunchIR["kIROp_CudaKernelLaunch"]
    TensorView["TensorView"]

    AutoPyBindCUDA --> HostGeneration
    AutoPyBindCUDA --> BindingGeneration
    BindingGeneration --> TorchEmitter
    TorchEmitter --> TensorViewIR
    TensorViewIR --> TensorViewHelper
    TensorViewHelper --> TensorView
    TorchEmitter --> LaunchIR
    BindingGeneration --> KernelRemoval
    BindingGeneration --> EntryPointRemoval
```

Sources: [source/slang/slang-ir-pytorch-cpp-binding.h:8-14]() [source/slang/slang-emit-torch.cpp:64-187]() [prelude/slang-torch-prelude.h:70-180]()

### Emitter and Tensor Data Flow

`kIROp_MakeTensorView` is emitted as a call to `make_tensor_view`; that helper checks the input tensor and constructs a `TensorView`. Separately, the emitter handles `kIROp_CudaKernelLaunch` by emitting a CUDA launch expression. [source/slang/slang-emit-torch.cpp:105-135]() [source/slang/slang-emit-torch.cpp:64-103]() [prelude/slang-torch-prelude.h:83-180]()

**Diagram: Tensor Conversion and Kernel Launch Entities**

```mermaid
flowchart LR
    TorchTensor["torch::Tensor"]
    MakeTensorView["kIROp_MakeTensorView"]
    EmitMakeView["TorchCppSourceEmitter::tryEmitInstExprImpl"]
    Helper["make_tensor_view"]
    View["TensorView"]
    Kernel["CUDA kernel"]
    LaunchIR["kIROp_CudaKernelLaunch"]
    EmitLaunch["TorchCppSourceEmitter::tryEmitInstStmtImpl"]
    Launch["cudaLaunchKernel"]

    TorchTensor --> MakeTensorView
    MakeTensorView --> EmitMakeView
    EmitMakeView --> Helper
    Helper --> View
    Kernel --> LaunchIR
    LaunchIR --> EmitLaunch
    EmitLaunch --> Launch
```

Sources: [source/slang/slang-emit-torch.cpp:64-103]() [source/slang/slang-emit-torch.cpp:105-135]() [prelude/slang-torch-prelude.h:70-180]()

---

## Key Components

### `TorchCppSourceEmitter`

`TorchCppSourceEmitter` has specialized statement and expression emission for selected IR operations. Its statement handler recognizes `kIROp_CudaKernelLaunch`; its expression handler recognizes `kIROp_MakeTensorView`, `kIROp_TorchGetCudaStream`, and `kIROp_AllocateTorchTensor`. Unhandled expressions fall through to `Super::tryEmitInstExprImpl`. [source/slang/slang-emit-torch.cpp:64-103]() [source/slang/slang-emit-torch.cpp:105-187]()

| Code entity | Role |
|---|---|
| `tryEmitInstStmtImpl` | Emits `kIROp_CudaKernelLaunch` as a `cudaLaunchKernel` call wrapped by `AT_CUDA_CHECK`. [source/slang/slang-emit-torch.cpp:64-103]() |
| `tryEmitInstExprImpl` | Emits tensor-view creation, current CUDA stream access, and tensor allocation expressions. [source/slang/slang-emit-torch.cpp:105-187]() |
| `calcTypeName` | Maps `kIROp_TensorViewType` to `TensorView` and `kIROp_TorchTensorType` to `torch::Tensor`. [source/slang/slang-emit-torch.cpp:189-209]() |
| `emitTorchScalarTypeName` | Maps supported IR scalar types to PyTorch scalar-type names. [source/slang/slang-emit-torch.cpp:11-62]() |

Sources: [source/slang/slang-emit-torch.cpp:11-62]() [source/slang/slang-emit-torch.cpp:64-103]() [source/slang/slang-emit-torch.cpp:105-209]()

### IR Transformation Entry Points

The binding header declares these transformations: `generatePyTorchCppBinding`, `generateHostFunctionsForAutoBindCuda`, `removeTorchKernels`, `handleAutoBindNames`, `generateDerivativeWrappers`, `lowerBuiltinTypesForKernelEntryPoints`, and `removeTorchAndCUDAEntryPoints`. The declarations establish the available pass interfaces, but do not specify their ordering or implementation details. [source/slang/slang-ir-pytorch-cpp-binding.h:8-14]()

The implementation excerpt for `slang-ir-pytorch-cpp-binding.cpp` begins with `translateToTupleType` and `makeTargetTuple`. These helpers translate supported IR types and values into target tuple forms. The shown type cases include void, basic types, Torch tensors, matrices, vectors, arrays, structs, and existing target tuples; dimensions or element counts that are not integer literals can cause translation to return `nullptr`. [source/slang/slang-ir-pytorch-cpp-binding.cpp:12-96]() [source/slang/slang-ir-pytorch-cpp-binding.cpp:98-189]()

Sources: [source/slang/slang-ir-pytorch-cpp-binding.h:8-14]() [source/slang/slang-ir-pytorch-cpp-binding.cpp:12-96]() [source/slang/slang-ir-pytorch-cpp-binding.cpp:98-189]()

---

## TensorView Structure and Conversion

`TensorView` is a prelude-defined structure containing a byte pointer, fixed-size arrays of byte strides and dimension sizes, and a dimension count. Its maximum dimension constant is `kSlangTorchTensorMaxDim`, set to 5. The prelude notes that changing the structure layout requires updating hard-coded size and alignment in `_createTypeLayout()` in `slang-type-layout.cpp`. [prelude/slang/slang-torch-prelude.h:70-80]()

`make_tensor_view` accepts a `torch::Tensor`, a diagnostic name, an expected `torch::ScalarType`, and a `requireContiguous` flag. It rejects non-CUDA tensors, mismatched dtypes, and—when requested—non-contiguous tensors. It does not implicitly cast or move tensors to another device. [prelude/slang/slang-torch-prelude.h:83-107]()

The helper obtains a data pointer for recognized scalar types, records each dimension’s size, and converts element strides to byte strides using the element size. It rejects tensors exceeding the maximum dimension count, nonempty tensors with broadcasted zero strides, and nonempty tensors with an invalid data pointer. Empty-tensor detection is based on `numel()`. [prelude/slang/slang-torch-prelude.h:108-179]()

`kIROp_MakeTensorView` emission supplies the tensor operand, its unmangled name, a scalar type derived from the tensor type, and a contiguity flag. The flag is emitted as `true` when the `IRTensorViewType` element type is a vector, and `false` otherwise. [source/slang/slang-emit-torch.cpp:113-130]()

**Diagram: `make_tensor_view` Validation and Construction**

```mermaid
flowchart TD
    Input["torch::Tensor val"]
    Device["Check val.device().is_cuda()"]
    DType["Check val.dtype() against targetScalarType"]
    Contiguous["Check val.is_contiguous() when required"]
    Dimension["Check val.dim() <= kSlangTorchTensorMaxDim"]
    Pointer["Select data_ptr<T>() for scalar type"]
    Shape["Record sizes and byte strides"]
    Broadcast["Reject zero stride for nonempty tensor"]
    Data["Reject null data pointer for nonempty tensor"]
    Result["Return TensorView"]

    Input --> Device --> DType --> Contiguous --> Dimension
    Dimension --> Pointer --> Shape --> Broadcast --> Data --> Result
```

Sources: [prelude/slang/slang-torch-prelude.h:83-179]()

### TensorView Layout Test

The reflection test uses `TensorView<float>` in a parameter structure and checks the reported binding layout: the `tensor` field has size 56 at offset 0, and the following `count` field has size 4 at offset 56. [tests/reflection/tensorview-layout.slang:1-21]()

Sources: [tests/reflection/tensorview-layout.slang:1-21]()

---

## Code Generation Details

### Scalar Type Names

`emitTorchScalarTypeName` first obtains the element type of `IRTorchTensorType`. If that element is an IR vector, it maps the vector’s element type. The shown mappings cover floating-point, integer, and boolean types; an unrecognized operation triggers `SLANG_UNEXPECTED`. [source/slang/slang-emit-torch.cpp:11-62]()

| IR scalar type | Emitted PyTorch scalar type |
|---|---|
| `kIROp_FloatType` | `torch::kFloat32` |
| `kIROp_HalfType` | `torch::kFloat16` |
| `kIROp_BFloat16Type` | `torch::kBFloat16` |
| `kIROp_DoubleType` | `torch::kFloat64` |
| `kIROp_UInt8Type` | `torch::kUInt8` |
| `kIROp_Int8Type` | `torch::kInt8` |
| `kIROp_Int16Type` | `torch::kInt16` |
| `kIROp_IntType` | `torch::kInt32` |
| `kIROp_Int64Type` | `torch::kInt64` |
| `kIROp_BoolType` | `torch::kBool` |

Sources: [source/slang/slang-emit-torch.cpp:11-62]()

### Tensor Allocation

For `kIROp_AllocateTorchTensor`, the emitter selects `torch::empty_like` when the first operand has `IRTorchTensorType`. It supplies CUDA device options and the emitted dtype. Otherwise it emits `torch::empty` with the instruction operands as dimensions; if the result is a Torch tensor whose element type is a vector, it appends the vector element count to the shape. [source/slang/slang-emit-torch.cpp:137-185]()

Sources: [source/slang/slang-emit-torch.cpp:137-185]()

### CUDA Stream and Kernel Launch

`kIROp_TorchGetCudaStream` emits `at::cuda::getCurrentCUDAStream()`. `kIROp_CudaKernelLaunch` emits `cudaLaunchKernel` with the function, grid and block dimensions, argument pointer, zero shared-memory size, and a stream cast to `cudaStream_t`; the call is wrapped in `AT_CUDA_CHECK`. [source/slang/slang-emit-torch.cpp:64-103]() [source/slang/slang-emit-torch.cpp:132-135]()

Sources: [source/slang/slang-emit-torch.cpp:64-103]() [source/slang/slang-emit-torch.cpp:132-135]()

### C++ Type Names

`calcTypeName` emits `TensorView` for `kIROp_TensorViewType` and `torch::Tensor` for `kIROp_TorchTensorType`; other types are delegated to the superclass implementation. [source/slang/slang-emit-torch.cpp:189-209]()

Sources: [source/slang/slang-emit-torch.cpp:189-209]()

---

## PyBind11 and Prelude Integration

The prelude includes `<torch/extension.h>`, CUDA context and utility headers, standard library headers, and Slang C++ support headers. It defines export and calling-convention macros used by generated code, and contains the `TensorView` type and `make_tensor_view` helper. [prelude/slang/slang-torch-prelude.h:1-68]() [prelude/slang/slang-torch-prelude.h:70-180]()

The available emitter excerpt ends at `calcTypeName` and does not show PyBind11 module registration. The binding-generation header declares `generatePyTorchCppBinding`, but the shown declaration alone does not establish the generated module’s registration format or which functions it exposes. [source/slang/slang-emit-torch.cpp:189-210]() [source/slang/slang-ir-pytorch-cpp-binding.h:8-14]()

Sources: [prelude/slang/slang-torch-prelude.h:1-68]() [prelude/slang/slang-torch-prelude.h:70-180]() [source/slang/slang-emit-torch.cpp:189-210]() [source/slang/slang-ir-pytorch-cpp-binding.h:8-14]()

---

## AutoPyBindCUDA and Tests

The cross-compile test marks `torchMain` with `[AutoPyBindCUDA]` and `[CUDAKernel]`; its Torch-target checks expect an exported `__kernel__torchMain` declaration taking a `TensorView` parameter. The same test checks that the CUDA target emits a `__global__` kernel named `__kernel__torchMain`. Its HLSL checks expect `torchMain` and its transformations to be absent from that output. [tests/autodiff/hlsl-torch-cross-compile.slang:1-3]() [tests/autodiff/hlsl-torch-cross-compile.slang:17-30]() [tests/autodiff/hlsl-torch-cross-compile.slang:50-55]()

A separate test specifies that a bodyless `[TorchEntryPoint]` function must produce diagnostic `E55103` with the message that the function requires a body, rather than crashing the compiler. [tests/autodiff/torch-entrypoint-bodyless.slang:1-10]()

These tests establish expected target-specific output and one invalid-entry-point diagnostic. They do not, by themselves, document the complete `AutoPyBindCUDA` transformation sequence or the final Python binding registration behavior. [tests/autodiff/hlsl-torch-cross-compile.slang:1-55]() [tests/autodiff/torch-entrypoint-bodyless.slang:1-10]()

Sources: [tests/autodiff/hlsl-torch-cross-compile.slang:1-55]() [tests/autodiff/torch-entrypoint-bodyless.slang:1-10]() [source/slang/slang-ir-pytorch-cpp-binding.h:8-14]()

---

# Page: Metal & WGSL

# Metal & WGSL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user-guide/a2-01-spirv-target-specific.md](docs/user-guide/a2-01-spirv-target-specific.md)
- [docs/user-guide/a2-02-metal-target-specific.md](docs/user-guide/a2-02-metal-target-specific.md)
- [docs/user-guide/a2-03-wgsl-target-specific.md](docs/user-guide/a2-03-wgsl-target-specific.md)
- [source/slang/slang-emit-metal.cpp](source/slang/slang-emit-metal.cpp)
- [source/slang/slang-emit-metal.h](source/slang/slang-emit-metal.h)
- [source/slang/slang-emit-wgsl.cpp](source/slang/slang-emit-wgsl.cpp)
- [source/slang/slang-emit-wgsl.h](source/slang/slang-emit-wgsl.h)
- [source/slang/slang-ir-legalize-binary-operator.h](source/slang/slang-ir-legalize-binary-operator.h)
- [source/slang/slang-ir-legalize-varying-params.cpp](source/slang/slang-ir-legalize-varying-params.cpp)
- [source/slang/slang-ir-legalize-varying-params.h](source/slang/slang-ir-legalize-varying-params.h)
- [source/slang/slang-ir-metal-legalize.cpp](source/slang/slang-ir-metal-legalize.cpp)
- [source/slang/slang-ir-wgsl-legalize.cpp](source/slang/slang-ir-wgsl-legalize.cpp)
- [tests/bugs/matrix-divided-by-scalar.slang](tests/bugs/matrix-divided-by-scalar.slang)
- [tests/diagnostics/division-by-matrix.slang](tests/diagnostics/division-by-matrix.slang)
- [tests/wgsl/push-constant-immediate.slang](tests/wgsl/push-constant-immediate.slang)

</details>



## Purpose and Scope

This page describes Slang’s Metal Shading Language (MSL) and WebGPU Shading Language (WGSL) backends: their C-like source emitters, target-specific IR legalization, and the shared entry-point varying-parameter legalization interface. The available implementation details cover selected portions of `slang-emit-metal.cpp`, `slang-emit-wgsl.cpp`, `slang-ir-metal-legalize.cpp`, `slang-ir-wgsl-legalize.cpp`, and `slang-ir-legalize-varying-params.cpp`. [source/slang/slang-emit-metal.cpp:15-207]() [source/slang/slang-emit-wgsl.cpp:8-190]() [source/slang/slang-ir-metal-legalize.cpp:15-183]() [source/slang/slang-ir-wgsl-legalize.cpp:14-182]() [source/slang/slang-ir-legalize-varying-params.cpp:19-199]()

Sources: [source/slang/slang-emit-metal.cpp:15-207]() [source/slang/slang-emit-wgsl.cpp:8-190]() [source/slang/slang-ir-metal-legalize.cpp:15-183]() [source/slang/slang-ir-wgsl-legalize.cpp:14-182]() [source/slang/slang-ir-legalize-varying-params.cpp:19-199]()

## Backend Architecture Overview

`MetalSourceEmitter` and `WGSLSourceEmitter` derive from `CLikeSourceEmitter`. The Metal and WGSL IR legalizers contain target-specific transformations, while `slang-ir-legalize-varying-params.cpp` declares shared entry-point legalization functions for both targets. [source/slang/slang-emit-metal.h:32-45]() [source/slang/slang-emit-wgsl.h:9-12]() [source/slang/slang-ir-legalize-varying-params.h:23-40]()

### Compilation Pipeline

**Diagram: Legalization and source-emission entities**

```mermaid
flowchart LR
    IRModule["IRModule"]
    MetalVarying["legalizeEntryPointVaryingParamsForMetal"]
    WgslVarying["legalizeEntryPointVaryingParamsForWGSL"]
    MetalLegalizer["slang-ir-metal-legalize.cpp"]
    WgslLegalizer["slang-ir-wgsl-legalize.cpp"]
    MetalEmitter["MetalSourceEmitter"]
    WgslEmitter["WGSLSourceEmitter"]
    CLike["CLikeSourceEmitter"]
    MSL["Metal source"]
    WGSL["WGSL source"]

    IRModule --> MetalVarying --> MetalLegalizer --> MetalEmitter --> MSL
    IRModule --> WgslVarying --> WgslLegalizer --> WgslEmitter --> WGSL
    CLike -.-> MetalEmitter
    CLike -.-> WgslEmitter
```

This diagram identifies the backend entities and their roles, not a guaranteed invocation order: the available excerpts define the varying-legalization entry points and emitter/legalizer classes, but do not show the driver code that sequences them. [source/slang/slang-ir-legalize-varying-params.h:32-40]() [source/slang/slang-emit-metal.h:32-45]() [source/slang/slang-emit-wgsl.h:9-12]() [source/slang/slang-ir-metal-legalize.cpp:1-12]() [source/slang/slang-ir-wgsl-legalize.cpp:1-12]()

Sources: [source/slang/slang-ir-legalize-varying-params.h:32-40]() [source/slang/slang-emit-metal.h:32-45]() [source/slang/slang-emit-wgsl.h:9-12]() [source/slang/slang-ir-metal-legalize.cpp:1-12]() [source/slang/slang-ir-wgsl-legalize.cpp:1-12]()

---

## Metal Backend

### `MetalSourceEmitter`

`MetalSourceEmitter` is a `CLikeSourceEmitter` subclass. Its header declares Metal-specific overrides for type emission, function and parameter handling, semantics, interpolation, instruction emission, and capability handling. The emitter obtains a `MetalExtensionTracker` from the code-generation context; that tracker records the required Metal language version and whether logging is required. [source/slang/slang-emit-metal.h:9-45]() [source/slang/slang-emit-metal.h:56-104]()

#### Resource type emission

`_emitHLSLTextureType` emits `depth` for shadow textures and `texture` otherwise, then selects a Metal shape spelling based on the Slang texture shape. It adds `_ms` and `_array` for multisampled and array types, emits the vector element type, and chooses an access qualifier. For read access, it uses `access::read` for texture buffers and multisampled textures because Metal does not support `access::sample` for those cases; other read textures use `access::sample`. Write access becomes `access::write`; several read/write-like modes become `access::read_write`. Unhandled shapes or access modes diagnose an unexpected condition. [source/slang/slang-emit-metal.cpp:58-133]()

#### Parameter layout and resource attributes

`emitFuncParamLayoutImpl` obtains the parameter’s `IRLayoutDecoration` and `IRVarLayout`. If no layout exists, a system-value decoration can still trigger `maybeEmitSystemSemantic`; otherwise the function returns. [source/slang/slang-emit-metal.cpp:145-156]()

The helper `unwrapDescriptorHandle` returns the resource type inside an `IRDescriptorHandleType`, or the input type unchanged. This is used because a descriptor handle is bindless on Metal and its binding attributes are selected from the underlying resource type. For texture and sampler checks, the emitter unwraps at most one sized array level. The code comments explain that nested and unsized arrays do not have a direct MSL argument spelling, and that MSL resource arrays must contain textures or samplers. [source/slang/slang-emit-metal.cpp:135-143]() [source/slang/slang-emit-metal.cpp:158-170]()

The visible layout cases emit `[[texture(N)]]` for texture resources, `[[buffer(N)]]` for supported buffer-like parameter types, and `[[sampler(N)]]` for sampler parameters. Buffer arrays are deliberately not given a direct buffer attribute in this path; the comment notes that they need routing through an argument buffer. A varying input layout emits `[[stage_in]]`. [source/slang/slang-emit-metal.cpp:171-207]()

`_emitHLSLParameterGroup` asserts that it should not be reached: Metal does not allow shader parameters declared as global variables in this representation. [source/slang/slang-emit-metal.cpp:47-56]()

**Diagram: Metal resource type and binding emission**

```mermaid
flowchart TD
    Param["IR parameter"]
    Layout["IRVarLayout offset attributes"]
    Handle["unwrapDescriptorHandle"]
    Array["one sized IRArrayType level"]
    Texture["IRTextureTypeBase or IRTextureBufferType"]
    Buffer["IRPtrTypeBase or buffer or parameter-group type"]
    Sampler["IRSamplerStateTypeBase"]
    TexAttr["[[texture(offset)]]"]
    BufAttr["[[buffer(offset)]]"]
    SampAttr["[[sampler(offset)]]"]
    StageIn["[[stage_in]]"]

    Param --> Layout
    Param --> Handle --> Array
    Array --> Texture
    Array --> Sampler
    Layout --> Texture --> TexAttr
    Layout --> Buffer --> BufAttr
    Layout --> Sampler --> SampAttr
    Layout --> StageIn
```

The diagram summarizes the branches visible in `emitFuncParamLayoutImpl`; it does not imply that every parameter can use every attribute. [source/slang/slang-emit-metal.cpp:135-207]()

Sources: [source/slang/slang-emit-metal.cpp:47-56]() [source/slang/slang-emit-metal.cpp:58-133]() [source/slang/slang-emit-metal.cpp:135-207]()

### Metal IR legalization

#### Image-store values

`legalizeImageStoreValue` leaves an already four-component vector unchanged. Otherwise, it extracts existing vector components when the element count is known, or uses the scalar value as the initial component, then adds zero-valued components until there are four. It constructs a four-component vector and replaces operand 2 of the `IRImageStore`. The implementation comments explain that Metal requires image stores to use four-component values even when unused channels are ignored. [source/slang/slang-ir-metal-legalize.cpp:15-61]()

#### Vector-element arguments to calls

`legalizeFuncBody` visits function instructions and examines `IRCall` arguments. If an argument is an `IRGetElementPtr` whose pointed-to value type is a vector, the pass creates a temporary, loads the addressed value into it before the call, substitutes the temporary as the argument, and stores the possibly modified temporary back to the original address after the call. This handles Metal’s restriction against taking the address of a vector element for a call argument. [source/slang/slang-ir-metal-legalize.cpp:63-118]()

The same function dispatches `IRImageStore` instructions to `legalizeImageStoreValue`. [source/slang/slang-ir-metal-legalize.cpp:119-123]()

#### Address-space assignment

`MetalAddressSpaceAssigner::tryAssignAddressSpace` assigns `ThreadLocal` to `kIROp_Var` and `Global` to `kIROp_RWStructuredBufferGetElementPtr`. For loads, it derives an address space from the variable type and uses it when the result is not `Generic`. [source/slang/slang-ir-metal-legalize.cpp:127-152]()

Its `getAddressSpaceFromVarType` maps uniform parameter groups to `Uniform`, byte-address buffers and structured buffers to `Global`, and begins handling pointer types that carry explicit address spaces. The visible pointer-handling comment explains that abstract `StorageBuffer` pointers are mapped to Metal `Global`/`device` memory because Metal has no distinct storage-buffer address space. [source/slang/slang-ir-metal-legalize.cpp:154-183]()

**Diagram: Metal function-body fixups**

```mermaid
flowchart TD
    Func["IRFunc"]
    Call["IRCall argument scan"]
    GEP["IRGetElementPtr"]
    Vector["pointed-to IRVectorType"]
    Temp["emitVar temporary"]
    Load["emitLoad original element"]
    Invoke["call uses temporary"]
    Store["emitStore modified value"]
    Image["IRImageStore"]
    StoreLegalize["legalizeImageStoreValue"]

    Func --> Call --> GEP --> Vector --> Temp
    Temp --> Load --> Invoke --> Store
    Func --> Image --> StoreLegalize
```

For vector-element call arguments, the temporary bridges the pre-call load and post-call writeback. Image stores take a separate path through `legalizeImageStoreValue`. [source/slang/slang-ir-metal-legalize.cpp:63-123]()

Sources: [source/slang/slang-ir-metal-legalize.cpp:15-61]() [source/slang/slang-ir-metal-legalize.cpp:63-123]() [source/slang/slang-ir-metal-legalize.cpp:127-183]()

---

## WGSL Backend

### `WGSLSourceEmitter`

`WGSLSourceEmitter` derives from `CLikeSourceEmitter` and overrides WGSL-specific behavior for parameter groups, entry-point attributes, types, instructions, declarations, semantics, extensions, and other emission details. Its header declares that WGSL resource types are bindless. It also selects `loop` as the unconditional-loop spelling, reports no switch fall-through support, and suppresses the switch-case terminating break. [source/slang/slang-emit-wgsl.h:9-82]()

The constructor obtains a `ShaderExtensionTracker` from the code-generation context and asserts that it exists. [source/slang/slang-emit-wgsl.cpp:55-61]()

#### Matrix representation

The WGSL emitter documents a terminology reversal: a Slang column maps to a WGSL row, and a Slang row maps to a WGSL column. Consequently, emitted matrices represent the transpose of the Slang matrix, and matrix and vector-matrix product order must be reversed. The stated tradeoff is simpler and faster-to-compile generated WGSL, avoiding many explicit transpose operations or more complicated transformations. [source/slang/slang-emit-wgsl.cpp:8-29]()

#### Parameters and bindings

`emitParameterGroupImpl` obtains the variable layout, constructs an `EmitVarChain`, and inspects parameter-group container and element layouts where applicable. [source/slang/slang-emit-wgsl.cpp:103-124]()

When the container layout has a `PushConstantBuffer` offset, it emits a `var<immediate>` declaration without `@group` or `@binding`, sets `m_requiresImmediateAddressSpace`, and returns. The implementation comments identify WGSL’s `immediate_address_space` language extension as the enabling mechanism. [source/slang/slang-emit-wgsl.cpp:125-138]()

For the visible resource-layout cases, varying input and output resources emit `@location(offset)`. A nonzero space is not handled and triggers an assertion. Specialization constants emit `override`. Uniform, constant-buffer, shader-resource, unordered-access, sampler-state, and descriptor-table-slot kinds emit `@binding(...) @group(...)`, with the values obtained from the container chain’s binding-layout helpers. [source/slang/slang-emit-wgsl.cpp:140-185]()

The push-constant test confirms the expected output includes `requires immediate_address_space;` and `var<immediate>`, with no `var<uniform>` for that push-constant declaration. [tests/wgsl/push-constant-immediate.slang:1-10]()

#### Other emission rules

`emitTempModifiers` reports a diagnostic when an IR temporary has `IRPreciseDecoration`, because WGSL has no `precise` keyword. [source/slang/slang-emit-wgsl.cpp:63-72]()

`emitSwitchCaseSelectorsImpl` emits multiple selectors as a comma-separated WGSL case label, rather than a sequence of C-like `case` labels. [source/slang/slang-emit-wgsl.cpp:74-101]()

The emitter defines prelude helpers for infinity and NaN. The accompanying comments explain that WGSL rejects direct expressions such as `1.0/0.0`; the helpers assign operands to variables before division. [source/slang/slang-emit-wgsl.cpp:34-53]()

**Diagram: WGSL parameter-layout decisions**

```mermaid
flowchart TD
    Param["IRGlobalParam"]
    Layout["IRVarLayout and EmitVarChain"]
    Push["PushConstantBuffer offset"]
    Immediate["var<immediate>"]
    Varying["VaryingInput or VaryingOutput"]
    Location["@location(offset)"]
    Spec["SpecializationConstant"]
    Override["override"]
    Resource["Uniform or resource binding kind"]
    Binding["@binding(index) @group(space)"]

    Param --> Layout
    Layout --> Push --> Immediate
    Layout --> Varying --> Location
    Layout --> Spec --> Override
    Layout --> Resource --> Binding
```

The diagram covers the cases shown in `emitParameterGroupImpl`; it omits other behavior that may be implemented outside the supplied excerpt. [source/slang/slang-emit-wgsl.cpp:103-185]()

Sources: [source/slang/slang-emit-wgsl.cpp:8-72]() [source/slang/slang-emit-wgsl.cpp:74-101]() [source/slang/slang-emit-wgsl.cpp:103-185]() [source/slang/slang-emit-wgsl.h:9-82]() [tests/wgsl/push-constant-immediate.slang:1-10]()

### WGSL IR legalization

#### Call arguments and copy-in/copy-out

`paramHasCopyInOutSemantics` checks the callee’s `IRFuncType` parameter and returns true for `IROutParamType` or `IRBorrowInOutParamType`. If the signature is unavailable or the index is out of range, it returns false. [source/slang/slang-ir-wgsl-legalize.cpp:14-27]()

`legalizeCall` handles pointer arguments that WGSL cannot pass directly. By-reference parameters and block-local variables are left unchanged. For module-scope variables, it creates a bridge only when the callee parameter has copy-in/out semantics; otherwise the original object remains the argument. Other pointers—such as pointers to subparts of a composite—are bridged. [source/slang/slang-ir-wgsl-legalize.cpp:29-84]()

For each bridged argument, the pass creates a function-address-space temporary, initializes it by loading the original argument, replaces the call operand with that temporary, and records a pending writeback. After the call, it stores the temporary’s value back to the original destination. [source/slang/slang-ir-wgsl-legalize.cpp:85-100]()

#### Return values and switches

`legalizeFunc` visits returns from functions with integral result types. When a returned value is also integral, it inserts a cast to the function’s declared result type and replaces the return operand. [source/slang/slang-ir-wgsl-legalize.cpp:102-124]()

`legalizeSwitch` checks whether the switch’s default label is its break label. If so, it creates a default block that branches to the break label, rebuilds the switch with that default block, transfers decorations, and removes the original switch. This supplies a default case when one is missing, as required by WGSL. [source/slang/slang-ir-wgsl-legalize.cpp:126-152]()

#### Instruction processing

`processInst` dispatches calls to `legalizeCall` and switches to `legalizeSwitch`. The shown portion also lists binary arithmetic, bitwise, shift, and comparison operations for type legalization; its comment says this ensures both operands have matching type characteristics, including vector and matrix-ness. [source/slang/slang-ir-wgsl-legalize.cpp:154-182]()

**Diagram: WGSL call-argument bridge**

```mermaid
flowchart TD
    Call["IRCall"]
    Pointer["pointer argument"]
    Direct["IRParam or block-local IRVar"]
    Global["module-scope IRVar or IRGlobalVar or IRGlobalParam"]
    CopyMode["paramHasCopyInOutSemantics"]
    Subpart["pointer to composite subpart or other pointer"]
    Temp["emitVar in AddressSpace::Function"]
    Init["load original and store temporary"]
    Replace["replace call argument"]
    Writeback["store temporary through original pointer"]

    Call --> Pointer
    Pointer --> Direct
    Pointer --> Global --> CopyMode
    Pointer --> Subpart --> Temp
    CopyMode -->| "copy-in/out" | Temp
    CopyMode -->| "otherwise unchanged" | Direct
    Temp --> Init --> Replace --> Writeback
```

The bridge applies to the argument cases described in `legalizeCall`; the diagram’s “otherwise unchanged” branch captures the global-object case when the callee parameter is not identified as copy-in/out. [source/slang/slang-ir-wgsl-legalize.cpp:14-100]()

Sources: [source/slang/slang-ir-wgsl-legalize.cpp:14-100]() [source/slang/slang-ir-wgsl-legalize.cpp:102-152]() [source/slang/slang-ir-wgsl-legalize.cpp:154-182]()

---

## Shared Legalization Infrastructure

### Varying parameter legalization

The varying-parameter pass translates entry-point signatures because different targets cannot use the HLSL/Slang convention directly. The file describes target models including global varying variables and built-ins for GLSL/SPIR-V, built-ins such as `threadIdx` for CUDA, and a `ComputeThreadVaryingInput` caller-provided value for CPU compilation. [source/slang/slang-ir-legalize-varying-params.cpp:42-71]()

The shared work includes treating an entry-point return value consistently with an `out` parameter, recursively processing arrays and struct fields to find leaf varyings, supporting structs that mix user and system values, and desugaring `inout` varyings into distinct input and output parameters for targets such as GLSL. [source/slang/slang-ir-legalize-varying-params.cpp:67-85]()

`LegalizedVaryingVal` represents a legalized value as `None`, a single IR value, or an address. `materialize` returns a value directly or emits a load for an address; `assign` stores a materialized source into an address destination and does nothing for `None`. [source/slang/slang-ir-legalize-varying-params.cpp:87-180]()

`convertSystemValueSemanticNameToEnum` lowercases a semantic name and matches it against `SYSTEM_VALUE_SEMANTIC_NAMES`, returning `Unknown` when no name matches. The macro and enum list are declared in the corresponding header. [source/slang/slang-ir-legalize-varying-params.cpp:19-40]() [source/slang/slang-ir-legalize-varying-params.h:44-100]()

The header exposes separate entry points for Metal and WGSL legalization, each accepting an IR module, diagnostic sink, and entry-point list. [source/slang/slang-ir-legalize-varying-params.h:32-40]()

**Diagram: From entry-point signature concepts to legalization entities**

```mermaid
flowchart LR
    Signature["Slang or HLSL entry-point signature"]
    ReturnOut["return value and out parameter"]
    Nested["struct and array varying leaves"]
    Mixed["user and system semantics"]
    Inout["inout varying"]
    Semantic["convertSystemValueSemanticNameToEnum"]
    Value["LegalizedVaryingVal"]
    Metal["legalizeEntryPointVaryingParamsForMetal"]
    WGSL["legalizeEntryPointVaryingParamsForWGSL"]
    EntryInfo["EntryPointInfo"]

    Signature --> ReturnOut
    Signature --> Nested
    Signature --> Mixed
    Signature --> Inout
    Mixed --> Semantic
    ReturnOut --> Value
    Nested --> Value
    Inout --> Value
    Value --> Metal
    Value --> WGSL
    EntryInfo --> Metal
    EntryInfo --> WGSL
```

This diagram associates the source-level signature cases documented by the pass with its named IR helpers and target entry points. It does not specify the detailed transformations performed inside the target-specific functions, whose implementations are outside the supplied excerpts. [source/slang/slang-ir-legalize-varying-params.cpp:42-85]() [source/slang/slang-ir-legalize-varying-params.cpp:87-180]() [source/slang/slang-ir-legalize-varying-params.h:17-40]()

Sources: [source/slang/slang-ir-legalize-varying-params.cpp:19-40]() [source/slang/slang-ir-legalize-varying-params.cpp:42-85]() [source/slang/slang-ir-legalize-varying-params.cpp:87-180]() [source/slang/slang-ir-legalize-varying-params.h:17-100]()

---

## System-Value Semantic Mapping

The target documentation describes the following selected system-value mappings. The WGSL documentation marks many other semantics as unsupported; the table lists only mappings present in both supplied documentation excerpts. [docs/user-guide/a2-02-metal-target-specific.md:26-61]() [docs/user-guide/a2-03-wgsl-target-specific.md:12-61]()

| Slang semantic | Metal | WGSL |
|---|---|---|
| `SV_Position` | `[[position]]` | `@builtin(position)` |
| `SV_Coverage` | `[[sample_mask]]` | `@builtin(sample_mask)` |
| `SV_Depth` | `[[depth(any)]]` | `@builtin(frag_depth)` |
| `SV_DispatchThreadID` | `[[thread_position_in_grid]]` | `@builtin(global_invocation_id)` |
| `SV_GroupID` | `[[threadgroup_position_in_grid]]` | `@builtin(workgroup_id)` |
| `SV_GroupThreadID` | `[[thread_position_in_threadgroup]]` | `@builtin(local_invocation_id)` |
| `SV_GroupIndex` | Calculated from group-thread ID and group extents | `@builtin(local_invocation_index)` |
| `SV_InstanceID` | `[[instance_id]] - [[base_instance]]` | `@builtin(instance_index)` |
| `SV_IsFrontFace` | `[[front_facing]]` | `@builtin(front_facing)` |
| `SV_SampleIndex` | `[[sample_id]]` | `@builtin(sample_index)` |
| `SV_VertexID` | `[[vertex_id]]` | `@builtin(vertex_index)` |

The documentation notes that WGSL’s `instance_index` includes the base instance, unlike D3D, SPIR-V, and Metal’s `SV_InstanceID` convention; WGSL has no base-instance builtin to subtract. [docs/user-guide/a2-02-metal-target-specific.md:59-61]() [docs/user-guide/a2-03-wgsl-target-specific.md:59-61]()

Sources: [docs/user-guide/a2-02-metal-target-specific.md:26-61]() [docs/user-guide/a2-03-wgsl-target-specific.md:12-61]()

---

## Target-Specific Entry-Point Behavior

The Metal target documentation states that entry-point struct parameters are flattened, varying inputs are packed into a single struct, system-value semantics become Metal attributes, and parameters without semantics receive automatic attribute indices. It also documents a metadata limitation: because varying inputs are packed into one `[[stage_in]]` struct, `isParameterLocationUsed` cannot distinguish individual varying inputs within that struct. [docs/user-guide/a2-02-metal-target-specific.md:11-24]()

The WGSL target documentation describes struct parameters and returned structs being flattened, varying inputs being packed into a single struct, system-value semantics becoming WGSL built-ins, and parameters without semantics receiving automatic locations. It records the analogous metadata limitation for packed varying inputs. [docs/user-guide/a2-03-wgsl-target-specific.md:111-125]()

Sources: [docs/user-guide/a2-02-metal-target-specific.md:11-24]() [docs/user-guide/a2-03-wgsl-target-specific.md:111-125]()

---

## Conclusion

The Metal and WGSL backends combine C-like source emission with target-specific IR legalization. The visible Metal legalization handles image-store vector width, vector-element call arguments, and selected address-space assignments. WGSL legalization bridges certain pointer arguments through function-space temporaries, ensures switches have defaults, and casts integral return values when needed. Shared varying-parameter infrastructure models legalized values and exposes target-specific entry points for Metal and WGSL. [source/slang/slang-ir-metal-legalize.cpp:15-183]() [source/slang/slang-ir-wgsl-legalize.cpp:14-182]() [source/slang/slang-ir-legalize-varying-params.cpp:42-180]() [source/slang/slang-ir-legalize-varying-params.h:32-40]()

Sources: [source/slang/slang-ir-metal-legalize.cpp:15-183]() [source/slang/slang-ir-wgsl-legalize.cpp:14-182]() [source/slang/slang-ir-legalize-varying-params.cpp:42-180]() [source/slang/slang-ir-legalize-varying-params.h:32-40]()

---

# Page: Downstream Compiler Integration

# Downstream Compiler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/slang-com-helper.h](include/slang-com-helper.h)
- [include/slang-com-ptr.h](include/slang-com-ptr.h)
- [source/compiler-core/slang-artifact-desc-util.cpp](source/compiler-core/slang-artifact-desc-util.cpp)
- [source/compiler-core/slang-artifact-handler-impl.cpp](source/compiler-core/slang-artifact-handler-impl.cpp)
- [source/compiler-core/slang-artifact-impl.cpp](source/compiler-core/slang-artifact-impl.cpp)
- [source/compiler-core/slang-artifact-impl.h](source/compiler-core/slang-artifact-impl.h)
- [source/compiler-core/slang-artifact-representation-impl.cpp](source/compiler-core/slang-artifact-representation-impl.cpp)
- [source/compiler-core/slang-artifact-representation-impl.h](source/compiler-core/slang-artifact-representation-impl.h)
- [source/compiler-core/slang-artifact-representation.h](source/compiler-core/slang-artifact-representation.h)
- [source/compiler-core/slang-artifact-util.cpp](source/compiler-core/slang-artifact-util.cpp)
- [source/compiler-core/slang-artifact-util.h](source/compiler-core/slang-artifact-util.h)
- [source/compiler-core/slang-artifact.h](source/compiler-core/slang-artifact.h)
- [source/compiler-core/slang-downstream-compiler-util.cpp](source/compiler-core/slang-downstream-compiler-util.cpp)
- [source/compiler-core/slang-downstream-compiler.cpp](source/compiler-core/slang-downstream-compiler.cpp)
- [source/compiler-core/slang-downstream-compiler.h](source/compiler-core/slang-downstream-compiler.h)
- [source/compiler-core/slang-dxc-compiler.cpp](source/compiler-core/slang-dxc-compiler.cpp)
- [source/compiler-core/slang-fxc-compiler.cpp](source/compiler-core/slang-fxc-compiler.cpp)
- [source/compiler-core/slang-gcc-compiler-util.cpp](source/compiler-core/slang-gcc-compiler-util.cpp)
- [source/compiler-core/slang-glslang-compiler.cpp](source/compiler-core/slang-glslang-compiler.cpp)
- [source/compiler-core/slang-nvrtc-compiler.cpp](source/compiler-core/slang-nvrtc-compiler.cpp)
- [source/compiler-core/slang-token.cpp](source/compiler-core/slang-token.cpp)
- [source/compiler-core/slang-visual-studio-compiler-util.cpp](source/compiler-core/slang-visual-studio-compiler-util.cpp)
- [source/core/slang-shared-library.cpp](source/core/slang-shared-library.cpp)
- [source/core/slang-shared-library.h](source/core/slang-shared-library.h)
- [source/core/slang-writer.cpp](source/core/slang-writer.cpp)
- [source/core/slang-writer.h](source/core/slang-writer.h)
- [source/slang-glslang/slang-glslang.cpp](source/slang-glslang/slang-glslang.cpp)
- [source/slang-glslang/slang-glslang.h](source/slang-glslang/slang-glslang.h)
- [source/slang/slang-artifact-output-util.cpp](source/slang/slang-artifact-output-util.cpp)
- [tools/slang-test/parse-diagnostic-util.cpp](tools/slang-test/parse-diagnostic-util.cpp)
- [tools/slang-test/parse-diagnostic-util.h](tools/slang-test/parse-diagnostic-util.h)

</details>



## Purpose and Scope

This page describes the downstream compiler layer: the `IDownstreamCompiler` abstraction, shared-library and command-line integration patterns, compiler-specific wrappers, artifact and diagnostic handling, and the available compiler loading and identification mechanisms. The supplied source excerpts show implementation details for glslang, DXC, FXC, NVRTC, GCC-family utilities, shared-library loading, and artifact descriptions; they do not expose the full compiler-discovery registry or the complete implementations of every wrapper. [source/compiler-core/slang-downstream-compiler.h:21-54](), [source/compiler-core/slang-downstream-compiler.cpp:23-76]()

Sources: [source/compiler-core/slang-downstream-compiler.h:21-54](), [source/compiler-core/slang-downstream-compiler.cpp:23-76]()

## Architecture Overview

Downstream compilers share a common abstraction, while implementations choose an invocation mechanism appropriate to the tool. `DownstreamCompilerBase` exposes `IDownstreamCompiler` through its interface-query mechanism and provides common path lookup from a loaded-library symbol. `CommandLineDownstreamCompiler` supplies a process-oriented path that assembles arguments, calculates compilation products, and executes a command line. [source/compiler-core/slang-downstream-compiler.cpp:23-76](), [source/compiler-core/slang-downstream-compiler.cpp:78-190]()

The shown in-process wrappers—`GlslangDownstreamCompiler`, `FXCDownstreamCompiler`, and `NVRTCDownstreamCompiler`—derive from `DownstreamCompilerBase`, keep function pointers to external APIs, and retain an `ISlangSharedLibrary` reference. The DXC implementation also calls into DXC interfaces and adapts DXC blobs to Slang blobs. [source/compiler-core/slang-glslang-compiler.cpp:34-88](), [source/compiler-core/slang-fxc-compiler.cpp:111-139](), [source/compiler-core/slang-nvrtc-compiler.cpp:104-137](), [source/compiler-core/slang-dxc-compiler.cpp:64-123]()

### System Architecture Diagram

```mermaid
graph TB
    Backend["Slang backend"]
    Interface["IDownstreamCompiler"]
    Base["DownstreamCompilerBase"]
    Cmd["CommandLineDownstreamCompiler"]
    Glslang["GlslangDownstreamCompiler"]
    DXC["DXCDownstreamCompiler"]
    FXC["FXCDownstreamCompiler"]
    NVRTC["NVRTCDownstreamCompiler"]
    GCCUtil["GCCDownstreamCompilerUtil"]
    Loader["DefaultSharedLibraryLoader"]
    Library["ISlangSharedLibrary"]
    Process["ProcessUtil"]

    Backend --> Interface
    Interface --> Base
    Base --> Glslang
    Base --> DXC
    Base --> FXC
    Base --> NVRTC
    Base --> Cmd
    Cmd --> Process
    Glslang --> Library
    DXC --> Library
    FXC --> Library
    NVRTC --> Library
    Loader --> Library
    GCCUtil --> Cmd
```

Sources: [source/compiler-core/slang-downstream-compiler.cpp:23-76](), [source/compiler-core/slang-downstream-compiler.cpp:78-190](), [source/compiler-core/slang-glslang-compiler.cpp:34-88](), [source/compiler-core/slang-dxc-compiler.cpp:64-123](), [source/compiler-core/slang-fxc-compiler.cpp:111-139](), [source/compiler-core/slang-nvrtc-compiler.cpp:104-137](), [source/core/slang-shared-library.cpp:21-72](), [source/compiler-core/slang-gcc-compiler-util.cpp:47-140]()

Sources: [source/compiler-core/slang-downstream-compiler.cpp:23-76](), [source/compiler-core/slang-downstream-compiler.cpp:78-190](), [source/compiler-core/slang-glslang-compiler.cpp:34-88](), [source/compiler-core/slang-dxc-compiler.cpp:64-123](), [source/compiler-core/slang-fxc-compiler.cpp:111-139](), [source/compiler-core/slang-nvrtc-compiler.cpp:104-137](), [source/core/slang-shared-library.cpp:21-72](), [source/compiler-core/slang-gcc-compiler-util.cpp:47-140]()

## Core Interfaces and Data Structures

### `IDownstreamCompiler` and `DownstreamCompilerBase`

The compiler-specific declarations show the operations exposed through `IDownstreamCompiler`: `compile`, `canConvert`, `convert`, and `isFileBased`; particular wrappers additionally override operations such as `getPath`, `getVersionString`, `validate`, `disassemble`, and `link`. [source/compiler-core/slang-glslang-compiler.cpp:34-62](), [source/compiler-core/slang-fxc-compiler.cpp:111-130](), [source/compiler-core/slang-nvrtc-compiler.cpp:104-123]()

`DownstreamCompilerBase::getInterface` returns the `IDownstreamCompiler` view for the relevant interface GUIDs. Its `getObject` path separately exposes `IDownstreamCompilerPathProvider` as a borrowed object, rather than as a ref-counted interface. The base `convert` implementation returns `SLANG_E_NOT_AVAILABLE`; wrappers can override it when they support conversion. [source/compiler-core/slang-downstream-compiler.cpp:25-67]()

`DownstreamCompilerBase::getPathFromSymbol` resolves the shared-library filename containing a supplied symbol and returns it as a blob, or reports `SLANG_E_NOT_AVAILABLE` if no path can be determined. [source/compiler-core/slang-downstream-compiler.cpp:69-76]()

### `DownstreamCompilerBase` and `CommandLineDownstreamCompiler`

`CommandLineDownstreamCompiler::compile` first checks the version compatibility of its `CompileOptions`. It creates a result artifact and associated diagnostics early, copies the configured command line, and uses `calcArgs` and `calcCompileProducts` to prepare and identify outputs. If no module path is supplied, it creates a lock file and uses that path for the compilation. [source/compiler-core/slang-downstream-compiler.cpp:80-151](), [source/compiler-core/slang-downstream-compiler.cpp:154-188]()

The base class and command-line path therefore separate common interface behavior from command-line execution setup. The shown source excerpt reaches the process-execution setup but does not include the rest of that function’s implementation. [source/compiler-core/slang-downstream-compiler.cpp:78-196]()

### Versioned Compile Options and Compiler Description

`DownstreamCompilerDesc` identifies a compiler using a `SlangPassThrough` type and a `SemanticVersion`. It provides equality, hashing, a combined major/minor version value, and a check for whether a version is set. [source/compiler-core/slang-downstream-compiler.h:21-54]()

`VersionedStruct` carries an identifier and size. `getCompatibleVersion` checks the identifier and copies compatible bytes into the current structure when an older, smaller version is passed. `DownstreamCompileOptions` is explicitly described as crossing shared-library boundaries; its comments require trivially copyable fields and appending new fields without reusing padding from earlier versions. [source/compiler-core/slang-downstream-compiler.h:56-129](), [source/compiler-core/slang-downstream-compiler.h:143-160]()

The downstream options define flags for exception handling, verbosity, security checks, floating-point formats, and logging, plus optimization and debug-information levels. [source/compiler-core/slang-downstream-compiler.h:162-195]()

### Interface and Invocation Relationships

```mermaid
classDiagram
    class IDownstreamCompiler {
        <<interface>>
        +compile(options, outArtifact)
        +canConvert(from, to)
        +convert(from, to, outArtifact)
        +isFileBased()
    }
    class DownstreamCompilerBase {
        +getInterface(guid)
        +getObject(guid)
        +getPathFromSymbol(symbol, outPath)
    }
    class CommandLineDownstreamCompiler {
        +compile(options, outArtifact)
        +calcArgs(options, cmdLine)
        +calcCompileProducts(options, flags, lockFile, artifacts)
    }
    class GlslangDownstreamCompiler {
        +compile(options, outResult)
        +validate(contents, size)
        +disassemble(contents, size)
        +link(modules, sizes, count, outArtifact)
    }
    class FXCDownstreamCompiler {
        +compile(options, outArtifact)
        +canConvert(from, to)
        +convert(from, to, outArtifact)
    }
    class NVRTCDownstreamCompiler {
        +compile(options, outArtifact)
        +canConvert(from, to)
        +convert(from, to, outArtifact)
    }

    IDownstreamCompiler <|.. DownstreamCompilerBase
    DownstreamCompilerBase <|-- CommandLineDownstreamCompiler
    DownstreamCompilerBase <|-- GlslangDownstreamCompiler
    DownstreamCompilerBase <|-- FXCDownstreamCompiler
    DownstreamCompilerBase <|-- NVRTCDownstreamCompiler
```

Sources: [source/compiler-core/slang-downstream-compiler.cpp:23-76](), [source/compiler-core/slang-downstream-compiler.cpp:78-188](), [source/compiler-core/slang-glslang-compiler.cpp:34-65](), [source/compiler-core/slang-fxc-compiler.cpp:111-130](), [source/compiler-core/slang-nvrtc-compiler.cpp:104-123]()

Sources: [source/compiler-core/slang-downstream-compiler.h:21-54](), [source/compiler-core/slang-downstream-compiler.h:56-129](), [source/compiler-core/slang-downstream-compiler.h:143-195]()

## Compiler Implementations

### 1. glslang Integration

The glslang path has two layers. `GlslangDownstreamCompiler` loads exported functions from a shared library using `findFuncByName`, including versioned compile entry points, SPIR-V validation and disassembly functions, and the SPIR-V linker. Initialization fails if none of the compile entry points is available. It retains the library so the resolved functions remain usable. [source/compiler-core/slang-glslang-compiler.cpp:90-112]()

The wrapper library defines a versioned C-style request structure. The request carries source or input-buffer bounds, diagnostic and output callbacks, stage, action, optimization and debug settings; later versions add SPIR-V target/version, entry-point name, and SPIR-V optimizer flags. [source/slang-glslang/slang-glslang.h:27-38](), [source/slang-glslang/slang-glslang.h:47-154]()

`GlslangDownstreamCompiler::_invoke` selects the newest available compile entry point. If optimizer flags were requested but only an older entry point is loaded, it reports an error rather than silently dropping those flags. Otherwise it adapts the request to the available older structure version. [source/compiler-core/slang-glslang-compiler.cpp:141-180]()

The wrapper source describes itself as a controlled glslang invocation layer. It initializes `TBuiltInResource` with broad limits, exposes SPIR-V validation using SPIRV-Tools with Vulkan 1.4 validation settings, and exposes SPIR-V disassembly through `spvBinaryToText`. [source/slang-glslang/slang-glslang.cpp:22-70](), [source/slang-glslang/slang-glslang.cpp:170-189](), [source/slang-glslang/slang-glslang.cpp:191-229]()

#### glslang Request and Wrapper Flow

```mermaid
sequenceDiagram
    participant Caller as "GlslangDownstreamCompiler"
    participant Loader as "ISlangSharedLibrary"
    participant Entry as "glslang_compile_1_3 or older entry point"
    participant Wrapper as "slang-glslang.cpp"
    participant Tools as "SPIRV-Tools"

    Caller->>Loader: "findFuncByName"
    Loader-->>Caller: "compile function pointer"
    Caller->>Caller: "_invoke(request)"
    Caller->>Entry: "compile request"
    Entry->>Wrapper: "glslang compile entry point"
    Wrapper->>Tools: "SPIR-V validation or processing"
    Tools-->>Wrapper: "result and diagnostics"
    Wrapper-->>Caller: "output callback or status"
```

Sources: [source/compiler-core/slang-glslang-compiler.cpp:90-112](), [source/compiler-core/slang-glslang-compiler.cpp:141-180](), [source/slang-glslang/slang-glslang.cpp:4-10](), [source/slang-glslang/slang-glslang.cpp:170-189]()

Sources: [source/compiler-core/slang-glslang-compiler.cpp:34-180](), [source/slang-glslang/slang-glslang.h:27-154](), [source/slang-glslang/slang-glslang.cpp:22-70](), [source/slang-glslang/slang-glslang.cpp:170-229]()

### 2. DXC and FXC Integration

#### DXC

When DXIL support is enabled, `slang-dxc-compiler.cpp` includes the DXC API and defines `DxcBlob`, an `ISlangBlob` adapter that retains an `IDxcBlob` and forwards buffer access. Its factory returns `ComPtr<ISlangBlob>`, avoiding callers depending on the adapter’s concrete type. [source/compiler-core/slang-dxc-compiler.cpp:20-59](), [source/compiler-core/slang-dxc-compiler.cpp:64-123]()

`DxcIncludeHandler::LoadSource` receives a path from DXC, handles a leading `./` in the path, and serves as the include handler boundary between DXC and Slang’s include system. The source comments also identify remaining blob-interface pointer casts elsewhere in this file as unresolved concerns; they should not be treated as safe general interop patterns. [source/compiler-core/slang-dxc-compiler.cpp:169-202](), [source/compiler-core/slang-dxc-compiler.cpp:84-95]()

#### FXC

`FXCDownstreamCompiler::init` resolves `D3DCompile` and `D3DDisassemble` from an `ISlangSharedLibrary`, fails if either symbol is absent, retains the library, and sets the compiler description using `D3D_COMPILER_VERSION`. [source/compiler-core/slang-fxc-compiler.cpp:111-157]()

The shown FXC compile path rejects incompatible options and requires exactly one source artifact. It also checks that the source language is HLSL and the target is DXBC. `FxcIncludeHandler::Open` uses `IncludeSystem` to locate and load include files, with parent-source information used to determine the include search context. [source/compiler-core/slang-fxc-compiler.cpp:50-109](), [source/compiler-core/slang-fxc-compiler.cpp:194-216]()

#### DirectX Integration Diagram

```mermaid
graph LR
    DXCCompiler["DXCDownstreamCompiler"]
    DXCBlob["DxcBlob"]
    DXCInclude["DxcIncludeHandler"]
    FXCCompiler["FXCDownstreamCompiler"]
    FXCInclude["FxcIncludeHandler"]
    IncludeSystem["IncludeSystem"]
    DXCLibrary["DXC API"]
    FXCLibrary["D3DCompile and D3DDisassemble"]
    SlangBlob["ISlangBlob"]

    DXCCompiler --> DXCLibrary
    DXCCompiler --> DXCBlob
    DXCBlob --> SlangBlob
    DXCCompiler --> DXCInclude
    DXCInclude --> IncludeSystem
    FXCCompiler --> FXCLibrary
    FXCCompiler --> FXCInclude
    FXCInclude --> IncludeSystem
```

Sources: [source/compiler-core/slang-dxc-compiler.cpp:64-123](), [source/compiler-core/slang-dxc-compiler.cpp:169-202](), [source/compiler-core/slang-fxc-compiler.cpp:50-109](), [source/compiler-core/slang-fxc-compiler.cpp:111-157]()

Sources: [source/compiler-core/slang-dxc-compiler.cpp:20-123](), [source/compiler-core/slang-dxc-compiler.cpp:169-202](), [source/compiler-core/slang-fxc-compiler.cpp:50-216]()

### 3. NVRTC Integration

`NVRTCDownstreamCompiler` represents NVRTC’s API using declared function-pointer types and stores pointers for program creation, compilation, PTX retrieval, log retrieval, and name-expression operations. Its `init` method accepts a shared library, and `getPath` derives the path from the resolved `nvrtcCreateProgram` symbol. The compiler reports `isFileBased() == false`. [source/compiler-core/slang-nvrtc-compiler.cpp:21-59](), [source/compiler-core/slang-nvrtc-compiler.cpp:104-125]()

NVRTC results are mapped to `SlangResult` by `_asResult`: success, out-of-memory, invalid-option, compilation, and internal-error results receive corresponding Slang status codes, with other results falling back to failure. The wrapper also declares an optional NVRTC 12.8 precompiled-header status function pointer that may be absent on older toolkits. [source/compiler-core/slang-nvrtc-compiler.cpp:65-102](), [source/compiler-core/slang-nvrtc-compiler.cpp:158-165]()

The class declares helpers for locating CUDA and OptiX include paths and for adding half, OptiX, float8, and bfloat16 support. These declarations establish the wrapper’s responsibilities; the supplied excerpt does not show their implementations or the full compile path. [source/compiler-core/slang-nvrtc-compiler.cpp:139-156]()

Sources: [source/compiler-core/slang-nvrtc-compiler.cpp:21-59](), [source/compiler-core/slang-nvrtc-compiler.cpp:65-165]()

### 4. GCC/Clang Family Utilities

`GCCDownstreamCompilerUtil::calcVersion` executes the selected executable with `-v`, then tries known output prefixes to classify and parse the compiler version. The patterns shown recognize `clang version`, `gcc version`, `Apple LLVM version`, and `Apple metal version`; the resulting descriptor records the corresponding pass-through compiler type. [source/compiler-core/slang-gcc-compiler-util.cpp:100-140]()

`parseVersion` searches output lines for a prefix, extracts a version string, splits it on dots, parses integer components, and requires at least major and minor values before populating the descriptor. The shown utility also defines diagnostic parsing support types and severity mapping for errors, warnings, informational messages, and notes. [source/compiler-core/slang-gcc-compiler-util.cpp:21-98](), [source/compiler-core/slang-gcc-compiler-util.cpp:143-213]()

The provided excerpt defines pattern-matcher infrastructure and begins the continuation-line parser, but does not include the complete GCC diagnostic parsing implementation. [source/compiler-core/slang-gcc-compiler-util.cpp:143-223]()

### 5. Visual Studio Compiler Utilities

The supplied file list identifies `source/compiler-core/slang-visual-studio-compiler-util.cpp`, but its contents were not provided. This page therefore does not infer its discovery, versioning, or diagnostic behavior. [source/compiler-core/slang-visual-studio-compiler-util.cpp]()

Sources: [source/compiler-core/slang-gcc-compiler-util.cpp:21-223](), [source/compiler-core/slang-visual-studio-compiler-util.cpp]()

## Artifact and Diagnostic Model

### Artifacts as Compiler Inputs and Outputs

`IArtifact` values carry an `ArtifactDesc` describing the kind, payload, and style of a representation. The artifact kind hierarchy includes text, source, assembly, binary-format, compile-binary, object-code, library, executable, shared-library, and host-callable categories. Payloads identify formats and data categories such as HLSL, GLSL, CUDA, DXIL, DXBC, SPIR-V, PTX, diagnostics, logs, and lock files. [source/compiler-core/slang-artifact.h:103-148](), [source/compiler-core/slang-artifact.h:150-227]()

`ArtifactDescUtil` builds target descriptions for command-line compilation. `CommandLineDownstreamCompiler::compile` creates a result artifact for the requested target and associates diagnostics with it before later compile steps, allowing error paths to return the artifact together with diagnostic state. [source/compiler-core/slang-downstream-compiler.cpp:80-103]()

The artifact model is extensible through representations: the command-line path creates a lock-file artifact and adds the file representation, while compiler output is identified by matching an artifact’s descriptor to the target descriptor. [source/compiler-core/slang-downstream-compiler.cpp:110-142](), [source/compiler-core/slang-downstream-compiler.cpp:154-188]()

### Artifact Data Flow Diagram

```mermaid
flowchart LR
    Options["CompileOptions"]
    Desc["ArtifactDesc"]
    Result["resultArtifact"]
    Diagnostics["ArtifactDiagnostics"]
    Lock["lockFile representation"]
    Products["calcCompileProducts"]
    Product["productArtifact"]

    Options --> Desc
    Desc --> Result
    Result --> Diagnostics
    Options --> Lock
    Lock --> Products
    Options --> Products
    Products --> Product
    Product --> Result
```

Sources: [source/compiler-core/slang-downstream-compiler.cpp:80-103](), [source/compiler-core/slang-downstream-compiler.cpp:110-142](), [source/compiler-core/slang-downstream-compiler.cpp:154-188]()

### Diagnostics

The shown GCC-family utility maps textual severity names to `ArtifactDiagnostic::Severity` values and uses a `GCCPatternMatcher` callback shape to parse individual lines into structured diagnostics. [source/compiler-core/slang-gcc-compiler-util.cpp:170-213]()

The FXC source parses diagnostic lines into path/location, severity, code, and text fields. Its include handler and compiler wrapper use Slang’s include system and artifact-related infrastructure. [source/compiler-core/slang-fxc-compiler.cpp:159-192]()

The glslang wrapper routes compiler diagnostics through an output callback when one is supplied, otherwise writing to a fallback stream. Its SPIR-V validation consumer separately prints errors, warnings, and informational messages. [source/slang-glslang/slang-glslang.cpp:72-101](), [source/slang-glslang/slang-glslang.cpp:145-168]()

Sources: [source/compiler-core/slang-gcc-compiler-util.cpp:170-213](), [source/compiler-core/slang-fxc-compiler.cpp:159-192](), [source/slang-glslang/slang-glslang.cpp:72-101](), [source/slang-glslang/slang-glslang.cpp:145-168]()

## Compiler Discovery and Loading

`DefaultSharedLibraryLoader::loadSharedLibrary` loads a path using `SharedLibrary::load` and wraps the handle in `DefaultSharedLibrary`. Its `loadPlatformSharedLibrary` variant uses `SharedLibrary::loadWithPlatformPath`. The static `load` helper combines a directory and library name when a directory is provided. [source/core/slang-shared-library.cpp:21-72]()

`DefaultSharedLibrary` resolves symbols through `findSymbolAddressByName` and unloads its handle when destroyed. `SharedLibraryUtils::getSharedLibraryFileName` obtains the containing library path from a symbol on Windows or Unix-like platforms; platforms without the relevant shared-library introspection return an empty path. [source/core/slang-shared-library.cpp:86-99](), [source/core/slang-shared-library.cpp:131-161]()

Compiler wrappers initialize by resolving API symbols from an `ISlangSharedLibrary`. For example, glslang resolves its versioned compile and SPIR-V helper entry points, FXC resolves `D3DCompile` and `D3DDisassemble`, and NVRTC’s `getPath` uses the `nvrtcCreateProgram` symbol. [source/compiler-core/slang-glslang-compiler.cpp:90-112](), [source/compiler-core/slang-fxc-compiler.cpp:141-156](), [source/compiler-core/slang-nvrtc-compiler.cpp:109-123]()

For GCC-family tools, version identification is based on executing the selected compiler with `-v` and parsing recognized output prefixes. The supplied code does not show the higher-level registry or search policy that chooses the executable or shared-library candidate. [source/compiler-core/slang-gcc-compiler-util.cpp:100-140]()

### Compiler Discovery and Code Entity Map

```mermaid
flowchart LR
    Load["DefaultSharedLibraryLoader::load"]
    Library["DefaultSharedLibrary"]
    Resolve["findSymbolAddressByName"]
    GlslInit["GlslangDownstreamCompiler::init"]
    FxcInit["FXCDownstreamCompiler::init"]
    NvrtcPath["NVRTCDownstreamCompiler::getPath"]
    GccVersion["GCCDownstreamCompilerUtil::calcVersion"]
    Execute["ProcessUtil::execute"]
    Parse["GCCDownstreamCompilerUtil::parseVersion"]

    Load --> Library
    Library --> Resolve
    Resolve --> GlslInit
    Resolve --> FxcInit
    Resolve --> NvrtcPath
    GccVersion --> Execute
    Execute --> Parse
```

Sources: [source/core/slang-shared-library.cpp:21-72](), [source/core/slang-shared-library.cpp:86-99](), [source/compiler-core/slang-glslang-compiler.cpp:90-112](), [source/compiler-core/slang-fxc-compiler.cpp:141-156](), [source/compiler-core/slang-nvrtc-compiler.cpp:109-123](), [source/compiler-core/slang-gcc-compiler-util.cpp:100-140]()

Sources: [source/core/slang-shared-library.cpp:21-72](), [source/core/slang-shared-library.cpp:86-99](), [source/core/slang-shared-library.cpp:131-161](), [source/compiler-core/slang-glslang-compiler.cpp:90-112](), [source/compiler-core/slang-fxc-compiler.cpp:141-156](), [source/compiler-core/slang-nvrtc-compiler.cpp:109-123](), [source/compiler-core/slang-gcc-compiler-util.cpp:100-140]()

## Compilation Data Flow

At the command-line base layer, compilation validates the options version, creates the target result artifact and diagnostics, prepares a command line, and ensures a module path is available. It then calculates arguments and compile products. The shown implementation excerpt ends after locating the main product artifact and beginning process execution setup, so it does not establish the complete output-capture or return sequence. [source/compiler-core/slang-downstream-compiler.cpp:80-151](), [source/compiler-core/slang-downstream-compiler.cpp:154-196]()

In-process wrappers instead load function pointers and invoke compiler APIs through their wrapper-specific paths. The glslang path uses a versioned request and callback-based input/output fields; DXC uses DXC interfaces and blob adaptation; FXC resolves the Direct3D compiler functions; NVRTC declares and initializes function pointers for its runtime API. [source/compiler-core/slang-glslang-compiler.cpp:90-180](), [source/slang-glslang/slang-glslang.h:27-154](), [source/compiler-core/slang-dxc-compiler.cpp:64-123](), [source/compiler-core/slang-fxc-compiler.cpp:141-157](), [source/compiler-core/slang-nvrtc-compiler.cpp:104-125]()

### Invocation Paths

```mermaid
flowchart TB
    Request["CompileOptions"]
    Base["CommandLineDownstreamCompiler::compile"]
    Args["calcArgs"]
    Products["calcCompileProducts"]
    Process["ProcessUtil execution setup"]
    Artifact["resultArtifact with diagnostics"]
    API["Shared-library compiler wrapper"]
    Symbols["Resolved compiler function pointers"]
    Output["IArtifact result"]

    Request --> Base
    Base --> Args
    Args --> Products
    Products --> Process
    Process --> Artifact
    Request --> API
    API --> Symbols
    Symbols --> Output
```

Sources: [source/compiler-core/slang-downstream-compiler.cpp:80-151](), [source/compiler-core/slang-downstream-compiler.cpp:154-196](), [source/compiler-core/slang-glslang-compiler.cpp:90-180](), [source/compiler-core/slang-fxc-compiler.cpp:141-157](), [source/compiler-core/slang-nvrtc-compiler.cpp:104-125]()

Sources: [source/compiler-core/slang-downstream-compiler.cpp:80-196](), [source/compiler-core/slang-glslang-compiler.cpp:90-180](), [source/slang-glslang/slang-glslang.h:27-154](), [source/compiler-core/slang-dxc-compiler.cpp:64-123](), [source/compiler-core/slang-fxc-compiler.cpp:141-157](), [source/compiler-core/slang-nvrtc-compiler.cpp:104-125]()

## Summary

The downstream compiler layer normalizes compiler integration around `IDownstreamCompiler` and `DownstreamCompilerBase`, while retaining distinct invocation strategies for shared-library APIs and command-line tools. Versioned options and descriptors support compatibility across boundaries; artifacts and associated diagnostics provide a common representation for results. [source/compiler-core/slang-downstream-compiler.h:21-54](), [source/compiler-core/slang-downstream-compiler.h:56-160](), [source/compiler-core/slang-downstream-compiler.cpp:23-103]()

The supplied implementations show glslang’s versioned wrapper API, DXC blob and include handling, FXC symbol loading and HLSL-to-DXBC validation, NVRTC function-pointer integration, GCC-family version parsing, and platform shared-library loading. [source/compiler-core/slang-glslang-compiler.cpp:90-180](), [source/slang-glslang/slang-glslang.h:27-154](), [source/compiler-core/slang-dxc-compiler.cpp:64-123](), [source/compiler-core/slang-fxc-compiler.cpp:141-216](), [source/compiler-core/slang-nvrtc-compiler.cpp:65-165](), [source/compiler-core/slang-gcc-compiler-util.cpp:21-140](), [source/core/slang-shared-library.cpp:21-72]()

Sources: [source/compiler-core/slang-downstream-compiler.h:21-160](), [source/compiler-core/slang-downstream-compiler.cpp:23-103](), [source/compiler-core/slang-glslang-compiler.cpp:90-180](), [source/slang-glslang/slang-glslang.h:27-154](), [source/compiler-core/slang-dxc-compiler.cpp:64-123](), [source/compiler-core/slang-fxc-compiler.cpp:141-216](), [source/compiler-core/slang-nvrtc-compiler.cpp:65-165](), [source/compiler-core/slang-gcc-compiler-util.cpp:21-140](), [source/core/slang-shared-library.cpp:21-72]()

---

# Page: WebAssembly Target

# WebAssembly Target

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/slang-wasm/CMakeLists.txt](source/slang-wasm/CMakeLists.txt)
- [source/slang-wasm/slang-wasm-bindings.cpp](source/slang-wasm/slang-wasm-bindings.cpp)
- [source/slang-wasm/slang-wasm.cpp](source/slang-wasm/slang-wasm.cpp)
- [source/slang-wasm/slang-wasm.h](source/slang-wasm/slang-wasm.h)
- [tests/wasm/smoke/rand_float.slang](tests/wasm/smoke/rand_float.slang)
- [tests/wasm/smoke/smoke-test.js](tests/wasm/smoke/smoke-test.js)

</details>



## Purpose and scope

Section 5.8 describes the Emscripten build target and the `slang-wasm` JavaScript/TypeScript interface. The available implementation covers session creation, descriptor conversion, compilation and reflection bindings, and a Node.js smoke test that generates SPIR-V. The supplied files do not show a WGPU or HTML5 rendering example, so this page does not describe a browser rendering pipeline. [source/slang-wasm/CMakeLists.txt:1-34](), [source/slang-wasm/slang-wasm.cpp:1-161](), [source/slang-wasm/slang-wasm-bindings.cpp:8-70](), [tests/wasm/smoke/smoke-test.js:1-156]()

Sources: [source/slang-wasm/CMakeLists.txt:1-34](), [source/slang-wasm/slang-wasm.cpp:1-161](), [source/slang-wasm/slang-wasm-bindings.cpp:8-70](), [tests/wasm/smoke/smoke-test.js:1-156]()

## Overview and Build System

### Emscripten target

`source/slang-wasm/CMakeLists.txt` adds the `slang-wasm` executable target only when `EMSCRIPTEN` is enabled. It is marked `EXCLUDE_FROM_ALL`, links Slang and its listed support targets, and enables Emscripten binding generation with `--bind`. The link options also request TypeScript declaration output (`interface.d.ts`), ES6 exports, module modularization, and the `FS` runtime method. [source/slang-wasm/CMakeLists.txt:1-34]()

The target is an executable rather than a static library: the CMake file explains that Emscripten can produce a static archive without the bindings when a static-library target is used. [source/slang-wasm/CMakeLists.txt:1-5]()

| Build setting | Role |
|---|---|
| `EMSCRIPTEN` guard | Restricts this target definition to Emscripten builds. [source/slang-wasm/CMakeLists.txt:6-6]() |
| `EXECUTABLE` | Builds the binding target in a form suitable for Emscripten binding linkage. [source/slang-wasm/CMakeLists.txt:7-10]() |
| `LINK_WITH_PRIVATE` | Links `slang-wasm` with `slang`, core/compiler support, generated lookup/capability targets, and compression libraries. [source/slang-wasm/CMakeLists.txt:12-22]() |
| `--bind` | Enables Emscripten’s binding support used by `EMSCRIPTEN_BINDINGS`. [source/slang-wasm/CMakeLists.txt:24-29](), [source/slang-wasm/slang-wasm-bindings.cpp:3-8]() |
| `--emit-tsd interface.d.ts` | Requests generated TypeScript declarations. [source/slang-wasm/CMakeLists.txt:24-30]() |
| `-sEXPORT_ES6=1`, `-sMODULARIZE=1` | Configures ES6 exports and modularized output. [source/slang-wasm/CMakeLists.txt:30-31]() |
| `-sEXPORTED_RUNTIME_METHODS=['FS']` | Exposes the Emscripten `FS` runtime method. [source/slang-wasm/CMakeLists.txt:32-32]() |

### Build and module flow

**Diagram: `slang-wasm` build configuration to Emscripten output**

```mermaid
flowchart LR
    CMakeLists["source/slang-wasm/CMakeLists.txt"] --> Guard["EMSCRIPTEN"]
    Guard --> Target["slang_add_target EXECUTABLE"]
    Target --> Link["Slang and support targets"]
    Target --> Options["--bind and TypeScript declaration options"]
    Link --> Output["Emscripten module"]
    Options --> Output
```

Sources: [source/slang-wasm/CMakeLists.txt:1-34]()

Sources: [source/slang-wasm/CMakeLists.txt:1-34]()

## Implementation: `slang-wasm` Module

### Wrapper design and lifetime

The binding layer is in `source/slang-wasm/`. Its header describes the ownership policy: JavaScript explicitly deletes `GlobalSession` and `Session`; other returned objects, including component types, entry points, modules, and reflection objects, are managed by the owning session. This makes session lifetime the main boundary for releasing groups of native objects. [source/slang-wasm/slang-wasm.h:13-30]()

The C++ implementation is in namespace `slang::wgsl`. It provides utility functions and wrapper classes; the binding registration in `slang-wasm-bindings.cpp` maps selected wrapper classes and methods to JavaScript names. The header declares wrapper APIs for reflection types including `DeclReflection`, `GenericReflection`, `TypeReflection`, `VariableReflection`, and layout reflection classes. [source/slang-wasm/slang-wasm.cpp:13-18](), [source/slang-wasm/slang-wasm.h:37-45](), [source/slang-wasm/slang-wasm.h:83-186]()

### Key API entities

| JavaScript-facing entity | Responsibility and evidence |
|---|---|
| `createGlobalSession` | Creates the Slang global session and returns a `GlobalSession` wrapper on success; on failure it records a `USER` error and returns null. [source/slang-wasm/slang-wasm.cpp:61-75]() |
| `GlobalSession` | The binding exposes `createSession`, `findProfile`, and `getBuiltinModuleSource`. [source/slang-wasm/slang-wasm-bindings.cpp:46-51]() |
| `Session` | The binding exposes `loadModuleFromSource` and `createCompositeComponentType`. [source/slang-wasm/slang-wasm-bindings.cpp:53-61]() |
| `ComponentType` | The binding exposes linking, target-code retrieval, layout retrieval, and string loading methods. [source/slang-wasm/slang-wasm-bindings.cpp:63-70]() |
| `getCompileTargets` | Returns JavaScript objects with `name` and integer `value` fields for the compile targets listed in the implementation. [source/slang-wasm/slang-wasm.cpp:34-59]() |
| `getVersionString` | Returns the build tag string from `spGetBuildTagString()`. [source/slang-wasm/slang-wasm.cpp:29-32]() |
| `getLastError` | Returns the current stored error and clears the stored value. [source/slang-wasm/slang-wasm.cpp:20-27]() |

The target list defined by `getCompileTargets` contains `GLSL`, `HLSL`, `WGSL`, `SPIRV`, `METAL`, and `CUDA`; each entry includes the corresponding `SlangCompileTarget` integer. [source/slang-wasm/slang-wasm.cpp:34-59]()

### Natural-language to code-entity map

**Diagram: JavaScript API names mapped to wrapper and Slang entities**

```mermaid
flowchart LR
    JS["JavaScript caller"] --> Create["createGlobalSession"]
    Create --> Wrapper["slang::wgsl::GlobalSession"]
    Wrapper --> Native["slang::createGlobalSession"]
    Wrapper --> NewSession["GlobalSession.createSession"]
    NewSession --> Session["slang::wgsl::Session"]
    Session --> Load["Session.loadModuleFromSource"]
    Session --> Composite["Session.createCompositeComponentType"]
    Composite --> Component["slang::wgsl::ComponentType"]
    Component --> Link["ComponentType.link"]
    Component --> Code["ComponentType.getTargetCodeBlob"]
```

Sources: [source/slang-wasm/slang-wasm.cpp:61-75](), [source/slang-wasm/slang-wasm-bindings.cpp:46-70]()

Sources: [source/slang-wasm/slang-wasm.cpp:61-75](), [source/slang-wasm/slang-wasm-bindings.cpp:46-70]()

### Descriptor and error handling

`GlobalSession.createSession` accepts either a `SessionDesc` object or a compile-target number, according to the binding’s registered TypeScript type. The binding also registers descriptor types for compiler options, preprocessor macros, targets, and sessions. [source/slang-wasm/slang-wasm-bindings.cpp:18-44]()

The implementation includes helpers for validating JavaScript object shape and integer values. `hasOwnValue` treats inherited properties, `undefined`, and `null` as absent; `isArray` and `isObject` distinguish arrays from plain object-like values; `readInt32` accepts only integer JavaScript numbers in the signed 32-bit range. [source/slang-wasm/slang-wasm.cpp:77-97](), [source/slang-wasm/slang-wasm.cpp:121-132]()

`SessionDescReader` owns converted strings and descriptor arrays while constructing the native descriptor, because the native descriptor fields point into reader-managed storage. The implementation comments specify that malformed fields lead to a null session result and a `USER` error with `SLANG_E_INVALID_ARG` and a field path; range checks are applied to values that control descriptor parsing or are used as table indices. [source/slang-wasm/slang-wasm.cpp:99-104](), [source/slang-wasm/slang-wasm.cpp:136-160]()

An HLSL target with an unknown profile receives the legacy default profile `sm_6_6`; the implementation applies this default to preserve behavior for both numeric target creation and descriptor-based session creation. [source/slang-wasm/slang-wasm.cpp:106-114]()

### Natural-language to code-entity map

**Diagram: session descriptor fields and validation entities**

```mermaid
flowchart TD
    Caller["JavaScript SessionDesc or target number"] --> CreateSession["GlobalSession.createSession"]
    CreateSession --> Reader["SessionDescReader"]
    Reader --> Shape["hasOwnValue / isObject / isArray"]
    Reader --> Integer["readInt32"]
    Reader --> Target["isCompileTarget"]
    Reader --> HLSL["applyLegacyHlslDefaultProfile"]
    Reader --> NativeDesc["slang::SessionDesc"]
    NativeDesc --> NativeCall["IGlobalSession.createSession"]
    Reader --> Error["setCreateSessionError / g_error"]
    Error --> LastError["getLastError"]
```

Sources: [source/slang-wasm/slang-wasm.cpp:20-27](), [source/slang-wasm/slang-wasm.cpp:77-132](), [source/slang-wasm/slang-wasm.cpp:136-160]()

Sources: [source/slang-wasm/slang-wasm.cpp:20-27](), [source/slang-wasm/slang-wasm.cpp:77-132](), [source/slang-wasm/slang-wasm.cpp:136-160]()

## JavaScript and TypeScript Bindings

`EMSCRIPTEN_BINDINGS(slang)` registers module-level functions and constants, descriptor types, classes, methods, and enums. The exposed module-level API includes `SLANG_OK`, `getLastError`, `getVersionString`, `getCompileTargets`, and `createGlobalSession`. [source/slang-wasm/slang-wasm-bindings.cpp:8-17](), [source/slang-wasm/slang-wasm-bindings.cpp:46-51]()

The descriptor TypeScript declarations mirror selected C++ descriptor structures. `TargetDesc` includes a required numeric `format` and optional profile, flags, floating-point mode, line-directive mode, scalar-buffer-layout flag, and per-target compiler options. `SessionDesc` includes optional targets, matrix layout mode, search paths, macros, and compiler options. [source/slang-wasm/slang-wasm-bindings.cpp:18-44]()

The binding uses `allow_raw_pointers()` on APIs that return or accept wrapper pointers, including session creation, module loading, component composition, linking, and reflection access. [source/slang-wasm/slang-wasm-bindings.cpp:46-70](), [source/slang-wasm/slang-wasm-bindings.cpp:92-114]()

### Compilation and code retrieval

The bound `Session` methods load a module from source and create a composite component type. `ComponentType` then exposes `link`, `getEntryPointCode`, `getEntryPointCodeBlob`, `getTargetCodeBlob`, `getTargetCode`, and `getLayout`. [source/slang-wasm/slang-wasm-bindings.cpp:53-70]()

The smoke test demonstrates the sequence for a SPIR-V target: load a `.slang` source string, find an entry point by name, create a composite component from the module, link it, and request target code blob index `0`. It checks that the returned binary is present. [tests/wasm/smoke/smoke-test.js:59-105]()

**Diagram: smoke-test compilation flow**

```mermaid
sequenceDiagram
    participant JS as "smoke-test.js"
    participant Wasm as "slang-wasm.js module"
    participant GS as "GlobalSession"
    participant S as "Session"
    participant M as "module1"
    participant C as "linkedProgram"
    JS->>Wasm: "default()"
    JS->>Wasm: "getCompileTargets()"
    JS->>GS: "createGlobalSession()"
    JS->>GS: "createSession(spirvTargetValue)"
    JS->>S: "loadModuleFromSource(source, fileName, '')"
    JS->>M: "findEntryPointByName(entryPointName)"
    JS->>S: "createCompositeComponentType([module1])"
    JS->>C: "link()"
    JS->>C: "getTargetCodeBlob(0)"
    C-->>JS: "SPIR-V binary"
```

Sources: [tests/wasm/smoke/smoke-test.js:1-105](), [source/slang-wasm/slang-wasm-bindings.cpp:46-70]()

Sources: [tests/wasm/smoke/smoke-test.js:1-105](), [source/slang-wasm/slang-wasm-bindings.cpp:46-70]()

## Reflection and Target Support

### Reflection APIs

The wrapper header declares APIs for inspecting declarations, generics, types, variables, attributes, layouts, and entry points. For example, `DeclReflection` exposes child and parent traversal and conversions to variable, function, and generic reflection; `TypeReflection` exposes kind, scalar type, field count, and field access; `VariableReflection` exposes name, type, modifiers, attributes, and default-value queries. [source/slang-wasm/slang-wasm.h:83-97](), [source/slang-wasm/slang-wasm.h:99-133](), [source/slang-wasm/slang-wasm.h:136-165]()

The bindings register selected reflection methods, including `VariableReflection.getName`, `getType`, `getUserAttributeCount`, `getUserAttributeByIndex`, `hasDefaultValue`, and `getDefaultValueBlob`. They also register `VariableLayoutReflection.getName`, `getTypeLayout`, and `getBindingIndex`, plus `TypeLayoutReflection.getDescriptorSetDescriptorRangeType`. [source/slang-wasm/slang-wasm-bindings.cpp:72-75](), [source/slang-wasm/slang-wasm-bindings.cpp:92-114]()

### Reflection data flow

The smoke test retrieves a program layout from the linked component, finds the type `WasmDefaultValueSmoke`, looks up its `Answer` variable, checks for a default value, and reads the value as a `Uint8Array`. It verifies that the blob contains four bytes representing `0x12345678` in little-endian order. [tests/wasm/smoke/smoke-test.js:108-137]()

**Diagram: layout reflection lookup in the smoke test**

```mermaid
flowchart LR
    Program["linkedProgram"] --> Layout["getLayout(0)"]
    Layout --> Type["findTypeByName('WasmDefaultValueSmoke')"]
    Type --> Variable["findVarByNameInType(..., 'Answer')"]
    Variable --> Check["hasDefaultValue()"]
    Variable --> Blob["getDefaultValueBlob()"]
    Blob --> Bytes["Uint8Array"]
    Bytes --> Verify["DataView and 0x12345678 check"]
```

Sources: [tests/wasm/smoke/smoke-test.js:108-137](), [tests/wasm/smoke/rand_float.slang:9-12]()

Sources: [tests/wasm/smoke/smoke-test.js:108-137](), [tests/wasm/smoke/rand_float.slang:9-12]()

### Compile targets and browser graphics context

The implementation advertises WGSL as one of its compile targets alongside GLSL, HLSL, SPIR-V, Metal, and CUDA source. The included smoke test selects SPIR-V, rather than WGSL, and verifies binary generation; the supplied files do not show that binary being passed to WebGPU or a browser rendering API. [source/slang-wasm/slang-wasm.cpp:34-59](), [tests/wasm/smoke/smoke-test.js:41-50](), [tests/wasm/smoke/smoke-test.js:99-105]()

Sources: [source/slang-wasm/slang-wasm.cpp:34-59](), [tests/wasm/smoke/smoke-test.js:41-50](), [tests/wasm/smoke/smoke-test.js:99-105]()

## Integration and Examples

### Node.js smoke test

`tests/wasm/smoke/smoke-test.js` imports the generated `slang-wasm.js` module and initializes it asynchronously. It reads a Slang source file from the command line, reports available targets and the build version, creates a global session and SPIR-V session, loads the source, checks for an entry point, links a composite component, and verifies that target code is generated. [tests/wasm/smoke/smoke-test.js:1-105]()

The test also checks reflection of a default-value blob and retrieves built-in `core` and `glsl` module sources. It verifies expected source markers and prefix matching for names such as `core-extra` and `glsl-450`. [tests/wasm/smoke/smoke-test.js:108-156]()

The test source `rand_float.slang` defines a compute entry point named `computeMain`, a `WasmDefaultValueSmoke` type with static constant `Answer`, and shader resource declarations used by the shader. [tests/wasm/smoke/rand_float.slang:6-12](), [tests/wasm/smoke/rand_float.slang:25-30]()

### Test coverage at a glance

| Smoke-test check | What it exercises |
|---|---|
| Module initialization | Loads the generated module through `wasmModule.default()`. [tests/wasm/smoke/smoke-test.js:23-25]() |
| Target enumeration and version | Calls `getCompileTargets()` and `getVersionString()`. [tests/wasm/smoke/smoke-test.js:27-39]() |
| Session and shader compilation | Creates a SPIR-V session, loads source, finds an entry point, composes and links the program. [tests/wasm/smoke/smoke-test.js:41-97]() |
| Target code | Requests `getTargetCodeBlob(0)` and checks that it exists. [tests/wasm/smoke/smoke-test.js:99-106]() |
| Default-value reflection | Reads and validates the reflected `Answer` value blob. [tests/wasm/smoke/smoke-test.js:108-137]() |
| Built-in module source | Checks `core` and `glsl` source contents and prefix-matching behavior. [tests/wasm/smoke/smoke-test.js:139-156]() |

Sources: [tests/wasm/smoke/smoke-test.js:1-156](), [tests/wasm/smoke/rand_float.slang:6-30]()

### Scope note: WGPU and HTML5

The provided files establish a WebAssembly binding target and a smoke test that runs the generated module in Node.js. They also list WGSL as a compile target. They do not include WGPU device setup, HTML5 canvas integration, or browser-side shader execution code; those examples cannot be specified from this source set. [source/slang-wasm/CMakeLists.txt:1-34](), [source/slang-wasm/slang-wasm.cpp:34-59](), [tests/wasm/smoke/smoke-test.js:1-105]()

Sources: [source/slang-wasm/CMakeLists.txt:1-34](), [source/slang-wasm/slang-wasm.cpp:34-59](), [tests/wasm/smoke/smoke-test.js:1-105]()

---

# Page: Graphics Integration (GFX)

# Graphics Integration (GFX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/gfx/immediate-renderer-base.cpp](tools/gfx/immediate-renderer-base.cpp)
- [tools/gfx/open-gl/render-gl.cpp](tools/gfx/open-gl/render-gl.cpp)
- [tools/gfx/renderer-shared.cpp](tools/gfx/renderer-shared.cpp)
- [tools/gfx/renderer-shared.h](tools/gfx/renderer-shared.h)

</details>



## Purpose and scope

The `gfx` namespace provides graphics and rendering abstractions used by the codebase. Its shared declarations identify interfaces for devices, resources, shader objects, pipeline state, command buffers, encoders, and queues; implementations can build on common support or provide backend-specific behavior. This page introduces how those areas fit together and links to child pages for details. [tools/gfx/renderer-shared.h:10-48]()

For target-specific shader code generation, see [Target Platforms & Code Generation](#5). For details about the compiler pipeline, see [Compiler Architecture](#2). These links provide broader context; this page focuses on GFX’s rendering integration. [tools/gfx/renderer-shared.h:3-8]()

Sources: [tools/gfx/renderer-shared.h:3-10](), [tools/gfx/renderer-shared.h:13-48]()

---

## Overview

GFX’s shared declarations name interfaces such as `IDevice`, `IShaderObject`, `IPipelineState`, `ICommandBuffer`, and `ICommandQueue`. The same interface list includes resources, resource views, framebuffers, swapchains, shader caches, and command encoders, providing a code-level map of the concepts exposed by the abstraction. [tools/gfx/renderer-shared.h:13-48]()

The implementation illustrates two complementary approaches: shared base support in `renderer-shared.h` and `renderer-shared.cpp`, and an OpenGL `GLDevice` derived from `ImmediateRendererBase`. In the immediate-renderer implementation, a command buffer owns a `CommandWriter` and creates encoder implementations that write commands to it. For details on each subsystem, follow the child-page links below. [tools/gfx/renderer-shared.h:10-12]()[tools/gfx/renderer-shared.cpp:90-103]()[tools/gfx/open-gl/render-gl.cpp:98-105]()[tools/gfx/immediate-renderer-base.cpp:24-48]()

Sources: [tools/gfx/renderer-shared.h:10-48](), [tools/gfx/renderer-shared.cpp:90-103](), [tools/gfx/open-gl/render-gl.cpp:98-105](), [tools/gfx/immediate-renderer-base.cpp:24-48]()

### Concept-to-code map

This diagram maps rendering concepts to interface names declared in the shared GFX code. [tools/gfx/renderer-shared.h:18-48]()

```mermaid
graph LR
    Device["Graphics device"] --> IDevice["IDevice"]
    ShaderBinding["Shader parameters and binding"] --> IShaderObject["IShaderObject"]
    Pipeline["Pipeline state"] --> IPipelineState["IPipelineState"]
    RecordedWork["Recorded command work"] --> ICommandBuffer["ICommandBuffer"]
    Submission["Command submission"] --> ICommandQueue["ICommandQueue"]
```

Sources: [tools/gfx/renderer-shared.h:18-48]()

### Immediate-renderer command path

This diagram connects command recording concepts to the implementation entities in `immediate-renderer-base.cpp`: `CommandBufferImpl` owns a `CommandWriter`, and its `ResourceCommandEncoderImpl` forwards buffer operations to that writer. [tools/gfx/immediate-renderer-base.cpp:24-48]()[tools/gfx/immediate-renderer-base.cpp:50-59]()[tools/gfx/immediate-renderer-base.cpp:83-98]()

```mermaid
graph LR
    Client["Client records resource operation"] --> ResourceEncoder["ResourceCommandEncoderImpl"]
    ResourceEncoder --> CommandWriter["CommandWriter"]
    CommandBuffer["CommandBufferImpl"] --> ResourceEncoder
    CommandBuffer --> CommandWriter
    QueueConcept["Command queue interface"] --> ICommandQueue["ICommandQueue"]
```

Sources: [tools/gfx/immediate-renderer-base.cpp:24-48](), [tools/gfx/immediate-renderer-base.cpp:50-59](), [tools/gfx/immediate-renderer-base.cpp:83-98](), [tools/gfx/renderer-shared.h:40-45]()

---

## GFX Device Abstraction

`IDevice` is one of the interfaces named in the shared GFX declarations. The OpenGL implementation defines `GLDevice` as a subclass of `ImmediateRendererBase`; its declared overrides include initialization, swapchain and framebuffer operations, and creation of texture and buffer resources. [tools/gfx/renderer-shared.h:28-30]()[tools/gfx/open-gl/render-gl.cpp:98-148]()

See [GFX Device Abstraction](#6.1) for details on the device interface, `RendererBase`, and platform-specific implementations. [tools/gfx/renderer-shared.h:28-30]()[tools/gfx/open-gl/render-gl.cpp:98-148]()

Sources: [tools/gfx/renderer-shared.h:28-30](), [tools/gfx/open-gl/render-gl.cpp:98-148]()

---

## Shader Objects & Resource Management

The shared GFX interface identifiers include `IShaderObject` and `IShaderObjectLayout`, alongside resource interfaces such as `IResource`, `IBufferResource`, and `ITextureResource`. The shared implementation also defines `BreakableReference<T>` for holding a strong reference that can later be broken; its accompanying comments describe its use to avoid reference cycles between device implementations and created objects. [tools/gfx/renderer-shared.h:25-32]()[tools/gfx/renderer-shared.h:54-68]()[tools/gfx/renderer-shared.h:103-145]()

See [Shader Objects & Resource Management](#6.2) for shader-object layouts, resource views, descriptor management, and binding details. [tools/gfx/renderer-shared.h:25-32]()

Sources: [tools/gfx/renderer-shared.h:25-32](), [tools/gfx/renderer-shared.h:54-68](), [tools/gfx/renderer-shared.h:103-145]()

---

## Pipeline State & Specialization

`IPipelineState` and `IShaderCache` appear among the shared GFX interface identifiers. These names locate pipeline and shader-cache concepts within the abstraction; detailed pipeline creation, specialization, and caching behavior belongs on the child page. [tools/gfx/renderer-shared.h:18-20]()[tools/gfx/renderer-shared.h:29-32]()

See [Pipeline State & Specialization](#6.3) for details. [tools/gfx/renderer-shared.h:18-20]()[tools/gfx/renderer-shared.h:29-32]()

Sources: [tools/gfx/renderer-shared.h:18-20](), [tools/gfx/renderer-shared.h:29-32]()

---

## Command Buffers & Execution

The shared interface identifiers include `ICommandBuffer`, `ICommandQueue`, and resource, render, compute, and ray-tracing command encoders. In the immediate-renderer implementation, `CommandBufferImpl` stores a `CommandWriter`; its resource encoder forwards operations such as `copyBuffer`, `uploadBufferData`, and `writeTimestamp` to that writer. [tools/gfx/renderer-shared.h:33-45]()[tools/gfx/immediate-renderer-base.cpp:24-48]()[tools/gfx/immediate-renderer-base.cpp:50-59]()[tools/gfx/immediate-renderer-base.cpp:83-104]()

See [Command Buffers & Execution](#6.4) for encoder types, queue execution, immediate versus deferred behavior, and command replay. [tools/gfx/renderer-shared.h:33-45]()[tools/gfx/immediate-renderer-base.cpp:24-48]()

Sources: [tools/gfx/renderer-shared.h:33-45](), [tools/gfx/immediate-renderer-base.cpp:24-59](), [tools/gfx/immediate-renderer-base.cpp:83-104]()

---

## Summary

The shared GFX declarations provide a map of the abstraction’s principal interfaces, while the OpenGL and immediate-renderer files illustrate concrete implementation entities and a command-recording path. The child pages expand on these related areas. [tools/gfx/renderer-shared.h:13-48]()[tools/gfx/open-gl/render-gl.cpp:98-148]()[tools/gfx/immediate-renderer-base.cpp:24-59]()

- [GFX Device Abstraction](#6.1) — `IDevice`, renderer base classes, and device implementations.
- [Shader Objects & Resource Management](#6.2) — Shader objects and resource management.
- [Pipeline State & Specialization](#6.3) — Pipeline state and shader specialization.
- [Command Buffers & Execution](#6.4) — Command buffers, encoders, queues, and execution.

Sources: [tools/gfx/renderer-shared.h:13-48](), [tools/gfx/open-gl/render-gl.cpp:98-148](), [tools/gfx/immediate-renderer-base.cpp:24-59]()

---

# Page: GFX Device Abstraction

# GFX Device Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/gfx-unit-test/link-time-type-layout-nested.cpp](tools/gfx-unit-test/link-time-type-layout-nested.cpp)
- [tools/gfx-unit-test/link-time-type-layout.cpp](tools/gfx-unit-test/link-time-type-layout.cpp)
- [tools/gfx/cuda/cuda-base.h](tools/gfx/cuda/cuda-base.h)
- [tools/gfx/cuda/cuda-buffer.cpp](tools/gfx/cuda/cuda-buffer.cpp)
- [tools/gfx/cuda/cuda-command-queue.cpp](tools/gfx/cuda/cuda-command-queue.cpp)
- [tools/gfx/cuda/cuda-device.cpp](tools/gfx/cuda/cuda-device.cpp)
- [tools/gfx/cuda/cuda-helper-functions.cpp](tools/gfx/cuda/cuda-helper-functions.cpp)
- [tools/gfx/cuda/cuda-helper-functions.h](tools/gfx/cuda/cuda-helper-functions.h)
- [tools/gfx/cuda/cuda-shader-object.cpp](tools/gfx/cuda/cuda-shader-object.cpp)
- [tools/gfx/d3d/d3d-util.cpp](tools/gfx/d3d/d3d-util.cpp)
- [tools/gfx/d3d/d3d-util.h](tools/gfx/d3d/d3d-util.h)
- [tools/gfx/d3d11/d3d11-device.cpp](tools/gfx/d3d11/d3d11-device.cpp)
- [tools/gfx/d3d11/d3d11-helper-functions.cpp](tools/gfx/d3d11/d3d11-helper-functions.cpp)
- [tools/gfx/d3d11/d3d11-helper-functions.h](tools/gfx/d3d11/d3d11-helper-functions.h)
- [tools/gfx/d3d12/d3d12-device.cpp](tools/gfx/d3d12/d3d12-device.cpp)
- [tools/gfx/d3d12/d3d12-device.h](tools/gfx/d3d12/d3d12-device.h)
- [tools/gfx/d3d12/d3d12-helper-functions.cpp](tools/gfx/d3d12/d3d12-helper-functions.cpp)
- [tools/gfx/d3d12/d3d12-helper-functions.h](tools/gfx/d3d12/d3d12-helper-functions.h)
- [tools/gfx/immediate-renderer-base.cpp](tools/gfx/immediate-renderer-base.cpp)
- [tools/gfx/open-gl/render-gl.cpp](tools/gfx/open-gl/render-gl.cpp)
- [tools/gfx/render.cpp](tools/gfx/render.cpp)
- [tools/gfx/renderer-shared.cpp](tools/gfx/renderer-shared.cpp)
- [tools/gfx/renderer-shared.h](tools/gfx/renderer-shared.h)
- [tools/gfx/vulkan/vk-api.h](tools/gfx/vulkan/vk-api.h)
- [tools/gfx/vulkan/vk-device.cpp](tools/gfx/vulkan/vk-device.cpp)
- [tools/gfx/vulkan/vk-helper-functions.cpp](tools/gfx/vulkan/vk-helper-functions.cpp)
- [tools/gfx/vulkan/vk-helper-functions.h](tools/gfx/vulkan/vk-helper-functions.h)
- [tools/gfx/vulkan/vk-shader-object.cpp](tools/gfx/vulkan/vk-shader-object.cpp)
- [tools/gfx/vulkan/vk-util.cpp](tools/gfx/vulkan/vk-util.cpp)
- [tools/gfx/vulkan/vk-util.h](tools/gfx/vulkan/vk-util.h)

</details>



## Purpose and scope

This page describes the GFX device abstraction: the common device-facing API, shared and backend-specific implementation points, and the immediate-renderer pattern. The available sources show backend factory declarations, the OpenGL `GLDevice` class, Vulkan and Direct3D device implementation details, and shared lifetime-management utilities. They do not include the definition of `IDevice` or the full `RendererBase` and `ImmediateRendererBase` declarations, so details that require those definitions are kept limited to what the supplied implementation files establish. [tools/gfx/render.cpp:14-25](), [tools/gfx/open-gl/render-gl.cpp:101-150](), [tools/gfx/renderer-shared.h:54-146]()

Sources: [tools/gfx/render.cpp:14-25](), [tools/gfx/open-gl/render-gl.cpp:101-150](), [tools/gfx/renderer-shared.h:54-146]()

## System architecture

The GFX implementation separates a common device abstraction from backend-specific device creation and implementation. `render.cpp` declares factory functions for D3D11, D3D12, Vulkan, Metal, CUDA, and CPU devices, alongside corresponding adapter enumeration functions for all of those backends except CPU. The OpenGL implementation shown here defines `GLDevice` as an `ImmediateRendererBase` subclass. Shared GFX code defines interface identifiers and `BreakableReference<T>`, a utility for managing device/object reference cycles. [tools/gfx/render.cpp:14-25](), [tools/gfx/open-gl/render-gl.cpp:101-150](), [tools/gfx/renderer-shared.h:13-50](), [tools/gfx/renderer-shared.h:54-146]()

**Diagram: Device abstraction names mapped to implementation entities**

```mermaid
graph TB
    PublicDevice["IDevice"]
    Factory["createD3D11Device / createD3D12Device / createVKDevice"]
    MoreFactories["createMetalDevice / createCUDADevice / createCPUDevice"]
    GL["GLDevice"]
    Immediate["ImmediateRendererBase"]
    Shared["renderer-shared.h"]
    Ref["BreakableReference<T>"]
    Vulkan["vk::DeviceImpl"]
    D3D12["d3d12::DeviceImpl"]
    D3D11["d3d11::DeviceImpl"]

    PublicDevice --> Factory
    PublicDevice --> MoreFactories
    Factory --> D3D11
    Factory --> D3D12
    Factory --> Vulkan
    GL --> Immediate
    Shared --> Ref
```

Sources: [tools/gfx/render.cpp:14-25](), [tools/gfx/open-gl/render-gl.cpp:101-150](), [tools/gfx/renderer-shared.h:54-146](), [tools/gfx/vulkan/vk-device.cpp:28-35](), [tools/gfx/d3d12/d3d12-device.cpp:30-35](), [tools/gfx/d3d11/d3d11-device.cpp:24-32]()

### Common interface identifiers and lifetime management

`GfxGUID` declares identifiers for `IDevice` and related GFX interfaces, including resources, pipeline state, command encoders, command buffers, and queues. `renderer-shared.cpp` defines several of these identifiers by associating them with the corresponding Slang UUIDs or interface type GUIDs. [tools/gfx/renderer-shared.h:13-50](), [tools/gfx/renderer-shared.cpp:15-53]()

`BreakableReference<T>` stores both a strong `RefPtr<T>` and a raw pointer used as the weak-reference target. Assigning a pointer establishes the strong reference; `breakStrongReference()` drops it, while `establishStrongReference()` restores it from the stored pointer. The utility’s comments describe its intended use where a device and an object it created can hold references to each other, creating a cycle. [tools/gfx/renderer-shared.h:54-68](), [tools/gfx/renderer-shared.h:103-146]()

**Diagram: `BreakableReference<T>` ownership transition**

```mermaid
stateDiagram-v2
    [*] --> Strong
    Strong: m_strongPtr holds device
    Strong: m_weakPtr points to device
    Strong --> Weak: breakStrongReference()
    Weak: m_strongPtr is null
    Weak: m_weakPtr remains available
    Weak --> Strong: establishStrongReference()
```

Sources: [tools/gfx/renderer-shared.h:54-68](), [tools/gfx/renderer-shared.h:103-146]()

## `IDevice` and device-facing operations

`render.cpp` declares device factories with the signature shape `create...Device(const IDevice::Desc*, IDevice**)`, making `IDevice::Desc` the input to device creation and `IDevice**` the output interface pointer. The supplied files do not include the `IDevice` declaration itself, so they do not establish the complete method set or the exact contracts of its resource, pipeline, or queue methods. [tools/gfx/render.cpp:14-19]()

Backend implementations expose device-specific operations through their device classes. For example, the OpenGL `GLDevice` declaration overrides methods for initialization, swapchain and framebuffer creation, resource and view creation, sampler and input-layout creation, and shader-object creation. [tools/gfx/open-gl/render-gl.cpp:101-150]()

| Concern | Evidence in the supplied implementation |
|---|---|
| Device creation | Backend factory functions accept `IDevice::Desc` and return an `IDevice` interface pointer. [tools/gfx/render.cpp:14-19]() |
| OpenGL device services | `GLDevice` declares overrides for initialization, swapchains, framebuffers, textures, buffers, samplers, views, input layouts, and shader objects. [tools/gfx/open-gl/render-gl.cpp:101-150]() |
| Native-device interoperability | Vulkan `DeviceImpl::getNativeDeviceHandles` reports instance, physical-device, and device handles tagged as Vulkan. [tools/gfx/vulkan/vk-device.cpp:135-144]() |
| Shared interface identity | `GfxGUID` declares `IID_IDevice` and other GFX interface identifiers. [tools/gfx/renderer-shared.h:13-50]() |

Sources: [tools/gfx/render.cpp:14-19](), [tools/gfx/open-gl/render-gl.cpp:101-150](), [tools/gfx/vulkan/vk-device.cpp:135-144](), [tools/gfx/renderer-shared.h:13-50]()

## Shared renderer implementation

The supplied D3D11 implementation calls `RendererBase::initialize(desc)` after initializing its Slang context. This establishes that `RendererBase` participates in backend initialization, but the provided file contents do not include its class definition or enough of its implementation to document its full responsibilities. [tools/gfx/d3d11/d3d11-device.cpp:32-43]()

The shared implementation does provide `GfxGUID` definitions and common resource-base behavior. For example, `BufferResource` and `TextureResource` answer interface queries for their resource interfaces and expose their stored type and descriptor. Their base implementations return failure for native-resource-handle queries; the texture shared-handle method initializes the output handle as unknown and returns success. These are common fallback behaviors, not evidence of the behavior of every backend resource implementation. [tools/gfx/renderer-shared.cpp:97-157]()

Sources: [tools/gfx/d3d11/d3d11-device.cpp:32-43](), [tools/gfx/renderer-shared.cpp:97-157]()

## Platform-specific device implementations

The backend device implementations adapt common GFX operations to their native APIs. The supplied source excerpts provide implementation details for Vulkan, D3D12, D3D11, and OpenGL; for Metal, CUDA, and CPU they establish factory declarations but do not show the corresponding device implementation. [tools/gfx/render.cpp:14-25]()

### Backend-to-code map

**Diagram: Backend names mapped to device implementation entities**

```mermaid
graph LR
    D3D11Name["Direct3D 11"] --> D3D11Factory["createD3D11Device"]
    D3D11Factory --> D3D11Impl["d3d11::DeviceImpl"]
    D3D12Name["Direct3D 12"] --> D3D12Factory["createD3D12Device"]
    D3D12Factory --> D3D12Impl["d3d12::DeviceImpl"]
    VulkanName["Vulkan"] --> VKFactory["createVKDevice"]
    VKFactory --> VKImpl["vk::DeviceImpl"]
    OpenGLName["OpenGL"] --> GLImpl["GLDevice"]
    GLImpl --> Immediate["ImmediateRendererBase"]
    MetalName["Metal"] --> MetalFactory["createMetalDevice"]
    CUDAName["CUDA"] --> CUDAFactory["createCUDADevice"]
    CPUName["CPU"] --> CPUFactory["createCPUDevice"]
```

Sources: [tools/gfx/render.cpp:14-19](), [tools/gfx/open-gl/render-gl.cpp:101-150](), [tools/gfx/vulkan/vk-device.cpp:28-35](), [tools/gfx/d3d12/d3d12-device.cpp:30-35](), [tools/gfx/d3d11/d3d11-device.cpp:24-32]()

### Vulkan: `vk::DeviceImpl`

The Vulkan device implementation includes initialization and teardown for Vulkan instance/device state. `initVulkanInstanceAndDevice` clears its feature list and queue-allocation count, reads supported extended device descriptions for ray-tracing validation, and creates an instance when no instance handle was supplied. The shown instance setup sets application and engine names to `slang-gfx` and requests Vulkan 1.1. [tools/gfx/vulkan/vk-device.cpp:156-189]()

`DeviceImpl::getNativeDeviceHandles` returns handles for the Vulkan instance, physical device, and logical device, marking each handle’s API as `InteropHandleAPI::Vulkan`. On destruction, the implementation can write a pipeline dump when `SLANG_GFX_DUMP_PIPELINE` is set to `1`; it waits for GPU work if its queue is valid, clears caches and tracked objects, destroys the queue and descriptor-set allocator, and destroys Vulkan objects when they are owned by this device. [tools/gfx/vulkan/vk-device.cpp:36-40](), [tools/gfx/vulkan/vk-device.cpp:43-81](), [tools/gfx/vulkan/vk-device.cpp:135-144]()

Vulkan entry points are categorized in `vk-api.h` into global, instance, device, and extension procedure lists. The device procedures include resource, descriptor, pipeline, command-buffer, synchronization, and query operations; platform-specific surface functions are conditionally selected for Windows, Apple, or Xlib builds. [tools/gfx/vulkan/vk-api.h:10-38](), [tools/gfx/vulkan/vk-api.h:40-145](), [tools/gfx/vulkan/vk-api.h:147-183]()

Sources: [tools/gfx/vulkan/vk-device.cpp:36-40](), [tools/gfx/vulkan/vk-device.cpp:43-81](), [tools/gfx/vulkan/vk-device.cpp:135-144](), [tools/gfx/vulkan/vk-device.cpp:156-189](), [tools/gfx/vulkan/vk-api.h:10-38](), [tools/gfx/vulkan/vk-api.h:40-145](), [tools/gfx/vulkan/vk-api.h:147-183]()

### Direct3D 12: `d3d12::DeviceImpl`

The D3D12 device source defines an ordered list of supported shader models covering DXBC shader model 5.1 and DXIL shader models 6.0 through 6.10. [tools/gfx/d3d12/d3d12-device.cpp:46-99]()

Its buffer-creation helper selects heap properties and initial resource states according to `MemoryType`. Readback buffers use a readback heap and copy-destination state; upload buffers use an upload heap and generic-read state; device-local buffers use a default heap and generally begin in the common state. When initializing device-local memory from source data, the shown implementation creates an intermediate upload resource. [tools/gfx/d3d12/d3d12-device.cpp:122-174](), [tools/gfx/d3d12/d3d12-device.cpp:176-208]()

`D3DUtil` provides mappings from GFX primitive topologies, comparison functions, and formats to Direct3D representations. The helper declarations also include resource-state conversion, adapter discovery, and other device utilities. [tools/gfx/d3d/d3d-util.cpp:28-107](), [tools/gfx/d3d/d3d-util.cpp:144-199](), [tools/gfx/d3d/d3d-util.h:87-145]()

Sources: [tools/gfx/d3d12/d3d12-device.cpp:46-99](), [tools/gfx/d3d12/d3d12-device.cpp:122-174](), [tools/gfx/d3d12/d3d12-device.cpp:176-208](), [tools/gfx/d3d/d3d-util.cpp:28-107](), [tools/gfx/d3d/d3d-util.cpp:144-199](), [tools/gfx/d3d/d3d-util.h:87-145]()

### Direct3D 11: `d3d11::DeviceImpl`

The D3D11 device initializes a Slang context with target `SLANG_DXBC`, profile `sm_5_0`, and the `__D3D11__` preprocessor macro, then invokes `RendererBase::initialize`. It records device information identifying Direct3D 11 as the API and uses DirectX binding and projection styles. [tools/gfx/d3d11/d3d11-device.cpp:32-54]()

The implementation loads the D3D11 shared library dynamically and resolves device-creation entry points. It tries combinations of debug, hardware/reference-device, and full-feature-level flags, and selects feature levels from 11.1 down through 9.1. [tools/gfx/d3d11/d3d11-device.cpp:56-93](), [tools/gfx/d3d11/d3d11-device.cpp:103-173]()

Sources: [tools/gfx/d3d11/d3d11-device.cpp:32-54](), [tools/gfx/d3d11/d3d11-device.cpp:56-93](), [tools/gfx/d3d11/d3d11-device.cpp:103-173]()

### OpenGL: `GLDevice`

In the provided OpenGL source, `GLDevice` derives from `ImmediateRendererBase`. Its declared overrides cover initialization, clearing, swapchain and framebuffer management, resource and view creation, samplers, input layouts, and shader-object construction. [tools/gfx/open-gl/render-gl.cpp:101-150]()

The file groups loadable OpenGL extension entry points in `MAP_GL_EXTENSION_FUNCS`; the listed functions cover shader/program operations, buffer operations, compute dispatch, texture and sampler operations, framebuffer operations, vertex arrays, and indexed drawing. A separate `MAP_WGL_EXTENSION_FUNCS` list includes `wglCreateContextAttribsARB`. The implementation is conditionally enabled in this source for Windows builds. [tools/gfx/open-gl/render-gl.cpp:12-18](), [tools/gfx/open-gl/render-gl.cpp:41-95]()

Sources: [tools/gfx/open-gl/render-gl.cpp:12-18](), [tools/gfx/open-gl/render-gl.cpp:41-95](), [tools/gfx/open-gl/render-gl.cpp:101-150]()

### Metal, CUDA, and CPU

`render.cpp` declares `createMetalDevice`, `createCUDADevice`, and `createCPUDevice` with the same `IDevice::Desc` input and `IDevice**` output shape used by the other device factories. The supplied contents do not show their implementation bodies, so backend-specific initialization, resource behavior, or execution details cannot be established here. [tools/gfx/render.cpp:14-19]()

Sources: [tools/gfx/render.cpp:14-19]()

## `ImmediateRendererBase` pattern

The supplied implementation excerpt shows an internal `CommandBufferImpl` associated with `ImmediateRendererBase`. It stores a `CommandWriter`, a renderer reference, a root shader object, and a transient-heap pointer. Its `init` method stores the renderer and heap, while `reset` clears the writer. [tools/gfx/immediate-renderer-base.cpp:24-48]()

The nested `ResourceCommandEncoderImpl` writes buffer-copy, buffer-upload, and timestamp operations to the command buffer’s `CommandWriter`. In the shown excerpt, `endEncoding`, texture and buffer barriers are no-ops, while texture copying, texture upload, resource-view clearing, query resolution, and resource resolution report themselves as unimplemented. The excerpt does not show the full command-buffer submission path, so it does not establish exactly when recorded commands are replayed or how queue submission dispatches them. [tools/gfx/immediate-renderer-base.cpp:50-82](), [tools/gfx/immediate-renderer-base.cpp:83-120](), [tools/gfx/immediate-renderer-base.cpp:122-203]()

**Diagram: Resource encoder calls mapped to command-writer operations**

```mermaid
graph LR
    Encoder["ResourceCommandEncoderImpl"]
    Writer["CommandBufferImpl.m_writer"]
    Copy["CommandWriter.copyBuffer"]
    Upload["CommandWriter.uploadBufferData"]
    Timestamp["CommandWriter.writeTimestamp"]
    Unsupported["Unimplemented texture and resolve operations"]

    Encoder --> Writer
    Encoder --> Copy
    Encoder --> Upload
    Encoder --> Timestamp
    Encoder --> Unsupported
```

Sources: [tools/gfx/immediate-renderer-base.cpp:24-48](), [tools/gfx/immediate-renderer-base.cpp:50-59](), [tools/gfx/immediate-renderer-base.cpp:83-104](), [tools/gfx/immediate-renderer-base.cpp:122-203]()

## Resource and format translation

GFX provides utility mappings between common `Format` values and backend formats. `D3DUtil::getMapFormat` maps GFX formats to DXGI formats, while `VulkanUtil::getVkFormat` maps them to Vulkan formats. The Vulkan helper returns `VK_FORMAT_UNDEFINED` for an unrecognized format. [tools/gfx/d3d/d3d-util.cpp:144-199](), [tools/gfx/vulkan/vk-util.cpp:12-60](), [tools/gfx/vulkan/vk-util.cpp:203-205]()

`render.cpp` also defines common format metadata, including channel counts and scalar types for formats such as floating-point, integer, normalized, and depth formats. [tools/gfx/render.cpp:65-93](), [tools/gfx/render.cpp:99-160]()

| Layer | Entity | Role |
|---|---|---|
| Shared GFX | `FormatInfoMap` | Stores common channel-count and scalar-type metadata for GFX formats. [tools/gfx/render.cpp:65-93]() |
| Direct3D | `D3DUtil::getMapFormat` | Maps GFX `Format` values to `DXGI_FORMAT` values. [tools/gfx/d3d/d3d-util.cpp:144-199]() |
| Vulkan | `VulkanUtil::getVkFormat` | Maps GFX `Format` values to `VkFormat` values and uses `VK_FORMAT_UNDEFINED` for the default case. [tools/gfx/vulkan/vk-util.cpp:12-60](), [tools/gfx/vulkan/vk-util.cpp:203-205]() |

Sources: [tools/gfx/render.cpp:65-93](), [tools/gfx/render.cpp:99-160](), [tools/gfx/d3d/d3d-util.cpp:144-199](), [tools/gfx/vulkan/vk-util.cpp:12-60](), [tools/gfx/vulkan/vk-util.cpp:203-205]()

## Summary

The supplied GFX sources show a device-factory layer for D3D11, D3D12, Vulkan, Metal, CUDA, and CPU, with an OpenGL `GLDevice` implemented as an `ImmediateRendererBase` subclass. Shared utilities define GFX interface identifiers, common resource-base behavior, and breakable references for known device/object cycles. The platform excerpts illustrate Vulkan handle and lifetime management, D3D12 memory selection, D3D11 initialization and device selection, OpenGL entry-point loading, and common-to-native format mapping. [tools/gfx/render.cpp:14-25](), [tools/gfx/open-gl/render-gl.cpp:101-150](), [tools/gfx/renderer-shared.h:54-146](), [tools/gfx/vulkan/vk-device.cpp:43-81](), [tools/gfx/d3d12/d3d12-device.cpp:122-174](), [tools/gfx/d3d11/d3d11-device.cpp:32-54]()

Sources: [tools/gfx/render.cpp:14-25](), [tools/gfx/open-gl/render-gl.cpp:101-150](), [tools/gfx/renderer-shared.h:54-146](), [tools/gfx/vulkan/vk-device.cpp:43-81](), [tools/gfx/d3d12/d3d12-device.cpp:122-174](), [tools/gfx/d3d11/d3d11-device.cpp:32-54]()

---

# Page: Shader Objects & Resource Management

# Shader Objects & Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/gfx-unit-test/gfx-test-util.cpp](tools/gfx-unit-test/gfx-test-util.cpp)
- [tools/gfx-unit-test/gfx-test-util.h](tools/gfx-unit-test/gfx-test-util.h)
- [tools/gfx-unit-test/shader-cache-tests.cpp](tools/gfx-unit-test/shader-cache-tests.cpp)
- [tools/gfx/immediate-renderer-base.cpp](tools/gfx/immediate-renderer-base.cpp)
- [tools/gfx/open-gl/render-gl.cpp](tools/gfx/open-gl/render-gl.cpp)
- [tools/gfx/renderer-shared.cpp](tools/gfx/renderer-shared.cpp)
- [tools/gfx/renderer-shared.h](tools/gfx/renderer-shared.h)

</details>



## Purpose and scope

This page describes the GFX shader-object and resource-management concepts evidenced in the supplied code: interface identifiers, resource abstractions, device-side shader-object creation entry points, command-buffer ownership, and the status of the legacy `IShaderCache` test. The supplied excerpts do not include the definitions of `IShaderObject`, `ShaderObjectBase`, descriptor-binding operations, or specialization routines, so those implementation details cannot be specified here.

Sources: [tools/gfx/renderer-shared.h:13-50](), [tools/gfx/renderer-shared.cpp:15-53](), [tools/gfx/open-gl/render-gl.cpp:101-148](), [tools/gfx/immediate-renderer-base.cpp:24-48](), [tools/gfx-unit-test/shader-cache-tests.cpp:1-4]()

---

## Shader Object System Overview

GFX assigns interface identifiers to `IShaderObject`, `IShaderObjectLayout`, `IShaderCache`, and related interfaces through `GfxGUID`. The provided implementation excerpt maps `IID_IShaderObject` and `IID_IShaderCache` to their Slang UUID constants; the header also declares identifiers for resource, resource-view, device, and pipeline interfaces. These identifiers support querying GFX objects by interface, but the supplied excerpts do not show the `IShaderObject` or `ShaderObjectBase` definitions or their method contracts. [tools/gfx/renderer-shared.h:13-50](), [tools/gfx/renderer-shared.cpp:15-33]()

### Shader object creation entry points

The OpenGL `GLDevice` declaration includes methods to create a shader-object layout from a Slang session and `TypeLayoutReflection`, create a shader object from a layout, and create a mutable shader object from a layout. This establishes a device-facing creation path, but the supplied excerpt does not show the method bodies or the data structures used to represent object state. [tools/gfx/open-gl/render-gl.cpp:101-150]()

| Entry point | Inputs visible in the declaration | Output |
|---|---|---|
| `createShaderObjectLayout` | `slang::ISession*`, `slang::TypeLayoutReflection*` | `ShaderObjectLayoutBase**` |
| `createShaderObject` | `ShaderObjectLayoutBase*` | `IShaderObject**` |
| `createMutableShaderObject` | `ShaderObjectLayoutBase*` | Not fully visible in the supplied excerpt |

Sources: [tools/gfx/open-gl/render-gl.cpp:143-150]()

### Natural-language concepts mapped to code entities

This diagram connects the concepts named in this page to identifiers and entry points present in the supplied excerpts. It does not imply an inheritance relationship or behavior beyond what those excerpts establish.

**Diagram: GFX shader-object concepts and visible code entities**

```mermaid
flowchart LR
    ShaderObjects["Shader objects"]
    ObjectInterface["IShaderObject"]
    LayoutInterface["IShaderObjectLayout"]
    ObjectId["GfxGUID::IID_IShaderObject"]
    LayoutCreation["GLDevice::createShaderObjectLayout"]
    ObjectCreation["GLDevice::createShaderObject"]
    MutableCreation["GLDevice::createMutableShaderObject"]
    LayoutType["ShaderObjectLayoutBase"]
    SlangLayout["slang::TypeLayoutReflection"]

    ShaderObjects --> ObjectInterface
    ObjectInterface --> ObjectId
    ShaderObjects --> LayoutInterface
    LayoutInterface --> LayoutCreation
    LayoutCreation --> SlangLayout
    LayoutCreation --> LayoutType
    LayoutType --> ObjectCreation
    LayoutType --> MutableCreation
```

Sources: [tools/gfx/renderer-shared.h:29-32](), [tools/gfx/renderer-shared.cpp:30-33](), [tools/gfx/open-gl/render-gl.cpp:143-150]()

---

## Resource Views & Descriptor Management

The GFX identifier list names `IResource`, `IBufferResource`, `ITextureResource`, and `IResourceView`. The shared implementation shown defines `BufferResource` and `TextureResource` interface-query behavior: each can be queried as `ISlangUnknown` and `IResource`, and as its corresponding buffer or texture interface. Their `getType` and `getDesc` methods return stored type and descriptor members. [tools/gfx/renderer-shared.h:20-29](), [tools/gfx/renderer-shared.cpp:97-111](), [tools/gfx/renderer-shared.cpp:128-143]()

The supplied excerpts do not show descriptor-set allocation, descriptor writes, binding-range calculations, or resource-view construction. The OpenGL device declaration does expose `createTextureView` and `createBufferView`; the latter accepts an optional counter buffer. [tools/gfx/open-gl/render-gl.cpp:130-138]()

| Resource concept | Visible GFX entity | Evidence in supplied excerpts |
|---|---|---|
| General resource | `IResource` | Identifier and concrete buffer/texture interface queries |
| Buffer resource | `IBufferResource`, `BufferResource` | Interface query, `getType`, and `getDesc` |
| Texture resource | `ITextureResource`, `TextureResource` | Interface query, `getType`, and `getDesc` |
| Resource view | `IResourceView` | Identifier and device view-creation declarations |
| Buffer view creation | `createBufferView` | Accepts a buffer, optional counter buffer, descriptor, and output view |
| Texture view creation | `createTextureView` | Accepts a texture, descriptor, and output view |

Sources: [tools/gfx/renderer-shared.h:20-29](), [tools/gfx/renderer-shared.cpp:97-111](), [tools/gfx/renderer-shared.cpp:128-143](), [tools/gfx/open-gl/render-gl.cpp:130-138]()

### Resource creation and view APIs

`GLDevice` declares creation methods for texture resources, buffer resources, sampler states, texture views, and buffer views. This shows that resource allocation and view creation are exposed through the device implementation. The provided declaration does not specify how those resources are subsequently stored in a shader object or bound to a pipeline. [tools/gfx/open-gl/render-gl.cpp:119-138]()

**Diagram: Resource interfaces and device-facing creation APIs**

```mermaid
flowchart LR
    Device["GLDevice"]
    BufferCreation["createBufferResource"]
    TextureCreation["createTextureResource"]
    SamplerCreation["createSamplerState"]
    BufferViewCreation["createBufferView"]
    TextureViewCreation["createTextureView"]
    Buffer["IBufferResource"]
    Texture["ITextureResource"]
    Sampler["ISamplerState"]
    View["IResourceView"]

    Device --> BufferCreation
    Device --> TextureCreation
    Device --> SamplerCreation
    Device --> BufferViewCreation
    Device --> TextureViewCreation
    BufferCreation --> Buffer
    TextureCreation --> Texture
    SamplerCreation --> Sampler
    BufferViewCreation --> View
    TextureViewCreation --> View
    BufferViewCreation --> Buffer
    TextureViewCreation --> Texture
```

Sources: [tools/gfx/open-gl/render-gl.cpp:119-138](), [tools/gfx/renderer-shared.h:20-29]()

---

## Binding and Specialization System

The supplied excerpts identify `IShaderObject` and `IShaderObjectLayout` and show device declarations for creating shader-object layouts and objects. They do not include the `IShaderObject` method list, setters for data or resources, specialization functions, binding routines, or backend binding contexts. Accordingly, this page does not infer specific binding or specialization behavior from the interface names alone. [tools/gfx/renderer-shared.h:29-32](), [tools/gfx/open-gl/render-gl.cpp:143-150]()

A visible downstream relationship is command-buffer ownership: `CommandBufferImpl` holds a `RefPtr<ShaderObjectBase>` named `m_rootShaderObject`. The supplied excerpt does not show how that root object is populated or used during command execution. [tools/gfx/immediate-renderer-base.cpp:24-48]()

### Command-buffer ownership boundary

The immediate-renderer command-buffer implementation stores a renderer reference, a root shader-object reference, and a transient-heap pointer. Its `init` method assigns the renderer and transient heap; `reset` clears the command writer. The excerpt establishes these members and operations, not a resource-binding sequence. [tools/gfx/immediate-renderer-base.cpp:24-48]()

**Diagram: Shader-object names at the command-buffer boundary**

```mermaid
flowchart LR
    CommandBuffer["CommandBufferImpl"]
    RootObjectMember["m_rootShaderObject"]
    ObjectBase["ShaderObjectBase"]
    RendererMember["m_renderer"]
    HeapMember["m_transientHeap"]
    WriterMember["m_writer"]
    Init["CommandBufferImpl::init"]
    Reset["CommandBufferImpl::reset"]

    CommandBuffer --> RootObjectMember
    RootObjectMember --> ObjectBase
    CommandBuffer --> RendererMember
    CommandBuffer --> HeapMember
    CommandBuffer --> WriterMember
    Init --> RendererMember
    Init --> HeapMember
    Reset --> WriterMember
```

Sources: [tools/gfx/immediate-renderer-base.cpp:24-48]()

---

## ShaderCache and Pipeline Specialization

`GfxGUID` declares `IID_IShaderCache`, and `renderer-shared.cpp` maps it to `SLANG_UUID_IShaderCache`. The available cache test file is disabled with `#if 0`; its header comment says this GFX-specific `IShaderCache` test was replaced by an `IPersistentCache`-based system in slang-rhi. This is evidence that the legacy test is inactive and not a basis for describing current cache behavior. [tools/gfx/renderer-shared.h:29-31](), [tools/gfx/renderer-shared.cpp:30-32](), [tools/gfx-unit-test/shader-cache-tests.cpp:1-4]()

The disabled test excerpt nevertheless shows its former setup: it stored an `IDevice::ShaderCacheDesc`, queried a device for `IShaderCache`, created a buffer and unordered-access view, and used shader-source variants. Because the file is disabled, these details describe test code, not an active cache implementation contract. [tools/gfx-unit-test/shader-cache-tests.cpp:22-42](), [tools/gfx-unit-test/shader-cache-tests.cpp:44-81](), [tools/gfx-unit-test/shader-cache-tests.cpp:139-160](), [tools/gfx-unit-test/shader-cache-tests.cpp:162-188]()

| Cache-related item | What the supplied code establishes |
|---|---|
| `IShaderCache` identifier | Declared in `GfxGUID` and mapped to a Slang UUID |
| Legacy GFX cache test | Disabled by `#if 0` |
| Cache evolution noted in test | Comment states the GFX-specific cache functionality was replaced by `IPersistentCache` in slang-rhi |
| Legacy test configuration | Contains `IDevice::ShaderCacheDesc` and a cache path |
| Cache query in legacy test | Queries the device for `SLANG_UUID_IShaderCache` |

Sources: [tools/gfx/renderer-shared.h:29-31](), [tools/gfx/renderer-shared.cpp:30-32](), [tools/gfx-unit-test/shader-cache-tests.cpp:1-4](), [tools/gfx-unit-test/shader-cache-tests.cpp:22-42](), [tools/gfx-unit-test/shader-cache-tests.cpp:139-160]()

---

## Data Flow Overview

The supplied code supports a limited lifecycle: a device exposes resource and view creation methods; the OpenGL device declaration exposes shader-object layout and object creation methods; and the immediate-renderer command buffer retains a `ShaderObjectBase` root-object reference. The excerpts do not show how resource views are assigned to shader-object slots or how those slots reach a backend binding API. [tools/gfx/open-gl/render-gl.cpp:119-150](), [tools/gfx/immediate-renderer-base.cpp:24-48]()

**Diagram: Visible resource and shader-object lifecycle entry points**

```mermaid
flowchart LR
    App["Application or test"]
    Device["GLDevice"]
    Resource["IBufferResource or ITextureResource"]
    View["IResourceView"]
    SlangLayout["slang::TypeLayoutReflection"]
    Layout["ShaderObjectLayoutBase"]
    ShaderObject["IShaderObject"]
    CommandBuffer["CommandBufferImpl"]
    RootMember["m_rootShaderObject"]

    App --> Device
    Device --> Resource
    Resource --> View
    SlangLayout --> Device
    Device --> Layout
    Layout --> ShaderObject
    CommandBuffer --> RootMember
    RootMember --> ShaderObject
```

Sources: [tools/gfx/open-gl/render-gl.cpp:119-150](), [tools/gfx/immediate-renderer-base.cpp:24-48]()

---

## BreakableReference: Cyclic Reference Management

`BreakableReference<T>` stores both a `RefPtr<T>` strong reference and a raw pointer used as the weak-reference target. Assigning a `RefPtr<T>` updates both members; `breakStrongReference()` clears the strong pointer; `establishStrongReference()` restores it from the raw pointer. `setWeakReference()` sets the raw pointer and clears the strong pointer. [tools/gfx/renderer-shared.h:103-146]()

The accompanying comments describe its intended use: prevent reference-count cycles between device-created API objects and their device. The comments caution that breaking the strong reference is only correct when a cycle is known to exist, because destruction may otherwise need the device to remain alive. [tools/gfx/renderer-shared.h:54-68](), [tools/gfx/renderer-shared.h:83-102]()

| Operation | Effect |
|---|---|
| Assignment from `RefPtr<T>` | Retains a strong reference and updates the raw pointer |
| `setWeakReference(T*)` | Sets the raw pointer and clears the strong reference |
| `breakStrongReference()` | Clears the strong pointer |
| `establishStrongReference()` | Recreates the strong reference from the raw pointer |

Sources: [tools/gfx/renderer-shared.h:103-146]()

---

## Summary Table of Key Classes and Interfaces

| Component | Role established by supplied excerpts |
|---|---|
| `IShaderObject` | GFX interface identifier is declared and mapped; its API definition is not included |
| `IShaderObjectLayout` | GFX interface identifier is declared; layout construction is exposed by the OpenGL device declaration |
| `ShaderObjectBase` | Held by `CommandBufferImpl` as the root shader-object member |
| `ShaderObjectLayoutBase` | Used as the input/output layout type in OpenGL device creation declarations |
| `IResource` | Base resource interface identifier; buffer and texture implementations expose it through interface queries |
| `IBufferResource` / `ITextureResource` | Resource interfaces with corresponding shared implementation query behavior |
| `IResourceView` | Resource-view interface identifier and output type for device view-creation methods |
| `IShaderCache` | Interface identifier exists; legacy GFX test is disabled and notes replacement by `IPersistentCache` |
| `BreakableReference<T>` | Strong/weak reference wrapper documented for managing known cycles |

Sources: [tools/gfx/renderer-shared.h:13-50](), [tools/gfx/renderer-shared.h:54-68](), [tools/gfx/renderer-shared.h:103-146](), [tools/gfx/renderer-shared.cpp:97-111](), [tools/gfx/renderer-shared.cpp:128-143](), [tools/gfx/open-gl/render-gl.cpp:130-150](), [tools/gfx/immediate-renderer-base.cpp:24-48](), [tools/gfx-unit-test/shader-cache-tests.cpp:1-4]()

---

## Scope limits of the available implementation excerpts

The excerpts provided for this page do not include the definitions and implementations needed to document the full shader-object contract. In particular, they do not show `IShaderObject` setters, `ShaderObjectBase` implementation details, descriptor allocation or writes, specialization argument collection, backend binding operations, or active shader-cache behavior. Those subjects should be documented from the corresponding implementation files when available rather than inferred from identifiers or disabled test code. [tools/gfx/renderer-shared.h:13-50](), [tools/gfx/open-gl/render-gl.cpp:143-150](), [tools/gfx-unit-test/shader-cache-tests.cpp:1-4]()

Sources: [tools/gfx/renderer-shared.h:13-50](), [tools/gfx/open-gl/render-gl.cpp:143-150](), [tools/gfx-unit-test/shader-cache-tests.cpp:1-4]()

---

# Page: Pipeline State & Specialization

# Pipeline State & Specialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/compiler-core/slang-json-native.cpp](source/compiler-core/slang-json-native.cpp)
- [source/compiler-core/slang-json-native.h](source/compiler-core/slang-json-native.h)
- [source/compiler-core/slang-json-rpc-connection.cpp](source/compiler-core/slang-json-rpc-connection.cpp)
- [source/compiler-core/slang-json-rpc-connection.h](source/compiler-core/slang-json-rpc-connection.h)
- [source/compiler-core/slang-json-rpc.cpp](source/compiler-core/slang-json-rpc.cpp)
- [source/compiler-core/slang-json-rpc.h](source/compiler-core/slang-json-rpc.h)
- [source/core/slang-persistent-cache.cpp](source/core/slang-persistent-cache.cpp)
- [source/core/slang-rtti-info.cpp](source/core/slang-rtti-info.cpp)
- [source/core/slang-rtti-info.h](source/core/slang-rtti-info.h)
- [source/core/slang-rtti-util.cpp](source/core/slang-rtti-util.cpp)
- [source/core/slang-rtti-util.h](source/core/slang-rtti-util.h)
- [tests/bugs/gh-3086.slang](tests/bugs/gh-3086.slang)
- [tools/gfx-unit-test/gfx-test-util.cpp](tools/gfx-unit-test/gfx-test-util.cpp)
- [tools/gfx-unit-test/gfx-test-util.h](tools/gfx-unit-test/gfx-test-util.h)
- [tools/gfx-unit-test/shader-cache-specialization.slang](tools/gfx-unit-test/shader-cache-specialization.slang)
- [tools/gfx-unit-test/shader-cache-tests.cpp](tools/gfx-unit-test/shader-cache-tests.cpp)
- [tools/slang-unit-test/unit-test-json-native.cpp](tools/slang-unit-test/unit-test-json-native.cpp)
- [tools/slang-unit-test/unit-test-lock-file.cpp](tools/slang-unit-test/unit-test-lock-file.cpp)
- [tools/slang-unit-test/unit-test-persistent-cache.cpp](tools/slang-unit-test/unit-test-persistent-cache.cpp)

</details>



## Purpose and Scope

This page describes the pipeline-state and shader-caching behavior that can be established from the provided code excerpts. The excerpts show test utilities that create shader programs, a disabled legacy GFX shader-cache test, and the implementation and tests for Slang’s generic persistent cache. They do **not** include the definitions of `IPipelineState`, `maybeSpecializePipeline`, or the active GFX pipeline-specialization implementation, so those internals cannot be specified here.

Sources: [tools/gfx-unit-test/gfx-test-util.cpp:29-69](), [tools/gfx-unit-test/shader-cache-tests.cpp:1-4](), [source/core/slang-persistent-cache.cpp:11-25]()

## What the Available Code Establishes

A GFX test can construct an `IShaderProgram` from Slang components and pass that program to `IDevice::createShaderProgram`. The compute helpers load a module, find an entry point, create a composite component, link it, obtain the linked layout, and create the device shader program. The source-based helper loads source into a module, composes the module with its defined entry points, and creates a shader program from that component. These examples establish shader-program setup; they do not show creation or specialization of an `IPipelineState`. [tools/gfx-unit-test/gfx-test-util.cpp:29-69](), [tools/gfx-unit-test/gfx-test-util.cpp:114-160]()

The file `tools/gfx-unit-test/shader-cache-tests.cpp` is compiled out with `#if 0`. Its opening comment says that the file duplicates `slang-rhi/tests/test-shader-cache.cpp` and that its GFX-specific `IShaderCache` functionality was replaced with `IPersistentCache` in `slang-rhi`. Consequently, its `IShaderCache`, `IPipelineState`, and `ShaderCacheDesc` uses are evidence of a **legacy test design**, not proof of the active GFX cache implementation. [tools/gfx-unit-test/shader-cache-tests.cpp:1-4]()

The active persistent-cache implementation shown here is `Slang::PersistentCache`: it stores keyed blobs in files, tracks entries in an index, and serializes access with a mutex and lock file. This is a generic persistent cache; the supplied excerpts do not establish that it directly stores `IPipelineState` objects or pipeline binaries. [source/core/slang-persistent-cache.cpp:11-25](), [source/core/slang-persistent-cache.cpp:77-136](), [source/core/slang-persistent-cache.cpp:139-219]()

Sources: [tools/gfx-unit-test/gfx-test-util.cpp:29-69](), [tools/gfx-unit-test/gfx-test-util.cpp:114-160](), [tools/gfx-unit-test/shader-cache-tests.cpp:1-4](), [source/core/slang-persistent-cache.cpp:11-25](), [source/core/slang-persistent-cache.cpp:77-136](), [source/core/slang-persistent-cache.cpp:139-219]()

## Shader-Program Construction in GFX Test Utilities

### Compute Programs from Modules

Both `loadComputeProgram` overloads load a module and locate a named entry point. They compose the module and entry point using `createCompositeComponentType`, link that component, obtain its `ProgramLayout`, and call `device->createShaderProgram`. One overload obtains an `ISession` from the device; the other accepts an existing session. [tools/gfx-unit-test/gfx-test-util.cpp:29-70](), [tools/gfx-unit-test/gfx-test-util.cpp:72-112]()

### Compute Programs from Source

`loadComputeProgramFromSource` hashes the source view to form a module name, loads the source as a module, collects the module and its defined entry points, and creates a composite component. It then passes that component to `device->createShaderProgram`. Unlike the named-module helpers above, this excerpt does not call `link` explicitly or return a reflection layout. [tools/gfx-unit-test/gfx-test-util.cpp:114-160]()

### Graphics Programs

The shown portion of `loadGraphicsProgram` obtains a Slang session, loads the module, and finds the vertex and fragment entry points. The provided excerpt ends before composition, linking, or shader-program creation for this helper; those later steps are therefore not described here. [tools/gfx-unit-test/gfx-test-util.cpp:162-188]()

Sources: [tools/gfx-unit-test/gfx-test-util.cpp:29-69](), [tools/gfx-unit-test/gfx-test-util.cpp:72-112](), [tools/gfx-unit-test/gfx-test-util.cpp:114-160](), [tools/gfx-unit-test/gfx-test-util.cpp:162-188]()

### From Slang Components to a Device Shader Program

This flow associates the high-level test operation with the concrete API entities visible in the helper. It ends at `createShaderProgram`; the excerpt does not show a pipeline-state creation or specialization step. [tools/gfx-unit-test/gfx-test-util.cpp:29-69]()

```mermaid
flowchart LR
    A["IDevice::getSlangSession"] --> B["ISession::loadModule"]
    B --> C["IModule::findEntryPointByName"]
    B --> D["ISession::createCompositeComponentType"]
    C --> D
    D --> E["IComponentType::link"]
    E --> F["IComponentType::getLayout"]
    E --> G["IDevice::createShaderProgram"]
    G --> H["IShaderProgram"]
```

Sources: [tools/gfx-unit-test/gfx-test-util.cpp:29-69]()

## Legacy GFX Shader-Cache Test

The disabled test file defines a `ShaderCacheTest` fixture containing `IDevice`, `IShaderCache`, `IPipelineState`, shader-cache descriptor, and compute-resource members. The fixture’s `runStep` invokes `runTestImpl`, queries the device for `SLANG_UUID_IShaderCache`, runs a supplied test step, and releases the device and cache references afterward. Since the entire file is inside `#if 0`, this describes legacy test code, not an active runtime path. [tools/gfx-unit-test/shader-cache-tests.cpp:1-4](), [tools/gfx-unit-test/shader-cache-tests.cpp:22-42](), [tools/gfx-unit-test/shader-cache-tests.cpp:139-160]()

The fixture sets `shaderCacheDesc.shaderCachePath` to a test-specific cache directory. Its comments explain that the tests recreate a GFX device for each step because the test setup cannot reload shaders after source modification. These details describe the old test strategy and should not be read as a specification of current cache invalidation or shader-reload behavior. [tools/gfx-unit-test/shader-cache-tests.cpp:22-42](), [tools/gfx-unit-test/shader-cache-tests.cpp:115-131]()

The fixture also includes multiple compute-shader source strings that differ in their arithmetic operation. The shown excerpt establishes those test inputs, but does not include the later test steps that would explain their expected cache outcomes. [tools/gfx-unit-test/shader-cache-tests.cpp:44-81]()

Sources: [tools/gfx-unit-test/shader-cache-tests.cpp:1-4](), [tools/gfx-unit-test/shader-cache-tests.cpp:22-42](), [tools/gfx-unit-test/shader-cache-tests.cpp:44-81](), [tools/gfx-unit-test/shader-cache-tests.cpp:115-131](), [tools/gfx-unit-test/shader-cache-tests.cpp:139-160]()

### Legacy Cache Test: Code-Entity Map

The diagram maps the names in the disabled test to the visible fixture operations. It does not imply that these interfaces are the active cache path. [tools/gfx-unit-test/shader-cache-tests.cpp:1-4](), [tools/gfx-unit-test/shader-cache-tests.cpp:22-42](), [tools/gfx-unit-test/shader-cache-tests.cpp:115-160]()

```mermaid
flowchart TD
    A["ShaderCacheTest::init"] --> B["IDevice::ShaderCacheDesc"]
    B --> C["shaderCachePath"]
    D["ShaderCacheTest::runStep"] --> E["IDevice::queryInterface"]
    E --> F["SLANG_UUID_IShaderCache"]
    F --> G["IShaderCache"]
    H["ShaderCacheTest members"] --> I["IPipelineState"]
    H --> J["IShaderProgram-related test setup"]
    K["#if 0"] -.-> A
```

Sources: [tools/gfx-unit-test/shader-cache-tests.cpp:1-4](), [tools/gfx-unit-test/shader-cache-tests.cpp:22-42](), [tools/gfx-unit-test/shader-cache-tests.cpp:115-131](), [tools/gfx-unit-test/shader-cache-tests.cpp:139-160]()

## Persistent Cache

### Construction and Storage Layout

`PersistentCache` takes a `Desc`, simplifies the configured directory, creates it, derives `lock` and `index` paths, opens the lock file, records `maxEntryCount`, resets statistics, and calls `initialize`. The excerpt shows the setup sequence but does not include the implementation of `initialize`. [source/core/slang-persistent-cache.cpp:11-26]()

The cache exposes `readEntry` and `writeEntry` operations keyed by `PersistentCache::Key`, with blobs as values. The shown code uses a per-instance mutex and `LockFileGuard` to protect cache operations, and the disk index is read from and written to the configured index file. [source/core/slang-persistent-cache.cpp:77-99](), [source/core/slang-persistent-cache.cpp:139-155]()

Sources: [source/core/slang-persistent-cache.cpp:11-26](), [source/core/slang-persistent-cache.cpp:77-99](), [source/core/slang-persistent-cache.cpp:139-155]()

### Reads, Hits, and Misses

`readEntry` pessimistically increments `missCount` before checking whether the lock file is open. It returns `SLANG_E_NOT_FOUND` when the index is absent or the key is not present. When an entry file is read successfully, it adjusts the statistics from miss to hit, resets that entry’s age to zero, and returns the bytes as a blob. If reading the entry file fails, it removes the corresponding index entry. [source/core/slang-persistent-cache.cpp:77-136]()

Before looking up the requested key, a read increments the age of each indexed entry. After a successful read—or after a failed entry-file read that removes an index entry—it writes the updated index and updates `entryCount` from the index size. [source/core/slang-persistent-cache.cpp:97-136]()

Sources: [source/core/slang-persistent-cache.cpp:77-136]()

### Writes, Replacement, and Entry Limits

`writeEntry` reads the index, tolerating index-read errors by proceeding with a new index, and increments entry ages while finding an existing key and the oldest entry. It writes the blob to the key’s entry file before updating the index. [source/core/slang-persistent-cache.cpp:139-179]()

If the key already exists, the cache refreshes that index entry’s age and removes later duplicate index entries for the same key. Otherwise, when a positive `maxEntryCount` has been reached, it removes the oldest entry’s file and replaces that index entry. If neither case applies, it appends a new index entry. It then writes the index and updates `entryCount` when that write succeeds. [source/core/slang-persistent-cache.cpp:180-219]()

This behavior describes cache-entry management. The provided code does not define how a shader or pipeline’s cache key is constructed, which compilation artifacts are stored, or how GFX pipeline specialization consumes a cache result. [source/core/slang-persistent-cache.cpp:139-219]()

Sources: [source/core/slang-persistent-cache.cpp:139-219]()

### Clearing and Statistics

`clear` requires an open lock file, acquires the instance mutex and file lock, removes files under the cache directory except for the lock file, and resets `entryCount`. `resetStats` sets the entry, hit, and miss counts to zero. [source/core/slang-persistent-cache.cpp:30-75]()

Sources: [source/core/slang-persistent-cache.cpp:30-75]()

### Persistent-Cache Data Flow

The diagram covers only the operations visible in `PersistentCache`; it intentionally does not show an inferred pipeline-specialization caller or shader-key generation path. [source/core/slang-persistent-cache.cpp:11-26](), [source/core/slang-persistent-cache.cpp:77-136](), [source/core/slang-persistent-cache.cpp:139-219]()

```mermaid
flowchart TD
    A["PersistentCache::PersistentCache"] --> B["Desc::directory"]
    A --> C["lock file"]
    A --> D["index file"]
    E["PersistentCache::readEntry"] --> F["LockFileGuard"]
    F --> G["readIndex"]
    G --> H["CacheEntry::key lookup"]
    H --> I["entry file read"]
    I --> J["ISlangBlob result"]
    K["PersistentCache::writeEntry"] --> F
    F --> L["entry file write"]
    L --> M["CacheIndex update"]
    M --> N["writeIndex"]
    O["PersistentCache::clear"] --> F
    O --> P["remove cache files"]
```

Sources: [source/core/slang-persistent-cache.cpp:11-26](), [source/core/slang-persistent-cache.cpp:30-68](), [source/core/slang-persistent-cache.cpp:77-136](), [source/core/slang-persistent-cache.cpp:139-219]()

## Persistent-Cache Tests

`PersistentCacheTest` creates a process-specific cache directory, constructs a `PersistentCache::Desc` with that directory and an optional `maxEntryCount`, and creates the cache. Its helper methods write entries, read entries, compare returned blobs, and inspect entry and index filenames. [tools/slang-unit-test/unit-test-persistent-cache.cpp:83-110](), [tools/slang-unit-test/unit-test-persistent-cache.cpp:130-175]()

The visible `BasicTest` checks that the cache starts with zero entries, hits, and misses, then prepares entries with generated blobs and SHA-1 keys. The excerpt ends during test setup, so further assertions are not described here. [tools/slang-unit-test/unit-test-persistent-cache.cpp:194-218]()

Sources: [tools/slang-unit-test/unit-test-persistent-cache.cpp:83-110](), [tools/slang-unit-test/unit-test-persistent-cache.cpp:130-175](), [tools/slang-unit-test/unit-test-persistent-cache.cpp:194-218]()

## Specialization and `maybeSpecializePipeline`: Evidence Boundary

The supplied file contents do not define `maybeSpecializePipeline`, show a call site for it, or show how a bound shader object contributes specialization arguments to an `IPipelineState`. They also do not show backend pipeline creation, cache lookup for specialized pipelines, or pipeline binding. Therefore, no specialization algorithm, cache-key structure, backend behavior, or call sequence can be asserted from this material.

The only visible `IPipelineState` reference is a member in the disabled legacy shader-cache test fixture. It establishes that the old test held a pipeline-state reference, but it does not establish the interface definition or its lifecycle. [tools/gfx-unit-test/shader-cache-tests.cpp:1-4](), [tools/gfx-unit-test/shader-cache-tests.cpp:36-42]()

Sources: [tools/gfx-unit-test/shader-cache-tests.cpp:1-4](), [tools/gfx-unit-test/shader-cache-tests.cpp:36-42]()

## Summary

- The GFX test helpers show Slang module loading, component composition/linking, and creation of `IShaderProgram` objects. They do not show pipeline-state creation or specialization. [tools/gfx-unit-test/gfx-test-util.cpp:29-69](), [tools/gfx-unit-test/gfx-test-util.cpp:114-160]()
- The GFX-specific `IShaderCache` test file is disabled and documents that its cache functionality was replaced with `IPersistentCache` in `slang-rhi`. [tools/gfx-unit-test/shader-cache-tests.cpp:1-4]()
- `PersistentCache` stores keyed blobs on disk, tracks index entries and hit/miss counts, applies entry-age-based replacement when a maximum count is configured, and uses a mutex plus lock file for operations. [source/core/slang-persistent-cache.cpp:11-25](), [source/core/slang-persistent-cache.cpp:77-136](), [source/core/slang-persistent-cache.cpp:139-219]()
- The supplied excerpts do not establish that `PersistentCache` is the cache used by `maybeSpecializePipeline`, nor do they provide the implementation of `IPipelineState` or pipeline specialization. [tools/gfx-unit-test/shader-cache-tests.cpp:1-4](), [tools/gfx-unit-test/shader-cache-tests.cpp:36-42]()

Sources: [tools/gfx-unit-test/gfx-test-util.cpp:29-69](), [tools/gfx-unit-test/gfx-test-util.cpp:114-160](), [tools/gfx-unit-test/shader-cache-tests.cpp:1-4](), [tools/gfx-unit-test/shader-cache-tests.cpp:36-42](), [source/core/slang-persistent-cache.cpp:11-25](), [source/core/slang-persistent-cache.cpp:77-136](), [source/core/slang-persistent-cache.cpp:139-219]()

---

# Page: Command Buffers & Execution

# Command Buffers & Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/slang/slang-profile-defs.h](source/slang/slang-profile-defs.h)
- [tests/cpu-program/class-com.slang](tests/cpu-program/class-com.slang)
- [tests/cpu-program/class.slang](tests/cpu-program/class.slang)
- [tests/cpu-program/gfx-smoke.slang](tests/cpu-program/gfx-smoke.slang)
- [tests/cpu-program/gfx-smoke.slang.expected](tests/cpu-program/gfx-smoke.slang.expected)
- [tests/cpu-program/pointer-basics.slang](tests/cpu-program/pointer-basics.slang)
- [tests/cpu-program/pointer-deref.slang](tests/cpu-program/pointer-deref.slang)
- [tools/gfx-unit-test/link-time-type-layout-nested.cpp](tools/gfx-unit-test/link-time-type-layout-nested.cpp)
- [tools/gfx-unit-test/link-time-type-layout.cpp](tools/gfx-unit-test/link-time-type-layout.cpp)
- [tools/gfx/cuda/cuda-base.h](tools/gfx/cuda/cuda-base.h)
- [tools/gfx/cuda/cuda-buffer.cpp](tools/gfx/cuda/cuda-buffer.cpp)
- [tools/gfx/cuda/cuda-command-encoder.cpp](tools/gfx/cuda/cuda-command-encoder.cpp)
- [tools/gfx/cuda/cuda-command-encoder.h](tools/gfx/cuda/cuda-command-encoder.h)
- [tools/gfx/cuda/cuda-command-queue.cpp](tools/gfx/cuda/cuda-command-queue.cpp)
- [tools/gfx/cuda/cuda-device.cpp](tools/gfx/cuda/cuda-device.cpp)
- [tools/gfx/cuda/cuda-helper-functions.cpp](tools/gfx/cuda/cuda-helper-functions.cpp)
- [tools/gfx/cuda/cuda-helper-functions.h](tools/gfx/cuda/cuda-helper-functions.h)
- [tools/gfx/cuda/cuda-shader-object.cpp](tools/gfx/cuda/cuda-shader-object.cpp)
- [tools/gfx/d3d/d3d-util.cpp](tools/gfx/d3d/d3d-util.cpp)
- [tools/gfx/d3d/d3d-util.h](tools/gfx/d3d/d3d-util.h)
- [tools/gfx/d3d11/d3d11-device.cpp](tools/gfx/d3d11/d3d11-device.cpp)
- [tools/gfx/d3d11/d3d11-helper-functions.cpp](tools/gfx/d3d11/d3d11-helper-functions.cpp)
- [tools/gfx/d3d11/d3d11-helper-functions.h](tools/gfx/d3d11/d3d11-helper-functions.h)
- [tools/gfx/d3d12/d3d12-command-encoder.cpp](tools/gfx/d3d12/d3d12-command-encoder.cpp)
- [tools/gfx/d3d12/d3d12-command-encoder.h](tools/gfx/d3d12/d3d12-command-encoder.h)
- [tools/gfx/d3d12/d3d12-device.cpp](tools/gfx/d3d12/d3d12-device.cpp)
- [tools/gfx/d3d12/d3d12-device.h](tools/gfx/d3d12/d3d12-device.h)
- [tools/gfx/d3d12/d3d12-helper-functions.cpp](tools/gfx/d3d12/d3d12-helper-functions.cpp)
- [tools/gfx/d3d12/d3d12-helper-functions.h](tools/gfx/d3d12/d3d12-helper-functions.h)
- [tools/gfx/debug-layer/debug-command-encoder.cpp](tools/gfx/debug-layer/debug-command-encoder.cpp)
- [tools/gfx/debug-layer/debug-command-encoder.h](tools/gfx/debug-layer/debug-command-encoder.h)
- [tools/gfx/gfx.slang](tools/gfx/gfx.slang)
- [tools/gfx/render.cpp](tools/gfx/render.cpp)
- [tools/gfx/vulkan/vk-api.h](tools/gfx/vulkan/vk-api.h)
- [tools/gfx/vulkan/vk-command-encoder.cpp](tools/gfx/vulkan/vk-command-encoder.cpp)
- [tools/gfx/vulkan/vk-command-encoder.h](tools/gfx/vulkan/vk-command-encoder.h)
- [tools/gfx/vulkan/vk-device.cpp](tools/gfx/vulkan/vk-device.cpp)
- [tools/gfx/vulkan/vk-helper-functions.cpp](tools/gfx/vulkan/vk-helper-functions.cpp)
- [tools/gfx/vulkan/vk-helper-functions.h](tools/gfx/vulkan/vk-helper-functions.h)
- [tools/gfx/vulkan/vk-shader-object.cpp](tools/gfx/vulkan/vk-shader-object.cpp)
- [tools/gfx/vulkan/vk-util.cpp](tools/gfx/vulkan/vk-util.cpp)
- [tools/gfx/vulkan/vk-util.h](tools/gfx/vulkan/vk-util.h)

</details>



## Purpose and scope

This page describes the GFX command-recording and execution concepts in scope: command buffers, command encoders, queue submission, immediate versus deferred execution, and `CommandWriter` replay. The provided source excerpts show Vulkan encoder behavior and Vulkan command API declarations, but do not include the public `ICommandBuffer` and `ICommandQueue` definitions or the implementations of `CommandWriter`; details that cannot be verified from those excerpts are identified as such. [tools/gfx/vulkan/vk-command-encoder.cpp:40-108](), [tools/gfx/vulkan/vk-api.h:40-46,132-137]()

Sources: [tools/gfx/vulkan/vk-command-encoder.cpp:40-108](), [tools/gfx/vulkan/vk-api.h:40-46,132-137]()

## Command Buffer Overview

A command buffer is the GFX abstraction associated with recording commands for backend execution. In the Vulkan implementation shown here, `PipelineCommandEncoder::init` receives a `CommandBufferImpl` and retains its Vulkan command-buffer handle, device, and API dispatch table. That establishes the encoder-to-backend command-buffer path; the supplied excerpts do not show the public `ICommandBuffer` interface or how an application obtains a command buffer. [tools/gfx/vulkan/vk-command-encoder.cpp:40-46]()

The Vulkan API dispatch list includes functions for allocating, beginning, ending, resetting, and freeing native command buffers, as well as queue submission and queue-idle waiting. These declarations identify the native operations available to the backend; they do not, by themselves, establish the GFX lifecycle or which higher-level methods call each operation. [tools/gfx/vulkan/vk-api.h:40-46,132-137]()

### Command Buffer Recording and Submission Flow

**Diagram: Vulkan command recording mapped to backend entities**

```mermaid
flowchart LR
    App["Application"] --> GfxBuffer["ICommandBuffer"]
    GfxBuffer --> BackendBuffer["CommandBufferImpl"]
    BackendBuffer --> EncoderInit["PipelineCommandEncoder::init"]
    EncoderInit --> NativeBuffer["VkCommandBuffer"]
    EncoderInit --> Record["vkCmd* operations"]
    NativeBuffer --> End["vkEndCommandBuffer"]
    End --> Submit["vkQueueSubmit"]
    Submit --> Gpu["GPU execution"]
```

The diagram uses `ICommandBuffer` as the GFX-level concept requested by this page, but the supplied excerpts do not show its declaration or the calls connecting it to `CommandBufferImpl`. The Vulkan encoder initialization and native command-buffer fields are visible in the cited implementation; `vkEndCommandBuffer` and `vkQueueSubmit` appear in the API dispatch declarations. [tools/gfx/vulkan/vk-command-encoder.cpp:40-46](), [tools/gfx/vulkan/vk-api.h:40-46,132-137]()

Sources: [tools/gfx/vulkan/vk-command-encoder.cpp:40-46](), [tools/gfx/vulkan/vk-api.h:40-46,132-137]()

## Command Buffer Interface

The supplied code does not include the definition of `ICommandBuffer`, its encoder-acquisition methods, or its `close()` method. Consequently, the exact public lifecycle and whether multiple encoders may be created or reused cannot be established from these excerpts.

The Vulkan backend does show a `CommandBufferImpl` used by `PipelineCommandEncoder`. The encoder stores the command buffer pointer and obtains the renderer, native `VkCommandBuffer`, and API table during initialization. [tools/gfx/vulkan/vk-command-encoder.cpp:40-46]()

Sources: [tools/gfx/vulkan/vk-command-encoder.cpp:40-46]()

## Backend Command Buffer Implementations

The excerpts support a Vulkan-specific relationship between `PipelineCommandEncoder` and `CommandBufferImpl`; they do not provide enough implementation detail to document a backend-by-backend class mapping for D3D12, CUDA, or the debug layer.

| Area | What the supplied excerpts establish |
|---|---|
| Vulkan encoder | `PipelineCommandEncoder::init` receives `CommandBufferImpl` and records through its `VkCommandBuffer`. [tools/gfx/vulkan/vk-command-encoder.cpp:40-46]() |
| Vulkan native command-buffer API | The Vulkan dispatch declarations include allocation, begin, end, reset, and free operations. [tools/gfx/vulkan/vk-api.h:132-137]() |
| D3D12 | The provided `d3d12-device.cpp` excerpt covers buffer creation and upload setup, not command-buffer class definitions or encoder submission. [tools/gfx/d3d12/d3d12-device.cpp:122-208]() |
| CUDA and debug layer | Their command encoder and queue files are listed as additional files, but their contents are not supplied. |

### Command Buffer to Native Resource Relation

**Diagram: Visible Vulkan entity mapping**

```mermaid
flowchart LR
    GfxEncoder["PipelineCommandEncoder"] --> Init["PipelineCommandEncoder::init"]
    Init --> GfxCommandBuffer["CommandBufferImpl"]
    GfxCommandBuffer --> NativeCommandBuffer["VkCommandBuffer"]
    NativeCommandBuffer --> NativeOps["vkBeginCommandBuffer / vkEndCommandBuffer"]
    NativeOps --> QueueSubmit["vkQueueSubmit"]
```

`PipelineCommandEncoder::init` assigns the command buffer’s native handle to `m_vkCommandBuffer`. The Vulkan API dispatch declarations list `vkBeginCommandBuffer`, `vkEndCommandBuffer`, and `vkQueueSubmit`; the supplied excerpts do not show the call sites connecting these operations into a complete GFX submission path. [tools/gfx/vulkan/vk-command-encoder.cpp:40-46](), [tools/gfx/vulkan/vk-api.h:40-46,132-137]()

Sources: [tools/gfx/vulkan/vk-command-encoder.cpp:40-46](), [tools/gfx/vulkan/vk-api.h:40-46,132-137]()

## Command Encoders

The supplied Vulkan encoder implementation is `PipelineCommandEncoder`. It provides pipeline-related behavior, including initialization, pipeline-state selection, root shader-object binding, and buffer upload. The excerpts do not establish the public encoder inheritance hierarchy or document separate GFX `IRenderCommandEncoder`, `IComputeCommandEncoder`, and `IResourceCommandEncoder` interfaces. [tools/gfx/vulkan/vk-command-encoder.cpp:40-46,54-108,110-189]()

### Encoder Types & Responsibilities

| Code entity or operation | Responsibility visible in the excerpts |
|---|---|
| `PipelineCommandEncoder` | Holds the backend command-buffer context and implements pipeline-related operations. [tools/gfx/vulkan/vk-command-encoder.cpp:40-46,168-189]() |
| `bindRootShaderObjectImpl` | Gets the specialized root layout, builds a binding context, recursively binds the root object, and binds collected descriptor sets. [tools/gfx/vulkan/vk-command-encoder.cpp:110-166]() |
| `uploadBufferDataImpl` | Selects the pre-command buffer and delegates buffer upload to `_uploadBufferData`. [tools/gfx/vulkan/vk-command-encoder.cpp:94-108]() |
| `endEncodingImpl` | Clears the encoder’s tracked bound-pipeline handles. [tools/gfx/vulkan/vk-command-encoder.cpp:48-52]() |
| Render, compute, and resource encoder interfaces | The supplied excerpts do not include their declarations or enough implementation to describe their public responsibilities. |

### Binding Pipelines and Root Shader Objects (Vulkan Example)

`bindRootShaderObjectImpl` obtains the root object’s specialized layout and returns failure if no layout is available. It constructs a `RootBindingContext` containing the pipeline layout, device, transient-heap descriptor-set allocator, push-constant ranges, and storage for descriptor sets. It then invokes `bindAsRoot`; if descriptor sets were collected, it issues `vkCmdBindDescriptorSets` for the requested bind point. [tools/gfx/vulkan/vk-command-encoder.cpp:110-166]()

The encoder also supports setting a pipeline state with either an internally initialized root object or a caller-provided root object. [tools/gfx/vulkan/vk-command-encoder.cpp:168-189]()

Sources: [tools/gfx/vulkan/vk-command-encoder.cpp:110-189]()

### Buffer Upload Through the Vulkan Encoder

`uploadBufferDataImpl` obtains the command buffer’s pre-command buffer and delegates to `_uploadBufferData`. The helper allocates an upload staging buffer from the transient heap, maps its memory, copies the supplied bytes, unmaps the memory, and records `vkCmdCopyBuffer` from the staging buffer into the destination buffer. [tools/gfx/vulkan/vk-command-encoder.cpp:54-108]()

This implementation demonstrates that upload setup can include CPU-side staging work while the copy itself is recorded as a Vulkan command. The supplied excerpt does not define the broader semantics or ordering guarantees of the “pre-command buffer.” [tools/gfx/vulkan/vk-command-encoder.cpp:54-108]()

Sources: [tools/gfx/vulkan/vk-command-encoder.cpp:54-108]()

### D3D12 Buffer Initialization

The shown `d3d12::DeviceImpl::createBuffer` implementation selects heap properties based on `MemoryType`. For device-local resources initialized from source data, it creates an upload resource and maps it to copy CPU data into the upload allocation. The provided lines stop before the later copy-recording portion, so they do not establish the command-list call used to transfer the data into the final resource. [tools/gfx/d3d12/d3d12-device.cpp:122-208]()

Sources: [tools/gfx/d3d12/d3d12-device.cpp:122-208]()

### Debug Command Encoders

The debug encoder implementation is listed among the additional files, but its contents are not provided. The supplied material therefore does not support claims about which calls it validates, how it forwards operations, or which errors it reports.

Sources: [tools/gfx/debug-layer/debug-command-encoder.cpp:1-1]()

## Immediate vs Deferred Rendering Models

The supplied excerpts do not show an immediate-renderer command implementation or provide enough evidence to classify CPU, OpenGL, or CUDA execution as immediate. They do show that Vulkan exposes native command-buffer recording functions, including `vkBeginCommandBuffer`, `vkEndCommandBuffer`, and multiple `vkCmd*` operations. [tools/gfx/vulkan/vk-api.h:84-115,132-137]()

For Vulkan, `PipelineCommandEncoder` records operations against a `VkCommandBuffer`; for example, it records a buffer copy through `vkCmdCopyBuffer` and binds descriptor sets through `vkCmdBindDescriptorSets`. This is evidence of command recording at the native Vulkan layer, rather than a general statement about every GFX backend’s execution model. [tools/gfx/vulkan/vk-command-encoder.cpp:81-92,149-163]()

Sources: [tools/gfx/vulkan/vk-api.h:84-115,132-137](), [tools/gfx/vulkan/vk-command-encoder.cpp:81-92,149-163]()

## ICommandQueue and Execution

The Vulkan API dispatch declarations include `vkQueueSubmit` and `vkQueueWaitIdle`. The Vulkan device destructor checks whether `m_deviceQueue` is valid and calls `waitForGpu()` before destroying the queue. These excerpts establish the presence of queue-related operations and a device-shutdown wait, but do not show the GFX `ICommandQueue` interface or the implementation that submits GFX command buffers. [tools/gfx/vulkan/vk-api.h:40-46](), [tools/gfx/vulkan/vk-device.cpp:43-66]()

The API declarations also include `vkQueuePresentKHR`, which is a presentation operation rather than evidence of the GFX command-buffer submission path. [tools/gfx/vulkan/vk-api.h:174-179]()

**Diagram: Queue-related Vulkan entities visible in the excerpts**

```mermaid
flowchart LR
    Device["vk::DeviceImpl"] --> DeviceQueue["m_deviceQueue"]
    DeviceQueue --> Wait["DeviceImpl::~DeviceImpl"]
    Wait --> WaitGpu["waitForGpu"]
    Api["VK_API_DEVICE_PROCS"] --> Submit["vkQueueSubmit"]
    Api --> Idle["vkQueueWaitIdle"]
    Api --> Present["vkQueuePresentKHR"]
```

The destructor calls `waitForGpu()` when `m_deviceQueue` is valid, then destroys the queue. The Vulkan API declarations list `vkQueueSubmit` and `vkQueueWaitIdle` in the device procedures and `vkQueuePresentKHR` in the device KHR procedures. The excerpts do not show which implementation calls `vkQueueSubmit`. [tools/gfx/vulkan/vk-device.cpp:43-66](), [tools/gfx/vulkan/vk-api.h:40-46,174-179]()

Sources: [tools/gfx/vulkan/vk-device.cpp:43-66](), [tools/gfx/vulkan/vk-api.h:40-46,174-179]()

## State and Type Translation Helpers

The GFX code maps abstract formats and primitive topologies to backend-native values in helper functions. This translation concerns resource and pipeline state representation; the excerpts do not establish that these helpers are part of command-buffer submission itself. [tools/gfx/vulkan/vk-util.cpp:12-50](), [tools/gfx/d3d/d3d-util.cpp:28-46]()

### Format Translation Example

| GFX format | Vulkan mapping | D3D mapping |
|---|---|---|
| `R32G32B32A32_FLOAT` | `VK_FORMAT_R32G32B32A32_SFLOAT` [tools/gfx/vulkan/vk-util.cpp:44-45]() | `DXGI_FORMAT_R32G32B32A32_FLOAT` [tools/gfx/d3d/d3d-util.cpp:173-174]() |

`VulkanUtil::getVkFormat` maps GFX `Format` values to Vulkan `VkFormat` values. `D3DUtil::getMapFormat` maps GFX formats to DXGI formats. [tools/gfx/vulkan/vk-util.cpp:12-50](), [tools/gfx/d3d/d3d-util.cpp:144-180]()

Sources: [tools/gfx/vulkan/vk-util.cpp:12-50](), [tools/gfx/d3d/d3d-util.cpp:144-180]()

### Pipeline Stage Translation

The profile definitions enumerate pipeline stages such as vertex, pixel, compute, ray-generation, mesh, and amplification. The supplied excerpt does not show a mapping from those compiler profile stages to GFX `StageType` or to command-encoder methods. [source/slang/slang-profile-defs.h:57-78]()

Sources: [source/slang/slang-profile-defs.h:57-78]()

### Primitive Topology Mapping (D3D12)

`D3DUtil::getPrimitiveTopology` maps GFX topology values including triangle list/strip, line list/strip, and point list to D3D primitive topology values. [tools/gfx/d3d/d3d-util.cpp:28-46]()

Sources: [tools/gfx/d3d/d3d-util.cpp:28-46]()

## CommandWriter Replay Framework

The supplied file contents do not include `CommandWriter`, its definition, or a replay call site. Therefore, its recording format, ownership model, thread-safety properties, and relationship to `ICommandBuffer` cannot be established from this material. The command-buffer lifecycle should not be inferred from the name alone.

Sources: No supplied excerpt defines `CommandWriter` or shows its replay implementation.

## Summary Diagram: Key Concepts in Slang GFX Command System

**Diagram: GFX terminology and the Vulkan entities visible in the supplied code**

```mermaid
flowchart LR
    GfxBuffer["ICommandBuffer"] --> BackendBuffer["CommandBufferImpl"]
    BackendBuffer --> NativeBuffer["VkCommandBuffer"]
    Encoder["PipelineCommandEncoder"] --> BackendBuffer
    Encoder --> BindRoot["bindRootShaderObjectImpl"]
    BindRoot --> BindDescriptors["vkCmdBindDescriptorSets"]
    Encoder --> Upload["uploadBufferDataImpl"]
    Upload --> StagingCopy["_uploadBufferData"]
    StagingCopy --> Copy["vkCmdCopyBuffer"]
    NativeBuffer --> QueueApi["vkQueueSubmit"]
    QueueApi --> Queue["Vulkan queue execution"]
```

The Vulkan source shows `PipelineCommandEncoder` receiving `CommandBufferImpl`, recording descriptor binding and buffer-copy commands, and selecting a pre-command buffer for upload. The Vulkan API declarations include `vkQueueSubmit`. The public `ICommandBuffer` relationship and the GFX-to-queue submission call are not shown in the supplied excerpts. [tools/gfx/vulkan/vk-command-encoder.cpp:40-46,81-108,110-166](), [tools/gfx/vulkan/vk-api.h:40-46]()

Sources: [tools/gfx/vulkan/vk-command-encoder.cpp:40-46,81-108,110-166](), [tools/gfx/vulkan/vk-api.h:40-46]()

## References and Source Files

- `tools/gfx/vulkan/vk-command-encoder.cpp` — Vulkan encoder initialization, pipeline/root-object binding, and staged buffer upload. [tools/gfx/vulkan/vk-command-encoder.cpp:40-108,110-189]()
- `tools/gfx/vulkan/vk-api.h` — Vulkan queue, command-buffer, and command-recording API declarations. [tools/gfx/vulkan/vk-api.h:40-46,84-115,132-137,174-179]()
- `tools/gfx/vulkan/vk-device.cpp` — device teardown, GPU wait, and queue destruction. [tools/gfx/vulkan/vk-device.cpp:43-66]()
- `tools/gfx/d3d12/d3d12-device.cpp` — D3D12 buffer heap selection and upload-resource initialization. [tools/gfx/d3d12/d3d12-device.cpp:122-208]()
- `tools/gfx/vulkan/vk-util.cpp` — GFX-to-Vulkan format mapping. [tools/gfx/vulkan/vk-util.cpp:12-50]()
- `tools/gfx/d3d/d3d-util.cpp` — GFX-to-DXGI format mapping and primitive topology translation. [tools/gfx/d3d/d3d-util.cpp:28-46,144-180]()

Sources: [tools/gfx/vulkan/vk-command-encoder.cpp:40-108,110-189](), [tools/gfx/vulkan/vk-api.h:40-46,84-115,132-137,174-179](), [tools/gfx/vulkan/vk-device.cpp:43-66](), [tools/gfx/d3d12/d3d12-device.cpp:122-208](), [tools/gfx/vulkan/vk-util.cpp:12-50](), [tools/gfx/d3d/d3d-util.cpp:28-46,144-180]()

---

# Page: Testing & Build Infrastructure

# Testing & Build Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cmake-options-matrix.json](.github/cmake-options-matrix.json)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [cmake/CompilerFlags.cmake](cmake/CompilerFlags.cmake)
- [cmake/SlangTarget.cmake](cmake/SlangTarget.cmake)
- [docs/building.md](docs/building.md)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [source/compiler-core/slang-test-server-protocol.cpp](source/compiler-core/slang-test-server-protocol.cpp)
- [source/compiler-core/slang-test-server-protocol.h](source/compiler-core/slang-test-server-protocol.h)
- [source/core/slang-http.cpp](source/core/slang-http.cpp)
- [source/core/slang-http.h](source/core/slang-http.h)
- [source/core/slang-io.cpp](source/core/slang-io.cpp)
- [source/core/slang-io.h](source/core/slang-io.h)
- [source/core/slang-platform.cpp](source/core/slang-platform.cpp)
- [source/core/slang-platform.h](source/core/slang-platform.h)
- [source/core/slang-process-util.cpp](source/core/slang-process-util.cpp)
- [source/core/slang-process-util.h](source/core/slang-process-util.h)
- [source/core/slang-process.h](source/core/slang-process.h)
- [source/core/slang-stream.cpp](source/core/slang-stream.cpp)
- [source/core/slang-stream.h](source/core/slang-stream.h)
- [source/core/slang-text-io.cpp](source/core/slang-text-io.cpp)
- [source/core/unix/slang-unix-process.cpp](source/core/unix/slang-unix-process.cpp)
- [source/core/windows/slang-win-process.cpp](source/core/windows/slang-win-process.cpp)
- [source/slang-glslang/CMakeLists.txt](source/slang-glslang/CMakeLists.txt)
- [source/slang/CMakeLists.txt](source/slang/CMakeLists.txt)
- [source/slang/slang-mimalloc.cpp](source/slang/slang-mimalloc.cpp)
- [tests/spvdb/CMakeLists.txt](tests/spvdb/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/slang-test/options.cpp](tools/slang-test/options.cpp)
- [tools/slang-test/options.h](tools/slang-test/options.h)
- [tools/slang-test/slang-test-main.cpp](tools/slang-test/slang-test-main.cpp)
- [tools/slang-test/test-context.cpp](tools/slang-test/test-context.cpp)
- [tools/slang-test/test-context.h](tools/slang-test/test-context.h)
- [tools/slang-test/test-reporter.cpp](tools/slang-test/test-reporter.cpp)
- [tools/slang-test/test-reporter.h](tools/slang-test/test-reporter.h)
- [tools/slang-unit-test/unit-test-io.cpp](tools/slang-unit-test/unit-test-io.cpp)
- [tools/slang-unit-test/unit-test-process.cpp](tools/slang-unit-test/unit-test-process.cpp)
- [tools/slang-unit-test/unit-test-stdin-compile.cpp](tools/slang-unit-test/unit-test-stdin-compile.cpp)
- [tools/slang-unit-test/unit-test-test-server-loss.cpp](tools/slang-unit-test/unit-test-test-server-loss.cpp)
- [tools/slang-unit-test/unit-test-unclosable-shared-library.cpp](tools/slang-unit-test/unit-test-unclosable-shared-library.cpp)
- [tools/test-process/test-process-main.cpp](tools/test-process/test-process-main.cpp)
- [tools/test-server/test-server-main.cpp](tools/test-server/test-server-main.cpp)
- [tools/unit-test/slang-unit-test.cpp](tools/unit-test/slang-unit-test.cpp)
- [tools/unit-test/slang-unit-test.h](tools/unit-test/slang-unit-test.h)

</details>



## Purpose and Scope

This page maps Slang’s testing and build infrastructure: the `slang-test` runner, graphics-oriented testing, CMake configuration, generated build inputs, dependencies, CI, releases, and measurement tools. The root CMake project sets build options and includes shared build modules; `docs/building.md` documents developer build workflows. For details, follow the child pages below. [CMakeLists.txt:1-17](), [CMakeLists.txt:64-82](), [docs/building.md:1-26]()

Sources: [CMakeLists.txt:1-17](), [CMakeLists.txt:64-82](), [docs/building.md:1-26]()

## Testing and Build at a Glance

The test runner’s entry point includes the option, context, and reporter components, along with render-test support. Its options expose test filtering and execution choices, including API selection, test servers, and output formats. [tools/slang-test/slang-test-main.cpp:24-38](), [tools/slang-test/options.cpp:63-130]()

The build side uses CMake presets and the `slang_add_target` helper. CMake also defines generator targets, while `source/slang/CMakeLists.txt` wires generator output into the Slang build. These areas connect local developer workflows to the testing and packaging topics covered by the child pages. [CMakePresets.json:8-19](), [cmake/SlangTarget.cmake:6-30](), [tools/CMakeLists.txt:8-57](), [source/slang/CMakeLists.txt:30-55]()

Sources: [tools/slang-test/slang-test-main.cpp:24-38](), [tools/slang-test/options.cpp:63-130](), [CMakePresets.json:8-19](), [cmake/SlangTarget.cmake:6-30](), [tools/CMakeLists.txt:8-57](), [source/slang/CMakeLists.txt:30-55]()

### Test concepts mapped to code entities

This diagram connects testing concepts to code names that can be searched in the repository. [tools/slang-test/slang-test-main.cpp:69-168](), [tools/slang-test/options.cpp:63-130](), [tools/slang-test/test-context.cpp:59-102]()

```mermaid
flowchart LR
    Discovery["Test discovery"] --> FileTestList["FileTestList"]
    PerTestSettings["Per-test settings"] --> TestOptions["TestOptions"]
    RunnerConfiguration["Runner options"] --> OptionsParse["Options::parse"]
    ExecutionContext["Execution context"] --> TestContext["TestContext"]
    ResultReporting["Result reporting"] --> TestReporter["TestReporter"]
    FileCheck["FileCheck support"] --> FileCheckPrefix["TestOptions::getFileCheckPrefix"]
```

Sources: [tools/slang-test/slang-test-main.cpp:69-168](), [tools/slang-test/options.cpp:63-130](), [tools/slang-test/test-context.cpp:59-102]()

### Build concepts mapped to code entities

This diagram links build workflow concepts to CMake configuration and generator entities. The preset file includes `default`, `generators`, and `coverage` configurations; generator targets are registered through `tools/CMakeLists.txt`. [CMakePresets.json:8-19](), [CMakePresets.json:105-121](), [tools/CMakeLists.txt:8-57](), [source/slang/CMakeLists.txt:30-55]()

```mermaid
flowchart LR
    ConfigureProject["Project configuration"] --> RootCMake["CMakeLists.txt"]
    DeveloperPreset["Default build preset"] --> DefaultPreset["CMakePresets.json: default"]
    GeneratorBuild["Generator build workflow"] --> GeneratorsPreset["CMakePresets.json: generators"]
    GeneratorTargets["Generator executables"] --> AllGenerators["all-generators"]
    TargetDefinition["Declarative target setup"] --> SlangAddTarget["slang_add_target"]
    GeneratedSources["Generated source outputs"] --> FiddleStamp["SLANG_FIDDLE_STAMP"]
```

Sources: [CMakeLists.txt:1-17](), [CMakePresets.json:8-19](), [CMakePresets.json:105-121](), [tools/CMakeLists.txt:8-57](), [cmake/SlangTarget.cmake:6-30](), [source/slang/CMakeLists.txt:30-55]()

## Test Framework Architecture

`slang-test` brings together test options, `TestContext`, and `TestReporter`. Its command-line interface supports test prefixes, categories, API selection, output formats, and execution choices. For discovery, test execution details, FileCheck integration, and failure or skip handling, see [Test Framework Architecture](#7.1). [tools/slang-test/slang-test-main.cpp:24-38](), [tools/slang-test/options.cpp:63-130]()

Sources: [tools/slang-test/slang-test-main.cpp:24-38](), [tools/slang-test/options.cpp:63-130]()

## Render Testing and RHI Tests

The test runner includes `render-test/slang-support.h`, and its options include API selection and RHI device caching controls. The build configuration also has optional graphics and device-related features. For render-test behavior, GPU execution, and RHI unit-test infrastructure, see [Render Testing & RHI Tests](#7.2). [tools/slang-test/slang-test-main.cpp:24-38](), [tools/slang-test/options.cpp:80-117](), [CMakeLists.txt:87-136](), [CMakeLists.txt:209-211]()

Sources: [tools/slang-test/slang-test-main.cpp:24-38](), [tools/slang-test/options.cpp:80-117](), [CMakeLists.txt:87-136](), [CMakeLists.txt:209-211]()

## Test Server and Isolation

`slang-test` exposes options for test-server execution, fully isolated test-server execution, and server count. `TestContext` maintains per-thread test requirements and reporters, and initializes thread-indexed state for the configured runner count. For the JSON-RPC protocol, process isolation, and parallel execution details, see [Test Server & Isolation](#7.3). [tools/slang-test/options.cpp:87-101](), [tools/slang-test/test-context.cpp:59-82]()

Sources: [tools/slang-test/options.cpp:87-101](), [tools/slang-test/test-context.cpp:59-82]()

## CMake Build System

The root `CMakeLists.txt` configures the project, includes build modules such as `SlangTarget`, and defines options for features including sanitizers, coverage, and graphics. `CMakePresets.json` provides configurations for common build environments, while `slang_add_target` centralizes target creation. For target definitions, option matrices, and cross-compilation, see [CMake Build System](#7.4). [CMakeLists.txt:1-17](), [CMakeLists.txt:64-82](), [CMakeLists.txt:166-211](), [CMakePresets.json:8-19](), [cmake/SlangTarget.cmake:6-30]()

Sources: [CMakeLists.txt:1-17](), [CMakeLists.txt:64-82](), [CMakeLists.txt:166-211](), [CMakePresets.json:8-19](), [cmake/SlangTarget.cmake:6-30]()

## Build-Time Code Generation

CMake registers generator executables such as `slang-fiddle`, `slang-embed`, and `slang-capability-generator`. The Slang build invokes `slang-fiddle` through a stamp-based custom command and defines a separate capability-generation command. For the bootstrap pipeline and generator inputs and outputs, see [Build-Time Code Generation](#7.5). [tools/CMakeLists.txt:8-57](), [tools/CMakeLists.txt:117-137](), [source/slang/CMakeLists.txt:30-55](), [source/slang/CMakeLists.txt:103-153]()

Sources: [tools/CMakeLists.txt:8-57](), [tools/CMakeLists.txt:117-137](), [source/slang/CMakeLists.txt:30-55](), [source/slang/CMakeLists.txt:103-153]()

## External Dependencies and Downstream Compilers

The external-dependency CMake configuration includes bundled libraries and supports override paths for selected dependencies. The root build also includes LLVM-related CMake configuration, and `slang-test` initializes downstream compiler support through `TestContext`. For dependency management and compiler integration details, see [External Dependencies & Downstream Compilers](#7.6). [external/CMakeLists.txt:69-123](), [CMakeLists.txt:64-82](), [tools/slang-test/test-context.cpp:207-217]()

Sources: [external/CMakeLists.txt:69-123](), [CMakeLists.txt:64-82](), [tools/slang-test/test-context.cpp:207-217]()

## CI/CD Pipeline

Build presets provide named configurations for development, generator, and coverage builds, while the test runner offers machine-readable output modes including xUnit and xUnit 2. For GitHub Actions workflows, runner configuration, and CI automation, see [CI/CD Pipeline](#7.7). [CMakePresets.json:8-19](), [CMakePresets.json:105-121](), [tools/slang-test/options.cpp:121-130]()

Sources: [CMakePresets.json:8-19](), [CMakePresets.json:105-121](), [tools/slang-test/options.cpp:121-130]()

## Release Process and Packaging

`docs/building.md` documents a release workflow using CMake, and the build configuration defines install and export behavior through the shared target helper. For release workflows, platform-specific packaging, and licensing compliance, see [Release Process & Packaging](#7.8). [docs/building.md:1-6](), [cmake/SlangTarget.cmake:31-63]()

Sources: [docs/building.md:1-6](), [cmake/SlangTarget.cmake:31-63]()

## Coverage and Performance Benchmarking

The build configuration exposes `SLANG_ENABLE_COVERAGE`, and `CMakePresets.json` includes a `coverage` configure preset. For shader coverage, host coverage tooling, and compile-performance benchmarking, see [Coverage & Performance Benchmarking](#7.9). [CMakeLists.txt:191-196](), [CMakePresets.json:115-121]()

Sources: [CMakeLists.txt:191-196](), [CMakePresets.json:115-121]()

## Child Pages

- [Test Framework Architecture](#7.1) — `slang-test`, test discovery, `TestContext`, execution modes, options, reporting, FileCheck, and test lists.
- [Render Testing & RHI Tests](#7.2) — `render-test`, shader input layouts, GPU execution, graphics unit tests, helpers, and device caching.
- [Test Server & Isolation](#7.3) — JSON-RPC test server, isolated execution, parallel testing, process isolation, and static-linked unit tests.
- [CMake Build System](#7.4) — CMake configuration, targets, `SlangTarget.cmake`, presets, cross-compilation, and option matrices.
- [Build-Time Code Generation](#7.5) — Generator tools, metadata processing, core module embedding, and bootstrap pipeline.
- [External Dependencies & Downstream Compilers](#7.6) — External libraries, dependency fetching, generated SPIR-V tables, and downstream compiler setup.
- [CI/CD Pipeline](#7.7) — GitHub Actions, build matrix, GPU testing, caches, CI monitoring, automation, and formatting checks.
- [Release Process & Packaging](#7.8) — Release workflow, platform builds, signing, notarization, packaging, and licensing compliance.
- [Coverage & Performance Benchmarking](#7.9) — Shader and host coverage tooling, compile-performance benchmarking, and nightly performance workflows.

Sources: [tools/slang-test/options.cpp:63-130](), [tools/slang-test/test-context.cpp:59-102](), [CMakePresets.json:8-19](), [CMakePresets.json:105-121](), [cmake/SlangTarget.cmake:6-30]()

---

# Page: Test Framework Architecture

# Test Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/compiler-core/slang-test-server-protocol.cpp](source/compiler-core/slang-test-server-protocol.cpp)
- [source/compiler-core/slang-test-server-protocol.h](source/compiler-core/slang-test-server-protocol.h)
- [source/core/slang-http.cpp](source/core/slang-http.cpp)
- [source/core/slang-http.h](source/core/slang-http.h)
- [source/core/slang-io.cpp](source/core/slang-io.cpp)
- [source/core/slang-io.h](source/core/slang-io.h)
- [source/core/slang-process-util.cpp](source/core/slang-process-util.cpp)
- [source/core/slang-process-util.h](source/core/slang-process-util.h)
- [source/core/slang-process.h](source/core/slang-process.h)
- [source/core/slang-stream.cpp](source/core/slang-stream.cpp)
- [source/core/slang-stream.h](source/core/slang-stream.h)
- [source/core/slang-text-io.cpp](source/core/slang-text-io.cpp)
- [source/core/unix/slang-unix-process.cpp](source/core/unix/slang-unix-process.cpp)
- [source/core/windows/slang-win-process.cpp](source/core/windows/slang-win-process.cpp)
- [tests/cpu-program/cpu-hello-world-test.slang](tests/cpu-program/cpu-hello-world-test.slang)
- [tests/cpu-program/cpu-hello-world-test.slang.expected](tests/cpu-program/cpu-hello-world-test.slang.expected)
- [tests/diagnostics/illegal-texel-type.slang](tests/diagnostics/illegal-texel-type.slang)
- [tests/expected-failure-github.txt](tests/expected-failure-github.txt)
- [tests/expected-failure-linux-gpu.txt](tests/expected-failure-linux-gpu.txt)
- [tests/expected-failure-no-gpu.txt](tests/expected-failure-no-gpu.txt)
- [tests/expected-failure-via-glsl.txt](tests/expected-failure-via-glsl.txt)
- [tests/glsl-intrinsic/compute-derivative/intrinsic-derivative-function-in-compute.slang](tests/glsl-intrinsic/compute-derivative/intrinsic-derivative-function-in-compute.slang)
- [tests/glsl-intrinsic/intrinsic-texture.slang](tests/glsl-intrinsic/intrinsic-texture.slang)
- [tests/hlsl-intrinsic/texture/partial-resident-texture-combined.slang](tests/hlsl-intrinsic/texture/partial-resident-texture-combined.slang)
- [tests/hlsl-intrinsic/texture/partial-resident-texture.slang](tests/hlsl-intrinsic/texture/partial-resident-texture.slang)
- [tests/hlsl-intrinsic/texture/texture-intrinsics.slang](tests/hlsl-intrinsic/texture/texture-intrinsics.slang)
- [tests/language-feature/capability/intrinsic-texture-ignore-capability.slang](tests/language-feature/capability/intrinsic-texture-ignore-capability.slang)
- [tests/language-feature/dynamic-dispatch/layout-16bit-vectors.slang](tests/language-feature/dynamic-dispatch/layout-16bit-vectors.slang)
- [tests/language-feature/dynamic-dispatch/layout-64bit-scalar.slang](tests/language-feature/dynamic-dispatch/layout-64bit-scalar.slang)
- [tests/language-feature/dynamic-dispatch/layout-64bit-vector.slang](tests/language-feature/dynamic-dispatch/layout-64bit-vector.slang)
- [tests/language-feature/dynamic-dispatch/layout-8bit-vectors.slang](tests/language-feature/dynamic-dispatch/layout-8bit-vectors.slang)
- [tests/language-feature/dynamic-dispatch/layout-mixed-bitwidths.slang](tests/language-feature/dynamic-dispatch/layout-mixed-bitwidths.slang)
- [tests/language-server/config-null/format-on-type-null.slang](tests/language-server/config-null/format-on-type-null.slang)
- [tests/language-server/config-null/include-pull-null.slang](tests/language-server/config-null/include-pull-null.slang)
- [tests/language-server/config-null/include-pull-value-false.slang](tests/language-server/config-null/include-pull-value-false.slang)
- [tests/language-server/config-null/include-pull-value-true.slang](tests/language-server/config-null/include-pull-value-true.slang)
- [tests/language-server/config-null/include-push-null.slang](tests/language-server/config-null/include-push-null.slang)
- [tests/language-server/config-null/include-repull-null.slang](tests/language-server/config-null/include-repull-null.slang)
- [tests/language-server/config-null/inlay-sibling.slang](tests/language-server/config-null/inlay-sibling.slang)
- [tests/language-server/config-null/lib/configNullHelper.slang](tests/language-server/config-null/lib/configNullHelper.slang)
- [tests/metal/texture-sampler-less.slang](tests/metal/texture-sampler-less.slang)
- [tests/metal/texture.slang](tests/metal/texture.slang)
- [tests/spirv/depth-texture.slang](tests/spirv/depth-texture.slang)
- [tests/wgsl/texture-gather.slang](tests/wgsl/texture-gather.slang)
- [tests/wgsl/texture-load.slang](tests/wgsl/texture-load.slang)
- [tests/wgsl/texture-sampler-less.slang](tests/wgsl/texture-sampler-less.slang)
- [tests/wgsl/texture.slang](tests/wgsl/texture.slang)
- [tools/gfx-unit-test/link-time-type-generic.cpp](tools/gfx-unit-test/link-time-type-generic.cpp)
- [tools/slang-test/README.md](tools/slang-test/README.md)
- [tools/slang-test/options.cpp](tools/slang-test/options.cpp)
- [tools/slang-test/options.h](tools/slang-test/options.h)
- [tools/slang-test/slang-test-main.cpp](tools/slang-test/slang-test-main.cpp)
- [tools/slang-test/test-context.cpp](tools/slang-test/test-context.cpp)
- [tools/slang-test/test-context.h](tools/slang-test/test-context.h)
- [tools/slang-test/test-reporter.cpp](tools/slang-test/test-reporter.cpp)
- [tools/slang-test/test-reporter.h](tools/slang-test/test-reporter.h)
- [tools/slang-unit-test/unit-test-io.cpp](tools/slang-unit-test/unit-test-io.cpp)
- [tools/slang-unit-test/unit-test-process.cpp](tools/slang-unit-test/unit-test-process.cpp)
- [tools/slang-unit-test/unit-test-stdin-compile.cpp](tools/slang-unit-test/unit-test-stdin-compile.cpp)
- [tools/slang-unit-test/unit-test-test-server-loss.cpp](tools/slang-unit-test/unit-test-test-server-loss.cpp)
- [tools/test-process/test-process-main.cpp](tools/test-process/test-process-main.cpp)
- [tools/test-server/test-server-main.cpp](tools/test-server/test-server-main.cpp)
- [tools/unit-test/slang-unit-test.cpp](tools/unit-test/slang-unit-test.cpp)
- [tools/unit-test/slang-unit-test.h](tools/unit-test/slang-unit-test.h)

</details>



## Purpose and Scope

`slang-test` is the test runner represented by `tools/slang-test/`. Its visible architecture includes command-line options, per-test metadata, a shared `TestContext`, execution-spawn choices, FileCheck-related test options, and result reporting. This page describes those pieces and the expected-failure data shown in the supplied files; it does not infer behavior from source ranges that were not provided. [tools/slang-test/slang-test-main.cpp:66-167](), [tools/slang-test/options.h:38-45](), [tools/slang-test/test-context.h:90-159](), [tools/slang-test/test-reporter.cpp:90-123]()

Related topics in the wiki are [7.2 Render Testing & RHI Tests]() and [7.3 Test Server & Isolation](). [tools/slang-test/slang-test-main.cpp:32-38](), [tools/test-server/test-server-main.cpp:144-193]()

Sources: [tools/slang-test/slang-test-main.cpp:32-38](), [tools/slang-test/options.h:38-45](), [tools/slang-test/test-context.h:90-159](), [tools/slang-test/test-reporter.cpp:90-123]()

---

## Overview of Test Framework Components

The visible data model separates runner configuration (`Options`), per-test settings (`TestOptions`), per-file test details (`TestDetails` and `FileTestList`), and an individual execution input (`TestInput`). A `TestCallback` receives a `TestContext` and `TestInput`; the context exposes session, compiler, reporter, requirement, and spawn-mode-related interfaces. [tools/slang-test/options.h:54-167](), [tools/slang-test/slang-test-main.cpp:69-167](), [tools/slang-test/test-context.h:90-159]()

### Diagram: Natural-Language Responsibilities Mapped to Code Entities

```mermaid
flowchart LR
    Runner["Test runner"] --> Main["slang-test-main.cpp"]
    Configuration["Command-line configuration"] --> Options["Options"]
    Categories["Test categories"] --> CategorySet["TestCategorySet"]
    PerTestSettings["Per-test directives and settings"] --> TestOptions["TestOptions"]
    FileGrouping["Tests associated with a file"] --> FileTestList["FileTestList"]
    Invocation["Input for a test invocation"] --> TestInput["TestInput"]
    SharedState["Session and execution services"] --> Context["TestContext"]
    Results["Test result collection and output"] --> Reporter["TestReporter"]
```

Sources: [tools/slang-test/slang-test-main.cpp:66-167](), [tools/slang-test/options.h:11-45](), [tools/slang-test/options.h:54-167](), [tools/slang-test/test-context.h:90-159](), [tools/slang-test/test-reporter.cpp:90-123]()

### Data Model

| Entity | Role |
|---|---|
| `Options` | Runner-wide configuration, including test prefixes, category filters, enabled APIs, spawn mode, output mode, expected-failure entries, skip-list entries, and execution controls. [tools/slang-test/options.h:54-167]() |
| `TestCategory` / `TestCategorySet` | A named category and its parent relationship, held and looked up by `TestCategorySet`. [tools/slang-test/options.h:11-36](), [tools/slang-test/options.cpp:15-42]() |
| `TestOptions` | Per-test command, arguments, command options, categories, enabled state, and synthesized-test marker. [tools/slang-test/slang-test-main.cpp:69-120]() |
| `TestDetails` | A `TestOptions` value paired with `TestRequirements`. [tools/slang-test/slang-test-main.cpp:130-140]() |
| `FileTestList` | A list of `TestDetails` for a file. [tools/slang-test/slang-test-main.cpp:142-146]() |
| `TestInput` | The input path, output stem, per-test options pointer, and spawn type passed into execution. [tools/slang-test/slang-test-main.cpp:149-165]() |
| `TestContext` | Shared runner services and state, including options, API/backend availability, session, compiler set, and per-thread requirements/reporters. [tools/slang-test/test-context.h:90-170]() |
| `TestReporter` | Tracks individual test results and output settings, including expected-failure matching. [tools/slang-test/test-reporter.cpp:90-123](), [tools/slang-test/test-reporter.cpp:142-179]() |

Sources: [tools/slang-test/slang-test-main.cpp:69-167](), [tools/slang-test/options.h:11-167](), [tools/slang-test/options.cpp:15-42](), [tools/slang-test/test-context.h:90-170](), [tools/slang-test/test-reporter.cpp:90-179]()

---

## Test Discovery System

A test source file can contain `//TEST` directives with command options, as demonstrated by `tests/glsl-intrinsic/intrinsic-texture.slang`. The shown directives include `SIMPLE_EX` tests and options such as `filecheck=HLSL`, `filecheck=GLSL_NOGRADS`, and `filecheck=SPIR_GRADS`; the file also contains a `DISABLED_TEST` directive. [tests/glsl-intrinsic/intrinsic-texture.slang:1-23]()

The supplied portion of `slang-test-main.cpp` defines the structures that hold discovered test data: `TestOptions`, `TestDetails`, and `FileTestList`. It also defines `TestInput`, the execution-facing structure that carries an input file path, an output stem, a pointer to test options, and a `SpawnType`. The discovery parser and directory-walking implementation are not included in the supplied source excerpt, so their exact functions and parsing rules are not described here. [tools/slang-test/slang-test-main.cpp:69-167]()

### Directive-to-Entity Mapping

| Test-file notation | Framework entity or field |
|---|---|
| `//TEST:SIMPLE_EX(...)` | A test directive carrying a command and command options; the demonstrated options include `filecheck=...`. [tests/glsl-intrinsic/intrinsic-texture.slang:1-18]() |
| `filecheck=<prefix>` | `TestOptions::commandOptions`, queried through `getFileCheckPrefix`. [tools/slang-test/slang-test-main.cpp:93-106]() |
| `filecheck-buffer=<prefix>` | `TestOptions::commandOptions`, queried through `getFileCheckBufferPrefix`. [tools/slang-test/slang-test-main.cpp:98-100]() |
| `//DISABLED_TEST(...)` | A disabled test notation in the sample test file. The provided code does not show how this directive affects `TestOptions::isEnabled`. [tests/glsl-intrinsic/intrinsic-texture.slang:20-23](), [tools/slang-test/slang-test-main.cpp:108-120]() |
| Multiple tests from one input file | The `outputStem` field allows output paths to differ when multiple tests use the same input file. [tools/slang-test/slang-test-main.cpp:149-165]() |

### Diagram: Test-File Notation Mapped to Framework Data

```mermaid
flowchart LR
    Source["tests/glsl-intrinsic/intrinsic-texture.slang"] --> Directive["//TEST:SIMPLE_EX(...)"]
    Directive --> Command["TestOptions.command"]
    Directive --> CommandOptions["TestOptions.commandOptions"]
    CommandOptions --> Prefix["getFileCheckPrefix"]
    CommandOptions --> BufferPrefix["getFileCheckBufferPrefix"]
    TestOptions["TestOptions"] --> Details["TestDetails"]
    Requirements["TestRequirements"] --> Details
    Details --> FileList["FileTestList.tests"]
    FileList --> Input["TestInput"]
    Input --> Callback["TestCallback"]
```

Sources: [tests/glsl-intrinsic/intrinsic-texture.slang:1-23](), [tools/slang-test/slang-test-main.cpp:69-167](), [tools/slang-test/test-context.h:41-84]()

---

## Test Execution Modes & Isolation Strategies

The `SpawnType` enum defines five choices: `Default`, `UseExe`, `UseSharedLibrary`, `UseTestServer`, and `UseFullyIsolatedTestServer`. Its comments describe the intended distinctions: the default is environment-dependent, executable mode runs a tool as a process, shared-library mode runs in-process, test-server mode uses a test server for isolation, and fully isolated mode uses a server per test. [tools/slang-test/options.h:38-45]()

`Options::defaultSpawnType` defaults to `SpawnType::Default`. Each `TestInput` carries a `spawnType`, and `TestContext` declares `getFinalSpawnType` overloads to resolve a requested spawn choice, including environment-dependent handling of `Default`. The implementation of that resolution and the dispatch call sites are not included in the supplied `test-context.cpp` excerpt. [tools/slang-test/options.h:99-102](), [tools/slang-test/slang-test-main.cpp:149-165](), [tools/slang-test/test-context.h:142-147]()

### Diagram: Execution-Mode Names Mapped to Code Entities

```mermaid
flowchart TD
    PerTest["TestInput.spawnType"] --> Resolve["TestContext.getFinalSpawnType"]
    Default["SpawnType.Default"] --> Resolve
    Resolve --> Exe["SpawnType.UseExe"]
    Resolve --> SharedLibrary["SpawnType.UseSharedLibrary"]
    Resolve --> Server["SpawnType.UseTestServer"]
    Resolve --> IsolatedServer["SpawnType.UseFullyIsolatedTestServer"]
    SharedLibrary --> Loader["TestContext.getInnerMainFunc"]
    Server --> Connection["TestContext.getOrCreateJSONRPCConnection"]
    IsolatedServer --> Connection
```

Sources: [tools/slang-test/options.h:38-45](), [tools/slang-test/options.h:99-102](), [tools/slang-test/slang-test-main.cpp:149-165](), [tools/slang-test/test-context.h:101-107](), [tools/slang-test/test-context.h:142-154]()

### Shared-Library and Test-Server Entities

`TestContext::getInnerMainFunc` looks up a cached tool entry and, when needed, forms a platform shared-library name by appending `-tool`, loads the library, and resolves `innerMain` and optionally `cleanDeviceCache`. `setInnerMainFunc` can install a function directly into the tool map. [tools/slang-test/test-context.cpp:147-194]()

The test-server executable defines a `TestServer` class with entry points for initialization, execution, tool loading, and unit-test module lookup. It also defines a `TestReporter` implementation that accumulates test and failure counts and implements result and message callbacks. [tools/test-server/test-server-main.cpp:144-193]()

On Windows, the supplied test-server code includes a parent-monitor thread that waits for the parent process; if the parent exits, the monitor terminates the test-server process. The monitor setup is Windows-specific in the shown code. [tools/test-server/test-server-main.cpp:41-61](), [tools/test-server/test-server-main.cpp:77-100]()

Sources: [tools/slang-test/test-context.cpp:147-194](), [tools/slang-test/test-context.h:101-107](), [tools/slang-test/test-context.h:142-154](), [tools/test-server/test-server-main.cpp:41-61](), [tools/test-server/test-server-main.cpp:77-100](), [tools/test-server/test-server-main.cpp:144-193]()

---

## Test Context, State Management & Concurrency

`TestContext` owns or exposes runner-wide state such as `Options`, `TestCategorySet`, available backend and render-API flags, a downstream compiler set, and executable and DLL directory paths. It also exposes a Slang session and JSON-RPC connection accessors. [tools/slang-test/test-context.h:90-107](), [tools/slang-test/test-context.h:149-174]()

### Per-Thread State

The implementation uses `thread_local int slangTestThreadIndex`. `setMaxTestRunnerThreadCount` sizes per-thread arrays for JSON-RPC connections, RPC request ordinals, test requirements, and reporters, initializing the ordinal, requirement, and reporter entries. `setTestRequirements`/`getTestRequirements` and `setTestReporter`/`getTestReporter` select the current thread’s slots using that thread index. [tools/slang-test/test-context.cpp:15-16](), [tools/slang-test/test-context.cpp:59-102]()

`isCollectingRequirements()` returns whether the current thread has a non-null `TestRequirements` pointer; `isExecuting()` returns the inverse. This establishes two context states: requirements collection and execution. [tools/slang-test/test-context.h:109-116]()

### RPC and Shared Services

The `TestContext` constructor supports an environment override, `SLANG_TEST_RPC_TIMEOUT_MS`, for the connection timeout. The value is accepted only when it parses as an integer in the range `1..24 hours`; invalid values produce a warning. The constructor also sets longer debug-build defaults on the shown ARM and Windows configurations. [tools/slang-test/test-context.cpp:17-56]()

`getCompilerSet()` protects compiler-set initialization with a mutex and initializes the set on first access. `locateLLVMFileCheck()` loads `slang-llvm`, resolves `createLLVMFileCheck_V1`, and invokes it to create the FileCheck interface. [tools/slang-test/test-context.cpp:104-123](), [tools/slang-test/test-context.cpp:207-217]()

Sources: [tools/slang-test/test-context.h:90-174](), [tools/slang-test/test-context.cpp:15-16](), [tools/slang-test/test-context.cpp:59-102](), [tools/slang-test/test-context.cpp:104-123](), [tools/slang-test/test-context.cpp:207-217]()

---

## Test Categories, Filtering, Skip & Expected Failure Lists

### Category System

`TestCategory` stores a user-facing name and a parent pointer. `TestCategorySet::add` creates a category, assigns its name and parent, and stores it in a map; `find` returns the matching category or null, while `findOrError` prints an error for an unknown name. [tools/slang-test/options.h:11-36](), [tools/slang-test/options.cpp:15-42]()

`Options` holds category include and exclude maps, and the command-line help documents `-category` and `-exclude`. The supplied source does not show the complete category matching or inheritance rules used when selecting tests. [tools/slang-test/options.h:107-112](), [tools/slang-test/options.cpp:63-80]()

### Skip Lists

The command-line help exposes `-skip-list <file>` for specifying a file of tests to skip. `Options` stores skip entries in `skipList` and records loaded list-file metadata in `skipListFiles`. The actual skip-list file parsing and matching implementation is not shown in the supplied excerpt. [tools/slang-test/options.cpp:93-100](), [tools/slang-test/options.h:149-158]()

### Expected Failures

The command-line help exposes `-expected-failure-list <file>`. `Options` stores expected-failure entries in `expectedFailureList` and tracks list-file metadata in `expectedFailureFiles`. [tools/slang-test/options.cpp:93-100](), [tools/slang-test/options.h:146-156]()

`tests/expected-failure-github.txt` demonstrates entries that identify a test path, sometimes with a target marker such as `(vk)`, `(mtl)`, or `(wgpu)`, and sometimes with an additional `syn` marker. The file also contains explanatory comments tied to particular entries. [tests/expected-failure-github.txt:1-21]()

`TestReporter::init` copies expected-failure strings into its own list. Its comment explains that this avoids sharing ref-counted string representations across threads, because the reference count is not atomic. During result collection, `addResult` converts a failing result to `ExpectedFail` when `isExpectedFailure` matches the current test name. [tools/slang-test/test-reporter.cpp:105-123](), [tools/slang-test/test-reporter.cpp:170-179]()

### Filter and Run-Control Options

`Options` includes test prefixes and excluded prefixes, API filters, capability names, shuffle settings, explicit order, dry-run, retry control, and synthesized-test controls. The help text documents the corresponding command-line options, including `-dry-run`, `-shuffle-tests`, `-explicit-test-order`, and `-disable-retries`. [tools/slang-test/options.h:61-68](), [tools/slang-test/options.h:113-129](), [tools/slang-test/options.h:172-185](), [tools/slang-test/options.cpp:66-112]()

Sources: [tools/slang-test/options.h:11-36](), [tools/slang-test/options.h:61-68](), [tools/slang-test/options.h:107-158](), [tools/slang-test/options.h:172-185](), [tools/slang-test/options.cpp:15-42](), [tools/slang-test/options.cpp:63-112](), [tools/slang-test/test-reporter.cpp:105-123](), [tools/slang-test/test-reporter.cpp:170-179](), [tests/expected-failure-github.txt:1-21]()

---

## Test Requirements and API Detection

`TestRequirements` represents rendering APIs and compiler backends used by a test. Its methods add render-API and backend flags; it also stores an explicitly specified render API separately from the accumulated used-API flags. [tools/slang-test/test-context.h:41-84]()

`TestContext` exposes availability flags for render APIs and backends, an availability-validity flag, and `canRunTestWithRenderApiFlags`. `Options` includes `enabledApis`, API-detection controls, and `apiOnly`; the help describes `-skip-api-detection` and `-only-api-detection`. The supplied code does not include the full detection algorithm or the call sites that compare requirements with detected availability. [tools/slang-test/test-context.h:124-129](), [tools/slang-test/test-context.h:164-168](), [tools/slang-test/options.h:76-90](), [tools/slang-test/options.cpp:81-90]()

Sources: [tools/slang-test/test-context.h:41-84](), [tools/slang-test/test-context.h:124-129](), [tools/slang-test/test-context.h:164-168](), [tools/slang-test/options.h:76-90](), [tools/slang-test/options.cpp:81-90]()

---

## Test Reporting, Output Modes & Failure Handling

`TestReporter` initializes output configuration from `Options`, including output mode, verbosity, whether ignored tests are hidden, and whether output should be dumped on failure. It initializes counters and tracks whether it is currently inside a test. [tools/slang-test/test-reporter.cpp:90-123]()

`startTest` initializes the current test record and clears its message; `endTest` stores the message and submits the record. `addResult` combines results and applies expected-failure conversion for a failing test. Location-aware results adjust the result for the current test, combine it into the test outcome, and emit failure messages with source text, file, and line. [tools/slang-test/test-reporter.cpp:142-179](), [tools/slang-test/test-reporter.cpp:193-246]()

### Output Modes

The `Options` help lists default output and CI-oriented flags including AppVeyor, Travis, TeamCity, xUnit, and xUnit 2. `TestReporter::canWriteStdError` returns false for the xUnit and xUnit 2 modes and true for the other modes handled by its default branch. [tools/slang-test/options.cpp:121-130](), [tools/slang-test/test-reporter.cpp:128-140]()

### Unit-Test Keys

`makeUnitTestKey` constructs a key in the form `moduleName/testName.internal`. This provides a stable string representation for unit-test identity in the reporter implementation. [tools/slang-test/test-reporter.cpp:14-21]()

Sources: [tools/slang-test/options.cpp:121-130](), [tools/slang-test/test-reporter.cpp:14-21](), [tools/slang-test/test-reporter.cpp:90-123](), [tools/slang-test/test-reporter.cpp:128-179](), [tools/slang-test/test-reporter.cpp:193-246]()

---

## FileCheck Integration

Per-test `TestOptions` provides helpers for querying `filecheck`, `filecheck-buffer`, and `diag` command options, plus a check for the `non-exhaustive` option. The sample GLSL test uses `filecheck=<prefix>` on multiple tests, demonstrating that FileCheck prefixes can be selected per directive. [tools/slang-test/slang-test-main.cpp:93-106](), [tests/glsl-intrinsic/intrinsic-texture.slang:1-18]()

`TestContext::locateLLVMFileCheck` dynamically loads the `slang-llvm` shared library, finds the exported function `createLLVMFileCheck_V1`, and calls it to create an `IFileCheck`-compatible object. The supplied excerpt establishes how the implementation is located and created, but does not show the later call that matches compiler output against checks. [tools/slang-test/test-context.cpp:104-123]()

### Diagram: FileCheck Options Mapped to the Loader

```mermaid
flowchart LR
    Directive["//TEST:SIMPLE_EX(filecheck=HLSL)"] --> TestOptions["TestOptions.commandOptions"]
    TestOptions --> Prefix["TestOptions.getFileCheckPrefix"]
    Prefix --> Context["TestContext"]
    Context --> Library["loadSharedLibrary(slang-llvm)"]
    Library --> Symbol["createLLVMFileCheck_V1"]
    Symbol --> Interface["TestContext.m_fileCheck"]
```

Sources: [tests/glsl-intrinsic/intrinsic-texture.slang:1-18](), [tools/slang-test/slang-test-main.cpp:93-106](), [tools/slang-test/test-context.cpp:104-123]()

---

# Page: Render Testing & RHI Tests

# Render Testing & RHI Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/gfx-unit-test/gfx-test-util.cpp](tools/gfx-unit-test/gfx-test-util.cpp)
- [tools/gfx-unit-test/gfx-test-util.h](tools/gfx-unit-test/gfx-test-util.h)
- [tools/gfx-unit-test/scoped-core-debug-callback-test.cpp](tools/gfx-unit-test/scoped-core-debug-callback-test.cpp)
- [tools/gfx-unit-test/shader-cache-tests.cpp](tools/gfx-unit-test/shader-cache-tests.cpp)
- [tools/render-test/options.cpp](tools/render-test/options.cpp)
- [tools/render-test/options.h](tools/render-test/options.h)
- [tools/render-test/render-test-main.cpp](tools/render-test/render-test-main.cpp)
- [tools/render-test/shader-input-layout.cpp](tools/render-test/shader-input-layout.cpp)
- [tools/render-test/shader-input-layout.h](tools/render-test/shader-input-layout.h)
- [tools/render-test/shader-renderer-util.cpp](tools/render-test/shader-renderer-util.cpp)
- [tools/render-test/shader-renderer-util.h](tools/render-test/shader-renderer-util.h)
- [tools/render-test/slang-support.cpp](tools/render-test/slang-support.cpp)
- [tools/render-test/slang-support.h](tools/render-test/slang-support.h)
- [tools/render-test/slang-test-device-cache.cpp](tools/render-test/slang-test-device-cache.cpp)
- [tools/render-test/slang-test-device-cache.h](tools/render-test/slang-test-device-cache.h)

</details>



## Purpose and Scope

This page covers `render-test`, its shader input layout and RHI resource helpers, and the `gfx-unit-test` utilities for compiling shader programs and checking GPU results. The supplied code establishes the public shapes and some execution paths, but does not expose the full `RenderTestApp` implementation or the device-cache implementation; details of those internals are therefore limited to the declarations and option fields shown here. [tools/render-test/render-test-main.cpp:12-15](), [tools/render-test/render-test-main.cpp:235-238](), [tools/render-test/options.h:99-100]()

Sources: [tools/render-test/render-test-main.cpp:12-15](), [tools/render-test/render-test-main.cpp:235-238](), [tools/render-test/options.h:99-100]()

---

## Overview

`render-test` is a command-line tool in the `renderer_test` namespace. Its options select shader-program modes such as graphics, compute, ray tracing, mesh, and task/mesh; configure device type, input language, compiler arguments, and required RHI features; and control whether RHI device caching is enabled. [tools/render-test/options.h:17-47](), [tools/render-test/options.h:49-108]()

The input-layout model represents shader inputs as values such as buffers, textures, samplers, uniform data, aggregates, arrays, and acceleration structures. `ShaderRendererUtil` exposes helpers for turning texture and buffer descriptions into RHI resources. [tools/render-test/shader-input-layout.h:15-27](), [tools/render-test/shader-renderer-util.h:15-48]()

The `gfx-unit-test` helpers provide a separate C++ path for loading compute and graphics programs, reporting Slang diagnostics, reading GPU results back, and comparing results against expected values. [tools/gfx-unit-test/gfx-test-util.h:26-56](), [tools/gfx-unit-test/gfx-test-util.h:58-90]()

Sources: [tools/render-test/options.h:17-108](), [tools/render-test/shader-input-layout.h:15-27](), [tools/render-test/shader-renderer-util.h:15-48](), [tools/gfx-unit-test/gfx-test-util.h:26-90]()

---

## Architecture Overview

### Render Test Tool Architecture

**Diagram: `render-test` code entities and test data flow**

```mermaid
flowchart LR
    TestSource["Shader test source"]
    OptionsParse["Options::parse"]
    Options["renderer_test::Options"]
    CompileRequest["ShaderCompileRequest"]
    CompilerUtil["ShaderCompilerUtil"]
    ComponentType["slang::IComponentType"]
    Layout["ShaderInputLayout"]
    Parser["ShaderInputLayoutParser"]
    RendererUtil["ShaderRendererUtil"]
    Device["rhi::IDevice"]
    App["RenderTestApp"]
    OutputPlan["ShaderOutputPlan"]
    TestContext["TestResourceContext"]

    TestSource --> OptionsParse
    OptionsParse --> Options
    TestSource --> CompileRequest
    CompileRequest --> CompilerUtil
    CompilerUtil --> ComponentType
    TestSource --> Parser
    Parser --> Layout
    Layout --> RendererUtil
    RendererUtil --> Device
    ComponentType --> App
    Layout --> App
    Device --> App
    App --> OutputPlan
    App --> TestContext
```

`Options::parse` is the declared command-line parsing entry point. `ShaderCompilerUtil::Output` holds a Slang program component, while `ShaderCompileRequest` describes source, entry points, specializations, and type conformances. [tools/render-test/options.h:110-115](), [tools/render-test/slang-support.h:152-187](), [tools/render-test/slang-support.h:190-202]()

The input layout has a parser implementation, and the resource helper API accepts the corresponding texture and buffer descriptions together with an `rhi::IDevice`. The visible portion of `render-test-main.cpp` declares `RenderTestApp::update`, a `ShaderOutputPlan`, and a `TestResourceContext`; it does not show enough of the application implementation to document its complete dispatch, execution, or comparison flow. [tools/render-test/shader-input-layout.cpp:80-92](), [tools/render-test/shader-renderer-util.h:15-48](), [tools/render-test/render-test-main.cpp:217-238]()

Sources: [tools/render-test/options.h:110-115](), [tools/render-test/slang-support.h:152-202](), [tools/render-test/shader-input-layout.cpp:80-92](), [tools/render-test/shader-renderer-util.h:15-48](), [tools/render-test/render-test-main.cpp:217-238]()

### From Test Options to RHI Device Types

**Diagram: command-line API names mapped to code entities**

```mermaid
flowchart LR
    RenderApiType["Slang::RenderApiType"]
    ToRenderType["_toRenderType"]
    DeviceType["rhi::DeviceType"]
    Features["Options::renderFeatures"]
    FeatureMap["_getFeatureFromName"]
    RhiFeature["rhi::Feature"]
    CacheOption["Options::cacheRhiDevice"]

    RenderApiType --> ToRenderType
    ToRenderType --> DeviceType
    Features --> FeatureMap
    FeatureMap --> RhiFeature
    CacheOption --> DeviceType
```

The option parser maps render API values to RHI device types: D3D11, D3D12, Vulkan, Metal, CPU/LLVM, CUDA, and WebGPU map to their corresponding RHI device types. [tools/render-test/options.cpp:42-65]()

The `renderFeatures` option stores required feature names, and `render-test-main.cpp` defines `_getFeatureFromName` to map a name to `rhi::Feature`, returning `rhi::Feature::_Count` when no name matches. `Options::cacheRhiDevice` exists as a boolean option and defaults to `false`; the supplied excerpts do not show where it is consumed. [tools/render-test/options.h:81-82](), [tools/render-test/options.h:99-100](), [tools/render-test/render-test-main.cpp:196-213]()

Sources: [tools/render-test/options.cpp:42-65](), [tools/render-test/options.h:81-82](), [tools/render-test/options.h:99-100](), [tools/render-test/render-test-main.cpp:196-213]()

---

## Main Entry Points and Options

### `render-test` Command-Line Interface

`Options::parse` is the command-line parsing function. It initializes downstream-compiler argument handling, strips downstream arguments from the command line, and then processes the remaining arguments. The visible parsing code recognizes shader-type switches including `-compute`, `-graphics`, `-gcompute`, `-rt`, `-mesh`, and `-task`, along with render-feature options. [tools/render-test/options.cpp:67-105](), [tools/render-test/options.cpp:140-191]()

| Option or field | Role |
|---|---|
| `-compute`, `-graphics`, `-gcompute`, `-rt`, `-mesh`, `-task` | Select a `ShaderProgramType` in the parser. [tools/render-test/options.cpp:169-191]() |
| `-render-feature`, `-render-features` | Parse comma-separated names, validate each against the RHI feature-name list, and append recognized names to `Options::renderFeatures`. [tools/render-test/options.cpp:20-40](), [tools/render-test/options.cpp:140-159]() |
| `-o` | Set `Options::outputPath`. [tools/render-test/options.cpp:132-135]() |
| `-profile` | Set `Options::profileName`. [tools/render-test/options.cpp:136-139]() |
| `-use-dxbc` | Set `Options::useDXBC`. [tools/render-test/options.cpp:193-196]() |
| `-skip-spirv-validation` | Set `Options::skipSPIRVValidation`. [tools/render-test/options.cpp:197-200]() |
| `-emit-spirv-directly` | Set `Options::generateSPIRVDirectly`. [tools/render-test/options.cpp:201-204]() |

`Options::ShaderProgramType` documents graphics, compute, graphics-with-compute-output, ray tracing, mesh-plus-fragment, and task-plus-mesh-plus-fragment test modes. [tools/render-test/options.h:33-47]()

Sources: [tools/render-test/options.cpp:20-40](), [tools/render-test/options.cpp:67-105](), [tools/render-test/options.cpp:132-204](), [tools/render-test/options.h:33-47]()

### Compiler Argument Handling

`ShaderCompilerUtil::_compileProgramImpl` forwards the `slang` downstream-argument bucket and reconstructs other downstream buckets as `-X<name>` argument pairs before calling `IGlobalSession::parseCommandLineArguments`. It also rejects parsed command-line targets because the implementation configures targets itself. [tools/render-test/slang-support.cpp:43-118]()

The implementation examines `ReferenceModule` compiler options. Slang and Slang IR artifact paths are collected as referenced Slang modules; DXIL references remain compiler options; other payload types cause failure. [tools/render-test/slang-support.cpp:120-159]()

Sources: [tools/render-test/slang-support.cpp:43-118](), [tools/render-test/slang-support.cpp:120-159]()

---

## Shader Input Layout System

### Data Model

`ShaderInputType` enumerates the value categories used by the input-layout model: `Buffer`, `Texture`, `Sampler`, `CombinedTextureSampler`, `Array`, `UniformData`, `Object`, `Aggregate`, `Specialize`, and `AccelerationStructure`. `ShaderInputLayout::Val` stores the kind and an `isOutput` flag. [tools/render-test/shader-input-layout.h:15-27](), [tools/render-test/shader-input-layout.h:163-177]()

The value classes provide category-specific descriptions:

| Type | Model and relevant fields |
|---|---|
| Texture | `TextureVal` contains an `InputTextureDesc`. The description includes dimension, array length, cube/depth/RW flags, size, mip count, sample count, format, and generated content mode. [tools/render-test/shader-input-layout.h:47-61](), [tools/render-test/shader-input-layout.h:179-188]() |
| Buffer | `BufferVal` contains an `InputBufferDesc`, with storage-buffer type, stride, element count, format, and counter fields. [tools/render-test/shader-input-layout.h:63-80](), [tools/render-test/shader-input-layout.h:208-217]() |
| Uniform data | `DataVal` derives from `DataValBase`; the base stores `bufferData` and `addressRefs`. [tools/render-test/shader-input-layout.h:196-226]() |
| Sampler | `SamplerVal` contains `InputSamplerDesc`, including comparison-sampler and filtering-mode settings. [tools/render-test/shader-input-layout.h:82-86](), [tools/render-test/shader-input-layout.h:228-237]() |
| Combined texture/sampler | `CombinedTextureSamplerVal` groups references to a `TextureVal` and a `SamplerVal`. [tools/render-test/shader-input-layout.h:239-249]() |
| Aggregate | `ParentVal` defines `addField`; `AggVal` stores fields. [tools/render-test/shader-input-layout.h:267-281]() |
| Acceleration structure | `AccelerationStructureVal` represents an acceleration-structure input. [tools/render-test/shader-input-layout.h:251-258]() |

Sources: [tools/render-test/shader-input-layout.h:15-27](), [tools/render-test/shader-input-layout.h:47-86](), [tools/render-test/shader-input-layout.h:163-281]()

### Parsing and Resource Description Options

`ShaderInputLayoutParser` uses `Misc::TokenReader` and holds a pointer to the layout plus a random generator. Its overloads parse options for texture, sampler, combined texture/sampler, and data values. [tools/render-test/shader-input-layout.cpp:80-96](), [tools/render-test/shader-input-layout.cpp:166-227]()

The visible texture-option parser supports depth textures, array length, size, content selection (`zero`, `one`, `chessboard`, or a gradient fallback), multisample counts, mip-map count, and format. Unknown texture options fail; an unrecognized format also fails. [tools/render-test/shader-input-layout.cpp:93-164]()

Sampler options include `depthCompare` and `filteringMode`; `point` selects point filtering, while other parsed values select linear filtering. Combined texture/sampler parsing tries the texture options first and then the sampler options. [tools/render-test/shader-input-layout.cpp:166-207]()

**Diagram: layout value types and parsing code entities**

```mermaid
flowchart TD
    TokenReader["Misc::TokenReader"]
    Parser["ShaderInputLayoutParser"]
    TextureOption["parseOption(TextureVal)"]
    SamplerOption["parseOption(SamplerVal)"]
    DataOption["parseOption(DataValBase)"]
    Layout["ShaderInputLayout"]
    TextureVal["ShaderInputLayout::TextureVal"]
    BufferVal["ShaderInputLayout::BufferVal"]
    SamplerVal["ShaderInputLayout::SamplerVal"]
    Combined["ShaderInputLayout::CombinedTextureSamplerVal"]
    AggVal["ShaderInputLayout::AggVal"]
    DataVal["ShaderInputLayout::DataVal"]

    TokenReader --> Parser
    Parser --> TextureOption
    Parser --> SamplerOption
    Parser --> DataOption
    TextureOption --> TextureVal
    SamplerOption --> SamplerVal
    TextureOption --> Combined
    SamplerOption --> Combined
    DataOption --> BufferVal
    DataOption --> DataVal
    Parser --> Layout
    Layout --> AggVal
```

Sources: [tools/render-test/shader-input-layout.cpp:80-96](), [tools/render-test/shader-input-layout.cpp:93-164](), [tools/render-test/shader-input-layout.cpp:166-227](), [tools/render-test/shader-input-layout.h:163-281]()

### Texture Data and RHI Resource Creation

`TextureData` owns per-slice allocations and records the format, format-element size, texture size, mip levels, and array size. `init` derives the element size from `FormatInfo`; `clearSlices` frees stored slices. [tools/render-test/shader-input-layout.h:88-161]()

`ShaderRendererUtil::generateTexture` generates texture data and passes it to `createTexture`. `createTexture` builds a `TextureDesc`, selects texture type from dimension, array, cube, and multisample settings, configures usage and default state, computes mip levels when needed, and supplies subresource data for non-multisampled textures. Multisampled textures are created as render targets and then cleared. [tools/render-test/shader-renderer-util.cpp:52-61](), [tools/render-test/shader-renderer-util.cpp:63-100](), [tools/render-test/shader-renderer-util.cpp:102-187]()

`createBuffer` constructs a buffer with copy, shader-resource, and unordered-access usages and sets its default state to unordered access. [tools/render-test/shader-renderer-util.cpp:189-211]()

Sources: [tools/render-test/shader-input-layout.h:88-161](), [tools/render-test/shader-renderer-util.cpp:52-100](), [tools/render-test/shader-renderer-util.cpp:102-187](), [tools/render-test/shader-renderer-util.cpp:189-211]()

---

## GFX Unit Test Infrastructure

The `gfx_test` namespace exposes helpers for compiling shader programs and reporting compiler diagnostics. `diagnoseIfNeeded` sends a non-null diagnostics blob to the unit-test reporter as an informational message. [tools/gfx-unit-test/gfx-test-util.cpp:16-27]()

`loadComputeProgram` has overloads accepting either an `IDevice` or an explicit Slang session. Both load a module, find the named entry point, compose and link the module with that entry point, obtain reflection from the linked component type, and create an RHI shader program. [tools/gfx-unit-test/gfx-test-util.cpp:29-70](), [tools/gfx-unit-test/gfx-test-util.cpp:72-112]()

`loadComputeProgramFromSource` hashes the source to create a module name, loads the source as a Slang module, collects its defined entry points, composes the component types, and creates an RHI shader program. The shown function does not call `link` separately. [tools/gfx-unit-test/gfx-test-util.cpp:114-160]()

`loadGraphicsProgram` loads a module and finds the requested vertex and fragment entry points; the supplied excerpt shows that it begins composing these components, but does not show the remainder of the function. [tools/gfx-unit-test/gfx-test-util.cpp:162-188]()

Sources: [tools/gfx-unit-test/gfx-test-util.cpp:16-27](), [tools/gfx-unit-test/gfx-test-util.cpp:29-112](), [tools/gfx-unit-test/gfx-test-util.cpp:114-160](), [tools/gfx-unit-test/gfx-test-util.cpp:162-188]()

### Result Checking and Test Helpers

`compareComputeResult` reads a buffer through `IDevice::readBuffer`, checks the returned byte count, and compares values exactly except for `float` and `double`, which use `compareResultFuzzy` with a tolerance of `0.01f`. [tools/gfx-unit-test/gfx-test-util.h:58-90]()

The texture overload reads a selected layer and mip with `IDevice::readTexture`, uses the returned `SubresourceLayout` pitches to arrange texel data, and compares float results fuzzily and other types exactly. [tools/gfx-unit-test/gfx-test-util.h:101-140]()

`GFX_CHECK_CALL` and `GFX_CHECK_CALL_ABORT` wrap result checks using the unit-test assertion macros. `runTestImpl` checks whether the requested device type is enabled by `UnitTestContext::enabledApis` and ignores the test when that API is disabled; the supplied excerpt ends before the helper’s remaining execution logic. [tools/gfx-unit-test/gfx-test-util.h:11-14](), [tools/gfx-unit-test/gfx-test-util.h:170-206]()

Sources: [tools/gfx-unit-test/gfx-test-util.h:11-14](), [tools/gfx-unit-test/gfx-test-util.h:58-90](), [tools/gfx-unit-test/gfx-test-util.h:101-140](), [tools/gfx-unit-test/gfx-test-util.h:170-206]()

---

## Implementation Details

### Shader Compilation Bridge

`ShaderCompilerUtil::Output::set` stores the supplied `slang::IComponentType` as its Slang program and global scope. `reset` clears the global scope and session references. [tools/render-test/slang-support.cpp:27-41]()

The compile implementation forwards arguments into Slang’s command-line parser and handles compiler options and module references. `ShaderCompileRequest` records source bounds, entry-point names and stages, global and entry-point specialization arguments, and type conformances. [tools/render-test/slang-support.cpp:43-159](), [tools/render-test/slang-support.h:152-187]()

Sources: [tools/render-test/slang-support.cpp:27-41](), [tools/render-test/slang-support.cpp:43-159](), [tools/render-test/slang-support.h:152-187]()

### Resource Generation

`ShaderRendererUtil::generateTexture`, `createTexture`, `createBuffer`, and `clearTexture` form the declared utility interface for generating and creating RHI resources from layout descriptions. The shown implementation of `createTexture` handles texture descriptors, subresource data, multisample clearing, and device creation; the shown `createBuffer` configures buffer usages and creates the buffer. [tools/render-test/shader-renderer-util.h:15-48](), [tools/render-test/shader-renderer-util.cpp:63-187](), [tools/render-test/shader-renderer-util.cpp:189-211]()

Mip sizes are computed by shifting dimensions and clamping each result to at least one. The number of mip levels uses the largest dimension appropriate to the texture type and computes `Log2Floor(maxDimensionSize) + 1`. [tools/render-test/shader-renderer-util.cpp:11-50]()

Sources: [tools/render-test/shader-renderer-util.h:15-48](), [tools/render-test/shader-renderer-util.cpp:11-50](), [tools/render-test/shader-renderer-util.cpp:63-187](), [tools/render-test/shader-renderer-util.cpp:189-211]()

### Debugging and Validation

`CoreToRHIDebugBridge` adapts RHI debug callbacks to Slang debug callbacks. It serializes callback binding and message forwarding with a mutex. `CoreDebugCallback` captures error messages into a string builder, and `getString` returns a copied snapshot while holding the lock. [tools/render-test/slang-support.h:16-50](), [tools/render-test/slang-support.h:97-150]()

`createRetainedCoreToRHIDebugBridge` keeps bridge objects alive in a process-lifetime list. `ScopedCoreDebugCallback` binds the per-test callback for its scope and clears it on destruction, so a later callback through a retained bridge does not keep the per-test callback pointer. [tools/render-test/slang-support.h:52-95]()

The Windows-specific `isWindowsDeveloperModeEnabled` checks several registry locations and prints guidance when it does not detect developer mode. The visible code comments state that developer mode is required for D3D12 experimental features. [tools/render-test/render-test-main.cpp:40-75](), [tools/render-test/render-test-main.cpp:86-152]()

Sources: [tools/render-test/slang-support.h:16-50](), [tools/render-test/slang-support.h:52-95](), [tools/render-test/slang-support.h:97-150](), [tools/render-test/render-test-main.cpp:40-75](), [tools/render-test/render-test-main.cpp:86-152]()

### Device Caching

`Options::cacheRhiDevice` is a boolean option documented as controlling RHI device caching, with a default of `false` in `render-test`. `render-test-main.cpp` includes `slang-test-device-cache.h`, which establishes that the tool is wired to the device-cache component at the include level. The supplied file contents do not include the cache implementation or its call sites, so cache keys, lifetime rules, acquisition behavior, and debug-callback rebinding cannot be specified here. [tools/render-test/options.h:99-100](), [tools/render-test/render-test-main.cpp:12-16]()

Sources: [tools/render-test/options.h:99-100](), [tools/render-test/render-test-main.cpp:12-16]()

---

## Key Entities Reference

| Class or function | Role |
|---|---|
| `RenderTestApp` | Application class declaring `update`; the supplied excerpt does not show its implementation. [tools/render-test/render-test-main.cpp:235-238]() |
| `Options` | Holds render-test mode, device, compiler, feature, and cache settings; provides `parse`. [tools/render-test/options.h:22-115]() |
| `ShaderInputLayout` | Declares value classes for resources and aggregate input descriptions. [tools/render-test/shader-input-layout.h:163-281]() |
| `ShaderInputLayoutParser` | Parses layout options using `Misc::TokenReader`. [tools/render-test/shader-input-layout.cpp:80-92]() |
| `ShaderRendererUtil` | Declares helpers for texture generation, texture/buffer creation, and texture clearing. [tools/render-test/shader-renderer-util.h:15-48]() |
| `ShaderCompilerUtil` | Compilation bridge; its output associates an `IComponentType` with Slang global scope. [tools/render-test/slang-support.cpp:27-41]() |
| `CoreToRHIDebugBridge` | Forwards RHI debug messages to the core callback under a mutex. [tools/render-test/slang-support.h:16-50]() |
| `loadComputeProgram` | Loads, composes, links, reflects, and creates a compute shader program. [tools/gfx-unit-test/gfx-test-util.cpp:29-70]() |
| `compareComputeResult` | Reads buffers or textures and compares GPU output with expected values. [tools/gfx-unit-test/gfx-test-util.h:76-140]() |
| `runTestImpl` | Checks API enablement before proceeding with a device-specific test. [tools/gfx-unit-test/gfx-test-util.h:195-206]() |

Sources: [tools/render-test/render-test-main.cpp:235-238](), [tools/render-test/options.h:22-115](), [tools/render-test/shader-input-layout.h:163-281](), [tools/render-test/shader-input-layout.cpp:80-92](), [tools/render-test/shader-renderer-util.h:15-48](), [tools/render-test/slang-support.cpp:27-41](), [tools/render-test/slang-support.h:16-50](), [tools/gfx-unit-test/gfx-test-util.cpp:29-70](), [tools/gfx-unit-test/gfx-test-util.h:76-140](), [tools/gfx-unit-test/gfx-test-util.h:195-206]()

---

# Page: Test Server & Isolation

# Test Server & Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/compiler-core/slang-json-native.cpp](source/compiler-core/slang-json-native.cpp)
- [source/compiler-core/slang-json-native.h](source/compiler-core/slang-json-native.h)
- [source/compiler-core/slang-json-rpc-connection.cpp](source/compiler-core/slang-json-rpc-connection.cpp)
- [source/compiler-core/slang-json-rpc-connection.h](source/compiler-core/slang-json-rpc-connection.h)
- [source/compiler-core/slang-json-rpc.cpp](source/compiler-core/slang-json-rpc.cpp)
- [source/compiler-core/slang-json-rpc.h](source/compiler-core/slang-json-rpc.h)
- [source/compiler-core/slang-test-server-protocol.cpp](source/compiler-core/slang-test-server-protocol.cpp)
- [source/compiler-core/slang-test-server-protocol.h](source/compiler-core/slang-test-server-protocol.h)
- [source/core/slang-http.cpp](source/core/slang-http.cpp)
- [source/core/slang-http.h](source/core/slang-http.h)
- [source/core/slang-io.cpp](source/core/slang-io.cpp)
- [source/core/slang-io.h](source/core/slang-io.h)
- [source/core/slang-persistent-cache.cpp](source/core/slang-persistent-cache.cpp)
- [source/core/slang-process-util.cpp](source/core/slang-process-util.cpp)
- [source/core/slang-process-util.h](source/core/slang-process-util.h)
- [source/core/slang-process.h](source/core/slang-process.h)
- [source/core/slang-rtti-info.cpp](source/core/slang-rtti-info.cpp)
- [source/core/slang-rtti-info.h](source/core/slang-rtti-info.h)
- [source/core/slang-rtti-util.cpp](source/core/slang-rtti-util.cpp)
- [source/core/slang-rtti-util.h](source/core/slang-rtti-util.h)
- [source/core/slang-stream.cpp](source/core/slang-stream.cpp)
- [source/core/slang-stream.h](source/core/slang-stream.h)
- [source/core/slang-text-io.cpp](source/core/slang-text-io.cpp)
- [source/core/unix/slang-unix-process.cpp](source/core/unix/slang-unix-process.cpp)
- [source/core/windows/slang-win-process.cpp](source/core/windows/slang-win-process.cpp)
- [tests/bugs/gh-3086.slang](tests/bugs/gh-3086.slang)
- [tools/gfx-unit-test/shader-cache-specialization.slang](tools/gfx-unit-test/shader-cache-specialization.slang)
- [tools/slang-test/options.cpp](tools/slang-test/options.cpp)
- [tools/slang-test/options.h](tools/slang-test/options.h)
- [tools/slang-test/slang-test-main.cpp](tools/slang-test/slang-test-main.cpp)
- [tools/slang-test/test-context.cpp](tools/slang-test/test-context.cpp)
- [tools/slang-test/test-context.h](tools/slang-test/test-context.h)
- [tools/slang-test/test-reporter.cpp](tools/slang-test/test-reporter.cpp)
- [tools/slang-test/test-reporter.h](tools/slang-test/test-reporter.h)
- [tools/slang-unit-test/unit-test-io.cpp](tools/slang-unit-test/unit-test-io.cpp)
- [tools/slang-unit-test/unit-test-json-native.cpp](tools/slang-unit-test/unit-test-json-native.cpp)
- [tools/slang-unit-test/unit-test-lock-file.cpp](tools/slang-unit-test/unit-test-lock-file.cpp)
- [tools/slang-unit-test/unit-test-persistent-cache.cpp](tools/slang-unit-test/unit-test-persistent-cache.cpp)
- [tools/slang-unit-test/unit-test-process.cpp](tools/slang-unit-test/unit-test-process.cpp)
- [tools/slang-unit-test/unit-test-stdin-compile.cpp](tools/slang-unit-test/unit-test-stdin-compile.cpp)
- [tools/slang-unit-test/unit-test-test-server-loss.cpp](tools/slang-unit-test/unit-test-test-server-loss.cpp)
- [tools/test-process/test-process-main.cpp](tools/test-process/test-process-main.cpp)
- [tools/test-server/test-server-main.cpp](tools/test-server/test-server-main.cpp)
- [tools/unit-test/slang-unit-test.cpp](tools/unit-test/slang-unit-test.cpp)
- [tools/unit-test/slang-unit-test.h](tools/unit-test/slang-unit-test.h)

</details>



## Purpose and Scope

This page describes how `slang-test` selects test execution modes, how `TestContext` represents per-thread RPC state, and what the available server and process declarations establish about isolation. It focuses on the JSON-RPC test-server boundary, parallel test configuration, process lifetime, and unit-test module loading. [tools/slang-test/options.h:38-45](), [tools/slang-test/test-context.h:131-155](), [tools/test-server/test-server-main.cpp:166-201]()

Sources: [tools/slang-test/options.h:38-45](), [tools/slang-test/test-context.h:131-155](), [tools/test-server/test-server-main.cpp:166-201]()

---

## Isolation Levels

The runner represents execution choices with `SpawnType`. The enum distinguishes in-process shared-library execution, external executables, a test server, and a separate test server for each test. `Default` is resolved contextually; the enum documentation notes that CI may use a test server. [tools/slang-test/options.h:38-45]()

| `SpawnType` | Meaning recorded in the enum |
|---|---|
| `Default` | Context-dependent choice; typically shared-library execution, with test-server use possible in CI. [tools/slang-test/options.h:38-45]() |
| `UseExe` | Run tests using an executable, such as `slangc`. [tools/slang-test/options.h:38-45]() |
| `UseSharedLibrary` | Run in-process using a shared library; the enum warns that a crash can take down the runner. [tools/slang-test/options.h:38-45]() |
| `UseTestServer` | Use a test server to isolate testing. [tools/slang-test/options.h:38-45]() |
| `UseFullyIsolatedTestServer` | Use a server for each test; the enum notes this is slow. [tools/slang-test/options.h:38-45]() |

### Spawn Type Selection

`Options::defaultSpawnType` begins as `SpawnType::Default`. `TestContext::getFinalSpawnType(SpawnType)` is the declared interface for resolving a requested spawn type, including environment-sensitive handling of `Default`. [tools/slang-test/options.h:99-102](), [tools/slang-test/test-context.h:142-148]()

The command-line help exposes `-use-shared-library`, `-use-test-server`, and `-use-fully-isolated-test-server`. It also exposes `-server-count <n>`, whose documented default is one server. These options describe available controls; the displayed source does not include the parsing-to-runtime call path that applies them. [tools/slang-test/options.cpp:89-100]()

Sources: [tools/slang-test/options.h:38-45](), [tools/slang-test/options.h:99-102](), [tools/slang-test/test-context.h:142-148](), [tools/slang-test/options.cpp:89-100]()

### Execution Mode and Code Entities

This diagram maps the user-facing mode names to the enum and runner interfaces that represent them. It shows declared relationships, not an unshown dispatch implementation. [tools/slang-test/options.cpp:89-100](), [tools/slang-test/options.h:38-45](), [tools/slang-test/test-context.h:142-155]()

#### Spawn Mode Names and Runner Entities

```mermaid
flowchart LR
    UserOptions["-use-shared-library"]
    TestServerOption["-use-test-server"]
    IsolatedOption["-use-fully-isolated-test-server"]
    ServerCountOption["-server-count"]
    SpawnTypeEnum["SpawnType"]
    SharedLibrary["UseSharedLibrary"]
    ServerMode["UseTestServer"]
    IsolatedMode["UseFullyIsolatedTestServer"]
    DefaultMode["Default"]
    Resolver["TestContext::getFinalSpawnType"]
    ConnectionAccessor["TestContext::getOrCreateJSONRPCConnection"]
    ConnectionDestroyer["TestContext::destroyRPCConnection"]

    UserOptions --> SharedLibrary
    TestServerOption --> ServerMode
    IsolatedOption --> IsolatedMode
    ServerCountOption --> SpawnTypeEnum
    SpawnTypeEnum --> SharedLibrary
    SpawnTypeEnum --> ServerMode
    SpawnTypeEnum --> IsolatedMode
    SpawnTypeEnum --> DefaultMode
    DefaultMode --> Resolver
    Resolver --> ConnectionAccessor
    ConnectionAccessor --> ConnectionDestroyer
```

Sources: [tools/slang-test/options.cpp:89-100](), [tools/slang-test/options.h:38-45](), [tools/slang-test/test-context.h:142-155]()

---

## Test Server Architecture

`tools/test-server/test-server-main.cpp` declares `TestServer` with an `execute()` entry point, helpers for loading shared libraries and unit-test modules, and separate protected methods for executing a single RPC operation, a unit test, or a tool. Its state includes an on-demand `slang::IGlobalSession` and a map from names to shared-library objects. [tools/test-server/test-server-main.cpp:166-201]()

`TestContext` includes the JSON-RPC connection interface and declares `getOrCreateJSONRPCConnection()` and `destroyRPCConnection()`. Its per-thread state includes connection slots and request ordinals, sized by `setMaxTestRunnerThreadCount()`. [tools/slang-test/test-context.h:6-9](), [tools/slang-test/test-context.h:131-155](), [tools/slang-test/test-context.cpp:64-82]()

### Server and Runner Entities

This diagram connects the runner’s concrete context methods to the server’s declared execution and loading entities. The available server excerpt establishes these interfaces and state members, but does not show the full RPC dispatch implementation. [tools/slang-test/test-context.h:131-155](), [tools/test-server/test-server-main.cpp:166-201]()

#### Test Server Code Map

```mermaid
flowchart LR
    Runner["slang-test"]
    Context["TestContext"]
    ThreadSlots["m_jsonRpcConnections"]
    RPCConnection["JSONRPCConnection"]
    GetConnection["getOrCreateJSONRPCConnection"]
    DestroyConnection["destroyRPCConnection"]
    ServerProcess["test-server"]
    ServerClass["TestServer"]
    Execute["TestServer::execute"]
    Single["TestServer::_executeSingle"]
    UnitTest["TestServer::_executeUnitTest"]
    Tool["TestServer::_executeTool"]
    ModuleLoader["TestServer::getUnitTestModule"]
    ToolLoader["TestServer::getToolFunction"]
    LibraryLoader["TestServer::loadSharedLibrary"]
    Session["m_session"]
    LibraryMap["m_sharedLibraryMap"]

    Runner --> Context
    Context --> ThreadSlots
    Context --> GetConnection
    GetConnection --> RPCConnection
    RPCConnection --> ServerProcess
    ServerProcess --> ServerClass
    ServerClass --> Execute
    Execute --> Single
    Single --> UnitTest
    Single --> Tool
    UnitTest --> ModuleLoader
    Tool --> ToolLoader
    ModuleLoader --> LibraryLoader
    ToolLoader --> LibraryLoader
    ServerClass --> Session
    ServerClass --> LibraryMap
    DestroyConnection --> Context
```

Sources: [tools/slang-test/test-context.h:131-155](), [tools/test-server/test-server-main.cpp:166-201]()

### Unit-Test and Tool Loading Interfaces

The server declares `getUnitTestModule(const String&, DiagnosticSink*)`, returning an `IUnitTestModule*` or null when a module is not found. It separately declares `getToolFunction(const String&, DiagnosticSink*)`, which returns an `InnerMainFunc` or null on failure. Both interfaces coexist with `loadSharedLibrary`, which returns an `ISlangSharedLibrary*` or null. [tools/test-server/test-server-main.cpp:173-183]()

The available declarations establish that unit-test modules and tool entry points are server responsibilities. They do not show whether or how a particular unit-test binary is statically linked, nor the build configuration that would select static linkage. [tools/test-server/test-server-main.cpp:173-183]()

Sources: [tools/test-server/test-server-main.cpp:173-183]()

---

## JSON-RPC Communication Protocol

`TestContext` includes `slang-json-rpc-connection.h` and exposes connection access and destruction methods. The test-server source also includes `slang-test-server-protocol.h`; these establish the RPC and server-protocol dependencies at the component boundary. The supplied excerpts do not show the wire framing, method names, request serialization, or response handling, so those details are not specified here. [tools/slang-test/test-context.h:6-9](), [tools/slang-test/test-context.h:153-155](), [tools/test-server/test-server-main.cpp:3-4]()

| Entity | Evidence in the available source |
|---|---|
| `JSONRPCConnection` | Included by `TestContext`’s header; the context declares methods to get/create and destroy a connection. [tools/slang-test/test-context.h:6-9](), [tools/slang-test/test-context.h:153-155]() |
| `slang-test-server-protocol.h` | Included by the test-server entry-point source. [tools/test-server/test-server-main.cpp:3-4]() |
| `TestServer::execute()` | Declared as the server execution entry point. [tools/test-server/test-server-main.cpp:185-186]() |
| `TestServer::_executeSingle()`, `_executeUnitTest()`, `_executeTool()` | Declared server execution helpers. [tools/test-server/test-server-main.cpp:191-195]() |

Sources: [tools/slang-test/test-context.h:6-9](), [tools/slang-test/test-context.h:153-155](), [tools/test-server/test-server-main.cpp:3-4](), [tools/test-server/test-server-main.cpp:185-195]()

---

## Connection Management

### Thread-Indexed State and Timeouts

`test-context.cpp` defines `slangTestThreadIndex` as a `thread_local` integer. `TestContext::setMaxTestRunnerThreadCount()` sizes the per-thread JSON-RPC connection, request-ordinal, requirements, and reporter arrays. It initializes request ordinals to zero and requirements and reporter entries to null. [tools/slang-test/test-context.cpp:15-16](), [tools/slang-test/test-context.cpp:64-82]()

The same thread index selects the active requirements and reporter in `setTestRequirements()`, `getTestRequirements()`, `setTestReporter()`, and `getTestReporter()`. [tools/slang-test/test-context.cpp:84-102]()

The constructor can set longer connection timeouts for ARM debug builds and Windows debug builds. It also reads `SLANG_TEST_RPC_TIMEOUT_MS`; a parsed positive value no greater than 24 hours replaces the configured timeout, while invalid values produce a warning and are ignored. [tools/slang-test/test-context.cpp:17-21](), [tools/slang-test/test-context.cpp:23-57]()

Sources: [tools/slang-test/test-context.cpp:15-21](), [tools/slang-test/test-context.cpp:23-57](), [tools/slang-test/test-context.cpp:64-102]()

### Request Ordinals and Server Age

`TestContext` declares `advanceRPCRequestOrdinal()`. Its documentation describes the ordinal as the number of requests handled by the current server process for that thread, reset when the connection is recreated. It is intended to help distinguish repeated server deaths at a similar request age from deaths at scattered ordinals. [tools/slang-test/test-context.h:131-140]()

Sources: [tools/slang-test/test-context.h:131-140]()

### Connection Lifecycle Boundary

The visible declarations identify `getOrCreateJSONRPCConnection()` and `destroyRPCConnection()` as the connection lifecycle operations and document that a timeout destroys and recreates the connection. The implementation of these operations and the call sites that trigger reconnection are not included in the available source excerpt. [tools/slang-test/test-context.h:153-155](), [tools/slang-test/test-context.h:176-178]()

Sources: [tools/slang-test/test-context.h:153-155](), [tools/slang-test/test-context.h:176-178]()

---

## Test Execution Flow

### Server Dispatch Interfaces

`TestServer` declares three execution helpers: `_executeSingle()`, `_executeUnitTest(const JSONRPCCall&)`, and `_executeTool(const JSONRPCCall&)`. The declaration indicates separate server paths for a single operation, a unit-test call, and a tool call; the provided excerpt does not show the bodies or the exact RPC method names. [tools/test-server/test-server-main.cpp:191-195]()

#### Test Server Dispatch Surface

```mermaid
flowchart LR
    RPCInput["JSONRPCCall"]
    Execute["TestServer::execute"]
    Single["TestServer::_executeSingle"]
    UnitCall["TestServer::_executeUnitTest"]
    ToolCall["TestServer::_executeTool"]
    UnitModule["TestServer::getUnitTestModule"]
    ToolFunction["TestServer::getToolFunction"]
    SharedLibrary["TestServer::loadSharedLibrary"]
    UnitModuleInterface["IUnitTestModule"]
    EntryPoint["InnerMainFunc"]

    RPCInput --> Execute
    Execute --> Single
    Single --> UnitCall
    Single --> ToolCall
    UnitCall --> UnitModule
    UnitModule --> SharedLibrary
    UnitModule --> UnitModuleInterface
    ToolCall --> ToolFunction
    ToolFunction --> SharedLibrary
    ToolFunction --> EntryPoint
```

Sources: [tools/test-server/test-server-main.cpp:166-195]()

### Test Context Support for Tool Loading

`TestContext::getInnerMainFunc()` is declared as the runner-side interface for obtaining a tool’s `InnerMainFunc`; `setInnerMainFunc()` provides a way to register such a function. The visible implementation first checks `m_sharedLibTools` for a cached entry, then constructs a `name + "-tool"` platform library filename and looks up `innerMain` and `cleanDeviceCache` symbols after loading. [tools/slang-test/test-context.h:101-107](), [tools/slang-test/test-context.cpp:147-178]()

Sources: [tools/slang-test/test-context.h:101-107](), [tools/slang-test/test-context.cpp:147-178]()

---

## Process & Stream Abstractions

The Unix process implementation shown here is `UnixProcess`, a `Process` subclass that stores a PID and process streams. Its termination-state update uses `waitpid`; normal exit status and signal termination are recorded separately. [source/core/unix/slang-unix-process.cpp:29-46](), [source/core/unix/slang-unix-process.cpp:111-142]()

`isTerminated()` performs a non-blocking update. `waitForTermination()` supports an unbounded wait for negative timeouts and bounded polling for non-negative timeouts. `terminate()` sends `SIGTERM`; `kill()` sends `SIGKILL`, waits for the child, and marks the process terminated. [source/core/unix/slang-unix-process.cpp:144-217]()

`UnixPipeStream` wraps a file descriptor with read/write access, ownership, and closed-state fields. Its interface provides read, write, close, and flush operations; the excerpt documents the access model and stream state but does not show how the RPC connection binds these streams. [source/core/unix/slang-unix-process.cpp:48-95]()

Sources: [source/core/unix/slang-unix-process.cpp:29-46](), [source/core/unix/slang-unix-process.cpp:48-95](), [source/core/unix/slang-unix-process.cpp:111-217]()

### Windows Parent Monitoring

On Windows, the test-server source defines a parent-monitor thread. `_startParentMonitor()` opens a synchronization handle to the parent process, creates the monitor thread, and signals an optional ready event. The thread waits for the parent process; when the parent exits, it terminates the test-server process to promptly release DLL handles. If the parent handle or monitor thread cannot be created, the server terminates with the monitor-failure exit code. [tools/test-server/test-server-main.cpp:41-61](), [tools/test-server/test-server-main.cpp:63-100]()

#### Windows Parent Monitor Sequence

```mermaid
sequenceDiagram
    participant Runner as "slang-test"
    participant Server as "test-server"
    participant Monitor as "_parentMonitorThreadProc"

    Runner->>Server: "Launch with -parent-pid"
    Server->>Server: "_startParentMonitorFromArgs"
    Server->>Server: "_startParentMonitor"
    Server->>Monitor: "CreateThread"
    Monitor->>Monitor: "WaitForSingleObject(parentProcess, INFINITE)"
    Runner-->>Monitor: "Parent process exits"
    Monitor->>Server: "TerminateProcess(GetCurrentProcess(), 0)"
```

Sources: [tools/test-server/test-server-main.cpp:41-61](), [tools/test-server/test-server-main.cpp:63-100](), [tools/test-server/test-server-main.cpp:102-141]()

---

## Parallel Test Running

`Options` stores `serverCount`, documented as the maximum number of test servers to run, with a default of one. The command-line help exposes `-server-count <n>`. [tools/slang-test/options.h:134-135](), [tools/slang-test/options.cpp:89-90]()

`TestContext::setMaxTestRunnerThreadCount()` provisions arrays indexed by the thread-local `slangTestThreadIndex`, including the JSON-RPC connections and per-thread reporters. This establishes per-thread state allocation for parallel test runners. The supplied excerpts do not show the scheduler, worker creation, or how `serverCount` is converted into a thread count. [tools/slang-test/test-context.cpp:15-16](), [tools/slang-test/test-context.cpp:59-82]()

`TestReporter::init()` deep-copies the expected-failure list. Its implementation comments explain that this avoids sharing reference-counted string representations across threads because the reference count is not atomic. [tools/slang-test/test-reporter.cpp:105-123]()

Sources: [tools/slang-test/options.h:134-135](), [tools/slang-test/options.cpp:89-90](), [tools/slang-test/test-context.cpp:15-16](), [tools/slang-test/test-context.cpp:59-82](), [tools/slang-test/test-reporter.cpp:105-123]()

---

## Static-Linked Unit Tests

The test-server source includes the unit-test interface and declares `getUnitTestModule()`, which returns an `IUnitTestModule*` or null when the requested module is not found. It also declares `_executeUnitTest(const JSONRPCCall&)` as a unit-test execution path. [tools/test-server/test-server-main.cpp:18](), [tools/test-server/test-server-main.cpp:179-180](), [tools/test-server/test-server-main.cpp:191-195]()

These declarations establish the server’s unit-test module interface, but the provided source excerpts do not show static registration, linker configuration, or a static-linked unit-test dispatch mechanism. Static linkage details therefore cannot be stated from the available code. [tools/test-server/test-server-main.cpp:179-195]()

Sources: [tools/test-server/test-server-main.cpp:18](), [tools/test-server/test-server-main.cpp:179-195]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cmake-options-matrix.json](.github/cmake-options-matrix.json)
- [.github/workflows/cmake-options.yml](.github/workflows/cmake-options.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [cmake/CompilerFlags.cmake](cmake/CompilerFlags.cmake)
- [cmake/SlangTarget.cmake](cmake/SlangTarget.cmake)
- [docs/building.md](docs/building.md)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [source/core/slang-platform.cpp](source/core/slang-platform.cpp)
- [source/core/slang-platform.h](source/core/slang-platform.h)
- [source/slang-glslang/CMakeLists.txt](source/slang-glslang/CMakeLists.txt)
- [source/slang/CMakeLists.txt](source/slang/CMakeLists.txt)
- [source/slang/slang-mimalloc.cpp](source/slang/slang-mimalloc.cpp)
- [source/standard-modules/CMakeLists.txt](source/standard-modules/CMakeLists.txt)
- [source/standard-modules/README.md](source/standard-modules/README.md)
- [source/standard-modules/functional/CMakeLists.txt](source/standard-modules/functional/CMakeLists.txt)
- [source/standard-modules/functional/functional.slang](source/standard-modules/functional/functional.slang)
- [source/standard-modules/slang-standard-module-config.h.in](source/standard-modules/slang-standard-module-config.h.in)
- [tests/functional/codegen.slang](tests/functional/codegen.slang)
- [tests/functional/experimental-feature-required.slang](tests/functional/experimental-feature-required.slang)
- [tests/functional/import-required.slang](tests/functional/import-required.slang)
- [tests/functional/numerics-interoperability.slang](tests/functional/numerics-interoperability.slang)
- [tests/functional/runtime-values.slang](tests/functional/runtime-values.slang)
- [tests/functional/unsized-array.slang](tests/functional/unsized-array.slang)
- [tests/spvdb/CMakeLists.txt](tests/spvdb/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/slang-unit-test/unit-test-unclosable-shared-library.cpp](tools/slang-unit-test/unit-test-unclosable-shared-library.cpp)

</details>



## Purpose and Scope

This page describes how Slang’s CMake build is configured and organized: top-level options and policies, the `slang_add_target` helper, presets, dependency setup, generator targets, and cross-compilation workflows. It focuses on the CMake implementation and the documented build workflows rather than the internals of the compiler targets themselves. [CMakeLists.txt:1-82](), [cmake/SlangTarget.cmake:1-105](), [docs/building.md:1-15]()

Sources: [CMakeLists.txt:1-82](), [cmake/SlangTarget.cmake:1-105](), [docs/building.md:1-15]()

## Build System Architecture & Target Definitions

The root `CMakeLists.txt` establishes the project and version, configures global CMake policies and build settings, enables C and C++, includes CMake helper modules, and declares project options. It sets `CMAKE_EXPORT_COMPILE_COMMANDS` for compiler-database output, enables IDE target folders, and sets relocatable build-tree RPATH behavior. [CMakeLists.txt:1-82]()

The build’s declared CMake minimum is 3.22. The building guide recommends CMake 3.26 while noting that 3.22 works; the preset file declares a minimum of 3.25 for its preset schema and configuration. [CMakeLists.txt:1-1](), [docs/building.md:8-15](), [CMakePresets.json:1-7]()

The root adds `cmake/` to `CMAKE_MODULE_PATH`, obtains numeric and full version strings through `get_git_version()`, and uses those values in `project(slang ...)` and `PROJECT_VERSION`. It then includes helpers including `CompilerFlags`, `LLVM`, `SlangTarget`, and `AutoOption`. [CMakeLists.txt:3-10](), [CMakeLists.txt:16-17](), [CMakeLists.txt:64-81]()

### Build System Component Hierarchy

The diagram maps build concepts to CMake entities shown in the supplied files. The root configuration includes the target helper and establishes options; `tools/CMakeLists.txt` defines generator targets; and `source/slang/CMakeLists.txt` attaches generator-driven outputs to build targets. [CMakeLists.txt:64-81](), [tools/CMakeLists.txt:8-57](), [source/slang/CMakeLists.txt:30-66]()

Title: "CMake Configuration and Target Entities"

```mermaid
graph TB
    Root["CMakeLists.txt"]
    Modules["cmake modules"]
    TargetHelper["cmake/SlangTarget.cmake<br/>slang_add_target"]
    FlagsHelper["cmake/CompilerFlags.cmake"]
    ExternalConfig["external/CMakeLists.txt"]
    ToolsConfig["tools/CMakeLists.txt"]
    SourceSlangConfig["source/slang/CMakeLists.txt"]
    Generator["generator(dir)"]
    AllGenerators["all-generators"]
    Fiddle["slang-fiddle"]
    Capability["slang-capability-generator"]
    FiddleOutput["slang-fiddle-output"]
    CapabilityTargets["slang-capability-defs<br/>slang-capability-lookup"]

    Root --> Modules
    Root --> ExternalConfig
    Modules --> TargetHelper
    Modules --> FlagsHelper
    ToolsConfig --> Generator
    Generator --> AllGenerators
    Generator --> Fiddle
    Generator --> Capability
    SourceSlangConfig --> FiddleOutput
    SourceSlangConfig --> CapabilityTargets
    Fiddle --> FiddleOutput
    Capability --> CapabilityTargets
```

Sources: [CMakeLists.txt:64-81](), [tools/CMakeLists.txt:8-57](), [source/slang/CMakeLists.txt:30-66](), [source/slang/CMakeLists.txt:104-154]()

## Configuration Options & Option Matrices

The root configuration combines `auto_option()`, `advanced_option()`, and ordinary `option()` declarations. `auto_option()` is used for optional integrations such as CUDA, OptiX, NVAPI, Xlib, and Aftermath; Xlib is only considered on Linux and is set off on other platforms. Other options directly control build features, validation, instrumentation, and generated-module embedding. [CMakeLists.txt:87-147](), [CMakeLists.txt:149-211]()

Sanitizer configuration is checked during configure. Enabling both `SLANG_ENABLE_ASAN` and `SLANG_ENABLE_TSAN` causes a fatal configuration error, as does enabling TSan on Windows. [CMakeLists.txt:166-190]()

The options matrix in `.github/cmake-options-matrix.json` enumerates options for automated configuration coverage. Some entries add companion CMake flags—for example, testing `SLANG_ENABLE_SLANGC` with GFX disabled, or testing OptiX with CUDA enabled—and some entries specify platform or container constraints. The matrix is a test inventory, not a complete declaration of option defaults. [.github/cmake-options-matrix.json:1-116]()

| Option or option group | Configuration behavior or relationship |
|---|---|
| `SLANG_ENABLE_CUDA`, `SLANG_ENABLE_OPTIX`, `SLANG_ENABLE_NVAPI`, `SLANG_ENABLE_AFTERMATH` | Optional integrations declared using `auto_option()`; OptiX is documented as requiring CUDA. [CMakeLists.txt:87-116](). |
| `SLANG_ENABLE_XLIB` | Uses `auto_option()` on Linux; set to `OFF` otherwise. [CMakeLists.txt:117-125](). |
| `SLANG_ENABLE_DX_ON_VK`, `SLANG_ENABLE_SLANG_RHI` | Advanced options; `SLANG_ENABLE_DX_ON_VK` defaults off and `SLANG_ENABLE_SLANG_RHI` defaults on. [CMakeLists.txt:131-136](). |
| `SLANG_EMBED_CORE_MODULE_SOURCE`, `SLANG_EMBED_CORE_MODULE` | Both default to `ON`; control embedding of core module source and the embedded core module. [CMakeLists.txt:138-147](). |
| `SLANG_ENABLE_DXIL` | Defaults to `ON`. [CMakeLists.txt:149-149](). |
| `SLANG_ENABLE_VALIDATION_IR`, `SLANG_ENABLE_VALIDATION_VM_BYTECODE`, `SLANG_ENABLE_VALIDATION_FOSSIL`, `SLANG_ENABLE_IR_BREAK_ALLOC` | Configure IR, VM bytecode, fossil deserialization, and IR-allocation validation or debugging behavior; VM bytecode validation defaults on. [CMakeLists.txt:151-157](). |
| `SLANG_ENABLE_ASAN`, `SLANG_ENABLE_TSAN` | Configure sanitizer instrumentation; mutually exclusive, and TSan is rejected on Windows. [CMakeLists.txt:166-190](). |
| `SLANG_ENABLE_COVERAGE`, `SLANG_ENABLE_TIME_TRACE`, `SLANG_ENABLE_PCH` | Configure coverage, Clang time-trace profiling, and precompiled headers; PCH defaults on. [CMakeLists.txt:191-196](). |
| `SLANG_ENABLE_GFX`, `SLANG_ENABLE_SLANGD`, `SLANG_ENABLE_SLANGC` | Configure GFX, language-server, and standalone-compiler targets; each defaults on in the shown declarations. [CMakeLists.txt:209-211](). |
| Matrix-only examples: `SLANG_ENABLE_TESTS`, `SLANG_ENABLE_EXAMPLES`, `SLANG_ENABLE_SLANGI`, `SLANG_ENABLE_RECORD_REPLAY` | The matrix includes these in option-coverage configurations, sometimes with companion flags. [.github/cmake-options-matrix.json:17-34](). |

Sources: [CMakeLists.txt:84-211](), [.github/cmake-options-matrix.json:1-116]()

## Custom Target Declaration: `slang_add_target`

`slang_add_target(dir, type, ...)`, defined in `cmake/SlangTarget.cmake`, provides a declarative wrapper around CMake executable and library creation. It parses arguments for target naming, source selection, compilation settings, dependencies, include directories, installation, and IDE folder placement. Unknown arguments and keywords missing values produce configure-time errors. [cmake/SlangTarget.cmake:6-124]()

The helper determines the target name from `TARGET_NAME` when supplied; otherwise, it uses the last component of the source directory. Source selection can be suppressed with `NO_SOURCE`, provided explicitly with `EXPLICIT_SOURCE`, or collected using `slang_glob_sources()`. Additional source directories are globbed through `EXTRA_SOURCE_DIRS`. [cmake/SlangTarget.cmake:126-147]()

The shown implementation accepts `EXECUTABLE`, `LIBRARY`, and the library types `STATIC`, `SHARED`, `OBJECT`, `MODULE`, and `ALIAS`. Unsupported types are reported as errors. Release and RelWithDebInfo interprocedural optimization is enabled when `SLANG_ENABLE_RELEASE_LTO` is set. [cmake/SlangTarget.cmake:149-182]()

### Implementation Flow of `slang_add_target`

This diagram follows the shown function flow from argument parsing through source selection and target creation. It deliberately stops at the implementation shown in the supplied excerpt; later target-configuration steps are not inferred here. [cmake/SlangTarget.cmake:6-7](), [cmake/SlangTarget.cmake:102-124](), [cmake/SlangTarget.cmake:126-182]()

Title: "`slang_add_target` Source and Creation Flow"

```mermaid
flowchart TD
    Call["slang_add_target(dir type ...)"]
    Parse["cmake_parse_arguments"]
    Check["Check unparsed arguments<br/>and missing keyword values"]
    Name["Resolve target name<br/>TARGET_NAME or directory name"]
    Select["Choose sources"]
    NoSource["NO_SOURCE"]
    Explicit["EXPLICIT_SOURCE"]
    Glob["slang_glob_sources(dir)"]
    Extra["slang_glob_sources(EXTRA_SOURCE_DIRS)"]
    Create["Create executable or library"]
    LTO["Set release LTO properties<br/>when SLANG_ENABLE_RELEASE_LTO"]

    Call --> Parse
    Parse --> Check
    Check --> Name
    Name --> Select
    Select --> NoSource
    Select --> Explicit
    Select --> Glob
    NoSource --> Extra
    Explicit --> Extra
    Glob --> Extra
    Extra --> Create
    Create --> LTO
```

Sources: [cmake/SlangTarget.cmake:6-7](), [cmake/SlangTarget.cmake:102-147](), [cmake/SlangTarget.cmake:149-182]()

### Key Parameters

- `dir` and `type` are the first two function arguments. The directory provides the default target name and, unless source selection is overridden, the source-globbing location. [cmake/SlangTarget.cmake:6-7](), [cmake/SlangTarget.cmake:126-147]()
- `TARGET_NAME` overrides the name derived from the directory; `OUTPUT_NAME` and `OUTPUT_DIR` describe output naming and placement in the argument declaration. [cmake/SlangTarget.cmake:31-42]()
- `EXPLICIT_SOURCE`, `EXTRA_SOURCE_DIRS`, and `NO_SOURCE` control source selection. [cmake/SlangTarget.cmake:21-23](), [cmake/SlangTarget.cmake:65-71](), [cmake/SlangTarget.cmake:137-147]()
- `LINK_WITH_PRIVATE` and `LINK_WITH_PUBLIC` declare private and public link dependencies; `INCLUDE_FROM_PRIVATE`, `INCLUDE_FROM_PUBLIC`, and the include-directory arguments describe include requirements. [cmake/SlangTarget.cmake:77-92]()
- `PRECOMPILE_HEADERS`, `EXTRA_COMPILE_DEFINITIONS_PRIVATE`, `EXTRA_COMPILE_DEFINITIONS_PUBLIC`, and `EXTRA_COMPILE_OPTIONS_PRIVATE` provide target compilation configuration. [cmake/SlangTarget.cmake:71-76]()
- `INSTALL`, `INSTALL_COMPONENT`, `EXPORT_SET_NAME`, and `PUBLIC_HEADERS` provide installation-related configuration. [cmake/SlangTarget.cmake:18-20](), [cmake/SlangTarget.cmake:56-100]()

Sources: [cmake/SlangTarget.cmake:6-7](), [cmake/SlangTarget.cmake:18-100](), [cmake/SlangTarget.cmake:126-182]()

### `slang_add_target` in Use

`tools/CMakeLists.txt` defines a `generator(dir)` function that calls `slang_add_target()` for build-host tools. When `SLANG_GENERATORS_PATH` is set, it instead creates imported global executable targets whose locations point into that directory. Otherwise it creates executable targets under the `generators` output directory, marks them as required by `all-generators`, and assigns them to the `generators` folder and install component. [tools/CMakeLists.txt:8-57]()

For example, the `slangd` target is created only when `SLANG_ENABLE_SLANGD` is enabled. The call links it privately with `core`, `compiler-core`, `slang`, `slang-fiddle-output`, `slang-capability-defs`, and `Threads::Threads`, and associates it with the `SlangTargets` export set for installation. [tools/CMakeLists.txt:151-167]()

Sources: [tools/CMakeLists.txt:8-57](), [tools/CMakeLists.txt:151-167]()

## Build-Time Code Generation & Bootstrapping

Build-time generators are declared as targets in `tools/CMakeLists.txt`; generated-source rules are attached in consuming CMake directories. The `generator(dir)` helper declares or imports build tools including `slang-fiddle`, `slang-embed`, `slang-generate`, `slang-lookup-generator`, and `slang-capability-generator`. [tools/CMakeLists.txt:19-57](), [tools/CMakeLists.txt:117-137]()

In `source/slang/CMakeLists.txt`, the FIDDLE rule uses `.fiddle.stamp` as its custom-command output and lists generated files as `BYPRODUCTS`. This avoids using unchanged generated-file timestamps as the rule’s up-to-date markers. The generated output directory is exposed through the `slang-fiddle-output` interface target. [source/slang/CMakeLists.txt:30-66]()

The same CMake file declares a capability-generation command whose inputs are `.capdef` files and whose outputs include generated headers and a lookup source. It then defines `slang-capability-defs` and `slang-capability-lookup` object targets with `slang_add_target()`. [source/slang/CMakeLists.txt:104-154]()

### Generator and Generated-Target Relationships

The diagram associates generator names with the rules and targets that consume or expose their outputs. It does not imply a complete ordering for generators whose downstream rules are outside the supplied excerpts. [tools/CMakeLists.txt:19-57](), [tools/CMakeLists.txt:117-137](), [source/slang/CMakeLists.txt:30-66](), [source/slang/CMakeLists.txt:104-154]()

Title: "Generator Targets and Generated Outputs"

```mermaid
flowchart LR
    ToolCMake["tools/CMakeLists.txt"]
    GeneratorFunction["generator(dir)"]
    FiddleTool["slang-fiddle"]
    CapabilityTool["slang-capability-generator"]
    GenerateTool["slang-generate"]
    FiddleRule["FIDDLE custom command"]
    Stamp[".fiddle.stamp"]
    FiddleByproducts["SLANG_FIDDLE_OUTPUTS"]
    FiddleInterface["slang-fiddle-output"]
    CapRule["Capability custom command"]
    Capdef["SLANG_CAPABILITY_SOURCE"]
    CapFiles["slang-generated-capability-defs.h<br/>slang-generated-capability-defs-impl.h<br/>slang-lookup-capability-defs.cpp"]
    CapDefsTarget["slang-capability-defs"]
    CapLookupTarget["slang-capability-lookup"]

    ToolCMake --> GeneratorFunction
    GeneratorFunction --> FiddleTool
    GeneratorFunction --> CapabilityTool
    GeneratorFunction --> GenerateTool
    FiddleTool --> FiddleRule
    FiddleRule --> Stamp
    FiddleRule --> FiddleByproducts
    Stamp --> FiddleInterface
    CapabilityTool --> CapRule
    Capdef --> CapRule
    CapRule --> CapFiles
    CapFiles --> CapDefsTarget
    CapFiles --> CapLookupTarget
```

Sources: [tools/CMakeLists.txt:19-57](), [tools/CMakeLists.txt:117-137](), [source/slang/CMakeLists.txt:30-66](), [source/slang/CMakeLists.txt:104-154]()

Sources: [tools/CMakeLists.txt:19-57](), [tools/CMakeLists.txt:117-137](), [source/slang/CMakeLists.txt:30-66](), [source/slang/CMakeLists.txt:104-154]()

## External Dependencies & Cross-Compilation

`external/CMakeLists.txt` configures bundled or overridden dependency directories and includes special handling for external warnings and sanitizer propagation. For MSVC ASan builds, `slang_get_all_targets()` recursively collects targets from a directory tree and `slang_apply_asan_to_dir()` applies `/fsanitize=address` to supported target types. This helps keep external objects consistent with sanitizer-enabled objects in the same binary. [external/CMakeLists.txt:21-67]()

The external configuration includes bundled-versus-override selection for dependencies such as `unordered_dense`, `miniz`, LZ4, cmark, and Vulkan headers. It can also set `FETCHCONTENT_SOURCE_DIR_VULKAN_HEADERS` to reuse Slang’s Vulkan-Headers checkout when FetchContent requests that dependency. [external/CMakeLists.txt:69-159](), [external/CMakeLists.txt:161-176]()

### Cross-Compilation: Build-Host Generators and Target-Platform Build

Cross-compilation separates tools that must run during the build from the final target-platform artifacts. The build guide describes building the `generators` target for the build platform first, installing that component, and then configuring the target build. For WebAssembly it documents using `emcmake` and the `emscripten` preset. [docs/building.md:123-174]()

`tools/CMakeLists.txt` implements the host-tool handoff: if `SLANG_GENERATORS_PATH` is supplied, `generator(dir)` creates imported executables at paths built from that directory, the tool name, and the build host’s executable suffix. If it is not supplied, the function builds the generator executable locally. [tools/CMakeLists.txt:14-57]()

The Android workflow likewise calls for building and installing generators on the build platform before configuring the Android target build. The Android presets select the NDK toolchain file through `ANDROID_NDK_HOME`, set `ANDROID_PLATFORM` to `android-31`, and define ABI-specific presets for `arm64-v8a` and `x86_64`. [docs/building.md:179-190](), [CMakePresets.json:124-162]()

Title: "Cross-Compilation Generator Handoff"

```mermaid
flowchart LR
    HostBuild["Build-host CMake configuration"]
    GeneratorsPreset["generators preset"]
    GeneratorTargets["all-generators and generator executables"]
    InstallGenerators["Install component: generators"]
    GeneratorDirectory["SLANG_GENERATORS_PATH"]
    TargetConfigure["Target-platform CMake configuration"]
    ImportedTools["Imported generator targets"]
    TargetBuild["Target-platform build"]

    HostBuild --> GeneratorsPreset
    GeneratorsPreset --> GeneratorTargets
    GeneratorTargets --> InstallGenerators
    InstallGenerators --> GeneratorDirectory
    GeneratorDirectory --> TargetConfigure
    TargetConfigure --> ImportedTools
    ImportedTools --> TargetBuild
```

Sources: [docs/building.md:150-174](), [docs/building.md:179-190](), [tools/CMakeLists.txt:14-57]()

## Build Presets

`CMakePresets.json` uses preset schema version 6 and defines a default Ninja Multi-Config build directory at `build`. The default preset configures the MSVC runtime library, sets `SLANG_ENABLE_IR_BREAK_ALLOC` according to the configuration, and lists Debug, Release, RelWithDebInfo, and MinSizeRel configurations. [CMakePresets.json:1-19]()

The preset file also defines Visual Studio presets, including development variants that enable `SLANG_ENABLE_IR_BREAK_ALLOC`, a `slang-llvm` preset that selects system LLVM, a `generators` preset that disables tests and Slang RHI, and a `coverage` preset that enables code coverage. [CMakePresets.json:42-121]()

The `emscripten` preset sets a separate `build.em` binary directory and disables several features, including GFX, CUDA, OptiX, tests, and Slang RHI. It sets WebAssembly-related C and C++ initial flags and executable linker flags. The Android base preset configures the NDK toolchain and disables a set of platform-incompatible or unnecessary build features; ABI-specific presets inherit that base. [CMakePresets.json:21-40](), [CMakePresets.json:124-162]()

Build presets select configurations such as Debug, Release, RelWithDebInfo, and MinSizeRel for configure presets. The build guide gives `cmake --preset default` followed by `cmake --build --preset releaseWithDebugInfo` as a Ninja workflow, and documents Visual Studio preset alternatives. [CMakePresets.json:164-199](), [docs/building.md:47-70]()

Sources: [CMakePresets.json:1-19](), [CMakePresets.json:21-40](), [CMakePresets.json:42-121](), [CMakePresets.json:124-199](), [docs/building.md:47-70]()

## Compiler Flags & Toolchain Configuration

The root configuration enables C and C++ after the `project()` call and sets `CMAKE_C_FLAGS_DEBUG_INIT` and `CMAKE_CXX_FLAGS_DEBUG_INIT` to prepend `-Og` on non-Windows platforms. The comments explain that the flags are prepended so toolchain-provided initialization flags are retained. [CMakeLists.txt:42-67]()

`cmake/CompilerFlags.cmake` provides `add_supported_cxx_flags()` and `add_supported_cxx_linker_flags()`. Each checks candidate flags with CMake’s compiler- or linker-flag checks and adds only flags reported as supported, with caller-selectable PRIVATE, PUBLIC, and INTERFACE scopes. [cmake/CompilerFlags.cmake:1-40](), [cmake/CompilerFlags.cmake:42-83]()

The same module defines `add_sanitizer_options()`. When ASan is enabled it selects compiler-specific compile and link options for Clang, GCC, or MSVC; when TSan is enabled it has a separate configuration branch. The top-level configuration rejects ASan/TSan combinations and Windows TSan before target-level setup. [cmake/CompilerFlags.cmake:85-105](), [cmake/CompilerFlags.cmake:108-169](), [cmake/CompilerFlags.cmake:171-172](), [CMakeLists.txt:174-190]()

Sources: [CMakeLists.txt:42-67](), [cmake/CompilerFlags.cmake:1-40](), [cmake/CompilerFlags.cmake:42-83](), [cmake/CompilerFlags.cmake:85-172](), [CMakeLists.txt:174-190]()

---

# Page: Build-Time Code Generation

# Build-Time Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cmake-options-build-container.yml](.github/workflows/cmake-options-build-container.yml)
- [.github/workflows/cmake-options-build.yml](.github/workflows/cmake-options-build.yml)
- [external/README.md](external/README.md)
- [prelude/CMakeLists.txt](prelude/CMakeLists.txt)
- [source/compiler-core/CMakeLists.txt](source/compiler-core/CMakeLists.txt)
- [source/core/CMakeLists.txt](source/core/CMakeLists.txt)
- [source/core/slang-dictionary.h](source/core/slang-dictionary.h)
- [source/core/slang-hash.h](source/core/slang-hash.h)
- [source/core/slang-string-util.cpp](source/core/slang-string-util.cpp)
- [source/core/slang-string-util.h](source/core/slang-string-util.h)
- [source/core/slang-string.cpp](source/core/slang-string.cpp)
- [source/core/slang-string.h](source/core/slang-string.h)
- [source/slang-core-module/CMakeLists.txt](source/slang-core-module/CMakeLists.txt)
- [source/slang-core-module/slang-embedded-core-module-source.cpp](source/slang-core-module/slang-embedded-core-module-source.cpp)
- [source/slang-core-module/slang-embedded-core-module.cpp](source/slang-core-module/slang-embedded-core-module.cpp)
- [source/slang-glsl-module/CMakeLists.txt](source/slang-glsl-module/CMakeLists.txt)
- [source/slang-glsl-module/slang-embedded-glsl-module.cpp](source/slang-glsl-module/slang-embedded-glsl-module.cpp)
- [source/slang-rt/CMakeLists.txt](source/slang-rt/CMakeLists.txt)
- [source/slang/slang-container-pool.h](source/slang/slang-container-pool.h)
- [source/slangc/CMakeLists.txt](source/slangc/CMakeLists.txt)
- [tests/autodiff/unary-plus-diff.slang](tests/autodiff/unary-plus-diff.slang)
- [tests/hlsl-intrinsic/clip-distance-input.slang](tests/hlsl-intrinsic/clip-distance-input.slang)
- [tests/language-feature/const-eval/unary-plus-fold.slang](tests/language-feature/const-eval/unary-plus-fold.slang)
- [tools/slang-embed/slang-embed.cpp](tools/slang-embed/slang-embed.cpp)
- [tools/slang-fiddle/slang-fiddle-scrape.h](tools/slang-fiddle/slang-fiddle-scrape.h)
- [tools/slang-fiddle/slang-fiddle-script.cpp](tools/slang-fiddle/slang-fiddle-script.cpp)
- [tools/slang-fiddle/slang-fiddle-script.h](tools/slang-fiddle/slang-fiddle-script.h)
- [tools/slang-generate/main.cpp](tools/slang-generate/main.cpp)
- [tools/slang-unit-test/unit-test-container-pool.cpp](tools/slang-unit-test/unit-test-container-pool.cpp)
- [tools/slang-unit-test/unit-test-slang-embed.cpp](tools/slang-unit-test/unit-test-slang-embed.cpp)

</details>



## Purpose and Scope

This page describes the build-time generation paths evidenced by the supplied build files: processing `.meta.slang` inputs with `slang-generate`, embedding text inputs with `slang-embed`, and building and embedding the core and GLSL modules through `slang-bootstrap`. It also notes what the provided files reveal about generator execution in CI. The available contents do not show the implementation or build definitions for every generator named in the page’s scope, so those tools are not described beyond references present in the supplied files. [source/slang-core-module/CMakeLists.txt:12-49](), [source/slang-core-module/CMakeLists.txt:92-174](), [tools/slang-generate/main.cpp:17-46](), [tools/slang-embed/slang-embed.cpp:1-8](), [.github/workflows/cmake-options-build.yml:149-155]()

Sources: [source/slang-core-module/CMakeLists.txt:12-49](), [source/slang-core-module/CMakeLists.txt:92-174](), [tools/slang-generate/main.cpp:17-46](), [tools/slang-embed/slang-embed.cpp:1-8](), [.github/workflows/cmake-options-build.yml:149-155]()

## Overview

The supplied CMake configuration shows two connected build-time generation stages for the core module. First, `slang-generate` processes the `*.meta.slang` files found under `source/slang` and writes generated headers into the `core-module-meta` build directory. Those headers are included in the embedded core-module source target. Later, `slang-bootstrap` compiles the core module and writes an archive plus generated C++ headers for the core and GLSL modules. [source/slang-core-module/CMakeLists.txt:12-49](), [source/slang-core-module/CMakeLists.txt:55-90](), [source/slang-core-module/CMakeLists.txt:141-174]()

The CMake file defines both `slang-embedded-core-module-source` and `slang-no-embedded-core-module-source` targets. Its comments explain that the build needs variants with and without embedded source/module content, including for `slang-bootstrap`; the supplied excerpt does not show the remainder of the target configuration or all downstream linking details. [source/slang-core-module/CMakeLists.txt:1-8](), [source/slang-core-module/CMakeLists.txt:55-90]()

### Generator Flow: Names to Code Entities

This diagram connects the build concepts to the identifiers used in the shown CMake configuration. [source/slang-core-module/CMakeLists.txt:15-49](), [source/slang-core-module/CMakeLists.txt:55-90](), [source/slang-core-module/CMakeLists.txt:141-174]()

**Diagram: Meta Inputs and Core-Module Generated Artifacts**

```mermaid
flowchart LR
    MetaFiles["source/slang/*.meta.slang"] --> GenerateCommand["slang-generate"]
    GenerateCommand --> MetaHeaders["core-module-meta/*.meta.slang.h"]
    MetaHeaders --> EmbeddedSourceTarget["slang-embedded-core-module-source"]
    EmbeddedSourceTarget --> BootstrapTarget["slang-bootstrap"]
    BootstrapTarget --> CoreArchive["slang-core-module-without-timestamp.bin"]
    BootstrapTarget --> CoreHeader["slang-core-module-generated.h"]
    BootstrapTarget --> GLSLHeader["slang-glsl-module-generated.h"]
    CoreHeader --> GenerateCoreTarget["generate_core_module"]
    GLSLHeader --> GenerateCoreTarget
```

Sources: [source/slang-core-module/CMakeLists.txt:15-49](), [source/slang-core-module/CMakeLists.txt:55-90](), [source/slang-core-module/CMakeLists.txt:141-174]()

### Generation as a Build Dependency

The meta-header custom command declares its generated headers as outputs, creates the output directory, invokes `slang-generate`, and depends on both the meta sources and the `slang-generate` target. The core-module generation command declares the archive and generated headers as outputs and depends on `slang-bootstrap` and `slang-without-embedded-core-module`. Downstream targets can depend on `generate_core_module` rather than individual generated files; the CMake comments identify this as a way to avoid repeated generation in multi-target Visual Studio builds. [source/slang-core-module/CMakeLists.txt:22-49](), [source/slang-core-module/CMakeLists.txt:141-180]()

Sources: [source/slang-core-module/CMakeLists.txt:22-49](), [source/slang-core-module/CMakeLists.txt:141-180]()

## Generator Tools

The supplied files give implementation-level detail for `slang-generate` and partial implementation detail for `slang-embed`. They also show `slang-fiddle` being built in a CI workflow step, but do not include its implementation or its CMake target definition. [source/slang-core-module/CMakeLists.txt:40-48](), [tools/slang-embed/slang-embed.cpp:1-8](), [.github/workflows/cmake-options-build.yml:149-155]()

### Tool Roles Visible in the Supplied Files

| Tool or target | Evidenced role | Evidence |
|---|---|---|
| `slang-generate` | Processes the core-module `*.meta.slang` inputs to produce generated headers. | [source/slang-core-module/CMakeLists.txt:15-49]() |
| `slang-embed` | Utility for embedding an input file into a C++ source file as a `static const` array. The shown implementation begins with option parsing and input processing. | [tools/slang-embed/slang-embed.cpp:1-8](), [tools/slang-embed/slang-embed.cpp:57-72](), [tools/slang-embed/slang-embed.cpp:170-198]() |
| `slang-fiddle` | Built as a host-architecture generator in the shown Windows cross-compilation CI path. The supplied workflow excerpt does not specify its generation inputs or outputs. | [.github/workflows/cmake-options-build.yml:149-155]() |
| `slang-bootstrap` | Invoked to compile the core module and emit the core and GLSL module artifacts. | [source/slang-core-module/CMakeLists.txt:141-165]() |
| `slang-capability-generator`, `slang-lookup-generator` | Named in the page scope, but their definitions and invocation sites are not present in the supplied file contents. | — |

Sources: [source/slang-core-module/CMakeLists.txt:15-49](), [source/slang-core-module/CMakeLists.txt:141-165](), [tools/slang-embed/slang-embed.cpp:1-8](), [tools/slang-embed/slang-embed.cpp:57-72](), [tools/slang-embed/slang-embed.cpp:170-198](), [.github/workflows/cmake-options-build.yml:149-155]()

### `slang-generate` Template Representation

`tools/slang-generate/main.cpp` represents parsed template content as linked `Node` objects. A node has a `Flavor` of `text`, `escape`, or `splice`; text nodes hold a `StringSpan`, while the other flavors hold a body node list. `SourceFile` stores the input and line-output paths, a text span, and the parsed node list. [tools/slang-generate/main.cpp:17-72]()

The `addNode` overloads allocate and link nodes, and the helpers `addTextSpan`, `addSpliceSpan`, and `addEscapeSpan` select the corresponding node flavor. `readBody` reads nested bodies using opening and closing delimiters, tracks nesting depth, and appends ordinary text spans between meta constructs. [tools/slang-generate/main.cpp:74-128](), [tools/slang-generate/main.cpp:201-284]()

Sources: [tools/slang-generate/main.cpp:17-72](), [tools/slang-generate/main.cpp:74-128](), [tools/slang-generate/main.cpp:201-284]()

### `slang-embed` Input Handling

`slang-embed` is described in its implementation file as a utility that converts an input file into a C++ `static const` array. Its `App` context tracks input/output paths, include directories, already-included files, and a string-literal mode flag; `parseOptions` accepts an input path, an optional output path, and `-I` include-directory arguments. [tools/slang-embed/slang-embed.cpp:1-8](), [tools/slang-embed/slang-embed.cpp:57-72](), [tools/slang-embed/slang-embed.cpp:81-168]()

`processInputFile` canonicalizes paths when possible and uses `includedFiles` to avoid processing the same canonical path more than once. It reads input as text and iterates over lines, checking each line for an included filename. The supplied excerpt ends before the full include-resolution and output-writing implementation, so those details are not specified here. [tools/slang-embed/slang-embed.cpp:170-213]()

Sources: [tools/slang-embed/slang-embed.cpp:1-8](), [tools/slang-embed/slang-embed.cpp:57-72](), [tools/slang-embed/slang-embed.cpp:81-168](), [tools/slang-embed/slang-embed.cpp:170-213]()

## Meta-Slang Processing

The core-module CMake configuration collects `*.meta.slang` files from `${slang_SOURCE_DIR}/source/slang`, computes a corresponding generated-header path for each input, and directs outputs into `${CMAKE_CURRENT_BINARY_DIR}/core-module-meta`. Its custom command creates that directory and runs `slang-generate` with the collected sources and `--target-directory`. [source/slang-core-module/CMakeLists.txt:15-49]()

The generated headers are added as explicit sources to the `slang-embedded-core-module-source` target. The same target’s private include directories include both `../slang` and the generated meta-header directory. The parallel `slang-no-embedded-core-module-source` target uses the common target arguments but does not list the generated meta headers as explicit sources in the shown configuration. [source/slang-core-module/CMakeLists.txt:55-90]()

### Natural-Language-to-Code Mapping: Meta Processing

**Diagram: CMake Meta Processing Entities**

```mermaid
flowchart TD
    SourceDirectory["source/slang"] --> Glob["core_module_meta_source"]
    Glob --> Inputs["core_module_meta_source: *.meta.slang"]
    Inputs --> OutputList["core_module_meta_generated_headers"]
    OutputList --> OutputDirectory["core-module-meta"]
    Inputs --> CustomCommand["add_custom_command: slang-generate"]
    CustomCommand --> GeneratedHeaders["*.meta.slang.h"]
    GeneratedHeaders --> SourceTarget["slang-embedded-core-module-source"]
    SourceTarget --> BootstrapInput["slang-bootstrap input library"]
```

Sources: [source/slang-core-module/CMakeLists.txt:15-49](), [source/slang-core-module/CMakeLists.txt:55-90](), [source/slang-core-module/CMakeLists.txt:92-95]()

## Core Module Compilation and Embedding

The core-module pipeline uses a library built from the embedded source as an input to `slang-bootstrap`. CMake declares the generated archive as `slang-core-module-without-timestamp.bin`, and declares generated headers for both the core and GLSL modules. The bootstrap invocation requests `-compile-core-module`, selects `riff-lz4` as the archive type, saves the core-module archive, and writes binary-source headers for the core and GLSL modules. [source/slang-core-module/CMakeLists.txt:92-109](), [source/slang-core-module/CMakeLists.txt:141-165]()

The `generate_core_module` custom target depends on all three outputs. A separate `generate_glsl_module_header` target depends on `generate_core_module`, and `generate_core_module_headers` aggregates the core and GLSL header targets for existing dependents. [source/slang-core-module/CMakeLists.txt:168-188]()

### Bootstrap and Artifact Flow

**Diagram: `slang-bootstrap` Core and GLSL Artifact Generation**

```mermaid
flowchart LR
    MetaHeaders["core-module-meta/*.meta.slang.h"] --> EmbeddedSource["slang-embedded-core-module-source"]
    EmbeddedSource --> NoEmbeddedLibrary["slang-without-embedded-core-module"]
    NoEmbeddedLibrary --> Bootstrap["slang-bootstrap"]
    Bootstrap --> CompileOption["-compile-core-module"]
    CompileOption --> ArchiveOption["-archive-type riff-lz4"]
    ArchiveOption --> Archive["slang-core-module-without-timestamp.bin"]
    Bootstrap --> CoreBinSource["-save-core-module-bin-source"]
    CoreBinSource --> CoreHeader["slang-core-module-generated.h"]
    Bootstrap --> GLSLBinSource["-save-glsl-module-bin-source"]
    GLSLBinSource --> GLSLHeader["slang-glsl-module-generated.h"]
    Archive --> GenerateTarget["generate_core_module"]
    CoreHeader --> GenerateTarget
    GLSLHeader --> GenerateTarget
```

Sources: [source/slang-core-module/CMakeLists.txt:55-95](), [source/slang-core-module/CMakeLists.txt:141-174]()

### Source Embedding Variants

The common target arguments in `source/slang-core-module/CMakeLists.txt` include `slang-embedded-core-module-source.cpp` as an explicit source and use the `core`, `slang-capability-defs`, and `slang-fiddle-output` dependencies. The `slang-embedded-core-module-source` target adds the `SLANG_EMBED_CORE_MODULE_SOURCE` compile definition and generated meta headers; the `slang-no-embedded-core-module-source` target is declared without those additional entries. [source/slang-core-module/CMakeLists.txt:55-90]()

For a shared-library Windows build with `SLANG_EMBED_CORE_MODULE` disabled, the CMake configuration copies the `slang` target’s DLL beside `slang-bootstrap` before invoking it. The comment explains that this handles the Windows loader’s search behavior when the bootstrap executable and DLL would otherwise be in different directories. [source/slang-core-module/CMakeLists.txt:120-139]()

Sources: [source/slang-core-module/CMakeLists.txt:55-90](), [source/slang-core-module/CMakeLists.txt:120-139]()

### GLSL Module Target Dependency

`source/slang-glsl-module/CMakeLists.txt` documents that the GLSL generated header is produced by the same `slang-bootstrap` invocation that creates the core archive and core header. The `slang-glsl-module` target lists the generated header as an explicit source and declares `REQUIRES generate_glsl_module_header`, making the generated-header target an explicit build dependency. [source/slang-glsl-module/CMakeLists.txt:1-7](), [source/slang-glsl-module/CMakeLists.txt:9-29]()

Sources: [source/slang-glsl-module/CMakeLists.txt:1-7](), [source/slang-glsl-module/CMakeLists.txt:9-29]()

## Build and CI Considerations

The supplied CI workflow shows a Windows cross-compilation path that builds generators for the host architecture using the `generators` preset, then installs the `generators` component into `build-platform-generators`. It subsequently configures the MSVC cross-compilation environment. This establishes the need for host-runnable generators in that workflow; the supplied excerpt does not show how the staged directory is passed to the later build. [.github/workflows/cmake-options-build.yml:149-168]()

The core-module CMake configuration also distinguishes the generator executable `slang-bootstrap` from the library it consumes: the generation command depends on both `slang-bootstrap` and `slang-without-embedded-core-module`. This dependency arrangement is the visible bootstrap mechanism in the supplied files. [source/slang-core-module/CMakeLists.txt:141-165]()

Sources: [.github/workflows/cmake-options-build.yml:149-168](), [source/slang-core-module/CMakeLists.txt:141-165]()

---

# Page: External Dependencies & Downstream Compilers

# External Dependencies & Downstream Compilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-container-consistency.yml](.github/workflows/check-container-consistency.yml)
- [.github/workflows/check-formatting.yml](.github/workflows/check-formatting.yml)
- [.github/workflows/check-spirv-generated.yml](.github/workflows/check-spirv-generated.yml)
- [.github/workflows/check-toc.yml](.github/workflows/check-toc.yml)
- [cmake/LLVM.cmake](cmake/LLVM.cmake)
- [docs/build_toc.sh](docs/build_toc.sh)
- [docs/update_spirv.md](docs/update_spirv.md)
- [external/glslang-generated/glslang/build_info.h](external/glslang-generated/glslang/build_info.h)
- [external/spirv-tools-generated/build-version.inc](external/spirv-tools-generated/build-version.inc)
- [external/spirv-tools-generated/core_tables_body.inc](external/spirv-tools-generated/core_tables_body.inc)
- [external/spirv-tools-generated/core_tables_header.inc](external/spirv-tools-generated/core_tables_header.inc)
- [external/spirv-tools-generated/generators.inc](external/spirv-tools-generated/generators.inc)
- [external/spirv-tools-generated/options-pinned.h](external/spirv-tools-generated/options-pinned.h)
- [extras/check-spirv-generated.sh](extras/check-spirv-generated.sh)
- [extras/claude.md](extras/claude.md)
- [extras/claude.sh](extras/claude.sh)
- [extras/repro-remix.md](extras/repro-remix.md)
- [extras/repro-remix.sh](extras/repro-remix.sh)
- [extras/update-spirv-tools.sh](extras/update-spirv-tools.sh)
- [source/slang-llvm/slang-llvm-builder.cpp](source/slang-llvm/slang-llvm-builder.cpp)
- [source/slang-llvm/slang-llvm-builder.h](source/slang-llvm/slang-llvm-builder.h)
- [source/slang-llvm/slang-llvm-jit-shared-library.cpp](source/slang-llvm/slang-llvm-jit-shared-library.cpp)
- [source/slang-llvm/slang-llvm-jit-shared-library.h](source/slang-llvm/slang-llvm-jit-shared-library.h)
- [source/slang-llvm/slang-llvm.cpp](source/slang-llvm/slang-llvm.cpp)
- [source/slang/slang-emit-llvm.cpp](source/slang/slang-emit-llvm.cpp)
- [source/slang/slang-ir-lower-cpu-resource-types.cpp](source/slang/slang-ir-lower-cpu-resource-types.cpp)
- [source/slang/slang-ir-lower-cpu-resource-types.h](source/slang/slang-ir-lower-cpu-resource-types.h)
- [tests/bugs/llvm-debug-data-recursion.slang](tests/bugs/llvm-debug-data-recursion.slang)
- [tests/glsl-intrinsic/debug-printf.slang](tests/glsl-intrinsic/debug-printf.slang)
- [tests/llvm/float-not-equal-nan.slang](tests/llvm/float-not-equal-nan.slang)
- [tests/llvm/jit-teardown-debug-info.slang](tests/llvm/jit-teardown-debug-info.slang)
- [tests/llvm/resource-type-lowering.slang](tests/llvm/resource-type-lowering.slang)
- [tests/spirv/debug-printf.slang](tests/spirv/debug-printf.slang)
- [tests/vkray/builtin-volatile-semantics.slang](tests/vkray/builtin-volatile-semantics.slang)

</details>



## Purpose and scope

This page describes the dependency and downstream-compiler details evidenced by the available repository files: LLVM’s optional build modes and Slang-facing compiler implementation, the SPIRV-Tools/SPIRV-Headers update and generated-file workflow, and the checked-in glslang version header. The available files do not document mimalloc setup or the glslang build configuration, so those topics cannot be specified here. [cmake/LLVM.cmake:20-107](), [docs/update_spirv.md:1-9](), [external/glslang-generated/glslang/build_info.h:34-62]()

Sources: [cmake/LLVM.cmake:20-107](), [docs/update_spirv.md:1-9](), [external/glslang-generated/glslang/build_info.h:34-62]()

## Dependency and downstream compiler map

The code shown covers two different dependency patterns. `fetch_or_build_slang_llvm` selects between fetching a prebuilt `slang-llvm`, attempting that fetch optionally, or configuring a module against system LLVM/Clang. Separately, the SPIR-V update guide describes synchronizing two submodules, generating SPIRV-Tools files in a separate build directory, and copying generated headers and include fragments into the checked-in generated directory. [cmake/LLVM.cmake:20-74](), [docs/update_spirv.md:11-79]()

**Dependency concepts mapped to code entities**

```mermaid
flowchart LR
    BuildChoice["LLVM build choice"] --> FetchFunction["fetch_or_build_slang_llvm"]
    FetchFunction --> FetchRequired["FETCH_BINARY"]
    FetchFunction --> FetchOptional["FETCH_BINARY_IF_POSSIBLE"]
    FetchFunction --> SystemLLVM["USE_SYSTEM_LLVM"]
    SystemLLVM --> ClangTarget["clang_target_from_libs"]
    SystemLLVM --> SlangLLVM["source/slang-llvm module"]

    SpirvUpdate["SPIR-V dependency update"] --> SpirvTools["external/spirv-tools"]
    SpirvUpdate --> SpirvHeaders["external/spirv-headers"]
    SpirvTools --> GeneratedBuild["build-generated"]
    GeneratedBuild --> GeneratedFiles["external/spirv-tools-generated"]
```

Sources: [cmake/LLVM.cmake:1-74](), [docs/update_spirv.md:3-8](), [docs/update_spirv.md:30-79]()

### Dependency overview

| Area | Code or artifact | What the available files establish |
|---|---|---|
| LLVM/Clang | `fetch_or_build_slang_llvm` | Supports required prebuilt fetch, optional prebuilt fetch, and `USE_SYSTEM_LLVM` configuration paths. [cmake/LLVM.cmake:20-41]() |
| LLVM/Clang system build | `clang_target_from_libs`, target `slang-llvm` | Wraps individual Clang libraries or `clang-cpp`, sets include directories and definitions, and configures a `source/slang-llvm` module. [cmake/LLVM.cmake:1-18](), [cmake/LLVM.cmake:40-74]() |
| LLVM downstream compiler | `LLVMDownstreamCompiler` | Implements `IDownstreamCompiler` and `IDownstreamCompilerPathProvider`; its descriptor uses the LLVM version macros. [source/slang-llvm/slang-llvm.cpp:116-140](), [source/slang-llvm/slang-llvm.cpp:166-177]() |
| SPIR-V dependencies | `external/spirv-tools`, `external/spirv-headers` | The update guide describes their version synchronization and generated-file workflow. [docs/update_spirv.md:3-8](), [docs/update_spirv.md:30-68]() |
| glslang metadata | `external/glslang-generated/glslang/build_info.h` | Records glslang version `15.1.0`. [external/glslang-generated/glslang/build_info.h:34-40]() |
| mimalloc | — | No provided file documents its integration, configuration, or build behavior. |

Sources: [cmake/LLVM.cmake:1-74](), [source/slang-llvm/slang-llvm.cpp:116-177](), [docs/update_spirv.md:3-8](), [docs/update_spirv.md:30-79](), [external/glslang-generated/glslang/build_info.h:34-40]()

## LLVM integration and build choices

### CMake configuration paths

`fetch_or_build_slang_llvm` branches on `SLANG_SLANG_LLVM_FLAVOR`. `FETCH_BINARY` calls `install_fetched_shared_library` for `slang-llvm`; `FETCH_BINARY_IF_POSSIBLE` attempts the same only when a binary URL is set, marks the fetch as `IGNORE_FAILURE`, and warns if no `slang-llvm` target results. In `USE_SYSTEM_LLVM`, CMake requires `Clang` via config-mode `find_package`, creates `clang-dep`, configures the `source/slang-llvm` module, and invokes `llvm_config` for the listed LLVM components. [cmake/LLVM.cmake:20-74]()

| Flavor | Behavior shown in CMake |
|---|---|
| `FETCH_BINARY` | Installs the fetched shared library named `slang-llvm` using `SLANG_SLANG_LLVM_BINARY_URL`. [cmake/LLVM.cmake:20-25]() |
| `FETCH_BINARY_IF_POSSIBLE` | If a URL is set, attempts the fetch with `IGNORE_FAILURE`; if target `slang-llvm` is absent afterward, emits a warning that configuration continues without LLVM support. [cmake/LLVM.cmake:26-39]() |
| `USE_SYSTEM_LLVM` | Requires Clang’s CMake package, prepares Clang linkage, creates the `slang-llvm` module, and links the listed LLVM components. [cmake/LLVM.cmake:40-74]() |

The Clang wrapper target is an interface library. When the `clangBasic` target exists, it links the requested individual Clang libraries; otherwise it links `clang-cpp`. In either case, it propagates `CLANG_INCLUDE_DIRS` as system include directories and `CLANG_DEFINITIONS` as compile definitions. [cmake/LLVM.cmake:1-18]()

For system LLVM, the `slang-llvm` target is created as a module with private links to `core`, `compiler-core`, and `clang-dep`; the CMake code also adds the `tools` include directory and export/install settings. LLVM components are selected by `llvm_config`, including `core`, `support`, `filecheck`, `orcjit`, `codegen`, `mc`, and `mcparser`, as well as `${LLVM_TARGETS_TO_BUILD}`. [cmake/LLVM.cmake:47-74]()

The system build also sets hidden C++ visibility, adds a supported linker flag to exclude static-library symbols where applicable, and handles LLVM RTTI settings. The file comments explain that hidden visibility is intended to reduce conflicts when another LLVM is loaded at runtime; the RTTI branch avoids disabling RTTI when LLVM was built without it. [cmake/LLVM.cmake:76-100]()

**LLVM build choices mapped to CMake entities**

```mermaid
flowchart TD
    Flavor["SLANG_SLANG_LLVM_FLAVOR"] --> Required["FETCH_BINARY"]
    Flavor --> Optional["FETCH_BINARY_IF_POSSIBLE"]
    Flavor --> System["USE_SYSTEM_LLVM"]

    Required --> Install["install_fetched_shared_library"]
    Optional --> HasURL["SLANG_SLANG_LLVM_BINARY_URL"]
    HasURL --> IgnoreFailure["IGNORE_FAILURE"]
    IgnoreFailure --> TargetCheck["TARGET slang-llvm"]
    TargetCheck --> Warning["Unable to fetch warning"]

    System --> FindClang["find_package(Clang REQUIRED CONFIG)"]
    FindClang --> ClangDependency["clang_target_from_libs"]
    ClangDependency --> Module["slang_add_target source/slang-llvm MODULE"]
    Module --> LLVMConfig["llvm_config slang-llvm"]
```

Sources: [cmake/LLVM.cmake:1-74](), [cmake/LLVM.cmake:76-100]()

### LLVM compiler and IR builder roles

`LLVMDownstreamCompiler` is declared as a `ComBaseObject` implementing both `IDownstreamCompiler` and `IDownstreamCompilerPathProvider`. Its exposed compiler operations include `compile`, `canConvert`, `convert`, version and path queries; its `isFileBased()` implementation returns `false`, and the shown validation and disassembly methods return `SLANG_FAIL`. The constructor initializes its descriptor with `SLANG_PASS_THROUGH_LLVM` and an LLVM semantic version assembled from `LLVM_VERSION_MAJOR`, `LLVM_VERSION_MINOR`, and `LLVM_VERSION_PATCH`. [source/slang-llvm/slang-llvm.cpp:116-177]()

`slang-emit-llvm.cpp` describes the front-end of this integration: it converts a Slang IR module into LLVM IR, optionally optimizing it and generating object code, using Slang’s `ILLVMBuilder` COM interface. The file also documents a type-translation design that distinguishes SSA value types, storage types used for global constants, and debug types. [source/slang/slang-emit-llvm.cpp:16-60]()

The `LLVMBuilder` implementation is declared in `slang-llvm-builder.cpp` as a `ComBaseObject` implementing `ILLVMBuilder`. Its stored state includes an LLVM context and module, an LLVM linker for LLVM modules, IR builder variants, target machine and data layout, and a debug-info builder. The class declares operations including `optimize`, `finalize`, and `emitGlobalLLVMIR`. [source/slang-llvm/slang-llvm-builder.cpp:102-123](), [source/slang-llvm/slang-llvm-builder.cpp:158-178]()

**LLVM emission concepts mapped to implementation symbols**

```mermaid
flowchart LR
    SlangIR["Slang IR module"] --> Emitter["slang-emit-llvm.cpp"]
    Emitter --> TypeTranslator["LLVMTypeTranslator"]
    TypeTranslator --> ValueType["getValueType"]
    TypeTranslator --> DebugType["getDebugType"]
    Emitter --> BuilderInterface["ILLVMBuilder"]
    BuilderInterface --> BuilderClass["LLVMBuilder"]
    BuilderClass --> LLVMContext["llvm::LLVMContext"]
    BuilderClass --> LLVMModule["llvm::Module"]
    BuilderClass --> TargetMachine["llvm::TargetMachine"]
    BuilderClass --> OutputStream["BinaryLLVMOutputStream"]
```

Sources: [source/slang/slang-emit-llvm.cpp:16-60](), [source/slang/slang-emit-llvm.cpp:151-179](), [source/slang-llvm/slang-llvm-builder.cpp:50-73](), [source/slang-llvm/slang-llvm-builder.cpp:102-123]()

### LLVM binary output and integration details

`BinaryLLVMOutputStream` adapts LLVM’s `raw_pwrite_stream` to Slang’s `List<uint8_t>`. Sequential writes append bytes to the list, positional writes copy into the list buffer at the requested offset, and `current_pos()` reports the list length. [source/slang-llvm/slang-llvm-builder.cpp:47-73]()

The builder includes LLVM ORC JIT headers and keeps an `ExternalFunc` enumeration for built-ins whose implementations must be provided externally; the shown member map associates these external built-ins with LLVM functions. `Printf` is the listed built-in in the provided excerpt. [source/slang-llvm/slang-llvm-builder.cpp:6-8](), [source/slang-llvm/slang-llvm-builder.cpp:147-156]()

Sources: [source/slang-llvm/slang-llvm-builder.cpp:47-73](), [source/slang-llvm/slang-llvm-builder.cpp:147-156]()

## SPIR-V dependencies and generated tables

### Submodule and generated-file relationship

The update guide identifies three SPIR-V-related directories: `external/spirv-headers`, `external/spirv-tools`, and `external/spirv-tools-generated`. It explains that updating SPIR-V requires updating the SPIRV-Tools and SPIRV-Headers inputs and regenerating the files stored in the generated directory. [docs/update_spirv.md:3-9]()

The generated files are produced by building SPIRV-Tools. The documented procedure configures and builds into `external/spirv-tools/build-generated`, then copies generated `*.h` and `*.inc` files into `external/spirv-tools-generated/`. The build directory must not be named `build`: SPIRV-Tools’ `DEPS` file uses that path for Chromium’s `//build` tree, and mixing those files with CMake-generated output can result in unrelated headers being copied. [docs/update_spirv.md:36-57](), [docs/update_spirv.md:70-79]()

The checked-in generated artifacts include a version fragment and core tables. `build-version.inc` contains the version string `v2026.4` and a longer SPIRV-Tools build identifier. `core_tables_header.inc` declares `PrintingClass` and `Extension`; `core_tables_body.inc` maps extension enum values to `IndexRange` values through `ExtensionToIndexRange`. [external/spirv-tools-generated/build-version.inc:1-1](), [external/spirv-tools-generated/core_tables_header.inc:1-40](), [external/spirv-tools-generated/core_tables_body.inc:1-10]()

**SPIR-V update data flow**

```mermaid
flowchart LR
    ToolsSubmodule["external/spirv-tools"] --> BuildGenerated["external/spirv-tools/build-generated"]
    HeadersSubmodule["external/spirv-headers"] --> ToolsBuild["SPIRV-Tools generation inputs"]
    ToolsBuild --> GeneratedHeaders["build-generated/*.h"]
    ToolsBuild --> GeneratedIncludes["build-generated/*.inc"]
    GeneratedHeaders --> CheckedInGenerated["external/spirv-tools-generated"]
    GeneratedIncludes --> CheckedInGenerated
    CheckedInGenerated --> Version["build-version.inc"]
    CheckedInGenerated --> TablesHeader["core_tables_header.inc"]
    CheckedInGenerated --> TablesBody["core_tables_body.inc"]
```

Sources: [docs/update_spirv.md:3-9](), [docs/update_spirv.md:36-79](), [external/spirv-tools-generated/build-version.inc:1-1](), [external/spirv-tools-generated/core_tables_header.inc:1-40](), [external/spirv-tools-generated/core_tables_body.inc:1-10]()

### Updating SPIRV-Tools and SPIRV-Headers

The documented workflow begins by synchronizing and initializing submodules, then checking out the desired SPIRV-Tools revision. After running SPIRV-Tools’ `git-sync-deps`, the guide instructs maintainers to read `spirv_headers_revision` from `external/spirv-tools/DEPS` and update `external/spirv-headers` to that commit. This order matters because `git-sync-deps` updates the nested SPIRV-Headers checkout to the revision required by the selected SPIRV-Tools revision. [docs/update_spirv.md:11-34](), [docs/update_spirv.md:59-68]()

The build-and-copy process is distinct from the ordinary Slang build: it uses `build-generated` as the SPIRV-Tools CMake build directory, removes the previous checked-in `*.h` and `*.inc` files, and copies the new outputs into `external/spirv-tools-generated/`. [docs/update_spirv.md:36-57](), [docs/update_spirv.md:70-79]()

| Workflow step | Purpose |
|---|---|
| Synchronize and initialize submodules | Establishes the repository’s submodule checkouts before updating SPIR-V inputs. [docs/update_spirv.md:23-28]() |
| Select SPIRV-Tools revision | Updates `external/spirv-tools` to the intended revision. [docs/update_spirv.md:30-34]() |
| Run `git-sync-deps`, then match SPIRV-Headers | Makes `external/spirv-headers` match the revision declared by SPIRV-Tools’ `DEPS`. [docs/update_spirv.md:44-45](), [docs/update_spirv.md:61-68]() |
| Build in `build-generated` | Generates files without colliding with SPIRV-Tools’ separate `build` dependency directory. [docs/update_spirv.md:36-57]() |
| Copy generated headers and include fragments | Synchronizes `external/spirv-tools-generated/` with the build outputs. [docs/update_spirv.md:70-79]() |
| Build Slang and run tests | Checks the integration after updating the SPIR-V inputs and generated files. [docs/update_spirv.md:81-106]() |

Sources: [docs/update_spirv.md:11-79](), [docs/update_spirv.md:81-106]()

### Generated-file validation

The update guide says CI checks generated SPIR-V files when relevant SPIR-V submodules or generated files change. The described check verifies that the SPIRV-Headers commit matches what SPIRV-Tools expects, regenerates outputs, compares regenerated files to the checked-in files, and fails on discrepancies. The listed validated artifacts include `*.inc` and `*.h`; `README.md` is excluded. [docs/update_spirv.md:126-163]()

The documented failure categories are missing, differing, and orphaned files. The guide directs maintainers to use the CI output or repeat the copy procedure to resolve generated-file mismatches. [docs/update_spirv.md:165-185]()

**SPIR-V maintenance sequence**

```mermaid
sequenceDiagram
    participant Maintainer as "Maintainer"
    participant Submodules as "external/spirv-tools and external/spirv-headers"
    participant SPIRVBuild as "external/spirv-tools/build-generated"
    participant Generated as "external/spirv-tools-generated"
    participant CI as "SPIR-V generated-file CI check"

    Maintainer->>Submodules: "Update submodule revisions"
    Maintainer->>SPIRVBuild: "Configure and build SPIRV-Tools"
    SPIRVBuild->>Generated: "Copy generated *.h and *.inc"
    Maintainer->>CI: "Submit changes"
    CI->>CI: "Check expected SPIRV-Headers revision"
    CI->>CI: "Regenerate and compare files"
    CI-->>Maintainer: "Report missing, differing, or orphaned files"
```

Sources: [docs/update_spirv.md:23-79](), [docs/update_spirv.md:126-185]()

## glslang version metadata

The provided `external/glslang-generated/glslang/build_info.h` defines glslang’s version as major `15`, minor `1`, patch `0`, with an empty version flavor. The file also provides preprocessor comparisons for checking whether that version is greater than, greater than or equal to, less than, or less than or equal to a requested major/minor/patch version. These lines establish version metadata only; they do not describe how Slang builds, discovers, or invokes glslang. [external/glslang-generated/glslang/build_info.h:34-62]()

| Macro | Value or role |
|---|---|
| `GLSLANG_VERSION_MAJOR` | `15`. [external/glslang-generated/glslang/build_info.h:37-40]() |
| `GLSLANG_VERSION_MINOR` | `1`. [external/glslang-generated/glslang/build_info.h:37-40]() |
| `GLSLANG_VERSION_PATCH` | `0`. [external/glslang-generated/glslang/build_info.h:37-40]() |
| `GLSLANG_VERSION_FLAVOR` | Empty string. [external/glslang-generated/glslang/build_info.h:37-40]() |
| `GLSLANG_VERSION_GREATER_THAN` and comparison macros | Preprocessor predicates for comparing version components. [external/glslang-generated/glslang/build_info.h:42-60]() |

Sources: [external/glslang-generated/glslang/build_info.h:34-62]()

## Scope limits in the available files

The available files establish LLVM CMake selection and implementation details, SPIR-V submodule synchronization and generated-file maintenance, and glslang version metadata. They do not provide evidence for mimalloc’s dependency setup, binary fetching, or use, nor do they show glslang’s build or downstream compiler wrapper. Those integrations therefore remain outside the implementation detail documented here. [cmake/LLVM.cmake:20-107](), [docs/update_spirv.md:1-9](), [external/glslang-generated/glslang/build_info.h:34-62]()

Sources: [cmake/LLVM.cmake:20-107](), [docs/update_spirv.md:1-9](), [external/glslang-generated/glslang/build_info.h:34-62]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/code-quality-reviewer.md](.claude/agents/code-quality-reviewer.md)
- [.claude/agents/cross-backend-reviewer.md](.claude/agents/cross-backend-reviewer.md)
- [.claude/agents/documentation-accuracy-reviewer.md](.claude/agents/documentation-accuracy-reviewer.md)
- [.claude/agents/ir-correctness-reviewer.md](.claude/agents/ir-correctness-reviewer.md)
- [.claude/agents/security-code-reviewer.md](.claude/agents/security-code-reviewer.md)
- [.claude/agents/test-coverage-reviewer.md](.claude/agents/test-coverage-reviewer.md)
- [.claude/hooks/stop.py](.claude/hooks/stop.py)
- [.claude/settings.json](.claude/settings.json)
- [.claude/skills/repro-remix/SKILL.md](.claude/skills/repro-remix/SKILL.md)
- [.claude/skills/slangpy-debug/SKILL.md](.claude/skills/slangpy-debug/SKILL.md)
- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/actions/claude-code-runner/action.yml](.github/actions/claude-code-runner/action.yml)
- [.github/actions/common-setup/action.yml](.github/actions/common-setup/action.yml)
- [.github/actions/common-test-setup/action.yml](.github/actions/common-test-setup/action.yml)
- [.github/actions/docs-only-filter/action.yml](.github/actions/docs-only-filter/action.yml)
- [.github/actions/docs-only-filter/filter.sh](.github/actions/docs-only-filter/filter.sh)
- [.github/actions/format-setup/action.yml](.github/actions/format-setup/action.yml)
- [.github/actions/setup-llvm-from-gcs/action.yml](.github/actions/setup-llvm-from-gcs/action.yml)
- [.github/actions/setup-sccache/action.yml](.github/actions/setup-sccache/action.yml)
- [.github/actions/submodule-update-retry/action.yml](.github/actions/submodule-update-retry/action.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pr-board-sync-templates/README.md](.github/pr-board-sync-templates/README.md)
- [.github/pr-board-sync-templates/example-pr-checks-complete.yml](.github/pr-board-sync-templates/example-pr-checks-complete.yml)
- [.github/pr-board-sync-templates/example-pr-commit-status.yml](.github/pr-board-sync-templates/example-pr-commit-status.yml)
- [.github/pr-board-sync-templates/example-pr-maintenance.yml](.github/pr-board-sync-templates/example-pr-maintenance.yml)
- [.github/pr-board-sync-templates/example-pr-review-fork-apply.yml](.github/pr-board-sync-templates/example-pr-review-fork-apply.yml)
- [.github/pr-board-sync-templates/example-pr-sweep-nightly.yml](.github/pr-board-sync-templates/example-pr-sweep-nightly.yml)
- [.github/scripts/pr-assign.test.js](.github/scripts/pr-assign.test.js)
- [.github/scripts/pr-signal.test.js](.github/scripts/pr-signal.test.js)
- [.github/scripts/pr-write-identity.test.js](.github/scripts/pr-write-identity.test.js)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/check-python-core.yml](.github/workflows/check-python-core.yml)
- [.github/workflows/check-workflow-scripts.yml](.github/workflows/check-workflow-scripts.yml)
- [.github/workflows/ci-analytics.yml](.github/workflows/ci-analytics.yml)
- [.github/workflows/ci-falcor2-perf-bridge-smoke.yml](.github/workflows/ci-falcor2-perf-bridge-smoke.yml)
- [.github/workflows/ci-health.yml](.github/workflows/ci-health.yml)
- [.github/workflows/ci-rhi-test-container.yml](.github/workflows/ci-rhi-test-container.yml)
- [.github/workflows/ci-rhi-test.yml](.github/workflows/ci-rhi-test.yml)
- [.github/workflows/ci-slang-build-container.yml](.github/workflows/ci-slang-build-container.yml)
- [.github/workflows/ci-slang-build.yml](.github/workflows/ci-slang-build.yml)
- [.github/workflows/ci-slang-sanitizer.yml](.github/workflows/ci-slang-sanitizer.yml)
- [.github/workflows/ci-slang-static-unit-test.yml](.github/workflows/ci-slang-static-unit-test.yml)
- [.github/workflows/ci-slang-test-container.yml](.github/workflows/ci-slang-test-container.yml)
- [.github/workflows/ci-slang-test.yml](.github/workflows/ci-slang-test.yml)
- [.github/workflows/ci-slangpy-trigger-test.yml](.github/workflows/ci-slangpy-trigger-test.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude-ci-analysis.yml](.github/workflows/claude-ci-analysis.yml)
- [.github/workflows/claude-pr-review.yml](.github/workflows/claude-pr-review.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/pr-board-sync.md](.github/workflows/pr-board-sync.md)
- [.github/workflows/pr-board-sync.yml](.github/workflows/pr-board-sync.yml)
- [.github/workflows/pr-ci-complete.yml](.github/workflows/pr-ci-complete.yml)
- [.github/workflows/pr-commit-status.yml](.github/workflows/pr-commit-status.yml)
- [.github/workflows/pr-maintenance.yml](.github/workflows/pr-maintenance.yml)
- [.github/workflows/pr-review-fork-apply.yml](.github/workflows/pr-review-fork-apply.yml)
- [.github/workflows/pr-review-fork-bridge.yml](.github/workflows/pr-review-fork-bridge.yml)
- [.github/workflows/pr-sweep-nightly.yml](.github/workflows/pr-sweep-nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/scaler-release.yml](.github/workflows/scaler-release.yml)
- [.github/workflows/sccache-populate.yml](.github/workflows/sccache-populate.yml)
- [.github/workflows/slash-cleanup.yml](.github/workflows/slash-cleanup.yml)
- [.github/workflows/slash-command-dispatch.yml](.github/workflows/slash-command-dispatch.yml)
- [.github/workflows/slash-regenerate-cmdline-ref.yml](.github/workflows/slash-regenerate-cmdline-ref.yml)
- [.github/workflows/slash-regenerate-format.yml](.github/workflows/slash-regenerate-format.yml)
- [.github/workflows/slash-regenerate-publish.yml](.github/workflows/slash-regenerate-publish.yml)
- [.github/workflows/slash-regenerate-toc.yml](.github/workflows/slash-regenerate-toc.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [REVIEW.md](REVIEW.md)
- [docker/linux-gpu-ci.Dockerfile](docker/linux-gpu-ci.Dockerfile)
- [docker/print-env-info.sh](docker/print-env-info.sh)
- [docs/ci.md](docs/ci.md)
- [docs/maintainers/pr-review-board.md](docs/maintainers/pr-review-board.md)
- [docs/scripts/release-note.sh](docs/scripts/release-note.sh)
- [external/build-llvm.sh](external/build-llvm.sh)
- [extras/ci-gpu-stress-loop.py](extras/ci-gpu-stress-loop.py)
- [extras/ci/README.md](extras/ci/README.md)
- [extras/ci/analytics/ci_health.py](extras/ci/analytics/ci_health.py)
- [extras/ci/analytics/ci_hosted_runner_usage.py](extras/ci/analytics/ci_hosted_runner_usage.py)
- [extras/ci/analytics/ci_job_collector.py](extras/ci/analytics/ci_job_collector.py)
- [extras/ci/analytics/ci_post_status.py](extras/ci/analytics/ci_post_status.py)
- [extras/ci/analytics/ci_status.py](extras/ci/analytics/ci_status.py)
- [extras/ci/analytics/ci_visualization.py](extras/ci/analytics/ci_visualization.py)
- [extras/ci/analytics/pr_collector.py](extras/ci/analytics/pr_collector.py)
- [extras/ci/analytics/runner_config.json](extras/ci/analytics/runner_config.json)
- [extras/ci/analytics/tests/test_ci_analytics.py](extras/ci/analytics/tests/test_ci_analytics.py)
- [extras/ci/analyze-ci-parallelization.py](extras/ci/analyze-ci-parallelization.py)
- [extras/ci/ci-queue-status.py](extras/ci/ci-queue-status.py)
- [extras/ci/gh_api.py](extras/ci/gh_api.py)
- [extras/formatting.sh](extras/formatting.sh)
- [extras/git-worktree-add.sh](extras/git-worktree-add.sh)
- [extras/insttrace.py](extras/insttrace.py)
- [extras/scaler/README.md](extras/scaler/README.md)
- [extras/scaler/cmd/scaler/main.go](extras/scaler/cmd/scaler/main.go)
- [extras/scaler/cmd/scaler/main_test.go](extras/scaler/cmd/scaler/main_test.go)
- [extras/scaler/deploy/install-auto-update.sh](extras/scaler/deploy/install-auto-update.sh)
- [extras/scaler/deploy/scaler-auto-update.service](extras/scaler/deploy/scaler-auto-update.service)
- [extras/scaler/deploy/scaler-auto-update.timer](extras/scaler/deploy/scaler-auto-update.timer)
- [extras/scaler/deploy/scaler-linux-analytics.service](extras/scaler/deploy/scaler-linux-analytics.service)
- [extras/scaler/deploy/scaler-linux-build.service](extras/scaler/deploy/scaler-linux-build.service)
- [extras/scaler/deploy/scaler-linux-sm80plus.service](extras/scaler/deploy/scaler-linux-sm80plus.service)
- [extras/scaler/deploy/scaler-linux.service](extras/scaler/deploy/scaler-linux.service)
- [extras/scaler/deploy/scaler-windows-build.service](extras/scaler/deploy/scaler-windows-build.service)
- [extras/scaler/deploy/scaler-windows.service](extras/scaler/deploy/scaler-windows.service)
- [extras/scaler/deploy/scaler.env.example](extras/scaler/deploy/scaler.env.example)
- [extras/scaler/deploy/setup-scaler-host.sh](extras/scaler/deploy/setup-scaler-host.sh)
- [extras/scaler/deploy/update-scaler-from-github-artifact.sh](extras/scaler/deploy/update-scaler-from-github-artifact.sh)
- [extras/scaler/deploy/update-scaler.sh](extras/scaler/deploy/update-scaler.sh)
- [extras/scaler/go.mod](extras/scaler/go.mod)
- [extras/scaler/go.sum](extras/scaler/go.sum)
- [extras/scaler/internal/gcp/manager.go](extras/scaler/internal/gcp/manager.go)
- [extras/scaler/internal/gcp/manager_test.go](extras/scaler/internal/gcp/manager_test.go)
- [extras/scaler/internal/gcp/startup.ps1](extras/scaler/internal/gcp/startup.ps1)
- [extras/scaler/internal/gcp/startup.sh](extras/scaler/internal/gcp/startup.sh)
- [tests/autodiff/callable-constraint-witness-rollback.slang](tests/autodiff/callable-constraint-witness-rollback.slang)
- [tools/compile-perf/benchview.py](tools/compile-perf/benchview.py)
- [tools/compile-perf/confirm.py](tools/compile-perf/confirm.py)
- [tools/compile-perf/new_release_check.py](tools/compile-perf/new_release_check.py)
- [tools/compile-perf/slack_status.py](tools/compile-perf/slack_status.py)
- [tools/compile-perf/tests/__init__.py](tools/compile-perf/tests/__init__.py)
- [tools/compile-perf/tests/test_benchview.py](tools/compile-perf/tests/test_benchview.py)
- [tools/compile-perf/tests/test_confirmation.py](tools/compile-perf/tests/test_confirmation.py)
- [tools/compile-perf/tests/test_new_release_check.py](tools/compile-perf/tests/test_new_release_check.py)
- [tools/compile-perf/tests/test_sampling.py](tools/compile-perf/tests/test_sampling.py)

</details>



## Purpose and Scope

This page describes Slang’s GitHub Actions CI/CD infrastructure: workflow orchestration, reusable build and test jobs, containerized GPU testing, build caching, CI health reporting, runner-pool integration, PR board automation, formatting checks, and Claude Code configuration. The main CI workflow filters changes and gates work before build jobs run; reusable workflows hold much of the platform-specific build and test logic. [`.github/workflows/ci.yml:1-18`]() [`.github/workflows/README.md:42-62`]()

For test framework internals, see [7.1 Test Framework Architecture](). For CMake configuration, see [7.4 CMake Build System](). For release packaging, see [7.8 Release Process & Packaging](). Sources: [`.github/workflows/ci.yml:1-18`]() [`.github/workflows/README.md:42-62`]()

## CI/CD Architecture Overview

The CI entry-point is `.github/workflows/ci.yml`. It is triggered by manual dispatch, merge-queue checks, and selected pull-request events targeting `master`. Its concurrency group is based on workflow and ref, and it cancels in-progress work for non-push events. Before build and test work, the `filter` job checks changed paths; for pull requests it compares against the base branch, and for other events it compares against the prior commit. A failed diff is handled conservatively by allowing CI to run. [`.github/workflows/ci.yml:1-51`]()

The workflow also defines `wait-for-human-priority`, a lightweight gate that throttles only the `nv-slang-bot[bot]`’s `workflow_dispatch` runs. Other runs proceed without yielding. Build jobs depend on the filter and priority gate, with an explicit condition to permit the gate’s successful or skipped result. [`.github/workflows/ci.yml:53-117`]() [`.github/workflows/ci.yml:136-147`]()

### Workflow Orchestration

**Diagram: CI event and reusable-workflow relationships**

```mermaid
flowchart LR
    Events["workflow_dispatch, merge_group, pull_request"] --> CI[".github/workflows/ci.yml"]
    CI --> Filter["filter: diff and docs-only decision"]
    Filter --> Priority["wait-for-human-priority"]
    Priority --> Build["ci-slang-build.yml or ci-slang-build-container.yml"]
    Build --> Test["ci-slang-test.yml or ci-slang-test-container.yml"]
    Build --> Artifacts["build artifacts"]
    Artifacts --> Test
```

The relationships shown here describe the roles of the entry-point and reusable workflow files. The supplied CI excerpt shows the initial filter, priority gate, and the first build-job call; the workflow README documents the general caller/reusable-workflow pattern and build/test workflow families. [`.github/workflows/ci.yml:1-18`]() [`.github/workflows/ci.yml:136-147`]() [`.github/workflows/README.md:42-62`]() Sources: [`.github/workflows/ci.yml:1-18`]() [`.github/workflows/ci.yml:53-147`]() [`.github/workflows/README.md:42-62`]()

### Workflow naming and reuse

The workflow README describes a naming convention in which prefixes group related workflows: `ci-` for CI infrastructure, `check-` for focused checks, `pr-` for PR-board automation, `nightly-` for scheduled suites, `claude-` for Claude-driven automation, and `scaler-` for the GCP runner scaler binary and deployment artifact. It also describes the common structure: a caller declares triggers, while a `workflow_call` reusable workflow contains shared build or test logic. [`.github/workflows/README.md:12-40`]() [`.github/workflows/README.md:42-62`]()

**Diagram: Workflow names mapped to reusable workflow entities**

```mermaid
flowchart LR
    CI["ci.yml"] --> Build["ci-slang-build.yml"]
    CI --> ContainerBuild["ci-slang-build-container.yml"]
    CI --> Test["ci-slang-test.yml"]
    CI --> ContainerTest["ci-slang-test-container.yml"]
    Populate["sccache-populate.yml"] --> Build
    NightlyCoverage["nightly-slang-coverage-test.yml"] --> Coverage["ci-slang-coverage-test.yml"]
    BoardCallers["pr-maintenance.yml, pr-ci-complete.yml, pr-commit-status.yml, pr-sweep-nightly.yml"] --> Board["pr-board-sync.yml"]
```

This maps system-level workflow names to the workflow files identified by the workflow README. It illustrates documented relationships, not every caller or trigger in the repository. [`.github/workflows/README.md:42-62`]() [`.github/workflows/README.md:64-89`]() Sources: [`.github/workflows/README.md:42-89`]()

## Build Matrix and Runner Selection

The main workflow delegates Linux x86_64 builds to `ci-slang-build-container.yml`; its comments describe runner selection through the `LINUX_BUILD_RUNS_ON` repository variable. When unset, the workflow uses GitHub-hosted `ubuntu-22.04`; when set, it can select a self-hosted GCP pool. The `container-user` value must match the runner’s workspace owner: the reusable workflow defaults to UID:GID `1001:1001`, and the caller’s comments describe UID:GID `1003` for its GCP build image. [`.github/workflows/ci.yml:119-147`]() [`.github/workflows/ci-slang-build-container.yml:5-20`]()

The reusable build workflow accepts `os`, `compiler`, `platform`, `config`, and `runs-on`, plus options such as `build-llvm`, `server-count`, `save-sccache`, and an artifact-name suffix. The main CI excerpt provided here does not show the complete caller matrix, so this page does not enumerate its full set of CI build combinations. [`.github/workflows/ci-slang-build.yml:3-46`]()

The separate release workflow defines a platform matrix spanning Linux, Windows, and macOS, with x86_64 and aarch64 builds, plus Linux WASM. It excludes WASM for Windows and macOS, and uses per-entry runner and compiler selections. This release matrix should not be mistaken for the complete PR CI matrix. [`.github/workflows/release.yml:10-85`]()

| Workflow or input | Role |
|---|---|
| `ci.yml` | Entry point; filters changes and gates work before build jobs. [`.github/workflows/ci.yml:1-18`]() [`.github/workflows/ci.yml:53-147`]() |
| `ci-slang-build.yml` | Reusable build workflow with platform, compiler, configuration, and runner inputs. [`.github/workflows/ci-slang-build.yml:3-50`]() |
| `ci-slang-build-container.yml` | Reusable Linux container build workflow, including a configurable container UID:GID. [`.github/workflows/ci-slang-build-container.yml:3-38`]() |
| `ci-slang-test.yml` | Reusable test workflow with inputs for CPU/GPU API filtering and test-server count. [`.github/workflows/ci-slang-test.yml:3-61`]() |
| `ci-slang-test-container.yml` | Reusable GPU-container test workflow with GPU tier and runner inputs. [`.github/workflows/ci-slang-test-container.yml:3-28`]() |
| `release.yml` | Tagged/manual release workflow with its own OS/platform matrix. [`.github/workflows/release.yml:1-20`]() |

Sources: [`.github/workflows/ci.yml:119-147`]() [`.github/workflows/ci-slang-build.yml:3-50`]() [`.github/workflows/ci-slang-build-container.yml:3-38`]() [`.github/workflows/ci-slang-test.yml:3-61`]() [`.github/workflows/ci-slang-test-container.yml:3-28`]() [`.github/workflows/release.yml:1-20`]()

## Container-Based CI, GPU Testing, and Runner Autoscaler

### GPU test container

`ci-slang-test-container.yml` runs `test-slang` in `ghcr.io/shader-slang/slang-linux-gpu-ci:v1.7.0`. The container is given GPU access, `/dev/dri`, NVIDIA driver capabilities, and mounted NVIDIA and core-dump directories. The workflow runs `nvidia-smi` as a health check before testing and configures a Vulkan ICD through the `setup-vulkan-icd` action. [`.github/workflows/ci-slang-test-container.yml:29-71`]() [`.github/workflows/ci-slang-test-container.yml:88-95`]()

The workflow’s comments explain its Vulkan ICD choice: it uses `libEGL_nvidia.so.0` directly rather than the default `libGLX_nvidia.so.0` path to avoid an intermittent EGL initialization crash in the described driver configuration. The container job downloads the build artifact, prepares the binary and library paths, then invokes `slang-test`. [`.github/workflows/ci-slang-test-container.yml:32-38`]() [`.github/workflows/ci-slang-test-container.yml:93-118`]() [`.github/workflows/ci-slang-test-container.yml:125-139`]()

The GPU test workflow distinguishes `t4` and `sm80plus` tiers. The `t4` tier selects GPU APIs, applies a tier-specific skip list, and adds Linux GPU expected failures. The `sm80plus` tier runs a narrower cooperative-matrix and neural test subset with Vulkan and CUDA APIs. When `server-count` exceeds one, it enables the test server and supplies that count. [`.github/workflows/ci-slang-test-container.yml:141-168`]()

### Containerized Linux build

`ci-slang-build-container.yml` uses the same versioned GPU CI container image for a Linux CUDA build. It restores the sccache cache, configures LLVM, enables CUDA, disables PCH, points CMake compiler launchers at `sccache`, and builds using the selected configuration. It also checks disk space and verifies the expected CUDA linkage in `librender-test-tool.so`. [`.github/workflows/ci-slang-build-container.yml:22-38`]() [`.github/workflows/ci-slang-build-container.yml:77-117`]() [`.github/workflows/ci-slang-build-container.yml:119-157`]()

### Runner autoscaler (`extras/scaler`)

The workflow documentation identifies `scaler-` as the prefix for the GCP runner scaler binary and its auto-deployment artifact. The GPU test workflow’s default runner labels require `Linux`, `self-hosted`, `GPU`, and `GCP`; its comments say this is intended to select the GCP scaler-managed pool rather than other hosts that share some labels. The supplied file excerpts do not include the scaler implementation, so details of its manager, VM lifecycle, or queue-polling functions are not specified here. [`.github/workflows/README.md:12-34`]() [`.github/workflows/ci-slang-test-container.yml:13-19`]()

**Diagram: GPU test workflow entities and execution path**

```mermaid
flowchart LR
    Caller["ci.yml"] --> TestWorkflow["ci-slang-test-container.yml"]
    TestWorkflow --> Runner["runs-on: Linux, self-hosted, GPU, GCP"]
    Runner --> Container["ghcr.io/shader-slang/slang-linux-gpu-ci:v1.7.0"]
    Container --> Health["nvidia-smi GPU health check"]
    Health --> Vulkan["setup-vulkan-icd"]
    Vulkan --> Artifact["download slang-tests-linux-x86_64-gcc artifact"]
    Artifact --> Tier["gpu-tier: t4 or sm80plus"]
    Tier --> Test["slang-test"]
```

The diagram connects workflow identifiers and step names to the documented runner, container, artifact, and test-tier flow. [`.github/workflows/ci-slang-test-container.yml:13-19`]() [`.github/workflows/ci-slang-test-container.yml:29-71`]() [`.github/workflows/ci-slang-test-container.yml:88-118`]() [`.github/workflows/ci-slang-test-container.yml:125-168`]() Sources: [`.github/workflows/ci-slang-test-container.yml:13-19`]() [`.github/workflows/ci-slang-test-container.yml:29-71`]() [`.github/workflows/ci-slang-test-container.yml:88-168`]() [`.github/workflows/README.md:12-34`]()

## Build Acceleration with `sccache`

The reusable build workflow restores a GitHub Actions cache whose key includes OS, compiler, platform, configuration, and commit SHA; restore keys allow a compatible prefix match. Cache restoration is marked `continue-on-error`, because the workflow treats sccache as a build accelerator rather than a correctness dependency: a cache failure should result in a slower build, not a failed build. [`.github/workflows/ci-slang-build.yml:85-98`]()

The build workflow calls the local `setup-sccache` action after cache restoration. It reports cache statistics around the build when `sccache` is available, with a `ccache` fallback for reporting. The container build uses `/tmp/.cache/sccache`, restores by Linux/GCC/x86_64/configuration, and sets both `CMAKE_C_COMPILER_LAUNCHER` and `CMAKE_CXX_COMPILER_LAUNCHER`. That container build disables PCH because of a known incompatibility. [`.github/workflows/ci-slang-build.yml:107-110`]() [`.github/workflows/ci-slang-build.yml:171-179`]() [`.github/workflows/ci-slang-build-container.yml:82-107`]() [`.github/workflows/ci-slang-build-container.yml:136-149`]()

The standard build workflow skips Google Cloud authentication for fork pull requests; otherwise, it uses Workload Identity for the configured service account. The container build uses the same fork-aware authentication pattern before setup of sccache and LLVM. [`.github/workflows/ci-slang-build.yml:56-58`]() [`.github/workflows/ci-slang-build.yml:99-105`]() [`.github/workflows/ci-slang-build-container.yml:40-41`]() [`.github/workflows/ci-slang-build-container.yml:95-101`]()

**Diagram: sccache restore-to-build data flow**

```mermaid
flowchart LR
    Cache["actions/cache/restore"]
    Setup["setup-sccache"]
    Configure["CMAKE_C_COMPILER_LAUNCHER and CMAKE_CXX_COMPILER_LAUNCHER"]
    Build["cmake --build"]
    Stats["sccache --show-stats"]
    Cache --> Setup --> Configure --> Build --> Stats
    Cache -. "cache errors do not fail build" .-> Build
```

The diagram reflects the restore/setup/build sequence and the documented best-effort cache behavior. [`.github/workflows/ci-slang-build.yml:85-110`]() [`.github/workflows/ci-slang-build-container.yml:82-107`]() [`.github/workflows/ci-slang-build-container.yml:136-149`]() Sources: [`.github/workflows/ci-slang-build.yml:85-110`]() [`.github/workflows/ci-slang-build.yml:171-179`]() [`.github/workflows/ci-slang-build-container.yml:82-107`]() [`.github/workflows/ci-slang-build-container.yml:136-149`]()

## Test Execution and Validation

The reusable `ci-slang-test.yml` accepts platform and configuration inputs, test-server count, debug-layer control, CPU-only and GPU-API-only filters, GPU tier, and optional user-skill validation. It checks out the repository, cleans inherited self-hosted-runner checkout state, performs common test setup, and then assembles `slang-test` arguments. [`.github/workflows/ci-slang-test.yml:3-61`]() [`.github/workflows/ci-slang-test.yml:81-118`]() [`.github/workflows/ci-slang-test.yml:139-175`]()

The workflow sets SPIR-V validation environment variables and disables AVX-512 for the tests to avoid reported virtual-machine host-detection issues. It enables Vulkan validation layers only when the job is not CPU-only and debug layers are enabled. It also rejects simultaneous `cpu-only` and `gpu-api-only` inputs because those filters are mutually exclusive. [`.github/workflows/ci-slang-test.yml:139-164`]()

The GPU container workflow retains no-API tests while filtering GPU API coverage, and applies tier-specific roots or skip lists. For multiple test servers, it appends `-use-test-server` and `-server-count`; debug configurations add a debug skip list to reduce test time. [`.github/workflows/ci-slang-test-container.yml:141-173`]()

| Test setting | Workflow behavior |
|---|---|
| `cpu-only` | Restricts `slang-test` to CPU and LLVM backends, as documented by the input description. [`.github/workflows/ci-slang-test.yml:38-42`]() |
| `gpu-api-only` | Restricts to GPU APIs while retaining no-API tests, as documented by the input description. [`.github/workflows/ci-slang-test.yml:48-52`]() |
| `t4` | Uses GPU APIs, a T4 skip list, and Linux GPU expected-failure list. [`.github/workflows/ci-slang-test-container.yml:141-152`]() |
| `sm80plus` | Runs a narrower cooperative-matrix/neural subset with Vulkan and CUDA. [`.github/workflows/ci-slang-test-container.yml:153-158`]() |
| `server-count > 1` | Enables the test server and passes the configured server count. [`.github/workflows/ci-slang-test-container.yml:165-168`]() |

Sources: [`.github/workflows/ci-slang-test.yml:3-61`]() [`.github/workflows/ci-slang-test.yml:81-118`]() [`.github/workflows/ci-slang-test.yml:139-175`]() [`.github/workflows/ci-slang-test-container.yml:125-173`]()

## CI Analytics, Health Monitoring, and PR Board Automation

### Analytics and health monitoring

`extras/ci/analytics/ci_health.py` describes itself as a health-page generator. It queries live runner status and queue depth through `ci-queue-status.py`, and generates `health.html` for the analytics dashboard. The file is intended to run on a 15-minute schedule separately from full nightly analytics generation. [ `extras/ci/analytics/ci_health.py:1-14` ]()

The script imports page-rendering components from `ci_visualization` and hosted-runner usage sampling from `ci_hosted_runner_usage`. It defines GCP GPU quota defaults for T4 and L4 metrics and provides `load_gpu_quota_metrics()` to read optional configuration from `runner_config.json`, falling back to defaults if configuration is absent or invalid. `fetch_gpu_quota()` queries configured regions using `gcloud compute regions describe`. [ `extras/ci/analytics/ci_health.py:24-62` ]() [ `extras/ci/analytics/ci_health.py:87-148` ]() [ `extras/ci/analytics/ci_health.py:151-203` ]()

The CI workflow’s `wait-for-human-priority` job can use the `ANALYTICS_RUNS_ON` repository variable to select a runner pool, defaulting to `ubuntu-latest`. Its comments note that it shares this variable with `ci-health.yml` and explain the operational reason for keeping monitoring off a constrained runner pool where possible. [`.github/workflows/ci.yml:67-89`]()

### PR board automation

The workflow README describes PR board synchronization as an engine with thin caller workflows. It names `pr-board-sync.yml` as the engine and identifies caller workflows including `pr-maintenance.yml`, `pr-ci-complete.yml`, `pr-commit-status.yml`, and `pr-sweep-nightly.yml`. It also documents relay workflows for fork review events and explains that the relay pattern is used when an event lacks permissions or is not delivered directly. [`.github/workflows/README.md:64-89`]()

**Diagram: CI health and PR board code-entity relationships**

```mermaid
flowchart LR
    HealthWorkflow["ci-health.yml"] --> HealthScript["extras/ci/analytics/ci_health.py"]
    HealthScript --> QueueStatus["ci-queue-status.py"]
    HealthScript --> Visualization["ci_visualization.py"]
    HealthScript --> RunnerUsage["ci_hosted_runner_usage.py"]
    HealthScript --> RunnerConfig["runner_config.json"]
    BoardCallers["pr-maintenance.yml, pr-ci-complete.yml, pr-commit-status.yml, pr-sweep-nightly.yml"] --> BoardEngine["pr-board-sync.yml"]
    ForkReview["pr-review-fork-bridge.yml"] --> Apply["pr-review-fork-apply.yml"]
    Apply --> BoardCallers
```

This diagram associates the workflow and script names stated in the supplied health-script excerpt and workflow README. [ `extras/ci/analytics/ci_health.py:1-14` ]() [ `extras/ci/analytics/ci_health.py:24-50` ]() [`.github/workflows/README.md:64-89`]() Sources: [`extras/ci/analytics/ci_health.py:1-14`]() [`extras/ci/analytics/ci_health.py:24-50`]() [`.github/workflows/README.md:64-89`]()

Sources: [`extras/ci/analytics/ci_health.py:1-14`]() [`extras/ci/analytics/ci_health.py:24-50`]() [`extras/ci/analytics/ci_health.py:87-203`]() [`.github/workflows/ci.yml:67-89`]() [`.github/workflows/README.md:64-89`]()

## Code Formatting and Validation Checks

`CLAUDE.md` instructs contributors to run `./extras/formatting.sh` before committing and identifies `./extras/formatting.sh --check-only` as a non-modifying check. The formatting script itself was not included in the supplied file contents, so its internal checks are not detailed here. [`CLAUDE.md:81-84`]()

The reusable build workflow includes focused validation steps. On Linux debug builds it runs `extras/check-ir-stable-names-gh-actions.sh`; on Linux debug pull-request builds it runs `extras/check-inst-version-changes.sh`, and uploads the result artifact if the script reports one was created. [`.github/workflows/ci-slang-build.yml:122-143`]()

Sources: [`CLAUDE.md:81-84`]() [`.github/workflows/ci-slang-build.yml:122-143`]()

## Claude AI Agent Configuration

`CLAUDE.md` is the repository guidance file for Claude Code. The supplied portion covers build commands and presets, sccache usage, formatting expectations, and a problem-solving methodology emphasizing root-cause analysis and principled changes. [`CLAUDE.md:6-20`]() [`CLAUDE.md:22-83`]() [`CLAUDE.md:105-137`]()

The `.github/workflows/claude.yml` workflow is named “ClaudeCode - Slang Assistant.” It supports manual dispatch, comments, issue events, and pull-request review events. Its job condition allows manual runs, issues assigned to `claude`, issues labeled `claude`, or events whose relevant text contains `@claude`. The workflow comments explain why a pull-request label trigger was removed: it could load a workflow modified by a PR. [`.github/workflows/claude.yml:1-42`]()

The workflow grants contents, pull-request, and issue write permissions, as well as Actions read and OIDC token permissions. It chooses its runner through `CLAUDE_RUNNER`, defaulting to a Windows self-hosted `GCP-T4` runner, and uses an issue/PR/run-specific concurrency group with cancellation enabled. It also configures authentication variables and includes Windows setup for Bash, `jq`, and Claude Code. [`.github/workflows/claude.yml:3-8`]() [`.github/workflows/claude.yml:44-57`]() [`.github/workflows/claude.yml:59-108`]()

Sources: [`CLAUDE.md:6-20`]() [`CLAUDE.md:22-83`]() [`CLAUDE.md:105-137`]() [`.github/workflows/claude.yml:1-57`]() [`.github/workflows/claude.yml:59-108`]()

## Release and Packaging

The release workflow is triggered manually or by tags matching its version-tag pattern. Its release matrix covers Linux, Windows, and macOS configurations, with platform-specific exclusions and runner/compiler selections. [`.github/workflows/release.yml:1-26`]() [`.github/workflows/release.yml:41-85`]()

For the WASM matrix entry, the workflow installs a pinned Emscripten SDK version, configures with the `emscripten` preset, disables the Slang LLVM flavor, and builds the `slang-wasm` target. For other matrix entries, it configures and builds Slang using the selected platform and configuration. [`.github/workflows/release.yml:147-184`]() [`.github/workflows/release.yml:186-186`]()

Sources: [`.github/workflows/release.yml:1-26`]() [`.github/workflows/release.yml:41-85`]() [`.github/workflows/release.yml:147-186`]()

---

# Page: Release Process & Packaging

# Release Process & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/common-setup/action.yml](.github/actions/common-setup/action.yml)
- [.github/actions/common-test-setup/action.yml](.github/actions/common-test-setup/action.yml)
- [.github/actions/setup-llvm-from-gcs/action.yml](.github/actions/setup-llvm-from-gcs/action.yml)
- [.github/actions/setup-sccache/action.yml](.github/actions/setup-sccache/action.yml)
- [.github/actions/submodule-update-retry/action.yml](.github/actions/submodule-update-retry/action.yml)
- [.github/workflows/ci-rhi-test-container.yml](.github/workflows/ci-rhi-test-container.yml)
- [.github/workflows/ci-rhi-test.yml](.github/workflows/ci-rhi-test.yml)
- [.github/workflows/ci-slang-build-container.yml](.github/workflows/ci-slang-build-container.yml)
- [.github/workflows/ci-slang-build.yml](.github/workflows/ci-slang-build.yml)
- [.github/workflows/ci-slang-sanitizer.yml](.github/workflows/ci-slang-sanitizer.yml)
- [.github/workflows/ci-slang-static-unit-test.yml](.github/workflows/ci-slang-static-unit-test.yml)
- [.github/workflows/ci-slang-test-container.yml](.github/workflows/ci-slang-test-container.yml)
- [.github/workflows/ci-slang-test.yml](.github/workflows/ci-slang-test.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sccache-populate.yml](.github/workflows/sccache-populate.yml)
- [cmake/RegenerateDllExports.cmake](cmake/RegenerateDllExports.cmake)
- [docker/linux-gpu-ci.Dockerfile](docker/linux-gpu-ci.Dockerfile)
- [docker/print-env-info.sh](docker/print-env-info.sh)
- [docs/ci.md](docs/ci.md)
- [docs/design/README.md](docs/design/README.md)
- [docs/design/autodiff.md](docs/design/autodiff.md)
- [docs/design/autodiff/basics.md](docs/design/autodiff/basics.md)
- [docs/design/autodiff/decorators.md](docs/design/autodiff/decorators.md)
- [docs/design/autodiff/ir-overview.md](docs/design/autodiff/ir-overview.md)
- [docs/design/autodiff/types.md](docs/design/autodiff/types.md)
- [docs/design/capabilities.md](docs/design/capabilities.md)
- [docs/design/casting.md](docs/design/casting.md)
- [docs/design/coding-conventions.md](docs/design/coding-conventions.md)
- [docs/design/decl-refs.md](docs/design/decl-refs.md)
- [docs/design/existential-types.md](docs/design/existential-types.md)
- [docs/design/experimental.md](docs/design/experimental.md)
- [docs/design/interfaces.md](docs/design/interfaces.md)
- [docs/design/ir.md](docs/design/ir.md)
- [docs/design/overview.md](docs/design/overview.md)
- [external/build-llvm.sh](external/build-llvm.sh)
- [extras/ci-gpu-stress-loop.py](extras/ci-gpu-stress-loop.py)
- [extras/macos-notarize.json](extras/macos-notarize.json)
- [extras/macos-sign.json](extras/macos-sign.json)
- [slang-tag-version.h.in](slang-tag-version.h.in)

</details>



## Purpose and Scope

This page documents the release workflow and build configuration visible in the supplied repository sources. It covers release triggers, the platform matrix, generator bootstrap, platform-specific build setup, and the point at which macOS signing and notarization are invoked. The supplied release-workflow excerpt ends during the signing step, so it does not establish the signing implementation, packaging commands, artifact names or destinations, or REUSE validation behavior. [`.github/workflows/release.yml:1-191`]()  

Sources: `.github/workflows/release.yml:1-191`

## Release Workflow Overview

`.github/workflows/release.yml` defines a `Release` workflow that can be started manually or by pushing a tag matching `v20[2-9][0-9].[0-9]*`. Its release job uses a matrix across operating systems and target platforms, with Windows and macOS WebAssembly combinations excluded. [`.github/workflows/release.yml:1-20`]() The workflow checks out the repository recursively with full history and tags, then calls the local `common-setup` action with the matrix’s OS, compiler, platform, and configuration values. [`.github/workflows/release.yml:91-106`]()

### Release Process Data Flow

```mermaid
flowchart TD
    Triggers["workflow_dispatch or matching version-tag push"] --> Matrix["release matrix: OS and platform"]
    Matrix --> Checkout["checkout: recursive submodules and tags"]
    Checkout --> Setup["common-setup: OS, compiler, platform, config"]
    Setup --> Generators["build and install generators"]
    Generators --> BuildChoice{"platform is wasm?"}
    BuildChoice -->|"yes"| Wasm["configure with emscripten and build slang-wasm"]
    BuildChoice -->|"no"| Native["configure default preset and build release"]
    Native --> MacGate{"macOS tag release?"}
    Wasm --> End["workflow excerpt does not show later packaging"]
    MacGate -->|"yes"| Sign["Sign and notarize binaries step"]
    MacGate -->|"no"| End
    Sign --> End
```

Sources: `.github/workflows/release.yml:1-20`, `.github/workflows/release.yml:91-106`, `.github/workflows/release.yml:123-127`, `.github/workflows/release.yml:147-190`

### Natural-Language Concepts Mapped to Code Entities

This diagram connects release concepts to workflow entities that can be searched directly in the repository. The diagram only maps concepts supported by the supplied excerpts; it does not imply a particular packaging or licensing implementation.

```mermaid
flowchart LR
    Trigger["manual or version-tag release"] --> Workflow[".github/workflows/release.yml"]
    PlatformBuild["platform-specific build"] --> Matrix["release job strategy matrix"]
    ToolBootstrap["host generator bootstrap"] --> GeneratorStep["Build Slang generators step"]
    WebAssemblyBuild["WebAssembly build"] --> WasmBranch["matrix.platform == wasm branch"]
    MacSigning["macOS signing and notarization gate"] --> NotarizeStep["Sign and notarize binaries step"]
    SharedSetup["shared build environment"] --> CommonSetup[".github/actions/common-setup/action.yml"]
```

Sources: `.github/workflows/release.yml:1-20`, `.github/workflows/release.yml:98-127`, `.github/workflows/release.yml:142-190`, `.github/actions/common-setup/action.yml:1-36`

## Release Triggers and Build Matrix

The workflow starts on `workflow_dispatch` or a push of a tag matching `v20[2-9][0-9].[0-9]*`. Its matrix sets `config: [release]` and includes `linux`, `macos`, and `windows` operating systems with `x86_64`, `aarch64`, and `wasm` platform values. It excludes Windows and macOS WebAssembly combinations. [`.github/workflows/release.yml:1-20`]()

| OS | Platform | Runner | Compiler | Matrix-specific details |
|---|---|---|---|---|
| Linux | `x86_64` | `ubuntu-22.04` | `gcc` | LLVM enabled in an included matrix entry. [`.github/workflows/release.yml:21-26`]() [`.github/workflows/release.yml:70-71`]() |
| Linux | `aarch64` | `ubuntu-22.04-arm` | `gcc` | Included as a Linux ARM build. [`.github/workflows/release.yml:27-32`]() |
| Linux | `wasm` | `ubuntu-22.04` | `gcc` | LLVM disabled. [`.github/workflows/release.yml:33-39`]() |
| Windows | `x86_64` | `windows-latest` | `cl` | `arch: amd64`; LLVM enabled in an included matrix entry. [`.github/workflows/release.yml:41-46`]() [`.github/workflows/release.yml:72-77`]() |
| Windows | `aarch64` | `windows-latest` | `cl` | `arch: amd64_arm64`; CUDA disabled by an extra CMake flag. [`.github/workflows/release.yml:47-54`]() |
| macOS | `x86_64` | `macos-latest` | `clang` | `arch: x86_64`. [`.github/workflows/release.yml:55-61`]() |
| macOS | `aarch64` | `macos-latest` | `clang` | `arch: arm64`; LLVM enabled in an included matrix entry. [`.github/workflows/release.yml:62-68`]() [`.github/workflows/release.yml:78-83`]() |

The matrix sets `fail-fast: false`, allowing other matrix jobs to continue if one fails. [`.github/workflows/release.yml:84-85`]() `common-setup` receives the matrix OS, compiler, platform, configuration, and LLVM setting; the release workflow explicitly disables cached LLVM setup for that action call. [`.github/workflows/release.yml:98-107`]()

Sources: `.github/workflows/release.yml:1-20`, `.github/workflows/release.yml:21-85`, `.github/workflows/release.yml:91-106`

## Build Process Implementation

### Generator Bootstrap

Before the main build, the release job configures the `generators` workflow preset with a fresh build directory, then installs the `generators` component under `build-platform-generators`. The later Slang configuration passes `build-platform-generators/bin` through `SLANG_GENERATORS_PATH`. [`.github/workflows/release.yml:123-127`]() [`.github/workflows/release.yml:176-178`]()

### Native Release Configuration

For non-WASM matrix entries, the workflow configures the `default` preset with `--fresh`. It disables examples, enables release LTO, disables standard-module development build mode, and sets the Slang LLVM flavor according to `matrix.build-slang-llvm`: `USE_SYSTEM_LLVM` when true and `DISABLE` otherwise. It then builds the matrix configuration preset. [`.github/workflows/release.yml:171-186`]()

Before that configuration, the workflow calls `setup-llvm-from-gcs` only when the matrix enables Slang LLVM. The call uses `build-if-missing: "true"` and `upload-if-missing: "false"`, so this release workflow may build a missing LLVM installation but does not publish it through that action. [`.github/workflows/release.yml:108-121`]()

### Host and Target Toolchain Setup

The shared `common-setup` action initializes Windows development tools using the runner host architecture. Its comments explain that release jobs use this initial toolchain to build host generators before switching to an explicit cross-compilation toolchain. [`.github/actions/common-setup/action.yml:38-54`]() The release workflow separately configures Windows development tools with the matrix `arch`, and sets `CMAKE_OSX_ARCHITECTURES` from the matrix architecture on macOS. [`.github/workflows/release.yml:129-146`]()

Sources: `.github/workflows/release.yml:108-127`, `.github/workflows/release.yml:129-186`, `.github/actions/common-setup/action.yml:38-54`

## WebAssembly Build

The WebAssembly branch is selected when `matrix.platform` is `wasm`. It installs TypeScript `5.9.3`, clones `emsdk`, installs and activates Emscripten SDK version `6.0.0`, then configures CMake through `emcmake` with the `emscripten` preset. That configuration supplies the generators path, enables user skills, and disables the Slang LLVM flavor. The workflow builds the `slang-wasm` target in Release configuration and exits the build step. [`.github/workflows/release.yml:147-168`]()

| Stage | Release workflow behavior |
|---|---|
| TypeScript setup | Installs `typescript@5.9.3` and prints the compiler version. [`.github/workflows/release.yml:149-152`]() |
| Emscripten setup | Installs and activates emsdk `6.0.0`, then sources `emsdk_env.sh`. [`.github/workflows/release.yml:152-161`]() |
| CMake configure | Uses `emcmake cmake`, the `emscripten` preset, the generator path, and `SLANG_SLANG_LLVM_FLAVOR=DISABLE`. [`.github/workflows/release.yml:162-166`]() |
| Build | Builds target `slang-wasm` with Release configuration. [`.github/workflows/release.yml:167`]() |

Sources: `.github/workflows/release.yml:147-168`

## Code Signing and macOS Notarization

The workflow declares a `Sign and notarize binaries` step conditional on both `matrix.os == 'macos'` and a tag reference beginning with `refs/tags/v`. [`.github/workflows/release.yml:188-190`]() The supplied excerpt stops at the step’s environment declaration; it does not show the commands, credentials, signing configuration, notarization submission or result handling, or any relationship between this step and packaging. Those details cannot be inferred from the available lines.

Sources: `.github/workflows/release.yml:188-191`

## Packaging and Artifact Distribution

The supplied release-workflow excerpt does not include the workflow’s packaging or artifact-upload implementation. In particular, it does not substantiate claims about CPack, archive formats, debug-symbol archives, release asset names, or upload destinations. Those details require the remaining release-workflow source, which is outside the provided lines. [`.github/workflows/release.yml:1-191`]()

Sources: `.github/workflows/release.yml:1-191`

## Licensing and REUSE Compliance

The requested licensing scope includes REUSE compliance and `LICENSES/`, but the supplied file contents do not include `REUSE.toml`, the contents of `LICENSES/`, or a licensing-validation workflow. Consequently, this page cannot document license identifiers, license-text inventory, attribution conventions, or CI enforcement behavior without making unsupported claims.

Sources: `.github/workflows/release.yml:1-191`

---

# Page: Coverage & Performance Benchmarking

# Coverage & Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-slang-coverage-test.yml](.github/workflows/ci-slang-coverage-test.yml)
- [.github/workflows/nightly-mdl-perf-test.yml](.github/workflows/nightly-mdl-perf-test.yml)
- [.github/workflows/nightly-slang-coverage-test.yml](.github/workflows/nightly-slang-coverage-test.yml)
- [docs/cpu-target.md](docs/cpu-target.md)
- [docs/design/shader-coverage-counter-placement.md](docs/design/shader-coverage-counter-placement.md)
- [docs/design/shader-coverage-host-interface.md](docs/design/shader-coverage-host-interface.md)
- [docs/design/shader-coverage.md](docs/design/shader-coverage.md)
- [docs/user-guide/a3-01-shader-coverage.md](docs/user-guide/a3-01-shader-coverage.md)
- [extras/win-sandbox-build.bat](extras/win-sandbox-build.bat)
- [source/core/slang-token-reader.h](source/core/slang-token-reader.h)
- [source/slang/slang-ir-coverage-instrument.cpp](source/slang/slang-ir-coverage-instrument.cpp)
- [source/slang/slang-ir-coverage-instrument.h](source/slang/slang-ir-coverage-instrument.h)
- [tests/autodiff/atomic-in-differentiable-function.slang](tests/autodiff/atomic-in-differentiable-function.slang)
- [tests/autodiff/float-atomic-in-differentiable-function.slang](tests/autodiff/float-atomic-in-differentiable-function.slang)
- [tests/autodiff/interlocked-in-differentiable-function.slang](tests/autodiff/interlocked-in-differentiable-function.slang)
- [tests/compute/array-existential-parameter.slang](tests/compute/array-existential-parameter.slang)
- [tests/compute/interface-param-partial-specialize.slang](tests/compute/interface-param-partial-specialize.slang)
- [tests/compute/interface-param-partial-specialize.slang.expected.txt](tests/compute/interface-param-partial-specialize.slang.expected.txt)
- [tests/expected-failure-coverage.txt](tests/expected-failure-coverage.txt)
- [tests/language-feature/coverage/coverage-autodiff.slang](tests/language-feature/coverage/coverage-autodiff.slang)
- [tests/language-feature/coverage/coverage-branch-expression-scope.slang](tests/language-feature/coverage/coverage-branch-expression-scope.slang)
- [tests/language-feature/coverage/coverage-counter-width-metal-cap-warning.slang](tests/language-feature/coverage/coverage-counter-width-metal-cap-warning.slang)
- [tests/language-feature/coverage/coverage-counter-width-metal-cap.slang](tests/language-feature/coverage/coverage-counter-width-metal-cap.slang)
- [tools/compile-perf/DESIGN.md](tools/compile-perf/DESIGN.md)
- [tools/compile-perf/README.md](tools/compile-perf/README.md)
- [tools/compile-perf/bench.py](tools/compile-perf/bench.py)
- [tools/compile-perf/breakdown.py](tools/compile-perf/breakdown.py)
- [tools/compile-perf/daily_movers.py](tools/compile-perf/daily_movers.py)
- [tools/compile-perf/lib/analyze.py](tools/compile-perf/lib/analyze.py)
- [tools/compile-perf/lib/manifest.py](tools/compile-perf/lib/manifest.py)
- [tools/compile-perf/lib/workloads.py](tools/compile-perf/lib/workloads.py)
- [tools/compile-perf/native/api-driver.cpp](tools/compile-perf/native/api-driver.cpp)
- [tools/compile-perf/report.py](tools/compile-perf/report.py)
- [tools/compile-perf/sweep.py](tools/compile-perf/sweep.py)
- [tools/compile-perf/track.py](tools/compile-perf/track.py)
- [tools/compile-perf/trend.py](tools/compile-perf/trend.py)
- [tools/coverage/README.md](tools/coverage/README.md)
- [tools/coverage/generate-data-export.sh](tools/coverage/generate-data-export.sh)
- [tools/coverage/generate-history-index.sh](tools/coverage/generate-history-index.sh)
- [tools/coverage/generate-landing-page.sh](tools/coverage/generate-landing-page.sh)
- [tools/coverage/generate-slangc-trend.py](tools/coverage/generate-slangc-trend.py)
- [tools/coverage/run-coverage-local.ps1](tools/coverage/run-coverage-local.ps1)
- [tools/coverage/run-coverage-local.sh](tools/coverage/run-coverage-local.sh)
- [tools/coverage/run-coverage-windows.ps1](tools/coverage/run-coverage-windows.ps1)
- [tools/coverage/run-coverage.sh](tools/coverage/run-coverage.sh)
- [tools/coverage/slangc-ignore-patterns.sh](tools/coverage/slangc-ignore-patterns.sh)
- [tools/coverage/tests/test_wait_for_pages.py](tools/coverage/tests/test_wait_for_pages.py)
- [tools/coverage/update-slangc-coverage-history.py](tools/coverage/update-slangc-coverage-history.py)
- [tools/coverage/wait-for-pages.py](tools/coverage/wait-for-pages.py)
- [tools/shader-coverage/README.md](tools/shader-coverage/README.md)
- [tools/shader-coverage/slang-coverage-to-lcov.py](tools/shader-coverage/slang-coverage-to-lcov.py)
- [tools/shader-coverage/test_slang_coverage_to_lcov.py](tools/shader-coverage/test_slang_coverage_to_lcov.py)
- [tools/slang-unit-test/unit-test-coverage-cpu-runtime.cpp](tools/slang-unit-test/unit-test-coverage-cpu-runtime.cpp)
- [tools/slang-unit-test/unit-test-coverage-tracing-metadata.cpp](tools/slang-unit-test/unit-test-coverage-tracing-metadata.cpp)
- [tools/slang-unit-test/unit-test-subtest-matching.cpp](tools/slang-unit-test/unit-test-subtest-matching.cpp)

</details>



## Purpose and scope

This page describes three related but distinct systems: runtime coverage instrumentation for compiled shaders, host-side coverage tooling for measuring Slang compiler code, and compile-time performance benchmarking. Shader coverage reports which instrumented shader code executed; host coverage tooling measures compiler code coverage; compile-perf measures how long Slang takes to compile workloads. These systems have different data paths and outputs. [tools/shader-coverage/README.md:1-7]()

Sources: [tools/shader-coverage/README.md:1-7]()

---

## 1. Shader Coverage Instrumentation & Host Binding

Slang provides a gcov-style facility that instruments shader statements with runtime counters. A host reads the counters after execution and can convert their source attribution into LCOV format. This is distinct from `tools/coverage/`, which measures coverage of the Slang compiler itself. [tools/shader-coverage/README.md:1-7](), [tools/shader-coverage/README.md:28-29]()

### IR-Time Instrumentation Pipeline

Shader coverage separates instrumentation from the metadata needed to bind and interpret the resulting counters. The coverage pass synthesizes a hidden `RWStructuredBuffer<uint64_t>` named `__slang_coverage` by default, or a `RWStructuredBuffer<uint>` when 32-bit counters are selected. Because the buffer is synthesized in IR rather than declared in the shader AST, it does not appear in Slang’s public reflection. [tools/shader-coverage/README.md:45-55](), [docs/design/shader-coverage.md:14-26](), [docs/design/shader-coverage.md:33-42]()

The pipeline has three main stages:

1. **AST lowering emits semantic markers.** When coverage options are enabled, lowering emits opaque marker instructions for statement, function, or branch coverage. The markers carry source locations and do not yet refer to a counter buffer. [docs/design/shader-coverage.md:122-144]()
2. **IR instrumentation rewrites markers.** The `slang-ir-coverage-instrument.cpp` pass runs after `linkIR` and before `collectGlobalUniformParameters`. It owns buffer creation, layout assignment, target-policy selection, marker rewriting, and metadata recording. [docs/design/shader-coverage.md:146-149](), [docs/design/shader-coverage.md:89-104]()
3. **Metadata enables host binding and attribution.** `ISyntheticResourceMetadata` describes the hidden resource binding; `ICoverageTracingMetadata` provides the relationship between source entries and runtime counter slots. The two channels answer different questions: where the buffer is bound, and what its counter values represent. [docs/design/shader-coverage.md:33-61]()

**Diagram: shader coverage from source markers to host interpretation**

```mermaid
flowchart LR
    Source["Shader source"] --> Lowering["AST lowering"]
    Lowering --> Markers["IncrementCoverageCounter markers"]
    Markers --> Pass["slang-ir-coverage-instrument.cpp"]
    Pass --> Buffer["__slang_coverage buffer"]
    Pass --> Synthetic["ISyntheticResourceMetadata"]
    Pass --> Attribution["ICoverageTracingMetadata"]
    Buffer --> Dispatch["Host binds, dispatches, reads counters"]
    Synthetic --> Dispatch
    Attribution --> LCOV["slang-coverage-to-lcov.py"]
    Dispatch --> LCOV
    LCOV --> Output["LCOV .info"]
```

Sources: [docs/design/shader-coverage.md:33-61](), [docs/design/shader-coverage.md:122-149](), [tools/shader-coverage/README.md:45-67]()

### Host Binding & Data Flow

The shader coverage buffer is a synthetic resource, so its binding is not discovered through ordinary public reflection. A host uses `ISyntheticResourceMetadata` to determine where to bind the resource and `ICoverageTracingMetadata` to determine how counter slots map to source entries. The optional `.coverage-manifest.json` sidecar serializes the same metadata for workflows where compilation and dispatch happen in different processes. [tools/shader-coverage/README.md:51-61](), [docs/design/shader-coverage.md:33-61]()

| Metadata or artifact | Role |
|---|---|
| `ISyntheticResourceMetadata` | Describes the hidden resource binding that the host must provide. [docs/design/shader-coverage.md:33-42]() |
| `ICoverageTracingMetadata` | Describes source-entry attribution for runtime counter slots. [docs/design/shader-coverage.md:44-61]() |
| `.coverage-manifest.json` | Optional serialized form of coverage metadata for cross-process or offline workflows. [tools/shader-coverage/README.md:56-61]() |
| LCOV `.info` | Export format produced from a counter snapshot and its attribution data. [tools/shader-coverage/README.md:63-67]() |

After dispatch, the host reads back the counter buffer. The coverage-to-LCOV utility converts the snapshot and attribution into `.info`; entries without a real source file or line are preserved in metadata but filtered out of line-oriented LCOV output. [tools/shader-coverage/README.md:63-67](), [docs/design/shader-coverage.md:53-61]()

The coverage buffer can be automatically allocated or pinned to an explicit binding. For Vulkan and SPIR-V descriptor-set targets, automatic allocation selects a set after the highest shader-visible set; hosts with reserved but shader-invisible sets can identify those spaces using `-trace-coverage-reserved-space`. The explicit `-trace-coverage-binding` option pins the binding and implies `-trace-coverage`. [tools/shader-coverage/README.md:86-109](), [tools/shader-coverage/README.md:111-125]()

**Diagram: host-facing coverage contract**

```mermaid
flowchart TD
    Compile["slangc or Slang C++ API"] --> Artifact["Compiled artifact"]
    Artifact --> Metadata["ICoverageTracingMetadata"]
    Artifact --> Binding["ISyntheticResourceMetadata"]
    Artifact --> Sidecar["Optional .coverage-manifest.json"]
    Metadata --> Attribution["Counter slots to source entries"]
    Binding --> Host["Host allocates and binds buffer"]
    Sidecar --> Offline["Offline or cross-process host"]
    Host --> Dispatch["Dispatch instrumented shader"]
    Dispatch --> Snapshot["Read counter snapshot"]
    Snapshot --> Export["slang-coverage-to-lcov.py"]
    Attribution --> Export
    Export --> LCOV["LCOV .info"]
```

Sources: [tools/shader-coverage/README.md:33-67](), [tools/shader-coverage/README.md:86-109](), [docs/design/shader-coverage.md:33-61]()

---

## 2. Host C++ Code Coverage Tooling

Shader coverage and compiler code coverage measure different things: shader coverage counts execution of instrumented shader statements, while `tools/coverage/` measures C++ coverage of the Slang compiler. The shader-coverage documentation explicitly distinguishes the two. [tools/shader-coverage/README.md:1-7](), [tools/shader-coverage/README.md:28-29]()

The supplied file contents identify host coverage tooling under `tools/coverage`, including `run-coverage.sh`, `run-coverage-local.sh`, `run-coverage-windows.ps1`, and scripts for coverage history, trend generation, landing-page generation, and data export. The detailed implementation of those scripts is not included in the supplied file contents, so this section does not specify their execution steps or report-generation behavior. [tools/coverage/run-coverage.sh](), [tools/coverage/run-coverage-local.sh](), [tools/coverage/run-coverage-windows.ps1](), [tools/coverage/update-slangc-coverage-history.py](), [tools/coverage/generate-slangc-trend.py](), [tools/coverage/generate-landing-page.sh](), [tools/coverage/generate-data-export.sh]()

| Tool or script | Scope indicated by its name |
|---|---|
| `tools/coverage/run-coverage.sh` | Coverage runner script. [tools/coverage/run-coverage.sh]() |
| `tools/coverage/run-coverage-local.sh` | Local coverage runner script. [tools/coverage/run-coverage-local.sh]() |
| `tools/coverage/run-coverage-windows.ps1` | Windows coverage runner script. [tools/coverage/run-coverage-windows.ps1]() |
| `tools/coverage/update-slangc-coverage-history.py` | Coverage-history update script. [tools/coverage/update-slangc-coverage-history.py]() |
| `tools/coverage/generate-slangc-trend.py` | Coverage-trend generation script. [tools/coverage/generate-slangc-trend.py]() |
| `tools/coverage/generate-landing-page.sh` | Coverage landing-page generation script. [tools/coverage/generate-landing-page.sh]() |
| `tools/coverage/generate-data-export.sh` | Coverage data-export script. [tools/coverage/generate-data-export.sh]() |

Sources: [tools/shader-coverage/README.md:28-29](), [tools/coverage/run-coverage.sh](), [tools/coverage/run-coverage-local.sh](), [tools/coverage/run-coverage-windows.ps1](), [tools/coverage/update-slangc-coverage-history.py](), [tools/coverage/generate-slangc-trend.py](), [tools/coverage/generate-landing-page.sh](), [tools/coverage/generate-data-export.sh]()

---

## 3. Compile-Performance Benchmarking Suite (`tools/compile-perf`)

`tools/compile-perf` measures compiler time, not shader runtime or GPU performance. Its purpose is to detect compile-time regressions, localize them to compiler phases, and compare builds across releases. The real-shader corpus workload `mdl_dxr` provides an end-to-end signal; synthetic workloads are designed to stress particular compiler stages. [tools/compile-perf/README.md:1-11](), [tools/compile-perf/DESIGN.md:1-7]()

### Suite Architecture & Workloads

`bench.py` runs workloads described by `lib/manifest.py`. A `WorkloadSpec` describes workload inputs, compilation mode, extra flags, primary timers, and optional sweep sizes. Workload source can be generated deterministically or resolved from a source directory; `lib/corpus.py` resolves either form into files so the benchmark runner works with a directory in both cases. [tools/compile-perf/bench.py:1-11](), [tools/compile-perf/lib/manifest.py:28-49]()

**Diagram: benchmark names mapped to code entities and data flow**

```mermaid
flowchart LR
    Manifest["lib/manifest.py WorkloadSpec"] --> Bench["bench.py"]
    Generator["lib/workloads.py"] --> Corpus["lib/corpus.py resolved workload files"]
    Corpus --> Bench
    Bench --> Slangc["slangc"]
    Bench --> ApiDriver["native/api-driver.cpp"]
    Slangc --> Timers["-report-detailed-perf-benchmark"]
    ApiDriver --> Timers
    Timers --> Parse["bench.py parse_timers"]
    Parse --> Results["results.json"]
    Bench --> Stats["bench.py stats"]
    Stats --> Results
```

Sources: [tools/compile-perf/bench.py:1-11](), [tools/compile-perf/bench.py:85-108](), [tools/compile-perf/bench.py:111-144](), [tools/compile-perf/lib/manifest.py:1-20](), [tools/compile-perf/lib/manifest.py:28-49](), [tools/compile-perf/lib/workloads.py:1-13]()

The manifest defines four compile modes:

| Mode | Measurement focus |
|---|---|
| `target` | Single-file compilation to a GPU target with an entry point; exercises the full pipeline, including linking and optimization. [tools/compile-perf/lib/manifest.py:7-10]() |
| `module` | Single-file compilation to a serialized `.slang-module`; isolates parsing, semantic analysis, and IR generation from downstream compilation. [tools/compile-perf/lib/manifest.py:11-13]() |
| `link` | Multi-file compilation that precompiles non-main files to `.slang-module` and compiles the main file against them; stresses module reading and IR linking. [tools/compile-perf/lib/manifest.py:14-16]() |
| `api` | Compilation through `native/api-driver.cpp` and `libslang`; measures API-path costs that a one-shot CLI invocation cannot separate. [tools/compile-perf/lib/manifest.py:17-20]() |

Generated workloads are deterministic for a given size. Compilable generated shaders use a `computeMain` entry point and write to an `RWStructuredBuffer` so that the compiler cannot eliminate all of the workload’s results as dead code. [tools/compile-perf/lib/workloads.py:1-13]()

### Measurement, Sampling & Phase Attribution

The suite prefers `-report-detailed-perf-benchmark`, which emits the base timers plus sub-timers for passes inside `linkAndOptimizeIR`. It falls back to `-report-perf-benchmark` for older `slangc` binaries that do not support the detailed flag. The runner parses timer output and retains raw samples alongside summary statistics in its results. [tools/compile-perf/README.md:15-29](), [tools/compile-perf/bench.py:85-108](), [tools/compile-perf/bench.py:111-144]()

`compileInner` is the headline metric. Phase timers are nested, so attribution should focus on leaf timers rather than adding a parent and its children as if they were independent costs. `breakdown.py` accounts for time using mutually exclusive buckets, including residual “self” time where a parent’s work is not represented by named child timers. [tools/compile-perf/README.md:31-47](), [tools/compile-perf/breakdown.py:4-22]()

**Diagram: nested compiler timers and attribution**

```mermaid
flowchart TD
    CompileInner["compileInner"] --> FrontEnd["frontEndExecute"]
    FrontEnd --> Parse["parseTranslationUnit"]
    FrontEnd --> Semantics["SemanticChecking"]
    FrontEnd --> GenerateIR["generateIR"]
    CompileInner --> Output["generateOutput"]
    Output --> LinkOptimize["linkAndOptimizeIR"]
    LinkOptimize --> Specialize["specializeModule"]
    LinkOptimize --> Simplify["simplifyIR"]
    LinkOptimize --> LinkIR["linkIR"]
    LinkOptimize --> Unroll["unrollLoopsInModule"]
    LinkOptimize --> Residual["linkAndOptimizeIR self time"]
```

Sources: [tools/compile-perf/README.md:31-47](), [tools/compile-perf/breakdown.py:4-22](), [tools/compile-perf/breakdown.py:101-129]()

The command-line benchmark prepares workload inputs and dependencies once, runs warmup passes, then performs timed passes in an interleaved order across selected workload/size pairs. This sampling strategy spreads short-lived host disturbances across workloads; it does not eliminate disturbances that last throughout the suite. The results retain raw samples and summary values including median, minimum, maximum, mean, standard deviation, and sample count. [tools/compile-perf/bench.py:1-11](), [tools/compile-perf/bench.py:111-144](), [tools/compile-perf/README.md:48-57]()

The suite also supports size sweeps for scaling curves. Deterministic generators document the expected asymptotic cost of selected workloads; a sweep can show whether observed growth exceeds that scaling null. [tools/compile-perf/lib/workloads.py:1-25](), [tools/compile-perf/DESIGN.md:22-30]()

### Tracking, Regression Alerts, and Nightly Workflows

The nightly workflow runs on a dedicated NVIDIA RGFX performance runner and stores results in the separate `shader-slang/slang-compile-perf` repository. It runs daily at 05:00 UTC and also supports manual dispatch. Benchmark timing is kept on the same runner pool used for release history so that absolute measurements remain comparable. [tools/compile-perf/DESIGN.md:36-49](), [.github/workflows/nightly-mdl-perf-test.yml:1-11](), [.github/workflows/nightly-mdl-perf-test.yml:46-69]()

The workflow builds tip-of-tree Slang with release-matching LTO settings, then runs the benchmark suite. Its manual inputs include a build ref, suite ref, sample count, workload subset, optional scaling sweep, publication control, and notification control. [tools/compile-perf/DESIGN.md:45-67](), [.github/workflows/nightly-mdl-perf-test.yml:12-44](), [.github/workflows/nightly-mdl-perf-test.yml:126-142]()

`trend.py` compares the latest point with a trailing median and limits comparisons to points with a matching runner fingerprint. It selects workload timers from each workload’s primary timers while always including `compileInner`; memory counters are also eligible for judgment. A change is classified only when it clears an absolute-delta floor as well as the relative threshold. [tools/compile-perf/trend.py:4-20](), [tools/compile-perf/trend.py:79-107](), [tools/compile-perf/trend.py:123-147]()

The documented nightly policy has two alert tiers: changes of at least 5% are warnings, and changes of at least 10% are errors. The workflow can confirm alert candidates with an additional measurement batch; a failed or incomplete confirmation is treated as an evaluation failure rather than evidence that the change recovered. [tools/compile-perf/DESIGN.md:55-67](), [tools/compile-perf/README.md:75-87]()

**Diagram: nightly benchmark and trend evaluation**

```mermaid
flowchart LR
    Schedule["nightly-mdl-perf-test.yml schedule"] --> Build["Build tip-of-tree Slang"]
    Build --> Bench["tools/compile-perf/bench.py"]
    Bench --> Archive["daily results"]
    Archive --> Register["track.py register"]
    Register --> Series["tracking series"]
    Series --> Trend["trend.py"]
    Trend --> Candidate["Alert candidate"]
    Candidate --> Confirm["confirm.py measure"]
    Confirm --> Verdict["confirm.py report"]
```

Sources: [.github/workflows/nightly-mdl-perf-test.yml:1-11](), [.github/workflows/nightly-mdl-perf-test.yml:60-73](), [.github/workflows/nightly-mdl-perf-test.yml:126-142](), [tools/compile-perf/DESIGN.md:45-67](), [tools/compile-perf/trend.py:4-20]()

The release-history workflow is a separate manual sweep. It measures prebuilt release binaries and updates the release history used alongside daily tip-of-tree results. The design document notes that release-only and tip-of-tree series are separated because their build provenance differs; the nightly trend gate uses a daily-only baseline for the same reason. [tools/compile-perf/DESIGN.md:68-90]()

Sources: [tools/compile-perf/DESIGN.md:68-90]()

---

# Page: Development Tools & Utilities

# Development Tools & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/compiler-core/slang-spirv-core-grammar.cpp](source/compiler-core/slang-spirv-core-grammar.cpp)
- [source/core/slang-allocator.h](source/core/slang-allocator.h)
- [source/core/slang-free-list.cpp](source/core/slang-free-list.cpp)
- [source/core/slang-list.h](source/core/slang-list.h)
- [source/core/slang-memory-arena.cpp](source/core/slang-memory-arena.cpp)
- [source/core/slang-memory-arena.h](source/core/slang-memory-arena.h)
- [source/core/slang-random-generator.cpp](source/core/slang-random-generator.cpp)
- [source/core/slang-random-generator.h](source/core/slang-random-generator.h)
- [source/core/slang-smart-pointer.h](source/core/slang-smart-pointer.h)
- [tests/language-feature/spirv-asm/imageoperands-warning.slang](tests/language-feature/spirv-asm/imageoperands-warning.slang)
- [tests/spirv/deduplicate-annotation-preserve-distinct.slang](tests/spirv/deduplicate-annotation-preserve-distinct.slang)
- [tests/spirv/deduplicate-annotation-resource-binding.slang](tests/spirv/deduplicate-annotation-resource-binding.slang)
- [tests/spirv/deduplicate-annotation-spirv-asm.slang](tests/spirv/deduplicate-annotation-spirv-asm.slang)
- [tests/spirv/spirv-version-option.slang](tests/spirv/spirv-version-option.slang)
- [tests/spirv/spirv-version-option.slang.glsl](tests/spirv/spirv-version-option.slang.glsl)
- [tools/slang-lookup-generator/lookup-generator-main.cpp](tools/slang-lookup-generator/lookup-generator-main.cpp)

</details>



## Purpose and scope

This page gives a high-level map of Slang’s supporting utilities and development infrastructure. It connects shared core abstractions with command-line tools, language-server support, diagnostics, and documentation and debugging aids. For the compilation pipeline, see [Compiler Architecture](#2); for tests and build systems, see [Testing & Build Infrastructure](#7).

Sources: [source/core/slang-list.h:16-28](), [source/core/slang-memory-arena.h:15-45]()

---

## Core Utilities & Support Libraries {#8.1}

The core library provides reusable data structures and memory-management abstractions. For example, `List<T>` is a contiguous, dynamically growing container, while `MemoryArena` supports small-block allocation and bulk deallocation. `StandardAllocator` selects the configured allocator for Slang-owned allocations, and `RefObject`/`RefPtr` provide reference-counted object ownership. For details, see [Core Utilities & Support Libraries](#8.1).

Sources: [source/core/slang-list.h:16-28](), [source/core/slang-memory-arena.h:15-45](), [source/core/slang-allocator.h:18-55](), [source/core/slang-smart-pointer.h:13-40](), [source/core/slang-smart-pointer.h:113-136]()

**Core utility relationships**

```mermaid
graph LR
    "StandardAllocator"["StandardAllocator"]
    "List"["List<T>"]
    "MemoryArena"["MemoryArena"]
    "RefObject"["RefObject"]
    "RefPtr"["RefPtr<T>"]
    "StandardAllocator" --> "List"
    "StandardAllocator" --> "MemoryArena"
    "RefObject" --> "RefPtr"
```

Sources: [source/core/slang-allocator.h:18-55](), [source/core/slang-list.h:27-29](), [source/core/slang-memory-arena.h:46-47](), [source/core/slang-smart-pointer.h:18-40](), [source/core/slang-smart-pointer.h:113-136]()

---

## Command-Line Tools {#8.2}

This topic covers the compiler command-line interface and related utilities, including option handling, interpretation, daemon operation, and record/replay workflows. The supplied code also includes `slang-lookup-generator`, a utility that reads instruction names from JSON or a line-based text file and writes generated perfect-hash lookup C++ code. For details, see [Command-Line Tools](#8.2).

Sources: [tools/slang-lookup-generator/lookup-generator-main.cpp:91-108](), [tools/slang-lookup-generator/lookup-generator-main.cpp:116-155]()

**Lookup generator flow**

```mermaid
graph LR
    "main"["main"]
    "parseJson"["parseJson"]
    "extractOpNames"["extractOpNames"]
    "writePerfectHashLookupCppFile"["writePerfectHashLookupCppFile"]
    "main" --> "parseJson"
    "main" --> "extractOpNames"
    "main" --> "writePerfectHashLookupCppFile"
```

Sources: [tools/slang-lookup-generator/lookup-generator-main.cpp:15-29](), [tools/slang-lookup-generator/lookup-generator-main.cpp:34-89](), [tools/slang-lookup-generator/lookup-generator-main.cpp:91-155]()

---

## Language Server (LSP) {#8.3}

The language-server topic covers IDE-facing services and their supporting protocol and workspace infrastructure. Its implementation details—including AST lookup, editor features, and the daemon entry point—are covered in [Language Server (LSP)](#8.3).

Sources: [tools/slang-lookup-generator/lookup-generator-main.cpp:91-101]()

---

## Diagnostic Infrastructure {#8.4}

Diagnostics connect failures and warnings to source information and reporting. In the supplied utility code, `slang-lookup-generator` constructs a `DiagnosticSink`, attaches a writer, and reports JSON parsing or lookup-generation errors through that sink. For the broader diagnostic system, see [Diagnostic Infrastructure](#8.4).

Sources: [tools/slang-lookup-generator/lookup-generator-main.cpp:15-28](), [tools/slang-lookup-generator/lookup-generator-main.cpp:110-135](), [tools/slang-lookup-generator/lookup-generator-main.cpp:148-155]()

---

## Documentation Generation & Debugging Aids {#8.5}

Documentation generation and debugging aids are grouped here as development infrastructure supporting contributors and users. Their specific generators, documentation layouts, and debugging integrations are described in [Documentation Generation & Debugging Aids](#8.5).

Sources: [tools/slang-lookup-generator/lookup-generator-main.cpp:91-108]()

---

## Generated metadata and validation

Some supporting utilities process external metadata and connect it to compiler entities. `SPIRVCoreGrammarInfo::loadFromJSON` parses grammar JSON and converts it into internal instruction and operand-kind structures. The lookup-generator tool separately extracts instruction names and aliases to produce a lookup implementation. SPIR-V assembly tests exercise instruction operands and annotations; see [Command-Line Tools](#8.2) for the generator and [Diagnostic Infrastructure](#8.4) for reporting context.

Sources: [source/compiler-core/slang-spirv-core-grammar.cpp:15-57](), [source/compiler-core/slang-spirv-core-grammar.cpp:166-213](), [tools/slang-lookup-generator/lookup-generator-main.cpp:31-89](), [tests/language-feature/spirv-asm/imageoperands-warning.slang:17-43](), [tests/spirv/deduplicate-annotation-preserve-distinct.slang:3-39]()

**From grammar input to compiler entities and tests**

```mermaid
graph LR
    "spirv.core.grammar.json"["spirv.core.grammar.json"]
    "SPIRVCoreGrammarInfo_loadFromJSON"["SPIRVCoreGrammarInfo::loadFromJSON"]
    "SPIRVSpec"["SPIRVSpec"]
    "instructions"["SPIRVSpec.instructions"]
    "operand_kinds"["SPIRVSpec.operand_kinds"]
    "spirv_asm_tests"["SPIR-V assembly tests"]
    "spirv.core.grammar.json" --> "SPIRVCoreGrammarInfo_loadFromJSON"
    "SPIRVCoreGrammarInfo_loadFromJSON" --> "SPIRVSpec"
    "SPIRVSpec" --> "instructions"
    "SPIRVSpec" --> "operand_kinds"
    "instructions" --> "spirv_asm_tests"
```

Sources: [source/compiler-core/slang-spirv-core-grammar.cpp:15-57](), [source/compiler-core/slang-spirv-core-grammar.cpp:94-114](), [source/compiler-core/slang-spirv-core-grammar.cpp:166-213](), [tests/language-feature/spirv-asm/imageoperands-warning.slang:17-43](), [tests/spirv/deduplicate-annotation-preserve-distinct.slang:3-39]()

---

# Page: Core Utilities & Support Libraries

# Core Utilities & Support Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/CheckSecureCRT.cmake](cmake/CheckSecureCRT.cmake)
- [source/compiler-core/slang-artifact-desc-util.cpp](source/compiler-core/slang-artifact-desc-util.cpp)
- [source/compiler-core/slang-artifact-handler-impl.cpp](source/compiler-core/slang-artifact-handler-impl.cpp)
- [source/compiler-core/slang-artifact-impl.cpp](source/compiler-core/slang-artifact-impl.cpp)
- [source/compiler-core/slang-artifact-impl.h](source/compiler-core/slang-artifact-impl.h)
- [source/compiler-core/slang-artifact-representation-impl.cpp](source/compiler-core/slang-artifact-representation-impl.cpp)
- [source/compiler-core/slang-artifact-representation-impl.h](source/compiler-core/slang-artifact-representation-impl.h)
- [source/compiler-core/slang-artifact-representation.h](source/compiler-core/slang-artifact-representation.h)
- [source/compiler-core/slang-artifact-util.cpp](source/compiler-core/slang-artifact-util.cpp)
- [source/compiler-core/slang-artifact-util.h](source/compiler-core/slang-artifact-util.h)
- [source/compiler-core/slang-spirv-core-grammar.cpp](source/compiler-core/slang-spirv-core-grammar.cpp)
- [source/core/slang-allocator.h](source/core/slang-allocator.h)
- [source/core/slang-archive-file-system.cpp](source/core/slang-archive-file-system.cpp)
- [source/core/slang-archive-file-system.h](source/core/slang-archive-file-system.h)
- [source/core/slang-blob.cpp](source/core/slang-blob.cpp)
- [source/core/slang-blob.h](source/core/slang-blob.h)
- [source/core/slang-common.h](source/core/slang-common.h)
- [source/core/slang-compression-system.h](source/core/slang-compression-system.h)
- [source/core/slang-deflate-compression-system.cpp](source/core/slang-deflate-compression-system.cpp)
- [source/core/slang-file-system.cpp](source/core/slang-file-system.cpp)
- [source/core/slang-file-system.h](source/core/slang-file-system.h)
- [source/core/slang-free-list.cpp](source/core/slang-free-list.cpp)
- [source/core/slang-implicit-directory-collector.cpp](source/core/slang-implicit-directory-collector.cpp)
- [source/core/slang-implicit-directory-collector.h](source/core/slang-implicit-directory-collector.h)
- [source/core/slang-list.h](source/core/slang-list.h)
- [source/core/slang-lz4-compression-system.cpp](source/core/slang-lz4-compression-system.cpp)
- [source/core/slang-memory-arena.cpp](source/core/slang-memory-arena.cpp)
- [source/core/slang-memory-arena.h](source/core/slang-memory-arena.h)
- [source/core/slang-memory-file-system.cpp](source/core/slang-memory-file-system.cpp)
- [source/core/slang-memory-file-system.h](source/core/slang-memory-file-system.h)
- [source/core/slang-random-generator.cpp](source/core/slang-random-generator.cpp)
- [source/core/slang-random-generator.h](source/core/slang-random-generator.h)
- [source/core/slang-riff-file-system.cpp](source/core/slang-riff-file-system.cpp)
- [source/core/slang-riff-file-system.h](source/core/slang-riff-file-system.h)
- [source/core/slang-riff.cpp](source/core/slang-riff.cpp)
- [source/core/slang-riff.h](source/core/slang-riff.h)
- [source/core/slang-secure-crt.h](source/core/slang-secure-crt.h)
- [source/core/slang-signal.cpp](source/core/slang-signal.cpp)
- [source/core/slang-signal.h](source/core/slang-signal.h)
- [source/core/slang-smart-pointer.h](source/core/slang-smart-pointer.h)
- [source/core/slang-string-util.cpp](source/core/slang-string-util.cpp)
- [source/core/slang-string-util.h](source/core/slang-string-util.h)
- [source/core/slang-string.cpp](source/core/slang-string.cpp)
- [source/core/slang-string.h](source/core/slang-string.h)
- [source/core/slang-zip-file-system.cpp](source/core/slang-zip-file-system.cpp)
- [source/slang/slang-artifact-output-util.cpp](source/slang/slang-artifact-output-util.cpp)
- [tests/language-feature/spirv-asm/imageoperands-warning.slang](tests/language-feature/spirv-asm/imageoperands-warning.slang)
- [tests/spirv/deduplicate-annotation-preserve-distinct.slang](tests/spirv/deduplicate-annotation-preserve-distinct.slang)
- [tests/spirv/deduplicate-annotation-resource-binding.slang](tests/spirv/deduplicate-annotation-resource-binding.slang)
- [tests/spirv/deduplicate-annotation-spirv-asm.slang](tests/spirv/deduplicate-annotation-spirv-asm.slang)
- [tests/spirv/spirv-version-option.slang](tests/spirv/spirv-version-option.slang)
- [tests/spirv/spirv-version-option.slang.glsl](tests/spirv/spirv-version-option.slang.glsl)
- [tools/slang-generate/main.cpp](tools/slang-generate/main.cpp)
- [tools/slang-lookup-generator/lookup-generator-main.cpp](tools/slang-lookup-generator/lookup-generator-main.cpp)
- [tools/slang-unit-test/unit-test-file-system.cpp](tools/slang-unit-test/unit-test-file-system.cpp)

</details>



## Purpose and Scope

This page describes shared utilities and data structures used across Slang. It focuses on the implementation details visible in the provided sources: strings and string operations, lists, arena allocation, blobs, RIFF chunks, ZIP-backed file-system support, and artifact classification. The supplied excerpts do not show implementations for `slang-dictionary.h`, `UIntSet`, `Writer`, or the general file-system and I/O APIs, so those are identified as integration points without inferring their behavior.

Sources: [source/core/slang-string.h:113-185](), [source/core/slang-list.h:16-29](), [source/core/slang-memory-arena.h:15-45](), [source/core/slang-blob.h:18-39](), [source/core/slang-riff.h:101-117](), [source/core/slang-zip-file-system.cpp:49-103](), [source/compiler-core/slang-artifact-desc-util.cpp:157-186]()

## Overview of Core Utility Systems

The core utility layer contains types that support common operations such as holding sequences, managing string views and owned text, allocating temporary memory, and representing byte buffers. RIFF defines a chunk-oriented binary format API, while the artifact-description utilities provide hierarchical classifications for artifact kinds. The ZIP file-system implementation connects file-system interfaces to archive operations and uses supporting utilities including `UIntSet` and string-slice maps. [source/core/slang-list.h:16-29](), [source/core/slang-string.h:113-117](), [source/core/slang-memory-arena.h:15-45](), [source/core/slang-blob.h:18-39](), [source/core/slang-riff.h:101-117](), [source/compiler-core/slang-artifact-desc-util.cpp:157-186](), [source/core/slang-zip-file-system.cpp:49-52](), [source/core/slang-zip-file-system.cpp:139-146]()

**Diagram: Utility names mapped to code entities**

```mermaid
graph TD
    Strings["String views and owned text"] --> Slice["UnownedStringSlice"]
    Slice --> StringHeader["source/core/slang-string.h"]
    StringOps["Split and join operations"] --> StringUtil["StringUtil::split"]
    StringUtil --> StringUtilCpp["source/core/slang-string-util.cpp"]
    Sequences["Dynamic sequence storage"] --> List["List<T>"]
    List --> ListHeader["source/core/slang-list.h"]
    TempMemory["Small-block allocation"] --> Arena["MemoryArena"]
    Arena --> ArenaHeader["source/core/slang-memory-arena.h"]
    ByteBuffers["Blob data"] --> BlobTypes["StringBlob and ListBlob"]
    BlobTypes --> BlobHeader["source/core/slang-blob.h"]
```

Sources: [source/core/slang-string.h:113-185](), [source/core/slang-string-util.cpp:156-180](), [source/core/slang-list.h:16-29](), [source/core/slang-memory-arena.h:15-45](), [source/core/slang-blob.h:34-39](), [source/core/slang-blob.h:89-112]()

**Diagram: Artifact and archive code entities**

```mermaid
graph LR
    OutputTypes["Compiler artifact classification"] --> ArtifactKind["ArtifactKind"]
    ArtifactKind --> ArtifactDescUtil["slang-artifact-desc-util.cpp"]
    ArchiveFS["ZIP-backed file-system implementation"] --> ZipImpl["ZipFileSystemImpl"]
    ZipImpl --> ArchiveAPI["IArchiveFileSystem"]
    ZipImpl --> RemovedEntries["UIntSet m_removedSet"]
    ZipImpl --> PathLookup["StringSliceIndexMap m_pathMap"]
    ZipImpl --> ArchiveMethods["loadArchive and storeArchive"]
```

Sources: [source/compiler-core/slang-artifact-desc-util.cpp:157-186](), [source/core/slang-zip-file-system.cpp:49-52](), [source/core/slang-zip-file-system.cpp:94-100](), [source/core/slang-zip-file-system.cpp:139-146]()

## Core Data Structures

### Dictionary & List

`List<T, TAllocator>` is a contiguous-storage container described in its header as similar to `std::vector`. It tracks a buffer, element count, and capacity; its initial growth capacity is 16, and `_maybeReserveForAdd()` doubles the capacity when another element cannot fit. `add()` reserves as needed and assigns the new value into the next slot. The header also documents a lifetime caveat: removing the last element decrements the count but does not necessarily destroy or reset the unused slot. [source/core/slang-list.h:16-32](), [source/core/slang-list.h:122-126](), [source/core/slang-list.h:169-191]()

The supplied material identifies `slang-dictionary.h` as part of the utility cluster, but does not include its contents. Its implementation and API are therefore not described here.

Sources: [source/core/slang-list.h:16-32](), [source/core/slang-list.h:122-126](), [source/core/slang-list.h:169-191]()

### UIntSet

`UIntSet` is used by `ZipFileSystemImpl` as `m_removedSet`, with the accompanying comment stating that a set bit at an archive index means that index has been deleted. The provided code does not include `slang-uint-set.h`, so the set’s representation and other operations cannot be established from this excerpt. [source/core/slang-zip-file-system.cpp:139-145]()

Sources: [source/core/slang-zip-file-system.cpp:139-145]()

## Memory Management

### MemoryArena

`MemoryArena` groups small allocations into larger blocks. Allocations are made contiguously from the current block; if space is insufficient, the arena checks an unused block and then allocates a new block if needed. Requests larger than the regular block size can be allocated from the heap. `deallocateAll()` releases allocations collectively while generally retaining regular backing blocks for reuse; unusual oversized blocks are deallocated. [source/core/slang-memory-arena.h:15-30]()

The public interface includes `init`, `allocate`, `allocateAndZero`, `allocateAligned`, `allocateUnaligned`, `allocateCurrentUnaligned`, and string and array allocation helpers. `allocateAligned` requires a power-of-two alignment. `reset()` returns the arena to its initial state and deallocates backing memory, while `adjustToBlockAlignment()` positions the next allocation at least at the configured block alignment. [source/core/slang-memory-arena.h:65-101](), [source/core/slang-memory-arena.h:103-143]()

The typed allocation helpers reserve storage but do not run the allocated type’s constructor. Callers that need object construction or destruction must account for that separately. [source/core/slang-memory-arena.h:118-133]()

### Blobs and ScopedAllocation

`BlobBase` implements the `ISlangBlob`-oriented base and castable-object structure. `StringBlob` stores text using a `StringRepresentation` and exposes its bytes through `getBufferPointer()` and `getBufferSize()`. Its documented ownership rule is that it keeps a unique reference to the representation; factory methods support creation from a `String` or slice, and move creation can reuse the representation only when it is unique. [source/core/slang-blob.h:18-32](), [source/core/slang-blob.h:34-87]()

`ListBlob` exposes a `List<uint8_t>` as a blob. Its `create` factory copies the list, while `moveCreate` transfers it into the blob. [source/core/slang-blob.h:89-112]()

`ScopedAllocation` manages a buffer allocated through `StandardAllocator`. `allocate()` first releases any current allocation; `allocateTerminated()` reserves an extra byte, writes a zero terminator, and records the requested content size. `detach()` relinquishes ownership without freeing the buffer, while `attach()` assumes the supplied pointer came from `StandardAllocator`. [source/core/slang-blob.h:132-169](), [source/core/slang-blob.h:171-223]()

Sources: [source/core/slang-memory-arena.h:15-30](), [source/core/slang-memory-arena.h:65-143](), [source/core/slang-blob.h:18-32](), [source/core/slang-blob.h:34-87](), [source/core/slang-blob.h:89-112](), [source/core/slang-blob.h:132-223]()

## String Infrastructure

Slang distinguishes non-owning slices from owned string storage. `UnownedStringSlice` holds begin and end pointers, is generally not null-terminated, and relies on its users to keep the backing memory alive. Its interface provides byte-length calculation, indexing, substring and head/tail views, and equality operations. [source/core/slang-string.h:113-117](), [source/core/slang-string.h:128-172](), [source/core/slang-string.h:174-210]()

| Type or operation | Role |
|---|---|
| `UnownedStringSlice` | Non-owning view over a character range; the backing storage must outlive the view. [source/core/slang-string.h:113-117]() |
| `StringRepresentation` | Owns string bytes; `setContents()` uses `memmove`, writes a terminator, and records the length. [source/core/slang-string.cpp:15-31]() |
| `StringUtil::split` | Produces slices into the input rather than copying their characters. [source/core/slang-string-util.h:32-45]() |
| `StringUtil::join` | Appends values and separators to a `StringBuilder`. [source/core/slang-string-util.cpp:232-253]() |

### UnownedStringSlice Operations

The implementation provides prefix and suffix tests that compare subranges, plus trimming operations that return slices into the original storage. `trim()` removes horizontal whitespace from both ends; `trimStart()` removes it from the beginning; `trim(char)` removes matching characters from both ends. These operations do not construct new owned strings. [source/core/slang-string.cpp:132-201](), [source/core/slang-string.cpp:204-223]()

`StringUtil::split()` clears the output list before calling its corresponding append operation. The append implementation adds slices whose pointers address the input text. The bounded split overload writes up to `maxSlices` slices, and its result-returning overload reports failure if the input was not fully consumed. `join()` appends the first value and then each separator/value pair. [source/core/slang-string-util.cpp:84-107](), [source/core/slang-string-util.cpp:156-180](), [source/core/slang-string-util.cpp:182-230](), [source/core/slang-string-util.cpp:232-253]()

**Diagram: Slice-based string processing**

```mermaid
flowchart LR
    Input["UnownedStringSlice input"] --> Split["StringUtil::split"]
    Split --> SliceList["List<UnownedStringSlice>"]
    SliceList --> Compare["StringUtil::areAllEqual"]
    SliceList --> JoinInput["String values for join"]
    JoinInput --> Join["StringUtil::join"]
    Join --> Builder["StringBuilder output"]
```

Sources: [source/core/slang-string.h:113-172](), [source/core/slang-string-util.cpp:19-38](), [source/core/slang-string-util.cpp:156-180](), [source/core/slang-string-util.cpp:232-253]()

## File System and I/O

The supplied excerpts show a ZIP-backed implementation of file-system interfaces, but do not include the general `slang-io` or file-system interface definitions. `ZipFileSystemImpl` implements mutable file-system and archive-file-system interfaces. Its declared operations include loading and saving files, path queries, enumeration, archive loading and storage, and compression-style configuration. [source/core/slang-zip-file-system.cpp:49-52](), [source/core/slang-zip-file-system.cpp:60-100]()

The implementation tracks archive mode (`None`, `Read`, or `ReadWrite`), a path-to-archive-index map, and a `UIntSet` of removed archive indices. It also configures miniz allocation callbacks to use `StandardAllocator`, checking multiplication overflow before allocation or reallocation. [source/core/slang-zip-file-system.cpp:19-47](), [source/core/slang-zip-file-system.cpp:105-120](), [source/core/slang-zip-file-system.cpp:139-154]()

The API surface includes methods for path normalization and archive-entry lookup (`_getFixedPath`, `_findEntryIndex`, and `_findEntryIndexFromFixedPath`) and helpers for directory-content collection and map rebuilding. Their detailed algorithms are not shown in the provided excerpt. [source/core/slang-zip-file-system.cpp:117-135]()

Sources: [source/core/slang-zip-file-system.cpp:19-47](), [source/core/slang-zip-file-system.cpp:49-100](), [source/core/slang-zip-file-system.cpp:105-120](), [source/core/slang-zip-file-system.cpp:139-154]()

## Binary Interchange (RIFF)

The RIFF API models a file as a tree of chunks. `FourCC` stores four ASCII characters in a 32-bit value; `SLANG_FOUR_CC` constructs that value with an endian-dependent arrangement. A chunk header contains a tag and a size that excludes the header itself. [source/core/slang-riff.h:27-98](), [source/core/slang-riff.h:117-170]()

The three chunk kinds are `Data`, `List`, and `Root`. A data chunk carries payload bytes; a list chunk contains a sequence of chunks; and a root chunk is the top-level list. Data chunks use their header tag as their type, while list and root chunk types are stored after the header. Chunk offsets and payload pointers have alignment constraints, so readers must not assume arbitrary loaded chunks are naturally aligned for direct field access. [source/core/slang-riff.h:119-158](), [source/core/slang-riff.h:173-210](), [source/core/slang-riff.h:216-228]()

**Diagram: RIFF chunk structure**

```mermaid
graph TD
    Root["RootChunk with RIFF tag"] --> List["ListChunk with LIST tag"]
    List --> DataA["DataChunk with FourCC tag"]
    List --> DataB["DataChunk with FourCC tag"]
    DataA --> PayloadA["Payload bytes"]
    DataB --> PayloadB["Payload bytes"]
```

Sources: [source/core/slang-riff.h:117-158](), [source/core/slang-riff.h:173-210](), [source/core/slang-riff.h:216-228]()

## Artifact System

Artifact-description utilities define hierarchical classifications for artifact kinds. The provided table includes general categories such as `BinaryFormat`, `Container`, `CompileBinary`, `Text`, and `Instance`, with more specific kinds including `Zip`, `RiffContainer`, `ObjectCode`, `Executable`, `SharedLibrary`, `Source`, `Assembly`, and `Json`. [source/compiler-core/slang-artifact-desc-util.cpp:157-186]()

`HierarchicalEnumTable` builds parent and name arrays from entries. It checks that the entries cover the expected count, that values are in range and unique, and that there are no gaps. Its `isDerivedFrom()` method walks parent links until it finds the requested base or reaches the hierarchy boundary. The macro-generated artifact helpers expose parent lookup, name lookup, and derivation checks for the enum. [source/compiler-core/slang-artifact-desc-util.cpp:22-62](), [source/compiler-core/slang-artifact-desc-util.cpp:64-126](), [source/compiler-core/slang-artifact-desc-util.cpp:130-155]()

**Diagram: Artifact kind hierarchy**

```mermaid
graph TD
    Base["ArtifactKind::Base"] --> BinaryFormat["ArtifactKind::BinaryFormat"]
    BinaryFormat --> Container["ArtifactKind::Container"]
    Container --> Zip["ArtifactKind::Zip"]
    Container --> RiffContainer["ArtifactKind::RiffContainer"]
    BinaryFormat --> CompileBinary["ArtifactKind::CompileBinary"]
    CompileBinary --> ObjectCode["ArtifactKind::ObjectCode"]
    CompileBinary --> Executable["ArtifactKind::Executable"]
    CompileBinary --> SharedLibrary["ArtifactKind::SharedLibrary"]
    Base --> Text["ArtifactKind::Text"]
    Text --> Source["ArtifactKind::Source"]
    Text --> Assembly["ArtifactKind::Assembly"]
    Text --> Json["ArtifactKind::Json"]
```

Sources: [source/compiler-core/slang-artifact-desc-util.cpp:157-186]()

### Limits of the supplied sources

The supplied material names `slang-dictionary.h`, `slang-io`, general file-system implementations, `Writer`, and artifact representations and handlers, but does not provide their contents. This page therefore does not assert their internal algorithms, APIs, or data flow beyond the directly shown ZIP file-system and artifact-kind code.

Sources: [source/core/slang-zip-file-system.cpp:49-100](), [source/compiler-core/slang-artifact-desc-util.cpp:157-186]()

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/command-line-slangc-reference.md](docs/command-line-slangc-reference.md)
- [include/slang-deprecated.h](include/slang-deprecated.h)
- [include/slang.h](include/slang.h)
- [source/compiler-core/slang-source-loc.cpp](source/compiler-core/slang-source-loc.cpp)
- [source/compiler-core/slang-source-loc.h](source/compiler-core/slang-source-loc.h)
- [source/compiler-core/windows/slang-win-visual-studio-util.cpp](source/compiler-core/windows/slang-win-visual-studio-util.cpp)
- [source/core/slang-char-encode.cpp](source/core/slang-char-encode.cpp)
- [source/core/slang-char-encode.h](source/core/slang-char-encode.h)
- [source/core/slang-char-util.h](source/core/slang-char-util.h)
- [source/core/slang-std-writers.cpp](source/core/slang-std-writers.cpp)
- [source/core/slang-std-writers.h](source/core/slang-std-writers.h)
- [source/core/slang-test-tool-util.cpp](source/core/slang-test-tool-util.cpp)
- [source/core/slang-test-tool-util.h](source/core/slang-test-tool-util.h)
- [source/core/slang-type-text-util.cpp](source/core/slang-type-text-util.cpp)
- [source/core/slang-type-text-util.h](source/core/slang-type-text-util.h)
- [source/slang/slang-check-shader.cpp](source/slang/slang-check-shader.cpp)
- [source/slang/slang-compiler-options.cpp](source/slang/slang-compiler-options.cpp)
- [source/slang/slang-compiler-options.h](source/slang/slang-compiler-options.h)
- [source/slang/slang-compiler.cpp](source/slang/slang-compiler.cpp)
- [source/slang/slang-compiler.h](source/slang/slang-compiler.h)
- [source/slang/slang-diagnostics.lua](source/slang/slang-diagnostics.lua)
- [source/slang/slang-ir-obfuscate-loc.cpp](source/slang/slang-ir-obfuscate-loc.cpp)
- [source/slang/slang-options.cpp](source/slang/slang-options.cpp)
- [source/slang/slang-parameter-binding.cpp](source/slang/slang-parameter-binding.cpp)
- [source/slang/slang-preprocessor.cpp](source/slang/slang-preprocessor.cpp)
- [source/slang/slang-preprocessor.h](source/slang/slang-preprocessor.h)
- [source/slang/slang-reflection-api.cpp](source/slang/slang-reflection-api.cpp)
- [source/slang/slang-type-layout.cpp](source/slang/slang-type-layout.cpp)
- [source/slang/slang-type-layout.h](source/slang/slang-type-layout.h)
- [source/slang/slang.cpp](source/slang/slang.cpp)
- [source/slangc/main.cpp](source/slangc/main.cpp)
- [tests/reflection/content-var-layout.slang](tests/reflection/content-var-layout.slang)
- [tests/spirv/cmd-arg-debug-info.slang](tests/spirv/cmd-arg-debug-info.slang)
- [tools/platform/windows/win-window.cpp](tools/platform/windows/win-window.cpp)
- [tools/slang-static-unit-test/unit-test-downstream-args.cpp](tools/slang-static-unit-test/unit-test-downstream-args.cpp)
- [tools/slang-test/slangc-tool.cpp](tools/slang-test/slangc-tool.cpp)
- [tools/slang-unit-test/unit-test-content-var-layout-reflection.cpp](tools/slang-unit-test/unit-test-content-var-layout-reflection.cpp)
- [tools/slang-unit-test/unit-test-source-file-set-contents.cpp](tools/slang-unit-test/unit-test-source-file-set-contents.cpp)

</details>



## Purpose and scope

This page documents the command-line tools and shared option infrastructure in the supplied code references. It covers the `slangc` command-line interface and option parsing in detail, then describes the available code pointers for `slangi`, `slangd`, and `slang-replay` without inferring their implementations from filenames alone. The CLI option implementation is in `slang-options.cpp`; its opening comment identifies it as serving both the `slangc` command line and an API that accepts command-line argument strings [source/slang/slang-options.cpp:1-6]().

Sources: [source/slang/slang-options.cpp:1-6]()

## Overview

The documented `slangc` invocation accepts options followed by input files. Its help can be rendered in Markdown with `-help-style markdown -h` [docs/command-line-slangc-reference.md:1-12](). The option implementation explicitly serves both the executable’s command line and the API interface that consumes command-line argument strings [source/slang/slang-options.cpp:1-6]().

The option system represents each option with an `Option` record containing an option kind, name, usage and description strings, display name, and optional links. `_addOptions` transfers those fields into `CommandOptions` using `CommandOptions::add` [source/slang/slang-options.cpp:111-123](), [source/slang/slang-options.cpp:176-189](). `initCommandOptions` begins by registering help categories, including `General`, `Target`, `Downstream`, `Debugging`, `Repro`, `Experimental`, and `Internal` [source/slang/slang-options.cpp:191-216]().

| Tool or component | Role supported by the supplied references |
|---|---|
| `slangc` | CLI usage and generated option reference are documented [docs/command-line-slangc-reference.md:1-12](). |
| `slangi` | Listed as an interpreter in the requested page scope, but no implementation file or line range for it is supplied. |
| `slangd` | Listed as a daemon in the requested page scope; the supplied references do not include its implementation. |
| `slang-replay` | Listed as a replay tool in the requested page scope; the supplied references do not include its implementation. |
| `CommandOptions` | Receives option definitions through `_addOptions` and category registrations through `initCommandOptions` [source/slang/slang-options.cpp:176-216](). |
| `CommandOptionsWriter` | Its `Style` type is associated with the `HelpStyle` value category [source/slang/slang-options.cpp:125-146](), [source/slang/slang-options.cpp:161-172](). |

Sources: [docs/command-line-slangc-reference.md:1-12](), [source/slang/slang-options.cpp:111-123](), [source/slang/slang-options.cpp:125-146](), [source/slang/slang-options.cpp:161-216]()

## Command-Line Compilation Architecture

The command-line reference establishes the user-facing invocation and the available help-generation interface [docs/command-line-slangc-reference.md:1-12](). The supplied implementation excerpt establishes that option parsing is shared with an API interface, but does not show the `slangc` executable’s entry point or the full compilation call flow [source/slang/slang-options.cpp:1-6]().

**Diagram: From `slangc` usage to option definitions**

```mermaid
flowchart LR
    User["User or build script"]
    Usage["slangc [options...] [--] <input files>"]
    Parser["slang-options.cpp"]
    Init["initCommandOptions()"]
    Add["_addOptions()"]
    CommandOptions["CommandOptions"]
    Writer["CommandOptionsWriter::Style"]

    User --> Usage
    Usage --> Parser
    Parser --> Init
    Init --> Add
    Add --> CommandOptions
    Writer --> Init
```

`initCommandOptions` registers option categories, and `_addOptions` adds option records to `CommandOptions` [source/slang/slang-options.cpp:176-216](). The diagram describes that documented relationship; the available excerpt does not establish the executable’s runtime call sequence.

Sources: [docs/command-line-slangc-reference.md:1-12](), [source/slang/slang-options.cpp:176-216]()

### Input and standard input

The parser defines `-` as the command-line spelling for standard input and `<stdin>` as its display path. It sets a maximum input size of 256 MiB [source/slang/slang-options.cpp:47-50](). `_readStdinSource` clears its output buffer before reading, rejects a null input stream, and returns distinct results for success, read failure, or oversized input [source/slang/slang-options.cpp:54-67](), [source/slang/slang-options.cpp:81-109](). On Windows, it temporarily switches the stream to binary mode and restores the prior mode with a local guard [source/slang/slang-options.cpp:68-79](). The help reference says that stdin input requires `-lang`, because standard input has no filename extension [docs/command-line-slangc-reference.md:126-131]().

**Diagram: Standard-input handling entities**

```mermaid
flowchart TD
    Dash["kStdinCommandLinePath = '-'"]
    Display["kStdinDisplayPath = '<stdin>'"]
    Language["-lang"]
    Read["_readStdinSource()"]
    Result["StdinSourceReadResult"]
    Limit["kMaxStdinBytes"]
    Source["outSource"]

    Dash --> Read
    Display --> Read
    Language --> Read
    Read --> Limit
    Read --> Result
    Read --> Source
```

The names and data flow shown here are grounded in the constants, result enum, and `_readStdinSource` implementation; the `-lang` requirement is documented in the CLI reference [source/slang/slang-options.cpp:47-67](), [source/slang/slang-options.cpp:81-109](), [docs/command-line-slangc-reference.md:126-131]().

Sources: [source/slang/slang-options.cpp:47-109](), [docs/command-line-slangc-reference.md:126-131]()

## Option System Architecture

### `CommandOptions` Infrastructure

The implementation aliases `CompilerOptionName` as `OptionKind`. Each `Option` holds that kind and the text and metadata used to register it, including optional `CommandOptions::InputLink` entries [source/slang/slang-options.cpp:111-123](). `_addOptions` iterates the supplied option array and forwards these values to `CommandOptions::add` [source/slang/slang-options.cpp:176-189]().

`initCommandOptions` registers categories before option definitions are added. The visible registrations include `General`, `Target`, `Downstream`, `Debugging`, `Repro`, `Experimental`, and `Internal` [source/slang/slang-options.cpp:191-216](). The `ValueCategory` enum groups option value domains, including target, language, stage, optimization level, debug level, help style, and file-system type [source/slang/slang-options.cpp:125-146](). The available excerpt does not include the full option table or the complete parsing implementation.

**Diagram: Option metadata mapped into code entities**

```mermaid
graph LR
    Option["Option"]
    OptionKind["CompilerOptionName / OptionKind"]
    AddOptions["_addOptions()"]
    CommandOptions["CommandOptions"]
    Init["initCommandOptions()"]
    Category["CategoryKind"]
    HelpStyle["CommandOptionsWriter::Style"]
    ValueCategory["ValueCategory::HelpStyle"]

    Option --> OptionKind
    AddOptions --> Option
    AddOptions --> CommandOptions
    Init --> CommandOptions
    Init --> Category
    HelpStyle --> ValueCategory
```

`Option` uses `CompilerOptionName` as its kind, `_addOptions` registers option metadata with `CommandOptions`, and `initCommandOptions` creates categories [source/slang/slang-options.cpp:111-123](), [source/slang/slang-options.cpp:176-216](). The `HelpStyle` value category is specialized for `CommandOptionsWriter::Style` [source/slang/slang-options.cpp:161-172]().

Sources: [source/slang/slang-options.cpp:111-123](), [source/slang/slang-options.cpp:161-216]()

### Help generation and option reference

The CLI reference documents `-h`, `-help`, and `--help`, as well as Markdown help generation using `-help-style markdown -h` [docs/command-line-slangc-reference.md:7-12](), [docs/command-line-slangc-reference.md:102-115](). The implementation connects a `HelpStyle` value category to `CommandOptionsWriter::Style` [source/slang/slang-options.cpp:125-146](), [source/slang/slang-options.cpp:161-172](). The supplied source excerpt does not show the writer implementation or the code that emits the complete reference document.

Sources: [docs/command-line-slangc-reference.md:7-12](), [docs/command-line-slangc-reference.md:102-115](), [source/slang/slang-options.cpp:125-172]()

### Target inheritance and profile resolution

The compiler exposes `getEffectiveTargetProfile` overloads and `getEffectiveProfile` for combining target and entry-point profile information [source/slang/slang-compiler.h:165-193](). The implementation first reads a target’s profile and falls back to the supplied option set when the target profile family is unknown [source/slang/slang.cpp:81-90](). It applies target-format defaults: GLSL and SPIR-V formats default to GLSL 150 when the profile family is not GLSL, HLSL and DX bytecode formats default to DX 5.1, DXIL defaults to at least DX 6.0 (or DX 6.3 for whole-program generation), and Metal formats default to Metal 2.3 when their profile family is not Metal [source/slang/slang.cpp:92-154]().

`getEffectiveProfile` starts with the entry-point profile, then uses the target’s version when the target family differs or the target version is newer; the entry-point stage remains the basis of the effective profile [source/slang/slang.cpp:164-185](), [source/slang/slang-compiler.h:177-193]().

| Function | Responsibility |
|---|---|
| `getEffectiveTargetProfile(TargetRequest*, CompilerOptionSet&)` | Applies target-format defaults and accepts an option set for profile fallback and whole-program option queries [source/slang/slang.cpp:81-157](). |
| `getEffectiveTargetProfile(TargetRequest*)` | Delegates using the target request’s own option set [source/slang/slang.cpp:159-162](). |
| `getEffectiveProfile(EntryPoint*, TargetRequest*)` | Combines entry-point stage/profile information with target profile rules [source/slang/slang.cpp:164-185](). |

Sources: [source/slang/slang.cpp:81-185](), [source/slang/slang-compiler.h:165-193]()

## File System and IO Abstraction

- **Standard input:** `-` is the command-line path for stdin; `_readStdinSource` reads it in chunks, checks the configured maximum, and reports read or size failures through `StdinSourceReadResult` [source/slang/slang-options.cpp:47-67](), [source/slang/slang-options.cpp:81-109](). The CLI reference requires `-lang` for stdin [docs/command-line-slangc-reference.md:126-131]().
- **File-system option value type:** The `FileSystemType` value category is associated with `TypeTextUtil::FileSystemType` [source/slang/slang-options.cpp:125-146](), [source/slang/slang-options.cpp:161-172]().
- **Matrix layout:** The compiler defines `MatrixLayoutMode` values for row-major and column-major layout [source/slang/slang-compiler.h:99-108](). The CLI reference documents flags that select either default [docs/command-line-slangc-reference.md:134-141]().

Sources: [source/slang/slang-options.cpp:47-109](), [source/slang/slang-options.cpp:125-172](), [source/slang/slang-compiler.h:99-108](), [docs/command-line-slangc-reference.md:126-141]()

## Diagnostic Infrastructure

The supplied Lua diagnostic file describes the diagnostic-definition workflow and the helper functions used for errors, warnings, spans, and notes [source/slang/slang-diagnostics.lua:1-18](), [source/slang/slang-diagnostics.lua:84-98](). It includes command-line and host-platform diagnostics in the `0xxxx` range, including a `cannot-open-file` diagnostic with code `1` [source/slang/slang-diagnostics.lua:133-139]().

Diagnostic messages support parameter interpolation, including typed parameters and member access, and spans associate diagnostics with source locations [source/slang/slang-diagnostics.lua:71-82](). Warning definitions can use group sentinels such as `extra` and `pedantic` [source/slang/slang-diagnostics.lua:125-132](). The provided excerpt does not show how CLI diagnostics are routed to output streams.

Sources: [source/slang/slang-diagnostics.lua:1-18](), [source/slang/slang-diagnostics.lua:71-98](), [source/slang/slang-diagnostics.lua:125-139]()

## Auxiliary Tools

### `slangi` (interpreter)

`slangi` is in this page’s requested scope, but the supplied file contents do not include its entry point or interpreter implementation. The compiler umbrella header includes command-line and compiler infrastructure headers, but that alone does not establish how `slangi` invokes the VM or handles arguments [source/slang/slang-compiler.h:21-58]().

Sources: [source/slang/slang-compiler.h:21-58]()

### `slangd` (daemon)

`slangd` is in this page’s requested scope, but the supplied contents do not include its entry point or daemon implementation. The language-server implementation is covered by the separate Language Server page (8.3); no daemon behavior is inferred here.

Sources: [source/slang/slang-compiler.h:21-58]()

### `slang-replay`

`slang-replay` is in this page’s requested scope, but the supplied contents do not include the replay tool’s entry point or its command-line parsing. The provided compiler source includes `slang-repro.h` [source/slang/slang.cpp:39-43](), which is a code pointer related to repro infrastructure, not sufficient evidence for the replay executable’s behavior.

Sources: [source/slang/slang.cpp:39-43]()

---

# Page: Language Server (LSP)

# Language Server (LSP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/compiler-core/slang-language-server-protocol.cpp](source/compiler-core/slang-language-server-protocol.cpp)
- [source/compiler-core/slang-language-server-protocol.h](source/compiler-core/slang-language-server-protocol.h)
- [source/slang/slang-ast-expr.h](source/slang/slang-ast-expr.h)
- [source/slang/slang-ast-iterator.h](source/slang/slang-ast-iterator.h)
- [source/slang/slang-ast-print.cpp](source/slang/slang-ast-print.cpp)
- [source/slang/slang-language-server-ast-lookup.cpp](source/slang/slang-language-server-ast-lookup.cpp)
- [source/slang/slang-language-server-auto-format.cpp](source/slang/slang-language-server-auto-format.cpp)
- [source/slang/slang-language-server-auto-format.h](source/slang/slang-language-server-auto-format.h)
- [source/slang/slang-language-server-completion.cpp](source/slang/slang-language-server-completion.cpp)
- [source/slang/slang-language-server-completion.h](source/slang/slang-language-server-completion.h)
- [source/slang/slang-language-server-semantic-tokens.cpp](source/slang/slang-language-server-semantic-tokens.cpp)
- [source/slang/slang-language-server.cpp](source/slang/slang-language-server.cpp)
- [source/slang/slang-language-server.h](source/slang/slang-language-server.h)
- [source/slang/slang-workspace-version.cpp](source/slang/slang-workspace-version.cpp)
- [source/slang/slang-workspace-version.h](source/slang/slang-workspace-version.h)
- [tests/language-server/completion-resolve-stale.slang](tests/language-server/completion-resolve-stale.slang)
- [tests/language-server/completion-resolve-stale.slang.expected.txt](tests/language-server/completion-resolve-stale.slang.expected.txt)
- [tests/language-server/workspace-flavor-change.slang](tests/language-server/workspace-flavor-change.slang)
- [tests/language-server/workspace-flavor-change.slang.expected.txt](tests/language-server/workspace-flavor-change.slang.expected.txt)

</details>



## Purpose and scope

The Slang Language Server implements IDE-facing language services using the Language Server Protocol (LSP). Its visible implementation is organized around `LanguageServer`, `LanguageServerCore`, and the workspace/document model; the server advertises capabilities including navigation, completion, semantic tokens, and formatting. [source/slang/slang-language-server.cpp:3-4]()[source/slang/slang-language-server.cpp:141-172]()[source/slang/slang-language-server.h:95-154]()

This page covers the connection and request model, workspace snapshots, AST-based lookup, completion, semantic tokens, and formatting. The supplied source excerpts do not show the `slangd` executable entry point, so that entry point is not documented here. Sources: [source/slang/slang-language-server.cpp:3-4]()[source/slang/slang-language-server.h:95-154]()

## Architecture Overview

`LanguageServer` owns the JSON-RPC-facing responsibilities, while `LanguageServerCore` exposes feature operations and retains workspace and compiler-session state. `Workspace` tracks open documents and configuration, and `WorkspaceVersion` represents compiler-side state used for language services. [source/slang/slang-language-server.cpp:79-86]()[source/slang/slang-language-server.h:95-154]()[source/slang/slang-workspace-version.h:138-202]()

### Core Components

| Entity | Responsibility |
|---|---|
| `LanguageServer` | Initializes `JSONRPCConnection` on standard streams and sets up JSON-native type mapping before initializing the core. [source/slang/slang-language-server.cpp:79-86]() |
| `LanguageServerCore` | Holds the global session, `Workspace`, formatting and inlay-hint options, and declares the LSP feature operations. [source/slang/slang-language-server.h:95-154]() |
| `Workspace` | Stores workspace roots, search paths, macro and language-version settings, open documents, and cached workspace-version state. [source/slang/slang-workspace-version.h:162-202]() |
| `WorkspaceVersion` | Holds a `Linkage`, diagnostics, module state, markup ASTs, and macro content-assist information. [source/slang/slang-workspace-version.h:138-155]() |
| `DocumentVersion` | Stores a document’s URI, path, text, line data, and UTF-16/UTF-8 boundary mappings. [source/slang/slang-workspace-version.h:16-39]() |

Sources: [source/slang/slang-language-server.cpp:79-86]()[source/slang/slang-language-server.h:95-154]()[source/slang/slang-workspace-version.h:16-39]()[source/slang/slang-workspace-version.h:138-202]()

### Request Dispatch Flow

`LanguageServer::parseNextMessage` examines the JSON-RPC message type and handles lifecycle calls such as `exit`, `shutdown`, and `initialize`. Initialization derives server capabilities from the LSP request and advertises support for document synchronization, hover, definition, symbols, hints, formatting, completion, semantic tokens, and signature help. [source/slang/slang-language-server.cpp:116-172]()

**Diagram: JSON-RPC initialization and feature path**

```mermaid
graph TD
    Client["LSP client"] --> Connection["JSONRPCConnection::initWithStdStreams"]
    Connection --> Parse["LanguageServer::parseNextMessage"]
    Parse --> Init["LanguageServer::init"]
    Init --> CoreInit["LanguageServerCore::init"]
    CoreInit --> Workspace["Workspace::init"]
    Parse --> Capabilities["ServerCapabilities"]
    Parse --> Features["LanguageServerCore feature methods"]
```

Sources: [source/slang/slang-language-server.cpp:79-86]()[source/slang/slang-language-server.cpp:116-172]()[source/slang/slang-language-server.h:117-146]()

### Natural-language feature map

This map connects user-facing editor actions to code entities that implement or support them. Feature method declarations are in `LanguageServerCore`; the request loop and capability advertisement are in `LanguageServer`. [source/slang/slang-language-server.h:117-146]()[source/slang/slang-language-server.cpp:141-172]()

**Diagram: Editor actions to implementation entities**

```mermaid
graph LR
    Editor["Editor request"] --> Server["LanguageServer::parseNextMessage"]
    Server --> Core["LanguageServerCore"]
    Core --> Hover["hover"]
    Core --> Definition["gotoDefinition"]
    Core --> Completion["completion"]
    Core --> Tokens["semanticTokens"]
    Core --> Formatting["formatting"]
    Core --> RangeFormatting["rangeFormatting"]
    Core --> OnType["onTypeFormatting"]
    Completion --> CompletionContext["CompletionContext"]
    Definition --> ASTLookup["ASTLookupExprVisitor"]
    Tokens --> TokenBuilder["getSemanticTokens"]
    Formatting --> Formatter["FormatOptions"]
```

Sources: [source/slang/slang-language-server.cpp:116-172]()[source/slang/slang-language-server.h:123-146]()[source/slang/slang-language-server-completion.cpp:150-176]()[source/slang/slang-language-server-ast-lookup.cpp:99-114]()[source/slang/slang-language-server-semantic-tokens.cpp:56-70]()

## Workspace and Document Management

### Initialization and workspace roots

`LanguageServerCore::init` records workspace folders, constructs a `Workspace`, and converts folder URIs into root URIs. If no workspace-folder roots are supplied, it falls back to `rootUri` and then `rootPath`; it initializes the workspace with those roots and a global session. [source/slang/slang-language-server.cpp:59-76]()

`Workspace::init` canonicalizes root paths, walks directory contents, ignores directories whose names begin with `.`, and uses `.slang` and `.hlsl` files to establish workspace search paths. [source/slang/slang-workspace-version.cpp:178-219]()

Sources: [source/slang/slang-language-server.cpp:59-76]()[source/slang/slang-workspace-version.cpp:178-219]()

### Document synchronization and coordinate conversion

The server advertises open/close notifications and incremental document changes. [source/slang/slang-language-server.cpp:141-147]()

`Workspace::openDoc` creates a `DocumentVersion`, stores its text and path, adds the parent directory to workspace search paths, and invalidates the current workspace version. For a ranged change, `Workspace::changeDoc` converts the LSP’s zero-based UTF-16 start and end positions to one-based UTF-8 locations, obtains text offsets, constructs replacement text, and delegates to the full-text change operation. [source/slang/slang-workspace-version.cpp:32-41]()[source/slang/slang-workspace-version.cpp:43-71]()

`DocumentVersion` retains mappings for UTF-16 character indices and UTF-8 byte offsets, and exposes conversion methods between LSP and compiler-side location conventions. [source/slang/slang-workspace-version.h:16-55]()

**Diagram: Incremental document update**

```mermaid
sequenceDiagram
    participant Client as "LSP client"
    participant Server as "LanguageServer"
    participant Workspace as "Workspace"
    participant Doc as "DocumentVersion"
    Client->>Server: "textDocument/didChange"
    Server->>Workspace: "changeDoc(path, range, text)"
    Workspace->>Doc: "zeroBasedUTF16LocToOneBasedUTF8Loc"
    Workspace->>Doc: "getOffset(start and end)"
    Workspace->>Doc: "setText(newText)"
    Workspace->>Workspace: "invalidate()"
```

Sources: [source/slang/slang-language-server.cpp:141-147]()[source/slang/slang-workspace-version.cpp:43-71]()[source/slang/slang-workspace-version.h:16-55]()

### Workspace invalidation and configuration

`Workspace::invalidate` clears `currentVersion`. Document open, change, and close operations invalidate workspace state; configuration update methods also invalidate when the effective setting changes. [source/slang/slang-workspace-version.cpp:32-77]()[source/slang/slang-workspace-version.cpp:79-176]()[source/slang/slang-workspace-version.cpp:221-224]()

The workspace exposes updates for predefined macros, additional search paths, workspace search behavior, predefined language version, and workspace flavor. Macro strings can be parsed as `name=value` or as a name without an explicit value. [source/slang/slang-workspace-version.cpp:79-119]()[source/slang/slang-workspace-version.cpp:121-176]()

Sources: [source/slang/slang-workspace-version.cpp:32-77]()[source/slang/slang-workspace-version.cpp:79-176]()[source/slang/slang-workspace-version.cpp:221-224]()[source/slang/slang-workspace-version.h:162-199]()

## Language Features Implementation

### AST Lookup and Navigation

`ASTLookupContext` carries the linkage, document, source manager, cursor location, requested lookup type, current AST node path, and collected results. `Loc::fromSourceLoc` converts compiler source locations into human-readable line and column coordinates using the `SourceManager`. [source/slang/slang-language-server-ast-lookup.cpp:8-33]()

`ASTLookupExprVisitor` traverses expression forms and tests source ranges against the cursor. For example, its application-expression handling checks whether the cursor lies between the recorded argument delimiters when lookup is for an invocation; a match records the current node path and application expression. [source/slang/slang-language-server-ast-lookup.cpp:99-114]()[source/slang/slang-language-server-ast-lookup.cpp:190-205]()

The AST contains source-oriented expression information useful to lookup. `DeclRefExpr` stores a declaration reference, name, original expression, and scope; `AppExprBase` stores argument delimiter locations specifically noted as language-server data. [source/slang/slang-ast-expr.h:24-40]()[source/slang/slang-ast-expr.h:218-232]()

Sources: [source/slang/slang-language-server-ast-lookup.cpp:8-33]()[source/slang/slang-language-server-ast-lookup.cpp:76-95]()[source/slang/slang-language-server-ast-lookup.cpp:99-114]()[source/slang/slang-language-server-ast-lookup.cpp:190-205]()[source/slang/slang-ast-expr.h:24-40]()[source/slang/slang-ast-expr.h:218-232]()

### Auto-Completion

`CompletionContext::tryCompleteHLSLSemantic` checks whether the compiler’s completion scope is `HLSLSemantics`; if so, it emits completion items from the HLSL semantic-name list. `tryCompleteAttributes` similarly checks the `Attribute` scope and delegates to `collectAttributes`. [source/slang/slang-language-server-completion.cpp:95-138]()[source/slang/slang-language-server-completion.cpp:150-176]()

`gatherFileAndModuleCompletionItems` prepares file and module suggestions by normalizing the prefix and enumerating candidate directories. Completion-related request data is represented in `Command`, which has optional storage for completion parameters and completion-resolve items. [source/slang/slang-language-server-completion.cpp:178-237]()[source/slang/slang-language-server.h:17-82]()

| Completion context | Code entity | Behavior |
|---|---|---|
| HLSL semantic | `tryCompleteHLSLSemantic` | Returns keyword-kind items from `hlslSemanticNames` when the compiler reports the HLSL-semantics scope. [source/slang/slang-language-server-completion.cpp:95-138]()[source/slang/slang-language-server-completion.cpp:150-166]() |
| Attribute | `tryCompleteAttributes` | Checks the attribute scope and delegates to `collectAttributes`. [source/slang/slang-language-server-completion.cpp:168-176]() |
| File or module path | `gatherFileAndModuleCompletionItems` | Normalizes a prefix and enumerates filesystem candidates for completion. [source/slang/slang-language-server-completion.cpp:178-237]() |

Sources: [source/slang/slang-language-server-completion.cpp:95-138]()[source/slang/slang-language-server-completion.cpp:150-176]()[source/slang/slang-language-server-completion.cpp:178-237]()[source/slang/slang-language-server.h:17-82]()

### Semantic Tokens

The semantic-token implementation defines token types including `type`, `enumMember`, `variable`, `parameter`, `function`, `property`, `namespace`, `keyword`, `macro`, and `string`. `getSemanticTokens` walks the module AST using `iterateASTWithLanguageServerFilter`, then classifies declaration references and other syntax nodes. [source/slang/slang-language-server-semantic-tokens.cpp:13-29]()[source/slang/slang-language-server-semantic-tokens.cpp:56-70]()[source/slang/slang-language-server-semantic-tokens.cpp:147-170]()

`handleDeclRef` resolves the referenced declaration, rejects synthetic or non-highlightable names and locations outside the requested file, then assigns token categories according to declaration kind. Examples include aggregate and simple types, properties, parameters, variables, functions, enum cases, and namespaces. [source/slang/slang-language-server-semantic-tokens.cpp:71-146]()

| AST declaration kind | Semantic token category |
|---|---|
| `AggTypeDecl`, `SimpleTypeDecl`, `ConstructorDecl` | `Type` [source/slang/slang-language-server-semantic-tokens.cpp:93-110]() |
| `PropertyDecl` | `Property` [source/slang/slang-language-server-semantic-tokens.cpp:111-114]() |
| `ParamDecl` | `Parameter` [source/slang/slang-language-server-semantic-tokens.cpp:115-118]() |
| `VarDecl` | `Variable`, subject to the member-expression exclusion [source/slang/slang-language-server-semantic-tokens.cpp:119-126]() |
| `FunctionDeclBase` | `Function` [source/slang/slang-language-server-semantic-tokens.cpp:127-130]() |
| `EnumCaseDecl` | `EnumMember` [source/slang/slang-language-server-semantic-tokens.cpp:131-134]() |
| `NamespaceDecl` | `Namespace` [source/slang/slang-language-server-semantic-tokens.cpp:135-138]() |

**Diagram: AST nodes to semantic-token output**

```mermaid
graph LR
    Module["Module::getModuleDecl"] --> Iterate["iterateASTWithLanguageServerFilter"]
    Iterate --> Node["SyntaxNode"]
    Node --> DeclRefExpr["DeclRefExpr"]
    Node --> OverloadedExpr["OverloadedExpr"]
    DeclRefExpr --> Handle["handleDeclRef"]
    OverloadedExpr --> Handle
    Handle --> DeclKind["Decl kind classification"]
    DeclKind --> Token["SemanticToken"]
    Token --> Types["kSemanticTokenTypes"]
```

Sources: [source/slang/slang-language-server-semantic-tokens.cpp:13-29]()[source/slang/slang-language-server-semantic-tokens.cpp:56-70]()[source/slang/slang-language-server-semantic-tokens.cpp:71-146]()[source/slang/slang-language-server-semantic-tokens.cpp:147-182]()

### Auto-Formatting

`findClangFormatTool` searches for an executable named `clang-format` (with the platform executable suffix). It checks the executable location, the directory containing the Slang shared library, and, when the path indicates a VS Code extensions directory, a bundled C++ extension location. [source/slang/slang-language-server-auto-format.cpp:10-68]()

`extractFormattingExclusionRanges` lexes source text and finds `spirv_asm` blocks by tracking braces. It returns source-offset ranges for blocks with a matching closing brace, allowing those regions to be treated as formatting exclusions by the formatting implementation. [source/slang/slang-language-server-auto-format.cpp:70-142]()

The LSP initialization advertises document, range, and on-type formatting. The first on-type trigger is `}`, with additional triggers `;`, `:`, and `{`. [source/slang/slang-language-server.cpp:151-157]()

Sources: [source/slang/slang-language-server-auto-format.cpp:10-68]()[source/slang/slang-language-server-auto-format.cpp:70-142]()[source/slang/slang-language-server.cpp:151-157]()

## Data Flow: AST to Editor Features

The LSP feature layer connects editor positions and requests to compiler structures. `DocumentVersion` performs coordinate conversions; AST lookup uses `SourceManager` locations and syntax-node paths; semantic-token generation walks a module’s AST and maps declaration kinds to token categories. [source/slang/slang-workspace-version.h:16-55]()[source/slang/slang-language-server-ast-lookup.cpp:8-33]()[source/slang/slang-language-server-semantic-tokens.cpp:56-70]()

**Diagram: LSP coordinates to compiler AST entities**

```mermaid
graph LR
    Position["LanguageServerProtocol::Position"] --> Convert["DocumentVersion::zeroBasedUTF16LocToOneBasedUTF8Loc"]
    Convert --> Offset["DocumentVersion::getOffset"]
    Offset --> Document["DocumentVersion"]
    Document --> SourceManager["SourceManager"]
    SourceManager --> ASTLookup["ASTLookupContext"]
    ASTLookup --> Visitor["ASTLookupExprVisitor"]
    Visitor --> NodePath["ASTLookupResult::path"]
    NodePath --> Expr["DeclRefExpr or AppExprBase"]
```

Sources: [source/slang/slang-workspace-version.h:16-55]()[source/slang/slang-workspace-version.h:68-84]()[source/slang/slang-language-server-ast-lookup.cpp:8-33]()[source/slang/slang-language-server-ast-lookup.cpp:99-114]()[source/slang/slang-ast-expr.h:24-40]()[source/slang/slang-ast-expr.h:218-232]()

## Key Functions and Classes

| Class or function | Role |
|---|---|
| `LanguageServer::init` | Initializes the JSON-RPC connection, JSON-native type mapping, and core workspace. [source/slang/slang-language-server.cpp:79-86]() |
| `LanguageServerCore::init` | Derives workspace roots and initializes `Workspace` using a global session. [source/slang/slang-language-server.cpp:59-76]() |
| `LanguageServer::parseNextMessage` | Reads the next JSON-RPC message and handles lifecycle requests and initialization capability setup. [source/slang/slang-language-server.cpp:116-172]() |
| `Workspace::openDoc` / `changeDoc` / `closeDoc` | Updates open-document state and invalidates cached workspace state. [source/slang/slang-workspace-version.cpp:32-77]() |
| `DocumentVersion::zeroBasedUTF16LocToOneBasedUTF8Loc` | Converts LSP positions to document/compiler location conventions. [source/slang/slang-workspace-version.h:41-55]() |
| `ASTLookupExprVisitor` | Traverses expressions and records cursor-relevant AST paths. [source/slang/slang-language-server-ast-lookup.cpp:99-114]()[source/slang/slang-language-server-ast-lookup.cpp:190-205]() |
| `CompletionContext::tryCompleteHLSLSemantic` | Produces HLSL semantic completion items when the completion scope matches. [source/slang/slang-language-server-completion.cpp:150-166]() |
| `getSemanticTokens` | Traverses a module AST and builds semantic token results. [source/slang/slang-language-server-semantic-tokens.cpp:56-70]()[source/slang/slang-language-server-semantic-tokens.cpp:147-182]() |
| `findClangFormatTool` | Searches for a usable `clang-format` executable. [source/slang/slang-language-server-auto-format.cpp:10-68]() |
| `extractFormattingExclusionRanges` | Lexes source and identifies `spirv_asm` source ranges. [source/slang/slang-language-server-auto-format.cpp:70-142]() |

Sources: [source/slang/slang-language-server.cpp:59-86]()[source/slang/slang-language-server.cpp:116-172]()[source/slang/slang-workspace-version.cpp:32-77]()[source/slang/slang-workspace-version.h:16-55]()[source/slang/slang-language-server-ast-lookup.cpp:99-114]()[source/slang/slang-language-server-completion.cpp:150-166]()[source/slang/slang-language-server-semantic-tokens.cpp:56-70]()[source/slang/slang-language-server-auto-format.cpp:10-68]()

---

# Page: Diagnostic Infrastructure

# Diagnostic Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/compiler-core/slang-diagnostic-sink.cpp](source/compiler-core/slang-diagnostic-sink.cpp)
- [source/compiler-core/slang-diagnostic-sink.h](source/compiler-core/slang-diagnostic-sink.h)
- [source/compiler-core/slang-misc-diagnostic-defs.h](source/compiler-core/slang-misc-diagnostic-defs.h)
- [source/compiler-core/slang-rich-diagnostics-render.cpp](source/compiler-core/slang-rich-diagnostics-render.cpp)
- [source/compiler-core/slang-rich-diagnostics-render.h](source/compiler-core/slang-rich-diagnostics-render.h)
- [source/slang/slang-diagnostics-helpers.lua](source/slang/slang-diagnostics-helpers.lua)
- [source/slang/slang-rich-diagnostics.cpp](source/slang/slang-rich-diagnostics.cpp)
- [source/slang/slang-rich-diagnostics.h](source/slang/slang-rich-diagnostics.h)
- [source/slang/slang-rich-diagnostics.h.lua](source/slang/slang-rich-diagnostics.h.lua)
- [tests/diagnostics/diagnostic-format-notes.slang](tests/diagnostics/diagnostic-format-notes.slang)
- [tests/diagnostics/diagnostic-format.slang](tests/diagnostics/diagnostic-format.slang)
- [tools/slang-unit-test/unit-test-diagnostic-format.cpp](tools/slang-unit-test/unit-test-diagnostic-format.cpp)

</details>



## Purpose and scope

Slang’s diagnostic infrastructure collects compiler messages, carries source locations and structured spans, and renders diagnostics for users and tools. This page covers the diagnostic sink and formatting interfaces, rich-diagnostic data and rendering, the visible Lua/FIDDLE definition machinery, and the limits of what can be established here about source-location internals and obfuscated locations. [source/compiler-core/slang-diagnostic-sink.h:81-116]()[source/compiler-core/slang-rich-diagnostics-render.h:13-55]()[source/slang/slang-rich-diagnostics.h:26-92]()

Sources: [source/compiler-core/slang-diagnostic-sink.h:81-116](), [source/compiler-core/slang-rich-diagnostics-render.h:13-55](), [source/slang/slang-rich-diagnostics.h:26-92]()

## Overview and data flow

The system has a legacy diagnostic representation (`Diagnostic` and `DiagnosticInfo`), a sink that manages diagnostic behavior and output, and a structured representation (`GenericDiagnostic`) used by the rich renderer. The Lua/FIDDLE path generates typed rich-diagnostic structures and conversion helpers; the renderer turns structured diagnostics into text. [source/compiler-core/slang-diagnostic-sink.h:81-116]()[source/compiler-core/slang-diagnostic-sink.h:188-206]()[source/compiler-core/slang-rich-diagnostics-render.h:13-55]()[source/slang/slang-rich-diagnostics.h:32-92]()

### Diagnostic data flow

```mermaid
flowchart LR
    Lua["slang-diagnostics.lua and Lua helpers"] --> Fiddle["FIDDLE templates"]
    Fiddle --> GeneratedH["slang-rich-diagnostics.h.fiddle"]
    Fiddle --> GeneratedCpp["slang-rich-diagnostics.cpp.fiddle"]
    GeneratedH --> Typed["Generated diagnostic structs"]
    Typed --> Generic["GenericDiagnostic"]
    Sink["DiagnosticSink"] --> Legacy["Diagnostic and DiagnosticInfo"]
    Generic --> Renderer["DiagnosticRenderer"]
    Legacy --> Text["Legacy formatted output"]
    Renderer --> Text
```

Sources: [source/slang/slang-rich-diagnostics.h:10-11](), [source/slang/slang-rich-diagnostics.h:32-92](), [source/slang/slang-rich-diagnostics.cpp:10-11](), [source/slang/slang-rich-diagnostics.cpp:17-43](), [source/compiler-core/slang-rich-diagnostics-render.cpp:32-38](), [source/compiler-core/slang-diagnostic-sink.h:81-116]()

### Natural-language concepts mapped to code entities

The following diagram connects diagnostic concepts to the symbols and files implementing them. The Lua diagnostic-definition file is referenced by the FIDDLE templates, while the helper and generated-output include points are visible in the provided sources. [source/slang/slang-rich-diagnostics.h:32-92]()[source/slang/slang-rich-diagnostics.cpp:17-43]()[source/slang/slang-rich-diagnostics.h.lua:1-10]()

```mermaid
flowchart TB
    Definitions["Lua diagnostic definitions"] --> Helpers["slang-diagnostics-helpers.lua"]
    Definitions --> LuaModule["slang-rich-diagnostics.h.lua"]
    LuaModule --> TemplateH["FIDDLE template in slang-rich-diagnostics.h"]
    LuaModule --> TemplateCpp["FIDDLE template in slang-rich-diagnostics.cpp"]
    TemplateH --> Structs["Diagnostics generated structs"]
    TemplateCpp --> Conversion["toGenericDiagnostic"]
    Structs --> Conversion
    Conversion --> Generic["GenericDiagnostic"]
    Generic --> Render["renderDiagnostic"]
```

Sources: [source/slang/slang-rich-diagnostics.h.lua:1-10](), [source/slang/slang-rich-diagnostics.h:32-92](), [source/slang/slang-rich-diagnostics.cpp:17-43](), [source/compiler-core/slang-rich-diagnostics-render.h:46-55]()

## Diagnostic definitions and FIDDLE generation

`DiagnosticInfo` is the static catalog record: it contains a numeric ID, default `Severity`, unique name, message format, and a `WarningLevel` that defaults to `Default`. The C++ catalog pattern is documented in `slang-misc-diagnostic-defs.h` as a multi-include `DIAGNOSTIC(id, severity, name, messageFormat)` list. [source/compiler-core/slang-diagnostic-sink.h:81-98]()[source/compiler-core/slang-misc-diagnostic-defs.h:3-19]()

The rich-diagnostic header contains a FIDDLE template that emits one parameter structure per Lua diagnostic. The generated structures contain typed parameters and locations, optional nested structures for variadic spans or notes, a `toGenericDiagnostic()` method, and a static `getInfo()` method. The compiled header includes the generated `.fiddle` output. [source/slang/slang-rich-diagnostics.h:32-92]()

The implementation template emits `DiagnosticInfo` entries and `getInfo()` implementations, builds the `kRichDiagnostics` catalog, and generates diagnostic-to-`GenericDiagnostic` conversion code. `getRichDiagnosticsInfo()` and `getRichDiagnosticsInfoCount()` expose the generated catalog. [source/slang/slang-rich-diagnostics.cpp:17-52]()

`slang-rich-diagnostics.h.lua` maps Lua parameter types such as `type`, `decl`, `expr`, `irinst`, and `codegentarget` to C++ types. It also maps typed locations to extraction expressions—for example, declarations use `getDiagnosticPos`, expressions use `->loc`, and IR instructions use `->sourceLoc`. Invalid type or location names produce errors with suggestions based on edit distance. [source/slang/slang-rich-diagnostics.h.lua:45-94]()[source/slang/slang-rich-diagnostics.h.lua:96-155]()

The shared diagnostic helpers define warning-group sentinels for `all`, `extra`, and `pedantic`. They also configure uniqueness and cross-catalog checks, including a list of C++ diagnostic-definition files and intentional shared codes. [source/slang/slang-diagnostics-helpers.lua:1-12]()[source/slang/slang-diagnostics-helpers.lua:62-78]()[source/slang/slang-diagnostics-helpers.lua:80-141]()

| Entity | Role |
|---|---|
| `DiagnosticInfo` | Static diagnostic metadata, including ID, severity, name, message format, and warning group. [source/compiler-core/slang-diagnostic-sink.h:81-98]() |
| `DIAGNOSTIC(...)` | Multi-include declaration pattern for the C++ catalog. [source/compiler-core/slang-misc-diagnostic-defs.h:3-19]() |
| `slang-rich-diagnostics.h.lua` | Lua helpers for type mapping, location extraction, and naming conversions used by FIDDLE templates. [source/slang/slang-rich-diagnostics.h.lua:14-63]()[source/slang/slang-rich-diagnostics.h.lua:96-155]() |
| `Diagnostics::<name>` | Generated typed parameter structure with `toGenericDiagnostic()` and `getInfo()`. [source/slang/slang-rich-diagnostics.h:32-85]() |
| `getRichDiagnosticsInfo()` | Accessor for the generated rich-diagnostic metadata array. [source/slang/slang-rich-diagnostics.cpp:45-52]() |

Sources: [source/compiler-core/slang-diagnostic-sink.h:81-98](), [source/compiler-core/slang-misc-diagnostic-defs.h:3-19](), [source/slang/slang-diagnostics-helpers.lua:1-12](), [source/slang/slang-diagnostics-helpers.lua:62-141](), [source/slang/slang-rich-diagnostics.h.lua:14-155](), [source/slang/slang-rich-diagnostics.h:32-92](), [source/slang/slang-rich-diagnostics.cpp:17-52]()

## Diagnostic sink and legacy formatting

`DiagnosticSink` is the common interface for sink behavior. Its flags include verbose paths, source-line display, humane locations, warning promotion, language-server formatting, and rich-diagnostic generation. The sink header also defines `Severity` and `WarningLevel`; the warning groups are independent, with `Default` always emitted and non-default groups enabled separately. [source/compiler-core/slang-diagnostic-sink.h:13-33]()[source/compiler-core/slang-diagnostic-sink.h:188-206]()

A `Diagnostic` instance carries a message, `SourceLoc`, error ID, and severity. `DiagnosticInfo` provides the catalog metadata used to form such messages. [source/compiler-core/slang-diagnostic-sink.h:81-116]()

Legacy message formatting uses `$0` through `$9` placeholders. `formatDiagnosticMessage` appends literal spans, emits a single dollar for `$$`, and invokes the argument’s print function for a numbered placeholder; missing arguments and invalid format characters trigger invalid-operation handling. [source/compiler-core/slang-diagnostic-sink.cpp:78-146]()

The `printDiagnosticArg` overloads serialize common values, including strings, numeric types, names, token types, and tokens. `getDiagnosticPos(Token const&)` returns the token’s location. [source/compiler-core/slang-diagnostic-sink.cpp:16-76]()

`formatDiagnostic` writes the humane path and line when requested, adds a column for language-server formatting, then emits the severity, optional error ID, message, and newline. [source/compiler-core/slang-diagnostic-sink.cpp:148-177]()

```mermaid
flowchart LR
    Info["DiagnosticInfo"] --> Diagnose["DiagnosticSink behavior"]
    Args["DiagnosticArg values"] --> FormatMessage["formatDiagnosticMessage"]
    FormatMessage --> Diagnostic["Diagnostic"]
    Location["SourceLoc or Token.loc"] --> Diagnostic
    Diagnostic --> Format["formatDiagnostic"]
    Flags["DiagnosticSink::Flag"] --> Format
    Format --> Output["Formatted text"]
```

Sources: [source/compiler-core/slang-diagnostic-sink.h:81-116](), [source/compiler-core/slang-diagnostic-sink.h:188-206](), [source/compiler-core/slang-diagnostic-sink.cpp:16-76](), [source/compiler-core/slang-diagnostic-sink.cpp:78-177]()

## Rich diagnostics and rendering

`GenericDiagnostic` is the renderer-facing representation. It contains a code, severity, message, primary span, secondary spans, and notes. A `DiagnosticSpan` combines a `SourceRange` with a message; a `DiagnosticNote` has its own message and span plus secondary spans. Render options select terminal colors, Unicode glyphs, and a diagnostic format. [source/compiler-core/slang-rich-diagnostics-render.h:13-44]()

The renderer’s documented pipeline separates layout from character emission: `createLayout` constructs a `DiagnosticLayout` from a `GenericDiagnostic`, then `renderFromLayout` emits the formatted lines. `DiagnosticRenderer::render` selects Visual Studio rendering when requested and otherwise uses the standard layout renderer. [source/compiler-core/slang-rich-diagnostics-render.cpp:32-38]()[source/compiler-core/slang-rich-diagnostics-render.cpp:132-156]()

For source alignment, `decodeCodePoint` reads UTF-8 code points, `displayWidth` sums their terminal widths, and `byteOffsetForCodePointColumn` translates a 1-based code-point column to a byte offset. The width approximation treats combining marks as zero-width and common East-Asian wide ranges as two columns; tabs count as one column in this renderer. [source/compiler-core/slang-rich-diagnostics-render.cpp:40-113]()[source/compiler-core/slang-rich-diagnostics-render.cpp:115-130]()

The renderer chooses Unicode glyphs only when Unicode output is enabled and the format is not Visual Studio; otherwise it selects ASCII glyphs. [source/compiler-core/slang-rich-diagnostics-render.cpp:132-146]()

### Renderer entities and output stages

```mermaid
flowchart LR
    Input["GenericDiagnostic"] --> Layout["DiagnosticRenderer::createLayout"]
    Layout --> Choice{"DiagnosticRenderOptions::format"}
    Choice -->|"Visual Studio"| VS["renderVisualStudio"]
    Choice -->|"Other formats"| Standard["renderFromLayout"]
    Options["enableUnicode and format"] --> Glyphs["s_unicodeGlyphs or s_asciiGlyphs"]
    Source["SourceManager and source locations"] --> Layout
    Width["displayWidth and byteOffsetForCodePointColumn"] --> Layout
    VS --> Text["Rendered diagnostic"]
    Standard --> Text
```

Sources: [source/compiler-core/slang-rich-diagnostics-render.h:29-50](), [source/compiler-core/slang-rich-diagnostics-render.cpp:32-38](), [source/compiler-core/slang-rich-diagnostics-render.cpp:40-130](), [source/compiler-core/slang-rich-diagnostics-render.cpp:132-156]()

## Source locations and obfuscated locations

The supplied diagnostic interfaces show that source locations are carried by `Diagnostic` as `SourceLoc`, by rich spans as `SourceRange`, and by renderer calls through a `SourceManager` pointer and a `SourceLocationLexer`. The renderer also uses source locations to obtain and align source text. [source/compiler-core/slang-diagnostic-sink.h:100-116]()[source/compiler-core/slang-rich-diagnostics-render.h:13-16]()[source/compiler-core/slang-rich-diagnostics-render.h:46-55]()[source/compiler-core/slang-rich-diagnostics-render.cpp:132-160]()

The available contents do not include the implementation of `SourceLoc`, `SourceManager`, or source-location obfuscation. Consequently, details such as location encoding, `#line` remapping, obfuscation algorithms, or the transformation of IR locations cannot be documented from these sources without speculation. The traceable boundary here is the location-bearing diagnostic data and the renderer’s dependence on source-manager lookup. [source/compiler-core/slang-diagnostic-sink.h:100-116]()[source/compiler-core/slang-rich-diagnostics-render.h:13-16]()[source/compiler-core/slang-rich-diagnostics-render.cpp:132-160]()

Sources: [source/compiler-core/slang-diagnostic-sink.h:100-116](), [source/compiler-core/slang-rich-diagnostics-render.h:13-16](), [source/compiler-core/slang-rich-diagnostics-render.h:46-55](), [source/compiler-core/slang-rich-diagnostics-render.cpp:132-160]()

## Output formats and tests

The public-facing unit tests configure `DiagnosticFormat`, `DiagnosticColor`, `WarningsAsErrors`, and `EnableMachineReadableDiagnostics` through compiler options. They exercise diagnostics from both module loading and target-code generation, including propagation of the chosen format through the target stage. [tools/slang-unit-test/unit-test-diagnostic-format.cpp:12-60]()[tools/slang-unit-test/unit-test-diagnostic-format.cpp:63-91]()

The tests verify default and Visual Studio formatting, machine-readable output taking precedence over Visual Studio formatting, warning promotion, and legacy sink formatting. The legacy sink test also checks that a multiline message is indented on continuation lines. [tools/slang-unit-test/unit-test-diagnostic-format.cpp:94-157]()

The diagnostic-format test file documents default, Visual Studio, and tab-separated machine-readable output expectations, including location-bearing output and precedence of machine-readable output over the requested Visual Studio format. [tests/diagnostics/diagnostic-format.slang:1-49]()

Sources: [tools/slang-unit-test/unit-test-diagnostic-format.cpp:12-91](), [tools/slang-unit-test/unit-test-diagnostic-format.cpp:94-157](), [tests/diagnostics/diagnostic-format.slang:1-49]()

---

# Page: Documentation Generation & Debugging Aids

# Documentation Generation & Debugging Aids

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clangd](.clangd)
- [.github/workflows/check-doc-gaps.yml](.github/workflows/check-doc-gaps.yml)
- [.github/workflows/nightly-slang-test.yml](.github/workflows/nightly-slang-test.yml)
- [.lldbinit](.lldbinit)
- [docs/_config.yml](docs/_config.yml)
- [docs/_includes/anchor_headings.html](docs/_includes/anchor_headings.html)
- [docs/_layouts/user-guide.html](docs/_layouts/user-guide.html)
- [docs/assets/css/style.scss](docs/assets/css/style.scss)
- [docs/build_reference.ps1](docs/build_reference.ps1)
- [docs/build_toc.ps1](docs/build_toc.ps1)
- [docs/debugging.md](docs/debugging.md)
- [docs/generated/design/_meta/doc-gap-state.json](docs/generated/design/_meta/doc-gap-state.json)
- [docs/generated/design/_meta/gap-intake/cross-cutting/serialization.md.gap-intake.md](docs/generated/design/_meta/gap-intake/cross-cutting/serialization.md.gap-intake.md)
- [docs/generated/design/_meta/gap-intake/ir-reference/generics-and-existentials.md.gap-intake.md](docs/generated/design/_meta/gap-intake/ir-reference/generics-and-existentials.md.gap-intake.md)
- [docs/generated/design/_meta/gap-intake/ir-reference/misc.md.gap-intake.md](docs/generated/design/_meta/gap-intake/ir-reference/misc.md.gap-intake.md)
- [docs/generated/design/_meta/gap-intake/target-pipelines/metal.md.gap-intake.md](docs/generated/design/_meta/gap-intake/target-pipelines/metal.md.gap-intake.md)
- [docs/generated/design/_meta/gap-intake/target-pipelines/spirv.md.gap-intake.md](docs/generated/design/_meta/gap-intake/target-pipelines/spirv.md.gap-intake.md)
- [docs/generated/design/_meta/gap-intake/target-pipelines/wgsl.md.gap-intake.md](docs/generated/design/_meta/gap-intake/target-pipelines/wgsl.md.gap-intake.md)
- [docs/generated/design/_meta/prompts/_common.md](docs/generated/design/_meta/prompts/_common.md)
- [docs/generated/design/_meta/prompts/_gap-intake.md](docs/generated/design/_meta/prompts/_gap-intake.md)
- [docs/generated/design/_meta/regenerate.md](docs/generated/design/_meta/regenerate.md)
- [docs/generated/design/_meta/regenerate.py](docs/generated/design/_meta/regenerate.py)
- [docs/generated/design/_meta/schema/doc-gap-state.schema.json](docs/generated/design/_meta/schema/doc-gap-state.schema.json)
- [docs/generated/design/_meta/schema/gap-intake-report.schema.json](docs/generated/design/_meta/schema/gap-intake-report.schema.json)
- [docs/generated/tests/README.md](docs/generated/tests/README.md)
- [docs/generated/tests/_meta/PIPELINE.md](docs/generated/tests/_meta/PIPELINE.md)
- [docs/generated/tests/_meta/agentic-coverage-excludes.txt](docs/generated/tests/_meta/agentic-coverage-excludes.txt)
- [docs/generated/tests/_meta/expected-failures.txt](docs/generated/tests/_meta/expected-failures.txt)
- [docs/generated/tests/_meta/findings-state.json](docs/generated/tests/_meta/findings-state.json)
- [docs/generated/tests/_meta/findings/resolved/countof-on-array-returns-element-size.yaml](docs/generated/tests/_meta/findings/resolved/countof-on-array-returns-element-size.yaml)
- [docs/generated/tests/_meta/regenerate.md](docs/generated/tests/_meta/regenerate.md)
- [docs/generated/tests/_meta/regenerate.py](docs/generated/tests/_meta/regenerate.py)
- [docs/generated/tests/design/cross-cutting/diagnostics-catalog/README.md](docs/generated/tests/design/cross-cutting/diagnostics-catalog/README.md)
- [docs/generated/tests/design/cross-cutting/diagnostics-catalog/_prompt.md](docs/generated/tests/design/cross-cutting/diagnostics-catalog/_prompt.md)
- [docs/generated/tests/design/ir-reference/misc/README.md](docs/generated/tests/design/ir-reference/misc/README.md)
- [docs/generated/tests/design/ir-reference/misc/string-hash-non-literal-diagnostic.slang](docs/generated/tests/design/ir-reference/misc/string-hash-non-literal-diagnostic.slang)
- [docs/generated/tests/design/name-resolution/overload-resolution/README.md](docs/generated/tests/design/name-resolution/overload-resolution/README.md)
- [docs/generated/tests/design/name-resolution/overload-resolution/_prompt.md](docs/generated/tests/design/name-resolution/overload-resolution/_prompt.md)
- [docs/generated/tests/design/name-resolution/overload-resolution/fastpath-declines-in-glsl-operator-scope.slang](docs/generated/tests/design/name-resolution/overload-resolution/fastpath-declines-in-glsl-operator-scope.slang)
- [docs/generated/tests/design/pipeline/05-ir-passes/README.md](docs/generated/tests/design/pipeline/05-ir-passes/README.md)
- [docs/scripts/Program.cs](docs/scripts/Program.cs)
- [docs/stdlib-doc.md](docs/stdlib-doc.md)
- [docs/user-guide/11-language-version.md](docs/user-guide/11-language-version.md)
- [docs/user-guide/a1-01-matrix-layout.md](docs/user-guide/a1-01-matrix-layout.md)
- [docs/user-guide/a1-03-obfuscation.md](docs/user-guide/a1-03-obfuscation.md)
- [docs/user-guide/a1-04-interop.md](docs/user-guide/a1-04-interop.md)
- [docs/user-guide/a1-05-uniformity.md](docs/user-guide/a1-05-uniformity.md)
- [docs/user-guide/a1-special-topics.md](docs/user-guide/a1-special-topics.md)
- [docs/user-guide/a2-target-specific-features.md](docs/user-guide/a2-target-specific-features.md)
- [docs/user-guide/index.md](docs/user-guide/index.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [source/compiler-core/slang-doc-extractor.cpp](source/compiler-core/slang-doc-extractor.cpp)
- [source/compiler-core/slang-doc-extractor.h](source/compiler-core/slang-doc-extractor.h)
- [source/core/core_lldb.py](source/core/core_lldb.py)
- [source/slang/slang-doc-ast.cpp](source/slang/slang-doc-ast.cpp)
- [source/slang/slang-doc-ast.h](source/slang/slang-doc-ast.h)
- [source/slang/slang-doc-markdown-writer.cpp](source/slang/slang-doc-markdown-writer.cpp)
- [source/slang/slang-doc-markdown-writer.h](source/slang/slang-doc-markdown-writer.h)
- [source/slang/slang-ir-missing-return.cpp](source/slang/slang-ir-missing-return.cpp)
- [source/slang/slang-ir-missing-return.h](source/slang/slang-ir-missing-return.h)
- [source/slang/slang.natvis](source/slang/slang.natvis)
- [source/slang/slang_lldb.py](source/slang/slang_lldb.py)
- [tests/autodiff/primal-substitute-3.slang](tests/autodiff/primal-substitute-3.slang)
- [tests/diagnostics/missing-return-is-error-in-slang-202c.slang](tests/diagnostics/missing-return-is-error-in-slang-202c.slang)
- [tests/diagnostics/missing-return-target.slang](tests/diagnostics/missing-return-target.slang)
- [tests/hlsl/tbuffer.slang](tests/hlsl/tbuffer.slang)
- [tests/language-server/ordinary-comment-hover-info.slang.expected.txt](tests/language-server/ordinary-comment-hover-info.slang.expected.txt)
- [tests/language-server/robustness-1.slang.expected.txt](tests/language-server/robustness-1.slang.expected.txt)
- [tests/language-server/robustness-2.slang.expected.txt](tests/language-server/robustness-2.slang.expected.txt)
- [tests/language-server/robustness-3.slang.expected.txt](tests/language-server/robustness-3.slang.expected.txt)
- [tests/language-server/smoke.slang.expected.txt](tests/language-server/smoke.slang.expected.txt)
- [tests/render/hlsl-prelude-not-blanked-by-render-test.slang](tests/render/hlsl-prelude-not-blanked-by-render-test.slang)
- [tests/spirv/attributed-type-arithmetic.slang](tests/spirv/attributed-type-arithmetic.slang)
- [tests/spirv/sample-interpolation-capability.slang](tests/spirv/sample-interpolation-capability.slang)
- [typings/README.md](typings/README.md)
- [typings/lldb.pyi](typings/lldb.pyi)

</details>



This page covers Slang’s Markdown documentation writer, the documentation-site layout, the generated documentation-anchored test suite, and selected debugging and development aids. It focuses on how these pieces connect and where to look when maintaining them.

Sources: `source/slang/slang-doc-markdown-writer.cpp:16-108`, `docs/_layouts/user-guide.html:1-20`, `docs/generated/tests/_meta/regenerate.py:1-17`, `source/slang/slang.natvis:1-113`

---

## 1. Documentation Generation Architecture

The documentation writer turns AST declarations and documentation text into Markdown structures, including sorted declaration lists, anchors, and links. The generated Markdown is then consumed by the documentation site layout. Separately, the generated-tests tooling uses documentation and manifest metadata to track and lint test bundles; it does not generate tests itself. [source/slang/slang-doc-markdown-writer.cpp:16-76]() [source/slang/slang-doc-markdown-writer.cpp:110-181]() [docs/generated/tests/_meta/regenerate.py:1-17]()

**Diagram 1: From AST declarations to rendered reference documentation**

Sources: `source/slang/slang-doc-markdown-writer.cpp:16-108`, `source/slang/slang-doc-markdown-writer.cpp:110-181`, `docs/_layouts/user-guide.html:181-217`

```mermaid
flowchart TD
    A["ContainerDecl"] --> B["_getDeclsOfType"]
    B --> C["DocumentPage.entries"]
    C --> D["nameDict deduplication"]
    D --> E["Name sorting"]
    E --> F["DocMarkdownWriter._appendAsBullets"]
    F --> G["Markdown anchors and links"]
    G --> H["docs/_layouts/user-guide.html"]
    H --> I["main_content and anchor_headings"]
```

### Core Markdown Writer Implementation

`_getDeclsOfType` examines direct members of a `ContainerDecl`, includes declarations of the requested type when visible, and handles a `GenericDecl` whose inner declaration has the requested type. The page-level overload collects declarations from `DocumentPage.entries`, deduplicates by declaration name, then sorts by name. [source/slang/slang-doc-markdown-writer.cpp:27-76]()

`_appendAsBullets` formats `NameAndText` values as fourth-level headings. When a declaration is present, it emits an anchor using either the `typeparam-` or `decl-` prefix. It looks up links for names and parses nonempty description text as a `ParsedDescription` before writing it. The string-list overload emits bullet items and attempts link resolution for the whole name, then for its first token. [source/slang/slang-doc-markdown-writer.cpp:110-181]() [source/slang/slang-doc-markdown-writer.cpp:183-225]()

| Helper or entity | Role |
|---|---|
| `_getDeclsOfType` | Filters visible direct members, including generic wrappers, by declaration type. [source/slang/slang-doc-markdown-writer.cpp:27-51]() |
| `DocumentPage.entries` | Supplies the containers whose matching declarations are collected for a page. [source/slang/slang-doc-markdown-writer.cpp:53-61]() |
| `nameDict` | Deduplicates collected declarations by name before output. [source/slang/slang-doc-markdown-writer.cpp:62-73]() |
| `_appendAsBullets` | Writes anchors, Markdown links, and parsed declaration descriptions. [source/slang/slang-doc-markdown-writer.cpp:110-181]() |
| `getDocPath` | Combines `DocumentationConfig.rootDir` with the input path without its extension. [source/slang/slang-doc-markdown-writer.cpp:96-99]() |
| `getTocTreeEntry` | Produces a name-and-relative-path entry with the target extension removed. [source/slang/slang-doc-markdown-writer.cpp:101-108]() |

Sources: `source/slang/slang-doc-markdown-writer.cpp:27-108`, `source/slang/slang-doc-markdown-writer.cpp:110-225`

The source cluster also includes `slang-doc-extractor.cpp` and its header as documentation-extraction components. This page does not detail their internal data flow because the available excerpts do not show their implementation. [source/compiler-core/slang-doc-extractor.cpp]()

Sources: `source/compiler-core/slang-doc-extractor.cpp`

---

## 2. Documentation Layouts and Web Templates

The `user-guide` layout provides the page shell: asset and metadata setup, navigation, a TOC include, the main-content region, and a footer. The page content is passed through `anchor_headings.html` within `main_content`. [docs/_layouts/user-guide.html:1-19]() [docs/_layouts/user-guide.html:181-217]()

**Diagram 2: User-guide layout structure**

Sources: `docs/_layouts/user-guide.html:181-217`

```mermaid
flowchart TD
    A["user-guide.html body"] --> B["centeringDiv"]
    B --> C["navDiv"]
    C --> D["nav.html include"]
    C --> E["Edit page link"]
    B --> F["btnToggleTOC"]
    B --> G["tocColumn"]
    G --> H["toc.html include"]
    B --> I["rightColumn"]
    I --> J["main_content"]
    J --> K["anchor_headings.html"]
    I --> L["footer"]
```

The layout includes responsive CSS for the TOC and content columns, including breakpoints at 900px and 700px. At the narrower breakpoint, the TOC column becomes hidden and the TOC toggle button is displayed. [docs/_layouts/user-guide.html:143-176]()

Sources: `docs/_layouts/user-guide.html:143-176`

---

## 3. Generated Documentation-Anchored Tests

The `docs/generated/tests/_meta/regenerate.py` script tracks bundle freshness and performs structural linting. Its documented operations include listing bundles, comparing source-document and watched-path digests, showing manifest-resolved inputs, recording freshness, and checking bundle structure. The script explicitly does not invoke an agent: generation, review, and remediation happen out of band, and `mark-*` commands record results. [docs/generated/tests/_meta/regenerate.py:1-17]() [docs/generated/tests/_meta/regenerate.py:19-71]()

**Diagram 3: Bundle freshness and test execution**

Sources: `docs/generated/tests/_meta/regenerate.py:1-17`, `docs/generated/tests/_meta/regenerate.py:19-71`, `.github/workflows/nightly-slang-test.yml:110-146`

```mermaid
flowchart LR
    A["Documentation and manifest inputs"] --> B["regenerate.py list-stale and digest"]
    B --> C["Operator-driven bundle generation or review"]
    C --> D["regenerate.py mark-fresh"]
    E["Generated test bundles"] --> F["regenerate.py lint"]
    F --> G["nightly-slang-test.yml"]
    G --> H["slang-test -test-dir docs/generated/tests"]
```

The lint command checks bundle structure, including README front matter, `.slang` `//META` blocks, document references, README links and heading anchors, table structure, and size limits. The nightly workflow runs generated-tests lint and self-test, then runs the generated suite; it also invokes the generated-design lint. [docs/generated/tests/_meta/regenerate.py:38-44]() [.github/workflows/nightly-slang-test.yml:124-140]()

### Expected failures and coverage exclusions

The generated suite maintains its own expected-failure list. The file documents that it is separate from the default suite’s expected-failure lists. When `slang-test` is invoked with this list, matching failures are classified as expected failures and are excluded from the unexpected-failure exit code; tests listed but now passing are surfaced for removal from the list. [docs/generated/tests/_meta/expected-failures.txt:1-35]()

Coverage exclusions serve a different purpose: `agentic-coverage-excludes.txt` documents paths skipped during the coverage-instrumented agentic pass, where certain in-process crashes could terminate `slang-test` and prevent later tests from running. The file says these exclusions are not consulted by the nightly test workflow. [docs/generated/tests/_meta/agentic-coverage-excludes.txt:1-21]()

| File | Purpose |
|---|---|
| `docs/generated/tests/_meta/regenerate.py` | Bundle listing, freshness tracking, structural lint, and coverage-related reporting commands. [docs/generated/tests/_meta/regenerate.py:19-71]() |
| `docs/generated/tests/_meta/expected-failures.txt` | Documented known failures for the generated suite, with comments required to explain entries. [docs/generated/tests/_meta/expected-failures.txt:8-35]() |
| `docs/generated/tests/_meta/agentic-coverage-excludes.txt` | Coverage-pass path exclusions and guidance for diagnosing crashes and stale entries. [docs/generated/tests/_meta/agentic-coverage-excludes.txt:1-61]() |
| `.github/workflows/nightly-slang-test.yml` | Nightly setup, generated-bundle linting, and agentic test execution. [.github/workflows/nightly-slang-test.yml:110-146]() |

Sources: `docs/generated/tests/_meta/regenerate.py:1-71`, `docs/generated/tests/_meta/expected-failures.txt:1-35`, `docs/generated/tests/_meta/agentic-coverage-excludes.txt:1-61`, `.github/workflows/nightly-slang-test.yml:110-146`

---

## 4. Debugging Aids: MSVC Natvis Visualizers

`source/slang/slang.natvis` contains Visual Studio Natvis rules for inspecting Slang compiler data structures. The shown rules include relative-offset smart-pointer display for `BCPtr`, AST-node display and casts for `NodeBase`, operand display for `ValNodeOperand`, and declaration-reference expansion. [source/slang/slang.natvis:1-80]()

| Visualized type | Natvis display or expansion |
|---|---|
| `Slang::BCPtr<*>` | Presents a null state or dereferences a pointer computed relative to the `BCPtr` object. [source/slang/slang.natvis:3-10]() |
| `Slang::NodeBase` | Displays `astNodeType` and offers casts to declaration, expression, modifier, statement, value, and scope views. [source/slang/slang.natvis:11-21]() |
| `Slang::ValNodeOperand` | Displays a constant operand, a `Val`, or an AST node according to `kind`. [source/slang/slang.natvis:22-29]() |
| `Slang::DeclRef<*>` and `Slang::DeclRefBase` | Displays the referenced declaration and provides synthetic views for declaration, parent, lookup base, witness, and generic arguments. [source/slang/slang.natvis:30-80]() |
| `Slang::DeclRefType` | Displays and expands its underlying declaration reference. [source/slang/slang.natvis:81-91]() |
| `Slang::FuncDecl`, `Slang::Name`, and `Slang::NameLoc` | Provides concise displays for function declarations, names, and name-plus-location values. [source/slang/slang.natvis:92-100]() |
| `Slang::IRWitnessTableEntry` and `Slang::IRInst` | Exposes witness-table key/value entries and IR instruction fields such as opcode, UID, and type. [source/slang/slang.natvis:101-113]() |

**Diagram 4: Natvis mapping from compiler objects to debugger views**

Sources: `source/slang/slang.natvis:3-29`, `source/slang/slang.natvis:30-80`, `source/slang/slang.natvis:101-113`

```mermaid
flowchart TD
    A["source/slang/slang.natvis"] --> B["Slang::NodeBase"]
    B --> C["astNodeType"]
    C --> D["Decl Expr Modifier Stmt Val Scope"]
    A --> E["Slang::DeclRefBase"]
    E --> F["m_operands.m_buffer"]
    F --> G["[Decl]"]
    F --> H["[Parent]"]
    F --> I["[Base] and [Witness]"]
    F --> J["GenericAppDeclRef Arg[index]"]
    A --> K["Slang::IRInst"]
    K --> L["m_op and _debugUID"]
    K --> M["typeUse.usedValue"]
```

Sources: `source/slang/slang.natvis:3-29`, `source/slang/slang.natvis:30-80`, `source/slang/slang.natvis:101-113`

---

## 5. LLDB Formatters and Development Environment

The repository includes LLDB formatter-related files: `source/slang/slang_lldb.py`, `source/core/core_lldb.py`, and `typings/lldb.pyi`. Their implementation details are not included in the available excerpts, so this page identifies them as debugging-aid entry points without inferring formatter behavior. [source/slang/slang_lldb.py]() [source/core/core_lldb.py]() [typings/lldb.pyi]()

Sources: `source/slang/slang_lldb.py`, `source/core/core_lldb.py`, `typings/lldb.pyi`

The repository also includes `flake.nix` and `flake.lock` for a Nix development environment. The available excerpt does not include their contents, so no package, toolchain, or environment-variable specifics are asserted here. [flake.nix]() [flake.lock]()

Sources: `flake.nix`, `flake.lock`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/RegenerateDllExports.cmake](cmake/RegenerateDllExports.cmake)
- [docs/design/README.md](docs/design/README.md)
- [docs/design/autodiff.md](docs/design/autodiff.md)
- [docs/design/autodiff/basics.md](docs/design/autodiff/basics.md)
- [docs/design/autodiff/decorators.md](docs/design/autodiff/decorators.md)
- [docs/design/autodiff/ir-overview.md](docs/design/autodiff/ir-overview.md)
- [docs/design/autodiff/types.md](docs/design/autodiff/types.md)
- [docs/design/capabilities.md](docs/design/capabilities.md)
- [docs/design/casting.md](docs/design/casting.md)
- [docs/design/coding-conventions.md](docs/design/coding-conventions.md)
- [docs/design/decl-refs.md](docs/design/decl-refs.md)
- [docs/design/existential-types.md](docs/design/existential-types.md)
- [docs/design/experimental.md](docs/design/experimental.md)
- [docs/design/interfaces.md](docs/design/interfaces.md)
- [docs/design/ir.md](docs/design/ir.md)
- [docs/design/overview.md](docs/design/overview.md)
- [extras/macos-notarize.json](extras/macos-notarize.json)
- [extras/macos-sign.json](extras/macos-sign.json)
- [slang-tag-version.h.in](slang-tag-version.h.in)
- [source/slang/core.meta.slang](source/slang/core.meta.slang)
- [source/slang/glsl.meta.slang](source/slang/glsl.meta.slang)
- [source/slang/hlsl.meta.slang](source/slang/hlsl.meta.slang)
- [source/slang/slang-ast-base.h](source/slang/slang-ast-base.h)
- [source/slang/slang-ast-decl.h](source/slang/slang-ast-decl.h)
- [source/slang/slang-ast-dump.cpp](source/slang/slang-ast-dump.cpp)
- [source/slang/slang-ast-modifier.h](source/slang/slang-ast-modifier.h)
- [source/slang/slang-ast-support-types.h](source/slang/slang-ast-support-types.h)
- [source/slang/slang-capabilities.capdef](source/slang/slang-capabilities.capdef)
- [source/slang/slang-check-conformance.cpp](source/slang/slang-check-conformance.cpp)
- [source/slang/slang-check-constraint.cpp](source/slang/slang-check-constraint.cpp)
- [source/slang/slang-check-conversion.cpp](source/slang/slang-check-conversion.cpp)
- [source/slang/slang-check-decl.cpp](source/slang/slang-check-decl.cpp)
- [source/slang/slang-check-expr.cpp](source/slang/slang-check-expr.cpp)
- [source/slang/slang-check-impl.h](source/slang/slang-check-impl.h)
- [source/slang/slang-check-modifier.cpp](source/slang/slang-check-modifier.cpp)
- [source/slang/slang-check-overload.cpp](source/slang/slang-check-overload.cpp)
- [source/slang/slang-emit-c-like.cpp](source/slang/slang-emit-c-like.cpp)
- [source/slang/slang-emit-c-like.h](source/slang/slang-emit-c-like.h)
- [source/slang/slang-emit-glsl.cpp](source/slang/slang-emit-glsl.cpp)
- [source/slang/slang-emit-glsl.h](source/slang/slang-emit-glsl.h)
- [source/slang/slang-emit-hlsl.cpp](source/slang/slang-emit-hlsl.cpp)
- [source/slang/slang-emit-hlsl.h](source/slang/slang-emit-hlsl.h)
- [source/slang/slang-emit-spirv.cpp](source/slang/slang-emit-spirv.cpp)
- [source/slang/slang-emit.cpp](source/slang/slang-emit.cpp)
- [source/slang/slang-ir-glsl-legalize.cpp](source/slang/slang-ir-glsl-legalize.cpp)
- [source/slang/slang-ir-insts-stable-names.lua](source/slang/slang-ir-insts-stable-names.lua)
- [source/slang/slang-ir-insts.h](source/slang/slang-ir-insts.h)
- [source/slang/slang-ir-insts.lua](source/slang/slang-ir-insts.lua)
- [source/slang/slang-ir-lower-buffer-element-type.cpp](source/slang/slang-ir-lower-buffer-element-type.cpp)
- [source/slang/slang-ir-spirv-legalize.cpp](source/slang/slang-ir-spirv-legalize.cpp)
- [source/slang/slang-ir-util.cpp](source/slang/slang-ir-util.cpp)
- [source/slang/slang-ir-util.h](source/slang/slang-ir-util.h)
- [source/slang/slang-ir.cpp](source/slang/slang-ir.cpp)
- [source/slang/slang-ir.h](source/slang/slang-ir.h)
- [source/slang/slang-lookup.cpp](source/slang/slang-lookup.cpp)
- [source/slang/slang-lookup.h](source/slang/slang-lookup.h)
- [source/slang/slang-lower-to-ir.cpp](source/slang/slang-lower-to-ir.cpp)
- [source/slang/slang-parser.cpp](source/slang/slang-parser.cpp)
- [source/slang/slang-syntax.cpp](source/slang/slang-syntax.cpp)
- [source/slang/slang-syntax.h](source/slang/slang-syntax.h)

</details>



This page defines Slang compiler terminology and connects each term to the code entities that implement or represent it. Its scope is the compiler front end, semantic checking, IR, standard-library declarations, and code-generation concepts visible in the cited source excerpts. [source/slang/slang-parser.cpp:97-110](), [source/slang/slang-check-decl.cpp:7-14](), [source/slang/slang-lower-to-ir.cpp:54-82](), [source/slang/slang-emit.cpp:15-26]()

Sources: [source/slang/slang-parser.cpp:97-110](), [source/slang/slang-check-decl.cpp:7-14](), [source/slang/slang-lower-to-ir.cpp:54-82](), [source/slang/slang-emit.cpp:15-26]()

## 1. Core Compiler Concepts

### Abstract Syntax Tree (AST)

The **Abstract Syntax Tree (AST)** is the compiler’s structured representation of parsed source. The parser builds declarations and expressions in an `ASTBuilder` context, while maintaining scopes used for declaration insertion and name lookup. The `Parser` stores the `ASTBuilder`, `NamePool`, token reader, current module, and current and lookup scopes. [source/slang/slang-parser.cpp:114-143]()

The parser creates and pushes scopes as it enters containers. A pushed container scope becomes the container’s `ownedScope`; lookup scopes can also be pushed without replacing that owned scope. [source/slang/slang-parser.cpp:155-179]()

Sources: [source/slang/slang-parser.cpp:114-143](), [source/slang/slang-parser.cpp:155-179]()

### Semantic Analysis (Checking)

**Semantic analysis**, also called **checking**, validates declarations and expressions and resolves their meaning. Declaration checking coordinates the broader checking flow because declarations contain statements, types, and expressions. Expression checking is implemented separately; overload resolution and conversions are called out as separate areas of checking logic. [source/slang/slang-check-decl.cpp:7-14](), [source/slang/slang-check-expr.cpp:4-12]()

`DeclCheckState` records checking progress. For example, `moveTemp` creates a local temporary declaration and marks it `DefinitionChecked`. [source/slang/slang-check-expr.cpp:68-80]()

Sources: [source/slang/slang-check-decl.cpp:7-14](), [source/slang/slang-check-expr.cpp:4-12](), [source/slang/slang-check-expr.cpp:68-80]()

### Intermediate Representation (IR)

**Intermediate Representation (IR)** is the compiler’s lower-level representation used in optimization and code generation. The lowering implementation describes the IR as a simpler SSA representation produced from the AST. IR instructions track their operands and uses; `IRUse::init` links a use into the used instruction’s use list, and `IRUse::clear` removes it. [source/slang/slang-lower-to-ir.cpp:54-61](), [source/slang/slang-ir.cpp:137-218]()

`slang-ir-insts.h` extends the core IR definitions with concrete instructions and a builder abstraction. The file includes generated instruction definitions through `slang-ir-insts.h.fiddle`. [source/slang/slang-ir-insts.h:4-20]()

Sources: [source/slang/slang-lower-to-ir.cpp:54-61](), [source/slang/slang-ir.cpp:137-218](), [source/slang/slang-ir-insts.h:4-20]()

### Lowering

**Lowering** translates the checked AST into IR. The lowering code emits instructions into an `IRGenContext`, which tracks the current insertion point, such as the basic block receiving emitted instructions. Lowering a statement may emit instructions or change that insertion point to reflect control flow. [source/slang/slang-lower-to-ir.cpp:54-61]()

An expression does not always correspond to one IR value. `LoweredValInfo` represents simple IR values, pointer-backed l-values, bound members and storage, swizzled l-values, and other AST-level or aggregate cases. This lets lowering preserve source-language concepts that do not map directly to one IR pointer or value. [source/slang/slang-lower-to-ir.cpp:63-82](), [source/slang/slang-lower-to-ir.cpp:116-158]()

Sources: [source/slang/slang-lower-to-ir.cpp:54-82](), [source/slang/slang-lower-to-ir.cpp:116-158]()

### L-Value and R-Value

An **l-value** denotes a location that can be read or written; an **r-value** is the value obtained from an expression. Slang supports l-values that cannot be represented as a single pointer, such as a vector swizzle, and l-values passed to `out` or `in out` parameters. `LoweredValInfo` carries this distinction into lowering; its `Ptr` flavor represents an l-value as an IR pointer, while other flavors represent more complex l-values. [source/slang/slang-lower-to-ir.cpp:71-82](), [source/slang/slang-lower-to-ir.cpp:124-158]()

Sources: [source/slang/slang-lower-to-ir.cpp:71-82](), [source/slang/slang-lower-to-ir.cpp:124-158]()

## 2. System Architecture Mapping

The diagrams below associate familiar compiler concepts with names that can be searched in the source tree. The parser’s `Parser` and `TokenReader`, semantic-checking code, and lowering’s `IRGenContext` and `LoweredValInfo` provide the code-side anchors shown here. [source/slang/slang-parser.cpp:114-143](), [source/slang/slang-check-decl.cpp:7-14](), [source/slang/slang-lower-to-ir.cpp:54-82]()

### Data Flow: Source to IR

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Source["Source text"]
        Tokens["Tokens"]
        Tree["Parsed syntax tree"]
        Checked["Semantically checked program"]
        IR["Lowered SSA IR"]
    end

    subgraph "Code Entity Space"
        TokenReader["TokenReader"]
        Parser["Parser"]
        ASTBuilder["ASTBuilder"]
        DeclChecking["slang-check-decl.cpp"]
        ExprChecking["slang-check-expr.cpp"]
        IRGenContext["IRGenContext"]
        LoweredValInfo["LoweredValInfo"]
    end

    Source --> TokenReader
    TokenReader --> Parser
    Parser --> ASTBuilder
    ASTBuilder --> Tree
    Tree --> DeclChecking
    Tree --> ExprChecking
    DeclChecking --> Checked
    ExprChecking --> Checked
    Checked --> IRGenContext
    IRGenContext --> LoweredValInfo
    LoweredValInfo --> IR
```

Sources: [source/slang/slang-parser.cpp:114-143](), [source/slang/slang-check-decl.cpp:7-14](), [source/slang/slang-check-expr.cpp:4-12](), [source/slang/slang-lower-to-ir.cpp:54-82](), [source/slang/slang-lower-to-ir.cpp:116-158]()

### IR to Target Output

The emission entry point includes multiple target emitter implementations and IR transformation headers. For SPIR-V, `slang-emit-spirv.cpp` translates a Slang IR module into a SPIR-V module, using an intermediate instruction structure to manage ordering constraints. For C-like targets, `CLikeSourceEmitter` selects source-language behavior based on the code-generation target. [source/slang/slang-emit.cpp:15-26](), [source/slang/slang-emit-spirv.cpp:25-38](), [source/slang/slang-emit-spirv.cpp:115-118](), [source/slang/slang-emit-c-like.cpp:47-117]()

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        SlangIR["Slang IR module"]
        Target["Requested output target"]
        Output["Target code or module"]
    end

    subgraph "Code Entity Space"
        EmitEntry["slang-emit.cpp"]
        SpirvEmitter["slang-emit-spirv.cpp"]
        SpvInst["SpvInst"]
        Sections["SpvLogicalSectionID"]
        CLikeEmitter["CLikeSourceEmitter"]
        TargetFormat["getTargetFormat"]
    end

    SlangIR --> EmitEntry
    Target --> TargetFormat
    TargetFormat --> CLikeEmitter
    EmitEntry --> SpirvEmitter
    SpirvEmitter --> Sections
    SpirvEmitter --> SpvInst
    SpvInst --> Output
    CLikeEmitter --> Output
```

Sources: [source/slang/slang-emit.cpp:15-26](), [source/slang/slang-emit-spirv.cpp:25-38](), [source/slang/slang-emit-spirv.cpp:76-94](), [source/slang/slang-emit-spirv.cpp:115-162](), [source/slang/slang-emit-c-like.cpp:47-117]()

## 3. Specialized Terminology

| Term | Definition | Code pointer |
|---|---|---|
| **Capability set** | A collection of capabilities used to describe target or feature support. `IRCapabilitySet` exposes it through `getCaps()`. | [source/slang/slang-ir-insts.h:27-32]() |
| **Decoration** | IR metadata represented by an `IRDecoration` instruction. Specific subclasses carry information such as a source declaration, target-specific definition, intrinsic operation, or name hint. | [source/slang/slang-ir-insts.h:34-50](), [source/slang/slang-ir-insts.h:75-143](), [source/slang/slang-ir-insts.h:212-222]() |
| **Diagnostic sink** | The destination used to report diagnostics. IR diagnostic helpers use a `DiagnosticSink` to report call-site information. | [source/slang/slang-ir.cpp:57-80]() |
| **Existential** | A value whose interface type hides a concrete type and its conformance witness. Opening an existential exposes a value of the hidden concrete type while retaining knowledge of its interface conformance. | [source/slang/slang-check-expr.cpp:161-179]() |
| **FIDDLE** | The marker used in the IR instruction header to connect declarations with generated instruction definitions. | [source/slang/slang-ir-insts.h:17-20]() |
| **Magic type** | A standard-library type marked with `__magic_type` so the compiler recognizes it as a special type. For example, `IBufferDataLayout` is marked as a builtin magic type. | [source/slang/hlsl.meta.slang:18-32]() |
| **Module** | A unit represented by a `ModuleDecl` in parser state; the parser tracks the current module while parsing. | [source/slang/slang-parser.cpp:132-143](), [source/slang/slang-parser.cpp:199-201]() |
| **Name hint** | An IR decoration that supplies a desired name for symbol naming or debug information. | [source/slang/slang-ir-insts.h:212-222]() |
| **Target-specific decoration** | IR metadata that carries target capabilities and can optionally carry a type predicate and scrutinee. | [source/slang/slang-ir-insts.h:75-103]() |
| **Witness** | Evidence that a concrete type conforms to an interface. Existential opening treats a value as a concrete type, a witness of conformance, and the concrete value. | [source/slang/slang-check-expr.cpp:165-179]() |

Sources: [source/slang/slang-ir-insts.h:27-50](), [source/slang/slang-ir-insts.h:75-143](), [source/slang/slang-ir-insts.h:212-222](), [source/slang/slang-ir.cpp:57-80](), [source/slang/slang-check-expr.cpp:161-179](), [source/slang/slang-ir-insts.h:17-20](), [source/slang/hlsl.meta.slang:18-32](), [source/slang/slang-parser.cpp:132-143]()

## 4. Backend & Target Concepts

### SPIR-V Logical Sections

Although a SPIR-V module is encoded as a linear stream of words, the specification imposes ordering constraints on instructions. `SpvLogicalSectionID` groups instructions into logical sections such as `Capabilities`, `EntryPoints`, `Annotations`, `ConstantsAndTypes`, and `FunctionDefinitions`. [source/slang/slang-emit-spirv.cpp:46-74](), [source/slang/slang-emit-spirv.cpp:76-94]()

`SpvInstParent` represents a parent that holds child instructions and can append them or recursively flatten them into SPIR-V words. `SpvInst` is the mutable representation of an instruction and can itself act as a parent. This structure supports emission where instruction ordering and function or block containment matter. [source/slang/slang-emit-spirv.cpp:99-118](), [source/slang/slang-emit-spirv.cpp:125-162]()

Sources: [source/slang/slang-emit-spirv.cpp:46-94](), [source/slang/slang-emit-spirv.cpp:99-118](), [source/slang/slang-emit-spirv.cpp:125-162]()

### Type Layout

A **data layout** identifies how buffer data is laid out for a target or use. In `hlsl.meta.slang`, `IBufferDataLayout` is the interface for buffer layouts. Its implementations include `DefaultDataLayout`, `DefaultPushConstantDataLayout`, `Std140DataLayout`, `Std430DataLayout`, `ScalarDataLayout`, and `CDataLayout`. [source/slang/hlsl.meta.slang:18-71]()

`Std140DataLayout` and `Std430DataLayout` carry target requirements in the standard-library declarations. `AppendStructuredBuffer` takes a layout type parameter `L`, defaulting to `DefaultDataLayout`; its documentation describes that parameter as relevant to SPIR-V generation and ignored on other targets. [source/slang/hlsl.meta.slang:40-61](), [source/slang/hlsl.meta.slang:102-125]()

Sources: [source/slang/hlsl.meta.slang:18-71](), [source/slang/hlsl.meta.slang:102-125]()

### Target Code Generation

`slang-emit.cpp` includes emitter implementations for multiple output formats, including HLSL, GLSL, C++, CUDA, Metal, WGSL, LLVM, and the VM. The C-like emitter maps a `CodeGenTarget` to a `SourceLanguage`; for example, `CPPSource` maps to `CPP`, `CUDASource` to `CUDA`, and `WGSL` to `WGSL`. [source/slang/slang-emit.cpp:15-26](), [source/slang/slang-emit-c-like.cpp:47-102]()

```mermaid
flowchart LR
    subgraph "Code Generation Entities"
        Emit["slang-emit.cpp"]
        CLike["CLikeSourceEmitter"]
        TargetMap["getSourceLanguage"]
        Spirv["slang-emit-spirv.cpp"]
        SpirvStructure["SpvInstParent"]
        HlslInclude["slang-emit-hlsl.cpp"]
        CppInclude["slang-emit-cpp.cpp"]
        CudaInclude["slang-emit-cuda.cpp"]
    end

    IR["IR module"] --> Emit
    Emit --> Spirv
    Emit --> CLike
    CLike --> TargetMap
    CLike --> HlslInclude
    CLike --> CppInclude
    CLike --> CudaInclude
    Spirv --> SpirvStructure
```

Sources: [source/slang/slang-emit.cpp:15-26](), [source/slang/slang-emit-c-like.cpp:47-117](), [source/slang/slang-emit-spirv.cpp:125-162]()

## 5. Meta-Programming & Built-ins

### Standard Library (Core/HLSL Meta)

Slang’s `.meta.slang` files declare language-level types, interfaces, modifiers, and target-aware built-ins. `core.meta.slang` defines aliases such as `float32_t`, `int32_t`, and `uint32_t`, and declares language syntax for modifiers including `constexpr`, `pervertex`, `unorm`, and `snorm`. [source/slang/core.meta.slang:1-28](), [source/slang/core.meta.slang:34-78]()

The HLSL compatibility library declares `IBufferDataLayout` and concrete buffer-layout types, along with resource types such as `AppendStructuredBuffer`. Attributes including `__magic_type`, `__intrinsic_type`, and `__intrinsic_op` connect declarations to compiler-recognized types or operations. [source/slang/hlsl.meta.slang:18-71](), [source/slang/hlsl.meta.slang:121-130]()

Sources: [source/slang/core.meta.slang:1-28](), [source/slang/core.meta.slang:34-78](), [source/slang/hlsl.meta.slang:18-71](), [source/slang/hlsl.meta.slang:121-130]()

### Capability System

A **capability** describes support for a feature or target condition. `IRCapabilitySet` stores the IR-level capability set, and `IRTargetSpecificDecoration` associates target capabilities with a definition; it can also include a type predicate and type scrutinee. [source/slang/slang-ir-insts.h:27-32](), [source/slang/slang-ir-insts.h:75-103]()

The semantic-checking utilities provide `diagnoseCapabilityErrors`, which suppresses capability diagnostics when the `IgnoreCapabilities` compiler option is set. [source/slang/slang-check-impl.h:17-39]()

Sources: [source/slang/slang-ir-insts.h:27-32](), [source/slang/slang-ir-insts.h:75-103](), [source/slang/slang-check-impl.h:17-39]()
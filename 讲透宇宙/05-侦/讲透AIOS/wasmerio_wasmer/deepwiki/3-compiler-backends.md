<!-- source: DeepWiki mcp.deepwiki.com · repo wasmerio/wasmer · page 3 Compiler Backends · fetched 2026-11-16 -->

# Compiler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [lib/api/Cargo.toml](lib/api/Cargo.toml)
- [lib/cache/Cargo.toml](lib/cache/Cargo.toml)
- [lib/compiler-cranelift/Cargo.toml](lib/compiler-cranelift/Cargo.toml)
- [lib/compiler-llvm/Cargo.toml](lib/compiler-llvm/Cargo.toml)
- [lib/compiler-singlepass/Cargo.toml](lib/compiler-singlepass/Cargo.toml)
- [lib/compiler/Cargo.toml](lib/compiler/Cargo.toml)
- [lib/types/Cargo.toml](lib/types/Cargo.toml)
- [lib/vm/Cargo.toml](lib/vm/Cargo.toml)

</details>



This page provides an overview of Wasmer's pluggable compiler architecture and the different compilation strategies available. It covers the abstraction layer that enables multiple compiler backends, the distinction between JIT compilation and interpretation, and how WebAssembly modules are translated into executable code.

For detailed information about specific compiler implementations, see [Cranelift Compiler](#3.1), [LLVM Compiler](#3.2), and [Singlepass Compiler](#3.3). For information about the engine that orchestrates compilation, see [Engine and Artifact System](#2.1).

## Architecture Overview

Wasmer's compiler system is built around a pluggable architecture that allows different compilation strategies to be used interchangeably. The core abstraction is defined in the `wasmer-compiler` crate, which provides traits and types that all compiler backends must implement.

```mermaid
graph TB
    subgraph "User API"
        Engine["Engine"]
        CompilerConfig["CompilerConfig"]
    end
    
    subgraph "Compiler Abstraction Layer"
        Compiler["Compiler trait<br/>(wasmer-compiler)"]
        CompilerType["CompilerType enum"]
        Artifact["Artifact"]
        ModuleEnvironment["ModuleEnvironment"]
    end
    
    subgraph "JIT Compiler Backends"
        Cranelift["Cranelift<br/>wasmer-compiler-cranelift"]
        LLVM["LLVM<br/>wasmer-compiler-llvm"]
        Singlepass["Singlepass<br/>wasmer-compiler-singlepass"]
    end
    
    subgraph "Interpreter Backends"
        WAMR["WAMR"]
        Wasmi["wasmi"]
        V8["V8"]
    end
    
    Engine --> Compiler
    CompilerConfig --> Compiler
    
    Compiler --> Cranelift
    Compiler --> LLVM
    Compiler --> Singlepass
    
    Engine --> WAMR
    Engine --> Wasmi
    Engine --> V8
    
    Compiler --> ModuleEnvironment
    ModuleEnvironment --> Artifact
    
    Cranelift --> Artifact
    LLVM --> Artifact
    Singlepass --> Artifact
```

**Sources:** [lib/compiler/Cargo.toml:1-90](), [lib/api/Cargo.toml:1-226](), [lib/compiler-cranelift/Cargo.toml:1-65](), [lib/compiler-llvm/Cargo.toml:1-53](), [lib/compiler-singlepass/Cargo.toml:1-52]()

## Compilation Strategies

Wasmer supports two primary compilation strategies: **Just-In-Time (JIT) compilation** and **interpretation**.

| Strategy | Backends | Compilation Speed | Execution Speed | Use Case |
|----------|----------|-------------------|-----------------|----------|
| **JIT Compilation** | Cranelift, LLVM, Singlepass | Varies by backend | Native performance | Production workloads requiring optimal performance |
| **Interpretation** | WAMR, wasmi, V8 | Instant (no compilation) | Slower than JIT | Testing, debugging, constrained environments |

### JIT Compilers

JIT compilers translate WebAssembly bytecode to native machine code at runtime before execution:

- **Cranelift**: Default JIT compiler, balances compilation speed and runtime performance. Supports x86_64, ARM64, and RISC-V. Enabled with the `cranelift` feature.
- **LLVM**: Optimizing JIT compiler leveraging LLVM infrastructure. Provides best runtime performance at the cost of slower compilation. Supports all LLVM targets. Enabled with the `llvm` feature.
- **Singlepass**: Fast single-pass compiler optimized for compilation speed. Suitable for scenarios where startup time is critical. Supports x86_64 and ARM64. Enabled with the `singlepass` feature.

### Interpreters

Interpreters execute WebAssembly bytecode directly without compilation:

- **WAMR** (WebAssembly Micro Runtime): Lightweight interpreter optimized for embedded systems.
- **wasmi**: Pure Rust WebAssembly interpreter, useful for deterministic execution.
- **V8**: Google's JavaScript and WebAssembly engine, used primarily for browser compatibility.

**Sources:** [lib/api/Cargo.toml:140-164](), [CHANGELOG.md:90-106]()

## The Compiler Trait

The `Compiler` trait in `wasmer-compiler` defines the interface that all compiler backends must implement. This abstraction allows the `Engine` to work with any compiler implementation.

```mermaid
graph LR
    subgraph "Core Compiler Trait"
        Compiler["Compiler trait"]
        CompileModuleInfo["compile_module_info()"]
        GetTunables["get_tunables()"]
        GetMiddlewares["get_middlewares()"]
    end
    
    subgraph "Compilation Process"
        WasmBytes["WebAssembly bytes"]
        ModuleInfo["ModuleInfo"]
        CompileOutput["Compilation output"]
        Artifact["Artifact"]
    end
    
    subgraph "Configuration"
        CompilerConfig["CompilerConfig"]
        Target["Target"]
        Features["Features"]
    end
    
    Compiler --> CompileModuleInfo
    Compiler --> GetTunables
    Compiler --> GetMiddlewares
    
    WasmBytes --> ModuleInfo
    ModuleInfo --> CompileModuleInfo
    CompileModuleInfo --> CompileOutput
    CompileOutput --> Artifact
    
    CompilerConfig --> Compiler
    Target --> Compiler
    Features --> Compiler
```

Key traits and types:

- **`Compiler`**: Main trait defining the compilation interface
- **`CompilerConfig`**: Configuration for compiler-specific options
- **`ModuleEnvironment`**: Translation environment that parses WebAssembly and builds the intermediate representation
- **`FunctionBodyData`**: Intermediate representation of a function body
- **`Compilation`**: Result of compiling all functions in a module

**Sources:** [lib/compiler/Cargo.toml:15-46]()

## Available Backends and Feature Flags

Compiler backends are enabled through Cargo features in the `wasmer` crate. The following table summarizes the available backends:

| Backend | Feature Flag | Crate | Default | Description |
|---------|--------------|-------|---------|-------------|
| Cranelift | `cranelift` | `wasmer-compiler-cranelift` | Yes (in `sys-default`) | Default JIT compiler with good performance/speed balance |
| LLVM | `llvm` | `wasmer-compiler-llvm` | No | Optimizing JIT compiler with best runtime performance |
| Singlepass | `singlepass` | `wasmer-compiler-singlepass` | No | Fast single-pass compiler for quick startup |
| WAMR | `wamr` | C API integration | No | Lightweight interpreter for embedded systems |
| wasmi | `wasmi` | `wasmi_c_api_impl` | No | Pure Rust interpreter |
| V8 | `v8` | C API integration | No | Google's WebAssembly engine |

The `compiler` feature flag enables compiler infrastructure (`wasmer-compiler` with `translator` and `compiler` features). Individual compiler backends require both the `compiler` feature and their specific feature flag.

```rust
// Example feature configuration in lib/api/Cargo.toml
// [features]
// compiler = ["sys", "dep:wasmer-compiler", "wasmer-compiler/translator", "wasmer-compiler/compiler"]
// singlepass = ["compiler", "wasmer-compiler-singlepass"]
// cranelift = ["compiler", "wasmer-compiler-cranelift"]
// llvm = ["compiler", "wasmer-compiler-llvm"]
```

**Sources:** [lib/api/Cargo.toml:121-177]()

## Backend Selection

The `Engine` selects a compiler backend through the `EngineBuilder` API or through default feature configuration. The selection process follows this hierarchy:

```mermaid
graph TD
    Start["Engine::new() or EngineBuilder"]
    
    CheckExplicit{"Explicit compiler<br/>configured?"}
    UseExplicit["Use configured<br/>compiler"]
    
    CheckDefault{"Default feature<br/>enabled?"}
    UseCranelift["Use Cranelift<br/>(sys-default)"]
    UseWAMR["Use WAMR<br/>(wamr-default)"]
    UseWasmi["Use wasmi<br/>(wasmi-default)"]
    UseV8["Use V8<br/>(v8-default)"]
    
    NoCompiler["Error: No compiler<br/>available"]
    
    Start --> CheckExplicit
    CheckExplicit -->|Yes| UseExplicit
    CheckExplicit -->|No| CheckDefault
    
    CheckDefault -->|cranelift| UseCranelift
    CheckDefault -->|wamr| UseWAMR
    CheckDefault -->|wasmi| UseWasmi
    CheckDefault -->|v8| UseV8
    CheckDefault -->|None| NoCompiler
```

The `CompilerType` enum identifies which compiler is being used:

```rust
// CompilerType values (conceptual)
// - CompilerType::Cranelift
// - CompilerType::LLVM
// - CompilerType::Singlepass
```

**Sources:** [lib/api/Cargo.toml:122-177]()

## Compilation Pipeline

The compilation pipeline transforms WebAssembly bytecode into executable native code through several stages:

```mermaid
graph TB
    subgraph "Input"
        WasmBytes["WebAssembly bytes"]
    end
    
    subgraph "Parsing & Validation"
        Wasmparser["wasmparser<br/>validation"]
        ModuleInfo["ModuleInfo<br/>metadata extraction"]
    end
    
    subgraph "Translation"
        ModuleEnv["ModuleEnvironment<br/>translation environment"]
        FuncTranslator["Function translator<br/>IR generation"]
        FunctionBodyData["FunctionBodyData<br/>intermediate representation"]
    end
    
    subgraph "Backend Compilation"
        BackendCompiler["Backend-specific<br/>code generator"]
        MachineCode["Native machine code"]
        Relocations["Relocations"]
        UnwindInfo["Unwind information"]
    end
    
    subgraph "Artifact Assembly"
        CompilationArtifact["CompilationArtifact"]
        SerializableModule["SerializableModule"]
        Artifact["Artifact"]
    end
    
    WasmBytes --> Wasmparser
    Wasmparser --> ModuleInfo
    ModuleInfo --> ModuleEnv
    
    ModuleEnv --> FuncTranslator
    FuncTranslator --> FunctionBodyData
    
    FunctionBodyData --> BackendCompiler
    BackendCompiler --> MachineCode
    BackendCompiler --> Relocations
    BackendCompiler --> UnwindInfo
    
    MachineCode --> CompilationArtifact
    Relocations --> CompilationArtifact
    UnwindInfo --> CompilationArtifact
    ModuleInfo --> CompilationArtifact
    
    CompilationArtifact --> SerializableModule
    SerializableModule --> Artifact
```

### Pipeline Stages

1. **Parsing & Validation**: The `wasmparser` crate validates the WebAssembly bytecode and extracts module metadata into a `ModuleInfo` structure.

2. **Translation**: The `ModuleEnvironment` translates WebAssembly operators into an intermediate representation (IR). This IR is backend-agnostic and stored in `FunctionBodyData`.

3. **Backend Compilation**: Each backend's code generator transforms the IR into native machine code. This stage produces:
   - Native code bytes
   - Relocation information for linking
   - Unwind information for exception handling
   - Custom sections (debug info, name section, etc.)

4. **Artifact Assembly**: The compiled output is packaged into an `Artifact` that can be serialized, deserialized, and instantiated.

**Sources:** [lib/compiler/Cargo.toml:17-18](), [CHANGELOG.md:189-201]()

## Artifacts and Serialization

Compiled WebAssembly modules are represented as `Artifact` objects that encapsulate all information needed for execution. Artifacts support multiple serialization formats:

| Artifact Type | Feature Flag | Description |
|---------------|--------------|-------------|
| Wasmer Artifact | `wasmer-artifact-create`, `wasmer-artifact-load` | Portable binary format for pre-compiled modules |
| Static Artifact | `static-artifact-create`, `static-artifact-load` | Object files (`.o`) and native executables |
| Headless Mode | `headless` | Pre-compiled artifacts without embedded compiler |

```mermaid
graph LR
    subgraph "Artifact Creation"
        Compiler["Compiler"]
        Artifact["Artifact"]
        Serialize["Serialization"]
    end
    
    subgraph "Serialization Formats"
        WasmerFormat["Wasmer binary format<br/>.wasmu"]
        ObjectFile["Object file<br/>.o"]
        Executable["Native executable"]
    end
    
    subgraph "Artifact Loading"
        Deserialize["Deserialization"]
        Engine2["Engine (headless)"]
        Instance["Module instantiation"]
    end
    
    Compiler --> Artifact
    Artifact --> Serialize
    
    Serialize --> WasmerFormat
    Serialize --> ObjectFile
    Serialize --> Executable
    
    WasmerFormat --> Deserialize
    ObjectFile --> Deserialize
    
    Deserialize --> Engine2
    Engine2 --> Instance
```

The serialization format includes:

- Compiled machine code for all functions
- Module metadata (imports, exports, tables, memories)
- Relocation information
- Trap and unwind metadata
- Custom sections (debug info, names)
- Compiler and target information

**Sources:** [lib/api/Cargo.toml:189-193](), [lib/compiler/Cargo.toml:70-74]()

## Compiler-Specific Features

Each compiler backend provides unique capabilities and optimizations:

### Architecture Support

| Backend | x86_64 | ARM64 | RISC-V 64 | RISC-V 32 | LoongArch |
|---------|--------|-------|-----------|-----------|-----------|
| Cranelift | ✓ | ✓ | ✓ | - | - |
| LLVM | ✓ | ✓ | ✓ | ✓ | ✓ |
| Singlepass | ✓ | ✓ | ✓ | - | - |

### Compiler Capabilities

| Feature | Cranelift | LLVM | Singlepass |
|---------|-----------|------|------------|
| Multi-value returns | ✓ | ✓ | ✓ |
| SIMD (128-bit) | ✓ | ✓ | ✓ |
| Relaxed SIMD | ✓ | ✓ | Limited |
| Exception Handling | ✓ | ✓ | Limited |
| Tail calls | ✓ | ✓ | Limited |
| Reference types | ✓ | ✓ | ✓ |
| Bulk memory ops | ✓ | ✓ | ✓ |
| Threads | ✓ | ✓ | ✓ |
| Parallel compilation | ✓ | ✓ | Limited |
| Debug symbols | ✓ | ✓ | ✓ |

**Sources:** [lib/compiler-cranelift/Cargo.toml:26-30](), [lib/compiler-llvm/Cargo.toml:33-39](), [lib/compiler-singlepass/Cargo.toml:1-52](), [CHANGELOG.md:98-106]()

## Parallel Compilation

Modern compiler backends support parallel compilation of WebAssembly functions to improve compilation throughput on multi-core systems:

```mermaid
graph TB
    subgraph "Compilation Orchestration"
        Engine["Engine"]
        CompilerConfig["CompilerConfig<br/>--compiler-threads N"]
    end
    
    subgraph "Function Distribution"
        FunctionQueue["Function queue<br/>FunctionBodyData[]"]
        Rayon["Rayon thread pool"]
    end
    
    subgraph "Parallel Compilation"
        Thread1["Thread 1<br/>Compile fn_0"]
        Thread2["Thread 2<br/>Compile fn_1"]
        Thread3["Thread 3<br/>Compile fn_2"]
        ThreadN["Thread N<br/>Compile fn_N"]
    end
    
    subgraph "Result Collection"
        CompiledFunctions["Compiled functions"]
        Artifact["Final Artifact"]
    end
    
    Engine --> CompilerConfig
    CompilerConfig --> FunctionQueue
    FunctionQueue --> Rayon
    
    Rayon --> Thread1
    Rayon --> Thread2
    Rayon --> Thread3
    Rayon --> ThreadN
    
    Thread1 --> CompiledFunctions
    Thread2 --> CompiledFunctions
    Thread3 --> CompiledFunctions
    ThreadN --> CompiledFunctions
    
    CompiledFunctions --> Artifact
```

All JIT compilers support the `--compiler-threads` option (or equivalent API configuration) to control the degree of parallelism. The default behavior uses all available CPU cores.

**Sources:** [CHANGELOG.md:153](), [CHANGELOG.md:196](), [lib/compiler/Cargo.toml:52](), [lib/compiler-cranelift/Cargo.toml:36](), [lib/compiler-llvm/Cargo.toml:29]()

## Debugging Support

Compiler backends provide debugging capabilities through the `--compiler-debug-dir` option, which outputs compilation artifacts for inspection:

| Backend | Debug Output |
|---------|--------------|
| Cranelift | Cranelift IR (`.clif` files) |
| LLVM | LLVM IR (`.ll` files), Assembly (`.s` files) |
| Singlepass | Assembly (`.s` files) |

The debug output includes:
- Function-level intermediate representations
- Generated machine code disassembly
- Metadata about optimizations applied
- Relocation and symbol information

Module hashes are included in the debug directory path to avoid collisions when debugging multiple modules.

**Sources:** [CHANGELOG.md:97](), [CHANGELOG.md:172](), [CHANGELOG.md:262]()

## Compiler Configuration

Each compiler backend exposes configuration options through the `CompilerConfig` trait:

```mermaid
graph TB
    subgraph "Base Configuration"
        CompilerConfig["CompilerConfig trait"]
        Enable["enable(feature)"]
        Canonicalize["canonicalize_nans()"]
        MiddlewareChain["push_middleware()"]
    end
    
    subgraph "Backend-Specific Config"
        CraneliftConfig["Cranelift::new()<br/>num_threads"]
        LLVMConfig["LLVM::new()<br/>opt_level, target"]
        SinglepassConfig["Singlepass::new()<br/>sse, avx"]
    end
    
    subgraph "Compilation Options"
        OptLevel["Optimization level"]
        TargetCPU["Target CPU"]
        TargetFeatures["Target features"]
        Middlewares["Compiler middlewares"]
    end
    
    CompilerConfig --> CraneliftConfig
    CompilerConfig --> LLVMConfig
    CompilerConfig --> SinglepassConfig
    
    CraneliftConfig --> OptLevel
    CraneliftConfig --> Middlewares
    
    LLVMConfig --> OptLevel
    LLVMConfig --> TargetCPU
    LLVMConfig --> TargetFeatures
    
    SinglepassConfig --> TargetFeatures
```

Common configuration options:
- **Optimization level**: Control code generation optimization (O0, O1, O2, O3)
- **Target features**: Enable/disable CPU features (SIMD, atomic operations)
- **NaN canonicalization**: Control floating-point NaN behavior
- **Stack probes**: Enable/disable stack overflow protection
- **Compiler middlewares**: Insert custom compilation passes

**Sources:** [lib/compiler/Cargo.toml:1-90](), [CHANGELOG.md:578-582]()

---


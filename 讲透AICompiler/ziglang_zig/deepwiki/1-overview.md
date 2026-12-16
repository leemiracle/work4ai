<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.zig](build.zig)
- [cmake/Findclang.cmake](cmake/Findclang.cmake)
- [cmake/Findlld.cmake](cmake/Findlld.cmake)
- [cmake/Findllvm.cmake](cmake/Findllvm.cmake)
- [lib/std/zig/Ast.zig](lib/std/zig/Ast.zig)
- [lib/std/zig/AstGen.zig](lib/std/zig/AstGen.zig)
- [lib/std/zig/AstRlAnnotate.zig](lib/std/zig/AstRlAnnotate.zig)
- [lib/std/zig/BuiltinFn.zig](lib/std/zig/BuiltinFn.zig)
- [lib/std/zig/Parse.zig](lib/std/zig/Parse.zig)
- [lib/std/zig/Zir.zig](lib/std/zig/Zir.zig)
- [lib/std/zig/parser_test.zig](lib/std/zig/parser_test.zig)
- [lib/std/zig/tokenizer.zig](lib/std/zig/tokenizer.zig)
- [src/Air.zig](src/Air.zig)
- [src/Compilation.zig](src/Compilation.zig)
- [src/InternPool.zig](src/InternPool.zig)
- [src/Sema.zig](src/Sema.zig)
- [src/Type.zig](src/Type.zig)
- [src/Value.zig](src/Value.zig)
- [src/Zcu.zig](src/Zcu.zig)
- [src/Zcu/PerThread.zig](src/Zcu/PerThread.zig)
- [src/codegen.zig](src/codegen.zig)
- [src/codegen/c.zig](src/codegen/c.zig)
- [src/codegen/c/Type.zig](src/codegen/c/Type.zig)
- [src/codegen/llvm.zig](src/codegen/llvm.zig)
- [src/link.zig](src/link.zig)
- [src/link/Coff.zig](src/link/Coff.zig)
- [src/link/Dwarf.zig](src/link/Dwarf.zig)
- [src/link/Elf.zig](src/link/Elf.zig)
- [src/link/Elf/Archive.zig](src/link/Elf/Archive.zig)
- [src/link/Elf/Atom.zig](src/link/Elf/Atom.zig)
- [src/link/Elf/LinkerDefined.zig](src/link/Elf/LinkerDefined.zig)
- [src/link/Elf/Object.zig](src/link/Elf/Object.zig)
- [src/link/Elf/SharedObject.zig](src/link/Elf/SharedObject.zig)
- [src/link/Elf/Symbol.zig](src/link/Elf/Symbol.zig)
- [src/link/Elf/ZigObject.zig](src/link/Elf/ZigObject.zig)
- [src/link/Elf/eh_frame.zig](src/link/Elf/eh_frame.zig)
- [src/link/Elf/file.zig](src/link/Elf/file.zig)
- [src/link/Elf/relocatable.zig](src/link/Elf/relocatable.zig)
- [src/link/Elf/synthetic_sections.zig](src/link/Elf/synthetic_sections.zig)
- [src/link/MachO.zig](src/link/MachO.zig)
- [src/link/Wasm.zig](src/link/Wasm.zig)
- [src/main.zig](src/main.zig)
- [src/print_value.zig](src/print_value.zig)
- [src/print_zir.zig](src/print_zir.zig)
- [src/register_manager.zig](src/register_manager.zig)
- [test/behavior.zig](test/behavior.zig)
- [test/behavior/x86_64.zig](test/behavior/x86_64.zig)
- [test/behavior/x86_64/build.zig](test/behavior/x86_64/build.zig)
- [test/behavior/x86_64/math.zig](test/behavior/x86_64/math.zig)
- [test/src/Cases.zig](test/src/Cases.zig)
- [test/tests.zig](test/tests.zig)

</details>



The Zig compiler repository contains a self-hosting compiler for the Zig programming language, along with its standard library, build system, and supporting toolchain components. The compiler transforms Zig source code through multiple intermediate representations before generating native machine code, LLVM IR, or C code. The system supports incremental compilation, cross-compilation to numerous target platforms, and includes a sophisticated package management system.

For details on specific subsystems, see:
- Compilation pipeline stages: [Compiler Pipeline](#2)
- Build system and bootstrap: [Build System](#5)
- Standard library organization: [Standard Library](#4)
- Linking and object file generation: [Linking](#2.7)

## Repository Architecture

The Zig compiler follows a multi-stage compilation architecture where source code passes through several distinct intermediate representations (IRs), each serving a specific purpose in the compilation process.

**Main Components and Their Relationships**

```mermaid
graph TB
    main["main.zig<br/>Entry Point<br/>Command Dispatch"]
    
    compilation["Compilation.zig<br/>Orchestration<br/>Config Management"]
    
    subgraph "Frontend"
        tokenizer["std.zig.Tokenizer"]
        parser["std.zig.Parser"]
        astgen["std.zig.AstGen"]
    end
    
    subgraph "Semantic Analysis"
        zcu["Zcu.zig<br/>Compilation Unit<br/>Module Management"]
        sema["Sema.zig<br/>Type Checking<br/>Comptime Evaluation"]
        internpool["InternPool.zig<br/>Value Deduplication<br/>Dependency Tracking"]
    end
    
    subgraph "Code Generation"
        codegen["codegen.zig<br/>Backend Dispatch"]
        llvm["codegen/llvm.zig"]
        c_backend["codegen/c.zig"]
        x86_64["codegen/x86_64/"]
        aarch64["codegen/aarch64/"]
        wasm["codegen/wasm/"]
    end
    
    subgraph "Linking"
        link_file["link.zig<br/>File Interface"]
        elf["link/Elf.zig"]
        macho["link/MachO.zig"]
        coff["link/Coff.zig"]
        wasm_link["link/Wasm.zig"]
    end
    
    subgraph "Build System"
        build_zig["build.zig<br/>Self-Hosted Build"]
        cmake["CMakeLists.txt<br/>Bootstrap Build"]
    end
    
    main --> compilation
    compilation --> zcu
    zcu --> astgen
    astgen --> sema
    sema --> internpool
    sema --> codegen
    codegen --> llvm
    codegen --> c_backend
    codegen --> x86_64
    codegen --> aarch64
    codegen --> wasm
    llvm --> link_file
    c_backend --> link_file
    x86_64 --> link_file
    link_file --> elf
    link_file --> macho
    link_file --> coff
    link_file --> wasm_link
    
    cmake -.builds.-> main
    build_zig -.builds.-> main
```

Sources: [src/main.zig:1-383](), [src/Compilation.zig:1-308](), [src/Zcu.zig:1-100](), [src/Sema.zig:1-50](), [src/codegen.zig:1-124](), [src/link.zig:1-100]()

## Intermediate Representations

The compiler uses distinct intermediate representations at each compilation stage, allowing for separation of concerns and enabling incremental compilation.

**IR Transformation Pipeline**

```mermaid
graph LR
    subgraph "Source"
        zig_src[".zig files"]
    end
    
    subgraph "AST Stage"
        ast["std.zig.Ast<br/>Syntax Tree<br/>Token Preservation"]
    end
    
    subgraph "ZIR Stage"
        zir["Zir<br/>Untyped IR<br/>Scope Analysis<br/>Comptime Blocks"]
        zir_cache["ZIR Cache<br/>Incremental Reuse"]
    end
    
    subgraph "AIR Stage"
        air["Air.zig<br/>Typed IR<br/>Safety Checks<br/>Optimizations"]
    end
    
    subgraph "MIR Stage"
        mir_x86["x86_64 Mir"]
        mir_arm["aarch64 Mir"]
        mir_wasm["wasm Mir"]
        mir_c["c Mir"]
        llvm_ir["LLVM IR"]
    end
    
    subgraph "Output"
        machine_code["Machine Code<br/>Object Files"]
    end
    
    zig_src --> ast
    ast -->|"AstGen"| zir
    zir --> zir_cache
    zir_cache -.reuse.-> zir
    zir -->|"Sema.zig"| air
    air -->|"codegen.zig"| mir_x86
    air -->|"codegen.zig"| mir_arm
    air -->|"codegen.zig"| mir_wasm
    air -->|"codegen.zig"| mir_c
    air -->|"codegen/llvm.zig"| llvm_ir
    
    mir_x86 --> machine_code
    mir_arm --> machine_code
    mir_wasm --> machine_code
    mir_c --> machine_code
    llvm_ir --> machine_code
```

| IR | File | Purpose | Key Characteristics |
|----|------|---------|---------------------|
| AST | `std.zig.Ast` | Syntax representation | Preserves source structure, includes all tokens for formatting |
| ZIR | `std.zig.Zir` | Untyped semantics | Scope analysis, name resolution, cacheable |
| AIR | `Air.zig` | Typed semantics | Type-checked, safety checks inserted, ready for optimization |
| MIR | Backend-specific | Machine representation | Register allocation, instruction selection |

Sources: [lib/std/zig/AstGen.zig:1-50](), [src/Air.zig:1-20](), [src/Sema.zig:1-10](), [src/codegen.zig:85-124]()

## Bootstrap Process

The Zig compiler uses a three-stage bootstrap process to achieve self-hosting while maintaining portability.

**Bootstrap Stages**

```mermaid
graph TB
    subgraph "Stage 1: WASM Bootstrap"
        wasm_bin["stage1/zig1.wasm<br/>Precompiled WASM"]
        wasm2c["zig-wasm2c<br/>WASM to C Converter"]
        zig1_c["zig1.c<br/>Generated C Code"]
        zig1["zig1 executable<br/>Minimal Compiler"]
    end
    
    subgraph "Stage 2: Full Compiler"
        compile_main["zig1 compiles src/main.zig"]
        zig2_c["zig2.c<br/>Full Compiler as C"]
        zigcpp["libzigcpp.a<br/>LLVM Wrapper<br/>src/zig_llvm.cpp"]
        compiler_rt["compiler_rt.c<br/>Runtime Library"]
        zig2["zig2 executable<br/>Full Compiler"]
    end
    
    subgraph "Stage 3: Production"
        build_cmd["zig2 build -Doptimize=ReleaseSafe"]
        stage3["stage3/bin/zig<br/>Optimized Final Binary"]
    end
    
    wasm_bin --> wasm2c
    wasm2c --> zig1_c
    zig1_c --> zig1
    
    zig1 --> compile_main
    compile_main --> zig2_c
    zigcpp --> zig2
    zig2_c --> zig2
    compiler_rt --> zig2
    
    zig2 --> build_cmd
    build_cmd --> stage3
```

**Bootstrap Configuration**

| Stage | Compiler | Backend | Build System | Purpose |
|-------|----------|---------|--------------|---------|
| 1 | zig1 | C | CMake | Minimal compiler from portable C |
| 2 | zig2 | LLVM + C++ | CMake | Full-featured compiler |
| 3 | stage3 | Self-hosted | build.zig | Optimized production compiler |

The bootstrap process is orchestrated by `CMakeLists.txt`, which:
1. Converts `stage1/zig1.wasm` to C using a bundled WASM-to-C converter
2. Compiles zig1 from the generated C code
3. Uses zig1 to compile the full compiler source to zig2.c
4. Links zig2.c with the LLVM C++ wrapper (`libzigcpp.a`)
5. Uses zig2 to build the final optimized stage3 compiler via `build.zig`

Sources: [CMakeLists.txt:1-50](), [build.zig:1-50]()

## Core Compilation Systems

**Compilation Orchestration**

```mermaid
graph TB
    subgraph "Compilation.zig"
        comp_config["Config<br/>Target Settings<br/>Optimization Mode"]
        comp_module["root_mod: Module<br/>Root Package"]
        comp_zcu["zcu: ?*Zcu<br/>Compilation Unit"]
        comp_bin["bin_file: ?*link.File<br/>Output File"]
        comp_cache["cache_parent: Cache<br/>Artifact Caching"]
    end
    
    subgraph "Zcu.zig (Compilation Unit)"
        zcu_intern["intern_pool: InternPool<br/>Shared Value Storage"]
        zcu_files["files: FileIndex → File<br/>Source File Tracking"]
        zcu_navs["navs: Nav.Index → Nav<br/>Named Address Values"]
        zcu_types["types: TrackedInst → Type<br/>Type Information"]
    end
    
    subgraph "InternPool.zig"
        ip_locals["locals: []Local<br/>Per-Thread Data"]
        ip_shards["shards: []Shard<br/>Concurrent Access"]
        ip_errors["global_error_set<br/>Error Tag Values"]
    end
    
    subgraph "Sema.zig (Per Function)"
        sema_pt["pt: Zcu.PerThread<br/>Thread Context"]
        sema_code["code: Zir<br/>Input ZIR"]
        sema_air["air_instructions<br/>Output AIR"]
        sema_owner["owner: AnalUnit<br/>Function Being Analyzed"]
    end
    
    comp_config --> comp_zcu
    comp_module --> comp_zcu
    comp_zcu --> zcu_intern
    comp_zcu --> zcu_files
    comp_zcu --> zcu_navs
    zcu_intern --> ip_locals
    zcu_intern --> ip_shards
    comp_zcu --> sema_pt
    sema_pt --> sema_code
    sema_code --> sema_air
    sema_air --> comp_bin
```

The `Compilation` struct serves as the top-level orchestrator:
- `Config` contains resolved settings (target, optimization, linking options)
- `root_mod` represents the root package with its dependencies
- `zcu` (when present) manages all Zig source code compilation
- `bin_file` handles linking and output file generation

The `Zcu` (Zig Compilation Unit) manages:
- `InternPool` for deduplicating types and values across the entire compilation
- File tracking and incremental compilation state
- Named address values (navs) representing global declarations
- Multi-threaded compilation support via `PerThread`

Sources: [src/Compilation.zig:1-308](), [src/Zcu.zig:1-100](), [src/InternPool.zig:1-50](), [src/Sema.zig:41-89]()

## Backend Architecture

The compiler supports multiple code generation backends, selectable at compile time based on target and configuration.

**Backend Selection and MIR Types**

```mermaid
graph TB
    air["AIR Instructions<br/>Backend-Independent"]
    
    dispatch["codegen.zig<br/>generateSymbol()"]
    
    air --> dispatch
    
    subgraph "Backend Implementations"
        llvm_gen["codegen/llvm.zig<br/>Object.genDecl()<br/>→ LLVM IR"]
        c_gen["codegen/c.zig<br/>genDecl()<br/>→ C Source"]
        x86_gen["codegen/x86_64/<br/>genDecl()<br/>→ x86_64 Mir"]
        arm_gen["codegen/aarch64/<br/>genDecl()<br/>→ aarch64 Mir"]
        wasm_gen["codegen/wasm/<br/>genFunc()<br/>→ wasm Mir"]
        riscv_gen["codegen/riscv64/<br/>generate()<br/>→ riscv64 Mir"]
        sparc_gen["codegen/sparc64/<br/>generate()<br/>→ sparc64 Mir"]
        spirv_gen["codegen/spirv/<br/>genDecl()<br/>→ spirv Mir"]
    end
    
    dispatch -->|"use_llvm=true"| llvm_gen
    dispatch -->|"ofmt=.c"| c_gen
    dispatch -->|"x86_64 backend"| x86_gen
    dispatch -->|"aarch64 backend"| arm_gen
    dispatch -->|"wasm backend"| wasm_gen
    dispatch -->|"riscv64 backend"| riscv_gen
    dispatch -->|"sparc64 backend"| sparc_gen
    dispatch -->|"spirv backend"| spirv_gen
    
    llvm_gen --> llvm_obj["LLVM Object<br/>llvm.Object"]
    c_gen --> c_mir["c.Mir<br/>Generated C Code"]
    x86_gen --> x86_mir["x86_64.Mir"]
    arm_gen --> arm_mir["aarch64.Mir"]
    wasm_gen --> wasm_mir["wasm.Mir"]
    
    subgraph "AnyMir Union"
        any_mir["codegen.AnyMir<br/>union {<br/>  aarch64: aarch64.Mir,<br/>  x86_64: x86_64.Mir,<br/>  wasm: wasm.Mir,<br/>  c: c.Mir,<br/>  ...}"]
    end
    
    x86_mir --> any_mir
    arm_mir --> any_mir
    wasm_mir --> any_mir
    c_mir --> any_mir
```

Backend selection occurs in `codegen.zig:generateSymbol()` based on:
- `Config.use_llvm` flag
- Target architecture and OS
- Output format (`ofmt`)

Each backend implements its own `Mir` (Machine Intermediate Representation):
- **LLVM**: Uses LLVM's IR builder, interfaced via C++ wrapper at [src/zig_llvm.cpp]()
- **C Backend**: Generates C source with type declarations in [src/codegen/c.zig]()
- **Self-hosted**: Generate native machine code directly (x86_64, aarch64, wasm, etc.)

The `AnyMir` union at [src/codegen.zig:100-119]() allows backends to be handled uniformly by the linker.

Sources: [src/codegen.zig:1-124](), [src/codegen/llvm.zig:516-600](), [src/codegen/c.zig:1-75]()

## Linking and Output Generation

**Linker Architecture**

```mermaid
graph TB
    subgraph "link.File Interface"
        base["link.File<br/>Base Class<br/>Common Operations"]
    end
    
    subgraph "Object Format Linkers"
        elf["link/Elf.zig<br/>Linux, BSDs"]
        macho["link/MachO.zig<br/>macOS, iOS"]
        coff["link/Coff.zig<br/>Windows"]
        wasm["link/Wasm.zig<br/>WebAssembly"]
        plan9["link/Plan9.zig<br/>Plan 9"]
    end
    
    subgraph "ELF Components"
        elf_obj["Elf/Object.zig<br/>Input Objects"]
        elf_zo["Elf/ZigObject.zig<br/>Compiler Output"]
        elf_atom["Elf/Atom.zig<br/>Code/Data Atoms"]
    end
    
    subgraph "MachO Components"
        macho_obj["MachO/Object.zig"]
        macho_zo["MachO/ZigObject.zig"]
        macho_atom["MachO/Atom.zig"]
    end
    
    subgraph "DWARF Debug Info"
        dwarf["link/Dwarf.zig<br/>Debug Information<br/>Cross-Platform"]
    end
    
    base --> elf
    base --> macho
    base --> coff
    base --> wasm
    base --> plan9
    
    elf --> elf_obj
    elf --> elf_zo
    elf --> elf_atom
    
    macho --> macho_obj
    macho --> macho_zo
    macho --> macho_atom
    
    elf --> dwarf
    macho --> dwarf
    coff --> dwarf
```

Each linker implementation:
1. Manages input object files and archives
2. Resolves symbols across compilation units
3. Performs relocations
4. Generates output sections and segments
5. Emits DWARF debug information

The `link.File` interface at [src/link.zig:210-450]() provides common operations:
- `openPath()` for creating/opening output files
- `updateFunc()`, `updateNav()` for incremental updates
- `flush()` for finalizing output
- `allocateDeclIndexes()` for symbol management

**ZigObject Pattern**: Both ELF and MachO use a `ZigObject` to represent compiler-generated code separately from input objects, enabling incremental compilation by tracking which functions/globals need updates.

Sources: [src/link.zig:1-100](), [src/link/Elf.zig:1-50](), [src/link/MachO.zig:1-50](), [src/link/Dwarf.zig:1-30]()

## Standard Library Integration

The standard library is tightly integrated with the compiler and provides foundational support at all compilation stages.

**Standard Library Layers**

```mermaid
graph BT
    subgraph "Compiler Integration"
        builtin["std.builtin<br/>Compile-Time Info<br/>Auto-Generated"]
        meta["std.meta<br/>Type Introspection<br/>@typeInfo"]
        mem["std.mem<br/>Allocator Interface<br/>Memory Utilities"]
    end
    
    subgraph "OS Abstraction"
        os["std.os<br/>OS Dispatcher"]
        posix["std.posix<br/>POSIX APIs"]
        linux["std.os.linux"]
        windows["std.os.windows"]
        darwin["std.os.darwin"]
        wasi["std.os.wasi"]
    end
    
    subgraph "High-Level Services"
        fs["std.fs<br/>File System"]
        thread["std.Thread<br/>Threading"]
        fmt["std.fmt<br/>Formatting"]
        debug["std.debug<br/>Stack Traces<br/>DWARF Parsing"]
    end
    
    subgraph "Language Processing"
        zig_ast["std.zig.Ast<br/>AST Structure"]
        zig_astgen["std.zig.AstGen<br/>AST → ZIR"]
        zig_parser["std.zig.Parser"]
        zig_tokenizer["std.zig.Tokenizer"]
    end
    
    os --> mem
    linux --> os
    windows --> os
    darwin --> os
    wasi --> os
    posix --> os
    
    fs --> os
    thread --> os
    fmt --> mem
    debug --> fs
    
    zig_tokenizer --> zig_parser
    zig_parser --> zig_ast
    zig_ast --> zig_astgen
    
    builtin -.provides.-> meta
    meta -.uses.-> builtin
```

The compiler generates `std.builtin` at [src/Builtin.zig]() with target-specific constants used throughout compilation. The standard library's language processing tools (tokenizer, parser, AstGen) are used by the compiler itself, creating a tight integration loop.

Sources: [src/Builtin.zig:1-50](), [lib/std/zig/AstGen.zig:1-10]()

## Directory Structure

```
zig/
├── src/                    # Compiler source code
│   ├── main.zig           # Entry point, command dispatch
│   ├── Compilation.zig    # Compilation orchestration
│   ├── Zcu.zig            # Zig Compilation Unit
│   ├── Sema.zig           # Semantic analysis
│   ├── InternPool.zig     # Value deduplication
│   ├── Air.zig            # Analyzed IR definition
│   ├── codegen.zig        # Backend dispatch
│   ├── codegen/           # Code generation backends
│   │   ├── llvm.zig       # LLVM backend
│   │   ├── c.zig          # C backend
│   │   ├── x86_64/        # x86_64 backend
│   │   ├── aarch64/       # aarch64 backend
│   │   └── wasm/          # WebAssembly backend
│   ├── link.zig           # Linker interface
│   └── link/              # Object format linkers
│       ├── Elf.zig        # ELF linker
│       ├── MachO.zig      # Mach-O linker
│       ├── Coff.zig       # COFF linker
│       └── Wasm.zig       # WASM linker
│
├── lib/                   # Standard library
│   ├── std/               # Standard library root
│   │   ├── std.zig        # Library entry point
│   │   ├── mem.zig        # Memory utilities
│   │   ├── os/            # OS abstractions
│   │   ├── fs/            # File system
│   │   └── zig/           # Language tools
│   │       ├── Ast.zig    # AST structure
│   │       ├── AstGen.zig # AST → ZIR
│   │       └── Parser.zig # Source → AST
│   └── compiler_rt.zig    # Runtime support
│
├── stage1/                # Bootstrap artifacts
│   ├── zig1.wasm          # Precompiled WASM binary
│   └── wasm2c.c           # WASM to C converter
│
├── test/                  # Test infrastructure
│   ├── tests.zig          # Test coordinator
│   ├── behavior/          # Language feature tests
│   └── compile_errors.zig # Error validation tests
│
├── CMakeLists.txt         # Bootstrap build (zig1, zig2)
└── build.zig              # Self-hosted build (stage3)
```

Sources: Repository root structure

---


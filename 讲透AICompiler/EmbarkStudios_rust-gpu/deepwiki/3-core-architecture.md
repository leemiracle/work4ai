<!-- source: DeepWiki mcp.deepwiki.com · repo EmbarkStudios/rust-gpu · page 3 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/rustc_codegen_spirv/Cargo.toml](crates/rustc_codegen_spirv/Cargo.toml)
- [crates/rustc_codegen_spirv/src/lib.rs](crates/rustc_codegen_spirv/src/lib.rs)
- [crates/rustc_codegen_spirv/src/link.rs](crates/rustc_codegen_spirv/src/link.rs)
- [crates/rustc_codegen_spirv/src/linker/mod.rs](crates/rustc_codegen_spirv/src/linker/mod.rs)
- [crates/rustc_codegen_spirv/src/linker/test.rs](crates/rustc_codegen_spirv/src/linker/test.rs)
- [crates/spirv-builder/Cargo.toml](crates/spirv-builder/Cargo.toml)
- [crates/spirv-builder/README.md](crates/spirv-builder/README.md)
- [crates/spirv-builder/src/lib.rs](crates/spirv-builder/src/lib.rs)
- [crates/spirv-std/Cargo.toml](crates/spirv-std/Cargo.toml)
- [crates/spirv-std/macros/Cargo.toml](crates/spirv-std/macros/Cargo.toml)
- [crates/spirv-std/shared/Cargo.toml](crates/spirv-std/shared/Cargo.toml)
- [examples/multibuilder/Cargo.toml](examples/multibuilder/Cargo.toml)
- [tests/Cargo.toml](tests/Cargo.toml)
- [tests/src/main.rs](tests/src/main.rs)

</details>



This document explains the high-level architecture of rust-gpu, detailing how the core components work together to compile Rust code into SPIR-V shaders. For information about specific components like the SPIR-V code generator, see [rustc_codegen_spirv](#3.1) or for details about the standard library, see [spirv-std](#3.3).

## System Overview

Rust-GPU consists of three primary components that work together to enable writing GPU shaders in Rust:

1. **rustc_codegen_spirv**: A Rust compiler backend that translates Rust code to SPIR-V
2. **spirv-builder**: A build system tool that integrates with Cargo to compile shaders
3. **spirv-std**: A standard library for writing SPIR-V shaders in Rust, with associated macros

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Rust-GPU Core Components"
        rustc_spirv["rustc_codegen_spirv"]
        spirv_builder["spirv-builder"]
        spirv_std["spirv-std"]
        spirv_std_macros["spirv-std-macros"]
    end
    
    subgraph "User Components"
        shader_crate["Shader Crate"]
        runner_app["Runner Application"]
    end
    
    rustc["rustc"] --> rustc_spirv
    
    shader_crate --> spirv_std
    spirv_std --> spirv_std_macros
    
    runner_app --> spirv_builder
    spirv_builder --> |"invokes"| rustc_spirv
    
    rustc_spirv --> |"generates"| spv_module["SPIR-V Module"]
    
    spv_module --> |"used by"| runner_app
```

Sources: [Cargo.toml:15-24](crates/rustc_codegen_spirv/Cargo.toml:15-24), [crates/rustc_codegen_spirv/src/lib.rs:1-17](crates/rustc_codegen_spirv/src/lib.rs:1-17)

## Compilation Flow

The rust-gpu compilation process transforms Rust code into SPIR-V modules through several stages:

```mermaid
flowchart LR
    subgraph "Build Process"
        shader["Shader Source"] --> build_rs["build.rs"]
        build_rs --> spirv_builder["SpirvBuilder"]
        spirv_builder --> |"invokes"| rustc["rustc"]
        rustc --> |"loads"| backend["rustc_codegen_spirv"]
    end
    
    backend --> |"generates"| spirv_raw["Raw SPIR-V"]
    
    subgraph "Linker Pipeline"
        spirv_raw --> linker["Linker"]
        
        linker --> inline["Inliner"]
        inline --> specializer["Specializer"]
        specializer --> remove_dupes["Remove Duplicates"]
        remove_dupes --> import_export["Import/Export Link"]
        import_export --> dead_code["Dead Code Elimination"]
        dead_code --> spirt["SPIR-T Optimization"]
    end
    
    spirt --> |"produces"| final_spirv["Final SPIR-V Module"]
```

Sources: [crates/rustc_codegen_spirv/src/link.rs:32-107](crates/rustc_codegen_spirv/src/link.rs:32-107), [crates/rustc_codegen_spirv/src/linker/mod.rs:152-220](crates/rustc_codegen_spirv/src/linker/mod.rs:152-220)

## Core Components

### rustc_codegen_spirv

The `rustc_codegen_spirv` crate is a Rust compiler backend plugin that translates Rust code into SPIR-V binary format. It integrates with the Rust compiler (`rustc`) and implements the `CodegenBackend` trait.

```mermaid
classDiagram
    class SpirvCodegenBackend {
        +codegen_crate() Box~Any~
        +link() Result
        +compile_codegen_unit() ModuleCodegen
    }
    
    class CodegenCx {
        +tcx: TyCtxt
        +builder: BuilderSpirv
        +type_cache: TypeCache
        +zombie_decorations: Map
        +emit_global()
        +lookup_type()
        +finalize_module()
    }
    
    class Builder {
        +cx: CodegenCx
        +basic_block: BasicBlock
        +emit()
        +build_instructions()
    }
    
    CodegenBackend <|-- SpirvCodegenBackend
    SpirvCodegenBackend -- CodegenCx : uses
    CodegenCx -- Builder : contains
```

The backend handles:
- Translating Rust HIR/MIR into SPIR-V instructions
- Managing type translation between Rust and SPIR-V
- Optimizing and linking the resulting SPIR-V modules

Sources: [crates/rustc_codegen_spirv/src/lib.rs:195-249](crates/rustc_codegen_spirv/src/lib.rs:195-249), [crates/rustc_codegen_spirv/src/lib.rs:391-412](crates/rustc_codegen_spirv/src/lib.rs:391-412)

### spirv-builder

`spirv-builder` provides the build system integration for compiling Rust shader crates into SPIR-V modules. It offers a simple API for configuring the compilation process.

```mermaid
classDiagram
    class SpirvBuilder {
        +path_to_crate: PathBuf
        +print_metadata: MetadataPrintout
        +release: bool
        +target: String
        +multimodule: bool
        +spirv_metadata: SpirvMetadata
        +shader_panic_strategy: ShaderPanicStrategy
        +build() Result
    }
    
    class MetadataPrintout {
        <<enum>>
        None
        DependencyOnly
        Full
    }
    
    class SpirvMetadata {
        <<enum>>
        None
        NameVariables
        Full
    }
    
    class ShaderPanicStrategy {
        <<enum>>
        SilentExit
        DebugPrintfThenExit
        UNSOUND_DO_NOT_USE_UndefinedBehaviorViaUnreachable
    }
    
    SpirvBuilder -- MetadataPrintout : uses
    SpirvBuilder -- SpirvMetadata : uses
    SpirvBuilder -- ShaderPanicStrategy : uses
```

`SpirvBuilder` handles:
- Setting up the compilation environment for shader crates
- Invoking `rustc` with the SPIR-V codegen backend
- Configuring optimization levels and debug information
- Supporting multi-module compilation for different shader entry points

Sources: [crates/spirv-builder/src/lib.rs:118-316](crates/spirv-builder/src/lib.rs:118-316), [crates/spirv-builder/src/lib.rs:258-309](crates/spirv-builder/src/lib.rs:258-309)

### spirv-std and spirv-std-macros

`spirv-std` provides a standard library for writing SPIR-V shaders in Rust, with types and functions that map to SPIR-V capabilities.

`spirv-std-macros` contains procedural macros used by `spirv-std`, including the `spirv` attribute macro that marks functions as shader entry points and provides SPIR-V-specific attributes.

Key components of the standard library include:
- Vector and matrix types that map to SPIR-V vector/matrix operations
- Image and texture handling primitives
- SPIR-V intrinsics and built-in variables
- Memory and synchronization primitives

Sources: [crates/spirv-std/Cargo.toml:1-28](crates/spirv-std/Cargo.toml:1-28), [crates/spirv-std/macros/Cargo.toml:1-21](crates/spirv-std/macros/Cargo.toml:1-21)

## Linking Process

The linker is a critical component that processes the raw SPIR-V modules produced by the codegen backend:

```mermaid
flowchart TD
    subgraph "Linker Phases"
        input["Input Modules"] --> merge["Merge Modules"]
        merge --> remove_dups["Remove Duplicates"]
        remove_dups --> link_pairs["Link Import/Export Pairs"]
        link_pairs --> check["Check Fragment Instructions"]
        check --> process_params["Process Parameters"]
        process_params --> zombies["Report/Remove Zombies"]
        zombies --> storage_classes["Infer Storage Classes"]
        storage_classes --> mem2reg["Memory to Register Conversion"]
        mem2reg --> inline["Inline Functions"]
        inline --> dce["Dead Code Elimination"]
        inline --> spirt["SPIR-T Optimizations"]
    end
    
    spirt --> validation["SPIR-V Validation"]
    validation --> final_output["Final SPIR-V Module(s)"]
```

The linking process includes several key phases:

1. **Module Merging**: Multiple SPIR-V modules are combined into a single module
2. **Duplicate Removal**: Redundant declarations are eliminated
3. **Import/Export Resolution**: Linking import declarations with their corresponding exports
4. **Storage Class Inference**: Generic storage classes are specialized to concrete ones
5. **Function Inlining**: Critical for handling pointers correctly
6. **Optimization**: Dead code elimination and various peephole optimizations
7. **SPIR-T Transformation**: Advanced optimization using the SPIR-T framework

Sources: [crates/rustc_codegen_spirv/src/linker/mod.rs:152-466](crates/rustc_codegen_spirv/src/linker/mod.rs:152-466), [crates/rustc_codegen_spirv/src/link.rs:141-217](crates/rustc_codegen_spirv/src/link.rs:141-217)

## Code Generation Details

The code generation process translates Rust MIR into SPIR-V:

```mermaid
flowchart LR
    subgraph "Code Generation"
        mir["Rust MIR"] --> codegen_cx["CodegenCx"]
        codegen_cx --> builder["Builder"]
        builder --> instructions["SPIR-V Instructions"]
    end
    
    subgraph "Type Translation"
        rust_types["Rust Types"] --> type_cache["Type Cache"]
        type_cache --> spirv_types["SPIR-V Types"]
    end
    
    instructions --> module["SPIR-V Module"]
    spirv_types --> module
```

Key components in code generation:

1. **CodegenCx**: The main context for code generation, containing:
   - Type cache for mapping Rust types to SPIR-V types
   - References to compiler type context and codegen unit
   - Tracking of special decorations and custom instructions

2. **Builder**: Generates SPIR-V instructions based on Rust MIR:
   - Creates basic blocks and control flow structures
   - Implements arithmetic and logical operations
   - Handles function calls and return values

3. **Type Translation**: Maps Rust types to SPIR-V equivalents:
   - Primitive types (integers, floats, booleans)
   - Composite types (structs, arrays)
   - Pointer types with storage classes

Sources: [crates/rustc_codegen_spirv/src/lib.rs:402-466](crates/rustc_codegen_spirv/src/lib.rs:402-466), [crates/rustc_codegen_spirv/src/codegen_cx.rs](crates/rustc_codegen_spirv/src/codegen_cx.rs)

## Configuration and Customization

The Rust-GPU system provides various options to customize the compilation process:

| Configuration Area | Available Options | Description |
|-------------------|-------------------|-------------|
| **Optimization** | Release/Debug mode | Controls optimization level of generated SPIR-V |
| **Metadata** | None/NameVariables/Full | Controls debug information in output |
| **Panic Handling** | SilentExit/DebugPrintfThenExit | Determines how shader panics are handled |
| **Validation** | Various relaxation flags | Controls SPIR-V validation strictness |
| **Binding Preservation** | preserve_bindings | Retains resource binding indices |
| **Multi-module** | multimodule flag | Creates separate modules per entry point |

Users can configure these options via the `SpirvBuilder` API or through environment variables like `RUSTGPU_RUSTFLAGS` and `RUSTGPU_CODEGEN_ARGS`.

Sources: [crates/spirv-builder/src/lib.rs:154-256](crates/spirv-builder/src/lib.rs:154-256), [crates/rustc_codegen_spirv/src/linker/mod.rs:38-69](crates/rustc_codegen_spirv/src/linker/mod.rs:38-69)

## Testing Architecture

The project includes a comprehensive testing system to verify the correctness of the compiler backend and generated SPIR-V:

```mermaid
flowchart TD
    subgraph "Test Types"
        ui_tests["UI Tests"]
        compiletests["Compile Tests"]
        example_shaders["Example Shaders"]
        runners["Runner Applications"]
    end
    
    ui_tests --> test_runner["Test Runner"]
    compiletests --> test_runner
    
    test_runner --> backend["rustc_codegen_spirv"]
    
    example_shaders --> examples["Example Applications"]
    runners --> examples
    examples --> |"validate functionality"| backend
```

Testing components include:
- UI tests that verify error messages and compiler behavior
- Compiletests that ensure correct SPIR-V generation
- Example shaders demonstrating various features
- Runner applications that execute shaders on different backends (wgpu, ash, CPU)

Sources: [tests/src/main.rs:54-116](tests/src/main.rs:54-116), [tests/Cargo.toml:1-20](tests/Cargo.toml:1-20)

## Conclusion

The Rust-GPU architecture provides a complete pipeline for compiling Rust code to SPIR-V shaders:
- The `rustc_codegen_spirv` backend handles the core compilation tasks
- `spirv-builder` provides a convenient build system integration
- `spirv-std` offers a shader-oriented standard library
- The linking process performs crucial transformations and optimizations

This architecture enables writing GPU shaders in Rust with the benefits of strong typing, safety features, and modern language capabilities, while generating efficient SPIR-V code that can run on various graphics APIs.

---


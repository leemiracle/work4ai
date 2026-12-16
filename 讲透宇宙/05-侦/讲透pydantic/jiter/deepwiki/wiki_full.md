# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/jiter/src/lib.rs](crates/jiter/src/lib.rs)

</details>



This document provides a high-level introduction to the jiter repository, a fast JSON parser written in Rust with Python bindings. jiter is designed for high-performance JSON parsing with multiple interfaces to suit different use cases, from streaming iteration to complete tree parsing to Python object creation.

For detailed architectural information, see [Architecture](#1.1). For information about the individual workspace packages, see [Packages](#1.2). For core Rust library documentation, see [Core Library](#2). For Python integration details, see [Python Integration](#3). For development workflow and build information, see [Development](#4).

## What is jiter

jiter is a JSON parser that prioritizes performance while providing flexible parsing interfaces. It consists of a core Rust library with optional Python bindings, organized as a Cargo workspace with multiple specialized crates [Cargo.toml:1-3]().

The library provides three distinct parsing approaches [crates/jiter/src/lib.rs:11-14]():
- `JsonValue`: Complete tree parsing into an enum representation.
- `Jiter`: Streaming iterator for memory-efficient parsing.
- `PythonParse`: Direct parsing into Python objects.

## Workspace Structure

The jiter repository is organized as a Cargo workspace containing member crates that handle the core logic and language bindings respectively.

### Workspace Organization

```mermaid
graph TB
    subgraph "jiter-workspace"
        ROOT["Cargo.toml<br/>Workspace Root"]
        
        subgraph "crates/jiter"
            CORE["jiter<br/>Core JSON Parser"]
            LIB["lib.rs<br/>Public API"]
            VALUE["JsonValue enum"]
            ITER["Jiter iterator"]
        end
        
        subgraph "crates/jiter-python" 
            PYTHON["jiter-python<br/>Python Bindings"]
            PYO3["pyo3 integration"]
            PYPARSE["PythonParse trait"]
        end
        
        subgraph "crates/fuzz"
            FUZZ["fuzz<br/>Security Testing"]
            TARGETS["Fuzz targets"]
        end
    end
    
    ROOT --> CORE
    ROOT --> PYTHON  
    ROOT --> FUZZ
    PYTHON --> CORE
    FUZZ --> CORE
    
    CORE --> LIB
    CORE --> VALUE
    CORE --> ITER
    PYTHON --> PYO3
    PYTHON --> PYPARSE
    FUZZ --> TARGETS
```

Sources: [Cargo.toml:1-4](), [crates/jiter/src/lib.rs:11-14]()

## Parsing Interfaces

jiter provides three primary parsing interfaces, each optimized for different use cases and performance requirements.

### Interface Overview

```mermaid
graph LR
    subgraph "JSON-Input"
        JSON["JSON bytes"]
    end
    
    subgraph "Parsing-Interfaces"
        JSON --> JSONVALUE["JsonValue::parse<br/>Complete tree parsing"]
        JSON --> JITER["Jiter::new<br/>Streaming iteration"] 
        JSON --> PYTHONPARSE["PythonParse::parse<br/>Python objects"]
    end
    
    subgraph "Output-Types"
        JSONVALUE --> TREE["JsonValue enum<br/>Object / Array / Str"]
        JITER --> STREAM["Iterator tokens<br/>Peek / NumberInt"]
        PYTHONPARSE --> PYOBJ["PyObject*<br/>Native Python types"]
    end
    
    subgraph "Logic-Entities"
        TREE --> KV["crates/jiter/src/value.rs"]
        STREAM --> JT["crates/jiter/src/jiter.rs"]
        PYOBJ --> PP["crates/jiter/src/python.rs"]
    end
```

Sources: [crates/jiter/src/lib.rs:11-14](), [README.md:11-14](), [README.md:16-87]()

## Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Multiple Interfaces** | Three parsing approaches for different use cases | `JsonValue`, `Jiter`, `PythonParse` |
| **High Performance** | Optimized for speed over standard `serde_json::Value` | `jiter` crate |
| **Python Integration** | Native Python objects with pyo3 bindings | `jiter-python` crate |
| **Memory Efficiency** | Streaming parser and shared ownership | `Jiter` iterator |
| **BigInt Support** | Support for large integers in JSON | `NumberInt` |
| **Security Testing** | Fuzz testing for robustness | `crates/fuzz` |

Sources: [README.md:7-14](), [Cargo.toml:1-14](), [crates/jiter/src/lib.rs:11-14]()

## Performance Characteristics

jiter is designed with performance as a primary goal, demonstrated through comprehensive benchmarking against other JSON parsers like `serde-json`.

### Benchmark Results Summary

The library shows significant performance advantages in various scenarios [README.md:98-148]():

- **Large JSON**: `big_jiter_iter` and `big_jiter_value` consistently outperform `big_serde_value` [README.md:100-102]().
- **Number Arrays**: Specialized handling for integers and floats shows 5-10x speedups over standard generic value parsers [README.md:104-109]().
- **Object Parsing**: Parsing small objects (`true_object_jiter_value`) is significantly faster than `serde_json` equivalents [README.md:139-141]().

Sources: [README.md:89-148](), [crates/jiter/src/lib.rs:90-149]()

## Build Configuration

The workspace is configured for optimal performance with specialized build profiles [Cargo.toml:18-26]():

| Profile | Purpose | Configuration |
|---------|---------|---------------|
| **bench** | Benchmarking | LTO enabled, codegen-units = 1, opt-level 3 [Cargo.toml:18-22]() |
| **profiling** | Performance analysis | Inherits release profile with debug symbols [Cargo.toml:24-26]() |
| **release** | Production builds | Standard Rust release optimizations |

The project targets Rust 1.88 as the minimum supported Rust version (MSRV) [Cargo.toml:16]().

Sources: [Cargo.toml:16-26]()

## Dependencies

The workspace defines shared dependencies for consistent versioning across crates [Cargo.toml:28-31]():

- **pyo3 0.29**: Python integration and FFI bindings.
- **pyo3-build-config 0.29**: Build-time Python configuration.

Sources: [Cargo.toml:28-31]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/jiter/src/lib.rs](crates/jiter/src/lib.rs)
- [crates/jiter/src/parse.rs](crates/jiter/src/parse.rs)

</details>



This document explains the high-level architecture of jiter, a fast JSON parsing library written in Rust with Python bindings. It covers the workspace organization, core parsing interfaces, and key design principles that enable high-performance JSON processing across both Rust and Python ecosystems.

For detailed information about individual packages, see [Packages](#1.2). For the public API documentation, see [Public API](#2.1).

## Workspace Structure

Jiter is organized as a Rust workspace containing three primary member crates, each serving distinct purposes in the overall architecture.

### Workspace Organization

```mermaid
graph TB
    subgraph WorkspaceRoot["jiter Workspace"]
        CargoToml["Cargo.toml<br/>Workspace Configuration"]
        
        subgraph JiterCore["crates/jiter"]
            LibRs["src/lib.rs<br/>Public API"]
            ValueRs["value.rs<br/>JsonValue Types"]
            JiterRs["jiter.rs<br/>Jiter Iterator"]
            PythonRs["python.rs<br/>PythonParse"]
            ParseRs["parse.rs<br/>Parser Engine"]
            ErrorsRs["errors.rs<br/>Error System"]
        end
        
        subgraph JiterPython["crates/jiter-python"]
            PyLib["src/lib.rs<br/>pyo3 Bindings"]
        end
        
        subgraph FuzzCrate["crates/fuzz"]
            FuzzTargets["Fuzz Targets<br/>Security Testing"]
        end
    end
    
    CargoToml --> JiterCore
    CargoToml --> JiterPython
    CargoToml --> FuzzCrate
    
    JiterPython --> JiterCore
    FuzzCrate --> JiterCore
```

The workspace defines shared configuration including version `0.16.0`, Rust edition `2024`, and minimum supported Rust version `1.88`. It also establishes common dependencies like `pyo3` for Python integration.

**Sources:** [Cargo.toml:1-31]()

## Core Parsing Interfaces

The jiter library provides three distinct parsing interfaces, each optimized for different use cases and performance requirements.

### Parsing Interface Architecture

```mermaid
graph TD
    subgraph InputData["Input Data"]
        JsonBytes["JSON Bytes"]
    end
    
    subgraph ParsingInterfaces["Core Parsing Interfaces"]
        JsonValueAPI["JsonValue::parse<br/>Complete Tree Parser"]
        JiterAPI["Jiter::new<br/>Streaming Iterator"]
        PythonParseAPI["PythonParse<br/>Python Object Builder"]
    end
    
    subgraph MemoryStrategy["Memory Management"]
        ArcCow["Arc/Cow<br/>Shared References"]
        TapeBuffer["Tape Buffer<br/>String Storage"]
    end
    
    subgraph OutputTypes["Output Types"]
        JsonValueEnum["JsonValue Enum<br/>Rust Types"]
        PeekTokens["Peek Tokens<br/>Lazy Evaluation"]
        PyObjects["Python Objects<br/>Native Types"]
    end
    
    JsonBytes --> JsonValueAPI
    JsonBytes --> JiterAPI
    JsonBytes --> PythonParseAPI
    
    JsonValueAPI --> ArcCow
    JiterAPI --> TapeBuffer
    
    JsonValueAPI --> JsonValueEnum
    JiterAPI --> PeekTokens
    PythonParseAPI --> PyObjects
```

Each interface serves specific requirements:
- `JsonValue`: Complete parsing into a structured enum for when the entire JSON needs to be available [crates/jiter/src/lib.rs:12]().
- `Jiter`: Streaming iteration for memory-efficient processing of large JSON documents [crates/jiter/src/lib.rs:13]().
- `PythonParse`: Direct conversion to Python objects with specialized optimizations [crates/jiter/src/lib.rs:14]().

**Sources:** [crates/jiter/src/lib.rs:11-15](), [crates/jiter/src/parse.rs:62-70]()

## Module Organization

The core library is structured into focused modules, each handling specific aspects of JSON processing. The `Parser` struct in `parse.rs` acts as the low-level engine, providing byte-level navigation and primitive consumption.

### Core Module Dependencies

```mermaid
graph TD
    subgraph CoreModules["Core Library Modules"]
        LibRs["lib.rs<br/>Public Exports"]
        ParseMod["parse.rs<br/>Parser Engine"]
        ValueMod["value.rs<br/>JsonValue Implementation"]
        JiterMod["jiter.rs<br/>Iterator Implementation"]
        ErrorsMod["errors.rs<br/>Error Types"]
    end
    
    subgraph DecodingModules["Specialized Decoders"]
        StringDecoder["string_decoder.rs<br/>AbstractStringDecoder"]
        NumberDecoder["number_decoder.rs<br/>AbstractNumberDecoder"]
    end
    
    subgraph PythonModules["Python Integration"]
        PythonMod["python.rs<br/>PythonParse Implementation"]
    end
    
    LibRs --> ValueMod
    LibRs --> JiterMod
    LibRs --> PythonMod
    LibRs --> ErrorsMod
    
    ValueMod --> ParseMod
    JiterMod --> ParseMod
    PythonMod --> ParseMod
    
    ParseMod --> StringDecoder
    ParseMod --> NumberDecoder
```

The `Parser` handles whitespace stripping via `eat_whitespace` [crates/jiter/src/parse.rs:82]() and structural identification through `Peek` tokens [crates/jiter/src/parse.rs:9-22](). It delegates complex logic to `AbstractStringDecoder` and `AbstractNumberDecoder` traits [crates/jiter/src/parse.rs:5-6]().

**Sources:** [crates/jiter/src/lib.rs:11-15](), [crates/jiter/src/parse.rs:1-230]()

## Performance Architecture

The architecture incorporates multiple performance optimization strategies across different layers.

### Optimization Layers

```mermaid
graph LR
    subgraph ApplicationLayer["Application Layer"]
        RustApp["Rust Applications"]
        PythonApp["Python Applications"]
    end
    
    subgraph OptimizationLayers["Performance Optimizations"]
        LTO["Link Time Optimization<br/>Profile-guided"]
        TapeLayer["Tape Buffer<br/>Reusable String Storage"]
        SIMDLayer["SIMD Processing<br/>Architecture Specific"]
    end
    
    subgraph CoreParsing["Core Parsing Engine"]
        ParseEngine["Parser struct<br/>parse.rs"]
        StringDecoder["String Decoding<br/>string_decoder.rs"]
        NumberDecoder["Number Decoding<br/>number_decoder.rs"]
    end
    
    RustApp --> LTO
    PythonApp --> LTO
    
    LTO --> TapeLayer
    TapeLayer --> SIMDLayer
    
    SIMDLayer --> ParseEngine
    ParseEngine --> StringDecoder
    ParseEngine --> NumberDecoder
```

The `Parser` manages an internal index to avoid repeated slice allocations [crates/jiter/src/parse.rs:64](). High-level constructs like `Jiter` and `JsonValue` leverage this engine to provide efficient access to JSON data without overhead, as seen in the benchmark comparisons where `jiter_iter` significantly outperforms standard `serde_value` [crates/jiter/src/lib.rs:101-148]().

**Sources:** [Cargo.toml:18-22](), [crates/jiter/src/lib.rs:90-149](), [crates/jiter/src/parse.rs:62-80]()

## Error Handling Architecture

The system employs a comprehensive error handling strategy that provides detailed context while maintaining performance.

### Error Type Hierarchy

```mermaid
graph TD
    subgraph ErrorTypes["Error System"]
        JsonResult["JsonResult<T><br/>Result Alias"]
        JsonError["JsonError<br/>Low-level Parse Error"]
        LinePosition["LinePosition<br/>Location Context"]
    end
    
    subgraph ErrorFlow["Error Detection"]
        EofDetection["EOF Handling"]
        StructuralValidation["Syntax Validation"]
    end
    
    ErrorFlow --> JsonResult
    JsonResult --> JsonError
    JsonError --> LinePosition
```

The `Parser` tracks the current index and provides `current_position()` to resolve byte offsets into `LinePosition` (line/column) for user-friendly error reporting [crates/jiter/src/parse.rs:77-79](). Common errors like `TrailingComma` or `KeyMustBeAString` are detected during structural parsing [crates/jiter/src/parse.rs:110](), [crates/jiter/src/parse.rs:143]().

**Sources:** [crates/jiter/src/parse.rs:4](), [crates/jiter/src/parse.rs:77-79](), [crates/jiter/src/parse.rs:110-143]()

---

# Page: Packages

# Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/fuzz/Cargo.toml](crates/fuzz/Cargo.toml)
- [crates/jiter-python/Cargo.toml](crates/jiter-python/Cargo.toml)
- [crates/jiter/Cargo.toml](crates/jiter/Cargo.toml)
- [crates/jiter/src/serde.rs](crates/jiter/src/serde.rs)
- [crates/jiter/tests/serde.rs](crates/jiter/tests/serde.rs)

</details>



This document describes the package structure of the jiter workspace, detailing the three main crates that comprise the system: the core JSON parsing library, Python bindings, and fuzz testing infrastructure.

## Workspace Structure

The jiter repository is organized as a Rust workspace containing three member crates. The workspace provides shared configuration and dependency management across all packages.

### Workspace Member Crates

```mermaid
graph TB
    subgraph "jiter_Workspace"
        ROOT["Cargo.toml<br/>Workspace Root"]
        
        subgraph "Core_Package"
            JITER["crates/jiter/<br/>JSON Parser Core"]
            JITER_TOML["Cargo.toml"]
        end
        
        subgraph "Python_Bindings"
            JPYTHON["crates/jiter-python/<br/>Python Extension"]
            JPYTHON_TOML["Cargo.toml"]
        end
        
        subgraph "Security_Testing"
            FUZZ["crates/fuzz/<br/>Fuzz Testing"]
            FUZZ_TOML["Cargo.toml"]
        end
    end
    
    ROOT -- "members" --> JITER_TOML
    ROOT -- "members" --> JPYTHON_TOML
    ROOT -- "exclude" --> FUZZ_TOML
    
    JPYTHON_TOML -- "path_dependency" --> JITER
    FUZZ_TOML -- "path_dependency" --> JITER
```

**Sources:** [Cargo.toml:1-4]()

The workspace defines shared package metadata including version `0.16.0`, Rust edition `2024`, and a minimum supported Rust version (MSRV) of `1.88`. Common dependencies like `pyo3` are defined at the workspace level.

**Sources:** [Cargo.toml:6-16](), [Cargo.toml:28-31]()

## Core jiter Package

The `jiter` crate provides the fundamental JSON parsing functionality, including the iterator-based parser, the `JsonValue` AST, and `serde` integration.

### Package Configuration

| Property | Value |
|----------|-------|
| Name | `jiter` |
| Description | "Fast Iterable JSON parser" |
| Type | Library crate |
| Location | `crates/jiter/` |

**Sources:** [crates/jiter/Cargo.toml:1-4]()

### Core Dependencies

The core package utilizes several specialized crates to achieve high-performance parsing and data handling:

- **`lexical-parse-float`**: Fast, correct float parsing.
- **`ahash`**: Non-cryptographic fast hashing for internal maps.
- **`smallvec`**: Optimization for small collections on the stack.
- **`bitvec`**: Efficient bit-level manipulation.
- **`num-bigint`**: (Optional) Support for arbitrary-precision integers.

**Sources:** [crates/jiter/Cargo.toml:15-22]()

### Features and Integrations

The `jiter` crate defines features that control its capabilities and dependencies:

- **`num-bigint`**: Enabled by default; allows parsing integers larger than `u128`.
- **`python`**: Enables `pyo3` integration for shared types.
- **`serde`**: Enables the `Deserializer` implementation found in `crates/jiter/src/serde.rs`.

**Sources:** [crates/jiter/Cargo.toml:25-29](), [crates/jiter/src/serde.rs:1-15]()

## Python Bindings Package

The `jiter-python` crate produces the `jiter_python` shared library, exposing the core functionality to the Python ecosystem.

### Package Configuration

| Property | Value |
|----------|-------|
| Name | `jiter-python` |
| Library Name | `jiter_python` |
| Crate Type | `cdylib`, `rlib` |
| Location | `crates/jiter-python/` |

**Sources:** [crates/jiter-python/Cargo.toml:1-3](), [crates/jiter-python/Cargo.toml:21-23]()

### Dependency Data Flow

```mermaid
graph LR
    subgraph "Python_Environment"
        PY_APP["Python Script"]
    end

    subgraph "jiter-python_Crate"
        MOD["lib.rs / jiter_python"]
        PYO3["pyo3 crate"]
    end

    subgraph "jiter_Core_Crate"
        CORE["jiter crate"]
        FEAT_PY["feature = 'python'"]
        FEAT_BI["feature = 'num-bigint'"]
    end

    PY_APP --> MOD
    MOD -- "wraps" --> CORE
    MOD -- "uses" --> PYO3
    CORE -- "enables" --> FEAT_PY
    CORE -- "enables" --> FEAT_BI
```

**Sources:** [crates/jiter-python/Cargo.toml:13-15](), [crates/jiter/Cargo.toml:27-28]()

The Python bindings package links to the core `jiter` crate with both `python` and `num-bigint` features enabled to ensure that large JSON integers can be converted to Python's arbitrary-precision `int` type.

## Fuzz Testing Package

The `fuzz` crate is an internal-only tool used for differential and robustness testing. It is excluded from the main workspace members to decouple its versioning and prevent accidental publication.

### Fuzz Targets

The crate defines specific binaries for different fuzzing strategies:

- **`compare_to_serde`**: Validates that `jiter` output matches `serde_json` for a given input.
- **`compare_skip`**: Ensures that the `take_value_skip` logic (used to bypass JSON sub-trees) is consistent with full parsing.

**Sources:** [crates/fuzz/Cargo.toml:2-5](), [crates/fuzz/Cargo.toml:21-32](), [crates/jiter/src/serde.rs:44]()

### Technical Implementation Map

The following diagram maps high-level package roles to specific code entities within the crates:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ITER_PARSER["Iterator Parser"]
        SERDE_INT["Serde Integration"]
        PY_BIND["Python Bindings"]
        FUZZ_TOOL["Fuzzing Logic"]
    end

    subgraph "Code_Entity_Space"
        direction LR
        subgraph "jiter_crate"
            PARSER_STRUCT["Parser [crates/jiter/src/parse.rs]"]
            SERDE_MOD["mod serde [crates/jiter/src/serde.rs]"]
            JITER_DE["JiterDeserializer [crates/jiter/src/serde.rs]"]
        end

        subgraph "jiter_python_crate"
            PY_MOD["lib.rs [crates/jiter-python/src/lib.rs]"]
        end

        subgraph "fuzz_crate"
            COMP_SERDE["compare_to_serde.rs [crates/fuzz/fuzz_targets/compare_to_serde.rs]"]
        end
    end

    ITER_PARSER -.-> PARSER_STRUCT
    SERDE_INT -.-> JITER_DE
    PY_BIND -.-> PY_MOD
    FUZZ_TOOL -.-> COMP_SERDE
```

**Sources:** [crates/jiter/src/serde.rs:168-178](), [crates/fuzz/Cargo.toml:21-23](), [crates/jiter-python/Cargo.toml:21-23]()

---

# Page: Core Library

# Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter/Cargo.toml](crates/jiter/Cargo.toml)
- [crates/jiter/src/lib.rs](crates/jiter/src/lib.rs)
- [crates/jiter/src/serde.rs](crates/jiter/src/serde.rs)
- [crates/jiter/tests/serde.rs](crates/jiter/tests/serde.rs)

</details>



This document covers the main `jiter` Rust crate, which provides the core JSON parsing functionality. It details the package configuration, dependencies, feature flags, and public API structure. For information about the Python bindings that build on this core, see [Python Integration](#3). For details about the specific parsing interfaces and data structures, see [Public API](#2.1) and [JSON Value System](#2.2).

## Package Configuration

The `jiter` crate is configured as a high-performance JSON parser with optional features for different use cases. The package targets fast, iterable JSON parsing with support for both Rust-native and Python integration scenarios.

### Core Dependencies

The library relies on several key dependencies that enable its performance characteristics:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `num-bigint` | 0.4.4 | Optional large integer support |
| `num-traits` | 0.2.16 | Numeric trait abstractions |
| `ahash` | 0.8.0 | Fast hashing for collections |
| `smallvec` | 1.11.0 | Stack-allocated vectors for small collections |
| `lexical-parse-float` | 1.0.5 | High-performance float parsing |
| `bitvec` | 1.0.1 | Bit vector operations |
| `pyo3` | workspace | Optional Python FFI bindings |
| `serde` | 1.0.147 | Optional Serde support |

**Core Library Dependency Architecture**
```mermaid
graph TB
    subgraph "Core Dependencies"
        ["jiter crate"] -- "uses" --> ["ahash"]
        ["jiter crate"] -- "uses" --> ["smallvec"]
        ["jiter crate"] -- "uses" --> ["num-traits"]
        ["jiter crate"] -- "uses" --> ["lexical-parse-float"]
        ["jiter crate"] -- "uses" --> ["bitvec"]
    end
    
    subgraph "Optional Dependencies"
        ["jiter crate"] -- "feature: num-bigint" --> ["num-bigint"]
        ["jiter crate"] -- "feature: python" --> ["pyo3"]
        ["jiter crate"] -- "feature: serde" --> ["serde"]
    end
    
    subgraph "Performance Features"
        ["ahash"] --> ["Fast Object Key Lookup"]
        ["smallvec"] --> ["Stack-Allocated Collections"]
        ["lexical-parse-float"] --> ["Precise Number Parsing"]
        ["bitvec"] --> ["SIMD Optimization Support"]
    end
```

Sources: [crates/jiter/Cargo.toml:15-23]()

### Feature Flags

The crate provides four main feature configurations:

| Feature | Default | Dependencies | Purpose |
|---------|---------|--------------|---------|
| `default` | ✓ | `["num-bigint"]` | Standard configuration with large integer support |
| `python` | - | `["dep:pyo3", "dep:pyo3-build-config"]` | Enables Python integration via pyo3 |
| `num-bigint` | ✓ | `["dep:num-bigint", "pyo3?/num-bigint"]` | Large integer parsing support |
| `serde` | - | `["dep:serde"]` | Enables `serde::Deserializer` support |

The `python` feature flag conditionally enables Python-specific modules and functionality while maintaining the core library's independence from Python when not needed. The `serde` feature enables the `JiterDeserializer` for use with the Serde ecosystem.

Sources: [crates/jiter/Cargo.toml:25-29](), [crates/jiter/src/serde.rs:1-5]()

## Public API Structure

The library exposes three primary parsing interfaces, each optimized for different use cases and performance requirements:

**Public API Architecture**
```mermaid
graph TD
    subgraph "Public API Interfaces"
        ["lib.rs Public Exports"] --> ["JsonValue"]
        ["lib.rs Public Exports"] --> ["Jiter"]
        ["lib.rs Public Exports"] --> ["PythonParse"]
        ["lib.rs Public Exports"] -- "feature: serde" --> ["JiterDeserializer"]
    end
    
    subgraph "Core Types"
        ["lib.rs Public Exports"] --> ["JiterError"]
        ["lib.rs Public Exports"] --> ["JsonError"]
        ["lib.rs Public Exports"] --> ["NumberAny"]
        ["lib.rs Public Exports"] --> ["Peek"]
    end
    
    subgraph "Python-Specific (Feature Gated)"
        ["lib.rs Public Exports"] --> ["LosslessFloat"]
        ["lib.rs Public Exports"] --> ["StringCache"]
    end
```

Sources: [crates/jiter/src/lib.rs:11-14](), [crates/jiter/src/serde.rs:170-178]()

### Core Module Organization

The library is organized into focused modules that handle specific aspects of JSON parsing:

**Module Architecture**
```mermaid
graph LR
    subgraph "Core Parsing Modules"
        ["parse.rs"] -- "Core Parsing Logic" --> ["Parser"]
        ["jiter.rs"] -- "Iterator API" --> ["Jiter"]
        ["value.rs"] -- "AST Representation" --> ["JsonValue"]
    end
    
    subgraph "Specialized Decoders"
        ["string_decoder.rs"] -- "Escape Handling" --> ["StringDecoder"]
        ["number_decoder.rs"] -- "Numeric Logic" --> ["NumberDecoder"]
    end
    
    subgraph "Integration Layers"
        ["python.rs"] -- "Python Object Mapping" --> ["PythonParse"]
        ["serde.rs"] -- "Serde Integration" --> ["JiterDeserializer"]
    end
    
    subgraph "Error Handling"
        ["errors.rs"] -- "Error Definitions" --> ["JsonError"]
    end
```

Sources: [crates/jiter/src/lib.rs:151-164](), [crates/jiter/src/serde.rs:170-171]()

### Serde Support

When the `serde` feature is enabled, `jiter` provides a `JiterDeserializer` that implements `serde::Deserializer`. This allows `jiter` to be used as a backend for `serde::Deserialize` types, offering zero-copy string deserialization for unescaped strings.

For details, see [Public API](#2.1).

Sources: [crates/jiter/src/serde.rs:1-7](), [crates/jiter/src/serde.rs:148-158]()

### Partial Mode Configuration

The library includes a `PartialMode` enum that controls handling of incomplete JSON data:

```rust
pub enum PartialMode {
    Off,           // Standard strict parsing
    On,            // Allow incomplete JSON
    TrailingStrings, // Allow trailing string data
}
```

This configuration enables flexible parsing scenarios where JSON data might be incomplete or contain trailing content.

Sources: [crates/jiter/src/lib.rs:182-212]()

## Development and Testing Configuration

The crate includes comprehensive testing and benchmarking infrastructure:

### Test Configuration
- **Python Integration Tests**: Require the `python` feature flag [crates/jiter/Cargo.toml:46-48]().
- **Serde Integration Tests**: Require the `serde` feature flag [crates/jiter/Cargo.toml:50-52]().
- **Benchmark Suites**: Both general (`main`) and Python-specific benchmarks [crates/jiter/Cargo.toml:54-61]().
- **Dev Dependencies**: Include `serde_json` for comparison testing and `codspeed-criterion-compat` for performance measurement [crates/jiter/Cargo.toml:31-41]().

### Linting Configuration
The crate enforces strict code quality through Clippy with pedantic-level linting, while allowing specific exceptions for performance-critical code patterns like `cast_precision_loss` and `inline_always`.

Sources: [crates/jiter/Cargo.toml:67-89]()

The core library provides a foundation for high-performance JSON parsing with flexible deployment options, supporting both standalone Rust applications and Python integration scenarios through its feature flag system.

---

# Page: Public API

# Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter/src/jiter.rs](crates/jiter/src/jiter.rs)
- [crates/jiter/src/lib.rs](crates/jiter/src/lib.rs)
- [crates/jiter/tests/main.rs](crates/jiter/tests/main.rs)

</details>



This document covers the three main parsing interfaces provided by the jiter core library: `JsonValue` for complete tree parsing, `Jiter` for streaming iteration, and `PythonParse` for Python object creation. These interfaces provide different approaches to JSON parsing depending on performance requirements and use cases.

For information about the internal parsing components and decoders, see [Parsing Components](#2.3). For details about error handling across all interfaces, see [Error Handling](#2.4).

## API Interface Overview

The jiter library exposes three distinct parsing approaches, each optimized for different use cases:

```mermaid
graph TB
    subgraph "JSON Input"
        JSON_BYTES["JSON Bytes"]
    end
    
    subgraph "Parsing Interfaces"
        JSONVALUE["JsonValue::parse()"]
        JITER["Jiter::new()"]
        PYTHONPARSE["PythonParse::parse()"]
    end
    
    subgraph "Output Types"
        TREE["JsonValue Tree<br/>Complete Structure"]
        STREAM["Streaming Access<br/>Low Memory"]
        PYTHON["Python Objects<br/>Native Integration"]
    end
    
    subgraph "Memory Strategy"
        ARC_COW["Arc + Cow<br/>Shared References"]
        TAPE["Tape Buffer<br/>String Storage"]
        PYCACHE["PyStringCache<br/>Python Optimization"]
    end
    
    JSON_BYTES --> JSONVALUE
    JSON_BYTES --> JITER
    JSON_BYTES --> PYTHONPARSE
    
    JSONVALUE --> TREE
    JITER --> STREAM
    PYTHONPARSE --> PYTHON
    
    TREE --> ARC_COW
    STREAM --> TAPE
    PYTHON --> PYCACHE
```

Sources: [crates/jiter/src/lib.rs:11-14](), [crates/jiter/src/jiter.rs:39-47](), [crates/jiter/src/value.rs:30-45]()

## JsonValue API

The `JsonValue` enum provides a complete tree representation of JSON data with automatic memory management through `Arc` and `Cow` types. This interface is ideal when you need random access to the entire JSON structure.

### Core JsonValue Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `JsonValue::parse(bytes, allow_inf_nan)` | Parse complete JSON to tree | `Result<JsonValue, JsonError>` |
| `JsonValue::parse_owned(bytes, allow_inf_nan, partial_mode)` | Parse with owned string data | `Result<JsonValue<'static>, JsonError>` |
| `JsonValue::parse_with_config(bytes, allow_inf_nan, partial_mode)` | Parse with configuration options | `Result<JsonValue, JsonError>` |

### JsonValue Variants

```mermaid
graph LR
    JSONVALUE["JsonValue&lt;'j&gt;"]
    
    JSONVALUE --> NULL["Null"]
    JSONVALUE --> BOOL["Bool(bool)"]
    JSONVALUE --> INT["Int(i64)"]
    JSONVALUE --> BIGINT["BigInt(BigInt)"]
    JSONVALUE --> FLOAT["Float(f64)"]
    JSONVALUE --> STR["Str(Cow&lt;'j, str&gt;)"]
    JSONVALUE --> ARRAY["Array(Arc&lt;JsonArray&lt;'j&gt;&gt;)"]
    JSONVALUE --> OBJECT["Object(Arc&lt;JsonObject&lt;'j&gt;&gt;)"]
    
    ARRAY --> VEC["Vec&lt;JsonValue&lt;'j&gt;&gt;"]
    OBJECT --> PAIRS["Vec&lt;(Cow&lt;'j, str&gt;, JsonValue&lt;'j&gt;)&gt;"]
```

### JsonValue Usage Example

```rust
// Basic parsing
let json_data = r#"{"name": "John", "age": 43}"#;
let value = JsonValue::parse(json_data.as_bytes(), false).unwrap();

// Pattern matching on variants
match value {
    JsonValue::Object(obj) => {
        // obj is Arc<Vec<(Cow<str>, JsonValue)>>
        for (key, val) in obj.iter() {
            println!("{}: {:?}", key, val);
        }
    }
    _ => println!("Not an object"),
}
```

Sources: [crates/jiter/src/lib.rs:20-35](), [crates/jiter/src/value.rs:12-28](), [crates/jiter/src/value.rs:30-45]()

## Jiter API

The `Jiter` struct provides a streaming iterator interface that parses JSON incrementally with minimal memory allocation. This approach is optimal for processing large JSON documents or when memory usage is constrained.

### Core Jiter Methods

| Category | Methods | Purpose |
|----------|---------|---------|
| **Initialization** | `Jiter::new(bytes)` | Create new iterator |
| **Configuration** | `with_allow_inf_nan()`, `with_allow_partial_strings()` | Configure parsing options |
| **Type Detection** | `peek()` | Look ahead at next token type |
| **Value Extraction** | `next_str()`, `next_int()`, `next_float()`, `next_bool()`, `next_null()` | Extract typed values |
| **Collection Navigation** | `next_object()`, `next_array()`, `next_key()`, `array_step()` | Navigate structures |
| **Known Type Access** | `known_str()`, `known_bool()`, `known_number()` | Extract when type is known |
| **Control** | `finish()`, `next_skip()` | Validate completion, skip values |

### Jiter State Flow

```mermaid
stateDiagram-v2
    [*] --> Created: "Jiter::new()"
    Created --> Peeking: "peek()"
    Peeking --> ValueExtr: "next_*()"
    Peeking --> ObjectStart: "next_object()"
    Peeking --> ArrayStart: "next_array()"
    
    ValueExtr --> Finished: "finish()"
    ValueExtr --> Peeking: "continue parsing"
    
    ObjectStart --> KeyReading: "Some(key)"
    ObjectStart --> Finished: "None (empty)"
    KeyReading --> ValueExtr: "read value"
    KeyReading --> NextKey: "next_key()"
    NextKey --> KeyReading: "Some(key)"
    NextKey --> Finished: "None"
    
    ArrayStart --> ElementReading: "Some(peek)"
    ArrayStart --> Finished: "None (empty)"
    ElementReading --> ValueExtr: "read element"
    ElementReading --> ArrayStep: "array_step()"
    ArrayStep --> ElementReading: "Some(peek)"
    ArrayStep --> Finished: "None"
    
    Finished --> [*]
```

### Jiter Usage Example

```rust
let mut jiter = Jiter::new(json_data.as_bytes());

// Navigate to object
if let Some(first_key) = jiter.next_object()? {
    println!("First key: {}", first_key);
    let value = jiter.next_str()?;
    println!("Value: {}", value);
    
    // Continue with remaining keys
    while let Some(key) = jiter.next_key()? {
        // Use peek() to determine value type
        match jiter.peek()? {
            Peek::String => println!("{}: {}", key, jiter.known_str()?),
            Peek::True | Peek::False => println!("{}: {}", key, jiter.known_bool(Peek::True)?),
            _ => jiter.next_skip()?, // Skip unknown types
        }
    }
}

jiter.finish()?; // Validate no trailing content
```

Sources: [crates/jiter/src/lib.rs:58-88](), [crates/jiter/src/jiter.rs:33-250](), [crates/jiter/tests/main.rs:17-74]()

## PythonParse API

The `PythonParse` interface (available with the `python` feature) creates native Python objects directly from JSON, with optimizations for Python's object model including string caching and efficient number handling.

### PythonParse Configuration

```mermaid
graph TB
    PYTHONPARSE["PythonParse::parse()"]
    
    subgraph "Configuration Options"
        CACHE["StringCacheMode<br/>Keys, All, None"]
        FLOAT["FloatMode<br/>Float, LosslessFloat"]
        PARTIAL["PartialMode<br/>Off, On, TrailingStrings"]
        DUPES["catch_duplicate_keys<br/>bool"]
    end
    
    subgraph "Python Optimizations"
        PYCACHE["PyStringCache<br/>16k LRU Cache"]
        ASCII["ASCII Fast Path<br/>pystring_ascii_new"]
        LOSSLESS["LosslessFloat<br/>Precision Preservation"]
    end
    
    PYTHONPARSE --> CACHE
    PYTHONPARSE --> FLOAT
    PYTHONPARSE --> PARTIAL
    PYTHONPARSE --> DUPES
    
    CACHE --> PYCACHE
    FLOAT --> LOSSLESS
    CACHE --> ASCII
```

### PythonParse Usage

The `PythonParse` trait provides methods for converting JSON directly to Python objects. It uses a `Tape` to handle string decoding efficiently during the transition from raw bytes to Python strings.

Sources: [crates/jiter/src/lib.rs:11-15](), [crates/jiter/src/jiter.rs:15-18]()

## Common Types and Enums

### Peek Enum

The `Peek` enum provides type lookahead for the `Jiter` interface. It is derived from the first significant byte of a JSON value:

| Variant | JSON Type | Usage |
|---------|-----------|-------|
| `Peek::True`, `Peek::False` | Boolean literals | `known_bool(peek)` |
| `Peek::Null` | Null literal | `known_null()` |
| `Peek::String` | String literal | `known_str()` |
| `Peek::Array` | Array start `[` | `known_array()` |
| `Peek::Object` | Object start `{` | `known_object()` |
| `Peek::Infinity`, `Peek::NaN` | Special floats | `known_float(peek)` |

### Number Types

```mermaid
graph TB
    NUMBERANY["NumberAny"]
    NUMBERINT["NumberInt"]
    
    NUMBERANY --> INT_VARIANT["Int(NumberInt)"]
    NUMBERANY --> FLOAT_VARIANT["Float(f64)"]
    
    INT_VARIANT --> NUMBERINT
    NUMBERINT --> I64["Int(i64)"]
    NUMBERINT --> BIGINT["BigInt(BigInt)"]
    
    subgraph "Conversion Traits"
        TRYFROM["TryFrom&lt;&amp;[u8]&gt;<br/>for NumberInt"]
        INTO["Into&lt;f64&gt;<br/>for NumberAny"]
    end
    
    NUMBERINT --> TRYFROM
    NUMBERANY --> INTO
```

Sources: [crates/jiter/src/jiter.rs:130-173](), [crates/jiter/src/number_decoder.rs:1-20](), [crates/jiter/tests/main.rs:76-92]()

## Configuration Options

### PartialMode

The `PartialMode` enum controls handling of incomplete JSON, useful for streaming or LLM completion scenarios:

| Mode | Behavior |
|------|----------|
| `PartialMode::Off` | Strict parsing, requires complete JSON |
| `PartialMode::On` | Allow incomplete arrays/objects |
| `PartialMode::TrailingStrings` | Allow incomplete strings at end |

### Allow Special Values

Both `JsonValue` and `Jiter` support configuration for non-standard JSON values:

- `allow_inf_nan`: Accept `NaN`, `Infinity`, and `-Infinity` literals.
- `with_allow_inf_nan()`: Builder method to enable special float values on a `Jiter` instance.

Sources: [crates/jiter/src/jiter.rs:49-57](), [crates/jiter/src/value.rs:35-45](), [crates/jiter/tests/main.rs:100-104]()

---

# Page: JSON Value System

# JSON Value System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter/src/value.rs](crates/jiter/src/value.rs)
- [crates/jiter/tests/main.rs](crates/jiter/tests/main.rs)

</details>



This document explains the `JsonValue` enum representation system in jiter, covering memory management strategies using `Arc` and `Cow`, and the conversion mechanisms to Python objects. The JSON Value System provides a complete in-memory representation of parsed JSON data with optimized memory usage and efficient Python integration.

For information about the streaming parsing interface, see [Public API](#2.1). For details about the underlying parsing components, see [Parsing Components](#2.3).

## JsonValue Enum Structure

The core of jiter's value system is the `JsonValue<'s>` enum, which represents all possible JSON value types with lifetime parameter `'s` for borrowing from the original input.

```mermaid
graph TD
    JsonValue["JsonValue&lt;'s&gt;"] --> Null["Null"]
    JsonValue --> Bool["Bool(bool)"]
    JsonValue --> Int["Int(i64)"]
    JsonValue --> BigInt["BigInt(BigInt)"]
    JsonValue --> Float["Float(f64)"]
    JsonValue --> Str["Str(Cow&lt;'s, str&gt;)"]
    JsonValue --> Array["Array(JsonArray&lt;'s&gt;)"]
    JsonValue --> Object["Object(JsonObject&lt;'s&gt;)"]
    
    Array --> ArcVec["Arc&lt;Vec&lt;JsonValue&lt;'s&gt;&gt;&gt;"]
    Object --> ArcTuples["Arc&lt;Vec&lt;(Cow&lt;'s, str&gt;, JsonValue&lt;'s&gt;)&gt;&gt;"]
    
    BigInt -.-> NumBigInt["num-bigint feature"]
```

**JsonValue Variants and Memory Layout**

The enum supports all JSON types with memory-efficient representations:

| Variant | Type | Memory Strategy |
|---------|------|-----------------|
| `Null` | Unit | Zero bytes |
| `Bool(bool)` | Boolean | 1 byte |
| `Int(i64)` | 64-bit integer | 8 bytes |
| `BigInt(BigInt)` | Arbitrary precision | Heap allocated (feature-gated) |
| `Float(f64)` | 64-bit float | 8 bytes |
| `Str(Cow<'s, str>)` | String | Borrowed or owned |
| `Array(JsonArray<'s>)` | Array | `Arc<Vec<JsonValue<'s>>>` |
| `Object(JsonObject<'s>)` | Object | `Arc<Vec<(Cow<'s, str>, JsonValue<'s>)>>` |

Sources: [crates/jiter/src/value.rs:16-26](), [crates/jiter/src/value.rs:29-34]()

## Memory Management Strategy

The JSON Value System employs a sophisticated memory management approach using `Arc` for shared ownership and `Cow` for efficient string handling.

```mermaid
graph LR
    subgraph "String Management"
        CowStr["Cow&lt;'s, str&gt;"] --> Borrowed["Borrowed(&'s str)"]
        CowStr --> Owned["Owned(String)"]
    end
    
    subgraph "Collection Management"
        JsonArray["JsonArray&lt;'s&gt;"] --> ArcVec["Arc&lt;Vec&lt;JsonValue&lt;'s&gt;&gt;&gt;"]
        JsonObject["JsonObject&lt;'s&gt;"] --> ArcTuples["Arc&lt;Vec&lt;(Cow&lt;'s, str&gt;, JsonValue&lt;'s&gt;)&gt;&gt;"]
    end
    
    subgraph "Lifetime Conversion"
        Borrowed --> ToStatic["into_static()"]
        ToStatic --> Owned
        ArcVec --> StaticArc["Arc&lt;Vec&lt;JsonValue&lt;'static&gt;&gt;&gt;"]
    end
```

**Memory Sharing and Optimization**

Arrays and objects use `Arc` for reference-counted sharing, enabling efficient cloning of large nested structures. Empty collections are optimized using static instances:

- `empty_array()` returns a shared static empty `Arc<Vec<JsonValue>>`
- `empty_object()` returns a shared static empty `Arc<Vec<(Cow<str>, JsonValue)>>`

The `into_static()` and `to_static()` methods convert borrowed values to owned variants, enabling storage beyond the lifetime of the original input data.

Sources: [crates/jiter/src/value.rs:123-130](), [crates/jiter/src/value.rs:132-140](), [crates/jiter/src/value.rs:143-159]()

## Python Object Conversion

When the `python` feature is enabled, `JsonValue` implements `IntoPyObject` for seamless conversion to Python objects.

```mermaid
graph TD
    subgraph "JsonValue to Python Conversion"
        JsonValueEnum["JsonValue&lt;'_&gt;"] --> PyConversion{"IntoPyObject&lt;'py&gt;"}
        
        PyConversion --> PyNone["py.None()"]
        PyConversion --> PyBool["bool.into_pyobject()"]
        PyConversion --> PyInt["i64.into_pyobject()"]
        PyConversion --> PyBigInt["BigInt.into_pyobject()"]
        PyConversion --> PyFloat["f64.into_pyobject()"]
        PyConversion --> PyStr["str.into_pyobject()"]
        PyConversion --> PyList["PyList::new()"]
        PyConversion --> PyDict["PyDict::new()"]
        
        PyList --> RecursiveArray["Recursive conversion"]
        PyDict --> RecursiveObject["dict.set_item(k, v)"]
    end
```

**Conversion Implementation**

The conversion process handles each JSON type appropriately:

- Primitive types (null, bool, int, float, string) convert directly to Python equivalents
- Arrays become Python lists with recursive element conversion
- Objects become Python dictionaries with key-value pair iteration
- BigInt support is conditionally compiled based on the `num-bigint` feature

The implementation provides both owned (`JsonValue`) and borrowed (`&JsonValue`) conversion paths for flexibility.

Sources: [crates/jiter/src/value.rs:36-62](), [crates/jiter/src/value.rs:64-90]()

## Parsing Implementation

The JSON Value System provides multiple parsing entry points with different memory management strategies.

```mermaid
graph TD
    subgraph "Parsing Entry Points"
        ParseBorrowed["JsonValue::parse()"] --> ParseWithConfig["parse_with_config()"]
        ParseOwned["JsonValue::parse_owned()"] --> TakeValueOwned["take_value_owned()"]
        ParseWithConfig --> TakeValueBorrowed["take_value_borrowed()"]
    end
    
    subgraph "Core Parsing Logic"
        TakeValueBorrowed --> TakeValue["take_value()"]
        TakeValueOwned --> TakeValue
        TakeValue --> PeekSwitch{"match peek"}
        
        PeekSwitch --> SimpleCases["True/False/Null/String/Number"]
        PeekSwitch --> ComplexCases["Array/Object"]
        ComplexCases --> TakeValueRecursive["take_value_recursive()"]
    end
    
    subgraph "Recursion Management"
        TakeValueRecursive --> RecursedValue["RecursedValue enum"]
        RecursedValue --> ArrayVariant["Array(Vec&lt;JsonValue&gt;)"]
        RecursedValue --> ObjectVariant["Object{partial, next_key}"]
        
        ArrayVariant --> RecursionStack["SmallVec&lt;[RecursedValue; 8]&gt;"]
        ObjectVariant --> RecursionStack
    end
```

**Parsing Flow**

The parsing system supports both borrowed and owned value creation:

1. **Borrowed Parsing**: `take_value_borrowed()` creates `JsonValue<'j>` with string references into the original input
2. **Owned Parsing**: `take_value_owned()` creates `JsonValue<'static>` with owned strings
3. **Recursive Handling**: Complex nested structures use `take_value_recursive()` with a stack-based approach

The `RecursedValue` enum manages parsing state for nested arrays and objects, avoiding recursive function calls to prevent stack overflow.

Sources: [crates/jiter/src/value.rs:95-120](), [crates/jiter/src/value.rs:181-198](), [crates/jiter/src/value.rs:200-217]()

## Performance Optimizations

The JSON Value System includes several performance optimizations for common cases and memory efficiency.

```mermaid
graph LR
    subgraph "Memory Optimizations"
        EmptyCollections["Empty Collections"] --> StaticInstances["OnceLock static instances"]
        SmallVec["SmallVec&lt;8&gt;"] --> StackAllocation["Stack-allocated recursion"]
    end
    
    subgraph "Parsing Optimizations"
        PartialMode["PartialMode"] --> TrailingData["Allow incomplete JSON"]
        RecursionLimit["recursion_limit: u8"] --> StackOverflowPrevention["Prevent stack overflow"]
        TakeValueSkip["take_value_skip()"] --> NoAllocation["Skip without allocation"]
    end
    
    subgraph "Specialized Decoders"
        StringDecoder["StringDecoder"] --> FullStrings["Complete string parsing"]
        StringDecoderRange["StringDecoderRange"] --> SkipStrings["Range-only parsing"]
        NumberRange["NumberRange"] --> SkipNumbers["Range-only number parsing"]
    end
```

**Key Optimizations**

1. **Static Empty Collections**: Shared instances for empty arrays and objects using `OnceLock`.
2. **Stack-Based Recursion**: Uses `SmallVec<[RecursedValue; 8]>` to avoid heap allocation for shallow nesting during value construction.
3. **Skip Parsing**: `take_value_skip()` validates JSON structure without allocating values.
4. **Partial Parsing**: Supports incomplete JSON input for streaming scenarios via `PartialMode`.
5. **Specialized Decoders**: Range-only decoders for validation without string construction.

Sources: [crates/jiter/src/value.rs:132-140](), [crates/jiter/src/value.rs:9-12](), [crates/jiter/src/value.rs:187-188]()

---

# Page: Parsing Components

# Parsing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter/src/number_decoder.rs](crates/jiter/src/number_decoder.rs)
- [crates/jiter/src/parse.rs](crates/jiter/src/parse.rs)
- [crates/jiter/src/simd_aarch64.rs](crates/jiter/src/simd_aarch64.rs)
- [crates/jiter/src/string_decoder.rs](crates/jiter/src/string_decoder.rs)

</details>



This section provides an overview of the core parsing logic and the various decoder components that handle different JSON elements within the `jiter` library. The parsing components form the foundation of all parsing interfaces and are responsible for efficiently processing JSON input into structured data.

For detailed information about string processing, see [String Decoding](#2.3.1). For number parsing specifics, see [Number Decoding](#2.3.2). For error handling mechanisms, see [Error Handling](#2.4).

## Core Parsing Architecture

The `jiter` parsing system is built around a modular architecture where specialized decoder components handle different JSON data types. The core `Parser` struct coordinates these decoders.

### Core Parsing Component Organization

```mermaid
graph TB
    subgraph "Input Layer"
        JSON_BYTES["&[u8] data"]
        ALLOW_PARTIAL["allow_partial: bool"]
        ALLOW_INF_NAN["allow_inf_nan: bool"]
    end
    
    subgraph "Core Parser Module [crates/jiter/src/parse.rs]"
        PARSER_STRUCT["Parser"]
        PEEK["Peek Enum"]
        PARSE_LOGIC["Parser::peek()<br/>Parser::array_step()<br/>Parser::object_step()"]
    end
    
    subgraph "Decoder Components"
        STRING_DEC["string_decoder.rs<br/>AbstractStringDecoder"]
        NUMBER_DEC["number_decoder.rs<br/>AbstractNumberDecoder"]
        SIMD_AARCH64["simd_aarch64.rs<br/>AArch64 Optimizations"]
    end
    
    subgraph "Decoder Logic"
        STR_DECODE["StringDecoder::decode()"]
        NUM_DECODE["NumberAny::decode()<br/>NumberInt::decode()"]
    end
    
    JSON_BYTES --> PARSER_STRUCT
    ALLOW_PARTIAL --> STR_DECODE
    ALLOW_INF_NAN --> NUM_DECODE
    
    PARSER_STRUCT --> PEEK
    PARSER_STRUCT --> PARSE_LOGIC
    
    PARSE_LOGIC --> STR_DECODE
    PARSE_LOGIC --> NUM_DECODE
    
    STR_DECODE --> STRING_DEC
    NUM_DECODE --> NUMBER_DEC
    
    STRING_DEC --> SIMD_AARCH64
    NUMBER_DEC --> SIMD_AARCH64
```

Sources: [crates/jiter/src/parse.rs:61-70](), [crates/jiter/src/string_decoder.rs:11-23](), [crates/jiter/src/number_decoder.rs:14-16](), [crates/jiter/src/simd_aarch64.rs:75-104]()

## Peek System and Type Detection

The `Peek` mechanism provides lookahead functionality that allows the `Parser` to determine the type of the next JSON element without consuming it. This is fundamental to the streaming parser interface and enables efficient type-specific processing.

### Peek Token Types

| Peek Variant | Byte Value | Usage |
|--------------|------------|-------|
| `Peek::Null` | `b'n'` | Null value parsing |
| `Peek::True` | `b't'` | Boolean `true` parsing |
| `Peek::False` | `b'f'` | Boolean `false` parsing |
| `Peek::String` | `b'"'` | String decoder routing |
| `Peek::Array` | `b'['` | Array parsing |
| `Peek::Object` | `b'{'` | Object parsing |
| `Peek::Minus` | `b'-'` | Negative number parsing |
| `Peek::Infinity` | `b'I'` | Non-finite number handling |
| `Peek::NaN` | `b'N'` | Non-finite number handling |

Sources: [crates/jiter/src/parse.rs:12-22](), [crates/jiter/src/parse.rs:46-48](), [crates/jiter/src/parse.rs:81-87]()

## Decoder Component Responsibilities

Each decoder component within the parsing system has specific responsibilities for handling different aspects of JSON processing.

### String Decoder Capabilities
The `StringDecoder` [crates/jiter/src/string_decoder.rs:25]() handles:
- **Output Management**: Uses `StringOutput` to return either a slice of the original data (`Data`) or a modified string on the `Tape` [crates/jiter/src/string_decoder.rs:28-34]().
- **Escape Processing**: Handles backslashes and unicode escapes via `decode_to_tape` [crates/jiter/src/string_decoder.rs:135-142]().
- **SIMD Acceleration**: Utilizes AArch64 SIMD for chunked decoding [crates/jiter/src/string_decoder.rs:207-210]().

### Number Decoder Capabilities
The `AbstractNumberDecoder` [crates/jiter/src/number_decoder.rs:14]() supports:
- **Integer Parsing**: Handled by `NumberInt`, with support for `i64` or `BigInt` [crates/jiter/src/number_decoder.rs:21-25]().
- **Floating Point**: Handled by `NumberFloat` using the `lexical-parse-float` crate [crates/jiter/src/number_decoder.rs:69-106]().
- **Flexible Decoding**: `NumberAny` can decode into either Int or Float dynamically [crates/jiter/src/number_decoder.rs:134-137]().

### Decoder Implementation Bridge

```mermaid
graph LR
    subgraph "Trait Definitions"
        ASD["AbstractStringDecoder"]
        AND["AbstractNumberDecoder"]
    end
    
    subgraph "Concrete Implementations"
        SD["StringDecoder"]
        NI["NumberInt"]
        NF["NumberFloat"]
        NA["NumberAny"]
    end
    
    subgraph "SIMD Paths [simd_aarch64.rs]"
        SIMD_STR["decode_string_chunk"]
        SIMD_INT["decode_int_chunk"]
    end
    
    ASD --- SD
    AND --- NI
    AND --- NF
    AND --- NA
    
    SD --> SIMD_STR
    NI --> SIMD_INT
```

Sources: [crates/jiter/src/string_decoder.rs:109-114](), [crates/jiter/src/number_decoder.rs:58-66](), [crates/jiter/src/number_decoder.rs:155-169](), [crates/jiter/src/simd_aarch64.rs:75-76]()

## Memory Management: The Tape

A key optimization in `jiter` is the `Tape` [crates/jiter/src/string_decoder.rs:6](). It is a reusable `Vec<u8>` buffer used by the `StringDecoder` to store decoded strings that contain escape sequences. If a string is "plain" (no escapes), the decoder can often return a reference to the original input data (`StringOutputType::Data`) instead of copying to the tape [crates/jiter/src/string_decoder.rs:124-127]().

Sources: [crates/jiter/src/string_decoder.rs:6-23](), [crates/jiter/src/string_decoder.rs:143-147]()

---

# Page: String Decoding

# String Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter/src/simd_aarch64.rs](crates/jiter/src/simd_aarch64.rs)
- [crates/jiter/src/string_decoder.rs](crates/jiter/src/string_decoder.rs)

</details>



This document covers the string parsing and decoding system within jiter's core parsing components. It details how JSON strings are processed, including escape sequence handling, UTF-8 validation, and SIMD optimizations for high-performance parsing.

For information about the broader parsing system architecture, see [Parsing Components](#2.3). For number parsing specifics, see [Number Decoding](#2.3.2).

## Architecture Overview

The string decoding system is built around the `AbstractStringDecoder` trait which provides a flexible interface for different string parsing strategies. The system uses a "tape" buffer approach to handle escape sequences efficiently while optimizing for the common case of escape-free strings.

### String Decoder Architecture

```mermaid
graph TB
    subgraph "String Decoder Interface"
        ASD["AbstractStringDecoder<'t, 'j>"]
        ASD --> SD["StringDecoder"]
        ASD --> SDR["StringDecoderRange"]
    end
    
    subgraph "Output Types"
        SO["StringOutput<'t, 'j>"]
        SO --> SOT_Tape["StringOutputType::Tape(&str)"]
        SO --> SOT_Data["StringOutputType::Data(&str)"]
        Range["Range<usize>"]
    end
    
    subgraph "Processing Components"
        SC["StringChunk"]
        SC --> SC_End["StringEnd"]
        SC --> SC_Backslash["Backslash"]
        
        Tape["Tape (Vec<u8>)"]
        
        DC["decode_chunk()"]
        DT["decode_to_tape()"]
        PE["parse_escape()"]
    end
    
    subgraph "Optimization Layer"
        SIMD["SIMD (AArch64)"]
        Fallback["Fallback Implementation"]
        ASCII["ASCII Fast Path"]
    end
    
    SD --> SO
    SDR --> Range
    
    SD --> DC
    SD --> DT
    DT --> Tape
    DT --> PE
    
    DC --> SIMD
    DC --> Fallback
    DC --> SC
    
    SO --> ASCII
    
    style ASD fill:#e1f5fe
    style SD fill:#f3e5f5
    style SO fill:#e8f5e8
    style SIMD fill:#fff3e0
```

**Sources:** [crates/jiter/src/string_decoder.rs:11-23](), [crates/jiter/src/string_decoder.rs:25-25](), [crates/jiter/src/string_decoder.rs:411-411]()

## Core Components

### AbstractStringDecoder Trait

The `AbstractStringDecoder` trait defines the interface for string parsing with lifetime parameters `'t` (tape lifetime) and `'j` (JSON data lifetime). The tape must be a reusable buffer to minimize allocations.

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `decode` | `data: &'j [u8]`, `index: usize`, `tape: &'t mut Tape`, `allow_partial: bool` | `JsonResult<(Self::Output, usize)>` | Parse string starting at index |

**Sources:** [crates/jiter/src/string_decoder.rs:11-23]()

### StringOutput System

The `StringOutput` type provides memory-efficient string representation through a safety boundary that tracks ASCII-only status. This invariant allows the parser to skip expensive UTF-8 validation when the string is known to be ASCII.

```mermaid
graph LR
    subgraph "StringOutput Safety Boundary"
        SO["StringOutput<'t, 'j>"]
        SO --> SOT["StringOutputType<'t, 'j>"]
        SO --> ASCII_FLAG["ascii_only: bool"]
    end
    
    subgraph "Output Variants"
        SOT --> Tape_Ref["Tape(&'t str)"]
        SOT --> Data_Ref["Data(&'j str)"]
    end
    
    subgraph "Conversions"
        SO --> String_Conv["String"]
        SO --> Cow_Conv["Cow<'j, str>"]
    end
    
    subgraph "Safety Constructors"
        Tape_Unsafe["unsafe fn tape(data, ascii_only)"]
        Data_Unsafe["unsafe fn data(data, ascii_only)"]
    end
    
    Tape_Unsafe --> SO
    Data_Unsafe --> SO
```

**Sources:** [crates/jiter/src/string_decoder.rs:38-107](), [crates/jiter/src/string_decoder.rs:28-34]()

## Processing Workflow

### String Parsing Flow

The string decoder follows a two-phase approach: a fast path for escape-free strings (borrowing directly from the source data) and a slow path for strings with escape sequences (copying to the `Tape`).

```mermaid
graph TD
    Start["decode(data, index, tape, allow_partial)"]
    Start --> StartIndex["start = index + 1"]
    
    StartIndex --> DecodeChunk["decode_chunk(data, start, true, allow_partial)"]
    
    DecodeChunk --> ChunkResult{StringChunk Result}
    
    ChunkResult --> StringEnd["StringChunk::StringEnd"]
    ChunkResult --> Backslash["StringChunk::Backslash"]
    
    StringEnd --> FastPath["Fast Path: to_str()"]
    FastPath --> DataOutput["StringOutput::data()"]
    
    Backslash --> SlowPath["Slow Path: decode_to_tape()"]
    SlowPath --> EscapeLoop["Escape Processing Loop"]
    EscapeLoop --> HandleEscape["Handle Escape Sequences"]
    HandleEscape --> TapeOutput["StringOutput::tape()"]
    
    subgraph "Escape Processing"
        HandleEscape --> SimpleEscape["Simple: \\n, \\t, \\r, etc."]
        HandleEscape --> UnicodeEscape["Unicode: \\uXXXX"]
        UnicodeEscape --> ParseU4["parse_u4()"]
        UnicodeEscape --> SurrogatePair["Surrogate Pair Handling"]
    end
```

**Sources:** [crates/jiter/src/string_decoder.rs:115-133](), [crates/jiter/src/string_decoder.rs:135-196]()

### Escape Sequence Handling

The decoder supports all standard JSON escape sequences. When a backslash is encountered, the `decode_to_tape` function switches to copying data into the provided `Tape` buffer and processing escapes.

| Escape | Byte | Decoded |
|--------|------|---------|
| `\"` | `b'"'` | `"` |
| `\\` | `b'\\'` | `\` |
| `\/` | `b'/'` | `/` |
| `\b` | `b'b'` | `\x08` |
| `\f` | `b'f'` | `\x0C` |
| `\n` | `b'n'` | `\n` |
| `\r` | `b'r'` | `\r` |
| `\t` | `b't'` | `\t` |
| `\uXXXX` | `b'u'` | Unicode character via `parse_escape` |

**Sources:** [crates/jiter/src/string_decoder.rs:149-172](), [crates/jiter/src/string_decoder.rs:358-406]()

## SIMD Optimizations

### AArch64 SIMD Implementation

On AArch64 platforms, string parsing leverages NEON SIMD instructions to process 16 bytes at a time. The implementation checks for quotes (end of string), backslashes (escape start), control characters (invalid), and non-ASCII bytes.

```mermaid
graph TB
    subgraph "decode_string_chunk() Flow"
        Input["data, index, ascii_only, allow_partial"]
        Input --> LoadChunk["Load 16-byte SIMD chunk"]
        
        LoadChunk --> MaskCalc["string_ascii_mask()"]
        MaskCalc --> MaskCheck{All ASCII?}
        
        MaskCheck -->|Yes| Continue["index += 16, continue"]
        MaskCheck -->|No| ArrayDecode["StringChunk::decode_array()"]
        
        ArrayDecode --> Result{Result}
        Result -->|Some| Return["Return result"]
        Result -->|None| SetNonASCII["ascii_only = false"]
        
        Continue --> LoadChunk
        SetNonASCII --> LoadChunk
        
        subgraph "SIMD Mask Operations"
            MaskCalc --> Quote["simd_eq_16(byte_vec, QUOTE_16)"]
            MaskCalc --> Backslash["simd_eq_16(byte_vec, BACKSLASH_16)"]
            MaskCalc --> Control["simd_lt_16(byte_vec, CONTROL_16)"]
            MaskCalc --> NonASCII["simd_gt_16(byte_vec, ASCII_MAX_16)"]
        end
    end
    
    subgraph "Fallback"
        NoChunk["No 16-byte chunk available"]
        NoChunk --> Fallback["StringChunk::decode_fallback()"]
    end
    
    LoadChunk --> NoChunk
```

**Sources:** [crates/jiter/src/simd_aarch64.rs:194-221](), [crates/jiter/src/simd_aarch64.rs:223-239](), [crates/jiter/src/string_decoder.rs:207-215]()

### Character Classification

The system uses lookup tables for efficient character classification when SIMD is not available or when processing the remainder of a string.

```mermaid
graph LR
    subgraph "Classification Tables"
        JSON_ASCII["JSON_ASCII[256]"]
        CHAR_TYPE["CHAR_TYPE[256]"]
    end
    
    subgraph "JSON_ASCII Values"
        JSON_ASCII --> CT_False["Control Chars: false"]
        JSON_ASCII --> QU_False["Quote: false"]
        JSON_ASCII --> BS_False["Backslash: false"]
        JSON_ASCII --> Simple_True["Simple ASCII: true"]
        JSON_ASCII --> HI_False["High Bytes: false"]
    end
    
    subgraph "CHAR_TYPE Values"
        CHAR_TYPE --> CT_Control["ControlChar"]
        CHAR_TYPE --> CT_Quote["Quote"]
        CHAR_TYPE --> CT_Backslash["Backslash"]
        CHAR_TYPE --> CT_Other["Other"]
    end
    
    ByteInput["Input Byte"] --> JSON_ASCII
    ByteInput --> CHAR_TYPE
```

**Sources:** [crates/jiter/src/string_decoder.rs:281-306](), [crates/jiter/src/string_decoder.rs:321-345]()

## StringDecoderRange

`StringDecoderRange` is a specialized implementation used when the actual string content isn't needed immediately, but the string must be validated and its boundaries identified. It returns a `Range<usize>` pointing into the original JSON data.

```mermaid
graph TD
    SDR["StringDecoderRange::decode()"]
    SDR --> SkipQuote["index += 1, start = index"]
    
    SkipQuote --> ChunkLoop["decode_chunk() loop"]
    ChunkLoop --> ChunkType{StringChunk}
    
    ChunkType -->|StringEnd| ReturnRange["Return start..index range"]
    ChunkType -->|Backslash| HandleEscape["Handle escape validation"]
    
    HandleEscape --> ValidateEscape["Validate escape sequence"]
    ValidateEscape --> NextChunk["Continue to next chunk"]
    NextChunk --> ChunkLoop
```

**Sources:** [crates/jiter/src/string_decoder.rs:411-453]()

## Error Handling

The string decoder provides detailed error types and locations for malformed JSON strings.

| Error Type | Condition | Location |
|------------|-----------|----------|
| `ControlCharacterWhileParsingString` | Control char (< 0x20) | Current index |
| `EofWhileParsingString` | Unexpected end of input | Data length or current index |
| `InvalidEscape` | Invalid escape sequence | Escape character index |
| `InvalidUnicodeCodePoint` | Invalid UTF-8 sequence | UTF-8 error position + 1 |
| `LoneLeadingSurrogateInHexEscape` | Malformed surrogate pair | Unicode escape index |
| `UnexpectedEndOfHexEscape` | Incomplete `\uXXXX` | Incomplete position |

**Sources:** [crates/jiter/src/string_decoder.rs:235-235](), [crates/jiter/src/string_decoder.rs:246-246](), [crates/jiter/src/string_decoder.rs:353-353](), [crates/jiter/src/string_decoder.rs:361-380]()

---

# Page: Number Decoding

# Number Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter/src/number_decoder.rs](crates/jiter/src/number_decoder.rs)
- [crates/jiter/tests/main.rs](crates/jiter/tests/main.rs)

</details>



The number decoding subsystem handles parsing of all numeric values in JSON input, including integers, floating-point numbers, and support for arbitrary-precision integers via `BigInt`. It also manages special values like `NaN` and `Infinity` when configured to do so.

For string parsing functionality, see [String Decoding](2.3.1). For overall parsing architecture, see [Parsing Components](2.3).

## Architecture Overview

The number decoding system is built around the `AbstractNumberDecoder` trait, which provides a common interface for different number parsing strategies.

```mermaid
graph TD
    subgraph "Number Decoder Trait System"
        ABD["AbstractNumberDecoder<br/>trait"]
        ABD --> NI["NumberInt<br/>decoder"]
        ABD --> NF["NumberFloat<br/>decoder"]
        ABD --> NA["NumberAny<br/>decoder"]
        ABD --> NR["NumberRange<br/>decoder"]
    end
    
    subgraph "Number Type Representations"
        NI --> NINT["NumberInt enum<br/>Int(i64) | BigInt(BigInt)"]
        NF --> F64["NumberFloat struct<br/>(f64)"]
        NA --> NANY["NumberAny enum<br/>Int(NumberInt) | Float(f64)"]
        NR --> RANGE["NumberRange struct<br/>range + is_int flag"]
    end
    
    subgraph "Core Parsing Logic"
        INTPARSE["IntParse enum<br/>Int | Float | FloatInf | FloatNaN"]
        INTCHUNK["IntChunk enum<br/>Ongoing | Done | Float"]
        INTPARSE --> INTCHUNK
    end
    
    subgraph "Architecture-Specific Optimizations"
        INTCHUNK --> SIMD["simd_aarch64<br/>decode_int_chunk"]
        INTCHUNK --> FALLBACK["decode_int_chunk_fallback<br/>portable implementation"]
    end
    
    subgraph "External Dependencies"
        LEXICAL["lexical_parse_float<br/>f64 parsing"]
        BIGINT["num_bigint::BigInt<br/>large integer support"]
    end
    
    NF --> LEXICAL
    NINT --> BIGINT
```

**Sources:** [crates/jiter/src/number_decoder.rs:14-16](), [crates/jiter/src/number_decoder.rs:21-25](), [crates/jiter/src/number_decoder.rs:69-69](), [crates/jiter/src/number_decoder.rs:134-137](), [crates/jiter/src/number_decoder.rs:10-10]()

## Number Type Representations

The system defines several types to represent parsed numbers, ensuring that integers are preserved without precision loss unless converted to floats.

### NumberInt
Represents a JSON integer. It can be a standard 64-bit signed integer or a `BigInt` if the value exceeds `i64` bounds and the `num-bigint` feature is enabled.
[crates/jiter/src/number_decoder.rs:21-25]()

### NumberFloat
A simple wrapper around `f64`.
[crates/jiter/src/number_decoder.rs:69-69]()

### NumberAny
A unified enum used when the specific numeric type (integer vs float) is not known upfront.
[crates/jiter/src/number_decoder.rs:134-137]()

### IntParse and IntChunk
Internal enums used during the parsing state machine to signal whether the current sequence of bytes looks like a valid integer or if it has transitioned into a float (e.g., encountered `.` or `e`).
[crates/jiter/src/number_decoder.rs:302-306](), [crates/jiter/src/number_decoder.rs:181-187]()

## Parsing Process Flow

Number parsing starts by inspecting the first byte to determine the sign or if it's a special value (`N` for `NaN`, `I` for `Infinity`).

```mermaid
flowchart TD
    START["IntParse::parse(data, index, first)"] --> SIGN{{"Check first byte"}}
    
    SIGN -->|"'-'"| NEG["Set negative flag<br/>advance index"]
    SIGN -->|"'N'"| NAN["Return IntParse::FloatNaN"]
    SIGN -->|"'I'"| INF["Return IntParse::FloatInf"]
    SIGN -->|"digit"| POS["Set positive flag"]
    
    NEG --> DIGIT{{"Check first digit"}}
    POS --> DIGIT
    
    DIGIT -->|"'0'"| ZERO["Handle zero case<br/>check for '.', 'e', 'E'"]
    DIGIT -->|"'1'-'9'"| PARSE["Parse integer digits"]
    
    ZERO -->|"next is '.'"| FLOAT_MODE["Return IntParse::Float"]
    ZERO -->|"next is 'e'/'E'"| FLOAT_MODE
    ZERO -->|"next is digit"| ERROR["InvalidNumber error"]
    ZERO -->|"end or other"| INT_ZERO["Return IntParse::Int(0)"]
    
    PARSE --> CHUNK["IntChunk::parse_small<br/>decode_int_chunk_fallback"]
    
    CHUNK --> CHUNK_RESULT{{"IntChunk result"}}
    CHUNK_RESULT -->|"Done(value)"| INT_RESULT["Return IntParse::Int(value)"]
    CHUNK_RESULT -->|"Float"| FLOAT_MODE
    CHUNK_RESULT -->|"Ongoing(value)"| BIG_INT
    
    BIG_INT --> CHECK_FEATURE{{"num-bigint feature?"}}
    CHECK_FEATURE -->|"disabled"| NUMBER_ERROR["NumberOutOfRange error"]
    CHECK_FEATURE -->|"enabled"| BIG_LOOP["BigInt parsing loop<br/>IntChunk::parse_big"]
    
    BIG_LOOP --> BIG_RESULT{{"BigInt chunk result"}}
    BIG_RESULT -->|"Ongoing"| BIG_CONTINUE["Accumulate in BigInt<br/>continue loop"]
    BIG_RESULT -->|"Done"| BIG_FINAL["Return BigInt result"]
    BIG_RESULT -->|"Float"| FLOAT_MODE
```

**Sources:** [crates/jiter/src/number_decoder.rs:189-300](), [crates/jiter/src/number_decoder.rs:308-327](), [crates/jiter/src/number_decoder.rs:333-349]()

## Performance Optimizations

Jiter employs chunked parsing for integers to minimize the number of multiplications and utilize SIMD where available.

### Integer Parsing Strategy
1.  **Small Integers**: Attempt to parse the first 1-18 digits into a `u64`. If the number ends, it is returned as `NumberInt::Int(i64)`. [crates/jiter/src/number_decoder.rs:243-250]()
2.  **Large Integers**: If the number continues beyond 18 digits, it switches to `BigInt` accumulation. [crates/jiter/src/number_decoder.rs:260-271]()
3.  **SIMD Acceleration**: On AArch64, `simd_aarch64::decode_int_chunk` is used to process 16 bytes at a time. Other platforms use `decode_int_chunk_fallback` which processes up to 18 bytes. [crates/jiter/src/number_decoder.rs:252-258]()

### Constants and Limits
- **MAX_DIGITS**: To prevent DOS attacks, Jiter limits integer parsing to 4300 characters. [crates/jiter/src/number_decoder.rs:312-312]()
- **POW_10**: A lookup table for powers of 10 is used to efficiently combine parsed chunks. [crates/jiter/src/number_decoder.rs:252-271]()

## Float Parsing and Special Values

If `IntParse` returns `Float`, the decoder switches to `NumberFloat::decode`, which utilizes the `lexical-parse-float` crate for high-performance, accurate IEEE-754 conversion.

### Special Value Handling
Jiter can be configured via `allow_inf_nan` to support non-standard JSON values:
- `NaN`: Handled by `consume_nan`. [crates/jiter/src/number_decoder.rs:480-491]()
- `Infinity` / `-Infinity`: Handled by `consume_inf_f64`. [crates/jiter/src/number_decoder.rs:192-199]()

If `allow_inf_nan` is `false` (default JSON spec), encountering these values results in a `JsonError`.

| Value | Representation | Result if `allow_inf_nan=true` | Result if `allow_inf_nan=false` |
| :--- | :--- | :--- | :--- |
| `NaN` | `f64::NAN` | Success | `ExpectedSomeValue` |
| `Infinity` | `f64::INFINITY` | Success | `ExpectedSomeValue` |
| `-Infinity` | `f64::NEG_INFINITY` | Success | `InvalidNumber` |

**Sources:** [crates/jiter/src/number_decoder.rs:85-129](), [crates/jiter/src/number_decoder.rs:182-190](), [crates/jiter/tests/main.rs:100-100]()

## Error Handling

The decoder validates JSON grammar strictly:
- **Leading Zeros**: `0123` is invalid. [crates/jiter/src/number_decoder.rs:205-207]()
- **Trailing Decimals**: `123.` is invalid. [crates/jiter/src/number_decoder.rs:106-117]()
- **Multiple Signs**: `--123` is invalid. [crates/jiter/src/number_decoder.rs:96-99]()

When an error occurs, Jiter provides the exact byte index, which is then mapped to a `LinePosition` (line and column) for user-friendly reporting. [crates/jiter/tests/main.rs:118-124]()

**Sources:** [crates/jiter/src/number_decoder.rs:12-12](), [crates/jiter/src/number_decoder.rs:493-542]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter/src/errors.rs](crates/jiter/src/errors.rs)
- [crates/jiter/tests/main.rs](crates/jiter/tests/main.rs)

</details>



This document covers the error handling system in the jiter core library, including error types, position tracking, and error propagation throughout the parsing components. The error system provides detailed feedback about JSON syntax issues and type mismatches during parsing operations.

For information about Python-specific error handling and conversion to Python exceptions, see [Python Integration](#3).

## Error Type System

The jiter library implements a dual-layer error system designed to handle both JSON syntax errors and iterator-specific type mismatches. The system maintains compatibility with `serde_json` error messages while adding extensions for streaming parser operations.

### JSON Syntax Errors

The `JsonErrorType` enum defines all possible JSON syntax violations, with most variants copied from `serde_json` to ensure consistent error messages across the ecosystem.

```mermaid
graph TD
    JsonErrorType["JsonErrorType"]
    
    subgraph "jiter-specific"
        FloatExpectingInt["FloatExpectingInt"]
        DuplicateKey["DuplicateKey(String)"]
        InternalError["InternalError(String)"]
    end
    
    subgraph "EOF Errors"
        EofWhileParsingList["EofWhileParsingList"]
        EofWhileParsingObject["EofWhileParsingObject"]
        EofWhileParsingString["EofWhileParsingString"]
        EofWhileParsingValue["EofWhileParsingValue"]
    end
    
    subgraph "Structural Errors"
        ExpectedColon["ExpectedColon"]
        ExpectedListCommaOrEnd["ExpectedListCommaOrEnd"]
        ExpectedObjectCommaOrEnd["ExpectedObjectCommaOrEnd"]
        ExpectedSomeIdent["ExpectedSomeIdent"]
        ExpectedSomeValue["ExpectedSomeValue"]
    end
    
    subgraph "Value Errors"
        InvalidEscape["InvalidEscape"]
        InvalidNumber["InvalidNumber"]
        NumberOutOfRange["NumberOutOfRange"]
        InvalidUnicodeCodePoint["InvalidUnicodeCodePoint"]
        ControlCharacterWhileParsingString["ControlCharacterWhileParsingString"]
    end
    
    subgraph "Format Errors"
        KeyMustBeAString["KeyMustBeAString"]
        LoneLeadingSurrogateInHexEscape["LoneLeadingSurrogateInHexEscape"]
        TrailingComma["TrailingComma"]
        TrailingCharacters["TrailingCharacters"]
        UnexpectedEndOfHexEscape["UnexpectedEndOfHexEscape"]
        RecursionLimitExceeded["RecursionLimitExceeded"]
    end
    
    JsonErrorType --> FloatExpectingInt
    JsonErrorType --> DuplicateKey
    JsonErrorType --> InternalError
    JsonErrorType --> EofWhileParsingList
    JsonErrorType --> EofWhileParsingObject
    JsonErrorType --> EofWhileParsingString
    JsonErrorType --> EofWhileParsingValue
    JsonErrorType --> ExpectedColon
    JsonErrorType --> ExpectedListCommaOrEnd
    JsonErrorType --> ExpectedObjectCommaOrEnd
    JsonErrorType --> ExpectedSomeIdent
    JsonErrorType --> ExpectedSomeValue
    JsonErrorType --> InvalidEscape
    JsonErrorType --> InvalidNumber
    JsonErrorType --> NumberOutOfRange
    JsonErrorType --> InvalidUnicodeCodePoint
    JsonErrorType --> ControlCharacterWhileParsingString
    JsonErrorType --> KeyMustBeAString
    JsonErrorType --> LoneLeadingSurrogateInHexEscape
    JsonErrorType --> TrailingComma
    JsonErrorType --> TrailingCharacters
    JsonErrorType --> UnexpectedEndOfHexEscape
    JsonErrorType --> RecursionLimitExceeded
```

**Sources:** [crates/jiter/src/errors.rs:1-79]()

### Iterator Error Types

The `JiterErrorType` enum extends the JSON error system with iterator-specific errors, particularly type mismatches that occur when using the streaming `Jiter` interface.

| Error Category | Type | Purpose |
|----------------|------|---------|
| JSON Syntax | `JsonError(JsonErrorType)` | Wraps all JSON syntax errors |
| Type Mismatch | `WrongType { expected: JsonType, actual: JsonType }` | Iterator type expectation failures |

The `JsonType` enum represents the seven fundamental JSON value types: `Null`, `Bool`, `Int`, `Float`, `String`, `Array`, and `Object`.

**Sources:** [crates/jiter/src/errors.rs:179-221]()

## Error Structures

### JsonError Structure

The `JsonError` struct combines an error type with position information and provides utilities for error reporting and partial parsing support.

```mermaid
graph LR
    JsonError["JsonError"]
    JsonErrorType_ref["JsonErrorType"]
    LinePosition_ref["LinePosition"]
    
    JsonError --> JsonErrorType_ref
    JsonError --> index["index: usize"]
    
    JsonError --> new["new(error_type, index)"]
    JsonError --> get_position["get_position(json_data) -> LinePosition"]
    JsonError --> description["description(json_data) -> String"]
    JsonError --> allowed_if_partial["allowed_if_partial() -> bool"]
    
    get_position --> LinePosition_ref
```

The `allowed_if_partial` method identifies errors that are acceptable in partial parsing mode, including EOF errors and expected comma/end scenarios.

**Sources:** [crates/jiter/src/errors.rs:116-158]()

### JiterError Structure

The `JiterError` struct serves as the primary error type for the streaming `Jiter` interface, with automatic conversion from `JsonError` instances.

```mermaid
graph LR
    JiterError["JiterError"]
    JiterErrorType_ref["JiterErrorType"]
    Jiter_ref["Jiter"]
    
    JiterError --> JiterErrorType_ref
    JiterError --> index_j["index: usize"]
    
    JiterError --> new_j["new(error_type, index)"]
    JiterError --> get_position_j["get_position(jiter) -> LinePosition"]
    JiterError --> description_j["description(jiter) -> String"]
    JiterError --> wrong_type["wrong_type(expected, actual, index)"]
    
    get_position_j --> Jiter_ref
    
    subgraph "Conversion"
        From_JsonError["From<JsonError>"]
        From_JsonError --> JiterError
    end
```

**Sources:** [crates/jiter/src/errors.rs:223-264]()

## Position Tracking

The `LinePosition` struct provides human-readable error locations by converting byte indices to line and column numbers. This is essential for debugging JSON syntax errors in large documents.

### LinePosition Implementation

```mermaid
graph TD
    LinePosition["LinePosition"]
    
    LinePosition --> line["line: usize"]
    LinePosition --> column["column: usize"]
    
    LinePosition --> new_lp["new(line, column)"]
    LinePosition --> find["find(json_data, index) -> LinePosition"]
    LinePosition --> short["short() -> String"]
    LinePosition --> display["Display: 'line X column Y'"]
    
    subgraph "Algorithm"
        find --> iterate["Iterate through bytes"]
        iterate --> count_newlines["Count newlines for line number"]
        count_newlines --> track_column["Track last line start for column"]
        track_column --> calculate["Calculate position at target index"]
    end
```

The `find` method implements a linear scan algorithm that tracks newline characters to determine line numbers and calculates column positions relative to the most recent line start.

**Sources:** [crates/jiter/src/errors.rs:266-313]()

## Error Creation and Conversion

### Error Creation Macros

The library provides convenient macros for error creation throughout the parsing codebase:

| Macro | Purpose | Returns |
|-------|---------|---------|
| `json_error!` | Create `JsonError` instance | `JsonError` |
| `json_err!` | Create `Result::Err` with `JsonError` | `Result<T, JsonError>` |

These macros standardize error creation and ensure consistent error handling patterns across parsing components.

**Sources:** [crates/jiter/src/errors.rs:160-175]()

### Error Flow Through Parsing System

```mermaid
graph TD
    subgraph "Parsing Components"
        StringDecoder["String Decoder"]
        NumberDecoder["Number Decoder"]
        StructuralParser["Structural Parser"]
    end
    
    subgraph "Error Creation"
        json_error_macro["json_error! macro"]
        json_err_macro["json_err! macro"]
    end
    
    subgraph "Error Types"
        JsonError_flow["JsonError"]
        JiterError_flow["JiterError"]
    end
    
    subgraph "Error Handling"
        LinePosition_flow["LinePosition"]
        ErrorDescription["Error Description"]
        PartialMode["Partial Mode Check"]
    end
    
    subgraph "Consumer Interfaces"
        JsonValue_API["JsonValue API"]
        Jiter_API["Jiter Iterator API"]
        Python_API["Python API"]
    end
    
    StringDecoder --> json_error_macro
    NumberDecoder --> json_error_macro
    StructuralParser --> json_error_macro
    
    json_error_macro --> JsonError_flow
    json_err_macro --> JsonError_flow
    
    JsonError_flow --> JiterError_flow
    JsonError_flow --> LinePosition_flow
    
    JiterError_flow --> LinePosition_flow
    LinePosition_flow --> ErrorDescription
    JsonError_flow --> PartialMode
    
    JsonError_flow --> JsonValue_API
    JiterError_flow --> Jiter_API
    JsonError_flow --> Python_API
    JiterError_flow --> Python_API
```

**Sources:** [crates/jiter/src/errors.rs:160-175](), [crates/jiter/src/errors.rs:257-264]()

## Configuration and Constants

The error system includes configuration constants and special handling for different parsing modes:

### Recursion Limits

The `DEFAULT_RECURSION_LIMIT` constant is set to 200 levels, preventing stack overflow attacks while allowing reasonable nesting depths for most JSON documents.

### Partial Parsing Support

Certain error types are considered acceptable when parsing incomplete JSON documents, enabling streaming and incremental parsing scenarios. The `allowed_if_partial` method identifies these recoverable error states:

- EOF while parsing lists, objects, strings, or values
- Expected comma or end tokens in collections

**Sources:** [crates/jiter/src/errors.rs:177](), [crates/jiter/src/errors.rs:139-149]()

## Integration with Parsing Components

The error handling system integrates with all major parsing components documented in [Parsing Components](#2.3), providing consistent error reporting across string decoding ([String Decoding](#2.3.1)), number parsing ([Number Decoding](#2.3.2)), and structural validation operations.

**Sources:** [crates/jiter/src/errors.rs:1-314]()

---

# Page: Python Integration

# Python Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter-python/pyproject.toml](crates/jiter-python/pyproject.toml)
- [crates/jiter/src/python.rs](crates/jiter/src/python.rs)

</details>



This page provides an overview of how jiter integrates with Python through pyo3 bindings and the `jiter-python` package. It covers the architecture, key components, and configuration system that enables high-performance JSON parsing from Python applications.

For details about the `jiter-python` crate configuration and build setup, see [Python Package](#3.1). For the Python API surface including `jiter.from_json`, see [Python API](#3.2). For Python-specific performance optimizations, see [Performance Optimizations](#3.3). For information on testing the Python integration, see [Python Testing](#3.4).

## Integration Architecture

The Python integration is built on a two-layer architecture where the core Rust parsing logic is exposed to Python through pyo3 FFI bindings. The integration uses compile-time generics to optimize for different configuration combinations while maintaining a simple Python API.

### Python Integration Flow

The following diagram illustrates how Python configuration parameters are mapped to the Rust `PythonParse` struct and eventually to specific generic parser implementations.

```mermaid
graph TD
    subgraph "Python Layer"
        PyApp["Python Application"] --> JiterPy["jiter.from_json()"]
        JiterPy --> PyConfig["Configuration Parameters"]
    end
    
    subgraph "Configuration Options"
        PyConfig --> CacheMode["cache_mode"]
        PyConfig --> FloatMode["float_mode"] 
        PyConfig --> PartialMode["partial_mode"]
        PyConfig --> DupeKeys["catch_duplicate_keys"]
        PyConfig --> InfNan["allow_inf_nan"]
    end
    
    subgraph "Rust Integration Layer"
        CacheMode --> PythonParse["PythonParse struct"]
        FloatMode --> PythonParse
        PartialMode --> PythonParse
        DupeKeys --> PythonParse
        InfNan --> PythonParse
    end
    
    subgraph "Generic Parser Selection"
        PythonParse --> ParserSelection["python_parse() method"]
        ParserSelection --> CacheTypes["StringCache types"]
        ParserSelection --> KeyTypes["KeyCheck types"]
        ParserSelection --> NumTypes["ParseNumber types"]
    end
    
    subgraph "pyo3 FFI Layer"
        CacheTypes --> PyO3["pyo3 Python Objects"]
        KeyTypes --> PyO3
        NumTypes --> PyO3
        PyO3 --> PyResult["PyObject Result"]
    end
    
    subgraph "Core Parser"
        PyO3 --> CoreParser["jiter::Parser"]
        CoreParser --> JsonData["JSON Bytes"]
    end
```

Sources: [crates/jiter/src/python.rs:19-77]()

### Code Entity Mapping

This diagram bridges the high-level configuration types to the specific Rust structs and Python types used during the parsing process.

```mermaid
graph LR
    subgraph "Python Configuration"
        PythonParse["PythonParse"] --> CacheMode["cache_mode: StringCacheMode"]
        PythonParse --> FloatMode["float_mode: FloatMode"]
        PythonParse --> PartialMode["partial_mode: PartialMode"]
        PythonParse --> CatchDupe["catch_duplicate_keys: bool"]
        PythonParse --> AllowInf["allow_inf_nan: bool"]
    end
    
    subgraph "Generic Type Parameters"
        StringCacheAll["StringCacheAll"] --> StringCache["StringCache"]
        StringCacheKeys["StringCacheKeys"] --> StringCache
        StringNoCache["StringNoCache"] --> StringCache
        
        DuplicateKeyCheck["DuplicateKeyCheck"] --> KeyCheck["KeyCheck"]
        NoopKeyCheck["NoopKeyCheck"] --> KeyCheck
        
        ParseNumberLossy["ParseNumberLossy"] --> ParseNumber["ParseNumber"]
        ParseNumberDecimal["ParseNumberDecimal"] --> ParseNumber
        ParseNumberLossless["ParseNumberLossless"] --> ParseNumber
    end
    
    subgraph "Core Parser Components"
        PythonParser["PythonParser<StringCache, KeyCheck, ParseNumber>"]
        Parser["Parser"]
        Tape["Tape"]
        
        PythonParser --> Parser
        PythonParser --> Tape
    end
    
    subgraph "Python Objects"
        PyObject["Bound<PyAny>"]
        PyDict["PyDict"]
        PyList["PyList"] 
        PyString["PyString"]
        PyBool["PyBool"]
        LosslessFloat["LosslessFloat"]
    end
    
    StringCache --> PyString
    KeyCheck --> PyDict
    ParseNumber --> PyObject
```

Sources: [crates/jiter/src/python.rs:84-96](), [crates/jiter/src/python.rs:123-171]()

## Core Components

### PythonParse Configuration

The `PythonParse` struct serves as the main configuration interface, containing all parsing options that can be set from Python. It determines which generic implementation of the `PythonParser` will be executed:

| Field | Type | Purpose |
|-------|------|---------|
| `allow_inf_nan` | `bool` | Whether to allow `Infinity` and `NaN` values [crates/jiter/src/python.rs:23-23]() |
| `cache_mode` | `StringCacheMode` | String caching strategy (`All`, `Keys`, `None`) [crates/jiter/src/python.rs:25-25]() |
| `partial_mode` | `PartialMode` | Handling of incomplete JSON (`Off`, `On`, `TrailingStrings`) [crates/jiter/src/python.rs:27-27]() |
| `catch_duplicate_keys` | `bool` | Whether to detect duplicate object keys [crates/jiter/src/python.rs:29-29]() |
| `float_mode` | `FloatMode` | Float representation (`Float`, `Decimal`, `LosslessFloat`) [crates/jiter/src/python.rs:32-32]() |

The configuration drives compile-time optimization through macro-based generic selection in the `python_parse` method [crates/jiter/src/python.rs:47-76]().

### Generic Parser Architecture

The system uses a three-dimensional generic type system to optimize parsing performance by avoiding runtime branching on configuration flags:

1. **String Caching**: `StringCacheAll`, `StringCacheKeys`, `StringNoCache` [crates/jiter/src/python.rs:71-75]()
2. **Key Validation**: `DuplicateKeyCheck`, `NoopKeyCheck` [crates/jiter/src/python.rs:60-67]()
3. **Number Parsing**: `ParseNumberLossy`, `ParseNumberDecimal`, `ParseNumberLossless` [crates/jiter/src/python.rs:60-67]()

This architecture allows the Rust compiler to generate optimized machine code for each specific combination of parsing requirements.

Sources: [crates/jiter/src/python.rs:84-96](), [crates/jiter/src/python.rs:48-75]()

### Python Object Creation

The `PythonParser` creates Python objects directly through pyo3 FFI calls:

- **Direct PyDict/PyList operations**: Uses `PyDict::new(py)` [crates/jiter/src/python.rs:162-162]() and `PyList::new(py, vec)` [crates/jiter/src/python.rs:157-157]().
- **SmallVec buffering**: Arrays use `SmallVec<[Bound<'_, PyAny>; 8]>` to minimize heap allocations during collection of elements [crates/jiter/src/python.rs:150-150]().
- **Value Dispatch**: The `py_take_value` method maps JSON tokens (like `Null`, `True`, `False`, `String`) to their Python equivalents [crates/jiter/src/python.rs:123-172]().

## Error Handling

Python integration includes mapping from Rust `JsonResult` to Python exceptions. The `map_json_error` function converts a `JsonError` into a Python `PyValueError` with a descriptive message including the position in the source JSON [crates/jiter/src/python.rs:79-82]().

Sources: [crates/jiter/src/python.rs:79-82](), [crates/jiter/src/python.rs:158-158]()

## Package Structure

The Python integration is delivered through the `jiter-python` crate, configured via `pyproject.toml` to use `maturin` as the build backend [crates/jiter-python/pyproject.toml:1-3](). It targets Python >= 3.9 and supports both CPython and GraalPy [crates/jiter-python/pyproject.toml:8-27]().

Sources: [crates/jiter-python/pyproject.toml:1-45]()

---

# Page: Python Package

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter-python/Cargo.toml](crates/jiter-python/Cargo.toml)
- [crates/jiter-python/pyproject.toml](crates/jiter-python/pyproject.toml)
- [crates/jiter-python/src/lib.rs](crates/jiter-python/src/lib.rs)

</details>



This document covers the `jiter-python` crate configuration, build setup, and package structure that enables Python users to access the high-performance jiter JSON parser. This includes the `pyproject.toml` and `Cargo.toml` configurations, `pyo3` integration, and the `maturin` build system that creates the Python extension module.

For details about the actual Python API functions and usage, see [Python API](#3.2). For Python-specific performance optimizations like string caching, see [Performance Optimizations](#3.3). For information about the underlying Rust parsing core, see [Core Library](#2).

## Package Configuration

The `jiter-python` crate serves as the bridge between the Rust core library and Python through `pyo3` bindings. The package is configured as both a C dynamic library for Python extension and a Rust library for internal use.

### Build System and Project Metadata

The package uses `maturin` as the build backend to bridge Rust and Python.

```mermaid
graph TD
    subgraph "Python Project: pyproject.toml"
        BUILD_SYS["build-system<br/>maturin"]
        PROJECT_META["project<br/>metadata"]
        MATURIN_CFG["tool.maturin<br/>configuration"]
    end
    
    subgraph "Metadata Details"
        NAME["name: jiter"]
        PYTHON_REQ["requires-python: >=3.9"]
        VERSION["dynamic: version"]
    end
    
    subgraph "Maturin Configuration"
        MOD_NAME["module-name: jiter"]
        BINDINGS["bindings: pyo3"]
    end
    
    BUILD_SYS --> PROJECT_META
    PROJECT_META --> NAME
    PROJECT_META --> PYTHON_REQ
    PROJECT_META --> VERSION
    PROJECT_META --> MATURIN_CFG
    MATURIN_CFG --> MOD_NAME
    MATURIN_CFG --> BINDINGS
```

**Sources:** [crates/jiter-python/pyproject.toml:1-45]()

### Crate Dependencies and Features

The package configuration defines the essential dependencies and feature flags needed for Python integration:

```mermaid
graph TD
    subgraph "jiter-python Crate: Cargo.toml"
        CARGO["Package Definition"]
        DEPS["Dependencies"]
        FEATURES["Features"]
        LIB_CONFIG["Library Configuration"]
    end
    
    subgraph "Dependencies"
        PYO3["pyo3<br/>Python FFI"]
        JITER_CORE["jiter<br/>Core Library"]
        BIGINT["num-bigint<br/>Feature"]
    end
    
    subgraph "Build Targets"
        CDYLIB["cdylib<br/>Python Extension"]
        RLIB["rlib<br/>Rust Library"]
    end
    
    CARGO --> DEPS
    CARGO --> FEATURES  
    CARGO --> LIB_CONFIG
    
    DEPS --> PYO3
    DEPS --> JITER_CORE
    PYO3 --> BIGINT
    JITER_CORE --> BIGINT
    
    LIB_CONFIG --> CDYLIB
    LIB_CONFIG --> RLIB
    
    FEATURES --> PYO3
```

**Package Dependencies and Features**

The crate depends on two main components with specific feature enablement:

| Dependency | Features | Purpose |
|------------|----------|---------|
| `pyo3` | `num-bigint` | Python FFI with big integer support |
| `jiter` | `python`, `num-bigint` | Core parser with Python integration |

**Sources:** [crates/jiter-python/Cargo.toml:13-15]()

### Library Configuration

The package is configured to build as both a C dynamic library for Python and a Rust library:

```mermaid
graph LR
    subgraph "Build Configuration"
        LIB_NAME["jiter_python"]
        CRATE_TYPES["Crate Types"]
    end
    
    subgraph "Output Artifacts"
        CDYLIB_OUT["cdylib<br/>Python Extension (.so/.pyd)"]
        RLIB_OUT["rlib<br/>Rust Library (.rlib)"]
    end
    
    LIB_NAME --> CRATE_TYPES
    CRATE_TYPES --> CDYLIB_OUT
    CRATE_TYPES --> RLIB_OUT
```

The dual crate type configuration enables both Python extension module creation and Rust library linking for testing and development scenarios.

**Sources:** [crates/jiter-python/Cargo.toml:21-23]()

## Python Module Implementation

The core logic for exposing jiter to Python is implemented in `src/lib.rs` using `pyo3`.

### Module Definition

The `jiter` Python module is defined using the `#[pymodule]` macro. It handles versioning and exposes the main parsing functions and classes.

```mermaid
graph TD
    subgraph "Rust Module: jiter_python"
        INIT["init_jiter_python<br/>#[pymodule_init]"]
        FROM_JSON_FN["from_json<br/>#[pyfunction]"]
        CACHE_CLEAR_FN["cache_clear<br/>#[pyfunction]"]
        CACHE_USAGE_FN["cache_usage<br/>#[pyfunction]"]
    end
    
    subgraph "Python Exports"
        PY_VERSION["__version__"]
        PY_FROM_JSON["from_json"]
        PY_CACHE_CLEAR["cache_clear"]
        PY_CACHE_USAGE["cache_usage"]
        PY_LOSSLESS["LosslessFloat"]
    end
    
    INIT --> PY_VERSION
    INIT --> PY_LOSSLESS
    FROM_JSON_FN --> PY_FROM_JSON
    CACHE_CLEAR_FN --> PY_CACHE_CLEAR
    CACHE_USAGE_FN --> PY_CACHE_USAGE
```

**Sources:** [crates/jiter-python/src/lib.rs:17-76]()

### Data Flow: Python to Rust

When `from_json` is called from Python, it maps Python-side arguments to the Rust `PythonParse` builder.

```mermaid
graph LR
    subgraph "Python Space"
        PY_CALL["jiter.from_json(json_data, ...)"]
    end
    
    subgraph "Binding Layer: src/lib.rs"
        PARSE_BUILDER["PythonParse struct"]
        CALL_RUST["python_parse() method"]
        ERROR_MAP["map_json_error()"]
    end
    
    subgraph "Core Space: jiter crate"
        RUST_PARSER["JSON Parser Engine"]
    end
    
    PY_CALL --> PARSE_BUILDER
    PARSE_BUILDER --> CALL_RUST
    CALL_RUST --> RUST_PARSER
    RUST_PARSER -- Result --> CALL_RUST
    CALL_RUST -- Err --> ERROR_MAP
```

**Sources:** [crates/jiter-python/src/lib.rs:39-58]()

### Versioning

The package uses a custom `get_jiter_version` function to ensure compatibility between Rust (Cargo) and Python (PEP 440) versioning formats, specifically handling alpha and beta tags.

**Sources:** [crates/jiter-python/src/lib.rs:3-15]()

## Build System Integration

The Python package integrates with the broader build ecosystem through workspace inheritance and feature management.

### Workspace Integration

All package metadata is inherited from the workspace configuration, ensuring consistency across the jiter ecosystem.

**Sources:** [crates/jiter-python/Cargo.toml:2-11]()

### Extension Module Features

The `extension-module` feature is defined to allow standard Python extension building workflows.

**Sources:** [crates/jiter-python/Cargo.toml:17-19]()

## Linting Configuration

The package enforces strict code quality through clippy lints to ensure performance and reliability in the Python-Rust bridge.

```mermaid
graph LR
    subgraph "Lint Configuration"
        DENY_LINTS["Denied Lints"]
        PEDANTIC["Pedantic Group"]
        ALLOWED["Allowed Exceptions"]
    end
    
    subgraph "Denied Patterns"
        DBG_MACRO["dbg_macro"]
        PRINT_STDOUT["print_stdout"]
        PRINT_STDERR["print_stderr"]
    end
    
    subgraph "Allowed Exceptions"
        MISSING_ERRORS["missing_errors_doc"]
        MUST_USE["must_use_candidate"]
    end
    
    DENY_LINTS --> DBG_MACRO
    DENY_LINTS --> PRINT_STDOUT
    DENY_LINTS --> PRINT_STDERR
    
    PEDANTIC --> ALLOWED
    ALLOWED --> MISSING_ERRORS
    ALLOWED --> MUST_USE
```

The linting configuration ensures production-ready code by denying debug macros and print statements while allowing some pedantic lint exceptions for documentation requirements.

**Sources:** [crates/jiter-python/Cargo.toml:25-33]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter-python/jiter.pyi](crates/jiter-python/jiter.pyi)
- [crates/jiter/src/py_lossless_float.rs](crates/jiter/src/py_lossless_float.rs)
- [crates/jiter/src/python.rs](crates/jiter/src/python.rs)

</details>



This document covers the Python API exposed by the `jiter-python` package, which provides Python bindings to the high-performance Rust JSON parser. The API is designed to be minimal and focused on performance-critical JSON parsing scenarios.

For information about the underlying Rust implementation, see [Core Library](#2). For Python-specific performance optimizations, see [Performance Optimizations](#3.3).

## API Overview

The Python API consists of a single main parsing function, cache management utilities, and specialized numeric types for precision handling.

```mermaid
graph TB
    subgraph "Python API Surface"
        FROM_JSON["from_json()"]
        CACHE_CLEAR["cache_clear()"]
        CACHE_USAGE["cache_usage()"]
        LOSSLESS["LosslessFloat"]
    end
    
    subgraph "Input Parameters"
        JSON_DATA["json_data: bytes"]
        ALLOW_INF["allow_inf_nan: bool"]
        CACHE_MODE["cache_mode: str|bool"]
        PARTIAL["partial_mode: str|bool"]
        DUPLICATE["catch_duplicate_keys: bool"]
        FLOAT_MODE["float_mode: str"]
    end
    
    subgraph "Output Types"
        DICT["dict"]
        LIST["list"]
        STR["str"]
        INT["int"]
        FLOAT["float"]
        DECIMAL["Decimal"]
        LOSSLESS_OUT["LosslessFloat"]
        NONE["None"]
        BOOL["bool"]
    end
    
    JSON_DATA --> FROM_JSON
    ALLOW_INF --> FROM_JSON
    CACHE_MODE --> FROM_JSON
    PARTIAL --> FROM_JSON
    DUPLICATE --> FROM_JSON
    FLOAT_MODE --> FROM_JSON
    
    FROM_JSON --> DICT
    FROM_JSON --> LIST
    FROM_JSON --> STR
    FROM_JSON --> INT
    FROM_JSON --> FLOAT
    FROM_JSON --> DECIMAL
    FROM_JSON --> LOSSLESS_OUT
    FROM_JSON --> NONE
    FROM_JSON --> BOOL
    
    CACHE_CLEAR --> CACHE_MODE
    CACHE_USAGE --> CACHE_MODE
```

Sources: [crates/jiter-python/jiter.pyi:4-69](), [crates/jiter/src/python.rs:19-33]()

## Main Parsing Function

The `from_json()` function is the primary entry point for JSON parsing, accepting JSON bytes and returning Python objects.

### Function Signature

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `json_data` | `bytes` | Required | The JSON data to parse |
| `allow_inf_nan` | `bool` | `True` | Allow `Infinity`, `-Infinity`, and `NaN` values |
| `cache_mode` | `Literal[True, False, "all", "keys", "none"]` | `"all"` | String caching strategy |
| `partial_mode` | `Literal[True, False, "off", "on", "trailing-strings"]` | `False` | Incomplete JSON handling |
| `catch_duplicate_keys` | `bool` | `False` | Raise exception on duplicate object keys |
| `float_mode` | `Literal["float", "decimal", "lossless-float"]` | `"float"` | How to represent floating point numbers |

The implementation uses a `PythonParse` struct to hold configuration [crates/jiter/src/python.rs:21-33](), which then dispatches to a generic `PythonParser` using macros to select the optimal code path based on the combination of `cache_mode`, `catch_duplicate_keys`, and `float_mode` [crates/jiter/src/python.rs:48-75]().

```mermaid
graph TD
    subgraph "from_json Parameter Processing"
        INPUT["json_data: bytes"] --> PARSER["PythonParser"]
        
        subgraph "Configuration: PythonParse struct"
            CACHE["cache_mode"] --> CACHE_IMPL["StringCacheMode"]
            FLOAT["float_mode"] --> FLOAT_IMPL["FloatMode enum"]
            PARTIAL["partial_mode"] --> PARTIAL_IMPL["PartialMode"]
            DUPLICATE["catch_duplicate_keys"] --> DUP_IMPL["catch_duplicate_keys: bool"]
            INF_NAN["allow_inf_nan"] --> INF_IMPL["allow_inf_nan: bool"]
        end
        
        CACHE_IMPL --> PARSER
        FLOAT_IMPL --> PARSER
        PARTIAL_IMPL --> PARSER
        DUP_IMPL --> PARSER
        INF_IMPL --> PARSER
        
        PARSER --> OUTPUT["Python objects (Bound<'py, PyAny>)"]
    end
```

Sources: [crates/jiter-python/jiter.pyi:4-34](), [crates/jiter/src/python.rs:21-75](), [crates/jiter/src/python.rs:104-121]()

### Cache Mode Options

The `cache_mode` parameter controls string caching via the `StringCacheMode` enum [crates/jiter/src/python.rs:25]():

- `True` or `"all"`: Maps to `StringCacheMode::All` [crates/jiter/src/python.rs:72]().
- `"keys"`: Maps to `StringCacheMode::Keys` [crates/jiter/src/python.rs:73]().
- `False` or `"none"`: Maps to `StringCacheMode::None` [crates/jiter/src/python.rs:74]().

The `PythonParser` uses these modes to decide whether to check the `StringCache` before creating a new `PyString` [crates/jiter/src/python.rs:137-142]().

Sources: [crates/jiter/src/python.rs:71-75](), [crates/jiter-python/jiter.pyi:21-24]()

### Partial Mode Handling

The `partial_mode` parameter allows parsing incomplete JSON through the `PartialMode` enum [crates/jiter/src/python.rs:27]():

- `False` or `"off"`: Raise exception on incomplete JSON.
- `True` or `"on"`: Parse what's complete, discard incomplete trailing strings.
- `"trailing-strings"`: Parse what's complete, include incomplete trailing strings.

The parser checks `partial_mode.is_active()` to determine if it should call `parser.finish()` at the end of the stream [crates/jiter/src/python.rs:117-119]().

Sources: [crates/jiter/src/python.rs:92](), [crates/jiter-python/jiter.pyi:25-28]()

### Float Mode Options

The `float_mode` parameter determines how floating point numbers are represented using the `FloatMode` enum [crates/jiter/src/py_lossless_float.rs:10-15]():

```mermaid
graph TD
    subgraph "Float Mode Processing"
        JSON_FLOAT["Peek::Number"]
        
        subgraph "float_mode='float'"
            FLOAT_MODE["ParseNumberLossy"]
            FLOAT_OUTPUT["PyFloat"]
        end
        
        subgraph "float_mode='decimal'"
            DECIMAL_MODE["ParseNumberDecimal"]
            DECIMAL_OUTPUT["decimal.Decimal"]
        end
        
        subgraph "float_mode='lossless-float'"
            LOSSLESS_MODE["ParseNumberLossless"]
            LOSSLESS_OUTPUT["LosslessFloat"]
        end
        
        JSON_FLOAT --> FLOAT_MODE
        JSON_FLOAT --> DECIMAL_MODE
        JSON_FLOAT --> LOSSLESS_MODE
        
        FLOAT_MODE --> FLOAT_OUTPUT
        DECIMAL_MODE --> DECIMAL_OUTPUT
        LOSSLESS_MODE --> LOSSLESS_OUTPUT
    end
```

Sources: [crates/jiter/src/python.rs:60-67](), [crates/jiter/src/py_lossless_float.rs:10-15](), [crates/jiter/src/python.rs:170]()

## Cache Management Functions

Two utility functions provide control over the internal string cache used for performance optimization.

### cache_clear()

Resets the string cache, freeing all cached strings. Useful for memory management in long-running applications.

### cache_usage()

Returns the current size of the string cache in bytes.

Sources: [crates/jiter-python/jiter.pyi:36-47]()

## LosslessFloat Class

The `LosslessFloat` class preserves the exact representation of floating point numbers from JSON by holding the underlying raw bytes [crates/jiter/src/py_lossless_float.rs:38]().

### Class Structure

```mermaid
graph TB
    subgraph "LosslessFloat Implementation"
        BYTES["raw: Vec<u8>"] --> LOSSLESS["LosslessFloat"]
        
        subgraph "Methods (pymethods)"
            LOSSLESS --> NEW["new(raw: Vec<u8>)"]
            LOSSLESS --> DECIMAL["as_decimal(py) -> PyResult"]
            LOSSLESS --> FLOAT["__float__() -> f64"]
            LOSSLESS --> BYTES_OUT["__bytes__() -> &[u8]"]
            LOSSLESS --> STR["__str__() -> &str"]
            LOSSLESS --> REPR["__repr__(py) -> PyString"]
        end
        
        subgraph "Internal Logic"
            NEW --> VALIDATE["__float__() validation"]
            VALIDATE --> JITER_CALL["Jiter::next_float()"]
            DECIMAL --> GET_TYPE["get_decimal_type()"]
        end
    end
```

### Constructor and Validation

The `LosslessFloat` constructor validates input by calling `__float__()` [crates/jiter/src/py_lossless_float.rs:52](), which internally uses a `Jiter` instance to attempt parsing the bytes as a valid float [crates/jiter/src/py_lossless_float.rs:64-67]().

### Conversion Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `as_decimal()` | `decimal.Decimal` | Convert to Python Decimal for arbitrary precision by calling the Python `Decimal` constructor with the string representation [crates/jiter/src/py_lossless_float.rs:56-60](). |
| `__float__()` | `float` | Convert to Python float (f64) using the core `Jiter` parser [crates/jiter/src/py_lossless_float.rs:62-72](). |
| `__bytes__()` | `bytes` | Return original JSON bytes [crates/jiter/src/py_lossless_float.rs:74-76](). |
| `__str__()` | `str` | Return JSON representation as a UTF-8 string [crates/jiter/src/py_lossless_float.rs:78-80](). |
| `__repr__()` | `str` | Return debug representation formatted as `LosslessFloat(...)` [crates/jiter/src/py_lossless_float.rs:82-85](). |

Sources: [crates/jiter/src/py_lossless_float.rs:47-86](), [crates/jiter-python/jiter.pyi:49-68]()

## Error Handling

The Python API raises standard Python exceptions for various error conditions. The `map_json_error` function converts internal `JsonError` types into `PyValueError` with descriptive messages [crates/jiter/src/python.rs:80-82]().

- `ValueError`: Raised for invalid JSON syntax, trailing characters, or unexpected EOF [crates/jiter/src/python.rs:81]().
- `TypeError`: Raised when an invalid type is provided for parameters like `float_mode` [crates/jiter/src/py_lossless_float.rs:30]().

```mermaid
graph TD
    subgraph "Error Mapping"
        RUST_ERR["JsonError"] --> MAP["map_json_error"]
        MAP --> PY_VAL_ERR["PyValueError"]
        
        PYO3_ERR["PyErr (from extraction)"] --> TYPE_ERR["PyTypeError"]
    end
```

Sources: [crates/jiter/src/python.rs:79-82](), [crates/jiter/src/py_lossless_float.rs:19-33]()

## Usage Examples

Basic parsing:
```python
import jiter
parsed = jiter.from_json(b'{"name": "John", "age": 30}')
# Returns: {'name': 'John', 'age': 30}
```

With configuration options:
```python
# Parse with string caching disabled
parsed = jiter.from_json(data, cache_mode='none')

# Parse partial JSON
parsed = jiter.from_json(b'{"incomplete": "str', partial_mode=True)

# Use lossless floats
parsed = jiter.from_json(b'123.456', float_mode='lossless-float')
# Returns: LosslessFloat(123.456)
```

Sources: [crates/jiter-python/jiter.pyi:4-34](), [crates/jiter/src/py_lossless_float.rs:35-38]()

---

# Page: Performance Optimizations

# Performance Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter/src/py_lossless_float.rs](crates/jiter/src/py_lossless_float.rs)
- [crates/jiter/src/py_string_cache.rs](crates/jiter/src/py_string_cache.rs)
- [crates/jiter/src/python.rs](crates/jiter/src/python.rs)

</details>



This page documents the Python-specific performance optimizations implemented in `jiter` to achieve high-speed JSON parsing when used from Python. These optimizations focus on minimizing Python object creation overhead, leveraging CPU-specific optimizations, and using strategic caching mechanisms.

For general parsing architecture details, see **2.3. Parsing Components**. For Python API configuration options, see **3.2. Python API**.

## String Caching System

The most significant performance optimization in `jiter` is the string caching system, which reduces Python string object creation overhead by maintaining a cache of frequently used strings.

### Cache Architecture

```mermaid
graph TB
    subgraph "String Cache Configuration"
        SCM["StringCacheMode"] --> ALL["All: Cache all strings"]
        SCM --> KEYS["Keys: Cache only object keys"]
        SCM --> NONE["None: No caching"]
    end
    
    subgraph "Cache Implementation Entity Space"
        PSC["PyStringCache (struct)"] --> ENTRIES["entries: Box<[Entry; 16384]>"]
        PSC --> HASH["hash_builder: RandomState"]
        ENTRIES --> ENTRY["Entry: Option<(u64, Py<PyString>)>"]
    end
    
    subgraph "String Processing Traits"
        SCA["StringCacheAll (struct)"] --> SMC["StringMaybeCache (trait)"]
        SCK["StringCacheKeys (struct)"] --> SMC
        SNC["StringNoCache (struct)"] --> SMC
        SMC --> GETKEY["get_key()"]
        SMC --> GETVALUE["get_value()"]
    end
    
    subgraph "Cache Operations"
        GETORINSERT["get_or_insert()"] --> LOOKUP["Hash lookup + linear probe"]
        LOOKUP --> HIT["Cache hit: Return existing PyString"]
        LOOKUP --> MISS["Cache miss: Create new + store"]
        MISS --> LRU["Replacement if full (5-slot probe)"]
    end
    
    ALL --> SCA
    KEYS --> SCK
    NONE --> SNC
    PSC --> GETORINSERT
```

The cache uses a fully associative design with a replacement policy. It stores up to 16,384 entries [crates/jiter/src/py_string_cache.rs:142]() and uses a 5-slot linear probe for collision resolution [crates/jiter/src/py_string_cache.rs:197-206]().

**Sources:** [crates/jiter/src/py_string_cache.rs:10-16](), [crates/jiter/src/py_string_cache.rs:47-83](), [crates/jiter/src/py_string_cache.rs:142-206]()

### Cache Modes and Strategy Selection

The system uses three distinct caching strategies implemented as zero-cost trait abstractions, allowing compile-time optimization based on user configuration.

```mermaid
graph LR
    subgraph "Runtime Configuration"
        CONFIG["PythonParse.cache_mode"] --> DISPATCH{Mode Selection}
    end
    
    subgraph "Template Specialization"
        DISPATCH --> ALL_MODE["StringCacheAll"]
        DISPATCH --> KEYS_MODE["StringCacheKeys"] 
        DISPATCH --> NONE_MODE["StringNoCache"]
    end
    
    subgraph "Method Behavior"
        ALL_MODE --> CACHE_ALL["get_key(): cached_py_string_maybe_ascii()"]
        ALL_MODE --> CACHE_ALL_VAL["get_value(): cached_py_string_maybe_ascii()"]
        
        KEYS_MODE --> CACHE_KEYS["get_key(): cached_py_string_maybe_ascii()"]
        KEYS_MODE --> NOCACHE_VAL["get_value(): pystring_fast_new_maybe_ascii()"]
        
        NONE_MODE --> NOCACHE_KEYS["get_key(): pystring_fast_new_maybe_ascii()"]
    end
    
    subgraph "Cache Optimization Logic"
        CACHE_SIZE{"String length 2-63?"}
        CACHE_SIZE -- "Yes" --> USE_CACHE["get_or_insert()"]
        CACHE_SIZE -- "No" --> DIRECT["pystring_fast_new_maybe_ascii()"]
    end
    
    CACHE_ALL --> CACHE_SIZE
    CACHE_KEYS --> CACHE_SIZE
```

Strings with length 0, 1, or greater than 63 are not cached as it is faster to create them directly [crates/jiter/src/py_string_cache.rs:131-137]().

**Sources:** [crates/jiter/src/py_string_cache.rs:55-83](), [crates/jiter/src/py_string_cache.rs:129-138](), [crates/jiter/src/python.rs:71-76]()

## ASCII Fast Path Optimization

`jiter` implements a specialized fast path for ASCII-only strings, bypassing Python's standard string creation overhead by using `pystring_fast_new_maybe_ascii` [crates/jiter/src/py_string_cache.rs:246-268]().

### ASCII String Creation Pipeline

```mermaid
graph TD
    subgraph "String Input Analysis"
        INPUT["String bytes"] --> DECODER["StringDecoder"]
        DECODER --> ANALYSIS["ASCII-only detection"]
        ANALYSIS --> ASCII_FLAG["ascii_only: bool"]
    end
    
    subgraph "Creation Path Selection"
        ASCII_FLAG --> PYSTRING_FAST["pystring_fast_new_maybe_ascii()"]
        PYSTRING_FAST --> ASCII_CHECK{ASCII only?}
    end
    
    subgraph "ASCII Fast Path Logic"
        ASCII_CHECK -- "True" --> TRUE["pystring_ascii_new()"]
        TRUE --> CPYTHON_CHECK{"CPython + !PyPy?"}
        CPYTHON_CHECK -- "Yes" --> FAST_C["PyUnicode_New() + direct memory copy"]
        CPYTHON_CHECK -- "No" --> FALLBACK1["PyString::new()"]
    end
    
    subgraph "Standard Path"
        ASCII_CHECK -- "False" --> FALSE["PyString::new()"]
    end
```

The ASCII fast path uses direct Python C API calls (`ffi::PyUnicode_New`, `ffi::PyUnicode_1BYTE_DATA`) to create string objects more efficiently when the input is guaranteed to be ASCII-only [crates/jiter/src/py_string_cache.rs:232-244]().

**Sources:** [crates/jiter/src/py_string_cache.rs:232-268]()

## Memory Management Optimizations

### Stack-Allocated Collections and Tape Buffer
- **SmallVec**: During array parsing, `jiter` uses `SmallVec<[Bound<'_, PyAny>; 8]>` to store up to 8 elements on the stack before spilling to the heap [crates/jiter/src/python.rs:150-159]().
- **Tape Buffer**: The `Tape` struct is used to provide a reusable buffer for string decoding, minimizing allocations [crates/jiter/src/python.rs:89](), [crates/jiter/src/python.rs:138-141]().

### Direct Dictionary Operations
When parsing objects, `jiter` calls `ffi::PyDict_SetItem` directly [crates/jiter/src/python.rs:206-209](). This avoids some of the overhead associated with high-level PyO3 dictionary wrappers.

**Sources:** [crates/jiter/src/python.rs:150](), [crates/jiter/src/python.rs:206-209]()

## Compile-Time Optimization Strategy

`jiter` uses extensive template specialization via Rust generics and macros to eliminate runtime overhead. The `python_parse` function dispatches to a specific `PythonParser` instance based on configuration [crates/jiter/src/python.rs:47-77]().

### Parser Dispatch Matrix

```mermaid
graph TD
    subgraph "Code Entity Space: Configuration"
        CACHE["cache_mode: StringCacheMode"]
        KEYS["catch_duplicate_keys: bool"]
        FLOAT["float_mode: FloatMode"]
    end
    
    subgraph "Code Entity Space: Specialization"
        CACHE --> CACHE_IMPL["StringCacheAll | StringCacheKeys | StringNoCache"]
        KEYS --> KEY_IMPL["DuplicateKeyCheck | NoopKeyCheck"]
        FLOAT --> FLOAT_IMPL["ParseNumberLossy | ParseNumberDecimal | ParseNumberLossless"]
    end
    
    subgraph "The Specialized Parser"
        CACHE_IMPL --> PP["PythonParser<StringCache, KeyCheck, ParseNumber>"]
        KEY_IMPL --> PP
        FLOAT_IMPL --> PP
    end
    
    subgraph "Runtime Impact"
        PP --> INLINING["Inlined Trait Methods"]
        PP --> BRANCH_ELIM["No runtime checks for float/cache mode"]
    end
```

This approach generates 18 distinct parser implementations (3 cache modes × 2 key check modes × 3 float modes), ensuring the inner loops are as tight as possible [crates/jiter/src/python.rs:58-76]().

**Sources:** [crates/jiter/src/python.rs:47-77](), [crates/jiter/src/python.rs:95-97]()

### Trait-Based Optimization Abstractions

| Trait | Purpose | Implementations | Performance Impact |
|-------|---------|-----------------|-------------------|
| `StringMaybeCache` | String caching strategy | `StringCacheAll`, `StringCacheKeys`, `StringNoCache` | Eliminates cache mode checks during string parsing [crates/jiter/src/py_string_cache.rs:47-83](). |
| `MaybeKeyCheck` | Duplicate key detection | `NoopKeyCheck`, `DuplicateKeyCheck` | Removes duplicate check overhead when disabled [crates/jiter/src/python.rs:257-281](). |
| `MaybeParseNumber` | Number parsing strategy | `ParseNumberLossy`, `ParseNumberDecimal`, `ParseNumberLossless` | Optimizes number conversion path [crates/jiter/src/python.rs:283-390](). |

## Number Parsing Performance Options

The `float_mode` configuration significantly impacts performance for numeric-heavy JSON:

- **`FloatMode::Float`**: Uses `ParseNumberLossy` for standard Python `float` or `int` [crates/jiter/src/python.rs:292-323]().
- **`FloatMode::LosslessFloat`**: Uses `ParseNumberLossless` to return `LosslessFloat` objects, which wrap the raw bytes [crates/jiter/src/py_lossless_float.rs:38](), [crates/jiter/src/python.rs:360-390]().
- **`FloatMode::Decimal`**: Uses `ParseNumberDecimal` to return Python `Decimal` objects [crates/jiter/src/python.rs:325-358]().

**Sources:** [crates/jiter/src/python.rs:283-390](), [crates/jiter/src/py_lossless_float.rs:9-15]()

## Cache Management Operations

The string cache provides thread-safe runtime introspection and management:

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `cache_usage()` | Returns number of cached entries | Calls `get_string_cache().usage()` [crates/jiter/src/py_string_cache.rs:100-102](). |
| `cache_clear()` | Empties the entire cache | Calls `get_string_cache().clear()` [crates/jiter/src/py_string_cache.rs:104-106](). |

The cache is stored in a `OnceLock<Mutex<PyStringCache>>` [crates/jiter/src/py_string_cache.rs:85](). If a thread panics while holding the lock, the cache is automatically cleared to recover from a poisoned state [crates/jiter/src/py_string_cache.rs:89-97]().

**Sources:** [crates/jiter/src/py_string_cache.rs:85-106]()

---

# Page: Python Testing

# Python Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter-python/tests/test_jiter.py](crates/jiter-python/tests/test_jiter.py)
- [crates/jiter/tests/python.rs](crates/jiter/tests/python.rs)

</details>



This document covers the comprehensive testing infrastructure for jiter's Python integration, including both Rust-side integration tests and Python-side functional tests. The testing system validates the Python bindings, API functionality, performance optimizations, and compatibility with Python's standard library.

For information about the overall testing strategy across the entire codebase, see [Testing Strategy](#4.2). For details about the Python API being tested, see [Python API](#3.2).

## Test Architecture Overview

The Python testing infrastructure operates on two levels: Rust integration tests that validate the Python bindings from within Rust using `pyo3`, and comprehensive Python test suites that exercise the full API from the Python side.

### Test Entity Association

This diagram bridges natural language test concepts to specific code entities within the repository.

```mermaid
graph TD
    subgraph "Rust Integration Space"
        R_PY_TESTS["crates/jiter/tests/python.rs"]
        R_PY_TESTS --- R_NUMERIC["test_to_py_object_numeric()"]
        R_PY_TESTS --- R_CACHE["test_cache_into()"]
        R_PY_TESTS --- R_ASCII["test_pystring_ascii_new()"]
        R_PY_TESTS --- R_DEFAULT["test_python_parse_default()"]
    end
    
    subgraph "Python Functional Space"
        P_TEST_JITER["crates/jiter-python/tests/test_jiter.py"]
        P_TEST_JITER --- P_FROM_JSON["jiter.from_json()"]
        P_TEST_JITER --- P_PARTIAL["test_partial_array()"]
        P_TEST_JITER --- P_LOSSLESS["test_lossless_floats()"]
        P_TEST_JITER --- P_THREADS["test_multithreaded_parsing()"]
    end

    subgraph "Core Binding Entities"
        C_PYTHON_PARSE["PythonParse"]
        C_CACHE_MODE["StringCacheMode"]
        C_ASCII_NEW["pystring_ascii_new"]
    end

    R_DEFAULT --> C_PYTHON_PARSE
    R_CACHE --> C_CACHE_MODE
    R_ASCII --> C_ASCII_NEW
    P_FROM_JSON --> C_PYTHON_PARSE
```

Sources: [crates/jiter/tests/python.rs:1-89](), [crates/jiter-python/tests/test_jiter.py:1-374]()

## Rust-Side Integration Tests

The Rust integration tests validate the Python bindings at the `pyo3` interface level, ensuring proper type conversions and API functionality.

### JsonValue to Python Object Conversion

The core conversion functionality is tested through `test_to_py_object_numeric()` and `test_to_py_object_other()` which validate that `JsonValue` instances properly convert to Python objects using `into_pyobject(py)` [crates/jiter/tests/python.rs:15](), [crates/jiter/tests/python.rs:32]().

| Test Function | Purpose | JSON Input | Expected Python Output |
|---------------|---------|------------|------------------------|
| `test_to_py_object_numeric` | Numeric type conversion | `{"int": 1, "bigint": 123456789012345678901234567890, "float": 1.2}` | `{'int': 1, 'bigint': 123456789012345678901234567890, 'float': 1.2}` |
| `test_to_py_object_other` | Other type conversion | `["string", "\u00a3", true, false, null, NaN, Infinity, -Infinity]` | `['string', '£', True, False, None, nan, inf, -inf]` |

### String Cache Mode Validation

The `test_cache_into()` function validates `StringCacheMode` conversion from Python values (booleans and strings) to Rust enums using the `extract()` method [crates/jiter/tests/python.rs:41-69]().

```mermaid
graph LR
    subgraph "Python Input Values"
        PY_TRUE["True (bool)"]
        PY_FALSE["False (bool)"]
        PY_ALL["'all' (str)"]
        PY_KEYS["'keys' (str)"]
        PY_NONE["'none' (str)"]
        PY_INVALID["'wrong' (str)"]
    end
    
    subgraph "Rust StringCacheMode"
        CACHE_ALL["StringCacheMode::All"]
        CACHE_KEYS["StringCacheMode::Keys"]
        CACHE_NONE["StringCacheMode::None"]
        VALUE_ERROR["ValueError"]
        TYPE_ERROR["TypeError"]
    end
    
    PY_TRUE --> CACHE_ALL
    PY_ALL --> CACHE_ALL
    PY_FALSE --> CACHE_NONE
    PY_NONE --> CACHE_NONE
    PY_KEYS --> CACHE_KEYS
    PY_INVALID --> VALUE_ERROR
```

### ASCII String Optimization

The `test_pystring_ascii_new()` function validates the ASCII fast path optimization for Python string creation, testing the `pystring_ascii_new()` function that bypasses full UTF-8 validation for ASCII-only strings [crates/jiter/tests/python.rs:74-80]().

Sources: [crates/jiter/tests/python.rs:6-89]()

## Python-Side Functional Tests

The comprehensive Python test suite exercises the full `jiter.from_json()` API and related functionality through real-world usage patterns.

### Basic Parsing Validation

Core parsing functionality is validated through multiple test functions:

| Test Function | Configuration | Purpose |
|---------------|---------------|---------|
| `test_python_parse_numeric` | Default settings | Numeric type parsing [crates/jiter-python/tests/test_jiter.py:33-37]() |
| `test_python_parse_other_cached` | `cache_mode=True, allow_inf_nan=True` | Special values with caching [crates/jiter-python/tests/test_jiter.py:40-47]() |
| `test_python_parse_other_no_cache` | `cache_mode=False` | Basic values without caching [crates/jiter-python/tests/test_jiter.py:49-55]() |

### Partial Parsing Mode Tests

The partial parsing functionality enables processing incomplete JSON data. Tests verify both `partial_mode=True` (or `'on'`) and `partial_mode='trailing-strings'` [crates/jiter-python/tests/test_jiter.py:88-170]().

```mermaid
graph TD
    subgraph "Partial Mode Logic"
        P_ARRAY["test_partial_array()"]
        P_OBJ["test_partial_object()"]
        P_UTF8["test_partial_json_invalid_utf8_bytes()"]
    end
    
    subgraph "partial_mode Options"
        M_TRUE["True / 'on'"]
        M_TRAILING["'trailing-strings'"]
    end
    
    subgraph "Resulting Behavior"
        R_TRUNC["Truncate to last valid element"]
        R_STR_INCL["Include partial trailing string"]
        R_UTF8_VAL["Truncate to valid UTF-8 boundary"]
    end
    
    P_ARRAY --> M_TRUE
    P_ARRAY --> M_TRAILING
    P_OBJ --> M_TRUE
    P_UTF8 --> M_TRAILING
    
    M_TRUE --> R_TRUNC
    M_TRAILING --> R_STR_INCL
    P_UTF8 --> R_UTF8_VAL
```

Sources: [crates/jiter-python/tests/test_jiter.py:88-204]()

## Special Type Testing

### LosslessFloat Type

The `LosslessFloat` class is extensively tested to ensure it preserves the exact string representation of numbers while allowing conversion to Python floats and Decimals [crates/jiter-python/tests/test_jiter.py:244-321]().

| Feature | Test Case | Logic |
|---------|-----------|-------|
| String Preservation | `test_json_float_scientific` | Verifies `1e-10` stays `1e-10` [crates/jiter-python/tests/test_jiter.py:265]() |
| Conversion | `test_json_float` | Verifies `as_decimal()` and `float()` [crates/jiter-python/tests/test_jiter.py:244-263]() |
| Large Floats | `test_lossless_floats` | Verifies handling of very large scientific notation [crates/jiter-python/tests/test_jiter.py:313-321]() |

### Float Mode Testing

Different float parsing modes are validated through `test_lossless_floats()` and `test_decimal_floats()` [crates/jiter-python/tests/test_jiter.py:302-321]().

| Float Mode | Input | Expected Type |
|------------|-------|---------------|
| `'float'` | `b'12.3'` | `float` |
| `'lossless-float'` | `b'12.3'` | `LosslessFloat` |
| `'decimal'` | `b'12.3'` | `Decimal` |

Sources: [crates/jiter-python/tests/test_jiter.py:244-321]()

## Cross-Validation and Performance Testing

### Benchmark Data Validation

The test suite includes cross-validation against Python's standard `json` library using benchmark data files located in `jiter/benches/` [crates/jiter-python/tests/test_jiter.py:13-30]().

```mermaid
graph TB
    subgraph "Benchmark Validation"
        B_DATA["JITER_BENCH_DATAS"]
        B_JSON["json.loads()"]
        B_JITER["jiter.from_json()"]
        B_EQ["assert jiter_v == json_v"]
    end
    
    subgraph "Concurrency Test"
        T_EXEC["ThreadPoolExecutor(8)"]
        T_ITER["1000 iterations"]
        T_FUNC["test_multithreaded_parsing()"]
    end
    
    B_DATA --> B_JSON
    B_DATA --> B_JITER
    B_JSON --> B_EQ
    B_JITER --> B_EQ
    
    T_FUNC --> T_EXEC
    T_EXEC --> T_ITER
```

### Multithreaded Safety

The `test_multithreaded_parsing()` function validates thread safety by parsing benchmark data across multiple threads simultaneously using a `ThreadPoolExecutor`, ensuring no race conditions occur during parallel parsing [crates/jiter-python/tests/test_jiter.py:356-374]().

Sources: [crates/jiter-python/tests/test_jiter.py:13-30](), [crates/jiter-python/tests/test_jiter.py:351-374]()

## Error Handling and Edge Cases

### Error Message Validation

Error handling tests ensure proper error messages and types are raised, typically `ValueError` with line and column information [crates/jiter-python/tests/test_jiter.py:57-85]().

| Test Function | Error Scenario | Expected Error Pattern |
|---------------|----------------|------------------------|
| `test_error` | Incomplete JSON | `'EOF while parsing a list at line 1 column 9'` |
| `test_recursion_limit` | Deep nesting | `'recursion limit exceeded at line 1 column 202'` |
| `test_python_disallow_nan` | NaN with `allow_inf_nan=False` | `'expected value at line 1 column 2'` |

### Duplicate Key Detection

The `test_catch_duplicate_keys()` function validates the optional duplicate key detection feature, ensuring that when `catch_duplicate_keys=True`, appropriate `ValueError` exceptions are raised [crates/jiter-python/tests/test_jiter.py:337-349]().

Sources: [crates/jiter-python/tests/test_jiter.py:57-85](), [crates/jiter-python/tests/test_jiter.py:337-349]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/zizmor.yml](.github/zizmor.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)

</details>



This document provides an overview of the development workflow, quality assurance processes, and build infrastructure for the `jiter` repository. It covers the CI/CD pipeline, testing strategies, and developer tools that ensure code quality and reliability across multiple platforms and Python versions.

For specific details about the build system and CI/CD configuration, see [Build System](#4.1). For comprehensive testing approaches including fuzz testing, see [Testing Strategy](#4.2). For performance measurement infrastructure, see [Benchmarking](#4.3). For local development setup and tooling, see [Development Tools](#4.4).

## Development Workflow Overview

The `jiter` project follows a comprehensive development workflow that integrates quality assurance at multiple levels, from local pre-commit hooks to extensive CI/CD pipelines. The workflow supports both Rust crate development and Python package distribution.

```mermaid
graph TD
    subgraph "LocalDevelopment"
        ["Developer"] --> ["Code Changes"]
        ["Code Changes"] --> ["Pre-commit Hooks"]
        ["Pre-commit Hooks"] --> ["cargo fmt"]
        ["Pre-commit Hooks"] --> ["cargo clippy"]
        ["Pre-commit Hooks"] --> ["cargo test"]
        ["Pre-commit Hooks"] --> ["Git Commit"]
    end
    
    subgraph "RemoteCITriggers"
        ["Git Commit"] --> ["Push to main"]
        ["Git Commit"] --> ["Pull Request"]
        ["Version Tag"] --> ["Release Pipeline"]
    end
    
    subgraph "CIPipeline"
        ["Push to main"] --> ["resolve job"]
        ["Pull Request"] --> ["resolve job"]
        ["resolve job"] --> ["test job"]
        ["resolve job"] --> ["test-python job"]
        ["resolve job"] --> ["bench job"]
        ["resolve job"] --> ["fuzz job"]
        ["resolve job"] --> ["lint job"]
    end
    
    subgraph "BuildPipeline"
        ["Release Pipeline"] --> ["build job"]
        ["Release Pipeline"] --> ["build-pgo job"]
        ["Release Pipeline"] --> ["build-wasm-emscripten job"]
        ["build job"] --> ["test-builds-arch job"]
        ["build-pgo job"] --> ["test-builds-os job"]
    end
    
    subgraph "Release"
        ["test-builds-arch job"] --> ["check job"]
        ["test-builds-os job"] --> ["check job"]
        ["test job"] --> ["check job"]
        ["test-python job"] --> ["check job"]
        ["bench job"] --> ["check job"]
        ["fuzz job"] --> ["check job"]
        ["lint job"] --> ["check job"]
        ["check job"] --> ["release job"]
        ["check job"] --> ["release-python job"]
    end
    
    ["release job"] --> ["crates.io"]
    ["release-python job"] --> ["PyPI"]
    ["release-python job"] --> ["GitHub Release"]
```

**Development Workflow Jobs and Dependencies**

Sources: [.github/workflows/ci.yml:1-662](), [.pre-commit-config.yaml:1-56]()

## Quality Assurance Pipeline

The project implements a multi-layered quality assurance strategy that validates code across different dimensions: correctness, performance, security, and compatibility.

```mermaid
graph TB
    subgraph "Pre-commitValidation"
        ["format-check"] -- "cargo fmt" --> ["Clippy"]
        ["Clippy"] -- "cargo clippy" --> ["check-without-num-bigint"]
        ["check-without-num-bigint"] -- "cargo check" --> ["test"]
        ["test"] -- "cargo test" --> ["CI"]
    end
    
    subgraph "CITestMatrix"
        ["test job"] -- "rust-version matrix" --> ["test-python job"]
        ["test-python job"] -- "uv run pytest" --> ["bench job"]
        ["bench job"] -- "cargo codspeed" --> ["fuzz job"]
        ["fuzz job"] -- "cargo fuzz" --> ["lint job"]
    end
    
    subgraph "BuildValidation"
        ["build job"] -- "Multi-platform" --> ["build-pgo job"]
        ["build-pgo job"] -- "PGO Optimization" --> ["test-builds-arch"]
        ["test-builds-arch"] -- "aarch64/s390x" --> ["test-builds-os"]
    end
    
    subgraph "CoverageAndSecurity"
        ["cargo llvm-cov"] -- "Code coverage" --> ["codecov.io"]
        ["cargo careful"] -- "Nightly safety" --> ["CodSpeed"]
    end
    
    ["test job"] --> ["cargo llvm-cov"]
    ["test-python job"] --> ["cargo llvm-cov"]
    ["test job"] --> ["cargo careful"]
```

**Quality Assurance Pipeline Components**

The pipeline validates multiple aspects:
- **Code Quality**: `cargo fmt` [.pre-commit-config.yaml:26-31](), `cargo clippy` with warnings as errors [.pre-commit-config.yaml:32-37]().
- **Correctness**: Comprehensive test suites with coverage tracking via `cargo llvm-cov` [.github/workflows/ci.yml:88-91]().
- **Security**: Fuzz testing with `cargo fuzz` [.Makefile:53-60]() and safety checks with `cargo careful` on nightly [.github/workflows/ci.yml:79-87]().
- **Performance**: Benchmarking with `cargo codspeed` [.github/workflows/ci.yml:179-185]() and regression detection.
- **Compatibility**: Multi-platform builds and cross-architecture testing [.github/workflows/ci.yml:27-44]().

Sources: [.github/workflows/ci.yml:28-88](), [.github/workflows/ci.yml:135-158](), [.github/workflows/ci.yml:179-186](), [.pre-commit-config.yaml:1-56](), [Makefile:15-62]()

## Multi-Platform Build Matrix

The project supports extensive platform and architecture coverage through a sophisticated build matrix that produces optimized binaries for different targets.

| Build Type | Platform / Architecture | Tooling |
|------------|-------------------------|---------|
| **Standard Wheels** | Linux (x86_64, aarch64, armv7, etc.), macOS, Windows | `maturin-action` |
| **PGO Wheels** | Linux, macOS, Windows | `.github/actions/build-pgo-wheel` |
| **WASM** | `wasm32-unknown-emscripten` | `emscripten` |
| **Source** | `sdist` | `maturin` |

Key build parameters:
- **Rust versions**: Stable, MSRV (minimum supported version) [.github/workflows/ci.yml:23-26](), and nightly.
- **Python versions**: 3.9 through 3.14, including free-threaded variants (e.g., `3.14t`) [.github/workflows/ci.yml:35-41]().
- **Architecture targets**: x86_64, aarch64, i686, armv7, ppc64le, s390x [.github/workflows/ci.yml:252-345]().

Sources: [.github/workflows/ci.yml:23-44](), [.github/workflows/ci.yml:252-345](), [.github/workflows/ci.yml:406-464]()

## Release Process

The release process is automated and triggered by version tags, ensuring consistent distribution across multiple package registries.

```mermaid
graph TD
    subgraph "ReleasePrerequisites"
        ["Version Tag Push"] --> ["check job success"]
        ["check job success"] --> ["All build jobs success"]
    end
    
    subgraph "RustRelease"
        ["check job success"] --> ["release job"]
        ["release job"] --> ["cargo publish -p jiter"]
        ["cargo publish -p jiter"] --> ["crates.io"]
    end
    
    subgraph "PythonRelease"
        ["All build jobs success"] --> ["release-python job"]
        ["release-python job"] --> ["twine check"]
        ["twine check"] --> ["PyPI publish"]
        ["twine check"] --> ["GitHub Release (WASM)"]
    end
```

**Release Automation and Environments**

The release process includes:
1. **Rust crate release**: `cargo publish -p jiter` to crates.io [.github/workflows/ci.yml:606-608]().
2. **Python package release**: PyPI upload via `pypa/gh-action-pypi-publish` [.github/workflows/ci.yml:649-652]().
3. **WASM artifact release**: GitHub release with WebAssembly wheels [.github/workflows/ci.yml:654-662]().
4. **Quality gates**: The `check` job must pass, which depends on all testing and building jobs [.github/workflows/ci.yml:582-591]().

Sources: [.github/workflows/ci.yml:582-609](), [.github/workflows/ci.yml:610-662]()

## Development Dependencies

The development workflow relies on several key tools and dependencies that must be available in the development environment:

**Required Tools**:
- **Rust toolchain**: Stable, with `rustfmt` and `clippy` components [.pre-commit-config.yaml:26-37]().
- **Python & uv**: Managed via `uv` for dependency isolation and testing [.Makefile:5-8](), [.Makefile:30-31]().
- **Cargo extensions**: `cargo-llvm-cov` [.github/workflows/ci.yml:75-78](), `cargo-careful` [.github/workflows/ci.yml:79-84](), `cargo-codspeed` [.github/workflows/ci.yml:175]().
- **Pre-commit**: For automated quality checks [.pre-commit-config.yaml:1-56]().

**Key Configuration Files**:
- `Cargo.toml`: Workspace and MSRV specification [.github/workflows/ci.yml:25]().
- `.pre-commit-config.yaml`: Local hook definitions [.pre-commit-config.yaml:1-56]().
- `.github/workflows/ci.yml`: Complete CI/CD pipeline [.github/workflows/ci.yml:1-662]().
- `Makefile`: Shortcut commands for local development tasks [.Makefile:1-63]().

Sources: [.github/workflows/ci.yml:25-84](), [.pre-commit-config.yaml:1-56](), [Makefile:1-63]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-pgo-wheel/action.yml](.github/actions/build-pgo-wheel/action.yml)
- [.github/pyodide/pylock.314.toml](.github/pyodide/pylock.314.toml)
- [.github/pyodide/requirements.in](.github/pyodide/requirements.in)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.yamlfmt.yaml](.yamlfmt.yaml)

</details>



This document covers the comprehensive build system for the jiter project, including the workspace configuration, CI/CD pipeline, multi-platform builds, and release automation. The build system supports multiple targets including Rust crates, Python wheels, and WebAssembly modules.

For information about the testing infrastructure and benchmarking, see [Testing Strategy](#4.2) and [Benchmarking](#4.3).

## Workspace Configuration

The jiter project is organized as a Cargo workspace with member crates defined in the root configuration. The workspace establishes common package metadata and build configurations across all crates.

### Workspace Structure

```mermaid
graph TB
    subgraph "Cargo Workspace"
        ROOT["Cargo.toml<br/>Workspace Root"]
        
        subgraph "Member Crates"
            JITER["crates/jiter<br/>Core Library"]
            JPYTHON["crates/jiter-python<br/>Python Bindings"]
            FUZZ["crates/fuzz<br/>Fuzz Testing"]
        end
        
        subgraph "Build Profiles"
            BENCH["profile.bench<br/>Debug+LTO+Opt3"]
            PROF["profile.profiling<br/>Release+Debug"]
        end
        
        subgraph "Dependencies"
            PYO3["pyo3 = 0.23"]
            PYO3BUILD["pyo3-build-config = 0.23"]
        end
    end
    
    ROOT --> JITER
    ROOT --> JPYTHON
    ROOT --> FUZZ
    ROOT --> BENCH
    ROOT --> PROF
    ROOT --> PYO3
    ROOT --> PYO3BUILD
```

Sources: [Cargo.toml:1-30]()

The workspace configuration includes:
- **Package Metadata**: Version `0.8.2`, MIT license, Rust edition 2021 [Cargo.toml:5-14]()
- **MSRV**: Minimum Supported Rust Version of 1.75 [Cargo.toml:15]()
- **Custom Profiles**: Optimized `bench` profile with LTO and a `profiling` profile that inherits from release but keeps debug symbols [Cargo.toml:17-26]()
- **Shared Dependencies**: Common `pyo3` and `pyo3-build-config` version specification [Cargo.toml:27-30]()

## CI/CD Pipeline Architecture

The GitHub Actions CI pipeline in [.github/workflows/ci.yml]() implements a comprehensive build and test strategy with multiple jobs running in parallel and series.

### CI Workflow Overview

```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH["Push to main"]
        TAG["Version Tags"]
        PR["Pull Requests"]
    end
    
    subgraph "Core Jobs"
        RESOLVE["resolve<br/>Extract MSRV"]
        TEST["test<br/>Rust Tests + Coverage"]
        TESTPY["test-python<br/>Python Integration"]
        BENCH["bench<br/>CodSpeed Benchmarks"]
        FUZZ["fuzz<br/>Security Testing"]
        LINT["lint<br/>Code Quality"]
    end
    
    subgraph "Build Jobs"
        SDIST["build-sdist<br/>Source Distribution"]
        BUILD["build<br/>Multi-platform Wheels"]
        BUILDPGO["build-pgo<br/>PGO Optimized"]
        BUILDWASM["build-wasm-emscripten<br/>WebAssembly"]
    end
    
    subgraph "Validation"
        INSPECT["inspect-pypi-assets<br/>Asset Verification"]
        TESTARCH["test-builds-arch<br/>Architecture Testing"]
        TESTOS["test-builds-os<br/>OS Testing"]
        CHECK["check<br/>All Green Status"]
    end
    
    subgraph "Release"
        RELEASE["release<br/>crates.io"]
        RELEASEPY["release-python<br/>PyPI + GitHub"]
    end
    
    PUSH --> RESOLVE
    TAG --> RESOLVE
    PR --> RESOLVE
    
    RESOLVE --> TEST
    RESOLVE --> TESTPY
    RESOLVE --> BENCH
    RESOLVE --> FUZZ
    RESOLVE --> LINT
    
    TEST --> BUILD
    TESTPY --> BUILD
    BENCH --> BUILD
    FUZZ --> BUILD
    LINT --> BUILD
    
    BUILD --> BUILDPGO
    BUILD --> BUILDWASM
    BUILD --> SDIST
    
    BUILDPGO --> INSPECT
    BUILDWASM --> INSPECT
    SDIST --> INSPECT
    
    INSPECT --> TESTARCH
    INSPECT --> TESTOS
    TESTARCH --> CHECK
    TESTOS --> CHECK
    
    CHECK --> RELEASE
    CHECK --> RELEASEPY
```

Sources: [.github/workflows/ci.yml:1-662]()

## Build Targets and Platforms

The build system supports multiple target platforms and architectures through a comprehensive build matrix.

### Multi-Platform Build Matrix

| Platform | Architectures | Build Type | Python Versions |
|----------|---------------|------------|-----------------|
| Linux | x86_64, aarch64, i686, armv7, ppc64le, s390x | manylinux | 3.9-3.14 |
| Linux | x86_64, aarch64 | musllinux | 3.9-3.14 |
| macOS | x86_64, aarch64 | Standard | 3.9-3.14 |
| Windows | i686, x86_64 | Standard | 3.9-3.14 |
| WebAssembly | wasm32-unknown-emscripten | Emscripten | 3.12 |

Sources: [.github/workflows/ci.yml:252-315](), [.github/workflows/ci.yml:406-464]()

### Build Job Configuration

```mermaid
graph LR
    subgraph "Build Types"
        STANDARD["Standard Builds<br/>build job"]
        PGO["PGO Optimized<br/>build-pgo job"]
        WASM["WebAssembly<br/>build-wasm-emscripten"]
        SDIST["Source Distribution<br/>build-sdist"]
    end
    
    subgraph "Tools and Actions"
        MATURIN["PyO3/maturin-action@v1"]
        EMSDK["mymindstorm/setup-emsdk@v14"]
        RUST["dtolnay/rust-toolchain"]
        PYTHON["actions/setup-python@v5"]
    end
    
    subgraph "Artifacts"
        WHEELS["Python Wheels<br/>*.whl files"]
        TARBALL["Source Tarball<br/>*.tar.gz files"]
        WASMWHEELS["WASM Wheels<br/>wasm32 target"]
    end
    
    STANDARD --> MATURIN
    PGO --> MATURIN
    WASM --> EMSDK
    SDIST --> MATURIN
    
    MATURIN --> WHEELS
    MATURIN --> TARBALL
    EMSDK --> WASMWHEELS
    
    RUST --> STANDARD
    RUST --> PGO
    RUST --> WASM
    PYTHON --> STANDARD
    PYTHON --> PGO
    PYTHON --> WASM
```

Sources: [.github/workflows/ci.yml:232-251](), [.github/workflows/ci.yml:346-405](), [.github/workflows/ci.yml:406-464]()

### Profile-Guided Optimization (PGO)

The build system includes PGO optimization for performance-critical builds using a custom composite action.

#### PGO Build Flow

```mermaid
graph TD
    START["Start PGO Build"]
    MKDIR["mkdir profdata"]
    INIT_WHEEL["Maturin: build initial wheel<br/>RUSTFLAGS: -Cprofile-generate"]
    GEN_DATA["Run bench.py jiter<br/>Generate .profraw data"]
    MERGE_DATA["llvm-profdata merge<br/>Create merged.profdata"]
    FINAL_WHEEL["Maturin: build optimized wheel<br/>RUSTFLAGS: -Cprofile-use"]
    
    START --> MKDIR
    MKDIR --> INIT_WHEEL
    INIT_WHEEL --> GEN_DATA
    GEN_DATA --> MERGE_DATA
    MERGE_DATA --> FINAL_WHEEL
```

Sources: [.github/actions/build-pgo-wheel/action.yml:17-66]()

- **PGO Action**: [./.github/actions/build-pgo-wheel/action.yml]() [.github/workflows/ci.yml:394]()
- **Implementation**: The action generates profiling data by running `bench.py` against an instrumented build, then merges that data using `llvm-profdata` to inform the final compilation [.github/actions/build-pgo-wheel/action.yml:37-53]().
- **Target Platforms**: Linux, macOS, Windows [.github/workflows/ci.yml:353]()
- **Python Support**: All versions 3.9-3.14 including free-threaded variants (3.13t, 3.14t) [.github/workflows/ci.yml:354-355]()

## Testing and Quality Assurance

The CI pipeline implements multiple layers of testing and quality assurance.

### Test Job Matrix

```mermaid
graph TB
    subgraph "Rust Testing"
        RUSTTEST["test job<br/>Matrix: OS, Rust version, Python"]
        COVERAGE["cargo llvm-cov<br/>Code Coverage"]
        CAREFUL["cargo careful<br/>Nightly Memory Safety"]
    end
    
    subgraph "Python Testing"
        PYTEST["test-python job<br/>Python Integration Tests"]
        BENCH_PY["Python Benchmarks<br/>bench.py jiter"]
        UV["uv sync<br/>Dependency Management"]
    end
    
    subgraph "Security Testing"
        FUZZCOMP["fuzz job<br/>compare_to_serde"]
        FUZZSKIP["fuzz-skip job<br/>compare_skip"]
        FUZZTARGET["cargo fuzz<br/>300s Runtime"]
    end
    
    subgraph "Code Quality"
        PRECOMMIT["pre-commit hooks<br/>Linting + Formatting"]
        CLIPPY["cargo clippy<br/>Static Analysis"]
        RUSTFMT["rustfmt<br/>Code Formatting"]
        DOCS["cargo doc<br/>Documentation"]
    end
    
    RUSTTEST --> COVERAGE
    RUSTTEST --> CAREFUL
    PYTEST --> BENCH_PY
    PYTEST --> UV
    FUZZCOMP --> FUZZTARGET
    FUZZSKIP --> FUZZTARGET
    PRECOMMIT --> CLIPPY
    PRECOMMIT --> RUSTFMT
    PRECOMMIT --> DOCS
```

Sources: [.github/workflows/ci.yml:28-88](), [.github/workflows/ci.yml:98-158](), [.github/workflows/ci.yml:187-206](), [.github/workflows/ci.yml:207-231]()

## Release Process

The release workflow is triggered by version tags and publishes to multiple distribution channels.

### Release Pipeline

```mermaid
graph TD
    subgraph "Release Triggers"
        VERSIONTAG["Version Tag<br/>refs/tags/**"]
        ALLGREEN["check job<br/>All Tests Pass"]
    end
    
    subgraph "Rust Release"
        CARGORELEASE["release job<br/>cargo publish -p jiter"]
        CRATESIO["crates.io<br/>Rust Package Registry"]
    end
    
    subgraph "Python Release"
        PYRELEASE["release-python job<br/>Multi-artifact Release"]
        PYPI["PyPI<br/>Python Package Index"]
        GHRELEASE["GitHub Release<br/>WASM Artifacts"]
    end
    
    subgraph "Build Dependencies"
        BUILDS["build jobs<br/>All Platform Wheels"]
        PGOBUILDS["build-pgo jobs<br/>Optimized Wheels"]
        WASMBUILDS["build-wasm-emscripten<br/>WebAssembly"]
        TESTBUILDS["test-builds-*<br/>Validation"]
    end
    
    VERSIONTAG --> ALLGREEN
    ALLGREEN --> CARGORELEASE
    ALLGREEN --> PYRELEASE
    
    BUILDS --> PYRELEASE
    PGOBUILDS --> PYRELEASE
    WASMBUILDS --> PYRELEASE
    TESTBUILDS --> PYRELEASE
    
    CARGORELEASE --> CRATESIO
    PYRELEASE --> PYPI
    PYRELEASE --> GHRELEASE
```

Sources: [.github/workflows/ci.yml:592-609](), [.github/workflows/ci.yml:610-662]()

### Release Artifacts

The release process generates and distributes multiple artifact types:

- **Rust Crate**: Published to crates.io via `cargo publish` [.github/workflows/ci.yml:606]()
- **Python Wheels**: Distributed to PyPI using `pypa/gh-action-pypi-publish` [.github/workflows/ci.yml:645-648]()
- **WebAssembly**: Uploaded to GitHub releases via `softprops/action-gh-release` [.github/workflows/ci.yml:656-661]()
- **Source Distribution**: Source tarball (`sdist`) included in PyPI release [.github/workflows/ci.yml:232-251]()

The build system ensures comprehensive platform coverage, thorough testing, and automated release management while maintaining high code quality standards through multiple validation layers.

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/fuzz/fuzz_targets/compare_skip.rs](crates/fuzz/fuzz_targets/compare_skip.rs)
- [crates/fuzz/fuzz_targets/compare_to_serde.rs](crates/fuzz/fuzz_targets/compare_to_serde.rs)
- [crates/jiter/Cargo.toml](crates/jiter/Cargo.toml)
- [crates/jiter/src/serde.rs](crates/jiter/src/serde.rs)
- [crates/jiter/tests/main.rs](crates/jiter/tests/main.rs)
- [crates/jiter/tests/serde.rs](crates/jiter/tests/serde.rs)

</details>



This document describes the comprehensive testing approach used in the `jiter` JSON parsing library, covering unit testing, integration testing, differential fuzz testing, and cross-platform validation. The testing strategy ensures reliability, performance, and correctness across both Rust and Python environments.

For information about the build system and CI/CD pipeline, see [Build System](#4.1). For performance measurement details, see [Benchmarking](#4.3).

## Test Organization

The `jiter` testing infrastructure is organized across multiple levels and locations within the workspace, each serving specific validation purposes.

```mermaid
graph TB
    subgraph "Core Rust Tests"
        MAIN_TESTS["crates/jiter/tests/main.rs<br/>Comprehensive unit tests"]
        SERDE_TESTS["crates/jiter/tests/serde.rs<br/>Serde integration tests"]
        PY_INTEG_TESTS["crates/jiter/tests/python.rs<br/>Python integration tests"]
    end
    
    subgraph "Python Package Tests"
        PY_FUNCTIONAL["crates/jiter-python/tests/test_jiter.py<br/>Python functional tests"]
    end
    
    subgraph "Differential Testing"
        FUZZ_COMPARE["crates/fuzz/fuzz_targets/compare_to_serde.rs<br/>Differential Fuzzing"]
        FUZZ_SKIP["crates/fuzz/fuzz_targets/compare_skip.rs<br/>Skip logic validation"]
    end
    
    subgraph "Performance Testing"
        BENCH_DIR["benches/<br/>Performance benchmarks"]
    end
    
    MAIN_TESTS --> SERDE_TESTS
    PY_FUNCTIONAL --> PY_INTEG_TESTS
    FUZZ_COMPARE --> MAIN_TESTS
    BENCH_DIR --> MAIN_TESTS
```

Sources: [crates/jiter/tests/main.rs:1-150](), [crates/jiter/tests/serde.rs:1-100](), [crates/fuzz/fuzz_targets/compare_to_serde.rs:1-50]()

## Rust Unit Testing Framework

The core Rust testing infrastructure uses extensive macro-based test generation to ensure comprehensive coverage of JSON parsing scenarios.

### Test Macro System

The testing framework employs the `single_expect_ok_or_error!` macro to generate hundreds of test cases programmatically, comparing results against expected strings or `serde_json` error messages.

```mermaid
graph LR
    subgraph "Test Generation Macros"
        SINGLE_MACRO["single_expect_ok_or_error!<br/>Individual test case generator"]
        SINGLE_TESTS["single_tests!<br/>Batch test generator"]
    end
    
    subgraph "Generated Test Categories"
        JSON_TYPES["JSON Type Tests<br/>string, int, float, bool, null"]
        ERROR_CASES["Error Handling Tests<br/>malformed JSON validation"]
    end
    
    subgraph "Validation Logic"
        JITER_API["Jiter streaming API<br/>json_vec() helper"]
        SERDE_COMPARE["Comparison with serde_json<br/>Error string matching"]
    end
    
    SINGLE_MACRO --> JSON_TYPES
    SINGLE_TESTS --> ERROR_CASES
    
    JSON_TYPES --> JITER_API
    ERROR_CASES --> SERDE_COMPARE
```

Sources: [crates/jiter/tests/main.rs:94-159]()

### Core Parsing Validation

The test suite validates the `Jiter` iterator and `JsonValue` tree API through systematic testing:

| Test Category | Coverage | Implementation |
|---------------|----------|----------------|
| **Basic Types** | All JSON primitives | `single_tests!` macro generating `ok` cases [crates/jiter/tests/main.rs:161-173]() |
| **Error Handling** | Malformed JSON detection | `single_tests!` macro generating `err` cases [crates/jiter/tests/main.rs:243-260]() |
| **Numeric Edge Cases** | Massive exponents, Inf/NaN | `float_exp_massive1`, `float_exp_tiny0` [crates/jiter/tests/main.rs:174-183]() |
| **BigInt Support** | Integers > 64-bit | `BigInt` variant validation when feature enabled [crates/jiter/tests/main.rs:83-86]() |
| **Position Tracking** | Error location accuracy | `LinePosition` validation against `serde_json` [crates/jiter/tests/main.rs:126-128]() |

Sources: [crates/jiter/tests/main.rs:16-92](), [crates/jiter/tests/main.rs:161-183]()

## Serde Integration Testing

The `jiter::serde` module provides a `Deserializer` backed by the `jiter` parser. Testing focuses on zero-copy borrowing and enum representation.

### Deserialization Validation

The `crates/jiter/tests/serde.rs` file contains tests ensuring that `JiterDeserializer` behaves identically to standard JSON deserializers while maintaining `jiter` specific features like `allow_inf_nan`.

*   **Zero-Copy Borrowing**: Validates that unescaped strings in `&str` targets point directly into the input buffer [crates/jiter/tests/serde.rs:68-78]().
*   **Enum Representation**: Tests unit, newtype, tuple, and struct variants [crates/jiter/tests/serde.rs:118-135]().
*   **Unknown Fields**: Verifies that `take_value_skip` correctly ignores fields not present in the target struct [crates/jiter/tests/serde.rs:178-184]().

Sources: [crates/jiter/src/serde.rs:1-44](), [crates/jiter/tests/serde.rs:1-135]()

## Differential Fuzz Testing

The `fuzz` crate performs differential testing by comparing `jiter`'s output and error states against `serde_json`.

### Compare to Serde Target

The `compare_to_serde` target ensures that for any random input:
1. If both parsers succeed, the resulting value trees (`JiterValue` vs `SerdeValue`) are equivalent [crates/fuzz/fuzz_targets/compare_to_serde.rs:106-154]().
2. If both fail, the error messages and positions are compared [crates/fuzz/fuzz_targets/compare_to_serde.rs:82-102]().

```mermaid
graph TD
    INPUT["Raw Byte Input"] --> JITER_P["JiterValue::parse"]
    INPUT --> SERDE_P["serde_json::from_slice"]
    
    JITER_P -- "Success" --> VAL_J["JiterValue"]
    SERDE_P -- "Success" --> VAL_S["SerdeValue"]
    
    VAL_J -- "values_equal()" --> VAL_S
    
    JITER_P -- "Error" --> ERR_J["JiterError"]
    SERDE_P -- "Error" --> ERR_S["SerdeError"]
    
    ERR_J -- "errors_equal()" --> ERR_S
```

Sources: [crates/fuzz/fuzz_targets/compare_to_serde.rs:11-49](), [crates/fuzz/fuzz_targets/compare_to_serde.rs:106-154]()

### Skip Logic Validation

The `compare_skip` target validates the `next_skip()` method by ensuring that skipping a value results in the same parser state (or error) as fully parsing the value into a `JsonValue` tree [crates/fuzz/fuzz_targets/compare_skip.rs:15-32]().

Sources: [crates/fuzz/fuzz_targets/compare_skip.rs:1-33]()

## Python Integration Testing

Python integration testing occurs at two levels: Rust-side tests validating `pyo3` conversion and Python-side functional tests.

### Rust-Side Python Tests
Tests in `crates/jiter/tests/python.rs` (enabled via the `python` feature) validate the `PythonParse` interface and `to_py_object` conversions, ensuring that Rust types map correctly to Python primitives and that the `StringCache` behaves as expected.

Sources: [crates/jiter/Cargo.toml:46-48]()

### Python-Side Functional Tests
The `jiter-python` package includes tests for the user-facing API:
*   **Floating Point Modes**: Testing `float`, `decimal`, and `lossless-float` configurations.
*   **Partial Parsing**: Validating `PartialMode` behavior for streaming or truncated inputs.
*   **Threading**: Ensuring thread safety when multiple Python threads call `from_json` simultaneously.

Sources: [crates/jiter/Cargo.toml:59-61]()

## Error Handling and Position Tracking

A critical aspect of the testing strategy is ensuring accurate error reporting with precise position tracking via the `LinePosition` struct.

```mermaid
graph LR
    subgraph "Error Reporting Flow"
        PARSER["Parser / Jiter"] -- "Generates" --> JERR["JsonError / JiterError"]
        JERR -- "index" --> FIND_POS["LinePosition::find(data, index)"]
        FIND_POS -- "Produces" --> POS["Line:Col context"]
    end
    
    subgraph "Validation"
        POS -- "Compare" --> SERDE_ERR["serde_json error string"]
    end
```

Sources: [crates/jiter/src/serde.rs:88-100](), [crates/jiter/tests/main.rs:123-128]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jiter-python/bench.py](crates/jiter-python/bench.py)
- [crates/jiter/benches/README.md](crates/jiter/benches/README.md)
- [crates/jiter/benches/generate_big.py](crates/jiter/benches/generate_big.py)
- [crates/jiter/benches/main.rs](crates/jiter/benches/main.rs)
- [crates/jiter/benches/python.rs](crates/jiter/benches/python.rs)

</details>



This document describes the performance testing infrastructure used to measure and compare jiter's JSON parsing performance. The benchmarking system provides comprehensive performance evaluation across different parsing modes, data types, and comparison with other JSON parsers. For information about the testing strategy including unit and integration tests, see [Testing Strategy](#4.2).

## Benchmark Infrastructure

The jiter benchmarking system is built on the `codspeed_criterion_compat` framework, providing both local performance measurement and continuous integration benchmarking through CodSpeed integration [crates/jiter/benches/main.rs:1]().

### Framework Architecture

```mermaid
graph TD
    subgraph "Benchmark Framework"
        CODSPEED["codspeed_criterion_compat"]
        CRITERION["Criterion.rs Integration"]
        BLACKBOX["black_box() Optimization Prevention"]
    end
    
    subgraph "Core Benchmarks (Rust)"
        MAIN["main.rs"]
        JITER_VALUE["JsonValue::parse()"]
        JITER_ITER["Jiter Iterator API"] 
        JITER_SKIP["next_skip()"]
    end
    
    subgraph "Python Integration Benchmarks"
        PYTHON_RS["python.rs (Rust-side)"]
        BENCH_PY["bench.py (Python-side)"]
        PY_PARSE["PythonParse::python_parse()"]
        CACHE_MODES["StringCacheMode Testing"]
    end
    
    subgraph "Test Data"
        GEN_BIG["generate_big.py"]
        JSON_FILES["*.json Test Files"]
        BIG_JSON["big.json"]
        MEDIUM["medium_response.json"]
    end
    
    CODSPEED --> MAIN
    CODSPEED --> PYTHON_RS
    MAIN --> JITER_VALUE
    MAIN --> JITER_ITER
    MAIN --> JITER_SKIP
    
    PYTHON_RS --> PY_PARSE
    PYTHON_RS --> CACHE_MODES
    
    GEN_BIG --> BIG_JSON
    JSON_FILES --> MAIN
    JSON_FILES --> PYTHON_RS
    JSON_FILES --> BENCH_PY
```

Sources: [crates/jiter/benches/main.rs:1-9](), [crates/jiter/benches/python.rs:1-9](), [crates/jiter-python/bench.py:70-76](), [crates/jiter/benches/generate_big.py:1-21]()

### Benchmark Test Generation

The benchmark suite in `main.rs` uses specialized functions to test various `Jiter` methods and `JsonValue` construction. These functions utilize `black_box` to ensure the compiler does not optimize away the parsing logic [crates/jiter/benches/main.rs:4]().

Key Rust benchmark functions:
*   `jiter_value`: Measures the time to parse into a full `JsonValue` tree [crates/jiter/benches/main.rs:25-36]().
*   `jiter_skip`: Measures the performance of `next_skip()`, which traverses JSON without full decoding [crates/jiter/benches/main.rs:38-49]().
*   `jiter_iter_big`: Tests iterative parsing of large arrays using `next_array()` and `known_float()` [crates/jiter/benches/main.rs:51-76]().
*   `jiter_iter_string_array`: Tests performance of string extraction without full allocation by checking `.len()` [crates/jiter/benches/main.rs:107-126]().

Sources: [crates/jiter/benches/main.rs:25-126]()

## Test Data and Scenarios

The benchmark suite uses a variety of JSON test files designed to evaluate different parsing scenarios and data patterns. Large datasets are generated dynamically to avoid bloating the repository.

| Test File | Purpose | Data Pattern |
|-----------|---------|--------------|
| `big.json` | Large data performance | Generated mixed array/object structure [crates/jiter/benches/generate_big.py:8-21]() |
| `medium_response.json` | Realistic API response | Complex nested object structure [crates/jiter/benches/python.rs:83-84]() |
| `string_array.json` | String parsing performance | Array of string values [crates/jiter/benches/python.rs:94-96]() |
| `massive_ints_array.json` | Large integer handling | Array of BigInt values [crates/jiter/benches/python.rs:74-76]() |
| `x100.json` | String repetition | Repeated string values for cache testing [crates/jiter/benches/python.rs:102-104]() |

Sources: [crates/jiter/benches/generate_big.py:8-21](), [crates/jiter/benches/python.rs:74-121]()

## Python-Specific Benchmarking

Python benchmarks are split into two categories: Rust-based benchmarks using `pyo3` to measure the overhead of Python object creation, and a standalone Python script for cross-parser comparison.

### Rust-side Python Benchmarks
These benchmarks in `python.rs` use `PythonParse` to measure how fast `jiter` can create Python objects [crates/jiter/benches/python.rs:16-22](). They specifically test the impact of `StringCacheMode` [crates/jiter/benches/python.rs:50-53]().

```mermaid
graph TD
    subgraph "PythonParse Logic"
        PP["PythonParse struct"]
        MODE["StringCacheMode"]
        PY_CALL["python_parse(py, json_data)"]
    end
    
    subgraph "Benchmarks"
        NUMERIC["python_parse_numeric"]
        OTHER["python_parse_other"]
        CACHED["python_parse_medium_response"]
        NOT_CACHED["python_parse_medium_response_not_cached"]
    end
    
    NUMERIC --> |"Default Cache"| PY_CALL
    OTHER --> |"Default Cache"| PY_CALL
    CACHED --> |"StringCacheMode::All"| PY_CALL
    NOT_CACHED --> |"StringCacheMode::None"| PY_CALL
    
    PY_CALL --> |"clears cache"| CLEAR["cache_clear()"]
```

Sources: [crates/jiter/benches/python.rs:9-25](), [crates/jiter/benches/python.rs:40-72]()

### Cross-Parser Comparison (`bench.py`)
The `crates/jiter-python/bench.py` script compares `jiter` against other popular Python JSON parsers [crates/jiter-python/bench.py:70-76]():
*   **orjson**: A fast Rust-based JSON library.
*   **ujson**: UltraJSON, a fast C-based library.
*   **json**: The Python standard library parser.

The script calculates the time per iteration and a "slowdown" factor relative to the fastest parser for a given case [crates/jiter-python/bench.py:101-106]().

Sources: [crates/jiter-python/bench.py:25-37](), [crates/jiter-python/bench.py:70-76](), [crates/jiter-python/bench.py:91-107]()

## Performance Measurement Framework

### Optimization Prevention
The benchmarking system uses `black_box()` calls to prevent compiler optimizations from skipping work when the result of a parse is not used [crates/jiter/benches/main.rs:4](). This is applied to both the input JSON data and the output result [crates/jiter/benches/main.rs:32-33]().

### Comparison Methodology
The benchmark suite provides systematic comparison between jiter and other implementations:

| Comparison Type | Jiter Function | Comparison Target | Measurement |
|----------------|----------------|-------------------|-------------|
| Tree Parsing | `JsonValue::parse()` | `serde_json::Value` | Complete Rust object creation [crates/jiter/benches/main.rs:32]() |
| Iterator Parsing | `Jiter::next_array()` | Manual iteration | Speed of raw token traversal [crates/jiter/benches/main.rs:59]() |
| Python Integration | `jiter.from_json()` | `orjson.loads()` | Python object instantiation speed [crates/jiter-python/bench.py:40-56]() |

Sources: [crates/jiter/benches/main.rs:32-34](), [crates/jiter/benches/main.rs:51-76](), [crates/jiter-python/bench.py:40-56]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/zizmor.yml](.github/zizmor.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.rustfmt.toml](.rustfmt.toml)
- [Makefile](Makefile)
- [codecov.yml](codecov.yml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document covers the development tooling and automation infrastructure that supports code quality, consistency, and maintenance in the `jiter` repository. It focuses on pre-commit hooks, linting configuration, formatting tools, and repository maintenance utilities that ensure code standards are maintained across contributions.

For information about the broader build system and CI/CD pipeline, see [4.1 Build System](). For testing strategies and frameworks, see [4.2 Testing Strategy]().

## Pre-commit Hook System

The `jiter` repository uses a comprehensive pre-commit hook system to maintain code quality and consistency. The configuration is defined in [.pre-commit-config.yaml:1-56]() and integrates standard hooks, specialized linters, and custom Rust-specific tooling.

### Hook Configuration Structure

```mermaid
graph TD
    subgraph "Standard Hooks"
        PRECOMMIT["pre-commit-hooks v6.0.0"] --> YAML["check-yaml"]
        PRECOMMIT --> TOML["check-toml"]
        PRECOMMIT --> EOF["end-of-file-fixer"]
        PRECOMMIT --> WHITESPACE["trailing-whitespace"]
        PRECOMMIT --> LARGE["check-added-large-files"]
    end
    
    subgraph "Specialized Linters"
        YAMLFMT["yamlfmt v0.21.0"] --> YFMT["yamlfmt"]
        ZIZMOR["zizmor v1.23.1"] --> ZIZ["zizmor (GitHub Actions Linter)"]
    end
    
    subgraph "Local Development Hooks"
        LOCAL["local hooks"] --> FORMAT["Format Check"]
        LOCAL --> CLIPPY["Clippy"]
        LOCAL --> LINT_PY["Lint python"]
        LOCAL --> FEATURE["Check without num-bigint"]
        LOCAL --> TEST["Test"]
    end
    
    subgraph "Tool Commands"
        FORMAT --> FMTCMD["cargo fmt"]
        CLIPPY --> CLIPPYCMD["cargo clippy -F python --workspace --all-targets -- -D warnings"]
        LINT_PY --> MAKE_PY["make lint-python"]
        FEATURE --> CHECKCMD["cargo check --no-default-features --package jiter"]
        TEST --> TESTCMD["cargo test --test main"]
    end
    
    EOF --> EXCLUDE["exclude: benches/*.json"]
```

**Hook Configuration and Tool Integration**

Sources: [.pre-commit-config.yaml:1-56](), [Makefile:20-23]()

### Standard and Specialized Hooks

The repository includes several standard pre-commit hooks for basic file validation and specialized security/formatting tools:

| Hook | Purpose | Configuration |
|------|---------|---------------|
| `check-yaml` | Validates YAML syntax | Standard configuration [[.pre-commit-config.yaml:7]()] |
| `check-toml` | Validates TOML syntax | Standard configuration [[.pre-commit-config.yaml:8]()] |
| `end-of-file-fixer` | Ensures files end with newline | Excludes `benches/.*\.json` [[.pre-commit-config.yaml:9-10]()] |
| `yamlfmt` | Enforces YAML formatting | Version `v0.21.0` [[.pre-commit-config.yaml:14-17]()] |
| `zizmor` | Audits GitHub Actions for security | Version `v1.23.1` [[.pre-commit-config.yaml:19-22]()] |

The `zizmor` linter is further configured via [.github/zizmor.yml:1-8]() to disable specific rules like `secrets-outside-env` and `use-trusted-publishing`.

Sources: [.pre-commit-config.yaml:4-22](), [.github/zizmor.yml:1-8]()

## Code Quality Tools

### Rust and Python Quality Pipeline

The repository enforces strict standards across both Rust and Python codebases through integrated tooling managed by a `Makefile` and `uv`.

```mermaid
graph LR
    subgraph "Quality Entry Points"
        DEV["Developer"] --> MAKE["Makefile"]
        MAKE --> ALL["make all"]
    end
    
    subgraph "Rust Quality Space"
        ALL --> RUST_FMT["cargo fmt"]
        ALL --> RUST_LINT["cargo clippy"]
        RUST_LINT --> RUST_DOC["cargo doc"]
    end
    
    subgraph "Python Quality Space"
        ALL --> PY_LINT["make lint-python"]
        PY_LINT --> UV_RUN["uv run ruff check"]
        PY_LINT --> UV_FMT["uv run ruff format --check"]
    end
    
    subgraph "Entities"
        RUST_FMT -.-> RUST_CONFIG[".rustfmt.toml"]
        UV_RUN -.-> PY_CONFIG["pyproject.toml"]
    end
```

**Multi-Language Quality Tool Chain**

Sources: [Makefile:1-24](), [pyproject.toml:30-35](), [.rustfmt.toml:1-2]()

### Rust Configuration

Rust code is formatted according to [.rustfmt.toml:1-2](), which specifies a `max_width` of 120. The `clippy` hook ensures high standards by treating all warnings as errors:
- **Command**: `cargo clippy -F python --workspace --all-targets -- -D warnings` [[.pre-commit-config.yaml:34]()]
- **Feature Validation**: The `check-without-num-bigint` hook ensures the `jiter` package compiles even when the optional `num-bigint` feature is disabled [[.pre-commit-config.yaml:44-49]()].

### Python Configuration

Python linting and formatting are managed via `ruff`, configured in [pyproject.toml:30-35]().
- **Target Version**: Python 3.9 [[pyproject.toml:31]()]
- **Formatting**: Single quotes are enforced [[pyproject.toml:34]()]
- **Scope**: The `python_sources` variable in the `Makefile` defines the scope for Python linting, including `jiter.pyi` stubs and test files [[Makefile:2]()]

Sources: [.rustfmt.toml:1-2](), [pyproject.toml:30-35](), [Makefile:20-23]()

## Testing and Benchmarking Integration

### Test Automation

The pre-commit system integrates basic testing to catch regressions early:
- **Rust Integration Tests**: Runs `cargo test --test main` [[.pre-commit-config.yaml:52]()].
- **Python Tests**: Managed via `make python-test`, which triggers `maturin develop` followed by `pytest` [[Makefile:37-39]()].

### Benchmarking Tools

The `Makefile` provides standardized commands for performance measurement:
- **Rust Benchmarks**: `cargo bench -p jiter -F python` [[Makefile:50-51]()].
- **Python Benchmarks**: `uv run python crates/jiter-python/bench.py` [[Makefile:46-47]()].
- **Fuzzing**: Supports `cargo fuzz` for comparison against `serde` [[Makefile:53-60]()].

Sources: [Makefile:46-60](), [.pre-commit-config.yaml:50-55]()

## Development Environment Management

The project uses `uv` for Python dependency management and workspace orchestration, as defined in [uv.lock:1-14]() and [pyproject.toml:24-28]().

### Dependency Groups

Dependencies are categorized in [pyproject.toml:6-22]() to minimize environment bloat:
- **dev**: `maturin`, `pytest`, `dirty-equals`
- **bench**: `orjson`, `ujson`
- **linting**: `ruff`
- **pyodide-build**: `pyodide-build`

### Workspace Structure

The Python integration is treated as a member of the `uv` workspace located at `crates/jiter-python` [[pyproject.toml:27-28]()]. This allows for unified dependency resolution across the Rust-Python boundary.

Sources: [pyproject.toml:6-28](), [uv.lock:1-14]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/jiter/Cargo.toml](crates/jiter/Cargo.toml)
- [crates/jiter/src/lib.rs](crates/jiter/src/lib.rs)
- [crates/jiter/src/number_decoder.rs](crates/jiter/src/number_decoder.rs)
- [crates/jiter/src/py_string_cache.rs](crates/jiter/src/py_string_cache.rs)
- [crates/jiter/src/python.rs](crates/jiter/src/python.rs)
- [crates/jiter/src/serde.rs](crates/jiter/src/serde.rs)
- [crates/jiter/src/simd_aarch64.rs](crates/jiter/src/simd_aarch64.rs)
- [crates/jiter/src/string_decoder.rs](crates/jiter/src/string_decoder.rs)
- [crates/jiter/tests/serde.rs](crates/jiter/tests/serde.rs)

</details>



This glossary defines technical terms, internal abstractions, and domain-specific jargon used within the `jiter` codebase. It serves as a reference for onboarding engineers to understand how high-level JSON concepts map to specific Rust and Python implementations.

## Core Concepts

### Jiter
The primary iterable JSON parser. Unlike standard tree-based parsers that load the entire JSON into memory, `Jiter` allows for manual, field-by-field navigation of the JSON stream.
*   **Implementation**: Defined in `crates/jiter/src/lib.rs`.
*   **Usage**: It uses a `Parser` internally to maintain state and provides methods like `next_object`, `next_array`, and `next_str` [crates/jiter/src/lib.rs:59-88]().

### Tape
A reusable internal buffer used during string decoding to handle escaped characters.
*   **Mechanism**: When a string contains backslashes (escapes), the parser cannot simply return a slice of the input data. It instead decodes the characters into the `Tape` [crates/jiter/src/string_decoder.rs:6-7]().
*   **Efficiency**: The `Tape` is cleared and reused across multiple string decodes to minimize allocations [crates/jiter/src/string_decoder.rs:143-144]().

### Peek
An enumeration representing the next token type in the JSON stream without consuming it.
*   **Implementation**: `crate::parse::Peek`.
*   **Role**: Used by the `Jiter` and `PythonParser` to decide which "take" method to call next (e.g., if `Peek::Array` is returned, the caller should call `array_first`) [crates/jiter/src/python.rs:124-171]().

---

## String Decoding Jargon

### StringOutput
A wrapper that represents the result of a string parse. It tracks whether the string is stored on the `Tape` or is a direct slice of the input `Data` [crates/jiter/src/string_decoder.rs:27-34]().
*   **Safety**: It carries an `ascii_only` flag used to optimize Python string creation [crates/jiter/src/string_decoder.rs:44-52]().

### StringChunk
An optimization unit for string scanning.
*   **Implementation**: `StringChunk` [crates/jiter/src/string_decoder.rs:217-220]().
*   **SIMD**: On `aarch64`, `decode_string_chunk` uses SIMD instructions to scan 16 bytes at a time for the next `"` or `\` [crates/jiter/src/string_decoder.rs:207-210]().

### String Cache Mode
Determines which strings are cached as Python objects during `python_parse`.
*   **Modes**: `All` (cache everything), `Keys` (cache object keys only), `None` (no caching) [crates/jiter/src/py_string_cache.rs:10-16]().
*   **Implementation**: Controlled via `StringCacheMode` and applied through the `StringMaybeCache` trait [crates/jiter/src/py_string_cache.rs:47-53]().

---

## Number Handling

### NumberInt
An abstraction for JSON integers that handles overflow by switching from `i64` to `BigInt`.
*   **Implementation**: `enum NumberInt` [crates/jiter/src/number_decoder.rs:21-25]().
*   **Source**: [crates/jiter/src/number_decoder.rs:21-25]().

### LosslessFloat
A specialized type for Python that preserves the exact string representation of a float until conversion is requested, avoiding IEEE-754 precision loss during the initial parse [crates/jiter/src/python.rs:30-33]().

---

## Data Flow & System Mapping

### Mapping: Python Integration to Code Entities
This diagram bridges the gap between Python-space requests and the Rust-space parser implementation.

"Natural Language / Python Space" -> "Code Entity Space"
```mermaid
graph TD
    subgraph "Python Interface"
        A["jiter.from_json()"] -- calls --> B["PythonParse::python_parse"]
    end

    subgraph "Rust Orchestration"
        B -- selects --> C["PythonParser"]
        C -- uses --> D["Parser"]
        C -- uses --> E["Tape"]
    end

    subgraph "Specialized Decoders"
        D -- delegates --> F["StringDecoder"]
        D -- delegates --> G["NumberAny::decode"]
        F -- may_use --> E
    end

    subgraph "Result Construction"
        F -- returns --> H["StringOutput"]
        H -- interacts_with --> I["PyStringCache"]
        I -- produces --> J["Bound<'py, PyString>"]
    end
```
**Sources**: [crates/jiter/src/python.rs:21-77](), [crates/jiter/src/python.rs:98-121](), [crates/jiter/src/py_string_cache.rs:129-138]().

### Mapping: String Decoding Strategy
This diagram maps the logical decision-making process for decoding JSON strings to specific code functions and structures.

"Natural Language Space" -> "Code Entity Space"
```mermaid
graph TD
    subgraph "Entry Point"
        Start["JSON String Found"] --> SD["StringDecoder::decode"]
    end

    subgraph "Fast Path (No Escapes)"
        SD -- calls --> DC["decode_chunk"]
        DC -- returns --> SE["StringChunk::StringEnd"]
        SE -- result --> SO_Data["StringOutput::Data (&str)"]
    end

    subgraph "Slow Path (Escapes Found)"
        DC -- returns --> BS["StringChunk::Backslash"]
        BS -- calls --> DTT["decode_to_tape"]
        DTT -- uses --> T["Tape (Vec<u8>)"]
        DTT -- result --> SO_Tape["StringOutput::Tape (&str)"]
    end

    subgraph "Python Conversion"
        SO_Data -- "cached_py_string_maybe_ascii" --> Cache["PyStringCache"]
        SO_Tape -- "cached_py_string_maybe_ascii" --> Cache
    end
```
**Sources**: [crates/jiter/src/string_decoder.rs:109-132](), [crates/jiter/src/string_decoder.rs:135-143](), [crates/jiter/src/py_string_cache.rs:129-138]().

---

## Abbreviations Table

| Abbreviation | Meaning | Context |
| :--- | :--- | :--- |
| **MSRV** | Minimum Supported Rust Version | Currently 1.88 [Cargo.toml:16]() |
| **LTO** | Link Time Optimization | Enabled for benchmarks [Cargo.toml:20]() |
| **SIMD** | Single Instruction, Multiple Data | Used for AArch64 string/int parsing [crates/jiter/src/simd_aarch64.rs:51]() |
| **LRU** | Least Recently Used | The replacement policy for the `PyStringCache` [crates/jiter/src/py_string_cache.rs:145-146]() |

**Sources**: [Cargo.toml:16-20](), [crates/jiter/src/simd_aarch64.rs:51](), [crates/jiter/src/py_string_cache.rs:145-146]().
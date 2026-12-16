<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/jiter · page 2 Core Library · fetched 2026-11-25 -->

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


# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-Apache-2.0_WITH_LLVM-exception](LICENSE-Apache-2.0_WITH_LLVM-exception)
- [LICENSE-MIT](LICENSE-MIT)
- [ORG_CODE_OF_CONDUCT.md](ORG_CODE_OF_CONDUCT.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [crates/wasm-compose/Cargo.toml](crates/wasm-compose/Cargo.toml)
- [crates/wasm-encoder/Cargo.toml](crates/wasm-encoder/Cargo.toml)
- [crates/wasm-metadata/Cargo.toml](crates/wasm-metadata/Cargo.toml)
- [crates/wasm-mutate/Cargo.toml](crates/wasm-mutate/Cargo.toml)
- [crates/wasm-shrink/Cargo.toml](crates/wasm-shrink/Cargo.toml)
- [crates/wasm-smith/Cargo.toml](crates/wasm-smith/Cargo.toml)
- [crates/wasmparser/Cargo.toml](crates/wasmparser/Cargo.toml)
- [crates/wasmprinter/Cargo.toml](crates/wasmprinter/Cargo.toml)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wat/Cargo.toml](crates/wat/Cargo.toml)
- [crates/wit-component/Cargo.toml](crates/wit-component/Cargo.toml)
- [crates/wit-component/README.md](crates/wit-component/README.md)
- [crates/wit-parser/README.md](crates/wit-parser/README.md)
- [src/bin/wasm-tools/main.rs](src/bin/wasm-tools/main.rs)

</details>



The `wasm-tools` repository provides a comprehensive WebAssembly toolchain consisting of a unified CLI and constituent Rust libraries for low-level manipulation of WebAssembly modules and components. Maintained by the Bytecode Alliance, this toolkit serves as the foundational infrastructure for WebAssembly development, testing, and analysis workflows.

## Purpose and Architecture

The `wasm-tools` project provides both a unified CLI binary and a suite of Rust crates for WebAssembly manipulation. The system is organized into distinct functional layers:

- **CLI Layer**: The `wasm-tools` binary ([src/bin/wasm-tools/main.rs]()) provides a unified command-line interface with feature-gated subcommands
- **Core WebAssembly Processing**: Binary parsing via `wasmparser::Parser` and `wasmparser::Validator`, text format handling through `wat::parse_str()` and `wast::parser::ParseBuffer`, binary construction using `wasm-encoder::Module`, and text output via `wasmprinter::print_bytes()`
- **Component Model**: WIT parsing with `wit-parser::Resolve`, component encoding through `wit-component::ComponentEncoder`, composition via `wasm-compose`, and metadata management with `wasm-metadata`
- **Testing & Fuzzing**: Module generation using `wasm-smith::ModuleConfig`, mutation via `wasm-mutate::WasmMutate` with peephole optimization through `egg`, test case reduction with `wasm-shrink::WasmShrink`, and WIT generation using `wit-smith`
- **Utilities**: DWARF debugging support (`addr2line`), custom section manipulation (`strip`, `demangle`), and binary inspection tools (`dump`, `objdump`)

The architecture supports both standalone CLI usage and programmatic integration as Rust library dependencies. The workspace contains 35+ member crates with a coordinated versioning scheme.

Sources: [Cargo.toml:1-12](), [Cargo.toml:34-46](), [README.md:131-174](), [src/bin/wasm-tools/main.rs:54-81]()

## System Architecture

The `wasm-tools` system centers around a CLI orchestrator that coordinates multiple specialized processing subsystems. The architecture follows a layered design with shared I/O utilities and feature-gated subcommands.

### Overall System Architecture

The following diagram shows the three-tier architecture with the CLI layer at the top, core processing libraries in the middle, and specialized subsystems for components, testing, and utilities:

```mermaid
graph TB
    subgraph CLI["CLI Layer"]
        CLI_BIN["wasm-tools CLI Binary<br/>(src/bin/wasm-tools/main.rs)"]
    end
    
    subgraph CORE["Core WebAssembly Processing"]
        WAT["wat crate<br/>wat::parse_str()"]
        WAST["wast crate<br/>wast::parser::ParseBuffer"]
        WASMPARSER["wasmparser crate<br/>Parser, Validator, BinaryReader"]
        WASMPRINTER["wasmprinter crate<br/>print_bytes()"]
        WASMENCODER["wasm-encoder crate<br/>Module, Section builders"]
    end
    
    subgraph COMPONENT["Component Model"]
        WITPARSER["wit-parser crate<br/>Resolve, Package"]
        WITENCODER["wit-encoder crate<br/>WIT text generation"]
        WITCOMPONENT["wit-component crate<br/>ComponentEncoder, Linker"]
        WASMCOMPOSE["wasm-compose crate<br/>Component composition"]
    end
    
    subgraph TESTING["Testing & Fuzzing"]
        WASMSMITH["wasm-smith crate<br/>ModuleConfig"]
        WASMMUTATE["wasm-mutate crate<br/>WasmMutate, PeepholeMutator"]
        WASMSHRINK["wasm-shrink crate<br/>WasmShrink"]
        WITSMITH["wit-smith crate<br/>WIT generator"]
    end
    
    subgraph UTILITIES["Utilities"]
        WASMETADATA["wasm-metadata crate<br/>Metadata handlers"]
        WITDYLIB["wit-dylib crate<br/>Dynamic library generator"]
    end
    
    CLI_BIN --> WAT
    CLI_BIN --> WASMPARSER
    CLI_BIN --> WASMPRINTER
    CLI_BIN --> WITCOMPONENT
    CLI_BIN --> WASMSMITH
    CLI_BIN --> WASMMUTATE
    CLI_BIN --> WASMSHRINK
    CLI_BIN --> WASMETADATA
    
    WAT -.uses.-> WAST
    WASMPRINTER -.uses.-> WASMPARSER
    WITCOMPONENT -.uses.-> WITPARSER
    WITCOMPONENT -.uses.-> WASMPARSER
    WITCOMPONENT -.uses.-> WASMENCODER
    WASMCOMPOSE -.uses.-> WITCOMPONENT
    WASMSMITH -.uses.-> WASMENCODER
    WASMMUTATE -.uses.-> WASMPARSER
    WASMMUTATE -.uses.-> WASMENCODER
    WASMSHRINK -.uses.-> WASMMUTATE
    WITSMITH -.uses.-> WITENCODER
    WITDYLIB -.uses.-> WITPARSER
```

Sources: [src/bin/wasm-tools/main.rs:7-51](), [Cargo.toml:34-46](), [Cargo.toml:109-161](), [README.md:131-174]()

### CLI Command Structure

The CLI uses a macro-generated command structure defined in [src/bin/wasm-tools/main.rs:7-51]() that maps feature flags to subcommand implementations. The `subcommands!` macro generates the `WasmTools` enum with feature-gated variants:

```mermaid
graph TB
    subgraph MAIN["wasm-tools CLI"]
        MAIN_RS["main.rs<br/>WasmTools enum"]
    end
    
    subgraph CORE_CMDS["Core Wasm Commands"]
        PARSE["parse (wat2wasm alias)<br/>WAT to binary"]
        PRINT["print (wasm2wat alias)<br/>Binary to WAT"]
        VALIDATE["validate<br/>Check validity"]
        DUMP["dump<br/>Debug info"]
        STRIP["strip<br/>Remove sections"]
        DEMANGLE["demangle<br/>Symbol names"]
    end
    
    subgraph COMPONENT_CMDS["Component Commands"]
        COMPNEW["component new<br/>Core to component"]
        COMPWIT["component wit<br/>Extract WIT"]
        COMPEMBED["component embed<br/>Add metadata"]
        COMPLINK["component link<br/>Dynamic linking"]
        COMPTARGETS["component targets<br/>Conformance check"]
    end
    
    subgraph TESTING_CMDS["Testing Commands"]
        SMITH["smith<br/>Generate modules"]
        MUTATE["mutate<br/>Mutate modules"]
        SHRINK["shrink<br/>Reduce test cases"]
        WITSMITH_CMD["wit-smith<br/>Generate WIT"]
    end
    
    subgraph METADATA_CMDS["Metadata Commands"]
        METASHOW["metadata show<br/>Display metadata"]
        METAADD["metadata add<br/>Add metadata"]
        ADDR2LINE["addr2line<br/>DWARF lookup"]
    end
    
    subgraph OTHER_CMDS["Other Commands"]
        COMPOSE["compose<br/>(deprecated)"]
        COMPLETION["completion<br/>Shell completions"]
        JSONFROMWAST["json-from-wast<br/>WAST to JSON"]
        WAST_CMD["wast<br/>Validate WAST"]
    end
    
    MAIN_RS --> PARSE
    MAIN_RS --> PRINT
    MAIN_RS --> VALIDATE
    MAIN_RS --> DUMP
    MAIN_RS --> STRIP
    MAIN_RS --> DEMANGLE
    
    MAIN_RS --> COMPNEW
    MAIN_RS --> COMPWIT
    MAIN_RS --> COMPEMBED
    MAIN_RS --> COMPLINK
    MAIN_RS --> COMPTARGETS
    
    MAIN_RS --> SMITH
    MAIN_RS --> MUTATE
    MAIN_RS --> SHRINK
    MAIN_RS --> WITSMITH_CMD
    
    MAIN_RS --> METASHOW
    MAIN_RS --> METAADD
    MAIN_RS --> ADDR2LINE
    
    MAIN_RS --> COMPOSE
    MAIN_RS --> COMPLETION
    MAIN_RS --> JSONFROMWAST
    MAIN_RS --> WAST_CMD
```

Each command corresponds to a crate in the workspace and can be selectively compiled using feature flags defined in [Cargo.toml:249-316](). The CLI provides consistent I/O handling through shared utilities in the `wasm_tools` crate.

Sources: [src/bin/wasm-tools/main.rs:7-82](), [Cargo.toml:249-316](), [README.md:131-174]()

### Core Processing Libraries

The foundation consists of specialized libraries that handle different aspects of WebAssembly processing:

| Crate | Key Types/Functions | Primary Role |
|-------|-------------------|-------------|
| `wasmparser` | `Parser`, `Validator`, `BinaryReader`, `Payload`, `TypeList` | Event-driven parsing and validation with canonicalized type system |
| `wat` | `parse_str()`, `parse_file()` | Text format to binary conversion with DWARF support |
| `wast` | `WastExecute`, `QuoteWat`, `parser::ParseBuffer`, `Module` | AST representation and test file parsing for WAT/WAST |
| `wasmprinter` | `print_bytes()`, `Config` | Binary to text format conversion with validation |
| `wasm-encoder` | `Module`, `Section`, `CodeSection`, `ComponentSection` | Programmatic binary module and component construction |

Sources: [crates/wasmparser/Cargo.toml:1-14](), [crates/wat/Cargo.toml:1-14](), [crates/wast/Cargo.toml:1-14](), [crates/wasmprinter/Cargo.toml:1-14](), [crates/wasm-encoder/Cargo.toml:1-14]()

### Feature-Gated Subcommand Architecture

The CLI exposes library functionality through feature-gated subcommands that can be selectively compiled:

```mermaid
graph TD
    subgraph "Feature System (Cargo.toml)"
        default_features["default features<br>enables all subcommands"]
        feature_gates["individual features<br>validate, print, smith, etc."]
    end
    
    subgraph "CLI Subcommands"
        validate_cmd["validate<br>wasmparser::Validator"]
        parse_cmd["parse (wat2wasm alias)<br>wat::parse_str()"]
        print_cmd["print (wasm2wat alias)<br>wasmprinter::print_bytes()"]
        smith_cmd["smith<br>wasm_smith::ModuleConfig"]
        mutate_cmd["mutate<br>wasm_mutate::WasmMutate"]
        shrink_cmd["shrink<br>wasm_shrink::WasmShrink"]
        strip_cmd["strip<br>custom section removal"]
        demangle_cmd["demangle<br>symbol name processing"]
        component_cmd["component<br>wit_component operations"]
        metadata_cmd["metadata<br>wasm_metadata handlers"]
        addr2line_cmd["addr2line<br>DWARF debugging"]
        dump_cmd["dump<br>binary inspection"]
        objdump_cmd["objdump<br>section headers"]
    end
    
    feature_gates --> validate_cmd
    feature_gates --> parse_cmd
    feature_gates --> print_cmd
    feature_gates --> smith_cmd
    feature_gates --> mutate_cmd
    feature_gates --> shrink_cmd
    feature_gates --> strip_cmd
    feature_gates --> demangle_cmd
    feature_gates --> component_cmd
    feature_gates --> metadata_cmd
    feature_gates --> addr2line_cmd
    feature_gates --> dump_cmd
    feature_gates --> objdump_cmd
```

Sources: [Cargo.toml:244-308](), [src/bin/wasm-tools/main.rs:54-81]()

## Data Flow Through Core Processing Pipeline

The core parsing and validation pipeline processes WebAssembly binaries through an event-driven system that produces `wasmparser::Payload` events and maintains canonicalized type information:

### Binary Parsing and Validation Flow

```mermaid
graph LR
    subgraph INPUT["Input Formats"]
        WATTEXT["WAT Text<br/>(*.wat files)"]
        WASTTEXT["WAST Text<br/>(*.wast test files)"]
        WASMBINARY["Wasm Binary<br/>(*.wasm files)"]
    end
    
    subgraph PARSING["Parsing Layer"]
        WATLEXER["wat::Tokenizer"]
        WASTPARSER["wast::parser::ParseBuffer"]
        BINARYREADER["wasmparser::BinaryReader"]
    end
    
    subgraph IR["Intermediate Representations"]
        WASTAST["wast AST<br/>(Module, Component structs)"]
        PAYLOADS["wasmparser::Payload<br/>(event stream)"]
        TYPES["TypeList<br/>(canonicalized types)"]
    end
    
    subgraph VALIDATION["Validation & Analysis"]
        VALIDATOR["wasmparser::Validator"]
        FUNCVALIDATOR["FuncValidator"]
        OPVALIDATOR["OperatorValidator"]
    end
    
    subgraph OUTPUT["Output Formats"]
        NEWBINARY["Wasm Binary<br/>(encoded output)"]
        NEWTEXT["WAT Text<br/>(printed output)"]
    end
    
    WATTEXT --> WATLEXER
    WASTTEXT --> WASTPARSER
    WATLEXER --> WASTPARSER
    WASTPARSER --> WASTAST
    
    WASMBINARY --> BINARYREADER
    BINARYREADER --> PAYLOADS
    PAYLOADS --> VALIDATOR
    VALIDATOR --> TYPES
    VALIDATOR --> FUNCVALIDATOR
    FUNCVALIDATOR --> OPVALIDATOR
    
    WASTAST --> NEWBINARY
    WASTAST -.resolve.-> WASTAST
    TYPES --> VALIDATOR
    
    PAYLOADS --> NEWTEXT
```

This diagram illustrates bidirectional conversion between text and binary formats. Text inputs go through `wat::Tokenizer` and `wast::parser::ParseBuffer` to produce AST structures. Binary inputs flow through `wasmparser::BinaryReader` to generate `Payload` event streams. The `Validator` consumes these payloads while maintaining `TypeList` for canonicalized type information, with hierarchical validation descending to individual operators through `FuncValidator` and `OperatorValidator`.

Sources: [crates/wasmparser/Cargo.toml:22-28](), [crates/wat/Cargo.toml:22-24](), [crates/wast/Cargo.toml:22-28](), [crates/wasmprinter/Cargo.toml:19-22]()

## WebAssembly Proposal Support

The `wasm-tools` repository implements comprehensive support for WebAssembly proposals through the `WasmFeatures` system. All Stage 4+ proposals are enabled by default in validation, with experimental proposals available via feature flags.

### Feature Management System

| Feature Category | Key Proposals | Validation Status |
|-----------------|---------------|-------------------|
| **Default Enabled** | `bulk-memory`, `multi-value`, `reference-types`, `simd`, `relaxed-simd` | Always validated |
| **Component Model** | `component-model` (special case) | Enabled by default despite pre-Stage 4 |
| **Advanced Memory** | `memory64`, `multi-memory`, `custom-page-sizes` | Stage 4+ enabled, others experimental |
| **Advanced Control** | `tail-call`, `exception-handling`, `function-references` | Stage 4+ enabled |
| **Garbage Collection** | `gc`, `function-references` | Stage 4+ enabled |
| **Experimental** | `stack-switching`, `shared-everything-threads`, `wide-arithmetic` | Disabled by default |

The feature system is implemented through:
- `wasmparser::WasmFeatures` struct for validation control
- Feature flags in `Cargo.toml` for compile-time inclusion
- CLI `--features` flag for runtime configuration

Sources: [README.md:177-218](), [crates/wasmparser/Cargo.toml:73-89](), [Cargo.toml:268-275]()

## Usage Examples

Basic examples of using the `wasm-tools` CLI:

```bash
# Validate a WebAssembly file
wasm-tools validate module.wasm

# Convert a text module to binary
wasm-tools parse module.wat -o module.wasm

# Convert a binary module to text
wasm-tools print module.wasm -o module.wat

# Create a component from a core WebAssembly module
wasm-tools component new module.wasm -o component.wasm

# Extract a WIT interface from a component
wasm-tools component wit component.wasm
```

For more detailed information on specific components of the `wasm-tools` ecosystem, refer to the dedicated wiki pages:
- For details on core libraries, see [Core WebAssembly Libraries](#2)
- For information on the Component Model support, see [WebAssembly Component Model](#3)
- For testing and fuzzing capabilities, see [Testing and Fuzzing](#4)
- For practical usage guides, see [Using wasm-tools](#5)

Sources: [README.md:46-111]()

---

# Page: Crates and CLI Architecture

# Crates and CLI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-Apache-2.0_WITH_LLVM-exception](LICENSE-Apache-2.0_WITH_LLVM-exception)
- [LICENSE-MIT](LICENSE-MIT)
- [ORG_CODE_OF_CONDUCT.md](ORG_CODE_OF_CONDUCT.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [crates/wasm-compose/Cargo.toml](crates/wasm-compose/Cargo.toml)
- [crates/wasm-encoder/Cargo.toml](crates/wasm-encoder/Cargo.toml)
- [crates/wasm-metadata/Cargo.toml](crates/wasm-metadata/Cargo.toml)
- [crates/wasm-mutate/Cargo.toml](crates/wasm-mutate/Cargo.toml)
- [crates/wasm-shrink/Cargo.toml](crates/wasm-shrink/Cargo.toml)
- [crates/wasm-smith/Cargo.toml](crates/wasm-smith/Cargo.toml)
- [crates/wasmparser/Cargo.toml](crates/wasmparser/Cargo.toml)
- [crates/wasmprinter/Cargo.toml](crates/wasmprinter/Cargo.toml)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wat/Cargo.toml](crates/wat/Cargo.toml)
- [crates/wit-component/Cargo.toml](crates/wit-component/Cargo.toml)
- [crates/wit-component/README.md](crates/wit-component/README.md)
- [crates/wit-parser/README.md](crates/wit-parser/README.md)
- [src/bin/wasm-tools/main.rs](src/bin/wasm-tools/main.rs)

</details>



This document describes the workspace organization, crate structure, and CLI architecture of the wasm-tools repository. It explains how CLI subcommands map to library crates, the feature flag system that enables modular compilation, and the dependency relationships between crates.

For details about individual CLI commands and their usage patterns, see [CLI Tools Reference](#1.2). For information about feature flags and configuration structures, see [Feature Flags and Configuration](#5.2).

## Purpose and Scope

The wasm-tools repository is organized as a Cargo workspace containing multiple library crates and a single CLI binary. The CLI binary (`wasm-tools`) acts as a unified interface to functionality provided by individual library crates. This architecture allows:

- **Modular compilation**: Each CLI subcommand can be enabled/disabled via feature flags
- **Library reuse**: Core functionality is available as standalone crates on crates.io
- **Coordinated versioning**: All crates are released together with synchronized versions

## Workspace Structure

The repository is defined as a Cargo workspace in [Cargo.toml:34-46](), with the main CLI package and multiple member crates:

```mermaid
graph TB
    subgraph "Workspace Root"
        MAIN["wasm-tools<br/>(CLI Binary)<br/>Version: 1.X.Y"]
    end
    
    subgraph "Core Processing Crates"
        WASMPARSER["wasmparser<br/>Version: 0.X.Y"]
        WAT["wat<br/>Version: 1.X.Y"]
        WAST["wast<br/>Version: X.0.Y"]
        WASMPRINTER["wasmprinter<br/>Version: 0.X.Y"]
        WASMENCODER["wasm-encoder<br/>Version: 0.X.Y"]
    end
    
    subgraph "Component Model Crates"
        WITPARSER["wit-parser<br/>Version: 0.X.Y"]
        WITENCODER["wit-encoder<br/>Version: 0.X.Y"]
        WITCOMPONENT["wit-component<br/>Version: 0.X.Y"]
        WASMCOMPOSE["wasm-compose<br/>Version: 0.X.Y"]
        WITDYLIB["wit-dylib<br/>Version: 0.X.Y"]
    end
    
    subgraph "Testing/Fuzzing Crates"
        WASMSMITH["wasm-smith<br/>Version: 0.X.Y"]
        WASMMUTATE["wasm-mutate<br/>Version: 0.X.Y"]
        WASMSHRINK["wasm-shrink<br/>Version: 0.X.Y"]
        WITSMITH["wit-smith<br/>Version: 0.X.Y"]
    end
    
    subgraph "Utility Crates"
        WASMMETADATA["wasm-metadata<br/>Version: 0.X.Y"]
        JSONFROMWAST["json-from-wast<br/>Version: 0.X.Y"]
    end
    
    subgraph "Workspace Members (Not Published)"
        CAPI["crates/c-api"]
        FUZZSTATS["crates/fuzz-stats"]
        WASMWAVE["crates/wasm-wave"]
        PLAYGROUND["playground/component"]
    end
    
    MAIN -.depends on.-> WASMPARSER
    MAIN -.depends on.-> WAT
    MAIN -.depends on.-> WASMPRINTER
```

**Sources:** [Cargo.toml:1-46](), [Cargo.toml:109-161]()

## CLI Subcommand Architecture

The CLI uses a code generation macro to define all subcommands. Each subcommand is gated behind a feature flag, allowing selective compilation.

### Subcommand Definition Pattern

[src/bin/wasm-tools/main.rs:7-52]() defines the `subcommands!` macro that generates:
- A `WasmTools` enum with variants for each subcommand
- Feature flag guards (`#[cfg(feature = "...")]`) for each variant
- Dispatch logic to call the appropriate `run()` method

```mermaid
graph LR
    subgraph "main.rs Structure"
        MACRO["subcommands! macro"]
        ENUM["WasmTools enum"]
        RUN["run() dispatch"]
        
        MACRO --> ENUM
        ENUM --> RUN
    end
    
    subgraph "Generated Variants"
        PARSE["Parse"]
        VALIDATE["Validate"]
        PRINT["Print"]
        SMITH["Smith"]
        COMPONENT["Component"]
        METADATA["Metadata"]
    end
    
    RUN --> PARSE
    RUN --> VALIDATE
    RUN --> PRINT
    RUN --> SMITH
    RUN --> COMPONENT
    RUN --> METADATA
```

**Sources:** [src/bin/wasm-tools/main.rs:7-82]()

### Complete CLI Command Mapping

The following table shows all CLI subcommands, their associated feature flags, and the crates they depend on:

| CLI Command | Feature Flag | Primary Crate | Additional Dependencies |
|-------------|-------------|---------------|------------------------|
| `parse` | `parse` | `wat` | - |
| `validate` | `validate` | `wasmparser` | `rayon`, `addr2line`, `gimli`, `bitflags` |
| `print` | `print` | `wasmprinter` | - |
| `smith` | `smith` | `wasm-smith` | `arbitrary`, `serde`, `serde_json` |
| `shrink` | `shrink` | `wasm-shrink` | `is_executable` |
| `mutate` | `mutate` | `wasm-mutate` | - |
| `dump` | `dump` | (built-in) | - |
| `objdump` | `objdump` | (built-in) | - |
| `strip` | `strip` | (built-in) | `wasm-encoder`, `regex` |
| `compose` | `compose` | `wasm-compose` | - |
| `demangle` | `demangle` | (built-in) | `rustc-demangle`, `cpp_demangle`, `wasm-encoder` |
| `component new` | `component` | `wit-component` | `wit-parser`, `wit-encoder`, `wast` |
| `component wit` | `component` | `wit-component` | (same as above) |
| `component embed` | `component` | `wit-component` | (same as above) |
| `component link` | `component` | `wit-component` | (same as above) |
| `component targets` | `component` | `wit-component` | (same as above) |
| `metadata show` | `metadata` | `wasm-metadata` | `serde_json` |
| `metadata add` | `metadata` | `wasm-metadata` | (same as above) |
| `wit-smith` | `wit-smith` | `wit-smith` | `arbitrary` |
| `addr2line` | `addr2line` | (built-in) | `addr2line`, `gimli` |
| `completion` | `completion` | (built-in) | `clap_complete` |
| `json-from-wast` | `json-from-wast` | `json-from-wast` | `wast`, `serde_json` |
| `wast` | `wast` | `wast` | `wasm-encoder`, `pretty_assertions` |
| `wit-dylib` | `wit-dylib` | `wit-dylib` | `wit-parser`, `wit-component` |

**Sources:** [Cargo.toml:249-316](), [src/bin/wasm-tools/main.rs:54-82](), [README.md:136-159]()

## Feature Flag System

The feature flag architecture allows users to selectively compile only the functionality they need, reducing binary size and compile time.

### Default Features

[Cargo.toml:250-271]() defines the default feature set:

```toml
default = [
  'shrink', 'smith', 'mutate', 'validate', 'print', 'parse',
  'dump', 'objdump', 'strip', 'compose', 'demangle', 'component',
  'metadata', 'wit-smith', 'addr2line', 'completion',
  'json-from-wast', 'wast', 'wit-dylib',
]
```

### Feature Dependency Graph

Features can depend on other features and on external crates. For example, the `validate` feature requires:

```mermaid
graph TB
    VALIDATE["validate feature"]
    
    VALIDATE --> RAYON["rayon crate"]
    VALIDATE --> ADDR2LINE["addr2line crate"]
    VALIDATE --> GIMLI["gimli crate"]
    VALIDATE --> BITFLAGS["bitflags crate"]
    VALIDATE --> WASMPARSER_VALIDATE["wasmparser/validate"]
    VALIDATE --> WASMPARSER_FEATURES["wasmparser/features"]
    
    WAST_FEAT["wast feature"]
    WAST_FEAT --> VALIDATE
    WAST_FEAT --> DUMP["dump feature"]
    WAST_FEAT --> JSON["json-from-wast feature"]
```

**Sources:** [Cargo.toml:273-316]()

### Feature Flag Usage Example

Users can customize which features to build:

```bash
# Build with only parse and print
cargo build --no-default-features --features parse,print

# Build everything except fuzzing tools
cargo build --features default --no-default-features \
  --features "parse,validate,print,component,metadata"
```

## Core Crate Dependencies

The following diagram shows the dependency relationships between major library crates:

```mermaid
graph TB
    subgraph "Foundation Layer"
        WASMENCODER["wasm-encoder<br/>(Binary Builder)"]
        WASMPARSER["wasmparser<br/>(Binary Parser & Validator)"]
    end
    
    subgraph "Text Format Layer"
        WAST["wast<br/>(Text Format AST)"]
        WAT["wat<br/>(Text to Binary)"]
        WASMPRINTER["wasmprinter<br/>(Binary to Text)"]
    end
    
    subgraph "Component Model Layer"
        WITPARSER["wit-parser<br/>(WIT Parser)"]
        WITENCODER["wit-encoder<br/>(WIT Generator)"]
        WITCOMPONENT["wit-component<br/>(Component Builder)"]
        WASMCOMPOSE["wasm-compose<br/>(Composition)"]
        WITDYLIB["wit-dylib<br/>(Dynamic Library)"]
    end
    
    subgraph "Testing Layer"
        WASMSMITH["wasm-smith<br/>(Generator)"]
        WASMMUTATE["wasm-mutate<br/>(Mutator)"]
        WASMSHRINK["wasm-shrink<br/>(Reducer)"]
        WITSMITH["wit-smith<br/>(WIT Generator)"]
    end
    
    subgraph "Metadata Layer"
        WASMMETADATA["wasm-metadata<br/>(Metadata Handler)"]
    end
    
    WAT --> WAST
    WASMPRINTER --> WASMPARSER
    
    WITCOMPONENT --> WITPARSER
    WITCOMPONENT --> WASMPARSER
    WITCOMPONENT --> WASMENCODER
    WITCOMPONENT --> WASMMETADATA
    
    WASMCOMPOSE --> WITCOMPONENT
    WITDYLIB --> WITPARSER
    WITDYLIB --> WITCOMPONENT
    
    WASMSMITH --> WASMENCODER
    WASMMUTATE --> WASMPARSER
    WASMMUTATE --> WASMENCODER
    WASMSHRINK --> WASMMUTATE
    
    WITSMITH --> WITENCODER
    
    WASMMETADATA --> WASMENCODER
    WASMMETADATA --> WASMPARSER
```

**Sources:** [Cargo.toml:146-161](), [crates/wasmprinter/Cargo.toml:19-22](), [crates/wit-component/Cargo.toml:22-35](), [crates/wasm-compose/Cargo.toml:17-30]()

### Core Crate Responsibilities

#### wasmparser
[crates/wasmparser/Cargo.toml:1-94]() - Event-driven binary parser and validator. Features include:
- `validate` - Enable validation logic (default)
- `component-model` - Support component model (default)
- `features` - Runtime WebAssembly feature configuration (default)
- `hash-collections` - Use hash-based collections (default)
- `simd` - SIMD instruction support (default)

#### wasm-encoder
[crates/wasm-encoder/Cargo.toml:1-44]() - Low-level binary encoder for constructing WebAssembly modules programmatically. Features:
- `std` - Standard library support (default)
- `component-model` - Component model encoding (default)
- `wasmparser` - Enable conversions from `wasmparser` types

#### wat/wast
[crates/wat/Cargo.toml:1-35]() and [crates/wast/Cargo.toml:1-60]() - Text format handling:
- `wat` - High-level API for parsing text to binary (depends on `wast`)
- `wast` - Full AST for text format, supports both WAT and WAST (test suite format)
- `wasm-module` feature - Core module support (default in `wast`)
- `component-model` feature - Component text format (default in both)

#### wit-component
[crates/wit-component/Cargo.toml:1-62]() - Bridge between WIT interfaces and components:
- Parses WIT files and embeds them as component-type sections
- Transforms core modules into components
- Extracts WIT interfaces from components
- Features: `dummy-module`, `wat`, `semver-check`

## Versioning Scheme

The repository uses a coordinated versioning scheme described in [README.md:256-279]():

| Package Type | Version Pattern | Example |
|-------------|----------------|---------|
| CLI (`wasm-tools`) | `1.X.Y` | `1.245.1` |
| `wat` crate | `1.X.Y` | `1.245.1` |
| `wast` crate | `X.0.Y` | `245.0.1` |
| All other crates | `0.X.Y` | `0.245.1` |

The `X` component is synchronized across all crates for each release. The `Y` component (patch version) also matches across all crates in a release.

**Stability Guarantees:**
- CLI and `wat` use `1.x` to indicate API stability
- Other crates use `0.x` to indicate evolving APIs (no semver guarantees between releases)
- All crates are production-ready despite version numbers

**Sources:** [README.md:256-285](), [Cargo.toml:87-108]()

## Build Configuration

### Workspace-Level Configuration

[Cargo.toml:87-108]() defines workspace-wide settings:

```toml
[workspace.package]
edition = '2021'
license = "Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT"
version = "0.245.1"
rust-version = "1.82.0"  # Current stable minus 10
```

The MSRV (Minimum Supported Rust Version) policy is intentionally conservative (stable minus 10) to ensure broad compatibility.

### Lint Configuration

[Cargo.toml:48-86]() defines workspace-level lints that are inherited by all crates via `[lints] workspace = true`:

```rust
// Key lints enabled:
unsafe_code = "deny"                 // No unsafe code allowed
unused_extern_crates = 'warn'        // Warn on unused dependencies
keyword_idents_2024 = 'warn'         // Rust 2024 compatibility
clone_on_copy = 'warn'               // Clippy performance lints
```

**Sources:** [Cargo.toml:31-86]()

## Conditional Compilation

Some features are platform-specific. For example, `shrink` is disabled on WebAssembly targets:

[src/bin/wasm-tools/main.rs:61-64]():
```rust
(shrink, "shrink" #[cfg(not(target_family = "wasm"))])
```

This is because `wasm-shrink` needs to execute predicates in separate processes, which isn't supported in WebAssembly environments.

**Sources:** [src/bin/wasm-tools/main.rs:54-82](), [crates/wasm-shrink/Cargo.toml:1-30]()

## CLI Entry Point Structure

The main CLI binary is defined in [src/bin/wasm-tools/main.rs:1-156](). Key components:

### WasmTools Enum
Generated by the `subcommands!` macro [src/bin/wasm-tools/main.rs:18-50](), this enum:
- Has one variant per subcommand
- Each variant contains the subcommand's `Opts` struct
- Implements `run()` to dispatch to the appropriate subcommand
- Implements `general_opts()` to access common CLI options

### Main Function Flow
[src/bin/wasm-tools/main.rs:87-110]():

```mermaid
graph TB
    START["main()"]
    PARSE["Parse CLI args<br/>WasmTools::parse()"]
    INIT["Initialize logger<br/>general_opts().init_logger()"]
    RUN["Execute command<br/>args.run()"]
    SUCCESS["Return ExitCode::SUCCESS"]
    ERROR["Handle error<br/>print_error()"]
    FAIL["Return ExitCode::FAILURE"]
    
    START --> PARSE
    PARSE --> INIT
    INIT --> RUN
    RUN -->|"Ok(())"| SUCCESS
    RUN -->|"Err(e)"| ERROR
    ERROR --> FAIL
```

**Sources:** [src/bin/wasm-tools/main.rs:87-150]()

## Publishing and Release Artifacts

### Crate Publishing

The workspace is configured to publish crates to crates.io with synchronized versions. The publishing process is automated via GitHub Actions [.github/workflows/publish.yml]() and uses [ci/publish.rs]() for version bumping and publishing.

### Binary Distribution

[Cargo.toml:16-29]() configures `cargo-binstall` metadata for precompiled binary distribution:

```toml
[package.metadata.binstall]
pkg-url = "{repo}/releases/download/v{version}/{name}-{version}-{target-arch}-{target-family}{archive-suffix}"
bin-dir = "{name}-{version}-{target-arch}-{target-family}/{bin}{binary-ext}"
pkg-fmt = "tgz"
```

Platform-specific overrides handle naming differences (e.g., macOS uses custom naming).

**Sources:** [Cargo.toml:16-29](), [README.md:11-32]()

## Summary

The wasm-tools repository demonstrates a well-organized workspace architecture:

1. **Modular Crates**: Core functionality split into focused library crates
2. **Unified CLI**: Single binary providing access to all tools via subcommands
3. **Feature Flags**: Granular control over compilation to optimize binary size
4. **Coordinated Versioning**: Synchronized releases across all crates
5. **Platform Awareness**: Conditional compilation for platform-specific features
6. **Distribution**: Support for both crate publishing and binary distribution

This architecture enables both programmatic usage (via individual crates) and command-line usage (via the unified CLI), while maintaining a clean dependency structure and build-time flexibility.

---

# Page: CLI Tools Reference

# CLI Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-Apache-2.0_WITH_LLVM-exception](LICENSE-Apache-2.0_WITH_LLVM-exception)
- [LICENSE-MIT](LICENSE-MIT)
- [ORG_CODE_OF_CONDUCT.md](ORG_CODE_OF_CONDUCT.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [crates/wasm-compose/Cargo.toml](crates/wasm-compose/Cargo.toml)
- [crates/wasm-encoder/Cargo.toml](crates/wasm-encoder/Cargo.toml)
- [crates/wasm-metadata/Cargo.toml](crates/wasm-metadata/Cargo.toml)
- [crates/wasm-mutate/Cargo.toml](crates/wasm-mutate/Cargo.toml)
- [crates/wasm-shrink/Cargo.toml](crates/wasm-shrink/Cargo.toml)
- [crates/wasm-smith/Cargo.toml](crates/wasm-smith/Cargo.toml)
- [crates/wasmparser/Cargo.toml](crates/wasmparser/Cargo.toml)
- [crates/wasmprinter/Cargo.toml](crates/wasmprinter/Cargo.toml)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wat/Cargo.toml](crates/wat/Cargo.toml)
- [crates/wit-component/Cargo.toml](crates/wit-component/Cargo.toml)
- [crates/wit-component/README.md](crates/wit-component/README.md)
- [crates/wit-parser/README.md](crates/wit-parser/README.md)
- [src/bin/wasm-tools/main.rs](src/bin/wasm-tools/main.rs)

</details>



This document provides a comprehensive reference for all CLI subcommands available in the `wasm-tools` binary. Each command includes its purpose, common usage patterns, and key options. The commands are organized by functional category for easy navigation.

## CLI Command Structure Overview

The `wasm-tools` binary provides a unified interface to multiple WebAssembly processing tools. Commands are organized into functional categories and can be selectively enabled through Cargo features.

```mermaid
graph TB
    CLI["wasm-tools"] --> Core["Core Operations"]
    CLI --> Component["Component Model"]
    CLI --> Testing["Testing & Generation"]
    CLI --> Inspection["Inspection & Debug"]
    CLI --> Utilities["Utilities"]
    
    Core --> parse["parse"]
    Core --> validate["validate"]
    Core --> print["print"]
    
    Component --> compnew["component new"]
    Component --> compwit["component wit"]
    Component --> compembed["component embed"]
    Component --> complink["component link"]
    Component --> comptargets["component targets"]
    Component --> compunbundle["component unbundle"]
    
    Testing --> smith["smith"]
    Testing --> mutate["mutate"]
    Testing --> shrink["shrink"]
    Testing --> witsmith["wit-smith"]
    
    Inspection --> dump["dump"]
    Inspection --> objdump["objdump"]
    Inspection --> addr2line["addr2line"]
    Inspection --> demangle["demangle"]
    
    Utilities --> strip["strip"]
    Utilities --> compose["compose"]
    Utilities --> metashow["metadata show"]
    Utilities --> metaadd["metadata add"]
    Utilities --> completion["completion"]
    Utilities --> jsonfromwast["json-from-wast"]
    Utilities --> wast["wast"]
    Utilities --> witdylib["wit-dylib"]
```

**Sources:** [src/bin/wasm-tools/main.rs:54-82](), [README.md:130-159]()

## General CLI Conventions

All `wasm-tools` subcommands follow consistent conventions for input/output and configuration:

| Convention | Behavior |
|------------|----------|
| Input | Read from stdin if no file argument provided |
| Output | Write to stdout if `-o`/`--output` not specified |
| Binary Output | Not printed to TTY by default (requires `-o` or pipe) |
| Text Format | Use `-t` or `--wat` flag to output WAT instead of binary |
| Logging | Use `-v` or `--verbose` flag (can be repeated: `-vvv`) |
| Color | Enabled by default for TTY, configure with `--color` |
| Help | Use `-h` for short help, `--help` for long help |

**Sources:** [README.md:113-129]()

## Command Aliases

Several commands provide convenient aliases matching common toolchain naming patterns:

| Command | Alias | Purpose |
|---------|-------|---------|
| `wasm-tools parse` | `wat2wasm` | WAT to binary conversion |
| `wasm-tools print` | `wasm2wat` | Binary to WAT conversion |
| `wasm-tools json-from-wast` | `wast2json` | WAST to JSON conversion |

**Sources:** [src/bin/wasm-tools/main.rs:55-80]()

## Core WebAssembly Operations

These commands perform fundamental operations on WebAssembly modules: parsing text format, validating binary format, and converting between representations.

### wasm-tools parse

**Alias:** `wat2wasm`

**Purpose:** Convert WebAssembly text format (WAT) to binary format.

**Common Usage:**
```sh
# Convert WAT file to binary
$ wasm-tools parse input.wat -o output.wasm

# Parse from stdin and write to stdout
$ cat input.wat | wasm-tools parse > output.wasm

# Validate syntax without writing output
$ wasm-tools parse input.wat > /dev/null
```

**Key Options:**
- `-o, --output <file>` - Write output to file
- Input files are automatically detected as WAT or WAST format

**Underlying Crate:** [wat](https://crates.io/crates/wat)

**Sources:** [README.md:139](), [Cargo.toml:173]()

---

### wasm-tools validate

**Purpose:** Validate WebAssembly modules and components, checking structure and semantics according to the WebAssembly specification.

**Common Usage:**
```sh
# Validate a binary WebAssembly file
$ wasm-tools validate module.wasm

# Validate with specific features enabled
$ wasm-tools validate module.wasm --features=exception-handling

# Validate with a feature disabled
$ wasm-tools validate module.wasm --features=-simd

# Validate from stdin
$ cat module.wasm | wasm-tools validate

# Validate a component
$ wasm-tools validate component.wasm
```

**Key Options:**
- `--features <features>` - Enable or disable WebAssembly proposals (prefix with `-` to disable)
- Accepts both `.wasm` binary and `.wat` text formats

**Underlying Crate:** [wasmparser](https://crates.io/crates/wasmparser)

**Sources:** [README.md:138](), [Cargo.toml:172](), [Cargo.toml:274-281]()

---

### wasm-tools print

**Alias:** `wasm2wat`

**Purpose:** Convert WebAssembly binary format to text format (WAT).

**Common Usage:**
```sh
# Print binary to text format on stdout
$ wasm-tools print module.wasm

# Convert binary to WAT file
$ wasm-tools print module.wasm -o module.wat

# Print a component
$ wasm-tools print component.wasm

# Pipe through for inspection
$ wasm-tools print module.wasm | less
```

**Key Options:**
- `-o, --output <file>` - Write output to file
- Works with both core modules and components

**Underlying Crate:** [wasmprinter](https://crates.io/crates/wasmprinter)

**Sources:** [README.md:140](), [Cargo.toml:180]()

---

## Component Model Commands

Commands for working with the WebAssembly Component Model, including creating components, extracting WIT interfaces, and managing component metadata.

### wasm-tools component new

**Purpose:** Create a WebAssembly component from a core WebAssembly module.

**Common Usage:**
```sh
# Convert a core module to a component
$ wasm-tools component new module.wasm -o component.wasm

# Convert with WASI adapter
$ wasm-tools component new module.wasm -o component.wasm \
    --adapt wasi_snapshot_preview1.reactor.wasm

# Specify adapter with name
$ wasm-tools component new module.wasm -o component.wasm \
    --adapt wasi_snapshot_preview1=adapter.wasm
```

**Key Options:**
- `--adapt <adapter>` - Provide adapter modules for legacy imports
- `-o, --output <file>` - Output component file
- Requires WIT metadata embedded in the core module

**Underlying Crate:** [wit-component](https://crates.io/crates/wit-component)

**Sources:** [README.md:149](), [README.md:105-111](), [Cargo.toml:208]()

---

### wasm-tools component wit

**Purpose:** Extract WIT (WebAssembly Interface Type) interface from a component or encode WIT to binary format.

**Common Usage:**
```sh
# Extract WIT from a component
$ wasm-tools component wit component.wasm

# Extract and save to file
$ wasm-tools component wit component.wasm -o interface.wit

# Convert WIT directory to binary-encoded format
$ wasm-tools component wit ./wit-dir -t

# Convert WIT to JSON
$ wasm-tools component wit ./wit-dir --json

# Encode WIT to binary component type
$ wasm-tools component wit ./wit-dir --wasm -o wit.wasm
```

**Key Options:**
- `-o, --output <file>` - Write output to file
- `-t, --wat` - Output text format
- `--json` - Output JSON representation
- `--wasm` - Output binary-encoded WIT package

**Underlying Crate:** [wit-component](https://crates.io/crates/wit-component)

**Sources:** [README.md:150](), [README.md:92-104](), [crates/wit-component/README.md:47-69]()

---

### wasm-tools component embed

**Purpose:** Embed a `component-type` custom section into a core WebAssembly module.

**Common Usage:**
```sh
# Embed WIT metadata from file
$ wasm-tools component embed interface.wit --world myworld module.wasm -o module.wasm

# Embed from WIT directory
$ wasm-tools component embed ./wit-dir --world myworld module.wasm -o module.wasm
```

**Key Options:**
- `--world <name>` - Specify which WIT world to use
- `-o, --output <file>` - Output file

**Underlying Crate:** [wit-component](https://crates.io/crates/wit-component)

**Sources:** [README.md:151](), [crates/wit-component/README.md:71-85]()

---

### wasm-tools component link

**Purpose:** Dynamically link WebAssembly components together.

**Common Usage:**
```sh
# Link components together
$ wasm-tools component link component1.wasm component2.wasm -o linked.wasm
```

**Underlying Crate:** [wit-component](https://crates.io/crates/wit-component)

**Sources:** Diagram 5 in architecture overview

---

### wasm-tools component targets

**Purpose:** Check if a component conforms to target world requirements.

**Common Usage:**
```sh
# Check conformance against a target world
$ wasm-tools component targets component.wasm
```

**Underlying Crate:** [wit-component](https://crates.io/crates/wit-component)

**Sources:** Diagram 3 in architecture overview

---

### wasm-tools component unbundle

**Purpose:** Extract core WebAssembly modules from a component.

**Common Usage:**
```sh
# Extract modules from a component
$ wasm-tools component unbundle component.wasm -o output-dir
```

**Underlying Crate:** [wit-component](https://crates.io/crates/wit-component)

**Sources:** [README.md:152]()

---

## Testing and Generation Commands

Commands for generating, mutating, and reducing WebAssembly test cases. These are primarily used for fuzzing and testing WebAssembly implementations.

### wasm-tools smith

**Purpose:** Generate random valid WebAssembly modules from input seeds, useful for fuzzing and testing.

**Common Usage:**
```sh
# Generate a random module
$ wasm-tools smith -o random.wasm

# Generate from specific seed
$ wasm-tools smith --seed 12345 -o module.wasm

# Generate and print as text
$ wasm-tools smith -t

# Generate with configuration
$ wasm-tools smith --config config.json -o module.wasm
```

**Key Options:**
- `--seed <n>` - Use specific random seed
- `-t, --wat` - Output text format
- `--config <file>` - JSON configuration for generation features
- `-o, --output <file>` - Output file

**Underlying Crate:** [wasm-smith](https://crates.io/crates/wasm-smith)

**Sources:** [README.md:141](), [Cargo.toml:187](), [Cargo.toml:284]()

---

### wasm-tools mutate

**Purpose:** Mutate an existing WebAssembly module to produce a new valid module, useful for differential fuzzing.

**Common Usage:**
```sh
# Mutate a module
$ wasm-tools mutate input.wasm -o mutated.wasm

# Mutate with specific seed
$ wasm-tools mutate input.wasm --seed 789 -o mutated.wasm

# Mutate and output as text
$ wasm-tools mutate input.wasm -t

# Mutate and validate output
$ wasm-tools mutate input.wasm | wasm-tools validate
```

**Key Options:**
- `--seed <n>` - Random seed for mutation
- `-t, --wat` - Output text format
- `-o, --output <file>` - Output file

**Underlying Crate:** [wasm-mutate](https://crates.io/crates/wasm-mutate)

**Sources:** [README.md:142](), [Cargo.toml:193](), [Cargo.toml:286]()

---

### wasm-tools shrink

**Purpose:** Reduce a WebAssembly module to a minimal test case while preserving a predicate (e.g., triggering a bug).

**Common Usage:**
```sh
# Shrink module while predicate holds
$ wasm-tools shrink input.wasm --predicate ./test.sh -o minimal.wasm

# Shrink with predicate command
$ wasm-tools shrink input.wasm --predicate "validator --check-bug" -o minimal.wasm
```

**Key Options:**
- `--predicate <cmd>` - Command that returns 0 if property still holds
- `-o, --output <file>` - Output minimal test case

**Underlying Crate:** [wasm-shrink](https://crates.io/crates/wasm-shrink)

**Note:** Not available on WASM targets (requires process spawning)

**Sources:** [README.md:143](), [Cargo.toml:190](), [Cargo.toml:285](), [src/bin/wasm-tools/main.rs:61-64]()

---

### wasm-tools wit-smith

**Purpose:** Generate random WIT (WebAssembly Interface Type) documents for testing.

**Common Usage:**
```sh
# Generate random WIT
$ wasm-tools wit-smith -o random.wit

# Generate with seed
$ wasm-tools wit-smith --seed 456 -o interface.wit
```

**Key Options:**
- `--seed <n>` - Random seed for generation
- `-o, --output <file>` - Output file

**Underlying Crate:** [wit-smith](https://crates.io/crates/wit-smith)

**Sources:** [README.md:241](), [Cargo.toml:217](), [Cargo.toml:301]()

---

## Inspection and Debugging Commands

Commands for inspecting module structure, debugging information, and symbol information.

### wasm-tools dump

**Purpose:** Print low-level debugging information about a WebAssembly binary's structure.

**Common Usage:**
```sh
# Dump module structure
$ wasm-tools dump module.wasm

# Dump to file
$ wasm-tools dump module.wasm -o debug.txt
```

**Key Options:**
- `-o, --output <file>` - Write output to file

**Sources:** [README.md:144](), [Cargo.toml:287-288]()

---

### wasm-tools objdump

**Purpose:** Print section headers and metadata about a WebAssembly binary.

**Common Usage:**
```sh
# Show section headers
$ wasm-tools objdump module.wasm

# List custom sections
$ wasm-tools objdump module.wasm
```

**Key Options:**
- Shows section names, sizes, and offsets

**Sources:** [README.md:145](), [Cargo.toml:288]()

---

### wasm-tools addr2line

**Purpose:** Translate WebAssembly offsets to source file locations using DWARF debug information.

**Common Usage:**
```sh
# Look up source location for offset
$ wasm-tools addr2line module.wasm 0x1234

# Multiple offsets
$ wasm-tools addr2line module.wasm 0x1234 0x5678
```

**Key Options:**
- Takes offset arguments in hexadecimal
- Requires DWARF debug information in the module

**Sources:** [README.md:155](), [Cargo.toml:220-221](), [Cargo.toml:302]()

---

### wasm-tools demangle

**Purpose:** Demangle Rust and C++ symbol names in the `name` custom section.

**Common Usage:**
```sh
# Demangle symbols in module
$ wasm-tools demangle module.wasm -o demangled.wasm

# Demangle and print
$ wasm-tools demangle module.wasm | wasm-tools print

# Chain with other commands
$ wasm-tools demangle input.wasm | wasm-tools strip | wasm-tools objdump
```

**Key Options:**
- `-o, --output <file>` - Output file
- Modifies the `name` section in-place

**Sources:** [README.md:147](), [README.md:84-87](), [Cargo.toml:203-204](), [Cargo.toml:291]()

---

## Utility Commands

Miscellaneous utility commands for module manipulation, metadata handling, and tooling support.

### wasm-tools strip

**Purpose:** Remove custom sections from WebAssembly modules.

**Common Usage:**
```sh
# Strip all custom sections
$ wasm-tools strip module.wasm -o stripped.wasm

# Strip specific sections
$ wasm-tools strip module.wasm --delete name -o output.wasm

# Keep only specific sections
$ wasm-tools strip module.wasm --keep name -o output.wasm
```

**Key Options:**
- `--delete <section>` - Remove specific custom section
- `--keep <section>` - Keep only specified custom sections
- `-o, --output <file>` - Output file

**Sources:** [README.md:146](), [Cargo.toml:196-197](), [Cargo.toml:289]()

---

### wasm-tools compose

**Purpose:** Compose WebAssembly components together.

**Status:** Deprecated - use `wasm-tools component link` instead

**Common Usage:**
```sh
# Compose components (deprecated)
$ wasm-tools compose component1.wasm component2.wasm -o composed.wasm
```

**Underlying Crate:** [wasm-compose](https://crates.io/crates/wasm-compose)

**Sources:** [README.md:148](), [Cargo.toml:200](), [Cargo.toml:290]()

---

### wasm-tools metadata show

**Purpose:** Display name and producer metadata embedded in a WebAssembly module or component.

**Common Usage:**
```sh
# Show all metadata
$ wasm-tools metadata show module.wasm

# Show in JSON format
$ wasm-tools metadata show module.wasm --json
```

**Key Options:**
- `--json` - Output in JSON format

**Underlying Crate:** [wasm-metadata](https://crates.io/crates/wasm-metadata)

**Sources:** [README.md:153](), [Cargo.toml:213](), [Cargo.toml:300]()

---

### wasm-tools metadata add

**Purpose:** Add name or producer metadata to a WebAssembly module or component.

**Common Usage:**
```sh
# Add module name
$ wasm-tools metadata add module.wasm --name "my-module" -o output.wasm

# Add language metadata
$ wasm-tools metadata add module.wasm \
    --language "Rust" --language-version "1.70.0" \
    -o output.wasm

# Add processed-by tool
$ wasm-tools metadata add module.wasm \
    --processed-by "my-tool" --processed-by-version "1.0" \
    -o output.wasm
```

**Key Options:**
- `--name <name>` - Set module/component name
- `--language <lang>` - Add language metadata
- `--language-version <ver>` - Language version
- `--processed-by <tool>` - Tool name
- `--processed-by-version <ver>` - Tool version
- `-o, --output <file>` - Output file

**Underlying Crate:** [wasm-metadata](https://crates.io/crates/wasm-metadata)

**Sources:** [README.md:154](), [Cargo.toml:213](), [Cargo.toml:300]()

---

### wasm-tools completion

**Purpose:** Generate shell completion scripts for the `wasm-tools` CLI.

**Common Usage:**
```sh
# Generate bash completion
$ wasm-tools completion bash > wasm-tools.bash
$ source wasm-tools.bash

# Generate zsh completion
$ wasm-tools completion zsh > _wasm-tools

# Generate fish completion
$ wasm-tools completion fish > wasm-tools.fish
```

**Key Options:**
- Accepts shell type: `bash`, `zsh`, `fish`, `powershell`, `elvish`

**Sources:** [README.md:156](), [Cargo.toml:166](), [Cargo.toml:303]()

---

### wasm-tools json-from-wast

**Alias:** `wast2json`

**Purpose:** Convert WAST (WebAssembly Script Test) files to JSON format for test harnesses.

**Common Usage:**
```sh
# Convert WAST to JSON
$ wasm-tools json-from-wast test.wast -o test.json

# Convert from stdin
$ cat test.wast | wasm-tools json-from-wast > test.json
```

**Key Options:**
- `-o, --output <file>` - Output JSON file

**Sources:** [README.md:157](), [Cargo.toml:227](), [Cargo.toml:304]()

---

### wasm-tools wast

**Purpose:** Validate WAST (WebAssembly Script Test) file structure and execute test assertions.

**Common Usage:**
```sh
# Validate WAST file
$ wasm-tools wast test.wast

# Validate from stdin
$ cat test.wast | wasm-tools wast
```

**Key Options:**
- Executes assertions in the WAST file
- Reports any validation or assertion failures

**Sources:** [README.md:158](), [Cargo.toml:224](), [Cargo.toml:305-316]()

---

### wasm-tools wit-dylib

**Purpose:** Generate dynamic library bindings from WIT interfaces.

**Common Usage:**
```sh
# Generate dylib from WIT
$ wasm-tools wit-dylib interface.wit -o library
```

**Underlying Crate:** [wit-dylib](https://crates.io/crates/wit-dylib)

**Sources:** [Cargo.toml:230](), [Cargo.toml:316]()

---

## Feature-Based Compilation

The `wasm-tools` binary can be built with selective features to reduce binary size and compilation time. Each CLI subcommand is gated behind a Cargo feature flag.

### Available Feature Flags

| Feature Flag | Enabled By Default | CLI Commands | Primary Dependencies |
|--------------|-------------------|--------------|---------------------|
| `parse` | Yes | `parse` | `wat` |
| `print` | Yes | `print` | `wasmprinter` |
| `validate` | Yes | `validate` | `wasmparser`, `rayon` |
| `smith` | Yes | `smith` | `wasm-smith`, `arbitrary` |
| `mutate` | Yes | `mutate` | `wasm-mutate` |
| `shrink` | Yes | `shrink` | `wasm-shrink` |
| `dump` | Yes | `dump` | Built-in |
| `objdump` | Yes | `objdump` | Built-in |
| `strip` | Yes | `strip` | `wasm-encoder`, `regex` |
| `demangle` | Yes | `demangle` | `rustc-demangle`, `cpp_demangle` |
| `compose` | Yes | `compose` | `wasm-compose` |
| `component` | Yes | `component *` | `wit-component`, `wit-parser` |
| `metadata` | Yes | `metadata *` | `wasm-metadata` |
| `wit-smith` | Yes | `wit-smith` | `wit-smith` |
| `wit-dylib` | Yes | `wit-dylib` | `wit-dylib` |
| `addr2line` | Yes | `addr2line` | `addr2line`, `gimli` |
| `completion` | Yes | `completion` | `clap_complete` |
| `json-from-wast` | Yes | `json-from-wast` | `json-from-wast`, `wast` |
| `wast` | Yes | `wast` | `wast` |

### Building with Selected Features

```sh
# Build with only core operations
$ cargo build --no-default-features --features parse,print,validate

# Build with component model support only
$ cargo build --no-default-features --features component,validate

# Build minimal binary (parse and print only)
$ cargo build --no-default-features --features parse,print
```

**Sources:** [Cargo.toml:249-316](), [Cargo.toml:163-230]()

---

## Implementation Architecture

The CLI is implemented using a macro-based system that generates the `WasmTools` enum with feature-gated variants. Each subcommand module implements an `Opts` struct with a `run()` method.

```mermaid
graph LR
    subgraph "Entry Point"
        main["main.rs"] --> subcommands["subcommands! macro"]
    end
    
    subgraph "Generated Code"
        subcommands --> WasmTools["WasmTools enum"]
        WasmTools --> parse_Opts["parse::Opts"]
        WasmTools --> validate_Opts["validate::Opts"]
        WasmTools --> print_Opts["print::Opts"]
        WasmTools --> smith_Opts["smith::Opts"]
        WasmTools --> component_Opts["component::Opts"]
    end
    
    subgraph "Execution"
        parse_Opts --> parse_run["parse::Opts::run()"]
        validate_Opts --> validate_run["validate::Opts::run()"]
        print_Opts --> print_run["print::Opts::run()"]
        smith_Opts --> smith_run["smith::Opts::run()"]
        component_Opts --> component_run["component::Opts::run()"]
    end
    
    subgraph "Underlying Crates"
        parse_run --> wat_crate["wat crate"]
        validate_run --> wasmparser_crate["wasmparser crate"]
        print_run --> wasmprinter_crate["wasmprinter crate"]
        smith_run --> wasm_smith_crate["wasm-smith crate"]
        component_run --> wit_component_crate["wit-component crate"]
    end
```

**Sources:** [src/bin/wasm-tools/main.rs:7-82](), [src/bin/wasm-tools/main.rs:30-50]()

## CLI Command to Crate Mapping

The following diagram shows how CLI subcommands map to their underlying crate implementations and shared infrastructure:

```mermaid
graph TB
    subgraph "CLI Subcommands"
        ParseCLI["wasm-tools parse"]
        ValidateCLI["wasm-tools validate"]
        PrintCLI["wasm-tools print"]
        SmithCLI["wasm-tools smith"]
        MutateCLI["wasm-tools mutate"]
        ShrinkCLI["wasm-tools shrink"]
        ComponentCLI["wasm-tools component"]
        MetadataCLI["wasm-tools metadata"]
    end
    
    subgraph "Core Crates"
        WatCrate["wat crate"]
        WasmparserCrate["wasmparser crate"]
        WasmprinterCrate["wasmprinter crate"]
        WasmEncoderCrate["wasm-encoder crate"]
    end
    
    subgraph "Specialized Crates"
        WasmSmithCrate["wasm-smith crate"]
        WasmMutateCrate["wasm-mutate crate"]  
        WasmShrinkCrate["wasm-shrink crate"]
        WitComponentCrate["wit-component crate"]
        WasmMetadataCrate["wasm-metadata crate"]
    end
    
    subgraph "Shared Infrastructure"
        InputOutput["InputOutput struct"]
        GeneralOpts["GeneralOpts struct"]
    end
    
    ParseCLI --> WatCrate
    ValidateCLI --> WasmparserCrate
    PrintCLI --> WasmprinterCrate
    SmithCLI --> WasmSmithCrate
    MutateCLI --> WasmMutateCrate
    ShrinkCLI --> WasmShrinkCrate
    ComponentCLI --> WitComponentCrate
    MetadataCLI --> WasmMetadataCrate
    
    ParseCLI -.-> InputOutput
    ValidateCLI -.-> InputOutput
    PrintCLI -.-> InputOutput
    SmithCLI -.-> GeneralOpts
    MutateCLI -.-> GeneralOpts
```

**Sources:** [Cargo.toml:145-158](), [src/bin/wasm-tools/main.rs:41-49]()

## Command Aliases and Conventions

Several CLI commands provide convenient aliases that match common toolchain naming patterns:

| Primary Command | Alias | Purpose |
|-----------------|-------|---------|
| `wasm-tools parse` | `wat2wasm` | Convert WebAssembly text to binary |
| `wasm-tools print` | `wasm2wat` | Convert WebAssembly binary to text |
| `wasm-tools json-from-wast` | `wast2json` | Convert WAST files to JSON |

The CLI follows consistent patterns across all subcommands:
- Input from stdin when no file specified
- Output to stdout unless `-o` specified  
- Binary output not sent to TTY by default
- `-t`/`--wat` flag to output text format instead of binary
- `-v`/`--verbose` flag for logging control
- `--color` argument for output formatting

**Sources:** [src/bin/wasm-tools/main.rs:55-79](), [README.md:113-129]()

## Subcommand Module Organization

Each subcommand is implemented as a separate module with a consistent structure:

```mermaid
graph TD
    subgraph "Subcommand Module Pattern"
        OptsStruct["Opts struct"] --> GeneralOptsMethod["general_opts()"]
        OptsStruct --> RunMethod["run()"]
        RunMethod --> CoreLogic["Core Implementation"]
    end
    
    subgraph "Examples"
        ParseOpts["parse::Opts"] --> ParseRun["parse::Opts::run()"]
        ValidateOpts["validate::Opts"] --> ValidateRun["validate::Opts::run()"]
        ComponentOpts["component::Opts"] --> ComponentRun["component::Opts::run()"]
    end
    
    subgraph "Shared Traits"
        ClapParser["#[derive(clap::Parser)]"] --> OptsStruct
        GeneralOptsRef["&GeneralOpts"] --> GeneralOptsMethod
    end
```

**Sources:** [src/bin/wasm-tools/main.rs:30-50](), [src/bin/wasm-tools/addr2line.rs:21-44]()

---

# Page: Core WebAssembly Processing

# Core WebAssembly Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/wasm-compose/Cargo.toml](crates/wasm-compose/Cargo.toml)
- [crates/wasm-encoder/Cargo.toml](crates/wasm-encoder/Cargo.toml)
- [crates/wasm-encoder/src/core/code.rs](crates/wasm-encoder/src/core/code.rs)
- [crates/wasm-encoder/src/core/instructions.rs](crates/wasm-encoder/src/core/instructions.rs)
- [crates/wasm-encoder/src/core/types.rs](crates/wasm-encoder/src/core/types.rs)
- [crates/wasm-metadata/Cargo.toml](crates/wasm-metadata/Cargo.toml)
- [crates/wasm-mutate/Cargo.toml](crates/wasm-mutate/Cargo.toml)
- [crates/wasm-mutate/src/module.rs](crates/wasm-mutate/src/module.rs)
- [crates/wasm-mutate/src/mutators/translate.rs](crates/wasm-mutate/src/mutators/translate.rs)
- [crates/wasm-shrink/Cargo.toml](crates/wasm-shrink/Cargo.toml)
- [crates/wasm-smith/Cargo.toml](crates/wasm-smith/Cargo.toml)
- [crates/wasmparser/Cargo.toml](crates/wasmparser/Cargo.toml)
- [crates/wasmparser/benches/benchmark.rs](crates/wasmparser/benches/benchmark.rs)
- [crates/wasmparser/src/arity.rs](crates/wasmparser/src/arity.rs)
- [crates/wasmparser/src/binary_reader.rs](crates/wasmparser/src/binary_reader.rs)
- [crates/wasmparser/src/lib.rs](crates/wasmparser/src/lib.rs)
- [crates/wasmparser/src/limits.rs](crates/wasmparser/src/limits.rs)
- [crates/wasmparser/src/readers/core/operators.rs](crates/wasmparser/src/readers/core/operators.rs)
- [crates/wasmparser/src/readers/core/types.rs](crates/wasmparser/src/readers/core/types.rs)
- [crates/wasmparser/src/validator.rs](crates/wasmparser/src/validator.rs)
- [crates/wasmparser/src/validator/core.rs](crates/wasmparser/src/validator/core.rs)
- [crates/wasmparser/src/validator/func.rs](crates/wasmparser/src/validator/func.rs)
- [crates/wasmparser/src/validator/operators.rs](crates/wasmparser/src/validator/operators.rs)
- [crates/wasmprinter/Cargo.toml](crates/wasmprinter/Cargo.toml)
- [crates/wasmprinter/src/lib.rs](crates/wasmprinter/src/lib.rs)
- [crates/wasmprinter/src/operator.rs](crates/wasmprinter/src/operator.rs)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wat/Cargo.toml](crates/wat/Cargo.toml)
- [crates/wit-component/Cargo.toml](crates/wit-component/Cargo.toml)
- [crates/wit-component/src/gc.rs](crates/wit-component/src/gc.rs)

</details>



This document covers the fundamental infrastructure for processing WebAssembly core modules: parsing binary and text formats, validating module structure and semantics, and encoding modules back to binary format. This forms the foundation upon which higher-level tools are built.

For information about the Component Model (WIT, components, canonical ABI), see [WebAssembly Component Model](#3). For testing and fuzzing tools that generate and mutate modules, see [Testing and Fuzzing Tools](#4). For CLI command implementations, see [CLI Implementation Details](#5).

## Scope and Architecture

The core WebAssembly processing pipeline handles bidirectional conversion between three representations:

1. **WAT/WAST Text Format** - Human-readable S-expression syntax
2. **Binary Format** - Compact binary encoding per the WebAssembly spec
3. **Structured Data** - In-memory representations for manipulation

This functionality is distributed across five primary crates:

- `wasmparser` - Streaming parser and validator for binary modules
- `wasm-encoder` - Programmatic builder for binary modules
- `wasmprinter` - Binary-to-text converter
- `wast` - Text format AST and parser framework
- `wat` - Text-to-binary converter (thin wrapper over `wast`)

**Sources:** [Cargo.toml:34-161](), [crates/wasmparser/Cargo.toml:1-94](), [crates/wasm-encoder/Cargo.toml:1-44](), [crates/wasmprinter/Cargo.toml:1-31](), [crates/wast/Cargo.toml:1-60](), [crates/wat/Cargo.toml:1-35]()

## Core Processing Pipeline

```mermaid
graph TB
    subgraph "Text Formats"
        WATFILE["WAT File<br/>(*.wat)"]
        WASTFILE["WAST File<br/>(*.wast)"]
    end
    
    subgraph "wat crate"
        WATTOKENIZER["wat::Tokenizer"]
        WATTOWASM["wat::parse_*()"]
    end
    
    subgraph "wast crate"
        WASTPARSER["wast::Parser"]
        WASTAST["wast::Module"]
        WASTBUFFER["wast::ParseBuffer"]
    end
    
    subgraph "Binary Format"
        WASMBINARY["Wasm Binary<br/>(*.wasm)"]
    end
    
    subgraph "wasmparser crate"
        PARSER["Parser"]
        BINARYREADER["BinaryReader"]
        PAYLOAD["Payload enum"]
        VALIDATOR["Validator"]
    end
    
    subgraph "wasm-encoder crate"
        MODULE["Module"]
        CODESECTION["CodeSection"]
        TYPESECTION["TypeSection"]
        FUNCTION["Function"]
    end
    
    subgraph "wasmprinter crate"
        CONFIG["Config"]
        PRINTER["Printer"]
        PRINTFUNC["print_bytes()"]
    end
    
    WATFILE --> WATTOKENIZER
    WASTFILE --> WASTBUFFER
    WATTOKENIZER --> WASTPARSER
    WASTBUFFER --> WASTPARSER
    WASTPARSER --> WASTAST
    
    WASTAST --> WATTOWASM
    WATTOWASM --> WASMBINARY
    
    WASMBINARY --> PARSER
    PARSER --> BINARYREADER
    BINARYREADER --> PAYLOAD
    PAYLOAD --> VALIDATOR
    
    WASMBINARY --> PRINTFUNC
    PRINTFUNC --> CONFIG
    CONFIG --> PRINTER
    PRINTER --> WATFILE
    
    WASTAST -.encode.-> MODULE
    MODULE --> TYPESECTION
    MODULE --> CODESECTION
    CODESECTION --> FUNCTION
    MODULE -.finish.-> WASMBINARY
```

**Sources:** [crates/wat/Cargo.toml:22-23](), [crates/wast/Cargo.toml:22-28](), [crates/wasmparser/src/lib.rs:16-27](), [crates/wasmprinter/src/lib.rs:1-8](), [crates/wasm-encoder/src/core/code.rs:8-46]()

## Key Data Structures

### Binary Parsing

The `wasmparser` crate uses an event-driven streaming model where `Parser` produces `Payload` events as it encounters sections in the binary:

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| `Parser` | Main entry point for streaming parsing | `Parser::parse()`, `Parser::parse_all()` |
| `BinaryReader` | Low-level byte reading with position tracking | `BinaryReader::read<T>()` |
| `Payload` | Discriminated union of all section types | `Payload::TypeSection`, `Payload::CodeSectionEntry` |
| `Validator` | Validates modules according to WebAssembly spec | `Validator::payload()`, `validate()` |

The parsing flow follows this pattern:

```mermaid
graph LR
    BYTES["&[u8]<br/>wasm bytes"] --> PARSER["Parser::new(0)"]
    PARSER --> PARSEALL["parse_all()"]
    PARSEALL --> PAYLOAD1["Payload::Version"]
    PARSEALL --> PAYLOAD2["Payload::TypeSection"]
    PARSEALL --> PAYLOAD3["Payload::CodeSectionEntry"]
    PARSEALL --> PAYLOAD4["Payload::End"]
    
    PAYLOAD1 --> VALIDATOR["Validator"]
    PAYLOAD2 --> VALIDATOR
    PAYLOAD3 --> VALIDATOR
    PAYLOAD4 --> VALIDATOR
    
    VALIDATOR --> TYPES["Types"]
```

**Sources:** [crates/wasmparser/src/lib.rs:16-27](), [crates/wasmparser/src/binary_reader.rs:25-143](), [crates/wasmparser/src/validator.rs:113-159]()

### Text Format AST

The `wast` crate provides a complete AST for WebAssembly text format:

| Type | Purpose |
|------|---------|
| `wast::Module` | Top-level module definition |
| `wast::core::Module<'a>` | Core module with fields |
| `wast::core::ModuleField<'a>` | Enum of all module sections (types, imports, funcs, etc) |
| `wast::core::Func<'a>` | Function definition with locals and instructions |
| `wast::core::Expression<'a>` | Instruction sequence |

**Sources:** [crates/wast/Cargo.toml:11-14](), [crates/wat/Cargo.toml:11-14]()

### Binary Encoding

The `wasm-encoder` crate provides builder APIs for constructing valid modules:

```mermaid
graph TB
    MODULE["Module::new()"]
    MODULE --> TYPESEC["TypeSection"]
    MODULE --> FUNCSEC["FunctionSection"]
    MODULE --> CODESEC["CodeSection"]
    
    TYPESEC --> SUBTYPE["SubType"]
    SUBTYPE --> FUNCTYPE["FuncType"]
    FUNCTYPE --> PARAMS["params: Vec<ValType>"]
    FUNCTYPE --> RESULTS["results: Vec<ValType>"]
    
    FUNCSEC --> FUNCIDX["function(type_idx)"]
    
    CODESEC --> FUNCTION["Function::new(locals)"]
    FUNCTION --> INSTRUCTIONS["instructions()"]
    INSTRUCTIONS --> INSTRUCTIONSINK["InstructionSink"]
    INSTRUCTIONSINK --> OPS["i32_const()<br/>local_get()<br/>i32_add()<br/>..."]
    
    CODESEC --> FINISH["Module::finish()"]
    FINISH --> WASMVEC["Vec<u8>"]
```

**Sources:** [crates/wasm-encoder/src/core/code.rs:8-150](), [crates/wasm-encoder/src/core/types.rs:1-45]()

## Validation Architecture

The `Validator` incrementally builds type information as it processes sections, then validates functions in parallel. Key validation components:

| Component | Responsibility |
|-----------|---------------|
| `Validator` | Top-level validator state, coordinates validation |
| `ModuleState` | Tracks module-level context (types, imports, functions) |
| `OperatorValidator` | Validates instruction sequences per function |
| `FuncValidator` | Per-function validation with reusable allocations |
| `Types` | Type space with canonicalization and deduplication |

```mermaid
graph TB
    VALIDATOR["Validator"]
    VALIDATOR --> STATE["state: State"]
    VALIDATOR --> TYPES["types: TypeAlloc"]
    VALIDATOR --> MODULE["module: Option<ModuleState>"]
    
    MODULE --> MODULEINNER["module: Module"]
    MODULE --> ALLOCATIONS["const_expr_allocs"]
    
    MODULEINNER --> FUNCTIONS["functions: Vec<u32>"]
    MODULEINNER --> GLOBALS["globals: Vec<GlobalType>"]
    MODULEINNER --> TABLES["tables: Vec<TableType>"]
    MODULEINNER --> MEMORIES["memories: Vec<MemoryType>"]
    
    VALIDATOR --> PAYLOAD["payload(Payload)"]
    PAYLOAD --> FUNCSECTION["FunctionSection"]
    PAYLOAD --> CODESECTION["CodeSectionEntry"]
    
    CODESECTION --> FUNCTOVAL["FuncToValidate"]
    FUNCTOVAL --> FUNCVALIDATOR["FuncValidator"]
    FUNCVALIDATOR --> OPVALIDATOR["OperatorValidator"]
    
    OPVALIDATOR --> OPERANDS["operands: Vec<MaybeType>"]
    OPVALIDATOR --> CONTROL["control: Vec<Frame>"]
```

**Sources:** [crates/wasmparser/src/validator.rs:113-159](), [crates/wasmparser/src/validator/core.rs:25-60](), [crates/wasmparser/src/validator/func.rs:1-60](), [crates/wasmparser/src/validator/operators.rs:50-81]()

### Operator Validation Stack Machine

WebAssembly validation follows the abstract stack machine algorithm from the spec. The `OperatorValidator` maintains:

- **Operand Stack** (`Vec<MaybeType>`) - Tracks value types being computed
- **Control Stack** (`Vec<Frame>`) - Tracks block structure (block/loop/if/else)
- **Local Initialization** (`LocalInits`) - Tracks which non-defaultable locals are initialized

```mermaid
graph LR
    OPVALIDATOR["OperatorValidator"]
    OPVALIDATOR --> VISITOP["visit_operator()"]
    
    subgraph "Per Operator"
        VISITOP --> POPOPERAND["pop_operand()"]
        POPOPERAND --> CHECKTYPE["Type Check"]
        CHECKTYPE --> PUSHOPERAND["push_operand()"]
        PUSHOPERAND --> UPDATECTRL["Update Control Frame"]
    end
    
    OPVALIDATOR --> OPERANDS["operands: Vec<MaybeType>"]
    OPVALIDATOR --> CONTROL["control: Vec<Frame>"]
    OPVALIDATOR --> LOCALINITS["local_inits: LocalInits"]
    
    CONTROL --> FRAME["Frame {<br/>  kind: FrameKind<br/>  block_type: BlockType<br/>  height: usize<br/>  unreachable: bool<br/>}"]
```

The `MaybeType` enum handles the "bottom" type in unreachable code:

- `MaybeType::Bottom` - Unknown type (unreachable code)
- `MaybeType::UnknownRef(Option<AbstractHeapType>)` - Partially known reference
- `MaybeType::Known(ValType)` - Fully known type

**Sources:** [crates/wasmparser/src/validator/operators.rs:50-304](), [crates/wasmparser/src/validator/operators.rs:214-233]()

## Printing: Binary to Text

The `wasmprinter` crate converts binary modules to readable WAT format. The `Config` struct controls output formatting:

| Option | Purpose |
|--------|---------|
| `print_offsets` | Show binary offsets as comments |
| `print_skeleton` | Skip function bodies, data, element contents |
| `name_unnamed` | Generate synthetic names like `$#func10` |
| `fold_instructions` | Use s-expression form for instructions |

The `Printer` struct maintains state while traversing the module:

```mermaid
graph TB
    CONFIG["Config"]
    CONFIG --> PRINT["print(wasm, result)"]
    PRINT --> PRINTER["Printer {<br/>  config<br/>  result<br/>  nesting<br/>  line<br/>}"]
    
    PRINTER --> PRINTCONTENTS["print_contents()"]
    PRINTCONTENTS --> PARSER["Parser::parse_all()"]
    PARSER --> PAYLOADS["Payloads"]
    
    PAYLOADS --> TYPESEC["TypeSection"]
    PAYLOADS --> FUNCSEC["FunctionSection"]
    PAYLOADS --> CODESEC["CodeSectionEntry"]
    
    CODESEC --> PRINTCODE["print_code_section_entry()"]
    PRINTCODE --> OPPRINTER["PrintOperator<br/>or<br/>PrintOperatorFolded"]
    
    PRINTER --> STATE["State {<br/>  core: CoreState<br/>  name: Option<Naming><br/>}"]
    
    STATE --> CORENAMES["func_names<br/>local_names<br/>type_names<br/>..."]
```

The printer reads the optional `name` section first to populate `NamingMap` structures, then uses these names while printing the module.

**Sources:** [crates/wasmprinter/src/lib.rs:56-358](), [crates/wasmprinter/src/operator.rs:14-70]()

## WebAssembly Limits

The `wasmparser::limits` module defines maximum sizes enforced during validation:

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_WASM_TYPES` | 1,000,000 | Maximum type definitions |
| `MAX_WASM_FUNCTIONS` | 1,000,000 | Maximum functions |
| `MAX_WASM_FUNCTION_SIZE` | 7,654,321 bytes | Maximum function body size |
| `MAX_WASM_FUNCTION_LOCALS` | 50,000 | Maximum local variables |
| `MAX_WASM_FUNCTION_PARAMS` | 1,000 | Maximum function parameters |

These limits are consistent across WebAssembly implementations and are checked during validation.

**Sources:** [crates/wasmparser/src/limits.rs:18-33]()

## Feature Flags

Both parsing and encoding support toggling WebAssembly proposals via `WasmFeatures`:

```rust
// From wasmparser - controls what constructs are allowed during parsing/validation
pub struct WasmFeatures {
    pub mutable_global: bool,
    pub saturating_float_to_int: bool,
    pub sign_extension: bool,
    pub reference_types: bool,
    pub multi_value: bool,
    pub bulk_memory: bool,
    pub simd: bool,
    pub relaxed_simd: bool,
    pub threads: bool,
    pub tail_call: bool,
    pub floats: bool,
    pub multi_memory: bool,
    pub exceptions: bool,
    pub memory64: bool,
    pub extended_const: bool,
    pub component_model: bool,
    pub function_references: bool,
    pub memory_control: bool,
    pub gc: bool,
    pub custom_page_sizes: bool,
    // ... more proposals
}
```

The `features` field is optionally compiled in. When disabled via the `features` feature flag, all features are assumed enabled at compile time.

**Sources:** [crates/wasmparser/Cargo.toml:44-94](), [crates/wasmparser/src/validator.rs:234-351]()

## Type System and Canonicalization

Types are canonicalized and deduplicated in the `Types` structure. Core types include:

- `SubType` - A subtype definition (final/non-final, optional supertype, composite type)
- `CompositeType` - Container for `FuncType`, `ArrayType`, `StructType`, or `ContType`
- `FuncType` - Function signature with params and results
- `ValType` - Value types: `I32`, `I64`, `F32`, `F64`, `V128`, `Ref(RefType)`
- `RefType` - Reference types with nullable/non-nullable variants

Type indices in binary format are canonicalized to `PackedIndex` which can represent:
1. Module type space index (before validation)
2. Recursion group relative index  
3. Canonical `CoreTypeId` (after validation)

**Sources:** [crates/wasmparser/src/readers/core/types.rs:22-65](), [crates/wasm-encoder/src/core/types.rs:5-45]()

## Subsection Overview

The subsections provide detailed information on specific aspects:

- **[Binary Parsing and Validation](#2.1)** - Deep dive into `wasmparser`'s `Parser`, `Validator`, `BinaryReader`, and validation architecture including operator validation and type checking
- **[Text Format Processing (WAT/WAST)](#2.2)** - Details on `wat` and `wast` crates: tokenization, AST construction, parsing, and name resolution
- **[Binary Encoding and Printing](#2.3)** - Coverage of `wasm-encoder` for programmatic binary construction and `wasmprinter` for binary-to-text conversion, including the `Reencode` trait

**Sources:** [README.md](), Diagram 1, Diagram 2 from high-level architecture

---

# Page: Binary Parsing and Validation

# Binary Parsing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/wasm-encoder/src/core/code.rs](crates/wasm-encoder/src/core/code.rs)
- [crates/wasm-encoder/src/core/instructions.rs](crates/wasm-encoder/src/core/instructions.rs)
- [crates/wasm-encoder/src/core/types.rs](crates/wasm-encoder/src/core/types.rs)
- [crates/wasm-mutate/src/module.rs](crates/wasm-mutate/src/module.rs)
- [crates/wasm-mutate/src/mutators/translate.rs](crates/wasm-mutate/src/mutators/translate.rs)
- [crates/wasmparser/benches/benchmark.rs](crates/wasmparser/benches/benchmark.rs)
- [crates/wasmparser/src/arity.rs](crates/wasmparser/src/arity.rs)
- [crates/wasmparser/src/binary_reader.rs](crates/wasmparser/src/binary_reader.rs)
- [crates/wasmparser/src/lib.rs](crates/wasmparser/src/lib.rs)
- [crates/wasmparser/src/limits.rs](crates/wasmparser/src/limits.rs)
- [crates/wasmparser/src/readers/core/operators.rs](crates/wasmparser/src/readers/core/operators.rs)
- [crates/wasmparser/src/readers/core/types.rs](crates/wasmparser/src/readers/core/types.rs)
- [crates/wasmparser/src/validator.rs](crates/wasmparser/src/validator.rs)
- [crates/wasmparser/src/validator/core.rs](crates/wasmparser/src/validator/core.rs)
- [crates/wasmparser/src/validator/func.rs](crates/wasmparser/src/validator/func.rs)
- [crates/wasmparser/src/validator/operators.rs](crates/wasmparser/src/validator/operators.rs)
- [crates/wasmprinter/src/lib.rs](crates/wasmprinter/src/lib.rs)
- [crates/wasmprinter/src/operator.rs](crates/wasmprinter/src/operator.rs)
- [crates/wit-component/src/gc.rs](crates/wit-component/src/gc.rs)

</details>



## Purpose and Scope

This document details the binary parsing and validation architecture in `wasmparser`, the core crate responsible for reading and validating WebAssembly binary modules. It covers:

- **BinaryReader**: Low-level binary reading primitives (LEB128, strings, etc.)
- **Parser**: High-level streaming parser that produces `Payload` events
- **Validator**: Validates module structure, types, and instruction sequences
- **OperatorValidator**: Per-function instruction validation with operand and control flow stack management
- **Type System**: Type checking, canonicalization, and subtyping

For text format parsing (WAT/WAST), see [2.2](#2.2). For binary encoding, see [2.3](#2.3).

---

## Parsing and Validation Pipeline

The parsing and validation pipeline follows an event-driven, streaming model where bytes are incrementally parsed into `Payload` events and optionally validated.

### Pipeline Overview

```mermaid
graph TD
    BYTES["Binary Bytes<br/>(*.wasm)"]
    PARSER["Parser<br/>[parser.rs]"]
    PAYLOAD["Payload Events<br/>(TypeSection, FunctionSection, etc.)"]
    VALIDATOR["Validator<br/>[validator.rs]"]
    VALIDATED["Validated Types<br/>(Types structure)"]
    
    BYTES --> PARSER
    PARSER --> PAYLOAD
    PAYLOAD --> VALIDATOR
    VALIDATOR --> VALIDATED
    
    PARSER -.uses.-> BINREADER["BinaryReader<br/>[binary_reader.rs]"]
    VALIDATOR -.uses.-> OPVAL["OperatorValidator<br/>[operators.rs]"]
    VALIDATOR -.uses.-> MODSTATE["ModuleState<br/>[core.rs]"]
```

**Sources:** [crates/wasmparser/src/lib.rs:1-28](), [crates/wasmparser/src/validator.rs:113-232]()

---

## BinaryReader: Low-Level Binary Parsing

`BinaryReader` provides low-level primitives for reading WebAssembly binary format, including variable-length integers (LEB128), strings, and raw bytes.

### BinaryReader Structure

| Field | Type | Description |
|-------|------|-------------|
| `buffer` | `&'a [u8]` | Remaining bytes to parse |
| `position` | `usize` | Current position within buffer |
| `original_offset` | `usize` | Original offset in full binary (for error reporting) |
| `features` | `WasmFeatures` | Active WebAssembly features (conditional compilation) |

**Sources:** [crates/wasmparser/src/binary_reader.rs:122-142]()

### Key Reading Methods

```mermaid
graph LR
    BINREADER["BinaryReader"]
    
    BINREADER -->|"read_u8()"| U8["Single Byte"]
    BINREADER -->|"read_var_u32()"| VARU32["LEB128 u32"]
    BINREADER -->|"read_var_i32()"| VARI32["LEB128 i32"]
    BINREADER -->|"read_var_u64()"| VARU64["LEB128 u64"]
    BINREADER -->|"read_var_i64()"| VARI64["LEB128 i64"]
    BINREADER -->|"read_string()"| STR["UTF-8 String"]
    BINREADER -->|"read_bytes(n)"| BYTES["Byte Slice"]
    BINREADER -->|"read<T>()"| GENERIC["FromReader<T>"]
```

**Implementation Details:**
- **Variable-length integers** are optimized with fast-path for single-byte values: [crates/wasmparser/src/binary_reader.rs:440-472]()
- **String validation** enforces UTF-8 and size limits (`MAX_WASM_STRING_SIZE = 100,000`): [crates/wasmparser/src/binary_reader.rs:693-702]()
- **Error reporting** includes original offset for precise diagnostics: [crates/wasmparser/src/binary_reader.rs:63-61]()

**Sources:** [crates/wasmparser/src/binary_reader.rs:278-702](), [crates/wasmparser/src/limits.rs:30]()

---

## Parser: Event-Driven Payload Stream

The `Parser` converts binary bytes into a stream of typed `Payload` events, one per WebAssembly section or structural element.

### Parser State Machine

```mermaid
stateDiagram-v2
    [*] --> Unparsed
    Unparsed --> Version : parse()
    Version --> TypeSection : parse()
    Version --> ModuleSection : parse() [component]
    TypeSection --> ImportSection : parse()
    ImportSection --> FunctionSection : parse()
    FunctionSection --> TableSection : parse()
    TableSection --> MemorySection : parse()
    MemorySection --> GlobalSection : parse()
    GlobalSection --> ExportSection : parse()
    ExportSection --> StartSection : parse()
    StartSection --> ElementSection : parse()
    ElementSection --> DataCountSection : parse()
    DataCountSection --> CodeSection : parse()
    CodeSection --> DataSection : parse()
    DataSection --> CustomSection : parse()
    CustomSection --> End : parse()
    End --> [*]
```

**Sources:** [crates/wasmparser/src/lib.rs:16-27]()

### Payload Types

The `Payload` enum represents all possible sections and structural elements:

| Payload Variant | Description | Binary Section ID |
|----------------|-------------|-------------------|
| `Version` | Module/component header | N/A (magic + version) |
| `TypeSection` | Type definitions | 1 |
| `ImportSection` | Import declarations | 2 |
| `FunctionSection` | Function type indices | 3 |
| `TableSection` | Table declarations | 4 |
| `MemorySection` | Memory declarations | 5 |
| `GlobalSection` | Global variable declarations | 6 |
| `ExportSection` | Export declarations | 7 |
| `StartSection` | Start function | 8 |
| `ElementSection` | Element segments | 9 |
| `CodeSectionEntry` | Individual function body | 10 (iterated) |
| `DataSection` | Data segments | 11 |
| `CustomSection` | Custom sections | 0 |

**Sources:** [crates/wasmparser/benches/benchmark.rs:86-248]()

### Usage Pattern

```mermaid
sequenceDiagram
    participant App as Application
    participant Parser as Parser
    participant Reader as BinaryReader
    
    App->>Parser: new(offset=0)
    App->>Parser: parse(bytes)
    Parser->>Reader: new(bytes, offset)
    Reader-->>Parser: chunk parsed
    Parser-->>App: Payload::Version
    
    App->>Parser: parse(bytes)
    Parser->>Reader: read section
    Reader-->>Parser: section data
    Parser-->>App: Payload::TypeSection
    
    App->>Parser: parse(bytes)
    Parser-->>App: Payload::CodeSectionEntry
    
    Note over App,Parser: Repeat until End
```

**Sources:** [crates/wasmparser/src/lib.rs:16-27](), [crates/wasmprinter/src/lib.rs:442-773]()

---

## Validator Architecture

The `Validator` maintains validation state across the entire module or component, enforcing structural constraints, type correctness, and WebAssembly specification rules.

### Validator State Structure

```mermaid
graph TB
    VALIDATOR["Validator<br/>[validator.rs]"]
    
    VALIDATOR --> ID["ValidatorId<br/>unique instance ID"]
    VALIDATOR --> STATE["State<br/>Unparsed/Module/Component/End"]
    VALIDATOR --> TYPES["TypeAlloc<br/>Global type storage & canonicalization"]
    VALIDATOR --> MODULE["Option&lt;ModuleState&gt;<br/>Module validation state"]
    VALIDATOR --> FEATURES["WasmFeatures<br/>Enabled proposals"]
    
    MODULE --> MODCORE["Module<br/>Imports, exports, functions, etc."]
    MODULE --> ALLOCS["OperatorValidatorAllocations<br/>Reusable validation buffers"]
    MODULE --> CODEIDX["code_section_index<br/>Current function index"]
```

**Sources:** [crates/wasmparser/src/validator.rs:138-159]()

### Validation State Flow

```mermaid
graph LR
    UNPARSED["State::Unparsed"]
    MODULE["State::Module"]
    COMPONENT["State::Component"]
    END["State::End"]
    
    UNPARSED -->|"version(Encoding::Module)"| MODULE
    UNPARSED -->|"version(Encoding::Component)"| COMPONENT
    MODULE -->|"end()"| END
    COMPONENT -->|"end()"| END
    
    MODULE -.->|"payload()"| MODSTATE["ModuleState<br/>validation"]
    COMPONENT -.->|"payload()"| COMPSTATE["ComponentState<br/>validation"]
```

**Sources:** [crates/wasmparser/src/validator.rs:161-232]()

### Module-Level Validation

The `ModuleState` structure tracks module-specific validation information:

| Field | Type | Purpose |
|-------|------|---------|
| `module` | `arc::MaybeOwned<Module>` | Core module metadata (types, functions, tables, etc.) |
| `const_expr_allocs` | `OperatorValidatorAllocations` | Reusable allocations for constant expression validation |
| `code_section_index` | `Option<usize>` | Tracks current position in code section |

**Sources:** [crates/wasmparser/src/validator/core.rs:25-60]()

### Validation Limits

The validator enforces limits defined in [crates/wasmparser/src/limits.rs]():

| Limit | Value | Description |
|-------|-------|-------------|
| `MAX_WASM_TYPES` | 1,000,000 | Maximum type definitions |
| `MAX_WASM_FUNCTIONS` | 1,000,000 | Maximum functions |
| `MAX_WASM_FUNCTION_SIZE` | 7,654,321 bytes | Maximum function body size |
| `MAX_WASM_FUNCTION_LOCALS` | 50,000 | Maximum local variables per function |
| `MAX_WASM_FUNCTION_PARAMS` | 1,000 | Maximum function parameters |
| `MAX_WASM_FUNCTION_RETURNS` | 1,000 | Maximum function return values |
| `MAX_WASM_TABLES` | 100 | Maximum tables |
| `MAX_WASM_MEMORIES` | 100 | Maximum memories |

**Sources:** [crates/wasmparser/src/limits.rs:18-46]()

---

## Type System and Validation

Type validation ensures all operations are type-safe according to the WebAssembly specification.

### Type Storage and Canonicalization

```mermaid
graph TB
    TYPES["TypeAlloc<br/>Global type allocator"]
    RECGROUP["RecGroup<br/>Recursion groups"]
    SUBTYPE["SubType<br/>Individual types"]
    COMPOSITE["CompositeType<br/>Shared, descriptor attrs"]
    INNER["CompositeInnerType"]
    
    TYPES --> RECGROUP
    RECGROUP --> SUBTYPE
    SUBTYPE --> COMPOSITE
    COMPOSITE --> INNER
    
    INNER --> FUNC["Func<br/>FuncType"]
    INNER --> STRUCT["Struct<br/>StructType"]
    INNER --> ARRAY["Array<br/>ArrayType"]
    INNER --> CONT["Cont<br/>ContType"]
```

**Sources:** [crates/wasmparser/src/readers/core/types.rs:1-150](), [crates/wasm-encoder/src/core/types.rs:5-42]()

### Type Checking Flow

```mermaid
sequenceDiagram
    participant Val as Validator
    participant Mod as ModuleState
    participant Types as TypeList
    participant Op as OperatorValidator
    
    Val->>Mod: add_function(ty_idx)
    Mod->>Types: sub_type_at(ty_idx)
    Types-->>Mod: SubType
    Mod->>Mod: check function type validity
    Mod-->>Val: Function added
    
    Val->>Op: validate function body
    Op->>Types: check_value_type(val_ty)
    Types-->>Op: Valid/Invalid
    Op->>Op: check operand stack types
    Op-->>Val: Function validated
```

### Value Types

The `ValType` enum represents all WebAssembly value types:

```mermaid
graph LR
    VALTYPE["ValType"]
    
    VALTYPE --> I32["I32"]
    VALTYPE --> I64["I64"]
    VALTYPE --> F32["F32"]
    VALTYPE --> F64["F64"]
    VALTYPE --> V128["V128<br/>(SIMD)"]
    VALTYPE --> REF["Ref(RefType)"]
    
    REF --> REFTYPE["RefType"]
    REFTYPE --> NULLABLE["nullable: bool"]
    REFTYPE --> HEAP["heap_type: HeapType"]
    
    HEAP --> CONCRETE["Concrete(idx)"]
    HEAP --> EXACT["Exact(idx)"]
    HEAP --> ABSTRACT["Abstract{shared, ty}"]
```

**Sources:** [crates/wasmparser/src/readers/core/types.rs:34-150](), [crates/wasmparser/src/validator.rs:234-351]()

---

## Operator Validation

The `OperatorValidator` validates individual instructions within function bodies, maintaining operand and control flow stacks.

### OperatorValidator Structure

```mermaid
graph TB
    OPVAL["OperatorValidator<br/>[operators.rs]"]
    
    OPVAL --> LOCALS["Locals<br/>Function local variables"]
    OPVAL --> LOCALINITS["LocalInits<br/>Non-defaultable local tracking"]
    OPVAL --> OPERANDS["operands: Vec&lt;MaybeType&gt;<br/>Operand stack"]
    OPVAL --> CONTROL["control: Vec&lt;Frame&gt;<br/>Control flow stack"]
    OPVAL --> FEATURES["features: WasmFeatures"]
    OPVAL --> SHARED["shared: bool<br/>Shared context flag"]
    OPVAL --> TRANSACTION["Transaction<br/>Rollback support for try-op"]
    
    LOCALS --> FIRST["first: Vec&lt;ValType&gt;<br/>First 50 locals"]
    LOCALS --> UNCACHED["uncached: Vec&lt;(u32, ValType)&gt;<br/>Remaining locals (compressed)"]
    
    LOCALINITS --> INITVEC["local_inits: Vec&lt;bool&gt;<br/>Init status per local"]
    LOCALINITS --> INITS["inits: Vec&lt;u32&gt;<br/>Modified locals for rollback"]
```

**Sources:** [crates/wasmparser/src/validator/operators.rs:50-185]()

### MaybeType: Handling Unreachable Code

The `MaybeType` enum handles polymorphism in unreachable code:

| Variant | Description |
|---------|-------------|
| `Bottom` | Unknown type (unreachable code) - matches any type |
| `UnknownRef(Option<AbstractHeapType>)` | Reference with unknown nullability/sharedness |
| `Known(ValType)` | Fully known type |

**Sources:** [crates/wasmparser/src/validator/operators.rs:258-304]()

### Control Flow Frames

The `Frame` structure represents control flow blocks:

```mermaid
graph LR
    FRAME["Frame"]
    
    FRAME --> KIND["kind: FrameKind<br/>(Block/Loop/If/TryTable)"]
    FRAME --> BLOCKTYPE["block_type: BlockType<br/>(params/results)"]
    FRAME --> HEIGHT["height: usize<br/>(operand stack base)"]
    FRAME --> UNREACH["unreachable: bool"]
    FRAME --> INITHEIGHT["init_height: usize<br/>(local init stack base)"]
```

**Sources:** [crates/wasmparser/src/validator/operators.rs:215-233]()

### Validation Algorithm

The validation follows the WebAssembly specification's algorithm:

```mermaid
sequenceDiagram
    participant App as Application
    participant FVal as FuncValidator
    participant Op as OperatorValidator
    participant Stack as Operand/Control Stacks
    
    App->>FVal: validate(FunctionBody)
    FVal->>FVal: read_locals()
    
    loop Each Operator
        FVal->>Op: visit_operator()
        Op->>Stack: pop_operands(expected_types)
        Stack-->>Op: operands or Bottom
        Op->>Op: check type compatibility
        Op->>Stack: push_operands(result_types)
        Stack-->>Op: updated stack
        Op-->>FVal: Result<()>
    end
    
    FVal->>Op: finish_expression()
    Op->>Stack: verify final stack state
    Stack-->>Op: Valid/Invalid
    Op-->>FVal: Result<()>
    FVal-->>App: Result<()>
```

**Sources:** [crates/wasmparser/src/validator/operators.rs:1-24](), [crates/wasmparser/src/validator/func.rs:112-183]()

### Key Validation Methods

| Method | Purpose |
|--------|---------|
| `push_operand()` | Pushes a value type onto the operand stack |
| `pop_operand()` | Pops an operand, returning `Bottom` if stack is polymorphic |
| `push_ctrl()` | Pushes a control frame for block/loop/if/try |
| `pop_ctrl()` | Pops a control frame, checking label types |
| `match_operand_types()` | Checks operand types against expected types |
| `check_value_type()` | Validates a value type is enabled by features |

**Sources:** [crates/wasmparser/src/validator/operators.rs:647-2200]()

---

## Function Validation

Function validation is encapsulated in the `FuncValidator`, which coordinates local variable definitions and instruction validation.

### FuncValidator Structure

```mermaid
graph TB
    FUNCVAL["FuncValidator&lt;T&gt;<br/>[func.rs]"]
    
    FUNCVAL --> VALIDATOR["validator: OperatorValidator"]
    FUNCVAL --> RESOURCES["resources: T<br/>(WasmModuleResources)"]
    FUNCVAL --> INDEX["index: u32<br/>(function index)"]
    
    VALIDATOR --> LOCALS["Locals tracking"]
    VALIDATOR --> STACKS["Operand/Control stacks"]
```

**Sources:** [crates/wasmparser/src/validator/func.rs:56-65]()

### Validation Workflow

```mermaid
graph TD
    START["FuncToValidate<br/>(from Validator)"]
    ALLOCS["FuncValidatorAllocations<br/>(reusable buffers)"]
    FUNCVAL["FuncValidator::into_validator()"]
    
    START --> FUNCVAL
    ALLOCS --> FUNCVAL
    
    FUNCVAL --> READLOCALS["read_locals()<br/>Parse local definitions"]
    READLOCALS --> VALIDATE["validate(FunctionBody)<br/>Iterate operators"]
    VALIDATE --> VISIT["visit_operator()<br/>Per-instruction validation"]
    VISIT --> FINISH["finish_expression()<br/>Check final state"]
    FINISH --> RESULT["Result&lt;()&gt;"]
    
    VISIT -.loops back.-> VISIT
```

**Sources:** [crates/wasmparser/src/validator/func.rs:25-54](), [crates/wasmparser/src/validator/func.rs:112-183]()

### Local Variable Handling

Local variables are stored in a compressed format optimized for common cases:

```mermaid
graph LR
    LOCALS["Locals"]
    
    LOCALS --> NUMLOCALS["num_locals: u32<br/>(total count)"]
    LOCALS --> FIRST["first: Vec&lt;ValType&gt;<br/>(first 50 locals)"]
    LOCALS --> UNCACHED["uncached: Vec&lt;(u32, ValType)&gt;<br/>(compressed remaining)"]
    
    UNCACHED -.binary search.-> LOOKUP["Local type lookup<br/>O(log n)"]
```

**Compression Format:** The `uncached` vector stores tuples `(max_index, type)` representing runs of locals of the same type. Binary search finds the appropriate tuple.

**Sources:** [crates/wasmparser/src/validator/operators.rs:190-212]()

### Non-Defaultable Local Tracking

The `LocalInits` structure tracks initialization status for non-defaultable locals (references without default values):

```mermaid
graph TB
    LOCALINITS["LocalInits"]
    
    LOCALINITS --> LOCALINITVEC["local_inits: Vec&lt;bool&gt;<br/>Init status per local"]
    LOCALINITS --> INITS["inits: Vec&lt;u32&gt;<br/>Modified indices"]
    LOCALINITS --> FIRST["first_non_default_local: u32<br/>Optimization threshold"]
    
    LOCALINITS -.on control pop.-> ROLLBACK["pop_ctrl(height)<br/>Revert local inits"]
```

**Optimization:** Locals below `first_non_default_local` are always considered initialized, avoiding lookup overhead.

**Sources:** [crates/wasmparser/src/validator/operators.rs:83-184]()

---

## Validation Resources and Reuse

To enable efficient parallel validation of functions, the validator provides mechanisms for reusing allocations and sharing immutable type information.

### Parallel Validation Pattern

```mermaid
graph TB
    VALIDATOR["Validator<br/>(main thread)"]
    TYPES["Types<br/>(shared immutable)"]
    
    VALIDATOR --> PARSE["Parse all sections"]
    PARSE --> SNAPSHOT["Snapshot module state"]
    SNAPSHOT --> TYPES
    
    TYPES -.clone Arc.-> FUNC1["FuncToValidate&lt;1&gt;"]
    TYPES -.clone Arc.-> FUNC2["FuncToValidate&lt;2&gt;"]
    TYPES -.clone Arc.-> FUNCN["FuncToValidate&lt;N&gt;"]
    
    FUNC1 --> THREAD1["Thread 1"]
    FUNC2 --> THREAD2["Thread 2"]
    FUNCN --> THREADN["Thread N"]
    
    THREAD1 --> VAL1["FuncValidator::validate()"]
    THREAD2 --> VAL2["FuncValidator::validate()"]
    THREADN --> VALN["FuncValidator::validate()"]
```

### ValidatorResources Trait

The `WasmModuleResources` trait abstracts access to module metadata for validation:

| Method | Purpose |
|--------|---------|
| `sub_type_at(idx)` | Get type definition by index |
| `func_type_at(idx)` | Get function type |
| `table_at(idx)` | Get table definition |
| `memory_at(idx)` | Get memory definition |
| `global_at(idx)` | Get global variable definition |
| `tag_at(idx)` | Get exception tag definition |

**Sources:** [crates/wasmparser/src/validator/core.rs:473-700]()

---

## Error Reporting

`BinaryReaderError` provides detailed error information including the exact byte offset where validation failed.

### Error Structure

```mermaid
graph LR
    ERROR["BinaryReaderError"]
    
    ERROR --> INNER["inner: Box&lt;ErrorInner&gt;"]
    INNER --> MESSAGE["message: String"]
    INNER --> KIND["kind: BinaryReaderErrorKind"]
    INNER --> OFFSET["offset: usize<br/>(byte position)"]
    INNER --> HINT["needed_hint: Option&lt;usize&gt;<br/>(for EOF errors)"]
```

**Sources:** [crates/wasmparser/src/binary_reader.rs:25-120]()

---

## Summary

The binary parsing and validation system provides:

1. **Incremental Parsing**: `Parser` streams `Payload` events without loading entire modules
2. **Low-Level Reading**: `BinaryReader` handles LEB128, strings, and binary primitives
3. **Comprehensive Validation**: `Validator` enforces all WebAssembly specification constraints
4. **Efficient Operators**: `OperatorValidator` validates instructions with optimized stack operations
5. **Parallel Support**: Immutable type sharing enables concurrent function validation
6. **Precise Errors**: All errors include exact byte offsets for diagnostics

This architecture balances performance, memory efficiency, and strict adherence to the WebAssembly specification.

**Sources:** [crates/wasmparser/src/lib.rs:1-28](), [crates/wasmparser/src/validator.rs:1-800](), [crates/wasmparser/src/binary_reader.rs:1-750](), [crates/wasmparser/src/validator/operators.rs:1-2200](), [crates/wasmparser/src/validator/func.rs:1-300]()

---

# Page: Text Format Processing (WAT/WAST)

# Text Format Processing (WAT/WAST)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/wasm-compose/Cargo.toml](crates/wasm-compose/Cargo.toml)
- [crates/wasm-encoder/Cargo.toml](crates/wasm-encoder/Cargo.toml)
- [crates/wasm-metadata/Cargo.toml](crates/wasm-metadata/Cargo.toml)
- [crates/wasm-mutate/Cargo.toml](crates/wasm-mutate/Cargo.toml)
- [crates/wasm-shrink/Cargo.toml](crates/wasm-shrink/Cargo.toml)
- [crates/wasm-smith/Cargo.toml](crates/wasm-smith/Cargo.toml)
- [crates/wasmparser/Cargo.toml](crates/wasmparser/Cargo.toml)
- [crates/wasmprinter/Cargo.toml](crates/wasmprinter/Cargo.toml)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wast/src/component/component.rs](crates/wast/src/component/component.rs)
- [crates/wast/src/core/memory.rs](crates/wast/src/core/memory.rs)
- [crates/wast/src/core/module.rs](crates/wast/src/core/module.rs)
- [crates/wast/src/core/resolve/deinline_import_export.rs](crates/wast/src/core/resolve/deinline_import_export.rs)
- [crates/wast/src/core/table.rs](crates/wast/src/core/table.rs)
- [crates/wast/src/lexer.rs](crates/wast/src/lexer.rs)
- [crates/wast/src/parser.rs](crates/wast/src/parser.rs)
- [crates/wast/src/token.rs](crates/wast/src/token.rs)
- [crates/wast/src/wat.rs](crates/wast/src/wat.rs)
- [crates/wast/tests/comments.rs](crates/wast/tests/comments.rs)
- [crates/wast/tests/parse-fail.rs](crates/wast/tests/parse-fail.rs)
- [crates/wat/Cargo.toml](crates/wat/Cargo.toml)
- [crates/wit-component/Cargo.toml](crates/wit-component/Cargo.toml)

</details>



This document covers the lexical analysis, parsing, and AST construction for WebAssembly's text formats (WAT and WAST) in the `wast` and `wat` crates. These crates convert textual WebAssembly representations into structured AST nodes that can be validated, manipulated, and encoded to binary format.

For information about binary format encoding from these AST structures, see [Binary Encoding and Printing](#2.3). For validation of parsed modules, see [Binary Parsing and Validation](#2.1).

## Architecture Overview

The text format processing pipeline consists of three main phases: lexical analysis, parsing, and name resolution. The `wast` crate provides the core lexing and parsing infrastructure, while the `wat` crate provides a simplified entry point for parsing complete WAT files.

```mermaid
graph TB
    subgraph "Input Layer"
        WAT["WAT/WAST Text<br/>&str"]
    end
    
    subgraph "Lexical Analysis"
        LEXER["Lexer<'a>"]
        TOKENS["Token Stream<br/>TokenKind"]
    end
    
    subgraph "Parsing Infrastructure"
        PARSEBUF["ParseBuffer<'a>"]
        PARSER["Parser<'a>"]
        PARSETRAIT["Parse<'a> trait"]
    end
    
    subgraph "AST Construction"
        WAT_TYPE["Wat<'a>"]
        MODULE["Module<'a>"]
        COMPONENT["Component<'a>"]
        FIELDS["ModuleField<'a><br/>ComponentField<'a>"]
    end
    
    subgraph "Post-Processing"
        RESOLVE["Name Resolution<br/>resolve::resolve"]
        EXPAND["Inline Expansion<br/>expand::expand"]
    end
    
    subgraph "Output"
        BINARY["Binary Format<br/>Vec<u8>"]
    end
    
    WAT --> LEXER
    LEXER --> TOKENS
    TOKENS --> PARSEBUF
    PARSEBUF --> PARSER
    PARSER --> PARSETRAIT
    PARSETRAIT --> WAT_TYPE
    WAT_TYPE --> MODULE
    WAT_TYPE --> COMPONENT
    MODULE --> FIELDS
    COMPONENT --> FIELDS
    MODULE --> RESOLVE
    COMPONENT --> RESOLVE
    RESOLVE --> EXPAND
    EXPAND --> BINARY
    
    style PARSETRAIT fill:#f9f9f9
    style WAT_TYPE fill:#e1f5ff
```

**Text Format Processing Pipeline**

The pipeline transforms raw text through tokenization, recursive descent parsing using the `Parse` trait, and finally performs name resolution to produce a fully resolved AST ready for binary encoding.

Sources: [crates/wast/src/lexer.rs:1-45](), [crates/wast/src/parser.rs:1-63](), [crates/wast/src/wat.rs:1-58]()

## Lexical Analysis

The `Lexer` type in `crates/wast/src/lexer.rs` performs tokenization of WebAssembly text format. It operates on UTF-8 input and produces a stream of `Token` values, accounting for every byte including whitespace and comments.

```mermaid
graph LR
    subgraph "Lexer Components"
        LEXER["Lexer<'a>"]
        INPUT["input: &'a str"]
        CONFUSING["allow_confusing_unicode: bool"]
    end
    
    subgraph "Token Structure"
        TOKEN["Token"]
        KIND["kind: TokenKind"]
        OFFSET["offset: usize"]
        LEN["len: u32"]
    end
    
    subgraph "Token Types"
        LINECOMMENT["LineComment<br/>';; ...'"]
        BLOCKCOMMENT["BlockComment<br/>'(; ... ;)'"]
        WHITESPACE["Whitespace"]
        LPAREN["LParen '('"]
        RPAREN["RParen ')'"]
        STRING["String"]
        ID["Id '$...'"]
        KEYWORD["Keyword"]
        ANNOTATION["Annotation '@...'"]
        INTEGER["Integer"]
        FLOAT["Float"]
        RESERVED["Reserved"]
    end
    
    LEXER --> INPUT
    LEXER --> CONFUSING
    LEXER --> TOKEN
    TOKEN --> KIND
    TOKEN --> OFFSET
    TOKEN --> LEN
    KIND --> LINECOMMENT
    KIND --> BLOCKCOMMENT
    KIND --> WHITESPACE
    KIND --> LPAREN
    KIND --> RPAREN
    KIND --> STRING
    KIND --> ID
    KIND --> KEYWORD
    KIND --> ANNOTATION
    KIND --> INTEGER
    KIND --> FLOAT
    KIND --> RESERVED
```

**Lexer Architecture**

The `Lexer` maintains a reference to the input string and produces `Token` values with precise byte offsets and lengths. Each token is classified by `TokenKind`, covering all valid text format elements.

Sources: [crates/wast/src/lexer.rs:36-63](), [crates/wast/src/lexer.rs:69-119]()

### Key Lexer Types

**`Lexer<'a>`** ([crates/wast/src/lexer.rs:42-45]()):
- `input: &'a str` - The source text being lexed
- `allow_confusing_unicode: bool` - Controls rejection of confusing Unicode characters
- `new(input: &str)` - Creates a new lexer
- `parse(&self, pos: &mut usize)` - Lexes the next token at the given position

**`Token`** ([crates/wast/src/lexer.rs:48-62]()):
- `kind: TokenKind` - Classification of the token
- `offset: usize` - Byte offset in source
- `len: u32` - Byte length of token (limited to 4GB per token)

**`TokenKind`** ([crates/wast/src/lexer.rs:74-119]()):
- `LineComment` - Comments starting with `;;`
- `BlockComment` - Nested block comments `(; ... ;)`
- `LParen` / `RParen` - Parentheses for s-expressions
- `String` - String literals
- `Id` - Identifiers starting with `$`
- `Keyword` - Alphabetic keywords
- `Annotation` - Annotations starting with `@`
- `Integer(IntegerKind)` - Integer literals with metadata
- `Float(FloatKind)` - Float literals with metadata
- `Reserved` - Reserved token sequences

### Lexing Algorithm

The lexer operates byte-by-byte through the input using a single-pass algorithm ([crates/wast/src/lexer.rs:361-508]()):

1. **Whitespace handling** ([crates/wast/src/lexer.rs:510-551]()): Uses a lookup table for fast whitespace detection without full UTF-8 decoding
2. **Comment parsing** ([crates/wast/src/lexer.rs:376-421]()): Handles nested block comments by tracking depth
3. **String parsing** ([crates/wast/src/lexer.rs:878-1065]()): Processes escape sequences and validates UTF-8
4. **Number parsing** ([crates/wast/src/lexer.rs:1199-1354]()): Distinguishes integers from floats, handles hex notation and underscores

The lexer uses the `idchars!()` macro ([crates/wast/src/lexer.rs:278-307]()) to efficiently identify valid identifier characters following the WebAssembly specification.

Sources: [crates/wast/src/lexer.rs:309-508](), [crates/wast/src/lexer.rs:878-1354]()

## Parsing Infrastructure

The parsing layer builds AST structures from the token stream using recursive descent. The core abstraction is the `Parse<'a>` trait, which types implement to define their parsing behavior.

```mermaid
graph TB
    subgraph "Parse Buffer"
        PARSEBUFFER["ParseBuffer<'a>"]
        LEXER_REF["lexer: Lexer<'a>"]
        POSITION["cur: Cell<Position>"]
        ANNOTATIONS["known_annotations"]
        STRINGS["strings: Bump"]
    end
    
    subgraph "Parser Interface"
        PARSER["Parser<'a>"]
        BUF_REF["buf: &'a ParseBuffer<'a>"]
    end
    
    subgraph "Core Operations"
        PARSE_METHOD["parse<T: Parse<'a>>()"]
        PEEK_METHOD["peek<T: Peek>()"]
        PARENS_METHOD["parens<F>()"]
        STEP_METHOD["step<F>()"]
        LOOKAHEAD["lookahead1()"]
    end
    
    subgraph "Parse Trait"
        PARSE_TRAIT["trait Parse<'a>"]
        PARSE_FN["fn parse(Parser<'a>) -> Result<Self>"]
    end
    
    subgraph "Peek Trait"
        PEEK_TRAIT["trait Peek"]
        PEEK_FN["fn peek(Cursor<'_>) -> Result<bool>"]
        DISPLAY_FN["fn display() -> &'static str"]
    end
    
    PARSEBUFFER --> LEXER_REF
    PARSEBUFFER --> POSITION
    PARSEBUFFER --> ANNOTATIONS
    PARSEBUFFER --> STRINGS
    PARSEBUFFER --> PARSER
    PARSER --> BUF_REF
    PARSER --> PARSE_METHOD
    PARSER --> PEEK_METHOD
    PARSER --> PARENS_METHOD
    PARSER --> STEP_METHOD
    PARSER --> LOOKAHEAD
    PARSE_METHOD --> PARSE_TRAIT
    PARSE_TRAIT --> PARSE_FN
    PEEK_METHOD --> PEEK_TRAIT
    PEEK_TRAIT --> PEEK_FN
    PEEK_TRAIT --> DISPLAY_FN
```

**Parser Infrastructure**

The `ParseBuffer` maintains lexer state while `Parser` provides the parsing API. Types implement `Parse` to define their grammar, and `Peek` to enable lookahead.

Sources: [crates/wast/src/parser.rs:298-362](), [crates/wast/src/parser.rs:224-245](), [crates/wast/src/parser.rs:270-292]()

### Core Parser Types

**`ParseBuffer<'a>`** ([crates/wast/src/parser.rs:303-310]()):
- Owns the `Lexer` and maintains parsing state
- `new(input: &str)` - Creates buffer from source text
- `track_instr_spans(&mut self, track: bool)` - Controls span tracking for DWARF info
- Stores strings allocated during parsing in a bump allocator

**`Parser<'a>`** ([crates/wast/src/parser.rs:339-342]()):
- Lightweight handle into a `ParseBuffer` (copy-able)
- `parse<T: Parse<'a>>()` - Parses a `T` from the current position
- `peek<T: Peek>()` - Checks if next token matches type `T`
- `parens<F>()` - Parses content inside parentheses
- `is_empty()` - Checks if at end of input or current s-expression

**`Parse<'a>` trait** ([crates/wast/src/parser.rs:224-245]()):
```rust
pub trait Parse<'a>: Sized {
    fn parse(parser: Parser<'a>) -> Result<Self>;
}
```
Implemented by all AST types to define their parsing logic. Implementations consume tokens from the parser and return either the parsed value or an error.

**`Peek` trait** ([crates/wast/src/parser.rs:270-292]()):
```rust
pub trait Peek {
    fn peek(cursor: Cursor<'_>) -> Result<bool>;
    fn display() -> &'static str;
}
```
Enables lookahead by checking if the next token matches without consuming it.

### Parsing Patterns

The parser supports several common patterns:

**Recursive Descent** ([crates/wast/src/parser.rs:514-564]()):
```rust
impl<'a> Parse<'a> for TableType<'a> {
    fn parse(parser: Parser<'a>) -> Result<Self> {
        Ok(TableType {
            limits: parser.parse()?,
            elem: parser.parse()?,
        })
    }
}
```

**Parenthesized Content** ([crates/wast/src/parser.rs:641-701]()):
Automatically handles `(` and `)` tokens:
```rust
let global = parser.parens(|p| p.parse())?;
```

**Lookahead for Branching** ([crates/wast/src/parser.rs:619-622]()):
```rust
if parser.peek::<u32>()? {
    // parse u32 path
} else {
    // alternative path
}
```

**Lookahead1 for Error Messages** ([crates/wast/src/parser.rs:703-780]()):
```rust
let mut l = parser.lookahead1();
if l.peek::<kw::func>()? {
    // ...
} else if l.peek::<kw::table>()? {
    // ...
} else {
    return Err(l.error()); // generates nice error message
}
```

Sources: [crates/wast/src/parser.rs:485-780]()

## AST Structures

The parsed Abstract Syntax Tree consists of two main entry points: `Module` for core WebAssembly modules and `Component` for component model components.

```mermaid
graph TB
    subgraph "Top-Level Types"
        WAT["Wat<'a>"]
        MODULE["Module<'a>"]
        COMPONENT["Component<'a>"]
    end
    
    subgraph "Module Structure"
        MOD_SPAN["span: Span"]
        MOD_ID["id: Option<Id<'a>>"]
        MOD_NAME["name: Option<NameAnnotation<'a>>"]
        MOD_KIND["kind: ModuleKind<'a>"]
        MOD_TEXT["Text(Vec<ModuleField<'a>>)"]
        MOD_BINARY["Binary(Vec<&'a [u8]>)"]
    end
    
    subgraph "ModuleField Variants"
        F_TYPE["Type"]
        F_REC["Rec"]
        F_IMPORT["Import"]
        F_FUNC["Func"]
        F_TABLE["Table"]
        F_MEMORY["Memory"]
        F_GLOBAL["Global"]
        F_EXPORT["Export"]
        F_START["Start"]
        F_ELEM["Elem"]
        F_DATA["Data"]
        F_TAG["Tag"]
        F_CUSTOM["Custom"]
    end
    
    subgraph "Component Structure"
        COMP_SPAN["span: Span"]
        COMP_ID["id: Option<Id<'a>>"]
        COMP_NAME["name: Option<NameAnnotation<'a>>"]
        COMP_KIND["kind: ComponentKind<'a>"]
        COMP_TEXT["Text(Vec<ComponentField<'a>>)"]
        COMP_BINARY["Binary(Vec<&'a [u8]>)"]
    end
    
    WAT --> MODULE
    WAT --> COMPONENT
    MODULE --> MOD_SPAN
    MODULE --> MOD_ID
    MODULE --> MOD_NAME
    MODULE --> MOD_KIND
    MOD_KIND --> MOD_TEXT
    MOD_KIND --> MOD_BINARY
    MOD_TEXT --> F_TYPE
    MOD_TEXT --> F_REC
    MOD_TEXT --> F_IMPORT
    MOD_TEXT --> F_FUNC
    MOD_TEXT --> F_TABLE
    MOD_TEXT --> F_MEMORY
    MOD_TEXT --> F_GLOBAL
    MOD_TEXT --> F_EXPORT
    MOD_TEXT --> F_START
    MOD_TEXT --> F_ELEM
    MOD_TEXT --> F_DATA
    MOD_TEXT --> F_TAG
    MOD_TEXT --> F_CUSTOM
    COMPONENT --> COMP_SPAN
    COMPONENT --> COMP_ID
    COMPONENT --> COMP_NAME
    COMPONENT --> COMP_KIND
    COMP_KIND --> COMP_TEXT
    COMP_KIND --> COMP_BINARY
```

**AST Type Hierarchy**

The `Wat` enum serves as the entry point, containing either a `Module` or `Component`. Both contain a list of fields representing the various declarations in the WebAssembly module or component.

Sources: [crates/wast/src/wat.rs:7-32](), [crates/wast/src/core/module.rs:9-30](), [crates/wast/src/component/component.rs:9-31]()

### Module AST

**`Wat<'a>`** ([crates/wast/src/wat.rs:14-17]()):
Top-level parsed type for a `*.wat` file, dispatches to either:
- `Module(Module<'a>)` - Core WebAssembly module
- `Component(Component<'a>)` - Component model component

**`Module<'a>`** ([crates/wast/src/core/module.rs:11-20]()):
- `span: Span` - Location where module was defined
- `id: Option<Id<'a>>` - Optional module identifier
- `name: Option<NameAnnotation<'a>>` - Optional `@name` annotation
- `kind: ModuleKind<'a>` - Either `Text(fields)` or `Binary(bytes)`

**`ModuleKind<'a>`** ([crates/wast/src/core/module.rs:23-30]()):
- `Text(Vec<ModuleField<'a>>)` - S-expression defined module with fields
- `Binary(Vec<&'a [u8]>)` - Raw binary bytes from `binary` directive

**`ModuleField<'a>`** ([crates/wast/src/core/module.rs:128-144]()):
Enum representing all possible module-level declarations:
- `Type(Type<'a>)` - Type definitions
- `Rec(Rec<'a>)` - Recursive type groups
- `Import(Imports<'a>)` - Import declarations
- `Func(Func<'a>)` - Function definitions
- `Table(Table<'a>)` - Table definitions
- `Memory(Memory<'a>)` - Memory definitions
- `Global(Global<'a>)` - Global variable definitions
- `Export(Export<'a>)` - Export declarations
- `Start(Index<'a>)` - Start function index
- `Elem(Elem<'a>)` - Element segments
- `Data(Data<'a>)` - Data segments
- `Tag(Tag<'a>)` - Exception tags
- `Custom(Custom<'a>)` - Custom sections

Each variant corresponds to a module field from the WebAssembly specification.

Sources: [crates/wast/src/core/module.rs:127-203]()

### Component AST

**`Component<'a>`** ([crates/wast/src/component/component.rs:12-21]()):
Similar structure to `Module` but for the component model:
- `span: Span`
- `id: Option<Id<'a>>`
- `name: Option<NameAnnotation<'a>>`
- `kind: ComponentKind<'a>`

**`ComponentField<'a>`** ([crates/wast/src/component/component.rs:131-148]()):
Component-level declarations including:
- `CoreModule(CoreModule<'a>)` - Embedded core modules
- `CoreInstance(CoreInstance<'a>)` - Core module instances
- `Component(NestedComponent<'a>)` - Nested components
- `Instance(Instance<'a>)` - Component instances
- `Alias(Alias<'a>)` - Aliases to other items
- `Type(Type<'a>)` - Component type definitions
- `CanonicalFunc(CanonicalFunc<'a>)` - Canonical ABI functions
- `Func(Func<'a>)` - Component functions
- `Start(Start<'a>)` - Instantiation-time start function
- `Import(ComponentImport<'a>)` - Component imports
- `Export(ComponentExport<'a>)` - Component exports

Sources: [crates/wast/src/component/component.rs:128-217]()

### Common Token Types

**`Id<'a>`** ([crates/wast/src/token.rs:54-58]()):
Represents identifiers starting with `$`:
- `name: &'a str` - The identifier name (without `$`)
- `generation: u32` - For generated/gensym identifiers
- `span: Span` - Source location

**`Index<'a>`** ([crates/wast/src/token.rs:164-171]()):
References to items, either by index or identifier:
- `Num(u32, Span)` - Numeric index
- `Id(Id<'a>)` - Symbolic identifier

The distinction is resolved during name resolution phase.

**`Span`** ([crates/wast/src/token.rs:14-16]()):
Source location information:
- `offset: usize` - Byte offset in source
- `linecol_in(&self, text: &str)` - Converts to line/column

Sources: [crates/wast/src/token.rs:48-244]()

## Name Resolution and Expansion

After parsing, the AST undergoes two transformations: expansion of inline shorthands and name resolution to convert symbolic references to numeric indices.

```mermaid
graph TB
    subgraph "Input AST"
        PARSED["Parsed Module/Component<br/>with Index::Id references"]
        INLINE["Inline imports/exports<br/>on fields"]
        IMPLICIT["Implicit type uses"]
    end
    
    subgraph "Expansion Phase"
        DEINLINE["deinline_import_export::run"]
        EXTRACT_IMPORTS["Extract inline imports<br/>to Import fields"]
        EXTRACT_EXPORTS["Extract inline exports<br/>to Export fields"]
        EXPAND_TABLES["Expand inline table data<br/>to Elem segments"]
        EXPAND_MEMORY["Expand inline memory data<br/>to Data segments"]
    end
    
    subgraph "Resolution Phase"
        BUILD_NAMESPACE["Build Namespaces"]
        FUNC_NS["FuncNamespace"]
        TABLE_NS["TableNamespace"]
        MEMORY_NS["MemoryNamespace"]
        GLOBAL_NS["GlobalNamespace"]
        TYPE_NS["TypeNamespace"]
        RESOLVE_REFS["Resolve Index::Id<br/>to Index::Num"]
    end
    
    subgraph "Output AST"
        RESOLVED["Fully Resolved AST<br/>Index::Num only"]
        READY["Ready for binary encoding"]
    end
    
    PARSED --> INLINE
    PARSED --> IMPLICIT
    INLINE --> DEINLINE
    DEINLINE --> EXTRACT_IMPORTS
    DEINLINE --> EXTRACT_EXPORTS
    DEINLINE --> EXPAND_TABLES
    DEINLINE --> EXPAND_MEMORY
    EXTRACT_IMPORTS --> BUILD_NAMESPACE
    EXTRACT_EXPORTS --> BUILD_NAMESPACE
    EXPAND_TABLES --> BUILD_NAMESPACE
    EXPAND_MEMORY --> BUILD_NAMESPACE
    BUILD_NAMESPACE --> FUNC_NS
    BUILD_NAMESPACE --> TABLE_NS
    BUILD_NAMESPACE --> MEMORY_NS
    BUILD_NAMESPACE --> GLOBAL_NS
    BUILD_NAMESPACE --> TYPE_NS
    FUNC_NS --> RESOLVE_REFS
    TABLE_NS --> RESOLVE_REFS
    MEMORY_NS --> RESOLVE_REFS
    GLOBAL_NS --> RESOLVE_REFS
    TYPE_NS --> RESOLVE_REFS
    RESOLVE_REFS --> RESOLVED
    RESOLVED --> READY
```

**Name Resolution Pipeline**

The AST is transformed through expansion (removing syntactic sugar) and resolution (converting names to indices), producing an AST ready for binary encoding.

Sources: [crates/wast/src/core/module.rs:33-62](), [crates/wast/src/core/resolve/deinline_import_export.rs:1-244]()

### Expansion Phase

The expansion phase transforms inline shorthand syntax into explicit module fields. This is implemented in `deinline_import_export::run` ([crates/wast/src/core/resolve/deinline_import_export.rs:6-244]()).

**Inline Export Expansion** ([crates/wast/src/core/resolve/deinline_import_export.rs:10-12]()):
Functions, tables, memories, and globals can have inline exports:
```wat
(func $f (export "name") ...)
```
These are extracted into separate `Export` fields with generated identifiers if needed.

**Inline Import Transformation** ([crates/wast/src/core/resolve/deinline_import_export.rs:14-31]()):
Inline imports like:
```wat
(func $f (import "m" "n") ...)
```
Are converted to separate `Import` fields.

**Inline Data Expansion** ([crates/wast/src/core/resolve/deinline_import_export.rs:55-94]()):
Memories with inline data:
```wat
(memory (data "hello"))
```
Are split into a normal memory definition and a separate active `Data` segment.

**Inline Element Expansion** ([crates/wast/src/core/resolve/deinline_import_export.rs:120-162]()):
Tables with inline elements:
```wat
(table funcref (elem $f1 $f2))
```
Are split into a normal table and an active `Elem` segment.

Sources: [crates/wast/src/core/resolve/deinline_import_export.rs:6-244]()

### Name Resolution

After expansion, all `Index::Id` references are resolved to `Index::Num` using namespace tables. This is coordinated by the `resolve::resolve` function which builds namespace maps and resolves all references.

**Namespace Structure**:
Each item type (functions, tables, memories, globals, types, etc.) has its own namespace mapping from `Id` to numeric index. Items are indexed in the order they appear or are imported.

**Resolution Process**:
1. Build namespace maps by iterating through fields
2. Walk the AST and replace all `Index::Id` with `Index::Num` lookups
3. Report errors for undefined identifiers
4. Ensure index validity

The `Module::resolve()` method ([crates/wast/src/core/module.rs:56-61]()) performs this transformation and returns a `Names` structure containing the namespace mappings.

Sources: [crates/wast/src/core/module.rs:33-62]()

## Integration Points

The text format processing integrates with other wasm-tools components at several key points:

**Entry Point - `wat` crate** ([crates/wat/Cargo.toml:22-23]()):
The `wat` crate provides a simplified API that wraps `wast`:
- Exports `wast` with the `wasm-module` feature
- Used by the `wasm-tools parse` CLI command

**Encoding to Binary** ([crates/wast/src/core/module.rs:64-90]()):
The `Module::encode()` and `Component::encode()` methods convert the resolved AST to binary format using `wasm-encoder`. The encoding process:
1. Calls `resolve()` to ensure AST is fully resolved
2. Walks the AST and emits corresponding binary sections
3. Returns `Vec<u8>` ready to write as a `*.wasm` file

**DWARF Support** ([crates/wast/src/parser.rs:393-403]()):
When `ParseBuffer::track_instr_spans(true)` is enabled, the parser tracks source spans for every instruction. This enables DWARF debug information generation during encoding via the `dwarf` feature flag.

**Custom Sections** ([crates/wast/src/core/module.rs:143](), [crates/wast/src/component/component.rs:146-147]()):
The AST supports custom sections through `Custom` and `Producers` fields, allowing arbitrary metadata to be embedded in the module.

**Error Reporting** ([crates/wast/src/token.rs:28-40]()):
All AST nodes carry `Span` information, enabling precise error messages with line/column information via `Span::linecol_in()`.

Sources: [crates/wat/Cargo.toml:1-35](), [crates/wast/src/core/module.rs:64-90](), [crates/wast/src/parser.rs:393-403]()

---

# Page: Binary Encoding and Printing

# Binary Encoding and Printing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/wasm-compose/Cargo.toml](crates/wasm-compose/Cargo.toml)
- [crates/wasm-encoder/Cargo.toml](crates/wasm-encoder/Cargo.toml)
- [crates/wasm-encoder/src/core/code.rs](crates/wasm-encoder/src/core/code.rs)
- [crates/wasm-encoder/src/core/instructions.rs](crates/wasm-encoder/src/core/instructions.rs)
- [crates/wasm-encoder/src/core/types.rs](crates/wasm-encoder/src/core/types.rs)
- [crates/wasm-metadata/Cargo.toml](crates/wasm-metadata/Cargo.toml)
- [crates/wasm-mutate/Cargo.toml](crates/wasm-mutate/Cargo.toml)
- [crates/wasm-mutate/src/module.rs](crates/wasm-mutate/src/module.rs)
- [crates/wasm-mutate/src/mutators/translate.rs](crates/wasm-mutate/src/mutators/translate.rs)
- [crates/wasm-shrink/Cargo.toml](crates/wasm-shrink/Cargo.toml)
- [crates/wasm-smith/Cargo.toml](crates/wasm-smith/Cargo.toml)
- [crates/wasmparser/Cargo.toml](crates/wasmparser/Cargo.toml)
- [crates/wasmparser/benches/benchmark.rs](crates/wasmparser/benches/benchmark.rs)
- [crates/wasmparser/src/arity.rs](crates/wasmparser/src/arity.rs)
- [crates/wasmparser/src/binary_reader.rs](crates/wasmparser/src/binary_reader.rs)
- [crates/wasmparser/src/lib.rs](crates/wasmparser/src/lib.rs)
- [crates/wasmparser/src/limits.rs](crates/wasmparser/src/limits.rs)
- [crates/wasmparser/src/readers/core/operators.rs](crates/wasmparser/src/readers/core/operators.rs)
- [crates/wasmparser/src/readers/core/types.rs](crates/wasmparser/src/readers/core/types.rs)
- [crates/wasmparser/src/validator.rs](crates/wasmparser/src/validator.rs)
- [crates/wasmparser/src/validator/core.rs](crates/wasmparser/src/validator/core.rs)
- [crates/wasmparser/src/validator/func.rs](crates/wasmparser/src/validator/func.rs)
- [crates/wasmparser/src/validator/operators.rs](crates/wasmparser/src/validator/operators.rs)
- [crates/wasmprinter/Cargo.toml](crates/wasmprinter/Cargo.toml)
- [crates/wasmprinter/src/lib.rs](crates/wasmprinter/src/lib.rs)
- [crates/wasmprinter/src/operator.rs](crates/wasmprinter/src/operator.rs)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wat/Cargo.toml](crates/wat/Cargo.toml)
- [crates/wit-component/Cargo.toml](crates/wit-component/Cargo.toml)
- [crates/wit-component/src/gc.rs](crates/wit-component/src/gc.rs)

</details>



This page documents binary format processing in `wasm-tools`, covering two complementary crates:
- **`wasm-encoder`**: Programmatically constructs WebAssembly binaries using builder-style APIs
- **`wasmprinter`**: Converts WebAssembly binaries to human-readable text format (WAT)

Together, these crates enable round-tripping between binary and text representations, supporting debugging, code generation, and transformation workflows.

For parsing and validation of binaries, see page 2.1. For text format processing (WAT/WAST), see page 2.2.

## Module Construction Architecture

The `wasm-encoder` crate provides a builder-based API for constructing WebAssembly modules programmatically. The architecture centers around the `Module` struct and section-specific builders.

**Module Construction Flow**
```mermaid
graph TD
    start["Start Module Construction"] --> module["Module::new()"]
    module --> sections["Add Sections"]
    sections --> types["TypeSection"]
    sections --> imports["ImportSection"] 
    sections --> functions["FunctionSection"]
    sections --> tables["TableSection"]
    sections --> memory["MemorySection"]
    sections --> globals["GlobalSection"]
    sections --> exports["ExportSection"]
    sections --> elements["ElementSection"]
    sections --> code["CodeSection"]
    sections --> data["DataSection"]
    
    types --> combine["module.section()"]
    imports --> combine
    functions --> combine
    tables --> combine
    memory --> combine
    globals --> combine
    exports --> combine
    elements --> combine
    code --> combine
    data --> combine
    
    combine --> finish["module.finish()"]
    finish --> binary["WebAssembly Binary"]
```

Sources:
- [crates/wasm-encoder/src/lib.rs:11-42](crates/wasm-encoder/src/lib.rs:11-42)
- [crates/wasm-encoder/src/core/types.rs:1-27](crates/wasm-encoder/src/core/types.rs:1-27)
- [crates/wasm-encoder/src/core/code.rs:8-40](crates/wasm-encoder/src/core/code.rs:8-40)

## Core Section Builders

The `wasm-encoder` provides dedicated builders for each WebAssembly section type. Each builder implements the `Section` trait and can be added to a `Module`.

### Section Builder Classes

**Core Section Builders**
```mermaid
classDiagram
    class Section {
        <<trait>>
        id(): u8
        encode(): Vec~u8~
    }
    
    class TypeSection {
        bytes: Vec~u8~
        num_added: u32
        
        ty(): TypeSectionBuilder
        function(): &mut Self
        array(): &mut Self 
        struct_(): &mut Self
    }
    
    class FunctionSection {
        bytes: Vec~u8~
        num_added: u32
        
        function(type_index: u32): &mut Self
    }
    
    class CodeSection {
        bytes: Vec~u8~
        num_added: u32
        
        function(func: &Function): &mut Self
        raw(data: &[u8]): &mut Self
    }
    
    class ImportSection {
        bytes: Vec~u8~
        num_added: u32
        
        import(module: &str, name: &str, ty: EntityType): &mut Self
    }
    
    class ExportSection {
        bytes: Vec~u8~
        num_added: u32
        
        export(name: &str, kind: ExportKind, index: u32): &mut Self
    }
    
    Section <|-- TypeSection
    Section <|-- FunctionSection  
    Section <|-- CodeSection
    Section <|-- ImportSection
    Section <|-- ExportSection
```

Sources:
- [crates/wasm-encoder/src/core/types.rs:40-80](crates/wasm-encoder/src/core/types.rs:40-80)
- [crates/wasm-encoder/src/core/code.rs:41-77](crates/wasm-encoder/src/core/code.rs:41-77)
- [crates/wasm-encoder/src/lib.rs:11-42](crates/wasm-encoder/src/lib.rs:11-42)

### Type System Encoding

The type system encoding supports all WebAssembly value types and complex types like function signatures, structs, and arrays.

**Type Encoding Hierarchy**
```mermaid
graph TD
    subgraph "Type Encoding"
        TypeSection --> SubType["SubType"]
        SubType --> CompositeType["CompositeType"]
        CompositeType --> FuncType["FuncType"]
        CompositeType --> ArrayType["ArrayType"]
        CompositeType --> StructType["StructType"]
        CompositeType --> ContType["ContType"]
        
        FuncType --> params["params: Vec<ValType>"]
        FuncType --> results["results: Vec<ValType>"]
        
        ArrayType --> field_type["FieldType"]
        StructType --> fields["fields: Vec<FieldType>"]
        
        field_type --> StorageType["StorageType"]
        field_type --> mutable["mutable: bool"]
    end
```

Sources:
- [crates/wasm-encoder/src/core/types.rs:5-38](crates/wasm-encoder/src/core/types.rs:5-38)
- [crates/wasm-encoder/src/core/types.rs:40-120](crates/wasm-encoder/src/core/types.rs:40-120)

## Function and Code Encoding

Function encoding involves building function bodies with local variables and instruction sequences. The `Function` struct provides the primary interface for constructing function bodies.

### Function Construction

**Function Building Process**
```mermaid
flowchart TD
    start["Function::new(locals)"] --> locals_def["Define Local Variables"]
    locals_def --> instructions["Add Instructions"]
    instructions --> inst_sink["InstructionSink"]
    inst_sink --> individual["Individual Instructions"]
    individual --> i32_const["i32_const()"]
    individual --> local_get["local_get()"]  
    individual --> call["call()"]
    individual --> if_block["if_()"]
    individual --> end_instr["end()"]
    
    i32_const --> code_section["Add to CodeSection"]
    local_get --> code_section
    call --> code_section
    if_block --> code_section
    end_instr --> code_section
    
    code_section --> module_section["module.section(&code)"]
```

**Function Builder Architecture**
```mermaid
classDiagram
    class Function {
        bytes: Vec~u8~
        
        new(locals: Vec~(u32, ValType)~): Function
        new_with_locals_types(locals: Vec~ValType~): Function
        instructions(): InstructionSink
        instruction(instr: &Instruction): &mut Self
        raw(bytes: Vec~u8~): &mut Self
        byte_len(): usize
        into_raw_body(): Vec~u8~
    }
    
    class InstructionSink {
        sink: &mut Vec~u8~
        
        i32_const(value: i32): &mut Self
        i64_const(value: i64): &mut Self
        local_get(local_index: u32): &mut Self
        local_set(local_index: u32): &mut Self
        call(function_index: u32): &mut Self
        if_(blockty: BlockType): &mut Self
        else_(): &mut Self
        end(): &mut Self
        br(relative_depth: u32): &mut Self
        return_(): &mut Self
    }
    
    Function --> InstructionSink
```

Sources:
- [crates/wasm-encoder/src/core/code.rs:148-220](crates/wasm-encoder/src/core/code.rs:148-220)
- [crates/wasm-encoder/src/core/code.rs:222-240](crates/wasm-encoder/src/core/code.rs:222-240)
- [crates/wasm-encoder/src/core/code.rs:47-77](crates/wasm-encoder/src/core/code.rs:47-77)

### Instruction Encoding

The `InstructionSink` provides methods for all WebAssembly instructions. Instructions are encoded directly into the function body as they are added.

**Control Flow Instructions**
```mermaid
graph TD
    subgraph "Control Flow Encoding"
        block_start["block/loop/if"] --> block_type["BlockType"]
        block_type --> empty["Empty"]
        block_type --> single_type["Type(ValType)"]
        block_type --> func_type["FuncType(u32)"]
        
        branch["br/br_if"] --> depth["relative_depth: u32"]
        br_table["br_table"] --> targets["BrTableTargets"]
        
        call_instr["call"] --> func_idx["function_index: u32"]
        call_indirect["call_indirect"] --> type_idx["type_index: u32"]
        call_indirect --> table_idx["table_index: u32"]
    end
```

**Memory and Variable Instructions**  
```mermaid
graph TD
    subgraph "Memory and Variable Encoding"
        loads["load instructions"] --> memarg["MemArg"]
        stores["store instructions"] --> memarg
        memarg --> align["align: u8"]
        memarg --> offset["offset: u64"]
        memarg --> memory["memory: u32"]
        
        locals["local.get/set/tee"] --> local_idx["local_index: u32"]
        globals["global.get/set"] --> global_idx["global_index: u32"]
    end
```

Sources:
- [crates/wasm-encoder/src/core/code.rs:300-500](crates/wasm-encoder/src/core/code.rs:300-500)
- [crates/wasmparser/src/readers/core/operators.rs:71-95](crates/wasmparser/src/readers/core/operators.rs:71-95)

## Module Assembly and Encoding

Once all sections are built, they must be combined into a complete WebAssembly module and encoded to binary format.

### Module Builder

**Module Assembly Process**
```mermaid
flowchart TD
    module["Module::new()"] --> add_sections["Add Sections"]
    add_sections --> type_sec["module.section(&types)"]
    add_sections --> import_sec["module.section(&imports)"]
    add_sections --> func_sec["module.section(&functions)"]
    add_sections --> table_sec["module.section(&tables)"]
    add_sections --> memory_sec["module.section(&memory)"]
    add_sections --> global_sec["module.section(&globals)"]
    add_sections --> export_sec["module.section(&exports)"]
    add_sections --> elem_sec["module.section(&elements)"]
    add_sections --> code_sec["module.section(&code)"]
    add_sections --> data_sec["module.section(&data)"]
    
    type_sec --> finalize["module.finish()"]
    import_sec --> finalize
    func_sec --> finalize
    table_sec --> finalize
    memory_sec --> finalize
    global_sec --> finalize
    export_sec --> finalize
    elem_sec --> finalize
    code_sec --> finalize
    data_sec --> finalize
    
    finalize --> binary["Vec<u8> WebAssembly Binary"]
```

**Module Encoder Structure**
```mermaid
classDiagram
    class Module {
        bytes: Vec~u8~
        
        new(): Module
        section(section: &impl Section): &mut Module
        as_slice(): &[u8]
        finish(): Vec~u8~
    }
    
    class Encode {
        <<trait>>
        encode(sink: &mut Vec~u8~)
    }
    
    class Section {
        <<trait>>
        id(): u8
        encode(sink: &mut Vec~u8~)
    }
    
    Module --> Section
    Section --> Encode
```

Sources:
- [crates/wasm-encoder/src/lib.rs:11-42](crates/wasm-encoder/src/lib.rs:11-42)
- [crates/wasm-encoder/src/core/code.rs:112-121](crates/wasm-encoder/src/core/code.rs:112-121)

### Binary Format Structure

The final encoded WebAssembly binary follows the WebAssembly specification format:

| Section | ID | Content |
|---------|----|----|
| Custom | 0 | Custom data (names, debug info) |
| Type | 1 | Function signatures and types |
| Import | 2 | Imported functions, tables, memories, globals |
| Function | 3 | Function type indices |
| Table | 4 | Table declarations |
| Memory | 5 | Memory declarations |
| Global | 6 | Global variable declarations |
| Export | 7 | Exported items |
| Start | 8 | Start function index |
| Element | 9 | Table initialization data |
| Code | 10 | Function bodies |
| Data | 11 | Memory initialization data |

Sources:
- [crates/wasm-encoder/src/core/code.rs:118-122](crates/wasm-encoder/src/core/code.rs:118-122)
- [crates/wasm-encoder/src/core/types.rs:1-4](crates/wasm-encoder/src/core/types.rs:1-4)

## Practical Usage Examples

The `wasm-encoder` is designed for programmatic WebAssembly module generation. Here are common usage patterns and examples.

### Basic Module Construction

**Simple Function Module**
```mermaid
flowchart LR
    start["Create Module"] --> types["Add Function Type<br/>(i32, i32) -> i32"]
    types --> func_section["Add Function<br/>type index 0"]
    func_section --> func_body["Create Function Body<br/>local.get 0<br/>local.get 1<br/>i32.add"]
    func_body --> code_section["Add to Code Section"]
    code_section --> export_section["Export as 'add'"]
    export_section --> finish["module.finish()"]
```

This corresponds to the following conceptual WebAssembly module:
```wasm
(module
  (type (func (param i32 i32) (result i32)))
  (func (type 0)
    local.get 0
    local.get 1
    i32.add)
  (export "add" (func 0)))
```

### Advanced Features

**Memory and Global Usage**
```mermaid
graph TD
    subgraph "Memory Operations"
        memory_section["MemorySection"] --> memory_type["MemoryType::new(1, Some(10))"]
        data_section["DataSection"] --> active_data["ActiveData{memory: 0, offset: 0}"]
        active_data --> data_bytes["data: &[1,2,3,4]"]
    end
    
    subgraph "Global Variables"  
        global_section["GlobalSection"] --> global_type["GlobalType{val_type: I32, mutable: true}"]
        global_type --> init_expr["ConstExpr::i32_const(42)"]
    end
    
    subgraph "Function Body"
        load_instr["i32.load"] --> memarg["MemArg{align: 2, offset: 0}"]
        global_get["global.get 0"] --> global_idx["global_index: 0"]
    end
```

Sources:
- [crates/wasm-encoder/src/core/code.rs:12-40](crates/wasm-encoder/src/core/code.rs:12-40)
- [crates/wasm-encoder/src/core/code.rs:147-183](crates/wasm-encoder/src/core/code.rs:147-183)
- [crates/wasm-encoder/src/core/code.rs:272-284](crates/wasm-encoder/src/core/code.rs:272-284)

## Integration with Wasm-Tools Ecosystem

The `wasm-encoder` integrates with other `wasm-tools` components to provide a complete WebAssembly development pipeline.

### Encoding Pipeline Integration

**Round-Trip Processing**
```mermaid
flowchart TD
    start["Source Code/Data"] --> generate["Generate with wasm-encoder"]
    generate --> binary["WebAssembly Binary"]
    binary --> validate["Validate with wasmparser"]
    validate --> transform["Transform/Optimize"]
    transform --> reencode["Re-encode"]
    reencode --> final["Final WebAssembly"]
    
    binary --> print["Print with wasmprinter"]
    print --> wat["WebAssembly Text"]
    wat --> debug["Debug/Inspect"]
```

**Cross-Component Data Flow**
```mermaid
graph LR
    subgraph "Generation"
        encoder["wasm-encoder"] --> module_bytes["Module Bytes"]
    end
    
    subgraph "Validation"  
        module_bytes --> parser["wasmparser::Parser"]
        parser --> validator["wasmparser::Validator"]
    end
    
    subgraph "Analysis"
        validator --> types["Types Information"]
        types --> analysis["Static Analysis"]
    end
    
    subgraph "Transformation"
        analysis --> mutate["wasm-mutate"]
        mutate --> new_binary["Modified Binary"]
    end
```

### Common Use Cases

| Use Case | Components | Description |
|----------|------------|-------------|
| Code Generation | `wasm-encoder` | Generate WebAssembly from DSL or compiler |
| Module Composition | `wasm-encoder` + `wasm-compose` | Combine multiple modules |
| Optimization | `wasm-encoder` + `wasmparser` | Parse, transform, re-encode |
| Testing | `wasm-encoder` + `wasm-smith` | Generate test cases |
| Debugging | `wasm-encoder` + `wasmprinter` | Generate readable output |

Sources:
- [crates/wasm-encoder/src/lib.rs:1-42](crates/wasm-encoder/src/lib.rs:1-42)
- [crates/wasm-compose/src/encoding.rs:1-25](crates/wasm-compose/src/encoding.rs:1-25)
- [crates/wit-component/src/gc.rs:1-50](crates/wit-component/src/gc.rs:1-50)

## Integration and Usage

The binary format processing components work together to form a complete pipeline for working with WebAssembly binaries:

```mermaid
flowchart LR
    wasm["WebAssembly Binary"] --> parse["Parse with Parser"]
    parse --> validate["Validate with Validator"]
    validate --> func_validate["Validate Functions"]
    parse --> print["Print with wasmprinter"]
    print --> wat["WebAssembly Text (WAT)"]
    
    inmem["In-memory Representation"] --> encode["Encode with wasm-encoder"]
    encode --> new_wasm["New WebAssembly Binary"]
    
    validate --> tools["Higher-level Tools<br>(Transformations, Analysis)"]
```

These components provide the foundation for all WebAssembly processing in the `wasm-tools` ecosystem, including:
- Validation tools for checking WebAssembly modules
- Transformation and optimization tools
- Debugging and analysis tools
- WebAssembly component model tools

Sources:
- [crates/wasmparser/benches/benchmark.rs:77-243](crates/wasmparser/benches/benchmark.rs:77-243)

---

# Page: WebAssembly Component Model

# WebAssembly Component Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/wit-component/src/dummy.rs](crates/wit-component/src/dummy.rs)
- [crates/wit-component/src/encoding.rs](crates/wit-component/src/encoding.rs)
- [crates/wit-component/src/encoding/world.rs](crates/wit-component/src/encoding/world.rs)
- [crates/wit-component/src/lib.rs](crates/wit-component/src/lib.rs)
- [crates/wit-component/src/metadata.rs](crates/wit-component/src/metadata.rs)
- [crates/wit-component/src/printing.rs](crates/wit-component/src/printing.rs)
- [crates/wit-component/src/validation.rs](crates/wit-component/src/validation.rs)
- [crates/wit-component/tests/components.rs](crates/wit-component/tests/components.rs)
- [crates/wit-component/tests/interfaces.rs](crates/wit-component/tests/interfaces.rs)
- [crates/wit-component/tests/linking.rs](crates/wit-component/tests/linking.rs)
- [crates/wit-component/tests/targets.rs](crates/wit-component/tests/targets.rs)
- [crates/wit-component/tests/wit.rs](crates/wit-component/tests/wit.rs)
- [crates/wit-dylib/src/bindgen.rs](crates/wit-dylib/src/bindgen.rs)
- [crates/wit-dylib/src/lib.rs](crates/wit-dylib/src/lib.rs)
- [crates/wit-dylib/tests/roundtrip.rs](crates/wit-dylib/tests/roundtrip.rs)
- [crates/wit-encoder/src/from_parser.rs](crates/wit-encoder/src/from_parser.rs)
- [crates/wit-parser/src/abi.rs](crates/wit-parser/src/abi.rs)
- [crates/wit-parser/src/ast.rs](crates/wit-parser/src/ast.rs)
- [crates/wit-parser/src/ast/lex.rs](crates/wit-parser/src/ast/lex.rs)
- [crates/wit-parser/src/ast/resolve.rs](crates/wit-parser/src/ast/resolve.rs)
- [crates/wit-parser/src/decoding.rs](crates/wit-parser/src/decoding.rs)
- [crates/wit-parser/src/lib.rs](crates/wit-parser/src/lib.rs)
- [crates/wit-parser/src/live.rs](crates/wit-parser/src/live.rs)
- [crates/wit-parser/src/resolve/clone.rs](crates/wit-parser/src/resolve/clone.rs)
- [crates/wit-parser/src/resolve/mod.rs](crates/wit-parser/src/resolve/mod.rs)
- [crates/wit-parser/src/sizealign.rs](crates/wit-parser/src/sizealign.rs)
- [fuzz/src/roundtrip_wit.rs](fuzz/src/roundtrip_wit.rs)
- [src/bin/wasm-tools/component.rs](src/bin/wasm-tools/component.rs)
- [tests/cli/multiple-packages-multiple-main-worlds.wit.stderr](tests/cli/multiple-packages-multiple-main-worlds.wit.stderr)

</details>



## Purpose and Scope

This page provides an overview of the WebAssembly Component Model implementation in `wasm-tools`, covering the transformation of core WebAssembly modules into components using WIT (WebAssembly Interface Types) definitions and the canonical ABI. The Component Model enables high-level interface composition, strong typing, and language-agnostic interoperability between WebAssembly modules.

**Related pages:**
- For CLI commands and user-facing tools, see [CLI Tools Reference](#1.2)
- For core module parsing and validation (non-component), see [Binary Parsing and Validation](#2.1)
- For detailed WIT processing internals, see [WIT Processing and Resolution](#3.1)
- For encoding implementation details, see [Component Encoding and Transformation](#3.2)
- For type system specifics, see [Component Type System and Validation](#3.3)

## Component Model Overview

The Component Model extends core WebAssembly with:
- **High-level types**: Records, variants, resources, lists, strings
- **Interface definitions**: Typed imports and exports using WIT
- **Virtualization**: Components can be composed and linked without knowledge of internal implementation
- **Language neutrality**: Canonical ABI defines standard representation for cross-language interop

```mermaid
graph TB
    CoreModule["Core Wasm Module<br/>.wasm file"]
    WITDef["WIT Definition<br/>*.wit files"]
    Metadata["Embedded Metadata<br/>component-type section"]
    
    ComponentEncoder["ComponentEncoder<br/>(encoding.rs)"]
    Adapters["Adapter Modules<br/>(e.g., WASI preview1)"]
    
    Component["Component<br/>(.wasm component)"]
    
    CoreModule --> ComponentEncoder
    WITDef --> ComponentEncoder
    Metadata --> ComponentEncoder
    Adapters --> ComponentEncoder
    
    ComponentEncoder --> Component
    
    Component --> Linker["Linker<br/>(linking.rs)"]
    Component --> WitPrinter["WitPrinter<br/>(printing.rs)"]
    Component --> Validator["Component Validator<br/>(validation.rs)"]
    
    style ComponentEncoder fill:#fffacd
    style Component fill:#e1e1ff
```

**Sources:** [crates/wit-component/src/encoding.rs:1-73](), [crates/wit-component/src/lib.rs:1-179]()

## WIT Language

WIT (WebAssembly Interface Types) is a textual format for defining component interfaces. It consists of packages containing interfaces and worlds.

### Core WIT Structures

```mermaid
graph TB
    Resolve["Resolve<br/>Complete resolved WIT"]
    Package["Package<br/>namespace:name@version"]
    World["World<br/>Component contract"]
    Interface["Interface<br/>Type + function collection"]
    TypeDef["TypeDef<br/>Type definitions"]
    Function["Function<br/>Callable operation"]
    
    Resolve --> Package
    Package --> World
    Package --> Interface
    World --> Interface
    Interface --> TypeDef
    Interface --> Function
    
    World --> ImportExport["Imports/Exports<br/>IndexMap<WorldKey, WorldItem>"]
    
    TypeDef --> TypeDefKind["TypeDefKind:<br/>Record, Variant,<br/>Resource, List, etc."]
```

**Sources:** [crates/wit-parser/src/lib.rs:72-145](), [crates/wit-parser/src/resolve/mod.rs:1-49]()

### WIT Document Structure

A typical WIT document defines a package with interfaces and worlds:

```wit
package wasi:http@0.2.0;

interface types {
  record request {
    method: string,
    uri: string,
  }
  
  resource response {
    constructor(status: u16);
    status: func() -> u16;
  }
}

world proxy {
  import types;
  export handler: func(req: request) -> response;
}
```

The `Resolve` structure ([crates/wit-parser/src/resolve/mod.rs:42-91]()) maintains all parsed WIT information in arenas:
- `packages`: Arena of `Package` structures
- `interfaces`: Arena of `Interface` structures  
- `worlds`: Arena of `World` structures
- `types`: Arena of `TypeDef` structures

**Sources:** [crates/wit-parser/src/lib.rs:100-145](), [crates/wit-parser/src/resolve/mod.rs:42-91]()

## ComponentEncoder: Core to Component Transformation

The `ComponentEncoder` class ([crates/wit-component/src/encoding.rs:93-428]()) orchestrates the transformation from core modules to components.

### Encoding Pipeline

```mermaid
graph LR
    Input["Input:<br/>Core Module bytes<br/>WIT metadata"]
    
    Validate["ValidatedModule<br/>validate imports/exports"]
    
    EncodingState["EncodingState<br/>component: ComponentBuilder<br/>module_index<br/>instance_index<br/>shim_instance_index"]
    
    EncodeCore["encode_core_modules()<br/>Add main + adapters"]
    EncodeImports["encode_imports()<br/>Component imports"]
    EncodeInst["encode_core_instantiation()<br/>Instantiate & link"]
    EncodeExports["encode_exports()<br/>Component exports"]
    
    Output["Output:<br/>Component bytes"]
    
    Input --> Validate
    Validate --> EncodingState
    EncodingState --> EncodeCore
    EncodeCore --> EncodeImports
    EncodeImports --> EncodeInst
    EncodeInst --> EncodeExports
    EncodeExports --> Output
```

**Sources:** [crates/wit-component/src/encoding.rs:371-428](), [crates/wit-component/src/encoding.rs:430-668]()

### Key Encoding Steps

1. **Module Validation** ([crates/wit-component/src/validation.rs:56-98]()): Parse and classify all imports/exports
   - Maps core wasm imports to WIT items using `ImportMap`
   - Maps core wasm exports to WIT items using `ExportMap`

2. **Core Module Encoding** ([crates/wit-component/src/encoding.rs:430-457]()): Add modules to component
   - Main module added with `component.core_module_raw()`
   - Adapter modules added for each required adapter

3. **Import Encoding** ([crates/wit-component/src/encoding.rs:490-518]()): Define component-level imports
   - Interface imports encoded as component instances
   - Root function imports encoded directly
   - Types encoded with `RootTypeEncoder`

4. **Core Instantiation** ([crates/wit-component/src/encoding.rs:619-668]()): Wire up core modules
   - Create shim instance for indirect lowerings
   - Instantiate main module with imports
   - Instantiate adapters
   - Encode indirect lowerings (canon lower/lift)

5. **Export Encoding** ([crates/wit-component/src/encoding.rs:688-760]()): Define component-level exports
   - Lift core exports using `canon lift`
   - Group interface exports into instances
   - Re-type exports through nested components

**Sources:** [crates/wit-component/src/encoding.rs:371-760](), [crates/wit-component/src/validation.rs:46-98]()

## Adapter Modules

Adapter modules are special core WebAssembly modules that adapt between different ABIs, most commonly adapting legacy APIs like `wasi_snapshot_preview1` to component model interfaces.

### Adapter Constraints

Adapters have strict requirements ([crates/wit-component/src/encoding.rs:14-72]()):

1. **Memory Import Required**: Must import linear memory, cannot define their own
2. **No Data/Element Segments**: Cannot use `data` or `elem` segments (no static initialization)
3. **Stack Pointer Convention**: If using a shadow stack, must use mutable `i32` global `__stack_pointer`
4. **Stack Allocation**: `allocate_stack` function injected to allocate 64KB stack via `cabi_realloc` or `memory.grow`
5. **Allocation State**: Optional `allocation_state` global tracks stack allocation to prevent recursion

### Adapter Integration

```mermaid
graph TB
    MainModule["Main Module<br/>imports 'wasi_snapshot_preview1::fd_write'"]
    Adapter["Adapter Module<br/>exports 'wasi_snapshot_preview1::fd_write'<br/>imports WIT interfaces"]
    
    ShimInstance["Shim Instance<br/>INDIRECT_TABLE_NAME"]
    FixupsModule["Fixups Module<br/>Fills shim with canon lower"]
    
    ComponentImports["Component Imports<br/>WIT interfaces"]
    
    MainModule -->|"needs"| Adapter
    Adapter -->|"lowered from"| ComponentImports
    
    ShimInstance -->|"provides imports to"| MainModule
    FixupsModule -->|"populates"| ShimInstance
    FixupsModule -->|"canon lower"| ComponentImports
    
    style Adapter fill:#ffe1f5
    style ShimInstance fill:#fff4e1
```

**Sources:** [crates/wit-component/src/encoding.rs:14-72](), [crates/wit-component/src/encoding.rs:619-668]()

### Adapter Example Flow

For a main module importing `wasi_snapshot_preview1::fd_write`:

1. Adapter module exports `fd_write` matching the legacy signature
2. Adapter imports component model `wasi:filesystem/streams@0.2.0` or similar
3. ComponentEncoder creates a shim instance with indirect function table
4. Main module receives imports from shim instance
5. After main module instantiation, fixups module fills in shim with `canon lower` from component imports to adapter imports
6. At runtime: main → shim → (canon lower) → component import → adapter → (canon lift) → component implementation

**Sources:** [crates/wit-component/src/encoding.rs:619-668](), [crates/wit-component/src/validation.rs:461-529]()

## Canonical ABI

The canonical ABI defines how component model types are represented in core WebAssembly. Functions are "lifted" (core → component) or "lowered" (component → core) using canonical function definitions.

### ABI Variants

The `AbiVariant` enum ([crates/wit-parser/src/abi.rs:115-145]()) defines the context:

| Variant | Description | Usage |
|---------|-------------|-------|
| `GuestImport` | Guest imports host function | Parameters lowered, results lifted |
| `GuestExport` | Guest exports to host | Parameters lifted, results lowered |
| `GuestImportAsync` | Guest imports async host function | Async lowering with callback |
| `GuestExportAsync` | Guest exports async function (callback) | Async lifting with callback |
| `GuestExportAsyncStackful` | Guest exports async function (stackful) | Async lifting with stack switching |

**Sources:** [crates/wit-parser/src/abi.rs:115-145]()

### WasmSignature and Flattening

Component model types must be flattened to core wasm types. The `WasmSignature` ([crates/wit-parser/src/abi.rs:4-26]()) represents the lowered signature:

```mermaid
graph LR
    ComponentFunc["Component Function<br/>params: list&lt;Type&gt;<br/>results: option&lt;Type&gt;"]
    
    Flatten["push_flat()<br/>Flatten to WasmType"]
    
    WasmSig["WasmSignature<br/>params: Vec&lt;WasmType&gt;<br/>results: Vec&lt;WasmType&gt;<br/>indirect_params: bool<br/>retptr: bool"]
    
    CoreFunc["Core Wasm Function<br/>(func (param i32 i32) (result i32))"]
    
    ComponentFunc --> Flatten
    Flatten --> WasmSig
    WasmSig --> CoreFunc
```

**Key flattening rules** ([crates/wit-parser/src/abi.rs:180-300]()):
- **MAX_FLAT_PARAMS = 16**: If params exceed 16 scalar values, use `indirect_params` pointer
- **MAX_FLAT_RESULTS = 1**: If results exceed 1 scalar value, use `retptr` pointer
- **Scalar mappings**: `bool/s8/u8/s16/u16/s32/u32` → `i32`, `s64/u64` → `i64`, `f32` → `f32`, `f64` → `f64`
- **Aggregates**: Records/tuples flattened recursively, lists/strings require pointers

**Sources:** [crates/wit-parser/src/abi.rs:4-300]()

### RequiredOptions

Each `canon lift` or `canon lower` operation may require options ([crates/wit-component/src/encoding.rs:145-301]()):

```rust
bitflags! {
    pub struct RequiredOptions: u8 {
        const MEMORY = 1 << 0;           // Linear memory for reading/writing
        const REALLOC = 1 << 1;          // cabi_realloc for allocation
        const STRING_ENCODING = 1 << 2;  // UTF8/UTF16/CompactUTF16
        const ASYNC = 1 << 3;            // Async support
    }
}
```

Options are determined by analyzing the function signature:
- **Lists/strings** in parameters → `MEMORY | REALLOC | STRING_ENCODING` (for lowering)
- **Lists/strings** in results → `MEMORY` (for lifting)
- **Indirect params/retptr** → `MEMORY`
- **Async variants** → `ASYNC`

**Sources:** [crates/wit-component/src/encoding.rs:145-301]()

### Lifting and Lowering Example

For a component function `greet: func(name: string) -> string`:

**Import (GuestImport)**:
1. Component type: `func(name: string) -> string`
2. Core wasm signature: `(func (param i32 i32 i32) (result i32))`
   - param 0: name pointer
   - param 1: name length
   - param 2: result pointer (retptr for string result)
   - result: (none, written to retptr)
3. Canon lower: `(canon lower (func $import) (memory $mem) (realloc $realloc) (string-encoding utf8))`

**Export (GuestExport)**:
1. Core wasm signature: `(func (param i32 i32) (result i32))`
   - param 0: name pointer
   - param 1: name length  
   - result: result pointer (allocated by guest)
2. Canon lift: `(canon lift (func $core_export) (memory $mem) (realloc $realloc) (string-encoding utf8))`
3. Component type: `func(name: string) -> string`

**Sources:** [crates/wit-component/src/encoding.rs:163-236](), [crates/wit-parser/src/abi.rs:180-300]()

## String Encodings

The `StringEncoding` enum ([crates/wit-component/src/lib.rs:39-82]()) defines how strings are represented:

| Encoding | Description | Use Case |
|----------|-------------|----------|
| `UTF8` | Standard UTF-8 encoding | Most common, default |
| `UTF16` | UTF-16 encoding | Windows APIs, JavaScript |
| `CompactUTF16` | Latin1 + UTF-16 for non-Latin1 | Compact JavaScript strings |

String encoding is specified:
1. Per-world during metadata embedding ([crates/wit-component/src/metadata.rs:78-151]())
2. As a canonical option in `canon lift`/`canon lower` ([crates/wit-component/src/encoding.rs:291-293]())
3. Stored in component metadata custom section ([crates/wit-component/src/metadata.rs:44-56]())

**Sources:** [crates/wit-component/src/lib.rs:39-82](), [crates/wit-component/src/metadata.rs:44-151]()

## Metadata Embedding

Component metadata is embedded in core modules using custom sections before component encoding.

### Metadata Custom Section Format

The `component-type` custom section ([crates/wit-component/src/metadata.rs:13-56]()) contains:
1. A component with a single component type export representing the world
2. A `wit-component-encoding` custom section with:
   - Version byte (`CURRENT_VERSION = 0x04`)
   - String encoding byte

```mermaid
graph TB
    CoreModule["Core Wasm Module"]
    WITMetadata["WIT Metadata<br/>Resolve + WorldId + StringEncoding"]
    
    Encode["metadata::encode()"]
    
    Component["Mini Component<br/>single component type export"]
    CustomSection["component-type<br/>custom section"]
    
    EncodingSection["wit-component-encoding<br/>version | string-encoding"]
    
    CoreModuleWithMeta["Core Module<br/>+ component-type section"]
    
    WITMetadata --> Encode
    Encode --> Component
    Component --> CustomSection
    EncodingSection --> Component
    
    CoreModule --> CoreModuleWithMeta
    CustomSection --> CoreModuleWithMeta
```

### Embedding and Decoding

**Embedding** ([crates/wit-component/src/lib.rs:93-109]()):
```rust
pub fn embed_component_metadata(
    bytes: &mut Vec<u8>,
    wit_resolver: &Resolve,
    world: WorldId,
    encoding: StringEncoding,
) -> Result<()>
```

**Decoding** ([crates/wit-component/src/metadata.rs:186-288]()):
```rust
pub fn decode(bytes: &[u8]) -> Result<Bindgen>
// Returns Bindgen with:
// - resolve: Merged WIT from all component-type sections
// - world: Merged world
// - metadata: Per-module string encodings
```

The decoding process:
1. Parse all `component-type` custom sections
2. Decode each as a mini-component  
3. Extract world from component type export
4. Merge all worlds using `Resolve::merge_worlds()`
5. Track per-import/export string encodings in `ModuleMetadata`

**Sources:** [crates/wit-component/src/lib.rs:93-109](), [crates/wit-component/src/metadata.rs:58-288]()

## Component Operations

### WitPrinter: Component to Text

The `WitPrinter` ([crates/wit-component/src/printing.rs:9-60]()) converts components back to WIT text format:

```rust
pub struct WitPrinter<O: Output = OutputToString> {
    pub output: O,
    emit_docs: bool,
}

pub fn print(&mut self, resolve: &Resolve, pkg: PackageId, nested: &[PackageId])
```

Capabilities:
- Print packages, interfaces, worlds, types, functions
- Configurable doc comment emission
- Handle nested packages
- Reconstruct `use` statements for imported types

**Sources:** [crates/wit-component/src/printing.rs:9-523]()

### Linker: Dynamic Linking

The `Linker` ([crates/wit-component/src/linking.rs]()) implements the shared-everything dynamic linking proposal:

```rust
pub struct Linker {
    // Configuration
    validate: bool,
    stub_missing_functions: bool,
    use_built_in_libdl: bool,
    
    // Input libraries
    libraries: Vec<LibraryInfo>,
}

pub fn library(&mut self, name: &str, bytes: &[u8], dl_openable: bool) -> Result<&mut Self>
pub fn encode(&self) -> Result<Vec<u8>>
```

The linker:
1. Accepts multiple dynamic libraries (`*.wasm` modules with `@dylink.0` section)
2. Resolves symbols between libraries
3. Creates a synthesized main module with stack allocation
4. Generates a component with proper imports/exports
5. Optionally generates `dlopen`/`dlsym` intrinsics

**Sources:** [crates/wit-component/src/linking.rs](), [src/bin/wasm-tools/component.rs:457-581]()

### Component Validation and Targets

**Validation** ([crates/wit-component/src/validation.rs:46-98]()):
- `ValidatedModule` structure classifies all imports/exports
- `ImportMap` maps core imports to `Import` enum variants
- `ExportMap` maps core exports to `Export` enum variants
- Ensures imports match WIT world requirements

**Targets** ([crates/wit-component/src/targets.rs]()):
- Check if a component conforms to a world
- Verify imports are satisfied
- Verify exports are provided
- Used by `wasm-tools component targets` CLI command

**Sources:** [crates/wit-component/src/validation.rs:46-529](), [crates/wit-component/src/targets.rs]()

## Type System Integration

The component model adds high-level types beyond core WebAssembly:

```mermaid
graph TB
    Type["Type enum"]
    
    PrimitiveTypes["Primitive Types<br/>Bool, U8-U64, S8-S64,<br/>F32, F64, Char, String"]
    
    TypeId["Type::Id(TypeId)<br/>References TypeDef"]
    
    TypeDef["TypeDef"]
    TypeDefKind["TypeDefKind"]
    
    Record["Record<br/>Named fields"]
    Variant["Variant<br/>Tagged unions"]
    List["List&lt;T&gt;<br/>Dynamic sequences"]
    Tuple["Tuple<br/>Anonymous products"]
    Flags["Flags<br/>Bitflags"]
    Enum["Enum<br/>Discriminated"]
    Option_["Option&lt;T&gt;"]
    Result_["Result&lt;T,E&gt;"]
    Resource["Resource<br/>Opaque handle"]
    Handle["Handle<br/>Own&lt;R&gt; or Borrow&lt;R&gt;"]
    
    Type --> PrimitiveTypes
    Type --> TypeId
    TypeId --> TypeDef
    TypeDef --> TypeDefKind
    
    TypeDefKind --> Record
    TypeDefKind --> Variant
    TypeDefKind --> List
    TypeDefKind --> Tuple
    TypeDefKind --> Flags
    TypeDefKind --> Enum
    TypeDefKind --> Option_
    TypeDefKind --> Result_
    TypeDefKind --> Resource
    TypeDefKind --> Handle
```

**Key concepts:**
- **Resources**: Opaque types representing external state (files, connections, etc.)
- **Handles**: Owned (`own<T>`) or borrowed (`borrow<T>`) references to resources
- **Type ownership**: Types are owned by interfaces, worlds, or are anonymous
- **Canonicalization**: Types are interned and deduplicated in the type arena

**Sources:** [crates/wit-parser/src/lib.rs:540-950](), [crates/wit-parser/src/resolve/mod.rs:1-49]()

## Summary

The Component Model implementation in `wasm-tools` provides:

1. **WIT Language**: Textual format for defining component interfaces with packages, worlds, and interfaces
2. **ComponentEncoder**: Transformation pipeline from core modules to components with proper typing and virtualization
3. **Adapter Modules**: Constrained modules that adapt between different ABIs (e.g., WASI preview1 to component model)
4. **Canonical ABI**: Standardized lifting and lowering of high-level types to core WebAssembly with configurable options
5. **String Encodings**: Support for UTF-8, UTF-16, and compact UTF-16 string representations
6. **Metadata System**: Embedding and decoding WIT metadata in core modules via custom sections
7. **Component Operations**: Linking, printing, validation, and composition of components

The component model enables WebAssembly modules to interoperate at a higher level of abstraction while maintaining the performance and portability of core WebAssembly.

**Sources:** [crates/wit-component/src/encoding.rs:1-760](), [crates/wit-component/src/lib.rs:1-179](), [crates/wit-parser/src/lib.rs:1-950](), [crates/wit-component/src/validation.rs:1-529]()

---

# Page: WIT Processing and Resolution

# WIT Processing and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/wit-component/src/printing.rs](crates/wit-component/src/printing.rs)
- [crates/wit-dylib/src/bindgen.rs](crates/wit-dylib/src/bindgen.rs)
- [crates/wit-dylib/src/lib.rs](crates/wit-dylib/src/lib.rs)
- [crates/wit-dylib/tests/roundtrip.rs](crates/wit-dylib/tests/roundtrip.rs)
- [crates/wit-encoder/src/from_parser.rs](crates/wit-encoder/src/from_parser.rs)
- [crates/wit-parser/src/abi.rs](crates/wit-parser/src/abi.rs)
- [crates/wit-parser/src/ast.rs](crates/wit-parser/src/ast.rs)
- [crates/wit-parser/src/ast/lex.rs](crates/wit-parser/src/ast/lex.rs)
- [crates/wit-parser/src/ast/resolve.rs](crates/wit-parser/src/ast/resolve.rs)
- [crates/wit-parser/src/decoding.rs](crates/wit-parser/src/decoding.rs)
- [crates/wit-parser/src/lib.rs](crates/wit-parser/src/lib.rs)
- [crates/wit-parser/src/live.rs](crates/wit-parser/src/live.rs)
- [crates/wit-parser/src/resolve/clone.rs](crates/wit-parser/src/resolve/clone.rs)
- [crates/wit-parser/src/resolve/mod.rs](crates/wit-parser/src/resolve/mod.rs)
- [crates/wit-parser/src/sizealign.rs](crates/wit-parser/src/sizealign.rs)

</details>



## Purpose and Scope

This document explains the WIT (WebAssembly Interface Types) parsing and resolution pipeline implemented in the `wit-parser` crate. It covers:

- Parsing WIT text files into intermediate representations
- The `Resolve` graph structure that represents fully resolved WIT packages
- Package resolution including dependency tracking and topological sorting
- Printing resolved WIT back to text format

For information about component encoding and transformation using resolved WIT, see [Component Encoding and Transformation](#3.2). For details on the component type system, see [Component Type System and Validation](#3.3).

## WIT Processing Pipeline Overview

```mermaid
flowchart TB
    WIT["WIT Text Files<br/>(*.wit)"]
    TOKEN["Tokenizer<br/>(ast::lex)"]
    AST["AST Structures<br/>(PackageFile, DeclList)"]
    UNRESOLVED["UnresolvedPackage"]
    GROUP["UnresolvedPackageGroup"]
    RESOLVER["Resolver<br/>(internal state)"]
    RESOLVE["Resolve<br/>(fully resolved graph)"]
    PRINTER["WitPrinter"]
    OUTPUT["WIT Text Output"]
    
    WIT --> TOKEN
    TOKEN --> AST
    AST --> GROUP
    GROUP --> UNRESOLVED
    UNRESOLVED --> RESOLVER
    RESOLVER --> RESOLVE
    RESOLVE --> PRINTER
    PRINTER --> OUTPUT
    
    subgraph "Parsing Phase"
        TOKEN
        AST
        GROUP
    end
    
    subgraph "Resolution Phase"
        UNRESOLVED
        RESOLVER
        RESOLVE
    end
    
    subgraph "Output Phase"
        PRINTER
    end
```

**Sources**: [crates/wit-parser/src/lib.rs:1-100](), [crates/wit-parser/src/ast.rs:1-100](), [crates/wit-parser/src/ast/resolve.rs:1-50](), [crates/wit-component/src/printing.rs:1-50]()

## Core Data Structures

### UnresolvedPackage

The `UnresolvedPackage` structure represents a WIT package that has been parsed but not yet resolved against its dependencies. It contains:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `PackageName` | Package namespace, name, and version |
| `worlds` | `Arena<World>` | All worlds defined in the package |
| `interfaces` | `Arena<Interface>` | All interfaces, topologically sorted |
| `types` | `Arena<TypeDef>` | All types, topologically sorted |
| `foreign_deps` | `IndexMap<PackageName, ...>` | Dependencies on external packages |
| `docs` | `Docs` | Documentation comments |

The unresolved package maintains parallel vectors (`unknown_type_spans`, `foreign_dep_spans`, `required_resource_types`) to track source locations for error reporting.

**Sources**: [crates/wit-parser/src/lib.rs:75-144]()

### UnresolvedPackageGroup

The `UnresolvedPackageGroup` bundles together multiple related packages parsed from the same source:

```mermaid
graph TB
    GROUP["UnresolvedPackageGroup"]
    MAIN["main: UnresolvedPackage<br/>(required root package)"]
    NESTED["nested: Vec&lt;UnresolvedPackage&gt;<br/>(optional nested packages)"]
    SOURCEMAP["source_map: SourceMap<br/>(combined source files)"]
    
    GROUP --> MAIN
    GROUP --> NESTED
    GROUP --> SOURCEMAP
```

The main package is mandatory, while nested packages are found in `package foo:bar { ... }` declarations.

**Sources**: [crates/wit-parser/src/lib.rs:177-191]()

### Resolve Graph

The `Resolve` structure is the final, fully resolved representation of all WIT packages with all dependencies satisfied:

| Field | Type | Description |
|-------|------|-------------|
| `worlds` | `Arena<World>` | All worlds across all packages |
| `interfaces` | `Arena<Interface>` | All interfaces across all packages |
| `types` | `Arena<TypeDef>` | All types, topologically sorted |
| `packages` | `Arena<Package>` | All packages in the graph |
| `package_names` | `IndexMap<PackageName, PackageId>` | Quick package lookup by name |
| `features` | `IndexSet<String>` | Activated stability features |
| `source_map` | `SourceMap` | Combined source locations |

All items use typed arena IDs (`WorldId`, `InterfaceId`, `TypeId`, `PackageId`) for cross-references, eliminating name lookups.

**Sources**: [crates/wit-parser/src/resolve/mod.rs:41-106]()

### Package Structure

```mermaid
classDiagram
    class Package {
        +PackageName name
        +Docs docs
        +IndexMap~String,InterfaceId~ interfaces
        +IndexMap~String,WorldId~ worlds
    }
    
    class Interface {
        +Option~String~ name
        +IndexMap~String,TypeId~ types
        +IndexMap~String,Function~ functions
        +Docs docs
        +Stability stability
        +Option~PackageId~ package
    }
    
    class World {
        +String name
        +IndexMap~WorldKey,WorldItem~ imports
        +IndexMap~WorldKey,WorldItem~ exports
        +Option~PackageId~ package
        +Docs docs
        +Stability stability
    }
    
    class TypeDef {
        +Option~String~ name
        +TypeDefKind kind
        +TypeOwner owner
        +Docs docs
        +Stability stability
    }
    
    Package --> Interface : contains
    Package --> World : contains
    Interface --> TypeDef : contains
    World --> WorldItem : imports/exports
```

**Sources**: [crates/wit-parser/src/lib.rs:471-715](), [crates/wit-parser/src/resolve/mod.rs:108-131]()

## Parsing WIT Files

### Entry Points and Methods

The `UnresolvedPackageGroup` provides several parsing entry points:

| Method | Input | Purpose |
|--------|-------|---------|
| `parse(path, contents)` | File path + string | Parse single file (filesystem) |
| `parse_str(path, contents)` | Path name + string | Parse single file (no I/O) |
| `parse_file(path)` | File path | Read and parse file |
| `parse_dir(path)` | Directory path | Parse all `*.wit` files in directory |
| `parse_path(path)` | Path (file or dir) | Auto-detect and parse |

**Sources**: [crates/wit-parser/src/lib.rs:381-468]()

### Tokenization and Lexing

```mermaid
flowchart LR
    INPUT["WIT Source Text"]
    TOKENIZER["Tokenizer"]
    TOKENS["Token Stream"]
    PARSER["Parser"]
    AST["AST"]
    
    INPUT --> TOKENIZER
    TOKENIZER --> TOKENS
    TOKENS --> PARSER
    PARSER --> AST
    
    subgraph "Token Types"
        KW["Keywords<br/>(interface, world, use, etc.)"]
        ID["Identifiers<br/>(kebab-case names)"]
        PUNCT["Punctuation<br/>(: ; , { } etc.)"]
        COMMENT["Comments<br/>(// and /* */)"]
    end
    
    TOKENIZER -.produces.-> KW
    TOKENIZER -.produces.-> ID
    TOKENIZER -.produces.-> PUNCT
    TOKENIZER -.produces.-> COMMENT
```

The `Tokenizer` struct in `ast::lex` handles lexical analysis:

- Validates UTF-8 and rejects bidirectional override codepoints (security)
- Handles CRLF normalization
- Supports kebab-case identifiers with Unicode XID characters
- Tracks precise spans for error reporting

Key token types include: `Interface`, `World`, `Use`, `Import`, `Export`, `Type`, `Func`, and many others defined in the `Token` enum.

**Sources**: [crates/wit-parser/src/ast/lex.rs:11-440]()

### AST Construction

The AST parsing phase builds structured representations before resolution:

```mermaid
graph TB
    FILE["PackageFile<br/>(single .wit file)"]
    PKG["package foo:bar@1.0;"]
    DECL["DeclList<br/>(declarations)"]
    
    IFACE["Interface"]
    WORLD["World"]
    USE["ToplevelUse"]
    NESTED["Nested PackageFile"]
    
    IFACEITEMS["InterfaceItem<br/>(TypeDef, Func, Use)"]
    WORLDITEMS["WorldItem<br/>(Import, Export, Use, Type, Include)"]
    
    FILE --> PKG
    FILE --> DECL
    DECL --> IFACE
    DECL --> WORLD
    DECL --> USE
    DECL --> NESTED
    
    IFACE --> IFACEITEMS
    WORLD --> WORLDITEMS
```

Key AST structures:

- **`PackageFile`**: Represents one `.wit` file with optional package header and declarations
- **`DeclList`**: List of top-level items (interfaces, worlds, uses)
- **`Interface`**: Named interface with types and functions
- **`World`**: World definition with imports/exports
- **`UsePath`**: Either local reference (`Id`) or external (`Package { id, name }`)

**Sources**: [crates/wit-parser/src/ast.rs:23-705]()

## Resolution Process

### The Resolver Structure

The internal `Resolver` struct orchestrates the resolution process:

```mermaid
flowchart TB
    RESOLVER["Resolver&lt;'a&gt;"]
    
    subgraph "Input State"
        DECLISTS["decl_lists: Vec&lt;DeclList&gt;"]
        PKGNAME["package_name: Option&lt;PackageName&gt;"]
    end
    
    subgraph "Intermediate Arenas"
        TYPES["types: Arena&lt;TypeDef&gt;"]
        IFACES["interfaces: Arena&lt;Interface&gt;"]
        WORLDS["worlds: Arena&lt;World&gt;"]
    end
    
    subgraph "Name Resolution"
        ASTITEMS["ast_items: Vec&lt;IndexMap&lt;name, AstItem&gt;&gt;"]
        PKGITEMS["package_items: IndexMap&lt;name, AstItem&gt;"]
        IFACETYPES["interface_types: Vec&lt;IndexMap&lt;name, TypeOrItem&gt;&gt;"]
    end
    
    subgraph "Foreign Dependency Tracking"
        FOREIGNDEPS["foreign_deps: IndexMap&lt;PackageName, ...&gt;"]
        FOREIGNIFACES["foreign_interfaces: HashSet&lt;InterfaceId&gt;"]
        FOREIGNWORLDS["foreign_worlds: HashSet&lt;WorldId&gt;"]
    end
    
    RESOLVER --> DECLISTS
    RESOLVER --> PKGNAME
    RESOLVER --> TYPES
    RESOLVER --> IFACES
    RESOLVER --> WORLDS
    RESOLVER --> ASTITEMS
    RESOLVER --> PKGITEMS
    RESOLVER --> IFACETYPES
    RESOLVER --> FOREIGNDEPS
    RESOLVER --> FOREIGNIFACES
    RESOLVER --> FOREIGNWORLDS
```

**Sources**: [crates/wit-parser/src/ast/resolve.rs:10-78]()

### Resolution Algorithm

The resolution process follows these steps:

```mermaid
flowchart TB
    START["Start Resolution"]
    FOREIGN["populate_foreign_deps<br/>(scan UsePath::Package)"]
    POPULATE["populate_ast_items<br/>(create IDs, toposort)"]
    TYPES["populate_foreign_types<br/>(create Unknown types)"]
    IFACES["Resolve interfaces<br/>(in topological order)"]
    WORLDS["Resolve worlds<br/>(in topological order)"]
    UNRESOLVED["Create UnresolvedPackage"]
    
    START --> FOREIGN
    FOREIGN --> POPULATE
    POPULATE --> TYPES
    TYPES --> IFACES
    IFACES --> WORLDS
    WORLDS --> UNRESOLVED
    
    subgraph "populate_ast_items details"
        VALIDATE["Validate unique names"]
        DEPS["Build dependency graph"]
        TOPO["Topological sort"]
        ALLOC["Allocate IDs"]
        MAPS["Build lookup maps"]
        
        VALIDATE --> DEPS
        DEPS --> TOPO
        TOPO --> ALLOC
        ALLOC --> MAPS
    end
```

**Sources**: [crates/wit-parser/src/ast/resolve.rs:158-242]()

### Foreign Dependency Tracking

Foreign dependencies are tracked in `foreign_deps` during the `populate_foreign_deps` phase:

```rust
// Structure: IndexMap<PackageName, IndexMap<InterfaceName, (AstItem, Vec<Stability>)>>
foreign_deps: IndexMap<PackageName, IndexMap<&'a str, (AstItem, Vec<Stability>)>>
```

For each `UsePath::Package { id, name }` encountered:
1. Extract the package name from `id.package_name()`
2. Create or retrieve the interface/world entry for that package
3. Track stability attributes from each use site
4. Store spans for error reporting in `foreign_dep_spans`

**Sources**: [crates/wit-parser/src/ast/resolve.rs:244-304]()

### Topological Sorting

Interfaces and worlds within a package are sorted topologically to ensure dependencies are resolved before dependent items:

```mermaid
graph LR
    A["interface-a"]
    B["interface-b<br/>(uses interface-a)"]
    C["interface-c<br/>(uses interface-b)"]
    
    A --> B
    B --> C
    
    ORDER["Resolution Order:<br/>1. interface-a<br/>2. interface-b<br/>3. interface-c"]
    
    C -.-> ORDER
```

The algorithm:
1. Build dependency graph from `use` statements within each `DeclList`
2. Apply `toposort` function from `ast::toposort` module
3. Resolve items in the resulting order

Circular dependencies are detected and reported as errors.

**Sources**: [crates/wit-parser/src/ast/resolve.rs:336-543](), [crates/wit-parser/src/ast/toposort.rs]()

### Type Resolution and Unknown Types

For foreign types (imported from other packages), the resolver creates `TypeDefKind::Unknown` placeholders:

```mermaid
flowchart TB
    USE["use wasi:http/types.{request, response}"]
    CHECK{"Is interface<br/>foreign?"}
    EXISTS{"Type already<br/>in interface?"}
    CREATE["Create TypeDef<br/>with Unknown kind"]
    INSERT["Insert into interface_types"]
    SPAN["Track span in<br/>unknown_type_spans"]
    
    USE --> CHECK
    CHECK -->|Yes| EXISTS
    CHECK -->|No| DONE["Skip - local type"]
    EXISTS -->|No| CREATE
    EXISTS -->|Yes| REUSE["Reuse existing"]
    CREATE --> INSERT
    INSERT --> SPAN
    SPAN --> DONE
    REUSE --> DONE
```

These `Unknown` types are later resolved to concrete types when `Resolve::push()` is called with the foreign package.

**Sources**: [crates/wit-parser/src/ast/resolve.rs:546-594]()

## Package Resolution with Resolve

### Resolve::push Method

The `Resolve::push` method integrates an `UnresolvedPackage` into the resolve graph:

```mermaid
flowchart TB
    UNRESOLV["UnresolvedPackage"]
    DEPMAP["deps: HashMap&lt;PackageName, PackageId&gt;"]
    
    VALIDATE["Validate package name uniqueness"]
    MAPFN["Map foreign deps to PackageIds"]
    UNKNOWN["Resolve Unknown types"]
    RESOURCE["Check resource requirements"]
    MERGE["Merge into Resolve"]
    PKGID["Return PackageId"]
    
    UNRESOLV --> VALIDATE
    DEPMAP --> MAPFN
    VALIDATE --> MAPFN
    MAPFN --> UNKNOWN
    UNKNOWN --> RESOURCE
    RESOURCE --> MERGE
    MERGE --> PKGID
    
    subgraph "Error Conditions"
        NOTFOUND["PackageNotFoundError"]
        BADTYPE["Type not a resource"]
        DUPLICATE["Package name conflict"]
    end
    
    MAPFN -.-> NOTFOUND
    RESOURCE -.-> BADTYPE
    VALIDATE -.-> DUPLICATE
```

The process:
1. Check if package name already exists (error if duplicate)
2. Map each foreign dependency name to a `PackageId` via the `deps` argument
3. For each `TypeDefKind::Unknown`, resolve it to the actual type from the foreign package
4. Verify that types marked as `required_resource_types` are indeed resources
5. Merge all types, interfaces, and worlds into the global arenas

**Sources**: [crates/wit-parser/src/resolve/mod.rs:250-400]()

### Topological Package Resolution

When resolving multiple packages with interdependencies, use the `visit` helper to compute topological order:

```mermaid
graph TB
    PKG1["Package A<br/>(no deps)"]
    PKG2["Package B<br/>(depends on A)"]
    PKG3["Package C<br/>(depends on B)"]
    
    VISIT["visit() function"]
    ORDER["Topological Order"]
    
    PKG1 --> VISIT
    PKG2 --> VISIT
    PKG3 --> VISIT
    
    VISIT --> ORDER
    
    ORDER --> RESOLVE1["Resolve A"]
    RESOLVE1 --> RESOLVE2["Resolve B"]
    RESOLVE2 --> RESOLVE3["Resolve C"]
```

The `visit` function:
- Tracks visiting state to detect cycles
- Recursively visits dependencies first
- Accumulates packages in topological order
- Reports cycle errors with span information

**Sources**: [crates/wit-parser/src/resolve/mod.rs:192-225]()

### Merging Worlds

`Resolve::merge_worlds` combines two worlds, handling import/export conflicts:

| Scenario | Behavior |
|----------|----------|
| Import in A, Export in B | Error (conflict) |
| Export in A, Import in B | Error (conflict) |
| Same import in both | Merged (must be compatible) |
| Same export in both | Merged (must be compatible) |
| Different named items | Both included |

When merging, types from one world are cloned into the other using the `Cloner` helper to maintain proper `TypeId` relationships.

**Sources**: [crates/wit-parser/src/resolve/mod.rs:800-900](), [crates/wit-parser/src/resolve/clone.rs:1-200]()

## WIT Printing

### WitPrinter Structure

The `WitPrinter` converts resolved WIT back to text format:

```mermaid
classDiagram
    class WitPrinter~O~ {
        +O output
        -bool any_items
        -bool emit_docs
        +print(resolve, pkg, nested) Result
        +print_package(resolve, pkg, is_main) Result
        +print_interface(resolve, id) Result
        +print_world(resolve, id) Result
    }
    
    class Output {
        <<interface>>
        +push_str(s)
        +indent_start()
        +indent_end()
        +keyword(k)
        +ty(t, kind)
    }
    
    class OutputToString {
        -String output
        -usize indent
    }
    
    WitPrinter --> Output : uses
    OutputToString ..|> Output : implements
```

The printer uses a trait-based `Output` abstraction, allowing different output targets. The default `OutputToString` accumulates text in a `String`.

**Sources**: [crates/wit-component/src/printing.rs:9-26]()

### Printing Algorithm

The printing process follows this structure:

```mermaid
flowchart TB
    START["print(resolve, pkg, nested)"]
    PKG["print_package_outer<br/>(package header)"]
    IFACES["For each interface"]
    IFACEOUT["print_interface_outer"]
    IFACEBODY["print_interface<br/>(types, functions)"]
    WORLDS["For each world"]
    WORLDBODY["print_world<br/>(imports, exports)"]
    NESTED["For each nested package"]
    
    START --> PKG
    PKG --> IFACES
    IFACES --> IFACEOUT
    IFACEOUT --> IFACEBODY
    IFACEBODY --> WORLDS
    WORLDS --> WORLDBODY
    WORLDBODY --> NESTED
    NESTED --> PKG
    
    subgraph "Type Printing"
        PARTITION["Partition types:<br/>local vs imports"]
        USE["Print use statements"]
        RESOURCE["Print resources<br/>(with methods)"]
        OTHER["Print other types"]
        
        PARTITION --> USE
        USE --> RESOURCE
        RESOURCE --> OTHER
    end
    
    IFACEBODY --> PARTITION
```

**Sources**: [crates/wit-component/src/printing.rs:38-183]()

### Handling Type Imports and Use Statements

When printing an interface's types, the printer partitions them into:

1. **Types to import**: Types that reference foreign interfaces via `Type::Id(other)` where `other.owner` is a different interface
2. **Types to declare**: Types owned by this interface

Import groups are consolidated into `use` statements:

```wit
use wasi:http/types.{request as http-request, response};
use wasi:io/streams.{input-stream, output-stream};
```

The printer groups imports by foreign interface and stability attribute, generating minimal `use` statements.

**Sources**: [crates/wit-component/src/printing.rs:185-279]()

### World Printing Order

Worlds are printed with careful ordering to preserve round-tripping:

1. **Interface imports** (to establish type context)
2. **Types** (with resource functions attached to their resources)
3. **Function imports** (freestanding functions)
4. **Exports** (interfaces and functions)

This ordering ensures that types are available before functions that reference them, improving readability and round-trip fidelity.

**Sources**: [crates/wit-component/src/printing.rs:377-445]()

### Print Configuration

The `WitPrinter::emit_docs` method controls documentation output:

```rust
let mut printer = WitPrinter::default();
printer.emit_docs(false);  // Suppress doc comments
```

This is useful when generating minimal WIT or comparing structural equality.

**Sources**: [crates/wit-component/src/printing.rs:54-60]()

## Key Code Paths Summary

### Parsing Path
```
UnresolvedPackageGroup::parse_str()
  → SourceMap::parse()
    → Tokenizer::new()
    → PackageFile::parse()
      → DeclList::parse_until()
        → AstItem::parse()
          → Interface::parse() / World::parse()
    → Resolver::push()
    → Resolver::resolve()
      → populate_foreign_deps()
      → populate_ast_items()
      → populate_foreign_types()
      → resolve_interface()
      → resolve_world()
    → UnresolvedPackage (returned)
```

**Sources**: [crates/wit-parser/src/lib.rs:400-405](), [crates/wit-parser/src/ast.rs:1-100](), [crates/wit-parser/src/ast/resolve.rs:108-242]()

### Resolution Path
```
Resolve::push(unresolved_pkg, deps)
  → validate package_name uniqueness
  → map foreign_deps to PackageIds
  → for each TypeDefKind::Unknown
      → resolve to concrete type from foreign package
  → verify required_resource_types
  → merge types → Resolve.types arena
  → merge interfaces → Resolve.interfaces arena
  → merge worlds → Resolve.worlds arena
  → update package_names map
  → return PackageId
```

**Sources**: [crates/wit-parser/src/resolve/mod.rs:250-400]()

### Printing Path
```
WitPrinter::print(resolve, pkg_id, nested)
  → print_package(resolve, pkg_id, true)
    → print_package_outer() // package header
    → for each interface
        → print_interface_outer()
        → print_interface()
          → print_types() // partitions and prints use statements
          → print functions
    → for each world
        → print_world()
          → imports (interfaces, types, functions)
          → exports (interfaces, functions)
  → for each nested package
    → print_package(resolve, nested_id, false)
```

**Sources**: [crates/wit-component/src/printing.rs:38-105]()

---

# Page: Component Encoding and Transformation

# Component Encoding and Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/wit-component/src/dummy.rs](crates/wit-component/src/dummy.rs)
- [crates/wit-component/src/encoding.rs](crates/wit-component/src/encoding.rs)
- [crates/wit-component/src/encoding/world.rs](crates/wit-component/src/encoding/world.rs)
- [crates/wit-component/src/lib.rs](crates/wit-component/src/lib.rs)
- [crates/wit-component/src/metadata.rs](crates/wit-component/src/metadata.rs)
- [crates/wit-component/src/validation.rs](crates/wit-component/src/validation.rs)
- [crates/wit-component/tests/components.rs](crates/wit-component/tests/components.rs)
- [crates/wit-component/tests/interfaces.rs](crates/wit-component/tests/interfaces.rs)
- [crates/wit-component/tests/linking.rs](crates/wit-component/tests/linking.rs)
- [crates/wit-component/tests/targets.rs](crates/wit-component/tests/targets.rs)
- [crates/wit-component/tests/wit.rs](crates/wit-component/tests/wit.rs)
- [fuzz/src/roundtrip_wit.rs](fuzz/src/roundtrip_wit.rs)
- [src/bin/wasm-tools/component.rs](src/bin/wasm-tools/component.rs)
- [tests/cli/multiple-packages-multiple-main-worlds.wit.stderr](tests/cli/multiple-packages-multiple-main-worlds.wit.stderr)

</details>



This page details the process of transforming core WebAssembly modules into WebAssembly components. It covers the `ComponentEncoder` for basic transformations, adapter modules for ABI translation, metadata embedding for preserving component-level type information, and the `Linker` for dynamic linking of multiple modules. For information about parsing and resolving WIT documents, see [WIT Processing and Resolution](#3.1). For details on component type systems, see [Component Type System and Validation](#3.3).

## Overview

Component encoding transforms a core WebAssembly module with embedded metadata into a complete component that imports and exports component-model interfaces. The transformation involves:

1. **Validation**: Verifying that core module imports/exports match the WIT world
2. **Type Translation**: Converting between core wasm types and component types
3. **Adapter Integration**: Wiring up adapter modules for legacy API support
4. **Instantiation**: Creating the necessary component sections and instances

Sources: [crates/wit-component/src/encoding.rs:1-92]()

## ComponentEncoder Architecture

```mermaid
graph TB
    subgraph "Input"
        CoreModule["Core Module<br/>(with metadata)"]
        AdapterModules["Adapter Modules<br/>(Optional)"]
        ImportNameMap["Import Name Map<br/>(Optional)"]
    end
    
    subgraph "ComponentEncoder"
        ValidatedModule["ValidatedModule<br/>validate_module()"]
        ComponentWorld["ComponentWorld<br/>process_adapters()<br/>process_imports()"]
        EncodingState["EncodingState<br/>encode_core_modules()<br/>encode_imports()<br/>encode_exports()"]
    end
    
    subgraph "Output"
        Component["Component Binary"]
    end
    
    CoreModule --> ValidatedModule
    AdapterModules --> ComponentWorld
    ValidatedModule --> ComponentWorld
    ComponentWorld --> EncodingState
    ImportNameMap --> EncodingState
    EncodingState --> Component
    
    subgraph "Key Data Structures"
        ImportMap["ImportMap<br/>names: module -> field -> Import"]
        ExportMap["ExportMap<br/>names: name -> Export"]
        TypeEncodingMaps["TypeEncodingMaps<br/>id_to_index<br/>def_to_index"]
    end
    
    ValidatedModule -.contains.-> ImportMap
    ValidatedModule -.contains.-> ExportMap
    EncodingState -.uses.-> TypeEncodingMaps
```

The `ComponentEncoder` is the primary interface for transforming core modules into components. Configuration is done through builder methods:

| Method | Purpose |
|--------|---------|
| `module(&[u8])` | Set the main core module to encode |
| `adapter(name, &[u8])` | Add an adapter module |
| `validate(bool)` | Enable/disable validation |
| `import_name_map(HashMap)` | Rename imports in output |
| `realloc_via_memory_grow(bool)` | Use `memory.grow` instead of `cabi_realloc` |
| `merge_imports_based_on_semver(bool)` | Merge semver-compatible imports |

Sources: [crates/wit-component/src/encoding.rs:372-428](), [src/bin/wasm-tools/component.rs:117-201]()

## Metadata Embedding Process

```mermaid
graph LR
    subgraph "Before Encoding"
        WIT["WIT Package<br/>Resolve + WorldId"]
        CoreWasm["Core Wasm Module"]
    end
    
    subgraph "metadata::encode()"
        EncodeWorld["encode_world()<br/>ComponentType"]
        CustomSection["CustomSection<br/>name: 'component-type'"]
        MetadataBytes["Metadata Bytes<br/>[VERSION, STRING_ENCODING]"]
    end
    
    subgraph "After Embedding"
        ModuleWithMetadata["Core Module<br/>+ component-type section<br/>+ wit-component-encoding"]
    end
    
    WIT --> EncodeWorld
    EncodeWorld --> CustomSection
    MetadataBytes --> CustomSection
    CoreWasm --> ModuleWithMetadata
    CustomSection --> ModuleWithMetadata
```

Before a core module can be encoded into a component, it must have metadata embedded that describes its component-level interface. This metadata is stored in two custom sections:

**`component-type` Section**: Contains a component with a single export of type `component`, representing the world that was bound during bindings generation. This section is created by `metadata::encode()` and contains the full WIT definition as a binary component type.

**`wit-component-encoding` Section**: Contains version and string encoding information:
- Byte 0: Version byte (`CURRENT_VERSION = 0x04`)
- Byte 1: String encoding (0x00=UTF-8, 0x01=UTF-16, 0x02=Compact-UTF-16)

The `Bindgen` structure is used to decode these sections and represents the interface of a WebAssembly binary:

```
Bindgen {
    resolve: Resolve,          // Interface and type information
    world: WorldId,            // The world that was bound
    metadata: ModuleMetadata,  // Module-specific metadata
    producers: Option<Producers>, // Tool information
}
```

Sources: [crates/wit-component/src/metadata.rs:1-109](), [crates/wit-component/src/metadata.rs:215-263](), [crates/wit-component/src/metadata.rs:271-304]()

## Adapter Modules

```mermaid
graph TB
    subgraph "Adapter Module Constraints"
        ImportMemory["Must import memory<br/>(no multi-memory)"]
        NoSegments["No data/elem segments"]
        StackPointer["Optional: __stack_pointer<br/>(mutable i32 global)"]
        AllocationState["Optional: allocation_state<br/>(prevents recursion)"]
        CabiRealloc["Optional: cabi_realloc import"]
    end
    
    subgraph "Adapter Processing"
        Validate1["validate_adapter_module()<br/>(initial)"]
        DetermineRequired["Determine required exports<br/>required_by_import ∪ WIT exports"]
        GC["crate::gc::run()<br/>Remove unused exports"]
        Validate2["validate_adapter_module()<br/>(minimized)"]
    end
    
    subgraph "Adapter Instantiation"
        AllocateStack["allocate_stack()<br/>64KB via cabi_realloc or memory.grow"]
        WireImports["Wire adapter exports<br/>to main module imports"]
        IndirectLowerings["Create indirect lowerings<br/>via shim instance"]
    end
    
    ImportMemory --> Validate1
    NoSegments --> Validate1
    StackPointer --> AllocateStack
    AllocationState --> AllocateStack
    CabiRealloc --> AllocateStack
    
    Validate1 --> DetermineRequired
    DetermineRequired --> GC
    GC --> Validate2
    
    Validate2 --> AllocateStack
    AllocateStack --> WireImports
    WireImports --> IndirectLowerings
```

Adapter modules translate between different ABIs, such as converting `wasi_snapshot_preview1` calls to component-model equivalents. They are separate core wasm modules that:

1. Export functions matching the desired ABI (e.g., WASI preview1)
2. Import functions in the canonical component ABI
3. Adapt between the two ABIs internally

**Key Restrictions** (enforced during validation):
- Must import linear memory, cannot define their own
- Cannot have `data` or `elem` segments (no static initialization)
- If using a shadow stack, must export `__stack_pointer` as a mutable i32 global
- Optional `allocation_state` global prevents infinite recursion during stack allocation

**Stack Allocation**: If an adapter needs a shadow stack, `allocate_stack` is synthesized to allocate 64KB using either the main module's `cabi_realloc` export or `memory.grow`. The `allocation_state` global tracks allocation status (0=not started, 1=in progress, 2=complete) to prevent recursion if `cabi_realloc` calls back into the adapter.

Sources: [crates/wit-component/src/encoding.rs:13-72](), [crates/wit-component/src/encoding/world.rs:86-199]()

## Import and Export Classification

```mermaid
graph TB
    subgraph "Import Classification"
        ModuleImport["Core Module Import<br/>module::field"]
        
        ClassifyImport{"classify_import()"}
        
        WorldFunc["Import::WorldFunc<br/>Top-level function"]
        InterfaceFunc["Import::InterfaceFunc<br/>Interface function"]
        ResourceDrop["Import::ImportedResourceDrop<br/>Resource destructor"]
        AdapterExport["Import::AdapterExport<br/>Adapter function"]
        MainModuleExport["Import::MainModuleExport<br/>Main module export"]
        StreamIntrinsic["Import::StreamNew/Read/Write<br/>Stream operations"]
        FutureIntrinsic["Import::FutureNew/Read/Write<br/>Future operations"]
    end
    
    subgraph "Export Classification"
        ModuleExport["Core Module Export<br/>name"]
        
        ClassifyExport{"Validate export"}
        
        ExWorldFunc["Export::WorldFunc<br/>Top-level function"]
        ExInterfaceFunc["Export::InterfaceFunc<br/>Interface function"]
        ExResourceDtor["Export::ResourceDtor<br/>Resource destructor"]
        Memory["Export::Memory<br/>Linear memory"]
        Realloc["Export::GeneralPurposeRealloc<br/>cabi_realloc"]
    end
    
    ModuleImport --> ClassifyImport
    ClassifyImport --> WorldFunc
    ClassifyImport --> InterfaceFunc
    ClassifyImport --> ResourceDrop
    ClassifyImport --> AdapterExport
    ClassifyImport --> MainModuleExport
    ClassifyImport --> StreamIntrinsic
    ClassifyImport --> FutureIntrinsic
    
    ModuleExport --> ClassifyExport
    ClassifyExport --> ExWorldFunc
    ClassifyExport --> ExInterfaceFunc
    ClassifyExport --> ExResourceDtor
    ClassifyExport --> Memory
    ClassifyExport --> Realloc
```

During validation, every core module import and export is classified into one of several categories. This classification determines how the import/export will be wired up in the final component.

**Import Classification** is performed by `ImportMap::classify()`:
- Checks for special cases: `env::memory`, `__main_module__::*`, known adapter names
- For component model imports, delegates to `classify_component_model_import()`
- Supports both legacy and standard naming schemes (prefix `cm32p2` for standard)

**Export Classification** is performed by `ExportMap::add()`:
- Matches exports against the world's expected exports
- Identifies special exports like `memory`, `cabi_realloc`, `cabi_post_return`
- Supports both legacy (e.g., `cabi_realloc_foo-bar`) and standard naming

**Lowering Types**:
- `Lowering::Direct`: Function can be lowered directly without indirection
- `Lowering::Indirect`: Requires a shim for parameter passing (e.g., when `sig.indirect_params` or `sig.retptr`)
- `Lowering::ResourceDrop`: Special handling for resource destructors

Sources: [crates/wit-component/src/validation.rs:196-459](), [crates/wit-component/src/validation.rs:536-696](), [crates/wit-component/src/encoding/world.rs:204-286]()

## Encoding Pipeline

```mermaid
graph TD
    Start["ComponentEncoder::encode()"]
    
    ValidateMain["validate_module()<br/>main module"]
    CreateWorld["ComponentWorld::new()"]
    
    subgraph "EncodingState::encode()"
        EncodeModules["encode_core_modules()<br/>Add main + adapters"]
        EncodeImports["encode_imports()<br/>Type + instance imports"]
        
        subgraph "Core Instantiation"
            EncodeShim["encode_shim_instantiation()<br/>Create shim if needed"]
            DeclareTypes["declare_types_for_imported_intrinsics()"]
            InstantiateMain["instantiate_main_module()"]
            CreateWrappers["create_export_task_initialization_wrappers()"]
            InstantiateAdapters["instantiate_adapter_module()<br/>Before + after"]
            IndirectLower["encode_indirect_lowerings()<br/>Fill shim table"]
            Initialize["encode_initialize_with_start()"]
        end
        
        EncodeExports["encode_exports()<br/>Lift functions"]
    end
    
    Validate["Validator::validate_all()"]
    Finish["Component bytes"]
    
    Start --> ValidateMain
    ValidateMain --> CreateWorld
    CreateWorld --> EncodeModules
    EncodeModules --> EncodeImports
    EncodeImports --> EncodeShim
    EncodeShim --> DeclareTypes
    DeclareTypes --> InstantiateMain
    InstantiateMain --> CreateWrappers
    CreateWrappers --> InstantiateAdapters
    InstantiateAdapters --> IndirectLower
    IndirectLower --> Initialize
    Initialize --> EncodeExports
    EncodeExports --> Validate
    Validate --> Finish
```

The encoding pipeline transforms validated inputs into a component binary through several phases:

**Phase 1: Module Encoding** - All core modules (main + adapters) are added to the component.

**Phase 2: Import Encoding** - Component-level imports are created:
- Type imports for interfaces
- Instance imports for interfaces with functions
- Function imports for top-level world functions

**Phase 3: Core Instantiation** - The core wasm modules are instantiated:
1. **Shim Instance**: Created if indirect lowerings are needed. Contains a table that will be filled later.
2. **Type Declaration**: Intrinsic types are declared for imports
3. **Main Module**: Instantiated with its dependencies
4. **Task Wrappers**: Created for async exports if needed
5. **Adapters**: Instantiated in two phases (before/after indirect lowerings)
6. **Indirect Lowerings**: Shim table is filled with `canon lower` functions
7. **Initialize**: Start function is called if present

**Phase 4: Export Encoding** - Component-level exports are created by lifting core exports with `canon lift`.

Sources: [crates/wit-component/src/encoding.rs:1424-1449](), [crates/wit-component/src/encoding.rs:619-668]()

## The Linker for Dynamic Linking

```mermaid
graph TB
    subgraph "Linker Input"
        Library1["Library Module 1<br/>(@dylink.0 section)"]
        Library2["Library Module 2<br/>(@dylink.0 section)"]
        LibraryN["Library Module N"]
        AdapterMods["Adapter Modules"]
    end
    
    subgraph "Linker Processing"
        ParseDylink["Parse @dylink.0 sections<br/>mem-info, needed, import-info"]
        ResolveSymbols["Resolve symbols<br/>build export map"]
        SynthesizeMain["Synthesize main module<br/>memory, table, globals"]
        CalculateLayout["Calculate memory layout<br/>__memory_base per lib"]
        WireImports["Wire library imports<br/>to other lib exports"]
    end
    
    subgraph "Linker Output"
        MainModule["Synthesized main module<br/>memory, table, __wasm_call_ctors"]
        LibInstances["Library instances"]
        Component["Linked component"]
    end
    
    Library1 --> ParseDylink
    Library2 --> ParseDylink
    LibraryN --> ParseDylink
    
    ParseDylink --> ResolveSymbols
    ResolveSymbols --> SynthesizeMain
    SynthesizeMain --> CalculateLayout
    CalculateLayout --> WireImports
    
    WireImports --> MainModule
    WireImports --> LibInstances
    AdapterMods --> Component
    MainModule --> Component
    LibInstances --> Component
```

The `Linker` implements dynamic linking for WebAssembly, following the [dynamic linking convention](https://github.com/WebAssembly/tool-conventions/blob/main/DynamicLinking.md). Unlike `ComponentEncoder` which takes a single main module, `Linker` accepts multiple library modules and links them together.

**Key Features**:

| Configuration | Purpose |
|--------------|---------|
| `library(name, wasm, dl_openable)` | Add a library module (dl_openable controls runtime visibility) |
| `adapter(name, wasm)` | Add an adapter module |
| `stack_size(u32)` | Set stack size for synthesized main module |
| `stub_missing_functions(bool)` | Generate trapping stubs for unresolved symbols |
| `use_built_in_libdl(bool)` | Use built-in `dlopen`/`dlsym` implementations |

**Linking Process**:

1. **Parse `@dylink.0` Sections**: Extract memory requirements, dependencies, and import metadata from each library
2. **Symbol Resolution**: Build a map of exported symbols across all libraries, respecting priority order
3. **Main Module Synthesis**: Create a synthetic main module containing:
   - Shared linear memory (sized for all libraries)
   - Indirect function table
   - Global symbols (`__heap_base`, `__heap_end`, `__memory_base`, `__table_base` per library)
   - `__wasm_call_ctors` function that calls all library constructors
4. **Memory Layout**: Assign `__memory_base` values to each library based on cumulative memory requirements
5. **Import Wiring**: Connect each library's imports to the appropriate exports from other libraries or the main module

**GOT (Global Offset Table) Handling**: Libraries import `GOT.mem.*` and `GOT.func.*` entries which are filled with actual addresses/indices at instantiation time. The linker creates these globals and wires them appropriately.

Sources: [crates/wit-component/src/linking.rs]() (referenced), [crates/wit-component/tests/linking.rs:1-299](), [src/bin/wasm-tools/component.rs:457-580]()

## Required Options and Canonical ABI

```mermaid
graph LR
    subgraph "Option Requirements"
        FuncType["Function Type<br/>(params, results)"]
        
        CheckParams["Check param types"]
        CheckResults["Check result types"]
        CheckSignature["Check WasmSignature<br/>retptr, indirect_params"]
        
        MEMORY["MEMORY<br/>lists, strings in memory"]
        REALLOC["REALLOC<br/>allocate for params"]
        STRING_ENCODING["STRING_ENCODING<br/>UTF-8/UTF-16"]
        ASYNC["ASYNC<br/>async ABI"]
    end
    
    subgraph "Option Generation"
        MemoryIndex["memory_index: Option<u32>"]
        ReallocIndex["realloc_index: Option<u32>"]
        Encoding["StringEncoding"]
        
        CanonicalOptions["Iterator<CanonicalOption>"]
    end
    
    FuncType --> CheckParams
    FuncType --> CheckResults
    FuncType --> CheckSignature
    
    CheckParams -.lists/strings.-> MEMORY
    CheckParams -.strings.-> STRING_ENCODING
    CheckResults -.lists/strings.-> MEMORY
    CheckResults -.lists/strings.-> REALLOC
    CheckResults -.strings.-> STRING_ENCODING
    CheckSignature -.indirect.-> MEMORY
    CheckSignature -.indirect params.-> REALLOC
    
    MEMORY --> MemoryIndex
    REALLOC --> ReallocIndex
    STRING_ENCODING --> Encoding
    
    MemoryIndex --> CanonicalOptions
    ReallocIndex --> CanonicalOptions
    Encoding --> CanonicalOptions
    ASYNC --> CanonicalOptions
```

The `RequiredOptions` bitflags determine what canonical options must be specified for `canon lift` and `canon lower` operations:

**For Imports** (lowering params, lifting results):
- **MEMORY**: Required if params contain lists/strings or signature uses `retptr`/`indirect_params`
- **REALLOC**: Required if results contain lists/strings (for allocating return space)
- **STRING_ENCODING**: Required if any strings are present
- **ASYNC**: Required if using async ABI variant

**For Exports** (lifting params, lowering results):
- **MEMORY**: Required if results contain lists/strings or signature uses `retptr`/`indirect_params`
- **REALLOC**: Required if params contain lists/strings (for allocating param space) or indirect params
- **STRING_ENCODING**: Required if any strings are present
- **ASYNC**: Required if using async ABI variant

The `into_iter()` method converts these flags into actual `CanonicalOption` values using the appropriate memory/realloc indices from the module and the configured string encoding.

Sources: [crates/wit-component/src/encoding.rs:145-301](), [crates/wit-component/src/encoding.rs:164-209]()

## CLI Commands

The component transformation functionality is exposed through three primary CLI commands:

**`wasm-tools component new`**: Transform a core module with embedded metadata into a component.
```
wasm-tools component new foo.wasm \
  --adapt wasi_snapshot_preview1=adapter.wasm \
  -o foo.component.wasm
```

**`wasm-tools component embed`**: Embed component metadata into a core module.
```
wasm-tools component embed world.wit foo.wasm -o foo.wasm
```

**`wasm-tools component link`**: Link multiple dynamic library modules into a component.
```
wasm-tools component link \
  libfoo.so libbar.so \
  --dl-openable libplugin.so \
  -o linked.component.wasm
```

Key options:
- `--adapt <NAME>[=]<WASM>`: Add an adapter module
- `--import-name OLD=NEW`: Rename imports in output
- `--realloc-via-memory-grow`: Use `memory.grow` instead of `cabi_realloc`
- `--merge-imports-based-on-semver`: Merge compatible imports (default: true)
- `--reject-legacy-names`: Disable legacy naming scheme support
- `--stub-missing-functions`: Generate stubs for unresolved symbols (linker only)

Sources: [src/bin/wasm-tools/component.rs:66-201](), [src/bin/wasm-tools/component.rs:204-433](), [src/bin/wasm-tools/component.rs:457-580]()

---

# Page: Component Type System and Validation

# Component Type System and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/wasm-encoder/src/component/builder.rs](crates/wasm-encoder/src/component/builder.rs)
- [crates/wasm-encoder/src/component/canonicals.rs](crates/wasm-encoder/src/component/canonicals.rs)
- [crates/wasm-encoder/src/reencode/component.rs](crates/wasm-encoder/src/reencode/component.rs)
- [crates/wasmparser/src/readers/component/canonicals.rs](crates/wasmparser/src/readers/component/canonicals.rs)
- [crates/wasmparser/src/validator/component.rs](crates/wasmparser/src/validator/component.rs)
- [crates/wasmparser/src/validator/types.rs](crates/wasmparser/src/validator/types.rs)
- [crates/wasmprinter/src/component.rs](crates/wasmprinter/src/component.rs)
- [crates/wast/src/component/binary.rs](crates/wast/src/component/binary.rs)
- [crates/wast/src/component/func.rs](crates/wast/src/component/func.rs)
- [crates/wast/src/component/resolve.rs](crates/wast/src/component/resolve.rs)
- [crates/wast/src/lib.rs](crates/wast/src/lib.rs)

</details>



The component type system is the foundation of WebAssembly's component model validation, providing type tracking, resource management, and validation of component definitions. This page documents the `ComponentState` validation structure, type canonicalization, resource tracking mechanisms, and the validation process for component imports and exports.

For information about encoding components, see [Component Encoding and Transformation](3.2). For details on WIT type processing, see [WIT Processing and Resolution](3.1).

## ComponentState Validation Architecture

The `ComponentState` structure in `wasmparser` is the central validation context for component definitions. It tracks all index spaces, resources, and type information needed to validate a component during parsing.

### ComponentState Structure and Index Spaces

```mermaid
graph TB
    subgraph "ComponentState"
        direction TB
        kind["kind: ComponentKind"]
        features["features: WasmFeatures"]
        
        subgraph "Core Index Spaces"
            core_types["core_types: Vec&lt;ComponentCoreTypeId&gt;"]
            core_funcs["core_funcs: Vec&lt;CoreTypeId&gt;"]
            core_modules["core_modules: Vec&lt;ComponentCoreModuleTypeId&gt;"]
            core_instances["core_instances: Vec&lt;ComponentCoreInstanceTypeId&gt;"]
            core_memories["core_memories: Vec&lt;MemoryType&gt;"]
            core_tables["core_tables: Vec&lt;TableType&gt;"]
            core_globals["core_globals: Vec&lt;GlobalType&gt;"]
            core_tags["core_tags: Vec&lt;CoreTypeId&gt;"]
        end
        
        subgraph "Component Index Spaces"
            types["types: Vec&lt;ComponentAnyTypeId&gt;"]
            funcs["funcs: Vec&lt;ComponentFuncTypeId&gt;"]
            values["values: Vec&lt;(ComponentValType, bool)&gt;"]
            instances["instances: Vec&lt;ComponentInstanceTypeId&gt;"]
            components["components: Vec&lt;ComponentTypeId&gt;"]
        end
        
        subgraph "Import/Export Tracking"
            imports["imports: IndexMap&lt;String, ComponentEntityType&gt;"]
            import_names["import_names: IndexSet&lt;ComponentName&gt;"]
            exports["exports: IndexMap&lt;String, ComponentEntityType&gt;"]
            export_names["export_names: IndexSet&lt;ComponentName&gt;"]
        end
        
        subgraph "Resource Tracking"
            imported_resources["imported_resources: IndexMap&lt;ResourceId, Vec&lt;usize&gt;&gt;"]
            defined_resources["defined_resources: IndexMap&lt;ResourceId, Option&lt;ValType&gt;&gt;"]
            explicit_resources["explicit_resources: IndexMap&lt;ResourceId, Vec&lt;usize&gt;&gt;"]
        end
        
        subgraph "Type Sets"
            exported_types["exported_types: Set&lt;ComponentAnyTypeId&gt;"]
            imported_types["imported_types: Set&lt;ComponentAnyTypeId&gt;"]
        end
    end
```

Sources: [crates/wasmparser/src/validator/component.rs:41-172]()

The `ComponentState` serves different roles depending on its `ComponentKind`:
- `ComponentKind::Component`: A concrete component being validated
- `ComponentKind::InstanceType`: An instance type definition
- `ComponentKind::ComponentType`: A component type definition

Sources: [crates/wasmparser/src/validator/component.rs:174-179]()

## Component Type Hierarchy

Component types are organized in a hierarchy of type identifiers that reference different kinds of types stored in the `TypeList`.

### Type Identifier System

```mermaid
graph TB
    subgraph "Type Identifiers"
        ComponentAnyTypeId["ComponentAnyTypeId"]
        
        ComponentAnyTypeId --> Resource["Resource(ResourceId)"]
        ComponentAnyTypeId --> Defined["Defined(ComponentDefinedTypeId)"]
        ComponentAnyTypeId --> Func["Func(ComponentFuncTypeId)"]
        ComponentAnyTypeId --> Instance["Instance(ComponentInstanceTypeId)"]
        ComponentAnyTypeId --> Component["Component(ComponentTypeId)"]
        
        subgraph "Core Type IDs"
            CoreTypeId["CoreTypeId"]
            RecGroupId["RecGroupId"]
            ComponentCoreTypeId["ComponentCoreTypeId"]
            ComponentCoreModuleTypeId["ComponentCoreModuleTypeId"]
        end
        
        ComponentCoreTypeId --> CoreSubtype["SubType"]
        ComponentCoreTypeId --> ModuleType["ModuleType"]
    end
    
    subgraph "TypeList Storage"
        core_types["core_types: SnapshotList&lt;SubType&gt;"]
        rec_group_elements["rec_group_elements: SnapshotList&lt;Range&lt;CoreTypeId&gt;&gt;"]
        component_types["component.defined_types"]
        component_funcs["component.func_types"]
        component_instances["component.instance_types"]
        component_components["component.component_types"]
        component_resources["component.resources"]
    end
    
    CoreTypeId -.indexes.-> core_types
    RecGroupId -.indexes.-> rec_group_elements
    Defined -.indexes.-> component_types
    Func -.indexes.-> component_funcs
    Instance -.indexes.-> component_instances
    Component -.indexes.-> component_components
    Resource -.indexes.-> component_resources
```

Sources: [crates/wasmparser/src/validator/types.rs:63-168](), [crates/wasmparser/src/validator/types.rs:821-860]()

### ComponentValType and ComponentDefinedType

`ComponentValType` represents a value type in the component model, which can be either a primitive or a reference to a defined type:

| Variant | Description | Example |
|---------|-------------|---------|
| `Primitive(PrimitiveValType)` | Built-in primitive types | `bool`, `s32`, `string`, `char` |
| `Type(ComponentDefinedTypeId)` | Reference to a defined type | Records, variants, lists, resources |

`ComponentDefinedType` represents complex type definitions:

| Type | Description | Structure |
|------|-------------|-----------|
| `Primitive` | Primitive value types | `bool`, `s8`, `u8`, `s16`, `u16`, `s32`, `u32`, `s64`, `u64`, `f32`, `f64`, `char`, `string`, `error-context` |
| `Record` | Named field aggregates | `RecordType { fields: IndexMap<KebabString, ComponentValType> }` |
| `Variant` | Tagged unions | `VariantType { cases: IndexMap<KebabString, VariantCase> }` |
| `List` | Dynamic arrays | Element type + dynamic length |
| `FixedLengthList` | Fixed-size arrays | Element type + fixed length |
| `Tuple` | Unnamed field aggregates | `TupleType { types: Box<[ComponentValType]> }` |
| `Flags` | Bit flags | Named boolean flags |
| `Enum` | Named discriminants | Named cases without payloads |
| `Option` | Optional value | `Some(T)` or `None` |
| `Result` | Success or error | `Ok(T)` or `Err(E)` |
| `Own` | Owned resource handle | Ownership semantics |
| `Borrow` | Borrowed resource handle | Borrow semantics |
| `Future` | Async future value | Optional payload type |
| `Stream` | Async stream value | Optional element type |

Sources: [crates/wast/src/lib.rs:388-612]() (keyword definitions), [crates/wasmparser/src/validator/component.rs:5-25]() (imports)

## Resource Tracking and Management

Resources are special types in the component model that represent abstract capabilities with identity. The `ComponentState` tracks resources through three separate maps to ensure proper validation of resource imports and exports.

### Resource Tracking Maps

```mermaid
graph TB
    subgraph "imported_resources"
        direction TB
        ir_desc["Maps ResourceId to import path<br/>Vec&lt;usize&gt; = indices into imports map"]
        ir_example["Example: [0] = first import<br/>[2, 1] = third import, second export"]
    end
    
    subgraph "defined_resources"
        direction TB
        dr_desc["Maps ResourceId to representation<br/>Option&lt;ValType&gt; = known rep or unknown"]
        dr_some["Some(I32) = locally defined resource"]
        dr_none["None = transitively defined resource"]
    end
    
    subgraph "explicit_resources"
        direction TB
        er_desc["Maps ResourceId to export path<br/>Vec&lt;usize&gt; = indices into exports map"]
        er_example["Tracks explicitly exported resources"]
    end
    
    ResourceDef["Resource Definition"] --> ImportCheck{"Import or Export?"}
    ImportCheck -->|"Import"| imported_resources
    ImportCheck -->|"Export"| explicit_resources
    ImportCheck -->|"Local"| defined_resources
    
    imported_resources --> Validation["Resource Validation"]
    defined_resources --> Validation
    explicit_resources --> Validation
```

Sources: [crates/wasmparser/src/validator/component.rs:72-144]()

### Resource Path Tracking Example

When validating a component like:

```wat
(component
  ;; [0] - first import
  (import "r" (type (sub resource)))
  
  ;; [1] - second import  
  (import "r2" (type (sub resource)))
  
  (import "i" (instance
    ;; [2, 0] - third import, first export
    (export "r3" (type (sub resource)))
    ;; [2, 1] - third import, second export
    (export "r4" (type (sub resource)))
  ))
)
```

The `imported_resources` map stores:
- Resource `r` → path `[0]`
- Resource `r2` → path `[1]`  
- Resource `r3` → path `[2, 0]`
- Resource `r4` → path `[2, 1]`

These paths index into the component's `imports` `IndexMap`, allowing the validator to determine the import path for any resource.

Sources: [crates/wasmparser/src/validator/component.rs:84-111]()

### Resource Definition and Representation

When a resource is defined locally in a component:

```wat
(component
  (type $r (resource (rep i32) (dtor $dtor)))
  (core func $dtor (param i32))
)
```

The validator:
1. Allocates a fresh `ResourceId` via `types.alloc_resource_id()`
2. Validates the destructor signature: `(param i32) -> ()`
3. Inserts into `defined_resources` with `Some(ValType::I32)` representation
4. The MVP restricts resources to `i32` representation only

Sources: [crates/wasmparser/src/validator/component.rs:578-616]()

## Type Validation Process

The component validator ensures that all type references are valid and that imports/exports only reference properly named types. The validation process involves checking type membership in appropriate sets and validating resource naming.

### Named Type Validation

```mermaid
graph TB
    AddEntity["add_entity()"] --> TypeCheck{"Entity Type?"}
    
    TypeCheck --> Module["Module"]
    TypeCheck --> Component["Component"]
    TypeCheck --> Instance["Instance"]
    TypeCheck --> Func["Func"]
    TypeCheck --> Value["Value"]
    TypeCheck --> TypeExport["Type"]
    
    TypeExport --> ResourceCheck{"Is Resource?"}
    ResourceCheck -->|"Yes"| RecordResource["Record in toplevel_*_resources"]
    ResourceCheck -->|"No"| Continue["Continue"]
    
    RecordResource --> ImportOrExport{"Import or Export?"}
    ImportOrExport -->|"Import"| UpdateImported["Update imported_resources<br/>imported_types<br/>exported_types"]
    ImportOrExport -->|"Export"| UpdateExported["Update defined_resources<br/>explicit_resources<br/>exported_types"]
    
    Continue --> ValidateNames["validate_and_register_named_types()"]
    UpdateImported --> ValidateNames
    UpdateExported --> ValidateNames
    
    ValidateNames --> CheckSet{"Check Type Set"}
    CheckSet --> ImportSet["imported_types"]
    CheckSet --> ExportSet["exported_types"]
    
    ImportSet --> AllNamed{"All types named?"}
    ExportSet --> AllNamed
    
    AllNamed -->|"Yes"| Success["Validation Success"]
    AllNamed -->|"No"| Error["Validation Error"]
```

Sources: [crates/wasmparser/src/validator/component.rs:655-763]()

### Type Naming Requirements

For a type to be validly imported or exported, all types it references must also be "named" (i.e., present in the appropriate type set):

| Entity Type | Naming Rule |
|-------------|-------------|
| `Type` | All transitively referenced types must be in the import/export set |
| `Instance` | All exported types from the instance must be named |
| `Func` | All parameter and result types must be named |
| `Value` | The value type must be named |
| `Component` | Always valid (closed/standalone) |
| `Module` | Always valid (closed/standalone) |

The validator uses two key methods:
- `all_valtypes_named()` - Recursively checks if all component value types are named
- `all_valtypes_named_in_defined()` - Checks defined types like records, variants, lists

Sources: [crates/wasmparser/src/validator/component.rs:778-863]()

### Instance Import/Export Preparation

When an instance is imported or exported, the validator must prepare the instance by recording its transitive type dependencies:

```mermaid
graph LR
    ImportInstance["Import Instance"] --> PrepareImport["prepare_instance_import()"]
    ExportInstance["Export Instance"] --> PrepareExport["prepare_instance_export()"]
    
    PrepareImport --> IterateExports["Iterate instance type exports"]
    PrepareExport --> IterateExports
    
    IterateExports --> RecordResource["Record resource exports"]
    RecordResource --> UpdateMaps["Update imported_resources<br/>or explicit_resources"]
    
    UpdateMaps --> Done["Instance prepared"]
```

Sources: [crates/wasmparser/src/validator/component.rs:1139-1237]()

## Canonical Options and ABI Validation

Canonical functions (lift/lower) require specific options to be provided based on the types being transformed. The `CanonicalOptions` structure tracks these options and the validator ensures they are correct.

### CanonicalOptions Structure

```mermaid
graph TB
    subgraph "CanonicalOptions"
        string_encoding["string_encoding: StringEncoding"]
        memory["memory: Option&lt;u32&gt;"]
        realloc["realloc: Option&lt;u32&gt;"]
        post_return["post_return: Option&lt;u32&gt;"]
        concurrency["concurrency: Concurrency"]
        core_type["core_type: Option&lt;CoreTypeId&gt;"]
        gc["gc: bool"]
    end
    
    subgraph "StringEncoding"
        Utf8["Utf8 (default)"]
        Utf16["Utf16"]
        CompactUtf16["CompactUtf16"]
    end
    
    subgraph "Concurrency"
        Sync["Sync (default)"]
        Async["Async { callback: Option&lt;u32&gt; }"]
    end
    
    string_encoding --> Utf8
    string_encoding --> Utf16
    string_encoding --> CompactUtf16
    
    concurrency --> Sync
    concurrency --> Async
```

Sources: [crates/wasmparser/src/validator/component.rs:210-263]()

### Lift and Lower Validation

The validator performs different checks for `canon lift` and `canon lower`:

**canon lift validation** (`check_lift`):
1. Validates `post_return` function signature matches core function results
2. For async with callback, validates callback signature is `(param i32 i32 i32)` or `(param i32)`
3. Ensures `core-type` option is not used (invalid for lift)
4. Sets `core_type` to the lifted core function's type

**canon lower validation** (`check_lower`):
1. Ensures `post-return` is not specified (invalid for lower)
2. Ensures `callback` is not specified (invalid for lower)
3. If `gc` is specified, requires `core-type` to also be specified

```mermaid
graph TB
    CanonFunc["Canonical Function"] --> LiftOrLower{"Lift or Lower?"}
    
    LiftOrLower -->|"Lift"| CheckLift["check_lift()"]
    LiftOrLower -->|"Lower"| CheckLower["check_lower()"]
    
    CheckLift --> PostReturnCheck["Validate post_return signature"]
    CheckLift --> CallbackCheck["Validate callback signature"]
    CheckLift --> CoreTypeCheck["Disallow core-type option"]
    CheckLift --> SetCoreType["Set core_type field"]
    
    CheckLower --> DisallowPostReturn["Disallow post-return"]
    CheckLower --> DisallowCallback["Disallow callback"]
    CheckLower --> GcCoreTypeCheck["If gc, require core-type"]
    
    PostReturnCheck --> MemoryCheck["require_memory_if()"]
    CallbackCheck --> MemoryCheck
    
    MemoryCheck --> ReallocCheck["require_realloc_if()"]
    
    ReallocCheck --> Success["Validation Success"]
```

Sources: [crates/wasmparser/src/validator/component.rs:265-432]()

### Core Type Validation

When a `core-type` option is provided for a lower operation, the validator ensures the declared type matches the actual lowered type:

```mermaid
graph LR
    DeclaredType["Declared core-type"] --> CompareParams["Compare params"]
    ActualType["Actual lowered type"] --> CompareParams
    
    CompareParams --> ParamsMatch{"Params match?"}
    ParamsMatch -->|"Yes"| CompareResults["Compare results"]
    ParamsMatch -->|"No"| Error["Validation Error"]
    
    CompareResults --> ResultsMatch{"Results match?"}
    ResultsMatch -->|"Yes"| Success["Use declared type"]
    ResultsMatch -->|"No"| Error
```

Sources: [crates/wasmparser/src/validator/component.rs:398-432]()

## Summary

Component validation ensures WebAssembly modules conform to the component model specification by:

1. Validating the structure and sections of WebAssembly modules
2. Classifying and validating imports against expected interfaces
3. Validating exports against expected world definitions
4. Supporting async component validation through intrinsic checking
5. Providing dummy module generation for testing and validation

This validation process is essential for ensuring components can be correctly composed and interact properly within the WebAssembly component model ecosystem.

---

# Page: Testing and Fuzzing Tools

# Testing and Fuzzing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/fuzz-stats/Cargo.toml](crates/fuzz-stats/Cargo.toml)
- [crates/fuzz-stats/src/dummy.rs](crates/fuzz-stats/src/dummy.rs)
- [crates/wasm-encoder/src/reencode.rs](crates/wasm-encoder/src/reencode.rs)
- [crates/wasm-mutate-stats/Cargo.toml](crates/wasm-mutate-stats/Cargo.toml)
- [crates/wasm-mutate/src/info.rs](crates/wasm-mutate/src/info.rs)
- [crates/wasm-mutate/src/lib.rs](crates/wasm-mutate/src/lib.rs)
- [crates/wasm-mutate/src/mutators.rs](crates/wasm-mutate/src/mutators.rs)
- [crates/wasm-mutate/src/mutators/add_function.rs](crates/wasm-mutate/src/mutators/add_function.rs)
- [crates/wasm-mutate/src/mutators/codemotion.rs](crates/wasm-mutate/src/mutators/codemotion.rs)
- [crates/wasm-mutate/src/mutators/custom.rs](crates/wasm-mutate/src/mutators/custom.rs)
- [crates/wasm-mutate/src/mutators/function_body_unreachable.rs](crates/wasm-mutate/src/mutators/function_body_unreachable.rs)
- [crates/wasm-mutate/src/mutators/modify_const_exprs.rs](crates/wasm-mutate/src/mutators/modify_const_exprs.rs)
- [crates/wasm-mutate/src/mutators/modify_data.rs](crates/wasm-mutate/src/mutators/modify_data.rs)
- [crates/wasm-mutate/src/mutators/remove_export.rs](crates/wasm-mutate/src/mutators/remove_export.rs)
- [crates/wasm-mutate/src/mutators/remove_item.rs](crates/wasm-mutate/src/mutators/remove_item.rs)
- [crates/wasm-mutate/src/mutators/remove_section.rs](crates/wasm-mutate/src/mutators/remove_section.rs)
- [crates/wasm-mutate/src/mutators/rename_export.rs](crates/wasm-mutate/src/mutators/rename_export.rs)
- [crates/wasm-mutate/src/mutators/snip_function.rs](crates/wasm-mutate/src/mutators/snip_function.rs)
- [crates/wasm-mutate/src/mutators/start.rs](crates/wasm-mutate/src/mutators/start.rs)
- [crates/wasm-mutate/tests/tests.rs](crates/wasm-mutate/tests/tests.rs)
- [crates/wasm-smith/src/config.rs](crates/wasm-smith/src/config.rs)
- [crates/wasm-smith/src/core.rs](crates/wasm-smith/src/core.rs)
- [crates/wasm-smith/src/core/code_builder.rs](crates/wasm-smith/src/core/code_builder.rs)
- [crates/wasm-smith/src/core/encode.rs](crates/wasm-smith/src/core/encode.rs)
- [crates/wasm-smith/src/core/terminate.rs](crates/wasm-smith/src/core/terminate.rs)
- [crates/wasm-smith/src/lib.rs](crates/wasm-smith/src/lib.rs)
- [crates/wasm-smith/tests/core.rs](crates/wasm-smith/tests/core.rs)
- [fuzz/Cargo.toml](fuzz/Cargo.toml)
- [fuzz/src/lib.rs](fuzz/src/lib.rs)

</details>



This document provides an overview of the testing ecosystem in wasm-tools, which includes tools for generating, mutating, and reducing WebAssembly test cases. These tools are designed to work together for comprehensive fuzzing and test case minimization workflows.

## Overview

The testing ecosystem consists of three complementary tools:

1. **wasm-smith**: Generates arbitrary valid WebAssembly modules and components from random input
2. **wasm-mutate**: Applies transformations to existing WebAssembly modules  
3. **wasm-shrink**: Reduces failing test cases to minimal reproductions

These tools integrate seamlessly with fuzzing frameworks like `cargo-fuzz` and `libFuzzer`, using the `arbitrary` crate for deterministic pseudo-random generation from byte streams.
</thinking>

## Tool Relationships

```mermaid
graph TB
    FuzzerInput["Fuzzer Input<br/>(random bytes)"]
    WasmSmith["wasm-smith<br/>Generate Module"]
    ValidModule["Valid WebAssembly<br/>Module"]
    TestTarget["Test Target<br/>(validator, runtime, etc)"]
    
    FailingCase["Failing Test Case"]
    WasmMutate["wasm-mutate<br/>Apply Mutations"]
    WasmShrink["wasm-shrink<br/>Minimize Test Case"]
    MinimalCase["Minimal Failing<br/>Test Case"]
    
    FuzzerInput --> WasmSmith
    WasmSmith --> ValidModule
    ValidModule --> TestTarget
    
    ValidModule --> WasmMutate
    WasmMutate --> ValidModule
    
    TestTarget --> FailingCase
    FailingCase --> WasmShrink
    WasmShrink --> WasmMutate
    WasmShrink --> MinimalCase
```

Sources: [crates/wasm-smith/src/lib.rs:1-203](), [crates/wasm-mutate/src/lib.rs:1-335]()

## wasm-smith: Module Generation

The `wasm-smith` crate generates arbitrary valid WebAssembly modules from unstructured byte input, making it ideal for fuzzing. It implements the `arbitrary::Arbitrary` trait, allowing fuzzers to provide random bytes that are transformed into valid modules.

**Key Components:**
- `Module`: Main generator struct implementing `Arbitrary`
- `Config`: Configures module shape, size limits, and enabled features
- `Component`: Generator for WebAssembly components

**Basic Usage:**

```rust
use wasm_smith::{Module, Config};
use arbitrary::Unstructured;

// Generate with default configuration
let module = Module::arbitrary(&mut unstructured)?;
let wasm_bytes = module.to_bytes();

// Generate with custom configuration
let mut config = Config::default();
config.max_functions = 10;
config.simd_enabled = false;
let module = Module::new(config, &mut unstructured)?;
```

The generator ensures all produced modules are valid according to the WebAssembly specification and the configured feature set. It maintains type correctness, control flow validity, and proper stack discipline during instruction generation.

For detailed information on generation algorithms, see [Module Generation (wasm-smith)](#4.1).

Sources: [crates/wasm-smith/src/lib.rs:1-203](), [crates/wasm-smith/src/core.rs:160-214](), [crates/wasm-smith/tests/core.rs:9-23]()

## wasm-mutate: Module Mutation

The `wasm-mutate` crate applies transformations to existing WebAssembly modules. Unlike generation from scratch, mutation preserves most of the module structure while making targeted changes.

**Key Components:**
- `WasmMutate`: Orchestrates mutation with seed, fuel, and configuration
- `Mutator` trait: Interface for individual mutation strategies
- `ModuleInfo`: Parsed module representation for analysis

**Mutation Strategies:**

| Mutator Type | Description | Example |
|--------------|-------------|---------|
| Structural | Add/remove module items | `RemoveItemMutator`, `AddFunctionMutator` |
| Code Motion | Semantics-preserving transformations | `CodemotionMutator`, `IfComplementMutator` |
| Peephole | Instruction-level optimizations | `PeepholeMutator` (uses e-graphs) |
| Data | Modify data segments | `ModifyDataMutator` |
| Custom | Mutate custom sections | `CustomSectionMutator` |

**Basic Usage:**

```rust
use wasm_mutate::WasmMutate;

let mut mutator = WasmMutate::default();
mutator.seed(42)
    .preserve_semantics(false)
    .fuel(1000);

for mutated in mutator.run(&input_wasm)? {
    let mutated_wasm = mutated?;
    // Test with mutated_wasm
}
```

For complete mutation details, see [Module Mutation (wasm-mutate)](#4.2).

Sources: [crates/wasm-mutate/src/lib.rs:1-335](), [crates/wasm-mutate/src/mutators.rs:1-182](), [crates/wasm-mutate/src/info.rs:1-418]()

## wasm-shrink: Test Case Reduction

`wasm-shrink` reduces failing test cases to minimal reproductions. It iteratively applies mutations while checking that a predicate (typically "does this still trigger the bug?") remains true.

**Operation:**
1. Start with a failing test case
2. Apply mutations via `wasm-mutate` (typically reductive)
3. Test if the mutated module still fails (predicate check)
4. If yes, keep the mutation and continue; if no, try another mutation
5. Repeat until no further reduction is possible

**Integration with wasm-mutate:**

```mermaid
graph LR
    Input["Failing Test Case<br/>(large module)"]
    WasmShrink["wasm-shrink"]
    Mutate["wasm-mutate<br/>(reduce=true)"]
    Predicate["Test Predicate<br/>(still fails?)"]
    Output["Minimal Test Case"]
    
    Input --> WasmShrink
    WasmShrink --> Mutate
    Mutate --> Predicate
    Predicate -- "Yes" --> WasmShrink
    Predicate -- "No" --> Mutate
    WasmShrink --> Output
```

This tool is invaluable for debugging, as it transforms complex failing cases into simple, understandable examples that isolate the root cause.

Sources: [crates/wasm-mutate/src/lib.rs:108-171](), [crates/wasm-mutate/src/mutators/remove_item.rs:1-56]()

## Configuration System

All tools share a common configuration approach through the `Config` struct, which controls:

**Feature Flags:**
```rust
config.gc_enabled = true;
config.simd_enabled = true;
config.memory64_enabled = true;
config.threads_enabled = true;
```

**Size Limits:**
```rust
config.max_functions = 100;
config.max_types = 100;
config.max_instructions = 100;
config.max_memories = 1;
```

**Generation Behavior:**
```rust
config.disallow_traps = true;        // No trapping instructions
config.canonicalize_nans = true;     // Deterministic NaN behavior
config.export_everything = true;     // Export all items
```

**Swarm Testing:**

The configuration supports "swarm testing" where parameters are randomly selected to explore diverse module shapes:

```rust
let config = Config::arbitrary(&mut unstructured)?;
let module = Module::new(config, &mut unstructured)?;
```

Sources: [crates/wasm-smith/src/config.rs:1-320](), [crates/wasm-smith/tests/core.rs:43-58]()

## Configuration System

The `Config` struct provides fine-grained control over generation behavior through feature flags, size limits, and probability distributions:

| Configuration Category | Key Parameters | Purpose |
|----------------------|----------------|---------|
| **WebAssembly Features** | `gc_enabled`, `simd_enabled`, `memory64_enabled` | Control proposal support |
| **Size Limits** | `max_functions`, `max_types`, `max_instructions` | Bound module complexity |
| **Generation Behavior** | `disallow_traps`, `canonicalize_nans` | Control semantic properties |
| **Instruction Control** | `allowed_instructions`, `memory_offset_choices` | Fine-tune instruction generation |

The configuration supports both default settings and "swarm testing" via `Config::arbitrary()`, which randomly selects configuration parameters to explore diverse module shapes.

Sources: [crates/wasm-smith/src/config.rs:243-656]()

## Fuzzing Integration

The testing infrastructure integrates seamlessly with fuzzing tools through standardized harnesses and helper functions:

### Fuzz Target Structure

```mermaid
graph TD
    subgraph "Fuzz Target Implementation"
        FuzzTarget["fuzz_target!()"]
        GenerateValid["generate_valid_module()"]
        ConfigArbitrary["Config::arbitrary()"]
        ModuleNew["Module::new()"]
        ToBytes["module.to_bytes()"]
        TestSystem["Test Target System"]
    end
    
    subgraph "Quality Assurance"
        Validator["wasmparser::Validator"]
        LogWasm["log_wasm()"]
        DebugOutput["Debug Files"]
    end
    
    FuzzTarget --> GenerateValid
    GenerateValid --> ConfigArbitrary
    ConfigArbitrary --> ModuleNew
    ModuleNew --> ToBytes
    ToBytes --> Validator
    ToBytes --> TestSystem
    ToBytes --> LogWasm
    LogWasm --> DebugOutput
```

**Standard Fuzz Helpers:**
- `generate_valid_module()`: Creates module with arbitrary configuration
- `generate_valid_component()`: Creates component with arbitrary configuration  
- `validator_for_config()`: Creates appropriate validator for configuration
- `log_wasm()`: Debug output for failing test cases

For complete CI and fuzzing infrastructure, see [CI and Fuzzing Infrastructure](#4.4).

Sources: [fuzz/src/lib.rs:18-107](), [crates/wasm-smith/tests/core.rs:9-23]()

## Testing Validation and Quality

The system ensures generated modules are valid through multiple validation layers:

1. **Generation-time Validation**: Generators maintain WebAssembly invariants during construction
2. **Post-generation Validation**: All generated modules pass `wasmparser::Validator`
3. **Roundtrip Testing**: Modules can be parsed, printed, and re-parsed without corruption
4. **Feature Compatibility**: Generated modules respect configured WebAssembly feature sets

The testing suite includes comprehensive smoke tests, feature-specific validation, and edge case coverage to ensure the generators produce valid, diverse WebAssembly modules suitable for testing downstream tools.

Sources: [crates/wasm-smith/tests/core.rs:60-207](), [crates/wasm-mutate/src/lib.rs:322-340]()

---

# Page: Module Generation (wasm-smith)

# Module Generation (wasm-smith)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/fuzz-stats/Cargo.toml](crates/fuzz-stats/Cargo.toml)
- [crates/fuzz-stats/src/dummy.rs](crates/fuzz-stats/src/dummy.rs)
- [crates/wasm-mutate-stats/Cargo.toml](crates/wasm-mutate-stats/Cargo.toml)
- [crates/wasm-smith/src/config.rs](crates/wasm-smith/src/config.rs)
- [crates/wasm-smith/src/core.rs](crates/wasm-smith/src/core.rs)
- [crates/wasm-smith/src/core/code_builder.rs](crates/wasm-smith/src/core/code_builder.rs)
- [crates/wasm-smith/src/core/encode.rs](crates/wasm-smith/src/core/encode.rs)
- [crates/wasm-smith/src/core/terminate.rs](crates/wasm-smith/src/core/terminate.rs)
- [crates/wasm-smith/src/lib.rs](crates/wasm-smith/src/lib.rs)
- [crates/wasm-smith/tests/core.rs](crates/wasm-smith/tests/core.rs)
- [fuzz/Cargo.toml](fuzz/Cargo.toml)
- [fuzz/src/lib.rs](fuzz/src/lib.rs)

</details>



## Purpose and Scope

The `wasm-smith` crate is a WebAssembly test case generator that produces random but valid WebAssembly modules from arbitrary input bytes. It is designed for fuzzing and differential testing, ensuring that generated modules always pass validation while exercising a wide range of WebAssembly features.

This page covers the core module generation capabilities of wasm-smith. For component generation, see [Component and WIT Generation](#4.3). For module mutation after generation, see [Module Mutation (wasm-mutate)](#4.2).

**Sources:** [crates/wasm-smith/src/lib.rs:1-203](), [crates/wasm-smith/src/core.rs:1-60]()

## Architecture Overview

```mermaid
graph TB
    subgraph Input["Input Layer"]
        ARBITRARY["arbitrary::Unstructured<br/>(fuzzer byte stream)"]
        CONFIG["Config<br/>(feature flags & limits)"]
    end
    
    subgraph Generation["Module Generation"]
        MODULE["Module::new()"]
        BUILD["Module::build()"]
        
        TYPES["arbitrary_types()"]
        IMPORTS["arbitrary_imports()"]
        FUNCS["arbitrary_funcs()"]
        TABLES["arbitrary_tables()"]
        MEMORIES["arbitrary_memories()"]
        GLOBALS["arbitrary_globals()"]
        EXPORTS["arbitrary_exports()"]
        ELEMS["arbitrary_elems()"]
        DATA["arbitrary_data()"]
        CODE["arbitrary_code()"]
    end
    
    subgraph State["Module State"]
        TYPESVEC["types: Vec<SubType>"]
        FUNCSVEC["funcs: Vec<(u32, Rc<FuncType>)>"]
        TABLESVEC["tables: Vec<TableType>"]
        MEMSVEC["memories: Vec<MemoryType>"]
        GLOBALSVEC["globals: Vec<GlobalType>"]
        CODEVEC["code: Vec<Code>"]
    end
    
    subgraph Output["Output Layer"]
        ENCODE["Module::to_bytes()"]
        ENCODER["wasm_encoder::Module"]
        BYTES["Vec<u8><br/>(valid Wasm binary)"]
    end
    
    ARBITRARY --> MODULE
    CONFIG --> MODULE
    MODULE --> BUILD
    
    BUILD --> TYPES
    BUILD --> IMPORTS
    BUILD --> FUNCS
    BUILD --> TABLES
    BUILD --> MEMORIES
    BUILD --> GLOBALS
    BUILD --> EXPORTS
    BUILD --> ELEMS
    BUILD --> DATA
    BUILD --> CODE
    
    TYPES --> TYPESVEC
    FUNCS --> FUNCSVEC
    TABLES --> TABLESVEC
    MEMORIES --> MEMSVEC
    GLOBALS --> GLOBALSVEC
    CODE --> CODEVEC
    
    TYPESVEC --> ENCODE
    FUNCSVEC --> ENCODE
    TABLESVEC --> ENCODE
    MEMSVEC --> ENCODE
    GLOBALSVEC --> ENCODE
    CODEVEC --> ENCODE
    
    ENCODE --> ENCODER
    ENCODER --> BYTES
```

**Sources:** [crates/wasm-smith/src/core.rs:193-488](), [crates/wasm-smith/src/lib.rs:160-164]()

## Configuration System

The `Config` struct controls all aspects of module generation through feature flags, limits, and specialized options. It implements `Arbitrary` for swarm testing, allowing the fuzzer to randomly configure generation parameters.

### Key Configuration Categories

| Category | Key Fields | Purpose |
|----------|------------|---------|
| **Proposals** | `gc_enabled`, `simd_enabled`, `threads_enabled`, `exceptions_enabled` | Enable/disable WebAssembly proposals |
| **Limits** | `max_types`, `max_funcs`, `max_memories`, `max_tables`, `max_instructions` | Bound resource usage |
| **Instructions** | `allowed_instructions`, `allow_floats`, `disallow_traps` | Control instruction generation |
| **Constraints** | `available_imports`, `exports`, `module_shape` | Force specific module structure |
| **Special** | `canonicalize_nans`, `memory_offset_choices` | Fine-grained behavior control |

### Module Shape Constraints

```mermaid
graph LR
    subgraph Unconstrained["Unconstrained Mode"]
        NONE["Config::default()"]
        ARBITRARY_GEN["Arbitrary imports<br/>Arbitrary exports<br/>Arbitrary types"]
    end
    
    subgraph Constrained["Constrained Modes"]
        AVAIL_IMPORTS["available_imports:<br/>Option<Vec<u8>>"]
        EXPORTS_SHAPE["exports:<br/>Option<Vec<u8>>"]
        MODULE_SHAPE["module_shape:<br/>Option<Vec<u8>>"]
        
        PARSE_IMPORTS["Parse available<br/>import types"]
        PARSE_EXPORTS["Parse required<br/>export signatures"]
        PARSE_BOTH["Parse complete<br/>module signature"]
        
        GEN_MATCHING["Generate matching<br/>implementations"]
    end
    
    NONE --> ARBITRARY_GEN
    
    AVAIL_IMPORTS --> PARSE_IMPORTS
    PARSE_IMPORTS --> GEN_MATCHING
    
    EXPORTS_SHAPE --> PARSE_EXPORTS
    PARSE_EXPORTS --> GEN_MATCHING
    
    MODULE_SHAPE --> PARSE_BOTH
    PARSE_BOTH --> GEN_MATCHING
```

The three constraint modes allow testing specific scenarios:
- **`available_imports`**: Limits what can be imported (e.g., testing against a specific host environment)
- **`exports`**: Forces specific export signatures (e.g., testing conformance to an interface)
- **`module_shape`**: Combines both import and export constraints

**Sources:** [crates/wasm-smith/src/config.rs:1-320](), [crates/wasm-smith/src/config.rs:19-141]()

## Module Structure

The `Module` struct maintains all state needed to generate a valid WebAssembly module. Its design ensures that generated modules are always well-formed by tracking dependencies between sections.

### Core Data Structures

```mermaid
classDiagram
    class Module {
        +config: Config
        +valtypes: Vec~ValType~
        +types: Vec~SubType~
        +rec_groups: Vec~Range~
        +imports: Vec~Import~
        +funcs: Vec~(u32, Rc~FuncType~)~
        +tables: Vec~TableType~
        +memories: Vec~MemoryType~
        +globals: Vec~GlobalType~
        +exports: Vec~(String, ExportKind, u32)~
        +code: Vec~Code~
        +data: Vec~DataSegment~
        +elems: Vec~ElementSegment~
        +new(Config, Unstructured) Module
        +to_bytes() Vec~u8~
        +ensure_termination(u32) u32
    }
    
    class SubType {
        +is_final: bool
        +supertype: Option~u32~
        +composite_type: CompositeType
        +depth: u32
    }
    
    class CompositeType {
        +inner: CompositeInnerType
        +shared: bool
        +descriptor: Option~u32~
    }
    
    class CompositeInnerType {
        <<enumeration>>
        Array(ArrayType)
        Func(Rc~FuncType~)
        Struct(StructType)
    }
    
    class Code {
        +locals: Vec~ValType~
        +instructions: Instructions
    }
    
    class Instructions {
        <<enumeration>>
        Generated(Vec~Instruction~)
        Arbitrary(Vec~u8~)
    }
    
    Module --> SubType
    SubType --> CompositeType
    CompositeType --> CompositeInnerType
    Module --> Code
    Code --> Instructions
```

Key organizational principles:
- **Index spaces**: Separate tracking for imported vs. defined entities
- **Type indexing**: `array_types`, `func_types`, `struct_types` track indices by kind
- **Subtyping**: `super_to_sub_types` and `can_subtype` maintain hierarchy
- **Validation state**: `type_size`, `max_type_limit` prevent exceeding limits

**Sources:** [crates/wasm-smith/src/core.rs:35-158](), [crates/wasm-smith/src/core.rs:258-390]()

## Generation Pipeline

The `build()` method orchestrates module generation in a specific order to maintain dependencies between sections.

### Build Sequence

```mermaid
sequenceDiagram
    participant U as Unstructured
    participant M as Module
    participant S as Module State
    
    U->>M: Module::new(config, u)
    M->>M: Module::empty()
    M->>M: build(u)
    
    Note over M: Configuration Phase
    M->>S: configured_valtypes()
    M->>M: imports_exports_from_module_shape(u)?
    M->>M: arbitrary_imports_from_available(u)?
    
    Note over M: Type Generation
    M->>U: arbitrary_types(u)
    loop min_types..max_types
        M->>U: arbitrary_rec_group(u)
        U-->>M: SubType
        M->>S: add_type(ty)
    end
    
    Note over M: Entity Generation
    M->>U: arbitrary_imports(u)
    M->>U: arbitrary_tags(u)
    M->>U: arbitrary_funcs(u)
    M->>U: arbitrary_tables(u)
    M->>U: arbitrary_memories(u)
    M->>U: arbitrary_globals(u)
    M->>U: arbitrary_exports(u)
    M->>U: arbitrary_start(u)
    
    Note over M: Data Generation
    M->>U: arbitrary_elems(u)
    M->>U: arbitrary_data(u)
    M->>U: arbitrary_code(u)
    
    M-->>U: Module
```

The generation order is critical:
1. **Types first** - All other sections reference type indices
2. **Imports before definitions** - Imports occupy low indices
3. **Entities before usage** - Functions/tables/etc before element/data segments
4. **Code last** - Function bodies reference all previously defined entities

**Sources:** [crates/wasm-smith/src/core.rs:446-488]()

## Type System Generation

Type generation supports both simple function types (pre-GC) and complex recursive types with subtyping (GC proposal).

### Recursion Group Generation

```mermaid
graph TB
    START["arbitrary_types()"]
    
    subgraph Loop["Type Generation Loop"]
        CHECK_MIN{"types.len() < min_types?"}
        CHECK_MAX{"types.len() < max_types<br/>AND arbitrary()?"}
        REC_GROUP["arbitrary_rec_group()"]
        
        CLONE_CHECK{"gc_enabled AND<br/>ratio(1, 255)?"}
        CLONE["clone_rec_group()"]
        NEW_GROUP["Create new rec group"]
        
        SIZE["Calculate group size<br/>(1 or arbitrary)"]
        LIMIT["Set max_type_limit"]
        
        SUBTYPE_LOOP["Loop: group_size times"]
        ARB_SUBTYPE["arbitrary_sub_type()"]
        
        SUBTYPE_CHECK{"can_subtype AND<br/>ratio(1, 32)?"}
        WITH_SUPER["arbitrary_sub_type_of_super_type()"]
        FRESH["Fresh SubType"]
        
        ADD_TYPE["add_type(ty)"]
        RESET_LIMIT["max_type_limit = ModuleTypes"]
    end
    
    START --> CHECK_MIN
    CHECK_MIN -->|Yes| REC_GROUP
    CHECK_MIN -->|No| CHECK_MAX
    CHECK_MAX -->|Yes| REC_GROUP
    CHECK_MAX -->|No| END["Done"]
    
    REC_GROUP --> CLONE_CHECK
    CLONE_CHECK -->|Yes| CLONE
    CLONE_CHECK -->|No| NEW_GROUP
    
    NEW_GROUP --> SIZE
    SIZE --> LIMIT
    LIMIT --> SUBTYPE_LOOP
    
    SUBTYPE_LOOP --> ARB_SUBTYPE
    ARB_SUBTYPE --> SUBTYPE_CHECK
    SUBTYPE_CHECK -->|Yes| WITH_SUPER
    SUBTYPE_CHECK -->|No| FRESH
    
    WITH_SUPER --> ADD_TYPE
    FRESH --> ADD_TYPE
    ADD_TYPE --> SUBTYPE_LOOP
    
    SUBTYPE_LOOP -->|Done| RESET_LIMIT
    RESET_LIMIT --> CHECK_MIN
    
    CLONE --> CHECK_MIN
```

Key mechanisms:
- **Rec groups**: Types can form mutually recursive groups when `gc_enabled`
- **Type cloning**: Existing rec groups can be duplicated with `ratio(1, 255)` probability
- **Subtyping**: With `ratio(1, 32)` probability, create a subtype of an existing non-final type
- **Depth limiting**: `MAX_SUBTYPING_DEPTH = 60` prevents excessive hierarchy

**Sources:** [crates/wasm-smith/src/core.rs:586-760](), [crates/wasm-smith/src/core.rs:635-704]()

## Instruction Generation

The `CodeBuilder` generates function bodies by selecting valid instructions based on the current operand stack and control flow state.

### Instruction Selection Mechanism

The `instructions!` macro in [crates/wasm-smith/src/core/code_builder.rs:15-74]() defines a static table of all possible instructions with:
- **Predicate**: Optional validity check (e.g., `have_memory_and_offset`)
- **Generator**: Function to emit the instruction
- **Kind**: Instruction category for filtering
- **Cost**: Weight for selection probability (higher = less likely)

```mermaid
graph TB
    subgraph Selection["choose_instruction()"]
        CLEAR["Clear options vector"]
        
        ITER["For each instruction in table"]
        PRED_CHECK{"Predicate passes?"}
        KIND_CHECK{"allowed_instructions<br/>contains kind?"}
        ADD["Add to options with cost"]
        
        COST_RANGE["Select random i in 0..total_cost"]
        BINARY_SEARCH["Binary search in options"]
        RETURN["Return generator function"]
    end
    
    subgraph Predicates["Example Predicates"]
        HAVE_MEM["have_memory_and_offset:<br/>module.memories.len() > 0<br/>AND offset_type available"]
        I32_ON_STACK["i32_on_stack:<br/>builder.types_on_stack([I32])"]
        CALL_VALID["call_valid:<br/>module.funcs.len() > 0"]
    end
    
    CLEAR --> ITER
    ITER --> PRED_CHECK
    PRED_CHECK -->|Yes| KIND_CHECK
    PRED_CHECK -->|No| ITER
    KIND_CHECK -->|Yes| ADD
    KIND_CHECK -->|No| ITER
    ADD --> ITER
    
    ITER -->|Done| COST_RANGE
    COST_RANGE --> BINARY_SEARCH
    BINARY_SEARCH --> RETURN
    
    PRED_CHECK -.examples.-> HAVE_MEM
    PRED_CHECK -.examples.-> I32_ON_STACK
    PRED_CHECK -.examples.-> CALL_VALID
```

### Operand Stack Tracking

The `CodeBuilder` maintains:
- **`operands: Vec<Option<ValType>>`**: Current operand stack with unknown types for unreachable code
- **`controls: Vec<ControlFrame>`**: Control flow stack for blocks/loops/ifs
- **`allocs: CodeBuilderAllocations`**: Reusable allocations to avoid repeated allocation

Each instruction updates the stack according to its signature, and the builder ensures type safety.

**Sources:** [crates/wasm-smith/src/core/code_builder.rs:15-74](), [crates/wasm-smith/src/core/code_builder.rs:93-615]()

### Instruction Cost Weights

High-cost instructions (appearing less frequently):
- `unreachable`: 990 (mostly for edge cases)
- `nop`: 800 (filler instruction)
- `return`: 900 (ends control flow early)
- `throw`, `throw_ref`: 850 (exception handling)
- `drop`: 990 (stack manipulation)

This weighting ensures generated modules have meaningful computation rather than being dominated by control flow operations.

**Sources:** [crates/wasm-smith/src/core/code_builder.rs:93-615]()

## Binary Encoding

The `to_bytes()` method converts the `Module` into a binary WebAssembly module using `wasm-encoder`.

### Encoding Pipeline

```mermaid
graph LR
    MODULE["Module"]
    ENCODE["Module::to_bytes()"]
    
    subgraph Sections["Section Encoding"]
        TYPE["encode_types()"]
        IMPORT["encode_imports()"]
        FUNC["encode_funcs()"]
        TABLE["encode_tables()"]
        MEMORY["encode_memories()"]
        TAG["encode_tags()"]
        GLOBAL["encode_globals()"]
        EXPORT["encode_exports()"]
        START["encode_start()"]
        ELEM["encode_elems()"]
        DATACOUNT["encode_data_count()"]
        CODE["encode_code()"]
        DATA["encode_data()"]
    end
    
    ENCODER["wasm_encoder::Module"]
    BYTES["Vec<u8>"]
    
    MODULE --> ENCODE
    ENCODE --> TYPE
    TYPE --> IMPORT
    IMPORT --> FUNC
    FUNC --> TABLE
    TABLE --> MEMORY
    MEMORY --> TAG
    TAG --> GLOBAL
    GLOBAL --> EXPORT
    EXPORT --> START
    START --> ELEM
    ELEM --> DATACOUNT
    DATACOUNT --> CODE
    CODE --> DATA
    DATA --> ENCODER
    ENCODER --> BYTES
```

Key encoding details:
- **Rec groups**: Single-type groups encoded as plain subtypes; multi-type groups use `rec` wrapper
- **Locals**: Not run-length encoded - each local has count of 1
- **Instructions**: `Generated` variant emits instruction-by-instruction; `Arbitrary` variant writes raw bytes
- **Data count**: Only emitted when `bulk_memory_enabled` and data exists

**Sources:** [crates/wasm-smith/src/core/encode.rs:1-267]()

## Termination Guarantees

The `ensure_termination()` method transforms a module to guarantee all functions terminate by injecting fuel checks.

### Fuel Injection Strategy

```mermaid
graph TB
    START["ensure_termination(default_fuel)"]
    
    ADD_GLOBAL["Add global i32 fuel<br/>Initial value: default_fuel"]
    
    subgraph FunctionTransform["For each function"]
        GET_INSTRS["Get Instructions::Generated"]
        CHECK_ARB{"Is Arbitrary?"}
        ERROR["Return error"]
        
        NEW_VEC["new_insts = Vec::new()"]
        FUNC_CHECK["Inject fuel check"]
        
        ITER["For each instruction"]
        IS_LOOP{"Is Loop?"}
        PUSH["Push instruction"]
        LOOP_CHECK["Inject fuel check"]
    end
    
    RETURN_GLOBAL["Return fuel global index"]
    
    START --> ADD_GLOBAL
    ADD_GLOBAL --> FunctionTransform
    
    GET_INSTRS --> CHECK_ARB
    CHECK_ARB -->|Yes| ERROR
    CHECK_ARB -->|No| NEW_VEC
    
    NEW_VEC --> FUNC_CHECK
    FUNC_CHECK --> ITER
    
    ITER --> IS_LOOP
    IS_LOOP -->|No| PUSH
    IS_LOOP -->|Yes| PUSH
    PUSH --> LOOP_CHECK
    LOOP_CHECK --> ITER
    
    ITER -->|Done| FunctionTransform
    FunctionTransform --> RETURN_GLOBAL
    
    subgraph FuelCheck["Fuel Check Sequence"]
        direction TB
        GET["global.get fuel"]
        EQZ["i32.eqz"]
        IF["if"]
        TRAP["unreachable"]
        END_IF["end"]
        GET2["global.get fuel"]
        CONST["i32.const 1"]
        SUB["i32.sub"]
        SET["global.set fuel"]
    end
    
    FUNC_CHECK -.injects.-> FuelCheck
    LOOP_CHECK -.injects.-> FuelCheck
```

The injected checks:
1. **At function entry**: Prevents infinite recursion
2. **At loop headers**: Prevents infinite loops
3. **Trap on zero**: `if fuel == 0 { unreachable }`
4. **Decrement**: `fuel -= 1` after each check

This approach handles both infinite recursion and infinite loops, though it cannot prevent stack overflow from deep (but finite) recursion.

**Sources:** [crates/wasm-smith/src/core/terminate.rs:1-78]()

## Usage Patterns

### Basic Generation

```rust
use arbitrary::Unstructured;
use wasm_smith::{Module, Config};

// With default config
let u = Unstructured::new(&fuzzer_bytes);
let module = Module::arbitrary_take_rest(u)?;
let wasm = module.to_bytes();

// With custom config
let u = Unstructured::new(&fuzzer_bytes);
let config = Config {
    max_funcs: 10,
    simd_enabled: false,
    ..Config::default()
};
let module = Module::new(config, u)?;
let wasm = module.to_bytes();
```

### Swarm Testing

```rust
// Let the fuzzer configure everything
let mut u = Unstructured::new(&fuzzer_bytes);
let config = Config::arbitrary(&mut u)?;
let module = Module::new(config, &mut u)?;
```

### Constrained Generation

```rust
// Generate module matching a specific interface
let config = Config {
    exports: Some(wat::parse_str(r#"
        (module
            (func (export "add") (param i32 i32) (result i32))
            (memory (export "mem") 1)
        )
    "#)?),
    ..Config::default()
};
let module = Module::new(config, u)?;
```

**Sources:** [crates/wasm-smith/src/lib.rs:5-43](), [crates/wasm-smith/tests/core.rs:1-226](), [fuzz/src/lib.rs:18-48]()

## Integration with Fuzzing Infrastructure

The module generation integrates with the fuzzing ecosystem through:

### Validation Testing

```mermaid
graph LR
    FUZZER["libfuzzer-sys"]
    UNSTRUCTURED["Unstructured"]
    MODULE["Module::arbitrary()"]
    BYTES["to_bytes()"]
    
    VALIDATOR["wasmparser::Validator"]
    PRINTER["wasmprinter::print_bytes()"]
    RUNTIME["wasmtime::Module::new()"]
    
    FUZZER -->|raw bytes| UNSTRUCTURED
    UNSTRUCTURED --> MODULE
    MODULE --> BYTES
    
    BYTES --> VALIDATOR
    BYTES --> PRINTER
    BYTES --> RUNTIME
    
    VALIDATOR -->|"Must succeed"| PASS["✓ Valid"]
    PRINTER -->|"Should succeed"| PASS
    RUNTIME -->|"Should succeed"| PASS
```

All generated modules must pass validation. The fuzzing harness in [fuzz/src/validate.rs]() ensures this invariant.

**Sources:** [fuzz/Cargo.toml:1-53](), [fuzz/src/lib.rs:1-144](), [crates/wasm-smith/tests/core.rs:10-23]()

---

# Page: Module Mutation (wasm-mutate)

# Module Mutation (wasm-mutate)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/wasm-encoder/src/reencode.rs](crates/wasm-encoder/src/reencode.rs)
- [crates/wasm-mutate/src/info.rs](crates/wasm-mutate/src/info.rs)
- [crates/wasm-mutate/src/lib.rs](crates/wasm-mutate/src/lib.rs)
- [crates/wasm-mutate/src/mutators.rs](crates/wasm-mutate/src/mutators.rs)
- [crates/wasm-mutate/src/mutators/add_function.rs](crates/wasm-mutate/src/mutators/add_function.rs)
- [crates/wasm-mutate/src/mutators/codemotion.rs](crates/wasm-mutate/src/mutators/codemotion.rs)
- [crates/wasm-mutate/src/mutators/custom.rs](crates/wasm-mutate/src/mutators/custom.rs)
- [crates/wasm-mutate/src/mutators/function_body_unreachable.rs](crates/wasm-mutate/src/mutators/function_body_unreachable.rs)
- [crates/wasm-mutate/src/mutators/modify_const_exprs.rs](crates/wasm-mutate/src/mutators/modify_const_exprs.rs)
- [crates/wasm-mutate/src/mutators/modify_data.rs](crates/wasm-mutate/src/mutators/modify_data.rs)
- [crates/wasm-mutate/src/mutators/peephole.rs](crates/wasm-mutate/src/mutators/peephole.rs)
- [crates/wasm-mutate/src/mutators/peephole/dfg.rs](crates/wasm-mutate/src/mutators/peephole/dfg.rs)
- [crates/wasm-mutate/src/mutators/peephole/eggsy/analysis.rs](crates/wasm-mutate/src/mutators/peephole/eggsy/analysis.rs)
- [crates/wasm-mutate/src/mutators/peephole/eggsy/encoder.rs](crates/wasm-mutate/src/mutators/peephole/eggsy/encoder.rs)
- [crates/wasm-mutate/src/mutators/peephole/eggsy/encoder/expr2wasm.rs](crates/wasm-mutate/src/mutators/peephole/eggsy/encoder/expr2wasm.rs)
- [crates/wasm-mutate/src/mutators/peephole/eggsy/encoder/rebuild.rs](crates/wasm-mutate/src/mutators/peephole/eggsy/encoder/rebuild.rs)
- [crates/wasm-mutate/src/mutators/peephole/eggsy/expr_enumerator.rs](crates/wasm-mutate/src/mutators/peephole/eggsy/expr_enumerator.rs)
- [crates/wasm-mutate/src/mutators/peephole/eggsy/lang.rs](crates/wasm-mutate/src/mutators/peephole/eggsy/lang.rs)
- [crates/wasm-mutate/src/mutators/peephole/rules.rs](crates/wasm-mutate/src/mutators/peephole/rules.rs)
- [crates/wasm-mutate/src/mutators/remove_export.rs](crates/wasm-mutate/src/mutators/remove_export.rs)
- [crates/wasm-mutate/src/mutators/remove_item.rs](crates/wasm-mutate/src/mutators/remove_item.rs)
- [crates/wasm-mutate/src/mutators/remove_section.rs](crates/wasm-mutate/src/mutators/remove_section.rs)
- [crates/wasm-mutate/src/mutators/rename_export.rs](crates/wasm-mutate/src/mutators/rename_export.rs)
- [crates/wasm-mutate/src/mutators/snip_function.rs](crates/wasm-mutate/src/mutators/snip_function.rs)
- [crates/wasm-mutate/src/mutators/start.rs](crates/wasm-mutate/src/mutators/start.rs)
- [crates/wasm-mutate/tests/tests.rs](crates/wasm-mutate/tests/tests.rs)

</details>



## Purpose and Scope

This document covers the `wasm-mutate` architecture, explaining how the `WasmMutate` orchestration layer coordinates various mutation strategies through the `Mutator` trait. The architecture includes structural mutators for high-level transformations and sophisticated code-level mutators, particularly the `PeepholeMutator` which uses e-graph equality saturation for semantics-preserving and semantics-altering transformations.

Key components documented here include:
- The `WasmMutate` orchestrator and `Mutator` trait system
- The `PeepholeMutator` and its e-graph-based transformation engine
- The Data Flow Graph (DFG) system for analyzing WebAssembly basic blocks
- The `Lang` intermediate representation and rewriting rules

For module generation (as opposed to mutation), see page 4.1.

## WasmMutate Framework Overview

The `wasm-mutate` framework provides a configurable mutation engine (`WasmMutate`) that applies various mutation strategies to WebAssembly modules. The framework is built around the `Mutator` trait and supports both simple structural mutations and sophisticated code transformations.

### WasmMutate Orchestration Architecture

```mermaid
flowchart TD
    subgraph "WasmMutate Core (lib.rs)"
        WasmMutate["WasmMutate\nseed: u64\npreserve_semantics: bool\nfuel: u64\nreduce: bool\nrng: SmallRng\ninfo: ModuleInfo"]
        RunMethod["run(&mut self, input_wasm)\nIterator<Module>"]
        SetupMethod["setup(&mut self, wasm)\nParses ModuleInfo"]
    end

    subgraph "ModuleInfo (info.rs)"
        ModuleInfo["ModuleInfo\nraw_sections: Vec<RawSection>\ntypes_map: Vec<TypeInfo>\nfunction_map: Vec<u32>\nglobal_types: Vec<PrimitiveTypeInfo>"]
        ParseModule["new(input_wasm)\nParses sections"]
    end

    subgraph "Mutator Trait (mutators.rs)"
        MutatorTrait["trait Mutator\ncan_mutate(&self, config)\nmutate(&self, config)"]
        MUTATORS["MUTATORS: &[&dyn Mutator]\nStatic array in run()"]
    end

    subgraph "Concrete Mutators"
        PeepholeMutator["PeepholeMutator\nmax_tree_depth: u32\nrules: Option<Vec<Rewrite>>"]
        RemoveItemMutator["RemoveItemMutator(Item)"]
        CodemotionMutator["CodemotionMutator"]
        AddFunctionMutator["AddFunctionMutator"]
        OtherMutators["SnipMutator\nRemoveExportMutator\nCustomSectionMutator\n..."]
    end

    WasmMutate --> RunMethod
    WasmMutate --> SetupMethod
    SetupMethod --> ModuleInfo
    ModuleInfo --> ParseModule
    
    RunMethod --> MUTATORS
    MUTATORS --> MutatorTrait
    
    MutatorTrait -.implements.-> PeepholeMutator
    MutatorTrait -.implements.-> RemoveItemMutator
    MutatorTrait -.implements.-> CodemotionMutator
    MutatorTrait -.implements.-> AddFunctionMutator
    MutatorTrait -.implements.-> OtherMutators
```

Sources:
- [crates/wasm-mutate/src/lib.rs:84-137]()
- [crates/wasm-mutate/src/lib.rs:203-265]()
- [crates/wasm-mutate/src/mutators.rs:51-105]()
- [crates/wasm-mutate/src/info.rs:60-217]()

## Peephole Optimization Architecture

The `PeepholeMutator` implements sophisticated code transformations using e-graph equality saturation. It transforms small code segments by building intermediate representations, applying rewriting rules, and generating equivalent WebAssembly code.

### PeepholeMutator Component Architecture

```mermaid
flowchart TD
    subgraph "PeepholeMutator (peephole.rs)"
        PeepholeMutator["PeepholeMutator\nmax_tree_depth: u32\nrules: Option<Vec<Rewrite<Lang>>>"]
        RandomMutate["random_mutate()\nSelects function & operator"]
        GetRules["get_rules()\nReturns Vec<Rewrite>"]
    end

    subgraph "DFGBuilder (dfg.rs)"
        DFGBuilder["DFGBuilder\ncolor: u32\nstack: Vec<usize>\ndfg_map: Vec<StackEntry>\nparents: Vec<Option<usize>>"]
        GetBB["get_bb_from_operator()\nReturns BBlock"]
        GetDFG["get_dfg()\nReturns MiniDFG"]
        StackEntry["StackEntry\noperator: Lang\ncolor: u32\noperator_idx: usize"]
    end

    subgraph "MiniDFG & Lang IR (dfg.rs, lang.rs)"
        MiniDFG["MiniDFG\nmap: HashMap<usize, usize>\nentries: Vec<StackEntry>\nparents: Vec<Option<usize>>"]
        GetExpr["get_expr(at: usize)\nReturns RecExpr<Lang>"]
        Lang["enum Lang\nI32Add([Id; 2])\nLocalGet(u32)\nCall(u32, Vec<Id>)\n..."]
    end

    subgraph "E-Graph System (egg crate)"
        EGraph["EGraph<Lang, Analysis>"]
        Runner["Runner::new(analysis)\n.with_expr(&start)\n.run(rules)"]
        LazyExpand["lazy_expand_aux()\nEnumerates expressions"]
    end

    subgraph "Analysis & Encoding"
        PeepholeMutationAnalysis["PeepholeMutationAnalysis\nlocals: Vec<PrimitiveTypeInfo>\nget_returning_tpe()"]
        Encoder["Encoder::build_function()\nexpr2wasm()"]
        ResourceRequest["ResourceRequest::Global"]
    end

    PeepholeMutator --> RandomMutate
    PeepholeMutator --> GetRules
    RandomMutate --> DFGBuilder
    
    DFGBuilder --> GetBB
    DFGBuilder --> GetDFG
    DFGBuilder --> StackEntry
    GetDFG --> MiniDFG
    
    MiniDFG --> GetExpr
    GetExpr --> Lang
    
    Lang --> EGraph
    GetRules --> Runner
    Runner --> EGraph
    EGraph --> LazyExpand
    
    EGraph --> PeepholeMutationAnalysis
    LazyExpand --> Encoder
    Encoder --> ResourceRequest
```

Sources:
- [crates/wasm-mutate/src/mutators/peephole.rs:47-74]()
- [crates/wasm-mutate/src/mutators/peephole/dfg.rs:19-67]()
- [crates/wasm-mutate/src/mutators/peephole/eggsy/lang.rs:227-275]()
- [crates/wasm-mutate/src/mutators/peephole/eggsy/analysis.rs:15-42]()
- [crates/wasm-mutate/src/mutators/peephole/eggsy/encoder.rs:18-73]()

## Peephole Optimization Process Flow

The peephole optimization process transforms WebAssembly code through multiple intermediate representations and applies equality saturation using e-graphs:

### Peephole Transformation Pipeline

```mermaid
sequenceDiagram
    participant PM as "PeepholeMutator::random_mutate"
    participant DFG as "DFGBuilder"
    participant MD as "MiniDFG"
    participant Lang as "RecExpr<Lang>"
    participant EG as "egg::EGraph"
    participant Runner as "egg::Runner"
    participant Enc as "Encoder::build_function"

    PM->>PM: Select random function_to_mutate
    PM->>PM: Select random opcode_to_mutate
    PM->>DFG: get_bb_from_operator(opcode_to_mutate)
    DFG-->>PM: BBlock { range }
    
    PM->>DFG: get_dfg(operators, basicblock)
    DFG->>DFG: Simulate stack execution
    DFG->>DFG: Track color for side effects
    DFG-->>PM: MiniDFG { entries, map, parents }
    
    PM->>MD: get_expr(opcode_to_mutate)
    MD->>MD: build_expr(root, id_to_lang)
    MD-->>PM: RecExpr<Lang>
    
    PM->>PM: PeepholeMutationAnalysis::new(info, locals)
    PM->>Runner: Runner::new(analysis).with_expr(&start).run(rules)
    Runner->>EG: Apply rewrite rules
    Runner->>EG: Equality saturation
    Runner-->>PM: egraph
    
    PM->>PM: lazy_expand_aux(root, egraph, max_depth)
    
    loop For each equivalent expression
        PM->>Enc: build_function(config, expr, operators, basicblock)
        Enc->>Enc: expr2wasm(config, expr, newfunc, egraph)
        Enc-->>PM: Vec<ResourceRequest>
        PM->>PM: Rebuild GlobalSection if needed
        PM->>PM: Replace code in CodeSection
        PM-->>PM: Yield Module
    end
```

Sources:
- [crates/wasm-mutate/src/mutators/peephole.rs:104-264]()
- [crates/wasm-mutate/src/mutators/peephole/dfg.rs:223-271]()
- [crates/wasm-mutate/src/mutators/peephole/dfg.rs:357-815]()
- [crates/wasm-mutate/src/mutators/peephole/eggsy/encoder.rs:28-73]()
- [crates/wasm-mutate/src/mutators/peephole/eggsy/encoder/expr2wasm.rs:37-76]()

## Lang Intermediate Representation

The `Lang` enum serves as the intermediate representation for WebAssembly operations in the peephole optimizer. It's designed to work seamlessly with the `egg` e-graph library for pattern matching and rewriting.

### Lang IR Structure

The `Lang` IR covers all WebAssembly operations and is defined using a sophisticated macro system:

| Operation Category | Lang Variants | Examples |
|-------------------|---------------|----------|
| Integer Binary Ops | `I32Add`, `I64Add`, `I32Mul`, etc. | `I32Add([Id; 2])` |
| Integer Unary Ops | `I32Eqz`, `I32Clz`, `I32Popcnt`, etc. | `I32Eqz([Id; 1])` |
| Float Operations | `F32Add`, `F64Sqrt`, `F32Abs`, etc. | `F32Add([Id; 2])` |
| Memory Operations | `I32Load`, `I32Store`, `MemoryGrow`, etc. | `I32Load(MemArg, Id)` |
| Control Flow | `Call`, `Select`, `Drop`, etc. | `Call(u32, Vec<Id>)` |
| Local/Global Access | `LocalGet`, `GlobalSet`, etc. | `LocalGet(u32)` |
| Constants | `I32`, `I64`, `F32`, `F64`, `V128` | `I32(i32)` |
| SIMD Operations | `V128And`, `I8x16Add`, etc. | `V128And([Id; 2])` |
| Reference Types | `RefNull`, `RefFunc`, `RefIsNull` | `RefNull(RefType)` |

### Lang Macro System

The `Lang` enum is generated using a sophisticated macro that automatically implements the `egg::Language` trait:

```mermaid
flowchart TD
    subgraph "Lang Macro Generation"
        LangMacro["lang! macro\nGenerates Lang enum"]
        Display["Display implementation\nString representation"]
        Language["egg::Language implementation\nchildren(), matches(), from_op_str()"]
        Children["Children management\nId references to operands"]
    end

    subgraph "Generated Functionality"
        Parsing["from_op_str()\nParse from string representation"]
        Formatting["display_op()\nFormat for debugging"]
        ChildAccess["children() / children_mut()\nAccess child nodes"]
        Matching["matches()\nStructural equality"]
    end

    LangMacro --> Display
    LangMacro --> Language
    LangMacro --> Children
    
    Language --> Parsing
    Language --> Formatting
    Language --> ChildAccess
    Language --> Matching
```

### Lang Examples

The `Lang` IR represents WebAssembly operations with explicit data dependencies:

- `I32Add([Id; 2])` - Addition with two operand IDs
- `LocalGet(u32)` - Local variable access with local index
- `I32Load(MemArg, Id)` - Memory load with memory argument and address operand
- `Call(u32, Vec<Id>)` - Function call with function index and argument operands

Sources:
- [crates/wasm-mutate/src/mutators/peephole/eggsy/lang.rs:227-275]()
- [crates/wasm-mutate/src/mutators/peephole/eggsy/lang.rs:21-96]()
- [crates/wasm-mutate/src/mutators/peephole/eggsy/lang.rs:277-921]()

## Data Flow Graph (DFG) System

The DFG system constructs a data flow graph representation of WebAssembly basic blocks by simulating stack-based execution and tracking data dependencies. This enables the peephole optimizer to understand the structure of computations for transformation.

### DFGBuilder Architecture and Key Methods

```mermaid
flowchart TD
    subgraph "DFGBuilder State (dfg.rs:19-32)"
        DFGBuilder["DFGBuilder\ncolor: u32 (side effect tracking)\nstack: Vec<usize> (simulated stack)\ndfg_map: Vec<StackEntry>\noperator_index_to_entry_index\nparents: Vec<Option<usize>>\npreserve_semantics: bool"]
    end

    subgraph "Data Structures"
        StackEntry["StackEntry\noperator: Lang\ncolor: u32\noperator_idx: usize"]
        BBlock["BBlock\nrange: Range<usize>"]
        MiniDFG["MiniDFG\nmap: HashMap<usize, usize>\nentries: Vec<StackEntry>\nparents: Vec<Option<usize>>"]
    end

    subgraph "Key Methods"
        GetBB["get_bb_from_operator()\nExtracts basic block range\nWorks backward from operator"]
        GetDFG["get_dfg(info, operators, basicblock)\nSimulates stack execution\nBuilds DFG entries"]
        RegisterNode["register_node(operator, idx, push)\nAdds StackEntry\nUpdates parent links"]
        NewColor["new_color()\nIncrements color\nTracks side effects"]
        PopOperand["pop_operand(idx, insert)\nHandles missing operands\nCreates Undef nodes"]
    end

    subgraph "Operator Handlers"
        Binop["binop(idx, constructor)\nPops 2, creates Lang node"]
        Unop["unop(idx, constructor)\nPops 1, creates Lang node"]
        Load["load(idx, memarg, constructor)\nMemory loads"]
        Store["store(idx, memarg, constructor)\nMemory stores"]
    end

    DFGBuilder --> StackEntry
    DFGBuilder --> BBlock
    DFGBuilder --> MiniDFG
    
    DFGBuilder --> GetBB
    DFGBuilder --> GetDFG
    GetDFG --> RegisterNode
    GetDFG --> NewColor
    GetDFG --> PopOperand
    
    GetDFG --> Binop
    GetDFG --> Unop
    GetDFG --> Load
    GetDFG --> Store
```

### Stack Simulation and Side Effect Tracking

The `DFGBuilder` uses a color system to track side effects and ensure correct program semantics:

| Color Value | Meaning | When Incremented |
|-------------|---------|------------------|
| `0` | Initial color for side-effect-free operations | Never |
| `1, 2, 3, ...` | Incremented after side-effectful operations | After calls, stores, global writes |
| `UNDEF_COLOR` (u32::MAX) | Special color for undefined/missing operands | When stack underflows |

The color system in [crates/wasm-mutate/src/mutators/peephole/dfg.rs:339-348]() ensures transformations only occur within single-colored regions, preventing incorrect reordering of side-effectful operations. When `preserve_semantics` is false, colors are not incremented, allowing more aggressive transformations.

### Basic Block Extraction Algorithm

The `get_bb_from_operator()` method in [crates/wasm-mutate/src/mutators/peephole/dfg.rs:223-271]() identifies basic block boundaries:

1. **Starts at selected operator** and works backward
2. **Stops at control flow** instructions: `If`, `Else`, `End`, `Block`, `Loop`, `Br`, `BrIf`, `BrTable`, `Return`, `Unreachable`
3. **Returns `None`** if the selected operator itself is a control flow instruction
4. **Returns `BBlock { range }`** containing operators from block start to selected operator

### DFG Construction Process

The `get_dfg()` method in [crates/wasm-mutate/src/mutators/peephole/dfg.rs:357-815]() simulates WebAssembly stack execution:

1. **Iterate through operators** in basic block range
2. **For each operator**, match its type and handle operands:
   - Binary ops: `pop_operand()` twice, create `Lang` node with `[Id; 2]`
   - Unary ops: `pop_operand()` once, create `Lang` node with `[Id; 1]`
   - Memory ops: Handle `MemArg`, pop address operand
   - Calls: Pop parameter count from function signature
   - Locals/Globals: Create `LocalGet(u32)` or `GlobalSet(u32, Id)` nodes
3. **Track parent relationships** via `parents: Vec<Option<usize>>`
4. **Build `operator_index_to_entry_index` map** for lookup
5. **Return `MiniDFG`** with complete data flow graph

Sources:
- [crates/wasm-mutate/src/mutators/peephole/dfg.rs:19-67]()
- [crates/wasm-mutate/src/mutators/peephole/dfg.rs:200-350]()
- [crates/wasm-mutate/src/mutators/peephole/dfg.rs:223-271]()
- [crates/wasm-mutate/src/mutators/peephole/dfg.rs:357-815]()

## E-Graph Equality Saturation

The peephole optimizer uses the `egg` library to perform equality saturation, building an e-graph that represents equivalent expressions and applying rewriting rules to discover new equivalences.

### E-Graph Construction and Analysis System

```mermaid
flowchart TD
    subgraph "egg::EGraph Setup"
        EGraph["egg::EGraph<Lang, PeepholeMutationAnalysis>"]
        Runner["egg::Runner::new(analysis)\n.with_iter_limit(1)\n.with_expr(&start)\n.run(rules)"]
        AddExpr["egraph.add_expr(&start)\nReturns root: Id"]
    end

    subgraph "PeepholeMutationAnalysis (analysis.rs)"
        Analysis["PeepholeMutationAnalysis\nlocals: Vec<PrimitiveTypeInfo>\nglobal_types: Vec<PrimitiveTypeInfo>\ntypes_map: Vec<TypeInfo>\nfunction_map: Vec<u32>\ntable_types: Vec<TableType>\nmemory_types: Vec<MemoryType>"]
        GetReturningType["get_returning_tpe(l: &Lang, eg: &EG)\nReturns PrimitiveTypeInfo"]
        AnalysisTrait["impl egg::Analysis for PeepholeMutationAnalysis"]
    end

    subgraph "Rewrite Rules (rules.rs)"
        GetRules["PeepholeMutator::get_rules(config)\nReturns Vec<Rewrite>"]
        RewriteMacro["rewrite! macro\nDSL for pattern matching"]
        BidirectionalRules["Bidirectional rules\nlhs <=> rhs"]
        ConditionalRules["Conditional rules\nif self.is_type(...)"]
    end

    subgraph "E-Graph Operations"
        PatternMatch["Pattern matching\negg finds rule applications"]
        EclassMerge["E-class merging\nUnion equivalent nodes"]
        Saturation["Equality saturation\nIterative rule application"]
    end

    Runner --> EGraph
    EGraph --> AddExpr
    EGraph --> Analysis
    Analysis --> GetReturningType
    Analysis --> AnalysisTrait
    
    GetRules --> RewriteMacro
    RewriteMacro --> BidirectionalRules
    RewriteMacro --> ConditionalRules
    
    Runner --> PatternMatch
    PatternMatch --> EclassMerge
    EclassMerge --> Saturation
```

### Type Analysis System

The `PeepholeMutationAnalysis` struct in [crates/wasm-mutate/src/mutators/peephole/eggsy/analysis.rs:15-42]() provides type inference for `Lang` expressions, ensuring transformations preserve WebAssembly type correctness.

**Key Type Analysis Method:**

The `get_returning_tpe(&self, l: &Lang, eg: &EG)` method in [crates/wasm-mutate/src/mutators/peephole/eggsy/analysis.rs:44-556]() performs exhaustive pattern matching on all `Lang` variants to determine their result types:

| Lang Operation | Return Type | Example |
|----------------|-------------|---------|
| `I32Add(_)`, `I32Mul(_)` | `PrimitiveTypeInfo::I32` | Integer binary operations |
| `I64Add(_)`, `I64Sub(_)` | `PrimitiveTypeInfo::I64` | 64-bit integer operations |
| `F32Add(_)`, `F32Sqrt(_)` | `PrimitiveTypeInfo::F32` | Float operations |
| `I32Eq(_)`, `I64LtS(_)` | `PrimitiveTypeInfo::I32` | Comparison operations return i32 |
| `LocalGet(idx)` | `self.locals[idx]` | Lookup from function locals |
| `GlobalGet(idx)` | `self.global_types[idx]` | Lookup from module globals |
| `Call(idx, _)` | Function return type | Lookup via `function_map` → `types_map` |
| `MemoryGrow(mem, _)` | i32 or i64 | Based on `memory_types[mem].memory64` |
| `TableGet(idx, _)` | Ref type | Based on `table_types[idx].element_type` |
| `Select([consequent, _, _])` | Type of consequent | Both branches must match |
| `Drop(_)`, `LocalSet(_, _)` | `PrimitiveTypeInfo::Empty` | No stack result |

The analysis uses module metadata to resolve types:
- **Locals**: Passed from function signature + local declarations
- **Globals**: Extracted during module parsing in `ModuleInfo`
- **Functions**: Type index lookup via `function_map[func_idx]` → `types_map[type_idx]`
- **Tables/Memories**: Type information from module sections

Sources:
- [crates/wasm-mutate/src/mutators/peephole/eggsy/analysis.rs:15-42]()
- [crates/wasm-mutate/src/mutators/peephole/eggsy/analysis.rs:44-556]()
- [crates/wasm-mutate/src/mutators/peephole.rs:199-200]()

## Rewriting Rules System

The peephole optimizer includes an extensive set of rewriting rules for algebraic simplifications, strength reductions, and code transformations.

### Rule Categories and Examples

| Rule Category | Examples | Purpose |
|--------------|----------|---------|
| Identity Rules | `x + 0 => x`, `x * 1 => x` | Remove redundant operations |
| Algebraic Rules | `x | x => x`, `x & x => x` | Simplify boolean operations |
| Strength Reduction | `x * 2 => x << 1` | Use faster operations |
| Constant Folding | `const(a) op const(b) => const(a op b)` | Compute at transform time |
| Type Conversions | `(i32.eq x 0) => (i32.eqz x)` | Use specialized instructions |
| Memory Operations | Memory alignment optimizations | Improve memory access patterns |

### Rule Definition Syntax

The rewriting rules use a macro-based DSL for pattern matching:

```rust
// Bidirectional rule (can apply in either direction)
rewrite!("i32.add-x-0"; "?x" <=> "(i32.add ?x i32.const.0)");

// Unidirectional rule (only applies left to right)
rewrite!("i32.or--1"; "(i32.or ?x i32.const.-1)" => "i32.const.-1");

// Conditional rule (applies only when condition holds)
rewrite!("i32.mul-x-1"; "?x" <=> "(i32.mul ?x i32.const.1)" 
         if self.is_type("?x", PrimitiveTypeInfo::I32));
```

### Reduce vs. Non-Reduce Mode

The rule system supports two modes:

- **Reduce Mode**: Only applies rules that reduce expression size (useful for test case minimization)
- **Non-Reduce Mode**: Applies bidirectional rules to explore equivalent expressions

Sources:
- [crates/wasm-mutate/src/mutators/peephole/rules.rs:19-31]()
- [crates/wasm-mutate/src/mutators/peephole/rules.rs:34-196]()
- [crates/wasm-mutate/src/mutators/peephole/rules.rs:197-750]()

## Expression Enumeration and Code Generation

After equality saturation, the system enumerates equivalent expressions and converts them back to WebAssembly code.

### Expression Enumeration and Code Generation

```mermaid
flowchart TD
    subgraph "Expression Enumeration (expr_enumerator.rs)"
        LazyExpand["lazy_expand_aux(id, egraph, depth, seed)\nReturns Box<dyn Iterator<RecExpr>>"]
        RandomExtractor["RandomExtractor::new(&egraph, AstSize)\nextract_smallest(id, ...)"]
        LazyIterator["Lazy iterator generation\nCartesian product of operands"]
    end

    subgraph "Expression Filtering"
        FilterIdentical["filter(expr.to_string != startcmp)\nRemove identical to original"]
        ReduceMode["If reduce: Extract smallest first\nThen chain lazy expansion"]
    end

    subgraph "Code Generation (expr2wasm.rs)"
        Expr2Wasm["expr2wasm(config, expr, newfunc, egraph)\nReturns Vec<ResourceRequest>"]
        TraversalEvents["Traversal: Enter/Exit events\nPost-order tree walk"]
        InstructionEncoding["Match Lang variant\nEmit wasm_encoder instructions"]
        SpecialNodes["Handle UnfoldI32, RandI32, UseGlobal"]
    end

    subgraph "Function Assembly (encoder.rs)"
        BuildFunction["Encoder::build_function()\nReassembles function"]
        CopyPrefix["Copy bytes before basic block"]
        WriteRoots["Write DFG roots in reverse order\nPreserves stack neutrality"]
        CopySuffix["Copy bytes after basic block"]
        ResourceAllocation["Process ResourceRequest\nAdd globals to GlobalSection"]
    end

    LazyExpand --> RandomExtractor
    LazyExpand --> LazyIterator
    LazyIterator --> FilterIdentical
    FilterIdentical --> ReduceMode
    
    ReduceMode --> Expr2Wasm
    Expr2Wasm --> TraversalEvents
    TraversalEvents --> InstructionEncoding
    InstructionEncoding --> SpecialNodes
    
    Expr2Wasm --> BuildFunction
    BuildFunction --> CopyPrefix
    BuildFunction --> WriteRoots
    BuildFunction --> CopySuffix
    BuildFunction --> ResourceAllocation
```

### Code Generation: expr2wasm Implementation

The `expr2wasm()` function in [crates/wasm-mutate/src/mutators/peephole/eggsy/encoder/expr2wasm.rs:37-662]() converts `Lang` IR back to WebAssembly instructions using a post-order tree traversal:

**Algorithm:**
1. **Worklist initialization**: Push `(Exit, root)`, then `(Enter, root)`
2. **Enter event**: Push all children in reverse order for post-order traversal
3. **Exit event**: Convert `Lang` node to WebAssembly instructions via `wasm_encoder::Function`

**Instruction Translation Examples:**

| Lang Node | WebAssembly Output | Code Reference |
|-----------|-------------------|----------------|
| `I32Add(_)` | `i32.add` | [line 168]() |
| `LocalGet(idx)` | `local.get idx` | [line 95]() |
| `I32Load(memarg, _)` | `i32.load` with memarg | [line 103]() |
| `Call(idx, _)` | `call idx` | [line 101]() |
| `I32(v)` | `i32.const v` | [line 163]() |

**Special Node Handling:**

- **`UnfoldI32(value)`** [lines 125-143](): Generates creative constant folding:
  ```
  r = random_i32();
  i32.const r
  i32.const (value - r)  
  i32.add
  ```
  
- **`RandI32`, `RandI64`, `RandF32`, `RandF64`** [lines 117-120](): Insert random constants

- **`I32UseGlobal(idx)`, etc.** [lines 559-583](): Reference global variables, may request new globals via `ResourceRequest::Global`

- **`Undef`** [line 121-124](): No-op (undefined operand placeholder)

**Resource Management:**

The function returns `Vec<ResourceRequest>` containing globals needed by special operations. The caller allocates these in `GlobalSection` and updates indices accordingly.

Sources:
- [crates/wasm-mutate/src/mutators/peephole/eggsy/encoder/expr2wasm.rs:37-662]()
- [crates/wasm-mutate/src/mutators/peephole/eggsy/encoder/expr2wasm.rs:17-31]()
- [crates/wasm-mutate/src/mutators/peephole/eggsy/expr_enumerator.rs:45-138]()

## Integration with WasmMutate Framework

The `PeepholeMutator` integrates with the broader `wasm-mutate` framework as one of several mutation strategies available to the system.

### Mutator Registration and Selection in run()

```mermaid
flowchart TD
    subgraph "WasmMutate::run (lib.rs:203-265)"
        RunMethod["run(&mut self, input_wasm)\nReturns Iterator<Result<Vec<u8>>>"]
        Setup["setup(input_wasm)\nParses ModuleInfo\nSeeds SmallRng"]
        MUTATORS["const MUTATORS: &[&dyn Mutator] = &[\n  &PeepholeMutator::new(2),\n  &RemoveExportMutator,\n  &RenameExportMutator { max_name_size: 100 },\n  &SnipMutator,\n  &CodemotionMutator,\n  ...\n]"]
    end

    subgraph "Selection Algorithm"
        RandomStart["start = rng.random_range(0..MUTATORS.len())"]
        CycleLoop["for m in MUTATORS.iter().cycle().skip(start)"]
        CanMutate["m.can_mutate(self)?"]
        MutateCall["m.mutate(self)?"]
        ReturnIter["Returns Box<dyn Iterator<Module>>"]
    end

    subgraph "Available Mutators (mutators/*.rs)"
        Peephole["PeepholeMutator::new(2)"]
        RemoveExport["RemoveExportMutator"]
        RenameExport["RenameExportMutator"]
        Snip["SnipMutator"]
        Codemotion["CodemotionMutator"]
        FunctionBodyUnreachable["FunctionBodyUnreachable"]
        Custom["AddCustomSectionMutator\nReorderCustomSectionMutator\nCustomSectionMutator"]
        AddType["AddTypeMutator"]
        AddFunction["AddFunctionMutator"]
        RemoveSection["RemoveSection::Custom\nRemoveSection::Empty"]
        ConstExpr["ConstExpressionMutator::Global\nConstExpressionMutator::ElementOffset\nConstExpressionMutator::ElementFunc"]
        RemoveItem["RemoveItemMutator(Item::Function)\nRemoveItemMutator(Item::Global)\n..."]
        ModifyData["ModifyDataMutator"]
        RemoveStart["RemoveStartSection"]
    end

    RunMethod --> Setup
    Setup --> MUTATORS
    MUTATORS --> RandomStart
    RandomStart --> CycleLoop
    CycleLoop --> CanMutate
    CanMutate --> MutateCall
    MutateCall --> ReturnIter
    
    MUTATORS --> Peephole
    MUTATORS --> RemoveExport
    MUTATORS --> RenameExport
    MUTATORS --> Snip
    MUTATORS --> Codemotion
    MUTATORS --> FunctionBodyUnreachable
    MUTATORS --> Custom
    MUTATORS --> AddType
    MUTATORS --> AddFunction
    MUTATORS --> RemoveSection
    MUTATORS --> ConstExpr
    MUTATORS --> RemoveItem
    MUTATORS --> ModifyData
    MUTATORS --> RemoveStart
```

### Mutator Trait Implementation

The `Mutator` trait in [crates/wasm-mutate/src/mutators.rs:52-105]() defines the interface all mutators must implement:

```rust
pub trait Mutator {
    fn can_mutate(&self, config: &WasmMutate) -> bool;
    fn mutate<'a>(&self, config: &'a mut WasmMutate) 
        -> Result<Box<dyn Iterator<Item = Result<Module>> + 'a>>;
    fn name(&self) -> Cow<'static, str>;
}
```

**Key Design Principles:**

- **`can_mutate()`**: Fast heuristic check for applicability (e.g., module has exports, has code section)
- **`mutate()`**: Returns lazy iterator, not eager Vec. Only one mutation computed at a time
- **Lazy evaluation**: Expensive state (like e-graphs) can be reused across multiple yielded mutations
- **Error handling**: Return `Err(Error::no_mutations_applicable())` if mutation can't be applied

**PeepholeMutator Configuration:**

The `PeepholeMutator` in [crates/wasm-mutate/src/mutators/peephole.rs:48-74]() is configured with:
- **`max_tree_depth: u32`**: Limits expression complexity during lazy expansion (default: 2 in `MUTATORS`)
- **`rules: Option<Vec<Rewrite>>`**: Optional custom rule set (defaults to `get_rules()`)

**Usage Contexts:**

- **Fuzz Testing**: Generate semantically equivalent but structurally different code
- **Compiler Testing**: Verify optimizations preserve semantics
- **Test Case Reduction**: Find minimal failing examples (when `reduce = true`)
- **Differential Testing**: Compare outputs across different Wasm implementations

Sources:
- [crates/wasm-mutate/src/lib.rs:209-265]()
- [crates/wasm-mutate/src/mutators.rs:52-105]()
- [crates/wasm-mutate/src/mutators/peephole.rs:48-74]()

## Advanced Features and Extensibility

### Custom Rewriting Rules

The system supports extending the rule set with custom transformations:

```rust
impl PeepholeMutator {
    pub fn new_with_rules(
        max_tree_depth: u32,
        rules: Vec<Rewrite<Lang, PeepholeMutationAnalysis>>,
    ) -> Self
}
```

Rules can be:
- **Algebraic**: Mathematical equivalences
- **Architectural**: Target-specific optimizations  
- **Security**: Introduce/remove security mitigations
- **Performance**: Transform for speed or size

### Resource Management

The system handles resource allocation during transformation:

```rust
pub enum ResourceRequest {
    Global {
        tpe: PrimitiveTypeInfo,
        mutable: bool,
        shared: bool,
    },
}
```

When transformations require additional resources (like temporary globals), the system:
1. Tracks resource requirements during `expr2wasm`
2. Modifies the global section of the output module
3. Updates indices to maintain module validity

### Error Handling and Fuel Management

The framework includes sophisticated resource management:
- **Fuel System**: Limits computational budget to prevent infinite loops
- **Graceful Fallback**: Falls back to other mutators if peephole optimization fails
- **Validation**: Ensures all generated modules are valid WebAssembly

Sources:
- [crates/wasm-mutate/src/mutators/peephole.rs:66-74]()
- [crates/wasm-mutate/src/mutators/peephole/eggsy/encoder/expr2wasm.rs:17-31]()
- [crates/wasm-mutate/src/lib.rs:193-200]()

## Using the Module Mutation System

The system can be used programmatically:

```rust
use wasm_mutate::WasmMutate;

// Create a configured mutator
let mut mutate = WasmMutate::default();
mutate
    .seed(42)
    .preserve_semantics(false)
    .fuel(1000);

// Run mutations
for mutated_wasm in mutate.run(&input_wasm)? {
    let mutated_wasm = mutated_wasm?;
    // Use the mutated WebAssembly for testing, fuzzing, etc.
}
```

The system can also be used as a standalone tool via the CLI interface provided by wasm-tools.

Sources:
- [crates/wasm-mutate/src/lib.rs:40-81]()
- [crates/wasm-mutate/tests/tests.rs:18-50]()

## Extending the System

The module mutation system is designed to be extensible. New mutators can be added by:

1. Implementing the `Mutator` trait
2. Adding the mutator to the list in `WasmMutate::run()`

For specialized mutators like peephole transformations, you can add new rewriting rules:

```rust
// Adding a new rule to the peephole mutator
rewrite!("i32.add-zero"; "(i32.add ?x i32.const.0)" <=> "?x");
```

Sources:
- [crates/wasm-mutate/src/mutators/peephole/rules.rs:17-64]()
- [crates/wasm-mutate/src/lib.rs:209-240]()

---

# Page: Component and WIT Generation

# Component and WIT Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/wasm-compose/Cargo.toml](crates/wasm-compose/Cargo.toml)
- [crates/wasm-compose/src/encoding.rs](crates/wasm-compose/src/encoding.rs)
- [crates/wasm-encoder/Cargo.toml](crates/wasm-encoder/Cargo.toml)
- [crates/wasm-encoder/src/component/types.rs](crates/wasm-encoder/src/component/types.rs)
- [crates/wasm-metadata/Cargo.toml](crates/wasm-metadata/Cargo.toml)
- [crates/wasm-mutate/Cargo.toml](crates/wasm-mutate/Cargo.toml)
- [crates/wasm-shrink/Cargo.toml](crates/wasm-shrink/Cargo.toml)
- [crates/wasm-smith/Cargo.toml](crates/wasm-smith/Cargo.toml)
- [crates/wasm-smith/src/component.rs](crates/wasm-smith/src/component.rs)
- [crates/wasm-smith/src/component/encode.rs](crates/wasm-smith/src/component/encode.rs)
- [crates/wasmparser/Cargo.toml](crates/wasmparser/Cargo.toml)
- [crates/wasmparser/src/readers/component/types.rs](crates/wasmparser/src/readers/component/types.rs)
- [crates/wasmparser/src/validator/component_types.rs](crates/wasmparser/src/validator/component_types.rs)
- [crates/wasmprinter/Cargo.toml](crates/wasmprinter/Cargo.toml)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wast/src/component/types.rs](crates/wast/src/component/types.rs)
- [crates/wat/Cargo.toml](crates/wat/Cargo.toml)
- [crates/wit-component/Cargo.toml](crates/wit-component/Cargo.toml)
- [crates/wit-component/src/encoding/types.rs](crates/wit-component/src/encoding/types.rs)

</details>



This page documents the component and WebAssembly Interface Types (WIT) generation capabilities within the wasm-tools testing ecosystem. These generators produce valid WebAssembly components and WIT documents for testing purposes, ensuring comprehensive coverage of the component model specification.

For information about WebAssembly module generation (non-component), see [WebAssembly Module Generation](#4.1). For details about mutation testing on generated artifacts, see [Module Mutation and Peephole Optimization](#4.2).

## Component Generation Architecture

The component generation system in `wasm-smith` provides comprehensive support for creating arbitrary but valid WebAssembly components through a builder pattern architecture.

### Component Generation Flow

```mermaid
flowchart TB
    Config["Config<br/>(max_components, max_types, etc.)"]
    Unstructured["arbitrary::Unstructured<br/>(fuzzer input)"]
    
    subgraph "ComponentBuilder State"
        CB["ComponentBuilder"]
        TypesStack["types: Vec&lt;TypesScope&gt;<br/>(type scope stack)"]
        ComponentStack["components: Vec&lt;ComponentContext&gt;<br/>(component stack)"]
        CoreValTypes["core_valtypes: Vec&lt;ValType&gt;"]
        
        CB --> TypesStack
        CB --> ComponentStack
        CB --> CoreValTypes
    end
    
    subgraph "Section Generation Methods"
        BuildLoop["build(u) loop"]
        ArbCoreType["arbitrary_core_type_section()"]
        ArbType["arbitrary_type_section()"]
        ArbImport["arbitrary_import_section()"]
        ArbCanonical["arbitrary_canonical_section()"]
        ArbCoreModule["arbitrary_core_module_section()"]
        ArbComponent["arbitrary_component_section()"]
        Finish["finish_component()"]
        
        BuildLoop --> ArbCoreType
        BuildLoop --> ArbType
        BuildLoop --> ArbImport
        BuildLoop --> ArbCanonical
        BuildLoop --> ArbCoreModule
        BuildLoop --> ArbComponent
        BuildLoop --> Finish
    end
    
    subgraph "Output"
        ComponentStruct["Component struct<br/>(sections: Vec&lt;Section&gt;)"]
        Encode["Component::to_bytes()"]
        Binary["Vec&lt;u8&gt;"]
        
        ComponentStruct --> Encode
        Encode --> Binary
    end
    
    Config --> CB
    Unstructured --> BuildLoop
    CB --> BuildLoop
    Finish --> ComponentStruct
```

**Component Generation Flow Diagram** - Shows how `ComponentBuilder::build()` orchestrates section generation using fuzzer input and configuration.

Sources: [crates/wasm-smith/src/component.rs:354-423](), [crates/wasm-smith/src/component.rs:369-422](), [crates/wasm-smith/src/component/encode.rs:8-21]()

### Component Builder Structure

The `ComponentBuilder` maintains a hierarchical structure for managing component generation state:

```mermaid
classDiagram
    class ComponentBuilder {
        +config: Config
        +core_valtypes: Vec~ValType~
        +types: Vec~TypesScope~
        +components: Vec~ComponentContext~
        +fill_minimums: bool
        +total_components: usize
        +total_modules: usize
        +build(u: Unstructured) Component
        +arbitrary_type_section() Step
        +arbitrary_core_type_section() Step
        +arbitrary_import_section() Step
        +arbitrary_canonical_section() Step
        +arbitrary_core_module_section() Step
        +arbitrary_component_section() Step
        +finish_component() Step
        +push_type(ty: Type) u32
        +push_core_type(ty: CoreType) u32
    }
    
    class TypesScope {
        +core_types: Vec~CoreType~
        +core_func_types: Vec~u32~
        +module_types: Vec~u32~
        +types: Vec~Type~
        +defined_types: Vec~u32~
        +func_types: Vec~u32~
        +component_types: Vec~u32~
        +instance_types: Vec~u32~
        +func_type_to_indices: HashMap
        +push(ty: Type) u32
        +push_core(ty: CoreType) u32
        +get(index: u32) Type
        +get_func(index: u32) FuncType
    }
    
    class ComponentContext {
        +component: Component
        +num_imports: usize
        +import_names: HashSet~String~
        +funcs: Vec~ComponentOrCoreFuncType~
        +component_funcs: Vec~u32~
        +scalar_component_funcs: Vec~u32~
        +core_funcs: Vec~u32~
        +components: Vec~(usize, usize)~
        +modules: Vec~(usize, usize)~
        +instances: Vec~ComponentOrCoreInstanceType~
        +values: Vec~ComponentValType~
        +num_modules() usize
        +num_funcs() usize
    }
    
    class Component {
        +sections: Vec~Section~
        +to_bytes() Vec~u8~
        +empty() Component
    }
    
    ComponentBuilder --> TypesScope : manages stack
    ComponentBuilder --> ComponentContext : manages stack
    ComponentContext --> Component : contains
    TypesScope --> ComponentContext : provides types
```

**Component Builder Class Diagram** - The `ComponentBuilder` uses stacks of `TypesScope` and `ComponentContext` to handle nested components. Each scope maintains separate index spaces for different type categories.

Sources: [crates/wasm-smith/src/component.rs:47-84](), [crates/wasm-smith/src/component.rs:224-287](), [crates/wasm-smith/src/component.rs:116-222](), [crates/wasm-smith/src/component.rs:32-36]()

The `ComponentBuilder` uses a stack-based approach where:
- Each nested component pushes a new `TypesScope` and `ComponentContext`
- Type indices are tracked separately for core types vs. component types
- The `func_type_to_indices` map enables deduplication of function types
- Section generation methods use `arbitrary_loop` to generate multiple items within configured bounds

## WIT Generation Architecture

The WIT generation system in `wit-smith` creates arbitrary WIT (WebAssembly Interface Types) packages and documents for testing the WIT toolchain. Generated WIT is used to validate `wit-parser`, `wit-component`, and related tools.

### WIT Generation Flow

```mermaid
flowchart TB
    Config["Config"]
    Unstructured["arbitrary::Unstructured"]
    
    subgraph "Generator State"
        Gen["Generator"]
        Packages["packages: Packages"]
        NextInterfaceID["next_interface_id: u32"]
    end
    
    subgraph "Package Generation"
        GenPkg["gen_package()"]
        GenInterfaceMethod["gen_interface()"]
        GenWorldMethod["gen_world()"]
        GenUseMethod["gen_use()"]
        GenTypeMethod["gen_type()"]
    end
    
    subgraph "InterfaceGenerator"
        IGen["InterfaceGenerator"]
        GenType["gen_type() -> Type"]
        GenFunc["gen_function() -> String"]
        GenInterface["gen_interface() -> String"]
        GenWorld["gen_world() -> String"]
    end
    
    subgraph "Output"
        WITPkgs["Vec&lt;wit_parser::Package&gt;"]
        Resolve["wit_parser::Resolve"]
        Binary["Vec&lt;u8&gt; (WIT binary)"]
    end
    
    Config --> Gen
    Unstructured --> GenPkg
    Gen --> Packages
    Gen --> NextInterfaceID
    Gen --> GenPkg
    
    GenPkg --> IGen
    GenPkg --> GenInterfaceMethod
    GenPkg --> GenWorldMethod
    GenPkg --> GenUseMethod
    
    IGen --> GenType
    IGen --> GenFunc
    IGen --> GenInterface
    IGen --> GenWorld
    
    Gen --> WITPkgs
    WITPkgs --> Resolve
    Resolve --> Binary
```

**WIT Generation Flow Diagram** - The `Generator` creates WIT packages by instantiating `InterfaceGenerator` instances which build up WIT source text incrementally.

Sources: Inferred from Cargo.toml dependencies and architecture overview

### WIT Package Structure Generation

The `wit-smith` generator creates comprehensive WIT packages with interfaces, worlds, and type definitions:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Generator` | Main orchestrator | `generate()`, `gen_package()`, `gen_interface()`, `gen_world()` |
| `Packages` | Tracks generated packages | Maintains indices of packages with interfaces/worlds |
| `InterfaceGenerator` | Builds WIT text | `gen_type()`, `gen_function()`, `gen_interface()`, `gen_world()` |
| `Config` | Controls generation bounds | `max_packages`, `max_files_per_package`, `max_pkg_items` |

The generation process follows these steps:

1. **Package Creation**: `Generator::gen_package()` creates a new WIT package with a unique name
2. **Interface Generation**: `InterfaceGenerator::gen_interface()` creates interface definitions with types and functions
3. **World Generation**: `InterfaceGenerator::gen_world()` creates worlds that import/export interfaces
4. **Type Generation**: Generates WIT types (records, variants, lists, etc.) recursively within bounds
5. **Use Generation**: Creates `use` statements to reference types from other interfaces

The generator maintains state to ensure:
- All generated names are unique within their scope
- Cross-package references are valid
- Type recursion depth stays within bounds
- Generated WIT can be successfully parsed by `wit-parser`

Sources: Inferred from crate dependencies in [Cargo.toml:159]() and [crates/wit-smith/Cargo.toml]()

## Type Generation Strategies

Component and WIT generators use sophisticated strategies to generate type definitions that cover the specification space:

### Component Type Generation

The `ComponentBuilder::arbitrary_type()` method generates component types by recursively constructing type definitions:

```mermaid
flowchart TD
    ArbType["arbitrary_type(u, type_fuel)"]
    
    DecFuel["Decrement type_fuel"]
    CheckFuel{"type_fuel == 0?"}
    
    Defined["Type::Defined<br/>(arbitrary_defined_type)"]
    Func["Type::Func<br/>(arbitrary_func_type)"]
    Component["Type::Component<br/>(arbitrary_component_type)"]
    Instance["Type::Instance<br/>(arbitrary_instance_type)"]
    
    ArbType --> DecFuel
    DecFuel --> CheckFuel
    CheckFuel -->|Yes| Defined
    CheckFuel -->|No| Choose["u.int_in_range(0..=3)"]
    
    Choose -->|0| Defined
    Choose -->|1| Func
    Choose -->|2| Component
    Choose -->|3| Instance
    
    Defined --> PushType["push_type(Rc::new(ty))"]
    Func --> PushType
    Component --> PushType
    Instance --> PushType
```

**Component Type Generation Decision Tree** - Uses `type_fuel` to limit recursion depth and randomly selects between defined types, function types, component types, and instance types.

Sources: [crates/wasm-smith/src/component.rs:659-675]()

### WIT Type Generation

WIT type generation creates component value types including primitive types, records, variants, lists, and handles:

| WIT Type Category | Examples | Generation Strategy |
|-------------------|----------|---------------------|
| Primitive | `bool`, `u32`, `string` | Direct selection from available primitives |
| Container | `list<T>`, `option<T>`, `result<T, E>` | Recursive type generation with depth limit |
| Aggregate | `record`, `variant`, `enum`, `flags` | Generate fields/cases within item limits |
| Handle | `own<resource>`, `borrow<resource>` | Reference previously defined resources |
| Async | `future<T>`, `stream<T>` | Optional payload type generation |

WIT generators ensure that:
- Type references are valid within the package/interface scope
- Recursive types are properly bounded to avoid infinite expansion  
- Resource handles reference existing resource definitions
- Generated types are compatible with canonical ABI requirements

Sources: Inferred from component model specification and [crates/wit-component/Cargo.toml:1-62]()

## Integration with Testing Infrastructure

Both component and WIT generation integrate with the broader wasm-tools testing ecosystem through standardized interfaces:

### Fuzzing Integration

```mermaid
flowchart LR
    subgraph "Fuzz Input"
        FuzzBytes["&[u8]<br/>(libfuzzer input)"]
        Unstructured["arbitrary::Unstructured"]
    end
    
    subgraph "Generation"
        ComponentNew["Component::new(config, u)"]
        ComponentArbitrary["Component::arbitrary(u)"]
        WITSmith["wit_smith::smith(config, u)"]
    end
    
    subgraph "Validation"
        WasmParser["wasmparser::Validator::validate_all()"]
        WITParser["wit_parser::Resolve::push()"]
        WITComponent["wit_component::decode()"]
    end
    
    subgraph "Roundtrip"
        Print["wasmprinter::print()"]
        Encode["wit_component::encode()"]
        ReValidate["Validate again"]
    end
    
    FuzzBytes --> Unstructured
    Unstructured --> ComponentNew
    Unstructured --> ComponentArbitrary
    Unstructured --> WITSmith
    
    ComponentNew --> WasmParser
    WITSmith --> WITParser
    WITSmith --> WITComponent
    
    WasmParser --> Print
    WITComponent --> Encode
    Print --> ReValidate
    Encode --> ReValidate
```

**Fuzzing Integration Diagram** - Shows how generated components and WIT flow through validation and roundtrip testing.

Sources: [Cargo.toml:183-187](), [Cargo.toml:216-217](), [crates/wasm-smith/Cargo.toml:25-51]()

### Configuration Management

Both generators use comprehensive configuration structures to control generation parameters:

| Component Generation Config | WIT Generation Config |
|---|---|
| `max_components` - Total nested components | `max_packages` - Total packages to generate |
| `max_modules` - Total core modules | `max_files_per_package` - Files per package |
| `max_types` - Type definitions per scope | `max_pkg_items` - Items (types, interfaces) per package |
| `max_funcs` - Function definitions | `max_interface_items` - Items per interface |
| `max_imports`, `max_exports` - Import/export counts | `max_world_items` - Imports/exports per world |
| `max_instances`, `max_values` - Instance/value counts | Type depth and recursion limits |
| `min_components`, `min_types`, `min_funcs` - Minimum counts to ensure coverage | Feature enablement flags |
| `max_nesting_depth` - Component nesting level | - |
| `max_type_size` - Type recursion fuel | - |

The configuration ensures generated artifacts stay within reasonable bounds while providing comprehensive coverage of the respective specifications. The `fill_minimums` flag in `ComponentBuilder` ensures that minimum configured counts are met before finishing component generation.

Sources: [crates/wasm-smith/src/component.rs:47-84](), [crates/wasm-smith/src/component.rs:425-439]()

## Encoding and Output Generation

### Component Encoding Process

Generated components follow a structured encoding pipeline:

```mermaid
sequenceDiagram
    participant CB as ComponentBuilder
    participant CS as Component
    participant Enc as wasm_encoder::Component
    participant Bytes as Vec<u8>
    
    CB->>CS: build() creates Component
    CS->>CS: sections: Vec<Section>
    CS->>Enc: encoded()
    
    loop For each section
        Enc->>Enc: section.encode()
    end
    
    Enc->>Bytes: finish() -> binary output
```

Sources: [crates/wasm-smith/src/component/encode.rs:14-20](), [crates/wasm-smith/src/component/encode.rs:23-52]()

### WIT Binary Encoding

WIT documents are encoded through the `wit-component` infrastructure:

```mermaid
sequenceDiagram
    participant Gen as Generator
    participant Pkgs as Vec<Package>
    participant Res as wit_parser::Resolve
    participant Enc as wit_component::encode
    participant Bin as Vec<u8>
    
    Gen->>Pkgs: generate() creates packages
    Pkgs->>Res: resolve.push_group()
    
    loop For each package
        Res->>Res: validate and merge
    end
    
    Res->>Enc: wit_component::encode()
    Enc->>Bin: binary WIT document
```

Sources: [crates/wit-smith/src/lib.rs:19-46]()

The encoded output serves multiple purposes:
- **Fuzzing Input**: Generated artifacts become inputs for other fuzz targets
- **Validation Testing**: Ensures parsers handle all valid component model constructs  
- **Roundtrip Testing**: Verifies encode/decode cycles preserve semantic meaning
- **Regression Testing**: Captures edge cases for future test suites

Both generation systems are designed to produce maximal coverage of their respective specifications while maintaining validity constraints, making them essential components of the wasm-tools quality assurance infrastructure.

---

# Page: CI/CD and Release Infrastructure

# CI/CD and Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/publish-release/action.yml](.github/actions/publish-release/action.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/playground.yml](.github/workflows/playground.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release-process.yml](.github/workflows/release-process.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ci/print-current-version.sh](ci/print-current-version.sh)
- [ci/publish.rs](ci/publish.rs)
- [playground/.gitignore](playground/.gitignore)
- [playground/README.md](playground/README.md)
- [playground/component/.gitignore](playground/component/.gitignore)
- [playground/component/Cargo.toml](playground/component/Cargo.toml)
- [playground/component/src/lib.rs](playground/component/src/lib.rs)
- [playground/component/wit/world.wit](playground/component/wit/world.wit)
- [playground/package-lock.json](playground/package-lock.json)
- [playground/package.json](playground/package.json)
- [playground/pages/parse.html](playground/pages/parse.html)
- [playground/pages/print.html](playground/pages/print.html)

</details>



This document covers the continuous integration (CI) pipeline, release automation, artifact management, and deployment infrastructure for the wasm-tools repository. The system orchestrates comprehensive testing across multiple platforms, automates version bumping and crate publication, manages pre-built binary artifacts, and deploys the playground to GitHub Pages.

For information about the specific testing and generation tools that are executed within this infrastructure, see [Module Generation (wasm-smith)](#4.1), [Module Mutation (wasm-mutate)](#4.2), and [Component and WIT Generation](#4.3).

## CI Pipeline Architecture

The CI pipeline is defined in `.github/workflows/main.yml` and executes on pull requests, merge queue events, and pushes to release branches. It produces pre-built binaries for 9 platforms and runs comprehensive validation checks.

### Main CI Workflow Overview

**Workflow: `main.yml` (CI)**

```mermaid
graph TB
    subgraph "Triggers"
        PR["pull_request"]
        MG["merge_group"]
        PUSHREL["push to release-*"]
    end
    
    subgraph "Build Job Matrix (9 platforms)"
        BUILD["build job"]
        X64LINUX["x86_64-linux"]
        X64MUSL["x86_64-musl"]
        AARCH64LINUX["aarch64-linux"]
        AARCH64MUSL["aarch64-musl"]
        X64MAC["x86_64-macos"]
        AARCH64MAC["aarch64-macos"]
        X64WIN["x86_64-windows"]
        AARCH64WIN["aarch64-windows"]
        WASM32["wasm32-wasip1"]
    end
    
    subgraph "Artifact Generation"
        BUILDSCRIPT["ci/build-release-artifacts.sh"]
        TARBALLSCRIPT["ci/build-tarballs.sh"]
        ARTIFACTS["bins-$platform artifacts"]
    end
    
    subgraph "Test Jobs"
        TEST["test (stable/beta/nightly/msrv)"]
        TESTEXTRA["test_extra_features"]
        TESTCAPI["test_capi"]
        TESTBTREE["test-prefer-btree-collections"]
        TESTDL["testdl"]
        WASMTEST["wasm (wasm32-wasip1)"]
    end
    
    subgraph "Quality Gates"
        RUSTFMT["rustfmt"]
        CLIPPY["clippy"]
        FUZZ["fuzz (build only)"]
        CHECK["check (~60 feature combos)"]
        DOC["doc"]
        GENFILES["generated_files_up_to_date"]
    end
    
    subgraph "Publication Validation"
        VERIFYPUB["verify-publish"]
        PUBLISHRS["ci/publish.rs verify"]
    end
    
    subgraph "Status Aggregation"
        CISTATUS["ci-status join node"]
    end
    
    PR --> BUILD
    MG --> BUILD
    PUSHREL --> BUILD
    
    BUILD --> X64LINUX
    BUILD --> X64MUSL
    BUILD --> AARCH64LINUX
    BUILD --> AARCH64MUSL
    BUILD --> X64MAC
    BUILD --> AARCH64MAC
    BUILD --> X64WIN
    BUILD --> AARCH64WIN
    BUILD --> WASM32
    
    X64LINUX --> BUILDSCRIPT
    BUILDSCRIPT --> TARBALLSCRIPT
    TARBALLSCRIPT --> ARTIFACTS
    
    TEST --> CISTATUS
    TESTEXTRA --> CISTATUS
    TESTCAPI --> CISTATUS
    TESTBTREE --> CISTATUS
    TESTDL --> CISTATUS
    WASMTEST --> CISTATUS
    RUSTFMT --> CISTATUS
    CLIPPY --> CISTATUS
    FUZZ --> CISTATUS
    CHECK --> CISTATUS
    DOC --> CISTATUS
    GENFILES --> CISTATUS
    VERIFYPUB --> CISTATUS
    ARTIFACTS --> CISTATUS
```

**Sources:** [.github/workflows/main.yml:1-404]()

### Build Matrix Configuration

The `build` job in `main.yml` constructs binaries for 9 target platforms using a matrix strategy:

| Build Name | OS Runner | Target Triple | Containerization | Notes |
|------------|-----------|---------------|------------------|-------|
| x86_64-linux | ubuntu-latest | x86_64-unknown-linux-gnu | Docker (x86_64-linux) | Standard Linux build |
| x86_64-musl | ubuntu-latest | x86_64-unknown-linux-musl | Docker (x86_64-musl) | Static linking for Linux |
| aarch64-linux | ubuntu-latest | aarch64-unknown-linux-gnu | Docker (aarch64-linux) | ARM64 Linux cross-compile |
| aarch64-musl | ubuntu-latest | aarch64-unknown-linux-musl | Docker (aarch64-musl) | ARM64 static linking |
| x86_64-macos | macos-latest | x86_64-apple-darwin | Native | MACOSX_DEPLOYMENT_TARGET=10.12 |
| aarch64-macos | macos-latest | aarch64-apple-darwin | Native | Apple Silicon cross-compile |
| x86_64-windows | windows-latest | x86_64-pc-windows-msvc | Native | Static CRT linking |
| aarch64-windows | windows-11-arm | aarch64-pc-windows-msvc | Native | ARM64 Windows |
| wasm32-wasip1 | ubuntu-latest | wasm32-wasip1 | Native | WebAssembly binary |

Each build job executes:
1. `ci/build-release-artifacts.sh` - Compiles release binaries
2. `ci/build-tarballs.sh` - Packages into `.tar.gz` archives
3. Uploads artifacts with naming pattern `bins-$BUILD_NAME`

**Sources:** [.github/workflows/main.yml:24-91]()

### Test Matrix Strategy

The `test` job executes `cargo test --locked --all` across multiple Rust toolchains and platforms:

| Rust Version | OS | Special Configuration | Purpose |
|--------------|----|-----------------------|---------|
| stable | ubuntu-latest | Standard | Primary validation |
| stable | macos-latest | Standard | macOS compatibility |
| stable | windows-latest | Standard | Windows compatibility |
| beta | ubuntu-latest | Standard | Beta regression testing |
| nightly-2026-01-20 | ubuntu-latest | Standard | Future compatibility |
| msrv | ubuntu-latest | Excludes: fuzz-stats, wit-component, wasm-mutate-stats, wit-dylib, wit-dylib-ffi, test-programs | MSRV validation (excludes wasmtime-dependent crates) |
| nightly-2025-07-16 | ubuntu-latest | Standard | OSS-Fuzz compatibility |
| stable | ubuntu-latest | `RUST_BACKTRACE=1` | Error message stability |
| stable | ubuntu-latest | `RUSTFLAGS=--cfg=debug_check_try_op`, `-F wasmparser/try-op` | Try-op feature testing |

**Sources:** [.github/workflows/main.yml:103-150]()

## Release Automation

The release process is fully automated using a two-phase approach: a manual trigger that creates a version bump PR, followed by automatic publication when that PR is merged to `main`.

### Release Process Workflow

**Workflow: `release-process.yml` (Manual Trigger)**

This workflow is manually triggered via the GitHub Actions UI to initiate a release:

```mermaid
graph TB
    subgraph "Manual Trigger"
        DISPATCH["workflow_dispatch"]
        INPUT["action: 'bump' or 'bump-patch'"]
    end
    
    subgraph "Version Bump Steps"
        CHECKOUT["actions/checkout@v6"]
        RUSTC["rustc ci/publish.rs"]
        GITCONFIG["git config (bot identity)"]
        PUBLISHBUMP["./publish bump|bump-patch"]
    end
    
    subgraph "Cargo.toml Updates"
        READCRATE["read_crate() parses manifests"]
        BUMPVERSION["bump_version() updates versions"]
        CARGOFETCH["cargo fetch (update lock)"]
    end
    
    subgraph "PR Creation"
        PRINTVERSION["ci/print-current-version.sh"]
        COMMIT["git commit with [automatically-tag-and-release-this-commit]"]
        PUSHBRANCH["git push to ci/release-VERSION"]
        GHPR["gh pr create"]
    end
    
    DISPATCH --> INPUT
    INPUT --> CHECKOUT
    CHECKOUT --> RUSTC
    RUSTC --> GITCONFIG
    GITCONFIG --> PUBLISHBUMP
    
    PUBLISHBUMP --> READCRATE
    READCRATE --> BUMPVERSION
    BUMPVERSION --> CARGOFETCH
    
    CARGOFETCH --> PRINTVERSION
    PRINTVERSION --> COMMIT
    COMMIT --> PUSHBRANCH
    PUSHBRANCH --> GHPR
```

The `ci/publish.rs` script implements the version bumping logic:
- **`read_crate()`**: Parses `Cargo.toml` files to extract name, version, and publish flag
- **`bump_version()`**: Updates version numbers and dependency references
- **`bump()`**: Implements semver bumping logic (major, minor, or patch)
- **`API_STABLE_CRATES`**: List of crates (`["wasm-tools", "wat"]`) that do minor bumps instead of major
- **`CRATES_TO_PUBLISH`**: Topologically sorted list of 18 crates to publish

**Sources:** [.github/workflows/release-process.yml:1-75](), [ci/publish.rs:1-474]()

### Publication Workflow

**Workflow: `publish.yml` (Automatic on Merge)**

When a version bump PR is merged to `main`, this workflow detects the special commit marker and triggers publication:

```mermaid
graph TB
    subgraph "Trigger"
        PUSHMAIN["push to main"]
        CISTATUS["ci-status success"]
    end
    
    subgraph "Tag Detection"
        CHECKLOG["git log for 'automatically-tag-and-release-this-commit'"]
        PRINTVERSION["ci/print-current-version.sh"]
        PUSHTAG["POST /repos/.../git/refs (create tag)"]
    end
    
    subgraph "Artifact Download"
        GHAPI["gh api /repos/.../actions/workflows/main.yml/runs"]
        FINDRUN["Find run with matching commit SHA"]
        GHDOWNLOAD["gh run download (all bins-* artifacts)"]
        MOVEDIST["mv bins-*/* dist/"]
    end
    
    subgraph "GitHub Release"
        GHRELEASE["gh release create v$VERSION"]
        RELEASENOTES["--generate-notes"]
        UPLOADASSETS["Upload dist/* as release assets"]
    end
    
    subgraph "Build Provenance"
        ATTEST["actions/attest-build-provenance@v3"]
        SUBJECTPATH["subject-path: 'dist/*'"]
    end
    
    subgraph "Crates.io Publication"
        CRATESAUTH["rust-lang/crates-io-auth-action@v1"]
        PUBLISHRS["rustc ci/publish.rs"]
        PUBLISHCMD["./publish publish"]
        CRATESIO["Upload to crates.io"]
    end
    
    PUSHMAIN --> CHECKLOG
    CISTATUS --> CHECKLOG
    CHECKLOG --> PRINTVERSION
    PRINTVERSION --> PUSHTAG
    
    PUSHMAIN --> GHAPI
    GHAPI --> FINDRUN
    FINDRUN --> GHDOWNLOAD
    GHDOWNLOAD --> MOVEDIST
    
    PUSHTAG --> GHRELEASE
    GHRELEASE --> RELEASENOTES
    RELEASENOTES --> UPLOADASSETS
    
    UPLOADASSETS --> ATTEST
    ATTEST --> SUBJECTPATH
    
    PUSHTAG --> CRATESAUTH
    CRATESAUTH --> PUBLISHRS
    PUBLISHRS --> PUBLISHCMD
    PUBLISHCMD --> CRATESIO
```

**Sources:** [.github/workflows/publish.yml:1-31](), [.github/actions/publish-release/action.yml:1-90]()

### Publication Script Implementation

The `ci/publish.rs` script handles crate publication with retry logic:

**Key Functions:**
- **`publish(krate: &Crate)`**: Publishes a single crate to crates.io
  - Checks if version already exists via `curl https://crates.io/api/v1/crates/{name}`
  - Runs `cargo publish --no-verify` from crate directory
  - Returns `true` if successful, `false` to retry
- **Retry Loop**: The `"publish"` command runs up to 10 iterations, retrying failed crates after 40-second delays to handle rate limiting and index propagation
- **`verify(crates: &[Crate])`**: Validates publishability without actually publishing
  - Runs `cargo vendor` to create local registry
  - Runs `cargo package` for each crate
  - Extracts `.crate` files into `vendor/` directory
  - Verifies crate ownership on crates.io (must be exclusively owned by `wasmtime-publish` user)

**Sources:** [ci/publish.rs:1-474]()

## Artifact Management

Pre-built binaries are generated, stored, and distributed through GitHub Actions artifacts and releases.

### Artifact Build Process

Each platform build follows this flow:

```mermaid
graph LR
    subgraph "Build Scripts"
        BUILDRELEASE["ci/build-release-artifacts.sh"]
        BUILDTARBALLS["ci/build-tarballs.sh"]
    end
    
    subgraph "Compilation"
        CARGOBUILD["cargo build --release --target $CARGO_BUILD_TARGET"]
        TARGETDIR["target/$CARGO_BUILD_TARGET/release/"]
    end
    
    subgraph "Packaging"
        MKDIR["mkdir -p dist"]
        TAREXE["tar czf wasm-tools-$VERSION-$BUILD.tar.gz"]
        COPYBINS["cp binaries to dist/"]
    end
    
    subgraph "Upload"
        GHARTIFACT["actions/upload-artifact@v4"]
        ARTIFACTNAME["name: bins-$BUILD"]
        ARTIFACTPATH["path: dist"]
    end
    
    BUILDRELEASE --> CARGOBUILD
    CARGOBUILD --> TARGETDIR
    TARGETDIR --> BUILDTARBALLS
    BUILDTARBALLS --> MKDIR
    MKDIR --> TAREXE
    TAREXE --> COPYBINS
    COPYBINS --> GHARTIFACT
    GHARTIFACT --> ARTIFACTNAME
    ARTIFACTNAME --> ARTIFACTPATH
```

Artifacts are stored temporarily in GitHub Actions (90-day retention) and permanently in GitHub Releases.

**Sources:** [.github/workflows/main.yml:79-91]()

### Artifact Naming Convention

| Artifact Pattern | Contents | Usage |
|------------------|----------|-------|
| `bins-x86_64-linux` | x86_64 Linux GNU binaries + tarball | CI artifact |
| `bins-x86_64-musl` | x86_64 Linux musl binaries + tarball | CI artifact |
| `bins-aarch64-macos` | ARM64 macOS binaries + tarball | CI artifact |
| `wasm-tools-$VERSION-x86_64-linux.tar.gz` | Tarball with binaries | Release asset |

### Artifact Lifecycle

```mermaid
graph TB
    subgraph "CI Phase"
        MAINYML["main.yml: build job"]
        UPLOAD["Upload bins-* to Actions"]
        GHACTIONS["GitHub Actions Storage (90 days)"]
    end
    
    subgraph "Release Phase"
        PUBLISHYML["publish.yml: create_tag job"]
        DOWNLOADAPI["gh run download (via API)"]
        CONSOLIDATE["Consolidate into dist/"]
        GHRELEASE2["gh release create"]
        RELEASEASSETS["Permanent Release Assets"]
    end
    
    subgraph "Release Branch Flow"
        RELEASEBRANCH["push to release-*"]
        TRIGGERCI["Triggers main.yml"]
        MAYBETAG["maybe-trigger-tag job"]
        PUBLISHACTION["publish-release action"]
    end
    
    MAINYML --> UPLOAD
    UPLOAD --> GHACTIONS
    
    PUBLISHYML --> DOWNLOADAPI
    GHACTIONS --> DOWNLOADAPI
    DOWNLOADAPI --> CONSOLIDATE
    CONSOLIDATE --> GHRELEASE2
    GHRELEASE2 --> RELEASEASSETS
    
    RELEASEBRANCH --> TRIGGERCI
    TRIGGERCI --> MAYBETAG
    MAYBETAG --> PUBLISHACTION
    PUBLISHACTION --> PUBLISHYML
```

**Sources:** [.github/workflows/main.yml:407-423](), [.github/actions/publish-release/action.yml:40-73]()

## Playground Deployment

The playground provides online interfaces for `wasm-tools parse` and `wasm-tools print` at https://bytecodealliance.github.io/wasm-tools/.

### Playground Build Architecture

**Workflow: `playground.yml`**

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSHMAIN2["push to main"]
        PR2["pull_request"]
        MG2["merge_group"]
    end
    
    subgraph "Build Job"
        SETUPNODE["actions/setup-node@v4 (node 20)"]
        INSTALLRUST2["install-rust action"]
        CARGOBINSTALL["cargo-binstall"]
        CARGOCOMPONENT["cargo-component@0.20.0"]
        RUSTFMT["rustup component add rustfmt"]
        WASIP1TARGET["rustup target add wasm32-wasip1"]
    end
    
    subgraph "Component Compilation"
        NPMCI["npm ci (install deps)"]
        NPMBUILD["npm run build"]
        COMPONENTBUILD["cargo component build --release --target wasm32-wasip1"]
        JCOTRANSPILE["jco transpile component.wasm"]
        ESBUILD["esbuild --bundle worker.ts/parse.ts/print.ts"]
        COPYFILES["cp pages/* component-built/*.wasm dist"]
    end
    
    subgraph "Deployment (main only)"
        CONFIGUREPAGES["actions/configure-pages@v5"]
        UPLOADPAGES["actions/upload-pages-artifact@v3"]
        DEPLOYPAGES["actions/deploy-pages@v4"]
        GHPAGES["GitHub Pages"]
    end
    
    PUSHMAIN2 --> SETUPNODE
    PR2 --> SETUPNODE
    MG2 --> SETUPNODE
    
    SETUPNODE --> INSTALLRUST2
    INSTALLRUST2 --> CARGOBINSTALL
    CARGOBINSTALL --> CARGOCOMPONENT
    CARGOCOMPONENT --> RUSTFMT
    RUSTFMT --> WASIP1TARGET
    
    WASIP1TARGET --> NPMCI
    NPMCI --> NPMBUILD
    NPMBUILD --> COMPONENTBUILD
    COMPONENTBUILD --> JCOTRANSPILE
    JCOTRANSPILE --> ESBUILD
    ESBUILD --> COPYFILES
    
    PUSHMAIN2 --> CONFIGUREPAGES
    COPYFILES --> UPLOADPAGES
    UPLOADPAGES --> DEPLOYPAGES
    DEPLOYPAGES --> GHPAGES
```

**Sources:** [.github/workflows/playground.yml:1-61]()

### Component Build Pipeline

The playground uses WebAssembly components with JavaScript bindings:

**Code Entities:**
- **`playground/component/src/lib.rs`**: Exports `parse()` and `print()` functions via `wit-bindgen`
- **`playground/component/wit/world.wit`**: Defines `wasm-tools` world with `parse` and `print` exports
- **`playground/package.json`**: Defines build script chain
  - `build-component`: `cargo component build --release --target wasm32-wasip1`
  - `transpile`: `jco transpile component.wasm --out-dir component-built`
  - `bundle`: `esbuild --bundle src/worker.ts --outdir=dist`
- **`playground/src/worker.ts`**: Web worker that imports transpiled component bindings

The `jco` (JavaScript Component Tools) transpiler converts the WebAssembly component into JavaScript modules with TypeScript types.

**Sources:** [playground/component/src/lib.rs:1-64](), [playground/component/wit/world.wit:1-17](), [playground/package.json:1-17]()

## Quality Assurance Processes

### Feature Validation Matrix

The CI system performs extensive feature combination testing to ensure all feature flags work correctly in isolation and combination:

```mermaid
graph TB
    subgraph "Feature Validation Categories"
        MAINFEATURES["Main CLI Features"]
        PARSERFEATURES["Parser Features"]
        PRINTERFEATURES["Printer Features"]
        ENCODERFEATURES["Encoder Features"]
        SMITHFEATURES["Smith Features"]
        METADATAFEATURES["Metadata Features"]
    end
    
    subgraph "Main CLI Feature Tests"
        PRINT["--features print"]
        PARSE["--features parse"]
        VALIDATE["--features validate"]
        SMITH["--features smith"]
        SHRINK["--features shrink"]
        MUTATE["--features mutate"]
        DUMP["--features dump"]
        OBJDUMP["--features objdump"]
        STRIP["--features strip"]
        COMPOSE["--features compose"]
        DEMANGLE["--features demangle"]
        COMPONENT["--features component"]
        METADATA["--features metadata"]
        WITSMITH2["--features wit-smith"]
        ADDR2LINE["--features addr2line"]
        JSONWAST["--features json-from-wast"]
        COMPLETION["--features completion"]
        WAST["--features wast"]
    end
    
    subgraph "Cross-platform Testing"
        X8664NONE["x86_64-unknown-none target"]
        NODEFAULT["--no-default-features"]
        BTREECOLL["prefer-btree-collections"]
    end
    
    MAINFEATURES --> PRINT
    MAINFEATURES --> PARSE
    MAINFEATURES --> VALIDATE
    MAINFEATURES --> SMITH
    MAINFEATURES --> SHRINK
    MAINFEATURES --> MUTATE
    MAINFEATURES --> DUMP
    MAINFEATURES --> OBJDUMP
    MAINFEATURES --> STRIP
    MAINFEATURES --> COMPOSE
    MAINFEATURES --> DEMANGLE
    MAINFEATURES --> COMPONENT
    MAINFEATURES --> METADATA
    MAINFEATURES --> WITSMITH2
    MAINFEATURES --> ADDR2LINE
    MAINFEATURES --> JSONWAST
    MAINFEATURES --> COMPLETION
    MAINFEATURES --> WAST
    
    PARSERFEATURES --> X8664NONE
    PARSERFEATURES --> NODEFAULT
    PARSERFEATURES --> BTREECOLL
```

**Sources:** [.github/workflows/main.yml:215-287]()

### WebAssembly Target Testing

The CI includes comprehensive testing on WebAssembly itself using the `wasm32-wasip1` target:

```mermaid
graph LR
    subgraph "WASM Test Setup"
        WASMTARGET["rustup target add wasm32-wasip1"]
        WASMTIME_DL["Download wasmtime v10.0.1"]
        RUNNER_CONFIG["CARGO_TARGET_WASM32_WASIP1_RUNNER"]
        BUILD_TARGET["CARGO_BUILD_TARGET=wasm32-wasip1"]
    end
    
    subgraph "Test Exclusions"
        EXCLUDE_FUZZ["--exclude fuzz-stats"]
        EXCLUDE_TOOLS["--exclude wasm-tools-fuzz"]
        EXCLUDE_MUTATE["--exclude wasm-mutate-stats"]
        EXCLUDE_DL["--exclude dl"]
    end
    
    WASMTARGET --> WASMTIME_DL
    WASMTIME_DL --> RUNNER_CONFIG
    RUNNER_CONFIG --> BUILD_TARGET
    
    BUILD_TARGET --> EXCLUDE_FUZZ
    BUILD_TARGET --> EXCLUDE_TOOLS
    BUILD_TARGET --> EXCLUDE_MUTATE
    BUILD_TARGET --> EXCLUDE_DL
```

**Sources:** [.github/workflows/main.yml:165-187]()

### Generated Files Validation

The CI ensures all generated files remain synchronized with their sources:

```mermaid
graph LR
    subgraph "Generated File Validation Steps"
        CLEANSNAPSHOTS["rm -rf tests/snapshots"]
        GENSPEC["generate-spec-tests"]
        CLEANSTDERR["rm tests/cli/*.stderr"]
        BLESSTEST["BLESS=1 cargo test --test cli"]
        GITDIFF["git diff --exit-code"]
    end
    
    CLEANSNAPSHOTS --> GENSPEC
    GENSPEC --> CLEANSTDERR
    CLEANSTDERR --> BLESSTEST
    BLESSTEST --> GITDIFF
```

**Sources:** [.github/workflows/main.yml:290-303]()

## CI Status and Release Integration

### Status Aggregation

The CI uses a "join node" pattern to aggregate all job results and provide a single status indicator:

```mermaid
graph TB
    subgraph "Dependency Jobs"
        TEST2["test"]
        TESTDL2["testdl"]
        WASM2["wasm"]
        RUSTFMT2["rustfmt"]
        FUZZ2["fuzz"]
        CHECK2["check"]
        DOC2["doc"]
        BUILD2["build"]
        VERIFY2["verify-publish"]
        TESTCAPI2["test_capi"]
        TESTEXTRA2["test_extra_features"]
        TESTBTREE2["test-prefer-btree-collections"]
        CLIPPY2["clippy"]
        GENFILES2["generated_files_up_to_date"]
    end
    
    subgraph "Status Processing"
        CISTATUS["ci-status job"]
        SUCCESS["Successful test and build"]
        FAILURE["Failing test and build"]
        CANCEL["Report failure on cancellation"]
    end
    
    subgraph "Release Trigger"
        RELEASETRIGGER["maybe-trigger-tag"]
        RELEASEBRANCH["startsWith(github.ref, 'refs/heads/release-')"]
        PUBLISHACTION["publish-release action"]
    end
    
    TEST2 --> CISTATUS
    TESTDL2 --> CISTATUS
    WASM2 --> CISTATUS
    RUSTFMT2 --> CISTATUS
    FUZZ2 --> CISTATUS
    CHECK2 --> CISTATUS
    DOC2 --> CISTATUS
    BUILD2 --> CISTATUS
    VERIFY2 --> CISTATUS
    TESTCAPI2 --> CISTATUS
    TESTEXTRA2 --> CISTATUS
    TESTBTREE2 --> CISTATUS
    CLIPPY2 --> CISTATUS
    GENFILES2 --> CISTATUS
    
    CISTATUS --> SUCCESS
    CISTATUS --> FAILURE
    CISTATUS --> CANCEL
    
    SUCCESS --> RELEASETRIGGER
    RELEASETRIGGER --> RELEASEBRANCH
    RELEASEBRANCH --> PUBLISHACTION
```

**Sources:** [.github/workflows/main.yml:333-382]()

The CI and fuzzing infrastructure provides comprehensive quality assurance through multi-platform testing, extensive feature validation, property-based testing, and automated release processes. This infrastructure ensures that all changes to wasm-tools maintain compatibility across platforms and feature combinations while providing robust testing coverage through both traditional unit tests and advanced fuzzing techniques.

---

# Page: CLI Implementation Details

# CLI Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-Apache-2.0_WITH_LLVM-exception](LICENSE-Apache-2.0_WITH_LLVM-exception)
- [LICENSE-MIT](LICENSE-MIT)
- [ORG_CODE_OF_CONDUCT.md](ORG_CODE_OF_CONDUCT.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [crates/wit-component/README.md](crates/wit-component/README.md)
- [crates/wit-parser/README.md](crates/wit-parser/README.md)
- [src/bin/wasm-tools/main.rs](src/bin/wasm-tools/main.rs)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

This page documents the implementation details of the `wasm-tools` CLI layer, focusing on the shared infrastructure that enables consistent command-line interface patterns across all subcommands. The material covered includes the command registration system, standardized input/output handling, error formatting, and feature flag integration.

For details on specific shared I/O utilities like `InputOutput` and `OutputArg`, see [5.1](#5.1). For information about the feature flag system that controls which commands are compiled, see [5.2](#5.2).

**Sources:** [src/lib.rs:1-411](), [src/bin/wasm-tools/main.rs:1-156]()

---

## Command Registration Architecture

The CLI is built around a code-generation macro system that automatically creates a unified command-line interface from individual subcommand modules.

### The `subcommands!` Macro

The `subcommands!` macro in [src/bin/wasm-tools/main.rs:7-52]() generates the core CLI infrastructure. It takes a declarative list of subcommands and produces:

1. **Module imports** - Each subcommand is conditionally imported based on its feature flag
2. **WasmTools enum** - A unified enum containing all enabled subcommands
3. **Trait implementations** - Methods like `run()` and `general_opts()` that dispatch to the appropriate subcommand

```mermaid
graph TB
    subgraph "Macro Input"
        MACRODEF["subcommands! macro<br/>(parse, 'parse')<br/>(validate, 'validate')<br/>..."]
    end
    
    subgraph "Generated Code"
        MODS["Module Imports<br/>#[cfg(feature = 'parse')]<br/>mod parse;"]
        ENUM["WasmTools Enum<br/>parse(parse::Opts)<br/>validate(validate::Opts)"]
        IMPL["Implementations<br/>fn run(self)<br/>fn general_opts(&self)"]
    end
    
    MACRODEF --> MODS
    MACRODEF --> ENUM
    MACRODEF --> IMPL
    
    style MACRODEF fill:#f9f9f9
    style ENUM fill:#f9f9f9
```

**Diagram: Code generation flow from subcommands! macro to CLI implementation**

**Sources:** [src/bin/wasm-tools/main.rs:7-52]()

### Subcommand Declaration Pattern

Each subcommand is declared with:
- **Feature flag** - String literal matching the Cargo feature name (e.g., `"parse"`)
- **Optional attributes** - Command aliases or additional configuration
- **Optional cfg guards** - Platform-specific compilation conditions

Example from [src/bin/wasm-tools/main.rs:54-82]():

```
#[command(alias = "wat2wasm")]
(parse, "parse")

(shrink, "shrink" #[cfg(not(target_family = "wasm"))])

#[command(subcommand)]
(component, "component")
```

The `shrink` subcommand demonstrates platform-conditional compilation, excluded on WebAssembly targets because it requires process spawning.

**Sources:** [src/bin/wasm-tools/main.rs:54-82]()

### Main Entry Point and Dispatch

The `main()` function in [src/bin/wasm-tools/main.rs:87-110]() follows a standard pattern:

```mermaid
graph TB
    PARSE["Parser::parse()<br/>Parse CLI arguments"]
    INITLOG["GeneralOpts::init_logger()<br/>Initialize logging"]
    RUN["WasmTools::run()<br/>Execute subcommand"]
    SUCCESS["Return ExitCode::SUCCESS"]
    CHECKERR["Check error type"]
    EPIPE["EPIPE error?"]
    SILENT["Silent exit with FAILURE"]
    PRINT["print_error()<br/>Format and display error"]
    FAIL["Return ExitCode::FAILURE"]
    
    PARSE --> INITLOG
    INITLOG --> RUN
    RUN --> SUCCESS
    RUN --> CHECKERR
    CHECKERR --> EPIPE
    EPIPE -->|Yes| SILENT
    EPIPE -->|No| PRINT
    PRINT --> FAIL
    
    style RUN fill:#f9f9f9
    style PRINT fill:#f9f9f9
```

**Diagram: Main function execution flow with error handling**

**Sources:** [src/bin/wasm-tools/main.rs:87-110]()

---

## Standardized I/O Handling Pattern

All subcommands use a consistent pattern for handling input and output through the `InputOutput` struct and related types defined in [src/lib.rs]().

### Core I/O Structures

```mermaid
graph TB
    subgraph "Command Opts Struct"
        CMD["Command-specific Opts"]
        FLATTEN["#[clap(flatten)]<br/>io: InputOutput"]
    end
    
    subgraph "InputOutput Composition"
        IO["InputOutput"]
        INPUT["InputArg<br/>input: Option<PathBuf>"]
        OUTPUT["OutputArg<br/>output: Option<PathBuf>"]
        GENERAL["GeneralOpts<br/>verbose: u8<br/>color: ColorChoice"]
    end
    
    CMD --> FLATTEN
    FLATTEN --> IO
    IO --> INPUT
    IO --> OUTPUT
    IO --> GENERAL
    
    style IO fill:#f9f9f9
    style FLATTEN fill:#f9f9f9
```

**Diagram: Composition of I/O handling structures**

**Sources:** [src/lib.rs:16-63]()

### InputArg and Binary Reading

The `InputArg` struct [src/lib.rs:131-192]() handles input file reading with these key features:

- **Default stdin** - If no file is specified or input is `"-"`, reads from stdin
- **Automatic WAT parsing** - Accepts both binary `.wasm` and text `.wat` files
- **DWARF generation** - Optional generation of debugging information from WAT files

The `get_binary_wasm()` method [src/lib.rs:159-191]() uses the `wat::Parser` to handle text format conversion:

```mermaid
graph LR
    INPUT["InputArg::get_binary_wasm()"]
    CHECKDWARF["Check GenerateDwarfArg"]
    PARSER["wat::Parser::new()"]
    CONFIGDWARF["Configure DWARF generation"]
    CHECKPATH["Check input path"]
    FILE["parser.parse_file(path)"]
    STDIN["Read from stdin"]
    PARSEBYTES["parser.parse_bytes()"]
    RETURN["Return Vec<u8>"]
    
    INPUT --> CHECKDWARF
    CHECKDWARF --> PARSER
    PARSER --> CONFIGDWARF
    CONFIGDWARF --> CHECKPATH
    CHECKPATH -->|"Has path != '-'"| FILE
    CHECKPATH -->|"None or '-'"| STDIN
    FILE --> RETURN
    STDIN --> PARSEBYTES
    PARSEBYTES --> RETURN
    
    style INPUT fill:#f9f9f9
    style PARSER fill:#f9f9f9
```

**Diagram: InputArg binary reading flow with WAT parsing**

**Sources:** [src/lib.rs:159-192]()

### OutputArg and Format Handling

The `OutputArg` struct [src/lib.rs:194-357]() provides flexible output mechanisms:

- **Default stdout** - If no output path specified, writes to stdout
- **Terminal detection** - Prevents binary output to terminals without `-t` flag
- **Color support** - Configurable color output via `ColorChoice`

The `output()` method [src/lib.rs:277-318]() handles four output types through the `Output` enum:

| Output Type | Description | Handling |
|-------------|-------------|----------|
| `Output::Wat` | WebAssembly text format | Uses `wasmprinter::Config::print()` with color support |
| `Output::Wasm` | Binary WebAssembly | Direct byte writing, blocks terminal output |
| `Output::Json` | JSON representation | String writing |
| `Output::Wit` | WIT interface text | Uses `WitPrinter` to format component interfaces |

**Sources:** [src/lib.rs:194-357](), [src/lib.rs:205-217]()

### Color Configuration System

The `ColorChoice` type from `termcolor` is exposed through `GeneralOpts` [src/lib.rs:16-45]():

```mermaid
graph TB
    USER["User specifies --color"]
    DEFAULT["Default: 'auto'"]
    AUTO["ColorChoice::Auto"]
    CHECKTTY["Check if stdout.is_terminal()"]
    USETTY["Use terminal color"]
    NOCOLOR["ColorChoice::Never"]
    ALWAYS["ColorChoice::Always"]
    ALWAYSANSI["ColorChoice::AlwaysAnsi"]
    
    USER --> AUTO
    USER --> ALWAYS
    USER --> ALWAYSANSI
    USER --> NOCOLOR
    DEFAULT --> AUTO
    
    AUTO --> CHECKTTY
    CHECKTTY -->|"Is TTY"| USETTY
    CHECKTTY -->|"Not TTY"| NOCOLOR
    
    style AUTO fill:#f9f9f9
    style CHECKTTY fill:#f9f9f9
```

**Diagram: Color choice resolution flow**

The `output_writer()` method [src/lib.rs:337-356]() creates appropriate `WriteColor` implementations:
- **File output** - Uses `Ansi` or `NoColor` writer wrapped around `BufWriter`
- **Stdout output** - Uses `StandardStream` with terminal detection

**Sources:** [src/lib.rs:16-29](), [src/lib.rs:337-356]()

---

## Specialized Argument Types

Beyond basic I/O, the CLI layer provides specialized argument types for common patterns.

### AdaptersArg

The `AdaptersArg` struct [src/lib.rs:91-105]() handles adapter module specifications for component creation:

```
--adapt [NAME=]MODULE
```

The `parse_adapter()` function [src/lib.rs:85-89]() and `parse_optionally_name_file()` helper [src/lib.rs:65-83]() implement name inference:

- If `NAME=` is provided, uses that name
- Otherwise, derives name from filename (e.g., `wasi_snapshot_preview1.wasm` → `wasi_snapshot_preview1`)

This pattern is used extensively in component creation commands.

**Sources:** [src/lib.rs:65-105]()

### GenerateDwarfArg

The `GenerateDwarfArg` struct [src/lib.rs:107-156]() provides two flags for DWARF debugging info generation:

- `--generate-dwarf lines|full` - Explicit level specification
- `-g` - Shorthand for `--generate-dwarf full`

The enum `GenerateDwarf` [src/lib.rs:140-156]() distinguishes between:
- `Lines` - Line number information only
- `Full` - Complete debugging information

**Sources:** [src/lib.rs:107-156]()

---

## Validation and Parsing Helpers

The `InputOutput` struct provides convenience methods that combine reading and validation:

### parse_input_wasm()

The `parse_input_wasm()` method [src/lib.rs:220-224]() performs validation in addition to reading:

```
1. Call get_input_wasm() to read binary
2. Call parse_binary_wasm() to validate structure
3. Return validated bytes
```

The validation function `parse_binary_wasm()` [src/lib.rs:359-411]() iterates through all WebAssembly sections using `wasmparser::Parser` to ensure structural correctness before passing to subsequent processing.

**Sources:** [src/lib.rs:220-224](), [src/lib.rs:359-411]()

---

## Error Handling and Formatting

### Error Display with Color

The `print_error()` function [src/lib.rs:112-144]() implements sophisticated error formatting:

```mermaid
graph TB
    ERR["print_error(ColorChoice, Error)"]
    DETECTTTY["Detect if stderr is TTY"]
    STREAM["Create StandardStream"]
    SETRED["Set color: Red, Bold"]
    WRITEERR["Write 'error:'"]
    RESETBOLD["Set color: Bold only"]
    WRITEMSG["Write first line of error"]
    RESET["Reset formatting"]
    WRITEREST["Write remaining lines"]
    CHAIN["Check error.chain()"]
    WRITECAUSED["Write 'Caused by:'"]
    WRITECAUSES["Write each cause with indent"]
    
    ERR --> DETECTTTY
    DETECTTTY --> STREAM
    STREAM --> SETRED
    SETRED --> WRITEERR
    WRITEERR --> RESETBOLD
    RESETBOLD --> WRITEMSG
    WRITEMSG --> RESET
    RESET --> WRITEREST
    WRITEREST --> CHAIN
    CHAIN -->|"len() > 1"| WRITECAUSED
    WRITECAUSED --> WRITECAUSES
    
    style ERR fill:#f9f9f9
    style SETRED fill:#f9f9f9
```

**Diagram: Error formatting flow with color support**

**Sources:** [src/bin/wasm-tools/main.rs:112-144]()

### EPIPE Handling

The main function includes special handling for broken pipe errors [src/bin/wasm-tools/main.rs:99-104]():

```
if let Some(io) = err.downcast_ref::<io::Error>() {
    match io.kind() {
        io::ErrorKind::BrokenPipe => return ExitCode::FAILURE,
        _ => {}
    }
}
```

This prevents error messages when output pipes are closed (e.g., when piping to `head`), providing clean command-line composability.

**Sources:** [src/bin/wasm-tools/main.rs:99-104]()

---

## Verbosity and Logging

The `GeneralOpts::init_logger()` method [src/lib.rs:32-44]() configures `env_logger` based on verbosity level:

| Verbosity Flag | Level | Description |
|----------------|-------|-------------|
| (none) | `warn` | Only warnings and errors |
| `-v` | `info` | Informational messages |
| `-vv` | `debug` | Debug-level messages |
| `-vvv+` | `trace` | All trace messages |

The logger is configured without target prefixes (`format_target(false)`) for cleaner output.

**Sources:** [src/lib.rs:32-44]()

---

## Common Integration Patterns

### Typical Command Structure

Commands follow a consistent pattern for integrating these utilities:

```
// Command module structure
pub struct Opts {
    #[clap(flatten)]
    io: wasm_tools::InputOutput,
    
    // Command-specific arguments
    #[clap(long)]
    some_flag: bool,
}

impl Opts {
    pub fn run(self) -> Result<()> {
        // 1. Read input
        let wasm = self.io.parse_input_wasm(None)?;
        
        // 2. Process wasm
        let result = process(wasm, self.some_flag)?;
        
        // 3. Write output
        self.io.output(Output::Wasm(&result))
    }
    
    pub fn general_opts(&self) -> &GeneralOpts {
        self.io.general_opts()
    }
}
```

This pattern ensures:
- Consistent argument naming (`-o`, `--output`, `-v`, `--color`)
- Automatic stdin/stdout handling
- Unified error reporting
- Color support across commands

**Sources:** [src/lib.rs:53-260]()

---

## Summary of Key Types

| Type | Location | Purpose |
|------|----------|---------|
| `WasmTools` | [src/bin/wasm-tools/main.rs:21-50]() | Top-level CLI enum containing all subcommands |
| `InputOutput` | [src/lib.rs:53-260]() | Combined I/O handling struct |
| `InputArg` | [src/lib.rs:131-192]() | Input file argument with WAT parsing |
| `OutputArg` | [src/lib.rs:194-357]() | Output file argument with format handling |
| `GeneralOpts` | [src/lib.rs:16-45]() | Verbosity and color configuration |
| `Output` | [src/lib.rs:205-217]() | Enum of output format types |
| `AdaptersArg` | [src/lib.rs:91-105]() | Adapter module specification |
| `GenerateDwarfArg` | [src/lib.rs:107-128]() | DWARF generation configuration |

**Sources:** [src/lib.rs:1-411](), [src/bin/wasm-tools/main.rs:1-156]()

---

# Page: Shared I/O Utilities

# Shared I/O Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib.rs](src/lib.rs)

</details>



This document covers the shared input/output infrastructure used across all wasm-tools CLI subcommands. These utilities provide a standardized interface for reading WebAssembly modules (binary or text format) from files or stdin, and writing output in various formats to files or stdout. The system handles format auto-detection, terminal safety checks, DWARF generation, and color output configuration.

For information about specific CLI commands that use these utilities, see [CLI Tools Reference](#1.2). For configuration of WebAssembly proposals and validation features, see [Feature Flags and Configuration](#5.2).

**Sources**: [src/lib.rs:1-411]()

## Structure Overview

The I/O system is built from composable structures using clap's `#[clap(flatten)]` pattern. Commands include these structures as fields to inherit standardized argument handling.

```mermaid
graph TB
    subgraph "Command Structure"
        Command["Command Struct<br/>(e.g., PrintCommand)"]
    end
    
    subgraph "Composable I/O Components"
        IO["InputOutput"]
        Input["InputArg"]
        Output["OutputArg"]
        General["GeneralOpts"]
    end
    
    subgraph "Specialized Arguments"
        Adapters["AdaptersArg"]
        DWARF["GenerateDwarfArg"]
    end
    
    Command -->|"#[clap(flatten)]"| IO
    IO -->|contains| Input
    IO -->|contains| Output
    IO -->|contains| General
    
    Command -.optional.-> Adapters
    Command -.optional.-> DWARF
    
    Input -->|reads| InputFile["File/Stdin"]
    Output -->|writes| OutputFile["File/Stdout"]
    General -->|configures| Logger["env_logger"]
    General -->|configures| Colors["termcolor"]
```

**Sources**: [src/lib.rs:16-63]()

### Core Structures

| Structure | Purpose | Key Fields | Usage Pattern |
|-----------|---------|------------|---------------|
| `InputOutput` | Top-level I/O aggregator | `input`, `output`, `general` | `#[clap(flatten)] io: InputOutput` |
| `InputArg` | Input file handling | `input: Option<PathBuf>` | Reads from file or stdin |
| `OutputArg` | Output destination handling | `output: Option<PathBuf>` | Writes to file or stdout |
| `GeneralOpts` | Common CLI options | `verbose: u8`, `color: ColorChoice` | Logging and color config |
| `AdaptersArg` | Adapter module arguments | `adapters: Vec<(String, Vec<u8>)>` | For component encoding |
| `GenerateDwarfArg` | DWARF generation options | `generate_dwarf`, `generate_full_dwarf` | Text format debugging |

**Sources**: [src/lib.rs:16-138]()

## Input Processing

The `InputArg` structure handles reading WebAssembly modules from either files or stdin, with automatic format detection and optional DWARF generation for text formats.

```mermaid
graph TB
    Start["InputArg::get_binary_wasm()"]
    CheckPath{"input path<br/>provided?"}
    CheckStdin{"path == '-'?"}
    ReadFile["Read from file<br/>wat::Parser::parse_file()"]
    ReadStdin["Read from stdin<br/>read_to_end()"]
    ParseBytes["Parse bytes<br/>wat::Parser::parse_bytes()"]
    CheckDWARF{"DWARF generation<br/>enabled?"}
    ConfigDWARF["Configure parser<br/>parser.generate_dwarf()"]
    Return["Return Vec<u8>"]
    
    Start --> CheckDWARF
    CheckDWARF -->|Yes| ConfigDWARF
    CheckDWARF -->|No| CheckPath
    ConfigDWARF --> CheckPath
    
    CheckPath -->|Yes| CheckStdin
    CheckPath -->|No| ReadStdin
    
    CheckStdin -->|Yes| ReadStdin
    CheckStdin -->|No| ReadFile
    
    ReadFile --> Return
    ReadStdin --> ParseBytes
    ParseBytes --> Return
```

**Sources**: [src/lib.rs:131-192]()

### Format Auto-Detection

The `wat::Parser` automatically detects whether input is binary (`.wasm`) or text (`.wat`/`.wast`) format. For text input, it tokenizes, parses into an AST, resolves names, and encodes to binary. For binary input, it validates the magic number and returns the bytes directly.

**Sources**: [src/lib.rs:163-191]()

### DWARF Generation

When processing text format input (WAT files), the system can optionally generate DWARF debugging information to map binary locations back to source locations:

```mermaid
graph LR
    GenerateDwarfArg["GenerateDwarfArg"]
    Lines["GenerateDwarf::Lines<br/>(line numbers only)"]
    Full["GenerateDwarf::Full<br/>(full debug info)"]
    Parser["wat::Parser"]
    
    GenerateDwarfArg -->|"--generate-dwarf lines"| Lines
    GenerateDwarfArg -->|"--generate-dwarf full<br/>or -g flag"| Full
    
    Lines --> Parser
    Full --> Parser
    
    Parser --> Output["Binary with<br/>.debug_* sections"]
```

**Sources**: [src/lib.rs:107-178]()

The DWARF options are:
- `lines`: Generate minimal line number information
- `full`: Generate comprehensive debugging information (equivalent to `-g` short flag)
- These options have no effect for binary input or when using `(module binary ...)` syntax

**Sources**: [src/lib.rs:109-128]()

## Output Processing

The `OutputArg` structure handles writing output in various formats, with special handling for terminal safety and color output.

```mermaid
graph TB
    OutputCall["OutputArg::output()"]
    MatchFormat{"Output format?"}
    
    WatBranch["Output::Wat"]
    WasmBranch["Output::Wasm"]
    JsonBranch["Output::Json"]
    WitBranch["Output::Wit"]
    
    PrintWat["wasmprinter::Config::print()<br/>with PrintTermcolor wrapper"]
    
    CheckFile{"output path<br/>provided?"}
    WriteFile["std::fs::write(path, bytes)"]
    CheckTerminal{"stdout.is_terminal()?"}
    ErrorTerminal["Error: Cannot print<br/>binary to terminal"]
    WriteStdout["stdout.write_all(bytes)"]
    
    WriteString["Write string to<br/>file or stdout"]
    
    OutputCall --> MatchFormat
    
    MatchFormat --> WatBranch
    MatchFormat --> WasmBranch
    MatchFormat --> JsonBranch
    MatchFormat --> WitBranch
    
    WatBranch --> PrintWat
    
    WasmBranch --> CheckFile
    CheckFile -->|Yes| WriteFile
    CheckFile -->|No| CheckTerminal
    CheckTerminal -->|Yes| ErrorTerminal
    CheckTerminal -->|No| WriteStdout
    
    JsonBranch --> WriteString
    WitBranch --> WriteString
```

**Sources**: [src/lib.rs:262-357]()

### Output Format Variants

The `Output` enum defines the supported output formats:

```rust
pub enum Output<'a> {
    #[cfg(feature = "component")]
    Wit {
        wit: &'a wit_component::DecodedWasm,
        printer: wit_component::WitPrinter,
    },
    Wasm(&'a [u8]),
    Wat {
        wasm: &'a [u8],
        config: wasmprinter::Config,
    },
    Json(&'a str),
}
```

| Variant | Description | Output Destination |
|---------|-------------|-------------------|
| `Wasm` | Binary WebAssembly | File only (terminal safety check) |
| `Wat` | Text format WebAssembly | File or stdout with color support |
| `Json` | JSON representation | File or stdout |
| `Wit` | WIT interface text | File or stdout (requires `component` feature) |

**Sources**: [src/lib.rs:205-217]()

### Terminal Safety

Binary WebAssembly output to stdout is blocked when connected to a terminal to prevent corrupting the display:

```rust
if stdout.is_terminal() {
    bail!("cannot print binary wasm output to a terminal, pass the `-t` flag to print the text format");
}
```

**Sources**: [src/lib.rs:291-294]()

## Color Output Configuration

The `GeneralOpts` structure provides `ColorChoice` configuration for terminal output formatting:

```mermaid
graph LR
    ColorChoice["ColorChoice enum<br/>(from termcolor)"]
    
    Auto["Auto<br/>(detect from isatty)"]
    Never["Never<br/>(no colors)"]
    Always["Always<br/>(ANSI colors)"]
    AlwaysAnsi["AlwaysAnsi<br/>(force ANSI)"]
    
    ColorChoice --> Auto
    ColorChoice --> Never
    ColorChoice --> Always
    ColorChoice --> AlwaysAnsi
    
    Auto --> Detect{"isatty check"}
    Detect -->|Terminal| StandardStream["StandardStream::stdout<br/>(with colors)"]
    Detect -->|Pipe| NoColors["StandardStream::stdout<br/>(ColorChoice::Never)"]
    
    Never --> NoColorWriter["NoColor wrapper"]
    Always --> StandardStream
    AlwaysAnsi --> AnsiWriter["Ansi wrapper"]
```

**Sources**: [src/lib.rs:22-28](), [src/lib.rs:337-356]()

The `output_writer()` method returns a `Box<dyn WriteColor>` that abstracts over different terminal output strategies:

- **Auto** (default): Detects terminal using `is_terminal()` and enables colors if connected to a TTY
- **Never**: Forces plain text output
- **Always**: Uses `StandardStream` with detected color support
- **AlwaysAnsi**: Forces ANSI escape codes even to files

**Sources**: [src/lib.rs:337-356]()

## Logging Configuration

The `GeneralOpts::init_logger()` method configures `env_logger` based on verbosity level:

```mermaid
graph LR
    Verbose["verbose: u8<br/>(clap::ArgAction::Count)"]
    
    Level0["0: warn"]
    Level1["1: info (-v)"]
    Level2["2: debug (-vv)"]
    Level3["3+: trace (-vvv)"]
    
    Verbose --> Level0
    Verbose --> Level1
    Verbose --> Level2
    Verbose --> Level3
    
    Level0 --> Logger["env_logger::Builder"]
    Level1 --> Logger
    Level2 --> Logger
    Level3 --> Logger
    
    Logger --> Config["format_target(false)<br/>.init()"]
```

**Sources**: [src/lib.rs:31-45]()

The verbosity levels map to log levels:
- No flags: `warn` level (errors and warnings only)
- `-v`: `info` level (general information)
- `-vv`: `debug` level (detailed debugging)
- `-vvv` or more: `trace` level (maximum verbosity)

The `format_target(false)` configuration simplifies output by omitting the module path prefix from log messages.

**Sources**: [src/lib.rs:33-43]()

## Adapter Module Parsing

The `AdaptersArg` structure handles parsing adapter modules for component encoding, supporting both explicit and inferred naming:

```mermaid
graph TB
    ArgString["Adapter argument string<br/>'[NAME=]MODULE'"]
    Split["parse_optionally_name_file()"]
    CheckEquals{"Contains '='?"}
    
    ExplicitName["Extract: name, path"]
    InferName["Infer name from filename"]
    ExtractStem["Remove extension<br/>(before first '.')"]
    
    ParseWat["wat::parse_file(path)"]
    Return["Return (String, Vec<u8>)"]
    
    ArgString --> Split
    Split --> CheckEquals
    
    CheckEquals -->|Yes| ExplicitName
    CheckEquals -->|No| InferName
    
    InferName --> ExtractStem
    ExtractStem --> ParseWat
    ExplicitName --> ParseWat
    
    ParseWat --> Return
```

**Sources**: [src/lib.rs:65-89](), [src/lib.rs:91-105]()

Examples:
- `--adapt wasi_snapshot_preview1=wasi.wasm`: Name is `wasi_snapshot_preview1`, module is from `wasi.wasm`
- `--adapt wasi_snapshot_preview1.wasm`: Name is inferred as `wasi_snapshot_preview1` (filename without extension)

**Sources**: [src/lib.rs:92-104]()

## InputOutput Convenience Methods

The `InputOutput` structure provides high-level methods that combine input parsing and output writing:

| Method | Purpose | Validation |
|--------|---------|------------|
| `get_input_wasm()` | Read and parse input | No validation |
| `parse_input_wasm()` | Read, parse, and validate input | Full validation via `parse_binary_wasm()` |
| `output_wasm()` | Write binary or text output | N/A |
| `output()` | Write any `Output` variant | N/A |
| `output_writer()` | Get color-capable writer | N/A |
| `output_path()` | Get output file path | N/A |
| `input_path()` | Get input file path | N/A |
| `general_opts()` | Get general options | N/A |

**Sources**: [src/lib.rs:219-260]()

## Binary Validation Helper

The `parse_binary_wasm()` function validates binary WebAssembly by iterating through all sections and entries:

```mermaid
graph TB
    Parser["wasmparser::Parser"]
    ParseAll["parser.parse_all(bytes)"]
    Iterate["Iterate payloads"]
    
    Sections["Section Payloads<br/>(Type, Import, Function, etc.)"]
    CodeEntry["CodeSectionEntry"]
    Component["Component Sections<br/>(Instance, Alias, etc.)"]
    Unknown["UnknownSection"]
    
    ParseSection["parse_section()<br/>iterate all entries"]
    ParseLocals["get_locals_reader()<br/>validate locals"]
    ParseOps["into_operators_reader()<br/>read all operators"]
    Error["Error: malformed section id"]
    
    Parser --> ParseAll
    ParseAll --> Iterate
    
    Iterate --> Sections
    Iterate --> CodeEntry
    Iterate --> Component
    Iterate --> Unknown
    
    Sections --> ParseSection
    Component --> ParseSection
    
    CodeEntry --> ParseLocals
    ParseLocals --> ParseOps
    
    Unknown --> Error
```

**Sources**: [src/lib.rs:359-411]()

This function ensures complete parsing coverage by:
1. Iterating all section payloads
2. For each section with entries (Type, Import, Export, etc.), iterating all entries
3. For code sections, separately parsing locals and operators
4. Rejecting unknown sections as malformed

The validation is structural only - it confirms the binary is well-formed but does not perform semantic validation (e.g., type checking). For full validation, commands should use `wasmparser::Validator`.

**Sources**: [src/lib.rs:359-411]()

---

# Page: Feature Flags and Configuration

# Feature Flags and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/fuzz-stats/Cargo.toml](crates/fuzz-stats/Cargo.toml)
- [crates/fuzz-stats/src/dummy.rs](crates/fuzz-stats/src/dummy.rs)
- [crates/wasm-compose/Cargo.toml](crates/wasm-compose/Cargo.toml)
- [crates/wasm-encoder/Cargo.toml](crates/wasm-encoder/Cargo.toml)
- [crates/wasm-metadata/Cargo.toml](crates/wasm-metadata/Cargo.toml)
- [crates/wasm-mutate-stats/Cargo.toml](crates/wasm-mutate-stats/Cargo.toml)
- [crates/wasm-mutate/Cargo.toml](crates/wasm-mutate/Cargo.toml)
- [crates/wasm-shrink/Cargo.toml](crates/wasm-shrink/Cargo.toml)
- [crates/wasm-smith/Cargo.toml](crates/wasm-smith/Cargo.toml)
- [crates/wasm-smith/src/config.rs](crates/wasm-smith/src/config.rs)
- [crates/wasm-smith/src/core.rs](crates/wasm-smith/src/core.rs)
- [crates/wasm-smith/src/core/code_builder.rs](crates/wasm-smith/src/core/code_builder.rs)
- [crates/wasm-smith/src/core/encode.rs](crates/wasm-smith/src/core/encode.rs)
- [crates/wasm-smith/src/core/terminate.rs](crates/wasm-smith/src/core/terminate.rs)
- [crates/wasm-smith/src/lib.rs](crates/wasm-smith/src/lib.rs)
- [crates/wasm-smith/tests/core.rs](crates/wasm-smith/tests/core.rs)
- [crates/wasmparser/Cargo.toml](crates/wasmparser/Cargo.toml)
- [crates/wasmprinter/Cargo.toml](crates/wasmprinter/Cargo.toml)
- [crates/wast/Cargo.toml](crates/wast/Cargo.toml)
- [crates/wat/Cargo.toml](crates/wat/Cargo.toml)
- [crates/wit-component/Cargo.toml](crates/wit-component/Cargo.toml)
- [fuzz/Cargo.toml](fuzz/Cargo.toml)
- [fuzz/src/lib.rs](fuzz/src/lib.rs)

</details>



This document describes the multi-layered configuration system in wasm-tools. Configuration occurs at three levels: **Cargo feature flags** control which crates and CLI commands are compiled, **WasmFeatures** controls which WebAssembly proposals are enabled during parsing/validation, and **Config structures** (like `wasm_smith::Config`) control the parameters for module generation and transformation.

Understanding this system is essential for:
- Building wasm-tools with only the features you need
- Controlling which WebAssembly proposals are supported
- Configuring test case generation
- Customizing validation and printing behavior

## Cargo Feature Flags

At the crate level, `wasm-tools` uses Cargo features to control which functionality is compiled into the binary. This allows users to create minimal builds with only the commands they need.

### CLI Command Features

Each CLI subcommand is gated behind a feature flag in the root `Cargo.toml`:

| Feature | Dependencies | Purpose |
|---------|-------------|---------|
| `validate` | `rayon`, `addr2line`, `gimli`, `bitflags`, `wasmparser/validate` | Enable `wasm-tools validate` |
| `print` | - | Enable `wasm-tools print` |
| `parse` | - | Enable `wasm-tools parse` (WAT to binary) |
| `smith` | `wasm-smith`, `arbitrary`, `serde` | Enable `wasm-tools smith` |
| `shrink` | `wasm-shrink`, `is_executable` | Enable `wasm-tools shrink` |
| `mutate` | `wasm-mutate` | Enable `wasm-tools mutate` |
| `dump` | - | Enable `wasm-tools dump` |
| `objdump` | - | Enable `wasm-tools objdump` |
| `strip` | `wasm-encoder`, `regex` | Enable `wasm-tools strip` |
| `compose` | `wasm-compose` | Enable `wasm-tools compose` |
| `demangle` | `rustc-demangle`, `cpp_demangle`, `wasm-encoder` | Enable `wasm-tools demangle` |
| `component` | `wit-component`, `wit-encoder`, `wit-parser`, `wast`, `wasm-encoder` | Enable `wasm-tools component` |
| `metadata` | `wasm-metadata` | Enable `wasm-tools metadata` |
| `wit-smith` | `wit-smith`, `arbitrary` | Enable `wasm-tools wit-smith` |
| `addr2line` | `addr2line`, `gimli` | Enable `wasm-tools addr2line` |
| `completion` | `clap_complete` | Enable shell completion generation |
| `json-from-wast` | `json-from-wast`, `wast`, `serde_json` | Enable `wasm-tools json-from-wast` |
| `wast` | `wast`, `wasm-encoder/wasmparser`, `pretty_assertions` | Enable `wasm-tools wast` |
| `wit-dylib` | `wit-dylib`, `wit-parser`, `wit-component` | Enable `wasm-tools wit-dylib` |

The `default` feature enables all stable commands.

Sources: [Cargo.toml:249-317]()

### Library Crate Features

Individual library crates also expose feature flags:

**wasmparser** features control validation and data structures:
```mermaid
graph TD
    default["default"] --> std["std"]
    default --> validate["validate"]
    default --> serde["serde"]
    default --> features["features"]
    default --> component_model["component-model"]
    default --> hash_collections["hash-collections"]
    default --> simd["simd"]
    
    std --> indexmap_std["indexmap?/std"]
    hash_collections --> dep_hashbrown["dep:hashbrown"]
    hash_collections --> dep_indexmap["dep:indexmap"]
    serde --> dep_serde["dep:serde"]
    serde --> indexmap_serde["indexmap?/serde"]
    component_model --> dep_semver["dep:semver"]
```

Sources: [crates/wasmparser/Cargo.toml:44-94]()

**wasm-encoder** features:
- `std`: Enable `std::error::Error` implementations
- `component-model`: Support for encoding components
- `wasmparser`: Enable conversions from `wasmparser` types

Sources: [crates/wasm-encoder/Cargo.toml:35-43]()

**wast** features:
- `wasm-module`: Default parsing for WAT/WAST modules
- `dwarf`: Emit DWARF debugging info
- `component-model`: Support component text format

Sources: [crates/wast/Cargo.toml:37-55]()

**wasm-smith** features:
- `component-model`: Generate components
- `wasmparser`: Enable integration with wasmparser
- `serde`: Serialize/deserialize `Config`
- `_internal_cli`: Internal CLI utilities

Sources: [crates/wasm-smith/Cargo.toml:46-51]()

## WasmFeatures: WebAssembly Proposal Flags

The `WasmFeatures` bitflags type in `wasmparser` controls which WebAssembly proposals are enabled during parsing and validation. This allows tools to validate against different specification versions or experimental proposals.

### WasmFeatures Structure

The `WasmFeatures` type is a bitflags struct containing boolean flags for each proposal:

```mermaid
classDiagram
    class WasmFeatures {
        +MUTABLE_GLOBAL: bool
        +SATURATING_FLOAT_TO_INT: bool
        +SIGN_EXTENSION: bool
        +REFERENCE_TYPES: bool
        +MULTI_VALUE: bool
        +BULK_MEMORY: bool
        +SIMD: bool
        +RELAXED_SIMD: bool
        +THREADS: bool
        +TAIL_CALL: bool
        +FLOATS: bool
        +MULTI_MEMORY: bool
        +EXCEPTIONS: bool
        +MEMORY64: bool
        +EXTENDED_CONST: bool
        +COMPONENT_MODEL: bool
        +FUNCTION_REFERENCES: bool
        +GC: bool
        +GC_TYPES: bool
        +CUSTOM_PAGE_SIZES: bool
        +WIDE_ARITHMETIC: bool
        +SHARED_EVERYTHING_THREADS: bool
        +all() WasmFeatures
        +wasm1() WasmFeatures
        +wasm2() WasmFeatures
        +wasm3() WasmFeatures
    }
    
    class Validator {
        -features: WasmFeatures
        +new() Validator
        +new_with_features(WasmFeatures) Validator
        +validate_all(bytes) Result
    }
    
    class Parser {
        +new(offset) Parser
        +parse_all(bytes) Iterator
    }
    
    Validator --> WasmFeatures
    Parser ..> Validator: used by
```

Sources: [crates/wasmparser/Cargo.toml:44-94]()

### Feature Groups

Predefined feature sets corresponding to WebAssembly specification versions:

| Group | Description | Typical Use Case |
|-------|-------------|------------------|
| `WASM1` | WebAssembly 1.0 | Baseline MVP features |
| `WASM2` | WebAssembly 2.0 | WASM1 + bulk memory, reference types, SIMD |
| `WASM3` | WebAssembly 3.0 (draft) | WASM2 + GC, tail calls, exceptions |
| `all()` | All proposals | Testing cutting-edge features |

These groups are used when constructing validators for specific specification versions.

Sources: [crates/wasmparser/Cargo.toml:44-94]()

### Using WasmFeatures in Code

```rust
// Create a validator with all features
let mut validator = Validator::new_with_features(WasmFeatures::all());

// Create a validator for WASM 1.0 only
let mut validator = Validator::new_with_features(WasmFeatures::WASM1);

// Build custom feature set
let features = WasmFeatures::WASM2 
    | WasmFeatures::EXCEPTIONS
    & !WasmFeatures::SIMD;
let mut validator = Validator::new_with_features(features);
```

The `Validator::new()` constructor defaults to `WasmFeatures::default()`, which includes all standardized (phase 4+) proposals.

Sources: [crates/wasmparser/Cargo.toml:44-94]()

## Type System

The validation process heavily relies on the type system to verify that instructions, functions, and other module elements conform to their expected types.

```mermaid
flowchart TD
    TypeList["TypeList"] --> CoreTypes["Core Types"]
    TypeList --> RecGroups["Recursion Groups"]

    CoreTypes --> |"contains"| SubType["SubType"]
    SubType --> |"contains"| CompositeType["CompositeType"]
    CompositeType --> |"variants"| FuncType["FuncType"]
    CompositeType --> |"variants"| ArrayType["ArrayType"]
    CompositeType --> |"variants"| StructType["StructType"]
    CompositeType --> |"variants"| ContType["ContType"]

    ModuleState["ModuleState"] --> |"tracks"| Types["Type Indices"]
    ModuleState --> |"tracks"| Functions["Function Types"]
    ModuleState --> |"tracks"| Tables["Table Types"]
    ModuleState --> |"tracks"| Memories["Memory Types"]
    ModuleState --> |"tracks"| Globals["Global Types"]
```

Sources: [crates/wasmparser/src/validator/types.rs:15-133](crates/wasmparser/src/validator/types.rs:15-133), [crates/wasmparser/src/validator/core.rs:35-45](crates/wasmparser/src/validator/core.rs:35-45)

## Function Validation

Function validation is a critical part of the module validation process. Each function body is validated separately, potentially in parallel.

### Stack Type Checking

The main algorithm for function validation involves tracking the stack during validation and ensuring type correctness:

```mermaid
flowchart LR
    subgraph "Stack Type Checking"
        direction TB
        Operands["Operand Stack"]
        Controls["Control Stack"]
        
        PushOperand["push_operand()"] --> Operands
        PopOperand["pop_operand()"] --> Operands
        
        PushControl["push_ctrl()"] --> Controls
        PopControl["pop_ctrl()"] --> Controls
    end

    Instructions["Function Instructions"] --> VisitOperator["visit_operator()"]
    
    VisitOperator --> PushOperand
    VisitOperator --> PopOperand
    VisitOperator --> PushControl
    VisitOperator --> PopControl
```

Sources: [crates/wasmparser/src/validator/operators.rs:16-45](crates/wasmparser/src/validator/operators.rs:16-45), [crates/wasmparser/src/validator/func.rs:75-116](crates/wasmparser/src/validator/func.rs:75-116)

## Using the Validator

The `Validator` provides two main ways to validate a WebAssembly module:

1. **All-at-once validation** - Using `validate_all()` to validate an entire module in one call
2. **Incremental validation** - Using `payload()` to validate individual WebAssembly payloads

### Example Validation Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Validator as Validator
    participant Parser as Parser
    participant FV as FuncValidator
    
    App->>Validator: new()
    App->>Parser: new()
    
    loop For each payload
        App->>Parser: parse()
        Parser-->>App: Payload
        App->>Validator: payload(Payload)
        
        alt If Payload is function
            Validator-->>App: ValidPayload::Func
            App->>FV: validate()
            FV-->>App: Result
        else Other payload
            Validator-->>App: ValidPayload::Ok
        end
    end
    
    App->>Validator: end()
    Validator-->>App: Types
```

Sources: [crates/wasmparser/src/validator.rs:489-517](crates/wasmparser/src/validator.rs:489-517), [crates/wasmparser/src/validator.rs:561-637](crates/wasmparser/src/validator.rs:561-637)

## Limits and Safety

The validator enforces various limits on WebAssembly modules to ensure safety and prevent resource exhaustion:

| Resource | Limit |
|----------|-------|
| Types | 1,000,000 |
| Functions | 1,000,000 |
| Imports | 1,000,000 |
| Exports | 1,000,000 |
| Globals | 1,000,000 |
| Element Segments | 100,000 |
| Data Segments | 100,000 |
| Function Size | 128 KB |
| Function Locals | 50,000 |
| Type Size | 1,000,000 |

Sources: [crates/wasmparser/src/limits.rs:15-30](crates/wasmparser/src/limits.rs:15-30)

## Error Reporting

Validation errors are reported through the `BinaryReaderError` type, which includes the error message and the byte offset in the binary where the error occurred. This helps developers identify and fix issues in their WebAssembly modules.

```mermaid
classDiagram
    class BinaryReaderError {
        +message: String
        +offset: usize
        +new(message, offset)
        +invalid(msg, offset)
        +eof(offset, needed_hint)
        +message()
        +offset()
    }

    class Validator {
        +validate_all(bytes)
        +payload(payload)
        +version(num, encoding, range)
        +type_section(section)
        +import_section(section)
        +function_section(section)
        +...
    }

    BinaryReaderError <-- Validator: returns
```

Sources: [crates/wasmparser/src/binary_reader.rs:27-124](crates/wasmparser/src/binary_reader.rs:27-124)

## Command Line Interface

The `wasm-tools validate` command provides a way to validate WebAssembly modules from the command line, with control over which WebAssembly features are enabled during validation.

```mermaid
flowchart TD
    CLI["wasm-tools validate"] --> CliFeatures["Parse Features"]
    CliFeatures --> WasmFeatures["WasmFeatures"]
    WasmFeatures --> ValidatorNew["Validator::new_with_features()"]
    CLI --> ReadWasm["Read Wasm File"]
    ReadWasm --> ValidateAll["validator.validate_all()"]
    ValidateAll --> |"success"| ExitSuccess["Exit 0"]
    ValidateAll --> |"error"| PrintError["Print Error"]
    PrintError --> ExitFailure["Exit 1"]
```

Sources: [src/bin/wasm-tools/validate.rs:13-36](src/bin/wasm-tools/validate.rs:13-36), [src/bin/wasm-tools/validate.rs:46-68](src/bin/wasm-tools/validate.rs:46-68)

## Integration with Other Tools

The validator is a core component used by many other tools in the `wasm-tools` ecosystem:

- `wasmprinter` uses the validator to understand a module's structure for printing
- `wasm-mutate` validates modules after mutation to ensure they remain valid
- `wasm-shrink` uses the validator to check if modules remain valid after shrinking
- `wit-component` validates core modules before component transformations

Sources: [crates/wasmprinter/src/lib.rs:42-47](crates/wasmprinter/src/lib.rs:42-47), [crates/wasm-mutate/src/module.rs:1-14](crates/wasm-mutate/src/module.rs:1-14), [crates/wasm-shrink/src/lib.rs:6-11](crates/wasm-shrink/src/lib.rs:6-11), [crates/wit-component/src/gc.rs:17-49](crates/wit-component/src/gc.rs:17-49)

## Performance Considerations

The validator is designed for performance and memory efficiency:

- Function validation can be parallelized for large modules
- Memory allocations are reused between function validations
- Type deduplication and canonicalization reduces memory usage
- The validator avoids unnecessary copies of the input binary

Sources: [crates/wasmparser/src/validator.rs:487-517](crates/wasmparser/src/validator.rs:487-517), [crates/wasmparser/src/validator/func.rs:54-74](crates/wasmparser/src/validator/func.rs:54-74), [crates/wasmparser/benches/benchmark.rs:72-243](crates/wasmparser/benches/benchmark.rs:72-243)
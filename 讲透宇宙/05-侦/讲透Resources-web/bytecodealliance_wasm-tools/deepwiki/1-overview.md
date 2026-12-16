<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasm-tools · page 1 Overview · fetched 2026-11-16 -->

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


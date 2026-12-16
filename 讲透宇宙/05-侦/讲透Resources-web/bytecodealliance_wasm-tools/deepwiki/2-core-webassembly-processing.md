<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasm-tools · page 2 Core WebAssembly Processing · fetched 2026-11-16 -->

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


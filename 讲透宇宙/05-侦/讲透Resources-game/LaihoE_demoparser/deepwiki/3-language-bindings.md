<!-- source: DeepWiki mcp.deepwiki.com · repo LaihoE/demoparser · page 3 Language Bindings · fetched 2026-11-16 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/node/src/lib.rs](src/node/src/lib.rs)
- [src/python/src/lib.rs](src/python/src/lib.rs)
- [src/wasm/src/lib.rs](src/wasm/src/lib.rs)

</details>



This document covers the multi-language binding system that exposes the Rust core parser to Python, Node.js, and WebAssembly environments. The binding layer handles type conversion, memory management, and provides idiomatic APIs for each target language while maintaining a unified interface to the core parsing engine.

For details about the core parser implementation, see [Architecture](#2). For specific API documentation, see [API Reference](#4).

## Binding Architecture Overview

The demoparser2 system provides language bindings through three distinct FFI (Foreign Function Interface) implementations, each optimized for their target runtime:

```mermaid
graph TB
    subgraph "Core Rust Engine"
        PARSER["Parser::new()"]
        INPUTS["ParserInputs"]
        OUTPUT["DemoOutput"]
    end
    
    subgraph "Python Binding"
        PYO3["PyO3 FFI"]
        DEMOPARSER["DemoParser class"]
        POLARS["Polars integration"]
        PANDAS["Pandas DataFrames"]
    end
    
    subgraph "Node.js Binding"
        NAPI["NAPI FFI"]
        NODEFUNCS["parse_* functions"]
        JSON_OUT["JSON Objects"]
    end
    
    subgraph "WebAssembly Binding"
        WASM_BINDGEN["wasm-bindgen FFI"]
        WASMFUNCS["parse* functions"]
        SERDE_WASM["serde_wasm_bindgen"]
    end
    
    PARSER --> PYO3
    PARSER --> NAPI
    PARSER --> WASM_BINDGEN
    
    PYO3 --> DEMOPARSER
    DEMOPARSER --> POLARS
    POLARS --> PANDAS
    
    NAPI --> NODEFUNCS
    NODEFUNCS --> JSON_OUT
    
    WASM_BINDGEN --> WASMFUNCS
    WASMFUNCS --> SERDE_WASM
```

Sources: [src/python/src/lib.rs:1-40](), [src/node/src/lib.rs:1-30](), [src/wasm/src/lib.rs:1-15]()

## Type System and Data Conversion

Each binding implements a variant system to handle the conversion between Rust types and target language types:

```mermaid
graph LR
    subgraph "Rust Core Types"
        VARIANT["Variant enum"]
        VARVEC["VarVec collections"]
        PROPINFO["PropInfo metadata"]
    end
    
    subgraph "Python Types"
        PYVARIANT["PyVariant wrapper"]
        POLARS_SERIES["Polars Series"]
        PANDAS_DF["Pandas DataFrame"]
    end
    
    subgraph "Node.js Types"
        JSVARIANT["JsVariant wrapper"]
        NAPI_UNKNOWN["JsUnknown"]
        JSON_VAL["JSON Value"]
    end
    
    subgraph "WebAssembly Types"
        JSVALUE["JsValue"]
        SERDE_JSON["serde_json::Value"]
        WASM_JSON["JSON output"]
    end
    
    VARIANT --> PYVARIANT
    VARIANT --> JSVARIANT
    VARIANT --> JSVALUE
    
    PYVARIANT --> POLARS_SERIES
    POLARS_SERIES --> PANDAS_DF
    
    JSVARIANT --> JSON_VAL
    JSVALUE --> SERDE_JSON
    SERDE_JSON --> WASM_JSON
```

Sources: [src/python/src/lib.rs:42-62](), [src/node/src/lib.rs:32-110](), [src/wasm/src/lib.rs:16-75]()

## Memory Management Strategies

The three bindings use different memory management approaches based on their runtime constraints:

| Binding | Memory Strategy | File Input | Threading |
|---------|----------------|------------|-----------|
| Python | Memory-mapped files via `Mmap` | File paths only | Multi-threaded |
| Node.js | `Either<String, Buffer>` | Paths or buffers | Multi-threaded |
| WebAssembly | `Vec<u8>` only | Byte arrays | Single-threaded |

**Python Binding Memory Management:**
- Uses `memmap2::Mmap` for efficient file access
- Stores `mmap: Mmap` in `DemoParser` struct
- Leverages Arrow/Polars for zero-copy data transfer where possible

**Node.js Binding Memory Management:**
- Implements `resolve_byte_type()` function to handle both paths and buffers
- Uses `BytesVariant` enum to abstract over memory-mapped and in-memory data
- Supports both `String` paths and `Buffer` objects

**WebAssembly Binding Memory Management:**
- Takes `Vec<u8>` directly due to browser security constraints
- Forces single-threaded parsing with `ForceSingleThreaded` mode
- All data must be loaded into WASM linear memory

Sources: [src/python/src/lib.rs:935-940](), [src/node/src/lib.rs:679-694](), [src/wasm/src/lib.rs:65-67]()

## Function Interface Patterns

All bindings provide equivalent functionality through adapted interfaces:

```mermaid
graph TB
    subgraph "Core Functions"
        PARSE_TICKS["parse ticks"]
        PARSE_EVENT["parse single event"]
        PARSE_EVENTS["parse multiple events"]
        PARSE_GRENADES["parse grenades"]
        PARSE_HEADER["parse header"]
        LIST_EVENTS["list game events"]
    end
    
    subgraph "Python Interface"
        PY_PARSE_TICKS["DemoParser.parse_ticks()"]
        PY_PARSE_EVENT["DemoParser.parse_event()"]
        PY_PARSE_EVENTS["DemoParser.parse_events()"]
        PY_PARSE_GRENADES["DemoParser.parse_grenades()"]
        PY_PARSE_HEADER["DemoParser.parse_header()"]
        PY_LIST_EVENTS["DemoParser.list_game_events()"]
    end
    
    subgraph "Node.js Interface"
        NODE_PARSE_TICKS["parse_ticks()"]
        NODE_PARSE_EVENT["parse_event()"]
        NODE_PARSE_EVENTS["parse_events()"]
        NODE_PARSE_GRENADES["parse_grenades()"]
        NODE_PARSE_HEADER["parse_header()"]
        NODE_LIST_EVENTS["list_game_events()"]
    end
    
    subgraph "WASM Interface"
        WASM_PARSE_TICKS["parseTicks()"]
        WASM_PARSE_EVENT["parseEvent()"]
        WASM_PARSE_EVENTS["parseEvents()"]
        WASM_PARSE_GRENADES["parseGrenades()"]
        WASM_PARSE_HEADER["parseHeader()"]
        WASM_LIST_EVENTS["listGameEvents()"]
    end
    
    PARSE_TICKS --> PY_PARSE_TICKS
    PARSE_TICKS --> NODE_PARSE_TICKS
    PARSE_TICKS --> WASM_PARSE_TICKS
    
    PARSE_EVENT --> PY_PARSE_EVENT
    PARSE_EVENT --> NODE_PARSE_EVENT
    PARSE_EVENT --> WASM_PARSE_EVENT
    
    PARSE_EVENTS --> PY_PARSE_EVENTS
    PARSE_EVENTS --> NODE_PARSE_EVENTS
    PARSE_EVENTS --> WASM_PARSE_EVENTS
    
    PARSE_GRENADES --> PY_PARSE_GRENADES
    PARSE_GRENADES --> NODE_PARSE_GRENADES
    PARSE_GRENADES --> WASM_PARSE_GRENADES
    
    PARSE_HEADER --> PY_PARSE_HEADER
    PARSE_HEADER --> NODE_PARSE_HEADER
    PARSE_HEADER --> WASM_PARSE_HEADER
    
    LIST_EVENTS --> PY_LIST_EVENTS
    LIST_EVENTS --> NODE_LIST_EVENTS
    LIST_EVENTS --> WASM_LIST_EVENTS
```

Sources: [src/python/src/lib.rs:689-876](), [src/node/src/lib.rs:462-582](), [src/wasm/src/lib.rs:210-292]()

## Property Name Translation System

All bindings implement a property name translation system that converts user-friendly names to internal field names:

**Translation Pipeline:**
1. `rm_user_friendly_names()` - Converts user-friendly to internal names
2. `real_name_to_og_name` HashMap - Maps internal names back to user-friendly names
3. `rm_map_user_friendly_names()` - Handles property state mappings

**Example Translation Flow:**
- User input: `["X", "Y", "health"]`
- Internal names: `["m_vecOrigin[0]", "m_vecOrigin[1]", "m_iHealth"]`
- Output: Columns labeled with original user-friendly names

This system is consistent across all three bindings, ensuring uniform behavior regardless of the target language.

Sources: [src/python/src/lib.rs:705-728](), [src/node/src/lib.rs:471-503](), [src/wasm/src/lib.rs:228-236]()

## Error Handling Strategies

Each binding implements error handling appropriate to its target language:

**Python Binding:**
- Custom `Exception` type derived from `PyException`
- Converts Rust `DemoParserError` to Python exceptions
- Uses `PyResult<T>` return types throughout

**Node.js Binding:**
- Uses `napi::Error` with `Status` codes
- Converts all errors to `InvalidArg` status with descriptive messages
- Returns `napi::Result<T>` for all fallible operations

**WebAssembly Binding:**
- Uses `JsError` for error propagation to JavaScript
- All errors formatted as strings and wrapped in `JsError::new()`
- Returns `Result<JsValue, JsError>` for all operations

Sources: [src/python/src/lib.rs:38-39](), [src/node/src/lib.rs:132-143](), [src/wasm/src/lib.rs:21-74]()

---


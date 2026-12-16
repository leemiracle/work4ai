<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · page 9 Wiggle and Host Bindings · fetched 2026-11-17 -->

# Wiggle and Host Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/component-macro/src/bindgen.rs](crates/component-macro/src/bindgen.rs)
- [crates/component-macro/tests/codegen.rs](crates/component-macro/tests/codegen.rs)
- [crates/environ/src/compile/module_environ.rs](crates/environ/src/compile/module_environ.rs)
- [crates/environ/src/component/types_builder.rs](crates/environ/src/component/types_builder.rs)
- [crates/environ/src/module.rs](crates/environ/src/module.rs)
- [crates/wasmtime/src/runtime/component/mod.rs](crates/wasmtime/src/runtime/component/mod.rs)
- [crates/wasmtime/src/runtime/component/types.rs](crates/wasmtime/src/runtime/component/types.rs)
- [crates/wasmtime/src/runtime/component/values.rs](crates/wasmtime/src/runtime/component/values.rs)
- [crates/wasmtime/src/runtime/wave/component.rs](crates/wasmtime/src/runtime/wave/component.rs)
- [crates/wast/src/component.rs](crates/wast/src/component.rs)
- [crates/wiggle/Cargo.toml](crates/wiggle/Cargo.toml)
- [crates/wiggle/generate/Cargo.toml](crates/wiggle/generate/Cargo.toml)
- [crates/wiggle/generate/src/codegen_settings.rs](crates/wiggle/generate/src/codegen_settings.rs)
- [crates/wiggle/generate/src/config.rs](crates/wiggle/generate/src/config.rs)
- [crates/wiggle/generate/src/funcs.rs](crates/wiggle/generate/src/funcs.rs)
- [crates/wiggle/generate/src/lib.rs](crates/wiggle/generate/src/lib.rs)
- [crates/wiggle/generate/src/module_trait.rs](crates/wiggle/generate/src/module_trait.rs)
- [crates/wiggle/generate/src/names.rs](crates/wiggle/generate/src/names.rs)
- [crates/wiggle/generate/src/types/error.rs](crates/wiggle/generate/src/types/error.rs)
- [crates/wiggle/generate/src/types/flags.rs](crates/wiggle/generate/src/types/flags.rs)
- [crates/wiggle/generate/src/types/handle.rs](crates/wiggle/generate/src/types/handle.rs)
- [crates/wiggle/generate/src/types/mod.rs](crates/wiggle/generate/src/types/mod.rs)
- [crates/wiggle/generate/src/types/record.rs](crates/wiggle/generate/src/types/record.rs)
- [crates/wiggle/generate/src/types/variant.rs](crates/wiggle/generate/src/types/variant.rs)
- [crates/wiggle/generate/src/wasmtime.rs](crates/wiggle/generate/src/wasmtime.rs)
- [crates/wiggle/macro/Cargo.toml](crates/wiggle/macro/Cargo.toml)
- [crates/wiggle/macro/src/lib.rs](crates/wiggle/macro/src/lib.rs)
- [crates/wiggle/src/guest_error.rs](crates/wiggle/src/guest_error.rs)
- [crates/wiggle/src/guest_type.rs](crates/wiggle/src/guest_type.rs)
- [crates/wiggle/src/lib.rs](crates/wiggle/src/lib.rs)
- [crates/wiggle/test-helpers/Cargo.toml](crates/wiggle/test-helpers/Cargo.toml)
- [crates/wiggle/test-helpers/examples/tracing.rs](crates/wiggle/test-helpers/examples/tracing.rs)
- [crates/wiggle/test-helpers/src/lib.rs](crates/wiggle/test-helpers/src/lib.rs)
- [crates/wiggle/tests/errors.rs](crates/wiggle/tests/errors.rs)
- [crates/wit-bindgen/src/lib.rs](crates/wit-bindgen/src/lib.rs)
- [crates/wit-bindgen/src/rust.rs](crates/wit-bindgen/src/rust.rs)
- [crates/wit-bindgen/src/types.rs](crates/wit-bindgen/src/types.rs)
- [examples/serialize.rs](examples/serialize.rs)
- [tests/all/component_model/aot.rs](tests/all/component_model/aot.rs)
- [tests/all/component_model/bindgen.rs](tests/all/component_model/bindgen.rs)
- [tests/all/component_model/bindgen/ownership.rs](tests/all/component_model/bindgen/ownership.rs)
- [tests/all/component_model/bindgen/results.rs](tests/all/component_model/bindgen/results.rs)
- [tests/all/module.rs](tests/all/module.rs)
- [tests/all/module_serialize.rs](tests/all/module_serialize.rs)

</details>



This page provides an overview of the code generation frameworks used in Wasmtime to bridge the gap between WebAssembly guests and the Rust host. Wasmtime employs two primary systems for generating these bindings: **Wiggle**, used for WASI Preview 1 (WITX-based) interfaces, and **wit-bindgen**, used for the WebAssembly Component Model (WIT-based) interfaces.

## High-Level Architecture

The host binding system serves as the translation layer between the WebAssembly execution environment and idiomatic Rust. It handles memory safety, data marshaling, and the mapping of WebAssembly types to Rust types.

### Binding Ecosystem Map

```mermaid
graph TD
    subgraph "Interface Definitions"
        WITX["WITX (WASI P1)"]
        WIT["WIT (Component Model)"]
    end

    subgraph "Code Generators"
        Wiggle["Wiggle Framework (crates/wiggle)"]
        WitBindgen["WIT Bindgen (crates/wit-bindgen)"]
    end

    subgraph "Output Entities"
        WiggleTrait["Host Trait Implementation"]
        WiggleMem["GuestMemory Access"]
        WitBindgenMacro["bindgen! macro (wasmtime::component::bindgen!)"]
        WitComponent["Component Bindings"]
    end

    WITX --> Wiggle
    WIT --> WitBindgen

    Wiggle --> WiggleTrait
    Wiggle --> WiggleMem
    
    WitBindgen --> WitBindgenMacro
    WitBindgenMacro --> WitComponent
```
**Sources:** [crates/wiggle/macro/src/lib.rs:5-30](), [crates/wit-bindgen/src/lib.rs:67-84]()

---

## Wiggle Framework

Wiggle is a framework specifically designed to generate Rust code from `*.witx` files, which were the foundation for early WASI specifications. It focuses on providing safe access to guest linear memory and generating traits that host developers must implement to provide WASI functionality.

### Key Components
*   **`GuestMemory`**: A safe abstraction over WebAssembly linear memory, handling both shared and unshared memory variants [crates/wiggle/src/lib.rs:43-46](). It provides methods like `read`, `write`, `as_cow`, and `as_slice` for interacting with guest memory [crates/wiggle/src/lib.rs:63-158]().
*   **`GuestType`**: A trait defined in `wiggle::guest_type` that specifies how Rust types correspond to WebAssembly types in guest memory, including alignment and byte order [crates/wiggle/src/guest_type.rs:25-49]().
*   **`from_witx!`**: The primary entry point macro in `wiggle-macro` that consumes WITX definitions and produces Rust modules, including host traits and ABI functions [crates/wiggle/macro/src/lib.rs:141-156]().

For detailed information on guest memory access patterns and the proc-macro system, see [Wiggle Framework](#9.1).

**Sources:** [crates/wiggle/src/lib.rs:1-53](), [crates/wiggle/src/guest_type.rs:25-49](), [crates/wiggle/macro/src/lib.rs:141-156]()

---

## WIT Bindgen

`wit-bindgen` is the successor to Wiggle, designed for the WebAssembly Component Model. It uses the WIT (WebAssembly Interface Type) IDL to generate high-level, idiomatic Rust bindings for both imports and exports.

### Core Mechanisms
*   **`bindgen!` Macro**: The main interface for users to generate bindings within their Rust code, typically invoked as `wasmtime::component::bindgen!` [crates/wasmtime/src/runtime/component/mod.rs:23-25](). It parses configuration options and WIT definitions to produce Rust code [crates/component-macro/src/bindgen.rs:78-175]().
*   **Ownership Models**: The `Opts` struct in `wit-bindgen` allows configuring `Ownership` as either `Owning` or `Borrowing`. This determines whether generated types will contain owned values or references, which can optimize performance by avoiding unnecessary allocations when passing data across the host-guest boundary [crates/wit-bindgen/src/lib.rs:108-127]().
*   **Interface Mapping**: The `with` configuration option in `Opts` allows remapping WIT interface names to existing Rust module paths, enabling integration with pre-existing Rust types [crates/wit-bindgen/src/lib.rs:145-146]().

For details on the component-macro crate and WIT-to-Rust type mapping, see [WIT Bindgen](#9.2).

**Sources:** [crates/wit-bindgen/src/lib.rs:67-124](), [crates/component-macro/src/bindgen.rs:15-21](), [crates/wasmtime/src/runtime/component/mod.rs:23-25]()

---

## Code Entity Relationship

The following diagram illustrates how the macro configurations translate into the internal generator state for `wit-bindgen`.

```mermaid
classDiagram
    direction LR
    class Config {
        +Opts opts
        +Resolve resolve
        +WorldId world
        +files: Vec<PathBuf>
        +include_generated_code_from_file: bool
        +expand() TokenStream
    }
    class Opts {
        +rustfmt: bool
        +trappable_error_type: Vec<TrappableError>
        +ownership: Ownership
        +only_interfaces: bool
        +with: HashMap<String, String>
        +named_imports: HashMap<String, String>
        +additional_derive_attributes: Vec<String>
        +stringify: bool
        +debug: bool
        +wasmtime_crate: Option<String>
        +anyhow: bool
    }
    class Wasmtime {
        +Source src
        +Opts opts
        +import_interfaces: IndexMap<InterfaceId, ImportInterface>
        +exports: Exports
        +types: Types
        +sizes: SizeAlign
        +interface_names: HashMap<InterfaceId, InterfaceName>
        +generate(&mut Resolve, WorldId) -> String
    }
    class InterfaceName {
        <<enum>>
        Remapped { name_at_root: String, local_path: Vec<String> }
        Path(Vec<String>)
    }
    class ImportInterface {
        +contents: String
        +name: InterfaceName
        +all_func_flags: FunctionFlags
        +in_world: bool
    }
    class Exports {
        +fields: BTreeMap<String, ExportField>
        +modules: Vec<(String, InterfaceName)>
        +funcs: Vec<String>
    }
    class Types {
        // Internal type mapping structures
    }
    class Source {
        // Generated code buffer
    }

    Config --|> Opts : "contains"
    Config ..> Wasmtime : "calls generate with"
    Wasmtime --|> Opts : "uses"
    Wasmtime --|> Source : "writes to"
    Wasmtime --|> Types : "manages"
    Wasmtime --|> Exports : "manages"
    Wasmtime --|> InterfaceName : "uses for naming"
    Wasmtime --|> ImportInterface : "stores imported interfaces"

    Config : `bindgen!` macro input [crates/component-macro/src/bindgen.rs:15-21]()
    Opts : Configuration for code generation [crates/wit-bindgen/src/lib.rs:129-194]()
    Wasmtime : Main generator logic [crates/wit-bindgen/src/lib.rs:67-86]()
    InterfaceName : How interfaces are named in generated code [crates/wit-bindgen/src/lib.rs:41-64]()
    ImportInterface : Details of an imported interface [crates/wit-bindgen/src/lib.rs:88-94]()
    Exports : Details of exported items [crates/wit-bindgen/src/lib.rs:97-101]()
```
**Sources:** [crates/component-macro/src/bindgen.rs:15-21](), [crates/wit-bindgen/src/lib.rs:67-84](), [crates/wit-bindgen/src/lib.rs:127-192](), [crates/wit-bindgen/src/lib.rs:41-64](), [crates/wit-bindgen/src/lib.rs:88-94](), [crates/wit-bindgen/src/lib.rs:97-101]()

## Summary of Framework Differences

| Feature | Wiggle | WIT Bindgen |
| :--- | :--- | :--- |
| **IDL Format** | WITX (S-Expressions) | WIT |
| **Primary Target** | WASI Preview 1 | Component Model / Preview 2+ |
| **Memory Model** | Linear Memory (Raw offsets, `GuestPtr`) | Abstract Component Types, Canonical ABI |
| **Macro** | `from_witx!` [crates/wiggle/macro/src/lib.rs:141-156]() | `bindgen!` [crates/wasmtime/src/runtime/component/mod.rs:23-25]() |
| **Error Handling** | `UserErrorConversion` trait, `GuestError` [crates/wiggle/src/guest_error.rs:1-10]() | `Result<T, E>` mapping, `anyhow::Result` option [crates/wit-bindgen/src/lib.rs:184-186]() |
| **Ownership Control** | Implicit (copy/borrow based on WITX) | Explicit `Ownership` option (`Owning`, `Borrowing`) [crates/wit-bindgen/src/lib.rs:108-127]() |

**Sources:** [crates/wiggle/macro/src/lib.rs:5-46](), [crates/wit-bindgen/src/lib.rs:127-192](), [crates/wiggle/src/guest_error.rs:1-10](), [crates/wasmtime/src/runtime/component/mod.rs:23-25]()

---


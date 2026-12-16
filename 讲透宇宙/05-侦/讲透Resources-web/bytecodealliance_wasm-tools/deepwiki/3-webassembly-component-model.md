<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasm-tools · page 3 WebAssembly Component Model · fetched 2026-11-16 -->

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


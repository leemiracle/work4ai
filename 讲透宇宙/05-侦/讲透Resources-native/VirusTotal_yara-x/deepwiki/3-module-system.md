<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · page 3 Module System · fetched 2026-11-16 -->

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ModuleDeveloperGuide.md](docs/ModuleDeveloperGuide.md)
- [examples/custom-module/Cargo.lock](examples/custom-module/Cargo.lock)
- [examples/custom-module/Cargo.toml](examples/custom-module/Cargo.toml)
- [examples/custom-module/build.rs](examples/custom-module/build.rs)
- [examples/custom-module/proto/foobar.proto](examples/custom-module/proto/foobar.proto)
- [examples/custom-module/src/lib.rs](examples/custom-module/src/lib.rs)
- [examples/custom-module/tests/integration.rs](examples/custom-module/tests/integration.rs)
- [lib/src/modules/mod.rs](lib/src/modules/mod.rs)
- [lib/src/modules/protos/dotnet.proto](lib/src/modules/protos/dotnet.proto)
- [lib/src/modules/protos/elf.proto](lib/src/modules/protos/elf.proto)
- [lib/src/modules/protos/macho.proto](lib/src/modules/protos/macho.proto)
- [lib/src/modules/protos/pe.proto](lib/src/modules/protos/pe.proto)
- [lib/src/modules/protos/test_proto2.proto](lib/src/modules/protos/test_proto2.proto)
- [lib/src/modules/protos/test_proto3.proto](lib/src/modules/protos/test_proto3.proto)
- [lib/src/modules/protos/yara.proto](lib/src/modules/protos/yara.proto)
- [lib/src/modules/test_proto2/tests/mod.rs](lib/src/modules/test_proto2/tests/mod.rs)
- [lib/src/modules/tests.rs](lib/src/modules/tests.rs)
- [lib/src/types/func.rs](lib/src/types/func.rs)
- [lib/src/types/structure.rs](lib/src/types/structure.rs)
- [lib/src/variables.rs](lib/src/variables.rs)
- [ls/src/features/completion.rs](ls/src/features/completion.rs)
- [ls/src/tests/testdata/completion8.response.json](ls/src/tests/testdata/completion8.response.json)
- [ls/src/tests/testdata/signature_help2.response.json](ls/src/tests/testdata/signature_help2.response.json)
- [macros/src/wasm_export.rs](macros/src/wasm_export.rs)
- [proto-json/src/yara.proto](proto-json/src/yara.proto)
- [proto-yaml/build.rs](proto-yaml/build.rs)
- [proto-yaml/src/yara.proto](proto-yaml/src/yara.proto)
- [proto/src/yara.proto](proto/src/yara.proto)

</details>



This document covers YARA-X's extensible module system architecture, which allows analysis capabilities to be added through Protocol Buffer definitions and Rust implementations. The module system provides a framework for creating file format parsers and other analysis tools that integrate seamlessly with the YARA rule engine.

## Architecture Overview

The YARA-X module system uses Protocol Buffers as the interface definition language, with automatic code generation and runtime integration. This design ensures type safety, consistent serialization, and seamless integration with the core engine.

### Module System Components

```mermaid
graph TB
    subgraph "Definition Phase"
        A[".proto files"]
        B["yara.proto<br/>ModuleOptions"]
        C["FieldOptions<br/>EnumOptions"]
    end
    
    subgraph "Build Phase"
        D["lib/build.rs<br/>generate_module_files()"]
        E["protobuf_codegen::Codegen"]
        F["lib/src/modules/mod.rs<br/>protos submodule"]
    end
    
    subgraph "Runtime Phase"
        G["Struct::from_proto_descriptor_and_msg()"]
        H["RegisteredModule trait"]
        I["ScanContext"]
    end
    
    subgraph "Integration"
        J["WASM Runtime"]
        K["#[module_export] functions"]
        L["Rule Compilation"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    F --> G
    G --> H
    H --> I
    H --> J
    K --> J
    I --> L
    
    style D fill:#e1f5fe
    style G fill:#e1f5fe
```

**Module Lifecycle Flow**

The module system processes definitions through three distinct phases: definition using Protocol Buffers, build-time code generation via a custom pipeline, and runtime registration using the `inventory` crate for dynamic discovery.

Sources: [lib/src/modules/mod.rs:1-12](), [lib/src/modules/mod.rs:39-63](), [lib/src/types/structure.rs:124-141](), [proto/src/yara.proto:10-15]()

### Protocol Buffer Integration

The system uses standardized protobuf options to control module generation, field behavior, and integration with the YARA compiler.

```mermaid
graph LR
    subgraph "Module Definition [yara.proto]"
        A["ModuleOptions"]
        B["name: string"]
        C["root_message: string"]
        D["cargo_feature: string"]
    end
    
    subgraph "Field Annotations"
        F["FieldOptions"]
        G["name: string"]
        H["ignore: bool"]
        I["fmt: string"]
        J["acl: AclEntry[]"]
    end
    
    subgraph "Generated Code"
        K["lib/src/modules/mod.rs"]
        L["protos::generated"]
        M["Rust protobuf types"]
    end
    
    A --> B
    A --> C
    A --> D
    F --> G
    F --> H
    F --> I
    F --> J
    
    A --> K
    A --> L
    F --> M
```

**Protocol Buffer Configuration System**

Module developers define their data structures in `.proto` files. The `yara.module_options` [proto/src/yara.proto:10-14]() extension identifies a proto file as a YARA module and specifies its root message and associated Cargo feature.

Sources: [proto/src/yara.proto:10-104](), [lib/src/modules/mod.rs:6-12](), [lib/src/modules/protos/pe.proto:7-11]()

## Build-Time Code Generation

The module system uses a build-time pipeline to automatically include generated Rust code and register modules.

### Module Registration

Modules are registered using the `register_module!` macro, which utilizes the `inventory` crate to collect all implementations of the `RegisteredModule` trait at link time.

```rust
// Example registration in a module's Rust implementation
register_module!("my_module", MyModuleProto, main);
```

Sources: [lib/src/modules/mod.rs:111-148](), [lib/src/modules/mod.rs:151-155]()

### The Proto-to-Rust Pipeline

1.  **Parsing**: The build script identifies `.proto` files containing `yara.module_options`.
2.  **Codegen**: `protobuf_codegen` generates Rust structs for the protobuf messages.
3.  **Inclusion**: `lib/src/modules/mod.rs` includes the generated code based on the `generate-proto-code` feature flag.

Sources: [lib/src/modules/mod.rs:6-12](), [lib/src/modules/protos/test_proto2.proto:22-40]()

## Runtime Structure Creation

At runtime, the module system converts Protocol Buffer definitions into YARA-accessible structures using the `Struct` type system. This allows YARA rules to access module data using standard dot notation (e.g., `pe.entry_point`).

### Structure Conversion Process

The `Struct::from_proto_descriptor_and_msg` function [lib/src/types/structure.rs:122-123]() is the primary entry point for converting a protobuf message into a YARA `Struct`.

```mermaid
graph TB
    subgraph "Input"
        A["MessageDescriptor"]
        B["MessageDyn (Data)"]
    end
    
    subgraph "Processing"
        D["Struct::from_proto_descriptor_and_msg()"]
        E["Field Mapping"]
        F["Enum Processing"]
        G["Method/Function Lookup"]
    end
    
    subgraph "Field Types [RuntimeFieldType]"
        H["Singular"]
        I["Repeated (Array)"]
        J["Map"]
    end
    
    subgraph "Output"
        K["Struct"]
        L["StructField"]
        M["TypeValue"]
    end
    
    A --> D
    B --> D
    D --> E
    D --> F
    D --> G
    E --> H
    E --> I
    E --> J
    K --> L
    L --> M
```

Sources: [lib/src/types/structure.rs:328-449](), [lib/src/types/structure.rs:94-108](), [lib/src/types/structure.rs:757-795]()

### Type Mapping

Protobuf types are mapped to YARA's internal `TypeValue` system:

| Protobuf Type | YARA Type | Notes |
| :--- | :--- | :--- |
| `int32`, `int64`, `uint32`, `uint64` | `Integer` | Supports hex formatting via `fmt = "x"` |
| `float`, `double` | `Float` | |
| `bool` | `Bool` | |
| `string`, `bytes` | `String` | Supports `lowercase = true` option |
| `enum` | `Integer` | Mapped to enum constant values |
| `message` | `Struct` | Recursive conversion |
| `repeated` | `Array` | |
| `map<K, V>` | `Map` | |

Sources: [lib/src/types/structure.rs:757-795](), [lib/src/modules/protos/test_proto2.proto:63-162]()

## Field Options and Access Control

The module system provides extensive field-level configuration through Protocol Buffer options defined in `yara.proto`.

### Access Control List (ACL) System

The ACL system allows restricting field access based on compiler features. If a rule uses a field without the required feature enabled via `Compiler::enable_feature`, a compilation error is raised.

```mermaid
graph TB
    subgraph "ACL Definition [AclEntry]"
        A["accept_if: Vec<String>"]
        B["reject_if: Vec<String>"]
        C["error_title: String"]
        D["error_label: String"]
    end
    
    subgraph "Code Entities"
        E["lib/src/types/structure.rs::AclEntry"]
        F["proto/src/yara.proto::AclEntry"]
    end
    
    A & B & C & D --- E
    E --- F
```

Sources: [lib/src/types/structure.rs:25-74](), [proto/src/yara.proto:106-136](), [lib/src/modules/protos/test_proto2.proto:181-200]()

### Deprecation Notices

Fields can be marked as deprecated using the `deprecation_notice` option. This produces a compiler warning and can suggest a replacement.

Sources: [lib/src/types/structure.rs:77-91](), [proto/src/yara.proto:138-168](), [lib/src/modules/protos/pe.proto:95-99]()

## Module Developer Guide

To implement a new module in YARA-X:

1.  **Define the Proto**: Create a `.proto` file in `lib/src/modules/protos/`.
    *   Set `option (yara.module_options)`.
    *   Define the `root_message`.
2.  **Implement the Main Function**: Create a Rust function with the signature `fn main(data: &[u8], meta: Option<&[u8]>) -> Result<MyModuleProto, ModuleError>`.
    *   This function parses the input `data` and populates the protobuf struct.
3.  **Register the Module**: Use `register_module!` in the module's Rust file.
4.  **Export Functions (Optional)**: Use the `#[module_export]` macro to make Rust functions callable from YARA rules.
    *   Functions must use supported types (e.g., `i64`, `RuntimeString`, `Option<T>`).
    *   Names are mangled to include type information for overloading support.

### Function Mangling

YARA-X uses a mangling scheme to support function overloading and type safety in the WASM runtime. A mangled name follows the format: `func_name@arg1:type,arg2:type@return_type`.

Sources: [lib/src/types/func.rs:12-81](), [macros/src/wasm_export.rs:17-182]()

### Testing Modules

Modules are tested using "golden files". The test suite decodes `*.in.zip` files (containing Intel HEX encoded binaries), runs the module, and compares the output (serialized as YAML) against a `*.out` file.

Sources: [lib/src/modules/tests.rs:65-174]()

---


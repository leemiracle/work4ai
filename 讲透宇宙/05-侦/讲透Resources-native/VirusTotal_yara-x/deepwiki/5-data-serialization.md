<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · page 5 Data Serialization · fetched 2026-11-16 -->

# Data Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/dump.rs](cli/src/commands/dump.rs)
- [lib/src/modules/dotnet/tests/testdata/0224ad9739f5fa64a2a63e23ef6a0e3152020fc7964243fc845cad499d11f9ab.out](lib/src/modules/dotnet/tests/testdata/0224ad9739f5fa64a2a63e23ef6a0e3152020fc7964243fc845cad499d11f9ab.out)
- [lib/src/modules/dotnet/tests/testdata/0885cff80dd6e14559c6429a89d724d9f5553a34e0716a660376728b8987c61b.out](lib/src/modules/dotnet/tests/testdata/0885cff80dd6e14559c6429a89d724d9f5553a34e0716a660376728b8987c61b.out)
- [lib/src/modules/dotnet/tests/testdata/4a8e3e00ce7fd88da587fbb187e07985a2f69fe1b94f3a83cfbba4e4104c2b26.out](lib/src/modules/dotnet/tests/testdata/4a8e3e00ce7fd88da587fbb187e07985a2f69fe1b94f3a83cfbba4e4104c2b26.out)
- [lib/src/modules/dotnet/tests/testdata/605ebe5b5f4b94e1a73e0ad1162bd542e5cb948d1a4ea5a575a14d6b9d6ee849.out](lib/src/modules/dotnet/tests/testdata/605ebe5b5f4b94e1a73e0ad1162bd542e5cb948d1a4ea5a575a14d6b9d6ee849.out)
- [lib/src/modules/dotnet/tests/testdata/6d72a599724c4ff367b2c00b48030a62d286de5493c25c000a00f5fbc6e7b746.out](lib/src/modules/dotnet/tests/testdata/6d72a599724c4ff367b2c00b48030a62d286de5493c25c000a00f5fbc6e7b746.out)
- [lib/src/modules/dotnet/tests/testdata/86a1e48cfc843eabfe1b468ef9358c1068950f849c612ab808225b359db0bb8c.out](lib/src/modules/dotnet/tests/testdata/86a1e48cfc843eabfe1b468ef9358c1068950f849c612ab808225b359db0bb8c.out)
- [lib/src/modules/dotnet/tests/testdata/88d0d0692e675cd5fafb57db4f940e98d03e054ca2b88ef5a41f72b5787841b3.out](lib/src/modules/dotnet/tests/testdata/88d0d0692e675cd5fafb57db4f940e98d03e054ca2b88ef5a41f72b5787841b3.out)
- [lib/src/modules/dotnet/tests/testdata/984750efd1cb94e5ca7b366863af2092af954dad65df534bff603b9afcb49cd4.out](lib/src/modules/dotnet/tests/testdata/984750efd1cb94e5ca7b366863af2092af954dad65df534bff603b9afcb49cd4.out)
- [lib/src/modules/dotnet/tests/testdata/aa45a3468107612a58c6a348ec183961e411e056c31877cfb680f84e16c4fbb4.out](lib/src/modules/dotnet/tests/testdata/aa45a3468107612a58c6a348ec183961e411e056c31877cfb680f84e16c4fbb4.out)
- [lib/src/modules/dotnet/tests/testdata/efb93998279f5611e54d713b4de05a7ea44a67e95240b2a3b539fcc319aec0b6.in.zip](lib/src/modules/dotnet/tests/testdata/efb93998279f5611e54d713b4de05a7ea44a67e95240b2a3b539fcc319aec0b6.in.zip)
- [lib/src/modules/dotnet/tests/testdata/efb93998279f5611e54d713b4de05a7ea44a67e95240b2a3b539fcc319aec0b6.out](lib/src/modules/dotnet/tests/testdata/efb93998279f5611e54d713b4de05a7ea44a67e95240b2a3b539fcc319aec0b6.out)
- [lib/src/modules/protos/dotnet.proto](lib/src/modules/protos/dotnet.proto)
- [lib/src/modules/protos/elf.proto](lib/src/modules/protos/elf.proto)
- [lib/src/modules/protos/macho.proto](lib/src/modules/protos/macho.proto)
- [lib/src/modules/protos/pe.proto](lib/src/modules/protos/pe.proto)
- [lib/src/modules/protos/test_proto2.proto](lib/src/modules/protos/test_proto2.proto)
- [lib/src/modules/protos/test_proto3.proto](lib/src/modules/protos/test_proto3.proto)
- [lib/src/modules/protos/yara.proto](lib/src/modules/protos/yara.proto)
- [lib/src/modules/test_proto2/tests/mod.rs](lib/src/modules/test_proto2/tests/mod.rs)
- [lib/src/types/structure.rs](lib/src/types/structure.rs)
- [lib/src/variables.rs](lib/src/variables.rs)
- [proto-json/Cargo.toml](proto-json/Cargo.toml)
- [proto-json/build.rs](proto-json/build.rs)
- [proto-json/src/lib.rs](proto-json/src/lib.rs)
- [proto-json/src/tests/test.proto](proto-json/src/tests/test.proto)
- [proto-json/src/tests/testdata/1.in](proto-json/src/tests/testdata/1.in)
- [proto-json/src/tests/testdata/1.out](proto-json/src/tests/testdata/1.out)
- [proto-json/src/yara.proto](proto-json/src/yara.proto)
- [proto-yaml/Cargo.toml](proto-yaml/Cargo.toml)
- [proto-yaml/build.rs](proto-yaml/build.rs)
- [proto-yaml/src/lib.rs](proto-yaml/src/lib.rs)
- [proto-yaml/src/tests/testdata/1.in](proto-yaml/src/tests/testdata/1.in)
- [proto-yaml/src/tests/testdata/1.out](proto-yaml/src/tests/testdata/1.out)
- [proto-yaml/src/yara.proto](proto-yaml/src/yara.proto)
- [proto/Cargo.toml](proto/Cargo.toml)
- [proto/src/lib.rs](proto/src/lib.rs)
- [proto/src/yara.proto](proto/src/yara.proto)

</details>



YARA-X uses Protocol Buffers as the foundation for data serialization across all modules. This system enables structured data exchange between the core engine and external interfaces, with specialized serialization to human-readable formats like YAML and JSON. The serialization infrastructure supports custom formatting options, field validation, and automatic code generation.

For information about the core module system that generates this data, see [Module System](#3). For details about specific output formats in user interfaces, see [User Interfaces](#4).

## Protocol Buffer Infrastructure

YARA-X employs Protocol Buffers as the primary serialization format for module outputs. Each YARA module defines its data structure using `.proto` files, which are compiled into Rust code during the build process.

```mermaid
graph TD
    A["yara.proto"] --> B["Custom Options Registry"]
    C["pe.proto"] --> D["PE Module Schema"]
    E["macho.proto"] --> F["Mach-O Module Schema"]
    G["elf.proto"] --> H["ELF Module Schema"]
    
    B --> I["protobuf-codegen"]
    D --> I
    F --> I
    H --> I
    
    I --> J["Generated Rust Code"]
    J --> K["Module Structures"]
    K --> L["Runtime Serialization"]
    
    L --> M["Binary Protobuf"]
    L --> N["YAML Output"]
    L --> O["JSON Output"]
```

Sources: [lib/src/modules/protos/yara.proto:1-205](), [lib/src/modules/protos/pe.proto:1-11](), [lib/src/modules/protos/macho.proto:1-10](), [lib/src/modules/protos/elf.proto:1-10]()

### Base Schema Definition

The foundation of the serialization system is the `yara.proto` file, which defines custom options that extend Protocol Buffer capabilities. These options are used by the YARA-X compiler to determine how fields are exposed to rules and how they are formatted in outputs.

| Option Type | Purpose | Example |
|-------------|---------|---------|
| `module_options` | Module metadata and build configuration | `name: "pe", root_message: "pe.PE"` [proto/src/yara.proto:10-14]() |
| `field_options` | Field-level customization and formatting | `fmt = "x"` for hex formatting [proto/src/yara.proto:16-104]() |
| `enum_options` | Enum behavior control | `inline = true` for flat enums [proto/src/yara.proto:174-177]() |
| `deprecation_notice` | Warnings for deprecated fields | `text: "use bar instead"` [proto/src/yara.proto:164-169]() |

Sources: [proto/src/yara.proto:1-205](), [lib/src/modules/protos/yara.proto:1-205]()

### Module Schema Examples

Each file format module defines its protobuf schema with YARA-specific annotations. For example, the PE module uses `field_options` to specify hexadecimal formatting for addresses and timestamp formatting for file dates.

```mermaid
graph LR
    A["Module Proto"] --> B["Field Definitions"]
    B --> C["Data Types"]
    B --> D["Custom Options"]
    
    C --> E["Basic Types<br/>(int32, string, bytes)"]
    C --> F["Complex Types<br/>(nested messages, arrays)"]
    
    D --> G["Formatting<br/>(hex, timestamp, flags)"]
    D --> H["Access Control<br/>(feature gates)"]
    D --> I["Validation<br/>(lowercase, ignore)"]
```

Sources: [lib/src/modules/protos/pe.proto:31-49](), [lib/src/modules/protos/macho.proto:162-176](), [lib/src/modules/protos/elf.proto:157-159]()

## Custom Field Options and Formatting

The serialization system supports extensive field customization through Protocol Buffer extensions. These options are handled by the `yara-x-proto` crate to extract formatting metadata at runtime.

### Format Specifiers

Field values can be automatically formatted based on their semantic meaning. The `FieldFormat` enum in the `yara-x-proto` crate represents these choices.

```mermaid
graph TD
    A["Field Value"] --> B{"Format Type"}
    
    B -->|"fmt = x"| C["Hexadecimal<br/>0x1234"]
    B -->|"fmt = t"| D["Timestamp<br/>999999999 # 2001-09-09"]
    B -->|"fmt = flags:EnumName"| E["Flag Bits<br/>0x06 # FOO | BAR"]
    B -->|"default"| F["Decimal<br/>123"]
```

| Format | YAML Output Behavior | Use Case |
|--------|----------------------|----------|
| `x` | Serializes as hexadecimal number [proto-yaml/src/lib.rs:25-26]() | Memory addresses, magic numbers |
| `t` | Serializes as decimal with human-friendly comment [proto-yaml/src/lib.rs:28-30]() | File timestamps |
| `flag:ENUM` | Serializes as hex with symbolic flag names in comments [proto-yaml/src/lib.rs:32-35]() | Bit flags (e.g., PE characteristics) |

Sources: [proto-yaml/src/lib.rs:1-64](), [proto-yaml/src/lib.rs:138-175]()

### Access Control Lists (ACL)

Fields can be conditionally accessible based on compiler features. This is defined in `yara.proto` and implemented in the `Struct` type which handles symbol lookup during compilation.

```mermaid
graph TD
    A["Field Access Request"] --> B["Check ACL Entries"]
    B --> C{"Feature Enabled?"}
    
    C -->|"accept_if: foo"| D["Feature 'foo' Required"]
    C -->|"reject_if: bar"| E["Feature 'bar' Forbidden"]
    
    D --> F{"Condition Met?"}
    E --> F
    
    F -->|"Yes"| G["Allow Access"]
    F -->|"No"| H["Compilation Error<br/>with Custom Message"]
```

Sources: [lib/src/modules/protos/yara.proto:40-84](), [lib/src/types/structure.rs:25-74](), [lib/src/types/structure.rs:143-154]()

## YAML and JSON Serialization

YARA-X provides specialized crates (`proto-yaml` and `proto-json`) to convert Protocol Buffer messages to human-readable formats, primarily for the `yr dump` command.

### YAML Serialization Architecture

The `proto-yaml` crate uses the `protobuf` crate's reflection capabilities to traverse messages and apply custom YARA formatting.

```mermaid
graph LR
    A["Protobuf Message"] --> B["proto_yaml::Serializer"]
    B --> C["ReflectFieldRef"]
    C --> D["get_field_format()"]
    D --> E["print_integer_value()"]
    E --> F["YAML Output"]
```

The YAML serializer provides:
- Colored output via the `yansi` crate [proto-yaml/src/lib.rs:76-78]().
- Automatic indentation management [proto-yaml/src/lib.rs:101-105]().
- Inline comments for timestamps and bit flags [proto-yaml/src/lib.rs:160-168]().

Sources: [proto-yaml/src/lib.rs:96-135](), [proto-yaml/src/lib.rs:138-175]()

### JSON Serialization Architecture

The `proto-json` crate serializes protobuf messages to JSON, handling binary data and special types that standard JSON does not support natively.

```mermaid
graph LR
    A["Protobuf Message"] --> B["proto_json::Serializer"]
    B --> C["Type-Safe Conversion"]
    C --> D["Special Handling"]
    D --> E["JSON Output"]
    
    F["Binary Data"] --> G["Base64 Encoding"]
    H["Timestamps"] --> I["Structured Objects"]
```

JSON serialization specifics:
- `bytes` fields are encoded as Base64 objects: `{"encoding": "base64", "value": "..."}` [proto-json/src/tests/testdata/1.out:4]().
- `timestamp` fields include an encoding hint [proto-json/src/tests/testdata/1.out:28]().

Sources: [proto-json/src/tests/testdata/1.in:1-32](), [proto-json/src/tests/testdata/1.out:1-31]()

## Build System Integration

The build process for YARA-X modules relies on `protobuf-codegen` to transform `.proto` definitions into Rust code. This is managed by `build.rs` in the `lib` and `proto` crates.

### Code Generation Pipeline

```mermaid
graph TD
    A["Proto Files"] --> B["protobuf-codegen"]
    A --> C["protobuf-parse"]
    
    B --> D["Generated Rust Structs"]
    C --> E["Module Metadata"]
    
    D --> I["Runtime Protobuf Support"]
    E --> J["Conditional Compilation"]
```

The generated code includes support for `yara.module_options` which tells the scanner which message is the root of the module [lib/src/modules/protos/pe.proto:7-11]().

Sources: [lib/src/modules/protos/test_proto2.proto:22-40](), [proto-yaml/src/lib.rs:83]()

## Summary of Child Pages

For more technical depth, see the following sub-pages:
- [Protocol Buffers](#5.1) — Detailed look at the `proto` crate, custom options implementation, and the `FieldFormat` logic.
- [Serialization Formats](#5.2) — Implementation details of the `proto-json` and `proto-yaml` crates, including colorization and escaping logic.

Sources: [lib/src/types/structure.rs:94-108](), [proto-yaml/src/lib.rs:1-37]()

---


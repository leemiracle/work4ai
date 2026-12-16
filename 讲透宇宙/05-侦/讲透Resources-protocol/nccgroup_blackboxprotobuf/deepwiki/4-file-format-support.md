<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/blackboxprotobuf · page 4 File Format Support · fetched 2026-11-16 -->

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/blackboxprotobuf/lib/api.py](lib/blackboxprotobuf/lib/api.py)
- [lib/blackboxprotobuf/lib/protofile.py](lib/blackboxprotobuf/lib/protofile.py)

</details>



This document covers blackboxprotobuf's capabilities for working with different file formats and serialization methods. The library provides built-in support for converting between binary protobuf messages, human-readable JSON representations, and standard `.proto` definition files.

For information about the core encoding/decoding functionality, see [Message Processing Engine](#2.3). For details about the command-line interface for format conversion, see [Command Line Interface](#3.1).

## Overview

Blackboxprotobuf supports three primary file formats and conversion pathways:

- **Binary Protobuf**: Native protobuf message format (input/output)
- **JSON Representation**: Human-readable JSON format for message viewing and editing
- **Protocol Buffer Definition Files**: Standard `.proto` files for interoperability with other protobuf tools

The format support is implemented through the high-level API functions in the core library, providing seamless conversion between these formats while preserving type information and message structure.

## Format Conversion Architecture

The following diagram shows how the different file format handlers integrate with the core blackboxprotobuf library:

**File Format Integration Architecture**

```mermaid
graph TB
    subgraph "Input Sources"
        BinaryProto["Binary Protobuf<br/>(.pb files, network traffic)"]
        JSONFiles["JSON Files<br/>(human-readable format)"]
        ProtoFiles[".proto Files<br/>(type definitions)"]
    end
    
    subgraph "Core API Functions"
        DecodeMessage["decode_message()"]
        EncodeMessage["encode_message()"]
        ProtobufToJSON["protobuf_to_json()"]
        ProtobufFromJSON["protobuf_from_json()"]
        ImportProtofile["import_protofile()"]
        ExportProtofile["export_protofile()"]
    end
    
    subgraph "Format Processors"
        JSONTransform["_json_safe_transform()"]
        ProtoExport["export_proto()"]
        ProtoImport["import_proto()"]
        TypeMapping["PROTO_FILE_TYPE_MAP"]
    end
    
    subgraph "Core Processing"
        TypeDef["TypeDef System"]
        LengthDelim["length_delim encoding"]
        ConfigSystem["Config & known_types"]
    end
    
    subgraph "Output Formats"
        OutputBinary["Binary Protobuf"]
        OutputJSON["JSON Strings"]
        OutputProto[".proto Files"]
    end
    
    %% Input to API
    BinaryProto --> DecodeMessage
    BinaryProto --> ProtobufToJSON
    JSONFiles --> ProtobufFromJSON
    ProtoFiles --> ImportProtofile
    
    %% API to Processors
    ProtobufToJSON --> JSONTransform
    ProtobufFromJSON --> JSONTransform
    ExportProtofile --> ProtoExport
    ImportProtofile --> ProtoImport
    ProtoExport --> TypeMapping
    ProtoImport --> TypeMapping
    
    %% API to Core
    DecodeMessage --> TypeDef
    EncodeMessage --> TypeDef
    DecodeMessage --> LengthDelim
    EncodeMessage --> LengthDelim
    ImportProtofile --> ConfigSystem
    ExportProtofile --> ConfigSystem
    
    %% Core to Output
    EncodeMessage --> OutputBinary
    ProtobufToJSON --> OutputJSON
    ProtobufFromJSON --> OutputBinary
    ExportProtofile --> OutputProto
```

Sources: [lib/blackboxprotobuf/lib/api.py:65-308](), [lib/blackboxprotobuf/lib/protofile.py:99-502]()

## Format Conversion Flow

The conversion process between different formats follows a consistent pattern through the type definition system:

**Format Conversion Data Flow**

```mermaid
graph LR
    subgraph "Format Inputs"
        BinaryInput["Binary Protobuf<br/>bytes"]
        JSONInput["JSON String<br/>human-readable"]
        ProtoInput[".proto File<br/>type definitions"]
    end
    
    subgraph "Intermediate Representation"
        PythonDict["Python Dictionary<br/>(message data)"]
        TypeDefDict["TypeDef Dictionary<br/>(field definitions)"]
        KnownTypes["config.known_types<br/>(type registry)"]
    end
    
    subgraph "Core Transformations"
        JSONSafeTransform["_json_safe_transform()<br/>bytes ↔ latin1 strings"]
        SortOutput["_sort_output()<br/>field ordering"]
        ValidateTypedef["validate_typedef()<br/>consistency checks"]
        AnnotateTypedef["_annotate_typedef()<br/>example values"]
    end
    
    subgraph "Format Outputs"
        BinaryOutput["Binary Protobuf<br/>bytes"]
        JSONOutput["JSON String<br/>formatted"]
        ProtoOutput[".proto File<br/>type definitions"]
    end
    
    %% Input processing
    BinaryInput --> PythonDict
    BinaryInput --> TypeDefDict
    JSONInput --> PythonDict
    ProtoInput --> KnownTypes
    
    %% Intermediate transformations
    PythonDict --> JSONSafeTransform
    PythonDict --> SortOutput
    TypeDefDict --> ValidateTypedef
    TypeDefDict --> AnnotateTypedef
    
    %% Output generation
    PythonDict --> BinaryOutput
    JSONSafeTransform --> JSONOutput
    SortOutput --> JSONOutput
    KnownTypes --> ProtoOutput
    TypeDefDict --> ProtoOutput
```

Sources: [lib/blackboxprotobuf/lib/api.py:158-257](), [lib/blackboxprotobuf/lib/api.py:503-595]()

## JSON Conversion Support

The JSON conversion system provides human-readable representations of protobuf messages while preserving all type information needed for round-trip conversion.

### Key Functions

| Function | Purpose | Input | Output |
|----------|---------|--------|--------|
| `protobuf_to_json()` | Convert binary protobuf to JSON | `bytes`, optional `message_type` | `str` (JSON), `TypeDefDict` |
| `protobuf_from_json()` | Convert JSON back to binary protobuf | `str` (JSON), `message_type` | `bytes` |
| `_json_safe_transform()` | Handle bytes encoding for JSON compatibility | `Message`, `TypeDefDict`, `bool` | `Message` |
| `_sort_output()` | Sort fields by number for readability | `Message`, `TypeDefDict` | `Message` |

### Binary Data Handling

The JSON conversion system uses a special approach for handling binary data that cannot be directly represented in JSON:

- Binary fields are encoded using Latin1 encoding for JSON compatibility
- This allows arbitrary bytes to be represented as strings in JSON
- The encoding is reversible, preserving exact byte sequences
- ASCII characters remain readable in the JSON output

Sources: [lib/blackboxprotobuf/lib/api.py:158-209](), [lib/blackboxprotobuf/lib/api.py:503-595]()

## Protocol Buffer Definition File Support

The `.proto` file support enables interoperability with standard protobuf tools and provides a way to document message structures.

### Core Functions

| Function | Purpose | Input | Output |
|----------|---------|--------|--------|
| `import_protofile()` | Import type definitions from .proto file | filename, `save_to_known` flag | `Dict[str, TypeDefDict]` |
| `export_protofile()` | Export type definitions to .proto file | `message_types`, filename | None (writes file) |
| `import_proto()` | Core import implementation | `Config`, input source | `Dict[str, TypeDefDict]` |
| `export_proto()` | Core export implementation | `typedef_map`, output destination | `str` or None |

### Type Mapping

The system maintains bidirectional mappings between blackboxprotobuf types and standard protobuf types:

**BBP to Proto Mapping** (`PROTO_FILE_TYPE_MAP`):
- `uint` → `uint64`
- `int` → `int64`
- `bytes` → `bytes`
- `string` → `string`
- `packed_*` variants for repeated fields

**Proto to BBP Mapping** (`PROTO_FILE_TYPE_TO_BBP`):
- `int32`/`int64` → `int`
- `uint32`/`uint64` → `uint`
- `bool` → `uint`
- Standard protobuf types to BBP equivalents

### Limitations

The `.proto` file support has several limitations due to the "blackbox" nature of the tool:

- **Schema-less Operation**: Cannot infer all protobuf features from wire format alone
- **Packed Field Detection**: May incorrectly identify packed vs non-packed repeated fields
- **Import Dependencies**: Does not resolve `import` statements in .proto files
- **Complex Types**: Limited support for advanced protobuf features like `oneof`, `map`, etc.

Sources: [lib/blackboxprotobuf/lib/protofile.py:44-97](), [lib/blackboxprotobuf/lib/protofile.py:174-285]()

## Integration with Core Library

The file format support integrates tightly with the core blackboxprotobuf systems:

### Configuration Integration

- **Known Types Registry**: Type definitions from `.proto` files are stored in `config.known_types`
- **Default Configuration**: Uses `blackboxprotobuf.lib.config.default` when no config provided
- **Type Validation**: All imported types are validated using `validate_typedef()`

### Type System Integration

- **TypeDef Compatibility**: All formats convert to/from the standard `TypeDef` dictionary format
- **Field Ordering**: JSON output respects field numbering from type definitions
- **Name Mapping**: Supports both field numbers and named fields in JSON representation

### Error Handling

The format conversion system provides comprehensive error handling:

- `TypedefException`: Invalid type definitions or field structures
- `ProtofileException`: Malformed .proto files or unsupported syntax
- `EncoderException`/`DecoderException`: Issues during format conversion

Sources: [lib/blackboxprotobuf/lib/api.py:310-501](), [lib/blackboxprotobuf/lib/protofile.py:213-285]()

---


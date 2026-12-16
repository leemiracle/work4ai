<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/blackboxprotobuf · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [burp/README.md](burp/README.md)
- [burp/blackboxprotobuf/burp/user_funcs.py](burp/blackboxprotobuf/burp/user_funcs.py)
- [docs/TypeDefs.md](docs/TypeDefs.md)
- [lib/CLI.md](lib/CLI.md)
- [lib/README.md](lib/README.md)
- [lib/poetry.lock](lib/poetry.lock)
- [lib/pyproject.toml](lib/pyproject.toml)

</details>



This document provides a high-level introduction to the blackboxprotobuf repository, which is a comprehensive toolkit for working with Protocol Buffer (protobuf) messages without access to their original schema definitions (.proto files). The system enables security researchers, penetration testers, and reverse engineers to decode, modify, and re-encode protobuf messages through multiple interfaces including a Python library, command-line tool, Burp Suite extension, and mitmproxy addon.

For detailed information about specific components, see [Core Library](#2) for the Python API, [User Interfaces](#3) for CLI and plugin documentation, [File Format Support](#4) for working with .proto files and JSON conversion, and [Development Guide](#5) for contributing to the project.

## System Purpose

Blackboxprotobuf addresses the challenge of working with binary protobuf messages when the original `.proto` definition files are unavailable or inaccessible. Traditional protobuf tooling requires these schema files to decode messages into human-readable formats. This system performs intelligent type inference based on protobuf wire types and field content, enabling users to:

- Decode binary protobuf messages to JSON without schema definitions
- Modify decoded messages and re-encode them back to binary format  
- Analyze protobuf traffic in web applications and mobile apps
- Reverse engineer protobuf-based APIs and protocols
- Handle various payload encodings including gRPC framing and compression

**System Architecture**

```mermaid
graph TB
    subgraph "Core Library - blackboxprotobuf"
        API["API Layer<br/>decode_message, encode_message<br/>protobuf_to_json, validate_typedef"]
        TypeSystem["Type System<br/>TypeDef, FieldDef<br/>type inference"]
        Engine["Processing Engine<br/>length_delim, varint, fixed<br/>wire type handling"]
        Payloads["Payload Handlers<br/>gRPC, gzip, compression"]
    end
    
    subgraph "User Interfaces"
        CLI["CLI Tool<br/>bbpb command<br/>__main__.py"]
        Burp["Burp Extension<br/>BurpExtender<br/>ProtoBufEditorTab"]
        Mitmproxy["mitmproxy Addon<br/>BlackboxProtobufAddon<br/>content view"]
    end
    
    subgraph "File Formats"
        Binary["Binary Protobuf<br/>wire format"]
        JSON["JSON Format<br/>human-readable"]
        Proto[".proto Files<br/>schema definitions"]
    end
    
    API --> TypeSystem
    API --> Engine
    API --> Payloads
    TypeSystem --> Engine
    
    CLI --> API
    Burp --> API
    Mitmproxy --> API
    
    Engine <--> Binary
    API <--> JSON
    API <--> Proto
```

Sources: [README.md:1-47](), [lib/README.md:1-244](), [lib/pyproject.toml:1-35]()

## Core Components

The system is built around several key components that work together to provide protobuf processing capabilities:

**Core Library Structure**

```mermaid
graph TB
    subgraph "blackboxprotobuf Package"
        MainAPI["__init__.py<br/>decode_message()<br/>encode_message()<br/>protobuf_to_json()"]
        CLI["__main__.py<br/>CLI entry point<br/>argument parsing"]
    end
    
    subgraph "lib/ Directory"
        API["api.py<br/>main API functions<br/>validation logic"]
        Config["config.py<br/>Config class<br/>default_types"]
        TypeDefs["typedef.py<br/>TypeDef, FieldDef<br/>type definitions"]
    end
    
    subgraph "lib/types/"
        TypeMaps["type_maps.py<br/>encoder/decoder lookup<br/>type validation"]
        LengthDelim["length_delim.py<br/>message processing<br/>nested message handling"]
        Varint["varint.py<br/>variable integer encoding<br/>int, uint, sint types"]
        Fixed["fixed.py<br/>fixed-size types<br/>float, double, fixed32/64"]
    end
    
    subgraph "lib/payloads/"
        GRPC["grpc.py<br/>gRPC frame handling"]
        Gzip["gzip.py<br/>compression support"]
    end
    
    MainAPI --> API
    CLI --> API
    API --> Config
    API --> TypeDefs
    API --> TypeMaps
    TypeMaps --> LengthDelim
    TypeMaps --> Varint  
    TypeMaps --> Fixed
    LengthDelim --> GRPC
    LengthDelim --> Gzip
```

Sources: [lib/pyproject.toml:11-13](), [lib/README.md:64-67](), [lib/README.md:199-244]()

### Type Definition System

The heart of blackboxprotobuf is its type definition system, which maintains metadata about protobuf message structures. The system uses `TypeDef` and `FieldDef` classes to represent message schemas and performs type inference when schemas are unknown.

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| Wire Type Detection | Maps protobuf wire types to possible field types | `WIRETYPE_VARINT`, `WIRETYPE_FIXED64`, `WIRETYPE_LENGTH_DELIMITED` |
| Type Inference | Chooses default types based on wire types and content | `int`, `string`, `message`, `bytes` |
| Type Validation | Ensures type compatibility and consistency | `validate_typedef()` function |
| Message Processing | Encodes/decodes messages using type definitions | `length_delim` module processing |

Sources: [lib/README.md:111-127](), [docs/TypeDefs.md:1-419]()

### Processing Engine

The processing engine handles the low-level encoding and decoding of protobuf messages:

- **`length_delim` module**: Processes length-delimited fields including strings, bytes, and nested messages
- **`varint` module**: Handles variable-length integer encoding for `int`, `uint`, and `sint` types  
- **`fixed` module**: Processes fixed-size fields like `float`, `double`, `fixed32`, and `fixed64`
- **Payload handlers**: Support for gRPC framing, gzip compression, and other encodings

Sources: [lib/README.md:218-244]()

## User Interfaces

The system provides multiple interfaces for different use cases and workflows:

**Interface Overview**

```mermaid
graph LR
    subgraph "Command Line"
        BBPBCmd["bbpb command"]
        PythonM["python -m blackboxprotobuf"]
    end
    
    subgraph "Burp Suite"
        BurpExt["BurpExtender"]
        ProtoTab["ProtoBufEditorTab"]
        TypeTab["TypeDefinitionTab"]
    end
    
    subgraph "mitmproxy"
        Addon["BlackboxProtobufAddon"]
        ContentView["BlackboxProtobufView"]
        Commands["CLI Commands<br/>bbpb.edit, bbpb.edit_type"]
    end
    
    subgraph "Python Library"
        Import["import blackboxprotobuf"]
        APIFuncs["decode_message()<br/>encode_message()"]
    end
    
    BBPBCmd --> APIFuncs
    PythonM --> APIFuncs
    BurpExt --> APIFuncs
    Addon --> APIFuncs
```

Sources: [lib/CLI.md:1-147](), [burp/README.md:1-147](), [README.md:25-33]()

### CLI Tool

The `bbpb` command provides a scriptable interface for protobuf processing:

- **Decoding**: `cat data | bbpb -r` for simple JSON output
- **Encoding**: `cat message.json | bbpb -e` for binary output  
- **Type Management**: `-it` and `-ot` flags for type definition files
- **Payload Handling**: `-pe` flag for gRPC/gzip encoding options

Sources: [lib/CLI.md:29-147](), [lib/pyproject.toml:29-30]()

### Burp Suite Extension

The Burp extension integrates protobuf processing directly into HTTP traffic analysis:

- **`BurpExtender`**: Main extension class handling Burp integration
- **`ProtoBufEditorTab`**: Message editor for individual requests/responses
- **`TypeDefinitionTab`**: Global type management interface
- **`user_funcs.py`**: Customization hooks for application-specific handling

Sources: [burp/README.md:1-147](), [burp/blackboxprotobuf/burp/user_funcs.py:1-123]()

### mitmproxy Addon

The mitmproxy addon enables real-time protobuf traffic interception and modification:

- **`BlackboxProtobufAddon`**: Main addon class for mitmproxy integration
- **`BlackboxProtobufView`**: Content view for displaying protobuf messages
- **Interactive commands**: `bbpb.edit` and `bbpb.edit_type` for live editing

Sources: [README.md:32]()

## Key Concepts

### Wire Type System

Protobuf uses wire types to indicate how field data should be parsed. Blackboxprotobuf leverages this information for type inference:

| Wire Type | Default Type | Alternative Types |
|-----------|--------------|-------------------|
| `WIRETYPE_VARINT` | `int` | `uint`, `sint` |
| `WIRETYPE_FIXED64` | `fixed64` | `sfixed64`, `double` |
| `WIRETYPE_FIXED32` | `fixed32` | `sfixed32`, `float` |
| `WIRETYPE_LENGTH_DELIMITED` | Auto-detect | `message`, `string`, `bytes`, `packed_*` |

Sources: [lib/README.md:203-244](), [docs/TypeDefs.md:168-306]()

### Message Processing Flow

**Data Processing Pipeline**

```mermaid
graph LR
    Input["Binary Protobuf<br/>HTTP body, file, stdin"]
    Detect["Payload Detection<br/>find_decoders()<br/>gRPC, gzip detection"]
    Decode["Message Decoding<br/>decode_message()<br/>type inference"]
    TypeDef["Type Definition<br/>field metadata<br/>type information"]
    JSON["JSON Output<br/>protobuf_to_json()<br/>human-readable"]
    
    Modify["User Modification<br/>edit JSON<br/>change values"]
    Validate["Validation<br/>validate_typedef()<br/>consistency check"]
    Encode["Re-encoding<br/>encode_message()<br/>binary output"]
    Output["Binary Output<br/>modified protobuf"]
    
    Input --> Detect
    Detect --> Decode
    Decode --> TypeDef
    TypeDef --> JSON
    JSON --> Modify
    Modify --> Validate
    Validate --> Encode
    Encode --> Output
```

Sources: [lib/README.md:69-109](), [lib/README.md:128-154]()

### Configuration System

The `Config` class allows customization of processing behavior:

- **`known_types`**: Named type definitions for reuse across messages
- **`default_binary_type`**: Default type for binary fields (`bytes`, `bytes_hex`)  
- **`default_types`**: Override default type selection per wire type
- **Global vs. local configuration**: API functions accept config objects or use global defaults

Sources: [lib/README.md:171-197]()

---


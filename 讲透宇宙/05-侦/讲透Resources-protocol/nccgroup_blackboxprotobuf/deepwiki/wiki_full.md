# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burp/blackboxprotobuf/__init__.py](burp/blackboxprotobuf/__init__.py)
- [burp/blackboxprotobuf/burp/editor.py](burp/blackboxprotobuf/burp/editor.py)
- [burp/blackboxprotobuf/burp/extender.py](burp/blackboxprotobuf/burp/extender.py)
- [burp/blackboxprotobuf/burp/typedef_editor.py](burp/blackboxprotobuf/burp/typedef_editor.py)
- [burp/blackboxprotobuf/burp/typedef_tab.py](burp/blackboxprotobuf/burp/typedef_tab.py)
- [lib/blackboxprotobuf/lib/api.py](lib/blackboxprotobuf/lib/api.py)
- [lib/blackboxprotobuf/lib/types/length_delim.py](lib/blackboxprotobuf/lib/types/length_delim.py)
- [mitmproxy/README.md](mitmproxy/README.md)
- [mitmproxy/bbpb.py](mitmproxy/bbpb.py)

</details>



This page provides a detailed explanation of how the major components of the blackboxprotobuf system fit together and interact. The system is designed as a modular architecture with a shared core library that provides protobuf processing capabilities to multiple user interfaces and tools.

For information about the individual API functions and their usage, see [Main API Functions](#2.1). For details about the type definition system implementation, see [Type Definition System](#2.2).

## Overview

The blackboxprotobuf system follows a layered architecture where a core Python library provides the fundamental protobuf processing capabilities, while multiple user interfaces provide different ways to interact with the system. The architecture is designed to handle protobuf messages without requiring schema definitions, using type inference and user-defined type definitions.

```mermaid
graph TB
    subgraph "Core Library"
        CoreAPI["blackboxprotobuf.lib.api"]
        TypeSystem["Type Definition System"]
        MessageEngine["Message Processing Engine"]
        PayloadHandlers["Payload Handlers"]
    end
    
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        BurpExt["Burp Suite Extension"]
        MitmProxy["mitmproxy Addon"]
    end
    
    subgraph "External Integration"
        ProtoFiles[".proto Files"]
        JSONFormat["JSON Format"]
        BinaryProtobuf["Binary Protobuf"]
    end
    
    CoreAPI --> TypeSystem
    CoreAPI --> MessageEngine
    CoreAPI --> PayloadHandlers
    
    CLI --> CoreAPI
    BurpExt --> CoreAPI
    MitmProxy --> CoreAPI
    
    CoreAPI <--> ProtoFiles
    CoreAPI <--> JSONFormat
    CoreAPI <--> BinaryProtobuf
```

**System Architecture Overview**

The system consists of three main architectural layers that work together to provide comprehensive protobuf processing capabilities.

Sources: [lib/blackboxprotobuf/lib/api.py:1-64](), [burp/blackboxprotobuf/burp/extender.py:1-130](), [mitmproxy/bbpb.py:1-643]()

## Core Library Architecture

The core library is implemented in Python and provides the fundamental protobuf processing capabilities. It is structured into several key components that handle different aspects of message processing.

```mermaid
graph TB
    subgraph "High-Level API Layer"
        DecodeMsg["decode_message()"]
        EncodeMsg["encode_message()"]
        JSONConv["protobuf_to_json() / protobuf_from_json()"]
        ProtoImport["import_protofile() / export_protofile()"]
        ValidateType["validate_typedef()"]
    end
    
    subgraph "Type System"
        TypeDef["TypeDef Classes"]
        FieldDef["FieldDef Classes"]
        Config["Config Management"]
        TypeMaps["type_maps"]
    end
    
    subgraph "Message Processing Engine"
        LengthDelim["length_delim.py"]
        Varint["varint.py"]
        Fixed["fixed.py"]
        PayloadLayer["payloads.py"]
    end
    
    subgraph "Supporting Systems"
        Exceptions["Exception Hierarchy"]
        TypeValidation["Type Validation"]
    end
    
    DecodeMsg --> TypeDef
    EncodeMsg --> TypeDef
    JSONConv --> TypeDef
    DecodeMsg --> LengthDelim
    EncodeMsg --> LengthDelim
    
    TypeDef --> TypeMaps
    TypeDef --> FieldDef
    Config --> TypeMaps
    
    LengthDelim --> Varint
    LengthDelim --> Fixed
    LengthDelim --> PayloadLayer
    
    LengthDelim --> Exceptions
    ValidateType --> TypeValidation
```

**Core Library Internal Architecture**

The core library uses a layered design where high-level API functions coordinate between the type system and message processing engine.

### API Layer

The high-level API layer provides the main entry points for users of the library. The primary functions are implemented in `api.py`:

- `decode_message()` - Converts binary protobuf to Python dictionaries
- `encode_message()` - Converts Python dictionaries back to binary protobuf
- `protobuf_to_json()` / `protobuf_from_json()` - Handles JSON serialization
- `validate_typedef()` - Validates type definitions for consistency

### Type System

The type system manages message structure definitions and field type mappings. Key components include:

- `TypeDef` and `FieldDef` classes for representing message structures
- `Config` class for managing default types and known message definitions
- Type validation and inference logic

### Message Processing Engine

The message processing engine handles the low-level binary protobuf encoding and decoding. The main component is `length_delim.py` which:

- Parses protobuf wire format using `decode_message()` and `encode_message()`
- Handles field grouping and wire type detection
- Manages repeated fields and packed encodings
- Coordinates with specialized handlers for different data types

Sources: [lib/blackboxprotobuf/lib/api.py:65-111](), [lib/blackboxprotobuf/lib/types/length_delim.py:155-206](), [lib/blackboxprotobuf/lib/types/length_delim.py:280-337]()

## User Interface Integration

The system provides three main user interfaces that integrate with the core library through well-defined APIs. Each interface provides different capabilities suited to specific use cases.

```mermaid
graph TB
    subgraph "Burp Suite Integration"
        BurpExtender["BurpExtender"]
        EditorTab["ProtoBufEditorTab"]
        TypedefTab["TypeDefinitionTab"]
        EditorFactory["ProtoBufEditorTabFactory"]
    end
    
    subgraph "mitmproxy Integration"
        BlackboxAddon["BlackboxProtobufAddon"]
        ContentView["BlackboxProtobufView"]
        Commands["Command System"]
        ProjectMgmt["Project Management"]
    end
    
    subgraph "CLI Interface"
        MainModule["__main__.py"]
        ArgumentParser["Argument Processing"]
        PayloadHandling["Payload Encoding Support"]
    end
    
    subgraph "Shared Core"
        CoreLib["blackboxprotobuf.lib"]
    end
    
    BurpExtender --> EditorFactory
    EditorFactory --> EditorTab
    BurpExtender --> TypedefTab
    EditorTab --> CoreLib
    TypedefTab --> CoreLib
    
    BlackboxAddon --> ContentView
    BlackboxAddon --> Commands
    BlackboxAddon --> ProjectMgmt
    ContentView --> CoreLib
    Commands --> CoreLib
    
    MainModule --> ArgumentParser
    ArgumentParser --> PayloadHandling
    PayloadHandling --> CoreLib
```

**User Interface Integration Architecture**

Each user interface provides specialized functionality while sharing the same core library for protobuf processing.

### Burp Suite Extension

The Burp Suite extension provides integrated protobuf editing capabilities within the Burp Suite web application security testing tool:

- `BurpExtender` - Main extension class that registers components
- `ProtoBufEditorTab` - Message editor tab for individual HTTP requests/responses
- `TypeDefinitionTab` - Suite-level tab for managing saved type definitions
- `ProtoBufEditorTabFactory` - Creates editor instances for each message

Key features include automatic protobuf detection, JSON-based message editing, and persistent type definition storage.

### mitmproxy Addon

The mitmproxy addon provides protobuf processing capabilities for the mitmproxy HTTP proxy:

- `BlackboxProtobufAddon` - Main addon class with command handlers
- `BlackboxProtobufView` - Content view for automatic protobuf display
- Command system for editing messages and type definitions
- Project file management for persistent type storage

The addon supports both passive viewing and active editing of protobuf messages in HTTP traffic.

### Command Line Interface

The CLI provides command-line access to core protobuf processing functions:

- Direct encoding/decoding of protobuf messages
- JSON conversion capabilities
- Support for different payload encodings (gRPC, gzip)
- File-based input/output operations

Sources: [burp/blackboxprotobuf/burp/extender.py:49-130](), [burp/blackboxprotobuf/burp/editor.py:70-175](), [mitmproxy/bbpb.py:61-126]()

## Data Flow and Processing Pipeline

The system processes protobuf messages through a structured pipeline that handles payload detection, type resolution, and message transformation.

```mermaid
graph LR
    subgraph "Input Processing"
        HTTPTraffic["HTTP Traffic"]
        CLIInput["CLI Input"]
        BinaryData["Binary Data"]
    end
    
    subgraph "Payload Detection"
        PayloadDetect["payloads.find_decoders()"]
        GRPCDecode["gRPC Decoder"]
        GzipDecode["gzip Decoder"]
        RawDecoder["Raw Decoder"]
    end
    
    subgraph "Type Resolution"
        TypeInference["Type Inference"]
        KnownTypes["Known Types Lookup"]
        TypeDefResolution["TypeDef Resolution"]
    end
    
    subgraph "Message Processing"
        MessageDecode["decode_message()"]
        JSONConvert["protobuf_to_json()"]
        UserEdit["User Editing"]
        MessageEncode["encode_message()"]
    end
    
    subgraph "Output Generation"
        PayloadEncode["Payload Encoding"]
        HTTPOutput["HTTP Output"]
        CLIOutput["CLI Output"]
    end
    
    HTTPTraffic --> PayloadDetect
    CLIInput --> PayloadDetect
    BinaryData --> PayloadDetect
    
    PayloadDetect --> GRPCDecode
    PayloadDetect --> GzipDecode
    PayloadDetect --> RawDecoder
    
    GRPCDecode --> TypeInference
    GzipDecode --> TypeInference
    RawDecoder --> TypeInference
    
    TypeInference --> KnownTypes
    KnownTypes --> TypeDefResolution
    
    TypeDefResolution --> MessageDecode
    MessageDecode --> JSONConvert
    JSONConvert --> UserEdit
    UserEdit --> MessageEncode
    
    MessageEncode --> PayloadEncode
    PayloadEncode --> HTTPOutput
    PayloadEncode --> CLIOutput
```

**Data Flow and Processing Pipeline**

The processing pipeline handles the complete flow from binary input to structured output with multiple stages for payload detection and type resolution.

### Payload Detection and Decoding

The system uses `payloads.find_decoders()` to automatically detect and handle different payload encodings:

- **gRPC Frame Decoding** - Handles gRPC-specific framing and headers
- **gzip Decompression** - Automatically decompresses gzip-encoded payloads
- **Raw Protobuf** - Processes unencoded binary protobuf data

### Type Resolution Process

Type resolution involves several strategies to determine the correct field types:

1. **Known Types Lookup** - Checks saved type definitions for the endpoint
2. **Type Inference** - Analyzes wire types to infer field types
3. **Anonymous Type Creation** - Creates new type definitions for unknown structures

### Message Processing Workflow

The core message processing follows a consistent workflow:

1. **Binary to Dictionary** - `decode_message()` converts binary to Python dictionaries
2. **JSON Conversion** - `protobuf_to_json()` creates human-readable JSON
3. **User Editing** - Users can modify the JSON representation
4. **Re-encoding** - `encode_message()` converts back to binary protobuf

Sources: [lib/blackboxprotobuf/lib/types/length_delim.py:280-337](), [lib/blackboxprotobuf/lib/types/length_delim.py:489-628](), [lib/blackboxprotobuf/lib/api.py:158-209]()

## Configuration and Type Management

The system provides comprehensive configuration management and type definition persistence across different user interfaces.

```mermaid
graph TB
    subgraph "Configuration System"
        Config["Config Class"]
        DefaultConfig["default_config"]
        KnownTypes["known_types Dictionary"]
        DefaultTypes["Default Wire Types"]
    end
    
    subgraph "Type Storage"
        BurpStorage["Burp Extension Settings"]
        MitmStorage["mitmproxy Project Files"]
        CLIStorage["File-based Storage"]
    end
    
    subgraph "Type Definition Management"
        TypeDef["TypeDef Classes"]
        FieldDef["FieldDef Classes"]
        TypeValidation["validate_typedef()"]
        TypeSerialization["JSON Serialization"]
    end
    
    Config --> KnownTypes
    Config --> DefaultTypes
    DefaultConfig --> Config
    
    BurpStorage --> KnownTypes
    MitmStorage --> KnownTypes
    CLIStorage --> KnownTypes
    
    TypeDef --> TypeValidation
    FieldDef --> TypeValidation
    TypeValidation --> TypeSerialization
    TypeSerialization --> KnownTypes
```

**Configuration and Type Management Architecture**

The system uses a shared configuration model with interface-specific persistence mechanisms.

### Global Configuration

The `Config` class manages system-wide settings:

- **Default Types** - Wire type to field type mappings
- **Known Types** - Named message type definitions
- **Processing Options** - Field ordering, binary handling preferences

### Type Definition Persistence

Each user interface provides its own persistence mechanism:

- **Burp Suite** - Uses extension settings API for persistent storage
- **mitmproxy** - Project files with JSON serialization
- **CLI** - File-based import/export of type definitions

### Type Validation System

The `validate_typedef()` function ensures type definition consistency:

- Field number validation and uniqueness checks
- Wire type compatibility validation
- Recursive validation of nested message types
- Field name validation against naming conventions

Sources: [lib/blackboxprotobuf/lib/api.py:313-501](), [burp/blackboxprotobuf/burp/extender.py:94-111](), [mitmproxy/bbpb.py:104-122]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/TypeDefs.md](docs/TypeDefs.md)
- [lib/blackboxprotobuf/lib/api.py](lib/blackboxprotobuf/lib/api.py)

</details>



This document explains the fundamental concepts underlying blackboxprotobuf's approach to working with Protocol Buffers without schema definitions. It covers the core abstractions, data structures, and processing model that enable "blackbox" protobuf analysis.

For implementation details of the main API functions, see [Main API Functions](#2.1). For comprehensive documentation of the type system, see [Type Definition System](#2.2).

## The Blackbox Approach

Blackboxprotobuf implements a "blackbox" methodology for working with Protocol Buffer messages when the original `.proto` schema definition is unavailable. Unlike traditional protobuf workflows that require compile-time schema knowledge, this approach reconstructs type information dynamically from the binary wire format.

```mermaid
graph TB
    subgraph "Traditional Protobuf Workflow"
        ProtoFile[".proto Schema"]
        Compiler["protoc Compiler"]
        GeneratedCode["Generated Code"]
        ProtoFile --> Compiler
        Compiler --> GeneratedCode
    end
    
    subgraph "Blackbox Protobuf Workflow"
        BinaryData["Binary Protobuf Data"]
        WireAnalysis["Wire Type Analysis"]
        TypeInference["Type Inference"]
        TypeDef["Type Definition"]
        BinaryData --> WireAnalysis
        WireAnalysis --> TypeInference
        TypeInference --> TypeDef
    end
    
    subgraph "Common Operations"
        Decode["decode_message()"]
        Encode["encode_message()"]
        JSONConvert["protobuf_to_json()"]
    end
    
    GeneratedCode --> Decode
    TypeDef --> Decode
    Decode --> Encode
    TypeDef --> Encode
    Decode --> JSONConvert
```

The blackbox approach enables analysis of protobuf traffic in scenarios where schemas are unavailable, such as mobile application testing, reverse engineering, and forensic analysis.

Sources: [lib/blackboxprotobuf/lib/api.py:1-18](), [README.md:6-24]()

## Type Definitions

Type definitions (`TypeDef`) are the central data structure used by blackboxprotobuf to store metadata about protobuf messages and their fields. They serve as a bridge between the binary wire format and human-readable field information.

### TypeDef Structure

```mermaid
graph TB
    subgraph "TypeDef Structure"
        TypeDefDict["TypeDefDict"]
        FieldNum1["Field Number '1'"]
        FieldNum2["Field Number '2'"]
        FieldNumN["Field Number 'N'"]
        
        TypeDefDict --> FieldNum1
        TypeDefDict --> FieldNum2
        TypeDefDict --> FieldNumN
    end
    
    subgraph "Field Definition (FieldDef)"
        FieldDef["FieldDefDict"]
        TypeField["type: 'string'"]
        NameField["name: 'email'"]
        MessageTypedef["message_typedef: {...}"]
        AltTypedefs["alt_typedefs: {...}"]
        
        FieldDef --> TypeField
        FieldDef --> NameField
        FieldDef --> MessageTypedef
        FieldDef --> AltTypedefs
    end
    
    FieldNum1 --> FieldDef
```

| Field | Required | Purpose |
|-------|----------|---------|
| `type` | Yes | BBPB type name (e.g., `string`, `int`, `message`) |
| `name` | No | Human-readable field name |
| `message_typedef` | For `message` types | Nested type definition |
| `message_type_name` | Alternative to `message_typedef` | Reference to `config.known_types` |
| `alt_typedefs` | No | Alternative type definitions for polymorphic fields |

Sources: [lib/blackboxprotobuf/lib/api.py:6-17](), [docs/TypeDefs.md:37-58]()

### TypeDef Usage Patterns

The type definition serves different roles during decoding and encoding operations:

```mermaid
graph LR
    subgraph "Decoding Process"
        BinaryInput["Binary Data"]
        OptionalTypeDef["TypeDef (Optional)"]
        DecodeMessage["decode_message()"]
        DecodedData["Python Dict"]
        ReturnedTypeDef["Updated TypeDef"]
        
        BinaryInput --> DecodeMessage
        OptionalTypeDef --> DecodeMessage
        DecodeMessage --> DecodedData
        DecodeMessage --> ReturnedTypeDef
    end
    
    subgraph "Encoding Process"
        PythonDict["Python Dict"]
        RequiredTypeDef["TypeDef (Required)"]
        EncodeMessage["encode_message()"]
        BinaryOutput["Binary Data"]
        
        PythonDict --> EncodeMessage
        RequiredTypeDef --> EncodeMessage
        EncodeMessage --> BinaryOutput
    end
```

During decoding, the `TypeDef` is optional and helps guide type interpretation. During encoding, it is mandatory and defines the exact binary representation.

Sources: [lib/blackboxprotobuf/lib/api.py:65-110](), [lib/blackboxprotobuf/lib/api.py:113-155]()

## Wire Types and Type Inference

Protocol Buffers encode type information using "wire types" - low-level indicators that specify how to parse field length and structure. Blackboxprotobuf maps these wire types to specific BBPB types through an inference process.

### Wire Type Mapping

```mermaid
graph TB
    subgraph "Wire Types"
        Varint["VARINT (0)"]
        Fixed64["FIXED64 (1)"]
        LengthDelim["LENGTH_DELIMITED (2)"]
        Fixed32["FIXED32 (5)"]
    end
    
    subgraph "BBPB Type Inference"
        VarintTypes["int (default)<br/>uint<br/>sint"]
        Fixed64Types["fixed64 (default)<br/>sfixed64<br/>double"]
        LengthTypes["message (try first)<br/>string (fallback)<br/>bytes (final fallback)<br/>packed_* types"]
        Fixed32Types["fixed32 (default)<br/>sfixed32<br/>float"]
    end
    
    Varint --> VarintTypes
    Fixed64 --> Fixed64Types
    LengthDelim --> LengthTypes
    Fixed32 --> Fixed32Types
```

The type inference process follows a hierarchy of attempts for `LENGTH_DELIMITED` fields:

1. **Message Detection**: Attempt to parse as nested protobuf message
2. **String Fallback**: Try UTF-8 string decoding
3. **Bytes Fallback**: Raw binary data storage

Sources: [docs/TypeDefs.md:168-193](), [docs/TypeDefs.md:271-306]()

### Type Validation and Constraints

Type modifications must preserve wire type compatibility. The `validate_typedef()` function enforces these constraints:

```mermaid
graph TB
    subgraph "Type Validation Rules"
        WireTypeCheck["Wire Type Compatibility"]
        FieldNameCheck["Field Name Uniqueness"]
        FieldNumberCheck["Field Number Validation"]
        MessageTypeCheck["Message Type Resolution"]
        
        ValidateTypedef["validate_typedef()"]
        ValidateTypedef --> WireTypeCheck
        ValidateTypedef --> FieldNameCheck
        ValidateTypedef --> FieldNumberCheck
        ValidateTypedef --> MessageTypeCheck
    end
    
    subgraph "Valid Type Conversions"
        VarintConversions["int ↔ uint ↔ sint"]
        Fixed32Conversions["fixed32 ↔ sfixed32 ↔ float"]
        Fixed64Conversions["fixed64 ↔ sfixed64 ↔ double"]
        
        WireTypeCheck --> VarintConversions
        WireTypeCheck --> Fixed32Conversions
        WireTypeCheck --> Fixed64Conversions
    end
```

Sources: [lib/blackboxprotobuf/lib/api.py:313-501]()

## Message Processing Pipeline

The core message processing pipeline handles the transformation between binary protobuf data and Python dictionary representations through a multi-stage process.

### Decode Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        BinaryInput["bytes"]
        BufferCheck["isinstance(buf, bytearray)"]
        EnsureBinary["six.ensure_binary()"]
        
        BinaryInput --> BufferCheck
        BufferCheck --> EnsureBinary
    end
    
    subgraph "Type Resolution"
        MessageType["message_type parameter"]
        StringCheck["isinstance(message_type, str)"]
        KnownTypesLookup["config.known_types"]
        TypeDefCreation["TypeDef.from_dict()"]
        
        MessageType --> StringCheck
        StringCheck --> KnownTypesLookup
        KnownTypesLookup --> TypeDefCreation
    end
    
    subgraph "Core Processing"
        LengthDelimDecode["length_delim.decode_message()"]
        ValueExtraction["value, typedef, _, _"]
        
        EnsureBinary --> LengthDelimDecode
        TypeDefCreation --> LengthDelimDecode
        LengthDelimDecode --> ValueExtraction
    end
    
    subgraph "Output Generation"
        ReturnTuple["(value, typedef.to_dict())"]
        ValueExtraction --> ReturnTuple
    end
```

The decode process handles multiple input formats and produces both the decoded message and an updated type definition.

Sources: [lib/blackboxprotobuf/lib/api.py:65-110]()

### Encode Pipeline

```mermaid
graph TB
    subgraph "Input Validation"
        PythonDict["Python Dictionary"]
        MessageTypeInput["message_type parameter"]
        TypeValidation["Type Definition Validation"]
        
        PythonDict --> TypeValidation
        MessageTypeInput --> TypeValidation
    end
    
    subgraph "Type Resolution"
        StringTypeCheck["isinstance(message_type, str)"]
        KnownTypesResolve["config.known_types lookup"]
        TypeDefFromDict["TypeDef.from_dict()"]
        
        TypeValidation --> StringTypeCheck
        StringTypeCheck --> KnownTypesResolve
        KnownTypesResolve --> TypeDefFromDict
    end
    
    subgraph "Encoding Process"
        LengthDelimEncode["length_delim.encode_message()"]
        BytesConversion["bytes() conversion"]
        
        TypeDefFromDict --> LengthDelimEncode
        PythonDict --> LengthDelimEncode
        LengthDelimEncode --> BytesConversion
    end
    
    subgraph "Output"
        BinaryOutput["bytes"]
        BytesConversion --> BinaryOutput
    end
```

The encode process requires a complete type definition and validates all fields are properly typed before binary conversion.

Sources: [lib/blackboxprotobuf/lib/api.py:113-155]()

## Configuration and Extensibility

The `Config` system provides extensibility for customizing default types, managing known message definitions, and configuring processing behavior.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Config Object Structure"
        Config["Config"]
        DefaultTypes["default_types"]
        KnownTypes["known_types"]
        DefaultBinaryType["default_binary_type"]
        PreserveFieldOrder["preserve_field_order"]
        
        Config --> DefaultTypes
        Config --> KnownTypes
        Config --> DefaultBinaryType
        Config --> PreserveFieldOrder
    end
    
    subgraph "Default Type Mapping"
        WireTypeKey["Wire Type → BBPB Type"]
        VarintDefault["VARINT → 'int'"]
        Fixed32Default["FIXED32 → 'fixed32'"]
        Fixed64Default["FIXED64 → 'fixed64'"]
        LengthDelimDefault["LENGTH_DELIMITED → fallback logic"]
        
        DefaultTypes --> WireTypeKey
        WireTypeKey --> VarintDefault
        WireTypeKey --> Fixed32Default
        WireTypeKey --> Fixed64Default
        WireTypeKey --> LengthDelimDefault
    end
    
    subgraph "Known Types Registry"
        MessageTypeNames["Message Type Names"]
        TypeDefStorage["TypeDef Storage"]
        TypeReuse["Cross-Message Type Reuse"]
        
        KnownTypes --> MessageTypeNames
        MessageTypeNames --> TypeDefStorage
        TypeDefStorage --> TypeReuse
    end
```

The configuration system allows customization of type inference behavior and provides a registry for reusable message type definitions.

Sources: [lib/blackboxprotobuf/lib/api.py:47](), [lib/blackboxprotobuf/lib/api.py:89-91](), [docs/TypeDefs.md:308-338]()

### API Integration Points

The configuration system integrates with all major API functions through optional `config` parameters:

| Function | Config Usage |
|----------|--------------|
| `decode_message()` | Default types, known types lookup |
| `encode_message()` | Known types resolution |
| `protobuf_to_json()` | Default types, known types, JSON formatting |
| `protobuf_from_json()` | Known types resolution |
| `validate_typedef()` | Known types validation |

This design enables consistent behavior across the API while maintaining flexibility for specialized use cases.

Sources: [lib/blackboxprotobuf/lib/api.py:65-310]()

---

# Page: Core Library

# Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CLI.md](lib/CLI.md)
- [lib/blackboxprotobuf/lib/api.py](lib/blackboxprotobuf/lib/api.py)
- [lib/poetry.lock](lib/poetry.lock)
- [lib/pyproject.toml](lib/pyproject.toml)

</details>



The Core Library is the main Python package that provides the fundamental functionality for working with Protocol Buffer messages without schema definitions. This library implements the "blackbox" approach to protobuf analysis, allowing users to decode, analyze, and re-encode protobuf messages based on wire type inference and user-defined type definitions.

For information about using the command-line interface, see [Command Line Interface](#3.1). For details about the Burp Suite and mitmproxy integrations, see [User Interfaces](#3).

## Architecture Overview

The Core Library is organized into several interconnected modules that work together to provide a complete protobuf analysis solution:

```mermaid
graph TB
    subgraph "High-Level API Layer"
        api["api.py<br/>decode_message()<br/>encode_message()<br/>protobuf_to_json()<br/>protobuf_from_json()"]
        protofile["protofile.py<br/>import_protofile()<br/>export_protofile()"]
        validation["validate_typedef()"]
    end
    
    subgraph "Type System Core"
        typedef["typedef.py<br/>TypeDef<br/>FieldDef"]
        config["config.py<br/>Config<br/>default"]
        pytypes["pytypes.py<br/>Type Hints"]
    end
    
    subgraph "Message Processing Engine"
        lengthdelim["types/length_delim.py<br/>decode_message()<br/>encode_message()"]
        varint["types/varint.py<br/>Wire Type 0"]
        fixed["types/fixed.py<br/>Wire Types 1,5"]
        typemaps["types/type_maps.py<br/>WIRETYPES<br/>ENCODERS<br/>DECODERS"]
    end
    
    subgraph "Payload Handling"
        payloads["payloads/<br/>gRPC Frames<br/>gzip Compression"]
    end
    
    subgraph "Support Systems"
        exceptions["exceptions.py<br/>Error Handling"]
    end
    
    %% API Layer connections
    api --> typedef
    api --> config
    api --> lengthdelim
    protofile --> config
    validation --> typemaps
    
    %% Type System connections
    typedef --> pytypes
    config --> typedef
    
    %% Processing Engine connections
    lengthdelim --> varint
    lengthdelim --> fixed
    lengthdelim --> typemaps
    lengthdelim --> payloads
    typemaps --> varint
    typemaps --> fixed
    
    %% Error handling
    lengthdelim --> exceptions
    varint --> exceptions
    fixed --> exceptions
    
    style api fill:#f9f,stroke:#333,stroke-width:2px
    style lengthdelim fill:#bbf,stroke:#333,stroke-width:2px
    style typedef fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [lib/blackboxprotobuf/lib/api.py:1-784](), [lib/pyproject.toml:11-13]()

## Core Components

### High-Level API Layer

The API layer provides the primary interface for external applications and tools. The main module `api.py` contains the core functions that most users will interact with:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `decode_message` | Decode binary protobuf to Python dict | `bytes`, optional `TypeDefDict` | `Message`, `TypeDefDict` |
| `encode_message` | Encode Python dict to binary protobuf | `Message`, `TypeDefDict` | `bytes` |
| `protobuf_to_json` | Decode protobuf and format as JSON | `bytes`, optional `TypeDefDict` | `str`, `TypeDefDict` |
| `protobuf_from_json` | Encode JSON back to binary protobuf | `str`, `TypeDefDict` | `bytes` |

For detailed API documentation, see [Main API Functions](#2.1).

### Type Definition System

The type system manages the structure definitions that describe how protobuf fields should be interpreted. Key components include:

- **TypeDef and FieldDef classes**: Object representations of message structure
- **Type inference**: Automatic detection of field types from wire data
- **Type validation**: Ensuring type definitions are consistent and valid

For comprehensive type system documentation, see [Type Definition System](#2.2).

### Message Processing Engine

The processing engine handles the low-level encoding and decoding of protobuf wire format data:

- **length_delim.py**: Handles message-level processing and length-delimited fields
- **varint.py**: Processes variable-length integer encoding (wire type 0)
- **fixed.py**: Handles fixed-size numeric types (wire types 1 and 5)
- **type_maps.py**: Maps between protobuf wire types and Python data types

For implementation details, see [Message Processing Engine](#2.3) and [Type System Implementation](#2.4).

Sources: [lib/blackboxprotobuf/lib/api.py:1-20](), [lib/blackboxprotobuf/lib/api.py:65-156]()

## Data Flow Architecture

The following diagram shows how data flows through the Core Library during typical decode and encode operations:

```mermaid
graph LR
    subgraph "Input Processing"
        binary["Binary Protobuf<br/>bytes"]
        payloaddetect["find_decoders()<br/>Payload Detection"]
        unwrap["Payload Unwrapping<br/>gRPC/gzip"]
    end
    
    subgraph "Type Resolution"
        typeinfer["Type Inference<br/>Wire Type Analysis"]
        typeknown["Known Types<br/>config.known_types"]
        typedef["TypeDef Object<br/>Field Definitions"]
    end
    
    subgraph "Core Processing"
        lengthdecode["length_delim.decode_message()"]
        varintdecode["varint.decode_varint()"]
        fixeddecode["fixed.decode_fixed()"]
        pythonmsg["Python Message<br/>Dict Structure"]
    end
    
    subgraph "Output Formatting"
        jsonconv["JSON Conversion<br/>_json_safe_transform()"]
        sorting["Field Sorting<br/>_sort_output()"]
        annotation["Type Annotation<br/>_annotate_typedef()"]
        output["JSON Output<br/>Human Readable"]
    end
    
    %% Flow connections
    binary --> payloaddetect
    payloaddetect --> unwrap
    unwrap --> lengthdecode
    
    binary --> typeinfer
    typeknown --> typedef
    typeinfer --> typedef
    typedef --> lengthdecode
    
    lengthdecode --> varintdecode
    lengthdecode --> fixeddecode
    varintdecode --> pythonmsg
    fixeddecode --> pythonmsg
    lengthdecode --> pythonmsg
    
    pythonmsg --> jsonconv
    jsonconv --> sorting
    sorting --> annotation
    annotation --> output
    
    typedef --> jsonconv
    typedef --> sorting
    typedef --> annotation
```

Sources: [lib/blackboxprotobuf/lib/api.py:65-111](), [lib/blackboxprotobuf/lib/api.py:158-209]()

## API Function Integration

The Core Library's main API functions work together to provide a complete protobuf analysis workflow:

```mermaid
graph TB
    subgraph "Decode Workflow"
        decodemsg["decode_message()"]
        protojson["protobuf_to_json()"]
        decodemsg --> protojson
    end
    
    subgraph "Encode Workflow"
        fromjson["protobuf_from_json()"]
        encodemsg["encode_message()"]
        fromjson --> encodemsg
    end
    
    subgraph "Type Management"
        validate["validate_typedef()"]
        importproto["import_protofile()"]
        exportproto["export_protofile()"]
        validate --> decodemsg
        validate --> encodemsg
        importproto --> validate
        exportproto --> validate
    end
    
    subgraph "Configuration"
        configobj["Config Object<br/>default_config"]
        knowntypes["known_types<br/>Dictionary"]
        configobj --> knowntypes
        knowntypes --> decodemsg
        knowntypes --> encodemsg
        knowntypes --> validate
    end
    
    subgraph "Internal Processing"
        lengthdelim["length_delim.decode_message()<br/>length_delim.encode_message()"]
        typemaps["type_maps.WIRETYPES<br/>type_maps.ENCODERS<br/>type_maps.DECODERS"]
        decodemsg --> lengthdelim
        encodemsg --> lengthdelim
        lengthdelim --> typemaps
    end
    
    style decodemsg fill:#f9f,stroke:#333,stroke-width:2px
    style encodemsg fill:#f9f,stroke:#333,stroke-width:2px
    style lengthdelim fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [lib/blackboxprotobuf/lib/api.py:65-156](), [lib/blackboxprotobuf/lib/api.py:313-501]()

## Configuration and Extensibility

The Core Library provides several configuration mechanisms to customize behavior:

### Default Configuration

The `config.py` module provides a `default` configuration object that can be used across the library:

- **Known Types**: Registry of pre-defined message type definitions
- **Default Wire Types**: Mapping from protobuf wire types to Python types
- **Binary Handling**: Options for handling binary data in JSON conversion

### Custom Configuration

Users can create custom `Config` objects to override default behavior without affecting the global state. This is particularly useful for:

- Maintaining separate type registries for different protocols
- Customizing default type interpretations
- Isolating configuration changes between different analysis sessions

For configuration details, see [Configuration Management](#2.6).

Sources: [lib/blackboxprotobuf/lib/api.py:89-91](), [lib/blackboxprotobuf/lib/api.py:131-132]()

## Error Handling

The Core Library implements a comprehensive error handling system through custom exception classes:

- **DecoderException**: Raised during message decoding failures
- **EncoderException**: Raised during message encoding failures  
- **TypedefException**: Raised for type definition validation errors

These exceptions provide detailed context about failures, including field paths and specific error conditions, making debugging easier for users.

Sources: [lib/blackboxprotobuf/lib/api.py:48-53](), [lib/blackboxprotobuf/lib/api.py:104-106]()

## Integration with User Interfaces

The Core Library serves as the foundation for all user-facing interfaces in the blackboxprotobuf ecosystem:

- **CLI Interface**: Uses `decode_message`, `encode_message`, and JSON conversion functions
- **Burp Suite Extension**: Integrates API functions for HTTP message processing
- **mitmproxy Addon**: Leverages the core API for real-time traffic analysis

The consistent API design allows all interfaces to share the same underlying functionality while providing interface-specific enhancements.

For interface-specific documentation, see [User Interfaces](#3).

Sources: [lib/blackboxprotobuf/lib/api.py:1-18](), [lib/pyproject.toml:29-30]()

---

# Page: Main API Functions

# Main API Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/blackboxprotobuf/lib/api.py](lib/blackboxprotobuf/lib/api.py)

</details>



This document covers the primary high-level API functions in the blackboxprotobuf library that end users interact with for encoding, decoding, and manipulating protobuf messages. These functions provide the main entry points for converting between binary protobuf data, Python dictionaries, JSON representations, and .proto file definitions.

For information about the underlying type system and message processing engine, see [Type Definition System](#2.2) and [Message Processing Engine](#2.3). For details about configuration and customization options, see [Configuration Management](#2.6).

## Core API Functions Overview

The main API functions in blackboxprotobuf are designed around a consistent pattern of working with three key data representations: binary protobuf messages, Python dictionaries, and JSON strings. All functions are located in [lib/blackboxprotobuf/lib/api.py]().

```mermaid
flowchart TD
    subgraph "Input Formats"
        BinaryData["Binary Protobuf Data"]
        JSONString["JSON String"]
        ProtoFile[".proto File"]
    end
    
    subgraph "Core API Functions"
        decode_message["decode_message()"]
        encode_message["encode_message()"]
        protobuf_to_json["protobuf_to_json()"]
        protobuf_from_json["protobuf_from_json()"]
        import_protofile["import_protofile()"]
        export_protofile["export_protofile()"]
        validate_typedef["validate_typedef()"]
    end
    
    subgraph "Internal Representation"
        PythonDict["Python Dictionary"]
        TypeDef["Type Definition"]
    end
    
    subgraph "Output Formats"
        BinaryOut["Binary Protobuf Data"]
        JSONOut["JSON String"]
        ProtoOut[".proto File"]
    end
    
    BinaryData --> decode_message
    decode_message --> PythonDict
    decode_message --> TypeDef
    
    PythonDict --> encode_message
    TypeDef --> encode_message
    encode_message --> BinaryOut
    
    BinaryData --> protobuf_to_json
    protobuf_to_json --> JSONOut
    protobuf_to_json --> TypeDef
    
    JSONString --> protobuf_from_json
    TypeDef --> protobuf_from_json
    protobuf_from_json --> BinaryOut
    
    ProtoFile --> import_protofile
    import_protofile --> TypeDef
    
    TypeDef --> export_protofile
    export_protofile --> ProtoOut
    
    TypeDef --> validate_typedef
```

Sources: [lib/blackboxprotobuf/lib/api.py:65-501]()

## Primary Encoding/Decoding Functions

### decode_message()

The `decode_message()` function converts binary protobuf data into a Python dictionary representation along with a type definition for re-encoding.

**Function Signature:**
```python
def decode_message(buf, message_type=None, config=None):
    # Returns: tuple[Message, TypeDefDict]
```

**Parameters:**
- `buf` - Bytes representing an encoded protobuf message
- `message_type` - Optional type definition or known type name from config
- `config` - Optional Config object for customization

The function returns a tuple containing the decoded message as a Python dictionary and a type definition dictionary that can be used to re-encode the message.

### encode_message()

The `encode_message()` function converts a Python dictionary back into binary protobuf format using a provided type definition.

**Function Signature:**
```python
def encode_message(value, message_type, config=None):
    # Returns: bytes
```

**Parameters:**
- `value` - Python dictionary to encode (typically from `decode_message()`)
- `message_type` - Required type definition or known type name
- `config` - Optional Config object for customization

This function requires a valid type definition and will raise an `EncoderException` if none is provided.

```mermaid
sequenceDiagram
    participant User
    participant decode_message
    participant length_delim
    participant encode_message
    participant TypeDef
    
    User->>decode_message: "buf, message_type=None"
    decode_message->>TypeDef: "from_dict(message_type)"
    decode_message->>length_delim: "decode_message(buf, config, typedef)"
    length_delim-->>decode_message: "value, typedef, pos, consumed"
    decode_message-->>User: "value, typedef.to_dict()"
    
    User->>encode_message: "value, message_type"
    encode_message->>TypeDef: "from_dict(message_type)"
    encode_message->>length_delim: "encode_message(value, config, typedef)"
    length_delim-->>encode_message: "bytearray"
    encode_message-->>User: "bytes"
```

Sources: [lib/blackboxprotobuf/lib/api.py:65-110](), [lib/blackboxprotobuf/lib/api.py:113-155]()

## JSON Conversion Functions

### protobuf_to_json()

The `protobuf_to_json()` function provides a high-level interface for converting protobuf messages directly to human-readable JSON format with automatic handling of binary data and message sorting.

**Function Signature:**
```python
def protobuf_to_json(buf, message_type=None, config=None):
    # Returns: tuple[str, TypeDefDict]
```

The function handles several special cases:
- Converts binary data to latin1 encoding for JSON compatibility
- Sorts output fields by field number for readability
- Annotates type definitions with example values
- Supports both single messages and lists of messages

### protobuf_from_json()

The `protobuf_from_json()` function converts JSON strings back to binary protobuf format, reversing the transformations applied by `protobuf_to_json()`.

**Function Signature:**
```python
def protobuf_from_json(json_str, message_type, config=None):
    # Returns: bytes | list[bytes]
```

This function performs the inverse transformations:
- Converts latin1-encoded strings back to binary data
- Strips example value annotations from type definitions
- Handles both single messages and arrays

Sources: [lib/blackboxprotobuf/lib/api.py:158-208](), [lib/blackboxprotobuf/lib/api.py:211-256]()

## Type Definition Management

### validate_typedef()

The `validate_typedef()` function ensures type definition dictionaries are valid and consistent before use in encoding/decoding operations.

**Function Signature:**
```python
def validate_typedef(typedef, old_typedef=None, config=None, _path=None):
    # Returns: None (raises TypedefException on validation errors)
```

**Validation Checks:**
- Field numbers are valid integers
- No duplicate field numbers or names
- Field names match the pattern `[a-zA-Z_][a-zA-Z0-9_]*`
- Type values are valid wire types
- Message type names exist in known types
- Wire type compatibility when comparing against old definitions

```mermaid
flowchart TD
    subgraph "Validation Process"
        CheckFieldNums["Check Field Numbers<br/>- Must be integers<br/>- No duplicates"]
        CheckFieldNames["Check Field Names<br/>- Valid regex pattern<br/>- No duplicates"]
        CheckTypes["Check Type Values<br/>- Valid wire types<br/>- Consistent with old typedef"]
        CheckMessageTypes["Check Message Types<br/>- Names exist in known_types<br/>- Recursive validation"]
    end
    
    typedef["typedef input"] --> CheckFieldNums
    CheckFieldNums --> CheckFieldNames
    CheckFieldNames --> CheckTypes
    CheckTypes --> CheckMessageTypes
    CheckMessageTypes --> ValidTypedef["Valid TypeDef"]
    
    CheckFieldNums -.-> TypeError["TypedefException"]  
    CheckFieldNames -.-> NameError["TypedefException"]
    CheckTypes -.-> TypeMismatch["TypedefException"]
    CheckMessageTypes -.-> MessageError["TypedefException"]
```

Sources: [lib/blackboxprotobuf/lib/api.py:313-501]()

## Proto File Integration

### import_protofile()

The `import_protofile()` function reads .proto files and converts them to blackboxprotobuf type definitions.

**Function Signature:**
```python
def import_protofile(input_filename, save_to_known=True, config=None):
    # Returns: Dict[str, TypeDefDict] | None
```

This function delegates to `blackboxprotobuf.lib.protofile.import_proto()` and optionally saves imported types to the config's `known_types` dictionary.

### export_protofile()

The `export_protofile()` function converts blackboxprotobuf type definitions to .proto file format for use with other tools.

**Function Signature:**
```python
def export_protofile(message_types, output_filename):
    # Returns: None
```

This function provides a convenience wrapper around `blackboxprotobuf.lib.protofile.export_proto()`.

Sources: [lib/blackboxprotobuf/lib/api.py:276-307](), [lib/blackboxprotobuf/lib/api.py:259-273]()

## Data Flow and Transformation Pipeline

The API functions work together to provide a complete pipeline for protobuf message handling:

```mermaid
flowchart LR
    subgraph "Input Processing"
        RawBytes["Raw Protobuf Bytes"]
        InputJSON["Input JSON String"]
        ProtoFileIn[".proto File Input"]
    end
    
    subgraph "Core Processing"
        DecodeMsg["decode_message()"]
        EncodeMsg["encode_message()"]
        ToJSON["protobuf_to_json()"]
        FromJSON["protobuf_from_json()"]
        ImportProto["import_protofile()"]
        ExportProto["export_protofile()"]
        ValidateType["validate_typedef()"]
    end
    
    subgraph "Internal Data"
        PythonDict["Python Dictionary<br/>(Message)"]
        TypeDefDict["Type Definition<br/>(TypeDefDict)"]
        JSONStr["JSON String"]
    end
    
    subgraph "Helper Functions"
        JSONTransform["_json_safe_transform()"]
        SortOutput["_sort_output()"]
        SortTypedef["sort_typedef()"]
        AnnotateTypedef["_annotate_typedef()"]
    end
    
    RawBytes --> DecodeMsg
    DecodeMsg --> PythonDict
    DecodeMsg --> TypeDefDict
    
    PythonDict --> EncodeMsg
    TypeDefDict --> EncodeMsg
    
    RawBytes --> ToJSON
    ToJSON --> JSONStr
    ToJSON --> JSONTransform
    ToJSON --> SortOutput
    ToJSON --> AnnotateTypedef
    ToJSON --> SortTypedef
    
    InputJSON --> FromJSON
    TypeDefDict --> FromJSON
    FromJSON --> PythonDict
    
    ProtoFileIn --> ImportProto
    ImportProto --> TypeDefDict
    
    TypeDefDict --> ExportProto
    TypeDefDict --> ValidateType
    
    JSONTransform --> ToJSON
    SortOutput --> ToJSON
```

Sources: [lib/blackboxprotobuf/lib/api.py:503-784]()

## Common Usage Patterns

| Operation | Functions Used | Data Flow |
|-----------|----------------|-----------|
| **Decode and Inspect** | `decode_message()` → `protobuf_to_json()` | Binary → Dict → JSON |
| **Modify and Re-encode** | `decode_message()` → modify dict → `encode_message()` | Binary → Dict → Binary |
| **JSON Roundtrip** | `protobuf_to_json()` → modify JSON → `protobuf_from_json()` | Binary → JSON → Binary |
| **Type Definition Export** | `decode_message()` → `export_protofile()` | Binary → TypeDef → .proto |
| **Schema-based Processing** | `import_protofile()` → `encode_message()`/`decode_message()` | .proto → TypeDef → Binary |

The API functions handle type definition management automatically, with functions that generate type definitions (like `decode_message()`) producing output compatible with functions that consume them (like `encode_message()`).

Sources: [lib/blackboxprotobuf/lib/api.py:1-784]()

---

# Page: Type Definition System

# Type Definition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/blackboxprotobuf/__main__.py](lib/blackboxprotobuf/__main__.py)
- [lib/blackboxprotobuf/lib/api.py](lib/blackboxprotobuf/lib/api.py)
- [lib/blackboxprotobuf/lib/pytypes.py](lib/blackboxprotobuf/lib/pytypes.py)
- [lib/blackboxprotobuf/lib/typedef.py](lib/blackboxprotobuf/lib/typedef.py)

</details>



The Type Definition System is the core component that enables blackboxprotobuf to understand and manipulate protobuf message structures without requiring original `.proto` files. This system provides a flexible, dictionary-based format for describing message field types, names, and relationships, along with object-oriented classes for programmatic manipulation.

For information about the message processing that uses these type definitions, see [Message Processing Engine](#2.3). For details about the configuration system that stores known type definitions, see [Configuration Management](#2.6).

## Core Components

The type definition system consists of two primary class hierarchies that work together to represent protobuf message structures:

### TypeDef and FieldDef Classes

The `TypeDef` class represents the structure of an entire protobuf message, while `FieldDef` represents individual fields within that message. Both classes have mutable variants for dynamic modification during message processing.

```mermaid
classDiagram
    class TypeDef {
        -_fields: Dict[str, FieldDef]
        -_field_names: Dict[str, str]
        +from_dict(typedef_dict) TypeDef
        +to_dict() TypeDefDict
        +make_mutable() MutableTypeDef
        +lookup_fielddef(key) Optional[Tuple[str, FieldDef]]
        +lookup_fielddef_number(field_id) Optional[Tuple[str, FieldDef]]
    }
    
    class MutableTypeDef {
        +set_fielddef(field_number, fielddef) None
    }
    
    class FieldDef {
        -_name: Optional[str]
        -_field_id: str
        -_message_type_name: Optional[str]
        -_types: Dict[str, str | TypeDef]
        -_example_value: Any
        -_seen_repeated: bool
        -_field_order: Optional[List[str]]
        +from_dict(fielddef_dict, field_id) FieldDef
        +to_dict() FieldDefDict
        +make_mutable() MutableFieldDef
        +lookup_field_type(key, config, field_path) Optional[str | TypeDef]
        +resolve_message_type_name(config, field_path) TypeDef
        +name: str
        +field_key(alt_field_id) str
        +next_alt_type_id() str
    }
    
    class MutableFieldDef {
        +set_field_order(field_order) None
        +mark_repeated() None
        +set_type(alt_type_id, field_type) None
        +add_type(field_type) str
    }
    
    TypeDef --> FieldDef : contains
    TypeDef <|-- MutableTypeDef : inherits
    FieldDef <|-- MutableFieldDef : inherits
    FieldDef --> TypeDef : nested messages
```

Sources: [lib/blackboxprotobuf/lib/typedef.py:37-291]()

### Dictionary Format Integration

The type definition system supports both object-oriented and dictionary representations. The dictionary format (`TypeDefDict` and `FieldDefDict`) provides a JSON-serializable representation that can be easily stored, transmitted, and edited by users.

```mermaid
graph TB
    subgraph "Dictionary Format"
        TypeDefDict["TypeDefDict"]
        FieldDefDict["FieldDefDict"]
    end
    
    subgraph "Object Format"
        TypeDefClass["TypeDef"]
        FieldDefClass["FieldDef"]
    end
    
    subgraph "Type System"
        TypedDictTypes["TypedDict definitions<br/>in pytypes.py"]
    end
    
    TypeDefDict -->|"from_dict()"| TypeDefClass
    TypeDefClass -->|"to_dict()"| TypeDefDict
    FieldDefDict -->|"from_dict()"| FieldDefClass
    FieldDefClass -->|"to_dict()"| FieldDefDict
    
    TypedDictTypes -.->|"defines structure"| TypeDefDict
    TypedDictTypes -.->|"defines structure"| FieldDefDict
```

Sources: [lib/blackboxprotobuf/lib/pytypes.py:36-51](), [lib/blackboxprotobuf/lib/typedef.py:44-56](), [lib/blackboxprotobuf/lib/typedef.py:149-181]()

## Type Definition Structure

### Field Definition Components

Each field in a type definition contains several key components that describe how to interpret protobuf data:

| Component | Type | Purpose | Required |
|-----------|------|---------|----------|
| `type` | `str` | Wire type (e.g., "varint", "bytes", "message") | Yes |
| `name` | `str` | Human-readable field name | No |
| `message_typedef` | `TypeDefDict` | Nested message structure for message types | No |
| `message_type_name` | `str` | Reference to known message type | No |
| `alt_typedefs` | `Dict[str, str \| TypeDefDict]` | Alternative type interpretations | No |
| `seen_repeated` | `bool` | Whether field has been seen as repeated | No |
| `field_order` | `List[str]` | Ordering information for fields | No |
| `example_value_ignored` | `Any` | Sample value for documentation | No |

Sources: [lib/blackboxprotobuf/lib/pytypes.py:38-51](), [lib/blackboxprotobuf/lib/api.py:377-386]()

### Alternative Type Definitions

The system supports alternative type interpretations for fields through the `alt_typedefs` mechanism. This allows a single field to be interpreted in multiple ways based on context:

```mermaid
graph TB
    subgraph "Field with Alt Types"
        MainField["Field 1"]
        MainType["type: 'message'<br/>message_typedef: {...}"]
        AltTypes["alt_typedefs"]
        Alt1["'1': 'bytes'"]
        Alt2["'2': {'type': 'string'}"]
    end
    
    subgraph "Field Access"
        Access1["field_name"]
        Access2["field_name-1"]
        Access3["field_name-2"]
    end
    
    MainField --> MainType
    MainField --> AltTypes
    AltTypes --> Alt1
    AltTypes --> Alt2
    
    Access1 -.->|"uses main type"| MainType
    Access2 -.->|"uses alt type 1"| Alt1
    Access3 -.->|"uses alt type 2"| Alt2
```

Sources: [lib/blackboxprotobuf/lib/typedef.py:131-136](), [lib/blackboxprotobuf/lib/typedef.py:194-216]()

## Type Resolution and Validation

### Type Resolution Process

The type definition system provides mechanisms for resolving field types, including handling message type names and alternative type definitions:

```mermaid
flowchart TD
    Start["lookup_field_type(key, config, field_path)"]
    
    CheckAlt{"key contains '-'?"}
    ExtractAlt["Extract alt_type_id from key"]
    DefaultAlt["alt_type_id = '0'"]
    
    LookupType["lookup_field_type_number(alt_type_id)"]
    TypeExists{"alt_type_id in _types?"}
    ReturnNone["return None"]
    
    GetType["field_type = _types[alt_type_id]"]
    IsMessage{"field_type == 'message'?"}
    ResolveMessage["resolve_message_type_name(config, field_path)"]
    ReturnType["return field_type"]
    
    Start --> CheckAlt
    CheckAlt -->|Yes| ExtractAlt
    CheckAlt -->|No| DefaultAlt
    ExtractAlt --> LookupType
    DefaultAlt --> LookupType
    
    LookupType --> TypeExists
    TypeExists -->|No| ReturnNone
    TypeExists -->|Yes| GetType
    
    GetType --> IsMessage
    IsMessage -->|Yes| ResolveMessage
    IsMessage -->|No| ReturnType
    ResolveMessage --> ReturnType
```

Sources: [lib/blackboxprotobuf/lib/typedef.py:194-216](), [lib/blackboxprotobuf/lib/typedef.py:251-266]()

### Validation System

The `validate_typedef` function ensures type definitions are structurally valid and consistent:

```mermaid
graph TB
    subgraph "Validation Steps"
        ValidateFields["Validate field numbers<br/>and structure"]
        ValidateNames["Check field names<br/>for duplicates"]
        ValidateTypes["Verify type values<br/>against WIRETYPES"]
        ValidateNested["Recursively validate<br/>nested typedefs"]
        ValidateWireTypes["Check wiretype<br/>compatibility"]
    end
    
    subgraph "Validation Rules"
        FieldNumbers["Field numbers must be digits"]
        UniqueFields["No duplicate field numbers"]
        UniqueNames["No duplicate field names"]
        ValidTypeKeys["Only valid field keys allowed"]
        NameRegex["Names must match regex pattern"]
        KnownTypes["message_type_name must be in known_types"]
    end
    
    ValidateFields --> FieldNumbers
    ValidateFields --> UniqueFields
    ValidateNames --> UniqueNames
    ValidateTypes --> ValidTypeKeys
    ValidateNested --> NameRegex
    ValidateNested --> KnownTypes
    ValidateWireTypes --> ValidateFields
```

Sources: [lib/blackboxprotobuf/lib/api.py:313-501]()

## Integration with Message Processing

The type definition system integrates closely with the message processing pipeline, providing the structural information needed for encoding and decoding:

```mermaid
sequenceDiagram
    participant API as "API Functions"
    participant TypeDef as "TypeDef"
    participant FieldDef as "FieldDef"
    participant Config as "Config"
    participant Processor as "Message Processor"
    
    API->>TypeDef: from_dict(message_type)
    TypeDef->>FieldDef: Create FieldDef instances
    
    API->>Processor: Process message with TypeDef
    Processor->>TypeDef: lookup_fielddef(field_key)
    TypeDef->>FieldDef: Return FieldDef
    
    Processor->>FieldDef: lookup_field_type(key, config, path)
    alt Message Type Name
        FieldDef->>Config: Resolve message_type_name
        Config->>FieldDef: Return known_types[name]
    else Direct Type
        FieldDef->>Processor: Return field_type
    end
    
    Processor->>TypeDef: Create updated TypeDef
    TypeDef->>API: to_dict() for return
```

Sources: [lib/blackboxprotobuf/lib/api.py:107-110](), [lib/blackboxprotobuf/lib/api.py:151-155](), [lib/blackboxprotobuf/lib/typedef.py:67-78]()

## Configuration Integration

Type definitions can be stored in the configuration system's `known_types` dictionary, allowing them to be referenced by name across the application:

```mermaid
graph LR
    subgraph "Type Definition Storage"
        Config["Config"]
        KnownTypes["known_types<br/>Dict[str, TypeDefDict]"]
        TypeName1["'MessageType1'"]
        TypeName2["'MessageType2'"]
        TypeDef1["TypeDefDict"]
        TypeDef2["TypeDefDict"]
    end
    
    subgraph "Type Resolution"
        FieldDef["FieldDef"]
        MessageTypeName["message_type_name"]
        ResolveFunc["resolve_message_type_name()"]
    end
    
    Config --> KnownTypes
    KnownTypes --> TypeName1
    KnownTypes --> TypeName2
    TypeName1 --> TypeDef1
    TypeName2 --> TypeDef2
    
    FieldDef --> MessageTypeName
    MessageTypeName --> ResolveFunc
    ResolveFunc --> KnownTypes
```

Sources: [lib/blackboxprotobuf/lib/typedef.py:251-259](), [lib/blackboxprotobuf/lib/api.py:97-101](), [lib/blackboxprotobuf/lib/api.py:139-145]()

---

# Page: Message Processing Engine

# Message Processing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/blackboxprotobuf/lib/types/length_delim.py](lib/blackboxprotobuf/lib/types/length_delim.py)
- [lib/blackboxprotobuf/lib/types/varint.py](lib/blackboxprotobuf/lib/types/varint.py)
- [lib/tests/py_test/strategies.py](lib/tests/py_test/strategies.py)

</details>



The Message Processing Engine is the core component responsible for encoding and decoding protobuf messages at the binary level. It handles wire type processing, tag encoding/decoding, length-delimited field processing, and orchestrates the conversion between binary protobuf data and Python dictionary representations. This system operates independently of schema definitions and dynamically infers message structure during processing.

For high-level API functions that wrap this engine, see [Main API Functions](#2.1). For type system integration and field definition management, see [Type Definition System](#2.2).

## Core Architecture

The message processing engine is primarily implemented in the `length_delim` module, with support from specialized type handlers for different wire types.

```mermaid
graph TB
    subgraph "Message Processing Core"
        EncodeMessage["encode_message()"]
        DecodeMessage["decode_message()"]
        EncodeField["_encode_message_field()"]
        DecodeField["_decode_standard_field()"]
    end
    
    subgraph "Wire Type Processing"
        TagEncode["encode_tag()"]
        TagDecode["decode_tag()"]
        GroupByNumber["_group_by_number()"]
        VarintModule["varint module"]
    end
    
    subgraph "Length-Delimited Handling"
        EncodeLenDelim["encode_lendelim_message()"]
        DecodeLenDelim["decode_lendelim_message()"]
        TryDecodeLenDelim["_try_decode_lendelim_fields()"]
        EncodeBytes["encode_bytes()"]
        DecodeBytes["decode_bytes()"]
    end
    
    subgraph "Type Integration"
        TypeDef["TypeDef"]
        FieldDef["FieldDef"]
        TypeMaps["ENCODERS/DECODERS"]
        Config["Config"]
    end
    
    %% Core processing flow
    EncodeMessage --> EncodeField
    DecodeMessage --> GroupByNumber
    GroupByNumber --> DecodeField
    GroupByNumber --> TryDecodeLenDelim
    
    %% Wire type integration
    EncodeField --> TagEncode
    DecodeMessage --> TagDecode
    TagEncode --> VarintModule
    TagDecode --> VarintModule
    
    %% Length-delimited processing
    EncodeField --> EncodeLenDelim
    TryDecodeLenDelim --> DecodeLenDelim
    EncodeLenDelim --> EncodeBytes
    DecodeLenDelim --> DecodeBytes
    
    %% Type system integration
    EncodeField --> TypeMaps
    DecodeField --> TypeMaps
    EncodeMessage --> TypeDef
    DecodeMessage --> FieldDef
    EncodeMessage --> Config
    DecodeMessage --> Config
```

Sources: [lib/blackboxprotobuf/lib/types/length_delim.py:1-691](), [lib/blackboxprotobuf/lib/types/varint.py:1-206]()

## Message Processing Flow

The message processing engine follows a structured pipeline for both encoding and decoding operations:

```mermaid
graph LR
    subgraph "Encoding Flow"
        PythonDict["Python Dict"]
        EncodeMessage["encode_message()"]
        EncodeField["_encode_message_field()"]
        FieldEncoder["Field Type Encoder"]
        TagEncode["encode_tag()"]
        BinaryOutput["Binary Protobuf"]
        
        PythonDict --> EncodeMessage
        EncodeMessage --> EncodeField
        EncodeField --> FieldEncoder
        EncodeField --> TagEncode
        FieldEncoder --> BinaryOutput
        TagEncode --> BinaryOutput
    end
    
    subgraph "Decoding Flow"
        BinaryInput["Binary Protobuf"]
        GroupByNumber["_group_by_number()"]
        TagDecode["decode_tag()"]
        DecodeField["_decode_standard_field()"]
        TryDecodeLenDelim["_try_decode_lendelim_fields()"]
        FieldDecoder["Field Type Decoder"]
        SimplifyOutput["_simplify_output()"]
        PythonOutput["Python Dict"]
        
        BinaryInput --> GroupByNumber
        GroupByNumber --> TagDecode
        GroupByNumber --> DecodeField
        GroupByNumber --> TryDecodeLenDelim
        DecodeField --> FieldDecoder
        TryDecodeLenDelim --> FieldDecoder
        FieldDecoder --> SimplifyOutput
        SimplifyOutput --> PythonOutput
    end
```

Sources: [lib/blackboxprotobuf/lib/types/length_delim.py:155-206](), [lib/blackboxprotobuf/lib/types/length_delim.py:280-337](), [lib/blackboxprotobuf/lib/types/length_delim.py:417-486]()

## Wire Type Handling

The engine processes four main protobuf wire types, with specialized handling for each:

| Wire Type | Value | Handler | Description |
|-----------|-------|---------|-------------|
| `VARINT` | 0 | `varint` module | Variable-length integers |
| `FIXED64` | 1 | `fixed` module | 8-byte fixed-size values |
| `LENGTH_DELIMITED` | 2 | `length_delim` | Length-prefixed data |
| `FIXED32` | 5 | `fixed` module | 4-byte fixed-size values |

The `_group_by_number()` function parses the entire message and categorizes fields by wire type:

```mermaid
graph TB
    BinaryBuffer["Binary Buffer"]
    DecodeTag["decode_tag()"]
    WireTypeCheck{"Wire Type?"}
    VarintHandler["Varint Processing<br/>decode_uvarint()"]
    Fixed32Handler["Fixed32 Processing<br/>4 bytes"]
    Fixed64Handler["Fixed64 Processing<br/>8 bytes"]
    LengthDelimHandler["Length-Delimited<br/>decode_varint() + data"]
    GroupedFields["Grouped Fields Map"]
    
    BinaryBuffer --> DecodeTag
    DecodeTag --> WireTypeCheck
    WireTypeCheck -->|"0"| VarintHandler
    WireTypeCheck -->|"5"| Fixed32Handler
    WireTypeCheck -->|"1"| Fixed64Handler
    WireTypeCheck -->|"2"| LengthDelimHandler
    VarintHandler --> GroupedFields
    Fixed32Handler --> GroupedFields
    Fixed64Handler --> GroupedFields
    LengthDelimHandler --> GroupedFields
```

Sources: [lib/blackboxprotobuf/lib/types/length_delim.py:417-486](), [lib/blackboxprotobuf/lib/types/length_delim.py:447-476]()

## Tag Processing

Protobuf tags encode both field number and wire type information. The engine provides symmetric encoding and decoding functions:

**Tag Encoding**: `encode_tag(field_number, wire_type)` combines field number and wire type using bitwise operations:
- `tag_number = (field_number << 3) | wire_type`
- Encoded as unsigned varint

**Tag Decoding**: `decode_tag(buf, pos)` extracts field number and wire type:
- `field_number = tag_number >> 3`
- `wire_type = tag_number & 0x7`

Sources: [lib/blackboxprotobuf/lib/types/length_delim.py:140-152]()

## Length-Delimited Field Processing

Length-delimited fields (wire type 2) require special processing as they can contain strings, byte arrays, or nested messages. The engine implements a multi-stage approach:

```mermaid
graph TB
    LengthDelimField["Length-Delimited Field"]
    TryDecodeLenDelim["_try_decode_lendelim_fields()"]
    MessageDecode{"Try Message Decode"}
    StringDecode{"Try String Decode"}
    BytesDecode{"Try Bytes Decode"}
    
    subgraph "Message Processing"
        DecodeMessage["decode_message()"]
        TypeInference["Type Inference"]
        MessageResult["Message Dict"]
    end
    
    subgraph "String Processing"
        DecodeString["decode_string()"]
        UTF8Validation["UTF-8 Validation"]
        StringResult["String Value"]
    end
    
    subgraph "Bytes Processing"
        DecodeBytes["decode_bytes()"]
        BytesResult["Bytes Value"]
    end
    
    LengthDelimField --> TryDecodeLenDelim
    TryDecodeLenDelim --> MessageDecode
    MessageDecode -->|"Success"| DecodeMessage
    MessageDecode -->|"Failure"| StringDecode
    
    DecodeMessage --> TypeInference
    TypeInference --> MessageResult
    
    StringDecode -->|"Success"| DecodeString
    StringDecode -->|"Failure"| BytesDecode
    DecodeString --> UTF8Validation
    UTF8Validation --> StringResult
    
    BytesDecode --> DecodeBytes
    DecodeBytes --> BytesResult
```

Sources: [lib/blackboxprotobuf/lib/types/length_delim.py:489-628](), [lib/blackboxprotobuf/lib/types/length_delim.py:126-137](), [lib/blackboxprotobuf/lib/types/length_delim.py:88-105]()

## Field Processing Logic

The `_encode_message_field()` and `_decode_standard_field()` functions handle individual field processing with type resolution:

**Encoding Process**:
1. Field key lookup in typedef using `typedef.lookup_fielddef()`
2. Field type resolution via `fielddef.lookup_field_type()`
3. Encoder selection from `blackboxprotobuf.lib.types.ENCODERS`
4. Tag generation and field encoding
5. Repeated field handling

**Decoding Process**:
1. Field definition lookup by number
2. Type resolution from known types or inference
3. Decoder selection from `blackboxprotobuf.lib.types.DECODERS`
4. Value decoding with fallback to default types
5. Repeated field detection and simplification

The engine handles complex scenarios like:
- Multiple type alternatives for the same field
- Packed vs non-packed repeated fields
- Field naming resolution (number vs name)
- Type inference for unknown fields

Sources: [lib/blackboxprotobuf/lib/types/length_delim.py:208-277](), [lib/blackboxprotobuf/lib/types/length_delim.py:340-399]()

## Message Structure Management

The engine maintains message structure through several key mechanisms:

**Field Ordering**: The `preserve_field_order` configuration option maintains original field order during encoding:
- `field_order` list tracks original field sequence
- Encoding respects original order when available
- Handles field number conflicts and naming variations

**Repeated Field Detection**: Automatic detection and handling of repeated fields:
- Multiple occurrences trigger `mark_repeated()` on field definitions
- `_simplify_output()` converts single-element lists to scalar values
- Packed field detection for efficient repeated encoding

**Type Consistency**: Ensures wire type consistency across field instances:
- Validates that field numbers maintain consistent wire types
- Throws `DecoderException` for wire type mismatches
- Supports multiple type alternatives through alt_type_id system

Sources: [lib/blackboxprotobuf/lib/types/length_delim.py:174-204](), [lib/blackboxprotobuf/lib/types/length_delim.py:402-415](), [lib/blackboxprotobuf/lib/types/length_delim.py:440-446]()

## Integration Points

The Message Processing Engine integrates with other system components through well-defined interfaces:

- **Type System**: Uses `TypeDef` and `FieldDef` classes for structure definitions
- **Configuration**: Respects `Config` settings for default types and behaviors  
- **Exception Handling**: Propagates structured errors with path information
- **Payload Handlers**: Supports wrapped encodings through encoder/decoder chains
- **Validation**: Works with typedef validation for consistency checking

The engine serves as the foundation for all higher-level operations while maintaining independence from schema definitions, enabling the "blackbox" approach to protobuf processing.

Sources: [lib/blackboxprotobuf/lib/types/length_delim.py:37-42](), [lib/blackboxprotobuf/lib/types/length_delim.py:29-36]()

---

# Page: Type System Implementation

# Type System Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/blackboxprotobuf/lib/exceptions.py](lib/blackboxprotobuf/lib/exceptions.py)
- [lib/blackboxprotobuf/lib/types/fixed.py](lib/blackboxprotobuf/lib/types/fixed.py)
- [lib/blackboxprotobuf/lib/types/type_maps.py](lib/blackboxprotobuf/lib/types/type_maps.py)
- [lib/blackboxprotobuf/lib/types/varint.py](lib/blackboxprotobuf/lib/types/varint.py)
- [lib/tests/py_test/strategies.py](lib/tests/py_test/strategies.py)

</details>



This document covers the low-level type handling infrastructure in blackboxprotobuf, including encoding and decoding functions for individual protobuf types, type mapping systems, and wire type definitions. This infrastructure provides the foundation for converting between Python values and binary protobuf representations.

For information about higher-level type definitions and message structure management, see [Type Definition System](#2.2). For details about the message processing pipeline that uses these types, see [Message Processing Engine](#2.3).

## Type Mapping Infrastructure

The type system is built around a centralized mapping infrastructure that connects blackboxprotobuf type names to their corresponding encoding functions, decoding functions, and wire types. This mapping is defined in the `type_maps` module.

### Core Type Maps

The type system maintains three primary mapping dictionaries:

| Map | Purpose | Key | Value |
|-----|---------|-----|--------|
| `ENCODERS` | Maps type names to encoding functions | Type string | Function that converts Python value to bytes |
| `DECODERS` | Maps type names to decoding functions | Type string | Function that converts bytes to Python value |
| `WIRETYPES` | Maps type names to protobuf wire types | Type string | Wire type integer constant |

```mermaid
graph TB
    subgraph "Type Maps Infrastructure"
        TypeName["Type Name<br/>(e.g., 'uint', 'fixed32')"]
        
        subgraph "Mapping Tables"
            ENCODERS["ENCODERS<br/>Dict[str, Callable]"]
            DECODERS["DECODERS<br/>Dict[str, Callable]"]
            WIRETYPES["WIRETYPES<br/>Dict[str, int]"]
        end
        
        subgraph "Implementation Modules"
            VarintMod["varint.py<br/>encode_uvarint()<br/>decode_uvarint()<br/>encode_varint()<br/>decode_varint()<br/>encode_svarint()<br/>decode_svarint()"]
            FixedMod["fixed.py<br/>encode_fixed32()<br/>decode_fixed32()<br/>encode_fixed64()<br/>decode_fixed64()<br/>encode_float()<br/>decode_float()"]
            LengthDelimMod["length_delim.py<br/>encode_bytes()<br/>decode_bytes()<br/>generate_packed_encoder()<br/>generate_packed_decoder()"]
        end
        
        subgraph "Wire Type Constants"
            WireTypes["wiretypes.py<br/>VARINT = 0<br/>FIXED64 = 1<br/>LENGTH_DELIMITED = 2<br/>FIXED32 = 5"]
        end
    end
    
    TypeName --> ENCODERS
    TypeName --> DECODERS
    TypeName --> WIRETYPES
    
    ENCODERS --> VarintMod
    ENCODERS --> FixedMod
    ENCODERS --> LengthDelimMod
    
    DECODERS --> VarintMod
    DECODERS --> FixedMod
    DECODERS --> LengthDelimMod
    
    WIRETYPES --> WireTypes
```

Sources: [lib/blackboxprotobuf/lib/types/type_maps.py:33-55](), [lib/blackboxprotobuf/lib/types/type_maps.py:58-80](), [lib/blackboxprotobuf/lib/types/type_maps.py:82-106]()

### Wire Type Default Mapping

The system also maintains a reverse mapping from wire types to default type names for automatic type inference:

```mermaid
graph LR
    subgraph "Wire Type Defaults"
        VARINT_WT["VARINT (0)"] --> DefaultInt["'int'"]
        FIXED32_WT["FIXED32 (5)"] --> DefaultFixed32["'fixed32'"]
        FIXED64_WT["FIXED64 (1)"] --> DefaultFixed64["'fixed64'"]
        LENGTH_DELIMITED_WT["LENGTH_DELIMITED (2)"] --> DefaultNull["None<br/>(handled specially)"]
        START_GROUP_WT["START_GROUP (3)"] --> GroupNull["None<br/>(not supported)"]
        END_GROUP_WT["END_GROUP (4)"] --> EndNull["None<br/>(not supported)"]
    end
```

Sources: [lib/blackboxprotobuf/lib/types/type_maps.py:110-117]()

## Varint Implementation

Variable-length integers (varints) are a core protobuf encoding mechanism. The `varint` module implements three variants: unsigned varints (`uint`), signed varints (`int`), and zigzag-encoded signed varints (`sint`).

### Varint Encoding Process

```mermaid
graph TD
    InputValue["Input Value"] --> CheckType["isinstance(value, integer_types)"]
    CheckType -->|No| TypeError["EncoderException"]
    CheckType -->|Yes| CheckRange["Validate Range"]
    
    CheckRange --> UVarint["encode_uvarint()"]
    CheckRange --> Varint["encode_varint()"]
    CheckRange --> SVarint["encode_svarint()"]
    
    subgraph "encode_uvarint Implementation"
        UVarint --> UZeroCheck["value == 0?"]
        UZeroCheck -->|Yes| USingleByte["output.append(value & 0x7F)"]
        UZeroCheck -->|No| ULoop["While value > 0"]
        ULoop --> UExtractBits["next_byte = value & 0x7F"]
        UExtractBits --> UShiftValue["value >>= 7"]
        UShiftValue --> UMoreData["value > 0?"]
        UMoreData -->|Yes| USetContinuation["next_byte |= 0x80"]
        UMoreData -->|No| UNoContinuation["next_byte unchanged"]
        USetContinuation --> UAppendByte["output.append(next_byte)"]
        UNoContinuation --> UAppendByte
        UAppendByte --> ULoop
    end
    
    subgraph "encode_varint Implementation"
        Varint --> VNegativeCheck["value < 0?"]
        VNegativeCheck -->|Yes| VTwosComplement["value += 1 << 64"]
        VNegativeCheck -->|No| VCallUVarint["encode_uvarint(value)"]
        VTwosComplement --> VCallUVarint
    end
    
    subgraph "encode_svarint Implementation"
        SVarint --> SZigZag["encode_zig_zag(value)"]
        SZigZag --> SCallUVarint["encode_uvarint(zigzag_value)"]
    end
```

Sources: [lib/blackboxprotobuf/lib/types/varint.py:41-67](), [lib/blackboxprotobuf/lib/types/varint.py:109-125](), [lib/blackboxprotobuf/lib/types/varint.py:172-186]()

### Varint Decoding Process

```mermaid
graph TD
    InputBuffer["Input Buffer + Position"] --> DecodeUVarint["decode_uvarint(buf, pos)"]
    
    subgraph "decode_uvarint Implementation"
        DecodeUVarint --> InitLoop["value = 0, shift = 0"]
        InitLoop --> ReadByte["byte = buf[pos]"]
        ReadByte --> CheckContinuation["byte & 0x80 != 0?"]
        CheckContinuation -->|Yes| ExtractBits["value += (byte & 0x7F) << (shift * 7)"]
        CheckContinuation -->|No| FinalBits["value += (byte & 0x7F) << (shift * 7)"]
        ExtractBits --> IncrementPos["pos += 1, shift += 1"]
        IncrementPos --> ReadByte
        FinalBits --> ValidateEncoding["Re-encode and compare"]
    end
    
    ValidateEncoding --> DecodeVarint["decode_varint()"]
    ValidateEncoding --> DecodeSVarint["decode_svarint()"]
    
    subgraph "decode_varint Implementation"
        DecodeVarint --> CheckSign["value & (1 << 63)?"]
        CheckSign -->|Yes| SubtractOffset["value -= 1 << 64"]
        CheckSign -->|No| ReturnValue["Return value"]
        SubtractOffset --> ReturnValue
    end
    
    subgraph "decode_svarint Implementation"
        DecodeSVarint --> CallDecodeUVarint["decode_uvarint(buf, pos)"]
        CallDecodeUVarint --> DecodeZigZag["decode_zig_zag(output)"]
    end
```

Sources: [lib/blackboxprotobuf/lib/types/varint.py:70-106](), [lib/blackboxprotobuf/lib/types/varint.py:128-154](), [lib/blackboxprotobuf/lib/types/varint.py:189-205]()

### Zigzag Encoding

The zigzag encoding maps signed integers to unsigned integers by interleaving positive and negative values:

| Original | Zigzag Encoded |
|----------|----------------|
| 0        | 0              |
| -1       | 1              |
| 1        | 2              |
| -2       | 3              |
| 2        | 4              |

Sources: [lib/blackboxprotobuf/lib/types/varint.py:157-169]()

## Fixed-Size Type Implementation

Fixed-size types use Python's `struct` module for binary encoding and decoding. The `fixed` module provides a generic framework and specific implementations for each fixed-size protobuf type.

### Fixed Type Architecture

```mermaid
graph TB
    subgraph "Generic Struct Framework"
        EncodeStruct["encode_struct(fmt, value)"]
        DecodeStruct["decode_struct(fmt, buf, pos)"]
        StructPack["struct.pack(fmt, value)"]
        StructUnpack["struct.unpack(fmt, buf[pos:new_pos])"]
        
        EncodeStruct --> StructPack
        DecodeStruct --> StructUnpack
    end
    
    subgraph "32-bit Types"
        Fixed32["encode_fixed32()<br/>decode_fixed32()<br/>fmt: '<I'"]
        SFixed32["encode_sfixed32()<br/>decode_sfixed32()<br/>fmt: '<i'"]
        Float["encode_float()<br/>decode_float()<br/>fmt: '<f'"]
    end
    
    subgraph "64-bit Types"
        Fixed64["encode_fixed64()<br/>decode_fixed64()<br/>fmt: '<Q'"]
        SFixed64["encode_sfixed64()<br/>decode_sfixed64()<br/>fmt: '<q'"]
        Double["encode_double()<br/>decode_double()<br/>fmt: '<d'"]
    end
    
    Fixed32 --> EncodeStruct
    SFixed32 --> EncodeStruct
    Float --> EncodeStruct
    Fixed64 --> EncodeStruct
    SFixed64 --> EncodeStruct
    Double --> EncodeStruct
    
    Fixed32 --> DecodeStruct
    SFixed32 --> DecodeStruct
    Float --> DecodeStruct
    Fixed64 --> DecodeStruct
    SFixed64 --> DecodeStruct
    Double --> DecodeStruct
```

Sources: [lib/blackboxprotobuf/lib/types/fixed.py:35-62](), [lib/blackboxprotobuf/lib/types/fixed.py:72-156]()

### Format String Mapping

Each fixed-size type uses a specific Python `struct` format string:

| Type | Format | Size | Description |
|------|--------|------|-------------|
| `fixed32` | `<I` | 4 bytes | Unsigned 32-bit integer, little-endian |
| `sfixed32` | `<i` | 4 bytes | Signed 32-bit integer, little-endian |
| `float` | `<f` | 4 bytes | 32-bit floating point, little-endian |
| `fixed64` | `<Q` | 8 bytes | Unsigned 64-bit integer, little-endian |
| `sfixed64` | `<q` | 8 bytes | Signed 64-bit integer, little-endian |
| `double` | `<d` | 8 bytes | 64-bit floating point, little-endian |

Sources: [lib/blackboxprotobuf/lib/types/fixed.py:65-156]()

## Wire Type System

The wire type system defines the low-level protobuf encoding formats. Each field in a protobuf message is encoded with a wire type that determines how to interpret the following bytes.

### Wire Type Constants

```mermaid
graph LR
    subgraph "Wire Type Values"
        VARINT["VARINT = 0<br/>Variable-length integers"]
        FIXED64["FIXED64 = 1<br/>64-bit fixed-size values"]
        LENGTH_DELIMITED["LENGTH_DELIMITED = 2<br/>Length-prefixed data"]
        START_GROUP["START_GROUP = 3<br/>Deprecated group start"]
        END_GROUP["END_GROUP = 4<br/>Deprecated group end"]
        FIXED32["FIXED32 = 5<br/>32-bit fixed-size values"]
    end
    
    subgraph "Type Categories"
        VarintTypes["uint, int, sint<br/>bool, enum"]
        Fixed32Types["fixed32, sfixed32<br/>float"]
        Fixed64Types["fixed64, sfixed64<br/>double"]
        LengthDelimTypes["string, bytes<br/>message, packed fields"]
    end
    
    VARINT --> VarintTypes
    FIXED32 --> Fixed32Types
    FIXED64 --> Fixed64Types
    LENGTH_DELIMITED --> LengthDelimTypes
```

Sources: [lib/blackboxprotobuf/lib/types/type_maps.py:82-106]()

## Type Registration and Integration

The type maps integrate all type implementations into the blackboxprotobuf system by providing lookup tables that connect type names to their implementations.

### Complete Type Registration

```mermaid
graph TB
    subgraph "Varint Types"
        UintType["'uint'"] --> UintEncoder["varint.encode_uvarint"]
        UintType --> UintDecoder["varint.decode_uvarint"]
        UintType --> UintWire["wiretypes.VARINT"]
        
        IntType["'int'"] --> IntEncoder["varint.encode_varint"]
        IntType --> IntDecoder["varint.decode_varint"]
        IntType --> IntWire["wiretypes.VARINT"]
        
        SintType["'sint'"] --> SintEncoder["varint.encode_svarint"]
        SintType --> SintDecoder["varint.decode_svarint"]
        SintType --> SintWire["wiretypes.VARINT"]
    end
    
    subgraph "Fixed32 Types"
        Fixed32Type["'fixed32'"] --> Fixed32Encoder["fixed.encode_fixed32"]
        Fixed32Type --> Fixed32Decoder["fixed.decode_fixed32"]
        Fixed32Type --> Fixed32Wire["wiretypes.FIXED32"]
        
        FloatType["'float'"] --> FloatEncoder["fixed.encode_float"]
        FloatType --> FloatDecoder["fixed.decode_float"]
        FloatType --> FloatWire["wiretypes.FIXED32"]
    end
    
    subgraph "Fixed64 Types"
        Fixed64Type["'fixed64'"] --> Fixed64Encoder["fixed.encode_fixed64"]
        Fixed64Type --> Fixed64Decoder["fixed.decode_fixed64"]
        Fixed64Type --> Fixed64Wire["wiretypes.FIXED64"]
        
        DoubleType["'double'"] --> DoubleEncoder["fixed.encode_double"]
        DoubleType --> DoubleDecoder["fixed.decode_double"]
        DoubleType --> DoubleWire["wiretypes.FIXED64"]
    end
    
    subgraph "Packed Types"
        PackedUintType["'packed_uint'"] --> PackedUintEncoder["generate_packed_encoder(varint.encode_uvarint)"]
        PackedUintType --> PackedUintDecoder["generate_packed_decoder(varint.decode_uvarint)"]
        PackedUintType --> PackedWire["wiretypes.LENGTH_DELIMITED"]
    end
```

Sources: [lib/blackboxprotobuf/lib/types/type_maps.py:33-80]()

### Error Handling Integration

The type system integrates with blackboxprotobuf's exception hierarchy to provide detailed error reporting with field path information:

| Exception Type | Usage | Path Information |
|----------------|-------|------------------|
| `EncoderException` | Thrown during encoding when values don't match expected types | Includes field path for nested messages |
| `DecoderException` | Thrown during decoding when binary data is malformed | Includes field path and buffer position |
| `TypedefException` | Thrown when type definitions are inconsistent | Includes typedef field path |

Sources: [lib/blackboxprotobuf/lib/exceptions.py:60-87](), [lib/blackboxprotobuf/lib/types/varint.py:45-55](), [lib/blackboxprotobuf/lib/types/fixed.py:38-46]()

---

# Page: Payload Handling

# Payload Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/blackboxprotobuf/lib/payloads/__init__.py](lib/blackboxprotobuf/lib/payloads/__init__.py)
- [lib/blackboxprotobuf/lib/payloads/grpc.py](lib/blackboxprotobuf/lib/payloads/grpc.py)
- [lib/blackboxprotobuf/lib/payloads/gzip.py](lib/blackboxprotobuf/lib/payloads/gzip.py)

</details>



The payload handling system provides support for different encodings and framing formats that wrap protobuf data, including gRPC message framing and gzip compression. This module enables blackboxprotobuf to automatically detect and decode various payload formats before processing the underlying protobuf messages.

This document covers the payload detection, decoding, and encoding infrastructure. For information about the core protobuf message processing, see [Message Processing Engine](#2.3). For details about the high-level APIs that use payload handling, see [Main API Functions](#2.1).

## System Overview

The payload handling system is implemented in the `blackboxprotobuf.lib.payloads` module and provides a pluggable architecture for supporting different payload formats. The system operates in two phases: automatic detection of payload types and explicit encoding/decoding by format name.

```mermaid
graph TB
    subgraph "Payload Detection"
        InputData["Raw Input Data"]
        FindDecoders["find_decoders()"]
        GzipCheck["is_gzip()"]
        GrpcCheck["is_grpc()"]
        DecoderList["Ordered Decoder List"]
    end
    
    subgraph "Decoding Pipeline"
        DecoderLoop["Try Each Decoder"]
        GzipDecoder["decode_gzip()"]
        GrpcDecoder["decode_grpc()"]
        NoneDecoder["_none_decoder()"]
        ProtobufData["Raw Protobuf Data"]
    end
    
    subgraph "Named Operations"
        DecodePayload["decode_payload()"]
        EncodePayload["encode_payload()"]
        FormatName["Format Identifier String"]
    end
    
    InputData --> FindDecoders
    FindDecoders --> GzipCheck
    FindDecoders --> GrpcCheck
    GzipCheck --> DecoderList
    GrpcCheck --> DecoderList
    
    DecoderList --> DecoderLoop
    DecoderLoop --> GzipDecoder
    DecoderLoop --> GrpcDecoder
    DecoderLoop --> NoneDecoder
    GzipDecoder --> ProtobufData
    GrpcDecoder --> ProtobufData
    NoneDecoder --> ProtobufData
    
    FormatName --> DecodePayload
    FormatName --> EncodePayload
    DecodePayload --> ProtobufData
```

**Sources:** [lib/blackboxprotobuf/lib/payloads/__init__.py:37-50](), [lib/blackboxprotobuf/lib/payloads/__init__.py:59-72](), [lib/blackboxprotobuf/lib/payloads/__init__.py:75-92]()

## Auto-Detection System

The `find_decoders()` function implements an ordered detection system that returns a list of potential decoders from most specific to least specific. This approach minimizes false positives by prioritizing more specific format detection.

```mermaid
graph LR
    subgraph "Detection Flow"
        RawBytes["Input Bytes"]
        GzipMagic["Gzip Magic Bytes Check<br/>0x1F 0x8B 0x08"]
        GrpcHeader["gRPC Header Validation<br/>Compression + Length"]
        DecoderOrder["Decoder Priority Order"]
    end
    
    subgraph "Decoder Functions"
        DecodeGzip["gzip.decode_gzip"]
        DecodeGrpc["grpc.decode_grpc"]  
        DecodeNone["_none_decoder"]
    end
    
    RawBytes --> GzipMagic
    RawBytes --> GrpcHeader
    GzipMagic --> DecoderOrder
    GrpcHeader --> DecoderOrder
    
    DecoderOrder --> DecodeGzip
    DecoderOrder --> DecodeGrpc
    DecoderOrder --> DecodeNone
```

The detection system uses format-specific magic bytes and structural validation:

| Format | Detection Method | Priority |
|--------|------------------|----------|
| gzip | Magic bytes `0x1F 0x8B 0x08` | High |
| gRPC | Header structure validation | High |
| none | Always matches (fallback) | Lowest |

The `_none_decoder()` function serves as the fallback decoder that returns the input data unchanged, ensuring the detection system always has a viable decoder.

**Sources:** [lib/blackboxprotobuf/lib/payloads/__init__.py:37-50](), [lib/blackboxprotobuf/lib/payloads/__init__.py:53-55](), [lib/blackboxprotobuf/lib/payloads/gzip.py:31-33](), [lib/blackboxprotobuf/lib/payloads/grpc.py:33-50]()

## gRPC Payload Handling

The gRPC payload handler implements the gRPC-over-HTTP/2 framing specification, supporting multiple protobuf messages within a single gRPC payload. Each message is prefixed with a 5-byte header containing compression flags and message length.

```mermaid
graph TB
    subgraph "gRPC Frame Structure"
        GrpcPayload["gRPC Payload Bytes"]
        Header1["Header 1<br/>Compression(1) + Length(4)"]
        Message1["Protobuf Message 1"]
        Header2["Header 2<br/>Compression(1) + Length(4)"]
        Message2["Protobuf Message 2"]
        HeaderN["Header N<br/>Compression(1) + Length(4)"]
        MessageN["Protobuf Message N"]
    end
    
    subgraph "Processing Functions"
        IsGrpc["is_grpc()"]
        DecodeGrpc["decode_grpc()"]
        EncodeGrpc["encode_grpc()"]
    end
    
    GrpcPayload --> Header1
    Header1 --> Message1
    Message1 --> Header2
    Header2 --> Message2
    Message2 --> HeaderN
    HeaderN --> MessageN
    
    GrpcPayload --> IsGrpc
    IsGrpc --> DecodeGrpc
    DecodeGrpc --> EncodeGrpc
```

### gRPC Frame Validation

The `is_grpc()` function validates the entire payload structure by parsing all frames:

- Compression byte must be `0x00` (uncompressed)
- Message length is encoded as big-endian 32-bit integer
- Total payload length must match sum of all frame lengths
- At least one complete frame must be present

### Multi-Message Support

The `decode_grpc()` function returns either a single bytes object for single-message payloads or a list of bytes objects for multi-message payloads. This allows the system to handle gRPC streaming scenarios where multiple protobuf messages are concatenated.

**Sources:** [lib/blackboxprotobuf/lib/payloads/grpc.py:33-50](), [lib/blackboxprotobuf/lib/payloads/grpc.py:53-100](), [lib/blackboxprotobuf/lib/payloads/grpc.py:102-118]()

## gzip Payload Handling

The gzip payload handler provides compression and decompression support using the standard gzip format. This is commonly used in HTTP scenarios where protobuf data is compressed for transmission efficiency.

```mermaid
graph LR
    subgraph "gzip Operations"
        CompressedData["Gzip Compressed Bytes"]
        MagicCheck["Magic Bytes Validation<br/>0x1F 0x8B 0x08"]
        Decompressor["zlib.decompressobj(31)"]
        ProtobufBytes["Raw Protobuf Bytes"]
        Compressor["zlib.compressobj(-1, DEFLATED, 31)"]
    end
    
    subgraph "Handler Functions"
        IsGzip["is_gzip()"]
        DecodeGzip["decode_gzip()"]
        EncodeGzip["encode_gzip()"]
    end
    
    CompressedData --> MagicCheck
    MagicCheck --> IsGzip
    IsGzip --> DecodeGzip
    DecodeGzip --> Decompressor
    Decompressor --> ProtobufBytes
    
    ProtobufBytes --> EncodeGzip
    EncodeGzip --> Compressor
    Compressor --> CompressedData
```

### Implementation Details

The gzip implementation uses `zlib` with window bits set to 31, which enables gzip header processing. The `decode_gzip()` function validates magic bytes before decompression, while `encode_gzip()` applies compression with default settings and proper finalization.

Unlike gRPC, gzip does not support multiple message payloads and will raise a `BlackboxProtobufException` if passed a list of buffers during encoding.

**Sources:** [lib/blackboxprotobuf/lib/payloads/gzip.py:31-44](), [lib/blackboxprotobuf/lib/payloads/gzip.py:47-54]()

## Named Decoder/Encoder Interface

The payload system provides a name-based interface through `decode_payload()` and `encode_payload()` functions, allowing explicit specification of payload formats. This is used when the payload format is known in advance or needs to be preserved during encode/decode cycles.

```mermaid
graph TB
    subgraph "Named Interface"
        PayloadBytes["Payload Bytes"]
        FormatName["Format Name String"]
        DecodePayload["decode_payload()"]
        EncodePayload["encode_payload()"]
        ProcessedBytes["Processed Bytes"]
    end
    
    subgraph "Format Routing"
        FormatCheck{"Format Name Check"}
        GrpcHandler["grpc.decode_grpc()<br/>grpc.encode_grpc()"]
        GzipHandler["gzip.decode_gzip()<br/>gzip.encode_gzip()"]
        NoneHandler["Direct Pass-through"]
    end
    
    PayloadBytes --> DecodePayload
    FormatName --> DecodePayload
    DecodePayload --> FormatCheck
    
    FormatCheck -->|"grpc*"| GrpcHandler
    FormatCheck -->|"gzip"| GzipHandler
    FormatCheck -->|"none/null"| NoneHandler
    
    GrpcHandler --> ProcessedBytes
    GzipHandler --> ProcessedBytes
    NoneHandler --> ProcessedBytes
    
    ProcessedBytes --> EncodePayload
    FormatName --> EncodePayload
```

### Supported Format Names

| Format Name | Handler | Description |
|-------------|---------|-------------|
| `"grpc"` | `grpc` module | gRPC framing with no compression |
| `"gzip"` | `gzip` module | Standard gzip compression |
| `"none"` or `None` | Direct pass-through | No payload processing |

The system performs case-insensitive format name matching and raises `BlackboxProtobufException` for unknown format names.

**Sources:** [lib/blackboxprotobuf/lib/payloads/__init__.py:59-72](), [lib/blackboxprotobuf/lib/payloads/__init__.py:75-92]()

## Integration with Core Library

The payload handling system integrates with the core blackboxprotobuf library through the main API functions. The typical processing flow involves payload detection and decoding before protobuf message processing, with encoding applied after message construction.

```mermaid
sequenceDiagram
    participant API as "Main API Functions"
    participant PayloadSystem as "Payload System"
    participant GrpcHandler as "gRPC Handler"
    participant GzipHandler as "gzip Handler"
    participant ProtobufProcessor as "Protobuf Processor"
    
    API->>PayloadSystem: find_decoders(raw_data)
    PayloadSystem->>GzipHandler: is_gzip(raw_data)
    GzipHandler-->>PayloadSystem: False
    PayloadSystem->>GrpcHandler: is_grpc(raw_data)
    GrpcHandler-->>PayloadSystem: True
    PayloadSystem-->>API: [decode_grpc, _none_decoder]
    
    API->>GrpcHandler: decode_grpc(raw_data)
    GrpcHandler-->>API: (protobuf_bytes, "grpc")
    
    API->>ProtobufProcessor: decode_message(protobuf_bytes)
    ProtobufProcessor-->>API: (message_dict, typedef)
    
    Note over API: User modifies message_dict
    
    API->>ProtobufProcessor: encode_message(message_dict, typedef)
    ProtobufProcessor-->>API: protobuf_bytes
    
    API->>GrpcHandler: encode_grpc(protobuf_bytes, "grpc")
    GrpcHandler-->>API: encoded_payload
```

The payload system maintains format information through the encoding string returned by decoders, allowing proper round-trip encoding while preserving the original payload format.

**Sources:** [lib/blackboxprotobuf/lib/payloads/__init__.py:37-50](), [lib/blackboxprotobuf/lib/payloads/__init__.py:59-72](), [lib/blackboxprotobuf/lib/payloads/__init__.py:75-92]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/blackboxprotobuf/lib/config.py](lib/blackboxprotobuf/lib/config.py)

</details>



## Purpose and Scope

This document covers the configuration management system in blackboxprotobuf, specifically the `Config` class and how it controls library behavior. The configuration system allows users to customize default type mappings, binary handling, and message processing options. For information about the core type system implementation, see [Type System Implementation](#2.4). For details about the main API functions that use these configurations, see [Main API Functions](#2.1).

## Config Class Overview

The configuration system is centered around the `Config` class, which provides a centralized way to manage library-wide settings and customizations. The primary configuration object is accessible through the global `default` instance.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigClass["Config"]
        DefaultInstance["default"]
        KnownTypes["known_types"]
        DefaultTypes["default_types"]
        BinaryConfig["default_binary_type"]
        OrderConfig["preserve_field_order"]
    end
    
    subgraph "Core Processing"
        TypeMaps["type_maps"]
        LengthDelim["length_delim"]
        TypeInference["Type Inference"]
        WireTypeDefaults["WIRE_TYPE_DEFAULTS"]
    end
    
    subgraph "API Layer"
        DecodeAPI["decode_message"]
        EncodeAPI["encode_message"]
        ValidationAPI["validate_typedef"]
    end
    
    ConfigClass --> DefaultInstance
    DefaultInstance --> KnownTypes
    DefaultInstance --> DefaultTypes
    DefaultInstance --> BinaryConfig
    DefaultInstance --> OrderConfig
    
    DefaultTypes --> TypeMaps
    DefaultTypes --> WireTypeDefaults
    KnownTypes --> TypeInference
    OrderConfig --> LengthDelim
    BinaryConfig --> TypeInference
    
    DecodeAPI --> DefaultInstance
    EncodeAPI --> DefaultInstance
    ValidationAPI --> DefaultInstance
```

Sources: [lib/blackboxprotobuf/lib/config.py:36-71]()

## Configuration Options

The `Config` class manages several key configuration categories:

### Known Types Registry

The `known_types` dictionary maintains a registry of message type names mapped to their type definitions. This serves as a global type cache for recognized message structures.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `known_types` | `Dict[str, TypeDefDict]` | Maps message type names to type definitions |

### Default Type Mappings

The configuration system allows overriding default type assignments for specific wire types:

| Attribute | Type | Default | Purpose |
|-----------|------|---------|---------|
| `default_types` | `Dict[int, str]` | `{}` | Maps wire types to preferred type names |
| `default_binary_type` | `str` | `"bytes"` | Default type for binary data |

### Message Processing Behavior

| Attribute | Type | Default | Purpose |
|-----------|------|---------|---------|
| `preserve_field_order` | `bool` | `True` | Whether to maintain field order during encoding |

Sources: [lib/blackboxprotobuf/lib/config.py:41-56]()

## Type Resolution Process

The configuration system integrates with the type resolution process through the `get_default_type` method:

```mermaid
flowchart TD
    Start["get_default_type(wiretype)"]
    CheckCustom["Check config.default_types[wiretype]"]
    CheckGlobal["Check type_maps.WIRE_TYPE_DEFAULTS[wiretype]"]
    Found["Return default type"]
    NotFound["Raise DecoderException"]
    
    Start --> CheckCustom
    CheckCustom -->|"Custom type found"| Found
    CheckCustom -->|"No custom type"| CheckGlobal
    CheckGlobal -->|"Global default found"| Found
    CheckGlobal -->|"No global default"| NotFound
```

Sources: [lib/blackboxprotobuf/lib/config.py:58-68]()

## Configuration Usage Patterns

### Basic Configuration Access

The library provides a global default configuration instance:

```python
from blackboxprotobuf.lib.config import default
```

### Custom Type Defaults

Users can override default type assignments for specific wire types:

```python
# Make all varint fields signed by default
default.default_types[0] = 'sint32'

# Make all fixed32 fields float by default  
default.default_types[5] = 'float'
```

### Binary Type Configuration

The default binary type can be customized for handling unrecognized binary data:

```python
# Use hex representation for binary data
default.default_binary_type = 'bytes_hex'
```

### Field Order Preservation

Control whether the library maintains field order during encoding:

```python
# Disable field order preservation for performance
default.preserve_field_order = False
```

Sources: [lib/blackboxprotobuf/lib/config.py:44-56]()

## Integration with Core Components

### Type System Integration

The configuration system integrates with the type system through several mechanisms:

```mermaid
graph LR
    subgraph "Configuration Flow"
        ConfigInstance["Config Instance"]
        GetDefaultType["get_default_type()"]
        DefaultTypes["default_types"]
        WireTypeDefaults["WIRE_TYPE_DEFAULTS"]
    end
    
    subgraph "Type Processing"
        TypeInference["Type Inference"]
        TypeMaps["type_maps"]
        MessageDecoding["Message Decoding"]
    end
    
    ConfigInstance --> GetDefaultType
    GetDefaultType --> DefaultTypes
    GetDefaultType --> WireTypeDefaults
    GetDefaultType --> TypeInference
    TypeInference --> MessageDecoding
    TypeMaps --> WireTypeDefaults
```

### Exception Handling

The configuration system includes error handling for invalid wire types:

- `DecoderException` is raised when no default type can be found for a wire type
- The exception provides context about which wire type caused the failure

Sources: [lib/blackboxprotobuf/lib/config.py:24-26](), [lib/blackboxprotobuf/lib/config.py:64-67]()

## Default Configuration Instance

The library provides a pre-configured default instance that serves as the global configuration:

### Default Values

| Setting | Default Value | Description |
|---------|---------------|-------------|
| `known_types` | `{}` | Empty type registry |
| `default_binary_type` | `"bytes"` | Standard binary representation |
| `default_types` | `{}` | No custom type overrides |
| `preserve_field_order` | `True` | Maintain field order |

### Global Access

The default configuration is accessible via:

```python
from blackboxprotobuf.lib.config import default
```

This instance is used by all core API functions unless a custom configuration is explicitly provided.

Sources: [lib/blackboxprotobuf/lib/config.py:71]()

## Configuration Best Practices

### Type Registry Management

- Use descriptive names for known types that reflect their purpose
- Avoid naming conflicts between different message types
- Consider using hierarchical naming schemes for complex projects

### Default Type Customization

- Override wire type defaults sparingly to avoid unexpected behavior
- Document any custom type mappings for team members
- Test custom configurations thoroughly with representative data

### Performance Considerations

- Disabling `preserve_field_order` can improve encoding performance
- Large `known_types` registries may impact memory usage
- Consider clearing unused type definitions periodically

Sources: [lib/blackboxprotobuf/lib/config.py:51-56]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burp/blackboxprotobuf/__init__.py](burp/blackboxprotobuf/__init__.py)
- [burp/blackboxprotobuf/burp/editor.py](burp/blackboxprotobuf/burp/editor.py)
- [burp/blackboxprotobuf/burp/extender.py](burp/blackboxprotobuf/burp/extender.py)
- [burp/blackboxprotobuf/burp/typedef_editor.py](burp/blackboxprotobuf/burp/typedef_editor.py)
- [burp/blackboxprotobuf/burp/typedef_tab.py](burp/blackboxprotobuf/burp/typedef_tab.py)
- [lib/CLI.md](lib/CLI.md)
- [lib/poetry.lock](lib/poetry.lock)
- [lib/pyproject.toml](lib/pyproject.toml)
- [mitmproxy/README.md](mitmproxy/README.md)
- [mitmproxy/bbpb.py](mitmproxy/bbpb.py)

</details>



This page documents the three primary user interfaces that blackboxprotobuf provides for interacting with protobuf messages: the command-line interface (CLI), Burp Suite extension, and mitmproxy addon. Each interface provides different workflows suited to different use cases, from automated scripting to interactive web application testing.

For information about the core library APIs that these interfaces utilize, see [Core Library](#2). For details about the underlying message processing engine, see [Message Processing Engine](#2.3).

## Interface Architecture Overview

The three user interfaces are built as separate layers on top of the core blackboxprotobuf library, each tailored to different environments and workflows:

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Interface<br/>blackboxprotobuf.__main__"]
        BurpExt["Burp Suite Extension<br/>BurpExtender"]
        MitmAddon["mitmproxy Addon<br/>BlackboxProtobufAddon"]
    end
    
    subgraph "Core Library Integration"
        SharedAPI["blackboxprotobuf.lib.api<br/>decode_message<br/>encode_message<br/>protobuf_to_json<br/>protobuf_from_json"]
        PayloadAPI["blackboxprotobuf.lib.payloads<br/>find_decoders<br/>encode_payload"]
        ConfigAPI["blackboxprotobuf.lib.config<br/>Config class<br/>known_types"]
    end
    
    subgraph "Platform Integration"
        StdIO["stdin/stdout<br/>File I/O"]
        BurpAPI["Burp Suite APIs<br/>IMessageEditorTab<br/>IBurpExtender"]
        MitmAPI["mitmproxy APIs<br/>contentviews<br/>command framework"]
    end
    
    CLI --> SharedAPI
    CLI --> PayloadAPI
    CLI --> StdIO
    
    BurpExt --> SharedAPI
    BurpExt --> ConfigAPI
    BurpExt --> BurpAPI
    
    MitmAddon --> SharedAPI
    MitmAddon --> PayloadAPI
    MitmAddon --> MitmAPI
```

Sources: [lib/pyproject.toml:29-30](), [burp/blackboxprotobuf/burp/extender.py:49](), [mitmproxy/bbpb.py:61](), [burp/blackboxprotobuf/burp/editor.py:70]()

## Command Line Interface

The CLI is implemented as a Python module entry point that provides encoding and decoding functionality for shell scripts and command-line workflows. It supports both simple decoding operations and complex payload transformation workflows.

### CLI Architecture

```mermaid
graph LR
    subgraph "CLI Entry Points"
        MainModule["blackboxprotobuf.__main__<br/>main()"]
        ScriptEntry["bbpb script<br/>Poetry entry point"]
    end
    
    subgraph "Input Sources"
        StdinBinary["stdin<br/>Binary protobuf"]
        StdinJSON["stdin<br/>JSON payload"]
        TypeFile["Input type file<br/>-it/--input-type"]
    end
    
    subgraph "Processing Modes"
        DecodeMode["Decode Mode<br/>protobuf_to_json"]
        EncodeMode["Encode Mode<br/>protobuf_from_json"]
        PayloadMode["Payload Handling<br/>find_decoders<br/>encode_payload"]
    end
    
    subgraph "Output Targets"
        StdoutJSON["stdout<br/>JSON message"]
        StdoutBinary["stdout<br/>Binary protobuf"]
        TypeFileOut["Output type file<br/>-ot/--output-type"]
    end
    
    MainModule --> DecodeMode
    MainModule --> EncodeMode
    ScriptEntry --> MainModule
    
    StdinBinary --> DecodeMode
    StdinJSON --> EncodeMode
    TypeFile --> DecodeMode
    TypeFile --> EncodeMode
    
    DecodeMode --> PayloadMode
    EncodeMode --> PayloadMode
    
    DecodeMode --> StdoutJSON
    EncodeMode --> StdoutBinary
    DecodeMode --> TypeFileOut
```

Sources: [lib/pyproject.toml:29-30](), [lib/CLI.md:20-27](), [lib/CLI.md:56-84]()

The CLI supports several key operation modes:

| Mode | Argument | Input | Output | Use Case |
|------|----------|-------|---------|----------|
| Decode | (default) | Binary protobuf | JSON + typedef | Message inspection |
| Raw Decode | `-r/--raw-decode` | Binary protobuf | JSON only | Simple viewing |
| Encode | `-e/--encode` | JSON + typedef | Binary protobuf | Message generation |
| JSON Mode | `-j/--json-protobuf` | JSON wrapper | JSON wrapper | Tool integration |

## Burp Suite Extension

The Burp Suite extension provides interactive protobuf editing capabilities within Burp's proxy, repeater, and other tools. It consists of multiple integrated components that handle message editing, type management, and persistent storage.

### Extension Component Architecture

```mermaid
graph TB
    subgraph "Burp Extension Entry"
        BurpExtender["BurpExtender<br/>IBurpExtender<br/>IExtensionStateListener"]
    end
    
    subgraph "Message Editor Integration"
        TabFactory["ProtoBufEditorTabFactory<br/>IMessageEditorTabFactory"]
        EditorTab["ProtoBufEditorTab<br/>IMessageEditorTab"]
        MessageInfo["MessageInfo<br/>HTTP message parsing"]
        PayloadInfo["PayloadInfo<br/>Payload extraction"]
    end
    
    subgraph "Type Management"
        TypedefTab["TypeDefinitionTab<br/>ITab"]
        TypedefEditor["TypeEditorWindow<br/>JDialog"]
        KnownTypes["DefaultListModel<br/>known_message_model"]
    end
    
    subgraph "Data Persistence"
        ExtensionSettings["Burp Extension Settings<br/>saveExtensionSetting<br/>loadExtensionSetting"]
        UserFuncs["user_funcs.py<br/>User customization hooks"]
    end
    
    BurpExtender --> TabFactory
    BurpExtender --> TypedefTab
    BurpExtender --> KnownTypes
    BurpExtender --> ExtensionSettings
    
    TabFactory --> EditorTab
    EditorTab --> MessageInfo
    EditorTab --> PayloadInfo
    EditorTab --> TypedefEditor
    
    TypedefTab --> TypedefEditor
    TypedefTab --> KnownTypes
    
    EditorTab --> UserFuncs
```

Sources: [burp/blackboxprotobuf/burp/extender.py:49-130](), [burp/blackboxprotobuf/burp/editor.py:58-68](), [burp/blackboxprotobuf/burp/typedef_tab.py:47](), [burp/blackboxprotobuf/burp/typedef_editor.py:42]()

### Key Extension Classes

The extension implements several core classes:

**BurpExtender** [burp/blackboxprotobuf/burp/extender.py:49]()
- Main extension entry point implementing `IBurpExtender`
- Manages global state including `saved_types` dictionary and `known_message_model`
- Coordinates between message editor tabs and type definition management
- Handles extension lifecycle with `extensionUnloaded()` method

**ProtoBufEditorTab** [burp/blackboxprotobuf/burp/editor.py:70]()
- Implements `IMessageEditorTab` for HTTP message editing
- Provides `setMessage()` and `getMessage()` methods for protobuf conversion
- Uses threading via `thread_executor` for non-blocking message processing
- Integrates with `FilteredMessageModel` for type selection

**TypeDefinitionTab** [burp/blackboxprotobuf/burp/typedef_tab.py:47]()
- Standalone tab for managing global type definitions
- Provides import/export functionality for `.proto` files and JSON
- Allows CRUD operations on `default_config.known_types`

## mitmproxy Addon

The mitmproxy addon provides automated protobuf detection and editing capabilities within mitmproxy's flow interception framework. It integrates with mitmproxy's content view system and command framework.

### Addon Architecture

```mermaid
graph TB
    subgraph "Addon Entry Point"
        MainAddon["BlackboxProtobufAddon<br/>mitmproxy addon"]
        ContentView["BlackboxProtobufView<br/>contentviews.View"]
    end
    
    subgraph "Command Framework"
        EditCmd["bbpb.edit<br/>@command.command"]
        EditTypeCmd["bbpb.edit_type<br/>@command.command"]
        ApplyTypeCmd["bbpb.apply_type<br/>@command.command"]
        NewTypeCmd["bbpb.new_type<br/>@command.command"]
        DelTypeCmd["bbpb.del_type<br/>@command.command"]
    end
    
    subgraph "Project Management"
        ProjectSave["bbpb.project.save<br/>@command.command"]
        ProjectLoad["bbpb.project.load<br/>@command.command"]
        ProjectConfig["bbpb_project_file<br/>Configuration option"]
    end
    
    subgraph "Data Management"
        TypedefLookup["typedef_lookup<br/>dict[str, typedef]"]
        BBPBConfig["bbpb_config<br/>blackboxprotobuf.lib.config.Config"]
        MessageHash["_message_hash()<br/>Flow identification"]
    end
    
    subgraph "Editor Integration"
        ValidatingEditor["_spawn_validating_editor()<br/>Text editor with validation"]
        FlowResolution["_resolve_type()<br/>Flow part resolution"]
        ProtobufDecode["_decode_protobuf()<br/>Payload processing"]
    end
    
    MainAddon --> ContentView
    MainAddon --> EditCmd
    MainAddon --> EditTypeCmd
    MainAddon --> ApplyTypeCmd
    MainAddon --> NewTypeCmd
    MainAddon --> DelTypeCmd
    MainAddon --> ProjectSave
    MainAddon --> ProjectLoad
    
    MainAddon --> TypedefLookup
    MainAddon --> BBPBConfig
    
    EditCmd --> ValidatingEditor
    EditTypeCmd --> ValidatingEditor
    EditCmd --> FlowResolution
    EditTypeCmd --> FlowResolution
    
    ContentView --> MessageHash
    ContentView --> ProtobufDecode
    
    ProjectSave --> ProjectConfig
    ProjectLoad --> ProjectConfig
```

Sources: [mitmproxy/bbpb.py:61-425](), [mitmproxy/bbpb.py:427](), [mitmproxy/bbpb.py:127-425]()

### Key Addon Features

**Content View Integration** [mitmproxy/bbpb.py:427]()
- Automatically detects and displays protobuf content in HTTP flows and WebSocket messages
- Uses `render_priority()` method to compete with other content views
- Supports both gRPC and raw protobuf message types

**Command System** [mitmproxy/bbpb.py:127-425]()
- Provides interactive commands for editing messages and type definitions
- Supports flow part selection: `request-body`, `response-body`, `websocket-request`, `websocket-response`
- Uses `_spawn_validating_editor()` for safe text editing with error handling

**Project Persistence** [mitmproxy/bbpb.py:79-125]()
- Automatic saving/loading via `bbpb_project_file` configuration option
- Manual project management through `bbpb.project.save` and `bbpb.project.load` commands
- Stores both type definitions and endpoint-to-type mappings

### Message Hash Strategy

The addon uses a sophisticated message hashing strategy [mitmproxy/bbpb.py:488-524]() to associate type definitions with specific endpoints:

| Flow Type | Hash Format | Purpose |
|-----------|-------------|---------|
| HTTP Request | `request\|{url}` | Request-specific types |
| HTTP Response | `response\|{url}` | Response-specific types |
| WebSocket Request | `websocket-request\|{url}` | Client-to-server messages |
| WebSocket Response | `websocket-response\|{url}` | Server-to-client messages |

Sources: [mitmproxy/bbpb.py:488-524]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CLI.md](lib/CLI.md)
- [lib/blackboxprotobuf/__main__.py](lib/blackboxprotobuf/__main__.py)
- [lib/blackboxprotobuf/lib/pytypes.py](lib/blackboxprotobuf/lib/pytypes.py)
- [lib/blackboxprotobuf/lib/typedef.py](lib/blackboxprotobuf/lib/typedef.py)
- [lib/poetry.lock](lib/poetry.lock)
- [lib/pyproject.toml](lib/pyproject.toml)

</details>



The blackboxprotobuf Command Line Interface (CLI) provides a standalone tool for decoding and encoding Protocol Buffer messages without requiring schema definitions. The CLI serves as a primary user interface to the blackboxprotobuf core library, enabling integration with shell scripts, automation tools, and manual analysis workflows.

This document covers the CLI's architecture, command-line options, input/output formats, and integration patterns. For information about the core library functions that power the CLI, see [Main API Functions](#2.1). For details about the Burp Suite and mitmproxy interfaces, see [Burp Suite Extension](#3.2) and [mitmproxy Addon](#3.3).

## Installation and Entry Points

The CLI is distributed as part of the `bbpb` Python package and can be accessed through multiple entry points:

| Entry Method | Command | Configuration |
|--------------|---------|---------------|
| Poetry Script | `bbpb` | [lib/pyproject.toml:29-30]() |
| Python Module | `python -m blackboxprotobuf` | [lib/blackboxprotobuf/__main__.py:314]() |
| Direct Execution | `python __main__.py` | [lib/blackboxprotobuf/__main__.py:314]() |

The primary entry point is the `main()` function located at [lib/blackboxprotobuf/__main__.py:35-125](), which handles argument parsing and delegates to encoding or decoding functions based on the specified mode.

Sources: [lib/pyproject.toml:29-30](), [lib/blackboxprotobuf/__main__.py:35-125]()

## CLI Architecture and Command Flow

```mermaid
graph TB
    subgraph "Entry Points"
        bbpb["bbpb command"]
        python_m["python -m blackboxprotobuf"]
        direct["python __main__.py"]
    end
    
    subgraph "Argument Processing"
        main["main()"]
        argparse["argparse.ArgumentParser"]
        args["Parsed Arguments"]
    end
    
    subgraph "Mode Selection"
        encode_check{"args.encode?"}
        json_check{"args.json_protobuf?"}
    end
    
    subgraph "Input Processing"
        read_input["_read_input()"]
        read_typedef["_read_input_typedef_arg()"]
        read_json_enc["_read_input_json_encoding()"]
        read_json_dec["_read_input_json_decoding()"]
    end
    
    subgraph "Core Processing"
        encode_func["_encode()"]
        decode_func["_decode()"]
    end
    
    subgraph "Output Generation"
        write_output["_write_output()"]
        write_typedef["_write_output_typedef_arg()"]
        to_json["_to_json()"]
    end
    
    bbpb --> main
    python_m --> main
    direct --> main
    
    main --> argparse
    argparse --> args
    args --> encode_check
    
    encode_check -->|Yes| read_json_enc
    encode_check -->|No| json_check
    json_check -->|Yes| read_json_dec
    json_check -->|No| read_input
    
    read_input --> decode_func
    read_json_enc --> encode_func
    read_json_dec --> decode_func
    
    encode_func --> write_output
    decode_func --> write_output
    decode_func --> write_typedef
    
    write_output --> to_json
    write_typedef --> to_json
    
    read_typedef -.-> read_json_enc
    read_typedef -.-> decode_func
```

Sources: [lib/blackboxprotobuf/__main__.py:35-125](), [lib/blackboxprotobuf/__main__.py:227-254](), [lib/blackboxprotobuf/__main__.py:257-310]()

## Command Line Arguments and Configuration

The CLI uses `argparse.ArgumentParser` to process command-line options. The argument configuration is defined at [lib/blackboxprotobuf/__main__.py:37-79]():

| Argument | Short | Type | Purpose |
|----------|-------|------|---------|
| `--encode` | `-e` | Flag | Switch to encoding mode |
| `--json-protobuf` | `-j` | Flag | Use JSON input/output format |
| `--compact` | | Flag | Generate compact JSON output |
| `--payload-encoding` | `-pe` | String | Override payload wrapper encoding |
| `--input-type` | `-it` | String | File path for input type definition |
| `--output-type` | `-ot` | String | File path for output type definition |
| `--raw-decode` | `-r` | Flag | Output only decoded message, no typedef |

### Argument Processing Functions

```mermaid
graph LR
    subgraph "Input Argument Processing"
        args["Command Line Args"]
        input_type_check{"--input-type?"}
        payload_enc_check{"--payload-encoding?"}
        read_typedef_func["_read_input_typedef_arg()"]
    end
    
    subgraph "Type Definition Loading"
        file_read["File Read"]
        json_parse["JSON Parse"]
        typedef_extract["Extract typedef/payload_encoding"]
    end
    
    subgraph "Output Argument Processing"
        output_type_check{"--output-type?"}
        write_typedef_func["_write_output_typedef_arg()"]
        file_write["File Write"]
    end
    
    args --> input_type_check
    args --> payload_enc_check
    input_type_check -->|Yes| read_typedef_func
    read_typedef_func --> file_read
    file_read --> json_parse
    json_parse --> typedef_extract
    
    args --> output_type_check
    output_type_check -->|Yes| write_typedef_func
    write_typedef_func --> file_write
```

Sources: [lib/blackboxprotobuf/__main__.py:86-91](), [lib/blackboxprotobuf/__main__.py:151-159](), [lib/blackboxprotobuf/__main__.py:162-165]()

## Core Library Integration

The CLI integrates with the blackboxprotobuf core library through well-defined API calls and data structures:

```mermaid
graph TB
    subgraph "CLI Layer"
        cli_encode["_encode()"]
        cli_decode["_decode()"]
        json_processing["JSON Processing"]
    end
    
    subgraph "Core API Integration"
        api_module["blackboxprotobuf.lib.api"]
        payloads_module["blackboxprotobuf.lib.payloads"]
        exceptions_module["blackboxprotobuf.lib.exceptions"]
    end
    
    subgraph "Core API Functions"
        protobuf_from_json["api.protobuf_from_json()"]
        protobuf_to_json["api.protobuf_to_json()"]
        encode_payload["payloads.encode_payload()"]
        decode_payload["payloads.decode_payload()"]
        find_decoders["payloads.find_decoders()"]
    end
    
    subgraph "Data Types"
        message_type["Message (Dict)"]
        typedef_type["TypeDefDict"]
        binary_data["bytes"]
        json_data["JSON String"]
    end
    
    cli_encode --> protobuf_from_json
    cli_encode --> encode_payload
    cli_decode --> protobuf_to_json
    cli_decode --> decode_payload
    cli_decode --> find_decoders
    
    protobuf_from_json --> json_data
    protobuf_from_json --> typedef_type
    protobuf_to_json --> binary_data
    encode_payload --> binary_data
    
    json_processing --> message_type
    json_processing --> json_data
```

Sources: [lib/blackboxprotobuf/__main__.py:29-32](), [lib/blackboxprotobuf/__main__.py:239](), [lib/blackboxprotobuf/__main__.py:270](), [lib/blackboxprotobuf/__main__.py:273]()

## Input/Output Processing Pipeline

The CLI supports multiple input and output formats, with different processing paths based on the specified mode and format options:

### Decoding Pipeline

```mermaid
graph LR
    subgraph "Input Sources"
        stdin_binary["stdin (binary)"]
        stdin_text["stdin (JSON)"]
        typedef_file["Type Definition File"]
    end
    
    subgraph "Input Processing"
        read_input_func["_read_input()"]
        read_json_dec_func["_read_input_json_decoding()"]
        base64_decode["base64.b64decode()"]
    end
    
    subgraph "Payload Processing"
        find_decoders_func["payloads.find_decoders()"]
        decode_payload_func["payloads.decode_payload()"]
        payload_loop["Decoder Loop"]
    end
    
    subgraph "Core Decoding"
        protobuf_to_json_func["api.protobuf_to_json()"]
        json_loads["json.loads()"]
    end
    
    subgraph "Output Generation"
        output_format{"Output Format"}
        raw_output["Raw Message"]
        full_output["Message + TypeDef"]
        write_output_func["_write_output()"]
    end
    
    stdin_binary --> read_input_func
    stdin_text --> read_json_dec_func
    read_json_dec_func --> base64_decode
    
    read_input_func --> find_decoders_func
    base64_decode --> decode_payload_func
    find_decoders_func --> payload_loop
    payload_loop --> protobuf_to_json_func
    decode_payload_func --> protobuf_to_json_func
    
    protobuf_to_json_func --> json_loads
    json_loads --> output_format
    output_format -->|"--raw-decode"| raw_output
    output_format -->|"default"| full_output
    
    raw_output --> write_output_func
    full_output --> write_output_func
```

Sources: [lib/blackboxprotobuf/__main__.py:129-136](), [lib/blackboxprotobuf/__main__.py:207-224](), [lib/blackboxprotobuf/__main__.py:257-310]()

### Encoding Pipeline

```mermaid
graph LR
    subgraph "Input Sources"
        stdin_json["stdin (JSON)"]
        message_field["message field"]
        typedef_field["typedef field"]
        typedef_file_enc["Type Definition File"]
    end
    
    subgraph "Input Validation"
        message_check{"Valid Message?"}
        typedef_check{"Valid TypeDef?"}
        validation_error["Validation Error"]
    end
    
    subgraph "JSON Processing"
        json_dumps["json.dumps()"]
        read_json_enc_func["_read_input_json_encoding()"]
    end
    
    subgraph "Core Encoding"
        protobuf_from_json_func["api.protobuf_from_json()"]
        encode_payload_func["payloads.encode_payload()"]
    end
    
    subgraph "Output Generation"
        output_format_enc{"Output Format"}
        binary_output["Binary Data"]
        json_output["JSON with base64"]
        write_output_enc["_write_output()"]
    end
    
    stdin_json --> read_json_enc_func
    read_json_enc_func --> message_field
    read_json_enc_func --> typedef_field
    typedef_file_enc --> typedef_field
    
    message_field --> message_check
    typedef_field --> typedef_check
    message_check -->|No| validation_error
    typedef_check -->|No| validation_error
    
    message_check -->|Yes| json_dumps
    json_dumps --> protobuf_from_json_func
    protobuf_from_json_func --> encode_payload_func
    
    encode_payload_func --> output_format_enc
    output_format_enc -->|"default"| binary_output
    output_format_enc -->|"--json-protobuf"| json_output
    
    binary_output --> write_output_enc
    json_output --> write_output_enc
```

Sources: [lib/blackboxprotobuf/__main__.py:176-204](), [lib/blackboxprotobuf/__main__.py:227-254]()

## JSON Format Specifications

The CLI supports structured JSON formats for both input and output, enabling integration with other tools and preserving type information:

### Decoding JSON Output Format

```json
{
  "message": {
    "field_name": "value",
    "nested_field": {
      "sub_field": 123
    }
  },
  "typedef": {
    "1": {"name": "field_name", "type": "string"},
    "2": {"name": "nested_field", "type": "message", "message_typedef": {...}}
  },
  "payload_encoding": "grpc"
}
```

### Encoding JSON Input Format

The encoding input format supports multiple patterns handled by `_read_input_json_encoding()` at [lib/blackboxprotobuf/__main__.py:176-204]():

1. **Full Format**: Contains `message`, `typedef`, and optional `payload_encoding` fields
2. **Message-Only**: When typedef is provided via `--input-type`, the entire JSON is treated as the message
3. **Base64 Format**: For `--json-protobuf` mode, uses `protobuf_data` field with base64-encoded data

Sources: [lib/blackboxprotobuf/__main__.py:176-204](), [lib/blackboxprotobuf/__main__.py:207-224](), [lib/blackboxprotobuf/__main__.py:303-309]()

## Payload Encoding Support

The CLI integrates with the payload encoding system to handle wrapped protobuf data formats:

| Encoding | Detection | Purpose |
|----------|-----------|---------|
| `none` | Default fallback | Raw protobuf data |
| `grpc` | Automatic via `find_decoders` | gRPC frame headers |
| `gzip` | Automatic via `find_decoders` | Compressed payloads |

The payload processing logic at [lib/blackboxprotobuf/__main__.py:265-290]() attempts automatic detection when no encoding is specified, falling back through available decoders until successful protobuf parsing occurs.

Sources: [lib/blackboxprotobuf/__main__.py:265-290](), [lib/blackboxprotobuf/__main__.py:56-60]()

## Error Handling and Validation

The CLI implements comprehensive error handling through the blackboxprotobuf exception system:

```mermaid
graph TB
    subgraph "Error Sources"
        input_errors["Input Validation"]
        parsing_errors["JSON Parsing"]
        api_errors["Core API Errors"]
        file_errors["File I/O Errors"]
    end
    
    subgraph "Exception Types"
        bbpb_exception["BlackboxProtobufException"]
        system_errors["System Exceptions"]
    end
    
    subgraph "Error Handling"
        stderr_output["sys.stderr.write()"]
        exit_codes["Return Codes"]
        exception_propagation["Exception Propagation"]
    end
    
    input_errors --> bbpb_exception
    parsing_errors --> system_errors
    api_errors --> bbpb_exception
    file_errors --> system_errors
    
    bbpb_exception --> stderr_output
    bbpb_exception --> exit_codes
    system_errors --> exception_propagation
    
    stderr_output --> exit_codes
```

Key validation points include:
- Message validation at [lib/blackboxprotobuf/__main__.py:111-116]()
- Empty input detection at [lib/blackboxprotobuf/__main__.py:259-261]()
- JSON structure validation at [lib/blackboxprotobuf/__main__.py:178-182]()

Sources: [lib/blackboxprotobuf/__main__.py:29](), [lib/blackboxprotobuf/__main__.py:111-116](), [lib/blackboxprotobuf/__main__.py:259-261](), [lib/blackboxprotobuf/__main__.py:287-289]()

---

# Page: Burp Suite Extension

# Burp Suite Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burp/README.md](burp/README.md)
- [burp/blackboxprotobuf/__init__.py](burp/blackboxprotobuf/__init__.py)
- [burp/blackboxprotobuf/burp/editor.py](burp/blackboxprotobuf/burp/editor.py)
- [burp/blackboxprotobuf/burp/extender.py](burp/blackboxprotobuf/burp/extender.py)
- [burp/blackboxprotobuf/burp/typedef_editor.py](burp/blackboxprotobuf/burp/typedef_editor.py)
- [burp/blackboxprotobuf/burp/typedef_tab.py](burp/blackboxprotobuf/burp/typedef_tab.py)
- [burp/blackboxprotobuf/burp/user_funcs.py](burp/blackboxprotobuf/burp/user_funcs.py)
- [lib/README.md](lib/README.md)

</details>



The Burp Suite Extension provides a comprehensive interface for analyzing and modifying Protocol Buffer messages within the Burp Suite intercepting proxy. This extension enables security testers to decode, edit, and re-encode protobuf messages without requiring access to the original `.proto` definition files.

The extension integrates deeply with Burp's message editor framework, providing both per-message editing capabilities and global type definition management. For information about the core protobuf processing logic, see [Core Library](#2). For command-line usage, see [Command Line Interface](#3.1).

## Architecture Overview

The Burp Suite Extension consists of several interconnected components that work together to provide a seamless protobuf editing experience within Burp Suite.

### Extension Component Architecture

```mermaid
graph TB
    subgraph "Burp Suite Integration"
        IBurpExtender["IBurpExtender<br/>BurpExtender"]
        IMessageEditorTabFactory["IMessageEditorTabFactory<br/>ProtoBufEditorTabFactory"]
        ITab["ITab<br/>TypeDefinitionTab"]
    end
    
    subgraph "Message Editing"
        IMessageEditorTab["IMessageEditorTab<br/>ProtoBufEditorTab"]
        FilteredMessageModel["FilteredMessageModel<br/>Type Filtering"]
        MessageInfo["MessageInfo<br/>Request/Response Parser"]
        PayloadInfo["PayloadInfo<br/>Payload Extraction"]
    end
    
    subgraph "Type Management"
        TypeEditorWindow["TypeEditorWindow<br/>Modal Type Editor"]
        TypeDefinitionButtonListener["TypeDefinitionButtonListener<br/>Global Type Actions"]
        EditorButtonListener["EditorButtonListener<br/>Message Editor Actions"]
    end
    
    subgraph "User Customization"
        UserFuncs["user_funcs.py<br/>Customization Hooks"]
    end
    
    subgraph "Core Integration"
        BlackboxProtobuf["blackboxprotobuf<br/>Core Library"]
        DefaultConfig["default_config<br/>Global Configuration"]
    end
    
    IBurpExtender --> IMessageEditorTabFactory
    IBurpExtender --> ITab
    IMessageEditorTabFactory --> IMessageEditorTab
    IMessageEditorTab --> FilteredMessageModel
    IMessageEditorTab --> MessageInfo
    IMessageEditorTab --> PayloadInfo
    IMessageEditorTab --> EditorButtonListener
    ITab --> TypeDefinitionButtonListener
    TypeDefinitionButtonListener --> TypeEditorWindow
    EditorButtonListener --> TypeEditorWindow
    
    IMessageEditorTab --> UserFuncs
    MessageInfo --> UserFuncs
    PayloadInfo --> UserFuncs
    
    IMessageEditorTab --> BlackboxProtobuf
    FilteredMessageModel --> BlackboxProtobuf
    TypeEditorWindow --> BlackboxProtobuf
    IBurpExtender --> DefaultConfig
```

Sources: [burp/blackboxprotobuf/burp/extender.py:49-130](), [burp/blackboxprotobuf/burp/editor.py:58-906](), [burp/blackboxprotobuf/burp/typedef_tab.py:47-386]()

### Extension Lifecycle and Integration

```mermaid
graph LR
    subgraph "Burp Suite Startup"
        BurpLoad["Burp Suite Loads Extension"]
        RegisterCallbacks["registerExtenderCallbacks()"]
        LoadSettings["loadKnownMessages()"]
    end
    
    subgraph "Extension Registration"
        RegisterTabFactory["Register ProtoBufEditorTabFactory"]
        AddSuiteTab["Add TypeDefinitionTab"]
        ThreadPool["Create ThreadPoolExecutor"]
    end
    
    subgraph "Message Interception"
        HttpMessage["HTTP Message Intercepted"]
        IsEnabled["isEnabled() Detection"]
        CreateEditorTab["createNewInstance()"]
        SetMessage["setMessage() Processing"]
    end
    
    subgraph "Extension Shutdown"
        ExtensionUnloaded["extensionUnloaded()"]
        SaveSettings["saveKnownMessages()"]
        CleanupThreads["Shutdown ThreadPool"]
    end
    
    BurpLoad --> RegisterCallbacks
    RegisterCallbacks --> LoadSettings
    RegisterCallbacks --> RegisterTabFactory
    RegisterCallbacks --> AddSuiteTab
    RegisterCallbacks --> ThreadPool
    
    HttpMessage --> IsEnabled
    IsEnabled --> CreateEditorTab
    CreateEditorTab --> SetMessage
    
    ExtensionUnloaded --> SaveSettings
    ExtensionUnloaded --> CleanupThreads
```

Sources: [burp/blackboxprotobuf/burp/extender.py:71-130](), [burp/blackboxprotobuf/burp/editor.py:298-332]()

## Installation and Setup

### Prerequisites

The extension requires Jython 2.7+ configured in Burp Suite to execute Python code. The extension includes bundled dependencies for protobuf processing and six library compatibility.

### Installation Process

1. Clone the blackboxprotobuf repository
2. Configure Burp Suite with Jython 2.7+ environment
3. Load `extender.py` as a Python extension in Burp's Extender tab
4. The extension automatically registers message editor tabs and the global type editor

Sources: [burp/README.md:17-27](), [burp/blackboxprotobuf/__init__.py:25-57]()

## Core Components

### BurpExtender - Main Extension Class

The `BurpExtender` class implements `IBurpExtender` and `IExtensionStateListener` to provide the primary integration point with Burp Suite.

```mermaid
graph TB
    subgraph "BurpExtender Responsibilities"
        ExtensionState["Extension State Management<br/>open_windows, saved_types"]
        MessageModel["Known Message Model<br/>DefaultListModel"]
        ThreadManagement["Thread Pool Management<br/>ThreadExecutor"]
        Settings["Settings Persistence<br/>loadKnownMessages/saveKnownMessages"]
    end
    
    subgraph "Burp Integration"
        TabFactory["ProtoBufEditorTabFactory<br/>Registration"]
        SuiteTab["TypeDefinitionTab<br/>Registration"]
        StateListener["IExtensionStateListener<br/>Cleanup Handling"]
    end
    
    subgraph "Global State"
        SavedTypes["saved_types<br/>Dict[str, Union[str, dict]]"]
        KnownMessageModel["known_message_model<br/>DefaultListModel"]
        ThreadExecutor["thread_executor<br/>ThreadPoolExecutor"]
    end
    
    ExtensionState --> SavedTypes
    MessageModel --> KnownMessageModel
    ThreadManagement --> ThreadExecutor
    
    TabFactory --> SuiteTab
    StateListener --> Settings
```

The `BurpExtender` maintains global state including:
- `saved_types`: Maps message hashes to type definitions or type names
- `known_message_model`: Swing model for the list of saved type definitions
- `thread_executor`: Thread pool for background protobuf processing

Sources: [burp/blackboxprotobuf/burp/extender.py:49-130]()

### ProtoBufEditorTab - Message Editor Integration

The `ProtoBufEditorTab` class implements `IMessageEditorTab` to provide protobuf editing capabilities within Burp's message editor.

```mermaid
graph TB
    subgraph "ProtoBufEditorTab Components"
        TextEditor["ITextEditor<br/>JSON Message Display"]
        TypeList["JList<br/>Available Types"]
        ButtonPanel["JPanel<br/>Action Buttons"]
        SplitPane["JSplitPane<br/>Layout Management"]
    end
    
    subgraph "Message Processing"
        MessageInfo["MessageInfo<br/>HTTP Message Parser"]
        PayloadInfo["PayloadInfo<br/>Protobuf Payload Handler"]
        LastGoodData["LastGoodData<br/>Backup State"]
        DecodeTask["Future<br/>Background Decoding"]
    end
    
    subgraph "Type Management"
        FilteredMessageModel["FilteredMessageModel<br/>Compatible Types"]
        TypeSelection["Type Selection Logic"]
        TypeValidation["Type Validation"]
    end
    
    subgraph "User Actions"
        ValidateMessage["validateMessage()"]
        ResetMessage["resetMessage()"]
        EditType["editType()"]
        SaveNewType["saveAsNewType()"]
        ClearType["clearType()"]
    end
    
    TextEditor --> MessageInfo
    MessageInfo --> PayloadInfo
    PayloadInfo --> LastGoodData
    
    TypeList --> FilteredMessageModel
    FilteredMessageModel --> TypeSelection
    TypeSelection --> TypeValidation
    
    ButtonPanel --> ValidateMessage
    ButtonPanel --> ResetMessage
    ButtonPanel --> EditType
    ButtonPanel --> SaveNewType
    ButtonPanel --> ClearType
```

Key methods:
- `setMessage()`: Processes incoming HTTP messages and initiates protobuf decoding
- `getMessage()`: Converts edited JSON back to protobuf and rebuilds HTTP message
- `isEnabled()`: Determines if the tab should be shown based on content type detection

Sources: [burp/blackboxprotobuf/burp/editor.py:70-906]()

### Message Processing Flow

```mermaid
graph TD
    subgraph "Message Input"
        HttpRequest["HTTP Request/Response"]
        ContentType["Content Type Detection"]
        PayloadExtraction["Payload Extraction"]
    end
    
    subgraph "Protobuf Processing"
        PayloadDecoders["payloads.find_decoders()"]
        ProtobufDecoding["blackboxprotobuf.protobuf_to_json()"]
        TypeInference["Type Inference"]
        JsonDisplay["JSON Display in Editor"]
    end
    
    subgraph "User Editing"
        JsonModification["User Edits JSON"]
        TypeModification["User Modifies Types"]
        Validation["Validation Check"]
    end
    
    subgraph "Message Output"
        JsonToProtobuf["blackboxprotobuf.protobuf_from_json()"]
        PayloadEncoding["Payload Encoding"]
        HttpRebuild["HTTP Message Rebuild"]
    end
    
    HttpRequest --> ContentType
    ContentType --> PayloadExtraction
    PayloadExtraction --> PayloadDecoders
    PayloadDecoders --> ProtobufDecoding
    ProtobufDecoding --> TypeInference
    TypeInference --> JsonDisplay
    
    JsonDisplay --> JsonModification
    JsonModification --> TypeModification
    TypeModification --> Validation
    Validation --> JsonToProtobuf
    JsonToProtobuf --> PayloadEncoding
    PayloadEncoding --> HttpRebuild
```

The processing flow handles:
1. **Detection**: Uses `isEnabled()` to check content types and user-defined detection logic
2. **Extraction**: Extracts protobuf data from HTTP body or custom locations via `user_funcs`
3. **Decoding**: Attempts multiple payload decoders (gRPC, gzip, raw) and protobuf decoding
4. **Editing**: Provides JSON interface for message modification and type management
5. **Encoding**: Converts modified JSON back to protobuf and rebuilds HTTP message

Sources: [burp/blackboxprotobuf/burp/editor.py:212-288](), [burp/blackboxprotobuf/burp/editor.py:115-175]()

### TypeDefinitionTab - Global Type Management

The `TypeDefinitionTab` provides a suite-level interface for managing saved type definitions.

```mermaid
graph TB
    subgraph "TypeDefinitionTab Interface"
        TypeList["JList<br/>All Known Types"]
        ButtonPanel["JPanel<br/>Management Actions"]
        SplitPane["JSplitPane<br/>Layout"]
    end
    
    subgraph "Type Operations"
        AddType["Add New Type"]
        EditType["Edit Selected Type"]
        RenameType["Rename Type"]
        DeleteType["Delete Types"]
    end
    
    subgraph "File Operations"
        SaveAllTypes["Save All Types to JSON"]
        LoadAllTypes["Load Types from JSON"]
        ExportProto["Export as .proto"]
        ImportProto["Import from .proto"]
    end
    
    subgraph "Integration"
        TypeEditorWindow["TypeEditorWindow<br/>Modal Editor"]
        FileChooser["JFileChooser<br/>File Selection"]
        DefaultConfig["default_config.known_types<br/>Global Storage"]
    end
    
    TypeList --> AddType
    TypeList --> EditType
    TypeList --> RenameType
    TypeList --> DeleteType
    
    ButtonPanel --> SaveAllTypes
    ButtonPanel --> LoadAllTypes
    ButtonPanel --> ExportProto
    ButtonPanel --> ImportProto
    
    EditType --> TypeEditorWindow
    AddType --> TypeEditorWindow
    SaveAllTypes --> FileChooser
    LoadAllTypes --> FileChooser
    
    TypeEditorWindow --> DefaultConfig
    SaveAllTypes --> DefaultConfig
    LoadAllTypes --> DefaultConfig
```

The tab provides comprehensive type management including:
- **CRUD Operations**: Create, read, update, delete type definitions
- **Persistence**: Save/load type definitions to JSON files
- **Protobuf Compatibility**: Import/export `.proto` files
- **Integration**: Seamless integration with message editor tabs

Sources: [burp/blackboxprotobuf/burp/typedef_tab.py:47-386]()

### TypeEditorWindow - Type Definition Editor

The `TypeEditorWindow` provides a modal interface for editing individual type definitions.

```mermaid
graph TB
    subgraph "TypeEditorWindow Components"
        JDialog["JDialog<br/>Modal Window"]
        TextEditor["ITextEditor<br/>JSON Type Editor"]
        ButtonPanel["JPanel<br/>Action Buttons"]
        SplitPane["JSplitPane<br/>Layout"]
    end
    
    subgraph "Type Editing"
        OriginalTypedef["Original Type Definition"]
        JsonEditor["JSON Editing Interface"]
        TypeValidation["Type Validation"]
        CallbackFunction["Callback to Parent"]
    end
    
    subgraph "Actions"
        ValidateButton["Validate Type"]
        SaveButton["Save Type"]
        ResetButton["Reset to Original"]
        ExitButton["Exit Window"]
    end
    
    JDialog --> TextEditor
    JDialog --> ButtonPanel
    TextEditor --> OriginalTypedef
    TextEditor --> JsonEditor
    
    ButtonPanel --> ValidateButton
    ButtonPanel --> SaveButton
    ButtonPanel --> ResetButton
    ButtonPanel --> ExitButton
    
    ValidateButton --> TypeValidation
    SaveButton --> TypeValidation
    SaveButton --> CallbackFunction
    ResetButton --> OriginalTypedef
```

The editor provides:
- **JSON Editing**: Direct editing of type definition JSON
- **Validation**: Real-time validation using `blackboxprotobuf.validate_typedef()`
- **Callback Integration**: Seamless integration with parent components
- **State Management**: Backup and restore functionality

Sources: [burp/blackboxprotobuf/burp/typedef_editor.py:42-169]()

## User Customization

The extension provides extensive customization capabilities through the `user_funcs.py` module, allowing users to adapt the extension to non-standard applications.

### Customization Hooks

```mermaid
graph TB
    subgraph "Detection Customization"
        DetectProtobuf["detect_protobuf()<br/>Custom Detection Logic"]
        ContentTypeCheck["Default Content-Type Check"]
        EnableDecision["Tab Enable Decision"]
    end
    
    subgraph "Payload Customization"
        GetProtobufData["get_protobuf_data()<br/>Custom Extraction"]
        SetProtobufData["set_protobuf_data()<br/>Custom Insertion"]
        DefaultPayload["Default Body Processing"]
    end
    
    subgraph "Message Identification"
        HashMessage["hash_message()<br/>Custom Message Hashing"]
        DefaultHash["Default URL + Request/Response"]
        TypeSelection["Type Definition Selection"]
    end
    
    DetectProtobuf --> EnableDecision
    ContentTypeCheck --> EnableDecision
    
    GetProtobufData --> DefaultPayload
    SetProtobufData --> DefaultPayload
    
    HashMessage --> TypeSelection
    DefaultHash --> TypeSelection
```

Available customization functions:
- `detect_protobuf()`: Custom protobuf detection beyond content-type headers
- `get_protobuf_data()`: Custom payload extraction from non-standard locations
- `set_protobuf_data()`: Custom payload insertion for encoding
- `hash_message()`: Custom message identification for type definition association

Sources: [burp/blackboxprotobuf/burp/user_funcs.py:57-123](), [burp/blackboxprotobuf/burp/editor.py:310-316]()

## Integration with Core Library

The extension integrates deeply with the core blackboxprotobuf library, utilizing its encoding/decoding capabilities and type management system.

### Core Library Integration Points

```mermaid
graph TB
    subgraph "Burp Extension Layer"
        ProtoBufEditorTab["ProtoBufEditorTab"]
        TypeDefinitionTab["TypeDefinitionTab"]
        TypeEditorWindow["TypeEditorWindow"]
    end
    
    subgraph "Core Library Functions"
        ProtobufToJson["protobuf_to_json()"]
        ProtobufFromJson["protobuf_from_json()"]
        ValidateTypedef["validate_typedef()"]
        PayloadDecoders["payloads.find_decoders()"]
        PayloadEncoders["payloads.encode_payload()"]
    end
    
    subgraph "Configuration"
        DefaultConfig["default_config.known_types"]
        UserConfig["Custom Configuration"]
    end
    
    ProtoBufEditorTab --> ProtobufToJson
    ProtoBufEditorTab --> ProtobufFromJson
    ProtoBufEditorTab --> PayloadDecoders
    ProtoBufEditorTab --> PayloadEncoders
    
    TypeDefinitionTab --> DefaultConfig
    TypeEditorWindow --> ValidateTypedef
    
    DefaultConfig --> UserConfig
```

Key integration patterns:
- **Asynchronous Processing**: Uses `ThreadPoolExecutor` for non-blocking protobuf operations
- **Shared Configuration**: Leverages `default_config.known_types` for global type storage
- **Error Handling**: Comprehensive exception handling with user-friendly error messages
- **State Persistence**: Automatic saving/loading of type definitions and message associations

Sources: [burp/blackboxprotobuf/burp/editor.py:183-210](), [burp/blackboxprotobuf/burp/extender.py:94-114]()

---

# Page: mitmproxy Addon

# mitmproxy Addon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/README.md](mitmproxy/README.md)
- [mitmproxy/bbpb.py](mitmproxy/bbpb.py)

</details>



This document covers the mitmproxy addon for blackboxprotobuf, which enables interception, decoding, and editing of protobuf messages within mitmproxy's web proxy interface. The addon provides both passive content viewing and interactive editing capabilities for protobuf traffic.

For information about the core blackboxprotobuf library APIs used by this addon, see [Core Library](#2). For details about the command line interface, see [Command Line Interface](#3.1).

## Overview

The mitmproxy addon integrates blackboxprotobuf functionality into mitmproxy's workflow, allowing users to:
- Automatically decode and display protobuf messages in HTTP requests/responses and WebSocket traffic
- Edit protobuf messages using a JSON text editor
- Manage type definitions for consistent decoding across endpoints
- Persist type definitions in project files for long-term analysis

The addon operates as a mitmproxy extension loaded via the `-s` flag and registers itself as both a content view and a command provider.

Sources: [mitmproxy/README.md:1-10](), [mitmproxy/bbpb.py:61-68]()

## Core Components

The addon consists of several key classes that work together to provide protobuf handling capabilities:

```mermaid
graph TB
    subgraph "mitmproxy Integration"
        MitmCore["mitmproxy Core"]
        ContentViews["contentviews"]
        Commands["command system"]
        Overlay["overlay system"]
    end
    
    subgraph "Addon Classes"
        BBPBAddon["BlackboxProtobufAddon"]
        BBPBView["BlackboxProtobufView"]
        RecursiveChooser["RecursiveChooser"]
    end
    
    subgraph "Core Library"
        BBPB["blackboxprotobuf"]
        Payloads["payloads"]
        Config["Config"]
    end
    
    subgraph "Data Storage"
        TypedefLookup["typedef_lookup"]
        ProjectFile["project_file"]
    end
    
    MitmCore --> BBPBAddon
    BBPBAddon --> BBPBView
    BBPBAddon --> RecursiveChooser
    ContentViews --> BBPBView
    Commands --> BBPBAddon
    Overlay --> RecursiveChooser
    
    BBPBAddon --> BBPB
    BBPBView --> BBPB
    BBPBAddon --> Payloads
    BBPBAddon --> Config
    
    BBPBAddon --> TypedefLookup
    BBPBAddon --> ProjectFile
```

Sources: [mitmproxy/bbpb.py:61-68](), [mitmproxy/bbpb.py:427-431](), [mitmproxy/bbpb.py:620-640]()

### BlackboxProtobufAddon

The main addon class that handles mitmproxy lifecycle events and provides command functionality:

| Component | Type | Purpose |
|-----------|------|---------|
| `view` | `BlackboxProtobufView` | Content view for displaying protobuf messages |
| `bbpb_config` | `blackboxprotobuf.lib.config.Config` | Configuration for blackboxprotobuf library |
| `typedef_lookup` | `dict` | Maps message hashes to type definitions |
| `project_file` | `str` | Path to project file for persistence |

The addon registers itself with mitmproxy's content view system and command registry during the `load()` method and maintains state for type definitions and project file management.

Sources: [mitmproxy/bbpb.py:61-78](), [mitmproxy/bbpb.py:119-126]()

### BlackboxProtobufView

A content view implementation that automatically decodes protobuf messages for display:

```mermaid
graph LR
    subgraph "Content View Flow"
        Data["data: bytes"]
        RenderPriority["render_priority()"]
        Call["__call__()"]
        MessageHash["_message_hash()"]
        DecodeProtobuf["_decode_protobuf()"]
        FormatText["format_text()"]
        Result["TViewResult"]
    end
    
    Data --> RenderPriority
    RenderPriority --> Call
    Call --> MessageHash
    Call --> DecodeProtobuf
    DecodeProtobuf --> FormatText
    FormatText --> Result
```

The view uses content type detection and message hashing to determine when to decode protobuf data and which type definitions to apply.

Sources: [mitmproxy/bbpb.py:427-485](), [mitmproxy/bbpb.py:466-484]()

## Message Processing

The addon processes different types of mitmproxy flows through a unified message handling system:

```mermaid
graph TB
    subgraph "Flow Types"
        HTTPFlow["HTTPFlow"]
        WebSocketFlow["WebSocketFlow"]
    end
    
    subgraph "Message Components"
        Request["http.Request"]
        Response["http.Response"]
        WSMessage["WebSocketMessage"]
    end
    
    subgraph "Processing Steps"
        MessageHash["_message_hash()"]
        TypedefLookup["typedef_lookup"]
        DecodeProtobuf["_decode_protobuf()"]
        PayloadDecoders["payloads.find_decoders()"]
        ProtobufToJSON["protobuf_to_json()"]
    end
    
    HTTPFlow --> Request
    HTTPFlow --> Response
    WebSocketFlow --> WSMessage
    
    Request --> MessageHash
    Response --> MessageHash
    WSMessage --> MessageHash
    
    MessageHash --> TypedefLookup
    TypedefLookup --> DecodeProtobuf
    DecodeProtobuf --> PayloadDecoders
    PayloadDecoders --> ProtobufToJSON
```

The `_message_hash()` function creates unique identifiers for messages based on URL and message type, enabling consistent type application across similar endpoints.

Sources: [mitmproxy/bbpb.py:488-523](), [mitmproxy/bbpb.py:526-552]()

## Command System

The addon provides comprehensive command support for interactive protobuf editing:

| Command | Purpose | Flow Parts Supported |
|---------|---------|---------------------|
| `bbpb.edit` | Edit protobuf message content | request-body, response-body, websocket |
| `bbpb.edit_type` | Edit type definitions | request-body, response-body, websocket-request, websocket-response |
| `bbpb.apply_type` | Apply saved type to endpoint | request-body, response-body, websocket-request, websocket-response |
| `bbpb.new_type` | Create named type from current | request-body, response-body, websocket-request, websocket-response |
| `bbpb.del_type` | Delete named type | N/A |
| `bbpb.project.save` | Save project file | N/A |
| `bbpb.project.load` | Load project file | N/A |

### Command Implementation Pattern

Commands follow a consistent pattern for flow part resolution and type handling:

```mermaid
graph TB
    subgraph "Command Flow"
        CommandCall["Command Called"]
        FlowResolution["Resolve Flow Part"]
        TypeResolution["_resolve_type()"]
        Editor["_spawn_validating_editor()"]
        Validation["Validation"]
        Update["Update typedef_lookup"]
        SaveProject["_save_project_file()"]
        RefreshView["_refresh_view()"]
    end
    
    CommandCall --> FlowResolution
    FlowResolution --> TypeResolution
    TypeResolution --> Editor
    Editor --> Validation
    Validation --> Update
    Update --> SaveProject
    SaveProject --> RefreshView
```

The `_spawn_validating_editor()` function provides error handling with user choices for continuing editing, resetting, or exiting when validation fails.

Sources: [mitmproxy/bbpb.py:127-161](), [mitmproxy/bbpb.py:571-610]()

## Project Management

The addon supports persistent storage of type definitions and endpoint mappings through project files:

```mermaid
graph LR
    subgraph "Project File Structure"
        ProjectFile["project.json"]
        TypedefLookup["typedef_lookup"]
        KnownTypes["known_types"]
    end
    
    subgraph "Operations"
        LoadProject["_load_project_file()"]
        SaveProject["_save_project_file()"]
        Configure["configure()"]
    end
    
    ProjectFile --> LoadProject
    LoadProject --> TypedefLookup
    LoadProject --> KnownTypes
    
    TypedefLookup --> SaveProject
    KnownTypes --> SaveProject
    SaveProject --> ProjectFile
    
    Configure --> LoadProject
    Configure --> SaveProject
```

The project file format stores two main data structures:
- `typedef_lookup`: Maps message hashes to type definitions or type names
- `known_types`: Named type definitions that can be reused across endpoints

Sources: [mitmproxy/bbpb.py:79-103](), [mitmproxy/bbpb.py:104-118]()

## Configuration Options

The addon registers configuration options with mitmproxy:

| Option | Type | Purpose |
|--------|------|---------|
| `bbpb_project_file` | `str` | Path to project file for automatic persistence |

When `bbpb_project_file` is set, the addon automatically loads type definitions on startup and saves changes immediately after each edit operation.

Sources: [mitmproxy/bbpb.py:72-77](), [mitmproxy/bbpb.py:119-123]()

## Content View Integration

The `BlackboxProtobufView` integrates with mitmproxy's content view system to provide automatic protobuf decoding:

```mermaid
graph TB
    subgraph "Content View Priority"
        ContentType["content_type"]
        ProtobufCheck["'protobuf' in content_type"]
        GRPCCheck["'grpc' in content_type"]
        WebSocketCheck["flow.websocket"]
        Priority["Priority: 0-2"]
    end
    
    subgraph "Rendering Process"
        Data["data: bytes"]
        MessageHash["_message_hash()"]
        TypedefLookup["typedef_lookup.get()"]
        DecodeProtobuf["_decode_protobuf()"]
        FormatText["format_text()"]
        Title["Title Generation"]
    end
    
    ContentType --> ProtobufCheck
    ContentType --> GRPCCheck
    ProtobufCheck --> Priority
    GRPCCheck --> Priority
    WebSocketCheck --> Priority
    
    Data --> MessageHash
    MessageHash --> TypedefLookup
    TypedefLookup --> DecodeProtobuf
    DecodeProtobuf --> FormatText
    DecodeProtobuf --> Title
```

The view assigns priority based on content type hints and flow type, with explicit protobuf/gRPC content types receiving highest priority.

Sources: [mitmproxy/bbpb.py:466-484](), [mitmproxy/bbpb.py:433-464]()

## Installation and Usage

The addon can be installed and used in two ways:

### Repository Installation
1. Clone the repository and initialize submodules
2. Run `mitmproxy -s mitmproxy/bbpb.py`

### Package Installation
1. Install the `bbpb` package: `pip install bbpb`
2. Download `bbpb.py` from the repository
3. Run `mitmproxy -s bbpb.py`

The addon automatically registers itself when loaded and provides both passive content viewing and interactive command functionality.

Sources: [mitmproxy/README.md:10-49]()

---

# Page: File Format Support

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

# Page: Protocol Buffer Files

# Protocol Buffer Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/blackboxprotobuf/lib/protofile.py](lib/blackboxprotobuf/lib/protofile.py)
- [lib/tests/py_test/test_protofile.py](lib/tests/py_test/test_protofile.py)

</details>



This document covers blackboxprotobuf's support for importing from and exporting to `.proto` files. This functionality allows users to convert between blackboxprotobuf's internal type definition format and standard Protocol Buffer schema files.

For information about JSON conversion features, see [JSON Conversion](#4.2). For details about the core type definition system, see [Type Definition System](#2.2).

## Overview

The Protocol Buffer file support is implemented in the `protofile` module, which provides bidirectional conversion between blackboxprotobuf type definitions and `.proto` schema files. This enables users to:

- Export discovered message structures as `.proto` files for documentation or use with other tools
- Import existing `.proto` files to define message structures for decoding
- Validate and round-trip type definitions through the standard Protocol Buffer format

```mermaid
graph TB
    subgraph "Input Sources"
        ExistingProto[".proto Files"]
        BBPTypeDef["BBP Type Definitions"]
    end
    
    subgraph "Core Processing"
        ImportFunc["import_proto()"]
        ExportFunc["export_proto()"]
        TypeMappings["Type Mappings"]
        Parser["Proto File Parser"]
        Generator["Proto File Generator"]
    end
    
    subgraph "Output Formats"
        BBPTypeDefOut["BBP Type Definitions"]
        ProtoFileOut[".proto Files"]
    end
    
    ExistingProto --> ImportFunc
    ImportFunc --> Parser
    Parser --> TypeMappings
    TypeMappings --> BBPTypeDefOut
    
    BBPTypeDef --> ExportFunc
    ExportFunc --> Generator
    Generator --> TypeMappings
    TypeMappings --> ProtoFileOut
    
    style ImportFunc fill:#f9f,stroke:#333,stroke-width:2px
    style ExportFunc fill:#f9f,stroke:#333,stroke-width:2px
    style TypeMappings fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [lib/blackboxprotobuf/lib/protofile.py:1-502]()

## Export Functionality

The `export_proto()` function converts blackboxprotobuf type definitions into `.proto` files using proto3 syntax. The export process handles message nesting, field naming, and type conversion.

### Core Export Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `export_proto()` | Main export interface | Accepts typedef map, outputs to file or string |
| `_print_message()` | Recursive message generator | Handles nested messages and field formatting |

### Export Process Flow

```mermaid
graph TD
    TypeDefMap["Type Definition Map"]
    ExportProto["export_proto()"]
    SortTypeDef["sort_typedef()"]
    PrintMessage["_print_message()"]
    TypeMapping["BBP -> Proto Type Mapping"]
    OutputFile[".proto File Output"]
    
    TypeDefMap --> ExportProto
    ExportProto --> SortTypeDef
    SortTypeDef --> PrintMessage
    PrintMessage --> TypeMapping
    PrintMessage --> PrintMessage
    TypeMapping --> OutputFile
    PrintMessage --> OutputFile
    
    style PrintMessage fill:#ffd,stroke:#333,stroke-width:2px
```

The export process includes:
- **Syntax declaration**: Always outputs proto3 syntax
- **Package support**: Optional package name specification 
- **Message nesting**: Recursive handling of nested message types
- **Field naming**: Uses existing field names or generates `fieldN` patterns
- **Repeated fields**: Detects and marks repeated fields based on `seen_repeated` flag
- **Packed arrays**: Handles packed/unpacked array annotations for numeric types

Sources: [lib/blackboxprotobuf/lib/protofile.py:174-201](), [lib/blackboxprotobuf/lib/protofile.py:99-172]()

## Import Functionality

The `import_proto()` function parses `.proto` files and converts them into blackboxprotobuf type definitions. The parser supports both proto2 and proto3 syntax with various field options.

### Core Import Functions

| Function | Purpose | Processing Stage |
|----------|---------|------------------|
| `import_proto()` | Main import interface | File reading and coordination |
| `_preparse_message()` | Initial message extraction | Structure identification |
| `_parse_message()` | Message field parsing | Type definition generation |
| `_parse_field()` | Individual field processing | Field type resolution |

### Import Process Flow

```mermaid
graph TD
    ProtoFile[".proto File"]
    ImportProto["import_proto()"]
    LineByLine["Line-by-line Parsing"]
    PreparseMsg["_preparse_message()"]
    CollectNames["_collect_names()"]
    ParseMsg["_parse_message()"]
    ParseField["_parse_field()"]
    TypeDefMap["Type Definition Map"]
    
    ProtoFile --> ImportProto
    ImportProto --> LineByLine
    LineByLine --> PreparseMsg
    PreparseMsg --> CollectNames
    CollectNames --> ParseMsg
    ParseMsg --> ParseField
    ParseField --> TypeDefMap
    
    style ParseField fill:#dfd,stroke:#333,stroke-width:2px
    style PreparseMsg fill:#fdd,stroke:#333,stroke-width:2px
```

The import process handles:
- **Syntax detection**: Supports both proto2 and proto3 syntax
- **Package resolution**: Processes package declarations for name scoping
- **Nested structures**: Handles nested messages and enums
- **Field options**: Parses packed array annotations and other field options
- **Type resolution**: Maps proto types to blackboxprotobuf types
- **Name validation**: Ensures field and message names conform to identifier rules

Sources: [lib/blackboxprotobuf/lib/protofile.py:213-285](), [lib/blackboxprotobuf/lib/protofile.py:302-341](), [lib/blackboxprotobuf/lib/protofile.py:399-432]()

## Type Mapping System

The conversion between blackboxprotobuf types and Protocol Buffer types is handled through bidirectional mapping tables that account for the differences in type systems.

### Type Mapping Tables

```mermaid
graph LR
    subgraph "BBP Types"
        BBPUint["uint"]
        BBPInt["int"] 
        BBPSint["sint"]
        BBPBytes["bytes"]
        BBPString["string"]
        BBPMessage["message"]
        BBPPacked["packed_*"]
    end
    
    subgraph "Proto Types"
        ProtoUint64["uint64"]
        ProtoInt64["int64"]
        ProtoSint64["sint64"]
        ProtoBytes["bytes"]
        ProtoString["string"]
        ProtoMessage["MessageType"]
        ProtoRepeated["repeated + packed"]
    end
    
    BBPUint <--> ProtoUint64
    BBPInt <--> ProtoInt64
    BBPSint <--> ProtoSint64
    BBPBytes <--> ProtoBytes
    BBPString <--> ProtoString
    BBPMessage <--> ProtoMessage
    BBPPacked <--> ProtoRepeated
```

### Key Mapping Considerations

- **Integer types**: BBP uses generic `uint`/`int`/`sint` while proto distinguishes 32/64-bit variants
- **Packed arrays**: BBP uses `packed_` prefix while proto uses `repeated` with `[packed=true]` option
- **Message types**: BBP embeds type definitions while proto uses named message references
- **Enum handling**: Proto enums are mapped to BBP `uint` type
- **Default packing**: Proto3 packs repeated numeric fields by default

Sources: [lib/blackboxprotobuf/lib/protofile.py:44-96]()

## Parsing Implementation

The proto file parser uses regular expressions to identify and extract different elements from `.proto` files.

### Parser Regular Expressions

| Pattern | Purpose | Matches |
|---------|---------|---------|
| `MESSAGE_START_REGEX` | Message declarations | `message MessageName {` |
| `FIELD_REGEX` | Field definitions | `repeated uint32 field = 1 [packed=true];` |
| `SYNTAX_REGEX` | Syntax declarations | `syntax = "proto3";` |
| `ENUM_REGEX` | Enum declarations | `enum EnumName {` |
| `PACKAGE_REGEX` | Package declarations | `package com.example;` |

### Field Parsing Process

```mermaid
graph TD
    FieldLine["Field Line"]
    FieldRegex["FIELD_REGEX Match"]
    ExtractRule["Extract Field Rule"]
    ExtractType["Extract Field Type"]
    ExtractName["Extract Field Name"]
    ExtractNumber["Extract Field Number"]
    ExtractOptions["Extract Field Options"]
    TypeResolution["Type Resolution"]
    FieldTypeDef["Field Type Definition"]
    
    FieldLine --> FieldRegex
    FieldRegex --> ExtractRule
    FieldRegex --> ExtractType
    FieldRegex --> ExtractName
    FieldRegex --> ExtractNumber
    FieldRegex --> ExtractOptions
    ExtractType --> TypeResolution
    TypeResolution --> FieldTypeDef
    ExtractRule --> FieldTypeDef
    ExtractOptions --> FieldTypeDef
```

Sources: [lib/blackboxprotobuf/lib/protofile.py:204-211](), [lib/blackboxprotobuf/lib/protofile.py:435-501]()

## Limitations and Constraints

The Protocol Buffer file support has several limitations due to the differences between blackboxprotobuf's dynamic typing approach and Protocol Buffer's static schema requirements:

### Import Limitations

- **Import statements**: Not supported - imported files must be processed separately
- **Group types**: Legacy group syntax is not supported
- **Service definitions**: RPC service definitions are ignored
- **Complex options**: Only basic field options like `packed` are supported
- **Extensions**: Protocol Buffer extensions are not supported

### Export Limitations

- **Type precision**: Generic BBP integer types are exported as 64-bit variants
- **Field names**: Auto-generated field names may not match original schema
- **Message references**: Alt typedefs (polymorphic messages) are exported as `bytes`
- **Validation**: Exported proto files may need manual adjustment for some use cases

### Round-trip Considerations

While the system supports round-trip conversion (import then export, or export then import), some information may be lost in the process due to the semantic differences between the type systems.

Sources: [lib/blackboxprotobuf/lib/protofile.py:245-251](), [lib/blackboxprotobuf/lib/protofile.py:134-140](), [lib/tests/py_test/test_protofile.py:164-174]()

## Usage Examples

The proto file functionality is accessible through both the main API and direct module usage:

### Exporting Type Definitions

```python
# Export to string
proto_string = blackboxprotobuf.export_protofile({'MessageName': typedef})

# Export to file
blackboxprotobuf.export_protofile(
    {'MessageName': typedef}, 
    output_filename='schema.proto',
    package='com.example'
)
```

### Importing Proto Files

```python
# Import from file
typedef_map = blackboxprotobuf.import_protofile('schema.proto')

# Import from string
typedef_map = blackboxprotobuf.import_protofile(proto_content=proto_string)
```

The imported type definitions can then be used with the standard encoding/decoding functions or saved as known types in the configuration.

Sources: [lib/blackboxprotobuf/lib/protofile.py:174-201](), [lib/blackboxprotobuf/lib/protofile.py:213-285](), [lib/tests/py_test/test_protofile.py:86-157]()

---

# Page: JSON Conversion

# JSON Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/blackboxprotobuf/lib/api.py](lib/blackboxprotobuf/lib/api.py)
- [lib/tests/py_test/test_protobuf.py](lib/tests/py_test/test_protobuf.py)

</details>



This document covers blackboxprotobuf's JSON conversion functionality, which allows converting protobuf binary messages to human-readable JSON format and back. This enables easier inspection, editing, and interchange of protobuf data without requiring the original schema definitions.

For information about the core message encoding/decoding functionality, see [Main API Functions](#2.1). For details about protobuf file format support, see [Protocol Buffer Files](#4.1).

## Main API Functions

The JSON conversion system provides two primary functions that handle bidirectional conversion between protobuf binary data and JSON strings.

### protobuf_to_json Function

The `protobuf_to_json` function converts binary protobuf messages into JSON strings with enhanced readability features:

```python
def protobuf_to_json(buf, message_type=None, config=None):
    # Returns: (json_string, typedef_dict)
```

This function accepts either a single protobuf message or a list of messages and returns a JSON string representation along with the type definition used for decoding. The output includes automatic sorting by field number and annotation with example values for easier manual editing.

### protobuf_from_json Function

The `protobuf_from_json` function performs the reverse conversion, taking JSON strings and converting them back to binary protobuf format:

```python
def protobuf_from_json(json_str, message_type, config=None):
    # Returns: bytes or list[bytes]
```

This function requires a type definition (unlike the decoding direction) and handles both single messages and arrays of messages.

**Sources:** [lib/blackboxprotobuf/lib/api.py:158-209](), [lib/blackboxprotobuf/lib/api.py:211-257]()

## JSON Conversion Architecture

The JSON conversion system builds upon the core message processing engine and adds specialized handling for JSON compatibility and human readability.

```mermaid
graph TD
    subgraph "JSON Conversion API"
        PToJ["protobuf_to_json()"] 
        PFromJ["protobuf_from_json()"]
    end
    
    subgraph "Core Message Processing"
        DecodeMsg["decode_message()"]
        EncodeMsg["encode_message()"]
    end
    
    subgraph "JSON Processing Pipeline"
        JSONSafe["_json_safe_transform()"]
        SortOutput["_sort_output()"]
        AnnotateTypedef["_annotate_typedef()"]
        StripAnnotations["_strip_typedef_annotations()"]
    end
    
    subgraph "Python Standard Library"
        JSONLoads["json.loads()"]
        JSONDumps["json.dumps()"]
    end
    
    %% protobuf_to_json flow
    PToJ --> DecodeMsg
    DecodeMsg --> JSONSafe
    JSONSafe --> SortOutput
    SortOutput --> AnnotateTypedef
    AnnotateTypedef --> JSONDumps
    
    %% protobuf_from_json flow
    PFromJ --> JSONLoads
    JSONLoads --> StripAnnotations
    StripAnnotations --> JSONSafe
    JSONSafe --> EncodeMsg
    
    %% Data flow
    JSONDumps --> PToJ
    EncodeMsg --> PFromJ
```

**Sources:** [lib/blackboxprotobuf/lib/api.py:158-257](), [lib/blackboxprotobuf/lib/api.py:503-594]()

## Bytes Encoding Strategy

JSON does not natively support binary data, so the library implements a specialized encoding strategy for `bytes` fields that preserves the exact binary content while maintaining some readability.

### Latin1 Encoding Approach

The system uses latin1 encoding to handle bytes fields because it:
- Can encode any arbitrary byte sequence
- Preserves ASCII characters for readability
- Can be decoded back to the exact original bytes
- Works consistently across Python 2.7 and 3.x

```mermaid
graph LR
    subgraph "Encoding Direction (to JSON)"
        BinaryData["Binary bytes"] --> Latin1Decode["bytes.decode('latin1')"] 
        Latin1Decode --> JSONString["JSON string"]
    end
    
    subgraph "Decoding Direction (from JSON)"
        JSONString2["JSON string"] --> Latin1Encode["str.encode('latin1')"]
        Latin1Encode --> BinaryData2["Binary bytes"]
    end
    
    subgraph "JSON Safe Transform"
        JSONSafeTransform["_json_safe_transform()"]
        ToBytes["toBytes parameter"]
        FieldType["field_type == 'bytes'"]
    end
    
    JSONSafeTransform --> ToBytes
    ToBytes --> FieldType
    FieldType --> Latin1Decode
    FieldType --> Latin1Encode
```

The `_json_safe_transform` function handles this conversion recursively through message structures, using the `toBytes` parameter to determine the conversion direction.

**Sources:** [lib/blackboxprotobuf/lib/api.py:503-594](), [lib/blackboxprotobuf/lib/api.py:576-580]()

## Output Formatting Features

The JSON conversion system includes several features designed to improve readability and ease of manual editing.

### Field Ordering

The `_sort_output` function sorts message fields by their protobuf field numbers rather than alphabetically, making the structure more predictable and easier to navigate:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Field Number Sorting | `sorted(typedef.items(), key=lambda t: int(t[0]))` | Consistent field ordering |
| Name-based Lookup | Field name resolution from typedef | Support named field access |
| Alt Field Handling | Alternative field number support | Handle polymorphic message types |

### Type Definition Annotation

The `_annotate_typedef` function adds example values to the type definition to help with manual editing:

```python
# Before annotation
{"1": {"type": "string", "name": "username"}}

# After annotation  
{"1": {"type": "string", "name": "username", "example_value_ignored": "john_doe"}}
```

These annotations are automatically stripped by `_strip_typedef_annotations` before re-encoding to prevent them from interfering with the protobuf structure.

### Type Definition Sorting

The `sort_typedef` function applies consistent ordering to type definition fields:

```python
TYPEDEF_KEY_ORDER = [
    "name", "type", "message_type_name", "example_value_ignored",
    "field_order", "seen_repeated", "message_typedef", "alt_typedefs"
]
```

**Sources:** [lib/blackboxprotobuf/lib/api.py:615-695](), [lib/blackboxprotobuf/lib/api.py:698-744](), [lib/blackboxprotobuf/lib/api.py:747-774]()

## Usage Examples

The test suite demonstrates common usage patterns for JSON conversion functionality.

### Basic JSON Conversion

```python
# Convert protobuf to JSON
decoded_json, typedef = blackboxprotobuf.protobuf_to_json(
    encoded_protobuf, testMessage_typedef
)

# Parse JSON and modify
decoded = json.loads(decoded_json)
decoded['testString'] = 'modified_value'

# Convert back to protobuf
encoded = blackboxprotobuf.protobuf_from_json(
    json.dumps(decoded), testMessage_typedef
)
```

### Bytes Field Handling

The library automatically handles bytes fields during JSON conversion:

```python
# Original message with bytes field
original_data = {"testBytes": b"\x80\x01\x02"}

# After JSON conversion, bytes are latin1 encoded
json_str, typedef = blackboxprotobuf.protobuf_to_json(protobuf_data)
# JSON contains: {"testBytes": "\\x80\\x01\\x02"}

# Conversion back preserves exact bytes
restored_protobuf = blackboxprotobuf.protobuf_from_json(json_str, typedef)
```

### Multiple Message Support

Both functions support processing multiple messages:

```python
# Multiple messages as input
message_list = [encoded_msg1, encoded_msg2, encoded_msg3]
json_str, typedef = blackboxprotobuf.protobuf_to_json(message_list)

# Returns JSON array
json_array = json.loads(json_str)  # [{...}, {...}, {...}]

# Convert back to list of protobuf messages
protobuf_list = blackboxprotobuf.protobuf_from_json(json_str, typedef)
```

**Sources:** [lib/tests/py_test/test_protobuf.py:144-169](), [lib/tests/py_test/test_protobuf.py:171-203](), [lib/tests/py_test/test_protobuf.py:209-255]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Vagrantfile](Vagrantfile)
- [lib/Makefile](lib/Makefile)
- [lib/tests/py_test/test_json.py](lib/tests/py_test/test_json.py)
- [lib/tests/py_test/test_length_delim.py](lib/tests/py_test/test_length_delim.py)
- [lib/tests/py_test/test_payloads.py](lib/tests/py_test/test_payloads.py)
- [lib/tests/py_test/test_typedef.py](lib/tests/py_test/test_typedef.py)
- [lib/tests/py_test/test_varint.py](lib/tests/py_test/test_varint.py)

</details>



This guide provides comprehensive information for developers who want to contribute to, extend, or understand the internal workings of the blackboxprotobuf project. It covers the development environment setup, testing infrastructure, build processes, and code organization from a contributor's perspective.

For information about using the library APIs, see [Core Library](#2). For details about the user-facing tools, see [User Interfaces](#3).

## Project Structure and Development Workflow

The blackboxprotobuf project is organized as a multi-component system with a comprehensive development infrastructure supporting both Python 2 and Python 3, extensive testing, and automated publishing workflows.

### Development Architecture Overview

```mermaid
graph TB
    subgraph "Development Environment"
        Vagrant["Vagrant VM<br/>Ubuntu 22.04"]
        Poetry["Poetry<br/>Dependency Management"]
        VirtEnv2["Python 2<br/>virtualenv"]
        VirtEnv3["Python 3<br/>poetry env"]
    end
    
    subgraph "Testing Infrastructure"
        Pytest["pytest<br/>Test Runner"]
        Hypothesis["hypothesis<br/>Property-based Testing"]
        Strategies["strategies.py<br/>Test Data Generation"]
        TestModules["Test Modules<br/>test_*.py"]
    end
    
    subgraph "Build System"
        Makefile["Makefile<br/>Build Automation"]
        MyPy["mypy<br/>Type Checking"]
        Black["black<br/>Code Formatting"]
        PoetryBuild["poetry build<br/>Package Building"]
    end
    
    subgraph "Quality Assurance"
        TypeCheck["Type Checking<br/>--strict mode"]
        TestPy2["Python 2 Tests<br/>Legacy Support"]
        TestPy3["Python 3 Tests<br/>Primary Target"]
        PropertyTests["Property-based Tests<br/>Fuzzing"]
    end
    
    subgraph "Core Library"
        LibModules["blackboxprotobuf.lib<br/>Core Implementation"]
        TypeSystem["typedef.py<br/>TypeDef/FieldDef"]
        Encoders["Encoding Engine<br/>length_delim, varint, fixed"]
        Payloads["Payload Handlers<br/>grpc, gzip"]
    end
    
    %% Development workflow connections
    Vagrant --> Poetry
    Vagrant --> VirtEnv2
    Poetry --> VirtEnv3
    
    %% Testing connections
    Makefile --> Pytest
    Makefile --> MyPy
    Makefile --> Black
    Pytest --> Hypothesis
    Pytest --> Strategies
    Strategies --> TestModules
    
    %% Quality connections
    MyPy --> TypeCheck
    Pytest --> TestPy2
    Pytest --> TestPy3
    Hypothesis --> PropertyTests
    
    %% Testing targets core
    TestModules --> LibModules
    PropertyTests --> TypeSystem
    PropertyTests --> Encoders
    PropertyTests --> Payloads
```

Sources: [Vagrantfile:1-28](), [lib/Makefile:1-23](), [lib/tests/py_test/test_length_delim.py:21-33]()

### Test Data Generation and Property-Based Testing

The project uses a sophisticated testing approach combining traditional unit tests with property-based testing using Hypothesis. The test data generation is centralized in a `strategies` module that creates realistic protobuf messages and type definitions.

```mermaid
graph LR
    subgraph "Test Data Generation"
        StrategiesModule["strategies.py<br/>Custom Strategies"]
        InputMap["input_map<br/>Type-specific Generators"]
        GenMessage["gen_message()<br/>Message Generation"]
        GenMessageAnon["gen_message(anon=True)<br/>Anonymous Type Inference"]
    end
    
    subgraph "Property-Based Tests"
        InverseTests["Inverse Property Tests<br/>encode → decode = identity"]
        GuessTests["Type Guessing Tests<br/>Anonymous decoding"]
        RoundTripTests["Round-trip Tests<br/>binary → json → binary"]
        OrderingTests["Field Ordering Tests<br/>Preserve message structure"]
    end
    
    subgraph "Test Implementation"
        TestLengthDelim["test_length_delim.py<br/>Core message processing"]
        TestVarint["test_varint.py<br/>Varint encoding/decoding"]
        TestJson["test_json.py<br/>JSON conversion"]
        TestPayloads["test_payloads.py<br/>Payload encoding"]
        TestTypedef["test_typedef.py<br/>Type definition handling"]
    end
    
    subgraph "Core Library Under Test"
        LengthDelimModule["length_delim.py<br/>encode_lendelim_message<br/>decode_lendelim_message"]
        VarintModule["varint.py<br/>encode_uvarint<br/>decode_uvarint"]
        TypeMaps["type_maps.py<br/>ENCODERS/DECODERS"]
        ConfigModule["config.py<br/>Config class"]
    end
    
    %% Strategy connections
    StrategiesModule --> InputMap
    StrategiesModule --> GenMessage
    StrategiesModule --> GenMessageAnon
    
    %% Property test connections
    GenMessage --> InverseTests
    GenMessageAnon --> GuessTests
    InputMap --> RoundTripTests
    GenMessage --> OrderingTests
    
    %% Test implementation
    InverseTests --> TestLengthDelim
    GuessTests --> TestLengthDelim
    RoundTripTests --> TestJson
    InverseTests --> TestVarint
    
    %% Testing targets
    TestLengthDelim --> LengthDelimModule
    TestVarint --> VarintModule
    TestLengthDelim --> TypeMaps
    TestJson --> ConfigModule
```

Sources: [lib/tests/py_test/test_length_delim.py:40-48](), [lib/tests/py_test/test_length_delim.py:96-114](), [lib/tests/py_test/test_json.py:38-57](), [lib/tests/py_test/test_varint.py:89-95]()

## Testing Infrastructure

The testing system is built around pytest with extensive use of Hypothesis for property-based testing. Tests are organized into focused modules that verify specific components of the library.

### Core Testing Patterns

The test suite employs several key patterns:

| Test Pattern | Purpose | Example Functions |
|--------------|---------|-------------------|
| **Inverse Property** | Verify encode→decode identity | `test_bytes_inverse`, `test_message_inverse` |
| **Anonymous Decoding** | Test type inference without schemas | `test_anon_decode`, `test_anon_json_decode` |
| **Cross-validation** | Compare against Google's protobuf library | `test_uvarint_encode`, `test_varint_decode` |
| **Round-trip** | Test full workflow chains | `test_message_json_inverse` |
| **Edge Cases** | Handle malformed/boundary inputs | `test_bounds_varints` |

### Property-Based Test Examples

The `test_length_delim.py` module demonstrates comprehensive property-based testing:

```python
@given(x=strategies.gen_message())
def test_message_inverse(x):
    config = Config()
    typedef, message = x
    encoded = length_delim.encode_lendelim_message(
        message, config, TypeDef.from_dict(typedef)
    )
    decoded, typedef_out, _, pos = length_delim.decode_lendelim_message(
        encoded, config, TypeDef.from_dict(typedef), 0
    )
```

This pattern ensures that any message generated by the `strategies.gen_message()` function can be encoded and then decoded back to the original form.

Sources: [lib/tests/py_test/test_length_delim.py:96-114](), [lib/tests/py_test/test_length_delim.py:116-125](), [lib/tests/py_test/test_varint.py:88-95]()

### Test Data Strategies

The `strategies` module (referenced but not shown in files) provides generators for:

- **Primitive Types**: `input_map["bytes"]`, `input_map["string"]`, `input_map["uint"]`
- **Complex Messages**: `gen_message()` with nested type definitions
- **Anonymous Messages**: `gen_message(anon=True)` for type inference testing
- **Packed Fields**: `input_map["packed_uint"]`, `input_map["packed_float"]`

Sources: [lib/tests/py_test/test_length_delim.py:41](), [lib/tests/py_test/test_length_delim.py:314-320](), [lib/tests/py_test/test_varint.py:89]()

## Build System and Development Tools

The build system is centered around a `Makefile` that orchestrates multiple tools for different Python versions and development tasks.

### Build Targets and Tools

```mermaid
graph TB
    subgraph "Primary Build Targets"
        All["make all<br/>check + test_py2 + test_py3"]
        Check["make check<br/>mypy --strict"]
        TestPy2["make test_py2<br/>pytest with Python 2"]
        TestPy3["make test_py3<br/>pytest with Python 3"]
        Format["make format<br/>black code formatter"]
    end
    
    subgraph "Python 2 Environment"
        SetupPy2["make setup_py2"]
        VirtualEnv2["python2 -m virtualenv<br/>/tmp/bbpb-python2-tmp"]
        RequirementsPy2["requirements-python2-dev.txt"]
        PytestPy2["python2 -m pytest"]
    end
    
    subgraph "Python 3 Environment"
        PoetryEnv["poetry env use python3"]
        PoetryRun["poetry run python"]
        PytestPy3["poetry run python -m pytest"]
        MyPyCheck["poetry run mypy --strict"]
        BlackFormat["poetry run black ."]
    end
    
    subgraph "Publishing Pipeline"
        PrePublish["make prepublish"]
        PoetryBuild["poetry build"]
        TestPyPI["poetry config repositories.test-pypi"]
        PublishTest["poetry publish -r test-pypi"]
        PublishProd["poetry publish"]
    end
    
    %% Build flow
    All --> Check
    All --> TestPy2
    All --> TestPy3
    
    %% Python 2 flow
    TestPy2 --> SetupPy2
    SetupPy2 --> VirtualEnv2
    SetupPy2 --> RequirementsPy2
    TestPy2 --> PytestPy2
    
    %% Python 3 flow
    TestPy3 --> PoetryEnv
    TestPy3 --> PytestPy3
    Check --> MyPyCheck
    Format --> BlackFormat
    
    %% Publishing flow
    PrePublish --> PoetryBuild
    PrePublish --> TestPyPI
```

Sources: [lib/Makefile:1-23]()

### Development Environment Setup

The project provides a Vagrant-based development environment that ensures consistent setup across different host systems:

**Vagrant Configuration:**
- **Base**: Ubuntu 22.04 (bento/ubuntu-22.04)
- **Sync**: rsync-based file synchronization to `/home/vagrant/blackboxprotobuf`
- **Provisioning**: Automated installation of dependencies

**Installed Tools:**
- `protobuf-compiler` for .proto file validation
- `jython` for Burp Suite extension development
- `python2`, `python3-pip` for dual Python support
- `poetry` for Python 3 dependency management
- `virtualenv` for Python 2 environment isolation

**Setup Commands:**
```bash
# In the Vagrant VM
cd blackboxprotobuf/lib
poetry env use python3 && poetry install --no-root
poetry run mypy --install-types
```

Sources: [Vagrantfile:4-28]()

### Type Checking and Code Quality

The project enforces strict type checking using mypy with the `--strict` flag, ensuring comprehensive type safety across the codebase. The type checking covers:

- **Strict Mode**: All optional type checking features enabled
- **Installation**: Automatic type stub installation via `poetry run mypy --install-types`
- **Integration**: Type checking integrated into the main build via `make check`

Code formatting is handled by `black` with standard configuration, ensuring consistent code style across all Python files.

Sources: [lib/Makefile:14-15](), [Vagrantfile:25]()

## Advanced Testing Techniques

### Cross-Library Validation

The varint tests demonstrate sophisticated cross-validation against Google's protobuf library:

```python
@given(x=strategies.input_map["uint"])
def test_uvarint_encode(x):
    encoded_google = bytearray()
    encoder._EncodeVarint(_gen_append_bytearray(encoded_google), x)
    encoded_bbpb = varint.encode_uvarint(x)
    assert encoded_google == encoded_bbpb
```

This ensures that blackboxprotobuf's varint encoding is byte-for-byte compatible with the reference implementation.

Sources: [lib/tests/py_test/test_varint.py:150-156](), [lib/tests/py_test/test_varint.py:138-147]()

### Message Ordering and Immutability Tests

The test suite includes sophisticated tests for message field ordering preservation and typedef immutability:

**Field Ordering**: The `test_message_ordering` function verifies that field order is preserved during encode/decode cycles, which is crucial for maintaining binary compatibility when processing non-protobuf data.

**Typedef Immutability**: The `test_immutable_typedef` function ensures that type definitions are never modified during decode operations, preventing subtle bugs in type inference.

Sources: [lib/tests/py_test/test_length_delim.py:278-311](), [lib/tests/py_test/test_length_delim.py:448-508]()

### Payload Encoding Tests

The payload testing system validates support for different encoding schemes:

```python
@given(data=st.binary(), alg=st.sampled_from(["grpc", "gzip", "none"]))
def test_find_payload_inverse(data, alg):
    encoded = payloads.encode_payload(data, alg)
    decoders = payloads.find_decoders(encoded)
```

This ensures that payload detection and encoding work correctly across different compression and framing schemes.

Sources: [lib/tests/py_test/test_payloads.py:107-121](), [lib/tests/py_test/test_payloads.py:31-62]()

## Contributing Guidelines

### Development Workflow

1. **Environment Setup**: Use `vagrant up` for consistent development environment
2. **Testing**: Run `make all` to execute full test suite across Python versions  
3. **Type Checking**: Ensure `make check` passes with strict mypy validation
4. **Code Formatting**: Use `make format` to apply consistent styling
5. **Testing Strategy**: Add property-based tests for new functionality using Hypothesis

### Test Requirements

New functionality should include:
- **Inverse property tests** proving encode/decode identity
- **Anonymous decoding tests** for type inference features  
- **Cross-validation tests** against reference implementations where applicable
- **Edge case handling** with explicit error condition testing

The comprehensive test suite ensures that blackboxprotobuf maintains compatibility and correctness across its supported use cases and environments.

Sources: [lib/Makefile:1-23](), [lib/tests/py_test/test_length_delim.py:21-33](), [Vagrantfile:1-28]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/blackboxprotobuf/lib/types/varint.py](lib/blackboxprotobuf/lib/types/varint.py)
- [lib/tests/py_test/strategies.py](lib/tests/py_test/strategies.py)
- [lib/tests/py_test/test_json.py](lib/tests/py_test/test_json.py)
- [lib/tests/py_test/test_length_delim.py](lib/tests/py_test/test_length_delim.py)
- [lib/tests/py_test/test_payloads.py](lib/tests/py_test/test_payloads.py)
- [lib/tests/py_test/test_protobuf.py](lib/tests/py_test/test_protobuf.py)
- [lib/tests/py_test/test_typedef.py](lib/tests/py_test/test_typedef.py)

</details>



This document covers the comprehensive testing framework used to validate the blackboxprotobuf library. The testing infrastructure employs property-based testing with Hypothesis to generate random protobuf messages and verify encoding/decoding correctness across all supported types and configurations.

For information about the build system and CI/CD pipeline, see [Build System and Tools](#5.2). For development environment setup, see [Development Environment](#5.3).

## Testing Architecture Overview

The blackboxprotobuf testing infrastructure is built around property-based testing using the Hypothesis library, combined with traditional unit tests and integration tests against the official protobuf library.

```mermaid
graph TB
    subgraph "Test Data Generation"
        Strategies["strategies.py<br/>Data Generators"]
        HypothesisCore["Hypothesis Framework<br/>Property-based Testing"]
        TestProfiles["Test Profiles<br/>quick/extended/superextended"]
    end
    
    subgraph "Core Library Tests"
        LengthDelimTests["test_length_delim.py<br/>Message Processing Tests"]
        JsonTests["test_json.py<br/>JSON Conversion Tests"]
        TypedefTests["test_typedef.py<br/>Type Definition Tests"]
        PayloadTests["test_payloads.py<br/>Payload Encoding Tests"]
    end
    
    subgraph "Integration Tests"
        ProtobufTests["test_protobuf.py<br/>Official Protobuf Compatibility"]
        TestPb2["Test_pb2.py<br/>Generated Protobuf Classes"]
    end
    
    subgraph "Core Library Under Test"
        CoreAPI["blackboxprotobuf API"]
        LengthDelim["length_delim module"]
        TypeSystem["Type System"]
        PayloadHandlers["Payload Handlers"]
    end
    
    %% Data generation flow
    Strategies --> HypothesisCore
    TestProfiles --> HypothesisCore
    
    %% Test execution flow
    HypothesisCore --> LengthDelimTests
    HypothesisCore --> JsonTests
    HypothesisCore --> TypedefTests
    HypothesisCore --> PayloadTests
    HypothesisCore --> ProtobufTests
    
    %% Integration test setup
    TestPb2 --> ProtobufTests
    
    %% Tests targeting core components
    LengthDelimTests --> LengthDelim
    JsonTests --> CoreAPI
    TypedefTests --> TypeSystem
    PayloadTests --> PayloadHandlers
    ProtobufTests --> CoreAPI
    
    style HypothesisCore fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style Strategies fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

Sources: [lib/tests/py_test/strategies.py:1-187](), [lib/tests/py_test/test_length_delim.py:1-521](), [lib/tests/py_test/test_json.py:1-194](), [lib/tests/py_test/test_protobuf.py:1-256]()

## Property-Based Testing with Hypothesis

The testing framework leverages Hypothesis to generate random test data and verify properties across a large input space. Three test profiles control the scope of testing:

| Profile | Max Examples | Purpose |
|---------|-------------|---------|
| `quick` | 100 | Default development testing |
| `extended` | 1,000 | CI pipeline testing |
| `superextended` | 10,000 | Comprehensive validation |

```mermaid
graph LR
    subgraph "Hypothesis Configuration"
        QuickProfile["quick profile<br/>max_examples=100"]
        ExtendedProfile["extended profile<br/>max_examples=1000"]
        SuperProfile["superextended profile<br/>max_examples=10000"]
        Database[".hypothesis-db<br/>Example Database"]
    end
    
    subgraph "Test Execution"
        PropertyTests["@given decorated tests<br/>Property-based validation"]
        ExampleTests["@example decorated tests<br/>Specific edge cases"]
        ReproduceFail["@reproduce_failure<br/>Regression tests"]
    end
    
    QuickProfile --> PropertyTests
    ExtendedProfile --> PropertyTests
    SuperProfile --> PropertyTests
    Database --> PropertyTests
    
    PropertyTests --> ExampleTests
    PropertyTests --> ReproduceFail
    
    style Database fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    style PropertyTests fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

Sources: [lib/tests/py_test/strategies.py:32-50]()

## Test Data Generation Strategies

The `strategies.py` module provides sophisticated generators for creating random but valid protobuf messages and type definitions.

### Message and Type Definition Generation

```mermaid
graph TB
    subgraph "Core Generators"
        MessageTypedefGen["message_typedef_gen()<br/>Generates random type definitions"]
        GenMessageData["gen_message_data()<br/>Generates message data for typedef"]
        GenMessage["gen_message()<br/>Complete message + typedef pairs"]
    end
    
    subgraph "Input Mapping"
        InputMap["input_map dictionary<br/>Type → Hypothesis Strategy"]
        BasicTypes["Basic Types<br/>fixed32, float, uint, string, bytes"]
        PackedTypes["Packed Types<br/>packed_uint, packed_float, etc."]
        MessageType["Message Type<br/>Recursive message generation"]
    end
    
    subgraph "Generation Parameters"
        MaxDepth["max_depth parameter<br/>Controls nesting level"]
        AnonFlag["anon flag<br/>Anonymous type inference"]
        NamedFields["named_fields flag<br/>Field name generation"]
    end
    
    %% Core generation flow
    MessageTypedefGen --> GenMessageData
    MessageTypedefGen --> GenMessage
    GenMessageData --> GenMessage
    
    %% Input mapping connections
    InputMap --> GenMessageData
    BasicTypes --> InputMap
    PackedTypes --> InputMap
    MessageType --> InputMap
    MessageType --> MessageTypedefGen
    
    %% Parameter influence
    MaxDepth --> MessageTypedefGen
    AnonFlag --> MessageTypedefGen
    NamedFields --> MessageTypedefGen
    
    style GenMessage fill:#4caf50,stroke:#1b5e20,stroke-width:2px
    style InputMap fill:#ff9800,stroke:#e65100,stroke-width:2px
```

Sources: [lib/tests/py_test/strategies.py:53-186]()

### Type Strategy Mapping

The `input_map` dictionary maps each protobuf type to appropriate Hypothesis strategies:

| Type Category | Types | Strategy Details |
|---------------|-------|------------------|
| Fixed-size integers | `fixed32`, `sfixed32`, `fixed64`, `sfixed64` | Integer ranges matching protobuf specifications |
| Variable integers | `uint`, `int`, `sint` | Varint min/max ranges from `varint` module |
| Floating point | `float`, `double` | IEEE 754 floating point with NaN excluded |
| Binary data | `bytes`, `string` | Arbitrary binary and text data |
| Packed arrays | `packed_*` | Lists of corresponding basic types |
| Messages | `message` | Recursive message generation |

Sources: [lib/tests/py_test/strategies.py:154-186]()

## Test Categories and Coverage

### Roundtrip Encoding Tests

These tests verify that data can be encoded and then decoded back to the original form without loss:

```mermaid
graph LR
    subgraph "Roundtrip Test Types"
        BytesInverse["test_bytes_inverse<br/>Basic bytes encoding"]
        StringInverse["test_string_inverse<br/>String UTF-8 handling"]
        MessageInverse["test_message_inverse<br/>Complete message roundtrip"]
        PackedInverse["test_packed_*_inverse<br/>Packed field roundtrips"]
    end
    
    subgraph "Test Flow"
        OriginalData["Original Data<br/>Generated by Hypothesis"]
        Encode["Encode Operation<br/>Data → Binary"]
        Decode["Decode Operation<br/>Binary → Data"]
        Verify["Verification<br/>Original == Decoded"]
    end
    
    BytesInverse --> OriginalData
    StringInverse --> OriginalData
    MessageInverse --> OriginalData
    PackedInverse --> OriginalData
    
    OriginalData --> Encode
    Encode --> Decode
    Decode --> Verify
    
    style MessageInverse fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style Verify fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

Sources: [lib/tests/py_test/test_length_delim.py:41-393]()

### Type Inference Tests

Anonymous decoding tests verify that the library can correctly infer types from binary data without prior knowledge:

```mermaid
graph TB
    subgraph "Anonymous Decoding Process"
        BinaryInput["Binary Protobuf Data<br/>No type information"]
        TypeGuessing["Type Inference<br/>Wire type analysis"]
        DecodedMessage["Decoded Message<br/>With inferred types"]
        ReEncoding["Re-encoding Test<br/>Binary stability check"]
    end
    
    subgraph "Test Validation"
        TypeCompatibility["Type Compatibility<br/>string ↔ bytes handling"]
        MessageConversion["Message Conversion<br/>bytes → message parsing"]
        FieldOrderPreservation["Field Order Preservation<br/>Deterministic encoding"]
    end
    
    BinaryInput --> TypeGuessing
    TypeGuessing --> DecodedMessage
    DecodedMessage --> ReEncoding
    
    DecodedMessage --> TypeCompatibility
    DecodedMessage --> MessageConversion
    ReEncoding --> FieldOrderPreservation
    
    style TypeGuessing fill:#ff9800,stroke:#e65100,stroke-width:2px
    style FieldOrderPreservation fill:#4caf50,stroke:#1b5e20,stroke-width:2px
```

Sources: [lib/tests/py_test/test_length_delim.py:116-216](), [lib/tests/py_test/test_length_delim.py:254-311]()

### JSON Conversion Tests

JSON tests ensure that protobuf messages can be converted to and from JSON format while preserving data integrity:

```mermaid
graph LR
    subgraph "JSON Conversion Pipeline"
        ProtobufBinary["Protobuf Binary"]
        JsonString["JSON String<br/>Human-readable format"]
        BackToBinary["Re-encoded Binary"]
        FinalMessage["Final Decoded Message"]
    end
    
    subgraph "Test Functions"
        MessageJsonInverse["test_message_json_inverse<br/>Complete JSON roundtrip"]
        AnonJsonDecode["test_anon_json_decode<br/>Anonymous → JSON → Binary"]
        MultipleEncoding["test_multiple_encoding<br/>Multiple message handling"]
    end
    
    ProtobufBinary --> JsonString
    JsonString --> BackToBinary
    BackToBinary --> FinalMessage
    
    MessageJsonInverse --> ProtobufBinary
    AnonJsonDecode --> ProtobufBinary
    MultipleEncoding --> ProtobufBinary
    
    style JsonString fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    style FinalMessage fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

Sources: [lib/tests/py_test/test_json.py:38-194]()

### Integration Tests with Official Protobuf

Compatibility tests verify that blackboxprotobuf can correctly handle messages generated by the official protobuf library:

```mermaid
graph TB
    subgraph "Official Protobuf Integration"
        ProtoFile["Test.proto<br/>Protocol buffer definition"]
        GeneratedClasses["Test_pb2.py<br/>Generated Python classes"]
        TestMessageTypedef["testMessage_typedef<br/>BBP type definition"]
    end
    
    subgraph "Compatibility Tests"
        DecodeTest["test_decode<br/>Official → BBP decoding"]
        EncodeTest["test_encode<br/>BBP → Official encoding"]
        ModifyTest["test_modify<br/>Round-trip modification"]
        JsonCompatTest["test_*_json<br/>JSON format compatibility"]
    end
    
    subgraph "Test Data Flow"
        HypothesisData["Hypothesis Generated Data"]
        OfficialMessage["Official Protobuf Message"]
        BbpProcessing["BBP Processing"]
        Verification["Compatibility Verification"]
    end
    
    ProtoFile --> GeneratedClasses
    GeneratedClasses --> TestMessageTypedef
    
    TestMessageTypedef --> DecodeTest
    TestMessageTypedef --> EncodeTest
    TestMessageTypedef --> ModifyTest
    TestMessageTypedef --> JsonCompatTest
    
    HypothesisData --> OfficialMessage
    OfficialMessage --> BbpProcessing
    BbpProcessing --> Verification
    
    style GeneratedClasses fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style Verification fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

Sources: [lib/tests/py_test/test_protobuf.py:38-256]()

### Payload Encoding Tests

Tests for various payload encodings ensure that gRPC framing, gzip compression, and other transport encodings work correctly:

```mermaid
graph LR
    subgraph "Payload Types"
        GrpcPayload["gRPC Framing<br/>5-byte header + data"]
        GzipPayload["gzip Compression<br/>Compressed binary data"]
        NonePayload["Raw Binary<br/>No additional encoding"]
    end
    
    subgraph "Test Coverage"
        GrpcTests["test_grpc_*<br/>Frame encoding/decoding"]
        GzipTests["test_gzip_inverse<br/>Compression roundtrip"]
        PayloadDetection["test_find_payload_inverse<br/>Auto-detection logic"]
        MultiplePayloads["test_grpc_multiple<br/>Multiple frame handling"]
    end
    
    GrpcPayload --> GrpcTests
    GzipPayload --> GzipTests
    NonePayload --> PayloadDetection
    
    GrpcTests --> MultiplePayloads
    GrpcTests --> PayloadDetection
    GzipTests --> PayloadDetection
    
    style PayloadDetection fill:#ff9800,stroke:#e65100,stroke-width:2px
    style MultiplePayloads fill:#4caf50,stroke:#1b5e20,stroke-width:2px
```

Sources: [lib/tests/py_test/test_payloads.py:31-122]()

## Test Configuration and Execution

### Hypothesis Database and Reproducibility

The testing infrastructure maintains a local database of test examples to ensure reproducible failures:

- **Example Database**: `.hypothesis-db` stores interesting test cases
- **Failure Reproduction**: `@reproduce_failure` decorator captures failing cases
- **Example Preservation**: `@example` decorator preserves specific edge cases

### Edge Case Handling

The tests include specific handling for edge cases and known issues:

| Test Area | Edge Cases |
|-----------|------------|
| Type inference | String vs. bytes disambiguation |
| Message parsing | Empty messages and single-field lists |
| Field ordering | Deterministic encoding preservation |
| Unicode handling | Python 2/3 string type compatibility |
| Nested messages | Deep recursion and circular references |

Sources: [lib/tests/py_test/test_length_delim.py:395-521](), [lib/tests/py_test/test_typedef.py:35-73]()

## Test Execution Patterns

The test suite follows consistent patterns for validation:

1. **Generate** random test data using Hypothesis strategies
2. **Execute** the operation under test (encode, decode, convert)
3. **Verify** correctness through assertions and property checks
4. **Note** intermediate values for debugging failed cases
5. **Assume** preconditions to filter invalid test cases

This comprehensive testing infrastructure ensures that blackboxprotobuf maintains correctness across the wide variety of protobuf message formats and edge cases encountered in real-world usage.

Sources: [lib/tests/py_test/strategies.py:1-187](), [lib/tests/py_test/test_length_delim.py:1-521](), [lib/tests/py_test/test_json.py:1-194](), [lib/tests/py_test/test_protobuf.py:1-256](), [lib/tests/py_test/test_typedef.py:1-73](), [lib/tests/py_test/test_payloads.py:1-122]()

---

# Page: Build System and Tools

# Build System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CLI.md](lib/CLI.md)
- [lib/Makefile](lib/Makefile)
- [lib/poetry.lock](lib/poetry.lock)
- [lib/pyproject.toml](lib/pyproject.toml)
- [lib/tests/py_test/test_varint.py](lib/tests/py_test/test_varint.py)

</details>



This document covers the build system, dependency management, and development tools used in the blackboxprotobuf project. It explains how to build, test, format, and package the library using Poetry and Make-based workflows.

For information about setting up the development environment, see [Development Environment](#5.3). For details about the CI/CD pipeline, see [CI/CD and Release Process](#5.4).

## Overview

The blackboxprotobuf project uses a hybrid build system combining Poetry for Python package management with Make for task orchestration. The build system supports both Python 2 and Python 3, though Python 2 support is maintained for legacy compatibility.

## Poetry Configuration

The project uses Poetry as its primary package manager and build tool, configured through `pyproject.toml`.

### Package Definition

The package is defined with the identifier `bbpb` and includes metadata for PyPI publishing:

| Property | Value |
|----------|-------|
| Package Name | `bbpb` |
| Version | `1.4.2` |
| License | MIT |
| Python Requirement | `^3.8` |
| Repository | https://github.com/nccgroup/blackboxprotobuf |

### Dependencies

The project maintains minimal runtime dependencies:
- `python = "^3.8"` - Minimum Python version requirement
- `six = "^1.16"` - Python 2/3 compatibility library

Development dependencies include testing and code quality tools:
- `pytest = "^7.4.2"` - Testing framework
- `hypothesis = "^6.31.6"` - Property-based testing
- `black = "^23.9.1"` - Code formatter
- `protobuf = "^3.20"` - Google protobuf library for testing
- `mypy = "^1.10.0"` - Static type checking

### CLI Entry Point

Poetry configures the `bbpb` command-line script that maps to `blackboxprotobuf.__main__:main`, allowing users to run the CLI with either `bbpb` or `python -m blackboxprotobuf`.

**Build System Architecture**
```mermaid
graph TB
    subgraph "Package Management"
        PyProjectTOML["pyproject.toml<br/>Package Definition"]
        PoetryLock["poetry.lock<br/>Dependency Lock"]
        PoetryCore["poetry-core<br/>Build Backend"]
    end
    
    subgraph "Task Orchestration"
        Makefile["Makefile<br/>Build Tasks"]
        MakeTargets["Build Targets<br/>all, test_py2, test_py3, format, check"]
    end
    
    subgraph "Development Tools"
        Pytest["pytest<br/>Test Runner"]
        Hypothesis["hypothesis<br/>Property Testing"]
        Black["black<br/>Code Formatter"]
        Mypy["mypy<br/>Type Checker"]
    end
    
    subgraph "Runtime Outputs"
        BBPBPackage["bbpb Package<br/>PyPI Distribution"]
        CLIScript["bbpb CLI<br/>Entry Point"]
    end
    
    PyProjectTOML --> PoetryCore
    PoetryLock --> PoetryCore
    PoetryCore --> BBPBPackage
    PyProjectTOML --> CLIScript
    
    Makefile --> MakeTargets
    MakeTargets --> Pytest
    MakeTargets --> Black
    MakeTargets --> Mypy
    
    BBPBPackage --> CLIScript
```

Sources: [lib/pyproject.toml:1-35](), [lib/poetry.lock:1-356]()

## Makefile Build Targets

The Makefile provides a convenient interface for common development tasks and orchestrates the Poetry-managed tools.

### Primary Targets

**`all`** - Executes the complete build pipeline:
```make
all: check test_py2 test_py3
```

**`test_py3`** - Runs Python 3 tests using Poetry:
```make
test_py3:
	poetry env use python3
	poetry run python -m pytest tests/py_test/
```

**`test_py2`** - Sets up Python 2 environment and runs legacy tests:
```make
test_py2: setup_py2
	python2 -m pytest tests/py_test/
```

**`format`** - Applies black code formatting:
```make
format:
	poetry run black .
```

**`check`** - Runs mypy type checking with strict mode:
```make
check:
	poetry run mypy --strict blackboxprotobuf/
```

**`prepublish`** - Builds package for PyPI distribution:
```make
prepublish:
	poetry build
	poetry config repositories.test-pypi https://test.pypi.org/legacy/
```

### Python 2 Legacy Support

The build system maintains Python 2 compatibility through a separate virtual environment setup:

```make
setup_py2:
	rm -rf /tmp/bbpb-python2-tmp
	python2 -m virtualenv /tmp/bbpb-python2-tmp
	. /tmp/bbpb-python2-tmp/bin/activate
	python2 -m pip install -r tests/requirements-python2-dev.txt
```

**Make-based Build Flow**
```mermaid
graph LR
    subgraph "Make Targets"
        AllTarget["all"]
        TestPy2["test_py2"]
        TestPy3["test_py3"] 
        Format["format"]
        Check["check"]
        Prepublish["prepublish"]
    end
    
    subgraph "Poetry Commands"
        PoetryEnv["poetry env use python3"]
        PoetryTest["poetry run python -m pytest"]
        PoetryBlack["poetry run black ."]
        PoetryMypy["poetry run mypy --strict"]
        PoetryBuild["poetry build"]
    end
    
    subgraph "Python 2 Legacy"
        SetupPy2["setup_py2"]
        Virtualenv["/tmp/bbpb-python2-tmp"]
        Py2Test["python2 -m pytest"]
    end
    
    AllTarget --> Check
    AllTarget --> TestPy2
    AllTarget --> TestPy3
    
    TestPy3 --> PoetryEnv
    TestPy3 --> PoetryTest
    Format --> PoetryBlack
    Check --> PoetryMypy
    Prepublish --> PoetryBuild
    
    TestPy2 --> SetupPy2
    SetupPy2 --> Virtualenv
    TestPy2 --> Py2Test
```

Sources: [lib/Makefile:1-23]()

## Testing Infrastructure

The build system integrates comprehensive testing through pytest and hypothesis for property-based testing.

### Test Configuration

Tests are organized in the `tests/py_test/` directory and run using pytest. The testing approach combines:

- **Unit Tests** - Traditional test cases for specific functionality
- **Property-based Tests** - Hypothesis-driven tests that generate test cases
- **Cross-compatibility Tests** - Validation against Google's protobuf library

### Example Test Structure

The varint test module demonstrates the testing approach:

```python
from hypothesis import given, example
import hypothesis.strategies as st
from blackboxprotobuf.lib.types import varint
```

Property-based tests use Hypothesis to generate test data:

```python
@given(x=st.binary(max_size=10))
@example(x=b"\x80\x01")
def test_varint_idem_uvarint(x):
    try:
        decoded, pos = varint.decode_uvarint(x, 0)
    except DecoderException:
        assume(True)
        return
    encoded = varint.encode_uvarint(decoded)
    assert encoded == x[:pos]
```

Sources: [lib/tests/py_test/test_varint.py:21-48]()

## Code Quality Tools

The build system enforces code quality through automated tools integrated into the Make workflow.

### Black Code Formatter

Black provides opinionated code formatting with minimal configuration. The `format` target applies formatting across the entire codebase:

```bash
poetry run black .
```

### MyPy Type Checking

Type checking runs in strict mode to catch type-related issues:

```bash
poetry run mypy --strict blackboxprotobuf/
```

The strict mode enforces:
- All function signatures must have type annotations
- No implicit `Any` types allowed
- Strict optional checking enabled

### Dependency Lock File

Poetry maintains precise dependency versions in `poetry.lock`, ensuring reproducible builds across environments. The lock file captures:
- Exact package versions
- Dependency hashes for security verification
- Platform-specific requirements

Sources: [lib/Makefile:12-15](), [lib/poetry.lock:1-10]()

## Publishing Process

The build system supports publishing to PyPI through Poetry's publishing pipeline.

### Build Process

The `prepublish` target creates distribution packages:

1. **Build Artifacts** - `poetry build` creates wheel and source distributions
2. **Repository Configuration** - Sets up test PyPI for validation
3. **Token Authentication** - Supports both test and production PyPI tokens

### Package Structure

The built package excludes test files and includes only the `blackboxprotobuf` module:

```toml
exclude = ["./tests"]
packages = [
    { include = "blackboxprotobuf" }
]
```

**Publishing Pipeline**
```mermaid
graph TB
    subgraph "Source Code"
        BlackboxPB["blackboxprotobuf/<br/>Source Module"]
        PyProjectConfig["pyproject.toml<br/>Package Config"]
    end
    
    subgraph "Build Process"
        PoetryBuild["poetry build"]
        WheelDist["bbpb-1.4.2-py3-none-any.whl"]
        SourceDist["bbpb-1.4.2.tar.gz"]
    end
    
    subgraph "Publishing Targets"
        TestPyPI["test.pypi.org<br/>Testing"]
        PyPI["pypi.org<br/>Production"]
    end
    
    subgraph "CLI Installation"
        PipInstall["pip install bbpb"]
        BBPBCommand["bbpb command<br/>blackboxprotobuf.__main__:main"]
    end
    
    BlackboxPB --> PoetryBuild
    PyProjectConfig --> PoetryBuild
    
    PoetryBuild --> WheelDist
    PoetryBuild --> SourceDist
    
    WheelDist --> TestPyPI
    SourceDist --> TestPyPI
    WheelDist --> PyPI
    SourceDist --> PyPI
    
    PyPI --> PipInstall
    PipInstall --> BBPBCommand
```

Sources: [lib/Makefile:16-23](), [lib/pyproject.toml:10-13](), [lib/pyproject.toml:29-30]()

## Development Workflow

The build system supports a streamlined development workflow combining Make targets with Poetry commands.

### Typical Development Cycle

1. **Code Changes** - Modify source files in `blackboxprotobuf/`
2. **Format Code** - `make format` applies black formatting
3. **Type Check** - `make check` validates type annotations
4. **Run Tests** - `make test_py3` executes test suite
5. **Full Validation** - `make all` runs complete pipeline

### Environment Management

Poetry automatically manages virtual environments and dependencies:

```bash
poetry env use python3        # Set Python version
poetry install               # Install dependencies
poetry run <command>         # Execute in poetry environment
```

The build system maintains separation between Python 2 legacy testing (using system virtualenv) and Python 3 development (using Poetry environments).

Sources: [lib/Makefile:1-11](), [lib/CLI.md:10-28]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Vagrantfile](Vagrantfile)
- [lib/tests/proxy_tests/Makefile](lib/tests/proxy_tests/Makefile)

</details>



This document explains how to set up a development environment for contributing to blackboxprotobuf. It covers the Vagrant-based development environment provided in the repository, which ensures consistent development conditions across different platforms. For information about the build system and testing infrastructure, see [Build System and Tools](#5.2) and [Testing Infrastructure](#5.1).

## Development Environment Overview

The blackboxprotobuf project provides a Vagrant-based development environment that automatically configures all necessary dependencies and tools. This environment supports both Python 2 and Python 3 development, which is essential since the project maintains compatibility with both versions for different use cases (Burp Suite extensions require Python 2/Jython, while modern development uses Python 3).

### Vagrant Environment Architecture

```mermaid
graph TB
    subgraph "Host System"
        HostCode["blackboxprotobuf Repository"]
        VagrantFile["Vagrantfile"]
        HostVagrant["Vagrant CLI"]
    end
    
    subgraph "Virtual Machine (Ubuntu 22.04)"
        VMCode["/home/vagrant/blackboxprotobuf<br/>Synced Code Directory"]
        SystemDeps["System Dependencies<br/>protobuf-compiler, jython, python2/3"]
        PythonEnv["Python Environment<br/>Poetry + pip"]
        LocalBin["/home/vagrant/.local/bin<br/>Local executables"]
    end
    
    subgraph "Development Tools"
        Poetry["Poetry Package Manager<br/>Python 3 environment"]
        Pip2["pip (Python 2)<br/>Legacy compatibility"]
        MyPy["MyPy Type Checker<br/>Static analysis"]
        ProtobufCompiler["protoc<br/>Protocol buffer compiler"]
    end
    
    HostVagrant --> VagrantFile
    VagrantFile --> VMCode
    HostCode --> VMCode
    
    VMCode --> SystemDeps
    SystemDeps --> PythonEnv
    PythonEnv --> LocalBin
    
    PythonEnv --> Poetry
    PythonEnv --> Pip2
    Poetry --> MyPy
    SystemDeps --> ProtobufCompiler
```

Sources: [Vagrantfile:1-28]()

## Setting Up the Development Environment

### Prerequisites

Before setting up the development environment, ensure you have Vagrant installed on your host system. The Vagrant configuration will handle all other dependencies automatically.

### Environment Setup Process

```mermaid
flowchart TD
    Start["vagrant up"] --> VMCreate["Create Ubuntu 22.04 VM"]
    VMCreate --> SyncCode["Sync code to /home/vagrant/blackboxprotobuf"]
    SyncCode --> UpdateSystem["apt-get update"]
    UpdateSystem --> InstallSystem["Install system packages<br/>protobuf-compiler, jython, python3-pip, python2"]
    InstallSystem --> SetupPython2["Setup Python 2<br/>Download and install pip2"]
    SetupPython2 --> InstallPoetry["Install Poetry for Python 3"]
    InstallPoetry --> ConfigurePoetry["Configure Poetry environment<br/>poetry env use python3"]
    ConfigurePoetry --> InstallDeps["Install Python dependencies<br/>poetry install --no-root"]
    InstallDeps --> SetupTypes["Install MyPy types<br/>poetry run mypy --install-types"]
    SetupTypes --> SetPATH["Update PATH in .bashrc<br/>Add /home/vagrant/.local/bin"]
    SetPATH --> Ready["Development Environment Ready"]
```

Sources: [Vagrantfile:11-26]()

### System Dependencies

The Vagrant environment installs several critical system-level dependencies:

| Package | Purpose | Installation Method |
|---------|---------|-------------------|
| `protobuf-compiler` | Protocol buffer compiler (`protoc`) | `apt-get install` |
| `jython` | Java-based Python for Burp Suite extensions | `apt-get install` |
| `python3-pip` | Python 3 package installer | `apt-get install` |
| `python2` | Legacy Python runtime | `apt-get install` |
| `pip` (Python 2) | Python 2 package installer | Downloaded from bootstrap.pypa.io |
| `poetry` | Modern Python dependency management | `python3 -m pip install` |
| `virtualenv` | Python 2 virtual environments | `python2 -m pip install` |

Sources: [Vagrantfile:14-18]()

### Directory Structure and Synchronization

The Vagrant configuration uses `rsync` synchronization to map the host repository to the virtual machine:

- **Host Path**: `./` (repository root)
- **VM Path**: `/home/vagrant/blackboxprotobuf`
- **Sync Type**: `rsync` (one-way, host to VM)
- **Default Sync**: Disabled ([Vagrantfile:7]())

The `rsync` approach ensures better performance compared to standard folder sharing, especially for large codebases with many files.

Sources: [Vagrantfile:7-10]()

### Python Environment Configuration

The development environment supports both Python 2 and Python 3 through different package managers:

#### Python 3 Environment (Primary)
- **Manager**: Poetry
- **Working Directory**: `/home/vagrant/blackboxprotobuf/lib`
- **Configuration**: `poetry env use python3 && poetry install --no-root`
- **Type Checking**: MyPy with automatic type installation

#### Python 2 Environment (Legacy Support)
- **Manager**: pip + virtualenv
- **Purpose**: Burp Suite extension compatibility
- **Status**: Commented out in current configuration

Sources: [Vagrantfile:22-26]()

## Development Workflow Integration

### Path Configuration

The environment automatically configures the shell environment to include local Python executables:

```bash
export PATH=/home/vagrant/.local/bin/:$PATH
```

This ensures that Poetry-installed tools and locally installed packages are available in the development session.

Sources: [Vagrantfile:12]()

### Ignored Development Files

The `.gitignore` configuration excludes development environment artifacts:

| Pattern | Purpose |
|---------|---------|
| `.vagrant` | Vagrant VM state and metadata |
| `__pycache__` | Python bytecode cache |
| `*.pyc` | Compiled Python files |
| `.hypothesis*` | Hypothesis testing framework data |
| `.vscode` | Visual Studio Code configuration |

Sources: [.gitignore:1-13]()

### Testing Environment Support

The development environment includes infrastructure for running proxy tests, with dedicated tooling for protocol buffer compilation and certificate generation:

```mermaid
graph LR
    DevEnv["Development Environment"] --> TestInfra["Test Infrastructure"]
    TestInfra --> ProxyTests["lib/tests/proxy_tests/"]
    ProxyTests --> ProtocTarget["protoc target<br/>Compile .proto files"]
    ProxyTests --> CertsTarget["certs target<br/>Generate SSL certificates"]
    
    ProtocTarget --> GRPCTools["grpc_tools.protoc<br/>Python gRPC compiler"]
    CertsTarget --> OpenSSL["openssl<br/>Certificate generation"]
```

The test infrastructure provides Makefile targets for:
- **`protoc`**: Compiles `Test.proto` files using `grpc_tools.protoc`
- **`certs`**: Generates SSL certificates for testing HTTPS/TLS scenarios

Sources: [lib/tests/proxy_tests/Makefile:1-5]()

## Alternative Development Approaches

While the Vagrant environment provides the most consistent development experience, developers can also set up local environments by following the dependency installation steps from the Vagrantfile manually. This requires:

1. Installing system dependencies (protobuf-compiler, Python versions)
2. Setting up Poetry for Python 3 development
3. Configuring the appropriate Python paths
4. Installing project dependencies using Poetry

The Vagrant approach is recommended for consistent behavior across different host operating systems and to avoid conflicts with existing Python installations.

Sources: [Vagrantfile:11-26]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [lib/Makefile](lib/Makefile)
- [lib/tests/py_test/test_varint.py](lib/tests/py_test/test_varint.py)

</details>



This document covers the automated continuous integration, continuous deployment, and release process for the blackboxprotobuf project. It explains how code changes are automatically tested and how releases are published to PyPI through GitHub Actions workflows.

For information about the testing infrastructure itself, see [Testing Infrastructure](#5.1). For details about the build system and development tools, see [Build System and Tools](#5.2).

## Overview

The blackboxprotobuf project uses GitHub Actions for automated CI/CD, with Poetry for package management and publishing. The release process is triggered by creating GitHub releases, which automatically builds and publishes the package to PyPI using trusted publishing.

**GitHub Actions CI/CD Pipeline**

```mermaid
graph TB
    subgraph "Trigger Events"
        ReleaseCreate["GitHub Release Created"]
        ManualTrigger["Manual Workflow Dispatch"]
    end
    
    subgraph "Build Job (release-build)"
        Checkout["actions/checkout@v4"]
        SetupPython["actions/setup-python@v5<br/>Python 3.x"]
        InstallPoetry["pip install poetry"]
        BuildDist["poetry build<br/>in lib/ directory"]
        UploadArtifact["Upload release-dists<br/>from lib/dist/"]
    end
    
    subgraph "Publish Job (pypi-publish)"
        DownloadArtifact["Download release-dists<br/>to lib/dist/"]
        PublishPyPI["pypa/gh-action-pypi-publish@release/v1<br/>packages-dir: lib/dist/"]
    end
    
    subgraph "PyPI Environment"
        PyPIRepo["PyPI Repository<br/>https://pypi.org/project/bbpb/"]
        TrustedPublishing["Trusted Publishing<br/>id-token: write"]
    end
    
    ReleaseCreate --> Checkout
    Checkout --> SetupPython
    SetupPython --> InstallPoetry
    InstallPoetry --> BuildDist
    BuildDist --> UploadArtifact
    
    UploadArtifact --> DownloadArtifact
    DownloadArtifact --> PublishPyPI
    PublishPyPI --> PyPIRepo
    TrustedPublishing --> PublishPyPI
```

*Sources: [.github/workflows/python-publish.yml:1-66]()*

The CI/CD pipeline consists of two main jobs that run sequentially when a GitHub release is published. The `release-build` job handles package building, while `pypi-publish` manages the actual publishing to PyPI.

## GitHub Actions Workflow Configuration

The main workflow is defined in `python-publish.yml` and is triggered specifically on release publication events:

**Workflow Triggers and Permissions**

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Trigger Event | `release: types: [published]` | Activates on GitHub release creation |
| Base Permissions | `contents: read` | Minimal read access for repository content |
| Publish Permissions | `id-token: write` | Required for PyPI trusted publishing |
| Environment | `pypi` | Protected environment for production publishing |

*Sources: [.github/workflows/python-publish.yml:11-53]()*

**Build Job Implementation**

The `release-build` job runs on Ubuntu and performs the following steps:

```mermaid
graph LR
    subgraph "Build Environment Setup"
        checkout["actions/checkout@v4"]
        python_setup["actions/setup-python@v5<br/>python-version: '3.x'"]
    end
    
    subgraph "Package Building"
        install_poetry["python -m pip install poetry"]
        build_package["cd lib && poetry build"]
    end
    
    subgraph "Artifact Management"
        upload_dist["actions/upload-artifact@v4<br/>name: release-dists<br/>path: lib/dist/"]
    end
    
    checkout --> python_setup
    python_setup --> install_poetry
    install_poetry --> build_package
    build_package --> upload_dist
```

*Sources: [.github/workflows/python-publish.yml:19-40]()*

The build process specifically targets the `lib/` directory where the main Python package is located, using Poetry to create both source distributions and wheels.

## PyPI Publishing Process

The `pypi-publish` job handles secure publishing using GitHub's trusted publishing feature, eliminating the need for API tokens:

**Publishing Job Configuration**

```mermaid
graph TB
    subgraph "Job Dependencies"
        BuildJob["release-build job completion"]
        ArtifactDownload["actions/download-artifact@v4<br/>name: release-dists<br/>path: lib/dist/"]
    end
    
    subgraph "PyPI Publishing"
        PublishAction["pypa/gh-action-pypi-publish@release/v1"]
        PackagesDir["packages-dir: lib/dist/"]
        TrustedAuth["Trusted Publishing Authentication<br/>id-token: write permission"]
    end
    
    subgraph "Target Environment"
        PyPIEnv["environment: pypi"]
        PyPIURL["https://pypi.org/project/bbpb/"]
    end
    
    BuildJob --> ArtifactDownload
    ArtifactDownload --> PublishAction
    PublishAction --> PackagesDir
    TrustedAuth --> PublishAction
    PyPIEnv --> PublishAction
    PublishAction --> PyPIURL
```

*Sources: [.github/workflows/python-publish.yml:41-66]()*

The workflow uses GitHub's OIDC token to authenticate with PyPI, which provides enhanced security compared to traditional API tokens.

## Build System Integration

The Makefile provides additional build and testing commands that complement the CI/CD pipeline:

**Makefile Build Targets**

| Target | Purpose | Command Sequence |
|--------|---------|------------------|
| `all` | Complete testing suite | `check test_py2 test_py3` |
| `test_py3` | Python 3 testing | `poetry env use python3`, `poetry run python -m pytest` |
| `test_py2` | Python 2 testing | Virtualenv setup, pip install, pytest |
| `check` | Type checking | `poetry run mypy --strict blackboxprotobuf/` |
| `format` | Code formatting | `poetry run black .` |
| `prepublish` | Build preparation | `poetry build`, repository configuration |

*Sources: [lib/Makefile:1-23]()*

**Local Development and Testing Flow**

```mermaid
graph LR
    subgraph "Development Workflow"
        CodeChanges["Code Changes"]
        LocalTest["make test_py3"]
        TypeCheck["make check"]
        Formatting["make format"]
    end
    
    subgraph "Pre-Release Process"
        PrepPublish["make prepublish"]
        PoetryBuild["poetry build"]
        TestPyPI["poetry publish -r test-pypi"]
    end
    
    subgraph "Release Process"
        GitHubRelease["Create GitHub Release"]
        AutoPublish["Automated CI/CD Pipeline"]
        PyPIPublish["Published to PyPI"]
    end
    
    CodeChanges --> LocalTest
    LocalTest --> TypeCheck
    TypeCheck --> Formatting
    Formatting --> PrepPublish
    PrepPublish --> PoetryBuild
    PoetryBuild --> TestPyPI
    TestPyPI --> GitHubRelease
    GitHubRelease --> AutoPublish
    AutoPublish --> PyPIPublish
```

*Sources: [lib/Makefile:16-22]()*

The `prepublish` target includes commented configuration for both test PyPI and production PyPI publishing, allowing for manual testing before automated releases.

## Testing Integration

The CI/CD process relies on the comprehensive testing infrastructure to ensure code quality:

**Testing Framework Integration**

```mermaid
graph TB
    subgraph "Test Execution Environment"
        Python2Tests["Python 2.7 Tests<br/>Virtualenv isolation"]
        Python3Tests["Python 3.x Tests<br/>Poetry environment"]
        MyPyCheck["Static Type Checking<br/>mypy --strict"]
    end
    
    subgraph "Test Types"
        PropertyBased["Property-based Testing<br/>hypothesis framework"]
        UnitTests["Unit Tests<br/>pytest framework"]
        IntegrationTests["Integration Tests<br/>Cross-component validation"]
    end
    
    subgraph "Code Quality"
        BlackFormatting["Code Formatting<br/>black formatter"]
        TypeAnnotations["Type Annotations<br/>Strict mypy checking"]
    end
    
    Python2Tests --> PropertyBased
    Python3Tests --> PropertyBased
    Python3Tests --> UnitTests
    Python3Tests --> IntegrationTests
    MyPyCheck --> TypeAnnotations
    BlackFormatting --> CodeQuality
    TypeAnnotations --> CodeQuality
```

*Sources: [lib/Makefile:7-15](), [lib/tests/py_test/test_varint.py:21-24]()*

The testing framework uses Hypothesis for property-based testing, which generates comprehensive test cases automatically. This is particularly important for a library that handles arbitrary binary protobuf data.

## Release Workflow

The complete release process follows these steps:

**End-to-End Release Process**

1. **Development Phase**
   - Local development with `make test_py3` and `make check`
   - Code formatting with `make format`
   - Optional testing with `make prepublish` and test PyPI

2. **Release Preparation**
   - Update version numbers in `pyproject.toml`
   - Create comprehensive release notes
   - Ensure all tests pass locally

3. **GitHub Release Creation**
   - Create a new release through GitHub interface
   - Tag with semantic version (e.g., `v1.2.3`)
   - Include detailed changelog

4. **Automated Publishing**
   - GitHub Actions workflow triggers automatically
   - Package builds in isolated environment
   - Publishes to PyPI with trusted publishing
   - Updates package URL: `https://pypi.org/project/bbpb/${{ github.event.release.name }}`

*Sources: [.github/workflows/python-publish.yml:53](), [lib/Makefile:16-22]()*

## Security and Permissions

The CI/CD pipeline implements several security best practices:

**Security Configuration**

| Security Feature | Implementation | Purpose |
|------------------|----------------|---------|
| Trusted Publishing | `id-token: write` permission | Eliminates need for API tokens |
| Environment Protection | `environment: pypi` | Requires approval for production deployments |
| Minimal Permissions | `contents: read` base | Principle of least privilege |
| Artifact Isolation | Separate build/publish jobs | Reduces attack surface |

*Sources: [.github/workflows/python-publish.yml:15-17](), [.github/workflows/python-publish.yml:46-53]()*

The use of GitHub's trusted publishing feature provides enhanced security by using short-lived OIDC tokens instead of long-lived API keys that could be compromised.
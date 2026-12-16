<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/blackboxprotobuf · page 2 Core Library · fetched 2026-11-16 -->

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


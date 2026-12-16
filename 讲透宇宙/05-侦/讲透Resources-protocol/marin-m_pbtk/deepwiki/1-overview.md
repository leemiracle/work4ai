<!-- source: DeepWiki mcp.deepwiki.com · repo marin-m/pbtk · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of **pbtk** (Protocol Buffer Toolkit), a reverse engineering system designed to extract, analyze, and test protobuf-based applications across multiple platforms. This page covers the system architecture, core workflow, and plugin framework that enables pbtk to handle diverse protobuf implementations from Java/Android applications to web services and native binaries.

For detailed usage instructions, see [User Guide](#2). For specific extraction techniques, see [Extraction Methods](#3). For information about communication protocols and transport systems, see [Communication Protocols](#4).

## System Purpose and Capabilities

pbtk serves as a unified toolkit for reverse engineering applications that use Google's Protocol Buffer serialization format. The system provides two primary capabilities:

1. **Structure Extraction**: Automatically extracts protobuf message definitions from compiled applications and converts them back into readable `.proto` files
2. **Interactive Testing**: Provides a graphical interface for editing, replaying, and fuzzing protobuf data sent to network endpoints

The toolkit supports multiple protobuf implementations including Java runtimes (base, Lite, Nano, Micro, J2ME), C++ binaries with embedded metadata, and web applications using JsProtoUrl runtime.

**Sources: [README.md:3-12]()**

## System Architecture

The following diagram illustrates pbtk's layered architecture, showing how code entities interact across the system:

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "User Interface"
        GUI["gui.py<br/>Main Application"]
        CLI["Command Line<br/>Direct extractor execution"]
    end
    
    subgraph "Extraction Layer"
        JAR_EXT["jar_extract.py<br/>@register_extractor"]
        WEB_EXT["web_extract.py<br/>@register_extractor"] 
        BIN_EXT["from_binary.py<br/>@register_extractor"]
    end
    
    subgraph "Processing Infrastructure"
        JAVA_WRAP["java_wrapper.py<br/>JAD integration"]
        PBURL_DEC["pburl_decoder.py<br/>Google Maps URLs"]
        NEST_MSG["nest_messages.py<br/>Proto organization"]
    end
    
    subgraph "Communication Layer"
        TRANSPORTS["transports.py<br/>@register_transport classes"]
        RAW_POST["RawPOST transport"]
        BASE64_GET["Base64GET transport"]
        GMAPS_PRIV["GMapsAPIPrivate transport"]
        GMAPS_PUB["GMapsAPIPublic transport"]
    end
    
    subgraph "Core Infrastructure"
        COMMON["utils/common.py<br/>Plugin registry & protoc"]
        FUZZER["views/fuzzer.py<br/>Interactive editor"]
    end
    
    subgraph "Data Storage"
        PROTOS["~/.pbtk/protos/<br/>.proto files"]
        ENDPOINTS["~/.pbtk/endpoints/<br/>JSON configs"]
    end
    
    GUI --> JAR_EXT
    GUI --> WEB_EXT
    GUI --> BIN_EXT
    GUI --> FUZZER
    CLI --> JAR_EXT
    CLI --> WEB_EXT
    CLI --> BIN_EXT
    
    JAR_EXT --> JAVA_WRAP
    WEB_EXT --> PBURL_DEC
    JAR_EXT --> PROTOS
    WEB_EXT --> PROTOS
    BIN_EXT --> PROTOS
    
    JAVA_WRAP --> NEST_MSG
    NEST_MSG --> PROTOS
    
    FUZZER --> TRANSPORTS
    TRANSPORTS --> RAW_POST
    TRANSPORTS --> BASE64_GET
    TRANSPORTS --> GMAPS_PRIV
    TRANSPORTS --> GMAPS_PUB
    
    COMMON --> GUI
    COMMON --> JAR_EXT
    COMMON --> WEB_EXT
    COMMON --> BIN_EXT
    COMMON --> TRANSPORTS
    
    PROTOS --> ENDPOINTS
    TRANSPORTS --> ENDPOINTS
```

**Sources: [README.md:119-167]()**

## Core Three-Step Workflow

pbtk follows a standardized three-step process that guides users from initial file analysis to active API testing:

### Workflow Sequence

```mermaid
sequenceDiagram
    participant User
    participant "gui.py" as GUI
    participant "extractors" as Extractors
    participant "~/.pbtk/" as Storage
    participant "transports.py" as Transport
    participant "API Endpoint" as Target
    
    Note over User,Target: Step 1: Extract .proto structures
    User->>GUI: "Drop APK/URL/Binary file"
    GUI->>Extractors: "execute @register_extractor"
    Extractors->>Extractors: "yield proto_name, proto_contents"
    Extractors->>Storage: "save to ~/.pbtk/protos/"
    Storage-->>GUI: "display extracted files"
    
    Note over User,Target: Step 2: Define endpoints  
    User->>GUI: "select .proto + configure transport"
    GUI->>Storage: "load protobuf message classes"
    User->>GUI: "configure URL + sample data"
    GUI->>Storage: "save to ~/.pbtk/endpoints/"
    
    Note over User,Target: Step 3: Fuzz and test
    User->>GUI: "launch fuzzer view"
    GUI->>Storage: "load endpoint config + proto"
    GUI->>GUI: "populate interactive tree"
    User->>GUI: "edit protobuf fields"
    GUI->>Transport: "@register_transport.perform_request()"
    Transport->>Target: "HTTP request with serialized data"
    Target-->>Transport: "response"
    Transport-->>GUI: "display results"
```

**Sources: [README.md:55-89]()**

## Plugin Architecture

pbtk implements a decorator-based plugin system that allows extensible support for different protobuf implementations and transport mechanisms:

### Plugin Registration System

```mermaid
graph LR
    subgraph "Extractor Plugins"
        JAR["jar_extract.py<br/>@register_extractor(name='jar')"]
        WEB["web_extract.py<br/>@register_extractor(name='web')"] 
        BIN["from_binary.py<br/>@register_extractor(name='binary')"]
    end
    
    subgraph "Transport Plugins"
        RAW["RawPOST<br/>@register_transport(name='raw')"]
        B64["Base64GET<br/>@register_transport(name='base64')"]
        PBURL["GMapsAPIPrivate<br/>@register_transport(name='pburl')"]
        PBURL_PUB["GMapsAPIPublic<br/>@register_transport(name='pburl_public')"]
    end
    
    subgraph "Registry System"
        REGISTRY["utils/common.py<br/>extractors = OrderedDict()<br/>transports = OrderedDict()"]
        PROTOC["protoc integration<br/>compile_proto() function"]
    end
    
    JAR --> REGISTRY
    WEB --> REGISTRY  
    BIN --> REGISTRY
    RAW --> REGISTRY
    B64 --> REGISTRY
    PBURL --> REGISTRY
    PBURL_PUB --> REGISTRY
    
    REGISTRY --> PROTOC
```

The plugin system uses two key decorators:

| Decorator | Purpose | Location | Key Parameters |
|-----------|---------|----------|----------------|
| `@register_extractor` | Register protobuf extraction methods | `extractors/*.py` | `name`, `desc`, `depends` |
| `@register_transport` | Register HTTP transport protocols | `utils/transports.py` | `name`, `desc`, `ui_data_form` |

**Sources: [README.md:119-167]()**

## Data Storage Organization

pbtk maintains a structured file system for storing extracted protobuf definitions and endpoint configurations:

### Storage Structure

| Directory | Content | Format |
|-----------|---------|--------|
| `~/.pbtk/protos/` | Extracted `.proto` files | Plain text protobuf definitions |
| `~/.pbtk/endpoints/` | HTTP endpoint configurations | JSON objects with request/response data |

### Endpoint Storage Format

The system stores endpoint configurations as JSON arrays containing request/response pairs:

```json
[{
    "request": {
        "transport": "pburl",
        "proto": "www.google.com/VectorTown.proto", 
        "url": "https://www.google.com/VectorTown",
        "pb_param": "pb",
        "samples": [{"pb": "!....", "hl": "fr"}]
    },
    "response": {"format": "other"}
}]
```

**Sources: [README.md:91-115]()**

## External Tool Integration

pbtk integrates with several external tools to support its multi-platform analysis capabilities:

### Tool Dependencies

```mermaid
graph TB
    subgraph "pbtk Core"
        CORE["pbtk system"]
    end
    
    subgraph "Java Tools"  
        JAD["JAD decompiler<br/>java_wrapper.py integration"]
        DEX2JAR["dex2jar<br/>DEX to JAR conversion"]
        PROTOC["protoc compiler<br/>utils/common.py"]
    end
    
    subgraph "Browser Tools"
        CHROME["Chrome/Chromium<br/>web_extract.py automation"]
        DEVTOOLS["Chrome DevTools Protocol<br/>WebSocket communication"]
    end
    
    subgraph "Runtime Dependencies"
        PYTHON["Python 3 + PyQt5<br/>GUI framework"]
        JAVA_RT["Java Runtime<br/>JAR execution"]
    end
    
    CORE --> JAD
    CORE --> DEX2JAR  
    CORE --> PROTOC
    CORE --> CHROME
    CORE --> DEVTOOLS
    CORE --> PYTHON
    CORE --> JAVA_RT
```

**Sources: [README.md:16-41]()**

## Platform Support Matrix

pbtk supports protobuf extraction across multiple platforms and implementation types:

| Platform | Implementation | Extractor | Key Features |
|----------|---------------|-----------|-------------|
| Java/Android | Base, Lite, Nano, Micro, J2ME | `jar_extract.py` | Proguard support, bytecode analysis |
| Web Applications | JsProtoUrl runtime | `web_extract.py` | Chrome automation, URL decoding |
| Native Binaries | C++ embedded metadata | `from_binary.py` | FileDescriptorProto extraction |

**Sources: [README.md:7-10]()**

---


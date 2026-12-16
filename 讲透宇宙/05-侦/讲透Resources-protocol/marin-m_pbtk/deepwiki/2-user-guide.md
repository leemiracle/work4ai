<!-- source: DeepWiki mcp.deepwiki.com · repo marin-m/pbtk · page 2 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gui.py](gui.py)

</details>



This document provides a comprehensive guide for using pbtk (Protocol Buffer Toolkit) to reverse engineer and test protobuf-based applications. It covers the three-step workflow from extracting .proto structures to fuzzing live endpoints through the GUI interface.

For technical details about the internal architecture and plugin system, see [Architecture and Development](#5). For specific extraction methods from different platforms, see [Extraction Methods](#3).

## Overview

pbtk follows a structured three-step workflow implemented in the main `PBTKGUI` class:

```mermaid
graph TB
    subgraph "Step 1: Extract"
        WELCOME["welcome.ui<br/>Main entry point"]
        EXTRACTORS["choose_extractor.ui<br/>Select extraction method"]
        EXTRACT_WORK["Worker thread<br/>Background extraction"]
    end
    
    subgraph "Step 2: Define"
        PROTOS["choose_proto.ui<br/>Select .proto files"]
        ENDPOINT["create_endpoint.ui<br/>Configure endpoint"]
        TRANSPORTS["Transport selection<br/>HTTP methods"]
    end
    
    subgraph "Step 3: Test"
        ENDPOINTS["choose_endpoint.ui<br/>Select endpoint"]
        FUZZER["fuzzer.ui<br/>Interactive testing"]
        RESULTS["WebView frame<br/>Response display"]
    end
    
    WELCOME --> EXTRACTORS
    EXTRACTORS --> EXTRACT_WORK
    EXTRACT_WORK --> WELCOME
    
    WELCOME --> PROTOS
    PROTOS --> ENDPOINT
    ENDPOINT --> TRANSPORTS
    TRANSPORTS --> WELCOME
    
    WELCOME --> ENDPOINTS
    ENDPOINTS --> FUZZER
    FUZZER --> RESULTS
```

**GUI Workflow Steps**
1. **Extract**: Use extractors to generate .proto files from applications
2. **Define**: Link .proto files to HTTP endpoints with transport configuration  
3. **Test**: Interactively modify protobuf messages and observe responses

Sources: [gui.py:31-87](), [README.md:55-89]()

## Step 1: Extracting Proto Structures

The extraction process begins when users click the "Step 1" button in the welcome screen, triggering `load_extractors()`.

```mermaid
sequenceDiagram
    participant User
    participant GUI as "PBTKGUI.load_extractors()"
    participant Chooser as "choose_extractor.ui"
    participant Worker as "Worker thread"
    participant Extractor as "Extractor plugins"
    participant Storage as "~/.pbtk/protos/"
    
    User->>GUI: "Click Step 1 button"
    GUI->>Chooser: "Display available extractors"
    Note over Chooser: "jar_extract, web_extract, from_binary"
    User->>Chooser: "Select extractor + input files"
    Chooser->>GUI: "prompt_extractor(item)"
    GUI->>Worker: "Start background extraction"
    Worker->>Extractor: "Run extractor['func'](input_)"
    Extractor->>Storage: "Save .proto files"
    Worker->>GUI: "Signal completion"
    GUI->>User: "Show extraction results"
```

### Available Extractors

| Extractor | Description | Input Types |
|-----------|-------------|-------------|
| `jar_extract` | Java/Android bytecode analysis | `.jar`, `.apk`, `.dex` files |
| `web_extract` | Chrome automation for web apps | URLs |
| `from_binary` | Embedded metadata extraction | Binary files (`.dll`, `.so`) |

Each extractor is registered using the `@register_extractor` decorator and stored in the `extractors` OrderedDict. The GUI loads these dynamically in `load_extractors()`.

### Extraction Process

The `Worker` class handles extraction in a background thread to prevent UI blocking:

```mermaid
graph LR
    INPUT["Input files/URLs"]
    WORKER["Worker.run()"]
    EXTRACTOR["extractor['func']()"]
    GENERATOR["Yield .proto content"]
    SAVE["extractor_save()"]
    STORAGE["~/.pbtk/protos/"]
    
    INPUT --> WORKER
    WORKER --> EXTRACTOR
    EXTRACTOR --> GENERATOR
    GENERATOR --> SAVE
    SAVE --> STORAGE
```

Progress updates are sent via `_progress` yield statements from extractors, handled by `extraction_progress()`.

Sources: [gui.py:93-155](), [utils/common.py](), [extractors/]()

## Step 2: Defining Endpoints

After extraction, users configure HTTP endpoints by linking .proto files with network destinations and transport methods.

```mermaid
graph TB
    subgraph "Proto Selection"
        PROTOFS["QFileSystemModel<br/>~/.pbtk/protos/"]
        PROTOTREE["choose_proto.ui<br/>File tree display"]
        PROTOMSG["load_proto_msgs()<br/>Message enumeration"]
    end
    
    subgraph "Endpoint Configuration"
        CREATEEP["create_endpoint.ui<br/>Form interface"]
        PBCOMBO["pbRequestCombo<br/>Message selection"]
        TRANSPORT["Transport selection<br/>HTTP methods"]
        SAMPLES["Sample data input<br/>Test payloads"]
    end
    
    subgraph "Storage"
        ENDPOINT_JSON["~/.pbtk/endpoints/<br/>JSON configuration"]
        INSERT["insert_endpoint()<br/>Save configuration"]
    end
    
    PROTOFS --> PROTOTREE
    PROTOTREE --> PROTOMSG
    PROTOMSG --> PBCOMBO
    
    PBCOMBO --> CREATEEP
    CREATEEP --> TRANSPORT
    TRANSPORT --> SAMPLES
    SAMPLES --> INSERT
    INSERT --> ENDPOINT_JSON
```

### Transport Configuration

The `pick_transport()` method configures the UI based on the selected transport type:

| Transport Type | UI Configuration | Data Format |
|----------------|------------------|-------------|
| Raw POST | Hide pb_param field | Binary protobuf |
| Base64 GET | Show pb_param field | URL parameter |
| Google Maps Private | Show pb_param field | `!` separator format |
| Google Maps Public | Show pb_param field | `&` separator + token |

### Endpoint JSON Structure

Endpoints are stored as JSON files in `~/.pbtk/endpoints/` with this structure:
```json
{
  "request": {
    "transport": "transport_name",
    "proto_path": "relative/path/to/file.proto",
    "proto_msg": "MessageName",
    "url": "https://example.com/api",
    "pb_param": "pb",
    "samples": ["sample_data"]
  },
  "response": {
    "format": "raw_pb",
    "proto_path": "response/proto/path.proto",
    "proto_msg": "ResponseMessage"
  }
}
```

Sources: [gui.py:163-271](), [utils/common.py:insert_endpoint]()

## Step 3: Fuzzing and Testing

The fuzzer provides an interactive interface for modifying protobuf messages and testing API endpoints in real-time.

```mermaid
graph TB
    subgraph "Fuzzer Interface"
        CHOOSER["choose_endpoint.ui<br/>Endpoint selection"]
        FUZZER["fuzzer.ui<br/>Main testing interface"]
        PBTREE["pbTree<br/>Protobuf field editor"]
        GETTREE["getTree<br/>Transport parameter editor"]
    end
    
    subgraph "Message Processing"
        PROTOBUF["ProtobufItem<br/>Tree widget items"]
        TRANSPORT["Transport.load_sample()<br/>Sample deserialization"]
        SERIALIZE["pb_request.SerializeToString()<br/>Message serialization"]
    end
    
    subgraph "Network Communication"
        REQUEST["transport.perform_request()<br/>HTTP request"]
        RESPONSE["Response processing<br/>Content analysis"]
        WEBVIEW["WebView frame<br/>Response display"]
    end
    
    CHOOSER --> FUZZER
    FUZZER --> PBTREE
    FUZZER --> GETTREE
    
    PBTREE --> PROTOBUF
    GETTREE --> TRANSPORT
    
    PROTOBUF --> SERIALIZE
    TRANSPORT --> SERIALIZE
    SERIALIZE --> REQUEST
    REQUEST --> RESPONSE
    RESPONSE --> WEBVIEW
```

### Interactive Field Editing

The fuzzer uses custom `ProtobufItem` widgets that inherit from `QTreeWidgetItem`:

- Mouse wheel scrolling on integer fields increments/decrements values
- Checkboxes control field presence in optional fields
- Repeated fields show "+" suffix and support duplication
- Enum fields display available values on hover

### Real-time Testing Flow

1. **Load Endpoint**: `launch_fuzzer()` loads the selected endpoint configuration
2. **Parse Message**: `parse_fields()` recursively builds the protobuf tree view
3. **Edit Fields**: User modifies values through interactive widgets
4. **Send Request**: `update_fuzzer()` serializes and sends the modified message
5. **Display Response**: Response content, headers, and metadata are shown

### Response Analysis

The fuzzer displays comprehensive response information:
- Content-Type and response size
- CRC32 checksum for change detection  
- Full URL after redirects
- Raw response content in WebView frame
- Structured protobuf parsing if response format is configured

Sources: [gui.py:300-430](), [views/fuzzer.py]()

## Data Storage Organization

pbtk maintains a structured data directory at `~/.pbtk/` (or `%APPDATA%\pbtk` on Windows):

```mermaid
graph TB
    subgraph "~/.pbtk/ Directory Structure"
        ROOT["~/.pbtk/"]
        PROTOS["protos/<br/>Extracted .proto files"]
        ENDPOINTS["endpoints/<br/>JSON endpoint configs"]
    end
    
    subgraph "Proto Organization"
        APPDIR["protos/app_name/<br/>Per-application folders"]
        PROTOFILES["*.proto files<br/>Message definitions"]
        NESTED["Nested directory structure<br/>Mirrors package hierarchy"]
    end
    
    subgraph "Endpoint Storage"
        HOSTFILES["endpoints/hostname.json<br/>Per-host configuration"]
        EPARRAY["JSON array<br/>Multiple endpoints per host"]
        REQRESP["Request/Response pairs<br/>Complete endpoint definition"]
    end
    
    ROOT --> PROTOS
    ROOT --> ENDPOINTS
    
    PROTOS --> APPDIR
    APPDIR --> PROTOFILES
    PROTOFILES --> NESTED
    
    ENDPOINTS --> HOSTFILES
    HOSTFILES --> EPARRAY
    EPARRAY --> REQRESP
```

### File Management

Users can directly manipulate files in the storage directories:
- Edit .proto files with any text editor
- Rename or move proto directories  
- Manually modify endpoint JSON configurations
- Delete unused endpoints or proto collections

The GUI automatically detects changes and updates its interface accordingly.

Sources: [README.md:91-116](), [gui.py:83-84](), [utils/common.py:BASE_PATH]()

---


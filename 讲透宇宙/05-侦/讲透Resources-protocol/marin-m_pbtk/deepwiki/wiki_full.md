# Page: Overview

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

# Page: User Guide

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

# Page: GUI Workflow

# GUI Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui.py](gui.py)

</details>



This document describes the three-step graphical user interface workflow that forms the core user experience of pbtk. The GUI provides an integrated environment for extracting protobuf definitions, configuring API endpoints, and testing those endpoints interactively.

For detailed information about the fuzzing interface specifically, see [Fuzzing and Testing](#2.2). For technical details about the extraction methods used, see [Extraction Methods](#3).

## Overview

The pbtk GUI implements a sequential three-step workflow executed through the `PBTKGUI` class:

1. **Extract .proto structures** - Extract protobuf definitions from applications using various extraction methods
2. **Define endpoints** - Link extracted .proto files to HTTP endpoints with transport configurations  
3. **Fuzz and test** - Interactively modify protobuf messages and test API endpoints

## Workflow State Management

The GUI manages workflow state through a series of PyQt5 UI views loaded from `.ui` files. Each step corresponds to specific UI components and their associated signal handlers.

```mermaid
graph TD
    Welcome["welcome.ui<br/>Main entry point"] --> Step1["choose_extractor.ui<br/>Extraction method selection"]
    Welcome --> Step2["choose_proto.ui<br/>Proto file browser"]  
    Welcome --> Step3["choose_endpoint.ui<br/>Endpoint selection"]
    
    Step1 --> Progress["QProgressDialog<br/>Extraction progress"]
    Progress --> Welcome
    
    Step2 --> CreateEndpoint["create_endpoint.ui<br/>Endpoint configuration"]
    CreateEndpoint --> Step2
    CreateEndpoint --> Welcome
    
    Step3 --> Fuzzer["fuzzer.ui<br/>Interactive testing interface"]
    Fuzzer --> Step3
    
    style Welcome fill:#f9f9f9
    style Fuzzer fill:#f9f9f9
```

**Sources:** [gui.py:38-43](), [gui.py:435-444]()

## Step 1: Extract Proto Structures

The extraction step allows users to select from registered extractors and process input files or URLs to extract protobuf definitions.

### Extractor Selection Process

```mermaid
sequenceDiagram
    participant User
    participant PBTKGUI as "PBTKGUI"
    participant ChooseExtractor as "choose_extractor"
    participant Worker as "Worker Thread"
    participant ExtractorFunc as "extractor['func']"
    
    User->>PBTKGUI: Click Step 1 button
    PBTKGUI->>PBTKGUI: load_extractors()
    PBTKGUI->>ChooseExtractor: Populate extractor list from registry
    User->>ChooseExtractor: Select extractor
    PBTKGUI->>PBTKGUI: prompt_extractor()
    PBTKGUI->>User: File dialog or URL input
    User->>PBTKGUI: Provide input files/URLs
    PBTKGUI->>Worker: Start background extraction
    Worker->>ExtractorFunc: Process each input
    ExtractorFunc-->>Worker: Progress updates and results
    Worker-->>PBTKGUI: Extraction complete
    PBTKGUI->>PBTKGUI: extractor_save() results
    PBTKGUI->>User: Success/failure message
```

**Sources:** [gui.py:93-155](), [gui.py:449-468]()

### Key Implementation Details

The `load_extractors()` method populates the extractor selection list from the global `extractors` registry:

- Extracts metadata including description and dependencies
- Creates `QListWidgetItem` objects with extractor names as `Qt.UserRole` data
- Calls `assert_installed()` to verify dependencies before extraction

The `Worker` class provides background execution to prevent UI blocking during extraction operations. Progress updates are emitted through Qt signals and displayed in a `QProgressDialog`.

**Sources:** [gui.py:93-100](), [gui.py:102-126](), [gui.py:449-468]()

## Step 2: Define Endpoints  

The endpoint definition step links extracted .proto files to HTTP endpoints with transport configurations and sample data.

### Proto File Selection and Message Loading

```mermaid
graph LR
    ProtoFS["QFileSystemModel<br/>~/.pbtk/protos/"] --> ChooseProto["choose_proto.ui<br/>File tree browser"]
    ChooseProto --> NewEndpoint["new_endpoint()<br/>Load proto messages"]
    NewEndpoint --> CreateEndpoint["create_endpoint.ui<br/>Configuration form"]
    
    CreateEndpoint --> RequestCombo["pbRequestCombo<br/>Request message selection"]
    CreateEndpoint --> RespCombo["pbRespCombo<br/>Response message selection"] 
    CreateEndpoint --> TransportList["transports<br/>Transport method list"]
    CreateEndpoint --> SampleData["sampleData<br/>Test data input"]
```

**Sources:** [gui.py:49-58](), [gui.py:163-204]()

### Transport Configuration

The `pick_transport()` method configures the UI based on the selected transport method:

- Shows/hides the protobuf parameter form based on transport metadata
- Updates sample data label with transport-specific format description
- Stores transport UI data form requirements in `has_pb_param`

**Sources:** [gui.py:206-214]()

### Endpoint Persistence

The `write_endpoint()` method validates and saves endpoint configurations:

| Field | Validation | Storage Format |
|-------|------------|----------------|
| `request_pb` | Must be selected | `proto_path` and `proto_msg` |
| `url` | Must have valid netloc | Full URL string |
| `transport` | Must be selected | Transport name from registry |
| `pb_param` | Required if transport needs it | Parameter key string |
| `sample_data` | Validated by transport | Serialized by transport |

**Sources:** [gui.py:221-270]()

## Step 3: Fuzz and Test Endpoints

The fuzzing step provides an interactive interface for modifying protobuf messages and testing API endpoints in real-time.

### Endpoint Loading and Fuzzer Initialization

```mermaid
graph TD
    LoadEndpoints["load_endpoints()<br/>Scan ~/.pbtk/endpoints/"] --> EndpointTree["Hierarchical endpoint display"]
    EndpointTree --> LaunchFuzzer["launch_fuzzer()<br/>Initialize fuzzer interface"]
    
    LaunchFuzzer --> LoadProtoMsgs["load_proto_msgs()<br/>Load message classes"]
    LaunchFuzzer --> InitTransport["Initialize transport object"]
    LaunchFuzzer --> ParseFields["parse_fields()<br/>Build protobuf tree"]
    LaunchFuzzer --> LoadSample["transport.load_sample()"]
    
    ParseFields --> ProtobufTree["ProtobufItem tree view"]
    LoadSample --> GetTree["ProtocolDataItem tree view"]
    
    style LaunchFuzzer fill:#f9f9f9
    style ProtobufTree fill:#e8f5e8
    style GetTree fill:#e8f5e8
```

**Sources:** [gui.py:276-363](), [gui.py:300-363]()

### Protobuf Tree View Construction

The `parse_fields()` method recursively builds an interactive tree representation of protobuf messages:

- Creates `ProtobufItem` objects for each field descriptor
- Handles repeated fields with indexing support
- Stores field items in `ds_items` dictionary keyed by descriptor ID
- Supports nested message expansion and editing

The tree view enables direct field modification through `ProtobufItem.edit()` and checkbox-based field inclusion control.

**Sources:** [gui.py:373-396](), [gui.py:336-338]()

### Request Execution and Response Handling

The `update_fuzzer()` method orchestrates the request/response cycle:

1. Calls `transport.perform_request()` with current protobuf message and GET parameters
2. Extracts response metadata (content type, length, CRC32, URL)
3. Updates the fuzzer UI with response data
4. Handles protobuf response parsing if configured

**Sources:** [gui.py:398-406]()

## Data Flow Integration

The GUI workflow creates a complete data pipeline from extraction to testing:

```mermaid
graph TD
    InputFiles["Input Files<br/>APK, JAR, URLs, Binaries"] --> Extractors["Registered Extractors<br/>extractors registry"]
    Extractors --> ProtoFiles["~/.pbtk/protos/<br/>.proto files"]
    
    ProtoFiles --> ProtoMsgs["load_proto_msgs()<br/>Compiled message classes"]
    ProtoMsgs --> EndpointConfig["~/.pbtk/endpoints/<br/>JSON configurations"]
    
    EndpointConfig --> FuzzerState["Fuzzer State<br/>pb_request, transport, get_params"]
    FuzzerState --> HTTPRequest["HTTP Request<br/>transport.perform_request()"]
    HTTPRequest --> ResponseData["Response Analysis<br/>Raw data + protobuf parsing"]
    
    style ProtoFiles fill:#fff3e0
    style EndpointConfig fill:#fff3e0
    style FuzzerState fill:#e8f5e8
```

**Sources:** [gui.py:19](), [gui.py:307-323](), [gui.py:398-406]()

---

# Page: Fuzzing and Testing

# Fuzzing and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [views/fuzzer.py](views/fuzzer.py)

</details>



This document covers the interactive fuzzing and testing capabilities of pbtk, specifically how to use the built-in fuzzer interface to modify protobuf messages and test API endpoints. The fuzzing system provides a tree-based GUI for editing protobuf fields, sending requests, and analyzing responses.

For information about the overall GUI workflow, see [GUI Workflow](#2.1). For details about transport mechanisms used during testing, see [Transport Systems](#4.1).

## Interactive Fuzzer Interface

The fuzzing interface is implemented through the `MyFrame` class in [views/fuzzer.py:38-132]() which extends `QWebEngineView` to provide response display capabilities. The fuzzer operates on two main components:

- **Protobuf Tree Editor**: Interactive tree view for modifying protobuf message fields
- **Protocol Data Editor**: Parameter editing for URL and transport-specific data

The fuzzing process follows this workflow:

```mermaid
sequenceDiagram
    participant User
    participant ProtobufTree["ProtobufItem Tree"]
    participant Transport["Transport System"]
    participant Target["Target API"]
    participant ResponseFrame["MyFrame"]
    
    User->>ProtobufTree: "Modify field values"
    ProtobufTree->>ProtobufTree: "Update protobuf message"
    ProtobufTree->>Transport: "Serialize modified data"
    Transport->>Target: "Send HTTP request"
    Target-->>Transport: "HTTP response"
    Transport-->>ResponseFrame: "Raw response data"
    ResponseFrame->>ResponseFrame: "Parse response format"
    ResponseFrame-->>User: "Display formatted response"
```

Sources: [views/fuzzer.py:38-132]()

## Protobuf Message Editing

The core of the fuzzing system is the `ProtobufItem` class [views/fuzzer.py:194-563]() which creates interactive tree items for each protobuf field. The system supports comprehensive field editing:

### Field Type Support

| Field Type | Widget Class | Validation | Special Handling |
|------------|-------------|------------|------------------|
| `bool` | `QCheckBox` | Boolean states | Direct boolean mapping |
| `string` | `QLineEdit` | Text validation | UTF-8 encoding |
| `bytes` | `QLineEdit` | Escape sequences | Latin-1 with unicode escaping |
| `int32/int64` | `QwordSpinBox` | Range validation | 64-bit precision support |
| `uint32/uint64` | `QwordSpinBox` | Unsigned range | Custom spin box implementation |
| `float/double` | `QwordSpinBox` | Float precision | Extended range support |
| `enum` | `QwordSpinBox` | Enum values | Tooltip with value mappings |
| `message` | Tree expansion | Nested validation | Lazy child initialization |

### Interactive Tree Structure

```mermaid
graph TD
    RootMessage["Root Message"] --> RequiredField["Required Field<br/>always enabled"]
    RootMessage --> OptionalField["Optional Field<br/>checkbox controlled"]
    RootMessage --> RepeatedField["Repeated Field<br/>auto-duplicates"]
    
    OptionalField --> CheckBox["QCheckBox<br/>enable/disable"]
    OptionalField --> ValueWidget["Value Widget<br/>type-specific"]
    
    RepeatedField --> Instance1["Instance 1<br/>ProtobufItem"]
    RepeatedField --> Instance2["Instance 2<br/>auto-created"]
    RepeatedField --> InstanceN["Instance N<br/>..."]
    
    RequiredField --> NestedMessage["Nested Message<br/>lazy initialization"]
    NestedMessage --> NestedFields["Child Fields<br/>recursive structure"]
```

The tree structure is built dynamically with lazy initialization for nested messages [views/fuzzer.py:273-276]() to handle complex protobuf schemas efficiently.

Sources: [views/fuzzer.py:194-563](), [views/fuzzer.py:273-276]()

## Field State Management

The fuzzing system implements sophisticated state management for protobuf fields through several key mechanisms:

### Void State Handling

Fields can be in a "void" state where they exist in the GUI but are not included in the serialized protobuf. The `unvoid()` method [views/fuzzer.py:283-292]() handles transitioning fields to active state:

```mermaid
stateDiagram-v2
    [*] --> Void: "Field created"
    Void --> Active: "unvoid() called"
    Active --> Void: "unchecked/cleared"
    
    Void: "GUI exists<br/>Not in protobuf"
    Active: "GUI exists<br/>In protobuf"
    
    note right of Active: "Triggers parent unvoid()"
    note left of Void: "Default for optional fields"
```

### Repeated Field Management

Repeated fields use a duplication system where editing a repeated field automatically creates a new empty instance [views/fuzzer.py:411-434](). The `item_indices` global variable [views/fuzzer.py:192]() tracks field positions for proper deletion handling.

Sources: [views/fuzzer.py:283-292](), [views/fuzzer.py:411-434](), [views/fuzzer.py:192]()

## Response Handling and Display

The `MyFrame.update_frame()` method [views/fuzzer.py:39-123]() provides intelligent response parsing based on MIME type and content analysis:

### Response Format Detection

```mermaid
graph TD
    RawResponse["Raw HTTP Response"] --> MimeCheck{"MIME Type Analysis"}
    
    MimeCheck -->|"image/*"| ImageDisplay["Direct Image Display"]
    MimeCheck -->|"text/html"| HTMLProcessing["HTML Processing<br/>embed script injection"]
    MimeCheck -->|"application/json"| JSONParsing["JSON Parsing<br/>Google prefix removal"]
    MimeCheck -->|"application/protobuf"| ProtobufDecoding["Protobuf Decoding<br/>parse_protobuf()"]
    MimeCheck -->|"application/vnd.google-earth.kmz"| KMZExtraction["KMZ Archive<br/>KML extraction"]
    
    RawResponse --> PatternCheck{"Content Pattern Analysis"}
    PatternCheck -->|"XHR1 prefix"| XHRDecoding["XHR Format<br/>multi-part decoding"]
    PatternCheck -->|"Binary data"| BinaryDecoding["Binary Decoding<br/>XOR + decompression"]
    PatternCheck -->|"Unknown"| HexDump["Hexdump Fallback"]
```

### Protobuf Response Parsing

The system attempts multiple parsing strategies for protobuf responses [views/fuzzer.py:125-131]():

1. **Typed parsing**: Using known response message type if available
2. **Raw parsing**: Using `protoc --decode_raw` for unknown formats
3. **Fallback**: Hexdump display for unparseable content

Sources: [views/fuzzer.py:39-123](), [views/fuzzer.py:125-131]()

## Advanced Features

### Field Renaming Capability

The fuzzer supports runtime field renaming through the `prompt_rename()` method [views/fuzzer.py:489-501]() which uses protobuf source code information to locate and modify field names in the original `.proto` files:

```mermaid
sequenceDiagram
    participant User
    participant ProtobufItem["ProtobufItem"]
    participant ProtocTool["protoc compiler"]
    participant ProtoFile[".proto files"]
    
    User->>ProtobufItem: "Click field name"
    ProtobufItem->>User: "Prompt for new name"
    User->>ProtobufItem: "Enter new name"
    ProtobufItem->>ProtocTool: "Request source info"
    ProtocTool-->>ProtobufItem: "File location data"
    ProtobufItem->>ProtoFile: "Modify field name"
    ProtobufItem->>ProtobufItem: "Update GUI references"
```

### Custom Numeric Input

The `QwordSpinBox` class [views/fuzzer.py:138-185]() provides 64-bit integer precision support that standard Qt widgets lack, with proper range validation and floating-point support.

### Protocol Data Editing

The `ProtocolDataItem` class [views/fuzzer.py:570-611]() handles editing of non-protobuf parameters like URL parameters and transport-specific data, integrating with the main fuzzing workflow.

Sources: [views/fuzzer.py:489-501](), [views/fuzzer.py:138-185](), [views/fuzzer.py:570-611]()

---

# Page: Extraction Methods

# Extraction Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extractors/from_binary.py](extractors/from_binary.py)
- [extractors/jar_extract.py](extractors/jar_extract.py)
- [extractors/web_extract.py](extractors/web_extract.py)

</details>



This page covers the different methods pbtk uses to extract protobuf definitions from various sources. These extraction methods form the first step in pbtk's three-stage workflow, where .proto files are reconstructed from target applications before being used to define endpoints and test APIs.

For information about using the extracted protobuf definitions to communicate with APIs, see [Communication Protocols](#4). For details about the GUI workflow that orchestrates these extraction methods, see [GUI Workflow](#2.1).

## Overview

pbtk implements a plugin-based extraction system that can analyze multiple types of sources to recover protobuf message structures. The system uses the `@register_extractor` decorator to register different extraction methods, each specialized for specific file types or analysis techniques.

## Extractor Plugin Architecture

```mermaid
graph TB
    subgraph "Registration System"
        REG["@register_extractor decorator<br/>utils/common.py"]
        MAIN["extractor_main()<br/>utils/common.py"]
    end
    
    subgraph "Extractor Implementations"
        JAR["jar_extract()<br/>extractors/jar_extract.py<br/>Handles: *.jar, *.dex, *.apk"]
        WEB["pburl_extract()<br/>extractors/web_extract.py<br/>Handles: http://*"]
        BIN["from_binary()<br/>extractors/from_binary.py<br/>Handles: *.dll, *.so"]
    end
    
    subgraph "Supporting Tools"
        JARWRAP["JarWrapper<br/>utils/java_wrapper.py"]
        JAD["JAD Decompiler<br/>External binary"]
        DEX2JAR["dex2jar<br/>External tool"]
        CHROME["Chrome Browser<br/>Remote debugging API"]
        PROTOC["protoc compiler<br/>FileDescriptorProto parsing"]
    end
    
    subgraph "Output Generation"
        NEST["nest_and_print_to_files()<br/>utils/nest_messages.py"]
        DESCPB["descpb_to_proto()<br/>utils/descpb_to_proto.py"]
        PROTOS["~/.pbtk/protos/<br/>.proto files"]
    end
    
    REG --> JAR
    REG --> WEB
    REG --> BIN
    MAIN --> REG
    
    JAR --> JARWRAP
    JAR --> JAD
    JAR --> DEX2JAR
    WEB --> CHROME
    BIN --> PROTOC
    
    JAR --> NEST
    WEB --> PROTOS
    BIN --> DESCPB
    
    NEST --> PROTOS
    DESCPB --> PROTOS
```

The extraction system uses a decorator-based plugin architecture where each extractor registers itself with metadata including name, description, file type support, and dependencies.

Sources: [extractors/jar_extract.py:40-42](), [extractors/web_extract.py:48-51](), [extractors/from_binary.py:28-29](), [utils/common.py:15]()

## Extraction Method Classification

| Method | Target Sources | Analysis Technique | Primary Use Cases |
|--------|---------------|-------------------|-------------------|
| `jar_extract` | Java/Android applications | Bytecode decompilation + pattern matching | APK reverse engineering, JAR analysis |
| `pburl_extract` | Web applications | Browser automation + JavaScript hooking | Google Maps API discovery, web protobuf-URL capture |
| `from_binary` | Native binaries | Embedded metadata parsing | C++ application analysis, shared library analysis |

## Input Processing Workflow

```mermaid
sequenceDiagram
    participant USER as "User Input"
    participant GUI as "GUI/CLI Interface"
    participant REG as "Plugin Registry"
    participant EXT as "Selected Extractor"
    participant TOOLS as "External Tools"
    participant OUTPUT as "File System"
    
    USER->>GUI: "Provide input file/URL"
    GUI->>REG: "Find compatible extractor"
    REG->>GUI: "Return extractor function"
    GUI->>EXT: "Call extractor with input"
    
    alt Java/Android Files
        EXT->>TOOLS: "dex2jar, JAD decompilation"
        TOOLS->>EXT: "Decompiled source code"
        EXT->>EXT: "Parse method calls, switches"
    else Web URLs
        EXT->>TOOLS: "Launch Chrome with debugging"
        TOOLS->>EXT: "JavaScript execution context"
        EXT->>EXT: "Hook protobuf-URL functions"
    else Binary Files
        EXT->>EXT: "Scan for .proto signatures"
        EXT->>EXT: "Parse FileDescriptorProto"
    end
    
    EXT->>OUTPUT: "Generate .proto files"
    EXT->>GUI: "Yield progress updates"
```

Each extractor follows a common pattern of accepting input, using specialized analysis techniques, and generating standardized .proto file outputs that can be consumed by the rest of pbtk's pipeline.

Sources: [extractors/jar_extract.py:43-252](), [extractors/web_extract.py:52-130](), [extractors/from_binary.py:30-78]()

## Common Infrastructure

All extractors share common infrastructure provided by `utils/common.py`:

- **Plugin Registration**: The `@register_extractor` decorator registers extractors with metadata including dependencies and supported file types
- **Progress Reporting**: Extractors yield `('_progress', (message, progress))` tuples to update the GUI
- **File Output**: Extractors yield `(filename, content)` tuples to save .proto files to `~/.pbtk/protos/`
- **Error Handling**: The `extractor_main()` function provides consistent CLI interface and error handling

### Extractor Function Signature

```python
@register_extractor(name='extractor_name', 
                    desc='Description', 
                    depends={'binaries': ['tool1'], 'modules': ['module1']})
def extractor_function(input_path):
    # Analysis logic
    yield '_progress', ('Status message', progress_fraction)
    yield 'output.proto', proto_content
```

Sources: [extractors/jar_extract.py:40-43](), [extractors/web_extract.py:48-52](), [extractors/from_binary.py:28-30]()

## Analysis Techniques by Source Type

### Java/Android Bytecode Analysis
The `jar_extract` method uses a multi-stage decompilation and pattern matching approach:

1. **Library Detection**: Scan for CodedInputStream/CodedOutputStream signatures to identify protobuf implementations
2. **Code Decompilation**: Use JAD to convert bytecode to readable Java source
3. **Pattern Matching**: Parse switch statements and method calls to reconstruct field definitions
4. **Message Nesting**: Use `nest_messages.py` to organize related message types

### Web Application JavaScript Hooking
The `pburl_extract` method uses Chrome's remote debugging protocol:

1. **Browser Launch**: Start Chrome with `--remote-debugging-port`
2. **Script Interception**: Hook JavaScript protobuf-URL generation functions
3. **Runtime Capture**: Capture protobuf structures during actual API calls
4. **URL Pattern Analysis**: Extract endpoint patterns and parameter mappings

### Binary Metadata Parsing
The `from_binary` method searches for embedded FileDescriptorProto data:

1. **Signature Scanning**: Search for `.proto` strings in binary data
2. **Varint Parsing**: Use protobuf varint decoding to find message boundaries
3. **Descriptor Parsing**: Parse embedded FileDescriptorProto structures
4. **Proto Generation**: Convert descriptors to human-readable .proto syntax

Sources: [extractors/jar_extract.py:254-963](), [extractors/web_extract.py:131-442](), [extractors/from_binary.py:30-78]()

---

# Page: Java and Android Applications

# Java and Android Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extractors/jar_extract.py](extractors/jar_extract.py)
- [utils/java_wrapper.py](utils/java_wrapper.py)

</details>



This document covers pbtk's extraction capabilities for Java and Android applications, specifically extracting protobuf structures from JAR files, Android APK packages, and DEX bytecode files. The system supports multiple Java protobuf implementations including Google's Base, Lite, Nano, Micro, and J2ME variants through bytecode analysis and decompilation.

For web application protobuf extraction, see [Web Applications](#3.2). For binary file metadata extraction, see [Binary Files](#3.3).

## Supported File Formats

The `jar_extract` extractor handles three primary file formats through a unified processing pipeline:

| Format | Description | Processing Method |
|--------|-------------|-------------------|
| `.jar` | Standard Java Archive files | Direct decompression and analysis |
| `.apk` | Android Application Package | ZIP extraction, DEX conversion via dex2jar |
| `.dex` | Dalvik Executable Format | Conversion to JAR using dex2jar tool |

The extractor automatically detects file types and applies appropriate preprocessing. APK files may contain multiple DEX files, shared libraries (`.so`), and embedded `.proto` files which are all processed recursively.

Sources: [extractors/jar_extract.py:46-49](), [utils/java_wrapper.py:27-43]()

## Java Protobuf Implementation Support

The system recognizes and processes five different Java protobuf implementations, each with distinct code generation patterns:

```mermaid
graph TB
    subgraph "Protobuf Implementations"
        BASE["Base Implementation<br/>Full reflection support<br/>Metadata embedded"]
        LITE["Lite Implementation<br/>Reduced runtime footprint<br/>Limited reflection"]
        NANO["Nano Implementation<br/>Minimal memory usage<br/>Android optimized"]
        MICRO["Micro Implementation<br/>J2ME compatible<br/>CodedInputStreamMicro"]
        J2ME["J2ME Implementation<br/>ProtoBufType.java<br/>addElement() calls"]
    end
    
    subgraph "Detection Strategy"
        SIG_SCAN["String Signature Scanning"]
        METHOD_SIG["Method Signature Analysis"]
        CONSTRUCTOR["Constructor Pattern Matching"]
    end
    
    subgraph "Library Classes"
        CIS["CodedInputStream"]
        COS["CodedOutputStream"]
        NANO_IN["CodedInputByteBufferNano"]
        MICRO_IN["CodedInputStreamMicro"]
        PROTOBUF_TYPE["ProtoBufType"]
    end
    
    BASE --> SIG_SCAN
    LITE --> METHOD_SIG
    NANO --> CONSTRUCTOR
    MICRO --> CONSTRUCTOR
    J2ME --> SIG_SCAN
    
    SIG_SCAN --> CIS
    SIG_SCAN --> COS
    METHOD_SIG --> CIS
    METHOD_SIG --> COS
    CONSTRUCTOR --> NANO_IN
    CONSTRUCTOR --> MICRO_IN
    SIG_SCAN --> PROTOBUF_TYPE
```

Sources: [extractors/jar_extract.py:20-38](), [extractors/jar_extract.py:76-158]()

## Extraction Process Overview

The extraction process follows a multi-phase approach to reconstruct protobuf schemas from compiled Java bytecode:

```mermaid
flowchart TD
    INPUT["Input Files<br/>.jar, .apk, .dex"]
    
    subgraph "Phase 1: Preprocessing"
        DEX2JAR["dex2jar conversion<br/>DEX → JAR"]
        DECOMPRESS["ZIP extraction<br/>JAR decompression"]
    end
    
    subgraph "Phase 2: Library Detection"
        SCAN["Class scanning<br/>String signature search"]
        PKG_MAP["pkg_to_codedinputstream<br/>pkg_to_codedoutputstream<br/>Package mapping"]
    end
    
    subgraph "Phase 3: Generated Class Analysis"
        GEN_DETECT["Generated class detection<br/>Method signature matching"]
        DECOMPILE["JAD decompilation<br/>Bytecode → Java source"]
    end
    
    subgraph "Phase 4: Schema Reconstruction"
        SWITCH_PARSE["Switch structure parsing<br/>mergeFrom() analysis"]
        FIELD_EXTRACT["Field information extraction<br/>Wire type analysis"]
        PROTO_BUILD["DescriptorProto construction<br/>Message schema building"]
    end
    
    INPUT --> DEX2JAR
    INPUT --> DECOMPRESS
    DEX2JAR --> SCAN
    DECOMPRESS --> SCAN
    SCAN --> PKG_MAP
    PKG_MAP --> GEN_DETECT
    GEN_DETECT --> DECOMPILE
    DECOMPILE --> SWITCH_PARSE
    SWITCH_PARSE --> FIELD_EXTRACT
    FIELD_EXTRACT --> PROTO_BUILD
    
    PROTO_BUILD --> OUTPUT["Generated .proto files"]
```

The `handle_jar` function orchestrates this entire process, yielding progress updates and final protobuf definitions.

Sources: [extractors/jar_extract.py:43-253](), [extractors/jar_extract.py:259-261]()

## Library Class Detection

The system identifies protobuf library classes through binary signature analysis before attempting to locate generated classes:

### CodedInputStream Detection

Multiple signature patterns are used to identify `CodedInputStream` implementations across different protobuf versions:

```mermaid
graph LR
    subgraph "Signature Patterns"
        SIG_NANO["SIG_NANO<br/>([BII)V constructor"]
        SIG_DEF["SIG_DEF<br/>([BIIZ)L{class}; factory"]
        SIG_CALL["SIG_CALL<br/>([BIIZ)V ArrayDecoder"]
    end
    
    subgraph "String Markers"
        INVALID_TAG["'message contained an invalid tag'"]
        BEYOND_CURRENT["'is beyond current'"]
        BUFFER_EMPTY["\"when buffer wasn't empty\""]
    end
    
    subgraph "Detection Logic"
        CONSTRUCTOR_CHECK["has_constructor && is_legit_class"]
        ARRAYDECODER_CHECK["calls_arraydecoder"]
        NANO_CHECK["has_constructor_nano && has_relevant_string_nano"]
    end
    
    SIG_NANO --> NANO_CHECK
    SIG_DEF --> CONSTRUCTOR_CHECK
    SIG_CALL --> ARRAYDECODER_CHECK
    
    INVALID_TAG --> CONSTRUCTOR_CHECK
    BEYOND_CURRENT --> NANO_CHECK
    BUFFER_EMPTY --> NANO_CHECK
```

### CodedOutputStream Detection

Output stream classes are identified through constructor signatures and characteristic error messages:

- Constructor pattern: `([BII` for byte array initialization
- String markers: `"write as much data as"`, `"UTF-8 not supported."`
- Nano-specific: `"Unpaired surrogate at index "` with `wrap` method

Sources: [extractors/jar_extract.py:89-133](), [extractors/jar_extract.py:112-125]()

## Generated Class Analysis

Once library classes are identified, the system locates generated protobuf classes by searching for method signatures that reference the detected library classes:

### Field Extraction Strategy

The `extract_lite` function implements a two-step analysis:

**Step 1: Switch Structure Analysis**
- Locates `mergeFrom(CodedInputStream)` method calls
- Parses switch statements using `parse_switch` method
- Extracts field numbers and wire types from case labels
- Maps protobuf wire types to field types:

| Wire Type | Field Types |
|-----------|------------|
| 0 (Varint) | `int32`, `int64`, `uint32`, `bool`, `enum` |
| 1 (64-bit) | `fixed64`, `double` |
| 2 (Length-delimited) | `string`, `bytes`, `message` |
| 3 (Group) | `group` |
| 5 (32-bit) | `fixed32`, `float` |

**Step 2: CodedOutputStream Analysis**
- Examines `writeTo(CodedOutputStream)` method calls
- Determines field labels (`required`, `optional`, `repeated`)
- Extracts variable names through regex matching
- Identifies default values from field initialization

Sources: [extractors/jar_extract.py:268-421](), [extractors/jar_extract.py:437-651]()

## Code Decompilation Infrastructure

The `JarWrapper` and `ClassWrapper` classes provide the decompilation infrastructure using the JAD tool:

```mermaid
graph TB
    subgraph "JarWrapper"
        TEMP_DIR["TemporaryDirectory<br/>Workspace management"]
        FILE_HANDLE["handle_file()<br/>Format detection"]
        CLASS_LIST["classes[]<br/>Class inventory"]
        DECOMP_CACHE["decompiled{}<br/>Decompilation cache"]
    end
    
    subgraph "ClassWrapper"
        JAD_EXEC["JAD execution<br/>Bytecode decompilation"]
        CODE_PARSE["Code parsing<br/>Method/condition bounds"]
        ANNOTE_PARSE["Annotation parsing<br/>Method signatures"]
        METHOD_CACHE["method_cache<br/>Method code storage"]
    end
    
    subgraph "Method Analysis"
        METHOD_CALLS["method_calls<br/>External method tracking"]
        LOC_CALLS["method_loc_calls<br/>Local method tracking"]
        SWITCH_PARSE["parse_switch()<br/>Switch structure analysis"]
    end
    
    TEMP_DIR --> FILE_HANDLE
    FILE_HANDLE --> CLASS_LIST
    CLASS_LIST --> DECOMP_CACHE
    
    DECOMP_CACHE --> JAD_EXEC
    JAD_EXEC --> CODE_PARSE
    CODE_PARSE --> ANNOTE_PARSE
    ANNOTE_PARSE --> METHOD_CACHE
    
    METHOD_CACHE --> METHOD_CALLS
    METHOD_CACHE --> LOC_CALLS
    METHOD_CACHE --> SWITCH_PARSE
```

### JAD Decompiler Configuration

The system uses specific JAD flags for optimal decompilation:
- `-af`: Annotate fields with their types
- `-dead`: Remove dead code
- `-noinner`: Don't decompile inner classes separately
- `-radix10`: Use decimal notation for numbers

Sources: [utils/java_wrapper.py:16-86](), [utils/java_wrapper.py:90-362]()

## External Tool Integration

The Java extraction system depends on two external tools integrated through subprocess execution:

### dex2jar Integration

Converts Android DEX files to standard JAR format:
- Command: `dex2jar input.dex -f -o output.jar`
- Timeout handling for large files
- Error suppression via `DEVNULL` redirection

### JAD Decompiler Integration  

Converts Java bytecode to readable source code:
- Configured with optimization flags for protobuf analysis
- 5-second timeout to prevent hanging on malformed classes
- Fallback handling when decompilation fails

### Binary Metadata Extraction

APK files may contain additional protobuf metadata:
- Embedded `.proto` files extracted directly
- Shared library (`.so`) files scanned for reflection metadata
- `FileDescriptorProto` objects recovered using `walk_binary`

Sources: [utils/java_wrapper.py:31-32](), [utils/java_wrapper.py:95-102](), [utils/java_wrapper.py:45-49]()

---

# Page: Web Applications

# Web Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extractors/web_extract.py](extractors/web_extract.py)

</details>



This document covers pbtk's web application extraction capabilities, specifically the `pburl_extract` system that captures protobuf-URL endpoints from web applications using Chrome browser automation. This extractor is designed primarily for Google Maps-related web applications that use the Protobuf-URL encoding format (internally called JsProtoUrl).

For information about other extraction methods, see [Java and Android Applications](#3.1) and [Binary Files](#3.3). For details about the protobuf-URL encoding format itself, see [Protobuf-URL Encoding](#4.2).

## Chrome Browser Automation

The web extraction system operates by launching a Chrome browser instance with remote debugging enabled and using the Chrome DevTools Protocol to monitor and interact with web applications. The system automatically detects available Chrome installations across different platforms and operating systems.

```mermaid
graph TB
    subgraph "pbtk System"
        WE["pburl_extract()"]
        REG["@register_extractor"]
    end
    
    subgraph "Chrome Process"
        CHROME["Chrome Browser"]
        DEBUG["Remote Debugging Port"]
        TAB["Active Tab"]
    end
    
    subgraph "WebSocket Communication"
        WS["WebSocketApp"]
        MSGS["DevTools Protocol Messages"]
    end
    
    subgraph "Target Web Application"
        URL["Target URL"]
        JS["JavaScript Runtime"]
        PBURL["Protobuf-URL Functions"]
    end
    
    WE --> REG
    WE --> CHROME
    CHROME --> DEBUG
    DEBUG --> WS
    WS --> MSGS
    MSGS --> TAB
    TAB --> URL
    URL --> JS
    JS --> PBURL
    
    PBURL --> MSGS
    MSGS --> WE
```

The browser detection logic searches for Chrome executables in platform-specific locations and launches Chrome with specific command-line arguments to enable remote debugging and create a temporary profile.

Sources: [extractors/web_extract.py:40-46](), [extractors/web_extract.py:70-74]()

## JavaScript Function Hooking

The extraction process works by injecting JavaScript code into the target web page to hook functions responsible for generating protobuf-URL encoded strings. The system specifically targets JavaScript functions that handle protobuf message serialization and URL generation.

```mermaid
sequenceDiagram
    participant WE as "pburl_extract"
    participant WS as "WebSocket"
    participant CHROME as "Chrome Runtime"
    participant JS as "JavaScript Context"
    participant HOOKS as "Hooked Functions"
    
    WE->>WS: "Runtime.enable"
    WE->>WS: "Debugger.enable" 
    WS->>CHROME: Enable debugging capabilities
    
    WE->>WS: "Page.navigate"
    WS->>CHROME: Navigate to target URL
    
    CHROME->>WS: "Runtime.executionContextCreated"
    WS->>WE: Context ready
    
    WE->>WS: "Runtime.evaluate"
    WS->>JS: Inject history.replaceState wrapper
    
    CHROME->>WS: "Debugger.scriptParsed"
    WS->>WE: Script detected
    
    WE->>WS: "Debugger.getScriptSource"
    WS->>CHROME: Request script source
    CHROME->>WS: Return script content
    
    WS->>WE: Analyze script for protobuf functions
    WE->>WS: "Debugger.setBreakpoint"
    WS->>HOOKS: Set breakpoint on target function
    
    HOOKS->>WS: "Debugger.paused" 
    WS->>WE: Breakpoint hit
    
    WE->>WS: "Debugger.evaluateOnCallFrame"
    WS->>JS: Execute protobuf extraction code
    JS->>WS: Return protobuf structure
    WS->>WE: Captured protobuf data
```

The hooking mechanism involves two main phases: detecting relevant JavaScript files and setting breakpoints on protobuf serialization functions. The system uses pattern matching to identify target functions in the JavaScript source code.

Sources: [extractors/web_extract.py:158-171](), [extractors/web_extract.py:173-181](), [extractors/web_extract.py:367-378]()

## Protobuf Structure Extraction

When a hooked function is triggered, the system executes complex JavaScript code within the browser context to extract and parse protobuf message structures. The extraction process converts JavaScript protobuf objects into textual .proto file definitions.

### Message Parsing Algorithm

The core extraction logic parses protobuf message specification strings that contain encoded field information. These strings use a compact format where single characters represent field types and numbers indicate field positions.

```mermaid
graph LR
    subgraph "JavaScript Extraction"
        SPEC["Message Spec String"]
        NESTED["Nested Messages Array"]
        PARSER["parseMsg() Function"]
    end
    
    subgraph "Field Type Mapping"
        TYPES["Type Array"]
        ALIAS["New Types Alias"]
        LABELS["Field Labels"]
    end
    
    subgraph "Proto Generation"
        FIELDS["Field Definitions"]
        MSGS["Message Definitions"]
        PROTO["Complete .proto File"]
    end
    
    SPEC --> PARSER
    NESTED --> PARSER
    PARSER --> TYPES
    TYPES --> ALIAS
    ALIAS --> LABELS
    LABELS --> FIELDS
    FIELDS --> MSGS
    MSGS --> PROTO
    
    PROTO --> SPEC
```

The system maintains mapping tables for protobuf field types, including basic types like `int32`, `string`, `bool`, and complex types like nested messages and enums.

Sources: [extractors/web_extract.py:202](), [extractors/web_extract.py:233-240](), [extractors/web_extract.py:246-306]()

## URL Capture and Endpoint Detection

The system monitors network requests and browser history changes to capture URLs containing protobuf-encoded data. Two main URL patterns are detected: private API calls using the `=!` separator and public API calls using numbered parameters.

```mermaid
graph TB
    subgraph "URL Monitoring"
        NETWORK["Network.requestWillBeSent"]
        HISTORY["history.replaceState Hook"]
        CONSOLE["Runtime.consoleAPICalled"]
    end
    
    subgraph "URL Pattern Detection"
        PRIVATE["Private API Pattern: =!"]
        PUBLIC["Public API Pattern: &[0-9]"]
        REGEX["URL Pattern Matching"]
    end
    
    subgraph "Data Extraction"
        PBDATA["Protobuf Data Extraction"]
        MATCHING["Data-to-Proto Matching"]
        ENDPOINT["Endpoint Configuration"]
    end
    
    subgraph "Transport Configuration"
        GMPRIV["GMapsAPIPrivate"]
        GMPUB["GMapsAPIPublic"]
        SAMPLES["Sample Generation"]
    end
    
    NETWORK --> REGEX
    HISTORY --> REGEX
    CONSOLE --> REGEX
    
    REGEX --> PRIVATE
    REGEX --> PUBLIC
    
    PRIVATE --> PBDATA
    PUBLIC --> PBDATA
    
    PBDATA --> MATCHING
    MATCHING --> ENDPOINT
    
    ENDPOINT --> GMPRIV
    ENDPOINT --> GMPUB
    GMPRIV --> SAMPLES
    GMPUB --> SAMPLES
```

The URL processing logic extracts query parameters, identifies protobuf data segments, and matches them against previously captured protobuf message structures.

Sources: [extractors/web_extract.py:384-440](), [extractors/web_extract.py:401-432]()

## Proto File Generation and Naming

Captured protobuf structures are converted into properly formatted `.proto` files with automatically generated names based on the API endpoint URLs. The naming algorithm extracts meaningful components from the URL path and converts them into CamelCase message names.

### Naming Convention Algorithm

```mermaid
graph LR
    subgraph "URL Processing"
        URL["API Endpoint URL"]
        CLEAN["Remove URL Parameters"]
        SPLIT["Split Path Components"]
    end
    
    subgraph "Name Generation"
        FILTER["Filter Path Components"]
        CAMEL["Convert to CamelCase"]
        DEDUPE["Handle Name Conflicts"]
    end
    
    subgraph "Proto File Output"
        REPLACE["Replace Message Names"]
        SYNTAX["Add Proto3 Syntax"]
        SAVE["Save to ~/.pbtk/protos/"]
    end
    
    URL --> CLEAN
    CLEAN --> SPLIT
    SPLIT --> FILTER
    FILTER --> CAMEL
    CAMEL --> DEDUPE
    DEDUPE --> REPLACE
    REPLACE --> SYNTAX
    SYNTAX --> SAVE
```

The system includes special case handling for common Google Maps API patterns and maintains a mapping of generated names to avoid conflicts.

Sources: [extractors/web_extract.py:99-126]()

## Endpoint Sample Generation

For each captured protobuf-URL endpoint, the system generates sample configurations that can be used for testing and fuzzing. These samples include transport-specific serialization based on whether the endpoint uses private or public API formats.

| Transport Type | URL Pattern | Parameter Format | Sample Generation |
|----------------|-------------|------------------|-------------------|
| `pburl_private` | Contains `=!` | Single parameter with `!` prefix | `GMapsAPIPrivate.serialize_sample()` |
| `pburl_public` | Contains `&[0-9]` | Numbered parameters | `GMapsAPIPublic.serialize_sample()` |

The generated samples are saved alongside the corresponding `.proto` files and can be loaded into the fuzzing interface for interactive testing.

Sources: [extractors/web_extract.py:414-432](), [extractors/web_extract.py:127-129]()

---

# Page: Binary Files

# Binary Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extractors/from_binary.py](extractors/from_binary.py)

</details>



This section covers the extraction of embedded protobuf metadata from compiled binary files such as shared libraries (`.dll`, `.so`) and executable programs. The binary extraction method identifies and parses `FileDescriptorProto` structures that are automatically embedded by the protobuf compiler during C++ compilation.

For extracting protobuf definitions from Java/Android applications, see [Java and Android Applications](#3.1). For web-based protobuf extraction, see [Web Applications](#3.2).

## Overview

The binary extraction system implements a sophisticated binary analysis technique that locates protobuf schema metadata embedded within compiled executables. When C++ applications use Protocol Buffers, the protobuf compiler automatically embeds serialized `FileDescriptorProto` structures containing the complete schema definitions directly into the binary.

The `from_binary` extractor scans binary files for specific byte patterns that indicate the presence of embedded protobuf metadata, then parses and reconstructs the original `.proto` file definitions.

## Binary Extraction Architecture

```mermaid
graph TD
    BinaryFile["Binary File (.dll, .so, .exe)"] --> Scanner["Binary Scanner"]
    Scanner --> PatternMatcher["Pattern Matcher"]
    PatternMatcher --> ProtoSearcher[".proto String Search"]
    ProtoSearcher --> VarintDecoder["Varint Length Decoder"]
    VarintDecoder --> TagValidator["Field Tag Validator"]
    TagValidator --> DescriptorParser["FileDescriptorProto Parser"]
    DescriptorParser --> ProtoConverter["descpb_to_proto Converter"]
    ProtoConverter --> ProtoFile[".proto File Output"]
    
    subgraph "Embedded Metadata"
        EmbeddedDesc["FileDescriptorProto Structure"]
        ProtoName["name field (tag 1)"]
        FieldTags["Field tags (0x12, 0x1a, 0x22...)"]
    end
    
    PatternMatcher --> EmbeddedDesc
    ProtoSearcher --> ProtoName
    TagValidator --> FieldTags
```

Sources: [extractors/from_binary.py:1-82]()

## Extraction Process

The binary extraction follows a multi-stage scanning and parsing algorithm implemented in the `walk_binary` function:

### Pattern Recognition Stage

```mermaid
sequenceDiagram
    participant File as "Binary File"
    participant Scanner as "walk_binary"
    participant Decoder as "_DecodeVarint"
    participant Parser as "FileDescriptorProto"
    
    Scanner->>File: "Read binary data"
    Scanner->>Scanner: "Search for .proto/.protodevel strings"
    Scanner->>Scanner: "Look back for 0x0a marker (tag 1)"
    Scanner->>Decoder: "Decode varint length"
    Decoder-->>Scanner: "Return length value"
    Scanner->>Scanner: "Validate length coherence"
    Scanner->>Scanner: "Check subsequent field tags"
    Scanner->>Parser: "ParseFromString(binary_slice)"
    Parser-->>Scanner: "Return FileDescriptorProto"
    Scanner->>Scanner: "Convert to .proto format"
```

Sources: [extractors/from_binary.py:30-79]()

### Field Tag Validation

The extractor validates embedded protobuf structures by checking for specific field tags that correspond to `FileDescriptorProto` fields:

| Tag Byte | Field Number | Field Name | Wire Type |
|----------|--------------|------------|-----------|
| `0x0a` | 1 | `name` | Length-delimited |
| `0x12` | 2 | `package` | Length-delimited |
| `0x1a` | 3 | `dependency` | Length-delimited |
| `0x22` | 4 | `message_type` | Length-delimited |
| `0x2a` | 5 | `enum_type` | Length-delimited |
| `0x32` | 6 | `service` | Length-delimited |
| `0x3a` | 7 | `extension` | Length-delimited |
| `0x42` | 8 | `options` | Length-delimited |

Sources: [extractors/from_binary.py:63-71]()

## Plugin Registration

The binary extractor integrates with pbtk's plugin system through the `@register_extractor` decorator:

```mermaid
graph LR
    Decorator["@register_extractor"] --> Registration["Plugin Registration"]
    Registration --> ExtractorDict["extractors OrderedDict"]
    ExtractorDict --> GUI["GUI Selection Menu"]
    ExtractorDict --> CLI["Command Line Interface"]
    
    subgraph "Registration Parameters"
        Name["name = 'from_binary'"]
        Desc["desc = 'Extract Protobuf metadata from binary file'"]
    end
    
    Decorator --> Name
    Decorator --> Desc
```

Sources: [extractors/from_binary.py:28-29](), [utils/common.py]()

## Technical Implementation Details

### Binary Search Algorithm

The search algorithm implements a sliding window approach with varint decoding validation:

1. **String Pattern Search**: Scans for `.proto` or `.protodevel` strings using `binr.find()`
2. **Reverse Marker Search**: Looks backward up to 1024 bytes for the length-delimited field marker `0x0a`
3. **Length Validation**: Decodes the varint length and verifies it matches the actual string length
4. **Field Tag Sequence**: Validates subsequent protobuf field tags in the expected sequence

Sources: [extractors/from_binary.py:38-72]()

### Varint Decoding Integration

The extractor uses protobuf's internal varint decoder for accurate length calculation:

```mermaid
graph TD
    BinaryData["Binary Data Stream"] --> VarintDecoder["_DecodeVarint(binr, offset)"]
    VarintDecoder --> LengthValue["Length Value"]
    VarintDecoder --> NextOffset["Next Offset Position"]
    LengthValue --> Validation["Length Coherence Check"]
    NextOffset --> FieldParsing["Field Boundary Calculation"]
    Validation --> DescriptorSlice["Descriptor Byte Slice"]
    FieldParsing --> DescriptorSlice
```

Sources: [extractors/from_binary.py:58-59](), [extractors/from_binary.py:70-71]()

## Supported Binary Formats

The binary extractor supports various compiled binary formats containing embedded protobuf metadata:

- **Windows Dynamic Libraries** (`.dll`)
- **Unix Shared Objects** (`.so`)
- **Executable Programs** (`.exe`, ELF binaries)
- **Android Native Libraries** (JNI `.so` files)
- **Static Libraries** with embedded descriptors

The extractor automatically handles both file paths and raw binary data as input, enabling integration with other extraction workflows.

Sources: [extractors/from_binary.py:31-36]()

## Integration with Processing Pipeline

```mermaid
graph LR
    BinaryInput["Binary File Input"] --> WalkBinary["walk_binary()"]
    WalkBinary --> FileDescriptorProto["FileDescriptorProto Objects"]
    FileDescriptorProto --> DescpbToProto["descpb_to_proto()"]
    DescpbToProto --> ProtoText[".proto Text Output"]
    ProtoText --> ProtoStorage["~/.pbtk/protos/ Storage"]
    ProtoStorage --> ProtocCompilation["protoc Compilation"]
    ProtocCompilation --> PythonClasses["Python Message Classes"]
```

Sources: [extractors/from_binary.py:77-78](), [utils/descpb_to_proto.py]()

---

# Page: Communication Protocols

# Communication Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/pburl_decoder.py](utils/pburl_decoder.py)
- [utils/transports.py](utils/transports.py)

</details>



This document covers how pbtk handles different methods of transmitting protobuf data over HTTP and other network protocols. It focuses on the transport plugin system and the various encoding formats supported for sending protobuf messages to target APIs.

For detailed information about specific transport implementations, see [Transport Systems](#4.1). For Google Maps specific URL encoding, see [Protobuf-URL Encoding](#4.2). For the overall plugin architecture, see [Plugin System](#5.1).

## Transport Plugin Architecture

pbtk implements a flexible transport system using the `@register_transport` decorator to support multiple HTTP communication methods. Each transport plugin handles serialization, deserialization, and network transmission for a specific protocol format.

### Transport Registration System

```mermaid
graph TD
    subgraph "Transport Plugin Registration"
        REG["@register_transport decorator"]
        CLASSES["Transport Classes"]
        REGISTRY["utils.common transport registry"]
    end
    
    subgraph "Transport Implementations"
        RAW["RawPOST class"]
        B64["Base64GET class"] 
        PRIV["GMapsAPIPrivate class"]
        PUB["GMapsAPIPublic class"]
    end
    
    subgraph "Transport Interface"
        INIT["__init__(pb_param, url)"]
        SERIAL["serialize_sample(sample)"]
        LOAD["load_sample(sample, pb_msg)"]
        PERFORM["perform_request(pb_data, tab_data)"]
    end
    
    RAW --> REG
    B64 --> REG
    PRIV --> REG
    PUB --> REG
    
    REG --> REGISTRY
    CLASSES --> REGISTRY
    
    RAW --> INIT
    RAW --> SERIAL
    RAW --> LOAD
    RAW --> PERFORM
    
    B64 --> INIT
    B64 --> SERIAL
    B64 --> LOAD
    B64 --> PERFORM
```

Sources: [utils/transports.py:1-162](), [utils/common.py:register_transport]()

## HTTP Protocol Methods

pbtk supports four primary methods for transmitting protobuf data over HTTP, each designed for different API architectures and encoding requirements.

### Protocol Comparison

| Transport | HTTP Method | Data Location | Encoding | Use Case |
|-----------|-------------|---------------|----------|----------|
| `RawPOST` | POST | Request Body | Binary | Direct protobuf APIs |
| `Base64GET` | GET | URL Parameter | Base64 | REST-style APIs |
| `GMapsAPIPrivate` | GET | URL Parameter | Protobuf-URL (!) | Google Maps Private |
| `GMapsAPIPublic` | GET | URL Parameter | Protobuf-URL (&) | Google Maps Public |

### Request Flow Architecture

```mermaid
sequenceDiagram
    participant GUI as "GUI/Fuzzer"
    participant Transport as "Transport Plugin"
    participant Encoder as "Protocol Encoder"
    participant HTTP as "HTTP Client"
    participant API as "Target API"
    
    GUI->>Transport: "perform_request(pb_data, tab_data)"
    Transport->>Transport: "SerializeToString()"
    
    alt RawPOST
        Transport->>HTTP: "post(url, binary_data)"
    else Base64GET  
        Transport->>Encoder: "urlsafe_b64encode(binary_data)"
        Encoder-->>Transport: "base64_string"
        Transport->>HTTP: "get(url + '?param=' + base64)"
    else GMapsAPI
        Transport->>Encoder: "proto_url_encode(pb_data)"
        Encoder-->>Transport: "protobuf_url_string"
        Transport->>HTTP: "get(url + '?' + pb_url)"
    end
    
    HTTP->>API: "HTTP Request"
    API-->>HTTP: "HTTP Response"
    HTTP-->>Transport: "Response Object"
    Transport-->>GUI: "Response Object"
```

Sources: [utils/transports.py:35-36](), [utils/transports.py:64-71](), [utils/transports.py:103-109](), [utils/transports.py:150-154]()

## Protocol-Specific Features

### Header Management

Each transport implements custom header handling for its target protocol:

```mermaid
graph LR
    subgraph "RawPOST Headers"
        RAW_UA["User-Agent: Mozilla/5.0..."]
        RAW_CT["Content-Type: application/x-protobuf"]
    end
    
    subgraph "GET-based Headers" 
        GET_UA["User-Agent: Mozilla/5.0..."]
        GET_ONLY["Headers only"]
    end
    
    subgraph "Google Maps Features"
        GM_TOKEN["Dynamic token generation"]
        GM_CALLBACK["JSONP callback support"]
        GM_HASH["URL hash-based tokens"]
    end
    
    RAW_UA --> RAW_CT
    GET_UA --> GET_ONLY
    GM_TOKEN --> GM_CALLBACK
    GM_CALLBACK --> GM_HASH
```

Sources: [utils/transports.py:13](), [utils/transports.py:31-33](), [utils/transports.py:156-161]()

### URL Template Processing

The `Base64GET` and Google Maps transports support URL templating using `{parameter_name}` syntax for dynamic endpoint construction:

```mermaid
graph TD
    subgraph "URL Template Processing"
        TEMPLATE["URL with {param} placeholders"]
        EXTRACT["Extract tab_data parameters"]
        SUBSTITUTE["sub('\\{(\\w+)\\}', replacement_func)"]
        FINAL["Final URL with parameters"]
    end
    
    subgraph "Parameter Sources"
        TAB["tab_data from UI"]
        PROTO["Protobuf parameter"]
        BUILTIN["Built-in parameters"]
    end
    
    TAB --> EXTRACT
    PROTO --> EXTRACT
    BUILTIN --> EXTRACT
    
    TEMPLATE --> SUBSTITUTE
    EXTRACT --> SUBSTITUTE
    SUBSTITUTE --> FINAL
```

Sources: [utils/transports.py:68-70](), [utils/transports.py:106-108]()

## Error Handling and Validation

Transport plugins implement validation for sample data and graceful error handling:

- **Sample Validation**: `serialize_sample()` returns `False` if required parameters are missing
- **Protobuf Parsing**: `load_sample()` handles malformed protobuf data using `ParseFromString()`
- **HTTP Errors**: Network errors are propagated through the `requests` library response objects

Sources: [utils/transports.py:51-55](), [utils/transports.py:88-94]()

## Integration with Core Systems

The transport system integrates with pbtk's core components through well-defined interfaces:

- **GUI Integration**: Transport plugins are selected and configured through the main GUI workflow
- **Fuzzer Integration**: The interactive fuzzer uses transports to send modified protobuf data
- **Plugin Registry**: All transports are registered using the common plugin system for dynamic discovery

For implementation details of specific transport protocols, see [Transport Systems](#4.1). For Google Maps protobuf-URL encoding specifics, see [Protobuf-URL Encoding](#4.2).

---

# Page: Transport Systems

# Transport Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/transports.py](utils/transports.py)

</details>



This document describes the HTTP transport mechanisms used by pbtk to communicate with protobuf-based APIs. Transport systems handle the serialization, encoding, and transmission of protobuf messages over HTTP using various encoding formats and request methods.

For information about protobuf-URL encoding specifics, see [Protobuf-URL Encoding](#4.2). For details about the overall plugin architecture, see [Plugin System](#5.1).

## Overview

pbtk supports four primary transport mechanisms, each designed for different API communication patterns. All transports are implemented as plugin classes registered through the `@register_transport` decorator and follow a standardized interface for handling protobuf data transmission.

**Transport Plugin Architecture**

```mermaid
graph TB
    subgraph "Transport Registration"
        REG["@register_transport decorator"]
        COMMON["register_transport()"]
    end
    
    subgraph "Transport Classes"
        RAW["RawPOST"]
        B64["Base64GET"] 
        PRIV["GMapsAPIPrivate"]
        PUB["GMapsAPIPublic"]
    end
    
    subgraph "Standard Interface"
        INIT["__init__(pb_param, url)"]
        SER["serialize_sample(sample)"]
        LOAD["load_sample(sample, pb_msg)"]
        REQ["perform_request(pb_data, tab_data)"]
    end
    
    subgraph "HTTP Methods"
        POST["POST requests"]
        GET["GET requests"]
    end
    
    subgraph "Encoding Types"
        BINARY["Raw binary protobuf"]
        BASE64["Base64url encoding"]
        PBURL["Protobuf-URL encoding"]
    end
    
    REG --> COMMON
    COMMON --> RAW
    COMMON --> B64
    COMMON --> PRIV
    COMMON --> PUB
    
    RAW --> INIT
    B64 --> INIT
    PRIV --> INIT
    PUB --> INIT
    
    INIT --> SER
    SER --> LOAD
    LOAD --> REQ
    
    RAW --> POST
    B64 --> GET
    PRIV --> GET
    PUB --> GET
    
    RAW --> BINARY
    B64 --> BASE64
    PRIV --> PBURL
    PUB --> PBURL
```

Sources: [utils/transports.py:1-162]()

## Transport Implementations

### RawPOST Transport

The `RawPOST` class handles direct transmission of protobuf messages as raw binary data in HTTP POST request bodies. This is the most straightforward transport method for APIs that accept protobuf data directly.

| Property | Value |
|----------|-------|
| Registration Name | `raw_post` |
| HTTP Method | POST |
| Content-Type | `application/x-protobuf` |
| Data Format | Raw binary protobuf |
| UI Data Form | Hex strings |

**Key Methods:**
- `load_sample()` - Parses hex string samples into protobuf messages
- `perform_request()` - Sends binary protobuf data via POST with appropriate headers

Sources: [utils/transports.py:15-36]()

### Base64GET Transport  

The `Base64GET` class encodes protobuf messages using Base64url encoding and transmits them as GET request parameters. This transport supports URL templating with `{param_name}` placeholders.

| Property | Value |
|----------|-------|
| Registration Name | `base64_get` |
| HTTP Method | GET |
| Encoding | Base64url |
| Parameter Handling | Query string parameters |
| UI Data Form | Regular GET query strings |

**URL Templating Example:**
```
https://api.example.com/endpoint?user={user_id}&data={param_name}
```

The `{param_name}` placeholder gets replaced with the Base64-encoded protobuf data, while other parameters are processed normally.

Sources: [utils/transports.py:40-71]()

### Google Maps API Transports

pbtk includes two specialized transports for Google Maps APIs, which use a proprietary protobuf-URL encoding format.

#### GMapsAPIPrivate Transport

Handles Google Maps private API endpoints using exclamation mark (`!`) separators in the protobuf-URL encoding.

| Property | Value |
|----------|-------|
| Registration Name | `pburl_private` |
| HTTP Method | GET |
| Encoding | Protobuf-URL with `!` separators |
| Special Features | Token handling, callback support |

**Token and Callback Handling:**
- Automatically removes `token` parameters from samples
- Sets `callback` parameter to `_xdc_._` for JSONP support

Sources: [utils/transports.py:75-109]()

#### GMapsAPIPublic Transport

Handles Google Maps public API endpoints using ampersand (`&`) separators and includes sophisticated token generation.

| Property | Value |
|----------|-------|
| Registration Name | `pburl_public` |
| HTTP Method | GET |
| Encoding | Protobuf-URL with `&` separators |
| Token Generation | Hash-based authentication |

**Token Generation Process:**

```mermaid
sequenceDiagram
    participant TRANS as "GMapsAPIPublic"
    participant GMAPS as "maps.google.com"
    participant API as "Target API"
    
    Note over TRANS,API: Token Generation Flow
    TRANS->>GMAPS: "GET /maps/api/js"
    GMAPS-->>TRANS: "JavaScript with token seed"
    TRANS->>TRANS: "Extract token from apiLoad() call"
    TRANS->>TRANS: "hash_token(url_path + query_string)"
    Note over TRANS: "token = reduce(lambda a,b: a*1729+ord(b), url, seed) % ((1<<17)-1)"
    TRANS->>API: "GET request with computed token"
    API-->>TRANS: "API response"
```

The token generation algorithm uses a mathematical hash function that combines the request URL with a seed value extracted from Google Maps JavaScript code.

Sources: [utils/transports.py:111-161]()

## Request Processing Flow

All transport classes implement a standardized request processing pipeline that handles sample data preparation, protobuf message loading, and HTTP request execution.

**Transport Processing Pipeline**

```mermaid
flowchart TD
    INPUT["Sample Data Input"]
    SER["serialize_sample()"]
    LOAD["load_sample()"]
    PBMSG["Protobuf Message Object"]
    REQ["perform_request()"]
    HTTP["HTTP Request"]
    RESP["HTTP Response"]
    
    INPUT --> SER
    SER --> LOAD
    LOAD --> PBMSG
    PBMSG --> REQ
    REQ --> HTTP
    HTTP --> RESP
    
    subgraph "Sample Processing"
        SER
        LOAD
    end
    
    subgraph "Request Execution"
        REQ
        HTTP
    end
```

**Method Responsibilities:**

1. **`serialize_sample(sample)`** - Validates and preprocesses sample data format
2. **`load_sample(sample, pb_msg)`** - Parses sample data into protobuf message and returns additional parameters
3. **`perform_request(pb_data, tab_data)`** - Executes HTTP request with serialized protobuf data

Sources: [utils/transports.py:25-36](), [utils/transports.py:51-71](), [utils/transports.py:86-109](), [utils/transports.py:121-154]()

## Configuration and Registration

Transport plugins are registered using the `@register_transport` decorator, which provides metadata for the GUI interface and specifies the transport's capabilities.

**Registration Parameters:**

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `name` | Internal identifier | `raw_post`, `base64_get` |
| `desc` | Human-readable description | `Protobuf as raw POST data` |
| `ui_tab` | GUI tab for configuration | `Headers`, `GET` |
| `ui_data_form` | Expected input format | `hex strings`, `regular GET query strings` |

**Transport Initialization:**
- `pb_param` - Parameter name for protobuf data (GET-based transports)
- `url` - Target endpoint URL, may include templating placeholders

The registration system allows the GUI to dynamically discover available transports and present appropriate configuration interfaces based on the transport's requirements.

Sources: [utils/transports.py:15-20](), [utils/transports.py:40-45](), [utils/transports.py:75-80](), [utils/transports.py:111-116]()

---

# Page: Protobuf-URL Encoding

# Protobuf-URL Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/pburl_decoder.py](utils/pburl_decoder.py)

</details>



This document describes the Google Maps specific URL encoding format for protobuf data, which allows protobuf messages to be serialized into URL-safe strings. This encoding system supports both private and public Google Maps API variants with different separators and string handling approaches.

For information about other HTTP transport mechanisms for protobuf data, see [Transport Systems](#4.1). For details about extracting these URL patterns from web applications, see [Web Applications](#3.2).

## Format Overview

The protobuf-URL encoding system transforms protobuf messages into URL-safe strings by encoding each field using a specific pattern: field number, type code, and value. The system supports two distinct API formats that differ primarily in their separator characters and string encoding methods.

### URL Structure

```mermaid
graph LR
    URL["Protobuf-URL String"] --> SEP["Separator Character"]
    URL --> FIELDS["Field Encodings"]
    
    SEP --> PRIV["Private API: !"]
    SEP --> PUB["Public API: &"]
    
    FIELDS --> PATTERN["Pattern: {number}{type}{value}"]
    PATTERN --> NUM["Field Number"]
    PATTERN --> TYPE["Type Code"]
    PATTERN --> VAL["Encoded Value"]
    
    TYPE --> SIMPLE["Simple Types: b,d,f,i,j,u,v,x,y"]
    TYPE --> COMPLEX["Complex Types: s,B,m,z"]
```

Sources: [utils/pburl_decoder.py:13-18]()

## Data Type Encoding

The encoding system uses single-character type codes to represent protobuf field types. Each type has specific encoding rules for converting values to URL-safe strings.

### Type Code Mapping

| Type Code | Protobuf Type | Python Constant | Encoding Method |
|-----------|---------------|-----------------|-----------------|
| `b` | bool | `TYPE_BOOL` | Integer 0/1 |
| `d` | double | `TYPE_DOUBLE` | Float string |
| `f` | float | `TYPE_FLOAT` | Float string |
| `i` | int32 | `TYPE_INT32` | Integer string |
| `j` | int64 | `TYPE_INT64` | Integer string |
| `u` | uint32 | `TYPE_UINT32` | Integer string |
| `v` | uint64 | `TYPE_UINT64` | Integer string |
| `x` | fixed32 | `TYPE_FIXED32` | Integer string |
| `y` | fixed64 | `TYPE_FIXED64` | Integer string |
| `s` | string | `TYPE_STRING` | Escaped/quoted |
| `B` | bytes | `TYPE_BYTES` | Base64 encoded |
| `m` | message | `TYPE_MESSAGE` | Nested structure |
| `z` | - | base64_string | Base64 decoded string |

Sources: [utils/pburl_decoder.py:20-39]()

### Field Encoding Process

```mermaid
graph TB
    START["Protobuf Field"] --> CHECK["Check Field Type"]
    
    CHECK --> SIMPLE["Simple Types<br/>(b,d,f,i,j,u,v,x,y)"]
    CHECK --> STRING["String Type (s)"]
    CHECK --> BYTES["Bytes Type (B)"]
    CHECK --> MESSAGE["Message Type (m)"]
    
    SIMPLE --> CONVERT["Convert to String"]
    
    STRING --> SEPARATOR["Check Separator"]
    SEPARATOR --> PRIVATE["Private API (!)<br/>Replace * with *2A<br/>Replace ! with *21"]
    SEPARATOR --> PUBLIC["Public API (&)<br/>URL quote with safe chars"]
    
    BYTES --> BASE64["Base64 encode<br/>Strip padding"]
    
    MESSAGE --> NESTED["Recursive encoding<br/>Prefix with field count"]
    
    CONVERT --> FORMAT["Format: {number}{type}{value}"]
    PRIVATE --> FORMAT
    PUBLIC --> FORMAT
    BASE64 --> FORMAT
    NESTED --> FORMAT
```

Sources: [utils/pburl_decoder.py:104-128]()

## API Format Variants

The system supports two distinct API formats with different separator characters and string encoding strategies.

### Private API Format

The private API format uses `!` as the field separator and implements custom string escaping:

- **Separator**: `!` character
- **String Encoding**: Custom escaping where `*` becomes `*2A` and `!` becomes `*21`
- **Example**: `!3m1!4b1!4m20!4m19!1m5!1m1!1s0x1e955fe737bd22e5:0xf5b813675e007ba8`

### Public API Format

The public API format uses `&` as the field separator and standard URL encoding:

- **Separator**: `&` character  
- **String Encoding**: Standard URL quoting with safe characters `~()*!.'`
- **Usage**: Compatible with URL query parameters

Sources: [utils/pburl_decoder.py:72-76](), [utils/pburl_decoder.py:115-118]()

## Decoding Implementation

The decoding process parses the URL string and populates protobuf message fields through recursive consumption of encoded segments.

### Decoding Flow

```mermaid
graph TB
    INPUT["Protobuf-URL String"] --> SPLIT["Split by separator"]
    SPLIT --> PARSE["Parse each field"]
    
    PARSE --> EXTRACT["Extract field components"]
    EXTRACT --> NUM["Field Number"]
    EXTRACT --> TYPE["Type Code"]
    EXTRACT --> VAL["Value String"]
    
    PARSE --> VALIDATE["Validate field exists<br/>in protobuf descriptor"]
    VALIDATE --> SKIP["Skip unknown fields<br/>with warnings"]
    VALIDATE --> PROCESS["Process known fields"]
    
    PROCESS --> SIMPLE_DEC["Simple Type Decoding"]
    PROCESS --> STRING_DEC["String Decoding"]
    PROCESS --> BYTES_DEC["Bytes Decoding"]
    PROCESS --> MESSAGE_DEC["Message Decoding"]
    
    STRING_DEC --> UNESCAPE["Unescape based on separator"]
    BYTES_DEC --> B64_DEC["Base64 decode with padding"]
    MESSAGE_DEC --> RECURSIVE["Recursive decode<br/>nested message"]
    
    SIMPLE_DEC --> SET_FIELD["Set protobuf field"]
    UNESCAPE --> SET_FIELD
    B64_DEC --> SET_FIELD
    RECURSIVE --> SET_FIELD
```

Sources: [utils/pburl_decoder.py:41-94]()

### Core Decoding Functions

The implementation centers around two main functions:

- **`proto_url_decode(pburl, pbdesc, sep='!')`**: Main entry point that initializes decoding
- **`consume(obj, pb, sep)`**: Recursive function that processes field tokens and populates protobuf message

The `consume` function implements a state machine that:
1. Extracts field number, type, and value using regex parsing
2. Validates field existence in the protobuf descriptor
3. Handles repeated fields appropriately
4. Recursively processes nested messages

Sources: [utils/pburl_decoder.py:41-94]()

## Encoding Implementation

The encoding process traverses protobuf message fields and generates URL-safe string representations.

### Encoding Functions

```mermaid
graph LR
    MSG["Protobuf Message"] --> ENCODE["proto_url_encode()"]
    ENCODE --> PRODUCE["produce()"]
    
    PRODUCE --> ITERATE["Iterate message fields"]
    ITERATE --> REPEATED["Handle repeated fields"]
    ITERATE --> NESTED["Handle nested messages"]
    ITERATE --> SIMPLE["Handle simple types"]
    
    NESTED --> RECURSIVE["Recursive produce() call"]
    RECURSIVE --> COUNT["Prepend field count"]
    
    SIMPLE --> TYPE_ENC["Apply type-specific encoding"]
    TYPE_ENC --> FORMAT_FIELD["Format: {number}{type}{value}"]
    
    COUNT --> JOIN["Join with separator"]
    FORMAT_FIELD --> JOIN
    JOIN --> RESULT["Final URL string"]
```

Sources: [utils/pburl_decoder.py:101-128]()

The encoding system uses a reverse type mapping (`types_enc`) generated from the decoding type dictionary to convert protobuf field types back to single-character codes.

Sources: [utils/pburl_decoder.py:99]()

---

# Page: Architecture and Development

# Architecture and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extractors/__init__.py](extractors/__init__.py)
- [utils/common.py](utils/common.py)
- [utils/descpb_to_proto.py](utils/descpb_to_proto.py)
- [utils/nest_messages.py](utils/nest_messages.py)
- [views/fuzzer.ui](views/fuzzer.ui)

</details>



This document covers the internal architecture of pbtk, including its plugin system, data processing pipeline, and core infrastructure components. It explains how the various subsystems work together to extract, process, and utilize protobuf definitions.

For information about using the plugin system to add new extractors or transports, see the Plugin System section below. For details about the user-facing GUI workflow, see [GUI Workflow](#2.1). For information about the specific extraction methods, see [Extraction Methods](#3).

## Core Architecture Overview

The pbtk system is built around a plugin-based architecture with centralized data processing and external tool integration:

```mermaid
graph TB
    subgraph "Plugin Registration Layer"
        REG["@register_extractor<br/>@register_transport<br/>Decorator System"]
        EXT_DICT["extractors OrderedDict<br/>transports OrderedDict"]
    end
    
    subgraph "Core Processing Infrastructure"
        COMMON["utils/common.py<br/>BASE_PATH management<br/>assert_installed()<br/>load_proto_msgs()"]
        NEST["utils/nest_messages.py<br/>nest_and_print_to_files()<br/>merge_and_rename()"]
        DESC["utils/descpb_to_proto.py<br/>descpb_to_proto()<br/>FileDescriptor → .proto"]
    end
    
    subgraph "External Tool Integration"
        PROTOC["protoc compiler<br/>utils/external/protoc"]
        DEX2JAR["dex2jar converter<br/>utils/external/dex2jar"]
        JAD["JAD decompiler<br/>utils/external/jad"]
    end
    
    subgraph "Data Storage System"
        PROTOS["~/.pbtk/protos/<br/>Extracted .proto files"]
        ENDPOINTS["~/.pbtk/endpoints/<br/>JSON endpoint configs"]
        TEMP["TemporaryDirectory<br/>protoc compilation"]
    end
    
    subgraph "GUI Framework"
        FUZZER["views/fuzzer.ui<br/>QTreeWidget pbTree<br/>QTabWidget tabs"]
        MYFRAME["MyFrame custom widget<br/>Interactive visualization"]
    end
    
    REG --> EXT_DICT
    EXT_DICT --> COMMON
    COMMON --> NEST
    NEST --> DESC
    
    COMMON --> PROTOC
    COMMON --> DEX2JAR  
    COMMON --> JAD
    
    COMMON --> PROTOS
    COMMON --> ENDPOINTS
    COMMON --> TEMP
    
    FUZZER --> COMMON
    MYFRAME --> FUZZER
    
    PROTOC --> TEMP
    TEMP --> COMMON
```

**Sources:** [utils/common.py:1-264](), [utils/nest_messages.py:1-262](), [utils/descpb_to_proto.py:1-242](), [views/fuzzer.ui:1-287]()

## Plugin Registration System

The plugin system uses Python decorators to register extractors and transports into centralized dictionaries. This allows for modular extension of pbtk's capabilities:

```mermaid
graph LR
    subgraph "Plugin Decorator Implementation"
        REG_EXT["register_extractor(**kwargs)<br/>def register_extractor_decorate(func)"]
        REG_TRANS["register_transport(**kwargs)<br/>def register_transport_decorate(func)"]
    end
    
    subgraph "Plugin Storage"
        EXT_DICT["extractors = OrderedDict()<br/>extractors[name] = {'func': func, **kwargs}"]
        TRANS_DICT["transports = OrderedDict()<br/>transports[name] = {'func': func, **kwargs}"]
    end
    
    subgraph "Plugin Metadata"
        EXT_META["name, desc, pick_url<br/>depends (for assert_installed)"]
        TRANS_META["name, desc, ui_tab<br/>ui_data_form, enforce_int_parameter"]
    end
    
    REG_EXT --> EXT_DICT
    REG_TRANS --> TRANS_DICT
    EXT_META --> EXT_DICT
    TRANS_META --> TRANS_DICT
    
    subgraph "Plugin Execution"
        MAIN["extractor_main(extractor)<br/>CLI entry point"]
        ASSERT["assert_installed(modules, binaries)<br/>Dependency checking"]
    end
    
    EXT_DICT --> MAIN
    EXT_DICT --> ASSERT
```

The `register_extractor` decorator accepts these parameters:
- `name`: Internal identifier for the extractor
- `desc`: Human-readable description for GUI display  
- `pick_url`: Boolean indicating if extractor accepts URLs vs files
- `depends`: Dictionary for `assert_installed()` dependency checking

The `register_transport` decorator accepts:
- `name`: Internal identifier for JSON data files
- `desc`: Description for GUI protocol selection
- `ui_tab`: Tab name in fuzzer GUI
- `ui_data_form`: Description of protocol data format
- `enforce_int_parameter`: Whether protocol data keys must be integers

**Sources:** [utils/common.py:47-72](), [utils/common.py:249-264]()

## Data Processing Pipeline

The data processing pipeline transforms raw extracted protobuf metadata into organized `.proto` files through a multi-stage process:

### Stage 1: Message Nesting and Organization

```mermaid
flowchart TD
    INPUT["Raw Message Objects<br/>msg_path_to_obj dict<br/>msg_to_referrers dict"]
    
    NEST_FUNC["nest_and_print_to_files()<br/>msg_path_to_obj, msg_to_referrers"]
    
    subgraph "Nesting Logic"
        MERGE["merge_and_rename()<br/>Single referrer in same package"]
        FIX_NAMING["fix_naming()<br/>Update references and imports"]
        ENUM_DEDUP["Enum field deduplication<br/>enumfield_to_enums dict"]
    end
    
    subgraph "File Organization"
        PATH_TO_FILE["path_to_file OrderedDict<br/>FileDescriptorProto objects"]
        PATH_TO_DEFINES["path_to_defines defaultdict<br/>Message definition tracking"]
    end
    
    OUTPUT["Generated .proto files<br/>With proper nesting and imports"]
    
    INPUT --> NEST_FUNC
    NEST_FUNC --> MERGE
    MERGE --> FIX_NAMING
    FIX_NAMING --> ENUM_DEDUP
    ENUM_DEDUP --> PATH_TO_FILE
    PATH_TO_FILE --> PATH_TO_DEFINES
    PATH_TO_DEFINES --> OUTPUT
```

**Sources:** [utils/nest_messages.py:21-178](), [utils/nest_messages.py:180-224](), [utils/nest_messages.py:230-260]()

### Stage 2: Proto File Generation

```mermaid
flowchart TD
    FDP["FileDescriptorProto<br/>Structured protobuf metadata"]
    
    DESCPB["descpb_to_proto(desc)<br/>Main conversion function"]
    
    subgraph "Conversion Components"
        SYNTAX["Syntax declaration<br/>proto2/proto3"]
        PACKAGE["Package declaration<br/>desc.package"]
        IMPORTS["Import statements<br/>desc.dependency"]
        PARSE_MSG["parse_msg(desc, scopes, syntax)<br/>Recursive message parsing"]
    end
    
    subgraph "Field Processing"
        FMT_FIELD["fmt_field(field, scopes, blocks, syntax)<br/>Field formatting"]
        FMT_VALUE["fmt_value(val, options, desc)<br/>Value formatting"]
        MIN_NAME["min_name(name, scopes)<br/>Optimal type name resolution"]
    end
    
    PROTO_OUTPUT["Generated .proto file content<br/>Human-readable format"]
    
    FDP --> DESCPB
    DESCPB --> SYNTAX
    DESCPB --> PACKAGE  
    DESCPB --> IMPORTS
    DESCPB --> PARSE_MSG
    
    PARSE_MSG --> FMT_FIELD
    FMT_FIELD --> FMT_VALUE
    FMT_FIELD --> MIN_NAME
    
    SYNTAX --> PROTO_OUTPUT
    PACKAGE --> PROTO_OUTPUT
    IMPORTS --> PROTO_OUTPUT
    FMT_FIELD --> PROTO_OUTPUT
```

**Sources:** [utils/descpb_to_proto.py:29-48](), [utils/descpb_to_proto.py:50-111](), [utils/descpb_to_proto.py:134-183]()

## External Tool Integration

pbtk integrates with several external tools through subprocess execution and path management:

| Tool | Purpose | Path Configuration | Usage |
|------|---------|-------------------|-------|
| `protoc` | Compile `.proto` files to Python classes | `utils/external/protoc/protoc` | `load_proto_msgs()` function |
| `dex2jar` | Convert DEX files to JAR format | `utils/external/dex2jar/d2j-dex2jar.sh` | Java extractor preprocessing |
| `jad` | Decompile Java bytecode to source | `utils/external/jad/jad` | Java extractor analysis |

### Tool Path Resolution

```mermaid
graph TD
    PLATFORM["platform detection<br/>win32, darwin, linux"]
    ARCH["architecture detection<br/>64bit vs 32bit"]
    
    subgraph "Path Construction"
        EXTERNAL["Path(dirname(realpath(__file__))) / 'external'"]
        PROTOC_PATH["protoc + platform suffix<br/>.exe for win32, _osx for darwin"]
        DEX2JAR_PATH["d2j-dex2jar + platform extension<br/>.bat for win32, .sh otherwise"]
        JAD_PATH["jad + platform suffix<br/>.exe for win32, _osx for darwin"]
    end
    
    subgraph "Tool Execution"
        SUBPROCESS["subprocess.run(args, stderr=PIPE)<br/>Error handling via returncode"]
        TEMPDIR["TemporaryDirectory<br/>Isolated compilation environment"]
    end
    
    PLATFORM --> PROTOC_PATH
    PLATFORM --> DEX2JAR_PATH
    PLATFORM --> JAD_PATH
    ARCH --> PROTOC_PATH
    
    EXTERNAL --> PROTOC_PATH
    EXTERNAL --> DEX2JAR_PATH
    EXTERNAL --> JAD_PATH
    
    PROTOC_PATH --> SUBPROCESS
    SUBPROCESS --> TEMPDIR
```

**Sources:** [utils/common.py:30-42](), [utils/common.py:170-199]()

## File System Organization

pbtk uses a structured directory layout for data storage with platform-specific base paths:

```mermaid
graph TD
    subgraph "Platform Detection"
        PLATFORM_CHECK["platform != 'win32'"]
        UNIX_PATH["Path(environ['HOME']) / '.pbtk'"]
        WIN_PATH["Path(environ['APPDATA']) / 'pbtk'"]
    end
    
    subgraph "Directory Structure"
        BASE_PATH["BASE_PATH<br/>Platform-specific root"]
        PROTOS_DIR["BASE_PATH / 'protos'<br/>Extracted .proto definitions"]
        ENDPOINTS_DIR["BASE_PATH / 'endpoints'<br/>JSON endpoint configurations"]
    end
    
    subgraph "Data Management Functions"
        INSERT_ENDPOINT["insert_endpoint(base_path, obj)<br/>Merge and store endpoint configs"]
        EXTRACTOR_SAVE["extractor_save(base_path, folder, outputs)<br/>Save extractor results"]
        MAKEDIRS["makedirs(exist_ok=True)<br/>Directory creation"]
    end
    
    PLATFORM_CHECK --> UNIX_PATH
    PLATFORM_CHECK --> WIN_PATH
    UNIX_PATH --> BASE_PATH
    WIN_PATH --> BASE_PATH
    
    BASE_PATH --> PROTOS_DIR
    BASE_PATH --> ENDPOINTS_DIR
    
    PROTOS_DIR --> EXTRACTOR_SAVE
    ENDPOINTS_DIR --> INSERT_ENDPOINT
    MAKEDIRS --> PROTOS_DIR
    MAKEDIRS --> ENDPOINTS_DIR
```

### Endpoint Storage Format

Endpoints are stored as JSON files organized by hostname, with automatic merging of duplicate endpoints and data samples:

```mermaid
graph LR
    URL["endpoint URL<br/>urlparse(url).hostname"]
    
    subgraph "File Organization"
        HOSTNAME_JSON["hostname.json<br/>OrderedDict structure"]
        MERGE_LOGIC["Merge logic<br/>Same URL + pb_param"]
        SAMPLE_MERGE["Sample deduplication<br/>Protobuf-URL simplification"]
    end
    
    subgraph "JSON Structure"
        REQUEST["request object<br/>url, transport, pb_param, samples"]
        RESPONSE["response object<br/>Optional response data"]
        PROTO_META["proto_path, proto_msg<br/>Generated from .proto filename"]
    end
    
    URL --> HOSTNAME_JSON
    HOSTNAME_JSON --> MERGE_LOGIC
    MERGE_LOGIC --> SAMPLE_MERGE
    SAMPLE_MERGE --> REQUEST
    REQUEST --> RESPONSE
    REQUEST --> PROTO_META
```

**Sources:** [utils/common.py:21-28](), [utils/common.py:97-147](), [utils/common.py:212-245]()

## Protobuf Compilation System

The protobuf compilation system converts `.proto` files into Python classes for runtime use:

```mermaid
flowchart TD
    PROTO_PATH["proto_path<br/>Input .proto file"]
    
    subgraph "Import Resolution"
        PROTO_DIR["Path(proto_path).parent"]
        TO_IMPORT["to_import list<br/>Recursive import discovery"]
        IMPORT_REGEX["findall('import(?:\\s*weak|public)?\\s*\"(.+?)\"\\s*;')"]
    end
    
    subgraph "Protoc Execution"
        PROTOC_ARGS["[protoc, --proto_path, --python_out, proto_files]"]
        TEMPDIR["TemporaryDirectory<br/>Isolated compilation"]
        MODULE_IMPORT["import_module(module_name)<br/>Dynamic Python import"]
    end
    
    subgraph "Message Iteration"
        ITERATE_PROTO["iterate_proto_msg(module, base)<br/>Recursive class discovery"]
        GETMEMBERS["getmembers(module)<br/>isclass(cls) and issubclass(cls, Message)"]
        YIELD_MSGS["yield base + name, cls<br/>Fully qualified name mapping"]
    end
    
    PROTO_PATH --> PROTO_DIR
    PROTO_DIR --> TO_IMPORT
    TO_IMPORT --> IMPORT_REGEX
    IMPORT_REGEX --> PROTOC_ARGS
    
    PROTOC_ARGS --> TEMPDIR
    TEMPDIR --> MODULE_IMPORT
    MODULE_IMPORT --> ITERATE_PROTO
    
    ITERATE_PROTO --> GETMEMBERS
    GETMEMBERS --> YIELD_MSGS
```

The system also supports source info extraction for debugging:

```mermaid
graph LR
    RET_SOURCE_INFO["ret_source_info=True"]
    
    subgraph "Source Info Mode"
        INCLUDE_FLAGS["--include_source_info<br/>--include_imports<br/>-o desc_info"]
        FILE_DESC_SET["FileDescriptorSet.FromString(fd.read())<br/>Binary descriptor format"]
        YIELD_DESC["yield FileDescriptorSet, arg_proto_path"]
    end
    
    RET_SOURCE_INFO --> INCLUDE_FLAGS
    INCLUDE_FLAGS --> FILE_DESC_SET
    FILE_DESC_SET --> YIELD_DESC
```

**Sources:** [utils/common.py:150-209](), [utils/common.py:204-208]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/common.py](utils/common.py)

</details>



This document describes pbtk's plugin system architecture, including the registration mechanisms for extractor and transport plugins, core utility functions for protobuf handling, and the data processing pipeline that connects different system components.

For information about specific extraction methods, see [Extraction Methods](#3). For details about communication protocols, see [Communication Protocols](#4).

## Plugin Registration Architecture

The pbtk plugin system uses a decorator-based registration pattern to dynamically register extractor and transport plugins. The system maintains two primary plugin registries implemented as `OrderedDict` collections.

### Plugin Registry Design

```mermaid
graph TB
    subgraph "Plugin Decorators"
        REG_EXT["@register_extractor"]
        REG_TRANS["@register_transport"]
    end
    
    subgraph "Registry Storage"
        EXTRACTORS["extractors: OrderedDict"]
        TRANSPORTS["transports: OrderedDict"]
    end
    
    subgraph "Plugin Implementations"
        JAR_EXT["jar_extract.py"]
        WEB_EXT["web_extract.py"]
        BIN_EXT["from_binary.py"]
        RAW_POST["RawPOST"]
        B64_GET["Base64GET"]
        GMAPS_PRIV["GMapsAPIPrivate"]
        GMAPS_PUB["GMapsAPIPublic"]
    end
    
    subgraph "Plugin Metadata"
        EXT_META["name, desc, pick_url, depends"]
        TRANS_META["name, desc, ui_tab, ui_data_form"]
    end
    
    REG_EXT --> EXTRACTORS
    REG_TRANS --> TRANSPORTS
    
    JAR_EXT --> REG_EXT
    WEB_EXT --> REG_EXT
    BIN_EXT --> REG_EXT
    
    RAW_POST --> REG_TRANS
    B64_GET --> REG_TRANS
    GMAPS_PRIV --> REG_TRANS
    GMAPS_PUB --> REG_TRANS
    
    REG_EXT --> EXT_META
    REG_TRANS --> TRANS_META
```

Sources: [utils/common.py:47-72]()

The `register_extractor` decorator accepts metadata parameters including `name` (internal identifier), `desc` (GUI description), `pick_url` (whether to select URL vs file), and `depends` (dependency requirements). The `register_transport` decorator accepts `name`, `desc`, `ui_tab` (fuzzer GUI tab name), `ui_data_form` (protocol data description), and `enforce_int_parameter` (whether protocol data keys must be integers).

### Registration Implementation

```mermaid
graph LR
    subgraph "Decorator Pattern"
        FUNC["Plugin Function"]
        KWARGS["**kwargs metadata"]
        DECORATOR["register_*_decorate()"]
        REGISTRY["Plugin Registry"]
    end
    
    FUNC --> DECORATOR
    KWARGS --> DECORATOR
    DECORATOR --> REGISTRY
    
    subgraph "Registry Structure"
        NAME["'name': key"]
        ENTRY["{'func': function, **metadata}"]
    end
    
    REGISTRY --> NAME
    REGISTRY --> ENTRY
```

Sources: [utils/common.py:54-58](), [utils/common.py:68-72]()

Each registered plugin is stored with its function reference and all metadata parameters. The registry uses the plugin name as the key and stores a dictionary containing the function and metadata.

## Extractor Plugin System

Extractor plugins implement the core functionality for extracting protobuf definitions from different source types. Each extractor must be decorated with `@register_extractor` and implement a specific interface.

### Extractor Interface and Metadata

| Parameter | Type | Purpose |
|-----------|------|---------|
| `name` | string | Internal identifier for CLI and registry lookup |
| `desc` | string | Human-readable description for GUI display |
| `pick_url` | boolean | Whether extractor processes URLs vs files |
| `depends` | dict | Dependencies passed to `assert_installed()` |

Sources: [utils/common.py:49-53]()

### Extractor Data Flow

```mermaid
graph TB
    subgraph "Input Sources"
        FILE["File Input"]
        URL["URL Input"]
    end
    
    subgraph "Extractor Functions"
        EXTRACT_FUNC["extractor['func'](input)"]
    end
    
    subgraph "Output Processing"
        EXTRACTOR_SAVE["extractor_save()"]
        PROTO_FILES[".proto files"]
        ENDPOINT_SAMPLES[".sample files"]
    end
    
    subgraph "Storage Locations"
        PROTOS_DIR["~/.pbtk/protos/"]
        ENDPOINTS_DIR["~/.pbtk/endpoints/"]
    end
    
    FILE --> EXTRACT_FUNC
    URL --> EXTRACT_FUNC
    EXTRACT_FUNC --> EXTRACTOR_SAVE
    EXTRACTOR_SAVE --> PROTO_FILES
    EXTRACTOR_SAVE --> ENDPOINT_SAMPLES
    PROTO_FILES --> PROTOS_DIR
    ENDPOINT_SAMPLES --> ENDPOINTS_DIR
```

Sources: [utils/common.py:212-245](), [utils/common.py:249-264]()

The `extractor_save()` function processes extractor outputs, writing `.proto` files to the protos directory and converting `.sample` files to endpoint configurations. It also handles deduplication and merging of endpoint data.

## Transport Plugin System

Transport plugins define how protobuf data is transmitted over HTTP and other protocols. Each transport implements a specific encoding and transmission method.

### Transport Plugin Configuration

```mermaid
graph TB
    subgraph "Transport Metadata"
        NAME["name: protocol identifier"]
        DESC["desc: GUI description"]
        UI_TAB["ui_tab: fuzzer tab name"]
        UI_FORM["ui_data_form: data format desc"]
        INT_PARAM["enforce_int_parameter: bool"]
    end
    
    subgraph "Transport Functions"
        FUNC["transport function"]
        HTTP_REQ["HTTP request generation"]
        PROTO_ENCODE["protobuf encoding"]
    end
    
    subgraph "Protocol Examples"
        RAW["RawPOST: direct binary"]
        B64["Base64GET: URL encoded"]
        PRIV["GMapsAPIPrivate: ! separator"]
        PUB["GMapsAPIPublic: & separator"]
    end
    
    NAME --> FUNC
    DESC --> FUNC
    UI_TAB --> FUNC
    UI_FORM --> FUNC
    INT_PARAM --> FUNC
    
    FUNC --> HTTP_REQ
    FUNC --> PROTO_ENCODE
    
    HTTP_REQ --> RAW
    HTTP_REQ --> B64
    HTTP_REQ --> PRIV
    HTTP_REQ --> PUB
```

Sources: [utils/common.py:62-67]()

## Core Protobuf Processing

The plugin system relies on several core utilities for protobuf compilation and message handling.

### Protobuf Compilation Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        PROTO_PATH["proto_path input"]
        IMPORT_RESOLVE["Import resolution"]
        ARG_PROTO_PATH["arg_proto_path"]
        ARG_PROTO_FILES["arg_proto_files[]"]
    end
    
    subgraph "Protoc Execution"
        PROTOC_CMD["protoc command"]
        TEMP_DIR["TemporaryDirectory"]
        PYTHON_OUT["--python_out"]
        PROTO_PATH_ARG["--proto_path"]
    end
    
    subgraph "Module Import"
        MODULE_NAME["module_name generation"]
        DYNAMIC_IMPORT["import_module()"]
        MODULE_RELOAD["reload(module)"]
        PATH_MANIPULATION["sys.PATH manipulation"]
    end
    
    subgraph "Message Iteration"
        ITERATE_PROTO_MSG["iterate_proto_msg()"]
        MESSAGE_CLASSES["Message subclasses"]
        BASE_NAME["base + name"]
    end
    
    PROTO_PATH --> IMPORT_RESOLVE
    IMPORT_RESOLVE --> ARG_PROTO_PATH
    IMPORT_RESOLVE --> ARG_PROTO_FILES
    
    ARG_PROTO_PATH --> PROTOC_CMD
    ARG_PROTO_FILES --> PROTOC_CMD
    PROTOC_CMD --> TEMP_DIR
    PROTOC_CMD --> PYTHON_OUT
    PROTOC_CMD --> PROTO_PATH_ARG
    
    PYTHON_OUT --> MODULE_NAME
    MODULE_NAME --> DYNAMIC_IMPORT
    DYNAMIC_IMPORT --> MODULE_RELOAD
    MODULE_RELOAD --> PATH_MANIPULATION
    
    PATH_MANIPULATION --> ITERATE_PROTO_MSG
    ITERATE_PROTO_MSG --> MESSAGE_CLASSES
    MESSAGE_CLASSES --> BASE_NAME
```

Sources: [utils/common.py:150-208]()

The `load_proto_msgs()` function implements a complete protobuf compilation pipeline. It resolves import dependencies, executes `protoc` to generate Python classes, dynamically imports the resulting modules, and recursively iterates through message classes to yield name-class pairs.

### Endpoint Management

```mermaid
graph TB
    subgraph "Endpoint Storage"
        OBJ["endpoint object"]
        URL_PARSE["urlparse(url)"]
        HOSTNAME["hostname.json"]
        BASE_PATH["base_path"]
    end
    
    subgraph "Merging Logic"
        EXISTING_JSON["existing JSON data"]
        URL_MATCH["URL matching"]
        PB_PARAM_MATCH["pb_param matching"]
        SAMPLE_MERGE["sample merging"]
    end
    
    subgraph "Sample Processing"
        PBURL_PRIVATE["pburl_private transport"]
        LITE_SAMPLES["simplified samples"]
        REGEX_SUB["regex substitution"]
        DEDUP["deduplication"]
    end
    
    OBJ --> URL_PARSE
    URL_PARSE --> HOSTNAME
    HOSTNAME --> BASE_PATH
    
    BASE_PATH --> EXISTING_JSON
    EXISTING_JSON --> URL_MATCH
    URL_MATCH --> PB_PARAM_MATCH
    PB_PARAM_MATCH --> SAMPLE_MERGE
    
    SAMPLE_MERGE --> PBURL_PRIVATE
    PBURL_PRIVATE --> LITE_SAMPLES
    LITE_SAMPLES --> REGEX_SUB
    REGEX_SUB --> DEDUP
```

Sources: [utils/common.py:97-146]()

The `insert_endpoint()` function handles endpoint configuration storage and merging. It organizes endpoints by hostname, merges duplicate entries based on URL and protobuf parameters, and implements special handling for `pburl_private` transport sample simplification using regex patterns.

## System Configuration and External Tools

The plugin system integrates with external tools and manages system-wide configuration.

### Path Configuration and External Tools

| Tool | Purpose | Platform Variants |
|------|---------|------------------|
| `protoc` | Protobuf compiler | Windows (.exe), macOS (_osx), Linux (arch-specific) |
| `dex2jar` | DEX to JAR conversion | Windows (.bat), Unix (.sh) |
| `jad` | Java decompiler | Windows (.exe), macOS (_osx), Linux (default) |

Sources: [utils/common.py:32-37]()

### Storage Directory Structure

```mermaid
graph TB
    subgraph "Base Directory"
        BASE_PATH["~/.pbtk/ (Unix) or %APPDATA%/pbtk (Windows)"]
    end
    
    subgraph "Subdirectories"
        PROTOS["protos/"]
        ENDPOINTS["endpoints/"]
    end
    
    subgraph "Content Organization"
        PROTO_FILES[".proto definition files"]
        ENDPOINT_JSON["hostname.json endpoint configs"]
        FOLDER["extractor-specific folders"]
    end
    
    BASE_PATH --> PROTOS
    BASE_PATH --> ENDPOINTS
    
    PROTOS --> PROTO_FILES
    PROTOS --> FOLDER
    ENDPOINTS --> ENDPOINT_JSON
```

Sources: [utils/common.py:23-28]()

The system creates a standardized directory structure under `~/.pbtk/` for storing extracted protobuf definitions and endpoint configurations. This provides a consistent location for plugin outputs and enables sharing between different system components.

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extractors/__init__.py](extractors/__init__.py)
- [utils/descpb_to_proto.py](utils/descpb_to_proto.py)
- [utils/nest_messages.py](utils/nest_messages.py)
- [views/fuzzer.ui](views/fuzzer.ui)

</details>



The data processing pipeline is responsible for transforming extracted protobuf message definitions into organized, readable `.proto` files. This system takes the raw output from extractors (see [Extraction Methods](#3)) and processes it through nesting algorithms, name resolution, and file organization to produce well-structured protobuf schema definitions.

For information about how these processed `.proto` files are used for API communication, see [Communication Protocols](#4). For details on the plugin registration system that coordinates this pipeline, see [Plugin System](#5.1).

## Pipeline Overview

The data processing pipeline consists of two main stages: message organization and proto file generation. The primary entry point is the `nest_and_print_to_files` function which coordinates the entire transformation process.

**Pipeline Flow Diagram**

```mermaid
flowchart TD
    Extractors["Extractor Output"] --> MsgPathObj["msg_path_to_obj<br/>Message definitions"]
    Extractors --> MsgRefs["msg_to_referrers<br/>Reference relationships"]
    
    MsgPathObj --> NestProcess["nest_and_print_to_files()"]
    MsgRefs --> NestProcess
    
    NestProcess --> Groups["Process Groups<br/>Merge group types first"]
    Groups --> SingleRef["Handle Single References<br/>Same package nesting"]
    SingleRef --> Conflicts["Resolve Conflicts<br/>Circular imports, enum duplicates"]
    Conflicts --> Naming["Fix Naming<br/>Uppercase enforcement"]
    
    Naming --> FileOrg["File Organization<br/>path_to_file mapping"]
    FileOrg --> ProtoConv["descpb_to_proto()<br/>ASCII conversion"]
    
    ProtoConv --> ProtoFiles["Generated .proto files<br/>With headers and imports"]
```

Sources: [utils/nest_messages.py:21-178]()

## Message Nesting and Organization

The nesting algorithm processes extracted messages to recreate proper protobuf hierarchical structure. Messages are nested based on reference patterns and package relationships.

**Nesting Decision Logic**

```mermaid
flowchart TD
    StartMsg["Message with referrers"] --> IsGroup{"is_group?"}
    
    IsGroup -->|Yes| DoMerge["merge_and_rename()"]
    IsGroup -->|No| CheckRefs["Check reference patterns"]
    
    CheckRefs --> SingleRef{"Single referrer?"}
    SingleRef -->|No| CheckPkg["Multiple referrers<br/>Add to mergeable"]
    SingleRef -->|Yes| SamePkg{"Same package?"}
    
    SamePkg -->|Yes| CheckSubclass{"Subclass pattern?"}
    SamePkg -->|No| CheckPkg
    
    CheckSubclass -->|Valid| DoMerge
    CheckSubclass -->|Invalid| CheckPkg
    
    CheckPkg --> DeferMerge["Defer to conflict resolution"]
    DoMerge --> UpdateState["Update msg_to_topmost<br/>msg_to_newloc<br/>fix_naming()"]
```

The key functions involved are:

- `merge_and_rename()` - Performs the actual nesting operation [utils/nest_messages.py:180-223]()
- `fix_naming()` - Recursively updates references and imports [utils/nest_messages.py:230-259]()
- Package detection via `get_pkg()` lambda [utils/nest_messages.py:261]()

Sources: [utils/nest_messages.py:27-94](), [utils/nest_messages.py:180-259]()

## Conflict Resolution

The pipeline handles several types of conflicts that can arise during message organization:

| Conflict Type | Detection Method | Resolution Strategy |
|---------------|------------------|-------------------|
| Circular Imports | `msg in msg_to_imports[top_referrer]` | Force merge into single file |
| Duplicate Enum Fields | `enumfield_to_enums` tracking | Rename with underscore suffix |
| Name Conflicts | Collision detection in `other_names` | Underscore suffix iteration |
| Subclass Validation | `$` pattern matching | Parent-child name consistency |

**Conflict Resolution Loop**

```mermaid
flowchart TD
    StillMerge["still_to_merge = True"] --> WhileLoop{"while still_to_merge"}
    
    WhileLoop -->|False| Complete["Conflict resolution complete"]
    WhileLoop -->|True| CheckMergeable["Iterate mergeable messages"]
    
    CheckMergeable --> CheckCircular{"Circular import<br/>detected?"}
    CheckCircular -->|Yes| ForceMerge["Force merge via<br/>merge_and_rename()"]
    CheckCircular -->|No| CheckEnums{"Duplicate enum<br/>fields?"}
    
    CheckEnums -->|Yes| ForceMerge
    CheckEnums -->|No| NextMsg["Continue to next message"]
    
    ForceMerge --> UpdateFlag["still_to_merge = True<br/>Remove from mergeable"]
    UpdateFlag --> WhileLoop
    NextMsg --> WhileLoop
```

Sources: [utils/nest_messages.py:95-124]()

## Proto File Generation

The final stage converts organized message structures into readable `.proto` files using the `descpb_to_proto` module.

**File Organization Structure**

```mermaid
flowchart TD
    TopLevel["Top-level messages<br/>(not in msg_to_topmost)"] --> CreateFile["Create FileDescriptorProto"]
    
    CreateFile --> SetMeta["Set file metadata<br/>syntax, package, name"]
    SetMeta --> AddImports["Process msg_to_imports<br/>Add dependency paths"]
    AddImports --> AddMsgs["Add message_type/enum_type"]
    
    AddMsgs --> PathToFile["path_to_file OrderedDict"]
    PathToFile --> DescPbConvert["descpb_to_proto(file_obj)"]
    
    DescPbConvert --> AddHeaders["Add file headers<br/>Message list comments"]
    AddHeaders --> YieldProto["Yield (name, proto_content)"]
```

The `descpb_to_proto()` function handles the ASCII conversion with several formatting improvements:

- Enum/message declaration ordering based on first use [utils/descpb_to_proto.py:58-70]()
- Minimal name resolution to avoid full qualified names [utils/descpb_to_proto.py:195-204]()
- Proper indentation and block wrapping [utils/descpb_to_proto.py:206-221]()
- Field formatting with default values and options [utils/descpb_to_proto.py:134-183]()

Sources: [utils/nest_messages.py:143-178](), [utils/descpb_to_proto.py:29-48]()

## State Management Data Structures

The pipeline maintains several key data structures to track message relationships and transformations:

| Data Structure | Type | Purpose |
|---------------|------|---------|
| `msg_to_topmost` | `OrderedDict` | Maps nested messages to their top-level parent |
| `msg_to_newloc` | `dict` | Maps original paths to new nested locations |
| `newloc_to_msg` | `dict` | Reverse mapping for location lookups |
| `msg_to_imports` | `defaultdict(list)` | Tracks import dependencies per message |
| `path_to_file` | `OrderedDict` | Maps file paths to `FileDescriptorProto` objects |
| `path_to_defines` | `defaultdict(list)` | Lists messages defined in each file |

**State Update Flow During Nesting**

```mermaid
sequenceDiagram
    participant Pipeline as "nest_and_print_to_files"
    participant Merge as "merge_and_rename"
    participant Fix as "fix_naming"
    participant State as "State Variables"
    
    Pipeline->>Merge: Call with msg, referrer
    Merge->>State: Update msg_obj.name (capitalize)
    Merge->>State: Add nested message to referrer_obj
    Merge->>Fix: Call fix_naming for references
    
    Fix->>State: Set msg_to_topmost[orig_path] = top_path
    Fix->>State: Set msg_to_newloc[orig_path] = new_path
    Fix->>State: Update msg_path_to_obj[orig_path] = nested
    Fix->>State: Update field.type_name references
    Fix->>State: Add imports to msg_to_imports
    
    Fix->>Fix: Recursive call for children
    Fix->>Pipeline: Return updated state
```

Sources: [utils/nest_messages.py:22-26](), [utils/nest_messages.py:230-259]()

---

# Page: External Tool Integration

# External Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/external/dex2jar/d2j-dex2jar.bat](utils/external/dex2jar/d2j-dex2jar.bat)
- [utils/external/dex2jar/d2j-dex2jar.sh](utils/external/dex2jar/d2j-dex2jar.sh)
- [utils/java_wrapper.py](utils/java_wrapper.py)

</details>



This document describes how pbtk integrates with external command-line tools and third-party software to perform specialized tasks like decompilation, file format conversion, and browser automation. The integration layer provides a unified interface to these external dependencies while handling error conditions and tool-specific configurations.

For information about the plugin system that registers these integrations, see [Plugin System](#5.1). For details about data processing after tool execution, see [Data Processing Pipeline](#5.2).

## Tool Integration Architecture

The external tool integration system is designed around subprocess execution with proper error handling and temporary file management. The primary integration points are centralized in the Java wrapper system and common utilities.

```mermaid
graph TD
    subgraph "pbtk Core System"
        JarWrapper["JarWrapper"]
        ClassWrapper["ClassWrapper"]
        CommonUtils["utils.common"]
    end
    
    subgraph "External Tools"
        Dex2Jar["dex2jar<br/>DEX → JAR conversion"]
        JAD["JAD Decompiler<br/>Java bytecode → source"]
        Protoc["protoc<br/>Proto compilation"]
        Chrome["Chrome Browser<br/>Web automation"]
    end
    
    subgraph "File System"
        TempDir["TemporaryDirectory<br/>Isolated workspace"]
        InputFiles["Input Files<br/>APK, JAR, DEX"]
        OutputFiles["Decompiled Sources<br/>.java files"]
    end
    
    JarWrapper --> Dex2Jar
    JarWrapper --> TempDir
    ClassWrapper --> JAD
    ClassWrapper --> TempDir
    CommonUtils --> Protoc
    CommonUtils --> Chrome
    
    InputFiles --> JarWrapper
    Dex2Jar --> TempDir
    JAD --> OutputFiles
    TempDir --> OutputFiles
    
    style JarWrapper fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ClassWrapper fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [utils/java_wrapper.py:16-26](), [utils/java_wrapper.py:90-109]()

## Java/Android Development Tools

The system integrates with specialized tools for Java and Android reverse engineering. The `JarWrapper` class serves as the primary interface for handling different Java archive formats.

### DEX to JAR Conversion

The dex2jar tool converts Android DEX files to standard JAR format for further processing:

```mermaid
sequenceDiagram
    participant JW as "JarWrapper"
    participant FS as "File System"
    participant D2J as "dex2jar"
    participant TD as "TempDir"
    
    JW->>FS: "Read input file"
    FS-->>JW: "File bytes"
    
    Note over JW: "Check magic bytes"
    JW->>JW: "fd.read(4) == b'dex\\n'"
    
    JW->>TD: "Create output path"
    JW->>D2J: "run([dex2jar, fname, '-f', '-o', new_jar])"
    D2J-->>TD: "classes-dex2jar.jar"
    
    JW->>JW: "fname = new_jar"
    JW->>FS: "Continue with JAR processing"
```

The conversion process is triggered automatically when DEX magic bytes are detected in the input file:

| Detection Method | Magic Bytes | Action |
|-----------------|-------------|--------|
| DEX File | `b'dex\n'` | Convert to JAR using dex2jar |
| JAR File | ZIP signature | Process directly |
| APK File | ZIP signature | Extract and process contents |

Sources: [utils/java_wrapper.py:27-32]()

### Java Bytecode Decompilation

The JAD decompiler converts Java bytecode back to readable source code with extensive command-line options for optimization:

```mermaid
graph LR
    subgraph "Input Processing"
        ClassFile[".class file<br/>Java bytecode"]
        InPath["inpath<br/>jar.name/cls.class"]
    end
    
    subgraph "JAD Execution"
        JadArgs["jad_args<br/>[-af, -b, -d, -dead, -f, -i, -ff, -noinner, -o, -r, -radix10, -lradix10, -s, .java]"]
        JadProcess["run(jad_args, timeout=5)"]
    end
    
    subgraph "Output Processing"
        JavaFile[".java file<br/>Decompiled source"]
        OutPath["outpath<br/>jar.name/cls.java"]
        RawContent["self.raw<br/>Source code string"]
    end
    
    ClassFile --> InPath
    InPath --> JadArgs
    JadArgs --> JadProcess
    JadProcess --> OutPath
    OutPath --> JavaFile
    JavaFile --> RawContent
    
    style JadProcess fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The decompilation process includes comprehensive error handling and source validation:

```mermaid
flowchart TD
    Start["ClassWrapper.__init__()"] --> CheckArgs["no_parse parameter?"]
    CheckArgs -->|Yes| NoFdArgs["Remove -af, add -nofd"]
    CheckArgs -->|No| StandardArgs["Standard JAD arguments"]
    
    NoFdArgs --> Execute["run(jad_args, timeout=5)"]
    StandardArgs --> Execute
    
    Execute --> CheckOutput["exists(outpath)?"]
    CheckOutput -->|No| EmptyRaw["self.raw = ''"]
    CheckOutput -->|Yes| ReadFile["Read .java file"]
    
    ReadFile --> ValidateSource["Validate source completeness"]
    ValidateSource --> TruncatedCheck["endswith('\\n}')?"]
    TruncatedCheck -->|No| EmptyRaw
    TruncatedCheck -->|Yes| InterfaceCheck["Interface/abstract class?"]
    
    InterfaceCheck -->|Yes| EmptyRaw
    InterfaceCheck -->|No| ParseCode["Parse annotations and methods"]
    
    EmptyRaw --> End["Return ClassWrapper"]
    ParseCode --> End
    
    style Execute fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [utils/java_wrapper.py:90-118](), [utils/java_wrapper.py:95-102]()

## Decompilation Pipeline Integration

The decompilation system processes Java classes through multiple stages, handling method extraction, annotation parsing, and call graph analysis.

### Method Parsing and Code Analysis

The `ClassWrapper` performs sophisticated parsing of decompiled Java source to extract method signatures, local calls, and external method references:

```mermaid
graph TD
    subgraph "Source Code Analysis"
        RawSource["self.raw<br/>Decompiled Java source"]
        LineParser["Line-by-line parsing<br/>Track indentation levels"]
        MethodDetection["Method signature detection<br/>funcline regex pattern"]
    end
    
    subgraph "Call Analysis"
        LocalCalls["method_loc_calls<br/>Local method invocations"]
        ExternalCalls["method_calls<br/>External method calls"]
        JadAnnotations["self.annotes<br/>JAD method signatures"]
    end
    
    subgraph "Code Structure"
        MethodBounds["method_bounds<br/>Method start/end positions"]
        CondBounds["cond_bounds<br/>Conditional block ranges"]
        MethodCache["method_cache<br/>Cached method code"]
    end
    
    RawSource --> LineParser
    LineParser --> MethodDetection
    MethodDetection --> LocalCalls
    MethodDetection --> ExternalCalls
    
    JadAnnotations --> LocalCalls
    JadAnnotations --> ExternalCalls
    
    MethodDetection --> MethodBounds
    MethodDetection --> CondBounds
    MethodBounds --> MethodCache
    
    style LineParser fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MethodCache fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The system tracks multiple data structures during parsing:

| Data Structure | Purpose | Key Information |
|----------------|---------|-----------------|
| `method_cache` | Store complete method code | Code, local calls, global calls |
| `method_calls` | External method invocations | Position-mapped call signatures |
| `method_loc_calls` | Local method invocations | Position-mapped local calls |
| `method_bounds` | Method location tracking | Start/end positions in source |
| `cond_bounds` | Conditional block tracking | Block boundaries for analysis |

Sources: [utils/java_wrapper.py:158-259]()

## Error Handling and Tool Resilience

The external tool integration includes comprehensive error handling to manage tool failures, timeouts, and missing dependencies.

### Timeout and Process Management

Critical operations are protected with timeout mechanisms to prevent hanging on problematic inputs:

```mermaid
sequenceDiagram
    participant CW as "ClassWrapper"
    participant JAD as "JAD Process"
    participant TO as "Timeout Handler"
    participant FS as "File System"
    
    CW->>JAD: "run(jad_args, timeout=5)"
    
    alt "Normal completion"
        JAD-->>CW: "Process completed"
        CW->>FS: "Check output file exists"
        FS-->>CW: "File content or empty"
    else "Timeout expired"
        TO->>CW: "TimeoutExpired exception"
        CW->>CW: "print('(Jad timed out)')"
        CW->>FS: "Check output file exists"
        FS-->>CW: "self.raw = '' (empty)"
    end
```

### File Validation and Fallback Handling

The system validates tool outputs and provides graceful degradation when tools fail:

```mermaid
flowchart TD
    ToolExecution["External tool execution"] --> OutputCheck["Check output file exists"]
    OutputCheck -->|Missing| SetEmpty["self.raw = ''"]
    OutputCheck -->|Present| ReadContent["Read file content"]
    
    ReadContent --> ValidateContent["Validate content integrity"]
    ValidateContent --> TruncatedCheck["Check for truncation"]
    TruncatedCheck -->|Truncated| SetEmpty
    TruncatedCheck -->|Complete| InterfaceCheck["Check for interface/abstract"]
    
    InterfaceCheck -->|Interface| SetEmpty
    InterfaceCheck -->|Concrete| ProcessContent["Process valid content"]
    
    SetEmpty --> GracefulFallback["Continue with empty content"]
    ProcessContent --> SuccessfulProcessing["Full analysis available"]
    GracefulFallback --> SuccessfulProcessing
    
    style SetEmpty fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GracefulFallback fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [utils/java_wrapper.py:99-117]()

## Tool Configuration and Environment

The external tools are configured through path resolution and command-line argument construction, with platform-specific handling for different operating systems.

### Command Line Interface Construction

Each tool integration constructs appropriate command-line arguments based on the specific requirements:

| Tool | Primary Arguments | Special Handling |
|------|------------------|------------------|
| **dex2jar** | `[dex2jar, fname, '-f', '-o', new_jar]` | Force overwrite, output specification |
| **JAD** | `['-af', '-b', '-d', '-dead', '-f', '-i', '-ff', '-noinner', '-o', '-r', '-radix10', '-lradix10', '-s', '.java']` | Comprehensive decompilation options |
| **JAD (no-parse)** | `['-nofd']` replaces `['-af']` | Minimal parsing for performance |

The system includes cross-platform support through shell scripts and batch files for different operating systems, as evidenced by the dex2jar wrapper scripts.

Sources: [utils/java_wrapper.py:31](), [utils/java_wrapper.py:95-98](), [utils/external/dex2jar/d2j-dex2jar.sh:36](), [utils/external/dex2jar/d2j-dex2jar.bat:21]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document covers the licensing, development setup, dependencies, and project metadata for pbtk (Protocol Buffer Toolkit). For information about the overall system architecture and plugin system, see [Architecture and Development](#5). For details about external tool integration, see [External Tool Integration](#5.3).

## License

pbtk is licensed under the GNU General Public License version 3 (GPL-3.0). This is a copyleft license that ensures the software remains free and open source.

### License Details

| Aspect | Details |
|--------|---------|
| License Type | GNU General Public License v3.0 |
| Permissions | Commercial use, modification, distribution, patent use, private use |
| Conditions | License and copyright notice, state changes, disclose source, same license |
| Limitations | Liability, warranty |

The full license text is available in the project root and grants users the freedom to:
- Run the program for any purpose
- Study and modify the source code
- Redistribute copies
- Distribute modified versions

**Sources:** [LICENSE:1-675]()

## Project Structure and File Organization

The following diagram shows the key project files and their relationships to the codebase structure:

```mermaid
graph TB
    subgraph "Project Root"
        LICENSE["LICENSE<br/>GPL-3.0 license text"]
        GITIGNORE[".gitignore<br/>Python build artifacts<br/>__pycache__, *.pyc, *.log"]
    end
    
    subgraph "Source Code Organization"
        GUI["gui.py<br/>Main PyQt5 application<br/>Entry point"]
        EXTRACTORS["Extractor Modules<br/>jar_extract.py<br/>web_extract.py<br/>from_binary.py"]
        UTILS["utils/<br/>common.py<br/>Plugin registration<br/>Protobuf compilation"]
        VIEWS["views/<br/>fuzzer.py<br/>Interactive UI components"]
        TRANSPORTS["transports.py<br/>HTTP protocol handlers"]
    end
    
    subgraph "Runtime Data"
        PBTK_DIR["~/.pbtk/<br/>User data directory"]
        PROTOS["~/.pbtk/protos/<br/>Extracted .proto files"]
        ENDPOINTS["~/.pbtk/endpoints/<br/>API endpoint configs"]
    end
    
    LICENSE --> GUI
    GITIGNORE --> EXTRACTORS
    GITIGNORE --> VIEWS
    GITIGNORE --> UTILS
    
    GUI --> UTILS
    EXTRACTORS --> UTILS
    VIEWS --> UTILS
    TRANSPORTS --> UTILS
    
    UTILS --> PBTK_DIR
    EXTRACTORS --> PROTOS
    GUI --> ENDPOINTS
    
    style LICENSE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style UTILS fill:#e8f4f8,stroke:#1976d2,stroke-width:2px
    style PBTK_DIR fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Sources:** [LICENSE:1-675](), [.gitignore:1-5]()

## External Dependencies and Tool Integration

This diagram maps the natural language descriptions of external tools to their specific code integration points:

```mermaid
graph LR
    subgraph "System Dependencies"
        PYTHON["Python 3.x<br/>Runtime environment"]
        PYQT5["PyQt5<br/>GUI framework"]
        PROTOBUF["python-protobuf<br/>Message serialization"]
    end
    
    subgraph "Java Ecosystem Tools"
        JAVA_RT["Java Runtime<br/>JVM execution"]
        JAD["JAD Decompiler<br/>Bytecode analysis"]
        DEX2JAR["dex2jar<br/>Android DEX conversion"]
        PROTOC["protoc<br/>Protocol buffer compiler"]
    end
    
    subgraph "Browser Automation"
        CHROME["Chrome/Chromium<br/>Remote debugging API"]
        CHROMEDRIVER["WebDriver<br/>Browser control"]
    end
    
    subgraph "Code Integration Points"
        GUI_PY["gui.py<br/>PyQt5 main window<br/>QApplication"]
        JAVA_WRAPPER["java_wrapper.py<br/>JAD subprocess calls<br/>dex2jar execution"]
        WEB_EXTRACT["web_extract.py<br/>Chrome DevTools Protocol<br/>WebSocket automation"]
        COMMON_PY["utils/common.py<br/>protoc subprocess<br/>Message compilation"]
        TRANSPORTS_PY["transports.py<br/>HTTP requests<br/>urllib3/requests"]
    end
    
    PYTHON --> GUI_PY
    PYQT5 --> GUI_PY
    PROTOBUF --> COMMON_PY
    
    JAVA_RT --> JAVA_WRAPPER
    JAD --> JAVA_WRAPPER
    DEX2JAR --> JAVA_WRAPPER
    PROTOC --> COMMON_PY
    
    CHROME --> WEB_EXTRACT
    CHROMEDRIVER --> WEB_EXTRACT
    
    style GUI_PY fill:#e1f5fe,stroke:#1976d2,stroke-width:2px
    style JAVA_WRAPPER fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style WEB_EXTRACT fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    style COMMON_PY fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Sources:** [.gitignore:1-5]()

## Development Environment Setup

### Required Dependencies

| Category | Tool/Library | Purpose | Integration Point |
|----------|-------------|---------|-------------------|
| Python Runtime | Python 3.x | Core interpreter | All `.py` files |
| GUI Framework | PyQt5 | Desktop application UI | `gui.py` |
| Protobuf Support | python-protobuf | Message serialization | `utils/common.py` |
| Java Tools | Java Runtime (JRE/JDK) | Execute Java decompilers | `java_wrapper.py` |
| Decompilation | JAD decompiler | Java bytecode analysis | `java_wrapper.py` |
| Android Support | dex2jar | DEX to JAR conversion | `java_wrapper.py` |
| Protocol Buffers | protoc compiler | .proto file compilation | `utils/common.py` |
| Web Automation | Chrome/Chromium | Browser automation | `web_extract.py` |

### Build Artifacts and Ignoring

The project uses standard Python build artifact patterns:

```mermaid
graph TB
    subgraph "Ignored Artifacts"
        PYCACHE["__pycache__/<br/>Python bytecode cache<br/>Generated at runtime"]
        PYCODE["*.py[cod]<br/>Compiled Python files<br/>.pyc, .pyo, .pyd"]
        LOGS["*.log<br/>Application log files<br/>Runtime debugging"]
        GSTREAM[".goutputstream-*<br/>GNOME temp files<br/>File operation artifacts"]
    end
    
    subgraph "Source Control"
        GITIGNORE[".gitignore<br/>Artifact exclusion rules"]
    end
    
    GITIGNORE --> PYCACHE
    GITIGNORE --> PYCODE
    GITIGNORE --> LOGS
    GITIGNORE --> GSTREAM
    
    style GITIGNORE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [.gitignore:1-5]()

## Data Storage Locations

pbtk uses a user-specific directory structure for storing extracted protobuf definitions and endpoint configurations:

### Directory Structure

| Path | Purpose | Created By |
|------|---------|------------|
| `~/.pbtk/` | Main user data directory | Core application initialization |
| `~/.pbtk/protos/` | Extracted .proto files | Extractor plugins |
| `~/.pbtk/endpoints/` | API endpoint configurations | GUI workflow |

This structure allows multiple users on the same system to maintain separate pbtk configurations and extracted data without conflicts.

**Sources:** [.gitignore:1-5]()
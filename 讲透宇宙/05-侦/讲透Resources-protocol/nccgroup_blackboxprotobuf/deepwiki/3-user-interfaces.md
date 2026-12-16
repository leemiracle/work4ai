<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/blackboxprotobuf · page 3 User Interfaces · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-framework · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/src/ten_manager/src/designer/extensions/property.rs](core/src/ten_manager/src/designer/extensions/property.rs)
- [core/src/ten_manager/src/designer/graphs/auto_start.rs](core/src/ten_manager/src/designer/graphs/auto_start.rs)
- [core/src/ten_manager/src/designer/graphs/connections/add.rs](core/src/ten_manager/src/designer/graphs/connections/add.rs)
- [core/src/ten_manager/src/designer/graphs/connections/delete.rs](core/src/ten_manager/src/designer/graphs/connections/delete.rs)
- [core/src/ten_manager/src/designer/graphs/connections/msg_conversion/update.rs](core/src/ten_manager/src/designer/graphs/connections/msg_conversion/update.rs)
- [core/src/ten_manager/src/designer/graphs/nodes/add.rs](core/src/ten_manager/src/designer/graphs/nodes/add.rs)
- [core/src/ten_manager/src/designer/graphs/nodes/delete.rs](core/src/ten_manager/src/designer/graphs/nodes/delete.rs)
- [core/src/ten_manager/src/designer/graphs/nodes/replace.rs](core/src/ten_manager/src/designer/graphs/nodes/replace.rs)
- [core/src/ten_manager/src/designer/graphs/update.rs](core/src/ten_manager/src/designer/graphs/update.rs)
- [core/src/ten_manager/src/graph/connections/add.rs](core/src/ten_manager/src/graph/connections/add.rs)
- [core/src/ten_manager/src/graph/mod.rs](core/src/ten_manager/src/graph/mod.rs)
- [core/src/ten_manager/src/graph/nodes/add.rs](core/src/ten_manager/src/graph/nodes/add.rs)
- [core/src/ten_manager/tests/test_case/designer/graphs/update.rs](core/src/ten_manager/tests/test_case/designer/graphs/update.rs)
- [core/src/ten_manager/tests/test_case/graph/connection/add.rs](core/src/ten_manager/tests/test_case/graph/connection/add.rs)
- [core/src/ten_manager/tests/test_case/graph/connection/add_with_msg_conversion.rs](core/src/ten_manager/tests/test_case/graph/connection/add_with_msg_conversion.rs)
- [core/src/ten_manager/tests/test_case/graph/node/add.rs](core/src/ten_manager/tests/test_case/graph/node/add.rs)
- [core/src/ten_manager/tests/test_case/graph/node/delete.rs](core/src/ten_manager/tests/test_case/graph/node/delete.rs)
- [core/src/ten_manager/tests/test_case/graph/node/delete_validation.rs](core/src/ten_manager/tests/test_case/graph/node/delete_validation.rs)
- [core/src/ten_rust/src/graph/connection/mod.rs](core/src/ten_rust/src/graph/connection/mod.rs)
- [core/src/ten_rust/src/graph/graph_info.rs](core/src/ten_rust/src/graph/graph_info.rs)
- [core/src/ten_rust/src/graph/mod.rs](core/src/ten_rust/src/graph/mod.rs)
- [core/src/ten_rust/src/json_schema/data/property.schema.json](core/src/ten_rust/src/json_schema/data/property.schema.json)
- [core/src/ten_rust/src/pkg_info/predefined_graphs/mod.rs](core/src/ten_rust/src/pkg_info/predefined_graphs/mod.rs)
- [core/src/ten_rust/src/pkg_info/property/mod.rs](core/src/ten_rust/src/pkg_info/property/mod.rs)
- [core/src/ten_rust/tests/test_case/graph/exposed_message.rs](core/src/ten_rust/tests/test_case/graph/exposed_message.rs)
- [core/src/ten_rust/tests/test_case/graph/flatten_integration.rs](core/src/ten_rust/tests/test_case/graph/flatten_integration.rs)
- [core/src/ten_rust/tests/test_case/graph/graph_info.rs](core/src/ten_rust/tests/test_case/graph/graph_info.rs)
- [core/src/ten_rust/tests/test_case/graph/import_uri.rs](core/src/ten_rust/tests/test_case/graph/import_uri.rs)
- [core/src/ten_rust/tests/test_case/graph/mod.rs](core/src/ten_rust/tests/test_case/graph/mod.rs)
- [core/src/ten_rust/tests/test_case/graph/subgraph.rs](core/src/ten_rust/tests/test_case/graph/subgraph.rs)
- [core/src/ten_rust/tests/test_case/graph_check.rs](core/src/ten_rust/tests/test_case/graph_check.rs)
- [core/src/ten_rust/tests/test_case/pkg_info/property/mod.rs](core/src/ten_rust/tests/test_case/pkg_info/property/mod.rs)
- [docs/README-CN.md](docs/README-CN.md)
- [docs/README-ES.md](docs/README-ES.md)
- [docs/README-FR.md](docs/README-FR.md)
- [docs/README-IT.md](docs/README-IT.md)
- [docs/README-JP.md](docs/README-JP.md)
- [docs/README-KR.md](docs/README-KR.md)

</details>



This document introduces the fundamental concepts and architecture patterns of the TEN Framework. It provides a conceptual overview of how the framework structures AI agents through graphs, extensions, and message passing.

For detailed information about specific components:
- For runtime internals and multi-language bindings, see [TEN Runtime Architecture](#3.1)
- For graph definition, validation, and flattening, see [Graph System](#3.2)
- For extension development and base classes, see [Extension System](#3.3)
- For package lifecycle and dependency management, see [Package Management](#3.4)
- For configuration file structure and environment variables, see [Configuration System](#3.5)
- For message schemas and routing patterns, see [Message Types and Communication](#3.6)

---

## Graph-Based Composition Model

The TEN Framework structures AI agents using a **graph-based composition model** where extensions (modular components) are connected through explicit message flows. This architecture enables visual design, runtime flexibility, and clear data flow.

### Graph Structure

A graph consists of **nodes** and **connections**. Each graph is defined declaratively and can be validated, flattened, and executed by the TEN Runtime.

```mermaid
graph TB
    subgraph "Graph Definition"
        Nodes["nodes[]<br/>Extensions, Subgraphs, Selectors"]
        Connections["connections[]<br/>Message flows between nodes"]
        ExposedMessages["exposed_messages[]<br/>Cross-graph interfaces"]
        ExposedProps["exposed_properties[]<br/>Configuration interface"]
    end
    
    subgraph "Node Types"
        Extension["Extension Node<br/>name, addon, extension_group, app"]
        Subgraph["Subgraph Node<br/>name, resource.import_uri"]
        Selector["Selector Node<br/>name, strategy, conditions"]
    end
    
    subgraph "Connection Structure"
        Loc["loc<br/>Source location"]
        MsgFlows["cmd[], data[],<br/>audio_frame[], video_frame[]"]
        Dest["dest[]<br/>Target destinations"]
    end
    
    Nodes --> Extension
    Nodes --> Subgraph
    Nodes --> Selector
    
    Connections --> Loc
    Connections --> MsgFlows
    MsgFlows --> Dest
    
    style Nodes fill:#f9f9f9
    style Connections fill:#f9f9f9
```

**Graph Definition in Code**

The `Graph` struct represents the complete graph structure:

[core/src/ten_rust/src/graph/mod.rs:171-184]()

Key aspects:
- **nodes**: Array of `GraphNode` (Extension, Subgraph, or Selector)
- **connections**: Array of `GraphConnection` defining message flows
- **exposed_messages**: Optional interface for cross-graph communication
- **exposed_properties**: Optional configuration interface

Sources: [core/src/ten_rust/src/graph/mod.rs:171-184](), [README.md:58-60]()

---

## Nodes: Extensions, Subgraphs, and Selectors

### Extension Nodes

Extensions are the **executable units** in a graph. Each extension node references an addon (the implementation) and has a unique name within the graph.

```mermaid
graph LR
    ExtNode["Extension Node"]
    ExtNode --> Name["name<br/>Unique identifier in graph"]
    ExtNode --> Addon["addon<br/>Package providing implementation"]
    ExtNode --> ExtGroup["extension_group<br/>Optional grouping"]
    ExtNode --> App["app<br/>Optional URI for multi-app graphs"]
    ExtNode --> Property["property<br/>JSON configuration object"]
    
    style ExtNode fill:#f9f9f9
```

[core/src/ten_rust/src/graph/node/mod.rs:1-50]() defines `GraphNode::Extension` with fields: `name`, `addon`, `extension_group`, `app`, `property`.

**Example Extension Node:**
```json
{
  "type": "extension",
  "name": "llm_processor",
  "addon": "openai_chatgpt",
  "extension_group": "default_extension_group",
  "property": {
    "model": "gpt-4o",
    "temperature": 0.7
  }
}
```

### Subgraph Nodes

Subgraphs enable **compositional hierarchy** by embedding one graph within another. During flattening, subgraph nodes are replaced with their contained extensions, and all extension names are prefixed with the subgraph name.

[core/src/ten_rust/src/graph/subgraph.rs:1-200]() implements subgraph loading and flattening logic.

### Selector Nodes

Selectors implement **dynamic routing** by choosing among multiple candidate extensions based on runtime conditions. The selector mechanism supports strategies like `random` and `filter`.

[core/src/ten_rust/src/graph/selector.rs:1-150]() defines selector matching and expansion.

Sources: [core/src/ten_rust/src/graph/node/mod.rs:1-100](), [core/src/ten_rust/src/graph/subgraph.rs:1-200](), [core/src/ten_rust/src/graph/selector.rs:1-150]()

---

## Connections and Message Flows

Connections define how messages route between extensions. Each connection specifies:
- **loc**: The source location (extension, subgraph, or selector)
- **Message flows**: Separate arrays for `cmd`, `data`, `audio_frame`, `video_frame`
- **dest**: Array of destination locations for each message

### Connection Structure

```mermaid
graph TB
    Conn["GraphConnection"]
    
    Conn --> Loc["loc<br/>GraphLoc: app?, extension?, subgraph?, selector?"]
    Conn --> CmdFlows["cmd[]<br/>Command message flows"]
    Conn --> DataFlows["data[]<br/>Data message flows"]
    Conn --> AudioFlows["audio_frame[]<br/>Audio frame flows"]
    Conn --> VideoFlows["video_frame[]<br/>Video frame flows"]
    
    CmdFlows --> MsgFlow["GraphMessageFlow"]
    MsgFlow --> MsgName["name or names[]<br/>Message identifiers"]
    MsgFlow --> MsgDest["dest[]<br/>GraphDestination array"]
    MsgFlow --> Original["original_dest[]<br/>Pre-conversion destinations"]
    
    MsgDest --> DestLoc["loc<br/>Target GraphLoc"]
    MsgDest --> MsgConv["msg_conversion<br/>Optional transformation"]
    
    style Conn fill:#f9f9f9
    style MsgFlow fill:#f9f9f9
```

[core/src/ten_rust/src/graph/connection/mod.rs:1-100]() defines `GraphConnection` and `GraphMessageFlow`.

**Example Connection:**
```json
{
  "loc": {
    "extension": "stt_extension"
  },
  "data": [
    {
      "name": "text_data",
      "dest": [
        {
          "extension": "llm_processor"
        }
      ]
    }
  ]
}
```

### Message Routing Flow

```mermaid
graph LR
    SourceExt["Source Extension<br/>stt_extension"]
    TargetExt1["Target Extension 1<br/>llm_processor"]
    TargetExt2["Target Extension 2<br/>logger"]
    
    SourceExt -->|"text_data"| TargetExt1
    SourceExt -->|"text_data"| TargetExt2
    
    TargetExt1 -->|"llm_response"| OutputExt["Output Extension<br/>tts_extension"]
```

The runtime routes messages based on:
1. **Message type** (cmd, data, audio_frame, video_frame)
2. **Message name** (explicit identifier)
3. **Destination list** (one or more targets)

Sources: [core/src/ten_rust/src/graph/connection/mod.rs:1-150](), [core/src/ten_rust/src/json_schema/data/property.schema.json:114-245]()

---

## Message Types

The TEN Framework defines four primary message types that flow through the graph:

| Message Type | Purpose | Use Cases |
|--------------|---------|-----------|
| **cmd** | Commands with request/response pattern | Configuration changes, tool invocations, control flow |
| **data** | Arbitrary structured data | Text, JSON, intermediate results |
| **audio_frame** | Audio samples with metadata | Speech-to-text input, text-to-speech output |
| **video_frame** | Video frames with metadata | Visual processing, avatar rendering |

[core/src/ten_rust/src/graph/connection/mod.rs:1-50]() shows how message flows are organized per type in `GraphConnection`.

### Message Flow Lifecycle

```mermaid
sequenceDiagram
    participant ExtA as "Extension A<br/>(Source)"
    participant Runtime as "TEN Runtime<br/>Message Router"
    participant ExtB as "Extension B<br/>(Dest 1)"
    participant ExtC as "Extension C<br/>(Dest 2)"
    
    ExtA->>Runtime: send_cmd("command_name")
    Runtime->>Runtime: Lookup connections<br/>for ExtA + "command_name"
    Runtime->>ExtB: on_cmd("command_name", msg)
    Runtime->>ExtC: on_cmd("command_name", msg)
    
    ExtB->>Runtime: return_result_directly()
    ExtC->>Runtime: return_result_directly()
    
    Runtime->>ExtA: Callback with results
```

Extensions send messages using runtime APIs:
- `send_cmd()` - Send command message
- `send_data()` - Send data message
- `send_audio_frame()` - Send audio frame
- `send_video_frame()` - Send video frame

Extensions receive messages via lifecycle callbacks:
- `on_cmd()` - Handle command
- `on_data()` - Handle data
- `on_audio_frame()` - Handle audio frame
- `on_video_frame()` - Handle video frame

Sources: [core/src/ten_rust/src/graph/connection/mod.rs:1-100](), [core/src/ten_rust/src/json_schema/data/property.schema.json:246-290]()

---

## Configuration System

### Property.json Structure

The `property.json` file is the **primary configuration entry point** for TEN applications. It defines:
- Application-level settings under `ten.*` namespace
- Predefined graphs under `ten.predefined_graphs[]`
- Extension-specific configurations

```mermaid
graph TB
    PropertyJson["property.json"]
    
    PropertyJson --> TenNamespace["ten.*<br/>Framework configuration"]
    PropertyJson --> PredefinedGraphs["ten.predefined_graphs[]<br/>Graph definitions"]
    PropertyJson --> CustomProps["Custom properties<br/>Application-specific"]
    
    TenNamespace --> LogLevel["ten.log_level<br/>1-6 (VERBOSE to FATAL)"]
    TenNamespace --> LogFile["ten.log_file<br/>Log output path"]
    
    PredefinedGraphs --> GraphDef["Graph Definition"]
    GraphDef --> GraphName["name<br/>Graph identifier"]
    GraphDef --> AutoStart["auto_start<br/>Start on app launch"]
    GraphDef --> GraphNodes["nodes[]<br/>Extension definitions"]
    GraphDef --> GraphConns["connections[]<br/>Message routing"]
    GraphDef --> ImportUri["import_uri<br/>Load from external file"]
    
    style PropertyJson fill:#f9f9f9
    style PredefinedGraphs fill:#f9f9f9
```

[core/src/ten_rust/src/pkg_info/property/mod.rs:1-100]() implements property.json parsing and validation.

**Example property.json:**
```json
{
  "ten": {
    "log_level": 2,
    "predefined_graphs": [
      {
        "name": "voice_assistant",
        "auto_start": true,
        "nodes": [...],
        "connections": [...]
      }
    ]
  }
}
```

### Manifest.json Structure

Each extension package includes a `manifest.json` that declares:
- Package metadata (type, name, version)
- API interfaces (commands, data, frames accepted)
- Dependencies on other packages
- Property schemas

[core/src/ten_rust/src/json_schema/data/property.schema.json:1-100]() defines the schema for property.json validation.

Sources: [core/src/ten_rust/src/pkg_info/property/mod.rs:1-200](), [core/src/ten_rust/src/json_schema/data/property.schema.json:1-500]()

---

## The TEN Runtime

The TEN Runtime is the **execution engine** that:
1. Loads and validates graphs
2. Instantiates extensions (in multiple languages)
3. Routes messages between extensions
4. Manages extension lifecycle

### Runtime Architecture Overview

```mermaid
graph TB
    subgraph "TEN Runtime Core"
        GraphLoader["Graph Loader<br/>Parse & validate property.json"]
        GraphFlattener["Graph Flattener<br/>Expand subgraphs & selectors"]
        ExtensionManager["Extension Manager<br/>Instantiate & lifecycle"]
        MessageRouter["Message Router<br/>Route based on connections"]
    end
    
    subgraph "Language Bindings"
        CppBinding["C++ Binding<br/>ten_runtime"]
        PythonBinding["Python Binding<br/>ten_runtime_python"]
        GoBinding["Go Binding<br/>ten_runtime_go"]
        NodeBinding["Node.js Binding<br/>ten_runtime_nodejs"]
    end
    
    subgraph "Extensions"
        Ext1["Extension A<br/>(Python)"]
        Ext2["Extension B<br/>(C++)"]
        Ext3["Extension C<br/>(Go)"]
    end
    
    GraphLoader --> GraphFlattener
    GraphFlattener --> ExtensionManager
    ExtensionManager --> MessageRouter
    
    CppBinding --> ExtensionManager
    PythonBinding --> ExtensionManager
    GoBinding --> ExtensionManager
    NodeBinding --> ExtensionManager
    
    ExtensionManager --> Ext1
    ExtensionManager --> Ext2
    ExtensionManager --> Ext3
    
    MessageRouter -.->|Messages| Ext1
    MessageRouter -.->|Messages| Ext2
    MessageRouter -.->|Messages| Ext3
```

Key runtime operations:
- **Graph validation**: [core/src/ten_rust/src/graph/mod.rs:289-329]()
- **Graph flattening**: [core/src/ten_rust/src/graph/mod.rs:525-554]()
- **Subgraph loading**: [core/src/ten_rust/src/graph/graph_info.rs:32-51]()

### Extension Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: Runtime instantiates extension
    Created --> Initialized: on_init() called
    Initialized --> Started: on_start() called
    Started --> Processing: Process messages
    Processing --> Processing: on_cmd(), on_data(), on_audio_frame(), on_video_frame()
    Processing --> Stopped: on_stop() called
    Stopped --> [*]: Extension destroyed
```

Each extension goes through a defined lifecycle managed by the runtime. Extensions implement callbacks for each stage to initialize resources, process messages, and clean up.

Sources: [core/src/ten_rust/src/graph/mod.rs:1-400](), [README.md:58-85]()

---

## Package Management with TMAN

The `tman` (TEN Manager) tool handles the **complete package lifecycle**:

```mermaid
graph TB
    Developer["Developer"]
    
    subgraph "TMAN Commands"
        Install["tman install<br/>Install dependencies"]
        Create["tman create<br/>Scaffold new package"]
        Build["tman run build<br/>Compile package"]
        Test["tman run test<br/>Execute tests"]
        CheckEnv["tman check env<br/>Validate toolchain"]
    end
    
    subgraph "Package Structure"
        Manifest["manifest.json<br/>Package metadata & API"]
        Property["property.json<br/>Default configuration"]
        Source["Source Code<br/>extension.py/go/cpp/ts"]
        BuildConfig["BUILD.gn or package.json<br/>Build configuration"]
    end
    
    subgraph "Package Registry"
        TenStore["TEN Cloud Store<br/>ten_packages"]
        LocalCache["~/.tman/packages/<br/>Local package cache"]
    end
    
    Developer --> Install
    Developer --> Create
    Developer --> Build
    Developer --> Test
    Developer --> CheckEnv
    
    Install --> TenStore
    TenStore --> LocalCache
    LocalCache --> Manifest
    
    Create --> Manifest
    Create --> Property
    Create --> Source
    Create --> BuildConfig
    
    Build --> Source
    Test --> Source
```

**Package Types:**
- **extension**: Modular component with message processing logic
- **extension_group**: Collection of extensions
- **app**: Complete application with property.json

[core/src/ten_manager/src/designer/graphs/nodes/add.rs:1-100]() shows how tman validates package installation before allowing graph modifications.

Sources: [core/src/ten_manager/src/designer/graphs/nodes/add.rs:1-150](), [README.md:284-289]()

---

## App URI and Multi-App Graphs

The TEN Framework supports both **single-app** and **multi-app** graph topologies:

### Single-App Graph

All extensions run within the same application instance. The `app` field is omitted (defaults to localhost).

```mermaid
graph LR
    subgraph "App: localhost (implicit)"
        ExtA["Extension A"]
        ExtB["Extension B"]
        ExtC["Extension C"]
    end
    
    ExtA --> ExtB
    ExtB --> ExtC
```

### Multi-App Graph

Extensions are distributed across multiple application instances. Each node must declare its `app` URI.

```mermaid
graph TB
    subgraph "App: http://app1.example.com:8000"
        ExtA["Extension A<br/>app: http://app1.example.com:8000"]
    end
    
    subgraph "App: http://app2.example.com:8001"
        ExtB["Extension B<br/>app: http://app2.example.com:8001"]
    end
    
    subgraph "App: http://app3.example.com:8002"
        ExtC["Extension C<br/>app: http://app3.example.com:8002"]
    end
    
    ExtA -->|Cross-app message| ExtB
    ExtB -->|Cross-app message| ExtC
```

**App URI Declaration Rules:**
- [core/src/ten_rust/src/graph/mod.rs:246-285]() implements `analyze_app_uri_declaration_state()`
- All nodes must declare `app`, or none must (no mixing allowed)
- `localhost` cannot be used as an explicit app URI value
- Multi-app graphs require the `ten:graph_proxy` extension for cross-app routing

Sources: [core/src/ten_rust/src/graph/mod.rs:90-112](), [core/src/ten_rust/src/graph/mod.rs:246-285]()

---

## Graph Processing Pipeline

The TEN Runtime processes graphs through several stages before execution:

```mermaid
graph TB
    Start["property.json or<br/>start_graph command"]
    
    Parse["1. Parse JSON<br/>Graph::from_str_with_base_dir()"]
    Validate["2. Validate<br/>validate_and_complete()"]
    ExpandNames["3. Expand names[]<br/>expand_names_to_individual_items()"]
    FlattenSelectors["4. Flatten Selectors<br/>flatten_selectors()"]
    ReversedConns["5. Convert Reversed<br/>convert_reversed_connections()"]
    FlattenSubgraphs["6. Flatten Subgraphs<br/>flatten_subgraphs()"]
    InjectProxy["7. Inject Graph Proxy<br/>inject_graph_proxy()"]
    StaticCheck["8. Static Check<br/>check_extension_uniqueness(),<br/>check_connection_extensions_exist()"]
    InstallCheck["9. Installation Check<br/>check_nodes_installation()"]
    SchemaCheck["10. Schema Check<br/>check_connections_compatibility()"]
    Execute["11. Execute<br/>Instantiate extensions<br/>& route messages"]
    
    Start --> Parse
    Parse --> Validate
    Validate --> ExpandNames
    ExpandNames --> FlattenSelectors
    FlattenSelectors --> ReversedConns
    ReversedConns --> FlattenSubgraphs
    FlattenSubgraphs --> InjectProxy
    InjectProxy --> StaticCheck
    StaticCheck --> InstallCheck
    InstallCheck --> SchemaCheck
    SchemaCheck --> Execute
    
    style Parse fill:#f9f9f9
    style Validate fill:#f9f9f9
    style StaticCheck fill:#f9f9f9
```

**Key Processing Functions:**

| Stage | Function | File |
|-------|----------|------|
| Parse | `Graph::from_str_with_base_dir()` | [core/src/ten_rust/src/graph/mod.rs:202-209]() |
| Validate | `validate_and_complete()` | [core/src/ten_rust/src/graph/mod.rs:289-329]() |
| Expand Names | `expand_names_to_individual_items()` | [core/src/ten_rust/src/graph/mod.rs:418-518]() |
| Flatten Selectors | `flatten_selectors()` | [core/src/ten_rust/src/graph/selector.rs:1-200]() |
| Flatten Subgraphs | `flatten_subgraphs()` | [core/src/ten_rust/src/graph/subgraph.rs:1-300]() |
| Inject Proxy | `inject_graph_proxy_from_exposed_messages()` | [core/src/ten_rust/src/graph/mod.rs:573-750]() |
| Static Check | `static_check()` | [core/src/ten_rust/src/graph/mod.rs:361-371]() |
| Installation Check | `check_nodes_installation()` | [core/src/ten_rust/src/graph/check.rs:1-200]() |

Sources: [core/src/ten_rust/src/graph/mod.rs:202-554](), [core/src/ten_rust/src/graph/subgraph.rs:1-300](), [core/src/ten_rust/src/graph/check.rs:1-200]()

---

## Summary

The TEN Framework's core concepts revolve around:

1. **Graph-based composition**: Declarative definition of agent structure
2. **Extensions as modules**: Reusable components with standardized interfaces
3. **Message-based communication**: Four message types (cmd, data, audio_frame, video_frame) routed by the runtime
4. **Configuration hierarchy**: property.json defines graphs, manifest.json defines extension APIs
5. **Multi-language runtime**: Supports C++, Python, Go, and Node.js through language bindings
6. **Package management**: tman handles installation, building, and dependency resolution
7. **Processing pipeline**: Graphs undergo validation, flattening, and checking before execution

These concepts work together to enable visual design of AI agents, runtime flexibility, and clear separation between agent logic (the graph) and extension implementation (the modules).

For detailed exploration of each concept, refer to the subsections: [TEN Runtime Architecture](#3.1), [Graph System](#3.2), [Extension System](#3.3), [Package Management](#3.4), [Configuration System](#3.5), and [Message Types and Communication](#3.6).

---


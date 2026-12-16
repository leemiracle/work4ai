<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-framework · page 11 Reference · fetched 2026-11-25 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_agents/agents/ten_packages/extension/soniox_asr_python/README.md](ai_agents/agents/ten_packages/extension/soniox_asr_python/README.md)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/config.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/config.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/dumper.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/dumper.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/extension.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/extension.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/manifest.json](ai_agents/agents/ten_packages/extension/soniox_asr_python/manifest.json)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/conftest.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/conftest.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_audio_config.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_audio_config.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_confidence.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_confidence.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_connection_delay_metrics.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_connection_delay_metrics.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_default_finalize_silence.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_default_finalize_silence.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_finalize.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_finalize.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_invalid_params.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_invalid_params.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_multilang.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_multilang.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_soniox_asr.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_soniox_asr.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_vendor_error.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/tests/test_vendor_error.py)
- [ai_agents/agents/ten_packages/extension/soniox_asr_python/websocket.py](ai_agents/agents/ten_packages/extension/soniox_asr_python/websocket.py)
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

</details>



This section provides comprehensive reference documentation for TEN Framework schemas, APIs, and command-line tools. It serves as a technical specification for developers implementing extensions, configuring graphs, and managing packages.

For conceptual understanding of graphs and extensions, see [Core Concepts](#3). For step-by-step development guides, see [Extension Development](#6).

## Purpose and Scope

The Reference section documents:

- **Schema Specifications**: JSON schemas for `manifest.json`, `property.json`, and graph definitions
- **Message Types**: Data structures for inter-extension communication
- **Extension Lifecycle**: Hooks and callbacks available in all language bindings
- **CLI Commands**: Complete reference for `tman` package manager operations

This material is organized for quick lookup during development. Each sub-section provides formal specifications with code examples and validation rules.

## Schema Architecture Overview

The TEN Framework uses three primary JSON configuration files, each validated against formal schemas and mapped to internal Rust structures.

```mermaid
graph TB
    subgraph "Configuration Files"
        MANIFEST["manifest.json<br/>(Package Metadata)"]
        PROPERTY["property.json<br/>(Runtime Config)"]
        GRAPH_DEF["Graph Definitions<br/>(Connections)"]
    end
    
    subgraph "Rust Schema Validators"
        MANIFEST_SCHEMA["json_schema::ten_validate_manifest_json_string()"]
        PROPERTY_SCHEMA["json_schema::ten_validate_property_json_string()"]
        GRAPH_VALIDATOR["Graph::validate_and_complete()"]
    end
    
    subgraph "Core Data Structures"
        PKG_INFO["PkgInfo"]
        PROPERTY_STRUCT["Property"]
        GRAPH_STRUCT["Graph"]
        GRAPH_INFO["GraphInfo"]
    end
    
    MANIFEST --> MANIFEST_SCHEMA
    PROPERTY --> PROPERTY_SCHEMA
    GRAPH_DEF --> GRAPH_VALIDATOR
    
    MANIFEST_SCHEMA --> PKG_INFO
    PROPERTY_SCHEMA --> PROPERTY_STRUCT
    PROPERTY_SCHEMA --> GRAPH_INFO
    GRAPH_VALIDATOR --> GRAPH_STRUCT
    
    GRAPH_INFO --> GRAPH_STRUCT
    
    PKG_INFO -.->|"references"| PROPERTY_STRUCT
    PROPERTY_STRUCT -.->|"contains"| GRAPH_INFO
```

**Sources**: [core/src/ten_rust/src/graph/mod.rs:1-889](), [core/src/ten_rust/src/json_schema/data/property.schema.json:1-812](), [core/src/ten_rust/src/pkg_info/property/mod.rs:1-300]()

## Configuration to Code Mapping

The following diagram maps JSON configuration concepts to specific Rust structs and enums that implement them.

```mermaid
graph LR
    subgraph "manifest.json Fields"
        M_TYPE["type<br/>(extension/app/protocol)"]
        M_NAME["name"]
        M_VERSION["version"]
        M_DEPS["dependencies[]"]
        M_API["api"]
    end
    
    subgraph "property.json Fields"
        P_TEN["ten.predefined_graphs[]"]
        P_NODES["nodes[]"]
        P_CONNECTIONS["connections[]"]
        P_EXPOSED_MSG["exposed_messages[]"]
        P_EXPOSED_PROP["exposed_properties[]"]
    end
    
    subgraph "Graph Definition Elements"
        G_NODE_TYPE["node.type<br/>(extension/subgraph/selector)"]
        G_ADDON["node.addon"]
        G_CONN_LOC["connection.extension/subgraph"]
        G_MSG_FLOW["cmd[]/data[]/audio_frame[]/video_frame[]"]
        G_DEST["dest[]"]
    end
    
    subgraph "Rust Implementations"
        PKG_TYPE["PkgType enum"]
        PKG_INFO_STRUCT["PkgInfo struct"]
        GRAPH_NODE["GraphNode enum"]
        GRAPH_CONNECTION["GraphConnection struct"]
        GRAPH_LOC["GraphLoc struct"]
        MSG_TYPE["MsgType enum"]
        MSG_FLOW["GraphMessageFlow struct"]
        DEST["GraphDestination struct"]
        EXPOSED_MSG["GraphExposedMessage struct"]
        EXPOSED_PROP["GraphExposedProperty struct"]
    end
    
    M_TYPE --> PKG_TYPE
    M_NAME --> PKG_INFO_STRUCT
    M_VERSION --> PKG_INFO_STRUCT
    M_DEPS --> PKG_INFO_STRUCT
    M_API --> PKG_INFO_STRUCT
    
    P_NODES --> GRAPH_NODE
    P_CONNECTIONS --> GRAPH_CONNECTION
    P_EXPOSED_MSG --> EXPOSED_MSG
    P_EXPOSED_PROP --> EXPOSED_PROP
    
    G_NODE_TYPE --> GRAPH_NODE
    G_ADDON --> GRAPH_NODE
    G_CONN_LOC --> GRAPH_LOC
    G_MSG_FLOW --> MSG_TYPE
    G_MSG_FLOW --> MSG_FLOW
    G_DEST --> DEST
```

**Sources**: [core/src/ten_rust/src/graph/node.rs:1-500](), [core/src/ten_rust/src/graph/connection/mod.rs:1-400](), [core/src/ten_rust/src/pkg_info/pkg_type.rs:1-100]()

## Schema Validation Pipeline

All configuration files pass through a validation pipeline before being used by the runtime.

```mermaid
flowchart TD
    JSON_FILE["JSON Configuration File"]
    
    JSON_FILE --> PARSE{"JSON Parse"}
    PARSE -->|"Error"| PARSE_ERR["serde_json::Error"]
    PARSE -->|"Success"| SCHEMA_VAL["Schema Validation"]
    
    SCHEMA_VAL --> STRUCT_DESER{"Deserialize to Struct"}
    STRUCT_DESER -->|"Error"| DESER_ERR["Validation Error"]
    STRUCT_DESER -->|"Success"| COMPLETE["validate_and_complete()"]
    
    COMPLETE --> CHECK_APP{"Check app URI<br/>declarations"}
    CHECK_APP -->|"Invalid"| APP_ERR["ERR_MSG_GRAPH_APP_FIELD_*"]
    CHECK_APP -->|"Valid"| CHECK_NODES["check_extension_uniqueness()"]
    
    CHECK_NODES --> CHECK_CONN["check_connection_extensions_exist()"]
    CHECK_CONN --> CHECK_MSGS["check_message_names()"]
    CHECK_MSGS --> VALIDATED["Validated Structure"]
    
    VALIDATED --> FLATTEN{"Needs Flattening?"}
    FLATTEN -->|"Yes"| FLATTEN_OPS["flatten_graph():<br/>1. expand_names_to_individual_items()<br/>2. flatten_selectors()<br/>3. convert_reversed_connections()<br/>4. flatten_subgraphs()"]
    FLATTEN -->|"No"| READY["Ready for Runtime"]
    
    FLATTEN_OPS --> READY
```

**Sources**: [core/src/ten_rust/src/graph/mod.rs:186-329](), [core/src/ten_rust/src/graph/mod.rs:361-380](), [core/src/ten_rust/src/graph/mod.rs:520-554]()

## Message Type System

The framework defines four message types for inter-extension communication, each with specific use cases.

| Message Type | Rust Enum | Schema Field | Use Case | Response Required |
|-------------|-----------|--------------|----------|-------------------|
| Command | `MsgType::Cmd` | `cmd[]` | Request-response operations, control flow | Yes (via `cmd_result_t`) |
| Data | `MsgType::Data` | `data[]` | Arbitrary data transmission | No |
| AudioFrame | `MsgType::AudioFrame` | `audio_frame[]` | Real-time audio stream processing | No |
| VideoFrame | `MsgType::VideoFrame` | `video_frame[]` | Real-time video stream processing | No |

### Message Flow Structure

```mermaid
graph TB
    subgraph "GraphMessageFlow struct"
        FLOW_NAME["name: Option<String>"]
        FLOW_NAMES["names: Option<Vec<String>>"]
        FLOW_DEST["dest: Vec<GraphDestination>"]
        FLOW_SOURCE["source: Vec<GraphLoc>"]
    end
    
    subgraph "GraphDestination struct"
        DEST_LOC["loc: GraphLoc"]
        DEST_CONV["msg_conversion: Option<MsgConversion>"]
    end
    
    subgraph "GraphLoc struct"
        LOC_APP["app: Option<String>"]
        LOC_EXT["extension: Option<String>"]
        LOC_SUB["subgraph: Option<String>"]
        LOC_SEL["selector: Option<String>"]
    end
    
    FLOW_DEST --> DEST_LOC
    DEST_LOC --> LOC_APP
    DEST_LOC --> LOC_EXT
    DEST_LOC --> LOC_SUB
    DEST_LOC --> LOC_SEL
    
    FLOW_DEST --> DEST_CONV
```

**Sources**: [core/src/ten_rust/src/graph/connection/mod.rs:100-200](), [core/src/ten_rust/src/json_schema/data/property.schema.json:578-713]()

## Graph Processing Operations

The framework performs several transformations on raw graph definitions before runtime execution.

### Transformation Pipeline

```mermaid
flowchart LR
    RAW["Raw Graph<br/>(property.json)"]
    
    RAW --> EXP["expand_names_to_individual_items()"]
    EXP --> SEL["flatten_selectors()"]
    SEL --> REV["convert_reversed_connections_to_forward_connections()"]
    REV --> FLAT["flatten_subgraphs()"]
    FLAT --> PROXY["inject_graph_proxy_from_exposed_messages()"]
    PROXY --> RUNTIME["Runtime Graph"]
    
    subgraph "Optional Operations"
        SEL
        REV
        FLAT
        PROXY
    end
```

**Key Functions**:
- `expand_names_to_individual_items()`: Converts `names: ["A", "B"]` to separate flows for "A" and "B" [core/src/ten_rust/src/graph/mod.rs:418-518]()
- `flatten_selectors()`: Resolves selector patterns to concrete extension references [core/src/ten_rust/src/graph/selector.rs:1-200]()
- `convert_reversed_connections_to_forward_connections()`: Converts `source` fields to `dest` fields [core/src/ten_rust/src/graph/reverse.rs:1-150]()
- `flatten_subgraphs()`: Recursively inlines subgraph nodes [core/src/ten_rust/src/graph/subgraph.rs:1-800]()
- `inject_graph_proxy_from_exposed_messages()`: Creates `ten:graph_proxy` nodes for cross-graph communication [core/src/ten_rust/src/graph/mod.rs:573-823]()

**Sources**: [core/src/ten_rust/src/graph/mod.rs:520-554](), [core/src/ten_rust/tests/test_case/graph/subgraph.rs:1-800]()

## Extension Lifecycle Hooks

Extensions implement lifecycle hooks that the runtime invokes at specific points.

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Created: Extension instantiated
    Created --> Initialized: on_init(ten_env)
    Initialized --> Started: on_start(ten_env)
    Started --> Processing: Ready for messages
    
    Processing --> Processing: on_cmd(ten_env, cmd)
    Processing --> Processing: on_data(ten_env, data)
    Processing --> Processing: on_audio_frame(ten_env, frame)
    Processing --> Processing: on_video_frame(ten_env, frame)
    
    Processing --> Stopping: Shutdown signal
    Stopping --> Stopped: on_stop(ten_env)
    Stopped --> Deinitialized: on_deinit(ten_env)
    Deinitialized --> [*]
```

### Language-Specific Implementations

| Hook | C++ | Python | Go | Node.js |
|------|-----|--------|-----|---------|
| `on_init` | `void on_init(ten::ten_env_t&)` | `async def on_init(ten_env: TenEnv)` | `func (p *Extension) OnInit(tenEnv TenEnv)` | `async onInit(tenEnv: TenEnv)` |
| `on_start` | `void on_start(ten::ten_env_t&)` | `async def on_start(ten_env: TenEnv)` | `func (p *Extension) OnStart(tenEnv TenEnv)` | `async onStart(tenEnv: TenEnv)` |
| `on_cmd` | `void on_cmd(ten::ten_env_t&, std::unique_ptr<ten::cmd_t>)` | `async def on_cmd(ten_env: TenEnv, cmd: Cmd)` | `func (p *Extension) OnCmd(tenEnv TenEnv, cmd Cmd)` | `async onCmd(tenEnv: TenEnv, cmd: Cmd)` |
| `on_stop` | `void on_stop(ten::ten_env_t&)` | `async def on_stop(ten_env: TenEnv)` | `func (p *Extension) OnStop(tenEnv TenEnv)` | `async onStop(tenEnv: TenEnv)` |
| `on_deinit` | `void on_deinit(ten::ten_env_t&)` | `async def on_deinit(ten_env: TenEnv)` | `func (p *Extension) OnDeinit(tenEnv TenEnv)` | `async onDeinit(tenEnv: TenEnv)` |

**Sources**: [docs/development/how_to_develop_with_ext.md:164-192](), [docs/development/how_to_develop_with_ext.cn.md:164-192]()

## TMAN CLI Command Reference

The `tman` command-line tool provides package management and development operations.

### Primary Commands

```mermaid
graph TB
    TMAN["tman"]
    
    TMAN --> INSTALL["install"]
    TMAN --> CREATE["create"]
    TMAN --> RUN["run"]
    TMAN --> PUBLISH["publish"]
    TMAN --> DESIGNER["designer"]
    TMAN --> CHECK["check"]
    
    INSTALL --> INSTALL_APP["install app <name>"]
    INSTALL --> INSTALL_EXT["install extension <name>"]
    INSTALL --> INSTALL_DEPS["install<br/>(from manifest-lock.json)"]
    INSTALL --> INSTALL_STANDALONE["install --standalone"]
    
    CREATE --> CREATE_EXT["create extension <name>"]
    CREATE --> CREATE_TMPL["--template <template_name>"]
    CREATE --> CREATE_DATA["--template-data <json>"]
    
    RUN --> RUN_BUILD["run build"]
    RUN --> RUN_TEST["run test"]
    RUN --> RUN_START["run start"]
    RUN --> RUN_CUSTOM["run <custom_task>"]
    
    DESIGNER --> DESIGNER_START["designer<br/>(starts on :49483)"]
    
    PUBLISH --> PUBLISH_PKG["publish<br/>(uploads to cloud store)"]
    
    CHECK --> CHECK_GRAPH["check graph"]
```

### Command Examples from CI

| Command | Purpose | Example from Codebase |
|---------|---------|----------------------|
| `tman install app <name>` | Download app template | [.github/workflows/from_scratch.yml:175]() |
| `tman install` | Install dependencies | [.github/workflows/from_scratch.yml:222]() |
| `tman install --standalone` | Standalone extension mode | [.github/workflows/from_scratch.yml:517]() |
| `tman create extension <name>` | Create extension from template | [.github/workflows/from_scratch.yml:499]() |
| `tman run build` | Build project | [.github/workflows/from_scratch.yml:260]() |
| `tman run test` | Run tests | [.github/workflows/from_scratch.yml:577]() |
| `tman run start` | Start application | [.github/workflows/from_scratch.yml:314]() |
| `tman designer` | Launch visual designer | [docs/getting-started/quick-start.md:218]() |

**Sources**: [.github/workflows/from_scratch.yml:100-789](), [docs/getting-started/quick-start.md:66-232]()

## Schema Validation Error Codes

Common validation errors reference specific constant strings in the codebase.

| Error Constant | Message | Occurs When |
|----------------|---------|-------------|
| `ERR_MSG_GRAPH_APP_FIELD_EMPTY` | "The 'app' field cannot be empty" | Node has empty `app` string [core/src/ten_rust/src/graph/mod.rs:252-257]() |
| `ERR_MSG_GRAPH_MIXED_APP_DECLARATIONS` | "Either all nodes should have 'app' declared..." | Mixed app field usage [core/src/ten_rust/src/graph/mod.rs:272]() |
| `ERR_MSG_GRAPH_LOCALHOST_FORBIDDEN_IN_SINGLE_APP_MODE` | "'localhost' cannot be used as app URI" | Explicit localhost in single-app graph [core/src/ten_rust/tests/test_case/graph/mod.rs:123]() |
| `ERR_MSG_GRAPH_LOCALHOST_FORBIDDEN_IN_MULTI_APP_MODE` | "'localhost' cannot be used in multi-app graph" | Localhost in multi-app context [core/src/ten_rust/tests/test_case/graph/mod.rs:152]() |
| `ERR_MSG_GRAPH_APP_FIELD_SHOULD_BE_DECLARED` | "The 'app' field should be declared" | Missing required app field [core/src/ten_rust/tests/test_case/graph/mod.rs:201]() |
| `ERR_MSG_GRAPH_APP_FIELD_SHOULD_NOT_BE_DECLARED` | "The 'app' field should not be declared" | Unexpected app field [core/src/ten_rust/tests/test_case/graph/mod.rs:217]() |

**Sources**: [core/src/ten_rust/src/constants.rs:1-100](), [core/src/ten_rust/tests/test_case/graph/mod.rs:1-450]()

## Reference Documentation Organization

The following sub-sections provide detailed specifications:

- **[Manifest Schema Reference](#11.1)**: Complete schema for `manifest.json` including type definitions, API declarations, and dependency specifications
- **[Property Schema Reference](#11.2)**: Schema for `property.json` covering `ten.predefined_graphs`, node configurations, and connection definitions
- **[Graph Schema Reference](#11.3)**: Detailed reference for graph structures including nodes, connections, message flows, and exposed interfaces
- **[Message Types Reference](#11.4)**: Specifications for `Cmd`, `Data`, `AudioFrame`, and `VideoFrame` message structures
- **[Extension Lifecycle Reference](#11.5)**: Complete lifecycle hook documentation for C++, Python, Go, and Node.js implementations
- **[TMAN CLI Reference](#11.6)**: Comprehensive command reference for all `tman` operations with examples and options

Each sub-section provides formal specifications, validation rules, code examples, and links to relevant source files.

**Sources**: [core/src/ten_rust/src/graph/mod.rs:1-889](), [core/src/ten_rust/src/json_schema/data/property.schema.json:1-812](), [.github/workflows/from_scratch.yml:1-806]()

---


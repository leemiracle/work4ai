<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 3 Configuration System · fetched 2026-11-22 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentgateway/src/app.rs](crates/agentgateway/src/app.rs)
- [crates/agentgateway/src/config.rs](crates/agentgateway/src/config.rs)
- [crates/agentgateway/src/config_store.rs](crates/agentgateway/src/config_store.rs)
- [crates/agentgateway/src/lib.rs](crates/agentgateway/src/lib.rs)
- [crates/agentgateway/src/mcp/upstream/openapi/mod.rs](crates/agentgateway/src/mcp/upstream/openapi/mod.rs)
- [crates/agentgateway/src/mcp/upstream/openapi/tests.rs](crates/agentgateway/src/mcp/upstream/openapi/tests.rs)
- [crates/agentgateway/src/state_manager.rs](crates/agentgateway/src/state_manager.rs)
- [crates/agentgateway/src/ui.rs](crates/agentgateway/src/ui.rs)

</details>



## Purpose and Scope

The Configuration System in AgentGateway provides a comprehensive and unified model for representing, loading, and managing configuration. It supports both static local configuration files in YAML/JSON and dynamic Kubernetes resources via the xDS protocol, seamlessly integrating multiple configuration sources into a normalized in-memory structure used at runtime by all data plane components.

This system facilitates dynamic configuration updates without downtime through state staging and change notification. It handles all core configuration objects including binds, listeners, routes, backends, policies, and specific protocol features such as AI/LLM and MCP.

For detailed aspects of each sub-topic, refer to the following child pages:

- [Configuration Loading and Sources](#3.1) — Configuration file parsing, environment variable overrides, source priorities, and deprecated config migration.
- [Resource Protobuf Schema](#3.2) — XDS resource protobuf definitions and generated Go/Rust bindings.
- [Local Configuration Format](#3.3) — LocalConfig JSON/YAML schema, validation, and examples. Covers schema/ directory.
- [Binds and Listeners](#3.4) — Bind definition, Listener configuration, hostname matching, protocol types, frontend types.
- [Routes, Matching, and Delegation](#3.5) — HTTPRoute/GRPCRoute/TCPRoute definitions, matching semantics, and route delegation.
- [Backends and Service Discovery](#3.6) — Backend types, endpoint resolution, load balancing, and health checks.
- [XDS Dynamic Configuration](#3.7) — XDS protocol, StoreUpdater, resource staging, and dynamic updates without downtime.
- [Environment Variables](#3.8) — Environment variable reference for controller settings and runtime configuration.
- [Config Store and Database-backed Configuration](#3.9) — Hybrid config store mode with DB persistence and API/UI editing.

Sources: [crates/agentgateway/src/config.rs:33-54](), [crates/agentgateway/src/state_manager.rs:33-81]()

---

## Configuration Sources and Loading

AgentGateway accepts configuration from multiple sources that are prioritized and merged to produce the final runtime configuration:

- **Static bootstrap inputs** such as environment variables and CLI flags provide core global settings and overrides [crates/agentgateway/src/config.rs:33-54]().
- **Local file-based configuration** stored in YAML or JSON files allows static configuration that can be hot-reloaded via file watching mechanisms [crates/agentgateway/src/state_manager.rs:150-184]().
- **Dynamic configuration** streamed via the xDS control plane protocol fetches live Kubernetes-managed resources such as Binds, Listeners, Routes, and Backends [crates/agentgateway/src/state_manager.rs:49-81]().

On startup, configuration parsing processes raw configuration contents (with schema and environment expansion) into intermediate structures [crates/agentgateway/src/config.rs:33-41](). For dynamic xDS-driven configuration, resource updates are staged and merged atomically into in-memory stores used by all runtime components [crates/agentgateway/src/state_manager.rs:43-78]().

Title: Configuration Parsing and Sources Mapping
```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL1["Bootstrap Environment Variables & CLI flags"]
        NL2["Local YAML/JSON Files"]
        NL3["xDS Control Plane Stream"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE1["config::parse_config() (crates/agentgateway/src/config.rs)"]
        CE2["RawConfig / NestedRawConfig (crates/agentgateway/src/lib.rs)"]
        CE3["state_manager::StateManager (crates/agentgateway/src/state_manager.rs)"]
    end

    NL1 --> CE1
    NL2 --> CE1
    CE1 --> CE2
    NL3 --> CE3
```

Sources: [crates/agentgateway/src/config.rs:33-41](), [crates/agentgateway/src/lib.rs:68-70](), [crates/agentgateway/src/state_manager.rs:43-81]()

---

## Resource Model and Protobuf Schema

AgentGateway represents its core runtime configuration as typed Protocol Buffer resources defined under `crates/protos/proto/resource.proto` and compiled into Go/Rust bindings [api/resource.pb.go:1-37](), [crates/protos/proto/resource.proto:11-25](). These strongly-typed protobuf resources correspond to key configuration entities:

- **Bind**: Defines network listening ports, protocols (`Protocol`), and tunnel modes (`TunnelProtocol`) [crates/protos/proto/resource.proto:27-58]().
- **Listener**: Specifies hostname matching, frontend protocol details, and TLS configurations [crates/protos/proto/resource.proto:86-97]().
- **Route (HTTPRoute/GRPCRoute/TCPRoute)**: Specifies routing rules, matchers, and delegation semantics [crates/protos/proto/resource.proto:99-142]().
- **Backend**: Defines upstream services by static addresses, AI/LLM providers, and MCP sessions [crates/protos/proto/resource.proto:181-197]().
- **Policy**: Traffic, frontend, or backend policies applied hierarchically [crates/protos/proto/resource.proto:156-180]().

For detailed protobuf definitions and bindings, see [Resource Protobuf Schema](#3.2).

Sources: [api/resource.pb.go:1-37](), [crates/protos/proto/resource.proto:11-197]()

---

## Local Configuration Format

AgentGateway supports a comprehensive local configuration format in YAML or JSON (`schema/config.json`) that captures the entire gateway configuration state [schema/config.json:1-24](). This local format can bootstrap the system or be used standalone without a control plane.

The top-level configuration schema covers settings for DNS, database backends, model catalogs, gateways, routes, TCP routes, LLM providers, and MCP servers [schema/config.json:25-121]().

For deeper details, schema validation rules, and examples, see [Local Configuration Format](#3.3).

Sources: [schema/config.json:1-121]()

---

## Binds, Listeners, Routes, and Backends

The configuration model cleanly separates transport-level networking from application-level routing and backend resolution:

- **Binds and Listeners**: Binds manage low-level OS listener sockets or internal routing endpoints [crates/protos/proto/resource.proto:44-52](), while Listeners handle hostname matching, TLS termination, and protocol filtering [crates/protos/proto/resource.proto:86-97](). For details, see [Binds and Listeners](#3.4).
- **Routes, Matching, and Delegation**: HTTPRoute, GRPCRoute, and TCPRoute define path/header matching rules and upstream forwarding targets. For details, see [Routes, Matching, and Delegation](#3.5).
- **Backends and Service Discovery**: Backends support static endpoints, load balancing, health checks, AI priority groups, and MCP targets [controller/install/helm/agentgateway-crds/templates/agentgateway.dev_agentgatewaybackends.yaml:75-90](). For details, see [Backends and Service Discovery](#3.6).

Sources: [crates/protos/proto/resource.proto:44-97](), [controller/install/helm/agentgateway-crds/templates/agentgateway.dev_agentgatewaybackends.yaml:75-90]()

---

## Dynamic Configuration, State Management, and Storage

AgentGateway integrates tightly with Kubernetes and local backends via custom resources and state managers:

- **XDS Dynamic Configuration**: Streamed configuration updates via gRPC xDS without proxy downtime managed by `StateManager` and `AdsClient` [crates/agentgateway/src/state_manager.rs:33-81](). For details, see [XDS Dynamic Configuration](#3.7).
- **Environment Variables**: Runtime behavior can be tuned via specific controller and data-plane environment variables parsed during config loading [crates/agentgateway/src/config.rs:52-81](). For details, see [Environment Variables](#3.8).
- **Config Store and Database-backed Configuration**: Hybrid config store modes supporting database persistence and API/UI editing through `ConfigResourceStore` [crates/agentgateway/src/config_store.rs:16-22](). For details, see [Config Store and Database-backed Configuration](#3.9).

Title: Dynamic Storage and In-Memory Stores Mapping
```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL4["Hybrid UI / API Edits"]
        NL5["Kubernetes CRDs (AgentgatewayPolicy / Backend)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE4["config_store::ConfigResourceStore (crates/agentgateway/src/config_store.rs)"]
        CE5["store::Stores (crates/agentgateway/src/store/mod.rs)"]
        CE6["state_manager::StateManager (crates/agentgateway/src/state_manager.rs)"]
    end

    NL4 --> CE4
    CE4 --> CE5
    NL5 --> CE6 --> CE5
```

Sources: [crates/agentgateway/src/config_store.rs:16-22](), [crates/agentgateway/src/state_manager.rs:33-81]()

---

## Related Pages

For detailed child pages covering each sub-topic, see:
- [Configuration Loading and Sources](#3.1)
- [Resource Protobuf Schema](#3.2)
- [Local Configuration Format](#3.3)
- [Binds and Listeners](#3.4)
- [Routes, Matching, and Delegation](#3.5)
- [Backends and Service Discovery](#3.6)
- [XDS Dynamic Configuration](#3.7)
- [Environment Variables](#3.8)
- [Config Store and Database-backed Configuration](#3.9)

---


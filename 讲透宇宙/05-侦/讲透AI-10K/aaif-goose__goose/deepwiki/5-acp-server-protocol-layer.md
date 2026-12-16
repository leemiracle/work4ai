<!-- source: DeepWiki mcp.deepwiki.com · repo aaif-goose/goose · page 5 ACP Server & Protocol Layer · fetched 2026-11-19 -->

# ACP Server & Protocol Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/goose/src/acp/mod.rs](crates/goose/src/acp/mod.rs)
- [crates/goose/src/acp/server.rs](crates/goose/src/acp/server.rs)
- [crates/goose/src/acp/server/dispatch.rs](crates/goose/src/acp/server/dispatch.rs)
- [crates/goose/src/acp/server/load_session.rs](crates/goose/src/acp/server/load_session.rs)
- [crates/goose/src/acp/server/schedule.rs](crates/goose/src/acp/server/schedule.rs)
- [crates/goose/src/acp/server/tool_calls/conversion.rs](crates/goose/src/acp/server/tool_calls/conversion.rs)
- [crates/goose/src/acp/server_factory.rs](crates/goose/src/acp/server_factory.rs)
- [crates/goose/src/acp/transport/mod.rs](crates/goose/src/acp/transport/mod.rs)
- [crates/goose/src/agents/platform_extensions/developer/edit.rs](crates/goose/src/agents/platform_extensions/developer/edit.rs)
- [crates/goose/tests/acp_common_tests/mod.rs](crates/goose/tests/acp_common_tests/mod.rs)
- [crates/goose/tests/acp_fixtures/mod.rs](crates/goose/tests/acp_fixtures/mod.rs)
- [crates/goose/tests/acp_fixtures/server.rs](crates/goose/tests/acp_fixtures/server.rs)
- [crates/goose/tests/acp_server_test.rs](crates/goose/tests/acp_server_test.rs)
- [crates/goose/tests/acp_transport_auth_test.rs](crates/goose/tests/acp_transport_auth_test.rs)

</details>



The ACP Server & Protocol Layer provides the **Agent Client Protocol (ACP)**-first architecture that powers Goose. This architecture replaces the legacy `goose-server` daemon, embedding the ACP server directly into the core `goose` crate (`crates/goose/src/acp`) [crates/goose/src/acp/server.rs:1-163](). It serves as the primary communication hub for the Electron desktop client, CLI, SDKs, and remote peers, managing agent sessions, transport security, custom JSON-RPC request dispatch, and tool lifecycles.

---

## Overview & Architecture

The in-crate ACP server implements the Agent Client Protocol, exposing standardized session management, prompt execution, tool approval loops, and extended capabilities via `AcpServer` and `AcpConnection` [crates/goose/src/acp/server_factory.rs:27-128]().

### Core Responsibilities
- **Session Lifecycle**: Managing creation, loading, forking, and closing of agent sessions via `SessionManager` [crates/goose/src/acp/server.rs:41-43]().
- **Transport Layer**: Supporting multiple transport mechanisms including standard I/O (stdio), HTTP, and WebSockets [crates/goose/src/acp/server.rs:1-85]().
- **Custom Request Dispatch**: Routing non-standard `_goose/unstable/*` requests for recipes, schedules, extensions, and provider configuration [crates/goose/src/acp/server/dispatch.rs:4-136]().
- **Tool Call Conversion & Enrichment**: Translating internal tool execution into ACP protocol types and enriching tool calls with runtime metadata and chain summaries [crates/goose/src/acp/server/load_session.rs:52-84]().

### System Architecture: Server to Code Mapping

The following diagram illustrates how external clients interface with the in-crate ACP server modules and handlers.

```mermaid
graph TD
    subgraph "External Space"
        Client["Desktop / CLI / SDK Clients"]
    end

    subgraph "In-Crate ACP Server (Code Entity Space)"
        ServerFactory["AcpServer (crates/goose/src/acp/server_factory.rs)"]
        Transports["acp::transport::* (Stdio/HTTP/WS)"]
        AcpConnection["AcpConnection (crates/goose/src/acp/server/mod.rs)"]
        Dispatch["HandleDispatchFrom (crates/goose/src/acp/server/dispatch.rs)"]
        
        subgraph "Standard Handlers"
            NewSession["on_new_session (crates/goose/src/acp/server/new_session.rs)"]
            LoadSession["on_load_session (crates/goose/src/acp/server/load_session.rs)"]
            ForkSession["on_fork_session (crates/goose/src/acp/server/fork_session.rs)"]
            ListSessions["on_list_sessions (crates/goose/src/acp/server/list_sessions.rs)"]
        end

        subgraph "Custom Request Handlers"
            ConfigExt["on_set_extension_config (crates/goose/src/acp/server/extensions.rs)"]
            Recipes["on_recipe_save (crates/goose/src/acp/server/recipe/mod.rs)"]
            Schedules["on_create_schedule (crates/goose/src/acp/server/schedule.rs)"]
        end
    end

    Client -- "JSON-RPC (ACP / stdio / HTTP / WS)" --> Transports
    Transports --> ServerFactory
    ServerFactory --> AcpConnection
    AcpConnection -- "Standard ACP" --> Dispatch
    Dispatch --> NewSession
    Dispatch --> LoadSession
    Dispatch --> ForkSession
    Dispatch --> ListSessions
    Dispatch -- "_goose/unstable/*" --> ConfigExt
    Dispatch --> Recipes
    Dispatch --> Schedules
```
Sources: [crates/goose/src/acp/server_factory.rs:27-128](), [crates/goose/src/acp/server/dispatch.rs:4-136](), [crates/goose/src/acp/server/load_session.rs:1-178]()

---

## Transports & Transport Authentication

The ACP server is designed to operate seamlessly across different environments by abstracting its communication channel behind pluggable transports:
- **Stdio**: Used primarily by local CLI wrappers and subprocess embeddings, communicating over standard input and output streams.
- **HTTP / WebSocket**: Enables persistent bi-directional communication for web-based UIs and remote access connections [crates/goose/tests/acp_transport_auth_test.rs:83-112]().
- **Transport Authentication**: Employs token-based or mutual TLS authentication checks within the transport layer to secure endpoints against unauthorized access [crates/goose/tests/acp_transport_auth_test.rs:84-92]().

For deep technical details on server setup, transport handlers, and session management, see **[ACP Server Implementation](#5.1)**.

Sources: [crates/goose/tests/acp_transport_auth_test.rs:1-217]()

---

## Custom Requests & OpenAPI Schemas

To support advanced desktop and client features beyond the core ACP spec, Goose defines a robust extension mechanism using custom JSON-RPC requests prefixed with `_goose/unstable/*`. These are defined in `goose-sdk-types` and dispatched via custom handlers [crates/goose/src/acp/server/schedule.rs:1-10]().

| Subsystem | Example Custom Method | Description |
| :--- | :--- | :--- |
| **Extensions** | `_goose/unstable/session/extensions/add` | Add an MCP or platform extension to an active session [crates/goose/src/acp/server/dispatch.rs:4-136]() |
| **Tools** | `_goose/unstable/tools/list` | List all available tools across active session extensions [crates/goose/src/acp/server/tool_calls/conversion.rs:1-24]() |
| **Schedules** | `_goose/unstable/schedule/create` | Create scheduled recipe executions via `AcpConnection::on_create_schedule` [crates/goose/src/acp/server/schedule.rs:165-200]() |

- **Schema Generation**: JSON Schema definitions and metadata files automatically generated from Rust type definitions to enforce strict wire compatibility.
- **SDKs**: Consumed by the generated TypeScript client (`ui/goose-acp-client`) and `goose-sdk` UniFFI bindings for Python and Kotlin.

For details on schema generation, custom request routing, and SDK clients, see **[ACP Schema, Custom Requests & SDKs](#5.2)**.

Sources: [crates/goose/src/acp/server/schedule.rs:1-175](), [crates/goose/src/acp/server/dispatch.rs:4-136]()

---

## MCP Apps & UI Proxy

Goose extends standard MCP capabilities via the **GooseApp** system, allowing MCP servers to serve interactive HTML/JS UI components directly into the client interface.
- **App Resources**: MCP servers expose UI assets and resources that can be loaded on demand.
- **UI Proxying**: The server proxies frontend requests to underlying MCP servers, bridging sandboxed UI components safely within the frontend renderer [crates/goose/src/acp/server.rs:100-101]().
- **Examples**: Built-in extensions demonstrate real-time data visualization through MCP-rendered apps.

For implementation specifics on MCP apps, caching, and frontend integration, see **[MCP Apps & UI Proxy](#5.3)**.

Sources: [crates/goose/src/acp/server.rs:100-101]()

---

## Gateway & Remote Access

The server layer includes tooling for remote connectivity and P2P roaming:
- **Gateway Subsystem**: Manages external integrations such as Telegram bot gateways routing prompts into ACP sessions [crates/goose/src/acp/server_factory.rs:24-25]().
- **`goose-roaming`**: P2P transport layer utilizing iroh and QUIC to securely connect remote Goose nodes using verification keys.
- **Session Sharing & OIDC Proxy**: Supports deep links for sharing sessions and integrates with an proxy for seamless CI/CD key injection.

For configuration and architecture of remote access, see **[Gateway & Remote Access](#5.4)**.

Sources: [crates/goose/src/acp/server_factory.rs:24-25]()

---

## Child Pages

For detailed technical coverage of the topics introduced on this page, refer to the following child pages:

1. **[ACP Server Implementation](#5.1)** — Session lifecycle, dispatch mechanisms, tool call conversion, providers, config, dictation, apps, fs bridge, and transport auth.
2. **[ACP Schema, Custom Requests & SDKs](#5.2)** — Schema generation, `_goose/unstable/*` methods, TypeScript client, and UniFFI bindings.
3. **[MCP Apps & UI Proxy](#5.3)** — GooseApp system, MCP HTML UI serving, app resources, frontend rendering, and sandbox bridge.
4. **[Gateway & Remote Access](#5.4)** — Gateway services, `goose-roaming` P2P transport, session sharing, and OIDC proxy integration.

---


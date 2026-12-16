<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 9 Agent Protocols · fetched 2026-11-22 -->

# Agent Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentgateway/src/mcp/handler.rs](crates/agentgateway/src/mcp/handler.rs)
- [crates/agentgateway/src/mcp/mcp_tests.rs](crates/agentgateway/src/mcp/mcp_tests.rs)
- [crates/agentgateway/src/mcp/mod.rs](crates/agentgateway/src/mcp/mod.rs)
- [crates/agentgateway/src/mcp/router.rs](crates/agentgateway/src/mcp/router.rs)
- [crates/agentgateway/src/mcp/session.rs](crates/agentgateway/src/mcp/session.rs)
- [crates/agentgateway/src/mcp/sse.rs](crates/agentgateway/src/mcp/sse.rs)
- [crates/agentgateway/src/mcp/streamablehttp.rs](crates/agentgateway/src/mcp/streamablehttp.rs)
- [crates/agentgateway/src/mcp/upstream/mod.rs](crates/agentgateway/src/mcp/upstream/mod.rs)
- [crates/agentgateway/src/proxy/mod.rs](crates/agentgateway/src/proxy/mod.rs)

</details>



## Purpose and Scope

This section addresses AgentGateway's implementation and support for two key protocols facilitating agentic AI connectivity and inter-agent communication:

- **Model Context Protocol (MCP),** a JSON-RPC based protocol designed for agent-to-tool communication, encompassing tools, prompts, resources, and notifications.
- **Agent-to-Agent (A2A) Protocol,** targeted at enabling skill invocation and agent discovery between autonomous agents.

AgentGateway serves as a protocol gateway that routes, authorizes, multiplexes, and merges requests between downstream clients and upstream MCP/A2A services.

For detailed AI model request handling related to providers like OpenAI or Anthropic, refer to the [LLM and AI Gateway](#8). For general request routing and traffic management, see [HTTP Request Processing Pipeline](#2.2).

Sources: [crates/agentgateway/src/mcp/router.rs:70-119](), [crates/agentgateway/src/mcp/handler.rs:25-36](), [crates/agentgateway/src/mcp/mod.rs:1-14](), [crates/agentgateway/src/mcp/upstream/mod.rs:206-210]()

## Overview

AgentGateway provides native support for the following protocols:

### Model Context Protocol (MCP)

MCP is a JSON-RPC 2.0-based protocol enabling agents to communicate with tools, prompts, resources, and notifications. Key features include:

- **Tools:** Represent callable operations with well-defined input/output schemas supporting rich argument structures and validation.
- **Prompts:** Parameterizable reusable prompt templates to interact with LLM providers or tool integrations.
- **Resources:** Exposable queryable data sources such as files, databases, or APIs.
- **Notifications:** Bidirectional event streams enabling asynchronous message delivery and subscription.
- **Multiple Transport Mechanisms:** Supports Streamable HTTP, SSE, Stdio process communication, and an OpenAPI bridge translating REST APIs into MCP tools.

MCP also defines session lifecycle semantics, multiplexing to multiple upstreams with response merging, and RBAC-based authorization policies.

### Agent-to-Agent Protocol (A2A)

A2A protocol enables agent discovery, metadata sharing (via agent cards), and skill invocation between peer agents. This protocol facilitates interoperable, autonomous agent collaboration through the gateway's routing, authentication, and metadata management systems.

Together, MCP and A2A form the core agent protocol ecosystem within AgentGateway, designed for extensible upstream backend integration and fine-grained access control.

Sources: [crates/agentgateway/src/mcp/router.rs:70-119](), [crates/agentgateway/src/mcp/handler.rs:13-36](), [crates/agentgateway/src/mcp/mod.rs:1-14](), [crates/agentgateway/src/mcp/upstream/mod.rs:206-210]()

## System Architecture

### MCP Router Architecture Code Entity Mapping
```mermaid
graph TB
    subgraph "ClientLayer"
        MCPClient["MCPClient"]
    end

    subgraph "AgentGatewayMCPRouter"
        App["App"]
        SessionMgr["SessionManager"]
        Session["Session"]
        Relay["Relay"]

        subgraph "Authorization"
            McpAuthzSet["McpAuthorizationSet"]
        end
    end

    subgraph "UpstreamConnections"
        UpstreamGroup["McpBackendGroup"]

        subgraph "TransportImplementations"
            StreamableHTTPClient["StreamableHttpService"]
            SSEClient["LegacySSEService"]
            OpenAPIHandler["openapi::Handler"]
            StdioProcess["stdio::Process"]
        end

        McpHttpClient["McpHttpClient"]
    end

    subgraph "BackendServices"
        MCPServers["MCPServers"]
        OpenAPIServices["OpenAPIServices"]
        StdioProcesses["StdioProcesses"]
    end

    MCPClient --> App
    App --> SessionMgr
    SessionMgr --> Session
    Session --> Relay
    Relay --> McpAuthzSet
    Relay --> UpstreamGroup
    UpstreamGroup --> StreamableHTTPClient
    UpstreamGroup --> SSEClient
    UpstreamGroup --> OpenAPIHandler
    UpstreamGroup --> StdioProcess
    StreamableHTTPClient --> McpHttpClient
    SSEClient --> McpHttpClient
    OpenAPIHandler --> McpHttpClient
    McpHttpClient --> MCPServers
    OpenAPIHandler --> OpenAPIServices
    StdioProcess --> StdioProcesses
```

This diagram associates natural language components with source code artifacts. The `App` struct in [crates/agentgateway/src/mcp/router.rs:30-40]() orchestrates request processing including authorization and routing. The `SessionManager` and `Session` handle session lifecycles and communications with upstream backends [crates/agentgateway/src/mcp/session.rs:42-52](). The `Relay` multiplexes calls and merges results from upstream targets while enforcing RBAC via `McpAuthorizationSet` [crates/agentgateway/src/mcp/handler.rs:25-36](). Upstream communications use multiple transport clients encapsulated within `McpBackendGroup` [crates/agentgateway/src/mcp/router.rs:115-124]() and implemented in transport modules [crates/agentgateway/src/mcp/upstream/mod.rs:1-6]().

Sources: [crates/agentgateway/src/mcp/router.rs:30-40](), [crates/agentgateway/src/mcp/session.rs:42-52](), [crates/agentgateway/src/mcp/handler.rs:25-36](), [crates/agentgateway/src/mcp/router.rs:115-124](), [crates/agentgateway/src/mcp/upstream/mod.rs:1-6]()

## Request Processing Flow

### MCP Request Processing Flow Code Mapping
```mermaid
graph LR
    subgraph "IncomingRequest"
        ClientReq["ClientJsonRpcMessage"]
        HttpRequest["Request"]
    end

    subgraph "GatewayMCPService"
        StreamableHttpService["StreamableHttpService::handle"]
        LegacySSEService["LegacySSEService::handle"]
    end

    subgraph "SessionLayer"
        SessionSend["Session::send"]
        StatelessWrap["Session::stateless_send_and_initialize"]
    end

    subgraph "AuthorizationAndGuardrails"
        ValidateRBAC["McpAuthorizationSet::register"]
        McpGuardrails["mcp::guardrails"]
    end

    subgraph "RoutingAndUpstreamCall"
        RelayHandle["Relay::handle"]
        UpstreamSend["Upstream::send"]
    end

    HttpRequest --> StreamableHttpService
    HttpRequest --> LegacySSEService

    StreamableHttpService --> SessionSend
    LegacySSEService --> SessionSend

    SessionSend --> StatelessWrap
    StatelessWrap --> ValidateRBAC
    ValidateRBAC --> McpGuardrails
    McpGuardrails -->|Allowed| RelayHandle
    RelayHandle --> UpstreamSend
```

The request lifecycle begins with an incoming HTTP request [crates/agentgateway/src/http]() which is then handled by either `StreamableHttpService` [crates/agentgateway/src/mcp/streamablehttp.rs:71-105]() or `LegacySSEService` [crates/agentgateway/src/mcp/sse.rs:19-46](). These services extract the `ClientJsonRpcMessage` and pass it to a `Session` for processing. The `Session` then uses `send` [crates/agentgateway/src/mcp/session.rs:63-79]() or `stateless_send_and_initialize` [crates/agentgateway/src/mcp/session.rs:83-181]() to forward the message. Authorization policies are registered via `McpAuthorizationSet` [crates/agentgateway/src/mcp/router.rs:129-132]() and `mcp::guardrails` [crates/agentgateway/src/mcp/guardrails.rs]() are applied. Finally, the `Relay` component routes the request to the appropriate `Upstream` for communication with the backend service.

Sources: [crates/agentgateway/src/mcp/session.rs:63-181](), [crates/agentgateway/src/mcp/router.rs:129-132](), [crates/agentgateway/src/mcp/handler.rs:25-36](), [crates/agentgateway/src/mcp/streamablehttp.rs:71-105](), [crates/agentgateway/src/mcp/sse.rs:19-46](), [crates/agentgateway/src/mcp/guardrails.rs](), [crates/agentgateway/src/mcp/upstream/mod.rs:1-6]()

## Child Pages and Sub-Topics

Detailed implementation specifics are covered separately in the following child pages:

- **9.1 Model Context Protocol (MCP) Overview** — Introduction to MCP protocol, supported resource types, and system architecture. For details, see [Model Context Protocol (MCP) Overview](#9.1).
- **9.2 MCP Transports** — Description of supported transports: Streamable HTTP, Server-Sent Events (SSE), Stdio process communication, and the OpenAPI bridge for REST. For details, see [MCP Transports](#9.2).
- **9.3 MCP Authentication and Authorization** — OAuth and JWT authentication mechanisms, RBAC enforcement for tools, prompts, and resources, plus MCP protocol metadata endpoints. For details, see [MCP Authentication and Authorization](#9.3).
- **9.4 MCP Session Management** — Lifecycle of MCP sessions, including creation, persistence, protocol versioning, and stateful backend affinity. For details, see [MCP Session Management](#9.4).
- **9.5 MCP Multiplexing and Response Merging** — Fan-out requests to multiple upstream MCP servers, response merging logic, and name prefixing to avoid collisions. For details, see [MCP Multiplexing and Response Merging](#9.5).
- **9.6 OpenAPI to MCP Bridge** — Parsing OpenAPI specifications to dynamically generate MCP tools and executing REST calls as MCP tool invocations. For details, see [OpenAPI to MCP Bridge](#9.6).
- **9.7 Agent-to-Agent (A2A) Protocol** — Support for the A2A protocol, including skill definitions and management of agent card metadata. For details, see [Agent-to-Agent (A2A) Protocol](#9.7).

Sources: [crates/agentgateway/src/mcp/mod.rs:1-14](), [crates/agentgateway/src/mcp/router.rs:129-132]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 10 HTTP Server and API · fetched 2026-11-16 -->

# HTTP Server and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Models/API/OpenAIAPI.swift](Packages/OsaurusCore/Models/API/OpenAIAPI.swift)
- [Packages/OsaurusCore/Networking/HTTPHandler.swift](Packages/OsaurusCore/Networking/HTTPHandler.swift)
- [Packages/OsaurusCore/Services/Chat/ChatEngine.swift](Packages/OsaurusCore/Services/Chat/ChatEngine.swift)
- [Packages/OsaurusCore/Services/Inference/ModelService.swift](Packages/OsaurusCore/Services/Inference/ModelService.swift)
- [Packages/OsaurusCore/Tests/Chat/ChatEngineTests.swift](Packages/OsaurusCore/Tests/Chat/ChatEngineTests.swift)

</details>



This page provides a high-level overview of the SwiftNIO-based HTTP server, API endpoints, compatibility layers, streaming response formats, and system integrations exposed by Osaurus over HTTP. The networking architecture bridges local macOS applications, system shortcuts, remote tunneling relays, and external API clients.

For detailed technical documentation on request lifecycles, authentication, and dispatch pipelines, see [Core HTTP Handler and Routing](#10.1). For MCP services and tunneling, see [MCP Server and Remote Tunneling](#10.2). For system-level integration via intents, see [App Intents and System Integration](#10.3). For server bootstrap, networking packages, and global proxy settings, see [Networking Infrastructure and Global Proxy](#10.4).

---

## Architecture and Server Bootstrap

The runtime exposes a high-performance networking stack built on SwiftNIO. The bootstrap process instantiates the `OsaurusServer` actor, which binds the TCP socket and attaches the inbound `HTTPHandler` pipeline [Packages/OsaurusCore/Networking/HTTPHandler.swift:208-209]().

The following diagram bridges the natural language concepts of server operations and tunneling to their concrete code entities:

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        ServerBootstrap[""Server Bootstrap and Binding""] --> RequestHandling[""Inbound Request Processing""]
        RequestHandling --> Tunneling[""Remote Tunneling and Relay""]
        RequestHandling --> IntentDelegation[""App Intent Delegation""]
    end

    subgraph CodeEntitySpace
        Server["OsaurusServer"] --> Handler["HTTPHandler"]
        Handler --> Engine["ChatEngine"]
        Tunnel["RelayTunnelManager"] --> Handler
        Intent["AskOsaurusIntent"] --> Handler
    end
```

Sources: [Packages/OsaurusCore/Networking/HTTPHandler.swift:208-209](), [Packages/OsaurusCore/Services/Chat/ChatEngine.swift:10-34]()

---

## Endpoint Reference and Compatibility Layers

Osaurus implements standard industry APIs to support third-party SDKs, toolsets, and local clients without modification. Requests arriving at the server are parsed, authenticated, and dispatched through the `ChatEngine` or dedicated subsystem handlers [Packages/OsaurusCore/Services/Chat/ChatEngine.swift:10-34]().

| Method | Path | Format | Compatibility / Target |
|---|---|---|---|
| `GET` | `/models` | JSON | OpenAI / Ollama Model Discovery [Packages/OsaurusCore/Models/API/OpenAIAPI.swift:165-178]() |
| `POST` | `/chat/completions` | SSE / JSON | OpenAI Chat Completions |
| `POST` | `/completions` | SSE / JSON | OpenAI Legacy / FIM Completions |
| `POST` | `/messages` | SSE | Anthropic Messages API |
| `POST` | `/responses` | SSE / JSON | Open Responses API |
| `POST` | `/chat` | NDJSON | Ollama API |
| `GET` | `/agents` | JSON | Native Agent Directory |

Sources: [Packages/OsaurusCore/Models/API/OpenAIAPI.swift:165-178]()

---

## Core HTTP Handler and Routing

The `HTTPHandler` manages the NIO request lifecycle, applying security gates, path normalization, CORS headers, and response serialization via Server-Sent Events (SSE) and NDJSON [Packages/OsaurusCore/Networking/HTTPHandler.swift:208-209](). Authenticated requests are routed to internal model services, memory ingest endpoints, or agent execution loops. The `HTTPHandler` also manages thread-safe state for connection information, client IP, and response context [Packages/OsaurusCore/Networking/HTTPHandler.swift:16-139](). It records HTTP traces for diagnostic timing instrumentation [Packages/OsaurusCore/Networking/HTTPHandler.swift:158-206]().

For deep technical details on the request state machine, authentication gates, and streaming writers, see [Core HTTP Handler and Routing](#10.1).

Sources: [Packages/OsaurusCore/Networking/HTTPHandler.swift:16-139](), [Packages/OsaurusCore/Networking/HTTPHandler.swift:158-206](), [Packages/OsaurusCore/Networking/HTTPHandler.swift:208-209]()

---

## MCP Server and Remote Tunneling

The HTTP server embeds Model Context Protocol (MCP) provider endpoints and tool discovery hubs. Remote access and public URL exposures are coordinated via `RelayTunnelManager`, enabling secure WebSocket tunneling from `agent.osaurus.ai` down to the local runtime without requiring manual port forwarding.

For details on MCP server configuration, OAuth flows, stdio sandboxed runners, and tunneling, see [MCP Server and Remote Tunneling](#10.2).

Sources: [Packages/OsaurusCore/Networking/RelayTunnelManager.swift:1-20]()

---

## App Intents and System Integration

macOS system features—such as Shortcuts, Spotlight, and Siri—interact with Osaurus through App Intents like `AskOsaurusIntent` and `RunAgentIntent`. A core architectural invariant requires these system intents to delegate requests directly to the local HTTP server rather than invoking internal subsystems out-of-process.

For details on intent definitions, thin local clients, and system query handlers, see [App Intents and System Integration](#10.3).

Sources: [Packages/OsaurusCore/Networking/HTTPHandler.swift:208-209]()

---

## Networking Infrastructure and Global Proxy

Network requests originating from model downloads, repository syncs, and remote provider clients are funneled through the `OsaurusNetworking` package. `GlobalProxyConfiguration` and `GlobalProxySettings` allow operators to route all outbound LLM traffic and remote diagnostics through enterprise proxies or custom egress gateways.

For details on server bootstrap parameters, proxy propagation, and peer inference sharing, see [Networking Infrastructure and Global Proxy](#10.4).

Sources: [Packages/OsaurusCore/Models/Configuration/RemoteProviderConfiguration.swift:1-25]()

---

## Child Pages

- [Core HTTP Handler and Routing](#10.1)
- [MCP Server and Remote Tunneling](#10.2)
- [App Intents and System Integration](#10.3)
- [Networking Infrastructure and Global Proxy](#10.4)

---


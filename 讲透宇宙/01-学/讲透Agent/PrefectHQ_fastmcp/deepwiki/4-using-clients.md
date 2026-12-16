<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · page 4 Using Clients · fetched 2026-11-13 -->

# Using Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients/client.mdx](docs/clients/client.mdx)
- [fastmcp_slim/fastmcp/client/client.py](fastmcp_slim/fastmcp/client/client.py)
- [tests/client/client/test_client.py](tests/client/client/test_client.py)
- [tests/client/client/test_initialize.py](tests/client/client/test_initialize.py)

</details>



This page serves as a high-level guide to using the FastMCP client to interact with Model Context Protocol (MCP) servers. The `Client` class handles protocol details and connection management automatically, letting you focus on executing tools, reading resources, and managing sessions [docs/clients/client.mdx:12-14](). 

This is a parent page providing an architectural overview. For deep technical details, configuration options, and advanced features, please refer to the child pages:
- [Client Basics](#4.1) — Client class initialization, connection lifecycle, session management, and `fastmcp-slim[client]`.
- [Transports](#4.2) — Transport types (STDIO, HTTP, SSE, in-memory, MCPConfig), configuration, keep-alive, crash recovery, and transport inference.
- [Client Operations](#4.3) — Client methods for calling tools, reading resources, getting prompts, handling tasks, notifications, elicitation, and result hydration.
- [Client Authentication](#4.4) — OAuth client provider, token storage, browser-based authentication, token refresh, and bearer token auth.
- [Event Handlers](#4.5) — Callback handlers for logging, progress, roots, sampling, elicitation, and task notifications.
- [Client Groups](#4.6) — `ClientGroup` for orchestrating multiple MCP server connections behind one namespaced catalog, collision checking, and lifecycle.

## Client System Architecture

The client system uses a modular design where capability-specific mixins (`ClientToolsMixin`, `ClientResourcesMixin`, `ClientPromptsMixin`) are attached to the core `Client` class [fastmcp_slim/fastmcp/client/client.py:73-78](). It supports two protocol eras: **legacy** handshake-based negotiation and **modern** discovery-based negotiation (`negotiate_auto`) [fastmcp_slim/fastmcp/client/client.py:33]().

### Natural Language to Code Entity Mapping: Client Subsystems

```mermaid
graph TB
    subgraph "Client Interface Layer"
        Client["Client<br/>[fastmcp_slim/fastmcp/client/client.py]"]
    end
    
    subgraph "Capability Mixins"
        ClientToolsMixin["ClientToolsMixin<br/>[fastmcp_slim/fastmcp/client/mixins.py]"]
        ClientResourcesMixin["ClientResourcesMixin<br/>[fastmcp_slim/fastmcp/client/mixins.py]"]
        ClientPromptsMixin["ClientPromptsMixin<br/>[fastmcp_slim/fastmcp/client/mixins.py]"]
    end
    
    subgraph "Session & Protocol Management"
        ClientSession["ClientSession<br/>[mcp/client/session.py]"]
        NegotiateAuto["negotiate_auto<br/>[mcp/client/_probe.py]"]
    end
    
    subgraph "Transport Layer"
        ClientTransport["ClientTransport<br/>[fastmcp_slim/fastmcp/client/transports/base.py]"]
        FastMCPTransport["FastMCPTransport<br/>[fastmcp_slim/fastmcp/client/transports/memory.py]"]
        StdioTransport["StdioTransport<br/>[fastmcp_slim/fastmcp/client/transports/stdio.py]"]
        HttpTransport["StreamableHttpTransport<br/>[fastmcp_slim/fastmcp/client/transports/http.py]"]
        MCPConfigTransport["MCPConfigTransport<br/>[fastmcp_slim/fastmcp/client/transports/config.py]"]
    end
    
    Client --> ClientToolsMixin
    Client --> ClientResourcesMixin
    Client --> ClientPromptsMixin
    
    Client --> ClientSession
    ClientSession --> NegotiateAuto
    
    Client --> ClientTransport
    ClientTransport --> FastMCPTransport
    ClientTransport --> StdioTransport
    ClientTransport --> HttpTransport
    ClientTransport --> MCPConfigTransport
```

**Client Architecture Overview**

The `Client` class abstracts away transport mechanics, allowing identical client code to target in-memory instances, local subprocesses, or remote HTTP servers [docs/clients/client.mdx:49-50](). For comprehensive details on setup, initialization parameters, and session contexts, see [Client Basics](#4.1).

Sources: [docs/clients/client.mdx:12-50](), [fastmcp_slim/fastmcp/client/client.py:66-111]()

## Client Instantiation and Protocol Negotiation

When you instantiate `Client`, the framework automatically infers the appropriate transport mechanism based on the provided argument (e.g., a `FastMCP` server instance, a script `Path`, a URL string, or a configuration dictionary) [docs/clients/client.mdx:20-22]().

### Natural Language to Code Entity Mapping: Protocol Negotiation

```mermaid
graph LR
    subgraph "Client Initialization"
        ConnectMode["mode:<br/>'auto' | 'legacy'"]
        AutoInit["auto_initialize:<br/>bool"]
    end
    
    subgraph "Negotiation Logic"
        Probe["server/discover probe"]
        Handshake["initialize handshake"]
    end
    
    subgraph "Protocol Era"
        Modern["Modern (2026-07-28)"]
        Legacy["Legacy (<= 2025-11-25)"]
    end
    
    ConnectMode -- "auto" --> Probe
    Probe -- "Success" --> Modern
    Probe -- "Failure" --> Handshake
    Handshake --> Legacy
    ConnectMode -- "legacy" --> Handshake
```

**Client Constructor Flow**

By default, `mode="auto"` probes the server via `server/discover` and adopts the modern protocol era if supported, falling back to the legacy initialize handshake otherwise [fastmcp_slim/fastmcp/client/client.py:132-144](). For details on transport inference rules and explicit transport configurations, see [Transports](#4.2).

Sources: [docs/clients/client.mdx:20-22](), [fastmcp_slim/fastmcp/client/client.py:132-144](), [tests/client/client/test_initialize.py:28-36]()

## Connection Lifecycle and Session Management

All client interactions must occur within an `async with` context manager block [docs/clients/client.mdx:43](). Entering the context establishes the transport connection, performs protocol negotiation, and fetches server metadata such as server capabilities and instructions [docs/clients/client.mdx:123-141]().

Exiting the context cleanly terminates subprocess pipes, closes network connections, and cleans up active sessions. For deep dives into manual initialization (`auto_initialize=False`), session timeout tuning, and connection error handling, refer to [Client Basics](#4.1).

Sources: [docs/clients/client.mdx:43](), [docs/clients/client.mdx:123-141](), [tests/client/client/test_initialize.py:46-53]()

## Transport Layer Abstraction

FastMCP provides multiple transport options to suit various deployment topologies:
- **In-Memory (`FastMCPTransport`)**: Connects directly to a `FastMCP` server instance within the same process [docs/clients/client.mdx:60-68]().
- **STDIO (`StdioTransport`, `PythonStdioTransport`)**: Launches and communicates with local subprocesses via pipes, supporting process reuse via `keep_alive=True` [docs/clients/transports.mdx:14-85]().
- **HTTP / SSE (`StreamableHttpTransport`, `SSETransport`)**: Connects to remote HTTP or Server-Sent Events endpoints with customizable SSL and authentication headers [docs/clients/transports.mdx:110-147]().
- **MCP Config (`MCPConfigTransport`)**: Orchestrates multi-server layouts from a unified configuration dictionary [docs/clients/client.mdx:107-120]().

For detailed transport settings, keep-alive policies, crash recovery, and inference mechanics, see [Transports](#4.2).

Sources: [docs/clients/client.mdx:60-120](), [docs/clients/transports.mdx:12-173]()

## Client Operations and Capabilities

Once connected, the client exposes high-level, typed methods for interacting with server components:
- **Tools**: Execute server-side functions using `call_tool()` and discover definitions via `list_tools()` [docs/clients/client.mdx:46-53]().
- **Resources**: Retrieve static or templated files and data streams via `read_resource()` [docs/clients/client.mdx:132]().
- **Prompts**: Render reusable prompt templates using `get_prompt()`.
- **Background Tasks & Notifications**: Monitor long-running operations and handle asynchronous events.

For complete coverage of tool execution, result hydration, raw MCP protocol methods, and elicitation routines, see [Client Operations](#4.3).

Sources: [docs/clients/client.mdx:41-53](), [docs/clients/client.mdx:132](), [tests/client/client/test_client.py:29-189]()

## Event Handlers and Authentication

FastMCP clients support robust event handling and authentication mechanisms:
- **Event Handlers**: Register custom callbacks for logging (`LogHandler`), progress tracking (`ProgressHandler`), roots negotiation (`RootsHandler`), model sampling (`SamplingHandler`), and user elicitation [docs/clients/client.mdx:67-88](). For callback wiring and handler patterns, see [Event Handlers](#4.5).
- **Authentication**: Secure client connections using `BearerAuth` or full `OAuth` authorization code flows with dynamic client registration and automatic token refresh [docs/clients/transports.mdx:129-135](). For setup guides, see [Client Authentication](#4.4).
- **Client Groups**: Orchestrate multiple independent server connections behind a single namespaced catalog using `ClientGroup` [docs/clients/client.mdx:137](). For details, see [Client Groups](#4.6).

Sources: [docs/clients/client.mdx:67-137](), [docs/clients/transports.mdx:129-135]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · page 5 Protocol Servers · fetched 2026-11-19 -->

# Protocol Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Inbox.zig](src/Inbox.zig)
- [src/Metrics.zig](src/Metrics.zig)
- [src/Watchdog.zig](src/Watchdog.zig)
- [src/browser/tests/element/inner.html](src/browser/tests/element/inner.html)
- [src/server/Driver.zig](src/server/Driver.zig)
- [src/server/Link.zig](src/server/Link.zig)
- [src/server/Server.zig](src/server/Server.zig)
- [src/server/bidi/BiDi.zig](src/server/bidi/BiDi.zig)
- [src/server/bidi/browser.zig](src/server/bidi/browser.zig)
- [src/server/bidi/browsing_context.zig](src/server/bidi/browsing_context.zig)
- [src/server/bidi/emulation.zig](src/server/bidi/emulation.zig)
- [src/server/bidi/http_command.zig](src/server/bidi/http_command.zig)
- [src/server/bidi/session.zig](src/server/bidi/session.zig)
- [src/server/bidi/storage.zig](src/server/bidi/storage.zig)
- [src/server/bidi/testing.zig](src/server/bidi/testing.zig)
- [src/server/cdp/testing.zig](src/server/cdp/testing.zig)
- [src/server/http.zig](src/server/http.zig)

</details>



This page provides an overview of the protocol server implementations in Lightpanda: the Chrome DevTools Protocol (CDP) server for browser automation, the WebDriver BiDi server for modern WebDriver automation, and the Model Context Protocol (MCP) server designed for AI model integration. These servers offer the primary external interfaces for controlling and accessing the browser capabilities, each designed with different transport protocols and use cases in mind.

## Purpose and Scope

Lightpanda currently supports multiple protocol servers to address various automation and integration needs:

1. **Chrome DevTools Protocol (CDP) Server**: Implements the Chrome DevTools Protocol over WebSocket, widely used by automation tools such as Puppeteer and Playwright. It covers browser control, DOM inspection, debugging, and input simulation.

2. **WebDriver BiDi Server**: Implements the WebDriver BiDi (Bidirectional) protocol that combines the traditional WebDriver automation commands with modern bi-directional JSON messaging, supporting session management, browsing contexts, input emulation, and HTTP command handling. This enables compatibility with WebDriver Web APIs and supports hybrid HTTP+WebSocket session lifecycles.

3. **Model Context Protocol (MCP) Server**: Implements a distinct protocol over stdio or HTTP designed to facilitate AI model integration. This protocol focuses on providing AI models with structured document access, navigation tools, content extraction (such as Markdown rendering), and scripted interactions.

All protocol servers share the underlying browser infrastructure (`Browser`, `Session`, `Page`) but differ in message formats, lifecycle, and transport mechanisms.

Sources: [src/Server.zig:25-35,46-86,125-186](), [src/server/bidi/BiDi.zig:1-204](), [src/server/bidi/browsing_context.zig:1-198](), [src/cdp/CDP.zig:48-80]()

## Architecture Overview

The diagram below maps the major Lightpanda protocols and their main code entities, bridging the conceptual protocol spaces to the concrete implementation modules.

### Protocol Servers to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Automation["Browser Automation (Puppeteer, Playwright)"]
        AIIntegration["AI Agents (Claude, LLMs, MCP)"]
        Testing["Testing Frameworks"]
    end

    subgraph "Protocol Servers"
        Server["Server (src/Server.zig)"]

        subgraph CDP_Server
            CDP["CDP (src/server/cdp/CDP.zig)"]
            CDP_Domains["CDP Domains (accessibility.zig, fetch.zig, etc.)"]
        end

        subgraph BiDi_Server
            BiDi["WebDriver BiDi (src/server/bidi/BiDi.zig)"]
            BiDi_Session["Session (src/server/bidi/session.zig)"]
            BiDi_BrowsingContext["BrowsingContext (src/server/bidi/browsing_context.zig)"]
            BiDi_Input["Input simulation (src/server/bidi/input.zig)"]
            BiDi_HTTPCommand["WebDriver HTTP Command (src/server/bidi/http_command.zig)"]
        end

        subgraph MCP_Server
            MCP["MCP (src/server/mcp/MCP.zig)"]
            MCP_Tools["MCP Tools (navigation, extraction, evaluate, etc.)"]
            MCP_Resources["MCP Resources (mcp://page/html, markdown)"]
        end
    end

    subgraph "Core Browser"
        BrowserCore["Browser (src/browser/Browser.zig)"]
        SessionCore["Session (src/browser/Session.zig)"]
        PageCore["Page (src/browser/Page.zig)"]
    end

    Automation --> Server
    AIIntegration --> Server
    Server --> CDP
    Server --> BiDi
    Server --> MCP
    CDP --> CDP_Domains
    BiDi --> BiDi_Session
    BiDi --> BiDi_BrowsingContext
    BiDi --> BiDi_Input
    BiDi --> BiDi_HTTPCommand
    MCP --> MCP_Tools
    MCP --> MCP_Resources
    CDP --> BrowserCore
    BiDi --> BrowserCore
    MCP --> BrowserCore
    BrowserCore --> SessionCore
    SessionCore --> PageCore
```
Sources: [src/Server.zig:25-86](), [src/cdp/CDP.zig:45-80](), [src/server/bidi/BiDi.zig:1-204](), [src/server/bidi/browsing_context.zig:1-198]()

## Server Lifecycle and Connection Handling

The main server loop is organized in the `Server` struct (`src/Server.zig`). It listens on a TCP socket, accepts incoming connections, and dispatches workers to handle protocol sessions. The server supports HTTP parsing for WebSocket upgrades and session management.

Connections start in a HTTP phase for upgrade or command requests, then after successful upgrade or session initiation, they enter protocol-specific handling: CDP WebSocket, BiDi WebSocket or WebDriver HTTP commands, or MCP stdio.

### Connection Handling Flow
```mermaid
sequenceDiagram
    participant S as Server (src/Server.zig)
    participant W as Worker (src/Server.zig)
    participant L as Link (WebSocket endpoint, src/server/Link.zig)
    participant CDP as CDP (src/server/cdp/CDP.zig)
    participant BiDi as BiDi (src/server/bidi/BiDi.zig)
    participant MCP as MCP (src/server/mcp/MCP.zig)

    S->>S: listen on socket
    S->>S: accept incoming connection (TCP socket)
    S->>W: spawn worker thread (handle connection)
    W->>S: parse HTTP request
    alt Upgrade WebSocket
        W->>L: create Link for websocket framing
        alt CDP protocol
            W->>CDP: instantiate CDP protocol instance
            CDP->>BrowserCore: invoke browser control APIs
        else WebDriver BiDi protocol
            W->>BiDi: instantiate BiDi protocol instance
            BiDi->>BrowserCore: browsing context/session management
        else MCP protocol (stdio or HTTP)
            W->>MCP: instantiate MCP server instance
            MCP->>BrowserCore: AI model integration
        end
    else HTTP request (e.g. WebDriver commands)
        W->>BiDi_HTTPCommand: execute HTTP WebDriver command
        BiDi_HTTPCommand->>BrowserCore: perform browser actions
    end
```
Sources: [src/Server.zig:125-186](), [src/server/Link.zig:1-191](), [src/cdp/CDP.zig:45-80](), [src/server/bidi/BiDi.zig:1-204]()

## CDP Server Overview

The CDP server (`src/server/cdp/CDP.zig`) implements the Chrome DevTools Protocol, a widely adopted JSON-over-WebSocket protocol for browser automation and debugging.

- **Message Routing:** Incoming messages are parsed and dispatched to appropriate domain handlers (e.g. DOM, Network, Input domains).
- **Node Registry:** Maintains mapping between protocol node IDs and browser DOM nodes.
- **Memory Arenas:** Uses multiple `ArenaAllocator` instances for managing message, notification, page, and browser context lifetimes to avoid leaks and reduce allocation overhead.
- **STARTUP Session:** A special session hosting early initialization commands from automation drivers.
- **CDP Domains:** Provide functionality like accessibility tree serialization, network interception, page navigation, and input emulation.
- **Transport:** Primarily WebSocket.

For a detailed breakdown of the CDP server, see the dedicated child page: [Chrome DevTools Protocol (CDP)](#5.1).

Sources: [src/cdp/CDP.zig:45-176](), [src/cdp/domains/accessibility.zig:44-70]()

---

## WebDriver BiDi Server Overview

The WebDriver BiDi server (`src/server/bidi/BiDi.zig`) implements the modern bidirectional WebDriver protocol, enabling fine-grained browser automation through session and browsing context management as well as input control.

- **Sessions and Browsing Contexts:** Supports creation, navigation, and lifecycle management of WebDriver sessions and tabs/windows (browsing contexts).
- **Input Simulation:** Handles keyboard, mouse, touch, and wheel event emulation.
- **HTTP Commands:** Supports WebDriver HTTP command semantics alongside the WebSocket BiDi messages to allow hybrid session handling.
- **Node Registry & Remote Values:** Tracks element handles and serialization across client-server boundaries.
- **Subscriptions and Events:** Provides event notifications to clients through subscription mechanisms.
- **Transport:** Mixes HTTP and WebSocket with message parsing mapped to typed command structs.

For more detailed coverage, see the child page: [WebDriver BiDi](#5.3).

Sources: [src/server/bidi/BiDi.zig:1-204](), [src/server/bidi/browsing_context.zig:1-198](), [src/server/bidi/http_command.zig:1-201]()

---

## Model Context Protocol (MCP) Server Overview

The MCP server implements a custom protocol for AI model integration, focusing on enabling AI agents to interact with web content semantically:

- **Structured Access:** Services like navigation tools, content extraction (Markdown conversion), link detection, and script evaluation.
- **Resource URIs:** Defines access patterns like `mcp://page/html` and `mcp://page/markdown` for content retrieval.
- **Transports:** Supports stdio and HTTP transports with JSON-RPC message handling.
- **Browser Session Integration:** Connects MCP commands to browser sessions and pages.

This protocol provides a high-level interface tailored for AI-driven workflows rather than low-level browser control.

Refer to the child page for full architecture and details: [Model Context Protocol (MCP)](#5.2).

---

## Server Infrastructure Components

All protocol servers run atop a shared infrastructure implemented primarily in `src/Server.zig` and supporting modules:

- **Server Loop:** Uses an IO engine for event-driven, non-blocking socket handling.
- **Driver and Link:** Abstract the distinctions between each protocol and WebSocket framing.
- **HTTP Upgrade Handling:** Parses incoming HTTP to upgrade to WebSocket connections for CDP and BiDi.
- **Inbox:** Thread-safe message queue used for communication between the network thread and protocol worker threads.
- **Watchdog:** Monitors worker liveness to detect stalls or crashes.
- **Notification Bus and Metrics:** Support real-time event dispatch and usage telemetry.

For an in-depth look, see the dedicated child page on [Server Infrastructure](#5.4).

---

## Summary

Lightpanda’s protocol servers provide robust, modular implementations for browser automation and AI integration covering multiple protocols:

| Protocol Server            | Key Features                                   | Main Code Modules                      | Transport       | Child Page Reference           |
|----------------------------|------------------------------------------------|--------------------------------------|-----------------|-------------------------------|
| Chrome DevTools Protocol (CDP) | WebSocket JSON RPC, domain handlers, node registry, accessibility, input emulation | `src/server/cdp/CDP.zig` and domains | WebSocket       | [Chrome DevTools Protocol (CDP)](#5.1)    |
| WebDriver BiDi             | Bi-directional WebDriver, sessions, input simulation, HTTP commands               | `src/server/bidi/BiDi.zig` and modules | HTTP + WebSocket | [WebDriver BiDi](#5.3)    |
| Model Context Protocol (MCP) | AI-oriented tooling: navigation, extraction, evaluate, resources                 | `src/server/mcp/MCP.zig` and tools     | stdio, HTTP     | [Model Context Protocol (MCP)](#5.2) |

This modular server architecture leverages common core browser primitives while providing specialized protocol handling layers suited for automation, AI, and standard-compliant web driver tooling.

---

## Further Reading

- For implementation details of each protocol server, see respective child pages:
  - [Chrome DevTools Protocol (CDP)](#5.1)
  - [Model Context Protocol (MCP)](#5.2)
  - [WebDriver BiDi](#5.3)
  - [Server Infrastructure](#5.4)

---

Sources:  
[src/Server.zig:25-86,125-186](),  
[src/server/cdp/CDP.zig:40-180](),  
[src/server/bidi/BiDi.zig:1-204](),  
[src/server/bidi/browsing_context.zig:1-198](),  
[src/server/bidi/http_command.zig:1-201](),  
[src/server/Link.zig:1-191]()

---


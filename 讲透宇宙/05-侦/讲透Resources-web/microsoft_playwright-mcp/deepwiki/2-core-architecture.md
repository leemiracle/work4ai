<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright-mcp · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a high-level overview of the Playwright MCP system architecture, explaining how the major components fit together. It covers the package structure, server implementation approach, transports, and browser context management strategy. 

As a parent page, this section introduces high-level concepts and links to detailed child pages:
- Package distribution and versioning: see [Package Structure and Distribution](#2.1)
- MCP protocol integration and server lifecycle: see [MCP Server Implementation](#2.2)
- Communication transports and allowed hosts: see [Transport Layer](#2.3)
- Browser profile modes and connection strategies: see [Browser Context Management](#2.4)

## System Overview

The Playwright MCP system consists of three main architectural layers: a client-facing MCP server, a Playwright browser automation layer, and multiple execution modes for browser control. The system is designed to enable LLMs and IDEs to perform browser automation through structured accessibility data rather than visual recognition.

### High-Level Component Architecture

**Diagram: Core System Components and Data Flow**

```mermaid
graph TB
    subgraph "Entry_Points"
        CLI[""cli.js""]
        API[""index.js<br/>createConnection()""]
    end
    
    subgraph "MCP_Protocol_Layer"
        Server[""Server<br/>@modelcontextprotocol/sdk""]
        StdioTransport[""StdioServerTransport""]
        SSETransport[""SSEServerTransport""]
    end
    
    subgraph "Browser_Layer"
        BrowserContext[""BrowserContext<br/>playwright API""]
        PWCore[""playwright-core<br/>v1.65.0-alpha-2026-10-30""]
        CoreBundle[""coreBundle.tools""]
    end
    
    subgraph "Tool_System"
        Tools[""MCP Tools Registry""]
    end
    
    CLI --> CoreBundle
    API --> CoreBundle
    
    CoreBundle --> Server
    Server --> StdioTransport
    Server --> SSETransport
    
    Server --> Tools
    Tools --> BrowserContext
    BrowserContext --> PWCore
```

**Sources:** [package.json:48-50](), [index.js:19](), [package.json:39-42](), [package.json:44-47]()

### Package Entry Points

The system provides two primary entry points that delegate the core logic to `playwright-core`.

| Entry Point | File | Purpose | Implementation |
|-------------|------|---------|---------------|
| **Programmatic API** | `index.js` | Embed MCP server in applications | Exports `createConnection` [index.js:19]() |
| **CLI** | `cli.js` | Standalone server execution | Binary wrapper defined in `bin` [package.json:48-50]() |

**Programmatic API:**
The `index.js` file serves as the main entry point for the library, defining the `createConnection` function which accepts a `Config` object and an optional `contextGetter` [index.d.ts:21]().

**CLI Binary:**
The `playwright-mcp` binary [package.json:48-50]() is the main executable. It is mapped to `cli.js` [package.json:49]() and is used to launch the server from the command line, supporting various transport modes.

**Sources:** [index.d.ts:21](), [package.json:48-50](), [package.json:34-37]()

## Package Structure and Distribution

The `@playwright/mcp` package acts as a distribution vehicle for Playwright's MCP capabilities, relying heavily on `playwright-core` [package.json:41]() and `@modelcontextprotocol/sdk` [package.json:44](). For full details on npm layout, exports maps, dependency topologies, and Docker distributions, see [Package Structure and Distribution](#2.1).

**Sources:** [package.json:32-51](), [index.d.ts:17-21]()

## MCP Server Implementation

The MCP server implementation utilizes the `@modelcontextprotocol/sdk` [package.json:44]() to facilitate communication between the LLM client and browser automation tools. 

**Diagram: Natural Language to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserIntent[""Navigate to example.com""]
        LLM[""LLM / MCP Client""]
    end

    subgraph "Code_Entity_Space"
        CreateConn[""createConnection()""]
        Config[""Config Object""]
        ToolRegistry[""MCP Server Tools""]
        PWAPI[""BrowserContext / Page""]
    end

    UserIntent --> LLM
    LLM -- "MCP JSON-RPC" --> CreateConn
    CreateConn --> Config
    CreateConn --> ToolRegistry
    ToolRegistry -- "browser_navigate" --> PWAPI
```

**Sources:** [index.d.ts:18-21](), [package.json:44]()

The `createConnection` function returns a `Promise<Server>` [index.d.ts:21](), where `Server` is the MCP SDK server class [index.d.ts:17](). For details on the server lifecycle, tool registration, and core delegation, see [MCP Server Implementation](#2.2).

**Sources:** [index.d.ts:17-21]()

## Transport Layer

The architecture supports flexible communication channels (transports) to accommodate different client environments, including standard input/output (STDIO), HTTP/SSE, and WebSockets, alongside DNS-rebinding protection via `allowedHosts`. For implementation details, see [Transport Layer](#2.3).

**Sources:** [package.json:44]()

## Browser Context Management

Playwright MCP manages browser instances and contexts to provide a stable execution environment. It supports persistent profiles versus isolated modes, user data directories, storage states, CDP endpoints, and remote Playwright endpoints. For details on these configuration options and browser startup flows, see [Browser Context Management](#2.4).

**Sources:** [index.d.ts:18-21]()

---


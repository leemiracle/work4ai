<!-- source: DeepWiki mcp.deepwiki.com · repo czlonkowski/n8n-mcp · page 10 Integration Guides · fetched 2026-11-13 -->

# Integration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CLAUDE_CODE_SETUP.md](docs/CLAUDE_CODE_SETUP.md)
- [docs/CURSOR_SETUP.md](docs/CURSOR_SETUP.md)
- [docs/WINDSURF_SETUP.md](docs/WINDSURF_SETUP.md)
- [docs/img/cc_command.png](docs/img/cc_command.png)
- [docs/img/cc_connected.png](docs/img/cc_connected.png)
- [docs/img/cursor_tut.png](docs/img/cursor_tut.png)
- [docs/img/skills.png](docs/img/skills.png)
- [docs/img/windsurf_tut.png](docs/img/windsurf_tut.png)
- [src/index.ts](src/index.ts)
- [src/mcp-engine.ts](src/mcp-engine.ts)
- [src/types/additional-tools.ts](src/types/additional-tools.ts)
- [src/types/index.ts](src/types/index.ts)

</details>



## Purpose and Scope

This document provides an overview of integration patterns for `n8n-mcp`, covering how to connect the MCP server to different clients and embed it in larger applications. It explains the available transport modes (stdio vs HTTP), deployment architectures, and configuration strategies.

For specific integration instructions:
- **Claude Desktop setup**: See [Claude Desktop Integration](#10.1)
- **Embedding n8n-mcp as a library**: See [N8NMCPEngine Library Usage](#10.2)

For deployment-specific guides, see [Deployment Guide](#3), including Docker (#3.1), HTTP Server (#3.3), and Railway (#3.4) deployments.

---

## Integration Architecture Overview

The following diagram bridges the Natural Language Space (how users think of integrations) to the Code Entity Space (specific classes and files handling those integrations).

### Integration Component Mapping
```mermaid
graph TB
    subgraph "MCP Clients (Natural Language)"
        Claude["Claude Desktop / Claude Code<br/>(stdio only)"]
        Browser["Web Browser / IDEs<br/>(Cursor, Windsurf)"]
        CustomClient["Custom MCP Client<br/>(any transport)"]
    end
    
    subgraph "Integration Layer (Code Entities)"
        MCPRemote["mcp-remote<br/>(stdio ↔ HTTP bridge)"]
        DirectStdio["Direct stdio<br/>(process spawn)"]
        LibraryAPI["N8NMCPEngine<br/>src/mcp-engine.ts"]
    end
    
    subgraph "Transport Modes (System Names)"
        StdioMode["MCP_MODE=stdio<br/>N8NDocumentationMCPServer<br/>StdioServerTransport"]
        HttpMode["MCP_MODE=http<br/>SingleSessionHTTPServer<br/>StreamableHTTPServerTransport"]
    end
    
    subgraph "Deployment Options (Infrastructure)"
        LocalNode["Local Node.js<br/>(npx n8n-mcp)"]
        DockerContainer["Docker Container<br/>ghcr.io/czlonkowski/n8n-mcp"]
        CloudPlatform["Cloud Platform<br/>(Railway, VPS)"]
        EmbeddedApp["Embedded in Application<br/>(N8NMCPEngine)"]
    end
    
    Claude -->|spawn process| DirectStdio
    Claude -->|via bridge| MCPRemote
    Browser --> MCPRemote
    CustomClient --> MCPRemote
    CustomClient --> DirectStdio
    CustomClient --> LibraryAPI
    
    DirectStdio --> StdioMode
    MCPRemote -->|HTTP + AUTH_TOKEN| HttpMode
    LibraryAPI --> HttpMode
    
    StdioMode --> LocalNode
    StdioMode --> DockerContainer
    HttpMode --> LocalNode
    HttpMode --> DockerContainer
    HttpMode --> CloudPlatform
    HttpMode --> EmbeddedApp
```

**Sources:** [src/mcp-engine.ts:35-49](), [src/index.ts:1-52](), [docs/CLAUDE_CODE_SETUP.md:11-16]()

---

## Transport Modes

n8n-mcp supports two primary transport modes, selected via the `MCP_MODE` environment variable.

### stdio Transport

The stdio transport uses standard input/output for communication. This is the default mode and is designed for local, single-user scenarios such as Claude Desktop or IDE integrations.

**Key Characteristics:**
- No authentication required by default.
- No network exposure.
- Native mode for Claude Desktop, Claude Code, Cursor, and Windsurf.
- Shutdown via `stdin` close or `SIGTERM`.

**Implementation Details:**
- **Server class**: `N8NDocumentationMCPServer` [src/index.ts:11]()
- **Transport**: `StdioServerTransport` (standard MCP SDK transport).

### HTTP Transport

The HTTP transport enables remote access via HTTP/HTTPS with authentication and session management.

**Key Characteristics:**
- **Bearer token authentication**: Required for all requests when configured.
- **Network accessible**: Supports local or remote hosting (e.g., Railway).
- **SSE streaming support**: Provided by the underlying transport.
- **Multiple concurrent sessions**: Managed by the session map in multi-tenant mode.

**Implementation Details:**
- **Server class**: `SingleSessionHTTPServer` [src/mcp-engine.ts:36-43]()
- **Engine Interface**: `N8NMCPEngine` [src/mcp-engine.ts:35-199]() provides the high-level API for HTTP-based integration.

**Sources:** [src/mcp-engine.ts:35-49](), [src/index.ts:8-11](), [docs/CLAUDE_CODE_SETUP.md:34-41]()

---

## Integration Pattern 1: Local IDEs and CLI (stdio)

This is the most common integration where an IDE (Cursor, Windsurf) or CLI (Claude Code) spawns the n8n-mcp process directly via `npx`.

### Stdio Flow Diagram
```mermaid
sequenceDiagram
    participant Client as "Claude Code / Cursor"
    participant Spawn as "Node.js Process (npx n8n-mcp)"
    participant Engine as "N8NMCPEngine"
    participant Server as "N8NDocumentationMCPServer"
    
    Client->>Spawn: spawn('npx', ['n8n-mcp'])
    Spawn->>Server: Start with MCP_MODE=stdio
    Server->>Client: JSON-RPC Ready
    Client->>Server: tools/list
    Server->>Client: Return 36 Tools (23 Doc + 13 Mgmt)
```

**Configuration Examples:**
- **Claude Code**: Added via `claude mcp add n8n-mcp` [docs/CLAUDE_CODE_SETUP.md:11-16]().
- **Cursor**: Configured in `.cursor/mcp.json` [docs/CURSOR_SETUP.md:19-34]().
- **Windsurf**: Configured via raw MCP config [docs/WINDSURF_SETUP.md:24-39]().

**Sources:** [docs/CLAUDE_CODE_SETUP.md:11-53](), [docs/CURSOR_SETUP.md:19-53](), [docs/WINDSURF_SETUP.md:24-58]()

---

## Integration Pattern 2: Library/Embedded Usage

The `N8NMCPEngine` class allows embedding n8n-mcp capabilities directly into other Node.js applications. This is useful for building custom multi-tenant MCP gateways or specialized n8n management tools.

**Key Methods in N8NMCPEngine:**
- `processRequest(req, res, instanceContext?)`: Processes an incoming MCP request with optional tenant-specific credentials [src/mcp-engine.ts:72-83]().
- `healthCheck()`: Returns engine status, memory usage, and session activity [src/mcp-engine.ts:94-120]().
- `exportSessionState()`: Exports active sessions for persistence [src/mcp-engine.ts:146-152]().
- `restoreSessionState(sessions)`: Re-hydrates sessions after a restart [src/mcp-engine.ts:170-176]().

**InstanceContext [src/types/instance-context.ts]:**
Used to dynamically provide `n8nApiUrl` and `n8nApiKey` per request [src/mcp-engine.ts:65-70]().

**Sources:** [src/mcp-engine.ts:35-199](), [src/index.ts:8-34]()

---

## Integration Pattern 3: Claude Skills

n8n-mcp can be supercharged using specialized Claude Code skills from the `n8n-skills` repository. These provide the LLM with expert knowledge on n8n expression syntax, validation, and architectural patterns.

**Installation Methods:**
- **Plugin**: `/plugin install czlonkowski/n8n-skills` [docs/CLAUDE_CODE_SETUP.md:127]().
- **Manual**: Copying skills to `~/.claude/skills/` [docs/CLAUDE_CODE_SETUP.md:141-150]().

**Sources:** [docs/CLAUDE_CODE_SETUP.md:109-154]()

---

## Next Steps

- **[Claude Desktop Integration](#10.1)** — Step-by-step config for the most common client.
- **[N8NMCPEngine Library Usage](#10.2)** — Deep dive into programmatic integration and the `N8NMCPEngine` API.
- **[Deployment Guide](#3)** — Detailed instructions for Railway, Docker, and local setup.

**Sources:** All sections above.

---


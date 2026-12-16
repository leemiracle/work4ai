<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright-mcp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides a high-level introduction to the Playwright MCP project, its thin-wrapper architecture over upstream Playwright, execution modes, and high-level system organization. It explains what the project is—an MCP server exposing Playwright browser automation to Large Language Models (LLMs)—and how it bridges natural language requests to code entities [README.md:1-4](), [CLAUDE.md:3-6]().

For detailed information about specific subsystems, refer to the child pages:
- Installation, MCP client configuration (Claude Desktop, VS Code, Cursor), `--port` HTTP mode, Docker usage, and devcontainer setup: see [Getting Started](#1.1).
- Programmatic API (`createConnection` in `index.js`/`index.d.ts`) and CLI interface (`cli.js`, `playwright-mcp` binary), flags, and embedding: see [API Reference](#1.2).

## Project Purpose and Thin-Wrapper Architecture

The `@playwright/mcp` package is a Model Context Protocol (MCP) server that enables LLMs to control web browsers via Playwright [README.md:1-4](). Instead of relying on pixel-based screenshots or resource-heavy vision models, the server exposes structured accessibility trees that LLMs can process directly for deterministic automation [README.md:15-17]().

The codebase acts as a thin wrapper around the Playwright monorepo. The core server implementation and tool definitions live upstream in `packages/playwright-core/src/tools/`, while this repository packages them into `@playwright/mcp` via `cli.js` and `index.js` [CLAUDE.md:3-6](). It pins a specific alpha version of `playwright-core` and copies upstream type definitions like `config.d.ts` [package.json:39-42](), [CLAUDE.md:5-6]().

Sources: [README.md:1-17](), [package.json:39-42](), [CLAUDE.md:3-6]()

## Distribution Channels and Code Entry Points

The project distributes through npm packages, container images, and browser extensions, all converging on core entry points like `cli.js` and `index.js`.

Title: "Distribution to Code Entry Point Mapping"
```mermaid
graph TB
    subgraph "Distribution"
        NPM["NPM Package '@playwright/mcp'"[package.json:2-3]]
        Docker["Docker Image 'playwright-mcp-dev:latest'"[package.json:27-29]]
    end
    
    subgraph "Code Entity Space"
        CLI["CLI Entrypoint 'cli.js'"[package.json:49-49]]
        API["Programmatic API 'index.js'"[package.json:34-37]]
        ServerClass["MCP Server '@modelcontextprotocol/sdk'"[package.json:44-44]]
        PWCore["Upstream Core 'playwright-core'"[package.json:41-41]]
    end
    
    NPM --> CLI
    NPM --> API
    Docker --> CLI
    
    CLI --> ServerClass
    API --> ServerClass
    ServerClass --> PWCore
```

- **NPM Package**: The primary distribution mechanism (`@playwright/mcp`), exposing the `playwright-mcp` binary mapped to `cli.js` and the programmatic entry point in `index.js` [package.json:2-50]().
- **Docker Image**: Multi-architecture containers built via `Dockerfile` for isolated server environments [package.json:27-29]().

Sources: [package.json:2-50](), [README.md:28-45]()

## High-Level Architecture

The architecture bridges the Natural Language Space (LLM client interactions) to the Code Entity Space (Playwright automation engine) through the Model Context Protocol.

Title: "Natural Language to Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        LLM["LLM Client (VS Code, Claude Desktop, Cursor)"[README.md:21-21]]
    end
    
    subgraph "Transport Layer"
        Transport["StdioServerTransport / SSEServerTransport"[package.json:44-44]]
    end
    
    subgraph "Code Entity Space"
        Conn["createConnection() index.js"[package.json:34-37]]
        Server["Server class @modelcontextprotocol/sdk"[package.json:44-44]]
        Core["playwright-core engine"[package.json:41-41]]
    end
    
    LLM --> Transport
    Transport --> Conn
    Conn --> Server
    Server --> Core
```

The MCP server initializes via `createConnection()` exported from `index.js`, creating an instance of `Server` from `@modelcontextprotocol/sdk` [package.json:34-44](). Transports handle communication over `STDIO`, HTTP/SSE, or WebSockets, delegating execution to `playwright-core` browser contexts [package.json:41-44]().

Sources: [package.json:34-44](), [README.md:21-22]()

---


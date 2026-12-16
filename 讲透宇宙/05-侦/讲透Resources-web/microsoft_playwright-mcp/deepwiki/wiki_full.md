# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [index.d.ts](index.d.ts)

</details>



This page guides you through installing, configuring, and running the Playwright MCP server. It covers **standalone server mode**, **MCP client configuration** (VS Code, Cursor, Claude Desktop, etc.), **HTTP/WebSocket mode via `--port`**, **Docker image deployment**, and **devcontainer setup**.

## Prerequisites and Installation Overview

The Playwright MCP server has minimal runtime dependencies and is distributed via npm and container registries.

- **Node.js 18 or newer** [README.md:20]()
- **An MCP client** such as VS Code, Cursor, Claude Desktop, or Claude Code [README.md:21]()

### Installation and Execution Architecture

```mermaid
graph TB
    User["User / AI Agent"]
    
    subgraph "Installation Methods"
        NPX["npx @playwright/mcp@latest"]
        DockerRun["docker run mcr.microsoft.com/playwright/mcp"]
        Devcontainer["Devcontainer Setup (.devcontainer/devcontainer.json)"]
    end
    
    subgraph "Code Entities"
        CLI["cli.js Entry Point"]
        Conn["createConnection() in index.d.ts"]
        DockerImage["Dockerfile Runtime"]
    end
    
    User --> NPX
    User --> DockerRun
    User --> Devcontainer
    
    NPX --> CLI
    CLI --> Conn
    DockerRun --> DockerImage
```

Sources: [README.md:19-22](), [Dockerfile:60-80](), [.devcontainer/devcontainer.json:1-21]()

---

## Basic Installation for MCP Clients

Most MCP clients integrate the server by configuring an `mcpServers` entry that invokes `@playwright/mcp@latest` via `npx` [README.md:34-45]().

### Standard Client Configuration

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": [
        "@playwright/mcp@latest"
      ]
    }
  }
}
```

### Client-Specific Quick Start

- **VS Code**: Use the one-click install badges or configure `.vscode/mcp.json` [README.md:47-48]()
- **Cursor**: Navigate to `Cursor Settings` -> `MCP` -> `Add new MCP Server`, setting the command type to `npx @playwright/mcp@latest` [README.md:202]()
- **Claude Code**: Run `claude mcp add playwright npx @playwright/mcp@latest` [README.md:101]()
- **Cline**: Add configuration block utilizing `stdio` transport and `-y` flag in `cline_mcp_settings.json` [README.md:125-131]()

Sources: [README.md:34-204]()

---

## Server Initialization and First Run

When launched, the server executes `cli.js`, which invokes `createConnection()` defined in `index.d.ts` to spin up the Model Context Protocol connection over standard input/output (`STDIO`) or network transports.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant CLI as "cli.js"
    participant Conn as "createConnection() [index.d.ts]"
    
    Client->>CLI: Spawn process (npx @playwright/mcp)
    CLI->>Conn: Initialize connection with Config
    Conn->>Client: Establish transport handshake
    Client->>Conn: Request tools/list
    Conn->>Client: Return tool definitions from coreBundle
```

**Key Behaviors:**
1. **Lazy Loading**: The underlying browser instance is not spawned until a tool requiring browser automation (such as navigation or snapshots) is actively invoked.
2. **Standard I/O Transport**: By default, communication flows through standard input and output streams.

Sources: [index.d.ts:21](), [README.md:28-45]()

---

## HTTP and Port Mode (`--port`)

In addition to standard I/O, the server supports running as an HTTP/WebSocket server using the `--port` flag. This allows remote or multi-client HTTP architectures to attach to a shared browser context.

```bash
npx @playwright/mcp@latest --port 8080 --host 127.0.0.1
```

When running in HTTP mode:
- The server exposes SSE (Server-Sent Events) and WebSocket transport endpoints.
- Security controls such as `allowedHosts` protect against DNS rebinding attacks.

Sources: [README.md:34-45](), [Dockerfile:80]()

---

## Docker Image Usage

The project provides a multi-stage `Dockerfile` optimized for headless execution in containerized environments [Dockerfile:1-80]().

### Build and Run

To build the Docker image locally:
```bash
docker build -t playwright-mcp .
```

To run the container in headless mode with Chromium:
```bash
docker run -it -p 8080:8080 playwright-mcp
```

### Dockerfile Stages

```mermaid
graph LR
    Base["base stage: node:lts-slim + apt dependencies [Dockerfile:12]"]
    Builder["builder stage: npm ci [Dockerfile:38]"]
    Browser["browser stage: playwright-core install [Dockerfile:55]"]
    Runtime["runtime stage: node user + ENTRYPOINT [Dockerfile:62]"]
    
    Base --> Builder
    Base --> Browser
    Browser --> Runtime
    Builder --> Runtime
```

The runtime container executes `cli.js` with `--headless`, `--browser chromium`, and `--no-sandbox` flags [Dockerfile:80]().

Sources: [Dockerfile:1-80]()

---

## Devcontainer Setup

For development within containerized workspaces, a complete `.devcontainer` configuration is included [.devcontainer/devcontainer.json:1-21]().

### Devcontainer Configuration

The container runs on the official Playwright base image with privileged settings, rootless remote user `pwuser`, and forwarded noVNC ports [.devcontainer/devcontainer.json:3-20]():

```json
{
  "$schema": "https://raw.githubusercontent.com/devcontainers/spec/main/schemas/devContainer.schema.json",
  "name": "Playwright",
  "image": "mcr.microsoft.com/playwright/v1.61.0-noble",
  "privileged": true,
  "init": true,
  "remoteUser": "pwuser",
  "forwardPorts": [
    6080
  ],
  "portsAttributes": {
    "6080": {
      "label": "noVNC"
    }
  }
}
```

Sources: [.devcontainer/devcontainer.json:1-21]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [README.md](README.md)
- [index.d.ts](index.d.ts)
- [index.js](index.js)
- [tests/library.spec.ts](tests/library.spec.ts)

</details>



This page provides a technical reference for the programmatic API (`createConnection` in `index.js` and `index.d.ts`) and the CLI interface (`playwright-mcp` binary), detailing CLI flags, execution options, and how to embed the server within Node.js applications.

## Programmatic API

The package exports `createConnection` as the primary entry point for Node.js applications. This function initializes the Model Context Protocol (MCP) server instance and registers the browser automation tools bundle.

### createConnection

```typescript
export declare function createConnection(
  config?: Config, 
  contextGetter?: () => Promise<BrowserContext>
): Promise<Server>;
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | `Config` | Optional configuration object defining capabilities, browser settings, and security constraints. |
| `contextGetter` | `() => Promise<BrowserContext>` | Optional async factory function returning a Playwright `BrowserContext`. When supplied, the server uses this context instead of launching a managed instance. |

**Implementation Details:**
The entry point script `index.js` operates as a thin wrapper that imports the `tools` bundle from `playwright-core`. The `createConnection` function is exported directly from this internal bundle [index.js:18-19](). The function returns a `Promise` resolving to an MCP `Server` instance [index.d.ts:21]().

Sources: [index.d.ts:17-21](), [index.js:18-19]()

### Node.js Embedding and Usage

The library supports both ESM and CommonJS paradigms. When consumed programmatically, it allows custom transports or lifecycle hooks to be embedded into larger Node.js services.

```javascript
// CommonJS / Dynamic Import Example
const playwrightMCP = await import('@playwright/mcp');
const server = await playwrightMCP.createConnection({
  capabilities: ['vision', 'pdf']
});
```

Sources: [tests/library.spec.ts:20-28](), [index.d.ts:18-21]()

---

## CLI Interface

The package exposes its CLI binary through standard distribution channels (`npx @playwright/mcp`). 

### Command Execution and Flags

The CLI parses options via `playwright-core` utilities to map arguments to the server lifecycle.

| Flag / Option | Description |
|---------------|-------------|
| `--config <path>` | Specifies the file path to a JSON configuration file. |
| `--port <number>` | Activates HTTP/SSE transport binding on the designated port. Defaults to STDIO if unassigned. |
| `--caps <list>` | Comma-delimited list of active tool capabilities (e.g., `vision,pdf,testing`). |
| `--browser <type>` | Chooses the target browser engine (`chromium`, `firefox`, or `webkit`). |

Sources: [README.md:38-41](), [index.d.ts:18-21]()

### Subcommand: `install-browser`

The CLI includes an installation subcommand to provision required browser binaries, bypassing the standard MCP server startup routine when executed.

```bash
npx @playwright/mcp install-browser
```

Sources: [README.md:783-791]()

---

## System Integration Diagrams

### Programmatic Entity Mapping
This diagram maps high-level API concepts and natural language references to specific code entities and internal module bundles.

Title: Programmatic Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        PublicAPI[""Public API Entry Point""]
        CoreBundle[""Playwright Core Tool Bundle""]
        MCPServer[""MCP Protocol Server""]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        CC[""createConnection() in index.js""]
        CB[""coreBundle in playwright-core/lib/coreBundle""]
        TR[""tools.createConnection""]
        MCPS[""Server Class from @modelcontextprotocol/sdk""]
    end

    PublicAPI --> CC
    CoreBundle --> CB
    MCPServer --> MCPS

    CC -- "requires" --> CB
    CB -- "defines" --> TR
    TR -- "instantiates" --> MCPS
```

Sources: [index.js:18-19](), [index.d.ts:17-21]()

### Data Flow: CLI to Browser Context
This diagram traces the flow of execution from command line inputs through programmatic wrappers down to browser automation layers.

Title: Data Flow from CLI to Browser Instance

```mermaid
graph LR
    subgraph "InputSpace"["Input Space"]
        CLI[""CLI Binary (npx @playwright/mcp)""]
        ARGS[""Command Line Arguments / Config""]
    end

    subgraph "LogicSpace"["Logic Space"]
        TR[""tools.createConnection""]
        BC[""BrowserContext""]
    end

    subgraph "OutputSpace"["Output Space"]
        STDIO[""Process STDIO Transport""]
        SSE[""HTTP / SSE Transport""]
        BROWSER[""Playwright Browser Engine""]
    end

    CLI --> ARGS
    ARGS --> TR
    TR --> BC
    BC --> BROWSER
    TR --> STDIO
    TR --> SSE
```

Sources: [index.js:18-19](), [index.d.ts:17-21](), [tests/library.spec.ts:20-28]()

---

## Tool Reference Summary

Tools are exposed dynamically based on the active capability set configured in the `Config` structure or specified via CLI flags.

### Core Capability
Loaded by default, supplying base browser navigation and inspection capabilities:
* `browser_navigate`: Transitions the active page to a target URL.
* `browser_click`: Interacts with DOM elements using accessibility ref identifiers or selectors.
* `browser_type`: Injects keystrokes into editable fields.
* `browser_snapshot`: Retrieves the structured accessibility tree.

### Specialized Capabilities
* `vision`: Enables coordinate-based mouse interactions.
* `pdf`: Exposes document export functionality.
* `testing`: Integrates explicit validation and assertion utilities.

Sources: [README.md:13-18](), [index.d.ts:17-21]()

---

# Page: Core Architecture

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

# Page: Package Structure and Distribution

# Package Structure and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release.md](.claude/skills/release.md)
- [.npmignore](.npmignore)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server.json](server.json)

</details>



This page details the structure and multi-channel distribution of `@playwright/mcp`, covering its npm package architecture, dependency topology, registry manifest configuration (`server.json`), packaging constraints (`.npmignore`), and containerized distribution.

## Purpose and Scope

The package serves as a lightweight distribution wrapper around the core browser automation and Model Context Protocol (MCP) server logic maintained within the upstream Playwright monorepo. It configures standard Node.js module exports, CLI binaries, dependency mappings, and registry manifests required for publishing to npm and the MCP registry.

Sources: [package.json:1-51](), [server.schema.json:1-21]()

## Package Manifest and Dependency Topology

The package manifest (`package.json`) defines the core project metadata, binaries, script pipelines, and pinned dependencies on the Playwright ecosystem.

```mermaid
graph TD
    subgraph "NPM Package: @playwright/mcp"
        [PackageJson] -- "package.json"
        [LockFile] -- "package-lock.json"
        [ServerManifest] -- "server.json"
    end

    subgraph "Core Dependencies"
        [PlaywrightCore] -- "playwright-core@1.65.0-alpha-2026-10-30"
        [PlaywrightRuntime] -- "playwright@1.65.0-alpha-2026-10-30"
    end

    subgraph "Development Dependencies"
        [McpSdk] -- "@modelcontextprotocol/sdk@^1.25.2"
        [TestRunner] -- "@playwright/test@1.65.0-alpha-2026-10-30"
        [NodeTypes] -- "@types/node@^24.3.0"
    end

    [PackageJson] --> [PlaywrightCore]
    [PackageJson] --> [PlaywrightRuntime]
    [PackageJson] --> [McpSdk]
    [PackageJson] --> [TestRunner]
    [PackageJson] --> [NodeTypes]
```
Sources: [package.json:1-51](), [package-lock.json:1-26]()

| Property | Value | Code Reference / Purpose |
|----------|-------|--------------------------|
| Package Name | `@playwright/mcp` | npm registry identifier [package.json:2]() |
| Version | `0.0.84` | Semver package version [package.json:3]() |
| MCP Name | `io.github.microsoft/playwright-mcp` | MCP registry namespace identifier [package.json:17]() |
| Node Engine | `>=18` | Minimum runtime requirement [package.json:10-12]() |
| License | Apache-2.0 | Open-source licensing [package.json:16]() |

Sources: [package.json:1-51]()

## Registry Manifest (`server.json`)

The package includes an MCP registry manifest file (`server.json`) conforming to the official MCP server schema (`server.schema.json`) [server.json:1-20](). This metadata file governs how automated tool registries index the package and launch it using standard transport layers.

```mermaid
graph LR
    subgraph "Registry Definition"
        [ServerJson] -- "server.json"
        [SchemaValidation] -- "server.schema.json"
    end

    subgraph "Manifest Properties"
        [ServerName] -- "io.github.microsoft/playwright-mcp"
        [PackageEntry] -- "@playwright/mcp@0.0.84"
        [TransportType] -- "stdio"
    end

    [ServerJson] --> [SchemaValidation]
    [ServerJson] --> [ServerName]
    [ServerJson] --> [PackageEntry]
    [PackageEntry] --> [TransportType]
```
Sources: [server.json:1-20]()

Sources: [server.json:1-20]()

## Entry Points, Exports Map, and `.npmignore`

The package exposes functionality via explicit entry points and restricts published file artifacts using `.npmignore` [.npmignore:1-6]().

```mermaid
graph TD
    subgraph "File Artifacts Space"
        [IndexJS] -- "index.js"
        [CliJS] -- "cli.js"
        [ConfigDTs] -- "config.d.ts"
        [IndexDTs] -- "index.d.ts"
    end

    subgraph "Package Exports"
        [ExportsMap] -- "package.json exports"
        [BinMap] -- "package.json bin"
    end

    [IndexJS] -.->|Default Export| [ExportsMap]
    [IndexDTs] -.->|Types Export| [ExportsMap]
    [CliJS] -.->|Binary Binding| [BinMap]
    [ConfigDTs] -.->|Configuration Types| [ExportsMap]
```
Sources: [package.json:32-50](), [.npmignore:1-6]()

### Exports and Binaries Layout
- **`bin`**: Maps the `playwright-mcp` command directly to `cli.js` [package.json:48-50]().
- **`exports`**: Exposes the root programmatic interface pointing to `./index.js` with TypeScript definitions at `./index.d.ts` [package.json:32-38]().
- **`.npmignore`**: Explicitly ignores all files (`**/*`) by default while whitelisting `README.md`, `LICENSE`, `cli.js`, `index.*`, and `config.d.ts` [.npmignore:1-6]().

Sources: [package.json:32-50](), [.npmignore:1-6]()

## Docker Image Distribution

The project includes containerization workflows configured via `Dockerfile` and automated build scripts in `package.json` [package.json:27-29]().

```mermaid
graph TD
    subgraph "Build Pipeline"
        [Dockerfile] -- "Dockerfile build"
        [NpmCi] -- "npm ci --omit=dev"
        [CoreInstall] -- "playwright-core install"
    end

    subgraph "Runtime Environment"
        [NonRootUser] -- "USER node"
        [WorkDir] -- "WORKDIR /home/node"
        [Entrypoint] -- "playwright-mcp server flags"
    end

    [Dockerfile] --> [NpmCi]
    [NpmCi] --> [CoreInstall]
    [CoreInstall] --> [NonRootUser]
    [NonRootUser] --> [WorkDir]
    [WorkDir] --> [Entrypoint]
```
Sources: [package.json:27-29]()

Sources: [package.json:27-29]()

---

# Page: MCP Server Implementation

# MCP Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [index.d.ts](index.d.ts)
- [index.js](index.js)
- [src/README.md](src/README.md)
- [tests/library.spec.ts](tests/library.spec.ts)

</details>



## Purpose and Scope

This document describes the core MCP (Model Context Protocol) server implementation in the Playwright MCP package. It explains how the server is initialized, how it delegates core functionality to `playwright-core`'s `coreBundle`, and how the configuration system controls tool registration, browser context handling, and server lifecycle.

**Sources:** [index.d.ts:1-22](), [index.js:1-19](), [src/README.md:1-3]()

---

## Delegation to playwright-core

The `@playwright/mcp` package acts as a thin wrapper. The actual implementation logic resides within the `playwright-core` package, specifically inside its `coreBundle` tools module.

```javascript
const { tools } = require('playwright-core/lib/coreBundle');
module.exports = { createConnection: tools.createConnection };
```

This architecture ensures that the MCP server always uses the latest browser automation capabilities provided by the underlying Playwright engine while maintaining a lightweight footprint in the distribution package.

**Sources:** [index.js:18-19](), [CONTRIBUTING.md:39-48]()

---

## The createConnection API

The `createConnection` function is the primary programmatic entry point for creating an MCP server instance. It is exported as the main API of the library and is fully compatible with CommonJS and ES module environments.

### Function Signature

```typescript
export declare function createConnection(
  config?: Config, 
  contextGetter?: () => Promise<BrowserContext>
): Promise<Server>;
```

**Sources:** [index.d.ts:21](), [tests/library.spec.ts:20-28]()

### Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `config` | `Config` (optional) | Configuration object controlling browser launch, server settings, network filtering, and tool capabilities. |
| `contextGetter` | `() => Promise<BrowserContext>` (optional) | A callback to provide an existing Playwright `BrowserContext`. If provided, the server will not launch its own browser. |

**Sources:** [index.d.ts:21](), [tests/library.spec.ts:23-25]()

---

## Server Lifecycle and Data Flow

The following diagram illustrates the relationship between entry points, delegation to `coreBundle.tools.createConnection`, and the resulting `Server` lifecycle.

```mermaid
graph TD
    CLI["cli.js"] -->|"requires"| CoreBundle["playwright-core/lib/coreBundle"]
    Library["index.js"] -->|"exports createConnection"| CoreBundle
    
    subgraph "coreBundle.tools.createConnection"
        Init["Initialize Config"]
        BrowserLogic["Browser / Context Setup"]
        ToolReg["Dynamic Tool Registration"]
        ServerInstance["Create MCP Server Instance"]
    end
    
    CoreBundle -->|"invokes"| Init
    Init --> BrowserLogic
    BrowserLogic --> ToolReg
    ToolReg --> ServerInstance
    
    ServerInstance -->|"instantiates"| MCPSDK["@modelcontextprotocol/sdk Server"]
```
*Figure: Architecture mapping from entry points to `coreBundle.tools.createConnection`.*

**Sources:** [index.js:18-19](), [index.d.ts:21](), [tests/library.spec.ts:20-28]()

---

## Tool Registration and Capabilities

The server uses a capability-based system to determine which tools are exposed to the LLM. The `createConnection` implementation dynamically registers tools based on the provided configuration options.

### Registration Logic Flow

```mermaid
graph TB
    Start["createConnection(config, contextGetter)"] --> GetCaps["Read config.capabilities"]
    
    subgraph "Dynamic Registration Loop"
        Always["Register 'browser_connect'"] --> IsCore{"'core' in capabilities?"}
        IsCore -- Yes --> RegCore["Register Core Automation Tools"]
        IsCore -- No --> IsVision{"'vision' in capabilities?"}
        RegCore --> IsVision
        IsVision -- Yes --> RegVision["Register Vision Tools"]
        IsVision -- No --> IsPDF{"'pdf' in capabilities?"}
        RegVision --> IsPDF
        IsPDF -- Yes --> RegPDF["Register PDF Export Tools"]
    end
    
    GetCaps --> Always
```
*Figure: Flow chart detailing the capability-gated tool registration logic inside `coreBundle`.*

**Sources:** [index.d.ts:21](), [index.js:18-19]()

---

## Browser Context Management

The server handles multiple modes of browser operation based on the configuration and the `contextGetter` parameter:

1. **Isolated Mode**: The server launches a fresh, ephemeral browser profile.
2. **Persistent Mode**: The server uses a persistent profile on disk, allowing for saved logins and cookies.
3. **External Context**: The server uses a `BrowserContext` provided via the `contextGetter` callback, which is common when integrating with the Playwright MCP Bridge extension or custom automation scripts.

**Sources:** [index.d.ts:21](), [tests/library.spec.ts:20-28]()

---

## Deployment and Transport

The MCP server supports standard transport mechanisms defined in the Model Context Protocol specification:
- **STDIO**: Default transport for local execution and CLI usage.
- **Programmatic**: When using `createConnection` in a custom Node.js script, the returned `Server` object can be attached to various transports (SSE, WebSocket) provided by the `@modelcontextprotocol/sdk`.

**Sources:** [index.d.ts:17-21](), [tests/library.spec.ts:20-28]()

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.d.ts](config.d.ts)

</details>



The transport layer handles communication between MCP clients (such as IDEs, coding assistants, and LLMs) and the Playwright MCP Server. The server implements the Model Context Protocol across several transport mechanisms: **STDIO** for process-based communication, **HTTP/SSE** for network-based event streams, and **WebSocket** / remote endpoints for external browser attachments.

Sources: [README.md:3-3], [config.d.ts:112-128]()

---

## 1. Transport Overview and Architecture

The Playwright MCP server uses the `@modelcontextprotocol/sdk` package for transport abstraction. The choice of transport determines how client requests are routed into `createConnection` and mapped to Playwright automation primitives.

### Transport Architecture Diagram

```mermaid
graph TB
    subgraph "MCP_Clients"
        [IDE_Client]
        [HTTP_Client]
    end
    
    subgraph "Transport_Layer"
        [StdioClientTransport]
        [SSEServerTransport]
    end
    
    subgraph "MCP_Server"
        [createConnection]
        [MCPServer_Instance]
    end
    
    subgraph "Playwright_API"
        [BrowserContext]
    end
    
    [IDE_Client] -->|"spawn process"| [StdioClientTransport]
    [HTTP_Client] -->|"HTTP POST /mcp"| [SSEServerTransport]
    [StdioClientTransport] -->|"stdin/stdout pipes"| [MCPServer_Instance]
    [SSEServerTransport] -->|"Server-Sent Events"| [MCPServer_Instance]
    [MCPServer_Instance] --> [createConnection]
    [createConnection] --> [BrowserContext]

    classDef default font-family:monospace
```

Sources: [README.md:32-45](), [server.json:15-19]()

---

## 2. STDIO Transport

STDIO transport is the default deployment mode for local MCP clients like VS Code, Cursor, and Claude Desktop. The client spawns the Playwright MCP server as a child process, communicating via standard input and standard output pipes.

### Client Configuration and Execution Flow

```mermaid
sequenceDiagram
    participant Client as "MCP_Client"
    participant Stdio as "StdioClientTransport"
    participant CLI as "cli.js"
    participant Conn as "createConnection"
    participant PW as "playwright-core"
    
    Client->>Stdio: "Initialize"
    Stdio->>CLI: "spawn process"
    CLI->>Conn: "createConnection(config)"
    Conn-->>CLI: "Server instance"
    Stdio-->>Client: "Connected"
    
    Client->>Stdio: "callTool('browser_navigate')"
    Stdio->>CLI: "JSON-RPC via stdin"
    CLI->>Conn: "Dispatch to tool"
    Conn->>PW: "page.goto(url)"
    PW-->>Conn: "Navigation complete"
    Conn-->>CLI: "Format result"
    CLI->>Stdio: "JSON-RPC via stdout"
    Stdio-->>Client: "Tool result"
```

Sources: [README.md:32-45](), [server.json:10-19]()

Sources: [README.md:32-45](), [server.json:10-19]()

---

## 3. HTTP/SSE and WebSocket Transports

When a server is deployed in a networked environment, it shifts from STDIO to HTTP/SSE (Server-Sent Events) transport. This mode is activated when a port is provided via configuration or CLI arguments [config.d.ts:112-116]().

### Configuration Flags (`--port`, `--host`, and `allowedHosts`)

The server exposes options within `Config['server']` to control network binding and security [config.d.ts:112-128]():

| CLI Flag | Config Key | Description | Default |
|----------|------------|-------------|---------|
| `--port` | `server.port` | HTTP server port (triggers HTTP/SSE mode) | `undefined` |
| `--host` | `server.host` | Server bind address | `localhost` |
| `--allowed-hosts` | `server.allowedHosts` | DNS-rebinding protection whitelist | Bind host / loopback |

### DNS-Rebinding Protection (`allowedHosts`)

To prevent DNS rebinding attacks against local or network-attached HTTP servers, the server validates the `Host` header against `server.allowedHosts`. By default, the server allows requests targeting `localhost`, loopback IP addresses, and the explicitly bound host (`server.host`). Any other incoming host header requires explicit enumeration in `allowedHosts` [config.d.ts:124-128]().

### Network and WebSocket Integration

```mermaid
graph LR
    subgraph "Network_Stack"
        [HTTP_POST_endpoint]
        [SSEServerTransport]
        [DNS_Rebinding_Guard]
    end

    subgraph "Core_Connection"
        [createConnection]
    end

    [HTTP_Client] -->|"HTTP Request + Host Header"| [DNS_Rebinding_Guard]
    [DNS_Rebinding_Guard] -->|"Allowed"| [HTTP_POST_endpoint]
    [HTTP_POST_endpoint] --> [SSEServerTransport]
    [SSEServerTransport] --> [createConnection]
    [createConnection] -->|"WebSocket/CDP"| [Remote_Browser]

    classDef default font-family:monospace
```

Sources: [config.d.ts:70-91](), [config.d.ts:112-128]()

Sources: [config.d.ts:70-91](), [config.d.ts:112-128]()

---

## 4. Shared Browser Context Behavior for HTTP Clients

When running in HTTP/SSE server mode, multiple distinct HTTP clients may connect concurrently. By default, or depending on configuration, context isolation or sharing is applied.

### `sharedBrowserContext` Configuration

The `sharedBrowserContext` boolean flag controls how browser sessions are allocated across separate HTTP connections [config.d.ts:153-154]():

*   **`sharedBrowserContext: false` (Default):** Each new client or session initializes an isolated browser context, preventing cross-client session contamination.
*   **`sharedBrowserContext: true`:** All connected HTTP clients share a single underlying `BrowserContext` instance. This is useful for collaborative debugging scenarios or multi-agent workflows operating against the same page state, but introduces state interference risks across clients.

Sources: [config.d.ts:152-154]()

---

## 5. Transport Entity Reference

Summary of key symbols, configuration options, and files governing the transport layer:

| Entity / Symbol | File Location | Role |
|----------------|---------------|------|
| `createConnection` | [config.d.ts:1]() | Bootstraps the MCP server handlers and tool registration. |
| `Config` | [config.d.ts:33]() | Root type defining `server`, `browser`, and capability options. |
| `server.port` | [config.d.ts:116]() | Port number that activates the HTTP/SSE transport server. |
| `server.host` | [config.d.ts:121]() | IP or interface hostname binding for the HTTP server. |
| `server.allowedHosts` | [config.d.ts:127]() | Whitelist array protecting against DNS rebinding attacks. |
| `sharedBrowserContext` | [config.d.ts:153]() | Flag enabling context reuse across multiple HTTP clients. |

Sources: [config.d.ts:33-154]()

---

# Page: Browser Context Management

# Browser Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.d.ts](config.d.ts)

</details>



This page details how Playwright MCP manages browser contexts across different profile modes (persistent, isolated, extension), how browser instances are launched and configured, and how session state, initialization scripts, remote endpoints, and idle timeouts are handled. For information about the MCP protocol integration that uses these contexts, see [MCP Server Implementation](#2.2). For extension-specific architecture details, see [Browser Extension Integration](#5).

---

## Browser Profile Modes

Playwright MCP supports three distinct browser profile modes, each serving different use cases. The mode determines how browser state is persisted and whether the browser runs in a dedicated profile or connects to an existing instance.

### Mode Comparison

| Mode | Configuration | State Persistence | Use Case |
|------|--------------|-------------------|----------|
| **Persistent** | Default (no flags) | Saved to disk in `userDataDir` | Regular automation with login sessions |
| **Isolated** | `--isolated` or `browser.isolated: true` | Kept in memory only | Testing, temporary sessions |
| **Extension** | `--extension` flag | Uses existing browser state | Connect to running browser tabs |

**Sources:** [README.md:407-451](), [config.d.ts:44-52](), [config.d.ts:110-110]()

---

### Persistent Profile Mode

Persistent profile mode is the default behavior. The browser stores all state (cookies, local storage, cache) in a dedicated user data directory that persists between sessions, allowing users to maintain logged-in sessions across MCP invocations.

**Diagram: Persistent Storage Path Calculation**

```mermaid
graph TB
    subgraph "Natural Language Space"
    DefaultConfig["Default Configuration"]
    CustomConfig["Custom User Data Dir"]
    end

    subgraph "Code Entity Space"
    DefaultConfig -->|"Config.browser.userDataDir unset"| DefaultDir["Platform Cache Directory"]
    CustomConfig -->|"Config.browser.userDataDir specified"| CustomDir["User-specified Directory"]
    
    DefaultDir --> WindowsDir["%USERPROFILE%\AppData\Local\ms-playwright\mcp-{channel}-profile"]
    DefaultDir --> MacOSDir["~/Library/Caches/ms-playwright/mcp-{channel}-profile"]
    DefaultDir --> LinuxDir["~/.cache/ms-playwright/mcp-{channel}-profile"]
    
    DefaultDir --> Browser["playwright.browserType.launchPersistentContext"]
    CustomDir --> Browser
    
    Browser --> Persist["Persistent Storage Context"]
    Persist --> Cookies["Cookies & LocalStorage"]
    end
```
*Sources:* [config.d.ts:49-52]()

**User Data Directory Locations:**
- Windows: `%USERPROFILE%\AppData\Local\ms-playwright\mcp-{channel}-profile`
- macOS: `~/Library/Caches/ms-playwright/mcp-{channel}-profile`
- Linux: `~/.cache/ms-playwright/mcp-{channel}-profile`

The `{channel}` placeholder corresponds to the browser channel configuration (`chrome`, `msedge`, `chromium`, `firefox`, `webkit`).

**Configuration:**
```typescript
{
  "browser": {
    "browserName": "chromium",
    "userDataDir": "/path/to/custom/profile"
  }
}
```

**Sources:** [README.md:407-426](), [config.d.ts:49-52]()

---

### Isolated Profile Mode

Isolated mode creates a temporary browser profile kept entirely in memory. Upon session termination or browser closure, all state is discarded.

**Diagram: Isolated Session Lifecycle and State Management**

```mermaid
graph TB
    subgraph "Natural Language Space"
    IsolatedRequested["Isolated Mode Enabled"]
    StateFile["Initial Storage State File"]
    Termination["Session Termination"]
    end

    subgraph "Code Entity Space"
    IsolatedRequested -->|"Config.browser.isolated = true"| TempProfile["Temporary In-Memory Profile"]
    StateFile -->|"Config.browser.contextOptions.storageState"| LoadState["Load Initial Cookies/Storage"]
    
    TempProfile --> BrowserContext["playwright.BrowserContext"]
    LoadState --> BrowserContext
    
    BrowserContext --> Session["Active Execution Session"]
    
    Session --> Termination
    Termination --> Discard["State Discarded by Playwright"]
    end
```
*Sources:* [config.d.ts:44-46](), [config.d.ts:67-67]()

**Initial State via Storage State:**
Initial cookies and local storage state can be injected via a storage state file loaded at context creation.

```typescript
{
  "browser": {
    "isolated": true,
    "contextOptions": {
      "storageState": "/path/to/storage-state.json"
    }
  }
}
```

**Sources:** [README.md:427-447](), [config.d.ts:44-46](), [config.d.ts:67-67]()

---

### Extension Mode

Extension mode connects the MCP server to an existing browser instance using the **Playwright MCP Bridge** browser extension over the Chrome DevTools Protocol (CDP). No new browser profile is created, leveraging existing user sessions.

**Sources:** [README.md:449-451](), [config.d.ts:106-110](), [config.d.ts:70-72]()

---

## Browser Launch Configuration & Endpoints

Browser launch configuration is managed via the `Config.browser` object, controlling browser selection, launch options, context options, CDP attachments, and remote endpoints.

### Browser Configuration Structure

```typescript
export type Config = {
  browser?: {
    browserName?: 'chromium' | 'firefox' | 'webkit';
    isolated?: boolean;
    userDataDir?: string;
    launchOptions?: playwright.LaunchOptions;
    contextOptions?: playwright.BrowserContextOptions;
    cdpEndpoint?: string;
    cdpHeaders?: Record<string, string>;
    cdpTimeout?: number;
    remoteEndpoint?: string | playwright.ConnectOptions & { endpoint: string };
    initPage?: string[];
    initScript?: string[];
  };
  // ...
};
```
*Sources:* [config.d.ts:33-103]()

### CDP Endpoint Attachment
Chromium-based browser instances can be attached directly using CDP parameters:
- `cdpEndpoint`: WebSocket URL for the DevTools protocol connection.
- `cdpHeaders`: Custom HTTP headers sent with the connection request.
- `cdpTimeout`: Connection timeout in milliseconds (defaults to `30000`, pass `0` to disable).

```typescript
{
  "browser": {
    "cdpEndpoint": "ws://localhost:9222/devtools/browser/...",
    "cdpHeaders": { "Authorization": "Bearer token" },
    "cdpTimeout": 30000
  }
}
```
*Sources:* [config.d.ts:70-82]()

### Remote Playwright Endpoints
Playwright MCP supports connecting to remote Playwright servers via `remoteEndpoint`, accepting either a WebSocket URL string or a `ConnectOptions` object containing endpoint specifications, `exposeNetwork`, `headers`, `slowMo`, and `timeout`.

```typescript
{
  "browser": {
    "remoteEndpoint": "wss://remote-server.com/playwright"
  }
}
```
*Sources:* [config.d.ts:84-91]()

---

## Initialization Scripts & Timeouts

Playwright MCP allows pre-configuring page environments prior to automation execution.

### Init Page Scripts
TypeScript files specified in `initPage` export a function receiving the Playwright `page` object, executed once upon context creation.

### Init Scripts
JavaScript files specified in `initScript` are evaluated in every page context before any page scripts execute, utilizing Playwright's underlying script injection mechanisms.

```typescript
{
  "browser": {
    "initPage": ["./init-page.ts"],
    "initScript": ["./init-script.js"]
  }
}
```

### Timeouts and Limits
Connection timeouts and idle behavior are governed by properties such as `cdpTimeout` and general context configurations, ensuring unresponsive endpoints fail predictably.

**Sources:** [config.d.ts:80-82](), [config.d.ts:94-102]()

---

## Context Lifecycle and Termination

When the browser context closes (either via explicit tools or server shutdown), termination handling cleans up running sessions. If `saveSession: true` is configured, session artifacts are preserved in the designated `outputDir`.

**Sources:** [config.d.ts:142-142](), [config.d.ts:159-162](), [config.d.ts:175-175]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/capabilities.spec.ts](tests/capabilities.spec.ts)

</details>



The Playwright MCP tool system exposes browser automation capabilities through a modular, capability-based architecture. Tools are organized into feature sets that can be selectively enabled, leveraging Playwright's accessibility tree to provide structured, deterministic automation without requiring vision models or screenshot analysis.

This page provides a high-level overview of how tools are organized, registered, and executed. For detailed documentation of specific tools, capabilities, and parameters, see the child pages:
- **Tool Architecture and Capabilities**: For details on the capability system, `--caps` flags, and automated documentation generation. See [Tool Architecture and Capabilities](#3.1).
- **Core Browser Automation Tools**: For details on core navigation, clicks, typing, and ref-based targeting. See [Core Browser Automation Tools](#3.2).
- **Capability-Gated Tools**: For details on opt-in vision, PDF, testing assertions, and security implications of `browser_run_code_unsafe`. See [Capability-Gated Tools](#3.3).

## Tool Organization by Capability

The tool system organizes browser automation functions into capability-based feature sets defined by `ToolCapability` [config.d.ts:19-31](). Each capability represents a logical grouping of related tools that can be independently enabled or disabled through configuration [config.d.ts:131-137](). By default, a core set of tools is available, while specialized features like `vision` or `pdf` must be explicitly enabled via the `--caps` flag or configuration file [tests/capabilities.spec.ts:49-56]().

### Tool Registry and Capability Resolution

Diagram: Tool Registry Resolution Flow
```mermaid
graph TB
    Config["Config.capabilities<br/>Array<ToolCapability>"] --> Resolver[CapabilityResolver]
    Args["CLI Arguments<br/>--caps=vision,pdf"] --> Resolver
    
    Resolver --> CoreEnabled[Core Enabled]
    Resolver --> OptionalEnabled[Optional Enabled]
    
    CoreEnabled --> CapCore["core"]
    CoreEnabled --> CapTabs["core-tabs"]
    CoreEnabled --> CapInstall["core-install"]
    
    OptionalEnabled --> CapVision["vision"]
    OptionalEnabled --> CapPdf["pdf"]
    OptionalEnabled --> CapTesting["testing"]
    OptionalEnabled --> CapDevTools["devtools"]
    
    CapCore --> CoreTools[CoreTools]
    CapTabs --> TabTools[TabTools]
    CapInstall --> InstallTools[InstallTools]
    
    CapVision --> VisionTools[VisionTools]
    CapPdf --> PDFTools[PDFTools]
    CapTesting --> TestingTools[TestingTools]
    CapDevTools --> DevToolsTools[DevToolsTools]
    
    CoreTools --> BrowserTools["tools.browserTools[]<br/>Array<Tool>"]
    TabTools --> BrowserTools
    InstallTools --> BrowserTools
    VisionTools --> BrowserTools
    PDFTools --> BrowserTools
    TestingTools --> BrowserTools
    DevToolsTools --> BrowserTools
    
    BrowserTools --> MCPServer["MCPServer<br/>listTools() response"]
```

**Sources:** [config.d.ts:19-31](), [tests/capabilities.spec.ts:19-47](), [tests/capabilities.spec.ts:49-78]()

### Capability Reference Table

| Capability | Purpose | Included Tools (Examples) |
|------------|---------|---------------------------|
| `core` | Core automation | `browser_click`, `browser_navigate`, `browser_type` |
| `core-tabs` | Tab management | `browser_tabs` |
| `core-navigation` | Navigation history | `browser_navigate_back` |
| `core-input` | Form interaction | `browser_fill_form`, `browser_type` |
| `core-install` | Environment setup | `browser_install` |
| `vision` | Coordinate-based interaction | `browser_mouse_click_xy`, `browser_mouse_move_xy` |
| `pdf` | PDF generation | `browser_pdf_save` |
| `testing` | Test assertions & locators | `browser_verify_element_visible`, `browser_generate_locator` |
| `devtools` | Low-level tracing | `browser_start_tracing`, `browser_stop_tracing` |
| `network` | Network control | `browser_network_request`, `browser_network_requests` |
| `storage` | State management | `browser_get_cookies` |

**Sources:** [config.d.ts:19-31](), [tests/capabilities.spec.ts:19-47](), [tests/capabilities.spec.ts:49-78]()

---

## Accessibility Tree-Based Automation

The Playwright MCP tool system's key architectural innovation is using Playwright's accessibility tree instead of screenshots for structured page representation [README.md:15-17](). This approach enables deterministic, text-based automation without requiring vision models.

### From Page to Structured Snapshot

Diagram: Natural Language to Code Entity Space - Accessibility Pipeline
```mermaid
graph LR
    Page[BrowserPage] --> PlaywrightAPI[PlaywrightAPI]
    PlaywrightAPI -->|"page.accessibility.snapshot()"| AccessibilityTree[AccessibilityTree]
    
    AccessibilityTree --> YamlFormat["YAML Snapshot Format"]
    
    YamlFormat --> ElementRefs["Element References<br/>[ref=e1], [ref=e2], ..."]
    YamlFormat --> StateAnnos["State Annotations<br/>[active], [checked], ..."]
    YamlFormat --> TextContent["Text Content<br/>Inline in structure"]
    
    ElementRefs --> ToolParams[ToolParams]
    StateAnnos --> ToolParams
    TextContent --> ToolParams
    
    ToolParams -->|"browser_click({ref: 'e1'})"| ToolExecution[ToolExecution]
```

**Sources:** [README.md:3-9](), [README.md:920-924]()

### Element Reference Pattern

Tools use a dual-reference system to ensure both human readability and deterministic targeting [README.md:763-772]():
1. **`element` parameter (string)**: A human-readable description of the element for audit logs and LLM reasoning.
2. **`ref` parameter (string)**: The precise element reference identifier (e.g., `"e2"`) extracted from the accessibility snapshot.

**Sources:** [README.md:763-772]()

---

## Tool Discovery and Registration

MCP clients discover available tools through the `listTools()` protocol method. The server dynamically generates the tool list based on the `capabilities` array provided in the `Config` object or via CLI flags [config.d.ts:131-137]().

### Tool Discovery Flow

Diagram: Tool Discovery Sequence
```mermaid
sequenceDiagram
    participant MCPClient as "MCP Client (Claude Desktop)"
    participant MCPServer as "MCPServer (@playwright/mcp)"
    participant coreBundle as "coreBundle (playwright-core)"
    participant Config as "Config.capabilities"
    
    MCPClient->>MCPServer: "initialize()"
    MCPServer->>Config: "read capabilities"
    
    MCPClient->>MCPServer: "listTools()"
    MCPServer->>coreBundle: "access tools.browserTools"
    coreBundle-->>MCPServer: "Array of tool definitions"
    MCPServer->>MCPServer: "filter by Config.capabilities"
    MCPServer-->>MCPClient: "JSON schema list of enabled tools"
```

**Sources:** [config.d.ts:131-137](), [tests/capabilities.spec.ts:19-21]()

---

## Tool Execution Model

Every tool execution returns a structured response that typically includes the `code` executed and the resulting `pageState` [README.md:920-924]().

### Tool Response Format

| Field | Type | Description |
|-------|------|-------------|
| `code` | string | The Playwright code generated and executed (e.g., `await page.click(...)`). |
| `pageState` | string | YAML-formatted accessibility snapshot of the resulting page state. |

The `pageState` inclusion behavior is controlled by `snapshot.mode` in the configuration [config.d.ts:225-228]().

**Sources:** [config.d.ts:225-228](), [README.md:920-924]()

---

## Related Child Pages

For more detailed information, please refer to:
- **[Tool Architecture and Capabilities](#3.1)**
- **[Core Browser Automation Tools](#3.2)**
- **[Capability-Gated Tools](#3.3)**

---

# Page: Tool Architecture and Capabilities

# Tool Architecture and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.js](cli.js)
- [config.d.ts](config.d.ts)
- [tests/capabilities.spec.ts](tests/capabilities.spec.ts)
- [tests/click.spec.ts](tests/click.spec.ts)
- [update-readme.js](update-readme.js)

</details>



This page documents the capability-based tool architecture that controls which browser automation tools are exposed to Model Context Protocol (MCP) clients. The capability system uses the `ToolCapability` type defined in `config.d.ts` to organize tools into logical groups, where specialized features require explicit opt-in via the `--caps` CLI flag or the `capabilities` configuration property. It also covers how tool definitions are bundled via `playwright-core` and automatically synchronized using `update-readme.js`.

Sources: [config.d.ts:1-32](), [update-readme.js:23-38]()

---

## Capability System Overview

The tool capability system gates tool availability through a type-safe capability enumeration. Tools are tagged with their required capability, and the MCP server filters exposed tools based on enabled capabilities during `listTools()` execution.

### ToolCapability Type Definition

Twelve capability values are formally defined in `config.d.ts`:

```typescript
export type ToolCapability =
  'config' |
  'core' |
  'core-navigation' |
  'core-tabs' |
  'core-input' |
  'core-install' |
  'network' |
  'pdf' |
  'storage' |
  'testing' |
  'vision' |
  'devtools';
```

Core capabilities (prefixed with `core-` or `core`) and `config` are typically enabled by default to provide the baseline automation feature set. Other capabilities like `vision`, `pdf`, `network`, `storage`, `testing`, and `devtools` provide specialized functionality.

Sources: [config.d.ts:19-31]()

### Capability Categories and Exposure

| Capability | Enablement | Representative Tools |
|------------|-----------|---------------------|
| `core` | Always enabled | `browser_snapshot`, `browser_wait_for`, `browser_run_code_unsafe` |
| `core-navigation` | Always enabled | `browser_navigate`, `browser_navigate_back` |
| `core-tabs` | Always enabled | `browser_tabs` |
| `core-input` | Always enabled | `browser_click`, `browser_type`, `browser_fill_form` |
| `core-install` | Always enabled | `browser_install` |
| `vision` | `--caps=vision` | `browser_mouse_click_xy`, `browser_mouse_drag_xy` |
| `pdf` | `--caps=pdf` | `browser_pdf_save` |
| `network` | `--caps=network` | `browser_network_request`, `browser_network_requests` |
| `storage` | `--caps=storage` | `browser_storage_state_save` |
| `testing` | `--caps=testing` | `browser_verify_element_visible`, `browser_generate_locator` |
| `devtools` | `--caps=devtools` | `browser_console_messages` |

Opt-in capabilities require either:
- CLI flags: `--caps=vision,pdf` (comma-separated list)
- Configuration file property: `"capabilities": ["vision", "pdf"]` array in `Config`

Sources: [config.d.ts:131-137](), [update-readme.js:25-38](), [tests/capabilities.spec.ts:49-68]()

---

## Bridging User Configuration to Code Entities

To understand how user intent translates into executable code paths, the system maps external configuration flags (such as `--caps=vision`) and JSON properties to internal code entities like `ToolCapability` and `tools.browserTools`.

**Diagram: Natural Language Space to Code Entity Space for Capabilities**

```mermaid
graph TB
    subgraph "User Configuration Space"
        CLIArg["CLI Flag: --caps=vision,pdf"]
        ConfigFile["JSON Config: capabilities: ['vision', 'pdf']"]
        LegacyFlag["Legacy CLI Flag: --vision"]
    end
    
    subgraph "Code Entity Space"
        ParseFunc["cli.js / coreBundle decorators"]
        ConfigType["Config Type Definition<br/>[config.d.ts:33-137]"]
        CapEnum["ToolCapability Enum<br/>[config.d.ts:19-31]"]
        BrowserToolsArray["tools.browserTools<br/>[update-readme.js:23]"]
        FilterLogic["Runtime Capability Filter"]
    end
    
    CLIArg --> ParseFunc
    ConfigFile --> ConfigType
    LegacyFlag --> ParseFunc
    ConfigType --> CapEnum
    CapEnum --> FilterLogic
    BrowserToolsArray --> FilterLogic
```

Sources: [config.d.ts:19-137](), [cli.js:18-32](), [tests/capabilities.spec.ts:50-79]()

---

## Runtime Tool Filtering and Discovery

The MCP server evaluates enabled capabilities dynamically when a client requests the tool catalog via the MCP protocol.

### Filtering Architecture

**Diagram: Runtime Tool Filtering Flow**

```mermaid
graph TB
    subgraph "Input State"
        ActiveCapabilities["Set of Enabled ToolCapability Values"]
        CoreBundleModule["playwright-core/lib/coreBundle<br/>(tools.browserTools)"]
    end
    
    subgraph "Discovery Execution"
        ListToolsCall["Client sends listTools() request"]
        IterateTools["Iterate over tools.browserTools"]
        CheckCap["Match tool.capability against ActiveCapabilities"]
    end
    
    subgraph "Output Result"
        ExposedTools["Filtered list of exposed MCP tools"]
    end
    
    ActiveCapabilities --> CheckCap
    CoreBundleModule --> IterateTools
    ListToolsCall --> IterateTools
    IterateTools --> CheckCap
    CheckCap -->|Capability Enabled| ExposedTools
    CheckCap -->|Capability Disabled| Skip["Exclude Tool"]
```

Sources: [update-readme.js:41-52](), [tests/capabilities.spec.ts:19-48]()

---

## Automated Documentation Generation via `update-readme.js`

To maintain synchronization between upstream tool implementations in `playwright-core` and the `@playwright/mcp` documentation, the repository includes `update-readme.js`.

### Documentation Generation Pipeline

**Diagram: update-readme.js Code Flow**

```mermaid
graph TB
    subgraph "Upstream Source"
        CoreBundleSrc["playwright-core/lib/coreBundle<br/>[update-readme.js:23]"]
    end
    
    subgraph "Processing Script: update-readme.js"
        ImportTools["Import tools.browserTools"]
        MapCapabilities["Map capabilities to titles<br/>[update-readme.js:25-38]"]
        FilterSkillOnly["Filter out skillOnly tools<br/>[update-readme.js:49]"]
        SortTools["Sort alphabetically by schema.name<br/>[update-readme.js:54]"]
        FormatMarkdown["Convert Zod schemas to Markdown tables/lists<br/>[update-readme.js:69-96]"]
    end
    
    subgraph "Output Artifact"
        ReadmeFile["README.md (Generated Tool Sections)"]
    end
    
    CoreBundleSrc --> ImportTools
    ImportTools --> MapCapabilities
    MapCapabilities --> FilterSkillOnly
    FilterSkillOnly --> SortTools
    SortTools --> FormatMarkdown
    FormatMarkdown --> ReadmeFile
```

Sources: [update-readme.js:1-141]()

### Execution Logic

1. **Import Module**: Loads `tools` directly from `playwright-core/lib/coreBundle` [update-readme.js:23]().
2. **Validate Capabilities**: Compares tool capabilities against `knownCapabilities` to catch unregistered additions [update-readme.js:40-43]().
3. **Filter and Group**: Removes tools marked with `skillOnly: true` and groups remaining tools by their capability mapping [update-readme.js:46-52]().
4. **Schema Transformation**: Extracts parameters from `inputSchema.toJSONSchema()`, formatting types, descriptions, and optional flags [update-readme.js:77-92]().
5. **Marker Injection**: Locates HTML comment markers (`<!--- Tools generated by update-readme.js --->`) in `README.md` and replaces the section content [update-readme.js:138-141]().

Sources: [update-readme.js:23-141]()

---

# Page: Core Browser Automation Tools

# Core Browser Automation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli.js](cli.js)
- [tests/click.spec.ts](tests/click.spec.ts)
- [tests/core.spec.ts](tests/core.spec.ts)
- [update-readme.js](update-readme.js)

</details>



This page documents the always-available core browser automation tools provided by Playwright MCP. These tools are accessible in all configurations without requiring additional capabilities to be enabled. They form the foundation for structured, deterministic browser automation via the Model Context Protocol (MCP).

Core tools operate exclusively on structured accessibility tree data rather than visual or coordinate-based input. This architectural decision enables LLM-friendly automation without requiring vision models or OCR [README.md:1-17]().

---

## Tool Organization and Architecture

Core browser automation tools are organized into functional categories loaded from the compiled core bundle (`playwright-core/lib/coreBundle`) [update-readme.js:23-24](). The CLI interface uses `tools.decorateMCPCommand` to register these core capabilities [cli.js:28-31]().

### Tool Execution Architecture

The diagram below illustrates how an MCP tool request from a client is translated into Playwright actions via the tool registry and handlers imported in `cli.js`.

**Diagram: MCP Tool Request to Playwright Execution**
```mermaid
graph TB
    subgraph "MCPProtocolLayer"
        MCPClient["MCPClient"]
        ListTools["listToolsRequest"]
        CallTool["callToolRequest"]
    end
    
    subgraph "ToolRegistry"
        CoreTools["tools.browserTools"]
        ToolSchemas["ToolInputSchemas"]
        ToolHandlers["ToolHandlers"]
    end
    
    subgraph "PlaywrightIntegration"
        PageAPI["PlaywrightPageAPI"]
        PageGoto["pageGoto"]
        PageClick["pageClick"]
        PageType["pageFillOrType"]
        PageEval["pageEvaluate"]
        AccessSnapshot["pageAccessibilitySnapshot"]
    end
    
    subgraph "ResponseGeneration"
        CodeGen["GeneratedPlaywrightCode"]
        PageState["PageStateYAML"]
        ElementRefs["ElementReferences"]
    end
    
    MCPClient --> ListTools
    ListTools --> CoreTools
    CoreTools --> ToolSchemas
    
    MCPClient --> CallTool
    CallTool --> ToolHandlers
    
    ToolHandlers --> PageAPI
    PageAPI --> PageGoto
    PageAPI --> PageClick
    PageAPI --> PageType
    PageAPI --> PageEval
    PageAPI --> AccessSnapshot
    
    AccessSnapshot --> ElementRefs
    PageGoto --> CodeGen
    PageClick --> CodeGen
    CodeGen --> PageState
    ElementRefs --> PageState
    PageState --> MCPClient
```

Sources: [cli.js:18-32](), [tests/core.spec.ts:19-27](), [README.md:13-17]()

---

## Core Tool Catalog

The following table lists the core tools available by default, registered via `tools.decorateMCPCommand` [cli.js:30]().

| Tool Name | Category | Read-Only | Primary Use Case |
|-----------|----------|-----------|------------------|
| `browser_navigate` | Navigation | No | Navigate to URL |
| `browser_navigate_back` | Navigation | No | Browser back button |
| `browser_click` | Interaction | No | Click elements |
| `browser_type` | Interaction | No | Type text into fields |
| `browser_hover` | Interaction | No | Hover over elements |
| `browser_drag` | Interaction | No | Drag and drop |
| `browser_press_key` | Interaction | No | Press keyboard keys |
| `browser_fill_form` | Forms | No | Fill multiple form fields |
| `browser_select_option` | Forms | No | Select dropdown options |
| `browser_file_upload` | Forms | No | Upload files |
| `browser_snapshot` | Data Extraction | Yes | Capture accessibility tree |
| `browser_take_screenshot` | Data Extraction | Yes | Capture visual screenshot |
| `browser_console_messages` | Data Extraction | Yes | Retrieve console logs |
| `browser_network_requests` | Data Extraction | Yes | List network requests |
| `browser_evaluate` | Script Execution | No | Run JavaScript in page |
| `browser_run_code` | Script Execution | No | Execute Playwright code |
| `browser_wait_for` | Control Flow | No | Wait for conditions |
| `browser_resize` | Control Flow | No | Resize browser window |
| `browser_handle_dialog` | Control Flow | No | Handle alert/confirm dialogs |
| `browser_close` | Control Flow | No | Close browser/page |

Sources: [cli.js:28-31](), [update-readme.js:23-52]()

---

## Navigation Tools

Navigation tools provide URL navigation and history management.

### `browser_navigate`

Navigates the browser to a specified URL. This tool invokes `page.goto()` and returns the resulting page state including an accessibility snapshot [tests/core.spec.ts:19-27]().

**Parameters:**

| Parameter | Type   | Required | Description                |
|-----------|--------|----------|----------------------------|
| `url`     | string | Yes      | The URL to navigate to     |

**Tool Execution Flow:**

```mermaid
sequenceDiagram
    participant Client as "MCPClient"
    participant Handler as "BrowserNavigateHandler"
    participant Page as "pageGoto"
    participant Snapshot as "pageAccessibilitySnapshot"
    
    Client->>Handler: callToolBrowserNavigate
    Handler->>Page: ExecuteNavigation
    Page-->>Handler: NavigationComplete
    Handler->>Snapshot: RequestAccessibilityTree
    Snapshot-->>Handler: YAMLTreeWithRefs
    Handler->>Handler: GenerateCodeString
    Handler-->>Client: ResponseCodeAndSnapshot
```

**Test Example:**
[tests/core.spec.ts:19-27]() demonstrates the expected response format:
```typescript
expect(await client.callTool({
  name: 'browser_navigate',
  arguments: { url: server.HELLO_WORLD },
})).toHaveResponse({
  code: `await page.goto('${server.HELLO_WORLD}');`,
  snapshot: expect.stringContaining(`generic [active] [ref=e1]: Hello, world!`),
});
```

Sources: [tests/core.spec.ts:19-27]()

---

## Interaction Tools

Interaction tools provide mouse and keyboard actions. Most interaction tools require a `target` (the `ref` ID) and an `element` (human-readable description).

### `browser_click`

Performs a mouse click on a web page element. The server uses the `target` reference to identify the specific node in the accessibility tree [tests/click.spec.ts:39-48]().

**Parameters:**

| Parameter | Type   | Required | Description                                  |
|-----------|--------|----------|----------------------------------------------|
| `element` | string | Yes      | Human-readable element description           |
| `target`  | string | Yes      | Element reference from snapshot (e.g., `e2`) |

**Test Example:**
[tests/click.spec.ts:39-48]() shows how `browser_click` uses the `target` reference:
```typescript
expect(await client.callTool({
  name: 'browser_click',
  arguments: {
    element: 'Submit button',
    target: 'e2',
  },
})).toHaveResponse({
  code: `await page.getByRole('button', { name: 'Submit' }).click();`,
  snapshot: expect.stringContaining(`button "Submit" [active] [ref=e2]`),
});
```

### `browser_type`

Types text into an editable element. Supports instant fill or character-by-character typing.

**Parameters:**

| Parameter | Type    | Required | Description                                 |
|-----------|---------|----------|---------------------------------------------|
| `element` | string  | Yes      | Human-readable element description          |
| `target`  | string  | Yes      | Element reference from snapshot             |
| `text`    | string  | Yes      | Text to type                                |
| `press`   | string  | No       | Key to press after typing (e.g., "Enter")   |

Sources: [tests/click.spec.ts:39-48]()

---

## Data Extraction and Snapshot Format

Data extraction tools provide read-only inspection of page state.

### `browser_snapshot`

Captures the current page's accessibility tree as structured YAML. This is the **primary mechanism** for LLMs to obtain element references (`ref`) [README.md:15]().

**Accessibility Snapshot Format:**
The snapshot includes the element role, its state (e.g., `[active]`), a unique reference ID (`[ref=eN]`), and its text content or name.

Example Snapshot:
```yaml
- heading [ref=e1]: "Welcome to the App"
- button "Submit" [active] [ref=e2]
- textbox "Search" [ref=e3]
```

### Bridging Natural Language Space to Code Entity Space

Playwright MCP bridges high-level natural language prompts from LLMs to concrete Playwright code entities via structured tool definitions and ref-based targeting. The following two diagrams illustrate this transition.

**Diagram: Tool Definition Resolution Bridge**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Prompt["LLMToolSelectionRequest"]
        CapMap["capabilitiesMapInUpdateReadme"]
    end

    subgraph "CodeEntitySpace"
        CoreBundle["tools.browserTools"]
        DecorateCmd["tools.decorateMCPCommand"]
        CliJs["cli.js"]
    end

    Prompt --> CoreBundle
    CapMap --> CoreBundle
    CoreBundle --> DecorateCmd
    DecorateCmd --> CliJs
```

**Diagram: Ref-Based Element Targeting Bridge**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        LLMAction["ClickTheSubmitButton"]
        LLMRef["TargetRefE2"]
    end

    subgraph "CodeEntitySpace"
        ToolCall["browserClickExecution"]
        Locator["pageLocatorRefE2"]
        InternalAPI["pageGetByRoleButtonNameSubmit"]
    end

    LLMAction --> ToolCall
    LLMRef --> ToolCall
    ToolCall --> Locator
    Locator -.-> InternalAPI
```

Sources: [tests/click.spec.ts:39-48](), [tests/core.spec.ts:25-26](), [update-readme.js:23-44](), [cli.js:28-31](), [README.md:15]()

---

## Script Execution Tools

### `browser_evaluate`

Executes JavaScript within the page context.

**Parameters:**

| Parameter  | Type   | Required | Description                     |
|------------|--------|----------|---------------------------------|
| `script`   | string | Yes      | The JavaScript code to execute  |

### `browser_run_code`

Executes a custom Playwright code snippet. This is a powerful tool that allows the LLM to write its own Playwright scripts for complex multi-step logic [README.md:11-12]().

Sources: [README.md:11-12](), [cli.js:18-19]()

---

# Page: Capability-Gated Tools

# Capability-Gated Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/capabilities.spec.ts](tests/capabilities.spec.ts)

</details>



This page documents the optional browser automation tools that are controlled by capability flags. These tools extend the core browser automation functionality with specialized features for coordinate-based interactions, PDF generation, testing assertions, tracing, network routing, storage/cookies, WebMCP page-registered tools, and unsafe code execution.

---

## Overview

Capability-gated tools are organized into distinct feature sets enabled through the capabilities configuration option or CLI arguments [tests/capabilities.spec.ts:50-78](). While core navigation, input, and snapshot tools are available in the base toolset [tests/capabilities.spec.ts:19-48](), advanced or specialized features require explicit opt-in to manage security, performance, and context window token usage.

| Capability / Feature | CLI Flag / Opt-in | Tools Provided / Scope | Description |
|----------------------|-------------------|------------------------|-------------|
| `vision` | `--caps=vision` (or legacy `--vision`) | `browser_mouse_move_xy`, `browser_mouse_click_xy`, `browser_mouse_drag_xy` | Coordinate-based mouse interactions [tests/capabilities.spec.ts:59-78]() |
| `pdf` | `--caps=pdf` | `browser_pdf_save` | PDF document generation and saving [tests/capabilities.spec.ts:50-56]() |
| `network` | `--caps=network` | `browser_network_request`, `browser_network_requests` | Network activity introspection and request logging [tests/capabilities.spec.ts:37-38]() |
| `testing` | `--caps=testing` | `browser_verify_*`, `browser_generate_locator` | Automated test assertions and locator generation |
| `devtools` | `--caps=devtools` | `browser_console_messages` | Browser console log capture and error inspection |
| `tracing` | `--caps=tracing` | `browser_start_tracing`, `browser_stop_tracing` | Playwright trace recording for debugging |
| `storage` | `--caps=storage` | Cookie and local/session storage management tools | Persistence and state introspection |
| Unsafe Execution | Core / Default | `browser_run_code_unsafe` | Arbitrary JavaScript evaluation in the browser context [tests/capabilities.spec.ts:42]() |

Sources: [tests/capabilities.spec.ts:19-78]()

---

## Tool Registration Architecture

The server uses a modular capability filtering pattern where registered tools are filtered based on the active capabilities configuration.

**Diagram: Natural Language to Code Entity Space (Capability Filtering)**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Run browser with vision and pdf capabilities'"]
        CLIArg["'--caps=vision,pdf'"]
    end

    subgraph "Code Entity Space"
        StartClient["startClient({ args: ['--caps=pdf'] })"]
        TestSpec["tests/capabilities.spec.ts"]
        ListTools["client.listTools()"]
        ToolRegistry["Tool Registry / coreBundle"]
        
        subgraph "Capability Check"
            CheckPDF["browser_pdf_save"]
            CheckVision["browser_mouse_click_xy"]
        end
    end

    UserIntent --> CLIArg
    CLIArg --> StartClient
    StartClient --> TestSpec
    TestSpec --> ListTools
    ListTools --> ToolRegistry
    ToolRegistry -- "Includes if 'pdf'" --> CheckPDF
    ToolRegistry -- "Includes if 'vision'" --> CheckVision
```

Sources: [tests/capabilities.spec.ts:19-78]()

---

## Vision Tools (`vision`)

Vision tools enable coordinate-based mouse interactions, allowing LLMs to perform actions at specific `(x, y)` pixel coordinates. This is useful for non-DOM elements like `<canvas>`, complex SVGs, or pixel-precise interactions.

### Implementation Details
These tools wrap Playwright's low-level `Page.mouse` API [tests/capabilities.spec.ts:59-78](). Coordinates are relative to the active viewport.

*   **`browser_mouse_move_xy`**: Moves the virtual cursor to target coordinates `(x, y)` [tests/capabilities.spec.ts:65]().
*   **`browser_mouse_click_xy`**: Performs a click interaction at target coordinates `(x, y)` [tests/capabilities.spec.ts:66]().
*   **`browser_mouse_drag_xy`**: Executes a drag-and-drop operation from `(startX, startY)` to `(endX, endY)` [tests/capabilities.spec.ts:67]().

**Security and Determinism Note:** Coordinate-based interactions bypass the semantic accessibility tree. They are susceptible to layout shifts and should be used primarily when role-based or ref-based selectors are insufficient.

Sources: [tests/capabilities.spec.ts:59-78]()

---

## PDF Generation (`pdf`)

The `pdf` capability allows capturing the current web page state into a formatted PDF document.

### Tool: `browser_pdf_save`
*   **Implementation**: Invokes Playwright's `page.pdf()` method behind the scenes.
*   **Data Flow**: The browser rendering engine produces the document buffer, which is subsequently written to the designated output directory.
*   **Limitations**: PDF generation is natively supported exclusively in Chromium-based browser contexts within Playwright.

Sources: [tests/capabilities.spec.ts:49-56]()

---

## Network Routing and DevTools (`network`, `devtools`)

These capabilities provide deep introspection into runtime network communication and browser console diagnostics.

### Network Introspection Tools
*   **`browser_network_requests`**: Retrieves a summarized list of all network requests captured during the browser session [tests/capabilities.spec.ts:39]().
*   **`browser_network_request`**: Inspects granular details (such as HTTP headers, payload body, and response status) for a specific request identifier [tests/capabilities.spec.ts:38]().

### DevTools Console Tools
*   **`browser_console_messages`**: Captures and returns logs emitted by the browser console (`console.log`, `console.warn`, `console.error`) [tests/capabilities.spec.ts:23]().

Sources: [tests/capabilities.spec.ts:23-39]()

---

## Storage, Cookies, and WebMCP Page-Registered Tools

Advanced capabilities also encompass storage state management and page-registered dynamic tools.

*   **Storage & Cookies**: Allow extraction and restoration of cookies, `localStorage`, and `sessionStorage` to preserve authentication states across sessions.
*   **WebMCP Page-Registered Tools**: Enable web pages themselves to expose custom tool definitions dynamically to the MCP server via page-side registration APIs, expanding agent capabilities based on the loaded web application.

Sources: [README.md:1-216](), [tests/capabilities.spec.ts:19-48]()

---

## Unsafe Code Execution

### Tool: `browser_run_code_unsafe`
This tool allows the LLM to execute arbitrary JavaScript snippets directly within the browser context [tests/capabilities.spec.ts:42]().

**Diagram: Natural Language to Code Entity Space (Unsafe Execution Flow)**

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Server as "browser_run_code_unsafe"
    participant PlaywrightCore as "playwright-core Page"
    participant BrowserEngine as "Browser ExecutionContext"

    LLM->>Server: "browser_run_code_unsafe({ script })"
    Server->>PlaywrightCore: "page.evaluate(script)"
    PlaywrightCore->>BrowserEngine: "Execute JavaScript in V8"
    BrowserEngine-->>PlaywrightCore: "Serialized Result"
    PlaywrightCore-->>Server: "Data Object"
    Server-->>LLM: "Tool Execution Output"
```

**Security Implications**: 
`browser_run_code_unsafe` is a powerful tool included in the base toolset [tests/capabilities.spec.ts:42]() that bypasses high-level tool abstractions. Because it permits arbitrary script execution, it grants the LLM the ability to interact with the DOM, fetch external resources, or manipulate application state directly. It requires appropriate trust boundaries and monitoring in production environments.

Sources: [README.md:1-216](), [tests/capabilities.spec.ts:42]()

---

## Testing Assertions and Tracing (`testing`, `tracing`)

The `testing` and `tracing` capabilities support automated validation and diagnostic workflows.

*   **Testing (`browser_verify_*`, `browser_generate_locator`)**: Provides assertion helpers using Playwright's `expect` matchers and robust locator generation utilities.
*   **Tracing (`browser_start_tracing`, `browser_stop_tracing`)**: Records detailed execution traces, saving `.zip` archives containing screenshots, DOM snapshots, and action logs for post-mortem analysis.

Sources: [tests/capabilities.spec.ts:19-48]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.d.ts](config.d.ts)

</details>



The Configuration System provides flexible control over the Playwright MCP server through JSON configuration files, environment variables, and CLI arguments. This system manages browser behavior, server transport settings, tool capabilities, network filtering, and operational parameters like timeouts and output management.

As a parent page, this document provides a high-level overview of configuration sources, schemas, and categories. For deep technical details, see the child pages:
- [Configuration Schema](#4.1) — Full structure of the `Config` type, tool capabilities, snapshot modes, image responses, file paths, codegen, secrets redaction, and output management.
- [Browser, Server, and Network Options](#4.2) — Reference for browser launch/context options, CDP/remote endpoints, init scripts, server bindings, allowed/blocked origins, timeouts, and security controls.

---

## Overview and Configuration Sources

The Playwright MCP server can be configured through two complementary mechanisms:

1. **JSON Configuration Files**: Structured configuration via the `--config` flag pointing to a JSON file conforming to the schema.
2. **CLI Arguments**: Command-line flags that override or supplement file-based configuration.

Configuration is processed in a precedence order where CLI flags override file settings, which in turn override defaults.

**Configuration Loading Process**

```mermaid
graph TB
    Start["ServerStartup"]
    CheckConfig{"ConfigFlagProvided"}
    LoadFile["LoadJSONFromFile"]
    ParseJSON["ParseAsConfigType"]
    DefaultConfig["UseDefaultConfig"]
    MergeCLI["MergeCLIArguments"]
    FinalConfig["FinalConfigObject"]
    
    Start --> CheckConfig
    CheckConfig -->|"Yes"| LoadFile
    CheckConfig -->|"No"| DefaultConfig
    LoadFile --> ParseJSON
    ParseJSON --> MergeCLI
    DefaultConfig --> MergeCLI
    MergeCLI --> FinalConfig
```

Sources: [config.d.ts:33-286]()

---

## Configuration Schema

The configuration schema is defined by the `Config` TypeScript type in `config.d.ts` [config.d.ts:33-286](). It is organized into logical sections controlling browser settings, server binding, network restrictions, time bounds, and capability gating. 

For a complete reference on every schema property, see [Configuration Schema](#4.1).

**Config Type Structure**

```mermaid
graph TB
    Config["ConfigRoot"]
    Browser["BrowserSettings"]
    Server["ServerSettings"]
    Network["NetworkSettings"]
    Timeouts["TimeoutsSettings"]
    Console["ConsoleSettings"]
    Snapshot["SnapshotSettings"]
    
    BrowserName["browserName"]
    Isolated["isolated"]
    UserDataDir["userDataDir"]
    LaunchOpts["launchOptions"]
    ContextOpts["contextOptions"]
    CDPEndpoint["cdpEndpoint"]
    RemoteEndpoint["remoteEndpoint"]
    
    Port["port"]
    Host["host"]
    AllowedHosts["allowedHosts"]
    
    AllowedOrigins["allowedOrigins"]
    BlockedOrigins["blockedOrigins"]
    
    ActionTimeout["action"]
    NavTimeout["navigation"]
    
    ConsoleLevel["level"]
    SnapshotMode["mode"]
    
    Capabilities["capabilities"]
    SaveSession["saveSession"]
    Secrets["secrets"]
    OutputDir["outputDir"]
    ImageResp["imageResponses"]
    
    Config --> Browser
    Config --> Server
    Config --> Network
    Config --> Timeouts
    Config --> Console
    Config --> Snapshot
    Config --> Capabilities
    Config --> SaveSession
    Config --> Secrets
    Config --> OutputDir
    Config --> ImageResp
    
    Browser --> BrowserName
    Browser --> Isolated
    Browser --> UserDataDir
    Browser --> LaunchOpts
    Browser --> ContextOpts
    Browser --> CDPEndpoint
    Browser --> RemoteEndpoint
    
    Server --> Port
    Server --> Host
    Server --> AllowedHosts
    
    Network --> AllowedOrigins
    Network --> BlockedOrigins
    
    Timeouts --> ActionTimeout
    Timeouts --> NavTimeout
    
    Console --> ConsoleLevel
    
    Snapshot --> SnapshotMode
```

Sources: [config.d.ts:33-286]()

---

## CLI Argument to Config Mapping

CLI arguments provide a flat interface that maps directly into the nested `Config` structure. Detailed usage for each flag is available in [Browser, Server, and Network Options](#4.2).

**CLI Argument Mapping**

```mermaid
graph LR
    subgraph "CLI Flags"
        CLIBrowser["--browser"]
        CLIExecPath["--executable-path"]
        CLIHeadless["--headless"]
        CLIIsolated["--isolated"]
        CLIUserData["--user-data-dir"]
        CLICDPEndpoint["--cdp-endpoint"]
        CLIInitPage["--init-page"]
    end
    
    subgraph "Config Entity"
        BrowserName["browserName"]
        LaunchOptions["launchOptions"]
        Isolated["isolated"]
        UserDataDir["userDataDir"]
        CDPEndpoint["cdpEndpoint"]
        InitPage["initPage"]
    end
    
    CLIBrowser --> BrowserName
    CLIExecPath --> LaunchOptions
    CLIHeadless --> LaunchOptions
    CLIIsolated --> Isolated
    CLIUserData --> UserDataDir
    CLICDPEndpoint --> CDPEndpoint
    CLIInitPage --> InitPage
```

Sources: [config.d.ts:37-103]()

---

## Configuration Categories

For detailed technical guidance, refer to the dedicated child pages:

### 1. Configuration Schema
Covers the structural definition of the configuration file and options that govern how the server reports data, manages outputs, and secures information.
* For details, see [Configuration Schema](#4.1).

### 2. Browser, Server, and Network Options
Covers low-level settings for how Playwright launches or connects to browsers, how the MCP server binds to network interfaces, timeouts, and security controls.
* For details, see [Browser, Server, and Network Options](#4.2).

---

## Special Configuration Features

- **Tool Capabilities**: The `capabilities` property controls which tool groups are exposed to MCP clients [config.d.ts:131-137](). Available capabilities include `core`, `vision`, `pdf`, `devtools`, `network`, `storage`, and `testing` [config.d.ts:19-31]().
- **Secrets Redaction**: The `secrets` property maps sensitive strings to be automatically redacted in tool responses [config.d.ts:159-160]().
- **Image Responses**: The `imageResponses` option controls whether binary image data is returned to the client.
- **Timeouts**: Granular timeout settings govern actions, navigation, and execution thresholds [config.d.ts:198-218]().

Sources: [config.d.ts:19-31](), [config.d.ts:131-137](), [config.d.ts:159-160](), [config.d.ts:198-218]()

---

# Page: Configuration Schema

# Configuration Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.d.ts](config.d.ts)

</details>



## Purpose and Scope

This document provides a detailed technical reference for the Playwright MCP configuration system. It details the `Config` type definition (`[config.d.ts:33-207]`), its full structure, sub-objects, and how configuration options govern browser initialization, server binding, tool capabilities, network restrictions, and security controls such as secrets and URL parameter redaction.

Sources: [config.d.ts:33-207]()

## Config Type Structure

The `Config` type defined in `config.d.ts` serves as the root type for all runtime options. It controls browser creation parameters, extension usage, server transport bindings, tool capabilities, and logging/network policies.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Browser["Browser Settings"]
        NL_Server["Server Binding"]
        NL_Caps["Tool Permissions"]
        NL_Security["Security & Redaction"]
    end

    subgraph "Code Entity Space (config.d.ts)"
        Config["type Config"]
        Browser["browser?: {...}"]
        Server["server?: {...}"]
        Capabilities["capabilities?: ToolCapability[]"]
        Secrets["secrets?: Record<string, string>"]
        Network["network?: {...}"]
        RedactUrl["redactUrlParams?: string[]"]
    end

    NL_Browser -.-> Browser
    NL_Server -.-> Server
    NL_Caps -.-> Capabilities
    NL_Security -.-> Secrets
    NL_Security -.-> RedactUrl
    NL_Security -.-> Network

    Config --> Browser
    Config --> Server
    Config --> Capabilities
    Config --> Secrets
    Config --> RedactUrl
    Config --> Network
    Config --> Output["outputDir?: string"]
    Config --> OutputSize["outputMaxSize?: number"]
```

**Title:** Mapping Configuration Concepts to Code Entities

Sources: [config.d.ts:33-207]()

### Top-Level Properties

| Property | Type | Description |
|----------|------|-------------|
| `browser` | `object` | Configures browser engine, persistence, launch options, context options, and CDP/remote endpoints [config.d.ts:37-103](). |
| `extension` | `boolean` | Connects to a running browser instance via the Playwright Extension [config.d.ts:106-110](). |
| `server` | `object` | Configures port, host binding, and allowedHosts for DNS-rebinding protection [config.d.ts:112-128](). |
| `capabilities` | `ToolCapability[]` | List of enabled tool groups (e.g., `core`, `vision`, `pdf`) [config.d.ts:131-137](). |
| `saveSession` | `boolean` | Controls whether to save the Playwright session into the output directory [config.d.ts:139-142](). |
| `webmcp` | `boolean` | Enables/disables experimental WebMCP page-registered tools [config.d.ts:145-148](). |
| `sharedBrowserContext` | `boolean` | Reuses the same browser context across connected HTTP clients [config.d.ts:151-154](). |
| `secrets` | `Record<string, string>` | Key-value pairs for redacting plain text from tool responses [config.d.ts:156-161](). |
| `redactUrlParams` | `string[]` | Query/fragment parameters whose runtime values are replaced with `<redacted>` [config.d.ts:163-168](). |
| `outputDir` | `string` | Target directory for automatically named output files [config.d.ts:170-175](). |
| `outputMaxSize` | `number` | Byte threshold for evicting old output files [config.d.ts:177-180](). |
| `console` | `object` | Configures console message logging level (`error`, `warning`, `info`, `debug`) [config.d.ts:182-187](). |
| `network` | `object` | Configures allowed and blocked network origins [config.d.ts:189-207](). |

Sources: [config.d.ts:33-207]()

## Key Configuration Sub-Objects

### ToolCapability Enum

The `ToolCapability` type defines the opt-in capability identifiers that control which tools are registered on the MCP server.

```typescript
export type ToolCapability =
  'config' |
  'core' |
  'core-navigation' |
  'core-tabs' |
  'core-input' |
  'core-install' |
  'network' |
  'pdf' |
  'storage' |
  'testing' |
  'vision' |
  'devtools';
```

Sources: [config.d.ts:19-31]()

### Browser Options

The `browser` object configures how Playwright launches or connects to browser instances:

*   **`browserName`**: Specifies `'chromium'`, `'firefox'`, or `'webkit'` [config.d.ts:37-41]().
*   **`isolated`**: Keeps the browser profile in memory without persisting to disk [config.d.ts:44-46]().
*   **`userDataDir`**: Path to a user data directory for profile persistence [config.d.ts:48-52]().
*   **`launchOptions`**: Direct pass-through of `playwright.LaunchOptions` (`headless`, `executablePath`, `channel`, etc.) [config.d.ts:55-60]().
*   **`contextOptions`**: Direct pass-through of `playwright.BrowserContextOptions` (`viewport`, etc.) [config.d.ts:63-67]().
*   **`cdpEndpoint` & `cdpHeaders` & `cdpTimeout`**: Connects to an existing Chromium instance via Chrome DevTools Protocol [config.d.ts:70-82]().
*   **`remoteEndpoint`**: Connects to a running Playwright server via WebSocket URL or `ConnectOptions` [config.d.ts:85-91]().
*   **`initPage` & `initScript`**: Paths to TypeScript/JavaScript initialization scripts evaluated in every page [config.d.ts:93-102]().

Sources: [config.d.ts:37-103]()

### Server Options

The `server` configuration block manages network interfaces and security constraints for HTTP/SSE transport modes:

*   **`port`**: The port number to listen on for SSE or MCP transport [config.d.ts:112-116]().
*   **`host`**: The network interface to bind to (e.g., `localhost` or `0.0.0.0` for all interfaces) [config.d.ts:118-121]().
*   **`allowedHosts`**: List of allowed host headers providing protection against DNS rebinding attacks [config.d.ts:123-127]().

Sources: [config.d.ts:112-128]()

### Security and Redaction

To prevent sensitive information from leaking into LLM contexts via tool responses, the configuration schema supports two redaction mechanisms:

*   **`secrets`**: A record mapping sensitive strings to replacement text [config.d.ts:156-161]().
*   **`redactUrlParams`**: An array of query parameter names (such as `access_token` or `code`) whose dynamic runtime values are automatically replaced with `<redacted>` [config.d.ts:163-168]().

Sources: [config.d.ts:156-168]()

### Network Origin Controls

The `network` block controls origin-level access filtering:

*   **`allowedOrigins`**: List of allowed origins (`https://example.com:8080`, `http://localhost:*`) [config.d.ts:189-197]().
*   **`blockedOrigins`**: List of blocked origins. Requests matching both `allowedOrigins` and `blockedOrigins` are blocked [config.d.ts:199-207]().

Sources: [config.d.ts:189-207]()

## Configuration Data Flow

The server loads and parses configuration files passed via command-line arguments, merges them with runtime options, and instantiates the server and browser context.

```mermaid
graph LR
    subgraph "Input Source"
        ConfigFile["JSON Config File (--config)"]
        CLIArgs["CLI Flags"]
    end

    subgraph "Parsing & Resolution"
        ParseConfig["Load Config Structure"]
        MergeConfig["Merge with Defaults"]
    end

    subgraph "Runtime Initialization"
        Cfg["Config Object"]
        Server["Server Bind & Capabilities"]
        BrowserCtx["Playwright BrowserContext"]
    end

    ConfigFile --> ParseConfig
    ParseConfig --> MergeConfig
    CLIArgs --> MergeConfig
    MergeConfig --> Cfg
    Cfg --> Server
    Cfg --> BrowserCtx
```

**Title:** Configuration Resolution and Initialization Flow

Sources: [config.d.ts:33-207]()

## Type Definition Maintenance

The `config.d.ts` file acts as the authoritative type contract for the MCP server. It reflects options synchronized with upstream packages in the Playwright monorepo to maintain type safety and API parity.

Sources: [config.d.ts:1-15]()

---

# Page: Browser, Server, and Network Options

# Browser, Server, and Network Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [config.d.ts](config.d.ts)

</details>



This page documents the browser, server, and network configuration options in Playwright MCP. These options can be specified via CLI arguments, JSON configuration files, or programmatically via the `Config` type defined in the core project.

For information about the overall configuration schema and loading order, see [config.d.ts:33-209](). For details about the capability-based tool system, see [config.d.ts:19-31]().

## Browser Configuration

Browser configuration is controlled via the `browser` section of the `Config` type [config.d.ts:37-103](). This section maps directly to Playwright's browser and context APIs.

### Browser Engine Selection

The `browser.browserName` property [config.d.ts:41]() selects the browser engine:

| Property Value | Browser Engine | CLI Argument            |
|----------------|----------------|-------------------------|
| `chromium`     | Chromium       | `--browser chromium`    |
| `firefox`      | Firefox        | `--browser firefox`     |
| `webkit`       | WebKit/Safari  | `--browser webkit`      |

**Note**: Channel-based browsers (Chrome, Edge) are specified via `browser.launchOptions.channel` rather than `browserName`.

### Launch Options

The `browser.launchOptions` property [config.d.ts:60]() accepts Playwright's `LaunchOptions` object. Common properties include `headless`, `channel`, and `executablePath` [config.d.ts:58-60]().

### Browser Context Options

The `browser.contextOptions` property [config.d.ts:67]() accepts Playwright's `BrowserContextOptions` object. This is used for setting options like `viewport` [config.d.ts:65]().

#### Diagram: Browser Property Structure (Code Space Bridge)

```mermaid
graph TD
    "Config"["Config (config.d.ts)"] --> "browser"["browser: BrowserConfig [config.d.ts:37]"]
    "browser" --> "browserName"["browserName: 'chromium' | 'firefox' | 'webkit' [config.d.ts:41]"]
    "browser" --> "launchOptions"["launchOptions: playwright.LaunchOptions [config.d.ts:60]"]
    "browser" --> "contextOptions"["contextOptions: playwright.BrowserContextOptions [config.d.ts:67]"]
    "browser" --> "userDataDir"["userDataDir: string [config.d.ts:52]"]
    "browser" --> "isolated"["isolated: boolean [config.d.ts:46]"]
    "browser" --> "cdpEndpoint"["cdpEndpoint: string [config.d.ts:72]"]
    "browser" --> "cdpHeaders"["cdpHeaders: Record<string, string> [config.d.ts:77]"]
    "browser" --> "remoteEndpoint"["remoteEndpoint: string | ConnectOptions [config.d.ts:91]"]
    "browser" --> "initPage"["initPage: string[] [config.d.ts:96]"]
    "browser" --> "initScript"["initScript: string[] [config.d.ts:102]"]
```

**browser Property Structure mapped to `config.d.ts`**

Sources: [config.d.ts:37-103]()

### Browser Profile and Connection Modes

Playwright MCP supports several browser connection modes:

| Mode                | Config Properties             | Description                                                   |
|---------------------|-------------------------------|---------------------------------------------------------------|
| Persistent Profile  | `userDataDir`                 | Profile data saved to disk for persistence [config.d.ts:52]() |
| Isolated Profile    | `isolated: true`              | Profile kept in memory, not saved to disk [config.d.ts:46]()  |
| CDP Connection      | `cdpEndpoint`, `cdpHeaders`   | Connects to existing browser via CDP [config.d.ts:72-77]()    |
| Remote Connection   | `remoteEndpoint`              | Connects to a remote Playwright server [config.d.ts:91]()     |
| Extension Mode      | `extension: true`             | Connects via Playwright Extension [config.d.ts:110]()         |

**Persistent Profile**: The `browser.userDataDir` property [config.d.ts:52]() specifies the path to a user data directory for browser profile persistence.

**Isolated Profile**: When `browser.isolated` is set to `true` [config.d.ts:46](), the browser profile is kept in memory.

**CDP Connection**: Set `browser.cdpEndpoint` [config.d.ts:72]() to connect to a running Chromium-based browser. `browser.cdpTimeout` defaults to 30 seconds [config.d.ts:82]().

**Remote Connection**: `browser.remoteEndpoint` [config.d.ts:91]() can be a WebSocket URL string or a `ConnectOptions` object.

### Initialization Scripts

The `browser` configuration supports two types of initialization scripts:

| Property      | Type       | Description                                                           |
|---------------|------------|-----------------------------------------------------------------------|
| `initPage`    | string[]   | Paths to TS files added as initialization scripts for page [config.d.ts:96]() |
| `initScript`  | string[]   | Paths to JS files evaluated in every page before page scripts [config.d.ts:102]() |

Sources: [config.d.ts:37-110]()

## Server Configuration

The `server` section of the `Config` type [config.d.ts:112-128]() controls how the MCP server binds to the network.

| Property       | Type     | Description                                                   |
|----------------|----------|---------------------------------------------------------------|
| `port`         | number   | Port to listen on for SSE or MCP transport [config.d.ts:116]() |
| `host`         | string   | Host to bind to (default: localhost) [config.d.ts:121]()       |
| `allowedHosts` | string[] | Hosts allowed for DNS rebinding protection [config.d.ts:127]() |

**Shared Context**: The `sharedBrowserContext` boolean [config.d.ts:153]() allows reusing the same browser context between all connected HTTP clients when using the server transport.

Sources: [config.d.ts:112-128](), [config.d.ts:153]()

## Network Configuration

The `network` section [config.d.ts:189-207]() provides control over which origins the browser is allowed to request.

| Property          | Type       | Description                                                      |
|-------------------|------------|------------------------------------------------------------------|
| `allowedOrigins`  | string[]   | Origins allowed for browser requests [config.d.ts:197]()         |
| `blockedOrigins`  | string[]   | Origins blocked for browser requests [config.d.ts:206]()         |

**Origin Filtering Rules**: Origins matching both `allowedOrigins` and `blockedOrigins` will be blocked [config.d.ts:191](). Supported formats include full origins and wildcard ports (e.g., `http://localhost:*`) [config.d.ts:193-196]().

#### Diagram: Network Origin Filtering Flow

```mermaid
flowchart TD
    "Request"["Browser Network Request"] --> "CheckBlocked"{"Origin in blockedOrigins? [config.d.ts:206]"}
    "CheckBlocked" -- "Yes" --> "Block"["Request Blocked"]
    "CheckBlocked" -- "No" --> "CheckAllowed"{"allowedOrigins configured? [config.d.ts:197]"}
    "CheckAllowed" -- "No" --> "Allow"["Request Allowed"]
    "CheckAllowed" -- "Yes" --> "CheckAllowedMatch"{"Origin in allowedOrigins? [config.d.ts:197]"}
    "CheckAllowedMatch" -- "Yes" --> "Allow"
    "CheckAllowedMatch" -- "No" --> "Block"
```

**Network Origin Filtering Evaluation Logic**

Sources: [config.d.ts:189-207]()

## Security and Privacy Controls

| Property                     | Type                     | Description                                                                 |
|------------------------------|--------------------------|-----------------------------------------------------------------------------|
| `secrets`                    | `Record<string, string>` | Replaces matching plain text in tool responses [config.d.ts:160]()          |
| `redactUrlParams`            | `string[]`               | Replaces matching query/fragment parameter values with `<redacted>` [config.d.ts:168]() |

**Secrets Redaction**: `secrets` is a convenience feature to prevent the LLM from accidentally receiving sensitive data by replacing plain text in tool responses [config.d.ts:157-160]().

**URL Param Redaction**: `redactUrlParams` specifies query or fragment parameter names (like `access_token` or `code`) whose runtime values are masked in tool output [config.d.ts:164-168]().

Sources: [config.d.ts:157-168]()

## Code Entity Reference: Configuration Types

The main configuration type is `Config` in `config.d.ts`. Key sections:

- `browser`: Browser launch and context options [config.d.ts:37-103]()
- `server`: Server binding and allowed hosts [config.d.ts:112-128]()
- `network`: Network filtering [config.d.ts:189-207]()
- `capabilities`: Tool capability flags [config.d.ts:19-31]()

#### Diagram: "Config" Type Structure (Code Space Bridge)

```mermaid
graph TD
    "Config"["Config (config.d.ts:33)"] --> "browser"["browser: BrowserConfig [config.d.ts:37]"]
    "Config" --> "server"["server: ServerConfig [config.d.ts:112]"]
    "Config" --> "network"["network: NetworkConfig [config.d.ts:189]"]
    "Config" --> "capabilities"["capabilities: ToolCapability[] [config.d.ts:137]"]
    "Config" --> "outputDir"["outputDir: string [config.d.ts:175]"]
    "Config" --> "saveSession"["saveSession: boolean [config.d.ts:142]"]
    "Config" --> "secrets"["secrets: Record<string, string> [config.d.ts:160]"]
    "Config" --> "redactUrlParams"["redactUrlParams: string[] [config.d.ts:168]"]
```

**Config Type Structure and Code Layout**

Sources: [config.d.ts:33-209]()

---

# Page: Browser Extension Integration

# Browser Extension Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.d.ts](config.d.ts)

</details>



## Purpose and Scope

The browser extension mode provides an alternative execution pathway for Playwright MCP, allowing the server to connect to **existing browser sessions** (such as Chrome or Edge) rather than launching new, isolated browser instances [config.d.ts:106-110](). This enables LLM clients to automate pages inside a user's running browser instance, preserving authentication states, cookies, extensions, and bookmarks.

This is a parent page providing a high-level overview of the extension architecture, its configuration, and how it differs from standalone mode. For detailed implementation and setup instructions, see [Extension Setup and Usage](#5.1). For internal CDP relay mechanics, see [CDP Relay and Connection System](#5.2).

Sources: [config.d.ts:106-110](), [extension/manifest.json:1-35]()

## Extension Mode vs Standalone Mode

The Playwright MCP server operates in two distinct execution modes defined by the configuration schema [config.d.ts:33-110](). In standalone mode, Playwright launches a fresh browser instance with a dedicated or temporary user data directory [config.d.ts:37-52](). In extension mode, enabled via `extension: true` [config.d.ts:110](), the server bypasses browser launch and instead attaches to an active user browser tab through a WebSocket relay bridge.

| Aspect | Standalone Mode | Extension Mode |
|--------|----------------|----------------|
| **Lifecycle** | Managed entirely by the MCP server | Managed by user browser & extension service worker |
| **State & Profile** | Temporary or custom `userDataDir` [config.d.ts:49-52]() | User's live profile, extensions, and cookies |
| **Connection** | Direct Playwright driver / IPC | WebSocket relay via `RelayConnection` [extension/src/relayConnection.ts:39-178]() |
| **Targeting** | Automatic page creation / navigation | User-selected browser tab via `ConnectApp` [extension/src/ui/connect.tsx:32-230]() |

Sources: [config.d.ts:37-110](), [extension/src/background.ts:35-220](), [extension/src/relayConnection.ts:39-178]()

### Architectural Overview

The integration bridges natural language automation requests with Chrome DevTools Protocol (CDP) commands executed inside the browser extension.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NLP1["Browser Extension Service Worker"]
        NLP2["Tab Selection & UI Workflow"]
        NLP3["WebSocket CDP Relay Bridge"]
    end

    subgraph CodeEntitySpace
        CE1["TabShareExtension (extension/src/background.ts:35-220)"]
        CE2["ConnectApp (extension/src/ui/connect.tsx:32-230)"]
        CE3["RelayConnection (extension/src/relayConnection.ts:39-178)"]
    end

    NLP1 --- CE1
    NLP2 --- CE2
    NLP3 --- CE3

    CE1 --> CE3
    CE2 --> CE1
    CE3 --> WebSocketProtocol["Chrome Debugger API / CDP"]
```

**Figure 1:** *Mapping natural language extension concepts to code entities.*

Sources: [extension/src/background.ts:35-220](), [extension/src/ui/connect.tsx:32-230](), [extension/src/relayConnection.ts:39-178]()

```mermaid
graph TD
    ConfigEntity["Config (config.d.ts:33-208)"] --> StandaloneMode["Standalone Browser Mode (config.d.ts:37-103)"]
    ConfigEntity --> ExtensionMode["Extension Mode (config.d.ts:106-110)"]
    ExtensionMode --> ExtensionFlag["extension?: boolean"]
    ExtensionFlag --> ExtensionBridge["Playwright Extension Bridge"]

    subgraph CodeEntitySpace
        ConfigEntity
        StandaloneMode
        ExtensionMode
        ExtensionFlag
        ExtensionBridge
    end

    subgraph NaturalLanguageSpace
        NL1["Playwright MCP Server Config"]
        NL2["Launch Fresh Browser Session"]
        NL3["Connect to Existing User Browser"]
    end

    NL1 --- ConfigEntity
    NL2 --- StandaloneMode
    NL3 --> ExtensionMode
```

**Figure 2:** *Configuration schema mapping for browser execution modes.*

Sources: [config.d.ts:33-208](), [config.d.ts:106-110]()

---

## Extension Setup and Usage

To use the extension, you must install the Playwright MCP Bridge extension into your Chromium-based browser (Chrome or Edge) and configure the MCP server with the `--extension` flag or `extension: true` setting [config.d.ts:110](). The extension provides a user interface for selecting which browser tab to expose to the MCP server, alongside support for automated authentication tokens during testing.

For detailed instructions on installation, CLI flags, configuration options, tab selection UI, and test tokens, see [Extension Setup and Usage](#5.1).

Sources: [config.d.ts:106-110](), [extension/src/ui/connect.tsx:32-230]()

---

## CDP Relay and Connection System

Once a browser tab is selected, the extension establishes a WebSocket communication channel with the MCP server. The underlying relay source—housed within extension and core packages—translates incoming MCP tool instructions into Chrome DevTools Protocol (CDP) messages. These messages are forwarded directly to the browser tab using Chrome's `chrome.debugger` API, bridging the gap between remote automation clients and local browser tabs.

For details on the WebSocket relay mechanics, integration with `playwright-core` extension sources, and handling of `cdpEndpoint` and `cdpHeaders`, see [CDP Relay and Connection System](#5.2).

Sources: [extension/src/relayConnection.ts:39-178](), [config.d.ts:70-82]()

---

# Page: Extension Setup and Usage

# Extension Setup and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/fixtures.ts](tests/fixtures.ts)

</details>



This page covers the setup, configuration, and operational usage of the Playwright MCP Bridge browser extension (`@playwright/mcp-extension`). It details how to install the extension, configure the Playwright MCP server via the `--extension` CLI flag and `config.extension` option, interact with the tab selection and connection authorization UI, and utilize extension tokens in automated test fixtures.

## Purpose and Scope

The Playwright MCP Bridge extension enables remote browser automation by connecting existing Chrome/Edge browser instances to the Playwright MCP server, allowing LLMs to interact with a user's active browser session rather than an isolated headless instance.

- **Direct Connection**: Attaches to existing browser tabs using the `chrome.debugger` API [extension/manifest.json:8]().
- **Protocol Relay**: Relays Chrome DevTools Protocol (CDP) commands between the MCP server and the browser extension via WebSocket.
- **Authorization UI**: Implements a React-based connection UI (`extension/src/ui/connect.tsx`) to authorize automation requests and manage security tokens.

---

## Extension Installation and Build

The extension is packaged separately as a Chrome **Manifest v3** extension located in the `extension/` directory.

### Build Pipeline and Package Layout

```mermaid
graph TB
    subgraph "Source Space"
        BackgroundTS["extension/src/background.ts"]
        ConnectTSX["extension/src/ui/connect.tsx"]
        ManifestJSON["extension/manifest.json"]
    end
    
    subgraph "Build System"
        NPMBuild["npm run build"]
        TSC["tsc --project ."]
        Vite["vite build"]
    end
    
    subgraph "Code Entity Space"
        DistLib["extension/dist/lib/background.mjs"]
        DistConnect["extension/dist/connect/index.html"]
        StableID["Stable ID: ebppnckfiocdcagocipojfldhdbojonh"]
    end
    
    BackgroundTS --> TSC
    ConnectTSX --> Vite
    ManifestJSON --> DistManifest["extension/dist/manifest.json"]
    
    NPMBuild --> TSC
    NPMBuild --> Vite
    
    TSC --> DistLib
    Vite --> DistConnect
    ManifestJSON --> StableID
```

Sources: [extension/package.json:18-22](), [extension/manifest.json:1-35]()

### Installation Steps

1. **Install Dependencies**: Run `npm install` within the `extension/` directory [extension/package.json:24-34]().
2. **Compile Assets**: Run `npm run build` to compile TypeScript and bundle UI assets into `extension/dist/` [extension/package.json:19]().
3. **Load Unpacked**:
   - Open Chrome or Edge and navigate to `chrome://extensions`.
   - Enable **Developer Mode**.
   - Click **Load unpacked** and select the `extension/dist/` directory.

The extension manifest defines a static `key` property [extension/manifest.json:6]() which guarantees a stable extension ID (`ebppnckfiocdcagocipojfldhdbojonh`). This stable ID allows the Playwright MCP server to authenticate incoming WebSocket connections.

Sources: [extension/manifest.json:1-35](), [extension/package.json:1-51]()

---

## Server Configuration: `--extension` Flag and `config.extension` Option

To operate in browser extension mode, the Playwright MCP server must be instructed to listen for extension connections rather than launching a standalone browser instance. This is controlled via CLI arguments or configuration files.

### Configuration Options

- **`--extension` CLI Flag**: Instructs the server binary (`cli.js`) to initialize the extension transport layer and await a connection from the browser bridge.
- **`config.extension` Property**: In configuration objects (validated against `config.d.ts`), enabling extension mode sets the connection parameters, allowing the server to bind to the appropriate WebSocket port and validate the extension token.

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLIArg["--extension command line flag"]
        ConfigOpt["config.extension configuration option"]
    end
    
    subgraph "Code Entity Space"
        CLIJS["cli.js"]
        ConfigSchema["config.d.ts Config type"]
        ServerInit["server.ts connection initialization"]
    end
    
    CLIArg --> CLIJS
    ConfigOpt --> ConfigSchema
    CLIJS --> ServerInit
    ConfigSchema --> ServerInit
```

Sources: [README.md:1-45](), [tests/fixtures.ts:43-51]()

Sources: [README.md:1-45](), [tests/fixtures.ts:43-51]()

---

## Tab Selection and Connection UI

When the extension connects to the Playwright MCP server, users interact with a React-based UI to authorize connections and select target browser tabs.

### UI Architecture and Workflow

```mermaid
graph TB
    subgraph "User Interface Space"
        StatusHTML["extension/src/ui/status.html"]
        ConnectTSX["extension/src/ui/connect.tsx"]
    end
    
    subgraph "Extension Runtime Space"
        BackgroundTS["extension/src/background.ts"]
        DebuggerAPI["chrome.debugger API"]
        TabsAPI["chrome.tabs API"]
    end
    
    StatusHTML --> ConnectTSX
    ConnectTSX --> BackgroundTS
    BackgroundTS --> DebuggerAPI
    BackgroundTS --> TabsAPI
```

Sources: [extension/manifest.json:1-35]()

- **Connection Authorization (`extension/src/ui/connect.tsx`)**: Prompts the user to approve token-based connection requests from the local or remote MCP server.
- **Tab Selection (`extension/src/ui/status.html`)**: Lists active browser tabs using the `chrome.tabs` API, letting users choose which tab is exposed to the automation session.
- **Debugger Attachment (`extension/src/background.ts`)**: Upon tab selection, invokes `chrome.debugger.attach` to establish a CDP session, relaying commands between the browser tab and the MCP server's WebSocket transport.

Sources: [extension/manifest.json:1-35]()

---

## Extension Tokens in Automated Tests

In test environments, securing and parameterizing the extension connection is handled via token passing in test fixtures.

### Test Fixture Integration

```mermaid
graph TB
    subgraph "Test Execution Space"
        TestFixtures["tests/fixtures.ts startClient()"]
        ClientOptions["StartClient options extensionToken"]
    end
    
    subgraph "Transport Space"
        StdioTransport["StdioClientTransport"]
        MCPClient["Client instance"]
    end
    
    TestFixtures --> ClientOptions
    ClientOptions --> StdioTransport
    StdioTransport --> MCPClient
```

Sources: [tests/fixtures.ts:43-51]()

The `startClient` function defined in `tests/fixtures.ts` supports passing custom environment options and extension tokens [tests/fixtures.ts:43-51]().

```ts
export type StartClient = (options?: {
  clientName?: string,
  args?: string[],
  config?: Config,
  roots?: { name: string, uri: string }[],
  rootsResponseDelay?: number,
  extensionToken?: string,
  env?: Record<string, string>,
}) => Promise<{ client: Client, stderr: () => string }>;
```

When tests simulate extension integration or authenticated communication channels, the `extensionToken` parameter configures the environment and client handshake, ensuring that mock extension connections pass authorization checks correctly.

Sources: [tests/fixtures.ts:43-51]()

---

# Page: CDP Relay and Connection System

# CDP Relay and Connection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.d.ts](config.d.ts)

</details>



This document details the Chrome DevTools Protocol (CDP) relay implementation in the Playwright MCP browser extension. It covers how CDP commands from the MCP server are forwarded to browser tabs via WebSocket, where the relay source lives, and how it interacts with `cdpEndpoint` and `cdpHeaders` configurations [config.d.ts:70-82]().

For information about the extension's UI and authentication, see [7.2 Extension Runtime and UI](). For the broader extension architecture, see [7. Browser Extension Integration]().

## Overview

The CDP relay system enables the MCP server to control existing browser tabs by translating MCP tool calls into CDP commands. The system operates in extension mode (`--extension` flag) [config.d.ts:106-110]() where the MCP server connects to a running browser instance via WebSocket, forwarding commands through the background service worker.

**Key Components:**
- `RelayConnection`: WebSocket client that forwards CDP commands and events [extension/src/relayConnection.ts:39-178]().
- `TabShareExtension`: Background service worker that manages relay lifecycle [extension/src/background.ts:35-222]().
- Custom protocol layer for CDP command/event forwarding.
- Chrome Debugger API integration for tab control.

Sources: [config.d.ts:70-110](), [extension/src/background.ts:35-222](), [extension/src/relayConnection.ts:39-178]()

## Architecture and Data Flow

```mermaid
graph TB
    subgraph "MCP Server Process"
        ToolCall["ToolCall"]
        WSClient["RelayClientSocket"]
    end
    
    subgraph "Browser Extension"
        BG["TabShareExtension: background.ts"]
        Relay["RelayConnection: relayConnection.ts"]
        WSServer["WebSocketConnection"]
    end
    
    subgraph "Chrome Debugger API"
        DebuggerAttach["chrome.debugger.attach"]
        SendCommand["chrome.debugger.sendCommand"]
        OnEvent["chrome.debugger.onEvent"]
    end
    
    subgraph "Browser Tab"
        CDPSession["CDPSession"]
        TabContent["PageContent"]
    end
    
    ToolCall -->|"Converts to CDP"| WSClient
    WSClient -->|"WebSocket message"| WSServer
    WSServer -->|"onmessage"| Relay
    Relay -->|"_handleCommand"| DebuggerAttach
    DebuggerAttach -->|"Attaches to tabId"| CDPSession
    Relay -->|"forwardCDPCommand"| SendCommand
    SendCommand -->|"CDP protocol"| CDPSession
    CDPSession -->|"Result"| SendCommand
    SendCommand -->|"Response"| Relay
    Relay -->|"JSON message"| WSServer
    WSServer -->|"WebSocket"| WSClient
    
    CDPSession -->|"Events"| OnEvent
    OnEvent -->|"_onDebuggerEvent"| Relay
    Relay -->|"forwardCDPEvent"| WSServer
    
    BG -->|"Creates on connection"| Relay
    BG -->|"setTabId(tabId)"| Relay
    
    style Relay fill:none
    style BG fill:none
```

Sources: [extension/src/background.ts:1-222](), [extension/src/relayConnection.ts:1-179]()

## WebSocket Protocol Messages

The relay system uses a custom JSON-based protocol over WebSocket for bidirectional communication between the MCP server and extension [extension/src/relayConnection.ts:25-37]().

### Client-to-Extension Messages

| Method | Purpose | Parameters | Response |
|--------|---------|------------|----------|
| `attachToTab` | Attach debugger to selected tab | None (`tabId` set via `setTabId()`) | `{ targetInfo }` |
| `forwardCDPCommand` | Execute CDP command on tab | `{ sessionId, method, params }` | CDP result or error |

### Extension-to-Client Messages

| Method | Purpose | Parameters | When Sent |
|--------|---------|------------|-----------|
| `forwardCDPEvent` | Forward CDP event from tab | `{ sessionId, method, params }` | On any CDP event from attached tab |

**Protocol Implementation:**

```mermaid
graph LR
    subgraph "Message Flow"
        Receive["RelayConnection._onMessage"]
        Parse["JSON.parse"]
        Handle["_handleCommand"]
        Response["_sendMessage"]
    end
    
    Receive -->|"MessageEvent"| Parse
    Parse -->|"ProtocolCommand"| Handle
    Handle -->|"result or error"| Response
    
    subgraph "Types"
        CMD["ProtocolCommand"]
        RESP["ProtocolResponse"]
    end
    
    Parse -->|"Deserializes"| CMD
    Response -->|"Serializes"| RESP
    
    style Receive fill:none
    style Parse fill:none
    style Handle fill:none
    style Response fill:none
```

Sources: [extension/src/relayConnection.ts:25-37](), [extension/src/relayConnection.ts:108-135]()

## RelayConnection Class

The `RelayConnection` class [extension/src/relayConnection.ts:39-178]() manages the WebSocket connection and CDP session lifecycle.

### Initialization and Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: "new RelayConnection(ws)"
    Created --> WaitingForTab: "constructor()"
    WaitingForTab --> TabAttached: "setTabId(tabId)"
    TabAttached --> DebuggerAttached: "attachToTab command"
    DebuggerAttached --> Active: "chrome.debugger.attach()"
    
    Active --> Closed: "close()"
    Active --> Closed: "WebSocket closes"
    Active --> Closed: "chrome.debugger.onDetach"
    WaitingForTab --> Closed: "close()"
    Closed --> [*]
```

### Key Methods and State

| Method | Purpose | State Requirement | Side Effects |
|--------|---------|-------------------|--------------|
| `constructor(ws)` | Initialize relay with WebSocket | - | Registers CDP event listeners [extension/src/relayConnection.ts:59-64]() |
| `setTabId(tabId)` | Set target tab for relay | Before `attachToTab` | Resolves `_tabPromise` [extension/src/relayConnection.ts:80-84]() |
| `close(message)` | Gracefully close connection | Any | Detaches debugger, cleans up listeners [extension/src/relayConnection.ts:165-178]() |
| `_handleCommand(message)` | Process incoming commands | Active WebSocket | Calls `chrome.debugger` API [extension/src/relayConnection.ts:137-163]() |
| `_onDebuggerEvent(...)` | Forward CDP events to client | Attached debugger | Sends `forwardCDPEvent` message [extension/src/relayConnection.ts:86-99]() |

Sources: [extension/src/relayConnection.ts:39-178]()

## CDP Command Forwarding

Commands flow from the MCP server through the relay to the Chrome Debugger API, which translates them into actual CDP protocol messages sent to the browser tab.

### Command Processing Pipeline

```mermaid
graph TB
    subgraph "Message Handling"
        WS_Msg["WebSocket.onmessage"]
        Parse["JSON.parse"]
        Route["_handleCommand"]
    end
    
    subgraph "Command Routing"
        Attach["method === 'attachToTab'"]
        Forward["method === 'forwardCDPCommand'"]
    end
    
    subgraph "CDP Execution"
        AttachDebugger["chrome.debugger.attach"]
        GetTargetInfo["chrome.debugger.sendCommand"]
        SendCDP["chrome.debugger.sendCommand"]
    end
    
    WS_Msg -->|"event.data"| Parse
    Parse --> Route
    Route --> Attach
    Route --> Forward
    
    Attach --> AttachDebugger
    AttachDebugger --> GetTargetInfo
    GetTargetInfo --> Response
    
    Forward --> SendCDP
    SendCDP --> Response
    
    Response["_sendMessage"]
    
    style WS_Msg fill:none
    style Parse fill:none
    style Route fill:none
```

### Attach Command Flow

The `attachToTab` command [extension/src/relayConnection.ts:138-146]() performs initial debugger attachment:

1. **Wait for tab selection:** `await this._tabPromise` blocks until `setTabId()` is called [extension/src/relayConnection.ts:139]().
2. **Attach debugger:** `chrome.debugger.attach(this._debuggee, '1.3')` attaches to the tab with CDP version 1.3 [extension/src/relayConnection.ts:141]().
3. **Get target info:** `chrome.debugger.sendCommand(this._debuggee, 'Target.getTargetInfo')` retrieves tab metadata [extension/src/relayConnection.ts:143]().
4. **Return info:** Response includes `{ targetInfo }` for the MCP server [extension/src/relayConnection.ts:144]().

### Forward CDP Command Flow

The `forwardCDPCommand` method [extension/src/relayConnection.ts:149-162]() relays arbitrary CDP commands:

1. **Validate tab:** Throws error if `_debuggee.tabId` is not set [extension/src/relayConnection.ts:150-151]().
2. **Extract params:** `{ sessionId, method, params } = message.params` [extension/src/relayConnection.ts:153]().
3. **Build session:** Create session with `tabId` and `sessionId` [extension/src/relayConnection.ts:154-157]().
4. **Send command:** `chrome.debugger.sendCommand(debuggerSession, method, params)` [extension/src/relayConnection.ts:158]().
5. **Return result:** Raw CDP result is sent back via WebSocket [extension/src/relayConnection.ts:159]().

Sources: [extension/src/relayConnection.ts:137-163]()

## Event Relay System

CDP events from the browser tab are automatically forwarded to the MCP server, enabling real-time observation of page state changes.

### Event Flow Architecture

```mermaid
graph TB
    subgraph "Browser Tab"
        TabEvent["Tab CDP Event"]
    end
    
    subgraph "Chrome Debugger API"
        OnEvent["chrome.debugger.onEvent"]
    end
    
    subgraph "RelayConnection"
        EventHandler["_onDebuggerEvent"]
        Forward["_sendMessage"]
    end
    
    subgraph "Protocol Message"
        EventMsg["forwardCDPEvent"]
    end
    
    TabEvent --> OnEvent
    OnEvent --> EventHandler
    EventHandler --> Forward
    Forward --> EventMsg
    
    style TabEvent fill:none
    style OnEvent fill:none
    style EventHandler fill:none
    style Forward fill:none
    style EventMsg fill:none
```

### Event Handler Implementation

The event listener [extension/src/relayConnection.ts:86-99]() filters and forwards events:

```typescript
// Registered in constructor
chrome.debugger.onEvent.addListener(this._eventListener);

// Handler checks tab ID and forwards matching events
private _onDebuggerEvent(source: chrome.debugger.DebuggerSession, method: string, params: any): void {
  if (source.tabId !== this._debuggee.tabId)
    return;
  const sessionId = source.sessionId;
  this._sendMessage({
    method: 'forwardCDPEvent',
    params: { sessionId, method, params },
  });
}
```

**Key behaviors:**
- **Tab filtering:** Only events from the attached tab (`_debuggee.tabId`) are forwarded [extension/src/relayConnection.ts:87-88]().
- **Session preservation:** `sessionId` from the CDP session is included in forwarded messages [extension/src/relayConnection.ts:90]().
- **Listener cleanup:** `chrome.debugger.onEvent.removeListener()` called in `_onClose()` [extension/src/relayConnection.ts:175]().

Sources: [extension/src/relayConnection.ts:59-99]()

## Connection Management in TabShareExtension

The `TabShareExtension` class [extension/src/background.ts:35-222]() orchestrates the relay lifecycle, managing multiple connection attempts and coordinating with the connection UI.

### Connection State Management

```mermaid
stateDiagram-v2
    [*] --> Idle: "Extension loads"
    Idle --> PendingRelay: "connectToMCPRelay"
    PendingRelay --> PendingTab: "Open tab selector"
    PendingTab --> Active: "connectToTab"
    PendingTab --> Timeout: "5s inactivity"
    Active --> Idle: "disconnect / tab closed"
    Timeout --> Idle: "Close connection"
```

### State Tracking

| Field | Type | Purpose | Lifecycle |
|-------|------|---------|-----------|
| `_activeConnection` | `RelayConnection \| undefined` | Currently active relay | Set in `_connectTab` [extension/src/background.ts:121](), cleared on close. |
| `_connectedTabId` | `number \| null` | ID of connected tab | Updated via `_setConnectedTabId()` [extension/src/background.ts:142](). |
| `_pendingTabSelection` | `Map<number, {...}>` | Pending relays awaiting tab selection | Entry added in `_connectToRelay` [extension/src/background.ts:102](), removed in `_connectTab` or timeout. |

Sources: [extension/src/background.ts:35-222]()

## Interaction with cdpEndpoint and cdpHeaders

When running in standalone mode (without the browser extension), the MCP server can connect directly to a running browser instance using `cdpEndpoint` and `cdpHeaders` specified in configuration [config.d.ts:70-82]():

- `cdpEndpoint`: A string URL pointing to a Chrome DevTools Protocol instance (e.g., `http://localhost:9222` or a WebSocket URL). When provided, Playwright connects directly via CDP rather than launching a new browser binary.
- `cdpHeaders`: Optional key-value headers sent with the connection request, useful for authenticated remote CDP proxies.
- `cdpTimeout`: Timeout in milliseconds for connecting to the CDP endpoint (defaults to 30 seconds) [config.d.ts:80-82]().

Sources: [config.d.ts:70-82]()

## Testing the CDP Relay

The test suite [extension/tests/extension.spec.ts:1-306]() validates relay functionality through end-to-end scenarios using custom fixtures like `cdpServer` [tests/fixtures.ts:127-148]().

### Key Test Cases

| Test | Purpose | Validation |
|------|---------|------------|
| `navigate with extension` | Basic command forwarding | Response contains accessibility snapshot [extension/tests/extension.spec.ts:76-102](). |
| `snapshot of an existing page` | Tab selection flow | Correct tab is connected and snapshot returned [extension/tests/extension.spec.ts:104-147](). |
| `extension not installed timeout` | Timeout handling | Error message about extension installation [extension/tests/extension.spec.ts:149-166](). |

Sources: [extension/tests/extension.spec.ts:1-306](), [tests/fixtures.ts:127-148]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [playwright.config.ts](playwright.config.ts)
- [tests/fixtures.ts](tests/fixtures.ts)

</details>



The testing framework provides comprehensive infrastructure for validating both the MCP server and browser automation tools. Built on top of Playwright Test, it defines reusable fixtures for client instantiation, server management, browser context configuration, and response parsing. The framework supports multiple execution modes including local testing and Docker container testing across Chromium-based browsers.

For details on test execution strategies, `playwright.config.ts` project setups, and CI/CD integration, see [Test Execution and CI Integration](#6.2).

## Test Fixture Architecture

The testing framework extends Playwright Test's fixture system to provide MCP-specific test utilities via `tests/fixtures.ts`. The fixture hierarchy manages client lifecycle, server connections, and browser contexts across different test scenarios.

### Fixture Type System

```mermaid
graph TB
    subgraph "Code Entity Space: Type Definitions"
        TestOptions["TestOptions<br/>mcpArgs, mcpBrowser, mcpMode"]
        TestFixtures["TestFixtures<br/>client, startClient, wsEndpoint, cdpServer, server, httpsServer, mcpHeadless"]
        WorkerFixtures["WorkerFixtures<br/>_workerServers"]
        StartClient["StartClient Function<br/>(options?) => Promise<{client, stderr}>"]
    end
    
    subgraph "Code Entity Space: Runtime Fixtures"
        client["client: Client"]
        startClient["startClient: StartClient"]
        server["server: TestServer"]
        httpsServer["httpsServer: TestServer"]
        wsEndpoint["wsEndpoint: string"]
        cdpServer["cdpServer: CDPServer"]
    end
    
    TestOptions --> mcpArgs["mcpArgs"]
    TestOptions --> mcpBrowser["mcpBrowser"]
    TestOptions --> mcpMode["mcpMode"]
    
    TestFixtures --> client
    TestFixtures --> startClient
    TestFixtures --> server
    TestFixtures --> httpsServer
    TestFixtures --> wsEndpoint
    TestFixtures --> cdpServer
    
    WorkerFixtures --> workerServers["_workerServers"]
    workerServers --> server
    workerServers --> httpsServer
    
    StartClient --> startClient
```
Sources: [tests/fixtures.ts:32-65]()

### Fixture Implementation Summary

For a detailed breakdown of custom fixtures (`startClient`, `client`, `server`, `httpsServer`, `cdpServer`, `wsEndpoint`), the `TestServer` HTTP/HTTPS utility, the `toHaveResponse` matcher, and the response parsing pipeline, see [Test Infrastructure and Fixtures](#6.1).

| Fixture | Type | Scope | Code Reference |
|---------|------|-------|----------------|
| `mcpArgs` | Option | Test | [tests/fixtures.ts:70]() |
| `mcpBrowser` | Option | Test | [tests/fixtures.ts:154]() |
| `mcpMode` | Option | Test | [tests/fixtures.ts:156]() |
| `client` | Auto | Test | [tests/fixtures.ts:72-75]() |
| `startClient` | Factory | Test | [tests/fixtures.ts:77-119]() |
| `wsEndpoint` | Auto | Test | [tests/fixtures.ts:121-125]() |
| `cdpServer` | Manual | Test | [tests/fixtures.ts:127-148]() |
| `server` | Auto | Test | [tests/fixtures.ts:173-176]() |
| `httpsServer` | Auto | Test | [tests/fixtures.ts:178-181]() |

Sources: [tests/fixtures.ts:68-182]()

## Client Lifecycle Management

The `startClient` fixture provides a factory function for creating MCP client instances using `StdioClientTransport`.

### Client Creation Flow

```mermaid
sequenceDiagram
    participant Test as "Test Case"
    participant startClient as "tests/fixtures.ts:startClient"
    participant Client as "@modelcontextprotocol/sdk:Client"
    participant Transport as "@modelcontextprotocol/sdk:StdioClientTransport"
    participant Server as "cli.js Server Process"
    
    Test->>startClient: "Call startClient(options)"
    startClient->>startClient: "Build CLI args & config.json"
    startClient->>Client: "new Client({name, version})"
    startClient->>Transport: "new StdioClientTransport({command, args})"
    Transport->>Server: "Spawn node/docker process"
    startClient->>Client: "client.connect(transport)"
    startClient->>Client: "client.ping()"
    startClient-->>Test: "Return {client, stderr}"
```
Sources: [tests/fixtures.ts:77-119](), [tests/fixtures.ts:184-221]()

For details on Docker container transport modes (`mcpMode === 'docker'`), see [Test Infrastructure and Fixtures](#6.1).

## Test Execution and Projects

The test suite runs via Playwright Test (`playwright.config.ts`), supporting local execution across multiple operating systems as defined in GitHub Actions workflows (`.github/workflows/ci.yml`), as well as containerized testing via the `chromium-docker` project configuration.

```mermaid
graph TD
    subgraph "Code Entity Space: Configuration & Execution"
        Config["playwright.config.ts<br/>defineConfig"]
        Projects["projects: chrome, chromium-docker"]
        CI["ci.yml<br/>ubuntu-latest, macos-15, windows-latest"]
        DockerTest["test_mcp_docker job<br/>MCP_IN_DOCKER=1"]
    end
    
    Config --> Projects
    CI --> DockerTest
```
Sources: [playwright.config.ts:21-38](), [.github/workflows/ci.yml:24-75]()

For complete instructions on running tests locally (`npm test`, `ctest`, `ftest`, `wtest`, `dtest`), configuring projects, and reviewing the CI matrix, see [Test Execution and CI Integration](#6.2).
Sources: [playwright.config.ts:1-38](), [.github/workflows/ci.yml:1-75]()

---

# Page: Test Infrastructure and Fixtures

# Test Infrastructure and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures.ts](tests/fixtures.ts)
- [tests/testserver/cert.pem](tests/testserver/cert.pem)
- [tests/testserver/index.ts](tests/testserver/index.ts)
- [tests/testserver/key.pem](tests/testserver/key.pem)
- [tests/testserver/san.cnf](tests/testserver/san.cnf)

</details>



## Purpose and Scope

This document describes the test infrastructure and custom fixtures used to test the Playwright MCP server. The fixture system extends Playwright's built-in test framework with specialized fixtures for creating MCP clients, managing test servers, and configuring browser contexts. These fixtures provide a standardized testing environment that supports both local and Docker-based test execution.

For information about running tests and CI integration, see [Test Execution and CI Integration](8.2).

---

## Fixture Architecture Overview

The test infrastructure is built on Playwright's fixture extension pattern, defined in `tests/fixtures.ts` [tests/fixtures.ts:68-182](). The system provides both test-scoped and worker-scoped fixtures to manage MCP client connections, HTTP servers, and browser contexts.

**Fixture Architecture Diagram**

```mermaid
graph TB
    subgraph "Playwright Test Framework"
        BaseTest["baseTest (@playwright/test)"]
        BaseExpect["baseExpect (@playwright/test)"]
    end
    
    subgraph "Extended Test Framework"
        ExtendedTest["test (tests/fixtures.ts)"]
        ExtendedExpect["expect (with custom matchers)"]
    end
    
    subgraph "Test-Scoped Fixtures"
        Client["client: Client"]
        StartClient["startClient: StartClient"]
        Server["server: TestServer"]
        HTTPSServer["httpsServer: TestServer"]
        WSEndpoint["wsEndpoint: string"]
        CDPServer["cdpServer: CDPServer"]
        MCPHeadless["mcpHeadless: boolean"]
    end
    
    subgraph "Worker-Scoped Fixtures"
        WorkerServers["_workerServers"]
    end
    
    subgraph "Option Fixtures"
        MCPArgs["mcpArgs: string[]"]
        MCPBrowser["mcpBrowser: string"]
        MCPMode["mcpMode: 'docker'"]
    end
    
    subgraph "Custom Matchers"
        ToHaveResponse["expect.toHaveResponse()"]
    end
    
    subgraph "Helper Functions"
        CreateTransport["createTransport()"]
        ParseResponse["parseResponse()"]
        ParseSections["parseSections()"]
    end
    
    BaseTest --> ExtendedTest
    BaseExpect --> ExtendedExpect
    
    ExtendedTest --> Client
    ExtendedTest --> StartClient
    ExtendedTest --> Server
    ExtendedTest --> HTTPSServer
    ExtendedTest --> WSEndpoint
    ExtendedTest --> CDPServer
    ExtendedTest --> MCPHeadless
    ExtendedTest --> MCPArgs
    ExtendedTest --> MCPBrowser
    ExtendedTest --> MCPMode
    ExtendedTest --> WorkerServers
    
    StartClient --> CreateTransport
    Client --> StartClient
    Server --> WorkerServers
    HTTPSServer --> WorkerServers
    
    ExtendedExpect --> ToHaveResponse
    ToHaveResponse --> ParseResponse
    ParseResponse --> ParseSections
```

Sources: [tests/fixtures.ts:68-182]()

---

## Core Type Definitions

The fixture system defines three primary type interfaces:

| Type | Purpose | Scope |
|------|---------|-------|
| `TestOptions` | Configuration options passed via CLI or test config | Test |
| `TestFixtures` | Test-scoped fixtures available in each test | Test |
| `WorkerFixtures` | Worker-scoped fixtures shared across tests | Worker |

### TestOptions Interface

[tests/fixtures.ts:32-36]() defines CLI-configurable options:

```typescript
export type TestOptions = {
  mcpArgs: string[] | undefined;
  mcpBrowser: string | undefined;
  mcpMode: 'docker' | undefined;
};
```

### StartClient Function Type

[tests/fixtures.ts:43-51]() defines the factory function signature:

```typescript
export type StartClient = (options?: {
  clientName?: string,
  args?: string[],
  config?: Config,
  roots?: { name: string, uri: string }[],
  rootsResponseDelay?: number,
  extensionToken?: string,
  env?: Record<string, string>,
}) => Promise<{ client: Client, stderr: () => string }>;
```

### CDPServer Interface

[tests/fixtures.ts:38-41]() defines the CDP server fixture:

```typescript
type CDPServer = {
  endpoint: string;
  start: () => Promise<BrowserContext>;
};
```

Sources: [tests/fixtures.ts:32-66]()

---

## StartClient Factory Fixture

The `startClient` fixture [tests/fixtures.ts:77-119]() is the centerpiece of the test infrastructure. It provides a factory function for creating MCP clients with various configurations.

**StartClient Execution Flow**

```mermaid
graph TB
    TestInvoke["Test invokes startClient()"]
    
    BuildArgs["Build CLI args array"]
    
    WriteConfig["Write config.json to testInfo.outputPath()"]
    
    CreateClient["Create MCP Client (Client)"]
    
    SetupRoots["Setup ListRootsRequestSchema handler"]
    
    CreateTransportFn["createTransport(args, mcpMode)"]
    
    TransportDecision{"mcpMode === 'docker'?"}
    
    DockerTransport["StdioClientTransport (docker run)"]
    
    LocalTransport["StdioClientTransport (node cli.js)"]
    
    StderrCapture["Capture stderr stream"]
    
    Connect["client.connect(transport) + client.ping()"]
    
    Return["Return {client, stderr()}"]
    
    Cleanup["Cleanup (client.close)"]
    
    TestInvoke --> BuildArgs
    BuildArgs --> WriteConfig
    WriteConfig --> CreateClient
    CreateClient --> SetupRoots
    SetupRoots --> CreateTransportFn
    CreateTransportFn --> TransportDecision
    
    TransportDecision -->|Yes| DockerTransport
    TransportDecision -->|No| LocalTransport
    
    DockerTransport --> StderrCapture
    LocalTransport --> StderrCapture
    
    StderrCapture --> Connect
    Connect --> Return
    Return --> Cleanup
```

### Key Implementation Details

**Argument Construction** [tests/fixtures.ts:81-93]():
- Merges `mcpArgs`, `mcpBrowser`, `mcpHeadless` fixtures with per-call options.
- Writes `config.json` to the test output directory if a configuration object is provided [tests/fixtures.ts:90-91]().
- Uses relative path resolution for the config file path [tests/fixtures.ts:92]().

**Roots Handler** [tests/fixtures.ts:96-104]():
- Registers a `ListRootsRequestSchema` handler if `options.roots` is provided.
- Supports `rootsResponseDelay` to simulate network latency during workspace root discovery [tests/fixtures.ts:98-99]().

**stderr Capture** [tests/fixtures.ts:106-111]():
- Buffers all stderr output from the MCP server process.
- Conditionally logs to the parent process stderr if `PWMCP_DEBUG` is enabled [tests/fixtures.ts:108-109]().

**Client Lifecycle** [tests/fixtures.ts:78, 112, 118]():
- Tracks all created clients in an array.
- Ensures `client.ping()` succeeds after connection to verify server readiness [tests/fixtures.ts:114]().
- Automatically closes all clients after the test completes using `Promise.all` [tests/fixtures.ts:118]().

Sources: [tests/fixtures.ts:77-119]()

---

## Auto-Started Client Fixture

The `client` fixture [tests/fixtures.ts:72-75]() provides a pre-configured MCP client for tests that don't need custom setup:

```typescript
client: async ({ startClient }, use) => {
  const { client } = await startClient();
  await use(client);
},
```

Usage in tests [tests/fixtures.ts:72-75]() / [tests/fixtures.ts:77-119]():

```typescript
test('browser_navigate', async ({ client, server }) => {
  expect(await client.callTool({
    name: 'browser_navigate',
    arguments: { url: server.HELLO_WORLD },
  })).toHaveResponse({
    code: `await page.goto('${server.HELLO_WORLD}');`,
    snapshot: expect.stringContaining(`generic [active] [ref=e1]: Hello, world!`),
  });
});
```

Sources: [tests/fixtures.ts:72-75]()

---

## Test Server Fixtures

The fixture system provides HTTP and HTTPS test servers via the `TestServer` utility [tests/testserver/index.ts:27-168](), with automatic port allocation to prevent conflicts during parallel execution.

### TestServer Utility and Certificates

The `TestServer` class [tests/testserver/index.ts:27-168]() provides a programmatic way to control a test web server:
- **Routing**: `route(path, handler)` allows custom request handling [tests/testserver/index.ts:85-87]().
- **Content Helpers**: `setContent(path, content, mimeType)` simplifies serving static HTML/JS [tests/testserver/index.ts:89-94]().
- **HTTPS Support**: `TestServer.createHTTPS(port)` uses self-signed keys and certificates (`key.pem`, `cert.pem`, and `san.cnf`) loaded from the `tests/testserver/` directory [tests/testserver/index.ts:45-53](), [tests/testserver/key.pem:1-52](), [tests/testserver/cert.pem:1-29](), [tests/testserver/san.cnf:1-19]().
- **Reset**: `reset()` clears all routes and extra headers between tests, while providing default pages like `/hello-world` [tests/testserver/index.ts:119-137]().
- **Request Subscription**: `waitForRequest(path)` returns a promise that resolves when a specific path is accessed [tests/testserver/index.ts:104-117]().

### Worker-Scoped Server Setup

[tests/fixtures.ts:158-171]() creates long-lived servers per worker:

```typescript
_workerServers: [async ({ }, use, workerInfo) => {
  const port = 8907 + workerInfo.workerIndex * 4;
  const server = await TestServer.create(port);
  const httpsPort = port + 1;
  const httpsServer = await TestServer.createHTTPS(httpsPort);
  await use({ server, httpsServer });
  await Promise.all([server.stop(), httpsServer.stop()]);
}, { scope: 'worker' }],
```

**Port Allocation Strategy**:
- Base port: 8907
- Increment: `workerIndex * 4` [tests/fixtures.ts:159]().
- Reserves 4 ports per worker (HTTP, HTTPS, and two spares).

Sources: [tests/fixtures.ts:158-181](), [tests/testserver/index.ts:27-168](), [tests/testserver/key.pem:1-52](), [tests/testserver/cert.pem:1-29](), [tests/testserver/san.cnf:1-19]()

---

## Browser Context Fixtures

### WebSocket Endpoint Fixture

[tests/fixtures.ts:121-125]() provides a browser WebSocket endpoint for testing remote connections by launching a temporary `chromium.launchServer()`.

### CDP Server Fixture

[tests/fixtures.ts:127-148]() provides a CDP-enabled browser context:

```typescript
cdpServer: async ({ mcpBrowser }, use, testInfo) => {
  test.skip(!['chrome', 'msedge', 'chromium'].includes(mcpBrowser!), 'CDP is not supported for non-Chromium browsers');
  let browserContext: BrowserContext | undefined;
  const port = 3200 + test.info().parallelIndex;
  await use({
    endpoint: `http://localhost:${port}`,
    start: async () => {
      browserContext = await chromium.launchPersistentContext(testInfo.outputPath('cdp-user-data-dir'), {
        channel: mcpBrowser,
        headless: true,
        args: [`--remote-debugging-port=${port}`],
      });
      return browserContext;
    }
  });
  await browserContext?.close();
},
```

**Key Features**:
- **Lazy initialization**: The browser is only launched when `start()` is called [tests/fixtures.ts:134]().
- **Parallel isolation**: Uses `3200 + parallelIndex` for the debugging port [tests/fixtures.ts:131]().

Sources: [tests/fixtures.ts:121-148]()

---

## Transport Creation and Docker Support

The `createTransport()` function [tests/fixtures.ts:184-201]() abstracts the MCP client transport, supporting both local Node.js execution and Docker containers.

### Local vs. Docker Execution

| Mode | Command | Arguments |
|------|---------|-----------|
| **Local** | `node` | `[cli.js, ...args]` [tests/fixtures.ts:184-201]() |
| **Docker** | `docker` | `[run, --rm, -i, --network=host, -v, ..., playwright-mcp-dev:latest, ...args]` [tests/fixtures.ts:188-195]() |

### Environment Variables

When running locally or via transport helpers, environment variables are injected to configure test profiles and debugging flags [tests/fixtures.ts:105-111]().

Sources: [tests/fixtures.ts:105-111](), [tests/fixtures.ts:184-201]()

---

## Response Parsing Pipeline

Tests use a custom matcher `toHaveResponse` which leverages a parsing pipeline to structure the MCP tool output.

### Response Structure

The MCP server returns a text blob formatted with Markdown headers. The parsing pipeline splits this into discrete fields:

| Field | Description |
|-------|-------------|
| `result` | The content under `### Result` |
| `code` | The Playwright code snippet (stripped of markdown fences) |
| `tabs` | The list of open tabs |
| `pageState` | The accessibility tree snapshot and URL |
| `attachments` | Any additional content blocks (e.g., screenshots) |

### Implementation Detail

The parsing logic uses a regex split on `^### ` to identify boundaries and extract fields for test assertions [tests/fixtures.ts:68-182]().

Sources: [tests/fixtures.ts:68-182]()

---

# Page: Test Execution and CI Integration

# Test Execution and CI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [package.json](package.json)
- [playwright.config.ts](playwright.config.ts)
- [tests/cli.spec.ts](tests/cli.spec.ts)

</details>



## Purpose and Scope

This document explains how to run the `playwright-mcp` test suite locally and how the CI system executes tests across multiple platforms and modes. It details the interaction between the Playwright test runner, the MCP server, and containerized environments. For information about the test infrastructure itself (fixtures, helpers, and test organization), see the test infrastructure documentation.

The test execution system supports multiple execution modes: local Node.js processes and Docker containers. The CI system enforces quality gates through cross-platform testing, lint checks, and automated publishing workflows to NPM, Docker, and the MCP Registry.

---

## Local Test Execution

### Test Scripts

The project defines several npm scripts in `package.json` for running tests in different configurations.

| Script | Command | Purpose |
|--------|---------|---------|
| `test` | `playwright test` | Run all tests across configured projects. |
| `ctest` | `playwright test --project=chrome` | Run Chrome-specific tests only. |
| `ftest` | `playwright test --project=firefox` | Run Firefox-specific tests only. |
| `wtest` | `playwright test --project=webkit` | Run WebKit-specific tests only. |
| `dtest` | `MCP_IN_DOCKER=1 playwright test --project=chromium-docker` | Run tests against the Docker container image. |
| `lint` | `node update-readme.js` | Validate tool documentation is in sync with the codebase. |

**Sources**: [package.json:18-31]()

### Playwright Configuration

The `playwright.config.ts` file defines the project structure and conditional Docker support. It utilizes `TestOptions` to pass MCP-specific configuration to the fixtures [playwright.config.ts:17-38]().

```typescript
export default defineConfig<TestOptions>({
  testDir: './tests',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  workers: process.env.CI ? 2 : undefined,
  reporter: 'list',
  projects: [
    { name: 'chrome' },
    ...process.env.MCP_IN_DOCKER ? [{
      name: 'chromium-docker',
      grep: /browser_navigate|browser_click/,
      use: {
        mcpBrowser: 'chromium',
        mcpMode: 'docker' as const
      }
    }] : [],
  ],
});
```

The `chromium-docker` project is conditionally included based on the `MCP_IN_DOCKER` environment variable. It runs a filtered subset of tests (defined by `grep`) using a specialized `mcpMode` [playwright.config.ts:29-36]().

**Sources**: [playwright.config.ts:17-38]()

### Test Execution Modes

#### Local Node.js Mode
By default, the `startClient` fixture executes the MCP server as a local Node.js child process. The transport creation function spawns `cli.js` using `StdioClientTransport` from the MCP SDK. The fixture captures `stderr` output, which is buffered and accessible to tests via the `stderr()` callback.

#### Docker Container Mode
When `mcpMode` is set to `'docker'`, the transport creation wraps the MCP server execution inside a `docker run` command.

### Diagram: Docker Execution Data Flow

```mermaid
graph TD
    subgraph "Host_System"
        [PW_Runner]
        [Test_Results_Folder]
    end

    subgraph "Docker_Engine"
        subgraph "playwright-mcp-dev:latest"
            [MCP_Server_cli.js]
            [Container_Test_Results]
        end
    end

    [PW_Runner] -- "spawn docker run" --> [MCP_Server_cli.js]
    [Test_Results_Folder] -- "Volume Mount -v" --- [Container_Test_Results]
    [PW_Runner] -- "STDIN/STDOUT JSON-RPC" --- [MCP_Server_cli.js]
```

Key Docker integration features:
- **Volume Mounting**: The host's project output directory is mounted to `/app/test-results` in the container to persist logs and traces.
- **Networking**: The `--network=host` flag is used to allow the containerized browser to reach `TestServer` instances running on the host's loopback.
- **Cleanup**: The `--rm` flag ensures containers are removed after the test completes.

**Sources**: [package.json:24](), [playwright.config.ts:29-36]()

---

## CI Workflow Architecture

### CI Workflow (`ci.yml`)
The main CI workflow validates every push and pull request to the `main` branch across three operating systems [.github/workflows/ci.yml:1-8]().

### Diagram: CI Job Hierarchy

```mermaid
graph TB
    subgraph "GitHub_Actions_Runner"
        [Lint_Job]
        [Test_Matrix]
        [Docker_Test_Job]
    end

    [Lint_Job] -->|"npm run lint"| [Git_Diff_Check]
    [Test_Matrix] -->|"os: ubuntu, macos, windows"| [npm_test]
    
    subgraph "Docker_CI_Logic"
        [Build_Dev_Image]
        [Run_Chromium_Docker_Project]
        [Build_Dev_Image] --> [Run_Chromium_Docker_Project]
    end
    [Docker_Test_Job] --> [Docker_CI_Logic]
```

**Sources**: [.github/workflows/ci.yml:1-75]()

### Platform Test Matrix
The `test` job executes across `ubuntu-latest`, `macos-15`, and `windows-latest` [.github/workflows/ci.yml:28-29](). It performs a full environment setup including `npx playwright install --with-deps` to ensure all browser binaries and system dependencies are present on the runner [.github/workflows/ci.yml:37-40]().

### Docker CI Integration
The `test_mcp_docker` job builds a local development image using `docker/build-push-action` [.github/workflows/ci.yml:62-67](). It then runs the tests with `umask 0000` to prevent permission issues when the containerized process writes to the mounted `test-results` directory [.github/workflows/ci.yml:70-73]().

**Sources**: [.github/workflows/ci.yml:1-75]()

---

## Publishing Pipeline

The publish workflow handles Canary (daily), Stable NPM (on Release), and Docker (on Release) distributions.

### Diagram: Release Flow and Test Gates

```mermaid
graph LR
    [Trigger_Event] --> [Setup_Node_24]
    [Setup_Node_24] --> [Install_Playwright_Deps]
    [Install_Playwright_Deps] --> [npm_run_lint]
    [npm_run_lint] --> [npm_run_ctest]
    
    [npm_run_ctest] --> [Publish_NPM]
    [Publish_NPM] --> [Publish_MCP_Registry]
    
    [npm_run_ctest] --> [Build_Multi_Arch_Docker]
    [Build_Multi_Arch_Docker] --> [Push_to_ACR]
    [Push_to_ACR] --> [ORAS_Attach_EOL]
```

**Sources**: [package.json:19-21]()

### Key Publishing Steps
1.  **NPM Canary**: Daily builds generate a version string using the format `${version}-alpha-${date}` and publish with the `next` tag.
2.  **MCP Registry**: Uses the `mcp-publisher` tool to register the new version in the official Model Context Protocol registry using GitHub OIDC for authentication.
3.  **Docker (ACR)**: Builds multi-platform images (`linux/amd64`, `linux/arm64`) using QEMU and Buildx, pushing to the container registry.
4.  **Artifact Lifecycle**: Uses `oras` to attach an end-of-life (EOL) manifest to the Docker images, specifying lifecycle annotations.

**Sources**: [package.json:18-31]()

---

## Data Flow: Test Execution to Code Entities

This diagram bridges the gap between the test command and the internal classes/functions involved in execution.

### Diagram: Test Command to Code Entities

```mermaid
graph LR
    subgraph "CLI_Interface"
        [npm_test]
        [playwright_test_cmd]
    end

    subgraph "Fixture_Logic"
        [tests_fixtures_ts]
        [startClient_fixture]
        [createTransport_fn]
    end

    subgraph "Runtime_Entities"
        [StdioClientTransport]
        [ChildProcess_cli_js]
    end

    [npm_test] --> [playwright_test_cmd]
    [playwright_test_cmd] --> [tests_fixtures_ts]
    [tests_fixtures_ts] --> [startClient_fixture]
    [startClient_fixture] --> [createTransport_fn]
    [createTransport_fn] -- "instantiates" --> [StdioClientTransport]
    [StdioClientTransport] -- "spawns" --> [ChildProcess_cli_js]
```

**Sources**: [package.json:18-31](), [playwright.config.ts:1-38]()

### Summary of Environment Variables

| Variable | Usage | Source |
| :--- | :--- | :--- |
| `CI` | Disables parallelism (sets workers to 2) and forbids `.only` tests | [playwright.config.ts:24-25]() |
| `MCP_IN_DOCKER` | Enables `chromium-docker` project profile and sets `mcpMode: 'docker'` | [playwright.config.ts:29-35]() |
| `PWMCP_DEBUG` | If set, pipes MCP server `stderr` to host `process.stderr` and enables verbose logging | [package.json:18-31]() |
| `PWMCP_PROFILES_DIR_FOR_TEST` | Forces a specific directory for browser profiles during test execution | [package.json:18-31]() |

**Sources**: [playwright.config.ts:24-35](), [package.json:18-31]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src/README.md](src/README.md)

</details>



This page provides a high-level guide for contributors to the Playwright MCP project, covering the development workflow, build processes, release procedures, and repository conventions. For detailed information on each topic, please refer to the linked child pages.

## Build, Release, and CI/CD Pipelines

The Playwright MCP project leverages a sophisticated set of build, release, and continuous integration/continuous deployment (CI/CD) pipelines to manage dependencies, ensure code quality, and publish artifacts. The core of this process involves syncing with the upstream Playwright monorepo, running automated tests, and publishing to various registries.

The `roll.js` script is central to keeping the `@playwright/mcp` package synchronized with the `playwright-core` alpha from the Playwright monorepo [CLAUDE.md:3-4, 54-56](). This script updates the `playwright`, `playwright-core`, and `@playwright/test` dependencies, refreshes `config.d.ts`, and regenerates the `README.md` [CLAUDE.md:54-56]().

CI/CD workflows are defined in the `.github/workflows/` directory. These include `ci.yml` for linting and testing, `publish.yml` for canary and release npm publications, and `release.yml` for orchestrating the release process [CLAUDE.md:70-73](). Azure Pipelines are used for ESRP signing, and Docker images are built and published via `Dockerfile`, `utils/docker/build.sh`, `publish_docker.sh`, and `.azure-pipelines/publish-docker.yml`.

For details, see [Build, Release, and CI/CD Pipelines](#7.1).

## Documentation Maintenance

Maintaining accurate and up-to-date documentation is crucial for the Playwright MCP project. A key aspect of this is the automated generation of tool definitions within the `README.md` file.

The `update-readme.js` script is responsible for reading tool definitions directly from `playwright-core`'s `coreBundle` and regenerating relevant sections of the `README.md` [CLAUDE.md:5-6](). This ensures that the documented tools always reflect the current state of the codebase. A `lint` script and a `git-diff` check are in place to enforce this regeneration, failing CI if the `README.md` is not up-to-date after changes [CLAUDE.md:5-6]().

For details, see [Documentation Maintenance](#7.2).

## Project Structure and Conventions

Understanding the project's structure and adhering to its conventions is essential for effective contribution. The Playwright MCP repository acts as a thin wrapper around the core Playwright functionality, which resides in the main Playwright monorepo.

The repository layout is designed to be minimal, with `src/README.md` explicitly pointing to the Playwright monorepo's `packages/playwright-core/src/tools/mcp` directory as the source of truth for the core MCP implementation [src/README.md:1-3](). Key files like `CLAUDE.md` provide agent instructions and development guidelines [CLAUDE.md:1-75](), while `CONTRIBUTING.md` outlines general contribution policies, including licensing, `.gitignore`/`.npmignore` conventions, and the use of devcontainers [CONTRIBUTING.md:1-148](). Semantic commit messages are enforced, following the `label(scope): description` format [CLAUDE.md:23-24]().

For details, see [Project Structure and Conventions](#7.3).

## Issue Triage and Release Automation Skills

The Playwright MCP project utilizes automated tooling and AI-driven skills to streamline issue triage and release automation. These systems help maintainers manage the project efficiently and ensure timely releases.

Automated maintenance tooling is primarily driven by GitHub Actions workflows located in `.github/workflows/`. Specifically, `triage.yml` and `revision.yml` are used for issue and pull request management [CLAUDE.md:66-71](). The `setup-triage-runner` is a composite action that supports these workflows. Furthermore, Claude skills, defined in `.claude/skills/release.md` and `playwright-triage/SKILL.md`, are employed to automate tasks such as generating release notes and assisting with triage [CLAUDE.md:63-64, 72-73](). These bots respond to specific GitHub labels like `needs-triage`, `needs-revision`, `needs-roll`, and `needs-release` to trigger their respective actions [CLAUDE.md:66-73]().

For details, see [Issue Triage and Release Automation Skills](#7.4).

---

# Page: Build, Release, and CI/CD Pipelines

# Build, Release, and CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/publish-docker.yml](.azure-pipelines/publish-docker.yml)
- [.azure-pipelines/publish.yml](.azure-pipelines/publish.yml)
- [.claude/skills/release.md](.claude/skills/release.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/roll.yml](.github/workflows/roll.yml)
- [Dockerfile](Dockerfile)
- [roll.js](roll.js)
- [server.json](server.json)
- [utils/docker/build.sh](utils/docker/build.sh)
- [utils/docker/publish_docker.sh](utils/docker/publish_docker.sh)

</details>



This document covers the build system, continuous integration (CI), and continuous delivery (CD) pipelines for the Playwright MCP project. It explains how dependencies are rolled from the Playwright monorepo, how multi-platform Docker images are built, and how the project is distributed via NPM and the MCP Registry.

---

## Build System and Dependency Management

The project uses a specialized script to maintain synchronization with the core Playwright library, as the MCP server implementation resides within the `playwright-core` package.

### Dependency Rolling (`roll.js`)

The `roll.js` script is the primary mechanism for updating the Playwright MCP wrapper with new versions of Playwright.

Title: roll.js Workflow and Data Flow
```mermaid
graph TD
    subgraph "roll.js Workflow"
        [Start] --> [GetVer]
        [GetVer] --> [UpdatePkg]
        [UpdatePkg] --> [CopyCfg]
        [CopyCfg] --> [Finalize]
    end

    subgraph "File Operations"
        [UpdatePkg] -- "Update version in" --> [PkgJSON]
        [CopyCfg] -- "Read from playwright monorepo" --> [SrcCfg]
        [SrcCfg] -- "Replace 'playwright-core' with 'playwright'" --> [DstCfg]
    end

    [Start]["node roll.js [version]"]
    [GetVer]["Fetch 'playwright@next' version<br/>(if version not provided)"]
    [UpdatePkg]["updatePlaywrightVersion()"]
    [CopyCfg]["copyConfig()"]
    [Finalize]["npm run lint<br/>(calls update-readme.js)"]
    [PkgJSON]["package.json"]
    [SrcCfg]["../playwright/.../config.d.ts"]
    [DstCfg]["config.d.ts"]
```

Key functions in `roll.js`:
- `updatePlaywrightVersion(version)`: Updates the `dependencies` and `devDependencies` sections in `package.json` for `@playwright/test`, `playwright`, and `playwright-core` [roll.js:17-35]().
- `copyConfig()`: Synchronizes the configuration schema by copying `config.d.ts` from the local Playwright monorepo path and patching imports to use the public `playwright` package [roll.js:5-15]().
- `doRoll(version)`: Orchestrates the version update, config copy, and documentation regeneration [roll.js:37-42]().

The `roll.js` script is invoked by the `Roll Playwright` GitHub Actions workflow defined in `.github/workflows/roll.yml`. This workflow can be triggered manually or by applying the `needs-roll` label to an issue [roll.yml:7-11](). It first determines the Playwright version to roll to (defaulting to `playwright@next`) [roll.yml:55-57](), then runs `node roll.js` [roll.yml:124](), and subsequently uses the Copilot CLI to run tests and fix any breakage [roll.yml:130-141]().

**Sources**: [roll.js:1-49](), [.github/workflows/roll.yml:1-141]()

---

## Continuous Integration (CI)

The CI pipeline, defined in `.github/workflows/ci.yml`, ensures code quality and functional correctness across platforms.

### Test Matrix and Platform Support
The `test` job executes the suite across a matrix of operating systems to ensure cross-platform compatibility [ci.yml:25-29]().

| Job | OS / Environment | Tools / Commands |
|:---|:---|:---|
| **lint** | `ubuntu-latest` | `npm run lint` followed by `git diff --exit-code` to ensure README is up-to-date [ci.yml:10-22](). |
| **test** | `ubuntu-latest`, `macos-15`, `windows-latest` | `npx playwright install --with-deps`, `npm test` [ci.yml:24-44](). |
| **test_mcp_docker** | `ubuntu-latest` | Builds local image, runs tests with `MCP_IN_DOCKER: 1` using `chromium-docker` project [ci.yml:46-76](). |

**Sources**: [.github/workflows/ci.yml:1-75]()

---

## Continuous Delivery (CD)

The publishing pipeline in `.github/workflows/publish.yml` handles distribution to NPM and the MCP Registry. Docker image publishing is handled by a separate Azure Pipeline.

### Distribution Flow

Title: GitHub Actions Release Pipeline
```mermaid
graph TD
    subgraph "Triggers"
        WFD[workflow_dispatch]
        REL[release: published]
    end

    subgraph "NPM Publishing"
        CAN[publish-mcp-canary-npm]
        RELNPM[publish-mcp-release-npm]
    end

    subgraph "MCP Registry"
        RELREG[publish-mcp-release-registry]
    end

    WFD --> CAN
    REL --> RELNPM
    RELNPM --> RELREG
    WFD --> RELREG
```

### NPM Publishing
- **Canary**: Triggered by `workflow_dispatch`. It calculates a canary version `X.Y.Z-alpha-YYYY-MM-DD` [publish.yml:29-31]() and publishes to npm with the `next` tag [publish.yml:41]().
- **Stable**: Triggered by a `release` event. It publishes the package to npm without a specific tag, making it the `latest` [publish.yml:45-61](). Both canary and stable publishing jobs perform `npm ci`, `npx playwright install --with-deps`, `npm run lint`, and `npm run ctest` before publishing [publish.yml:36-39, publish.yml:56-59]().

### MCP Registry Publication
The `publish-mcp-release-registry` job uses the `mcp-publisher` tool to register the server in the official Model Context Protocol registry.
- **Trigger**: Runs on `release` events or `workflow_dispatch`, provided the npm publish job did not fail [publish.yml:63-70]().
- **Validation**: Ensures `server.json` version matches `package.json` for both the server and its packages [publish.yml:79-96]().
- **Tool Installation**: Downloads and extracts `mcp-publisher` [publish.yml:98-101]().
- **Authentication**: Authenticates with the MCP Registry using GitHub OIDC [publish.yml:103-104]().
- **Publication**: Publishes the server manifest using `./mcp-publisher publish` [publish.yml:106-107](). The `server.json` file defines the server's metadata, including its name, description, repository, version, and npm package details [server.json:1-20]().

**Sources**: [.github/workflows/publish.yml:1-107](), [server.json:1-20]()

---

## Docker Image Build and Publish

Docker images are built and published via an Azure Pipelines workflow defined in `.azure-pipelines/publish-docker.yml`.

### Dockerfile Structure
The `Dockerfile` uses a multi-stage build process:
- **`base` stage**: Installs `node_modules` (excluding dev dependencies), Playwright system dependencies using `npx playwright-core install-deps chromium`, and `tini` (a tiny but valid `init` for containers) [Dockerfile:12-33](). It uses build arguments for `PLAYWRIGHT_BROWSERS_PATH`, `ACR_CACHE_PREFIX`, and `DEBIAN_MIRROR_HOST` [Dockerfile:1-5]().
- **`builder` stage**: Installs all `node_modules` (including dev dependencies) for development purposes [Dockerfile:38-44]().
- **`browser` stage**: Downloads Playwright browsers (`chromium`) [Dockerfile:55-57]().
- **`runtime` stage**: The final image, based on `base`, copies the downloaded browsers and application files, sets the `NODE_ENV` to `production`, and defines the `ENTRYPOINT` to run `cli.js` with `tini` [Dockerfile:62-80]().

### Docker Build Script (`utils/docker/build.sh`)
The `build.sh` script orchestrates the Docker build process:
- **Platform Selection**: Supports `--arm64` and `--amd64` platforms [utils/docker/build.sh:26-33]().
- **BuildKit Secrets**: Passes an `.npmrc` file as a BuildKit secret (`--secret id=npmrc,src=${NPMRC_SECRET}`) to allow `npm ci` inside the image to authenticate with private registries without embedding credentials in the image layers [utils/docker/build.sh:35-40]().
- **Debian Mirror**: Allows specifying a `DEBIAN_MIRROR_HOST` for `apt` [utils/docker/build.sh:42-46]().
- **Retry Logic**: Includes retry logic for `arm64` builds due to intermittent `ldconfig` segfaults under QEMU emulation [utils/docker/build.sh:56-74]().

### Docker Publish Script (`utils/docker/publish_docker.sh`)
The `publish_docker.sh` script handles tagging and pushing Docker images:
- **Release Channels**: Supports `stable` and `canary` channels [utils/docker/publish_docker.sh:11-16]().
- **Tagging**: Generates appropriate tags based on the release channel and MCP version. For `stable`, it uses `vX.Y.Z` and `latest`. For `canary`, it uses `vX.Y.Z-canary-YYYYMMDDHHMMSS` [utils/docker/publish_docker.sh:24-30]().
- **Multi-Architecture**: Builds and pushes images for `arm64` and `amd64` architectures using `build.sh` [utils/docker/publish_docker.sh:65-79]().
- **Manifest Creation**: Creates and pushes Docker manifests to combine multi-architecture images under a single tag [utils/docker/publish_docker.sh:81-95]().
- **EOL Manifest**: Attaches an End-of-Life (EOL) manifest using `oras` to the published images [utils/docker/publish_docker.sh:41-48]().

### Azure Pipelines Docker Publishing (`.azure-pipelines/publish-docker.yml`)
This pipeline publishes the Docker image to ACR (mirrored to `mcr.microsoft.com/playwright/mcp`).
- **Trigger**: Triggered by `v*` release tags or manually via `workflow_dispatch` [publish-docker.yml:4-10]().
- **Release Channel Parameter**: Allows specifying `stable` or `canary` [publish-docker.yml:13-20]().
- **Docker Setup**: Relocates Docker's data-root to `/mnt/docker` to accommodate large image layers [publish-docker.yml:74-82]().
- **ACR Login**: Logs into Azure Container Registry (ACR) using Azure CLI and OIDC [publish-docker.yml:100-106]().
- **QEMU Registration**: Registers QEMU for `arm64` cross-builds [publish-docker.yml:108-113]().
- **Build & Publish**: Executes `utils/docker/publish_docker.sh` with the specified release channel, passing environment variables like `ACR_CACHE_PREFIX`, `DEBIAN_MIRROR_HOST`, and `NPMRC_SECRET` [publish-docker.yml:115-125]().

**Sources**: [Dockerfile:1-80](), [utils/docker/build.sh:1-74](), [utils/docker/publish_docker.sh:1-104](), [.azure-pipelines/publish-docker.yml:1-125]()

---

## Release Preparation and Release Notes

Release management involves a specific process to track changes across both this repository and the upstream Playwright monorepo, orchestrated by the `Prepare release` GitHub Actions workflow (`.github/workflows/release.yml`).

### The "Marking" Process
A release is defined by a `chore: mark v0.0.<next>` commit [release.md:8-9](). The `release.yml` workflow automates several steps:
1. **Version Discovery**: The `start` job determines the next patch version or uses a provided version [release.yml:28-54]().
2. **Release Notes Generation**: The `notes` job uses the Copilot CLI to write release notes by following steps 3 to 5 of `.claude/skills/release.md` [release.yml:68-124](). This involves:
    - **Upstream Tracking**: Because MCP source lives in `packages/playwright-core/src/tools/` upstream, release notes are generated by comparing the `gitHead` of the previous and current Playwright alpha builds [release.md:24-39]().
    - **Commit Window**: The reliable boundary for changes is determined using `npm view playwright-core@<version> gitHead` [release.md:35-36]().
    - **Change Collection**: Collects changes from both the upstream Playwright repository and the `playwright-mcp` repository, filtering for user-visible features and fixes [release.md:41-57]().
    - **Release Notes Formatting**: Formats the notes into "Highlights", "Fixes", and "Upgrading" sections [release.md:59-78]().
3. **Pull Request Creation**: The `publish` job bumps the version in `package.json`, `package-lock.json`, and `server.json`, commits the changes, and opens a pull request with the generated release notes as its body [release.yml:126-225]().

**Sources**: [.claude/skills/release.md:1-108](), [.github/workflows/release.yml:1-224]()

---

## Azure Pipelines (Official Publishing)

For official Microsoft ESRP (Electronic Software Release Service) signing and publishing, the project includes `.azure-pipelines/publish.yml`.

- **Trigger**: This pipeline is manually triggered only, as regular publishing is handled by GitHub Actions [publish.yml:3]().
- **ESRP Release**: Publishes packages via the `EsrpRelease@11` task [publish.yml:126-145]().
- **Security**: Utilizes Managed Identity and Azure Key Vault (`playwright-esrp-pme`) for signing credentials [publish.yml:129-131]().
- **Branch Protection**: Ensures publishing only occurs from `main` or `v*` release tags [publish.yml:43-51]().
- **Version and Dist-tag**: Dynamically sets the npm version (for `main` branch) and `dist-tag` (`latest` for release tags, `next` for `main`) [publish.yml:78-97]().

**Sources**: [.azure-pipelines/publish.yml:1-144]()

---

# Page: Documentation Maintenance

# Documentation Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [cli.js](cli.js)
- [playwright.config.ts](playwright.config.ts)
- [tests/click.spec.ts](tests/click.spec.ts)
- [update-readme.js](update-readme.js)

</details>



This document describes the automated documentation generation system used to keep the `README.md` file synchronized with the codebase. The system ensures that tool descriptions, parameters, and CLI options remain accurate as the implementation evolves by reading definitions directly from the compiled `playwright-core` bundle.

## Overview of Automated Documentation

The documentation maintenance system uses `update-readme.js` to automatically generate specific sections of `README.md` from the source code. This ensures that:

1.  **Tool documentation** is derived directly from tool schemas defined in the Playwright codebase via the `coreBundle` [update-readme.js:23]().
2.  **CLI options** are extracted by executing the CLI with the `--help` flag and mapping them to environment variables [update-readme.js:161-195]().
3.  **Documentation stays synchronized** with code changes, specifically during the Playwright "rolling" process.

The system operates on the principle of **marker-based section replacement**, where designated sections in the README are enclosed by HTML comment markers that identify content to be regenerated.

**Sources**: [update-readme.js:1-210]()

## Architecture of the Documentation System

The following diagram illustrates how the documentation script bridges the gap between the internal code structures and the user-facing documentation.

### Documentation Generation Pipeline
```mermaid
graph TB
    subgraph "Code Entity Space"
        CoreBundle["playwright-core/lib/coreBundle"]
        BrowserTools["tools.browserTools<br/>(Array of Tool objects)"]
        CLIScript["cli.js"]
        HelpOutput["--help stdout"]
    end
    
    subgraph "Generation Logic (update-readme.js)"
        UpdateTools["updateTools()"]
        UpdateOptions["updateOptions()"]
        FormatTool["formatToolForReadme()"]
        OptionEnv["optionEnvName()"]
        UpdateSection["updateSection()"]
    end
    
    subgraph "Natural Language Space (README.md)"
        ToolsSection["Tools Section<br/>(Markdown details/summary)"]
        OptionsTable["Options Table<br/>(Markdown Table)"]
        EnvVarRef["Environment Variable Reference"]
    end
    
    CoreBundle --> BrowserTools
    BrowserTools --> UpdateTools
    UpdateTools --> FormatTool
    FormatTool --> UpdateSection
    
    CLIScript --> HelpOutput
    HelpOutput --> UpdateOptions
    UpdateOptions --> OptionEnv
    UpdateOptions --> UpdateSection
    
    UpdateSection --> ToolsSection
    UpdateSection --> OptionsTable
    OptionEnv --> EnvVarRef
```
**Sources**: [update-readme.js:23](), [update-readme.js:124-141](), [update-readme.js:159-195]()

## Tool Documentation Generation

### Tool Schema Processing

The tool documentation is generated from schema definitions loaded at runtime. The script imports the `tools` object from `playwright-core/lib/coreBundle` [update-readme.js:23]().

**Capability-based Organization**: Tools are organized into categories defined in the `capabilities` mapping [update-readme.js:25-38](). The script validates that every tool in `browserTools` has a known capability, throwing an error if an unknown one is encountered [update-readme.js:41-43]().

| Capability | Display Title | Logic |
|------------|--------------|-------|
| `core` | Core automation | Base capability |
| `vision` | Coordinate-based | Opt-in via `--caps=vision` |
| `pdf` | PDF generation | Opt-in via `--caps=pdf` |
| `network` | Network | Opt-in via `--caps=network` |
| `storage` | Storage | Opt-in via `--caps=storage` |

Tools are grouped by capability and sorted alphabetically by their schema name [update-readme.js:46-54]().

**Sources**: [update-readme.js:23-54]()

### Formatting Tool Documentation

The `formatToolForReadme()` function transforms a tool's Zod-based schema into Markdown [update-readme.js:69-96]().

1.  **Input Schema Conversion**: It converts the tool's internal schema to a JSON schema using `tool.inputSchema.toJSONSchema()` [update-readme.js:77]().
2.  **Parameter Extraction**: It iterates through `inputSchema.properties`, identifying required vs. optional fields [update-readme.js:78-89]().
3.  **Read-only Status**: It explicitly states if a tool is `readOnly` based on the `tool.type` [update-readme.js:93]().

**Sources**: [update-readme.js:69-96]()

## CLI Options and Environment Variables

The system generates a Markdown table for CLI options, including their corresponding environment variable names [update-readme.js:187-194]().

### Option Mapping Logic
The `optionEnvName(prefix)` function converts CLI flags into standard `PLAYWRIGHT_MCP_*` environment variables [update-readme.js:147-153]().

| CLI Prefix | Environment Variable |
|------------|----------------------|
| `secrets` | `PLAYWRIGHT_MCP_SECRETS_FILE` |
| `cdp-header`| `PLAYWRIGHT_MCP_CDP_HEADERS` |
| `browser` | `PLAYWRIGHT_MCP_BROWSER` |

The `updateOptions()` function executes `node cli.js --help`, parses the output, and constructs a table where each row contains the flag, description, and the calculated environment variable [update-readme.js:161-194]().

**Sources**: [update-readme.js:147-153](), [update-readme.js:159-195]()

## Marker-Based Replacement System

The script uses HTML comment markers to identify where to inject generated content within `README.md`.

### Replacement Logic Flow
```mermaid
graph LR
    subgraph "Markers in README.md"
        StartMark["<!--- Tools generated by update-readme.js -->"]
        EndMark["<!--- End of tools generated section -->"]
    end

    subgraph "updateSection() Logic"
        Slice1["content.slice(0, start)"]
        Inject["generatedLines"]
        Slice2["content.slice(end)"]
    end

    StartMark --> Slice1
    EndMark --> Slice2
    Slice1 --> Final["Final README.md"]
    Inject --> Final
    Slice2 --> Final
```
**Sources**: [update-readme.js:105-118](), [update-readme.js:138-140]()

## Maintenance Procedures

### Adding New Tools or Capabilities
1.  **Implement the tool** in the upstream Playwright repository (`packages/playwright-core/src/tools/mcp`).
2.  **Update the capabilities map** in `update-readme.js` if a new capability is introduced [update-readme.js:25-38]().
3.  **Run the update script**: `node update-readme.js`.
4.  **Verify** the new tool appears in `README.md` under the correct `<details>` summary [update-readme.js:130-134]().

### Enforcing Documentation Regeneration

The CI pipeline includes a `lint` job that ensures `README.md` is up-to-date with the generated content [ci.yml:10-23]().
1.  The `lint` job first runs `npm run lint` [ci.yml:20](). This command typically includes the execution of `update-readme.js`.
2.  After linting, `git diff --exit-code` is executed [ci.yml:22](). If `update-readme.js` made any changes to `README.md` that were not committed, this command will exit with a non-zero code, causing the CI job to fail. This mechanism enforces that `README.md` is always regenerated and committed when relevant code changes occur.

**Sources**: [update-readme.js:25-38](), [ci.yml:10-23]()

---

# Page: Project Structure and Conventions

# Project Structure and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [index.d.ts](index.d.ts)
- [src/README.md](src/README.md)

</details>



This page documents the physical organization of the `playwright-mcp` repository, its relationship to the upstream Playwright monorepo, and how the distribution package is structured. It also covers development conventions, licensing, and the devcontainer setup.

## Repository Organization and Upstream Relationship

The `playwright-mcp` repository serves as the distribution vehicle for Playwright's Model Context Protocol (MCP) implementation. However, the core logic is developed and maintained within the main [Playwright monorepo](https://github.com/microsoft/playwright).

### Upstream Mapping
The relationship between the distribution repository and the source of truth is defined by the following mapping:

| Component | Source Path (microsoft/playwright) | Distribution Path (microsoft/playwright-mcp) |
| :--- | :--- | :--- |
| **MCP Server Logic** | `packages/playwright-core/src/tools/mcp/` | `playwright-core` (dependency) |
| **Browser Backend** | `packages/playwright-core/src/tools/backend/` | `playwright-core` (dependency) |
| **Core Tools** | `packages/playwright-core/src/tools/` | `playwright-core` (dependency) |
| **MCP Tests** | `tests/mcp/` | `tests/` (mirrored/local) |

Sources: [CONTRIBUTING.md:20-22](), [CONTRIBUTING.md:39-42](), [CONTRIBUTING.md:62-67](), [src/README.md:1-3]()

### Data Flow Diagram
The following diagram illustrates how source code from the monorepo flows through build artifacts into the `playwright-mcp` distribution.

```mermaid
graph TD
    subgraph Upstream["Playwright Monorepo (microsoft/playwright)"]
        CoreSource["packages/playwright-core/src/tools/mcp/"]
        BackendSource["packages/playwright-core/src/tools/backend/"]
        MonorepoTests["tests/mcp/"]
        CoreBundle["coreBundle (Rollup Output)"]
    end

    subgraph DistRepo["Distribution Repo (microsoft/playwright-mcp)"]
        Wrapper["index.js / cli.js"]
        ConfigDTS["config.d.ts"]
        DistTests["tests/"]
        RollScript["roll.js"]
    end

    CoreSource --> CoreBundle
    CoreBundle -->|"Imported via playwright-core dependency"| Wrapper
    MonorepoTests -.->|"Reference for"| DistTests
    RollScript -->|"Synchronizes"| ConfigDTS
    RollScript -->|"Updates version in"| PkgJson["package.json"]
```

Sources: [CLAUDE.md:3-4](), [CLAUDE.md:55-56](), [index.d.ts:18-19](), [src/README.md:1-3]()

## Package Structure

The `@playwright/mcp` package is a thin wrapper. It does not contain the primary logic for tool execution or MCP protocol handling; instead, it delegates these responsibilities to the `playwright-core` library's `coreBundle`.

### File Layout

```mermaid
graph TB
    subgraph Root["/ (Repository Root)"]
        subgraph EntryPoints["Entry Points"]
            IndexJS["index.js (Library Entry)"]
            CliJS["cli.js (Binary Entry)"]
        end
        
        subgraph Types["Type Definitions"]
            ConfigDTS["config.d.ts (Config Schema)"]
        end

        subgraph Tooling["Internal Tooling"]
            RollJS["roll.js (Dependency Updater)"]
            UpdateReadme["update-readme.js (Docs Generator)"]
        end

        subgraph Tests["Test Suite"]
            TestSpecs["tests/*.spec.ts"]
        end

        PkgJson["package.json"]
        Docker["Dockerfile"]
        GitIgnore[".gitignore"]
        NpmIgnore[".npmignore"]
        License["LICENSE"]
        Contributing["CONTRIBUTING.md"]
        ClaudeMD["CLAUDE.md"]
        DevContainer[".devcontainer/devcontainer.json"]
        SrcReadme["src/README.md"]
    end

    IndexJS -->|"Exports createConnection from"| CoreBundle["playwright-core/lib/coreBundle"]
    CliJS -->|"Delegates to"| CoreBundle
    RollJS -->|"Updates"| PkgJson
    RollJS -->|"Refreshes"| ConfigDTS
    UpdateReadme -->|"Generates tool list in"| ReadmeMD["README.md"]
    SrcReadme -->|"Points to"| Contributing
```

Sources: [CLAUDE.md:3-6](), [index.d.ts:21](), [src/README.md:1-3]()

### Delegation Mechanism

The package implements delegation at both the programmatic and CLI levels:

1.  **Programmatic API**: `index.d.ts` declares `createConnection` [index.d.ts:21](), which is implemented by delegating to `playwright-core`'s `coreBundle`.
2.  **CLI Interface**: The `playwright-mcp` binary points to `cli.js` [CLAUDE.md:4](), which runs the server from `playwright-core`.

Sources: [CLAUDE.md:3-4](), [index.d.ts:21]()

## Key Files and Their Roles

| File | Role | Technical Detail |
| :--- | :--- | :--- |
| `index.d.ts` | Library Entry | Declares the `createConnection` function, which is the primary programmatic entry point for the MCP server [index.d.ts:21](). |
| `cli.js` | CLI Entry | The executable script for running the MCP server via command line. It runs the server from the `playwright-core` dependency [CLAUDE.md:4](). |
| `config.d.ts` | Config Schema | The TypeScript definition for the MCP configuration. This is a copy of the upstream file and is refreshed by `npm run lint` [CLAUDE.md:5](). |
| `roll.js` | Synchronization | Automates the process of bumping `playwright` versions, refreshing `config.d.ts`, and regenerating the `README.md` [CLAUDE.md:55-56](). |
| `update-readme.js` | Documentation | Regenerates tool documentation by inspecting the `coreBundle` tools. This is part of the `npm run lint` process [CLAUDE.md:5](). |
| `src/README.md` | Upstream Pointer | A small README file that explicitly points to the Playwright monorepo as the source of truth for the MCP code [src/README.md:1-3](). |
| `CLAUDE.md` | Agent Instructions | Provides instructions for AI agents (like Claude) on how to build, test, commit, roll Playwright, and prepare releases. It also details the bot workflows [CLAUDE.md:1-75](). |
| `CONTRIBUTING.md` | Contribution Guide | Outlines the guidelines for contributing to the project, including issue submission policy, commit conventions, testing, and CLA requirements [CONTRIBUTING.md:1-148](). It explicitly states that the core of Playwright MCP was moved to the Playwright monorepo [CONTRIBUTING.md:20-22](). |
| `LICENSE` | Licensing Information | Specifies the Apache License, Version 2.0, under which the project is distributed [LICENSE:1-201](). |
| `.gitignore` | Version Control Exclusions | Defines files and directories that Git should ignore, such as `node_modules/`, `test-results/`, and `sessions/` [.gitignore:1-8](). |
| `.npmignore` | NPM Package Exclusions | Controls which files are included when the package is published to npm. It ensures only necessary files like `README.md`, `LICENSE`, `cli.js`, `index.*`, and `config.d.ts` are published. |
| `.devcontainer/devcontainer.json` | Development Container Setup | Configures the development environment for Visual Studio Code Dev Containers, specifying the base image, privileged mode, features, and port forwarding [.devcontainer/devcontainer.json:1-21](). |

Sources: [CLAUDE.md:1-75](), [CONTRIBUTING.md:1-148](), [LICENSE:1-201](), [.gitignore:1-8](), [index.d.ts:21](), [src/README.md:1-3](), [.devcontainer/devcontainer.json:1-21]()

## Development Conventions

### Commit Convention
The project adheres to [Semantic Commit Messages](https://www.conventionalcommits.org/en/v1.0.0/) format: `label(scope): description` [CLAUDE.md:24](), [CONTRIBUTING.md:87-90]().

*   **Labels**: `fix`, `feat`, `chore`, `docs`, `test`, `devops` [CLAUDE.md:26](), [CONTRIBUTING.md:97-104]().
*   **Scope**: Optional, lowercase, in parentheses [CONTRIBUTING.md:104]().
*   **Title**: Brief summary of changes [CONTRIBUTING.md:105]().
*   **Description**: Optional, new-line separated from title, in present tense [CONTRIBUTING.md:106]().
*   **Footer**: Optional, new-line separated from description, contains "fixes" / "references" to GitHub issues [CONTRIBUTING.md:107]().

Example:
```
feat(trace viewer): network panel filtering

This patch adds a filtering toolbar to the network panel.
<link to a screenshot>

Fixes #123, references #234.
```
Sources: [CLAUDE.md:24-26](), [CONTRIBUTING.md:87-118]()

### Branch Naming
For issue fixes, the branch naming convention is `fix-<issue-number>` [CLAUDE.md:52]().

Sources: [CLAUDE.md:52]()

### Code Style and Linting
Coding style is defined in the Playwright monorepo's `eslint.config.mjs` [CONTRIBUTING.md:50](). The `npm run lint` command regenerates `README.md` and ensures CI fails if any files are changed by linting [CLAUDE.md:10]().

Sources: [CLAUDE.md:10](), [CONTRIBUTING.md:50]()

## Devcontainer Setup

The repository includes a `.devcontainer/devcontainer.json` file to provide a consistent development environment using Visual Studio Code Dev Containers [.devcontainer/devcontainer.json:1-21]().

### Devcontainer Configuration
```json
{
  "$schema": "https://raw.githubusercontent.com/devcontainers/spec/main/schemas/devContainer.schema.json",
  "name": "Playwright",
  "image": "mcr.microsoft.com/playwright:v1.61.0-noble",
  "privileged": true,
  "init": true,
  "remoteUser": "pwuser",
  "features": {
    "ghcr.io/devcontainers/features/desktop-lite:1": {},
    "ghcr.io/devcontainers/features/github-cli:1": {},
    "ghcr.io/devcontainers/features/docker-outside-of-docker:1": {}
  },
  "forwardPorts": [
    6080
  ],
  "portsAttributes": {
    "6080": {
      "label": "noVNC"
    }
  }
}
```
The configuration specifies:
*   **`name`**: "Playwright"
*   **`image`**: `mcr.microsoft.com/playwright:v1.61.0-noble` as the base Docker image, ensuring all Playwright dependencies are pre-installed.
*   **`privileged`**: `true` and **`init`**: `true` for full system capabilities within the container.
*   **`remoteUser`**: `pwuser` for consistent user context.
*   **`features`**: Includes `desktop-lite` for GUI applications, `github-cli` for GitHub integration, and `docker-outside-of-docker` for Docker-in-Docker capabilities.
*   **`forwardPorts`**: Forwards port `6080`, labeled "noVNC", likely for remote desktop access to the container's GUI.

Sources: [.devcontainer/devcontainer.json:1-21]()

---

# Page: Issue Triage and Release Automation Skills

# Issue Triage and Release Automation Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/playwright-triage/SKILL.md](.claude/skills/playwright-triage/SKILL.md)
- [.claude/skills/release.md](.claude/skills/release.md)
- [.github/actions/setup-triage-runner/action.yml](.github/actions/setup-triage-runner/action.yml)
- [.github/workflows/revision.yml](.github/workflows/revision.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [server.json](server.json)

</details>



This page details the automated maintenance tooling used in the Playwright MCP project, focusing on the GitHub Actions workflows `triage.yml` and `revision.yml`, the `setup-triage-runner` composite action, and the Claude skills (`.claude/skills/release.md`, `playwright-triage/SKILL.md`) that automate release notes generation and issue triage. These tools streamline the development process by leveraging AI agents to assist with repetitive and complex tasks, ensuring consistency and efficiency.

## Release Automation with Claude

The release process for Playwright MCP is partially automated using a Claude skill defined in `.claude/skills/release.md` [server.json:1-20](). This skill guides the process of rolling Playwright, bumping the version, and generating release notes.

### Release Process Overview

The release automation skill outlines a multi-step process for preparing a new release:

1.  **Roll Playwright**: This involves updating the `playwright` and `playwright-core` dependencies to their latest versions. This step is performed by running `node roll.js` [CLAUDE.md:12-13]() and creating a pull request.
2.  **Bump the Version**: The version number is updated in `package.json`, `package-lock.json`, and `server.json` [CLAUDE.md:18-20]().
3.  **Find the Exact Commit Window**: The skill emphasizes using `gitHead` from published alpha builds to accurately determine the commit range for changes, avoiding issues with date-based windows [CLAUDE.md:25-39]().
4.  **Collect Changes**: Changes are collected from both the `playwright-mcp` repository and the upstream `microsoft/playwright` repository. This involves `git log` commands targeting specific paths and commit ranges [CLAUDE.md:42-52](). The skill provides guidance on filtering relevant commits, focusing on user-visible changes and excluding internal or test-only modifications [CLAUDE.md:54-58]().
5.  **Write Release Notes**: The release notes are structured into "Highlights," "Fixes," and "Upgrading" sections, following a specific markdown format [CLAUDE.md:59-75](). The skill provides detailed instructions on how to phrase bullet points, link PRs, and ensure accuracy by describing what actually landed in the code rather than just PR descriptions [CLAUDE.md:75]().
6.  **Commit and Open PR**: The final step involves committing the version bump and release notes, then opening a pull request where the PR body *is* the release notes [CLAUDE.md:75]().

### Release Notes Structure

The release notes follow a specific structure to ensure clarity and consistency:

```markdown
## ✨ Highlights

- **<emoji> Short headline** ([microsoft/playwright#<issue>](https://github.com/microsoft/playwright/issues/<issue>)) — <what the user could not do before>. <What is new: the tool with its parameters, or `--option` (config `key`, env `PLAYWRIGHT_MCP_KEY`)>. ([microsoft/playwright#<pr>](https://github.com/microsoft/playwright/pull/<pr>))

## 🐛 Fixes

- `<commit subject>` — <user-visible effect, naming the tool> ([microsoft/playwright#<issue>](https://github.com/microsoft/playwright/issues/<issue>)). ([microsoft/playwright#<pr>](https://github.com/microsoft/playwright/pull/<pr>))

## 📦 Upgrading

Configs that use `@playwright/mcp@latest` pick this release up on the next client restart. To pin it:

```bash
npx @playwright/mcp@0.0.<next>
```
```
Sources: [.claude/skills/release.md:60-78]()

### Diagram: Release Automation Flow
```mermaid
graph TD
    A[Start Release Process] --> B{Roll Playwright};
    B --> C{Run `node roll.js`};
    C --> D{Create `chore: roll Playwright` PR};
    D -- Merge to `main` --> E{Bump Version};
    E --> F{Update `package.json`, `package-lock.json`, `server.json`};
    F --> G{Find Commit Window (using `gitHead`)};
    G --> H{Collect Changes (from `playwright-mcp` and `microsoft/playwright`)};
    H --> I{Filter and Verify Changes};
    I --> J{Write `release-notes.md`};
    J --> K{Commit Version Bump and Release Notes};
    K --> L{Open PR with Release Notes as Body};
    L --> M[Release Complete];

    subgraph "Claude Skill: release.md"
        B --- G;
        H --- J;
    end
```
Sources: [.claude/skills/release.md:10-101]()

## Issue Triage Automation

The `playwright-mcp` repository uses GitHub Actions workflows `triage.yml` and `revision.yml` to automate issue triage and PR revision, leveraging AI agents.

### `triage.yml` Workflow

The `triage.yml` workflow [triage.yml:1-236]() is triggered by applying labels like `needs-triage`, `needs-triage-mac`, or `needs-triage-win` to an issue, or manually via `workflow_dispatch` [triage.yml:11-36](). Its primary purpose is to have a Copilot agent triage and potentially fix issues.

#### Workflow Trigger and Permissions

*   **Trigger**: `issues` event with `labeled` type, specifically for `needs-triage` labels, or `workflow_dispatch` [triage.yml:11-14]().
*   **Permissions**: `issues:write` for the `start` job to post run links [triage.yml:49](), and `copilot-requests:write` for the `triage` job to interact with the Copilot CLI [triage.yml:87]().

#### Jobs

1.  **`start` Job**:
    *   **Purpose**: Posts a comment on the issue indicating that the triage process has started, including a link to the GitHub Actions run [triage.yml:40-66]().
    *   **Conditions**: Runs only if the repository is `microsoft/playwright-mcp` and an issue is specified (either via label or `workflow_dispatch` input) [triage.yml:42-45]().
    *   **Outputs**: `comment` (the ID of the posted comment) [triage.yml:52]().

2.  **`triage` Job**:
    *   **Purpose**: Executes the Copilot agent to triage the issue or perform a specified task.
    *   **Conditions**: Similar to the `start` job, ensuring it runs for relevant triage triggers [triage.yml:68-72]().
    *   **Runner**: Uses specific self-hosted runners based on the platform specified (Linux, macOS, Windows) [triage.yml:73-74]().
    *   **Steps**:
        *   **Checkout**: Checks out the `main` branch of `playwright-mcp` [triage.yml:95-98]().
        *   **Record Base and Directories**: Determines the current commit SHA and sets up environment variables for output, scratch, and repository directories [triage.yml:99-111]().
        *   **Set up the Runner**: Uses the `setup-triage-runner` composite action to prepare the environment [triage.yml:112-115]().
        *   **Record Upstream Base**: Records the `gitHead` of the `microsoft/playwright` clone [triage.yml:116-118]().
        *   **Write the Prompt**: Constructs the prompt for the Copilot agent, including links to the issue and any specific task [triage.yml:119-133]().
        *   **Triage with Copilot CLI**: Runs the Copilot agent using the `microsoft/playwright/.github/actions/run-agent@main` action, providing the prompt and output directories [triage.yml:134-143](). The agent's output, including calls to make on GitHub, is stored in `calls.json` [triage.yml:140]().
        *   **Check Upstream Fix**: Checks for fixes in the `microsoft/playwright` repository [triage.yml:144-147]().

### `revision.yml` Workflow

The `revision.yml` workflow [revision.yml:1-139]() is designed to address maintainers' review comments on draft pull requests opened by the triage workflow. It's triggered by applying `needs-revision` labels to a pull request.

#### Workflow Trigger and Permissions

*   **Trigger**: `pull_request_target` event with `labeled` type, specifically for `needs-revision` labels [revision.yml:11-14](). `pull_request_target` ensures the workflow runs from the `main` branch of the repository, providing a secure context [revision.yml:12]().
*   **Permissions**: `issues:read` and `pull-requests:write` for the `prepare` job [revision.yml:29-30](), and `copilot-requests:write` for the `revise` job [revision.yml:72]().

#### Jobs

1.  **`prepare` Job**:
    *   **Purpose**: Collects the pull request details and maintainers' review comments.
    *   **Conditions**: Runs if the repository is `microsoft/playwright-mcp`, a `needs-revision` label is applied, the PR is open, and the PR author is `microsoft-playwright-automation[bot]` [revision.yml:21-26](). This ensures only PRs opened by the automation bot are processed.
    *   **Steps**:
        *   **Collect PR and Comments**: Uses `microsoft/playwright/.github/actions/collect-review@main` to gather PR information and comments [revision.yml:41-44]().
        *   **Post Run Link**: Comments on the PR with a link to the current workflow run [revision.yml:45-54]().
    *   **Outputs**: `head`, `base`, `branch`, and `platform` information for the PR [revision.yml:34-37]().

2.  **`revise` Job**:
    *   **Purpose**: Executes the Copilot agent to revise the PR based on collected comments.
    *   **Dependencies**: Depends on the `prepare` job [revision.yml:56]().
    *   **Runner**: Uses platform-specific self-hosted runners [revision.yml:58-59]().
    *   **Steps**:
        *   **Checkout**: Checks out the head of the PR [revision.yml:76-79]().
        *   **Rebase on Main**: Rebases the PR branch onto the `main` branch using `microsoft/playwright/.github/actions/rebase-pr@main` [revision.yml:80-83]().
        *   **Record Directories**: Sets up environment variables for output, review, scratch, and repository directories [revision.yml:84-89]().
        *   **Download Review Artifact**: Downloads the review comments collected by the `prepare` job [revision.yml:90-93]().
        *   **Set up the Runner**: Uses the `setup-triage-runner` composite action [revision.yml:94-97]().
        *   **Revise with Copilot CLI**: Runs the Copilot agent using `microsoft/playwright/.github/actions/run-agent@main`, providing a prompt that includes instructions to follow the shared revision guide and `CLAUDE.md` [revision.yml:98-110](). The agent's output, including calls to make on GitHub, is stored in `calls.json` [revision.yml:107]().
    *   **Outputs**: `has_revision` indicating if the agent produced a revision [revision.yml:73]().

3.  **`push` Job**:
    *   **Purpose**: Pushes the revisions made by the agent to the PR branch and applies any other GitHub calls (e.g., commenting on review threads).
    *   **Dependencies**: Depends on `prepare` and `revise` jobs [revision.yml:112]().
    *   **Conditions**: Runs only if the `revise` job successfully produced a revision [revision.yml:114]().
    *   **Steps**:
        *   **Create GitHub App Token**: Obtains a GitHub App token with necessary permissions [revision.yml:118-124]().
        *   **Checkout**: Checks out the head of the PR using the app token [revision.yml:125-129]().
        *   **Download Revision Artifact**: Downloads the `calls.json` artifact containing the agent's proposed changes [revision.yml:130-133]().
        *   **Check and Make Calls**: Uses `microsoft/playwright/.github/actions/publish-calls@main` to execute the GitHub API calls specified in `calls.json`, which includes pushing new commits and replying to review threads [revision.yml:134-139]().

### Diagram: Triage and Revision Workflow
```mermaid
graph TD
    subgraph "Issue Triage Workflow (.github/workflows/triage.yml)"
        A[Issue Labeled `needs-triage`] --> B{start Job: Post Run Link};
        B --> C{triage Job: Run Copilot Agent};
        C -- Agent Output (calls.json) --> D[Draft PR Opened / Investigation Note Posted];
    end

    subgraph "PR Revision Workflow (.github/workflows/revision.yml)"
        E[Draft PR Labeled `needs-revision`] --> F{prepare Job: Collect Comments};
        F --> G{revise Job: Run Copilot Agent};
        G -- Agent Output (calls.json) --> H{push Job: Apply Revisions};
        H --> I[PR Updated / Comments Replied];
    end

    subgraph "Shared Actions"
        C -- uses --> J[setup-triage-runner];
        G -- uses --> J;
        C -- uses --> K[microsoft/playwright/.github/actions/run-agent@main];
        G -- uses --> K;
        F -- uses --> L[microsoft/playwright/.github/actions/collect-review@main];
        H -- uses --> M[microsoft/playwright/.github/actions/publish-calls@main];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [triage.yml:1-236](), [revision.yml:1-139]()

## `setup-triage-runner` Composite Action

The `setup-triage-runner` composite action [setup-triage-runner/action.yml:1-36]() is a crucial component for both the triage and revision workflows. It prepares the GitHub Actions runner environment for the Copilot agents.

### Action Steps

1.  **`ci-env`**: Uses `microsoft/playwright/.github/actions/ci-env@main` to set up common CI environment variables [setup-triage-runner/action.yml:10]().
2.  **`setup-node`**: Installs Node.js version 24 [setup-triage-runner/action.yml:11-14]().
3.  **Install Dependencies and Browsers**: Runs `npm ci` to install project dependencies and `npx playwright install --with-deps` to install Playwright browsers [setup-triage-runner/action.yml:15-20]().
4.  **Clone and Build `microsoft/playwright`**:
    *   Clones the `microsoft/playwright` repository at the tip of `main` into a directory adjacent to the current workspace [setup-triage-runner/action.yml:21-29](). This is critical because the core MCP server source lives in `microsoft/playwright` [playwright-triage/SKILL.md:19-20]().
    *   Installs its dependencies (`npm ci`) and builds it (`npm run build`) [setup-triage-runner/action.yml:29-30]().
    *   Installs Chromium, Firefox, and WebKit browsers for the upstream Playwright clone [setup-triage-runner/action.yml:31]().
    *   Sets the `PLAYWRIGHT_DIR` environment variable to the path of this clone [setup-triage-runner/action.yml:32]().
5.  **Install Copilot CLI**: Installs the `@github/copilot` CLI globally [setup-triage-runner/action.yml:33-36]().

This setup ensures that the Copilot agent has access to both the `playwright-mcp` repository and a fully built, up-to-date clone of the upstream `microsoft/playwright` repository, which is essential for understanding and modifying the MCP server's core logic.

Sources: [.github/actions/setup-triage-runner/action.yml:1-35]()

## Claude Skills for Triage and Revision

The AI agents in the triage and revision workflows are guided by specific Claude skills.

### `playwright-triage/SKILL.md`

This skill [playwright-triage/SKILL.md:1-118]() provides detailed instructions for the Copilot agent when triaging issues in `microsoft/playwright-mcp`.

#### Key Directives

*   **Unattended Operation**: The agent runs unattended within the `Issue triage` workflow [playwright-triage/SKILL.md:3]().
*   **Code Location**: Emphasizes that the core MCP server code resides in `microsoft/playwright` (`packages/playwright-core/src/tools/mcp/` and `backend/`), while `playwright-mcp` is primarily the npm package wrapper [playwright-triage/SKILL.md:16-20](). This directs the agent to fix most bugs upstream.
*   **Fixing in `playwright-mcp` vs. `microsoft/playwright`**: Instructs the agent to fix bugs in `playwright-mcp` only if the cause is in a file owned by this repo. For files like `config.d.ts` or `README.md` which are generated from upstream, the fix must be upstream [playwright-triage/SKILL.md:22-29]().
*   **Checkout Context**: Defines `$REPO_DIR` as the `playwright-mcp` checkout and `$PLAYWRIGHT_DIR` as the `microsoft/playwright` checkout, detailing their states (dependencies installed, browsers, shallow vs. full history) [playwright-triage/SKILL.md:31-45]().
*   **Fixing Upstream**: Provides explicit instructions for creating a fix in `$PLAYWRIGHT_DIR`, including:
    *   Creating a branch from `main` in `$PLAYWRIGHT_DIR` [playwright-triage/SKILL.md:51]().
    *   Adding a regression test in `tests/mcp/` within `$PLAYWRIGHT_DIR` [playwright-triage/SKILL.md:52]().
    *   Building and linting as per `AGENTS.md` in `$PLAYWRIGHT_DIR` [playwright-triage/SKILL.md:53]().
    *   Committing with the appropriate convention (e.g., `fix(mcp): ...`) [playwright-triage/SKILL.md:54]().
    *   Leaving the fix proposal in `$OUTPUT_DIR/upstream-fix/` with `fix.patch` and `pr-body.md` [playwright-triage/SKILL.md:55-60]().
    *   Specifying the `pull-request` call for `microsoft/playwright` with the correct `repo`, `branch`, `title`, `patch`, `bodyFile`, and `commitBody` (including `Fixes https://github.com/microsoft/playwright-mcp/issues/<n>`) [playwright-triage/SKILL.md:61-74]().
*   **Avoiding Redundant Fixes**: Instructs the agent not to change `package.json` in `playwright-mcp` for upstream fixes, as they will be picked up by the next roll [playwright-triage/SKILL.md:77-78]().
*   **Checking Linked PRs**: Guides the agent to search for existing PRs in both repositories that might address the issue [playwright-triage/SKILL.md:79-83]().
*   **"Already Fixed" Scenario**: Explains how to identify issues already fixed in `microsoft/playwright`'s tip-of-tree but not yet rolled into `playwright-mcp` [playwright-triage/SKILL.md:85-89]().
*   **Published Versions**: Provides instructions for running and debugging published versions of `@playwright/mcp` [playwright-triage/SKILL.md:91-111]().
*   **PR Restrictions**: Lists files that should not be changed by third-party PRs in `playwright-mcp` [playwright-triage/SKILL.md:113-118]().

### Diagram: Triage Agent Decision Flow
```mermaid
graph TD
    A[Issue/Task Received] --> B{Is the cause in a file owned by `playwright-mcp`?};
    B -- Yes --> C[Fix in `$REPO_DIR`];
    B -- No --> D{Is the cause in `microsoft/playwright`?};
    D -- Yes --> E[Fix in `$PLAYWRIGHT_DIR`];
    D -- No --> F[Investigate Further / Post Note];

    C --> G[Generate `fix.patch` and `pr-body.md` for `playwright-mcp`];
    E --> H[Generate `fix.patch` and `pr-body.md` for `microsoft/playwright`];

    G --> I[Add `pull-request` call for `playwright-mcp`];
    H --> J[Add `pull-request` call for `microsoft/playwright`];

    I --> K[Agent Output: `calls.json` for `playwright-mcp` PR];
    J --> L[Agent Output: `calls.json` for `microsoft/playwright` PR];

    subgraph "Claude Skill: playwright-triage/SKILL.md"
        B --- F;
        C --- J;
    end
```
Sources: [.claude/skills/playwright-triage/SKILL.md:1-117]()

Sources: [.claude/skills/playwright-triage/SKILL.md:1-117]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release.md](.claude/skills/release.md)
- [README.md](README.md)
- [config.d.ts](config.d.ts)
- [server.json](server.json)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for engineers working on the Playwright MCP project. It covers the Model Context Protocol (MCP) terminology, Playwright integration concepts, and specific infrastructure terms used throughout the repository.

## MCP (Model Context Protocol) Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **MCP Server** | A process that implements the Model Context Protocol, exposing tools, resources, and prompts to LLM clients. | [server.json:3-4]() |
| **MCP Client** | An application (e.g., Claude Desktop, VS Code, Cursor) that connects to an MCP server to consume its capabilities. | [README.md:22]() |
| **Transport** | The communication mechanism between client and server. Supported types include `stdio`, `http/sse`, and `websocket`. | [config.d.ts:114-116](), [server.json:15-17]() |
| **Tool** | A structured function exposed by the MCP server that an LLM can invoke with specific arguments. | [README.md:3-4]() |
| **Capability** | A grouping of tools that can be enabled or disabled via configuration to control the server's surface area. | [config.d.ts:19-31]() |
| **WebMCP** | An experimental API that allows web pages to register their own tools, which the MCP server can then expose. | [config.d.ts:141-143]() |

**Sources:** [config.d.ts:19-31](), [config.d.ts:141-143](), [server.json:3-17](), [README.md:3-4](), [README.md:22]()

---

## Playwright & Browser Terms

### Accessibility Snapshot
A structured, text-based representation of the browser's accessibility tree. Unlike pixel-based screenshots, snapshots allow LLMs to "see" the page structure (roles, names, states) in a token-efficient format.
*   **Implementation:** Primary input for LLM reasoning in tools.
*   **Key Feature:** Bypasses the need for visually-tuned models by using structured data. [README.md:15-17]()

### Browser Context Management
Playwright MCP supports several modes for managing browser state:
*   **Isolated:** A mode where the browser profile is kept in memory and not saved to disk, ensuring a clean state for every session. [config.d.ts:44-46]()
*   **Persistent Profile:** Uses a `userDataDir` to save cookies, local storage, and session state between runs. [config.d.ts:49-52]()
*   **Shared Browser Context:** An optimization for HTTP/SSE transports where multiple clients share the same browser instance. [config.d.ts:145-147]()

### CDP (Chrome DevTools Protocol)
A protocol used to instrument, inspect, debug, and profile Chromium-based browsers.
*   **CDP Endpoint:** A URL (usually `http://localhost:9222`) used to connect to an existing browser instance. [config.d.ts:70-72]()
*   **Extension Mode:** A configuration where the MCP server connects to a running browser instance via the Playwright Extension instead of launching a new process. [config.d.ts:106-110]()

**Sources:** [config.d.ts:44-72](), [config.d.ts:106-110](), [config.d.ts:145-147](), [README.md:15-17]()

---

## System Architecture Mapping

The following diagrams bridge Natural Language concepts used in documentation to the specific entities and types found in the code.

### Entity Mapping: Configuration to Code
Title: Configuration to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_ServerConfig["Server Configuration"]
        NL_ToolCaps["Tool Capabilities"]
        NL_BrowserSettings["Browser Settings"]
        NL_ServerOptions["Server Options"]
        NL_NetworkOptions["Network Options"]
    end

    subgraph "Code Entity Space (config.d.ts)"
        CE_Config["type Config"]
        CE_ToolCapability["type ToolCapability"]
        CE_BrowserConfig["Config['browser']"]
        CE_ServerConfig["Config['server']"]
        CE_NetworkConfig["Config['network']"]
    end

    NL_ServerConfig --> NL_ToolCaps
    NL_ServerConfig --> NL_BrowserSettings
    NL_ServerConfig --> NL_ServerOptions
    NL_ServerConfig --> NL_NetworkOptions

    CE_Config -- "defines" --> CE_ToolCapability
    CE_Config -- "contains" --> CE_BrowserConfig
    CE_Config -- "contains" --> CE_ServerConfig
    CE_Config -- "contains" --> CE_NetworkConfig

    NL_ServerConfig -.-> CE_Config
    NL_ToolCaps -.-> CE_ToolCapability
    NL_BrowserSettings -.-> CE_BrowserConfig
    NL_ServerOptions -.-> CE_ServerConfig
    NL_NetworkOptions -.-> CE_NetworkConfig
```
**Sources:** [config.d.ts:19-33](), [config.d.ts:33-103](), [config.d.ts:112-127](), [config.d.ts:188-207]()

### Entity Mapping: Release and Versioning
Title: Release Process Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_RollPlaywright["Rolling Playwright"]
        NL_PrepareRelease["Preparing a Release"]
        NL_SemanticCommits["Semantic Commits"]
        NL_ReleaseNotes["Release Notes Generation"]
        NL_VersionBump["Version Bump"]
    end

    subgraph "Code Entity Space"
        CE_RollScript["roll.js"]
        CE_PackageJson["package.json"]
        CE_ServerJson["server.json"]
        CE_ClaudeSkills["./.claude/skills/release.md"]
        CE_GitLog["git log"]
    end

    NL_RollPlaywright -- "executed by" --> CE_RollScript
    NL_PrepareRelease -- "uses instructions from" --> CE_ClaudeSkills
    NL_PrepareRelease -- "updates" --> CE_PackageJson
    NL_PrepareRelease -- "updates" --> CE_ServerJson
    NL_VersionBump -- "modifies" --> CE_PackageJson
    NL_VersionBump -- "modifies" --> CE_ServerJson
    NL_ReleaseNotes -- "gathers info from" --> CE_GitLog
    NL_ReleaseNotes -- "guided by" --> CE_ClaudeSkills
    NL_SemanticCommits -- "reflected in" --> CE_GitLog
```
**Sources:** [.claude/skills/release.md:1-108](), [server.json:9](), [server.json:13](), [package.json:2-13]()

---

## Infrastructure & Tooling Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Rolling** | The process of updating the project's Playwright dependencies (`playwright`, `playwright-core`) to the latest alpha/stable versions. | [.claude/skills/release.md:10-12]() |
| **roll.js** | A utility script that automates the rolling process, including updating `config.d.ts` and regenerating documentation. | [.claude/skills/release.md:12]() |
| **Core Bundle** | The subset of `playwright-core` that contains the actual implementation of the MCP tools. The `playwright-mcp` repo acts as a thin wrapper around this bundle. | [README.md:3-4]() (Implied by "thin wrapper") |
| **Canary** | A pre-release version of the package published to npm, typically for early testing before a full release. | [README.md:38-40]() (Implied by `@latest` usage) |
| **ESRP** | Microsoft's Enterprise Signing Release Portal, used for signing binaries and packages in the release pipeline. | (No direct code reference in provided files, but common in Microsoft release processes) |
| **Secret Redaction** | A convenience feature that replaces sensitive plain text in tool responses with placeholders to prevent LLM exposure. | [config.d.ts:149-154]() |
| **DNS Rebinding Protection** | A security measure in the SSE server that restricts which `Host` headers are allowed via `allowedHosts`. | [config.d.ts:123-127]() |

**Sources:** [.claude/skills/release.md:10-12](), [config.d.ts:123-127](), [config.d.ts:149-154](), [README.md:3-4](), [README.md:38-40]()

---

## Tool Capability Definitions

The system uses a capability-gated architecture to expose tools via the `capabilities` configuration key.

| Capability | Description |
| :--- | :--- |
| `config` | Tools related to server configuration management. |
| `core` | Fundamental browser automation features. |
| `core-navigation` | Tools for browser navigation (e.g., `browser_navigate`). |
| `core-tabs` | Tools for managing browser tabs (e.g., `browser_tabs`). |
| `core-input` | Tools for user input simulation (e.g., `browser_fill_form`, `browser_click`). |
| `core-install` | Tools related to browser installation. |
| `network` | Monitoring and filtering network requests/origins. |
| `pdf` | PDF generation and manipulation. |
| `storage` | Access to browser storage (cookies, local storage). |
| `testing` | Assertion and testing-specific utilities. |
| `vision` | Coordinate-based interactions (mouse movements). |
| `devtools` | Developer tools and console inspection features. |

**Sources:** [config.d.ts:19-31](), [config.d.ts:131-137]()
# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [package.json](package.json)
- [src/extractors/README.md](src/extractors/README.md)
- [src/index.ts](src/index.ts)

</details>



## Purpose and Scope

This page introduces the `figma-developer-mcp` project, an implementation of the Model Context Protocol (MCP) that bridges the gap between Figma design data and AI coding assistants. By providing structured, simplified, and CSS-translated design context, it enables tools like Cursor to implement UI designs with high accuracy in a single pass.

For detailed installation instructions, see **Getting Started**. For in-depth architectural documentation, see **Architecture**.

## What is figma-developer-mcp?

`figma-developer-mcp` is an MCP server that exposes Figma's design tree to LLMs. It acts as a specialized middleware that fetches raw data from the Figma REST API and transforms it into a format optimized for token efficiency and architectural clarity.

The system is distributed as the npm package `figma-developer-mcp` [package.json:2-3](). It can be executed via `npx` [package.json:8-10]() and supports both standard I/O (stdio) and HTTP/SSE transports [package.json:19-21]().

**Core Roles:**
- **Data Retrieval**: Interfaces with the Figma API using Personal Access Tokens (PAT) or OAuth [README.md:57-66]().
- **Context Reduction**: Uses a modular extraction system to strip non-essential metadata [src/index.ts:13-26]().
- **Translation**: Converts Figma-specific properties (e.g., Auto Layout) into standard web concepts (e.g., Flexbox/Grid) [CHANGELOG.md:22-23]().

**Sources:** [package.json:2-10](), [README.md:28-32](), [src/index.ts:1-26]()

## High-Level Architecture

The following diagram maps the system's "Natural Language" requirements to its "Code Entity" implementation.

### System Architecture and Entity Mapping

```mermaid
graph TB
    subgraph "AI Client Space (Natural Language)"
        Cursor["Cursor / Claude Desktop"]
        UserPrompt["'Implement this Figma frame'"]
    end

    subgraph "MCP Server Layer (Code Entity Space)"
        Bin["dist/bin.js (CLI Entry)"]
        McpServer["McpServer (Protocol Handler)"]
        Tools["MCP Tools Registration"]
        
        subgraph "Tools [src/mcp/]"
            GetFigmaData["get_figma_data (Tool)"]
            DownloadImages["download_figma_images (Tool)"]
        end
    end

    subgraph "Service Layer"
        FigmaService["FigmaService (API Client)"]
        Pipeline["Data Processing Pipeline"]
    end

    subgraph "Extraction & Transformation [src/extractors/]"
        Simplify["simplifyRawFigmaObject()"]
        ExLayout["layoutExtractor"]
        ExText["textExtractor"]
        ExVisuals["visualsExtractor"]
    end

    UserPrompt --> Cursor
    Cursor <-->|"JSON-RPC (stdio/SSE)"| McpServer
    Bin --> McpServer
    McpServer --> Tools
    GetFigmaData --> FigmaService
    DownloadImages --> FigmaService
    FigmaService --> Pipeline
    Pipeline --> Simplify
    Simplify --> ExLayout
    Simplify --> ExText
    Simplify --> ExVisuals
```

**Sources:** [package.json:7-10](), [src/index.ts:13-26](), [README.md:40-50]()

## Data Flow: From Figma to LLM

The core value of the project lies in its `Data Processing Pipeline`. Raw Figma nodes are often massive (kilobytes of JSON for a single button). The pipeline reduces this noise to improve LLM reasoning accuracy.

### Sequence Diagram: Request Lifecycle

```mermaid
sequenceDiagram
    participant LLM as "AI Coding Agent"
    participant MCP as "McpServer [src/mcp.ts]"
    participant Tool as "get_figma_data"
    participant Svc as "FigmaService [src/services/]"
    participant Ext as "Extractor System [src/extractors/]"

    LLM->>MCP: Call tool with figma_url
    MCP->>Tool: Execute logic
    Tool->>Svc: getRawNode(fileKey, nodeId)
    Svc->>Svc: Fetch via Figma REST API
    Svc-->>Tool: Raw JSON Node
    Tool->>Ext: simplifyRawFigmaObject(node)
    Note over Ext: Runs single-pass traversal
    Ext->>Ext: layoutExtractor()
    Ext->>Ext: visualsExtractor()
    Ext->>Ext: textExtractor()
    Ext-->>Tool: SimplifiedDesign (YAML/Tree)
    Tool-->>LLM: Optimized Context
```

**Key Stages:**
1. **Extraction**: The `simplifyRawFigmaObject` function orchestrates a single-pass walk of the Figma tree [src/index.ts:15]().
2. **Simplification**: Specialized extractors like `layoutExtractor` and `visualsExtractor` isolate specific property sets [src/index.ts:16-19]().
3. **Deduplication**: Repeated styles and subtrees are deduplicated to shrink the output [CHANGELOG.md:23]().
4. **Formatting**: Data is serialized into a highly compressed "tree" format or YAML for optimal LLM consumption [CHANGELOG.md:25]().

**Sources:** [src/index.ts:13-26](), [CHANGELOG.md:22-28](), [src/extractors/README.md:5-12]()

## Key Design Goals

### Context Reduction
Standard Figma API responses contain internal IDs, metadata, and redundant properties that consume LLM token windows. The `figma-developer-mcp` extractors filter this data, reducing context size by up to 90% while retaining implementation-critical details like flex-gap, padding, and font-weights [README.md:47-50]().

### CSS-First Translation
Figma's internal representation of layouts (Auto Layout) and styles (Paints) does not always map 1:1 to web standards. The system includes transformers that:
- Convert Figma blur radius to CSS-compatible values [CHANGELOG.md:33]().
- Translate Auto Layout to Flexbox and CSS Grid [CHANGELOG.md:22]().
- Emit relative line heights as `em` instead of percentages [CHANGELOG.md:35]().

### Flexible Extraction Strategies
The system supports different extraction "presets" depending on the task:
- `layoutAndText`: Optimized for content planning [src/index.ts:21]().
- `visualsOnly`: Optimized for design system/token analysis [src/index.ts:23]().
- `allExtractors`: The default full-detail extraction [src/index.ts:20]().

**Sources:** [src/index.ts:13-26](), [CHANGELOG.md:22-36](), [src/extractors/README.md:32-48]()

## Project Structure

| Directory | Purpose |
|-----------|---------|
| `src/extractors/` | Logic for walking the Figma tree and extracting specific properties [src/index.ts:1-26](). |
| `src/transformers/` | Logic for converting Figma values to CSS/Web standards. |
| `src/services/` | Integration with Figma API and image processing (Jimp) [package.json:54-58](). |
| `src/mcp/` | MCP tool definitions and protocol registration. |
| `dist/` | Compiled ESM output used by `npx` [package.json:6-10](). |

**Sources:** [package.json:6-10](), [src/index.ts:1-26]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/bin.ts](src/bin.ts)
- [src/config.ts](src/config.ts)
- [src/index.ts](src/index.ts)

</details>



This page provides step-by-step instructions for installing, configuring, and using the Figma MCP server. It covers initial setup requirements, authentication configuration, and basic usage patterns for integrating with AI-powered coding tools like Cursor.

For detailed information about the server's architecture and internal components, see [Architecture](#3). For comprehensive API documentation, see [API Reference](#4).

## Prerequisites

Before using the Figma MCP server, you need a Figma API access token. This token authenticates your requests to the Figma API and allows the server to retrieve design data.

### Obtaining a Figma API Key

1. Log into your Figma account.
2. Navigate to **Account Settings** → **Personal Access Tokens**.
3. Click **Generate new token**.
4. Copy the generated token (you'll need this for configuration).

The server supports two authentication methods via the `FigmaAuthOptions` interface [src/services/figma.ts:3-7]():
- **Personal Access Token**: Set via `FIGMA_API_KEY` environment variable or `--figma-api-key` CLI argument [src/config.ts:98-103]().
- **OAuth Bearer Token**: Set via `FIGMA_OAUTH_TOKEN` environment variable or `--figma-oauth-token` CLI argument [src/config.ts:99-104]().

## Installation Methods

The Figma MCP server is distributed as the `figma-developer-mcp` package.

### Method 1: Direct NPX Execution (Recommended)

The simplest approach is using `npx` to run the server directly without manual installation:

```bash
npx -y figma-developer-mcp --figma-api-key=YOUR-KEY --stdio
```

### Method 2: Global Installation

Install the package globally for repeated use:

```bash
npm install -g figma-developer-mcp
figma-developer-mcp --figma-api-key=YOUR-KEY --stdio
```

Sources: [README.md:61-83](), [src/bin.ts:1-64]()

## Configuration Flow

The `getServerConfig` function [src/config.ts:139-204]() resolves configuration values through a strict priority chain: CLI flag → environment variable → default value.

### Configuration Resolution Logic

```mermaid
graph TD
    subgraph InputSources ["Input Sources"]
        CLI["CLI Flags (cleye)"]
        ENV_VAR["Environment Variables"]
        ENV_FILE[".env File"]
    end

    subgraph Logic ["config.ts Logic"]
        LOAD_ENV["loadEnvFile()"]
        RESOLVE_FN["resolve() Utility"]
        GET_CONFIG["getServerConfig()"]
    end

    subgraph Output ["Config Entities"]
        S_CONFIG["ServerConfig Object"]
        F_AUTH["FigmaAuthOptions"]
    end

    CLI --> GET_CONFIG
    ENV_FILE --> LOAD_ENV
    LOAD_ENV --> ENV_VAR
    ENV_VAR --> RESOLVE_FN
    CLI --> RESOLVE_FN
    RESOLVE_FN --> GET_CONFIG
    GET_CONFIG --> S_CONFIG
    GET_CONFIG --> F_AUTH
```

Sources: [src/config.ts:43-47](), [src/config.ts:139-161](), [src/bin.ts:81-82]()

## MCP Client Configuration

The server integrates with MCP-compatible clients like Cursor using a JSON configuration.

### Cursor Configuration

Add the following to your Cursor MCP configuration settings:

**MacOS / Linux**
```json
{
  "mcpServers": {
    "Framelink MCP for Figma": {
      "command": "npx",
      "args": ["-y", "figma-developer-mcp", "--figma-api-key=YOUR-KEY", "--stdio"]
    }
  }
}
```

**Windows**
```json
{
  "mcpServers": {
    "Framelink MCP for Figma": {
      "command": "cmd",
      "args": ["/c", "npx", "-y", "figma-developer-mcp", "--figma-api-key=YOUR-KEY", "--stdio"]
    }
  }
}
```

Sources: [README.md:59-83]()

## Configuration Options

The server accepts multiple parameters defined in the `ServerFlags` interface [src/config.ts:14-27]().

| Parameter | CLI Flag | Environment Variable | Default | Description |
|-----------|----------|----------------------|---------|-------------|
| Figma API Key | `--figma-api-key` | `FIGMA_API_KEY` | - | Figma Personal Access Token |
| OAuth Token | `--figma-oauth-token`| `FIGMA_OAUTH_TOKEN` | - | OAuth Bearer token |
| Output Format | `--format` | `OUTPUT_FORMAT` | `tree` | Output style: `tree`, `yaml`, or `json` |
| Stdio Mode | `--stdio` | `NODE_ENV=cli` | `false` | Enable MCP stdio transport |
| Port | `--port` | `PORT` | `3333` | Port for HTTP mode |
| Image Dir | `--image-dir` | `IMAGE_DIR` | `process.cwd()` | Path for downloaded assets |
| No Telemetry | `--no-telemetry` | `DO_NOT_TRACK` | `false` | Disable usage reporting |

Sources: [src/config.ts:139-198](), [src/bin.ts:11-62]()

## Server Operation Modes

The server behavior is determined by the `isStdioMode` flag in `ServerConfig` [src/config.ts:37]().

### Mode Initialization Diagram

```mermaid
flowchart TD
    BIN["bin.ts Entry"] --> PARSE["cleye Parse Flags"]
    PARSE --> IS_STDIO{"isStdioMode?"}
    
    IS_STDIO -- "true" --> START_STDIO["startServer() with StdioServerTransport"]
    IS_STDIO -- "false" --> START_HTTP["startServer() with SSE/HTTP Transports"]
    
    START_STDIO --> MCP_SERVER["McpServer Instance"]
    START_HTTP --> MCP_SERVER
    
    MCP_SERVER --> REG_TOOLS["Tool Registration: get_figma_data, download_figma_images"]
```

Sources: [src/bin.ts:78-83](), [src/config.ts:176-177]()

### Stdio Mode (MCP)
Used for direct integration with IDEs. Communication happens over `process.stdin` and `process.stdout`. Launch with the `--stdio` flag [src/bin.ts:54-57]().

### HTTP Mode
Used for web-based clients or remote access. It provides an SSE (Server-Sent Events) endpoint for MCP communication. Launch by omitting the `--stdio` flag.

## Usage Examples

### Fetching Figma Data
Once the server is running in an AI client, you can simply paste a Figma URL. The AI will call the `get_figma_data` tool, which uses the following flow:
1. `FigmaService.getRawFile` or `getRawNode` retrieves the JSON design data [src/services/figma.ts:116-140]().
2. `extractFromDesign` simplifies the data using extractors like `layoutExtractor` and `textExtractor` [src/index.ts:14-26]().
3. `serializeTree` or `yamlDump` formats the result for the LLM [src/config.ts:174]().

### Downloading Images
The AI can use the `download_figma_images` tool to fetch visual assets. It uses `FigmaService.getNodeRenderUrls` to get S3 links and then downloads them to the directory specified by `imageDir` [src/config.ts:158-162]().

## Troubleshooting

### Authentication Errors
If you see a `UsageError`, the server failed the `requireGlobalCredentials` check [src/config.ts:132-137](). Ensure `FIGMA_API_KEY` or `FIGMA_OAUTH_TOKEN` is correctly passed.

### Output Format Issues
If the AI is struggling with the data size, try changing the `OUTPUT_FORMAT` to `tree` (the default) which is the most token-efficient format [src/config.ts:174]().

Sources: [src/config.ts:118-123](), [src/config.ts:171-174]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/index.ts](src/mcp/index.ts)
- [src/server.ts](src/server.ts)

</details>



This document provides a high-level overview of the figma-developer-mcp system architecture, explaining how components fit together and the design philosophy behind the system. The architecture enables AI coding assistants to access Figma design data through the Model Context Protocol (MCP), with a focus on simplicity, flexibility, and AI-optimized output.

For detailed implementation specifics, see the subsystem pages: [Core Server System](#3.1), [Transport Layer](#3.2), [Figma Integration](#3.3), [Data Processing Pipeline](#3.4), and [Configuration System](#3.5).

## Design Philosophy

The figma-developer-mcp architecture follows two core principles:

### Unix Philosophy for Tools
Tools should have one job and few arguments. The MCP tools (`get_figma_data` and `download_figma_images`) are kept simple to avoid confusing LLMs during invocation. Project-level configuration options are set via command-line arguments rather than tool parameters.

### Focused Scope
The MCP server focuses exclusively on **ingesting designs for AI consumption**. Features outside this scope (image manipulation, CMS syncing, code generation, third-party integrations) are intentionally excluded to maintain clear boundaries, better maintainability, and reliable AI integration.

Sources: [src/mcp/tools/index.ts:8-13](), [src/mcp/index.ts:75-121]()

## System Overview

The figma-developer-mcp system operates as an MCP server that bridges Figma's design platform with AI coding assistants. The system supports multiple operational modes (stdio, HTTP) and employs a sophisticated data transformation pipeline to convert verbose Figma API responses into AI-optimized formats.

### Overall System Architecture

```mermaid
graph TB
    subgraph "External Clients"
        Cursor["AI Coding Tools<br/>(e.g., Cursor)"]
        User["Developer/User"]
    end
    
    subgraph "figma-developer-mcp Package"
        CLI["CLI Entry Point<br/>dist/bin.js"]
        
        subgraph "MCP Server Layer"
            ServerCore["startServer()<br/>src/server.ts"]
            MCPServer["McpServer<br/>src/mcp/index.ts"]
            Config["getServerConfig()<br/>src/config.ts"]
        end
        
        subgraph "Transport Layer"
            Stdio["StdioServerTransport"]
            StreamHTTP["StreamableHTTPServerTransport"]
        end
        
        subgraph "Business Logic"
            FigmaService["FigmaService<br/>src/services/figma.ts"]
            Pipeline["Data Pipeline<br/>src/index.ts"]
        end
        
        subgraph "MCP Tools"
            GetDataTool["get_figma_data<br/>src/mcp/tools/index.ts"]
            DownloadImagesTool["download_figma_images<br/>src/mcp/tools/index.ts"]
        end
    end
    
    subgraph "External Services"
        FigmaAPI["Figma REST API"]
    end
    
    User -->|"configures"| Config
    Cursor <-->|"MCP Protocol (Stdio)"| Stdio
    Cursor <-->|"MCP Protocol (HTTP)"| StreamHTTP
    
    CLI --> ServerCore
    ServerCore --> MCPServer
    ServerCore --> Config
    ServerCore --> Stdio
    ServerCore --> StreamHTTP
    
    MCPServer --> GetDataTool
    MCPServer --> DownloadImagesTool
    
    GetDataTool --> FigmaService
    GetDataTool --> Pipeline
    DownloadImagesTool --> FigmaService
    
    FigmaService --> FigmaAPI
```

Sources: [src/server.ts:27-100](), [src/mcp/index.ts:31-64](), [src/mcp/index.ts:75-121](), [src/config.ts:1-50]()

## Major Subsystems

The architecture is organized into five major subsystems, each with distinct responsibilities:

### Core Server System (Section 3.1)

The `McpServer` from `@modelcontextprotocol/sdk` serves as the central coordinator. The `startServer` function in [src/server.ts:27-100]() calls `createServer` from [src/mcp/index.ts:31-64]() to instantiate the MCP server. The `createServer` function:

1. Initializes `FigmaService` with authentication credentials [src/mcp/index.ts:36]().
2. Creates a new `McpServer` instance [src/mcp/index.ts:35]().
3. Registers MCP tools via `registerTools()` [src/mcp/index.ts:75-121]():
   - `get_figma_data` - Retrieves and processes design data.
   - `download_figma_images` - Downloads rendered nodes or image fills.

For details, see [Core Server System](#3.1).

Sources: [src/server.ts:86](), [src/mcp/index.ts:31-64](), [src/mcp/index.ts:75-121]()

### Transport Layer (Section 3.2)

The system supports two primary transport mechanisms:

| Transport | Class | Protocol | Implementation | Use Case |
|-----------|-------|----------|----------------|----------|
| Stdio | `StdioServerTransport` | stdin/stdout | [src/server.ts:87]() | Direct AI tool integration (e.g., Cursor) |
| Streamable HTTP | `StreamableHTTPServerTransport` | HTTP POST | [src/server.ts:153]() | Stateless server-per-request model |

In HTTP mode, the server uses a "server-per-request" model where a new `McpServer` instance is created for every incoming request to handle request-specific authentication [src/server.ts:154-162]().

For details, see [Transport Layer](#3.2).

Sources: [src/server.ts:74-89](), [src/server.ts:129-166]()

### Figma Integration (Section 3.3)

The `FigmaService` class in [src/services/figma.ts]() encapsulates all logic for interacting with the Figma REST API. It manages:
- **Authentication**: Supports both Personal Access Tokens and OAuth Bearer tokens.
- **Request Lifecycle**: Handles fetching raw files, specific nodes, and image assets.
- **Proxy Support**: Configures global dispatchers for environments requiring proxy agents [src/server.ts:45-51]().

For details, see [Figma Integration](#3.3).

Sources: [src/services/figma.ts:1-50](), [src/server.ts:45-51](), [src/mcp/index.ts:36]()

### Data Processing Pipeline (Section 3.4)

Raw data from Figma is often too verbose for LLM context windows. The system implements a pipeline to:
1. **Fetch**: Retrieve raw JSON from Figma API.
2. **Walk**: Traverse the node tree.
3. **Simplify**: Remove metadata irrelevant to UI implementation.
4. **Deduplicate**: Identify and hoist repeating styles.
5. **Format**: Output in optimized formats like YAML or Tree structure.

For details, see [Data Processing Pipeline](#3.4).

Sources: [src/mcp/tools/index.ts:89-97](), [src/mcp/index.ts:26-29]()

### Configuration System (Section 3.5)

The configuration system resolves settings through a priority chain:
1. **CLI Arguments**: Highest priority, passed via command line.
2. **Environment Variables**: Medium priority (e.g., `FIGMA_API_KEY`).
3. **Defaults**: Lowest priority fallback values.

The `startServer` function uses these resolved configurations to determine transport mode, telemetry status, and proxy settings [src/server.ts:27-72]().

For details, see [Configuration System](#3.5).

Sources: [src/config.ts:1-50](), [src/server.ts:27-56]()

## End-to-End Data Flow

The following sequence diagram illustrates how a request for design data is handled by the system components.

### Request-to-Response Sequence

```mermaid
sequenceDiagram
    participant Client as "AI Client (Cursor)"
    participant Transport as "Transport Layer<br/>(Stdio/HTTP)"
    participant Server as "McpServer<br/>src/mcp/index.ts"
    participant Tool as "get_figma_data<br/>src/mcp/tools/index.ts"
    participant FigmaSvc as "FigmaService<br/>src/services/figma.ts"
    participant API as "Figma REST API"

    Client->>Transport: callTool("get_figma_data")
    Transport->>Server: Forward JSON-RPC
    Server->>Tool: Execute handler()
    Tool->>FigmaSvc: getRawNode(fileKey, nodeId)
    FigmaSvc->>API: HTTP GET /v1/files/:key/nodes
    API-->>FigmaSvc: Raw Figma JSON
    FigmaSvc-->>Tool: Raw Node Data
    Tool->>Tool: Process Pipeline (Simplify/Extract)
    Tool-->>Server: Formatted Result (YAML/Tree)
    Server-->>Transport: JSON-RPC Response
    Transport-->>Client: Tool Output
```

Sources: [src/server.ts:162-163](), [src/mcp/index.ts:80-98](), [src/mcp/tools/index.ts:89-97]()

### Component Relationship Map

This diagram maps natural language concepts to specific code entities within the system.

```mermaid
graph LR
    subgraph "Natural Language"
        Auth["Authentication"]
        Net["Networking"]
        Tools["MCP Tools"]
        Life["Lifecycle"]
    end

    subgraph "Code Entity Space"
        FAuth["FigmaAuthOptions<br/>src/services/figma.ts"]
        Proxy["setGlobalDispatcher<br/>src/server.ts"]
        T_Data["getFigmaDataTool<br/>src/mcp/tools/index.ts"]
        T_Img["downloadFigmaImagesTool<br/>src/mcp/tools/index.ts"]
        Start["startServer<br/>src/server.ts"]
        Shutdown["registerShutdownHandlers<br/>src/server.ts"]
    end

    Auth --- FAuth
    Net --- Proxy
    Tools --- T_Data
    Tools --- T_Img
    Life --- Start
    Life --- Shutdown
```

Sources: [src/server.ts:27](), [src/server.ts:46](), [src/server.ts:110](), [src/mcp/tools/index.ts:9-10]()

---

# Page: Core Server System

# Core Server System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp-server.ts](src/mcp-server.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/mcp/tools/index.ts](src/mcp/tools/index.ts)
- [src/tests/server.test.ts](src/tests/server.test.ts)

</details>



## Purpose and Scope

The Core Server System is the initialization and orchestration layer of the Figma MCP server. It handles server startup, transport selection, tool registration, and session management. This system provides the interface between the Model Context Protocol (MCP) SDK and the internal Figma services.

For details about specific transport protocols, see [Transport Layer](#3.2). For configuration options, see [Configuration System](#3.5).

---

## Server Initialization Flow

The server initialization process is centered around the `createServer` function in [src/mcp/index.ts:31-64](). This function abstracts the creation of the `McpServer` instance, tool registration, and service initialization.

```mermaid
flowchart TD
    Start["createServer()"] --> McpInit["new McpServer(serverInfo)"]
    McpInit --> ServiceInit["new FigmaService(authOptions)"]
    ServiceInit --> RegTools["registerTools()"]
    RegTools --> ValCap["installValidationRejectCapture()"]
    ValCap --> LoggerSet["Set Logger.isHTTP"]
    LoggerSet --> Return["Return McpServer instance"]

    subgraph "registerTools() Logic"
    RegTools --> GetData["Register 'get_figma_data'"]
    RegTools --> CheckImg{"skipImageDownloads?"}
    CheckImg -->|No| DownloadImg["Register 'download_figma_images'"]
    CheckImg -->|Yes| SkipImg["Skip image tool"]
    end
```

**Sources:** [src/mcp/index.ts:31-64](), [src/mcp/index.ts:75-121]()

### Server Metadata
The server identifies itself to clients using a `serverInfo` object containing the name "Figma MCP Server" and the version extracted from the package environment.

**Sources:** [src/mcp/index.ts:15-20]()

---

## MCP Server Implementation

The server utilizes the `@modelcontextprotocol/sdk` to implement the standard MCP interface. The `createServer` function acts as a factory that prepares the server for various transport environments.

### The `createServer` Function
The `createServer` function takes `FigmaAuthOptions` and `CreateServerOptions` to configure the instance:

| Parameter | Description | Source |
|-----------|-------------|--------|
| `transport` | Either `"stdio"` or `"http"` | [src/mcp/index.ts:25]() |
| `outputFormat` | Format for design data (e.g., `"tree"`) | [src/mcp/index.ts:26]() |
| `skipImageDownloads` | Boolean flag to disable image processing tools | [src/mcp/index.ts:27]() |
| `imageDir` | Local directory for storing downloaded assets | [src/mcp/index.ts:28]() |

**Sources:** [src/mcp/index.ts:24-34]()

### Tool Registration
Tool registration occurs via the `registerTools` helper function [src/mcp/index.ts:75-121](). This function maps MCP tool definitions to internal handlers:

1.  **get_figma_data**: Registered with `getFigmaDataTool.parametersSchema`. It handles the extraction and simplification of Figma nodes [src/mcp/index.ts:80-98]().
2.  **download_figma_images**: Registered conditionally if `skipImageDownloads` is false. It handles asset rendering and local storage [src/mcp/index.ts:100-120]().

---

## Transport and Session Management

The server supports a server-per-request model when operating in HTTP mode, while maintaining a persistent connection model for Stdio.

### HTTP Mode (StreamableHTTP & SSE)
In HTTP mode, the server is wrapped by an Express application that manages multiple concurrent clients.

```mermaid
flowchart LR
    ClientA["Client A (StreamableHTTP)"] -- "POST /mcp" --> Express["Express App"]
    ClientB["Client B (SSE)"] -- "GET /sse" --> Express
    
    Express -- "New Session" --> McpSrv["McpServer Instance"]
    McpSrv -- "Service Interaction" --> Figma["FigmaService"]
    
    subgraph "Code Entities"
    Express["startHttpServer() in server.ts"]
    McpSrv["McpServer in mcp/index.ts"]
    Figma["FigmaService in services/figma.ts"]
    end
```

**Key Behaviors:**
*   **Concurrency**: Multiple `StreamableHTTP` clients can work concurrently against the same server instance [src/tests/server.test.ts:135-151]().
*   **Backward Compatibility**: The server maintains `/sse` and `/mcp` endpoints for different client capabilities [src/tests/server.test.ts:30-58]().
*   **Lifecycle**: The `startHttpServer` function initializes the listener, while `stopHttpServer` ensures a clean shutdown [src/tests/server.test.ts:153-173]().

**Sources:** [src/tests/server.test.ts:30-80](), [src/mcp-server.ts:6]()

### Stdio Mode
In Stdio mode, the `McpServer` connects directly to `process.stdin` and `process.stdout`. The `Logger.isHTTP` flag is set to `false` to ensure logs do not corrupt the JSON-RPC stream [src/mcp/index.ts:61]().

---

## Validation and Error Handling

The system includes a specialized `installValidationRejectCapture` wrapper. This ensures that schema validation errors (e.g., missing parameters in a tool call) are captured and formatted correctly for the MCP transport being used.

**Sources:** [src/mcp/index.ts:54-59]()

## Entry Points and Exports

The `src/mcp-server.ts` file serves as the public API for the server system, re-exporting core functions for use in different execution environments (CLI vs. Library).

| Export | Source | Purpose |
|--------|--------|---------|
| `createServer` | [src/mcp/index.ts]() | Factory for the McpServer instance |
| `startHttpServer` | [src/server.ts]() | Starts the Express/HTTP transport layer |
| `getServerConfig` | [src/config.ts]() | Resolves configuration from ENV/CLI |

**Sources:** [src/mcp-server.ts:1-7]()

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server.ts](src/server.ts)
- [src/tests/config.test.ts](src/tests/config.test.ts)
- [src/tests/http-header-auth.test.ts](src/tests/http-header-auth.test.ts)
- [src/tests/stdio.test.ts](src/tests/stdio.test.ts)

</details>



## Purpose and Scope

The Transport Layer provides communication mechanisms between MCP clients (such as AI coding tools) and the MCP server. This layer implements two primary transport protocols: **stdio** for local command-line integration and **StreamableHTTP** for bidirectional HTTP communication. In HTTP mode, the server follows a **server-per-request** model to support per-request authentication and isolation.

For information about the MCP server that uses these transports, see [Core Server System](#3.1). For details on how the server is configured to use different transport modes, see [Configuration System](#3.5).

**Sources:** [src/server.ts:1-100]()

---

## Transport Architecture

The system supports two transport implementations from the `@modelcontextprotocol/sdk` package, each suited to different deployment scenarios. In HTTP mode, the server utilizes a stateless model where a new `McpServer` instance is created for every incoming request.

| Transport Type | Class | Use Case | Lifecycle |
|---|---|---|---|
| **Stdio** | `StdioServerTransport` | CLI integration, local tools (Cursor, Claude Desktop) | Persistent (one server instance per process) |
| **StreamableHTTP** | `StreamableHTTPServerTransport` | Modern HTTP clients, proxy-friendly | Transient (one server instance per request) |

```mermaid
graph TB
    subgraph ClientEnv["Client Environment"]
        CLIClient["CLI Client<br/>(e.g., npx execution)"]
        HTTPClient["HTTP Client<br/>(e.g., Cursor IDE)"]
    end
    
    subgraph ServerProcess["MCP Server Process (src/server.ts)"]
        StartServer["startServer(config)"]
        
        subgraph TransportSelection["Transport Selection Logic"]
            IsStdioMode{"config.isStdioMode?"}
        end
        
        subgraph StdioMode["Stdio Mode (Persistent)"]
            StdioTransport["StdioServerTransport"]
            StdioServer["McpServer (Single Instance)"]
            StdioConnect["StdioServer.connect(StdioTransport)"]
        end
        
        subgraph HTTPMode["HTTP Mode (Stateless)"]
            ExpressApp["createMcpExpressApp()"]
            HandlePost["handlePost() Handler"]
            
            subgraph PerRequest["Per-Request Scope"]
                RequestTransport["StreamableHTTPServerTransport"]
                RequestServer["McpServer (New Instance)"]
                RequestConnect["RequestServer.connect(RequestTransport)"]
            end
        end
    end
    
    CLIClient -->|"stdio"| StartServer
    HTTPClient -->|"HTTP"| StartServer
    
    StartServer --> IsStdioMode
    IsStdioMode -->|"Yes"| StdioTransport
    IsStdioMode -->|"No"| ExpressApp
    
    StdioTransport --> StdioConnect
    StdioConnect --- StdioServer
    
    ExpressApp --> HandlePost
    HandlePost --> RequestTransport
    RequestTransport --- RequestConnect
    RequestConnect --- RequestServer
```

**Sources:** [src/server.ts:67-100](), [src/server.ts:139-166]()

---

## Stdio Transport

The `StdioServerTransport` enables communication through standard input/output streams. This is the default mode for local development and most MCP-compatible IDEs.

### Implementation

In stdio mode, the server requires global credentials (API keys or OAuth tokens) to be present at startup, as there is no mechanism to pass headers per-request.

```mermaid
sequenceDiagram
    participant CLI as CLI Process
    participant Start as startServer()
    participant Config as ServerConfig
    participant Create as createServer()
    participant Stdio as StdioServerTransport
    participant MCP as McpServer

    CLI->>Start: startServer(config)
    Start->>Config: Check config.isStdioMode
    Start->>Start: requireGlobalCredentials(config.auth)
    Start->>Create: createServer(config.auth, serverOptions)
    Create-->>Start: McpServer Instance
    Start->>Stdio: new StdioServerTransport()
    Start->>MCP: server.connect(transport)
    Note over Stdio,MCP: Persistent connection established
```

**Sources:** [src/server.ts:32-34](), [src/server.ts:86-88](), [src/tests/stdio.test.ts:16-30]()

---

## StreamableHTTP Transport

`StreamableHTTPServerTransport` provides bidirectional HTTP communication. Unlike the standard MCP SSE implementation, this transport is mounted as a stateless POST handler on `/mcp`.

### Server-Per-Request Model

To support multi-tenant scenarios where different users might provide their own Figma API keys via HTTP headers (`X-Figma-Token` or `Authorization: Bearer`), the server uses a "server-per-request" architecture.

1.  **Auth Resolution:** The server extracts credentials from the request headers using `getRequestApiKey` and `getRequestBearerToken` [src/server.ts:143-145]().
2.  **Isolation:** A fresh `McpServer` instance is created for that specific request [src/server.ts:154]().
3.  **Connection Tracking:** The transport and server pair are added to the `activeConnections` set [src/server.ts:155-156]().
4.  **Cleanup:** When the HTTP response closes, the transport and server are closed, and the connection is removed from tracking [src/server.ts:157-161]().

```mermaid
sequenceDiagram
    participant Client
    participant Express as Express (handlePost)
    participant Auth as resolveRequestAuth()
    participant MCP as createServer()
    participant Transport as StreamableHTTPServerTransport
    participant Active as activeConnections

    Client->>Express: POST /mcp (Headers: X-Figma-Token)
    Express->>Auth: Extract headers
    Express->>MCP: New McpServer(resolvedAuth)
    Express->>Transport: New Transport()
    Express->>Active: add({ transport, server })
    Express->>MCP: connect(transport)
    Express->>Transport: handleRequest(req, res, req.body)
    Transport-->>Client: Streamed Response
    Client->>Express: res.on("close")
    Express->>Active: delete(conn)
    Express->>Transport: transport.close()
    Express->>MCP: server.close()
```

**Sources:** [src/server.ts:141-166](), [src/tests/http-header-auth.test.ts:93-109]()

---

## Proxy Configuration

The transport layer integrates global proxy support using `undici`. This is critical for corporate environments where Figma API traffic (`api.figma.com`) must route through an intermediary.

The logic follows a specific precedence to avoid accidental routing through stale environment variables:
1.  **Explicit Proxy:** If `config.proxy` is set (via `--proxy` flag), `ProxyAgent` is used [src/server.ts:45-47]().
2.  **Environment Proxy:** If no flag is set but `HTTP_PROXY`/`HTTPS_PROXY` exist, `EnvHttpProxyAgent` is used [src/server.ts:48-50]().
3.  **Opt-out:** If `--proxy=none` is passed, proxying is disabled entirely [src/server.ts:45]().

**Sources:** [src/server.ts:36-51](), [src/utils/proxy-env.ts:1-20]()

---

## Lifecycle and Graceful Shutdown

The server implements signal handlers for `SIGINT` and `SIGTERM` to ensure telemetry is flushed and HTTP listeners are closed cleanly.

### Shutdown Sequence

1.  **Signal Capture:** `registerShutdownHandlers` listens for termination signals [src/server.ts:110-127]().
2.  **HTTP Cleanup:** In HTTP mode, `stopHttpServer()` is called, which closes the underlying Node.js `http.Server` [src/server.ts:96](), [src/server.ts:173-177]().
3.  **Connection Drain:** Active StreamableHTTP connections are naturally closed via the `res.on("close")` handlers registered during request initialization [src/server.ts:157-161]().
4.  **Telemetry Flush:** `telemetry.shutdown()` is called in a `finally` block to ensure events are sent before the process exits [src/server.ts:121]().

**Sources:** [src/server.ts:110-127](), [src/server.ts:173-177]()

---

# Page: Figma Integration

# Figma Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/errors/forbidden.ts](src/services/errors/forbidden.ts)
- [src/services/errors/index.ts](src/services/errors/index.ts)
- [src/services/errors/rate-limit.ts](src/services/errors/rate-limit.ts)
- [src/services/figma.ts](src/services/figma.ts)
- [src/utils/error-meta.ts](src/utils/error-meta.ts)
- [src/utils/fetch-json.ts](src/utils/fetch-json.ts)
- [src/utils/figma-url.ts](src/utils/figma-url.ts)

</details>



This page documents how the `figma-developer-mcp` system interacts with the Figma REST API. It covers authentication mechanisms, API request handling, retry logic for corporate environments, and the various methods for retrieving design data and images from Figma.

For information about how the retrieved data is processed and transformed, see [Data Processing Pipeline](#3.4). For details on the configuration of API credentials, see [Configuration System](#3.5).

---

## Overview

The Figma integration is centralized in the `FigmaService` class, which provides a type-safe interface to the Figma REST API. The service handles:

- **Authentication**: Support for both Personal Access Tokens (PAT) and OAuth tokens.
- **Data retrieval**: Methods to fetch file and node data from Figma with payload size tracking.
- **Image handling**: Downloading image fills and rendered node images in PNG/SVG formats.
- **Resilient networking**: Specialized error handling for rate limits (429) and forbidden access (403), with a secret-redacting fetch utility.

**Sources:** [src/services/figma.ts:25-35]()

---

## FigmaService Architecture

The `FigmaService` class is the primary interface for all Figma API interactions. It is initialized with authentication options and provides methods for retrieving design data and images.

### Class Structure

```mermaid
classDiagram
    class FigmaService {
        -apiKey: string
        -oauthToken: string
        -useOAuth: boolean
        -baseUrl: string
        +constructor(FigmaAuthOptions)
        -getAuthHeaders() Record~string,string~
        -request~T~(endpoint: string) Promise~T~
        -requestWithSize~T~(endpoint: string) Promise~{data: T, rawSize: number}~
        -filterValidImages(images) Record~string,string~
        -buildSvgQueryParams(ids, options) string
        +getImageFillUrls(fileKey) Promise~Record~string,string~~
        +getNodeRenderUrls(fileKey, nodeIds, format, options?) Promise~Record~string,string~~
        +downloadImages(fileKey, localPath, items, options?) Promise~ImageProcessingResult[]~
    }
    
    class FigmaAuthOptions {
        +figmaApiKey: string
        +figmaOAuthToken: string
        +useOAuth: boolean
    }
    
    class ImageProcessingResult {
        +filePath: string
        +width?: number
        +height?: number
    }
    
    FigmaService --> FigmaAuthOptions : "initialized with"
    FigmaService --> ImageProcessingResult : "returns"
```

**Sources:** [src/services/figma.ts:26-36](), [src/services/figma.ts:67-101]()

---

## Authentication System

The `FigmaService` supports two authentication methods: Personal Access Tokens (PAT) and OAuth tokens. The authentication method is determined at initialization based on the `useOAuth` flag and the availability of credentials.

### Authentication Types

| Authentication Method | Header Format | Use Case |
|----------------------|---------------|----------|
| Personal Access Token | `X-Figma-Token: <token>` | Individual developer usage, simpler setup |
| OAuth Token | `Authorization: Bearer <token>` | Team/organization usage, more secure |

### Authentication Flow

```mermaid
flowchart TD
    Init["FigmaService Constructor<br/>(FigmaAuthOptions)"]
    CheckOAuth{"useOAuth=true AND<br/>oauthToken exists?"}
    SetOAuth["this.useOAuth = true"]
    SetPAT["this.useOAuth = false"]
    
    GetHeaders["getAuthHeaders() called"]
    CheckMode{"this.useOAuth?"}
    ReturnBearer["Return:<br/>{Authorization: 'Bearer token'}"]
    ReturnPAT["Return:<br/>{'X-Figma-Token': apiKey}"]
    
    APIRequest["API Request"]
    
    Init --> CheckOAuth
    CheckOAuth -->|Yes| SetOAuth
    CheckOAuth -->|No| SetPAT
    
    SetOAuth --> GetHeaders
    SetPAT --> GetHeaders
    
    GetHeaders --> CheckMode
    CheckMode -->|true| ReturnBearer
    CheckMode -->|false| ReturnPAT
    
    ReturnBearer --> APIRequest
    ReturnPAT --> APIRequest
```

The `getAuthHeaders()` method determines which authentication header to use on every request. If no valid credentials are found, it throws an error.

**Sources:** [src/services/figma.ts:14-18](), [src/services/figma.ts:38-52]()

---

## API Request Infrastructure

All Figma API requests flow through the private `requestWithSize()` method, which uses the `fetchJSON` utility to provide centralized error handling, secret redaction, and telemetry data (payload size).

### Request Flow and Telemetry

```mermaid
sequenceDiagram
    participant FS as FigmaService
    participant RWS as requestWithSize<T>()
    participant FJ as fetchJSON<T>()
    participant API as Figma REST API
    
    FS->>RWS: requestWithSize("/files/abc123")
    RWS->>RWS: getAuthHeaders()
    RWS->>FJ: fetchJSON(url, { headers, redactFromResponseBody })
    
    FJ->>API: fetch(url)
    
    alt API Success
        API-->>FJ: 200 OK + JSON
        FJ->>FJ: Measure rawSize (bytes)
        FJ-->>RWS: { data, rawSize }
        RWS-->>FS: { data, rawSize }
    else API Error (429/403)
        API-->>FJ: Error Status
        FJ->>FJ: redactSecrets(body)
        FJ->>FJ: tagError(HttpError, meta)
        FJ-->>RWS: throw HttpError
        RWS->>RWS: getErrorMeta(error)
        RWS-->>FS: throw buildRateLimitMessage / buildForbiddenMessage
    end
```

### fetchJSON Implementation

The `fetchJSON` function provides a robust wrapper around the native `fetch` API:

- **Secret Redaction**: Accepts a `redactFromResponseBody` array to scrub API keys and OAuth tokens from error messages before they are logged or returned to the user [src/utils/fetch-json.ts:16](), [src/utils/fetch-json.ts:137-140]().
- **Size Tracking**: Reads the response as text first to calculate the `rawSize` in bytes before parsing JSON. This allows the system to report data transfer metrics to telemetry [src/utils/fetch-json.ts:87-90]().
- **Error Tagging**: Uses `tagError` to attach metadata (HTTP status, retryability) to errors without losing stack traces [src/utils/fetch-json.ts:78-82]().
- **Proxy Support**: Specifically catches network errors (like `ECONNRESET`) and provides hints about setting `FIGMA_PROXY` or `--proxy` flags [src/utils/fetch-json.ts:92-102]().

**Sources:** [src/utils/fetch-json.ts:59-105](), [src/utils/error-meta.ts:53-59]()

---

## Specialized Error Handling

The system provides targeted feedback for common Figma API failures, helping both users and LLMs resolve access issues.

### Rate Limit (429) Handling
Figma returns detailed headers for rate limits. `buildRateLimitMessage` extracts:
- `retry-after`: Seconds to wait.
- `x-figma-plan-tier`: Guidance based on plan (e.g., Starter/Student).
- `x-figma-rate-limit-type`: Indicates if the limit is due to seat type (Viewer vs Collaborator).
- `x-figma-upgrade-link`: Direct link to resolve the limit.

**Sources:** [src/services/errors/rate-limit.ts:11-38]()

### Forbidden (403) Handling
`buildForbiddenMessage` provides a comprehensive troubleshooting guide when access is denied:
- Checks for missing OAuth scopes (File content: Read).
- Identifies potential proxy/firewall interference based on the `proxyMode`.
- Provides specific instructions for LLMs to explain the failure to the user.

**Sources:** [src/services/errors/forbidden.ts:39-58]()

---

## Image Handling System

The `FigmaService` provides comprehensive image handling capabilities for both image fills (raster images used in designs) and rendered nodes (exported design elements).

### Image URL Retrieval Methods

#### getImageFillUrls
Retrieves download URLs for all image fills used in a file. These are Figma's internal hash-based image references.
- Endpoint: `GET /v1/files/{fileKey}/images`
- [src/services/figma.ts:122-126]()

#### getNodeRenderUrls
Retrieves download URLs for rendered node images (PNG or SVG exports).
- Supports `pngScale` (default 2) and `svgOptions` (outline text, simplify stroke).
- Endpoint: `GET /images/{fileKey}?ids=...&format=...`
- [src/services/figma.ts:133-157]()

### Image Download Pipeline

The `downloadImages` method coordinates fetching URLs and executing the local download/processing pipeline.

```mermaid
flowchart TD
    Start["downloadImages(items)"] --> Separate["Separate Items:<br/>Fills vs. Nodes"]
    
    Separate --> Fills["Image Fills"]
    Separate --> Nodes["Render Nodes"]
    
    Fills --> GetFillURLs["getImageFillUrls()"]
    Nodes --> GetNodeURLs["getNodeRenderUrls()"]
    
    GetFillURLs --> Process["downloadAndProcessImage()"]
    GetNodeURLs --> Process
    
    Process --> Result["ImageProcessingResult[]"]
```

**Key Implementation Details:**
- **Image Fills**: Downloads static images and animated GIFs based on `imageRef` or `gifRef` [src/services/figma.ts:200-215]().
- **Rendered Nodes**: Downloads nodes as PNG or SVG based on the provided `fileName` extension [src/services/figma.ts:217-258]().
- **Post-Processing**: Supports cropping via `cropTransform` matrices and dimension extraction [src/services/figma.ts:178-180]().

**Sources:** [src/services/figma.ts:170-265](), [src/utils/image-processing.ts:8]()

---

## Utility Functions

### Figma URL Parsing
The `parseFigmaUrl` utility extracts the `fileKey` and `nodeId` from standard Figma browser URLs. It automatically converts URL-encoded node IDs (using dashes) to API-compatible IDs (using colons).
- [src/utils/figma-url.ts:10-31]()

### Error Metadata
The `tagError` and `getErrorMeta` functions manage structured metadata attached to errors via a `Symbol` key. This allows the system to pass information like `phase` (e.g., "fetch", "simplify") or `is_retryable` through the call stack without polluting the error message.
- [src/utils/error-meta.ts:36-83]()

**Sources:** [src/utils/figma-url.ts:10-31](), [src/utils/error-meta.ts:1-84]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extractors/design-extractor.ts](src/extractors/design-extractor.ts)
- [src/extractors/finalize.ts](src/extractors/finalize.ts)
- [src/services/get-figma-data-metrics.ts](src/services/get-figma-data-metrics.ts)
- [src/tests/finalize.test.ts](src/tests/finalize.test.ts)

</details>



## Purpose and Scope

The Data Processing Pipeline is the core engine of the Figma-Context-MCP server. It transforms the verbose, deeply nested JSON structure returned by the Figma REST API into a simplified, deduplicated, and AI-optimized format called `SimplifiedDesign`. 

The pipeline follows a **fetch → walk → simplify → deduplicate → format** sequence. It reduces payload size by up to 90% compared to raw Figma data while preserving the semantic layout and styling information necessary for an LLM to generate high-fidelity code.

For details on the modular extractor architecture, see [Extraction System](#3.4.1). For information on CSS conversion and style transformers, see [Data Transformers](#3.4.2). For image asset handling, see [Image Processing](#3.4.3).

**Sources**: [src/extractors/design-extractor.ts:18-54](), [src/services/get-figma-data-metrics.ts:5-49]()

## Pipeline Architecture

The pipeline coordinates multiple subsystems to process design data. The entry point is `simplifyRawFigmaObject` [src/extractors/design-extractor.ts:18-22](), which manages the transition from raw API responses to the final serialized output.

### Overall Data Flow

**Diagram: Data Processing Pipeline Flow**

```mermaid
graph TD
    RawAPI["Raw Figma API JSON<br/>(GetFileResponse)"]
    Parse["parseAPIResponse()<br/>src/extractors/design-extractor.ts"]
    NodeWalker["extractFromDesign()<br/>src/extractors/node-walker.ts"]
    Extractors["ExtractorFn[]<br/>(layout, text, visuals)"]
    Finalize["finalizeDesign()<br/>src/extractors/finalize.ts"]
    Output["SimplifiedDesign<br/>(nodes, globalVars, elements)"]

    RawAPI --> Parse
    Parse --> NodeWalker
    NodeWalker -- "Calls per node" --> Extractors
    Extractors -- "Accumulate" --> NodeWalker
    NodeWalker --> Finalize
    Finalize --> Output

    subgraph "Stage 1: Extraction Walk"
        NodeWalker
        Extractors
    end

    subgraph "Stage 2: Global Optimization"
        Finalize
        Dedup["Deduplicate Elements"]
        Hoisting["Style Hoisting"]
        Finalize --> Dedup
        Finalize --> Hoisting
    end
```

**Sources**: [src/extractors/design-extractor.ts:18-54](), [src/extractors/finalize.ts:35-53]()

## Stage 1: Initial Parsing and Extraction

The pipeline begins by normalizing the Figma API response. Since Figma returns different structures for full files versus specific nodes, `parseAPIResponse` [src/extractors/design-extractor.ts:59-110]() aggregates components, styles, and nodes into a consistent internal format.

### Single-Pass Extraction
The core extraction is performed by `extractFromDesign` [src/extractors/design-extractor.ts:28-32](). It performs a single tree traversal, applying a suite of `ExtractorFn` functions to each node. This architecture ensures that even as more features (like variables or auto-layout) are added, the performance remains $O(n)$ relative to the number of nodes.

| Component | Role |
|-----------|------|
| `nodeExtractors` | An array of functions (e.g., `layoutExtractor`) that mutate a node's simplified representation [src/extractors/design-extractor.ts:20](). |
| `traversalState` | Tracks shared state like `namedStyleKeys` and `componentPropertyDefinitions` during the walk [src/extractors/design-extractor.ts:31](). |
| `globalVars` | A registry of styles (fills, strokes, effects) accumulated during the walk [src/extractors/design-extractor.ts:30](). |

**Sources**: [src/extractors/design-extractor.ts:28-54](), [src/extractors/node-walker.ts:1-50]()

## Stage 2: Post-Walk Optimization (Finalization)

Some optimizations require global knowledge of the tree that a single-pass walker cannot provide. The `finalizeDesign` function [src/extractors/finalize.ts:35-53]() performs two critical transformations after the initial walk is complete.

### 1. Count-Gated Style Hoisting
The system tracks how many times each style is used.
- **Single-use styles**: Are inlined directly back into the node to reduce indirection [src/extractors/finalize.ts:73-117]().
- **Multi-use styles**: Remain in `globalVars` as shared references to save space [src/extractors/finalize.ts:94]().
- **Named styles**: Styles explicitly named by designers in Figma are always kept hoisted to preserve design system intent [src/extractors/finalize.ts:83-93]().

### 2. Element Templating (Deduplication)
If multiple subtrees are structurally identical (e.g., items in a long list), the pipeline hashes their "bodies" [src/extractors/finalize.ts:135-158]().
- Identical bodies are moved to a global `elements` table [src/extractors/finalize.ts:149-154]().
- The original nodes are replaced with a lightweight `template` reference [src/extractors/finalize.ts:20]().
- Per-instance data like `id` and `name` are preserved [src/extractors/finalize.ts:97-99]().

**Diagram: Bridging Code Entities to Logic**

```mermaid
graph LR
    subgraph "Code Entity Space"
        F_Design["finalizeDesign()<br/>src/extractors/finalize.ts"]
        F_Inline["inlineSingleUseStyles()<br/>src/extractors/finalize.ts"]
        F_Dedup["deduplicateElements()<br/>src/extractors/finalize.ts"]
        T_Simp["SimplifiedNode<br/>src/extractors/types.ts"]
    end

    subgraph "Natural Language Logic"
        Step1["1. Count every style reference"]
        Step2["2. Move single-use styles to nodes"]
        Step3["3. Hash node bodies for repetition"]
        Step4["4. Replace bodies with template IDs"]
    end

    F_Design --> Step1
    F_Inline --> Step2
    F_Dedup --> Step3
    Step3 --> Step4
    Step4 --> T_Simp
```

**Sources**: [src/extractors/finalize.ts:5-34](), [src/tests/finalize.test.ts:18-102]()

## Pipeline Metrics and Telemetry

The pipeline includes a measurement phase to provide feedback on the complexity of the design being processed. The `measureSimplifiedDesign` function [src/services/get-figma-data-metrics.ts:89-145]() walks the final tree to collect statistics.

| Metric | Code Pointer | Description |
|--------|--------------|-------------|
| **Raw Node Count** | [src/services/get-figma-data-metrics.ts:12]() | Total nodes in the original Figma response. |
| **Simplified Node Count** | [src/services/get-figma-data-metrics.ts:17]() | Total nodes after filtering and SVG collapsing. |
| **Image Node Count** | [src/services/get-figma-data-metrics.ts:38]() | Nodes that require image asset downloads. |
| **Max Depth** | [src/services/get-figma-data-metrics.ts:21]() | The deepest nesting level of the simplified tree. |

**Sources**: [src/services/get-figma-data-metrics.ts:5-49](), [src/services/get-figma-data-metrics.ts:89-145]()

## Output Transformation

The final step in the pipeline is serialization. The `SimplifiedDesign` object is typically converted to YAML or JSON for the AI client. During this phase:
1. **Component Property Resolution**: Component instances are matched against their definitions to provide human-readable property names [src/extractors/design-extractor.ts:46-50]().
2. **Double Indirection Collapse**: If a style is used only by instances of a single deduplicated template, it is inlined into the template body to further simplify the output [src/extractors/finalize.ts:161-165]().

**Sources**: [src/extractors/design-extractor.ts:43-53](), [src/extractors/finalize.ts:31-33]()

---

# Page: Extraction System

# Extraction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extractors/built-in.ts](src/extractors/built-in.ts)
- [src/extractors/index.ts](src/extractors/index.ts)
- [src/extractors/node-walker.ts](src/extractors/node-walker.ts)
- [src/extractors/types.ts](src/extractors/types.ts)
- [src/tests/tree-walker.test.ts](src/tests/tree-walker.test.ts)
- [src/transformers/component.ts](src/transformers/component.ts)

</details>



## Purpose and Scope

The Extraction System provides a flexible, composable architecture for selectively extracting data from Figma design files. This system enables optimization of LLM context windows by allowing clients to specify exactly which properties they need—layout only, text content only, visual styles only, or any combination thereof.

This page covers the extractor architecture, built-in extractors, global variable deduplication, and post-processing optimizations. For information about how extracted data is transformed into CSS-compatible formats, see **3.4.2 Data Transformers**. For the overall data processing flow, see **3.4 Data Processing Pipeline**.

**Sources:** [src/extractors/types.ts:92-103](), [src/extractors/index.ts:1-34]()

---

## System Overview

The Extraction System operates as a **single-pass tree traversal** with pluggable extractor functions. Instead of extracting all data unconditionally, clients compose an array of `ExtractorFn` functions that run during traversal, each appending its relevant data to the output node.

This design enables:
- **Context optimization**: Extract only what the LLM needs for a specific task.
- **Single tree walk**: All extractors run in one pass, regardless of how many are active.
- **Composability**: Mix and match extractors for domain-specific use cases.
- **Extensibility**: Add custom extractors without modifying core logic.

### Single-Pass Extraction Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        FigmaNode["FigmaDocumentNode<br/>from @figma/rest-api-spec"]
        ExtractorConfig["ExtractorFn[]<br/>e.g., allExtractors<br/>or [layoutExtractor, textExtractor]"]
    end
    
    subgraph "extractFromDesign Function"
        InitContext["Initialize TraversalContext<br/>globalVars = {styles: {}}"]
        TraverseTree["processNodeWithExtractors()<br/>Recursive single-pass traversal"]
    end
    
    subgraph "Per-Node Processing"
        CreateResult["Create SimplifiedNode<br/>{id, type, name}"]
        ApplyExtractors["Apply each ExtractorFn<br/>in sequence"]
        ProcessChildren["Recursively process children"]
        AfterChildren["Call afterChildren callback<br/>e.g., collapseSvgContainers"]
    end
    
    subgraph "Built-in Extractors"
        LayoutE["layoutExtractor<br/>buildSimplifiedLayout"]
        TextE["textExtractor<br/>buildFormattedText, extractTextStyle"]
        VisualsE["visualsExtractor<br/>parsePaint, buildSimplifiedStrokes"]
        ComponentE["componentExtractor<br/>simplifyComponentProperties"]
    end
    
    subgraph "Shared State"
        GlobalVars["GlobalVars.styles<br/>Record<string, StyleTypes>"]
        ParentRef["TraversalContext.parent<br/>FigmaDocumentNode"]
    end
    
    subgraph "Output"
        SimplifiedDesign["SimplifiedDesign<br/>{nodes, globalVars, elements}"]
    end
    
    FigmaNode --> TraverseTree
    ExtractorConfig --> TraverseTree
    TraverseTree --> InitContext
    InitContext --> CreateResult
    
    CreateResult --> ApplyExtractors
    ApplyExtractors --> LayoutE
    ApplyExtractors --> TextE
    ApplyExtractors --> VisualsE
    ApplyExtractors --> ComponentE
    
    LayoutE -->|"mutates result"| CreateResult
    TextE -->|"mutates result"| CreateResult
    VisualsE -->|"mutates result"| CreateResult
    ComponentE -->|"mutates result"| CreateResult
    
    LayoutE -->|"uses findOrCreateVar"| GlobalVars
    TextE -->|"uses registerStyle"| GlobalVars
    VisualsE -->|"uses registerStyle"| GlobalVars
    
    LayoutE -->|"references"| ParentRef
    
    ApplyExtractors --> ProcessChildren
    ProcessChildren --> AfterChildren
    AfterChildren --> SimplifiedDesign
```

**Key Functions:**
- `extractFromDesign()`: Entry point for extraction pipeline [src/extractors/node-walker.ts:36-67]().
- `processNodeWithExtractors()`: Recursive single-pass traversal implementation [src/extractors/node-walker.ts:72-139]().
- `findOrCreateVar()`: Content-addressed deduplication of styles [src/extractors/built-in.ts:61-88]().
- `registerStyle()`: Registers a style, preferring Figma named styles when available [src/extractors/built-in.ts:94-111]().
- `collapseSvgContainers()`: Post-processing optimization [src/extractors/built-in.ts:285-305]().

**Sources:** [src/extractors/node-walker.ts:36-139](), [src/extractors/built-in.ts:61-111](), [src/extractors/built-in.ts:285-305]()

---

## Core Architecture

### ExtractorFn Type

An `ExtractorFn` is a function that receives a Figma node, the output object being built, and shared context, then mutates the output object to add extracted properties:

```typescript
export type ExtractorFn = (
  node: FigmaDocumentNode,
  result: SimplifiedNode,
  context: TraversalContext,
) => void;
```

**Parameters:**
- `node`: Raw Figma node from the REST API [src/extractors/types.ts:99]().
- `result`: Partially built `SimplifiedNode` that the extractor mutates [src/extractors/types.ts:100]().
- `context`: Shared traversal context containing `globalVars`, `parent`, and `traversalState` [src/extractors/types.ts:101]().

**Sources:** [src/extractors/types.ts:92-103]()

### TraversalContext and State

The `TraversalContext` provides the environment for the walk, while `TraversalState` holds mutable counters and caches that persist across the entire run.

```mermaid
graph LR
    subgraph "TraversalContext (src/extractors/types.ts)"
        GlobalVars["globalVars: GlobalVars"]
        Parent["parent?: FigmaDocumentNode"]
        TState["traversalState: TraversalState"]
        NodeCount["nodeCounter: NodeCounter"]
        
        subgraph "GlobalVars"
            Styles["styles: Record<string, StyleTypes>"]
        end
        
        subgraph "TraversalState"
            CompPropDefs["componentPropertyDefinitions"]
            TSCount["tsCounter: number"]
            NamedKeys["namedStyleKeys: Set<string>"]
        end
    end
    
    Styles -->|"Deduplicated"| LayoutV["layout_*"]
    Styles -->|"Deduplicated"| StyleV["style_*"]
    Styles -->|"Deduplicated"| FillV["fill_*"]
    Styles -->|"Deduplicated"| TSV["ts1, ts2..."]
```

**Key Components:**
- `globalVars.styles`: A record of all hoisted styles. Keyed by content hash or named style ID [src/extractors/types.ts:20-22]().
- `traversalState.tsCounter`: Sequential counter for inline text-style overrides (`ts1`, `ts2`) to keep references short in markdown [src/extractors/types.ts:50-55]().
- `traversalState.namedStyleKeys`: Tracks which keys in `globalVars` represent intentional design system styles to prevent them from being inlined during finalization [src/extractors/types.ts:57-63]().
- `nodeCounter`: Used to yield the event loop every 100 nodes via `maybeYield()` to prevent blocking [src/extractors/node-walker.ts:18-25]().

**Sources:** [src/extractors/types.ts:20-64](), [src/extractors/node-walker.ts:18-25]()

---

## Built-in Extractors

### layoutExtractor

Extracts positioning, sizing, and flexbox/grid properties by calling `buildSimplifiedLayout()` and storing the result in `globalVars`.

**Implementation:** [src/extractors/built-in.ts:116-121]()

**Key behaviors:**
- Uses `context.parent` to determine alignment behavior relative to the parent container [src/extractors/built-in.ts:117]().
- Deduplicates layout objects with identical properties using `findOrCreateVar` with the `layout` prefix [src/extractors/built-in.ts:119]().
- Only hoists to `globalVars` if the layout contains meaningful properties (more than just one key) [src/extractors/built-in.ts:118]().

**Sources:** [src/extractors/built-in.ts:116-121](), [src/transformers/layout.ts:1-20]()

### textExtractor

Extracts text content and typography styles.

**Implementation:** [src/extractors/built-in.ts:149-169]()

**Key behaviors:**
- For `TEXT` nodes, it uses `buildFormattedText()` which handles markdown formatting and per-character style overrides [src/extractors/built-in.ts:152-153]().
- Inline overrides are registered via `registerInlineTextStyle()`, which uses short `tsN` IDs for token efficiency [src/extractors/built-in.ts:134-144]().
- Base typography is registered via `registerStyle()`, which prefers Figma named styles [src/extractors/built-in.ts:166]().

**Sources:** [src/extractors/built-in.ts:149-169](), [src/transformers/text.ts:11-17]()

### visualsExtractor

Extracts fills, strokes, effects, opacity, and border radius.

**Implementation:** [src/extractors/built-in.ts:174-232]()

**Key behaviors:**
- **Fill Collapsing**: An all-solid stack of fills is collapsed into a single resolved color to remove layer-order ambiguity for LLMs [src/extractors/built-in.ts:183-185]().
- **Style Deduplication**: Uses `registerStyle` for fills and effects. Note that strokes use the `fill` prefix because stroke colors are structurally identical to fills in Figma [src/extractors/built-in.ts:197]().
- **Border Radius**: Converts complex corner radii into a simplified CSS-like string [src/extractors/built-in.ts:226-231]().
- **Visibility**: Only processes visible fills/strokes via `isVisible` filter [src/extractors/built-in.ts:181]().

**Sources:** [src/extractors/built-in.ts:174-232](), [src/transformers/style.ts:9-10]()

### componentExtractor

Extracts component definitions and instance property values.

**Implementation:** [src/extractors/built-in.ts:237-257]()

**Key behaviors:**
- For `COMPONENT` and `COMPONENT_SET` nodes, it simplifies property definitions using `simplifyPropertyDefinitions()` [src/extractors/built-in.ts:238-243]().
- For `INSTANCE` nodes, it maps property values via `simplifyComponentProperties()` and property references via `simplifyPropertyReferences()` [src/extractors/built-in.ts:246-256]().
- Properties are stripped of their `#nodeId` suffix (e.g., "On Sale#341:0" becomes "On Sale") for readability [src/transformers/component.ts:28-31]().

**Sources:** [src/extractors/built-in.ts:237-257](), [src/transformers/component.ts:1-86]()

---

## Convenience Combinations

The system provides pre-composed extractor arrays for common use cases.

| Export | Extractors Included | Use Case |
| :--- | :--- | :--- |
| `allExtractors` | Layout, Text, Visuals, Component | Default full extraction [src/extractors/built-in.ts:262]() |
| `layoutAndText` | Layout, Text | Structural and content analysis [src/extractors/built-in.ts:267]() |
| `contentOnly` | Text | Copywriting and SEO audits [src/extractors/built-in.ts:272]() |
| `visualsOnly` | Visuals | Design system and styling audits [src/extractors/built-in.ts:277]() |
| `layoutOnly` | Layout | Pure layout/wireframe analysis [src/extractors/built-in.ts:282]() |

**Sources:** [src/extractors/built-in.ts:259-283]()

---

## Style Deduplication and Hoisting

The system uses a `WeakMap` based caching mechanism to deduplicate styles within a single extraction run.

### findOrCreateVar Logic
1. **Serialization**: The style value is serialized using `stableStringify` [src/extractors/built-in.ts:63]().
2. **Hashing**: A SHA-1 hash of the stringified value is created [src/extractors/built-in.ts:70]().
3. **Collision Guard**: The hash is truncated to 8 characters. If a collision occurs (the ID is already taken by a different value), the truncation length is increased until the ID is unique [src/extractors/built-in.ts:78-83]().
4. **Hoisting**: The value is stored in `globalVars.styles` and the ID is returned to the node [src/extractors/built-in.ts:85-87]().

**Sources:** [src/extractors/built-in.ts:28-88]()

---

## SVG Container Collapsing

The `collapseSvgContainers` function is an `afterChildren` hook that simplifies the tree by identifying containers that contain only vector data.

**Implementation:** [src/extractors/built-in.ts:285-305]()

### Eligible Types
A node is considered "SVG-eligible" if its type is one of: `IMAGE-SVG`, `VECTOR`, `BOOLEAN_OPERATION`, `STAR`, `LINE`, `ELLIPSE`, `REGULAR_POLYGON`, or `RECTANGLE` [src/extractors/built-in.ts:260]().

### Logic
- If a `FRAME`, `GROUP`, or `INSTANCE` has children, and **every** child is SVG-eligible, the container is collapsed [src/extractors/built-in.ts:290-296]().
- The container's `type` is changed to `IMAGE-SVG` [src/extractors/built-in.ts:299]().
- The `children` array is emptied, effectively pruning the vector sub-tree from the final output [src/extractors/built-in.ts:300]().

**Sources:** [src/extractors/built-in.ts:285-305](), [src/extractors/built-in.ts:260]()

---

# Page: Data Transformers

# Data Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tests/effects.test.ts](src/tests/effects.test.ts)
- [src/tests/gradient.test.ts](src/tests/gradient.test.ts)
- [src/tests/layout-alignment.test.ts](src/tests/layout-alignment.test.ts)
- [src/tests/rich-text.test.ts](src/tests/rich-text.test.ts)
- [src/transformers/effects.ts](src/transformers/effects.ts)
- [src/transformers/layout.ts](src/transformers/layout.ts)
- [src/transformers/layout/common.ts](src/transformers/layout/common.ts)
- [src/transformers/layout/flex.ts](src/transformers/layout/flex.ts)
- [src/transformers/layout/grid.ts](src/transformers/layout/grid.ts)
- [src/transformers/style.ts](src/transformers/style.ts)
- [src/transformers/style/color.ts](src/transformers/style/color.ts)
- [src/transformers/style/gradient.ts](src/transformers/style/gradient.ts)
- [src/transformers/style/image.ts](src/transformers/style/image.ts)
- [src/transformers/text.ts](src/transformers/text.ts)

</details>



## Purpose and Scope

Data transformers convert raw Figma properties into CSS-compatible and web-friendly formats optimized for AI consumption. While extractors (see [Extraction System:3.4.1]()) determine *which* properties to include in the simplified output, transformers handle the *how* — translating Figma's design-tool-oriented data structures into formats that map directly to web technologies.

The transformer system consists of several specialized modules:
- **Layout Transformers** ([src/transformers/layout.ts](), [src/transformers/layout/flex.ts](), [src/transformers/layout/grid.ts]()): Convert Figma's layout and sizing properties into CSS flexbox and grid equivalents.
- **Style Transformers** ([src/transformers/style.ts](), [src/transformers/style/color.ts](), [src/transformers/style/gradient.ts](), [src/transformers/style/image.ts]()): Convert visual properties (colors, gradients, images, strokes) into CSS-compatible formats.
- **Text Transformers** ([src/transformers/text.ts]()): Handle typography, font metrics, and rich-text markdown conversion.
- **Effects Transformers** ([src/transformers/effects.ts]()): Convert shadows and blurs into CSS `box-shadow`, `filter`, and `backdrop-filter`.

**Sources:** [src/transformers/layout.ts:21-34](), [src/transformers/style.ts:46-76](), [src/transformers/text.ts:58-97](), [src/transformers/effects.ts:18-60]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Input Layer"
        RawFigma["Raw Figma Node<br/>(FigmaDocumentNode)"]
    end
    
    subgraph "Transformer Layer"
        LayoutTrans["Layout Transformers<br/>src/transformers/layout.ts"]
        StyleTrans["Style Transformers<br/>src/transformers/style.ts"]
        TextTrans["Text Transformers<br/>src/transformers/text.ts"]
        EffectTrans["Effect Transformers<br/>src/transformers/effects.ts"]
        
        subgraph "Layout Logic"
            BuildLayout["buildSimplifiedLayout()"]
            GridLogic["layout/grid.ts"]
            FlexLogic["layout/flex.ts"]
        end
        
        subgraph "Style Logic"
            ParsePaint["parsePaint()"]
            Flatten["flattenSolidFills()"]
            Gradient["convertGradientToCss()"]
        end
    end
    
    subgraph "Output Layer"
        SimplifiedLayout["SimplifiedLayout<br/>(mode, gap, sizing)"]
        SimplifiedFill["SimplifiedFill<br/>(Hex, RGBA, Image, Gradient)"]
        SimplifiedText["SimplifiedTextStyle<br/>(fontFamily, markdown text)"]
        SimplifiedEffects["SimplifiedEffects<br/>(boxShadow, filter)"]
    end
    
    RawFigma --> LayoutTrans
    RawFigma --> StyleTrans
    RawFigma --> TextTrans
    RawFigma --> EffectTrans
    
    LayoutTrans --> BuildLayout
    BuildLayout --> GridLogic
    BuildLayout --> FlexLogic
    
    StyleTrans --> ParsePaint
    ParsePaint --> Flatten
    ParsePaint --> Gradient
    
    BuildLayout --> SimplifiedLayout
    ParsePaint --> SimplifiedFill
    TextTrans --> SimplifiedText
    EffectTrans --> SimplifiedEffects
```

**Diagram: Transformer Architecture**

The transformer layer sits between raw Figma API data and the simplified output. It resolves design-tool abstractions (like "Layout Grow") into developer-friendly concepts (like "flex-grow" or "fill").

**Sources:** [src/transformers/layout.ts:21-34](), [src/transformers/style.ts:84-153](), [src/transformers/text.ts:58-97](), [src/transformers/effects.ts:18-60]()

---

## Layout Transformers

Layout transformers convert Figma's layout system into CSS flexbox and grid equivalents. The primary entry point is `buildSimplifiedLayout` ([src/transformers/layout.ts:21-34]()).

### SimplifiedLayout Interface
The `SimplifiedLayout` interface ([src/transformers/layout/common.ts:9-53]()) defines the output structure:

| Property | Type | Description |
|----------|------|-------------|
| `mode` | `"none" \| "row" \| "column" \| "grid"` | Mapped from Figma's `layoutMode` [src/transformers/layout/common.ts:83-99]() |
| `justifyContent` | `string` | Primary axis alignment [src/transformers/layout/flex.ts:32-46]() |
| `alignItems` | `string` | Cross axis alignment [src/transformers/layout/flex.ts:48-81]() |
| `gap` | `string` | CSS shorthand for `itemSpacing` and `counterAxisSpacing` [src/transformers/layout/flex.ts:11-30]() |
| `sizing` | `{horizontal, vertical}` | Maps `FIXED`, `FILL`, `HUG` to simplified strings [src/transformers/layout/common.ts:55-62]() |
| `gridTemplateColumns` | `string` | Direct mapping for CSS Grid containers [src/transformers/layout.ts:70-71]() |

### Grid and Flex Logic
- **Flexbox**: `buildFlexGap` ([src/transformers/layout/flex.ts:11-30]()) handles the conversion of Figma spacing into CSS `gap`. It intelligently collapses equal values and handles wrap-aware spacing.
- **Grid**: `buildGridChildPositioning` ([src/transformers/layout/grid.ts:38-66]()) calculates `grid-column` and `grid-row` spans and offsets. It also supports `computeGridChildOrder` ([src/transformers/layout/grid.ts:102-140]()) to reorder children from Figma's z-order into anchor-based reading order.

**Sources:** [src/transformers/layout.ts:21-87](), [src/transformers/layout/common.ts:9-186](), [src/transformers/layout/flex.ts:11-81](), [src/transformers/layout/grid.ts:38-140]()

---

## Style Transformers

Style transformers handle colors, paints, and strokes. A key feature is `flattenSolidFills` ([src/transformers/style/color.ts:92-111]()), which collapses a stack of multiple solid paints into a single resolved color using source-over alpha compositing ([src/transformers/style/color.ts:68-73]()).

### Paint Dispatcher
The `parsePaint` function ([src/transformers/style.ts:84-153]()) routes raw paints to specialized handlers:
- **Solid**: Converted via `convertColor` ([src/transformers/style/color.ts:17-29]()) or `formatRGBAColor` ([src/transformers/style/color.ts:38-46]()).
- **Image**: Handled by `translateScaleMode` ([src/transformers/style/image.ts:96-154]()) to determine if it should be an `<img>` tag or `background-image`.
- **Gradient**: Processed by `convertGradientToCss` ([src/transformers/style/gradient.ts:240-270]()).

### Gradient Geometry
Figma linear gradients are mapped to CSS using `findExtendedLineIntersections` ([src/transformers/style/gradient.ts:106-159]()). This function finds where the Figma gradient line intersects the element's bounding box to ensure the CSS `linear-gradient` angle and stops match the design exactly.

**Sources:** [src/transformers/style.ts:84-153](), [src/transformers/style/color.ts:92-111](), [src/transformers/style/gradient.ts:43-101](), [src/transformers/style/image.ts:96-154]()

---

## Text Transformers

The text system handles both global node styles and inline rich-text overrides.

### Typography
`extractTextStyle` ([src/transformers/text.ts:58-97]()) converts Figma's `TypeStyle` into a simplified object.
- **Line Height**: `formatLineHeight` ([src/transformers/text.ts:134-155]()) preserves units (px vs em) and handles Figma's `INTRINSIC_%` (Auto) by omitting it.
- **Letter Spacing**: Converted to `em` units for responsiveness [src/transformers/text.ts:67-70]().

### Rich Text and Markdown
`buildFormattedText` ([src/transformers/text.ts:182-256]()) traverses character runs to generate markdown:
- **Bold/Italic**: Mapped to `**` and `*` [src/transformers/text.ts:214-222]().
- **Hyperlinks**: Mapped to `[text](url)` [src/transformers/text.ts:233-237]().
- **Complex Styles**: Styles that cannot be represented in markdown (e.g., color changes, font size shifts) are wrapped in custom tokens like `{ts1}text{/ts1}` [src/transformers/text.ts:240-244](). These refer to style deltas stored in `globalVars`.

**Sources:** [src/transformers/text.ts:58-97](), [src/transformers/text.ts:134-155](), [src/transformers/text.ts:182-256]()

---

## Effects Transformers

The `buildSimplifiedEffects` function ([src/transformers/effects.ts:18-60]()) handles shadows and blurs.

### Shadows
- **Drop Shadows**: Mapped to `box-shadow` (or `text-shadow` for text nodes) [src/transformers/effects.ts:62-64]().
- **Inner Shadows**: Mapped using the `inset` keyword [src/transformers/effects.ts:66-68]().

### Blurs
- **Layer Blur**: Mapped to CSS `filter: blur()` [src/transformers/effects.ts:36-39]().
- **Background Blur**: Mapped to CSS `backdrop-filter: blur()` [src/transformers/effects.ts:42-45]().
- **Radius Scaling**: Figma's blur radius is halved to match CSS rendering [src/transformers/effects.ts:70-75]().

**Sources:** [src/transformers/effects.ts:18-60](), [src/transformers/effects.ts:70-75]()

---

## Data Flow: Node to Simplified Representation

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["'A red button with 16px padding'"]
    end

    subgraph "Code Entity Space"
        FigmaNode["FigmaDocumentNode<br/>(type: 'FRAME')"]
        
        subgraph "Transformers"
            Layout["buildSimplifiedLayout()<br/>src/transformers/layout.ts"]
            Style["buildSimplifiedStrokes()<br/>src/transformers/style.ts"]
            Effect["buildSimplifiedEffects()<br/>src/transformers/effects.ts"]
        end
        
        Simplified["SimplifiedNode<br/>(JSON/YAML)"]
    end

    User -.-> FigmaNode
    FigmaNode --> Layout
    FigmaNode --> Style
    FigmaNode --> Effect
    Layout --> Simplified
    Style --> Simplified
    Effect --> Simplified
```

**Diagram: Transformation Pipeline**

**Sources:** [src/transformers/layout.ts:21-34](), [src/transformers/style.ts:46-57](), [src/transformers/effects.ts:18-60]()

---

# Page: Image Processing

# Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/download-figma-images.ts](src/services/download-figma-images.ts)
- [src/services/figma.ts](src/services/figma.ts)
- [src/tests/image-processing.test.ts](src/tests/image-processing.test.ts)
- [src/utils/image-processing.ts](src/utils/image-processing.ts)

</details>



## Purpose and Scope

This document describes the image processing system in `figma-developer-mcp`, which handles downloading, cropping, and metadata extraction for images from Figma files. The system processes both image fills (raster images used as node backgrounds) and rendered nodes (vector graphics or flattened layers exported as images), applying post-processing transformations to match Figma's display using a Jimp-based pipeline.

For information about the MCP tool interface that exposes this functionality, see [MCP Tools](). For details on the FigmaService layer that coordinates API requests, see [Figma Integration]().

**Sources:** [src/services/figma.ts:160-181](), [src/utils/image-processing.ts:142-149]()

## Image Types and Sources

The image processing system handles two distinct categories of images from Figma:

### Image Fills vs Rendered Nodes

| Image Type | Source | Identification | API Endpoint | Common Use Cases |
|------------|--------|----------------|--------------|------------------|
| **Image Fills** | Raster images used as fills | `imageRef` property | `/files/{fileKey}/images` [src/services/figma.ts:123]() | Background images, photos, patterns |
| **Rendered Nodes** | Vector or mixed nodes exported | `nodeId` property | `/images/{fileKey}` [src/services/figma.ts:143]() | Icons, components, complex graphics |

### Format Support

The system supports two output formats with different processing characteristics:

- **PNG/JPEG/GIF**: Raster formats processed via `Jimp`. PNGs have configurable scale (`pngScale` parameter, default 2x). [src/services/figma.ts:142-143]()
- **SVG Images**: Vector format with text outlining and stroke simplification options. SVGs bypass Jimp processing as they are text-based. [src/utils/image-processing.ts:161-162]()

**Sources:** [src/services/figma.ts:133-157](), [src/utils/image-processing.ts:8-14]()

```mermaid
graph TB
    subgraph "Figma API Sources"
        Fills["Image Fills (imageRef)"]
        Renders["Rendered Nodes (nodeId)"]
    end
    
    subgraph "FigmaService Router"
        FillUrls["getImageFillUrls()"]
        RenderUrls["getNodeRenderUrls()"]
    end
    
    subgraph "Format Logic"
        PNG["Raster Path (.png, .jpg, .gif)"]
        SVG["Vector Path (.svg)"]
    end
    
    subgraph "Pipeline"
        Process["downloadAndProcessImage()"]
    end
    
    Fills --> FillUrls
    Renders --> RenderUrls
    
    FillUrls --> Process
    RenderUrls --> PNG
    RenderUrls --> SVG
    
    PNG --> Process
    SVG --> Process
    
    Process --> Output["Local File System + Metadata"]
```

**Sources:** [src/services/figma.ts:170-202](), [src/utils/image-processing.ts:142-155]()

## Processing Pipeline

The image processing pipeline executes several stages to transform Figma image URLs into local files with associated metadata. It uses `Jimp` for raster manipulation.

```mermaid
graph LR
    subgraph "Input: downloadAndProcessImage()"
        FileName["fileName"]
        ImageURL["imageUrl"]
        CropFlag["needsCropping"]
        Transform["cropTransform"]
    end
    
    subgraph "Download Stage"
        Fetch["downloadFigmaImage()"]
    end
    
    subgraph "Jimp Processing Pipeline"
        Read["Jimp.read()"]
        Dim["getImageDimensions()"]
        Crop["applyCropTransform()"]
        Write["image.write()"]
    end
    
    subgraph "SVG Path"
        Parse["parseSvgDimensions()"]
    end
    
    FileName --> Fetch
    ImageURL --> Fetch
    Fetch --> Read
    Fetch --> Parse
    
    Read --> Dim
    CropFlag --> Crop
    Transform --> Crop
    Crop --> Write
    
    Write --> Result["ImageProcessingResult"]
    Parse --> Result
```

**Sources:** [src/utils/image-processing.ts:142-200]()

### Pipeline Stages

1. **URL Fetching**: Downloads the raw image from Figma's CDN using `downloadFigmaImage`. [src/utils/image-processing.ts:155]()
2. **SVG Handling**: If the file is an SVG, it reads intrinsic dimensions from the markup using `parseSvgDimensions` and skips raster processing. [src/utils/image-processing.ts:161-174]()
3. **Metadata Extraction**: For rasters, `getImageDimensions` reads the width and height using `Jimp`. [src/utils/image-processing.ts:177]()
4. **Cropping**: If `needsCropping` is true, `applyCropTransform` uses Figma's 2x3 matrix to calculate and apply a crop region. [src/utils/image-processing.ts:16-58]()
5. **File Writing**: Processed images are saved (overwriting the original download) to the local path. [src/utils/image-processing.ts:51]()

**Sources:** [src/utils/image-processing.ts:155-185]()

## Cropping and Transform Handling

Figma uses a transformation matrix to define how an image fill is positioned within its container (e.g., when "Fill" or "Crop" mode is used).

### Transform Matrix Interpretation

The `applyCropTransform` function extracts the visible portion of the image based on the `Transform` matrix `[[scaleX, skewX, translateX], [skewY, scaleY, translateY]]`. [src/utils/image-processing.ts:24-27]()

- **scaleX/scaleY**: Represent the percentage of the original image visible in the container (0.0 to 1.0).
- **translateX/translateY**: Represent the offset of the visible area relative to the image size.

**Sources:** [src/utils/image-processing.ts:32-43]()

```mermaid
graph TD
    Matrix["Transform Matrix<br/>cropTransform: [[sX, 0, tX], [0, sY, tY]]"]
    Image["Jimp Image Instance"]
    
    Calc["Calculate Region:<br/>left = tX * width<br/>top = tY * height<br/>width = sX * width<br/>height = sY * height"]
    
    Execute["image.crop()"]
    
    Matrix --> Calc
    Image --> Calc
    Calc --> Execute
    Execute --> Saved["Cropped Image Saved"]
```

**Sources:** [src/utils/image-processing.ts:24-51]()

## SVG Handling

Since `Jimp` only decodes raster formats, SVGs are handled separately. The system parses the SVG markup to find intrinsic dimensions, preferring `width`/`height` attributes and falling back to the `viewBox`. [src/utils/image-processing.ts:79-87]()

- **`parseSvgDimensions(svg)`**: Uses regex to extract attributes from the `<svg>` tag. [src/utils/image-processing.ts:88-120]()
- **Result**: Returns `{width, height}`. Returns `{0,0}` if no usable size is found. [src/utils/image-processing.ts:119]()

**Sources:** [src/utils/image-processing.ts:88-120](), [src/tests/image-processing.test.ts:49-71]()

## Integration: download-figma-images Service

The `downloadFigmaImages` service (not to be confused with the tool) manages the orchestration of batch downloads, including deduplication and hook execution.

### Deduplication Strategy

To optimize performance, the service deduplicates image fills based on their `imageRef`. [src/services/download-figma-images.ts:117-135]()

1. **Unique Key**: Generated as `${imageRef}-${filenameSuffix || "none"}`. [src/services/download-figma-images.ts:118]()
2. **Mapping**: Tracks which requested filenames map to a single unique download in `downloadToRequests`. [src/services/download-figma-images.ts:121-125]()
3. **Aliasing**: The final result returns a single `ImageProcessingResult` but lists all `requestedFileNames` that it satisfies. [src/services/download-figma-images.ts:158-161]()

**Sources:** [src/services/download-figma-images.ts:89-142]()

### Service Lifecycle

| Phase | Responsibility | Code Reference |
|-------|----------------|----------------|
| **Initialization** | Resolve unique downloads and replace `-` with `:` in node IDs | [src/services/download-figma-images.ts:92-142]() |
| **Download** | Invoke `figmaService.downloadImages` | [src/services/download-figma-images.ts:147-149]() |
| **Post-Process** | Apply cropping and extract dimensions via `Jimp` | [src/utils/image-processing.ts:142-200]() |
| **Completion** | Execute `onComplete` hook with telemetry data | [src/services/download-figma-images.ts:168-181]() |

**Sources:** [src/services/download-figma-images.ts:65-182]()

## Configuration and Options

### PNG Scale
PNG exports default to `scale: 2` (Retina/High-DPI). This is configurable via the `pngScale` parameter in the tool or service input. [src/services/figma.ts:142](), [src/services/download-figma-images.ts:26]()

### SVG Options
The system defaults to:
- `outlineText: true` (prevents font dependency issues)
- `includeId: false`
- `simplifyStroke: true`

**Sources:** [src/services/figma.ts:147-151]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.ts](src/config.ts)
- [src/tests/config.test.ts](src/tests/config.test.ts)
- [src/tests/stdio.test.ts](src/tests/stdio.test.ts)
- [src/utils/proxy-env.ts](src/utils/proxy-env.ts)

</details>



The Configuration System manages runtime settings for the `figma-developer-mcp` server. It implements a priority-based resolution chain (CLI arguments → environment variables → defaults) and supports multiple authentication methods, transport modes, and telemetry settings.

## Configuration Architecture

The system centers around the `getServerConfig` function in [src/config.ts:139-212](), which orchestrates loading from multiple sources and produces a validated `ServerConfig` object.

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["CLI Arguments<br/>(ServerFlags)"]
        EnvVars["Environment Variables<br/>(process.env)"]
        EnvFile[".env File<br/>(dotenv)"]
        Defaults["Default Values"]
    end
    
    subgraph "Implementation"
        resolve["resolve&lt;T&gt;()"]
        loadEnvFile["loadEnvFile()"]
        parseOutput["parseOutputFormat()"]
    end
    
    subgraph "Output Entities"
        ServerConfig["ServerConfig Object"]
        FigmaAuth["FigmaAuthOptions"]
        Sources["configSources (Metadata)"]
    end
    
    CLI --> resolve
    EnvVars --> resolve
    EnvFile --> loadEnvFile
    loadEnvFile --> EnvVars
    Defaults --> resolve
    
    resolve --> ServerConfig
    parseOutput --> ServerConfig
    ServerConfig --> FigmaAuth
    ServerConfig --> Sources
```

**Sources:** [src/config.ts:1-212]()

## Data Structures

The system uses specific interfaces to maintain type safety across the configuration lifecycle.

### ServerConfig Interface
The `ServerConfig` interface [src/config.ts:29-40]() is the primary object used by the server to initialize services.

| Property | Type | Description |
| :--- | :--- | :--- |
| `auth` | `FigmaAuthOptions` | Credentials for Figma API (PAT or OAuth). |
| `port` | `number` | Port for HTTP/SSE mode (Default: 3333). |
| `host` | `string` | Host for HTTP/SSE mode (Default: 127.0.0.1). |
| `proxy` | `string \| undefined` | Explicit proxy URL for Figma API requests. |
| `outputFormat` | `OutputFormat` | Serializer target: `tree`, `json`, or `yaml`. |
| `isStdioMode` | `boolean` | Whether the server uses standard I/O for MCP. |
| `noTelemetry` | `boolean` | Flag to disable anonymous usage tracking. |
| `configSources` | `Record<string, Source>` | Metadata tracking the origin (cli/env/default) of each value. |

**Sources:** [src/config.ts:29-40](), [src/config.ts:9-12]()

## Resolution Priority Chain

The `resolve<T>()` function [src/config.ts:43-47]() implements the priority logic. It ensures that explicit user actions (CLI) override environment settings, which in turn override hardcoded defaults.

1.  **CLI Flag**: Checked first. If defined, the source is marked as `"cli"`.
2.  **Environment Variable**: Checked second via `envStr`, `envInt`, or `envBool`. Source is marked as `"env"`.
3.  **Default Value**: The fallback value if neither above is provided. Source is marked as `"default"`.

### Priority Flow Diagram

```mermaid
flowchart TD
    Request["Request Config Value"]
    CheckCLI{"CLI Flag<br/>Defined?"}
    CheckEnv{"Env Var<br/>Defined?"}
    UseCLI["Value = CLI<br/>Source = 'cli'"]
    UseEnv["Value = Env<br/>Source = 'env'"]
    UseDef["Value = Default<br/>Source = 'default'"]
    
    Request --> CheckCLI
    CheckCLI -->|Yes| UseCLI
    CheckCLI -->|No| CheckEnv
    CheckEnv -->|Yes| UseEnv
    CheckEnv -->|No| UseDef
```

**Sources:** [src/config.ts:43-47](), [src/tests/config.test.ts:4-24]()

## Authentication Options

The `resolveAuth` function [src/config.ts:94-109]() determines the authentication strategy based on provided credentials.

*   **Personal Access Token (PAT)**: Configured via `figmaApiKey` (CLI) or `FIGMA_API_KEY` (Env).
*   **OAuth2**: Configured via `figmaOauthToken` (CLI) or `FIGMA_OAUTH_TOKEN` (Env).

If an OAuth token is present, `useOAuth` is set to `true` [src/config.ts:101-105](), signaling the `FigmaService` to use `Bearer` authentication instead of the `X-Figma-Token` header.

### Validation Logic
The `requireGlobalCredentials` function [src/config.ts:132-137]() enforces that at least one credential exists for non-HTTP modes. HTTP mode bypasses this to allow per-request authentication via headers.

**Sources:** [src/config.ts:94-109](), [src/config.ts:132-137]()

## Proxy and Network Settings

The system handles proxies at two levels:

1.  **Explicit Proxy**: Defined via `--proxy` or `FIGMA_PROXY` [src/config.ts:167]().
2.  **Environment Proxies**: Standard variables like `HTTP_PROXY`, `HTTPS_PROXY`, and `NO_PROXY` are detected via `hasProxyEnv()` [src/utils/proxy-env.ts:16-18]().

The `ProxyMode` [src/utils/proxy-env.ts:7-28]() tracks whether the system is using an explicit dispatcher or relying on the environment.

**Sources:** [src/config.ts:167](), [src/utils/proxy-env.ts:1-29]()

## Transport and Output Formats

### Stdio vs. HTTP
The server determines its transport mode primarily via the `--stdio` flag [src/config.ts:176](). In Stdio mode, the server suppresses configuration logging [src/config.ts:199-206]() to prevent corrupting the JSON-RPC stream.

### Output Serialization
The `outputFormat` is resolved from `--format` or `OUTPUT_FORMAT` [src/config.ts:171-174]().
*   **Tree**: (Default) A hierarchical text representation.
*   **JSON**: Full machine-readable data.
*   **YAML**: Clean, structured text.

The `parseOutputFormat` utility [src/config.ts:72-81]() validates these strings against `VALID_OUTPUT_FORMATS` and throws a `UsageError` on invalid input.

**Sources:** [src/config.ts:72-81](), [src/config.ts:171-176](), [src/tests/stdio.test.ts:16-47]()

## Telemetry Configuration

Telemetry resolution is handled by `resolveTelemetryEnabled` [src/config.ts:4]().
*   **Disabling**: Users can pass `--no-telemetry` or set `DO_NOT_TRACK=1` or `FRAMELINK_TELEMETRY=false`.
*   **Source Tracking**: The source of the telemetry setting is tracked specifically to distinguish between user-opt-out and default behavior [src/config.ts:178-184]().

**Sources:** [src/config.ts:4](), [src/config.ts:178-196]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/index.ts](src/index.ts)
- [src/mcp/index.ts](src/mcp/index.ts)

</details>



This document provides comprehensive reference documentation for all public APIs, tools, and interfaces available in the Figma Context MCP server. It covers the MCP tools that client applications interact with, the underlying service APIs, and configuration options.

For detailed implementation guides, see [Development Guide](#5). For usage examples and setup instructions, see [Getting Started](#2).

## API Architecture Overview

The API surface consists of three main layers: MCP Tools for external clients, Service APIs for internal operations, and Configuration APIs for system setup.

### MCP Protocol Integration

```mermaid
graph TB
    subgraph "Client Applications"
        AI["AI Coding Tools"]
        CLI["CLI Applications"] 
        HTTP["HTTP Clients"]
    end
    
    subgraph "MCP Tools Layer"
        GET_TOOL["get_figma_data"]
        DOWNLOAD_TOOL["download_figma_images"]
    end
    
    subgraph "Service Layer APIs"
        FIGMA_SERVICE["FigmaService"]
        EXTRACTOR_API["Extractor Functions"]
        IMAGE_PROCESSING["Image Processing"]
    end
    
    subgraph "Configuration Layer"
        CONFIG_API["Configuration API"]
        ENV_VARS["Environment Variables"]
        SERVER_OPTIONS["Server Options"]
    end
    
    AI -->|"MCP Protocol"| GET_TOOL
    AI -->|"MCP Protocol"| DOWNLOAD_TOOL
    CLI -->|"stdio"| GET_TOOL
    HTTP -->|"HTTP/SSE"| DOWNLOAD_TOOL
    
    GET_TOOL --> FIGMA_SERVICE
    GET_TOOL --> EXTRACTOR_API
    DOWNLOAD_TOOL --> FIGMA_SERVICE
    DOWNLOAD_TOOL --> IMAGE_PROCESSING
    
    FIGMA_SERVICE --> CONFIG_API
    EXTRACTOR_API --> CONFIG_API
    IMAGE_PROCESSING --> ENV_VARS
```

**Sources:** [src/mcp/index.ts:80-121](), [src/mcp/tools/index.ts:1-13]()

### Tool Parameter Flow

```mermaid
graph LR
    subgraph "Input Parameters"
        FILE_KEY["fileKey"]
        NODE_ID["nodeId"]
        DEPTH["depth"]
        NODES["nodes[]"]
        LOCAL_PATH["localPath"]
        PNG_SCALE["pngScale"]
    end
    
    subgraph "Parameter Schemas"
        GET_PARAMS["GetFigmaDataParams"]
        DOWNLOAD_PARAMS["DownloadImagesParams"]
    end
    
    subgraph "Tool Handlers"
        GET_HANDLER["getFigmaDataTool.handler"]
        DOWNLOAD_HANDLER["downloadFigmaImagesTool.handler"]
    end
    
    subgraph "Service Methods"
        GET_RAW_FILE["FigmaService.getRawFile"]
        GET_RAW_NODE["FigmaService.getRawNode"]
        DOWNLOAD_IMAGES["FigmaService.downloadImages"]
    end
    
    FILE_KEY --> GET_PARAMS
    NODE_ID --> GET_PARAMS
    DEPTH --> GET_PARAMS
    
    NODES --> DOWNLOAD_PARAMS
    LOCAL_PATH --> DOWNLOAD_PARAMS
    PNG_SCALE --> DOWNLOAD_PARAMS
    
    GET_PARAMS --> GET_HANDLER
    DOWNLOAD_PARAMS --> DOWNLOAD_HANDLER
    
    GET_HANDLER --> GET_RAW_FILE
    GET_HANDLER --> GET_RAW_NODE
    DOWNLOAD_HANDLER --> DOWNLOAD_IMAGES
```

**Sources:** [src/mcp/index.ts:89-97](), [src/mcp/index.ts:109-118](), [src/mcp/tools/index.ts:1-13]()

## MCP Tools API

The system exposes two primary MCP tools for client applications. For complete parameter documentation and usage examples, see [MCP Tools](#4.1).

### Available Tools

| Tool Name | Purpose | Primary Parameters |
|-----------|---------|-------------------|
| `get_figma_data` | Extract design data from Figma files | `fileKey`, `nodeId`, `depth` |
| `download_figma_images` | Download images from Figma nodes | `fileKey`, `nodes[]`, `localPath` |

### Tool Registration

Tools are registered via the `registerTools` function which attaches them to the `McpServer` instance.

```typescript
function registerTools(
  server: McpServer,
  figmaService: FigmaService,
  options: RegisterToolsOptions,
): void {
  server.registerTool(getFigmaDataTool.name, ...);
  if (!options.skipImageDownloads) {
    server.registerTool(downloadFigmaImagesTool.name, ...);
  }
}
```

**Sources:** [src/mcp/index.ts:75-121]()

## Figma Service API

The `FigmaService` class provides the core integration with Figma's REST API. For detailed method documentation, see [Figma Service API](#4.2).

### Core Service Methods

```mermaid
graph TB
    subgraph "Authentication"
        AUTH_OPTS["FigmaAuthOptions"]
    end
    
    subgraph "Data Retrieval"
        GET_FILE["getRawFile"]
        GET_NODE["getRawNode"]
    end
    
    subgraph "Image Handling"
        GET_FILLS["getImageFillUrls"]
        GET_RENDERS["getNodeRenderUrls"]
        DOWNLOAD["downloadImages"]
    end
    
    AUTH_OPTS --> FigmaService
    FigmaService --> GET_FILE
    FigmaService --> GET_NODE
    FigmaService --> GET_FILLS
    FigmaService --> GET_RENDERS
    FigmaService --> DOWNLOAD
```

**Sources:** [src/services/figma.ts:2-3](), [src/mcp/index.ts:36]()

## Data Extraction API

The extraction system transforms raw Figma data into simplified, AI-friendly formats through a pipeline of extractor functions. For details, see [Extraction API](#4.4).

### Extractor Functions

| Extractor | Purpose | Output Properties |
|-----------|---------|------------------|
| `layoutExtractor` | Extract positioning and layout data | `layout` (CSS-compatible) |
| `textExtractor` | Extract text content and typography | `text`, `textStyle` |
| `visualsExtractor` | Extract visual properties | `fills`, `strokes`, `effects`, etc. |
| `componentExtractor` | Extract component metadata | `componentId`, `componentProperties` |

**Sources:** [src/index.ts:16-25]()

## Configuration API

The configuration system manages environment variables, server options, and runtime settings. For complete configuration reference, see [Configuration API](#4.3).

### Configuration Options

The `CreateServerOptions` interface defines the core runtime settings for the server.

```typescript
export type CreateServerOptions = {
  transport: ServerTransport;
  outputFormat?: OutputFormat;
  skipImageDownloads?: boolean;
  imageDir?: string;
};
```

**Sources:** [src/mcp/index.ts:24-29]()

## Utility Functions

The project includes a suite of utilities for serialization, tree traversal, and logging. For details, see [Utility Functions](#4.5).

| Utility | Purpose |
|---------|---------|
| `serialize-tree` | Converts node structures to tree representations |
| `yaml-dump` | Formats data as YAML for LLM consumption |
| `logger` | Handles system logging, accounting for transport mode |

**Sources:** [src/mcp/index.ts:61](), [src/index.ts:1-26]()

## Error Handling

The server implements specialized error capturing for MCP validation errors to provide better feedback to LLMs.

```typescript
installValidationRejectCapture(server, {
  transport,
  authMode: mode,
  outputFormat,
  getClientInfo,
});
```

**Sources:** [src/mcp/index.ts:54-59]()

---

# Page: MCP Tools

# MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/progress.ts](src/mcp/progress.ts)
- [src/mcp/tools/download-figma-images-tool.ts](src/mcp/tools/download-figma-images-tool.ts)
- [src/mcp/tools/get-figma-data-tool.ts](src/mcp/tools/get-figma-data-tool.ts)
- [src/mcp/tools/index.ts](src/mcp/tools/index.ts)
- [src/services/get-figma-data.ts](src/services/get-figma-data.ts)
- [src/tests/path-validation.test.ts](src/tests/path-validation.test.ts)
- [src/utils/local-path.ts](src/utils/local-path.ts)

</details>



This document describes the two MCP (Model Context Protocol) tools exposed by the `figma-developer-mcp` server: `get_figma_data` and `download_figma_images`. These tools provide the primary interface for AI clients (like Cursor or Claude Desktop) to interact with Figma design data and assets.

---

## Tool Architecture

The MCP tools layer provides high-level, AI-consumable interfaces that abstract the complexity of Figma API interactions, data transformation, and image processing. Each tool is defined as a self-contained module with parameter schemas, descriptions, and handler functions.

### Tool Structure

Both tools follow a consistent structure defined in their respective modules:

```typescript
{
  name: string,           // Tool identifier used by MCP clients
  description: string,    // Human-readable description for AI context
  parametersSchema: object, // Zod schema definitions
  handler: function       // Async function that executes the tool
}
```

**Sources:** [src/mcp/tools/get-figma-data-tool.ts:109-115](), [src/mcp/tools/download-figma-images-tool.ts:201-207]()

### Tool Registration Flow

```mermaid
graph TB
    subgraph "Tool Definition Files"
        GetDataTool["get-figma-data-tool.ts<br/>getFigmaDataTool export"]
        DownloadTool["download-figma-images-tool.ts<br/>downloadFigmaImagesTool export"]
    end
    
    subgraph "MCP Server Registration"
        McpServer["McpServer.ts<br/>server.setRequestHandler()"]
        ToolsCall["tools/call handler"]
    end
    
    subgraph "Tool Handler Execution"
        GetDataHandler["getFigmaData()<br/>function"]
        DownloadHandler["downloadFigmaImages()<br/>function"]
    end
    
    subgraph "Core Services"
        FigmaService["FigmaService instance"]
        RunGetData["runGetFigmaData()"]
        RunDownload["runDownloadFigmaImages()"]
    end
    
    GetDataTool -->|registered as| McpServer
    DownloadTool -->|registered as| McpServer
    
    McpServer -->|"invokes on tools/call"| ToolsCall
    
    ToolsCall -->|"name: get_figma_data"| GetDataHandler
    ToolsCall -->|"name: download_figma_images"| DownloadHandler
    
    GetDataHandler -->|uses| RunGetData
    DownloadHandler -->|uses| RunDownload
    RunGetData -->|uses| FigmaService
    RunDownload -->|uses| FigmaService
```

**Sources:** [src/mcp/tools/get-figma-data-tool.ts:42-50](), [src/mcp/tools/download-figma-images-tool.ts:94-102]()

---

## Tool: get_figma_data

The `get_figma_data` tool fetches Figma design data and transforms it into a simplified format. It handles both full file retrieval and specific node extraction.

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `fileKey` | `string` | Yes | Alphanumeric Figma file identifier from URL. |
| `nodeId` | `string` | No | Node identifier. Supports hyphenated format from URLs or colon format. |
| `depth` | `number` | No | Controls tree traversal depth. Only use if explicitly requested. |

**Parameter Validation:** The tool uses Zod schemas at [src/mcp/tools/get-figma-data-tool.ts:14-37](). `fileKey` must be alphanumeric. `nodeId` supports standard `1234:5678` or instance paths like `I5666:180910;1:10515`.

**Sources:** [src/mcp/tools/get-figma-data-tool.ts:14-39]()

### Handler Execution Flow

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant Handler as "getFigmaData()<br/>handler function"
    participant Service as "runGetFigmaData()"
    participant Progress as "sendProgress() / Heartbeat"
    participant Telemetry as "captureGetFigmaDataCall()"
    
    Client->>Handler: "Call with params"
    Handler->>Handler: "Normalize nodeId (- to :)"
    Handler->>Service: "Invoke pipeline"
    
    Service->>Progress: "onFetchStart"
    Service->>Progress: "onSimplifyStart (node counts)"
    Service->>Progress: "onSerializeStart"
    
    Service-->>Handler: "GetFigmaDataResult (formatted text + metrics)"
    Handler->>Telemetry: "Record tool outcome"
    
    Handler-->>Client: "Return {content: [{type: 'text', text: formatted}]}"
```

**Sources:** [src/mcp/tools/get-figma-data-tool.ts:52-97](), [src/services/get-figma-data.ts:73-178]()

### Progress Reporting
The tool utilizes `ToolExtra` to send progress notifications. It starts a "heartbeat" during long-running Figma API calls and simplification phases to prevent client timeouts [src/mcp/tools/get-figma-data-tool.ts:67-90]().

**Sources:** [src/mcp/progress.ts:32-57](), [src/mcp/tools/get-figma-data-tool.ts:67-90]()

---

## Tool: download_figma_images

The `download_figma_images` tool downloads SVG, PNG, and GIF images. It includes a critical path validation layer to prevent path traversal.

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `fileKey` | `string` | Yes | Alphanumeric Figma file identifier. |
| `nodes` | `Array` | Yes | Array of node configurations (nodeId, fileName, imageRef, etc.). |
| `pngScale` | `number` | No | Export scale for PNGs (defaults to 2). |
| `localPath` | `string` | Yes | Directory relative to server image directory. |

**Sources:** [src/mcp/tools/download-figma-images-tool.ts:16-89]()

### Path Validation & Security

Before downloading, the tool validates `localPath` using `resolveLocalPath` [src/mcp/tools/download-figma-images-tool.ts:111-131]().

1. **Restriction**: Paths must resolve inside the configured `imageDir` [src/utils/local-path.ts:69-71]().
2. **Normalization**: Normalizes backslashes to forward slashes on POSIX to handle LLM-generated Windows paths [src/utils/local-path.ts:61]().
3. **Telemetry**: If an LLM attempts a path traversal (e.g., `../../etc`), the tool captures a `validation_reject` event via `captureValidationReject` [src/mcp/tools/download-figma-images-tool.ts:117-125]().

**Sources:** [src/utils/local-path.ts:43-86](), [src/mcp/tools/download-figma-images-tool.ts:111-131]()

### Image Processing Logic

```mermaid
graph TB
    subgraph "Validation & Resolution"
        PathCheck["resolveLocalPath()"]
        Telemetry["captureValidationReject()"]
    end
    
    subgraph "Service Layer"
        RunDownload["runDownloadFigmaImages()"]
        FigmaSvc["FigmaService.downloadImages()"]
    end
    
    subgraph "Progress & Feedback"
        Heartbeat["startProgressHeartbeat()"]
        Summary["Format results list<br/>(dimensions, CSS vars, crops)"]
    end
    
    PathCheck -->|"Invalid"| Telemetry
    PathCheck -->|"Valid"| RunDownload
    RunDownload --> Heartbeat
    RunDownload --> FigmaSvc
    FigmaSvc --> Summary
```

**Sources:** [src/mcp/tools/download-figma-images-tool.ts:111-154](), [src/services/download-figma-images.js]()

### Node Configuration Schema
The `nodes` array allows specifying:
- `imageRef`: Used for nodes with image fills [src/mcp/tools/download-figma-images-tool.ts:30-35]().
- `gifRef`: Used for animated GIFs [src/mcp/tools/download-figma-images-tool.ts:36-41]().
- `needsCropping` & `cropTransform`: For images requiring matrix-based cropping [src/mcp/tools/download-figma-images-tool.ts:51-58]().

**Sources:** [src/mcp/tools/download-figma-images-tool.ts:21-75]()

---

## Telemetry & Error Feedback

Both tools are instrumented to provide feedback to both the LLM and the developers.

### Telemetry Capture
- **`captureGetFigmaDataCall`**: Records metrics like `rawSizeKb`, `simplifiedNodeCount`, and `durationMs` [src/services/get-figma-data.ts:140-156]().
- **`captureDownloadImagesCall`**: Records the outcome of image batch downloads [src/mcp/tools/download-figma-images-tool.ts:147-152]().
- **`captureValidationReject`**: Specifically tracks when an LLM fails to provide valid parameters (like illegal paths) [src/mcp/tools/download-figma-images-tool.ts:117-125]().

### Error Feedback to LLMs
When a tool fails, it returns `isError: true` with a descriptive text content. This prevents the LLM from hallucinating successful results and allows it to correct its input (e.g., fixing a path with a leading slash) [src/mcp/tools/download-figma-images-tool.ts:126-129](), [src/tests/path-validation.test.ts:79-82]().

**Sources:** [src/mcp/tools/get-figma-data-tool.ts:98-105](), [src/mcp/tools/download-figma-images-tool.ts:112-130]()

---

# Page: Figma Service API

# Figma Service API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/figma.ts](src/services/figma.ts)
- [src/utils/error-meta.ts](src/utils/error-meta.ts)
- [src/utils/fetch-json.ts](src/utils/fetch-json.ts)
- [src/utils/figma-url.ts](src/utils/figma-url.ts)

</details>



This document provides reference documentation for the `FigmaService` class, which serves as the primary interface for interacting with the Figma REST API. This class handles authentication, API requests, image downloads, and raw data retrieval.

For information about how the FigmaService is used within MCP tools, see [MCP Tools](#4.1). For details on how the raw Figma data is processed after retrieval, see [Extraction API](#4.4).

**Sources:** [src/services/figma.ts:1-325]()

---

## Class Overview

The `FigmaService` class encapsulates all interactions with the Figma REST API. It provides methods for fetching design files, retrieving specific nodes, obtaining image URLs, and downloading images with optional post-processing.

### Class Structure

```mermaid
classDiagram
    class FigmaService {
        -string apiKey
        -string oauthToken
        -boolean useOAuth
        -string baseUrl
        +constructor(FigmaAuthOptions)
        +getRawFile(fileKey, depth) Promise~GetFileResponse~
        +getRawNode(fileKey, nodeId, depth) Promise~GetFileNodesResponse~
        +getImageFillUrls(fileKey) Promise~Record~
        +getNodeRenderUrls(fileKey, nodeIds, format, options) Promise~Record~
        +downloadImages(fileKey, localPath, items, options) Promise~ImageProcessingResult[]~
        -getAuthHeaders() Record
        -request(endpoint) Promise~T~
        -requestWithSize(endpoint) Promise~{data, rawSize}~
        -filterValidImages(images) Record
        -buildSvgQueryParams(svgIds, svgOptions) string
    }
    
    class FigmaAuthOptions {
        +string figmaApiKey
        +string figmaOAuthToken
        +boolean useOAuth
    }
    
    class SvgOptions {
        +boolean outlineText
        +boolean includeId
        +boolean simplifyStroke
    }
    
    FigmaService ..> FigmaAuthOptions : uses
    FigmaService ..> SvgOptions : uses
```

**Sources:** [src/services/figma.ts:14-36]()

---

## Authentication

The `FigmaService` supports two authentication methods: Personal Access Tokens and OAuth tokens. The authentication method is determined at construction time based on the provided `FigmaAuthOptions`.

### Authentication Logic

```mermaid
graph TB
    subgraph "Auth Selection [getAuthHeaders]"
        UseOAuth{"useOAuth flag?"}
        OAuthAuth["OAuth Bearer Token<br/>'Authorization' header"]
        APIKeyAuth["Personal Access Token<br/>'X-Figma-Token' header"]
        ThrowError["Throw Missing Auth Error"]
    end
    
    FigmaService_ctor["FigmaService.constructor"] --> UseOAuth
    UseOAuth -->|Yes| OAuthAuth
    UseOAuth -->|No| HasApiKey{"Has apiKey?"}
    HasApiKey -->|Yes| APIKeyAuth
    HasApiKey -->|No| ThrowError
```

### FigmaAuthOptions Type

The `FigmaAuthOptions` type defines the authentication configuration:

| Property | Type | Description |
|----------|------|-------------|
| `figmaApiKey` | `string` | Personal Access Token from Figma account settings |
| `figmaOAuthToken` | `string` | OAuth Bearer token from OAuth flow |
| `useOAuth` | `boolean` | Flag to enable OAuth authentication over API key |

**Sources:** [src/services/figma.ts:14-18]()

### getAuthHeaders (Private)

Returns the appropriate HTTP headers for authentication:
- **OAuth Mode:** Returns `{ Authorization: "Bearer ${oauthToken}" }` [src/services/figma.ts:39-42]()
- **API Key Mode:** Returns `{ "X-Figma-Token": apiKey }` [src/services/figma.ts:50-51]()

---

## Data Retrieval Methods

These methods fetch raw design data. Responses are typed using the official Figma REST API specification.

### getRawFile

```typescript
async getRawFile(fileKey: string, depth?: number | null): Promise<GetFileResponse>
```

Retrieves the complete Figma file structure. It uses `requestWithSize` to capture the raw byte count for telemetry.

**Parameters:**
- `fileKey`: The Figma file key from the URL.
- `depth`: Optional depth limit for node tree traversal.

**Sources:** [src/services/figma.ts:296-304]()

### getRawNode

```typescript
async getRawNode(fileKey: string, nodeId: string, depth?: number | null): Promise<GetFileNodesResponse>
```

Retrieves specific nodes. Like `getRawFile`, it returns the data via `requestWithSize`.

**Sources:** [src/services/figma.ts:309-323]()

### requestWithSize (Private)

This pattern is used to surface the raw response body size so callers can record it for telemetry without parsing the JSON twice. It utilizes `fetchJSON` which measures the byte length of the raw text before parsing.

**Sources:** [src/services/figma.ts:78-101](), [src/utils/fetch-json.ts:59-90]()

---

## Image Handling Methods

The `FigmaService` provides comprehensive image handling, including URL retrieval and downloading with optional post-processing.

### Image Handling Architecture

```mermaid
graph TB
    subgraph "Code Entity Space"
        FigmaService_downloadImages["FigmaService.downloadImages()"]
        FigmaService_getImageFillUrls["FigmaService.getImageFillUrls()"]
        FigmaService_getNodeRenderUrls["FigmaService.getNodeRenderUrls()"]
        fetchJSON["fetchJSON()"]
        downloadAndProcessImage["downloadAndProcessImage()"]
    end
    
    subgraph "Figma API Space"
        API_FilesImages["/v1/files/:key/images"]
        API_Images["/v1/images/:key"]
    end
    
    FigmaService_downloadImages --> FigmaService_getImageFillUrls
    FigmaService_downloadImages --> FigmaService_getNodeRenderUrls
    FigmaService_downloadImages --> downloadAndProcessImage
    
    FigmaService_getImageFillUrls --> fetchJSON
    fetchJSON --> API_FilesImages
    
    FigmaService_getNodeRenderUrls --> fetchJSON
    fetchJSON --> API_Images
```

**Sources:** [src/services/figma.ts:122-291]()

### getImageFillUrls

Retrieves download URLs for image fills (e.g., photos inside shapes).
- **Endpoint:** `/files/${fileKey}/images`
- **Returns:** Map of `imageRef` to download URL.

**Sources:** [src/services/figma.ts:122-126]()

### getNodeRenderUrls

Retrieves download URLs for rendered images of specific nodes.
- **Formats:** Supports `png` and `svg`.
- **PNG Scale:** Default is `2`.
- **SVG Options:** Supports `outlineText`, `includeId`, and `simplifyStroke`.

**Sources:** [src/services/figma.ts:133-157]()

### downloadImages

Downloads and post-processes images. It separates items into **image fills** (static images/GIFs) and **rendered nodes**.

**Key Features:**
- **Cropping:** Supports image cropping based on `cropTransform` matrices. [src/services/figma.ts:178-179]()
- **Dimensions:** Can return image dimensions if `requiresImageDimensions` is true. [src/services/figma.ts:180]()
- **Parallelism:** Downloads are initiated as a collection of promises. [src/services/figma.ts:245-253]()

**Sources:** [src/services/figma.ts:170-262]()

---

## Error Handling

The service uses a robust error handling pipeline that translates HTTP status codes into descriptive messages and attaches structured metadata.

### Error Pipeline

1.  **fetchJSON:** Catches network failures and non-OK responses, throwing an `HttpError` tagged with status codes and retryability. [src/utils/fetch-json.ts:67-82]()
2.  **requestWithSize:** Catches errors and uses `getErrorMeta` to determine if the failure was a rate limit (429) or forbidden (403), then throws specific messages. [src/services/figma.ts:87-100]()
3.  **Error Meta:** Uses a `Symbol` based metadata system to walk the error chain and merge diagnostic info. [src/utils/error-meta.ts:1-83]()

### Specialized Error Builders
- `buildRateLimitMessage`: Formats 429 errors with reset time info. [src/services/figma.ts:90]()
- `buildForbiddenMessage`: Formats 403 errors with endpoint context. [src/services/figma.ts:93]()

**Sources:** [src/services/figma.ts:87-101](), [src/utils/fetch-json.ts:19-41](), [src/utils/error-meta.ts:36-43]()

---

## Private Helper Methods

### filterValidImages

Filters out `null` values from Figma image responses to ensure only valid URLs are processed.

**Sources:** [src/services/figma.ts:57-65]()

### buildSvgQueryParams

Constructs the query string for SVG exports, ensuring boolean options are correctly stringified for the Figma API.

**Sources:** [src/services/figma.ts:106-115]()

---

# Page: Configuration API

# Configuration API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.ts](src/config.ts)

</details>



## Purpose and Scope

This document provides a technical reference for the configuration system in `figma-developer-mcp`. It details the `ServerConfig` interface, the hierarchical resolution logic used to process CLI flags and environment variables, and the specific configuration options that control authentication, output formatting, and server behavior.

For information about initially setting up the server in an IDE, see [Getting Started](). For details on how the `FigmaService` consumes these credentials, see [Figma Service API]().

---

## Configuration Hierarchy and Resolution

The configuration system follows a strict priority chain: **CLI Flags > Environment Variables > Default Values**. This logic is encapsulated in the `resolve()` utility function.

```mermaid
graph TD
    subgraph "Resolution Logic: resolve(flag, env, fallback)"
        Start["Input: flag, env, fallback"]
        CheckFlag{"flag !== undefined?"}
        CheckEnv{"env !== undefined?"}
        ReturnCLI["Source: 'cli'<br/>Value: flag"]
        ReturnEnv["Source: 'env'<br/>Value: env"]
        ReturnDef["Source: 'default'<br/>Value: fallback"]
    end

    Start --> CheckFlag
    CheckFlag -->|Yes| ReturnCLI
    CheckFlag -->|No| CheckEnv
    CheckEnv -->|Yes| ReturnEnv
    CheckEnv -->|No| ReturnDef

    subgraph "Code Entities"
        resolveFn["resolve() function"]
        getServerConfig["getServerConfig()"]
        SourceType["Source: 'cli' | 'env' | 'default'"]
    end

    ReturnCLI -.-> SourceType
    ReturnEnv -.-> SourceType
    ReturnDef -.-> SourceType
    resolveFn --- getServerConfig
```

**Sources:** [src/config.ts:7-12](), [src/config.ts:43-47]()

---

## Core Configuration Interfaces

### ServerConfig Interface
The `ServerConfig` object is the final, validated configuration used by the server at runtime.

| Property | Type | Description |
|:---|:---|:---|
| `auth` | `FigmaAuthOptions` | Credentials for Figma API access. |
| `port` | `number` | The port the HTTP server listens on (if not in stdio mode). |
| `host` | `string` | The host address (default: `127.0.0.1`). |
| `proxy` | `string \| undefined` | Explicit proxy URL for Figma API requests. |
| `outputFormat` | `OutputFormat` | Serialization format for tool results (`tree`, `json`, `yaml`). |
| `skipImageDownloads` | `boolean` | Whether the `download_figma_images` tool is disabled. |
| `imageDir` | `string` | Local directory for storing downloaded images. |
| `isStdioMode` | `boolean` | Flag indicating if the server is running over Standard I/O. |
| `noTelemetry` | `boolean` | Flag to disable anonymous usage tracking. |
| `configSources` | `Record<string, Source>` | Metadata tracking the origin of each setting. |

**Sources:** [src/config.ts:29-40]()

### FigmaAuthOptions
Determines the authentication strategy used by the `FigmaService`.

| Property | Type | Description |
|:---|:---|:---|
| `figmaApiKey` | `string` | Personal Access Token (PAT). |
| `figmaOAuthToken` | `string` | OAuth2 Bearer token. |
| `useOAuth` | `boolean` | Derived flag; `true` if an OAuth token is provided. |

**Sources:** [src/config.ts:94-109]()

---

## Configuration Options Reference

### 1. Authentication
The server requires global credentials for `stdio` mode and the `fetch` CLI tool. In HTTP mode, these can be overridden by per-request headers.

| CLI Flag | Env Var | Default | Purpose |
|:---|:---|:---|:---|
| `--figma-api-key` | `FIGMA_API_KEY` | `""` | Figma Personal Access Token. |
| `--figma-oauth-token` | `FIGMA_OAUTH_TOKEN` | `""` | Figma OAuth2 Token. |

**Validation:** The `requireGlobalCredentials()` function throws a `UsageError` if neither is provided during server startup in non-HTTP modes.
**Sources:** [src/config.ts:98-109](), [src/config.ts:132-137]()

### 2. Output and Formatting
Controls how the simplified Figma data is presented to the LLM.

| CLI Flag | Env Var | Default | Purpose |
|:---|:---|:---|:---|
| `--format` | `OUTPUT_FORMAT` | `"tree"` | Format: `tree`, `json`, `yaml`, `markdown`. |
| `--json` | N/A | `false` | Back-compat alias for `--format=json`. |

**Sources:** [src/config.ts:169-174](), [src/config.ts:72-81]()

### 3. Image Handling
Controls the local storage and processing of Figma assets.

| CLI Flag | Env Var | Default | Purpose |
|:---|:---|:---|:---|
| `--skip-image-downloads`| `SKIP_IMAGE_DOWNLOADS` | `false` | Disables image extraction. |
| `--image-dir` | `IMAGE_DIR` | `process.cwd()` | Target directory for assets. |

**Sources:** [src/config.ts:152-162]()

### 4. Network and Telemetry
| CLI Flag | Env Var | Default | Purpose |
|:---|:---|:---|:---|
| `--port` | `PORT` / `FRAMELINK_PORT` | `3333` | Port for SSE/HTTP mode. |
| `--host` | `FRAMELINK_HOST` | `127.0.0.1` | Host for SSE/HTTP mode. |
| `--proxy` | `FIGMA_PROXY` | `undefined` | Proxy for Figma API requests. |
| `--no-telemetry` | `DO_NOT_TRACK` | `false` | Disables telemetry. |

**Sources:** [src/config.ts:150-151](), [src/config.ts:167](), [src/config.ts:178-184]()

---

## Implementation Flow: getServerConfig

The `getServerConfig` function orchestrates the transformation of raw inputs into the `ServerConfig` object.

```mermaid
sequenceDiagram
    participant CLI as CLI Flags (ServerFlags)
    participant ENV as Environment (process.env)
    participant CFG as getServerConfig()
    participant FILE as .env File

    CLI->>CFG: Pass flags (e.g., --env path)
    CFG->>FILE: loadEnvFile(flags.env)
    FILE-->>CFG: Environment variables loaded
    CFG->>CFG: resolveAuth(flags)
    CFG->>CFG: resolve(port, PORT, 3333)
    CFG->>CFG: resolve(format, OUTPUT_FORMAT, "tree")
    CFG->>CFG: Map sources to configSources record
    CFG-->>CLI: Return ServerConfig
```

**Key Functions:**
- `loadEnvFile(envPath)`: Resolves the `.env` path (defaulting to `cwd`) and calls `dotenv.config({ override: true })`. [src/config.ts:88-92]()
- `resolveAuth(flags)`: Specifically handles the precedence of OAuth tokens over API keys. [src/config.ts:94-109]()
- `parseOutputFormat(value, source)`: Validates that the requested format is one of the supported `OutputFormat` types, throwing a `UsageError` if invalid. [src/config.ts:72-81]()

**Sources:** [src/config.ts:139-205]()

---

## Error Handling

### UsageError
A custom error class used for user-fixable input errors. This allows the CLI entry point to catch these errors and print clean messages without stack traces, while still allowing the process to exit with code 1.

```typescript
export class UsageError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "UsageError";
  }
}
```

**Sources:** [src/config.ts:118-123](), [src/config.ts:68-71]()

### Global Credential Check
`requireGlobalCredentials(auth)` is called by `stdio` entry points to fail fast if no tokens are found. This prevents the server from starting only to fail later when the LLM attempts to call a tool.

**Sources:** [src/config.ts:132-137]()

---

# Page: Extraction API

# Extraction API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/extractors/built-in.ts](src/extractors/built-in.ts)
- [src/extractors/index.ts](src/extractors/index.ts)
- [src/extractors/types.ts](src/extractors/types.ts)
- [src/index.ts](src/index.ts)
- [src/transformers/component.ts](src/transformers/component.ts)

</details>



## Purpose and Scope

The Extraction API is the core engine for transforming raw Figma design data into a simplified, AI-consumable format. It utilizes a modular, single-pass architecture where multiple **extractor functions** process nodes simultaneously during a tree traversal. This system reduces context size for LLMs by deduplicating styles, hoisting repeating elements into templates, and translating complex Figma properties into web-friendly formats.

**Sources:** [src/index.ts:1-27](), [src/extractors/types.ts:1-178]()

---

## Core Concepts

### Extractor Function Interface
The system is built around the `ExtractorFn` type, which defines how to process individual Figma nodes.

```typescript
export type ExtractorFn = (
  node: FigmaDocumentNode,
  result: SimplifiedNode,
  context: TraversalContext,
) => void;
```

- **`node`**: The original Figma node from the REST API [src/extractors/types.ts:99-100]().
- **`result`**: A mutable `SimplifiedNode` object being constructed for the AI output [src/extractors/types.ts:101-101]().
- **`context`**: Metadata including parent node, global variables, and traversal state [src/extractors/types.ts:102-102]().

### Traversal Context and State
The `TraversalContext` provides extractors with the environment needed for deduplication and depth control.

| Property | Type | Description |
|----------|------|-------------|
| `globalVars` | `GlobalVars` | Shared style variables dictionary [src/extractors/types.ts:25-25](). |
| `currentDepth` | `number` | Current depth in the tree walk [src/extractors/types.ts:27-27](). |
| `parent` | `FigmaDocumentNode` | The immediate parent of the current node [src/extractors/types.ts:28-28](). |
| `traversalState` | `TraversalState` | Mutable state like `tsCounter` for inline text styles [src/extractors/types.ts:30-30](). |
| `nodeCounter` | `NodeCounter` | Shared counter for progress tracking [src/extractors/types.ts:37-38](). |

**Sources:** [src/extractors/types.ts:24-45](), [src/extractors/types.ts:93-103]()

---

## Extractor Architecture

The extraction system bridges the gap between the complex **Figma REST API Space** and the simplified **SimplifiedDesign Space**.

```mermaid
graph TB
    subgraph "Figma REST API Space"
        FNode["FigmaDocumentNode<br/>(Raw API Data)"]
        FStyles["node.styles<br/>(Style References)"]
    end
    
    subgraph "Extraction Logic (src/extractors/)"
        Walker["extractFromDesign()<br/>node-walker.js"]
        RegStyle["registerStyle()<br/>built-in.ts"]
        FindVar["findOrCreateVar()<br/>built-in.ts"]
    end
    
    subgraph "SimplifiedDesign Space (Code Entity Space)"
        SNode["SimplifiedNode<br/>(id, template, layout)"]
        GVars["GlobalVars.styles<br/>(Deduplicated Styles)"]
        Elements["SimplifiedDesign.elements<br/>(Hoisted Templates)"]
    end
    
    FNode --> Walker
    Walker --> RegStyle
    RegStyle --> FindVar
    FindVar --> GVars
    Walker --> SNode
    SNode -.->|template ref| Elements
    SNode -.->|style ID| GVars
```
**Diagram: Data flow from Figma API to SimplifiedDesign entities**

### Style Deduplication and Hoisting
The system uses a content-addressable cache to ensure identical styles are only stored once.
1. **`findOrCreateVar`**: Serializes a style value and creates a truncated SHA-1 hash as a `varId` (e.g., `layout_abc123`) [src/extractors/built-in.ts:61-88]().
2. **`registerStyle`**: Prefers Figma named styles (design system intent) but falls back to `findOrCreateVar` for anonymous overrides [src/extractors/built-in.ts:94-111]().
3. **`WeakMap` Caching**: Uses `styleCaches` keyed on `GlobalVars` to ensure cache isolation between concurrent requests [src/extractors/built-in.ts:31-31]().

**Sources:** [src/extractors/built-in.ts:31-111](), [src/extractors/types.ts:20-22]()

---

## Built-in Extractors

### layoutExtractor
Extracts positioning, sizing, and flexbox properties using `buildSimplifiedLayout` [src/extractors/built-in.ts:116-121](). It assigns a deduplicated `layout` variable ID to the node [src/extractors/built-in.ts:119-119]().

### textExtractor
Handles text content and typography.
- **Formatted Text**: Uses `buildFormattedText` to generate Markdown with inline style references like `{ts1}` [src/extractors/built-in.ts:153-153]().
- **Inline Styles**: Registers character-level overrides (e.g., bolding, coloring specific words) in a separate `inlineTextStyleCaches` [src/extractors/built-in.ts:38-38](), [src/extractors/built-in.ts:134-144]().

### visualsExtractor
Processes appearance properties like `fills`, `strokes`, and `effects`.
- **Fill Collapsing**: Solid fill stacks are collapsed to a single resolved color [src/extractors/built-in.ts:182-183]().
- **Border Radius**: Supports uniform `cornerRadius` or complex `rectangleCornerRadii` [src/extractors/built-in.ts:213-214]().

### componentExtractor
Extracts metadata for `INSTANCE` nodes, including `componentId` and `componentProperties` (BOOLEAN and TEXT types) [src/extractors/built-in.ts:233-253]().

**Sources:** [src/extractors/built-in.ts:116-253](), [src/transformers/component.ts:72-86]()

---

## Public API Exports

The public API provides several presets for controlling the verbosity of the output.

| Preset | Extractors Included | Use Case |
|--------|---------------------|----------|
| `allExtractors` | layout, text, visuals, component | Default complete extraction [src/extractors/built-in.ts:285-290](). |
| `layoutAndText` | layout, text | Structural analysis without visual noise [src/extractors/built-in.ts:292-292](). |
| `contentOnly` | text | Copy-editing and content extraction [src/extractors/built-in.ts:293-293](). |
| `visualsOnly` | visuals | Design system color/effect audits [src/extractors/built-in.ts:294-294](). |
| `layoutOnly` | layout | Skeleton/wireframe generation [src/extractors/built-in.ts:295-295](). |

### Post-Processing: `collapseSvgContainers`
An `afterChildren` helper that detects if a container (like a Group or Frame) contains only SVG-eligible nodes (Rectangles, Ellipses, etc.) [src/extractors/built-in.ts:315-321](). If so, it collapses the entire subtree into a single `IMAGE-SVG` node to save tokens [src/extractors/built-in.ts:333-335]().

```mermaid
graph LR
    subgraph "Raw Tree"
        Frame --> Rect1
        Frame --> Path1
        Frame --> Path2
    end
    
    subgraph "After collapseSvgContainers()"
        NewNode["SimplifiedNode<br/>(type: IMAGE-SVG)"]
    end
    
    Frame -- "All children eligible" --> NewNode
```
**Diagram: SVG Container Collapsing**

**Sources:** [src/extractors/built-in.ts:285-343](), [src/index.ts:13-26]()

---

## Implementation Details

### Node Traversal Flow
The `simplifyRawFigmaObject` function orchestrates the entire process.

1. **Initialization**: Creates `GlobalVars` and `TraversalState` [src/extractors/design-extractor.ts:42-50]().
2. **Walker**: Executes `extractFromDesign` (the node walker) [src/extractors/design-extractor.ts:52-60]().
3. **Finalize Pass**: A post-walk pass identifies repeating `ElementBody` patterns (identical properties across different nodes) and hoists them into `SimplifiedDesign.elements` [src/extractors/types.ts:112-126]().

### Type: SimplifiedDesign
The final output of the Extraction API.

```typescript
export interface SimplifiedDesign {
  name: string;
  nodes: SimplifiedNode[];
  components: Record<string, SimplifiedComponentDefinition>;
  componentSets: Record<string, SimplifiedComponentSetDefinition>;
  globalVars: GlobalVars;
  elements: Record<string, ElementBody>; // Hoisted repeating elements
}
```

**Sources:** [src/extractors/types.ts:105-126](), [src/extractors/design-extractor.ts:33-80]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tests/serialization.test.ts](src/tests/serialization.test.ts)
- [src/utils/common.ts](src/utils/common.ts)
- [src/utils/identity.ts](src/utils/identity.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [src/utils/node-names.ts](src/utils/node-names.ts)
- [src/utils/serializable-design.ts](src/utils/serializable-design.ts)
- [src/utils/serialize-tree.ts](src/utils/serialize-tree.ts)
- [src/utils/yaml-dump.ts](src/utils/yaml-dump.ts)

</details>



## Purpose and Scope

This document provides comprehensive reference documentation for shared utility functions used throughout the `figma-developer-mcp` codebase. These utilities are essential for data serialization, type-safe traversal, and formatting design data into AI-consumable structures. They handle common operations such as node naming cleanup, identity verification, serialization (YAML, JSON, and Tree formats), and logging.

---

## Serialization Utilities

The serialization system transforms the internal `SimplifiedDesign` structure into various string formats optimized for LLM context windows.

### Overview of Serialization Formats

| Format | Purpose | Key Implementation |
| :--- | :--- | :--- |
| **YAML** | Standard readable format for structured data. | `dumpYaml` in [src/utils/yaml-dump.ts:6-13]() |
| **JSON** | Machine-readable format. | `serializeResult` in [src/utils/serialize.ts]() |
| **Tree** | Token-efficient indented format. | `serializeAsTree` in [src/utils/serialize-tree.ts:19-50]() |

### Tree Serialization
The `serializeAsTree` function produces a custom format where structural keys (id, name, type, children) are encoded positionally on each node line. This eliminates the repetitive overhead of YAML/JSON keys.

**Node Line Format**: `[TYPE] "name" #id key=value key=value ...`

**Implementation Details**:
- **Metadata**: Includes file name and deduplicated blocks (`GLOBAL_VARS`, `ELEMENTS`, `COMPONENTS`) [src/utils/serialize-tree.ts:24-41]().
- **Node Rendering**: Recursively walks the tree, applying indentation based on depth [src/utils/serialize-tree.ts:52-103]().
- **Quoting**: Uses `quote()` (JSON-style) for text content and `maybeQuote()` for scalar values containing spaces [src/utils/serialize-tree.ts:115-123]().

### YAML Optimization
The `dumpYaml` utility uses `js-yaml` but is configured specifically for AI consumption:
- `noRefs: true`: Skips O(n²) reference detection (anchors/aliases) to ensure each occurrence is fully expanded [src/utils/yaml-dump.ts:8]().
- `lineWidth: -1`: Prevents line-folding, keeping long strings (like descriptions) on a single line [src/utils/yaml-dump.ts:9]().
- `schema: yaml.JSON_SCHEMA`: Reduces unnecessary quoting for strings like "yes" or dates [src/utils/yaml-dump.ts:11]().

**Sources**: [src/utils/serialize-tree.ts:1-124](), [src/utils/yaml-dump.ts:1-14](), [src/tests/serialization.test.ts:7-70]()

---

## Node Naming and Cleanup

Figma often generates "noise" names (e.g., `Rectangle 12`, `Frame 5`) that consume token budget without adding design intent.

### Noise Detection
The `isNoiseName` function identifies names that should be dropped before serialization:
- **Auto-generated**: Matches patterns like `Rectangle \d+` or `Group \d+` [src/utils/node-names.ts:12-17]().
- **TEXT layers**: Always dropped because Figma auto-names them after their content, which is already emitted in the `text` field [src/utils/node-names.ts:29-31]().

### Serialization Wrapping
Before any serializer runs, `wrapForSerialization` is called to strip these noise names. It resolves types from the `elements` map to ensure templated nodes are correctly identified [src/utils/serializable-design.ts:23-34]().

**Sources**: [src/utils/node-names.ts:1-32](), [src/utils/serializable-design.ts:1-37]()

---

## Type Guards and Identity Functions

The `identity.ts` module provides runtime checks for Figma's complex node traits.

```mermaid
graph TD
    subgraph "Identity Check Flow"
        InputNode["Input Node (unknown)"]
        isFrame["isFrame() checks clipsContent"]
        isLayout["isLayout() checks boundingBox"]
        hasAutoLayout["hasAutoLayout() checks layoutMode"]
    end

    InputNode --> isFrame
    InputNode --> isLayout
    
    isFrame -->|"Yes"| hasFlex["hasFlexLayout(): HORIZONTAL/VERTICAL"]
    isFrame -->|"Yes"| hasGrid["hasGridLayout(): GRID"]
    
    hasFlex --> hasAutoLayout
    hasGrid --> hasAutoLayout
    
    subgraph "Flow Determination"
        isInFlow["isInAutoLayoutFlow()"]
    end
    
    isLayout --> isInFlow
    hasAutoLayout --> isInFlow
```

### Key Type Guards
- **isFrame**: Checks for `HasFramePropertiesTrait` by looking for the `clipsContent` boolean [src/utils/identity.ts:29-36]().
- **hasAutoLayout**: Returns true if a node uses either Flex (Horizontal/Vertical) or Grid layout modes [src/utils/identity.ts:85-87]().
- **isInAutoLayoutFlow**: Determines if a node is a child of an auto-layout frame and is not absolutely positioned [src/utils/identity.ts:98-100]().
- **isStrokeWeights**: Validates if an object contains individual `top`, `right`, `bottom`, and `left` stroke widths [src/utils/identity.ts:102-111]().

**Sources**: [src/utils/identity.ts:1-138]()

---

## Common Utilities

The `common.ts` module provides math, string, and filesystem helpers.

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `downloadFigmaImage` | Downloads image and saves locally | Uses `fetch` and `fs.createWriteStream` with path validation [src/utils/common.ts:14-83]() |
| `removeEmptyKeys` | Recursively cleans objects | Skips empty arrays `[]` and empty objects `{}` to reduce payload size [src/utils/common.ts:95-131]() |
| `generateCSSShorthand` | Converts 4-side values to CSS | Handles 1, 2, 3, or 4-value shorthand logic (e.g., `10px 20px`) [src/utils/common.ts:148-183]() |
| `pixelRound` | Rounds to 2 decimal places | Ensures pixel values like `10.123` become `10.12` [src/utils/common.ts:200-205]() |
| `exhaustiveCheck` | TS Exhaustiveness Guard | Throws error if a discriminated union branch is missed [src/utils/common.ts:216-218]() |

**Sources**: [src/utils/common.ts:1-226]()

---

## Logging and Debugging

The `Logger` utility provides a unified interface for stdout/stderr logging that adapts based on the transport mode (HTTP vs. Stdio).

- **Logger.log**: In HTTP mode, logs to `console.log`. In Stdio mode, logs to `console.error` to avoid corrupting the MCP JSON-RPC stream [src/utils/logger.ts:4-12]().
- **writeLogs**: A development-only utility that writes arbitrary debug data to the `/logs` directory for inspection [src/utils/logger.ts:20-41]().

**Sources**: [src/utils/logger.ts:1-42]()

---

## Implementation Diagram: Data Transformation Flow

This diagram bridges the Natural Language space (Designer intent) to Code Entity Space (Utility functions).

```mermaid
sequenceDiagram
    participant D as Designer (Figma)
    participant E as Extraction System
    participant U as Utility Functions
    participant S as Serialization

    D->>E: Creates "Rectangle 1" with 10px Padding
    E->>U: isAutoGeneratedName("Rectangle 1")
    U-->>E: true (Mark as Noise)
    E->>U: generateCSSShorthand({top:10, ...})
    U-->>E: "10px"
    E->>U: pixelRound(10.555)
    U-->>E: 10.56
    E->>U: wrapForSerialization(design)
    Note over U: stripNoiseName() removes "Rectangle 1"
    U-->>S: SerializableDesign
    S->>U: serializeAsTree(design)
    Note over U: renderNode() formats as [RECTANGLE] #1:1 ...
```

**Sources**: [src/utils/node-names.ts:29-31](), [src/utils/common.ts:148-183](), [src/utils/serializable-design.ts:23-34](), [src/utils/serialize-tree.ts:52-103]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src/telemetry/capture.ts](src/telemetry/capture.ts)
- [src/tests/integration.test.ts](src/tests/integration.test.ts)

</details>



This guide provides comprehensive information for contributors developing the figma-developer-mcp codebase. It covers development environment setup, build processes, testing strategies, and release workflows.

For architectural concepts and component interactions, see [Architecture](#3). For specific API references, see [API Reference](#4). For detailed project organization, see [Project Structure](#5.1).

---

## Development Environment Setup

The project requires Node.js 18.0.0 or higher and uses `pnpm` as the package manager.

### Initial Setup Process

```mermaid
graph TB
    Clone["git clone repository"]
    Install["pnpm install"]
    Env["Create .env file<br/>FIGMA_API_KEY=xxx"]
    Build["pnpm build"]
    Test["pnpm test"]
    Dev["pnpm dev"]
    
    Clone --> Install
    Install --> Env
    Env --> Build
    Build --> Test
    Test --> Dev
    
    Dev --> LocalTest["Connect via<br/>http://localhost:3333/mcp"]
```

**Sources:** [CONTRIBUTING.md:27-73](), [CLAUDE.md:7-17]()

---

## Development Scripts

The development environment is driven by `pnpm` scripts defined in the root configuration.

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `pnpm dev` | Development with watch + auto-restart (HTTP mode) |
| `dev:cli` | `pnpm dev:cli` | Development mode (stdio) |
| `build` | `tsup` | Production build (outputs to `dist/`) |
| `type-check` | `tsc --noEmit` | TypeScript type checking only |
| `test` | `vitest` | Run Vitest test suite |
| `lint` | `eslint` | Lint codebase |
| `format` | `prettier` | Format code |
| `inspect` | `pnpx @modelcontextprotocol/inspector` | MCP debugging tool |

**Sources:** [CLAUDE.md:7-17](), [CONTRIBUTING.md:87-95]()

---

## Development Workflow

### Watch Mode Development

The development server uses `tsup` with watch mode to automatically rebuild on file changes. The server entry points distinguish between library usage and CLI execution.

```mermaid
graph LR
    FileChange["File Change<br/>src/**/*.ts"]
    Tsup["tsup --watch<br/>Rebuild"]
    Output["dist/ output"]
    Server["src/server.ts<br/>startServer()"]
    Client["MCP Client<br/>(Cursor/Claude Desktop)"]
    
    FileChange --> Tsup
    Tsup --> Output
    Output --> Server
    Server --> Client
    
    Client -.->|Test changes| FileChange
```

The codebase uses `~/` as a path alias for `src/`. For details on the directory organization, see [Project Structure](#5.1).

**Sources:** [CLAUDE.md:41-49](), [CLAUDE.md:89-96]()

---

## Build System

### TypeScript and Bundling

The project uses `tsup` for building, which bundles TypeScript code into ESM. The build produces a dual-output architecture: `dist/index.js` for library consumers and `dist/bin.js` for the CLI.

```mermaid
graph TB
    subgraph "Input Sources"
        TS["src/index.ts<br/>(Library Entry)"]
        Bin["src/bin.ts<br/>(CLI Entry)"]
        TSConfig["tsconfig.json"]
    end
    
    subgraph "Build Process"
        Tsup["tsup<br/>Bundler"]
        TypeCheck["pnpm type-check"]
    end
    
    subgraph "Output"
        DistIndex["dist/index.js<br/>Main Export"]
        DistBin["dist/bin.js<br/>CLI Binary"]
    end
    
    TS --> Tsup
    Bin --> Tsup
    TSConfig --> TypeCheck
    
    Tsup --> DistIndex
    Tsup --> DistBin
```

For a deep dive into the compilation steps and code quality tooling, see [Build System](#5.2).

**Sources:** [CLAUDE.md:9-13](), [CLAUDE.md:43-48]()

---

## Testing Infrastructure

### Testing Approach

The project uses **Vitest** for testing, prioritizing integration tests over unit tests to verify behavior rather than implementation details.

```mermaid
graph TB
    subgraph "Test Suite"
        Unit["Unit Tests<br/>(Transformers/Utils)"]
        Integ["src/tests/integration.test.ts<br/>(MCP Lifecycle)"]
    end
    
    subgraph "Execution"
        Vitest["Vitest Runner"]
        Env["process.env.FIGMA_API_KEY"]
    end
    
    Integ --> Vitest
    Unit --> Vitest
    Env --> Vitest
```

Integration tests often utilize `InMemoryTransport` from the MCP SDK to link a test `Client` and `McpServer` without network overhead. For details on test fixtures and patterns, see [Testing](#5.3).

**Sources:** [src/tests/integration.test.ts:1-40](), [CLAUDE.md:141-152]()

---

## Local Development and Testing

### Connecting to Development Server

During development, the server defaults to HTTP mode on port 3333. AI clients can connect via the Streamable HTTP transport at `/mcp`.

```json
"mcpServers": {
   "Figma-Local": {
      "url": "http://localhost:3333/mcp"
   }
}
```

The `FIGMA_API_KEY` must be provided via `.env` or CLI flags for the server to successfully fetch data.

**Sources:** [CONTRIBUTING.md:75-85](), [CLAUDE.md:85-92]()

---

## Debugging and Telemetry

### MCP Inspector & Capture

The MCP Inspector allows interactive debugging of tools like `get_figma_data` and `download_figma_images`. Internally, the server captures telemetry for these calls to track performance and error rates.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Tool["src/mcp/tools/"]
        Capture["src/telemetry/capture.ts"]
        Svc["src/services/figma.ts"]
    end

    subgraph "Natural Language Space"
        User["Developer"]
        Inspector["MCP Inspector"]
    end

    User --> Inspector
    Inspector -->|Invoke Tool| Tool
    Tool -->|Request Data| Svc
    Tool -->|Log Outcome| Capture
    Capture -->|captureEvent()| PostHog["Telemetry Backend"]
```

**Sources:** [src/telemetry/capture.ts:14-110](), [CLAUDE.md:16-17]()

---

## Release Process

Releases are automated via `release-please`. The workflow relies on **Conventional Commits** to determine version bumps and generate changelogs.

1. **Merge to main**: Triggers `release-please` to update the release PR.
2. **Merge Release PR**: Triggers GitHub Actions to publish to npm.
3. **Versioning**: 
   - `fix:` -> Patch
   - `feat:` -> Minor
   - `feat!:` -> Major

For a detailed walkthrough of the CI/CD pipeline, see [Release Process](#5.4).

**Sources:** [CLAUDE.md:33-40](), [CONTRIBUTING.md:149-158]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/benchmark-simplify.ts](scripts/benchmark-simplify.ts)
- [scripts/compare-formats.ts](scripts/compare-formats.ts)
- [scripts/render-fixture.ts](scripts/render-fixture.ts)
- [src/bin.ts](src/bin.ts)
- [src/commands/fetch.ts](src/commands/fetch.ts)
- [src/index.ts](src/index.ts)
- [src/utils/serialize.ts](src/utils/serialize.ts)

</details>



This document provides a comprehensive overview of the `figma-developer-mcp` codebase organization, directory structure, and key architectural patterns. It serves as a guide for developers understanding how the code is organized and where to find specific functionality.

## Purpose and Scope

The project follows a modular architecture designed around the Model Context Protocol (MCP) specification, with clear separation between transport layers, design extraction logic, and external service integrations. The codebase is organized to support multiple execution modes—primarily as an MCP server (via stdio or HTTP) and as a standalone CLI tool—while maintaining a single source of truth for design simplification.

## Directory Structure Overview

The project uses a standard TypeScript project layout with source code in `src/`, compiled outputs in `dist/`, and supporting automation in `scripts/`.

```mermaid
graph TD
    subgraph "Root_Directory"
        PACKAGE["package.json<br/>Metadata & Deps"]
        TSCONFIG["tsconfig.json<br/>TS Config"] 
        TSUP["tsup.config.ts<br/>Bundler Config"]
    end
    
    subgraph "Source_Code_src"
        BIN_TS["bin.ts<br/>CLI Entry Point"]
        INDEX_TS["index.ts<br/>Library Exports"]
        SERVER_TS["server.ts<br/>MCP Server Logic"]
        CONFIG_TS["config.ts<br/>Config & Auth"]
        
        subgraph "Extractors_extractors"
            EX_INDEX["index.ts<br/>Extraction Engine"]
            EX_TYPES["types.ts<br/>Simplified Schema"]
        end
        
        subgraph "Services_services"
            FIGMA_SVC["figma.ts<br/>Figma API Client"]
            GET_DATA["get-figma-data.ts<br/>Data Pipeline"]
        end
        
        subgraph "Transformers_transformers"
            TRANS_INDEX["index.ts<br/>Property Mappers"]
        end
        
        subgraph "Utils_utils"
            SERIALIZE["serialize.ts<br/>YAML/Tree Output"]
            URL_PARSER["figma-url.ts<br/>URL Parsing"]
        end
    end
    
    subgraph "Scripts_scripts"
        BENCH["benchmark-simplify.ts"]
        COMPARE["compare-formats.ts"]
    end
```

**Sources:** [package.json:1-96](), [src/bin.ts:1-84](), [src/index.ts:1-27]()

## Entry Points and Execution Flow

The project defines two primary entry points that serve different execution contexts:

| Entry Point | File | Purpose | Usage |
|-------------|------|---------|-------|
| **CLI / Binary** | `src/bin.ts` | Main entry for `npx` or local execution. | `npx figma-developer-mcp [flags]` |
| **Library** | `src/index.ts` | Re-exports core types and extraction functions. | `import { extractFromDesign } from '...'` |

### System Mapping: From Command to Execution

The following diagram maps natural language commands to the specific code entities that handle them.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        CMD_START["'npx figma-developer-mcp'"]
        CMD_FETCH["'figma-developer-mcp fetch [url]'"]
    end
    
    subgraph "Code_Entity_Space"
        BIN["src/bin.ts<br/>cli() / main()"]
        FETCH_CMD["src/commands/fetch.ts<br/>fetchCommand"]
        CONFIG_GEN["src/config.ts<br/>getServerConfig()"]
        START_SRV["src/server.ts<br/>startServer()"]
        FIGMA_DATA["src/services/get-figma-data.ts<br/>getFigmaData()"]
    end
    
    CMD_START --> BIN
    BIN --> CONFIG_GEN
    BIN --> START_SRV
    
    CMD_FETCH --> FETCH_CMD
    FETCH_CMD --> FIGMA_DATA
```

**Sources:** [src/bin.ts:8-83](), [src/commands/fetch.ts:15-135](), [src/server.ts:5-5]()

## Core Module Organization

### Root Level Files (`src/`)

- **`src/bin.ts`**: Uses the `cleye` library to parse flags like `--figma-api-key`, `--stdio`, and `--format`. It orchestrates the transition from CLI to server or command execution. [src/bin.ts:8-64]()
- **`src/index.ts`**: The public API surface. It exports the primary extraction functions like `extractFromDesign` and `simplifyRawFigmaObject`, along with built-in extractor presets. [src/index.ts:13-26]()
- **`src/config.ts`**: Manages the configuration hierarchy. It resolves settings from CLI flags, environment variables, and defaults. [src/bin.ts:81-81]()
- **`src/server.ts`**: Contains the logic to initialize the MCP server, register tools, and handle transport (stdio or HTTP). [src/bin.ts:82-82]()

### Services Layer (`src/services/`)

- **`src/services/figma.ts`**: Encapsulates the `FigmaService` class, which handles authenticated requests to the Figma REST API, including image downloads and node retrieval. [src/commands/fetch.ts:9-9]()
- **`src/services/get-figma-data.ts`**: Implements the core business logic of fetching raw data, passing it through the extraction pipeline, and formatting the result. [src/commands/fetch.ts:12-12]()

### Extraction & Transformation (`src/extractors/` & `src/transformers/`)

This is the "brain" of the project, responsible for context reduction.
- **`src/extractors/index.ts`**: Orchestrates the tree traversal. It uses `ExtractorFn` types to walk the Figma node tree and build a `SimplifiedDesign`. [src/index.ts:5-11]()
- **`src/extractors/builtin.ts`**: Contains the logic for specific data types: `layoutExtractor`, `textExtractor`, `visualsExtractor`, and `componentExtractor`. [src/index.ts:16-19]()
- **`src/transformers/`**: (Internal to extractors) Logic that converts Figma's internal property formats into web-standard representations (e.g., CSS-like layout).

### Utilities (`src/utils/`)

- **`src/utils/serialize.ts`**: Provides `serializeResult`, which converts the simplified design into `yaml`, `json`, or the token-efficient `tree` format. [src/utils/serialize.ts:17-21]()
- **`src/utils/serialize-tree.ts`**: Implementation of the custom indented tree format designed for LLM consumption. [src/utils/serialize.ts:1-1]()
- **`src/utils/figma-url.ts`**: Logic for parsing Figma URLs to extract `fileKey` and `nodeId`. [src/commands/fetch.ts:89-91]()

## Scripts and Development Tools (`scripts/`)

The project includes specialized scripts for performance tuning and format validation:

- **`scripts/benchmark-simplify.ts`**: Measures the performance of the simplification pipeline, reporting wall time, memory usage, and node counts. [scripts/benchmark-simplify.ts:1-38]()
- **`scripts/compare-formats.ts`**: Compares the byte size and efficiency of `yaml` vs `json` vs `tree` formats on real Figma fixtures. [scripts/compare-formats.ts:1-9]()
- **`scripts/render-fixture.ts`**: Utility to convert saved JSON fixtures into different formats for testing or sub-agent ingestion. [scripts/render-fixture.ts:1-8]()

## Data Flow Architecture

The following diagram illustrates how data flows from the Figma API through the internal structure to the final output.

```mermaid
graph TD
    subgraph "External_Input"
        API_RES["Figma API JSON"]
    end
    
    subgraph "Extraction_Pipeline"
        WALK["src/extractors/index.ts<br/>simplifyRawFigmaObject()"]
        EXT_L["layoutExtractor"]
        EXT_T["textExtractor"]
        EXT_V["visualsExtractor"]
    end
    
    subgraph "Transformation"
        TRANS["src/transformers/<br/>CSS-like Mapping"]
    end
    
    subgraph "Output_Formatting"
        WRAP["src/utils/serializable-design.ts<br/>wrapForSerialization()"]
        SER["src/utils/serialize.ts<br/>serializeResult()"]
    end
    
    API_RES --> WALK
    WALK --> EXT_L & EXT_T & EXT_V
    EXT_L & EXT_T & EXT_V --> TRANS
    TRANS --> WRAP
    WRAP --> SER
    SER -->|yaml/json/tree| STDOUT["Stdout / MCP Response"]
```

**Sources:** [src/index.ts:14-15](), [src/utils/serialize.ts:17-21](), [scripts/benchmark-simplify.ts:150-178]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [eslint.config.js](eslint.config.js)
- [lefthook.yml](lefthook.yml)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/scan-hidden-chars.mjs](scripts/scan-hidden-chars.mjs)
- [tsconfig.json](tsconfig.json)
- [tsup.config.ts](tsup.config.ts)

</details>



This document describes the build system, compilation process, and tooling configuration for the figma-developer-mcp project. It covers TypeScript compilation, bundling, code quality enforcement, and the development workflow.

---

## Overview

The build system transforms TypeScript source code in `src/` into distributable JavaScript in `dist/`. It uses modern tooling optimized for Node.js libraries with a focus on developer experience and fast iteration cycles.

**Core Components:**
- **Build Tool:** `tsup` - zero-config TypeScript bundler using esbuild [tsup.config.ts:1-21]()
- **Type Checker:** `tsc` - TypeScript compiler for type validation [tsconfig.json:1-33]()
- **Linter:** `eslint` - code quality and style enforcement [eslint.config.js:1-55]()
- **Formatter:** `prettier` - consistent code formatting [package.json:90-92]()
- **Test Runner:** `vitest` - unit and integration testing [package.json:102-104]()
- **Package Manager:** `pnpm` - fast, disk-efficient dependency management [pnpm-lock.yaml:1-7]()

**Sources:** [package.json:1-105](), [tsup.config.ts:1-21]()

---

## Build Pipeline

The following diagram illustrates the complete build pipeline from source to distribution:

```mermaid
graph LR
    subgraph "Source"
        TS["TypeScript Files<br/>src/**/*.ts"]
        TSConfig["tsconfig.json"]
    end
    
    subgraph "Build Tools"
        TSUP["tsup<br/>(esbuild)"]
        TSC["tsc<br/>--noEmit"]
    end
    
    subgraph "Output"
        JS_BIN["dist/bin.js<br/>(CLI Entry)"]
        JS_IDX["dist/index.js<br/>(Library Entry)"]
        JS_MCP["dist/mcp-server.js<br/>(Server Entry)"]
        DTS["dist/**/*.d.ts<br/>(Type Declarations)"]
    end
    
    TS --> TSUP
    TSConfig --> TSUP
    TSConfig --> TSC
    TS --> TSC
    
    TSUP --> JS_BIN
    TSUP --> JS_IDX
    TSUP --> JS_MCP
    TSUP --> DTS
    TSC -.->|validation only| TS
```

**Build Process:**
1. `tsup` reads TypeScript files from `src/` and [tsconfig.json:1-33]().
2. esbuild (via tsup) transpiles TypeScript to ESM JavaScript [tsup.config.ts:9]().
3. Dual-entry points are generated: `dist/index.js` for programmatic use and `dist/bin.js` for CLI execution [tsup.config.ts:8]().
4. Type declaration files (`.d.ts`) are generated for the entire library [tsconfig.json:20]().
5. `tsc` validates types separately via the `type-check` script [pnpm-lock.yaml:12]().

**Sources:** [tsup.config.ts:1-21](), [tsconfig.json:1-33]()

---

## TypeScript Configuration

The TypeScript compiler configuration in [tsconfig.json:1-33]() defines the compilation behavior:

| Setting | Value | Purpose |
|---------|-------|---------|
| `target` | `ES2022` | Output JavaScript version [tsconfig.json:9]() |
| `module` | `NodeNext` | Module system for Node.js ESM [tsconfig.json:11]() |
| `moduleResolution` | `NodeNext` | Node.js module resolution strategy [tsconfig.json:12]() |
| `outDir` | `./dist` | Compiled output directory [tsconfig.json:19]() |
| `rootDir` | `src` | Source files root [tsconfig.json:4]() |
| `declaration` | `true` | Generate `.d.ts` files [tsconfig.json:20]() |
| `strict` | `true` | Enable all strict type checks [tsconfig.json:27]() |

**Path Mapping:**
```typescript
"paths": {
  "~/*": ["./src/*"]
}
```
Allows imports like `import { foo } from "~/utils/common"` instead of relative paths [tsconfig.json:5-7]().

**Sources:** [tsconfig.json:1-33]()

---

## Build Tooling

### tsup Bundler

The project uses `tsup` as its primary build tool, configured via [tsup.config.ts:1-21]().

**Key Features:**
- **Clean Output:** The `clean: true` flag ensures `dist/` is wiped before every build [tsup.config.ts:7]().
- **ESM Architecture:** Output format is strictly `esm` [tsup.config.ts:9]().
- **Minification:** Code is minified in production builds, but left readable in development [tsup.config.ts:10]().
- **Environment Injection:** The `NPM_PACKAGE_VERSION` is injected into the code at build time [tsup.config.ts:17-19]().

**Development Mode:**
When running in dev mode, `tsup` automatically executes `node dist/bin.js` upon a successful build [tsup.config.ts:16]().

**Sources:** [tsup.config.ts:1-21]()

---

## Code Quality Tools

### ESLint Configuration

The project uses the flat config format ([eslint.config.js:1-55]()) with specific rules for TypeScript and Vitest:

```mermaid
graph LR
    ESLintConfig["eslint.config.js"]
    
    subgraph "Plugins"
        JSRecommended["@eslint/js<br/>recommended"]
        TSPlugin["@typescript-eslint/eslint-plugin"]
        PrettierConfig["eslint-config-prettier"]
    end
    
    subgraph "Rules"
        NoUnused["@typescript-eslint/no-unused-vars"]
        NoAny["@typescript-eslint/no-explicit-any"]
        NoUndef["no-undef: off"]
    end
    
    ESLintConfig --> JSRecommended
    ESLintConfig --> TSPlugin
    ESLintConfig --> PrettierConfig
    
    TSPlugin --> NoUnused
    TSPlugin --> NoAny
    TSPlugin --> NoUndef
```

**Key Rules:**
- `no-undef: "off"`: Disabled because TypeScript handles global variable checking [eslint.config.js:26]().
- `@typescript-eslint/no-unused-vars`: Set to `error`, ignoring variables prefixed with `_` [eslint.config.js:28]().
- `@typescript-eslint/no-explicit-any`: Set to `warn` to discourage type-safety escapes [eslint.config.js:29]().

**Sources:** [eslint.config.js:1-55]()

### Security Scanning

The project includes a custom script `scripts/scan-hidden-chars.mjs` to detect invisible Unicode characters and Markdown side-channels [scripts/scan-hidden-chars.mjs:1-15]().

**Detection Vectors:**
- **Tag Characters:** U+E0000–E007F used for prompt injection [scripts/scan-hidden-chars.mjs:29]().
- **Trojan Source:** BiDi control characters that manipulate code rendering [scripts/scan-hidden-chars.mjs:36]().
- **Markdown Side-channels:** Long HTML comments or hidden reference links [scripts/scan-hidden-chars.mjs:153-181]().

**Sources:** [scripts/scan-hidden-chars.mjs:1-181]()

---

## Pre-commit Hooks

Automation is managed via `lefthook` [lefthook.yml:1-16]().

| Hook | Command | Purpose |
|------|---------|---------|
| `format` | `prettier --write` | Ensures code style consistency [lefthook.yml:4-6]() |
| `lint` | `eslint` | Validates code quality [lefthook.yml:7-9]() |
| `type-check` | `tsc --noEmit` | Validates TypeScript types [lefthook.yml:10-12]() |
| `scan-hidden-chars` | `node scripts/scan-hidden-chars.mjs` | Security scan for hidden characters [lefthook.yml:13-15]() |

**Sources:** [lefthook.yml:1-16]()

---

## CI/CD Pipeline

The GitHub Actions workflow ([.github/workflows/ci.yml:1-30]()) mirrors the local development checks to ensure code quality on pull requests.

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Setup as setup-action
    participant Script as scripts/scan-hidden-chars.mjs
    participant Tool as pnpm lint/test/type-check
    
    GH->>Setup: Initialize environment
    GH->>Script: Scan for hidden characters
    GH->>Tool: pnpm prettier --check
    GH->>Tool: pnpm lint
    GH->>Tool: pnpm type-check
    GH->>Tool: pnpm test
```

**Sources:** [.github/workflows/ci.yml:1-30]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CLAUDE.md](CLAUDE.md)
- [scripts/benchmark-simplify.ts](scripts/benchmark-simplify.ts)
- [scripts/compare-formats.ts](scripts/compare-formats.ts)
- [scripts/render-fixture.ts](scripts/render-fixture.ts)
- [src/telemetry/capture.ts](src/telemetry/capture.ts)
- [src/tests/integration.test.ts](src/tests/integration.test.ts)
- [src/tests/layout-alignment.test.ts](src/tests/layout-alignment.test.ts)
- [src/tests/serialization.test.ts](src/tests/serialization.test.ts)
- [src/tests/tree-walker.test.ts](src/tests/tree-walker.test.ts)
- [src/utils/node-names.ts](src/utils/node-names.ts)
- [src/utils/serializable-design.ts](src/utils/serializable-design.ts)
- [src/utils/serialize-tree.ts](src/utils/serialize-tree.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



This page explains the testing strategy for the figma-developer-mcp project, including the shift from pure integration testing to a robust suite of unit and integration tests powered by **Vitest**. It covers test configuration, the data processing pipeline validation, and specialized benchmark scripts.

## Purpose and Scope

The testing system ensures the accuracy of the Figma-to-AI data transformation pipeline. It validates that complex Figma layouts (Auto Layout, CSS Grid) are correctly simplified into token-efficient formats (Tree, YAML, JSON) without losing design intent.

The suite covers:
- **Unit Testing**: Specific logic for layout alignment, style deduplication, and tree walking.
- **Integration Testing**: End-to-end tool invocation through the MCP protocol.
- **Serialization Testing**: Verification of the custom `tree` format and YAML/JSON outputs.
- **Performance Benchmarking**: Wall-time and memory profiling for large Figma files.

## Test Framework Architecture

The project uses **Vitest** for its modern ESM support and speed. Tests leverage the MCP SDK's in-memory transport to simulate client-server communication.

### Testing Component Map
The following diagram bridges the Natural Language concepts to the specific code entities responsible for testing and execution.

```mermaid
graph TB
    subgraph "Test Space (Vitest)"
        WalkerTest["tree-walker.test.ts"]
        LayoutTest["layout-alignment.test.ts"]
        SerialTest["serialization.test.ts"]
        IntegTest["integration.test.ts"]
    end

    subgraph "Code Entity Space (Source)"
        NodeWalker["extractFromDesign()<br/>node-walker.ts"]
        Simplify["simplifyRawFigmaObject()<br/>design-extractor.ts"]
        LayoutTrans["buildSimplifiedLayout()<br/>transformers/layout.ts"]
        TreeSerial["serializeAsTree()<br/>utils/serialize-tree.ts"]
        McpSrv["createServer()<br/>mcp/index.ts"]
    end

    WalkerTest --"tests"--> NodeWalker
    WalkerTest --"tests"--> Simplify
    LayoutTest --"tests"--> LayoutTrans
    SerialTest --"tests"--> TreeSerial
    IntegTest --"tests"--> McpSrv

    subgraph "Infrastructure"
        InMemory["InMemoryTransport<br/>@modelcontextprotocol/sdk"]
        VitestCfg["vitest.config.ts"]
    end

    IntegTest --> InMemory
```

**Sources:** [src/tests/tree-walker.test.ts:1-7](), [src/tests/layout-alignment.test.ts:1-3](), [src/tests/serialization.test.ts:1-4](), [src/tests/integration.test.ts:1-7](), [vitest.config.ts:1-10]()

## Running Tests

### Basic Execution
Run the full suite using Vitest:
```bash
pnpm test
```

### Targeted Testing
To run specific tests or patterns:
```bash
pnpm test -- path/to/test.ts           # Run specific file
pnpm test -- --testNamePattern="gap"   # Run tests matching pattern
```

**Sources:** [CLAUDE.md:12-31](), [CLAUDE.md:141-150]()

## Unit Testing Patterns

### Layout and Alignment
The `layout-alignment.test.ts` file validates the conversion of Figma's Auto Layout properties to CSS-like properties used in the simplified output. It uses `test.each` for parameter-driven testing of alignment enums.

| Figma Property | Input Value | Expected CSS |
| :--- | :--- | :--- |
| `primaryAxisAlignItems` | `MAX` | `flex-end` |
| `primaryAxisAlignItems` | `SPACE_BETWEEN` | `space-between` |
| `counterAxisAlignItems` | `CENTER` | `center` |
| `counterAxisAlignItems` | `BASELINE` | `baseline` |

**Sources:** [src/tests/layout-alignment.test.ts:24-73]()

### Tree Traversal and Extraction
The `tree-walker.test.ts` validates the `extractFromDesign` function, ensuring that the recursive traversal correctly handles:
- **Visibility Filtering**: Invisible nodes are excluded from the output [src/tests/tree-walker.test.ts:54-62]().
- **Style Deduplication**: Identical styles (e.g., same hex color) are hoisted into `globalVars` and referenced by ID to save tokens [src/tests/tree-walker.test.ts:107-122]().
- **Depth Limiting**: The `maxDepth` option correctly truncates the tree [src/tests/tree-walker.test.ts:78-91]().

### Serialization
Tests in `serialization.test.ts` verify that the output formats are optimized for LLM context windows:
- **Tree Format**: Validates the positional encoding `[TYPE] "name" #id` which eliminates repetitive JSON/YAML keys [src/utils/serialize-tree.ts:6-18](), [src/tests/serialization.test.ts:102-124]().
- **Noise Reduction**: Validates that auto-generated names (e.g., "Rectangle 12") are stripped via `isNoiseName` [src/utils/node-names.ts:1-31](), [src/utils/serializable-design.ts:23-34]().

## Integration Testing

Integration tests use the real `createServer` logic but mock the network layer using `InMemoryTransport`.

```mermaid
sequenceDiagram
    participant Test as integration.test.ts
    participant Client as MCP Client
    participant Server as McpServer (src/mcp/index.ts)
    participant Figma as Figma API

    Test->>Server: createServer(config)
    Test->>Client: new Client()
    Test->>Client: connect(InMemoryTransport)
    
    Test->>Client: request("tools/call", { name: "get_figma_data" })
    Client->>Server: Forward request
    Server->>Figma: GET /v1/files/:key
    Figma-->>Server: Raw JSON
    Server->>Server: simplifyRawFigmaObject()
    Server-->>Client: Serialized Tree/YAML
    Client-->>Test: Tool Result
    Test->>Test: expect(parsed).toBeDefined()
```

**Sources:** [src/tests/integration.test.ts:13-70]()

## Performance and Benchmarking

The project includes specialized scripts to profile the simplification pipeline on large real-world Figma files.

### Benchmark Script (`scripts/benchmark-simplify.ts`)
This script measures:
- **Wall Time**: Total time for simplification and serialization.
- **Memory Usage**: RSS growth during processing.
- **Compression Ratio**: Comparison between raw Figma JSON size and simplified Tree/YAML/JSON size.
- **CPU Profiling**: Optional V8 CPU profiling written to `logs/benchmark.cpuprofile`.

**Sources:** [scripts/benchmark-simplify.ts:1-38](), [scripts/benchmark-simplify.ts:182-198]()

### Render Fixture (`scripts/render-fixture.ts`)
Used to pre-render saved `SimplifiedDesign` objects into different formats for manual inspection or secondary benchmarking without re-fetching from the Figma API.

**Sources:** [scripts/render-fixture.ts:1-13]()

## Test Fixture Requirements

To run integration tests, you must provide a valid Figma API key and file key in a `.env` file:

```env
FIGMA_API_KEY=your_token
FIGMA_FILE_KEY=your_file_id
RUN_FIGMA_INTEGRATION=1
```

**Sources:** [src/tests/integration.test.ts:11-21](), [.env.example:1-11]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/release.md](.claude/commands/release.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.nvmrc](.nvmrc)
- [eslint.config.js](eslint.config.js)
- [lefthook.yml](lefthook.yml)
- [release-please-config.json](release-please-config.json)
- [scripts/scan-hidden-chars.mjs](scripts/scan-hidden-chars.mjs)
- [server.json](server.json)
- [src/tests/built-in-style-key.test.ts](src/tests/built-in-style-key.test.ts)

</details>



This document describes the versioning, changelog management, and publication workflow for the `figma-developer-mcp` package. The project utilizes a modern CI/CD pipeline leveraging `release-please` for automated versioning and GitHub Actions for deployment to npm and the MCP registry.

---

## Overview

The release process is primarily automated through GitHub Actions and the `release-please` workflow. It ensures:
- **Semantic versioning** compliance based on Conventional Commits.
- **Automated changelog generation** from merged pull requests.
- **Automated publishing** to the npm registry via OIDC trusted publishing.
- **MCP Registry synchronization** by updating `server.json` and using `mcp-publisher`.

```mermaid
graph TD
    subgraph "Development"
        PR["Pull Request"]
        ConvCommits["Conventional Commits<br/>(feat:, fix:, chore:)"]
        Merge["Merge to main"]
    end
    
    subgraph "Release Preparation (Automation)"
        RP_PR["release-please PR<br/>(Automatic)"]
        Merge_RP["Merge Release PR"]
    end
    
    subgraph "CI/CD Pipeline (.github/workflows/release.yml)"
        Build["pnpm build"]
        NPMPub["pnpm publish<br/>(NPM Registry)"]
        UpdateServer["Update server.json<br/>(jq)"]
        MCPPub["mcp-publisher<br/>(MCP Registry)"]
    end
    
    PR --> ConvCommits
    ConvCommits --> Merge
    Merge --> RP_PR
    RP_PR --> Merge_RP
    Merge_RP --> Build
    Build --> NPMPub
    NPMPub --> UpdateServer
    UpdateServer --> MCPPub
```

**Sources:** [.github/workflows/release.yml:1-71](), [release-please-config.json:1-11]()

---

## Automated Workflow (release-please)

The project uses `release-please` to manage releases. When commits with specific prefixes (Conventional Commits) are merged into the `main` branch, the bot automatically opens or updates a "Release PR".

### Conventional Commits
The version bump is determined by the commit types:
- `feat:` triggers a **minor** bump (e.g., 0.6.0 → 0.7.0).
- `fix:` triggers a **patch** bump (e.g., 0.6.4 → 0.6.5).
- `feat!:` or `fix!:` (or commits with `BREAKING CHANGE` in footer) trigger a **major** bump.

### Release-Please Configuration
The behavior is defined in `release-please-config.json`, which specifies the package as a `node` type and enables minor bumps for pre-major versions ([release-please-config.json:4-6]()).

**Sources:** [release-please-config.json:1-11](), [.github/workflows/release.yml:20-21]()

---

## CI/CD Pipeline Implementation

The Release workflow is triggered on every push to the `main` branch, but its primary logic executes only when a release is actually created by the `release-please-action`.

### Release Job Lifecycle
The workflow defined in [.github/workflows/release.yml]() performs the following steps:

1.  **Release Detection**: Runs `google-github-actions/release-please-action@v4` to check if a release PR was merged [.github/workflows/release.yml:20-21]().
2.  **Environment Setup**: Configures Node.js (v24) and pnpm (v10.10.0) [.github/workflows/release.yml:26-35]().
3.  **Validation**: Runs `pnpm type-check` to ensure code integrity before publishing [.github/workflows/release.yml:41-43]().
4.  **Build**: Executes `pnpm build` to generate the `dist/` directory [.github/workflows/release.yml:45-47]().
5.  **NPM Publication**: Publishes the package using OIDC trusted publishing (no manual tokens required) [.github/workflows/release.yml:49-53]().
6.  **Registry Sync**: 
    - Uses `jq` to update the version and package version in `server.json` [.github/workflows/release.yml:55-59]().
    - Installs and executes `mcp-publisher` to update the Model Context Protocol registry [.github/workflows/release.yml:61-70]().

### Data Flow: Version Synchronization
```mermaid
graph LR
    subgraph "Source"
        RP_Out["release-please outputs"]
    end

    subgraph "Files"
        PkgJson["package.json"]
        ServerJson["server.json"]
    end

    subgraph "Registries"
        NPM["NPM Registry"]
        MCP["MCP Registry"]
    end

    RP_Out -- "major.minor.patch" --> ServerJson
    RP_Out -- "major.minor.patch" --> PkgJson
    PkgJson -- "pnpm publish" --> NPM
    ServerJson -- "mcp-publisher" --> MCP
```

**Sources:** [.github/workflows/release.yml:57-58](), [server.json:9-14]()

---

## Claude Release Command Workflow

For maintainers using Claude (with the `.claude/commands` enabled), a specific release workflow is documented in `.claude/commands/release.md`. This provides a guided interface for reviewing and merging releases.

### Steps in the Command Workflow
1.  **Check for PR**: Uses `gh pr list` to find PRs with the `autorelease: pending` label [.claude/commands/release.md:8]().
2.  **Review Changes**: Displays the pending changelog and version bump using `gh pr view` [.claude/commands/release.md:12-18]().
3.  **Merge Strategy**: Merges the release PR using `--rebase` rather than squash [.claude/commands/release.md:27-34]().
    - *Rationale*: Rebase preserves the bot's authorship and the clean `chore(main): release X.Y.Z` commit message [.claude/commands/release.md:29-33]().
4.  **Verification**: Monitors the GitHub Action run to ensure the release completes successfully [.claude/commands/release.md:36-38]().
5.  **Curated Notes**: After the mechanical release, maintainers are encouraged to run `/release-notes` to provide "brand-voice" highlights [.claude/commands/release.md:43-47]().

**Sources:** [.claude/commands/release.md:1-48]()

---

## Pre-Release Validation (CI)

Before a release can be triggered, all changes must pass the standard CI pipeline.

### CI Checks
The workflow in [.github/workflows/ci.yml]() runs on every pull request to `main`:
- **Hidden Character Scan**: Runs `scripts/scan-hidden-chars.mjs` to detect prompt injection vectors or Trojan Source attacks [.github/workflows/ci.yml:16-17]().
- **Formatting & Linting**: Checks code style via `prettier` and `eslint` [.github/workflows/ci.yml:19-23]().
- **Type Safety**: Runs `pnpm type-check` [.github/workflows/ci.yml:25-26]().
- **Unit Testing**: Executes `pnpm test` via Vitest [.github/workflows/ci.yml:28-29]().

### Security Scanning
The `scripts/scan-hidden-chars.mjs` script is a critical part of the release process, scanning for:
- **Tag Characters** (U+E0000–E007F) used for hidden prompt encoding [scripts/scan-hidden-chars.mjs:29]().
- **BiDi Control Characters** used in Trojan Source attacks [scripts/scan-hidden-chars.mjs:36]().
- **Markdown Side-channels** like long HTML comments or hidden reference links [scripts/scan-hidden-chars.mjs:153-181]().

**Sources:** [.github/workflows/ci.yml:1-30](), [scripts/scan-hidden-chars.mjs:1-55](), [scripts/scan-hidden-chars.mjs:151-181]()

---

## Local Development Hooks

To maintain release quality, `lefthook` is used to run checks locally before commits are pushed.

| Hook | Command | Target Files |
|------|---------|--------------|
| `format` | `pnpm prettier --write` | `.ts, .js, .json, .md` |
| `lint` | `pnpm eslint` | `.ts, .js` |
| `type-check` | `pnpm type-check` | `.ts, .js` |
| `scan-hidden-chars` | `node scripts/scan-hidden-chars.mjs` | All source and config files |

**Sources:** [lefthook.yml:1-16]()

---

# Page: Changelog

# Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This page provides a detailed technical history of all releases for the `figma-developer-mcp` package. It tracks the evolution of the server from its initial HTTP foundation to the current high-performance extraction pipeline. Key milestones documented here include the transition to modular extractors, the introduction of CSS Grid support, style deduplication, and the experimental tree output format.

For information about planned future features, see [Roadmap](). For details on the release process and version management, see [Release Process]().

---

## Version History Overview

The project follows semantic versioning (MAJOR.MINOR.PATCH) and uses `release-please` for automated changelog management and versioning.

### System Evolution Map

This diagram illustrates how core code entities and architectural patterns have evolved across major release cycles.

```mermaid
graph TD
    subgraph "Early Foundation (v0.2.x - v0.4.x)"
        V_HTTP["HTTP Transport<br/>(Express-based)"]
        V_AUTH["Auth: PAT & OAuth"]
        V_CURL["Curl Fallback<br/>(undici/fetch)"]
    end

    subgraph "Architecture Overhaul (v0.5.x - v0.10.x)"
        V_EXTRACT["Modular Extractor System<br/>(src/extractors/index.ts)"]
        V_JIMP["Jimp Image Processing<br/>(src/services/download-figma-images.ts)"]
        V_TELE["PostHog Telemetry<br/>(src/telemetry/posthog.ts)"]
    end

    subgraph "Performance & Modernization (v0.11.x - v0.13.x)"
        V_GRID["CSS Grid Support<br/>(src/transformers/layout.ts)"]
        V_DEDUPE["Style Deduplication<br/>(src/extractors/index.ts)"]
        V_TREE["Tree Output Format<br/>(src/utils/serialize-tree.ts)"]
    end

    V_HTTP --> V_EXTRACT
    V_EXTRACT --> V_GRID
```

**Sources**: [package.json:2-3](), [CHANGELOG.md:1-139](), [src/extractors/index.ts:1-50]()

---

## Current Release: v0.13.2

**Type**: Patch Release (2026-06-18)

### Technical Improvements
*   **Gradient Opacity Fix**: Correctly applies paint-level opacity to gradient fills during transformation.
*   **Output Optimization**: Dropped redundant and auto-generated node names (e.g., "Frame 1", "Rectangle 5") from serialized output to save tokens. [CHANGELOG.md:15-15]()
*   **CSS Grid Support**: Introduced full support for Figma Grid layouts, mapping them to CSS Grid properties. [CHANGELOG.md:22-22]()
*   **Style Deduplication**: Implemented logic to detect and deduplicate repeated styles and subtrees, significantly shrinking the context sent to LLMs. [CHANGELOG.md:23-23]()

**Sources**: [CHANGELOG.md:3-35](), [package.json:3-3]()

---

## Major Release Series

### v0.13.x Series - Optimization & Layout
This series focused on reducing the token footprint of Figma data while increasing layout fidelity.

| Version | Feature | Technical Implementation |
| :--- | :--- | :--- |
| **0.13.0** | **CSS Grid** | Maps `layoutMode: "GRID"` to CSS Grid in `transformLayout`. |
| **0.13.0** | **Style Hoisting** | `extractDesign` now identifies repeated `fills` and `effects` to deduplicate them. |
| **0.13.0** | **Tree Format** | Defaulted output to the new `tree` format instead of `yaml`. |
| **0.13.1** | **Name Filtering** | Filters out default Figma names like "Vector" or "Group". |

**Sources**: [CHANGELOG.md:17-36]()

### v0.12.x Series - Token Efficiency & API Flexibility
Introduced experimental features for high-density design context.

*   **Experimental Tree Format**: Added `serialize-tree.ts` to provide a more compact representation of the design hierarchy compared to standard YAML. [CHANGELOG.md:41-41]()
*   **Per-Request Auth**: Supported passing Figma API keys or OAuth tokens on a per-request basis via the MCP tool parameters. [CHANGELOG.md:42-42]()
*   **Section Positioning**: Fixed a bug where children of `SECTION` nodes were losing their relative positions. [CHANGELOG.md:48-48]()

**Sources**: [CHANGELOG.md:37-54]()

### v0.10.x - v0.11.x Series - Rich Text & Telemetry
*   **Rich Text Support**: Added extraction for multi-styled text nodes, capturing varied font weights and colors within a single text block. [CHANGELOG.md:59-59]()
*   **Telemetry**: Integrated anonymous PostHog telemetry to track tool usage and error rates. [CHANGELOG.md:76-76]()
*   **Component Properties**: Added support for Figma Component Properties (BOOLEAN and TEXT types). [CHANGELOG.md:82-82]()

**Sources**: [CHANGELOG.md:55-84]()

---

## Technical Feature Deep Dive

### Data Flow Evolution (v0.5.0 vs v0.13.0)
The extraction pipeline moved from a monolithic walker to a single-pass traversal with specialized extractors.

```mermaid
sequenceDiagram
    participant LLM as AI Client
    participant MCP as McpServer
    participant FS as FigmaService
    participant EX as ExtractionSystem

    LLM->>MCP: call_tool(get_figma_data)
    MCP->>FS: getRawNode(nodeId)
    FS-->>MCP: Figma JSON
    
    rect gray
    Note right of EX: v0.13.0 Optimization Phase
    MCP->>EX: walk(node, extractors)
    EX->>EX: deduplicateStyles()
    EX->>EX: simplifyLayout(CSS_GRID)
    end

    EX-->>MCP: SimplifiedDesign
    MCP->>LLM: Tree/YAML Output
```

**Sources**: [src/extractors/index.ts:10-100](), [src/transformers/layout.ts:1-50](), [CHANGELOG.md:22-25]()

### Major Technical Milestones

#### 1. The Modular Extractor Architecture (v0.5.0)
Introduced the `ExtractorFn` type and the `walk` utility. This allowed the system to be extended without modifying the core traversal logic.
*   **Files**: `src/extractors/index.ts`
*   **Impact**: Enabled independent development of `layout`, `text`, and `visual` extractors.

#### 2. Image Processing Pipeline (v0.5.0)
Switched to a robust image processing system to handle Figma's complex fill modes (Fill, Fit, Crop, Tile).
*   **Files**: `src/services/download-figma-images.ts`
*   **Library**: Switched from Sharp to Jimp for better environment compatibility. [package.json:54-57]()

#### 3. Tree Serialization (v0.12.0)
Developed a custom serialization format to solve the "context window" problem. Standard YAML was too verbose for large components.
*   **Files**: `src/utils/serialize-tree.ts`
*   **Result**: ~30-50% reduction in token usage for complex hierarchies. [CHANGELOG.md:41-41]()

**Sources**: [CHANGELOG.md:47-59](), [package.json:52-69]()

---

## Historical Breaking Changes

| Version | Change | Mitigation |
| :--- | :--- | :--- |
| **v0.5.0** | **Internal Refactor** | Restructured `src/mcp/` directory; internal API consumers had to update import paths. |
| **v0.13.0** | **Default Format** | Output format changed from YAML to Tree. Users requiring YAML must now specify it in config or tool calls. |

**Sources**: [CHANGELOG.md:25-25](), [CHANGELOG.md:47-59]()

---

## Version Control Integration
The project utilizes `changesets` for granular change tracking. Every feature mentioned in this changelog is linked to a specific GitHub Pull Request and a corresponding changeset in the repository history.

**Sources**: [package.json:80-80](), [CHANGELOG.md:1-139]()

---

# Page: Roadmap

# Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [src/extractors/README.md](src/extractors/README.md)

</details>



## Purpose

This document outlines the planned improvements and future development priorities for the figma-developer-mcp project. It provides a comprehensive view of upcoming features, technical improvements, and research initiatives organized by development phase and priority level. The roadmap tracks enhancements to the MCP tools, data processing pipeline, enterprise features, and developer experience improvements.

For information about the current system architecture, see [Architecture](). For details on the existing extraction system, see [Extraction System](). For contribution guidelines, see [Development Guide]().

---

## Development Phases Overview

The roadmap is organized into six major development phases, each with distinct goals and priorities:

```mermaid
graph TB
    subgraph Phase1["Core Feature Enhancements 🚀"]
        P1A["Component & Prototype Support"]
        P1B["Image & Asset Handling"]
        P1C["Layout Improvements"]
        P1D["Advanced Styling"]
        P1E["Text & Typography"]
        P1F["Parsing Logic"]
    end
    
    subgraph Phase2["Enterprise Features 🏢"]
        P2A["Variable System Enhancements"]
        P2B["Design Tokens"]
    end
    
    subgraph Phase3["Developer Experience 🛠️"]
        P3A["Performance & Reliability"]
        P3B["Documentation & Testing"]
    end
    
    subgraph Phase4["Quick Wins 🎪"]
        P4A["Text Overflow Handling"]
        P4B["Blend Modes"]
    end
    
    subgraph Phase5["Technical Debt 🧹"]
        P5A["Code Cleanup"]
        P5B["Error Handling"]
    end
    
    subgraph Phase6["Research & Exploration 🔬"]
        P6A["Figma Plugin Companion"]
        P6B["Design System Integration"]
    end
    
    Phase1 -->|"Foundation for"| Phase2
    Phase1 -->|"Enables"| Phase6
    Phase3 -->|"Supports"| Phase1
    Phase4 -.->|"Quick improvements"| Phase1
    Phase5 -.->|"Maintains quality"| Phase3
```

**Sources:** [ROADMAP.md:1-126]()

---

## Roadmap Categories and Impact

The following table summarizes the major categories, their impact levels, and affected code modules:

| Category | Priority | Impact | Primary Code Modules |
|----------|----------|--------|---------------------|
| Component & Prototype Support | High | High | `src/mcp/tools/`, `src/extractors/`, `src/services/figma.ts` |
| Image & Asset Handling | High | Medium | `src/mcp/tools/download-figma-images/`, `src/utils/` |
| Layout Improvements | Medium | Medium | `src/transformers/layout.ts`, `src/extractors/builtin.ts` |
| Advanced Styling | Medium | Medium | `src/transformers/style.ts`, `src/extractors/builtin.ts` |
| Text & Typography | Medium | High | `src/extractors/builtin.ts`, `src/transformers/style.ts` |
| Enterprise Support | Medium | High | `src/services/figma.ts`, `src/services/variable-deduction.ts` |
| Performance & Reliability | High | High | `src/utils/fetch-with-retry.ts`, `src/server.ts` |
| Testing | Medium | Medium | `src/tests/` directory |
| Technical Debt | Low | Medium | Various modules |
| Research & Exploration | Low | Unknown | New modules |

**Sources:** [ROADMAP.md:3-126]()

---

## Core Feature Enhancements

### Component & Prototype Support

The highest priority roadmap item focuses on improving component and prototype data extraction:

```mermaid
graph LR
    subgraph Current["Current State"]
        GetData["get_figma_data tool<br/>(src/mcp/tools/get-figma-data/)"]
        CompExt["componentExtractor<br/>(src/extractors/builtin.ts)"]
    end
    
    subgraph Planned["Planned Enhancements"]
        NewTool["get_figma_components tool<br/>(new)"]
        InstImprove["Enhanced INSTANCE handling<br/>(src/extractors/builtin.ts)"]
        ProtoSupport["Prototype extraction<br/>(new extractor)"]
    end
    
    subgraph ImpactedAreas["Impacted Areas"]
        FigmaService["FigmaService<br/>(src/services/figma.ts)"]
        SimplifyFn["simplifyRawFigmaObject<br/>(src/utils/serialize-tree.ts)"]
    end
    
    GetData -.->|"Will coexist with"| NewTool
    CompExt -->|"Will enhance"| InstImprove
    CompExt -->|"Will add"| ProtoSupport
    
    NewTool --> FigmaService
    InstImprove --> SimplifyFn
    ProtoSupport --> SimplifyFn
```

**Planned improvements:**

1. **New `get_figma_components` tool** ([issue #124](https://github.com/GLips/Figma-Context-MCP/issues/124))
   - Dedicated tool for fetching full component/component set design data.
   - Support for component variants and properties.
   - Affects: `src/mcp/tools/` (new file), `src/mcp/index.ts` (tool registration).

2. **Enhanced INSTANCE support**
   - Return only overridden values instead of full node tree.
   - Hide children of `INSTANCE` nodes except slot-type children.
   - Add explicit parameter to request full `INSTANCE` data.
   - Affects: [src/extractors/builtin.ts:155-180]() (`componentExtractor`).

3. **Prototype support**
   - Extract interactivity data (actions on hover, click, etc.).
   - Return animation and transition data.
   - Potential state management hints.
   - Affects: [src/extractors/builtin.ts]() (new extractor function).

**Sources:** [ROADMAP.md:13-23]()

---

### Parsing Logic Improvements

**Enhancement:** Inline variables that only appear once, keeping global variables only for reused values.

This optimization affects the tree simplification logic and the global variables system:

```mermaid
graph TB
    subgraph Current["Current Behavior"]
        AllVars["All variables extracted<br/>to globalVars"]
        VarRefs["Variable references<br/>in node properties"]
    end
    
    subgraph Planned["Planned Behavior"]
        Analysis["Variable usage analysis"]
        Inline["Inline single-use variables"]
        Keep["Keep only reused variables<br/>in globalVars"]
    end
    
    subgraph CodeImpact["Code Impact"]
        SerializeFn["simplifyRawFigmaObject<br/>(src/utils/serialize-tree.ts)"]
        VarTracker["Variable tracking logic<br/>(new utility)"]
    end
    
    AllVars -->|"Analyze"| Analysis
    Analysis -->|"Single use"| Inline
    Analysis -->|"Multiple uses"| Keep
    
    SerializeFn --> VarTracker
    VarTracker --> Analysis
```

**Sources:** [ROADMAP.md:25-27]()

---

### Image & Asset Handling

The image handling system requires significant improvements to support masked/cropped images and better SVG handling:

```mermaid
graph TB
    subgraph CurrentIssues["Current Issues"]
        MaskedImages["Masked/cropped image exports<br/>incorrect (issue #162)"]
        SVGDetection["Limited SVG detection"]
    end
    
    subgraph PlannedFixes["Planned Fixes"]
        FixMasks["Correct cropped image export"]
        IconDetect["Smart icon identification"]
        SVGFrame["Full frame SVG export<br/>when all children are VECTORs"]
    end
    
    subgraph ImpactedCode["Impacted Code"]
        DownloadTool["download_figma_images tool<br/>(src/mcp/tools/download-figma-images/)"]
        CommonUtils["downloadFigmaImage<br/>(src/utils/common.ts:114-158)"]
        ImageProc["Image processing with Jimp<br/>(src/mcp/tools/download-figma-images/index.ts)"]
    end
    
    MaskedImages --> FixMasks
    SVGDetection --> IconDetect
    SVGDetection --> SVGFrame
    
    FixMasks --> ImageProc
    IconDetect --> DownloadTool
    SVGFrame --> DownloadTool
```

**Planned improvements:**

1. **Fix masked/cropped image exports** ([issue #162](https://github.com/GLips/Figma-Context-MCP/issues/162))
   - Correctly export cropped images.
   - Support complex mask shapes and transformations.
   - Consider pulling image fills/vectors to top level for better AI visibility.
   - Affects: [src/mcp/tools/download-figma-images/index.ts](), [src/utils/common.ts:114-158]().

2. **Improve SVG handling**
   - Better icon identification (e.g., if all children are `VECTOR` nodes, download entire frame as SVG).
   - Potential support for raw path data in response.
   - Affects: [src/mcp/tools/download-figma-images/index.ts]().

**Sources:** [ROADMAP.md:29-37]()

---

### Layout Improvements

```mermaid
graph LR
    subgraph CurrentSystem["Current Layout System"]
        LayoutExt["layoutExtractor<br/>(src/extractors/builtin.ts:24-80)"]
        LayoutTrans["Layout transformers<br/>(src/transformers/layout.ts)"]
        ConvertAlign["convertAlign function<br/>(src/transformers/layout.ts:14-61)"]
    end
    
    subgraph PlannedFeatures["Planned Features"]
        WrapDetect["Smart wrapped layout detection"]
        FlexWrap["Better flexbox wrap support"]
        GridDetect["Grid layout detection"]
        NewGrid["Figma's new grid autolayout"]
    end
    
    LayoutExt -->|"Enhance"| WrapDetect
    LayoutTrans -->|"Add"| FlexWrap
    LayoutTrans -->|"Add"| GridDetect
    LayoutTrans -->|"Add"| NewGrid
    
    ConvertAlign -.->|"Technical debt"| LayoutTrans
```

**Planned improvements:**

1. **Smart wrapped layout detection**
   - Detect and convert fixed-width children to percentage-based widths.
   - Better flexbox wrap support.
   - Grid layout detection for wrapped items.
   - Support for Figma's new grid layout feature.
   - Affects: [src/transformers/layout.ts](), [src/extractors/builtin.ts:24-80]().

2. **Technical debt**: Refactor `convertAlign` function.
   - Affects: [src/transformers/layout.ts:14-61]().

**Sources:** [ROADMAP.md:39-45](), [ROADMAP.md:103]()

---

### Advanced Styling

**Planned improvements:**

1. **Enhanced gradient support** ([issue #152](https://github.com/GLips/Figma-Context-MCP/issues/152))
   - Ensure gradients are exported correctly in CSS syntax.
   - Affects: [src/transformers/style.ts]().

2. **Grid system support**
   - Support for Figma's new grid autolayout.
   - Legacy "layout guide" grids.
   - Affects: [src/extractors/builtin.ts](), [src/transformers/layout.ts]().

3. **Named styles extraction**
   - Export style names associated with layouts, colors, text, etc.
   - Use `/v1/styles/:key` endpoint.
   - Easier identification by LLMs.
   - Affects: [src/services/figma.ts]() (new method), [src/extractors/builtin.ts]() (new extractor).

**Sources:** [ROADMAP.md:47-55]()

---

### Text & Typography

```mermaid
graph TB
    subgraph CurrentState["Current Text Handling"]
        TextExt["textExtractor<br/>(src/extractors/builtin.ts:82-100)"]
        StyleTrans["Style transformers<br/>(src/transformers/style.ts)"]
    end
    
    subgraph Issues["Known Issues"]
        Issue159["Formatted text support<br/>(issue #159)"]
        Issue140["Mixed text styles<br/>(issue #140)"]
    end
    
    subgraph PlannedFeatures["Planned Features"]
        FormattedText["Support for formatted text in text fields"]
        MixedStyles["Support for multiple colors/styles in single text node"]
    end
    
    TextExt -.->|"Missing"| Issue159
    TextExt -.->|"Missing"| Issue140
    
    Issue159 --> FormattedText
    Issue140 --> MixedStyles
    
    FormattedText --> TextExt
    MixedStyles --> TextExt
```

**Planned improvements:**

1. **Formatted text support** ([issue #159](https://github.com/GLips/Figma-Context-MCP/issues/159))
   - Add support for formatted text in text fields.
   - Affects: [src/extractors/builtin.ts:82-100]() (`textExtractor`).

2. **Mixed text styles** ([issue #140](https://github.com/GLips/Figma-Context-MCP/issues/140))
   - Support for multiple colors and styles within a single text node.
   - Affects: [src/extractors/builtin.ts:82-100]() (`textExtractor`).

**Sources:** [ROADMAP.md:57-61]()

---

## Enterprise & Advanced Features

### Variable System Enhancements

```mermaid
graph TB
    subgraph CurrentLimitation["Current Limitation"]
        NoVarAPI["No variable API for<br/>non-Enterprise users"]
    end
    
    subgraph Community["Community Solutions"]
        Fork["tothienbao6a0's fork<br/>deduceVariablesFromTokens"]
    end
    
    subgraph PlannedFeatures["Planned Features"]
        PortDeduction["Port deduceVariablesFromTokens<br/>for non-Enterprise users"]
        EnterpriseAPI["Add getFigmaVariables<br/>for Enterprise plans"]
        TokenExport["Export design tokens<br/>in standard formats"]
    end
    
    subgraph ImpactedCode["Impacted Code"]
        VarService["Variable deduction service<br/>(src/services/variable-deduction.ts)"]
        FigmaService["FigmaService<br/>(src/services/figma.ts)"]
    end
    
    NoVarAPI -.->|"Community workaround"| Fork
    Fork -->|"Inspiration"| PortDeduction
    
    PortDeduction --> VarService
    EnterpriseAPI --> FigmaService
    TokenExport --> VarService
```

**Planned improvements:**

1. **Port `deduceVariablesFromTokens`** for non-Enterprise users
   - Inspiration from community forks to support design token resolution without Enterprise API access.
   - Affects: `src/services/variable-deduction.ts` (new file).

2. **Add `getFigmaVariables`** for Enterprise plans
   - Native variable API support for retrieving collection and variable data.
   - Affects: [src/services/figma.ts]() (new method).

3. **Export design tokens** in standard formats
   - Token export functionality for integration with style dictionaries.
   - Affects: `src/services/variable-deduction.ts`.

**Sources:** [ROADMAP.md:67-72]()

---

## Developer Experience

### Performance & Reliability

**Current state:** Basic retry logic implemented via `fetchWithRetry` utility.

**Planned improvements:**

1. **Better error handling**
   - ✅ Retry logic for API failures (completed via [src/utils/fetch-with-retry.ts]()).
   - Detailed error messages that LLMs can expand on for users to provide actionable feedback.
   - Affects: [src/server.ts](), [src/services/figma.ts](), [src/mcp/index.ts]().

**Sources:** [ROADMAP.md:78-82]()

---

### Documentation & Testing

```mermaid
graph TB
    subgraph CurrentState["Current Testing State"]
        LimitedTests["Limited test coverage"]
    end
    
    subgraph PlannedTests["Planned Test Improvements"]
        UnitTests["Unit tests for all transformers<br/>(src/transformers/)"]
        IntTests["Integration tests with mock Figma API<br/>(src/tests/)"]
        E2ETests["E2E tests with LLM coding agents"]
    end
    
    subgraph TestFramework["Test Framework Requirements"]
        MockAPI["Mock Figma API responses"]
        VisualChecks["Visual implementation checks"]
        AgentRunner["Custom test framework<br/>to run Claude Code"]
    end
    
    LimitedTests --> UnitTests
    LimitedTests --> IntTests
    LimitedTests --> E2ETests
    
    IntTests --> MockAPI
    E2ETests --> VisualChecks
    E2ETests --> AgentRunner
```

**Planned improvements:**

1. **Unit tests for all transformers**
   - Test coverage for [src/transformers/layout.ts]() and [src/transformers/style.ts]().
   - Affects: `src/tests/` (new unit tests).

2. **Integration tests with mock Figma API**
   - Mock Figma API responses to test data processing pipeline without network dependency.
   - Affects: `src/tests/` (integration patterns).

3. **E2E tests to visually check LLM coding agent implementation**
   - Custom test framework to run Claude Code in background and verify design-to-code output.
   - Affects: `src/tests/` (new E2E suite).

**Sources:** [ROADMAP.md:84-89]()

---

## Quick Wins

Low effort, high impact improvements:

| Item | Description | Affected Code |
|------|-------------|---------------|
| Text overflow handling | Better handling of auto width, auto height, fixed width + truncate text setting | [src/extractors/builtin.ts:82-100]() |
| Blend modes | Double check blend modes are forwarded properly in simplified response | [src/extractors/builtin.ts:102-153]() (`visualsExtractor`) |

**Sources:** [ROADMAP.md:91-96]()

---

## Technical Debt

Code quality and maintenance items:

```mermaid
graph LR
    subgraph TechnicalDebt["Technical Debt Items"]
        ImageCleanup["Clean up image download code<br/>(noted in mcp.ts)"]
        RefactorAlign["Refactor convertAlign function<br/>(src/transformers/layout.ts)"]
        ErrorStandard["Standardize error handling<br/>across services"]
    end
    
    subgraph ImpactedFiles["Impacted Files"]
        MCPFile["src/mcp/index.ts"]
        LayoutFile["src/transformers/layout.ts:14-61"]
        ServicesDir["src/services/"]
    end
    
    ImageCleanup --> MCPFile
    RefactorAlign --> LayoutFile
    ErrorStandard --> ServicesDir
```

**Sources:** [ROADMAP.md:98-104]()

---

## Research & Exploration

Exploratory initiatives with unknown feasibility or value:

### High Priority Research

**Figma Plugin Companion** 🚀🚀🚀
- Direct integration with Figma UI to provide context directly from the design tool.
- Would require a new companion package.
- No code impact yet (exploratory).

### Design System Integration

1. **Design System Integration**
   - Token extraction and mapping.
   - Component dependency graphs.
   - Affects: `src/services/tokens.ts` (potential new file).

2. **Figma File Metadata**
   - Investigate "Ready for Dev" frame markers.
   - Investigate annotations and "Dev Resources" links via Figma API.
   - Affects: `src/services/metadata.ts` (potential new file).

**Sources:** [ROADMAP.md:106-117]()

---

## Priority Matrix

The following diagram maps roadmap items by effort and impact:

```mermaid
quadrantChart
    title Roadmap Priority Matrix
    x-axis "Low Effort" --> "High Effort"
    y-axis "Low Impact" --> "High Impact"
    quadrant-1 "Plan Carefully"
    quadrant-2 "Do First"
    quadrant-3 "Consider Later"
    quadrant-4 "Quick Wins"
    "Component tool": [0.7, 0.9]
    "INSTANCE improvements": [0.5, 0.8]
    "Prototype support": [0.6, 0.7]
    "Masked images fix": [0.6, 0.7]
    "SVG handling": [0.4, 0.6]
    "Layout wrapping": [0.5, 0.6]
    "Grid support": [0.6, 0.7]
    "Gradient fix": [0.3, 0.5]
    "Named styles": [0.5, 0.6]
    "Formatted text": [0.4, 0.7]
    "Variable deduction": [0.6, 0.8]
    "Enterprise vars": [0.4, 0.9]
    "Better errors": [0.5, 0.7]
    "Unit tests": [0.6, 0.6]
    "E2E tests": [0.8, 0.7]
    "Text overflow": [0.2, 0.5]
    "Blend modes": [0.2, 0.4]
    "Code cleanup": [0.4, 0.3]
    "Figma plugin": [0.9, 0.9]
    "Token export": [0.7, 0.6]
```

**Sources:** [ROADMAP.md:1-126]()

---

## Contributing to the Roadmap

The roadmap welcomes community contributions. For contribution guidelines, see [Development Guide]().

**Getting started:**
- Check issues labeled "good first issue" or "help wanted".
- For major features, open an issue first to discuss implementation approach.
- Reference the [Project Structure]() to understand where new code should live.

**Last updated:** June 2025

**Sources:** [ROADMAP.md:119-125]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package.json](package.json)
- [src/config.ts](src/config.ts)
- [src/extractors/built-in.ts](src/extractors/built-in.ts)
- [src/index.ts](src/index.ts)
- [src/server.ts](src/server.ts)
- [src/services/figma.ts](src/services/figma.ts)
- [src/transformers/layout.ts](src/transformers/layout.ts)
- [src/transformers/style.ts](src/transformers/style.ts)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the `figma-developer-mcp` project. It serves as a technical reference for engineers to understand how Figma's complex design data is mapped to simplified, AI-consumable structures.

## Core Concepts

### MCP (Model Context Protocol)
A protocol that allows AI models (like Claude or those used in Cursor) to access external data and tools. This project implements an MCP server that exposes Figma data via specific tools.
*   **Implementation**: `McpServer` class from `@modelcontextprotocol/sdk` is wrapped in `src/mcp/index.ts`.
*   **Code Pointers**: [src/server.ts:5-13](), [src/mcp/index.ts:1-20]().

### Context Reduction
The process of stripping away verbose or redundant Figma API data to fit within an LLM's context window while maintaining high accuracy for design implementation.
*   **Implementation**: Handled by the Extraction System and Transformers.
*   **Code Pointers**: [README.md:47-50](), [src/extractors/built-in.ts:23-26]().

---

## Data Extraction & Transformation

### Extractor / ExtractorFn
A modular function responsible for visiting a Figma node and populating a `SimplifiedNode` object with specific categories of data (e.g., layout, text, or visuals).
*   **Implementation**: `ExtractorFn` type definition.
*   **Key Extractors**: `layoutExtractor`, `textExtractor`, `visualsExtractor`, `componentExtractor`.
*   **Code Pointers**: [src/extractors/types.ts:1-10](), [src/extractors/built-in.ts:116-121](), [src/extractors/built-in.ts:149-169](), [src/extractors/built-in.ts:174-210]().

### SimplifiedNode
The core data structure representing a Figma node after it has been processed. It uses short keys and flattened structures to be token-efficient.
*   **Implementation**: `SimplifiedNode` interface.
*   **Code Pointers**: [src/extractors/types.ts:1-10](), [src/index.ts:1-3]().

### Hoisting / GlobalVars
The system for deduplicating repeated styles (fills, strokes, layouts) by moving them to a top-level `styles` object and replacing inline values with content-addressed IDs (e.g., `style_abcd1234`).
*   **Implementation**: `findOrCreateVar` and `registerStyle` functions.
*   **Code Pointers**: [src/extractors/built-in.ts:61-88](), [src/extractors/built-in.ts:94-111]().

### Tree Format
An experimental output format that represents the Figma hierarchy using a compact tree structure rather than standard YAML or JSON, further reducing token usage.
*   **Implementation**: Default value in `getServerConfig`.
*   **Code Pointers**: [src/config.ts:174-174](), [CHANGELOG.md:41-41]().

---

## Architecture Diagrams

### From Natural Language to Code Entities
This diagram shows how a user's request in an AI client (like Cursor) flows through the codebase to the Figma API.

**Request Flow: User Prompt to Figma Service**
```mermaid
graph TD
    User["User Prompt (e.g. 'Implement this Figma frame')"] -- "Tool Call" --> MCP["McpServer (src/mcp/index.ts)"]
    MCP -- "get_figma_data" --> ToolHandler["Tool Handler (src/mcp/index.ts)"]
    ToolHandler -- "Auth & Config" --> FigmaSvc["FigmaService (src/services/figma.ts)"]
    FigmaSvc -- "requestWithSize()" --> FigmaAPI["api.figma.com/v1"]
    
    subgraph "Data Processing Pipeline"
        FigmaAPI -- "Raw JSON" --> Extractor["extractFromDesign (src/extractors/index.ts)"]
        Extractor -- "Iterate Nodes" --> BuiltIn["built-in.ts (layout/text/visuals)"]
        BuiltIn -- "Transform" --> Trans["Transformers (src/transformers/*)"]
    end
    
    Trans -- "SimplifiedDesign" --> User
```
Sources: [src/mcp/index.ts:1-50](), [src/services/figma.ts:26-86](), [src/extractors/built-in.ts:1-200]()

### Transport & Session Management
This diagram illustrates how the server handles different communication modes (Stdio vs HTTP) and manages request-level authentication.

**Server Lifecycle and Transport**
```mermaid
graph LR
    subgraph "Transport Layer"
        STDIO["StdioServerTransport"]
        HTTP["StreamableHTTPServerTransport"]
    end

    subgraph "Server Core (src/server.ts)"
        Start["startServer()"]
        Config["getServerConfig()"]
        Auth["resolveAuth()"]
        Active["activeConnections (Set)"]
    end

    Start --> Config
    Config --> Auth
    Auth -- "isStdioMode" --> STDIO
    Auth -- "HTTP Mode" --> HTTP
    
    HTTP -- "per-request auth" --> ReqAuth["resolveRequestAuth()"]
    ReqAuth --> Active
```
Sources: [src/server.ts:18-34](), [src/server.ts:129-166](), [src/config.ts:139-198]()

---

## Technical Terms Table

| Term | Definition | Relevant Files |
| :--- | :--- | :--- |
| **imageRef** | A unique identifier for an image blob in Figma. Used to fetch the actual image URL. | [src/services/figma.ts:122-126](), [src/transformers/style.ts:85-97]() |
| **Auto-Layout** | Figma's flexbox-like layout system. The server translates this into `SimplifiedLayout`. | [src/transformers/layout.ts:21-34](), [src/transformers/layout/flex.ts:1-20]() |
| **Paint** | A Figma term for fills or strokes (Solid, Gradient, Image). | [src/transformers/style.ts:84-153]() |
| **Bearer Token** | Used for OAuth authentication in HTTP mode. | [src/server.ts:144-152](), [src/services/figma.ts:38-42]() |
| **PAT** | Personal Access Token; the default `X-Figma-Token` auth method. | [src/services/figma.ts:50-52]() |
| **CSS Shorthand** | Utility to convert Figma padding/margin/stroke into `top right bottom left` strings. | [src/utils/common.ts:1-10](), [src/transformers/layout.ts:58-64]() |
| **Node ID** | The unique identifier for an element in a Figma file (e.g., `123:456`). | [src/services/figma.ts:133-157]() |
| **File Key** | The unique identifier for a Figma file found in its URL. | [src/services/figma.ts:122-126]() |

---

## Implementation Details

### Style Deduplication (Hoisting)
To minimize the payload size, the system uses a `WeakMap` to cache serialized style values. If two nodes share the same layout or color, the system generates a content-addressed hash and refers to it as a variable.
*   **Function**: `findOrCreateVar` in [src/extractors/built-in.ts:61-88]().
*   **Logic**: It uses `sha1` hashing to create stable IDs. If a collision occurs (32-bit truncation), it lengthens the hash until the slot is unique.

### Image Processing Pipeline
The server doesn't just return URLs; it can download and process images using `Jimp`.
*   **Logic**: `downloadImages` separates items into "fills" (static/GIF) and "rendered nodes" (SVG/PNG).
*   **Code Pointers**: [src/services/figma.ts:170-183](), [src/services/figma.ts:191-205]().

Sources: [src/extractors/built-in.ts:28-56](), [src/services/figma.ts:170-210]()
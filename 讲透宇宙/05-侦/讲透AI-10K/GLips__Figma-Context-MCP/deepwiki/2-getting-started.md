<!-- source: DeepWiki mcp.deepwiki.com · repo GLips/Figma-Context-MCP · page 2 Getting Started · fetched 2026-11-19 -->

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


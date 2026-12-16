<!-- source: DeepWiki mcp.deepwiki.com · repo GLips/Figma-Context-MCP · page 4 API Reference · fetched 2026-11-19 -->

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


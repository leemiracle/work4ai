<!-- source: DeepWiki mcp.deepwiki.com · repo GLips/Figma-Context-MCP · page 1 Overview · fetched 2026-11-19 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo GLips/Figma-Context-MCP · page 8 Glossary · fetched 2026-11-19 -->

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
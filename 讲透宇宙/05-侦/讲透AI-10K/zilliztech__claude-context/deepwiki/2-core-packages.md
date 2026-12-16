<!-- source: DeepWiki mcp.deepwiki.com · repo zilliztech/claude-context · page 2 Core Packages · fetched 2026-11-19 -->

# Core Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/mcp/package.json](packages/mcp/package.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This document provides an overview of the four main packages in the Claude Context monorepo and their architectural relationships. Each package serves a distinct role in the overall system: the core library provides indexing and search functionality, while the MCP server, VS Code extension, and Chrome extension act as frontends that expose this functionality to different environments.

For detailed documentation of specific packages, see:
- Core indexing implementation: [Core Indexing Engine](#2.1)
- MCP server implementation: [MCP Server](#2.2)
- VS Code extension details: [VS Code Extension](#2.3)
- Chrome extension details: [Chrome Extension](#2.4)

---

## Monorepo Structure

Claude Context is organized as a pnpm workspace monorepo [pnpm-workspace.yaml:1-3](). The workspace configuration enables packages to reference each other using `workspace:*` dependencies, ensuring all frontends use the same core library version during development [packages/mcp/package.json:22]().

### Monorepo Dependency Flow
Title: Workspace Package Relationships
```mermaid
graph TB
    subgraph "Repository_Root"
        ["root:package.json"] -- "pnpm_workspace" --> ["packages/core/"]
        ["root:package.json"] -- "pnpm_workspace" --> ["packages/mcp/"]
        ["root:package.json"] -- "pnpm_workspace" --> ["packages/vscode-extension/"]
    end

    subgraph "Internal_Dependencies"
        ["@zilliz/claude-context-mcp"] -- "workspace:*" --> ["@zilliz/claude-context-core"]
        ["semanticcodesearch"] -- "workspace:*" --> ["@zilliz/claude-context-core"]
    end

    subgraph "Examples"
        ["claude-context-basic-example"] -- "workspace:*" --> ["@zilliz/claude-context-core"]
    end
```

**Directory Structure:**
- `packages/core/` - Core indexing engine [packages/core/package.json:4]().
- `packages/mcp/` - MCP server implementation [packages/mcp/package.json:4]().
- `packages/vscode-extension/` - VS Code extension (referred to as `semanticcodesearch` in scripts) [package.json:9]().
- `examples/basic-usage/` - Basic usage example [package.json:22]().

**Sources:** [package.json:1-51](), [packages/core/package.json:1-59](), [packages/mcp/package.json:1-44](), [pnpm-workspace.yaml:1-7]()

---

## Package Overview

### Core Indexing Engine

**Package:** `@zilliz/claude-context-core`  
**Location:** `packages/core/`  
**Main Entry:** `dist/index.js` [packages/core/package.json:5]()

The core package provides the fundamental indexing and search capabilities. It abstracts embedding providers, vector databases, and code splitting strategies into a unified API.

| Aspect | Details |
|--------|---------|
| **Package Name** | `@zilliz/claude-context-core` |
| **Version** | 0.1.13 [packages/core/package.json:3]() |
| **Main Export** | `Context` class and engine abstractions |
| **Dependencies** | tree-sitter, langchain, @zilliz/milvus2-sdk-node, openai, voyageai, ollama, @google/genai [packages/core/package.json:16-37]() |
| **Build Command** | `pnpm build:core` [package.json:8]() |

**Key Responsibilities:**
- Code file scanning and language-specific parsing using `tree-sitter` [packages/core/package.json:25-34]().
- Vector database operations via `@zilliz/milvus2-sdk-node` [packages/core/package.json:18]().
- Multi-provider embedding support (OpenAI, Google GenAI, Voyage, Ollama) [packages/core/package.json:17,23,24,36]().

For details, see [Core Indexing Engine](#2.1).

**Sources:** [packages/core/package.json:1-59](), [package.json:8-9]()

---

### MCP Server

**Package:** `@zilliz/claude-context-mcp`  
**Location:** `packages/mcp/`  
**Binary Entry:** `dist/index.js` [packages/mcp/package.json:8]()

The MCP server implements the Model Context Protocol specification, exposing tools for AI assistants to index and search codebases. It runs as a stdio-based server process.

| Aspect | Details |
|--------|---------|
| **Package Name** | `@zilliz/claude-context-mcp` |
| **Version** | 0.1.13 [packages/mcp/package.json:3]() |
| **Package Type** | ES Module (`"type": "module"`) [packages/mcp/package.json:5]() |
| **Dependencies** | `@zilliz/claude-context-core` (workspace), `@modelcontextprotocol/sdk`, `zod` [packages/mcp/package.json:21-25]() |
| **Build Command** | `pnpm build:mcp` [package.json:10]() |

**Key Responsibilities:**
- MCP protocol implementation using `@modelcontextprotocol/sdk` [packages/mcp/package.json:23]().
- Exposing core functionality as MCP tools via `zod` schema validation [packages/mcp/package.json:24]().
- Managing environment-based configuration for local or cloud Milvus [packages/mcp/package.json:18]().

For details, see [MCP Server](#2.2).

**Sources:** [packages/mcp/package.json:1-44](), [package.json:10,14]()

---

### VS Code Extension

**Package:** `semanticcodesearch`  
**Location:** `packages/vscode-extension/`  

The VS Code extension integrates semantic code search directly into the IDE. It uses the core library for indexing logic and provides a native interface for managing code contexts.

| Aspect | Details |
|--------|---------|
| **Build Command** | `pnpm build:vscode` [package.json:9]() |
| **Release Script** | `pnpm release:vscode` [package.json:21]() |

**Key Responsibilities:**
- VS Code command registration (e.g., `Index Codebase`, `Semantic Search`).
- Integration with the core library for local workspace indexing.
- Webview-based configuration UI for providers and database settings.

For details, see [VS Code Extension](#2.3).

**Sources:** [package.json:9,13,21]()

---

### Chrome Extension

**Package:** `chrome-extension`  
**Location:** `packages/chrome-extension/`  

The Chrome extension enables web-based code indexing. It shares the core library's indexing logic but is optimized for the browser environment, often utilizing REST-based communication for vector operations.

For details, see [Chrome Extension](#2.4).

**Sources:** [package.json:7]()

---

## Package Dependency Graph

The following diagrams illustrate the relationships between high-level package names and the core classes or external SDKs they interact with.

### Code Entity Association
Title: Package and Class Relationships
```mermaid
graph TB
    subgraph "Frontends"
        ["@zilliz/claude-context-mcp"] -- "instantiates" --> ["class:Context"]
        ["semanticcodesearch"] -- "instantiates" --> ["class:Context"]
    end
    
    subgraph "Core_Engine"
        ["class:Context"] -- "manages" --> ["interface:Embedding"]
        ["class:Context"] -- "manages" --> ["interface:VectorDatabase"]
        ["class:Context"] -- "uses" --> ["interface:Splitter"]
        
        ["interface:Embedding"] -- "implemented_by" --> ["class:OpenAIEmbedding"]
        ["interface:VectorDatabase"] -- "implemented_by" --> ["class:MilvusVectorDatabase"]
    end
    
    subgraph "External_SDKs"
        ["class:OpenAIEmbedding"] --> ["openai"]
        ["class:MilvusVectorDatabase"] --> ["@zilliz/milvus2-sdk-node"]
    end
```

**Sources:** [packages/core/package.json:16-37](), [packages/mcp/package.json:21-25]()

---

## Build and Development Scripts

The root [package.json:7-24]() defines orchestration scripts for building and developing packages:

| Script | Command | Purpose |
|--------|---------|---------|
| `pnpm build` | `pnpm -r --filter='!./examples/*' build ...` | Full monorepo build |
| `pnpm build:core` | `pnpm --filter @zilliz/claude-context-core build` | Isolated core build |
| `pnpm build:mcp` | `pnpm --filter @zilliz/claude-context-mcp build` | Isolated MCP build |
| `pnpm dev:core` | `pnpm --filter @zilliz/claude-context-core dev` | Core development watch |
| `pnpm dev:mcp` | `pnpm --filter @zilliz/claude-context-mcp dev` | MCP development watch |

**Build Order:**
Title: Monorepo Build Pipeline
```mermaid
graph LR
    ["pnpm_clean"] --> ["build:core"]
    ["build:core"] --> ["build:mcp"]
    ["build:core"] --> ["build:vscode"]
    ["build:mcp"] --> ["build:examples"]
```

**Sources:** [package.json:7-24](), [packages/core/package.json:7-14](), [packages/mcp/package.json:9-20]()

---

## Runtime Requirements

All packages share common runtime requirements defined in the root configuration:

- **Node.js Version:** `>= 20.0.0` [package.json:42]()
- **Package Manager:** `pnpm >= 10.0.0` [package.json:43]()
- **TypeScript Version:** `^5.8.3` [package.json:37]()

**Sources:** [package.json:37,41-44](), [packages/core/package.json:35](), [packages/mcp/package.json:29]()

---


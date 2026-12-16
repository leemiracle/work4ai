# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [package.json](package.json)

</details>



This document provides a high-level introduction to Claude Context: its purpose, architecture, and primary use cases. For detailed information about specific subsystems, see the child pages listed in the table of contents.

For getting started with configuration and setup, see [Quick Start Guide](#1.2).  
For architectural details and component interactions, see [System Architecture](#1.1).  
For core concepts and terminology definitions, see [Key Concepts and Terminology](#1.3).

---

## Purpose and Scope

Claude Context is a semantic code search system designed to provide AI coding assistants with deep contextual understanding of large codebases. It enables AI agents to discover relevant code across millions of lines without requiring multi-round discovery or loading entire directories into context [README.md:18-21]().

This system addresses two fundamental problems:
1. **Context Limitation**: AI assistants have limited context windows and need efficient methods to find relevant code [README.md:20-22]().
2. **Cost Efficiency**: Loading entire codebases into AI context for every request is expensive; Claude Context stores your codebase in a vector database and retrieves only related code chunks to keep costs manageable [README.md:22-23]().

**Sources:** [README.md:1-23]()

---

## What is Claude Context

Claude Context is a **monorepo-based code indexing and search system** that integrates with AI coding environments through the Model Context Protocol (MCP) [README.md:18-20](). It combines three core technologies:

| Technology | Purpose | Implementation |
|------------|---------|----------------|
| **Semantic Embeddings** | Convert code into vector representations | OpenAI, VoyageAI, Gemini, Ollama [.env.example:13-14]() |
| **Vector Database** | Store and search code embeddings | Milvus, Zilliz Cloud [README.md:37-44]() |
| **Code Parsing** | Syntax-aware code chunking | tree-sitter AST parser + LangChain fallback [package.json:36](), [.env.example:76-77]() |

The system provides a **core library** (`@zilliz/claude-context-core`) with three primary integration packages:
- **MCP Server** (`@zilliz/claude-context-mcp`) - Primary integration for AI coding assistants like Claude Code [package.json:10](), [README.md:12]().
- **VS Code Extension** (`semanticcodesearch`) - IDE-integrated semantic search [package.json:9](), [README.md:10]().
- **Chrome Extension** - Browser-based code indexing for GitHub [docs/README.md:14-18]().

**Sources:** [README.md:1-23](), [package.json:1-24](), [.env.example:1-93](), [docs/README.md:1-39]()

---

## Component Architecture

The following diagram shows the relationship between core components and their actual class implementations across the monorepo:

**Component to Code Entity Mapping**

```mermaid
graph TB
    subgraph "ApplicationLayer"
        ["MCP Server<br/>packages/mcp/src/index.ts<br/>Server class"]
        ["VS Code Extension<br/>packages/vscode-extension/src/extension.ts<br/>activate()"]
        ["Chrome Extension<br/>packages/chrome-extension/src/content.ts<br/>GitHub Integration"]
    end
    
    subgraph "CoreLibrary_zilliz_claude_context_core"
        ["Context<br/>packages/core/src/context/context.ts<br/>indexCodebase()<br/>semanticSearch()"]
        
        ["FileSynchronizer<br/>packages/core/src/synchronizer/FileSynchronizer.ts<br/>syncByChange()"]
        
        ["CodeSplitter_interface<br/>packages/core/src/splitter/CodeSplitter.ts"]
        
        ["ASTCodeSplitter<br/>packages/core/src/splitter/ASTCodeSplitter.ts"]
        
        ["LangChainCodeSplitter<br/>packages/core/src/splitter/LangChainCodeSplitter.ts"]
    end
    
    subgraph "EmbeddingLayer"
        ["Embedding_interface<br/>packages/core/src/embeddings/Embedding.ts"]
        
        ["OpenAIEmbedding<br/>packages/core/src/embeddings/OpenAIEmbedding.ts"]
        
        ["OllamaEmbedding<br/>packages/core/src/embeddings/OllamaEmbedding.ts"]
    end
    
    subgraph "StorageLayer"
        ["VectorDatabase_interface<br/>packages/core/src/vector-database/VectorDatabase.ts"]
        
        ["MilvusVectorDatabase<br/>packages/core/src/vector-database/MilvusVectorDatabase.ts"]
        
        ["MilvusRESTVectorDatabase<br/>packages/core/src/vector-database/MilvusRESTVectorDatabase.ts"]
    end
    
    ["MCP Server<br/>packages/mcp/src/index.ts<br/>Server class"] --> ["Context<br/>packages/core/src/context/context.ts<br/>indexCodebase()<br/>semanticSearch()"]
    ["VS Code Extension<br/>packages/vscode-extension/src/extension.ts<br/>activate()"] --> ["Context<br/>packages/core/src/context/context.ts<br/>indexCodebase()<br/>semanticSearch()"]
    ["Chrome Extension<br/>packages/chrome-extension/src/content.ts<br/>GitHub Integration"] --> ["Context<br/>packages/core/src/context/context.ts<br/>indexCodebase()<br/>semanticSearch()"]
    
    ["Context<br/>packages/core/src/context/context.ts<br/>indexCodebase()<br/>semanticSearch()"] --> ["FileSynchronizer<br/>packages/core/src/synchronizer/FileSynchronizer.ts<br/>syncByChange()"]
    ["Context<br/>packages/core/src/context/context.ts<br/>indexCodebase()<br/>semanticSearch()"] --> ["CodeSplitter_interface<br/>packages/core/src/splitter/CodeSplitter.ts"]
    ["Context<br/>packages/core/src/context/context.ts<br/>indexCodebase()<br/>semanticSearch()"] --> ["Embedding_interface<br/>packages/core/src/embeddings/Embedding.ts"]
    ["Context<br/>packages/core/src/context/context.ts<br/>indexCodebase()<br/>semanticSearch()"] --> ["VectorDatabase_interface<br/>packages/core/src/vector-database/VectorDatabase.ts"]
    
    ["CodeSplitter_interface<br/>packages/core/src/splitter/CodeSplitter.ts"] --> ["ASTCodeSplitter<br/>packages/core/src/splitter/ASTCodeSplitter.ts"]
    ["CodeSplitter_interface<br/>packages/core/src/splitter/CodeSplitter.ts"] --> ["LangChainCodeSplitter<br/>packages/core/src/splitter/LangChainCodeSplitter.ts"]
    
    ["VectorDatabase_interface<br/>packages/core/src/vector-database/VectorDatabase.ts"] --> ["MilvusVectorDatabase<br/>packages/core/src/vector-database/MilvusVectorDatabase.ts"]
    ["VectorDatabase_interface<br/>packages/core/src/vector-database/MilvusRESTVectorDatabase.ts"] --> ["MilvusRESTVectorDatabase<br/>packages/core/src/vector-database/MilvusRESTVectorDatabase.ts"]
```

**Sources:** [package.json:8-10](), [.env.example:13-93](), [docs/README.md:14-18]()

---

## Core Workflow: Indexing and Search

The following diagram traces the data flow through actual functions and classes during the standard MCP lifecycle:

**Indexing and Search Code Flow**

```mermaid
flowchart TD
    ["UserIndexRequest"] --> ["index_codebase()<br/>packages/mcp/src/handlers.ts"]
    
    ["index_codebase()<br/>packages/mcp/src/handlers.ts"] --> ["context.indexCodebase()<br/>packages/core/src/context/context.ts"]
    
    ["context.indexCodebase()<br/>packages/core/src/context/context.ts"] --> ["scanCodebase()<br/>packages/core/src/utils/codebaseScanner.ts"]
    
    ["scanCodebase()<br/>packages/core/src/utils/codebaseScanner.ts"] --> ["FileSynchronizer.syncByChange()"]
    
    ["FileSynchronizer.syncByChange()"] --> ["splitter.splitCode()<br/>ASTCodeSplitter"]
    
    ["splitter.splitCode()<br/>ASTCodeSplitter"] --> ["embedding.embedBatch()"]
    
    ["embedding.embedBatch()"] --> ["vectorDatabase.insert()"]
    
    ["vectorDatabase.insert()"] --> ["saveSnapshot()<br/>packages/mcp/src/snapshot.ts"]
    
    ["UserSearchRequest"] --> ["search_code()<br/>packages/mcp/src/handlers.ts"]
    
    ["search_code()<br/>packages/mcp/src/handlers.ts"] --> ["context.semanticSearch()<br/>packages/core/src/context/context.ts"]
    
    ["context.semanticSearch()<br/>packages/core/src/context/context.ts"] --> ["vectorDatabase.hybridSearch()"]
    
    ["vectorDatabase.hybridSearch()"] --> ["Return_SearchResult_Array"]
```

**Sources:** [README.md:18-23](), [package.json:1-24](), [.env.example:91-92](), [docs/README.md:19-22]()

---

## Primary Use Cases

### 1. MCP Integration with AI Coding Assistants

Claude Context provides four primary MCP tools for AI agents to interact with your codebase:

| Tool | Purpose |
|------|---------|
| `index_codebase` | Index a workspace directory for semantic search. |
| `search_code` | Semantic search with hybrid BM25+vector retrieval. |
| `clear_index` | Delete the collection for a specific workspace. |
| `get_indexing_status` | Query the background indexing progress. |

**Supported AI Environments:**
- Claude Code, Cursor, Windsurf, VS Code (with Cline/MCP extensions) [README.md:56-175]().
- Claude Desktop, OpenAI Codex CLI, Gemini CLI, Qwen Code [README.md:77-150]().
- Void, Roo Code, Cherry Studio, Augment, Zencoder [README.md:177-220]().

**Sources:** [README.md:56-220]()

### 2. Direct API Usage

Developers can use the `Context` class from `@zilliz/claude-context-core` directly for custom integrations or scripting. The package supports various embedding providers like OpenAI and VoyageAI through a unified interface.

**Sources:** [package.json:8](), [.env.example:13-18]()

---

## Deployment Topologies

Claude Context supports various deployment models to balance ease of use with data privacy:

| Topology | Embedding Provider | Vector Database | Use Case |
|----------|-------------------|-----------------|----------|
| **Cloud-Managed** | OpenAI/VoyageAI/Gemini (API) | Zilliz Cloud (managed) | Recommended for most users [README.md:37-54](). |
| **Hybrid** | Ollama (localhost) | Zilliz Cloud (managed) | Privacy-sensitive code, managed storage [.env.example:51-69](). |
| **Fully Local** | Ollama (localhost) | Milvus (Docker) | Complete data control and offline usage [.env.example:51-65](). |

**Sources:** [README.md:56-73](), [README.md:37-54](), [.env.example:1-71]()

---

## Next Steps

For detailed information about specific subsystems:

- **Architecture Details**: See [System Architecture](#1.1) for monorepo structure and component interactions.
- **Getting Started**: See [Quick Start Guide](#1.2) for step-by-step setup instructions.
- **Core Concepts**: See [Key Concepts and Terminology](#1.3) for definitions of semantic search, embeddings, and hybrid search.

**Sources:** [README.md:1-220](), [docs/README.md:1-39]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/Architecture.png](assets/Architecture.png)
- [assets/claude-context.png](assets/claude-context.png)
- [assets/file_synchronizer.png](assets/file_synchronizer.png)
- [package.json](package.json)
- [packages/chrome-extension/CONTRIBUTING.md](packages/chrome-extension/CONTRIBUTING.md)
- [packages/chrome-extension/README.md](packages/chrome-extension/README.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/mcp/package.json](packages/mcp/package.json)

</details>



This document explains the overall system architecture of Claude Context: the monorepo package structure, the core library + multiple frontends pattern, plugin architecture for swappable components, and how the various packages and modules interact with each other.

## Monorepo Organization

Claude Context is organized as a pnpm workspace monorepo [package.json:43-43](). All packages share a common root and use workspace dependencies to reference each other. The project is configured for Node.js environments (>=20.0.0) and uses TypeScript for type safety across all modules [package.json:41-43]().

### Package Directory Structure

The system is divided into functional packages and integration examples.

**Monorepo Structure Diagram**
```mermaid
graph TB
    Root["claude-context/<br/>(root)"]
    
    Packages["packages/"]
    Examples["examples/"]
    
    Core["core/<br/>@zilliz/claude-context-core"]
    MCP["mcp/<br/>@zilliz/claude-context-mcp"]
    VSCode["vscode-extension/<br/>semanticcodesearch"]
    Chrome["chrome-extension/"]
    
    BasicEx["basic-usage/"]
    
    Root --> Packages
    Root --> Examples
    
    Packages --> Core
    Packages --> MCP
    Packages --> VSCode
    Packages --> Chrome
    
    Examples --> BasicEx
    
    MCP -.->|"workspace:*"| Core
    VSCode -.->|"workspace:*"| Core
    Chrome -.->|"workspace:*"| Core
    BasicEx -.->|"workspace:*"| Core
```

**Sources:** [package.json:1-51](), [packages/mcp/package.json:21-23](), [packages/core/package.json:1-4]()

The root `package.json` defines cross-package build scripts that orchestrate compilation across the monorepo using pnpm filters [package.json:7-14](). The `workspace:*` dependency protocol allows packages like `@zilliz/claude-context-mcp` to reference the local `@zilliz/claude-context-core` during development [packages/mcp/package.json:22-22]().

### Package Responsibilities

| Package | Published Name | Primary Responsibility |
|---------|---------------|------------------------|
| `packages/core/` | `@zilliz/claude-context-core` | Core indexing engine, embedding generation, vector database operations, file synchronization. [packages/core/package.json:2-4]() |
| `packages/mcp/` | `@zilliz/claude-context-mcp` | MCP protocol implementation, tool handlers (index, search, clear), and state management. [packages/mcp/package.json:2-4]() |
| `packages/vscode-extension/` | `semanticcodesearch` | VS Code editor integration, webview UI, and settings management. [package.json:9-21]() |
| `packages/chrome-extension/` | (Internal) | Browser-compatible code indexing for GitHub, featuring a specialized Milvus adapter and Node.js polyfills. [packages/chrome-extension/package.json:2-4](), [packages/chrome-extension/README.md:77-83]() |
| `examples/basic-usage/` | (Not published) | API usage examples demonstrating direct core library integration. [package.json:22-22]() |

**Sources:** [packages/core/package.json:2-4](), [packages/mcp/package.json:2-4](), [package.json:7-23](), [packages/chrome-extension/README.md:77-83]()

## Core Library + Multiple Frontends Pattern

The architecture follows a hub-and-spoke pattern where `@zilliz/claude-context-core` provides all fundamental functionality, and multiple frontend packages consume it for different use cases.

### Frontend Integration Pattern

```mermaid
graph LR
    subgraph "Core Library (@zilliz/claude-context-core)"
        ContextClass["Context class"]
        Embeddings["Embedding implementations"]
        VectorDB["VectorDatabase implementations"]
        FileSynch["FileSynchronizer"]
        CodeSplitters["Code splitters"]
    end
    
    subgraph "Frontend: MCP Server (@zilliz/claude-context-mcp)"
        MCPServer["Server (stdio transport)"]
        Handlers["Tool handlers"]
        ZodSchema["Zod Validation"]
    end
    
    subgraph "Frontend: Chrome Extension"
        ContentScript["content.ts (GitHub UI)"]
        BackgroundWorker["background.ts (Lifecycle)"]
        ChromeAdapter["chromeMilvusAdapter.ts"]
        Polyfills["stubs/ (Node.js Polyfills)"]
    end
    
    MCPServer --> ContextClass
    Handlers --> ContextClass
    ZodSchema --> Handlers
    
    ContentScript --> BackgroundWorker
    BackgroundWorker --> ContextClass
    ContextClass --> ChromeAdapter
    ChromeAdapter --> Polyfills
```

**Sources:** [packages/mcp/package.json:21-23](), [packages/chrome-extension/README.md:77-83](), [packages/core/package.json:15-36]()

Each frontend adapts the core library to its runtime environment:
- **MCP Server**: Exposes core functionality via Model Context Protocol tools over stdio transport, using `zod` for input validation [packages/mcp/package.json:8-23]().
- **Chrome Extension**: Injects search UI into GitHub via `content.ts` [packages/chrome-extension/README.md:77-77](). It uses a `chromeMilvusAdapter.ts` to handle vector DB operations in a browser context and relies on extensive polyfills (e.g., `vm-browserify`, `os-browserify`) to satisfy Node.js dependencies [packages/chrome-extension/README.md:81-83](), [package.json:33-39]().

## Plugin Architecture

The core library uses a provider-based design to support multiple implementations for embedding generation and vector database storage.

### Embedding Provider Abstraction

The system supports various embedding providers, allowing users to choose between local (Ollama) and cloud (OpenAI, VoyageAI, Gemini) models.

**Embedding Space to Code Mapping**
```mermaid
graph TB
    subgraph "Interface Layer"
        EmbeddingInterface["Embedding (interface)"]
    end
    
    subgraph "Implementations (packages/core/package.json)"
        OpenAIEmbed["OpenAI (openai package)"]
        VoyageEmbed["VoyageAI (voyageai package)"]
        GeminiEmbed["Gemini (@google/genai package)"]
        OllamaEmbed["Ollama (ollama package)"]
    end
    
    EmbeddingInterface --> OpenAIEmbed
    EmbeddingInterface --> VoyageEmbed
    EmbeddingInterface --> GeminiEmbed
    EmbeddingInterface --> OllamaEmbed
```

**Sources:** [packages/core/package.json:16-35]()

### Vector Database Abstraction

The system supports different networking requirements through specialized database clients. In standard Node.js environments, it uses the gRPC-based Milvus SDK [packages/core/package.json:17-17](). In constrained environments like the Chrome Extension, it uses a specialized `chromeMilvusAdapter` to maintain compatibility with browser APIs [packages/chrome-extension/README.md:81-81]().

## Component Interaction Flow

### Indexing Workflow

The indexing process transforms raw source code into searchable vector embeddings using language-specific parsers.

**Code Entity Indexing Pipeline**
```mermaid
sequenceDiagram
    participant Frontend as "Frontend (MCP/Chrome/VSCode)"
    participant Context as "Context class (core)"
    participant Splitter as "Code splitters (tree-sitter)"
    participant Embedding as "Embedding provider"
    participant VectorDB as "VectorDatabase"
    
    Frontend->>Context: index_codebase()
    Context->>Splitter: parse & chunk (tree-sitter-*)
    Note right of Splitter: Uses tree-sitter-javascript, python, etc.
    Splitter-->>Context: CodeChunk[]
    
    Context->>Embedding: generate vectors
    Embedding-->>Context: vectors[]
    
    Context->>VectorDB: insertHybrid()
    VectorDB-->>Context: Success
```

**Sources:** [packages/core/package.json:24-33](), [packages/mcp/package.json:1-10]()

The system uses specialized `tree-sitter` parsers (e.g., `tree-sitter-javascript`, `tree-sitter-python`, `tree-sitter-typescript`, `tree-sitter-rust`, `tree-sitter-cpp`) for high-precision code chunking [packages/core/package.json:24-33]().

### Build and Distribution

The project uses a multi-stage build process to handle different target environments.

| Target | Build Tool | Special Handling |
|--------|------------|------------------|
| Core | `tsc` | Outputs CommonJS with declarations [packages/core/package.json:8-8]() |
| MCP | `tsc` | ES Module output for CLI usage [packages/mcp/package.json:5-10]() |
| Chrome Extension | `webpack` | Handles Node.js polyfills (crypto, buffer, path) for browser environment [packages/chrome-extension/CONTRIBUTING.md:116-128]() |

**Sources:** [packages/core/package.json:8-8](), [packages/mcp/package.json:5-10](), [packages/chrome-extension/CONTRIBUTING.md:116-128]()

## Package Specific Details

### Chrome Extension (Browser Context)
The Chrome extension requires significant adaptation of the core library for browser compatibility.
- **Content Scripts**: `src/content.ts` manages GitHub UI integration [packages/chrome-extension/README.md:77-77]().
- **Background Worker**: `src/background.ts` handles the extension lifecycle and cross-tab communication [packages/chrome-extension/README.md:78-78]().
- **Polyfills**: Uses `webpack.config.js` to provide browser-compatible versions of `crypto`, `fs`, `path`, and `vm` [packages/chrome-extension/CONTRIBUTING.md:118-128]().
- **Storage**: Uses `indexedRepoManager.ts` to manage repository indexing metadata within the browser [packages/chrome-extension/README.md:82-82]().

### MCP Server (AI Agent Context)
The MCP server acts as the bridge for AI assistants like Claude Code.
- **Entry Point**: `packages/mcp/dist/index.js` serves as the executable binary [packages/mcp/package.json:8-8]().
- **Dependencies**: Heavily relies on `@modelcontextprotocol/sdk` for protocol communication and `zod` for parameter validation [packages/mcp/package.json:22-24]().
- **Development**: Supports hot-reloading via `tsx` and manual testing via `start:with-env` [packages/mcp/package.json:11-18]().

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started/environment-variables.md](docs/getting-started/environment-variables.md)
- [docs/getting-started/prerequisites.md](docs/getting-started/prerequisites.md)
- [docs/getting-started/quick-start.md](docs/getting-started/quick-start.md)
- [docs/troubleshooting/faq.md](docs/troubleshooting/faq.md)
- [docs/troubleshooting/troubleshooting-guide.md](docs/troubleshooting/troubleshooting-guide.md)
- [packages/core/src/embedding/gemini-embedding.test.ts](packages/core/src/embedding/gemini-embedding.test.ts)
- [packages/core/src/embedding/gemini-embedding.ts](packages/core/src/embedding/gemini-embedding.ts)

</details>



This guide provides step-by-step instructions for setting up Claude Context with AI assistants in under 5 minutes. Claude Context is an MCP (Model Context Protocol) server that enables semantic code search across your entire codebase, allowing AI assistants to find and understand relevant code context efficiently [docs/getting-started/quick-start.md:3-4]().

For detailed system architecture information, see **1.1 System Architecture**. For advanced configuration options, see **6.1 Environment Variables and Configuration**.

## Prerequisites

Before starting, you need two API keys:

| Service | Purpose | Where to Get |
|---------|---------|--------------|
| **Embedding API** | Text embeddings for semantic search | [OpenAI Platform](https://platform.openai.com/api-keys) [docs/getting-started/prerequisites.md:10-12]() |
| **Zilliz Cloud API** | Managed vector database storage | [Zilliz Cloud Signup](https://cloud.zilliz.com/signup) [docs/getting-started/prerequisites.md:33-35]() |

**System Requirements:**
- **Node.js**: Ensure you have Node.js installed to run the MCP server via `npx` [docs/getting-started/quick-start.md:24]().
- **AI Client**: Any MCP-compatible assistant (Claude Code, Cursor, Windsurf, etc.) [docs/getting-started/quick-start.md:46-270]().
- **Vector Database**: Access to a Milvus instance or Zilliz Cloud [docs/getting-started/prerequisites.md:30-40]().

**Sources:** [docs/getting-started/prerequisites.md:1-40](), [docs/getting-started/quick-start.md:20-24]()

## Quick Setup for Claude Code

### MCP Server Initialization Flow

The diagram below bridges the natural language command to the underlying code entities responsible for initialization.

Title: "MCP Server Initialization Sequence"
```mermaid
graph TD
    user["User"] -- "claude mcp add" --> claudeCode["Claude Code CLI"]
    claudeCode -- "spawns" --> npx["npx @zilliz/claude-context-mcp@latest"]
    npx -- "executes" --> mcpIndex["packages/mcp/src/index.ts"]
    
    subgraph "Core Initialization"
        mcpIndex -- "instantiates" --> contextClass["Context Class"]
        contextClass -- "uses" --> openaiEmb["OpenAIEmbedding"]
        contextClass -- "uses" --> milvusDb["MilvusVectorDatabase"]
    end
    
    envKeys["Environment Variables"] -- "OPENAI_API_KEY" --> openaiEmb
    envKeys -- "MILVUS_TOKEN" --> milvusDb
```

Run this single command to configure Claude Context in Claude Code:

```bash
claude mcp add claude-context \
  -e OPENAI_API_KEY=sk-your-openai-api-key \
  -e MILVUS_ADDRESS=your-zilliz-cloud-public-endpoint \
  -e MILVUS_TOKEN=your-zilliz-cloud-api-key \
  -- npx @zilliz/claude-context-mcp@latest
```

This command:
1. Registers the `@zilliz/claude-context-mcp` package as an MCP server [docs/getting-started/quick-start.md:20-24]().
2. Sets required environment variables for OpenAI and Zilliz Cloud [docs/getting-started/quick-start.md:21-23]().
3. Configures Claude Code to communicate with the MCP server via `stdio` transport.

**Sources:** [docs/getting-started/quick-start.md:5-28](), [docs/getting-started/environment-variables.md:87-96]()

## Alternative AI Client Configurations

### Popular MCP Client Configurations

Claude Context supports a global configuration file at `~/.context/.env` to simplify setup across different clients [docs/getting-started/environment-variables.md:5]().

| Client | Configuration File | Format |
|--------|-------------------|--------|
| **Cursor** | `~/.cursor/mcp.json` | JSON [docs/getting-started/quick-start.md:126-130]() |
| **Gemini CLI** | `~/.gemini/settings.json` | JSON [docs/getting-started/quick-start.md:76-82]() |
| **OpenAI Codex CLI** | `~/.codex/config.toml` | TOML [docs/getting-started/quick-start.md:53-59]() |
| **Windsurf** | Windsurf MCP settings | JSON [docs/getting-started/quick-start.md:252-257]() |
| **Claude Desktop** | Claude Desktop config | JSON [docs/getting-started/quick-start.md:230-235]() |

### Cursor Setup Example

For Cursor, navigate to `Settings` -> `Cursor Settings` -> `MCP` -> `Add new global MCP server` [docs/getting-started/quick-start.md:124]():

```json
{
  "mcpServers": {
    "claude-context": {
      "command": "npx",
      "args": ["-y", "@zilliz/claude-context-mcp@latest"],
      "env": {
        "OPENAI_API_KEY": "your-openai-api-key",
        "MILVUS_TOKEN": "your-zilliz-cloud-api-key"
      }
    }
  }
}
```

### MCP Client Communication Pattern

Title: "Communication Bridge: Protocol to Code"
```mermaid
sequenceDiagram
    participant Client as "AI Client (Cursor/Claude/etc)"
    participant MCP as "MCP Server (packages/mcp/src/index.ts)"
    participant Core as "Context (packages/core/src/context.ts)"
    
    Client->>MCP: "JSON-RPC over stdio"
    MCP->>Core: "new Context(config)"
    Core-->>MCP: "Context Initialized"
    MCP-->>Client: "List of tools (index_codebase, search_code, etc.)"
```

**Sources:** [docs/getting-started/quick-start.md:46-270](), [docs/getting-started/environment-variables.md:98-108]()

## First Usage Steps

### 1. Start Your AI Assistant
Navigate to your project directory and start your AI client (e.g., Claude Code) [docs/getting-started/quick-start.md:31]().

### 2. Index Your Codebase
Use natural language to trigger the indexing process [docs/getting-started/quick-start.md:32-35]():
> "Index this codebase"

### 3. Monitor Indexing Progress
Check the status using the `get_indexing_status` tool [docs/troubleshooting/troubleshooting-guide.md:20]():
> "Check the indexing status"

### 4. Perform Semantic Search
Search your code using the `search_code` tool [docs/getting-started/quick-start.md:40-43]():
> "Find functions that handle user authentication"

**Sources:** [docs/getting-started/quick-start.md:29-44](), [docs/troubleshooting/troubleshooting-guide.md:16-20]()

## Operational Flow with Code Entities

### Search Execution Data Flow

Title: "Search Execution Data Flow"
```mermaid
flowchart TD
    userQuery["User: 'Find auth functions'"] --> aiClient["AI Client"]
    aiClient --> mcpCall["search_code MCP tool call"]
    mcpCall --> searchHandler["packages/mcp/src/index.ts: tool handlers"]
    searchHandler --> contextSearch["packages/core/src/context.ts: semanticSearch()"]
    contextSearch --> embeddingGen["packages/core/src/embedding/openai-embedding.ts: embedQuery()"]
    contextSearch --> vectorSearch["packages/core/src/vector-database/milvus-vector-database.ts: search()"]
    vectorSearch --> mcpResponse["JSON-RPC Result"]
    mcpResponse --> aiClient
```

### Supported Embedding Providers

While OpenAI is the default, Claude Context supports multiple providers via the `EMBEDDING_PROVIDER` environment variable [docs/getting-started/environment-variables.md:23]():

*   **Gemini**: Uses the `GeminiEmbedding` class [packages/core/src/embedding/gemini-embedding.ts:18](). Supported models include `gemini-embedding-001` and `gemini-embedding-2` [packages/core/src/embedding/gemini-embedding.ts:171-183]().
*   **VoyageAI**: Optimized for code with `voyage-code-3` [docs/getting-started/prerequisites.md:17]().
*   **Ollama**: For local development using models like `nomic-embed-text` [docs/getting-started/prerequisites.md:27]().
*   **OpenAI**: The recommended default provider [docs/getting-started/prerequisites.md:9]().

**Sources:** [packages/core/src/embedding/gemini-embedding.ts:18-183](), [docs/getting-started/prerequisites.md:7-29](), [docs/getting-started/quick-start.md:145-195](), [docs/getting-started/environment-variables.md:23-31]()

## Troubleshooting Quick Fixes

| Issue | Solution |
|-------|----------|
| **Indexing Stuck** | Run `get_indexing_status` to see specific error messages or progress [docs/troubleshooting/troubleshooting-guide.md:10-20](). |
| **Config Changes Not Applied** | Use `/mcp reconnect claude-context` (Claude Code) or `/mcp refresh` (Gemini CLI) [docs/troubleshooting/troubleshooting-guide.md:44-62](). |
| **Verify Logs** | Run `claude --debug` or check the "MCP Logs" output panel in Cursor [docs/troubleshooting/troubleshooting-guide.md:22-37](). |
| **Empty Results** | If `get_indexing_status` shows 0 files for a completed codebase, run `clear_index` and re-index [docs/troubleshooting/faq.md:64-76](). |

For detailed troubleshooting, see **6.3 FAQ and Common Issues**.

**Sources:** [docs/troubleshooting/troubleshooting-guide.md:1-92](), [docs/troubleshooting/faq.md:50-76]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/core/jest.config.cjs](packages/core/jest.config.cjs)
- [packages/core/src/context.ignore-patterns.test.ts](packages/core/src/context.ignore-patterns.test.ts)
- [packages/core/src/context.ts](packages/core/src/context.ts)
- [packages/mcp/CONTRIBUTING.md](packages/mcp/CONTRIBUTING.md)
- [packages/mcp/README.md](packages/mcp/README.md)

</details>



This page defines the core concepts and terminology used throughout Claude Context. It serves as a technical reference for understanding the underlying mechanisms of the system, from semantic retrieval to incremental synchronization.

---

## Semantic Search

**Semantic search** is a retrieval technique that moves beyond keyword matching by understanding the intent and contextual meaning of a query. In Claude Context, this allows an AI agent to find relevant code even when the query uses different terminology than the source code (e.g., searching for "persistence logic" to find database repository classes).

### How It Works

The system maps both natural language queries and code snippets into a shared high-dimensional vector space. Retrieval is performed by calculating the mathematical proximity (typically cosine similarity) between the query vector and stored code vectors.

Title: Semantic Search Data Flow
```mermaid
graph LR
    "Query[Natural Language Query]" -- "text" --> "Embed[Embedding.embed]"
    "Embed" -- "vector" --> "Search[VectorDatabase.search]"
    "VectorDB[(Milvus/Zilliz)]" -- "top_k chunks" --> "Search"
    "Search" -- "SemanticSearchResult[]" --> "Context[Context.semanticSearch]"
    
    subgraph "Natural Language Space"
        "Query"
    end
    
    subgraph "Code Entity Space"
        "VectorDB"
        "Search"
        "Context"
    end
```
Sources: [README.md:19-23](), [packages/core/src/context.ts:180-189](), [packages/mcp/README.md:4-5]()

---

## Embeddings

**Embeddings** are dense numerical vector representations of text. They are generated by specialized machine learning models that encode semantic relationships into geometric distances.

### Embedding Providers

Claude Context abstracts embedding generation through the `Embedding` base class [packages/core/src/context.ts:7-10](). The system supports several providers, configured via environment variables like `EMBEDDING_PROVIDER` [packages/mcp/README.md:30-39]().

| Provider | Implementation Class | Default Model | Configuration Key |
|----------|----------------------|---------------|-------------------|
| **OpenAI** | `OpenAIEmbedding` | `text-embedding-3-small` | `OPENAI_API_KEY` |
| **VoyageAI** | `VoyageAIEmbedding` | `voyage-code-3` | `VOYAGEAI_API_KEY` |
| **Gemini** | `GeminiEmbedding` | `gemini-embedding-001` | `GEMINI_API_KEY` |
| **Ollama** | `OllamaEmbedding` | User-defined | `OLLAMA_HOST` |

Title: Embedding Provider Abstraction
```mermaid
graph TD
    "Base[Embedding Interface]" --> "OAI[OpenAIEmbedding]"
    "Base" --> "VAI[VoyageAIEmbedding]"
    "Base" --> "GEM[GeminiEmbedding]"
    "Base" --> "OLL[OllamaEmbedding]"
    
    "OAI" -- "uses" --> "OAI_API[api.openai.com]"
    "VAI" -- "uses" --> "VAI_API[api.voyageai.com]"
    "GEM" -- "uses" --> "GEM_API[generativelanguage.googleapis.com]"
    "OLL" -- "uses" --> "OLL_API[Local Ollama Instance]"
```
Sources: [packages/core/src/context.ts:128-132](), [packages/mcp/README.md:41-154]()

---

## Vector Database

A **vector database** is the storage engine for embeddings. It allows for efficient "nearest neighbor" searches across millions of vectors. Claude Context primarily uses **Milvus** (or its managed version, **Zilliz Cloud**) [README.md:40-45]().

### Implementations

The system interacts with the database via the `VectorDatabase` interface [packages/core/src/context.ts:12-18]():
*   **`MilvusVectorDatabase`**: Uses the gRPC protocol for high-performance indexing and search.
*   **`MilvusRESTVectorDatabase`**: Uses the REST API, primarily utilized by the Chrome Extension where gRPC is not available.

Sources: [packages/core/src/context.ts:134-137](), [README.md:70-71]()

---

## Collections

A **collection** is a logical grouping of data within the vector database. Claude Context creates a unique collection for every codebase to ensure isolation.

### Naming and Identification
Collections are named using a hash of the absolute codebase path to prevent collisions.
*   **Standard Collections**: `code_chunks_{pathHash}`
*   **Hybrid Collections**: `hybrid_code_chunks_{pathHash}`

Users can provide a human-readable prefix using `CODE_CHUNKS_COLLECTION_NAME_OVERRIDE` [packages/mcp/README.md:192-199]().

Sources: [packages/mcp/README.md:192-200]()

---

## Code Chunking

**Code chunking** is the process of breaking down large source files into smaller, semantically coherent segments. This is necessary because embedding models have token limits and granular chunks improve search precision.

### AST-Based Splitting
The `AstCodeSplitter` is the primary strategy [packages/core/src/context.ts:4-5](). It uses `tree-sitter` to parse code into an Abstract Syntax Tree (AST), allowing it to split files along logical boundaries like function or class definitions. The default configuration uses a chunk size of 2500 and an overlap of 300 [packages/core/src/context.ts:139-139]().

### Chunk Metadata
Each chunk is represented as a `CodeChunk` containing [packages/core/src/context.ts:2-3]():
*   `content`: The raw source code.
*   `metadata`: An object containing `filePath`, `startLine`, `endLine`, and `language` [packages/core/src/context.ignore-patterns.test.ts:38-43]().

Sources: [packages/core/src/context.ts:139-139](), [packages/core/src/context.ignore-patterns.test.ts:35-45]()

---

## Hybrid Search

**Hybrid search** combines semantic (dense) search with traditional keyword (sparse) search to provide more robust results. 

1.  **Dense Search**: Captures meaning via embeddings.
2.  **Sparse Search**: Captures exact matches (e.g., specific variable names or error codes).
3.  **RRF (Reciprocal Rank Fusion)**: Merges the ranked lists from both methods into a single optimized result set.

The `VectorDatabase` interface provides `hybridSearch` and `insertHybrid` methods to support this mode [packages/core/src/context.ts:15-18]().

Sources: [packages/core/src/context.ts:15-18](), [packages/mcp/README.md:197-198]()

---

## Incremental Indexing and Merkle Trees

To avoid re-indexing the entire codebase on every change, Claude Context uses incremental file synchronization managed by the `FileSynchronizer` [packages/core/src/context.ts:24-24]().

### Change Detection
The system maintains a snapshot of the codebase state. It uses logic inspired by **Merkle Trees**, where file hashes are compared against the stored snapshot to identify:
*   **Added Files**: New files requiring initial indexing.
*   **Modified Files**: Files whose hash has changed; old chunks are deleted and new ones are created.
*   **Deleted Files**: Files no longer present; associated chunks are removed from the vector database.

Title: Incremental Synchronization Logic
```mermaid
graph TD
    "Start[Context.reindexByChange]" --> "Scan[Scan Local Filesystem]"
    "Scan" -- "Generate Hashes" --> "Diff[Compare with Snapshot]"
    "Diff" -- "New/Modified" --> "Index[Context.indexCodebase]"
    "Diff" -- "Removed" --> "Clean[VectorDatabase.delete]"
    "Index" --> "Update[Update Snapshot File]"
    "Clean" --> "Update"
    
    subgraph "State Persistence"
        "Snapshot[FileSynchronizer]"
    end
    "Diff" -- "read" --> "Snapshot"
    "Update" -- "write" --> "Snapshot"
```
Sources: [packages/core/src/context.ts:24-24](), [packages/core/src/context.ignore-patterns.test.ts:161-182]()

---

## Model Context Protocol (MCP)

The **Model Context Protocol (MCP)** is an open standard that enables AI models to interact with external tools and data sources [packages/mcp/README.md:4-5](). Claude Context implements an MCP server that exposes the following tools to AI assistants [packages/mcp/CONTRIBUTING.md:58-75]():

*   **`index_codebase`**: Initializes the indexing pipeline for a local directory.
*   **`search_code`**: Executes a semantic or hybrid search.
*   **`clear_index`**: Deletes the collection and snapshot associated with a codebase.

Sources: [packages/mcp/README.md:1-15](), [packages/mcp/CONTRIBUTING.md:58-75]()

---

## File Filtering System

The filtering system determines which files are eligible for indexing. It is an additive system combining several sources [packages/core/src/context.ts:145-165]():

1.  **Default Extensions**: Built-in support for common languages like `.ts`, `.py`, `.java` [packages/core/src/context.ts:38-47]().
2.  **Default Ignores**: Standard exclusions like `node_modules`, `.git`, and build artifacts [packages/core/src/context.ts:49-100]().
3.  **Environment Config**: Global overrides via `CUSTOM_EXTENSIONS` and `CUSTOM_IGNORE_PATTERNS` [packages/mcp/README.md:180-188]().
4.  **Local Config**: Project-specific rules from `.gitignore` and `.contextignore` [packages/core/src/context.ignore-patterns.test.ts:103-103]().

Sources: [packages/core/src/context.ts:38-100](), [packages/mcp/README.md:180-188](), [packages/core/src/context.ignore-patterns.test.ts:98-112]()

---

# Page: Core Packages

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

# Page: Core Indexing Engine

# Core Indexing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/README.md](packages/core/README.md)
- [packages/core/jest.config.cjs](packages/core/jest.config.cjs)
- [packages/core/src/context.ignore-patterns.test.ts](packages/core/src/context.ignore-patterns.test.ts)
- [packages/core/src/context.ts](packages/core/src/context.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)

</details>



## Purpose and Scope

The Core Indexing Engine (`@zilliz/claude-context-core`) is the foundational package that provides all indexing and semantic search functionality for Claude Context. This package implements the complete pipeline for converting codebases into searchable vector representations, managing file synchronization, and executing semantic or hybrid search queries. [packages/core/README.md:1-5]().

This document covers the internal architecture of the core library. For information about how the core library is consumed by the MCP server, see [MCP Server](2.2). For deep dives into specific subsystems, see [Vector Database Layer](3.1), [Embedding Providers](3.2), [Code Splitting](3.3), and [File Synchronization](3.4).

**Sources:** [packages/core/src/index.ts:1-7](), [packages/core/src/context.ts:1-24](), [packages/core/README.md:1-5]()

---

## Package Structure and Dependencies

The core package is implemented in TypeScript and published as `@zilliz/claude-context-core`. It serves as a workspace dependency for all frontend packages (MCP server, VS Code extension, Chrome extension).

### Key Features

| Feature | Implementation Detail |
|----------|--------------|
| **Multi-language Support** | AST-based parsing via `AstCodeSplitter`. [packages/core/src/context.ts:139]() |
| **Semantic Search** | Natural language queries powered by pluggable `Embedding` providers. [packages/core/src/context.ts:116]() |
| **Hybrid Search** | Combines dense vector retrieval with sparse keyword matching in `VectorDatabase`. [packages/core/src/context.ts:430-441]() |
| **Incremental Sync** | `FileSynchronizer` based change detection to only re-index modified files. [packages/core/src/context.ts:24]() |
| **Smart Chunking** | Intelligent code splitting that preserves context and structure. [packages/core/src/context.ts:139]() |
| **Cooperative Abort** | Support for `AbortSignal` to cancel indexing mid-process via `IndexAbortError`. [packages/core/src/context.ts:31-36]() |

**Sources:** [packages/core/src/context.ts:1-36](), [packages/core/src/index.ts:1-7](), [packages/core/README.md:95-104]()

---

## Context Class: The Main Orchestrator

### Architecture Overview

The `Context` class is the primary entry point for all core library functionality. It orchestrates the interaction between code splitting, embedding generation, vector storage, and file synchronization. [packages/core/src/context.ts:113-126]().

**Natural Language Space to Code Entity Space Mapping**
The following diagram illustrates how the `Context` class maps high-level configuration and user intents into specific code entities and orchestration logic.

```mermaid
graph TB
    subgraph "Context_Class_Initialization"
        Constructor["Context(config: ContextConfig)"]
        
        EmbeddingInit["this.embedding: Embedding<br/>Default: OpenAIEmbedding"]
        VectorDBInit["this.vectorDatabase: VectorDatabase<br/>Required in config"]
        SplitterInit["this.codeSplitter: Splitter<br/>Default: AstCodeSplitter(2500, 300)"]
        ExtensionsInit["this.supportedExtensions: string[]<br/>DEFAULT_SUPPORTED_EXTENSIONS + custom"]
        IgnoreInit["this.ignorePatterns: string[]<br/>DEFAULT_IGNORE_PATTERNS + custom"]
        SynchronizersInit["this.synchronizers: Map[string, FileSynchronizer]"]
        
        Constructor --> EmbeddingInit
        Constructor --> VectorDBInit
        Constructor --> SplitterInit
        Constructor --> ExtensionsInit
        Constructor --> IgnoreInit
        Constructor --> SynchronizersInit
    end
    
    subgraph "Primary_Operations"
        IndexOp["indexCodebase(path, ..., signal: AbortSignal)"]
        SearchOp["semanticSearch(path, query, topK, threshold, filterExpr)"]
        ReindexOp["reindexByChange(path, progressCallback)"]
        ClearOp["clearIndex(path, progressCallback)"]
        HasIndexOp["hasIndex(path)"]
    end
    
    Constructor --> IndexOp
    Constructor --> SearchOp
    Constructor --> ReindexOp
    Constructor --> ClearOp
    Constructor --> HasIndexOp
```

**Sources:** [packages/core/src/context.ts:113-166](), [packages/core/src/context.ts:249-523]()

### Constructor and Configuration

The `Context` class accepts a `ContextConfig` object that allows customization of all core components:

| Configuration Field | Type | Default | Description |
|---------------------|------|---------|-------------|
| `embedding` | `Embedding` | `OpenAIEmbedding` | Embedding provider instance [packages/core/src/context.ts:128-132]() |
| `vectorDatabase` | `VectorDatabase` | **Required** | Vector database instance [packages/core/src/context.ts:134-137]() |
| `codeSplitter` | `Splitter` | `AstCodeSplitter(2500, 300)` | Code splitting strategy [packages/core/src/context.ts:139]() |
| `supportedExtensions` | `string[]` | `DEFAULT_SUPPORTED_EXTENSIONS` | Additional file extensions to index [packages/core/src/context.ts:145-152]() |
| `ignorePatterns` | `string[]` | `DEFAULT_IGNORE_PATTERNS` | Additional ignore patterns [packages/core/src/context.ts:158-164]() |
| `customExtensions` | `string[]` | `[]` | Custom extensions from MCP [packages/core/src/context.ts:108]() |
| `customIgnorePatterns` | `string[]` | `[]` | Custom ignore patterns from MCP [packages/core/src/context.ts:109]() |

The constructor also loads additional patterns from environment variables via `envManager`:
- `CUSTOM_EXTENSIONS`: Comma-separated list of file extensions [packages/core/src/context.ts:142]()
- `CUSTOM_IGNORE_PATTERNS`: Comma-separated list of ignore patterns [packages/core/src/context.ts:155]()

**Sources:** [packages/core/src/context.ts:102-166](), [packages/core/src/context.ts:38-100]()

### Collection Naming Strategy

The core engine uses MD5 hashing to generate unique collection names for each codebase to ensure isolation. It differentiates between standard and hybrid collections using a prefix. [packages/core/src/context.ts:228-240]().

```mermaid
graph LR
    CodebasePath["codebasePath<br/>/home/user/project"]
    Normalize["path.resolve(codebasePath)"]
    Hash["crypto.createHash('md5')<br/>a1b2c3d4e5f6..."]
    PrefixCheck["getIsHybrid()<br/>envManager.get('HYBRID_MODE')"]
    
    CollectionName["Collection Name<br/>'hybrid_code_chunks_' + hash<br/>or<br/>'code_chunks_' + hash"]
    
    CodebasePath --> Normalize
    Normalize --> Hash
    Hash --> CollectionName
    PrefixCheck --> CollectionName
```

**Sources:** [packages/core/src/context.ts:228-240]()

---

## Indexing Pipeline

### End-to-End Indexing Flow

The `indexCodebase()` method implements a multi-phase pipeline that transforms source code into searchable vector representations. It utilizes `AstCodeSplitter` for chunking and `Embedding.embedBatch` for efficiency. [packages/core/src/context.ts:249-313]().

**Code Entity Interaction Diagram**
This diagram traces the flow of a file through the indexing pipeline, highlighting the specific class methods involved.

```mermaid
graph TB
    Start["indexCodebase(path, progressCallback, forceReindex, ..., signal)"]
    
    LoadIgnore["loadIgnorePatterns(path)<br/>━━━━━━━━━━<br/>• .gitignore<br/>• .contextignore"]
    
    PrepareCollection["prepareCollection(path, forceReindex)<br/>━━━━━━━━━━<br/>• vectorDatabase.describeCollection()<br/>• vectorDatabase.createCollection()"]
    
    ScanFiles["getCodeFiles(path)<br/>━━━━━━━━━━<br/>• Recursive traversal<br/>• Extension filtering<br/>• Ignore pattern matching"]
    
    ProcessFiles["processFileList(codeFiles, path, onFileProcessed, signal)<br/>━━━━━━━━━━<br/>For each file:<br/>1. Check signal.aborted<br/>2. Read file content<br/>3. codeSplitter.split(content, language, filePath)<br/>4. Buffer CodeChunk[]"]
    
    ProcessBuffer["processChunkBuffer(chunkBuffer, signal)<br/>━━━━━━━━━━<br/>→ processChunkBatch(chunks, path)"]
    
    GenerateEmbeddings["embedding.embedBatch(chunkContents)<br/>━━━━━━━━━━<br/>Batch API call to provider"]
    
    CreateDocuments["Create VectorDocument[]<br/>━━━━━━━━━━<br/>• id: generateId()<br/>• vector: embedding vector<br/>• content: code chunk text<br/>• metadata: language, path"]
    
    InsertDB["vectorDatabase.insert() or insertHybrid()<br/>━━━━━━━━━━<br/>Store to collection"]
    
    UpdateSync["FileSynchronizer.saveSnapshot()<br/>━━━━━━━━━━<br/>Merkle tree state saved"]
    
    Start --> LoadIgnore
    LoadIgnore --> PrepareCollection
    PrepareCollection --> ScanFiles
    ScanFiles --> ProcessFiles
    ProcessFiles --> ProcessBuffer
    ProcessBuffer --> GenerateEmbeddings
    GenerateEmbeddings --> CreateDocuments
    CreateDocuments --> InsertDB
    InsertDB --> UpdateSync
```

**Sources:** [packages/core/src/context.ts:249-313](), [packages/core/src/context.ts:139](), [packages/core/src/context.ts:31-36]()

### File Scanning and Filtering

The `getCodeFiles()` method recursively traverses the codebase directory while applying two layers of filtering:

1. **Extension Filtering**: Only files with supported extensions are included. [packages/core/src/context.ts:662-689]()
2. **Ignore Pattern Matching**: Files/directories matching ignore patterns are excluded. [packages/core/src/context.ts:1054-1110]()

Default supported extensions include programming languages like `.ts`, `.py`, `.java`, and markup files like `.md`. [packages/core/src/context.ts:38-47](). File-based ignore patterns (e.g., from `.contextignore`) are isolated to their respective codebases. [packages/core/src/context.ignore-patterns.test.ts:98-112]().

**Sources:** [packages/core/src/context.ts:38-100](), [packages/core/src/context.ts:662-689](), [packages/core/src/context.ignore-patterns.test.ts:98-112]()

---

## Search Capabilities

### Unified Search Interface

The `semanticSearch()` method provides a unified interface that automatically selects between semantic search and hybrid search based on the `HYBRID_MODE` environment variable. It returns a `SemanticSearchResult` containing code content and location metadata. [packages/core/src/context.ts:409-516]().

```mermaid
graph TB
    SearchStart["semanticSearch(path, query, topK, threshold, filterExpr)"]
    
    GetCollection["collectionName = getCollectionName(path)"]
    
    CheckExists["vectorDatabase.hasCollection(collectionName)"]
    
    HybridCheck{"getIsHybrid() === true?"}
    
    subgraph "Hybrid_Search_Path"
        EmbedQuery1["embedding.embed(query)"]
        
        PrepareRequests["Create HybridSearchRequest[]<br/>━━━━━━━━━━<br/>Request 1: Dense vector search<br/>Request 2: Sparse BM25 search"]
        
        HybridSearchCall["vectorDatabase.hybridSearch(collection, requests, options)"]
    end
    
    subgraph "Semantic_Search_Path"
        EmbedQuery2["embedding.embed(query)"]
        
        DenseSearchCall["vectorDatabase.search(collection, vector, options)"]
    end
    
    SearchStart --> GetCollection
    GetCollection --> CheckExists
    CheckExists --> HybridCheck
    HybridCheck -->|Yes| EmbedQuery1
    EmbedQuery1 --> PrepareRequests
    PrepareRequests --> HybridSearchCall
    HybridCheck -->|No| EmbedQuery2
    EmbedQuery2 --> DenseSearchCall
```

**Sources:** [packages/core/src/context.ts:409-516](), [packages/core/src/types.ts:7-14]()

### Hybrid Search Implementation

When `HYBRID_MODE=true` (the default), the search engine performs two parallel searches and merges results using Reciprocal Rank Fusion (RRF):

1. **Dense Vector Search**: Semantic similarity using embeddings. [packages/core/src/context.ts:431-435]()
2. **Sparse BM25 Search**: Keyword matching using full text. [packages/core/src/context.ts:436-440]()

**Sources:** [packages/core/src/context.ts:424-490](), [packages/core/src/context.ts:228-229]()

---

## Incremental Re-indexing

### Change Detection and Re-indexing

The `reindexByChange()` method implements incremental updates using the `FileSynchronizer` to detect file changes. It efficiently handles added, modified, and removed files without a full codebase scan. [packages/core/src/context.ts:315-382]().

```mermaid
graph TB
    Start["reindexByChange(path, progressCallback, requestIgnorePatterns, requestExtensions)"]
    
    GetSync["this.synchronizers.get(collectionName)"]
    
    CheckChanges["synchronizer.checkForChanges()"]
    
    ProcessChanges["Process Changes:<br/>━━━━━━━━━━<br/>1. Delete removed files<br/>2. Delete modified files<br/>3. Re-index added/modified files"]
    
    DeleteChunks["deleteFileChunks(collectionName, relativePath)<br/>━━━━━━━━━━<br/>vectorDatabase.delete(ids)"]
    
    UpdateSnapshot["synchronizer.saveSnapshot()"]
    
    Start --> GetSync
    GetSync --> CheckChanges
    CheckChanges --> ProcessChanges
    ProcessChanges --> DeleteChunks
    ProcessChanges --> UpdateSnapshot
```

**Sources:** [packages/core/src/context.ts:315-382](), [packages/core/src/context.ts:384-400](), [packages/core/src/sync/synchronizer.ts:1-24]()

---

## Core Abstractions and Interfaces

### Embedding Interface

Pluggable embedding generation from multiple providers. The `Context` class defaults to `OpenAIEmbedding`. [packages/core/src/context.ts:128-132]().

| Provider | Implementation | Key Features |
|----------|----------------|--------------|
| **OpenAI** | `OpenAIEmbedding` | Supports `text-embedding-3-small` [packages/core/src/context.ts:128-132]() |
| **Pluggable** | `Embedding` | Base interface for all providers [packages/core/src/embedding.ts:7-10]() |

**Sources:** [packages/core/src/embedding.ts:7-10](), [packages/core/src/context.ts:128-132]()

### VectorDatabase Interface

Abstraction layer for vector storage and retrieval. [packages/core/src/vectordb.ts:12-18]().

| Implementation | Purpose |
|----------------|---------|
| `VectorDatabase` | Base interface for Milvus gRPC and REST implementations [packages/core/src/vectordb.ts:12-18]() |

**Sources:** [packages/core/src/vectordb.ts:12-18]()

### Splitter Interface

Logic for dividing source code into chunks. [packages/core/src/splitter.ts:2-5]().

| Implementation | Strategy |
|----------------|----------|
| `AstCodeSplitter` | Tree-sitter AST parsing with fallback [packages/core/src/context.ts:139]() |
| `Splitter` | Base interface for code chunking [packages/core/src/splitter.ts:2-5]() |

**Sources:** [packages/core/src/splitter.ts:2-5](), [packages/core/src/context.ts:139]()

---

## Index Management Operations

| Method | Description |
|--------|-------------|
| `indexCodebase()` | Full indexing of a codebase directory; supports cancellation via `AbortSignal` [packages/core/src/context.ts:249]() |
| `reindexByChange()` | Incremental re-indexing based on file changes [packages/core/src/context.ts:315]() |
| `clearIndex()` | Removes the collection and local snapshot [packages/core/src/context.ts:533]() |
| `hasIndex()` | Checks if a codebase collection exists [packages/core/src/context.ts:523]() |

**Sources:** [packages/core/src/context.ts:249-555](), [packages/core/src/context.ts:31-36]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp/CONTRIBUTING.md](packages/mcp/CONTRIBUTING.md)
- [packages/mcp/README.md](packages/mcp/README.md)
- [packages/mcp/src/config.ts](packages/mcp/src/config.ts)
- [packages/mcp/src/embedding.ts](packages/mcp/src/embedding.ts)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/mcp/src/utils.ts](packages/mcp/src/utils.ts)
- [packages/vscode-extension/src/commands/indexCommand.ts](packages/vscode-extension/src/commands/indexCommand.ts)

</details>



This document covers the implementation details of the `@zilliz/claude-context-mcp` package, which provides a Model Context Protocol (MCP) server that enables AI assistants to index and search codebases. This page focuses on the server architecture, component structure, and internal implementation details. For information about the underlying indexing engine, see [Core Indexing Engine](#2.1). For details about the MCP protocol specification and integration patterns, see [MCP Protocol Implementation](#4.1).

## Architecture Overview

The MCP server is built around the `ContextMcpServer` class which orchestrates several specialized components to provide codebase indexing and search capabilities through the MCP protocol.

### Server Architecture

```mermaid
graph TB
    subgraph "MCP_Server_Process"["MCP Server Process"]
        Main["main()"]
        Server["ContextMcpServer"]
        
        subgraph "Core_Components"["Core Components"]
            Config["ContextMcpConfig"]
            Context["Context from @zilliz/claude-context-core"]
            Handlers["ToolHandlers"]
            Snapshot["SnapshotManager"]
            Sync["SyncManager"]
        end
        
        subgraph "MCP_Protocol_Layer"["MCP Protocol Layer"]
            MCPServer["Server from @modelcontextprotocol/sdk"]
            Transport["StdioServerTransport"]
            Tools["MCP Tools"]
        end
        
        subgraph "Provider_Layer"["Provider Layer"]
            Embedding["Embedding Instance"]
            VectorDB["MilvusVectorDatabase"]
        end
    end
    
    subgraph "External_Systems"["External Systems"]
        Client["AI Assistant Client"]
        Cloud["Zilliz Cloud / Milvus"]
        EmbedProvider["Embedding Provider APIs"]
    end
    
    Main --> Server
    Server --> Config
    Server --> Context
    Server --> Handlers
    Server --> Snapshot
    Server --> Sync
    Server --> MCPServer
    Server --> Transport
    
    MCPServer --> Tools
    Context --> Embedding
    Context --> VectorDB
    
    Client --> Transport
    VectorDB --> Cloud
    Embedding --> EmbedProvider
    
    Handlers --> Context
    Handlers --> Snapshot
```

Sources: [packages/mcp/src/index.ts:34-83](), [packages/mcp/src/index.ts:18-32]()

### Component Initialization Flow

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Server as "ContextMcpServer"
    participant ConfigFn as "createMcpConfig()"
    participant EmbedFn as "createEmbeddingInstance()"
    participant CoreContext as "Context"
    participant Snapshot as "SnapshotManager"
    
    Main->>ConfigFn: "Parse environment variables"
    ConfigFn-->>Main: "ContextMcpConfig"
    
    Main->>Server: "new ContextMcpServer(config)"
    
    Server->>EmbedFn: "createEmbeddingInstance(config)"
    EmbedFn-->>Server: "Embedding provider instance"
    
    Server->>CoreContext: "new Context({embedding, vectorDatabase})"
    CoreContext-->>Server: "Initialized Context"
    
    Server->>Snapshot: "new SnapshotManager()"
    Snapshot->>Snapshot: "loadCodebaseSnapshot()"
    
    Server->>Server: "setupTools()"
    
    Main->>Server: "start()"
    Server->>Server: "Background sync initialization"
```

Sources: [packages/mcp/src/index.ts:41-82](), [packages/mcp/src/config.ts:136-180](), [packages/mcp/src/embedding.ts:5-80]()

## Server Components

### ContextMcpServer Class

The `ContextMcpServer` class serves as the main orchestrator, managing the MCP protocol server and coordinating all internal components.

**Key responsibilities:**
- Console output redirection to prevent interference with MCP protocol [packages/mcp/src/index.ts:3-16]()
- MCP server setup with stdio transport [packages/mcp/src/index.ts:43-53]()
- Tool registration and request handling [packages/mcp/src/index.ts:86-246]()
- Component lifecycle management including `SnapshotManager` and `SyncManager` [packages/mcp/src/index.ts:75-82]()

**Critical Implementation Details:**
- Console output is redirected to `stderr` to preserve MCP JSON protocol on `stdout` [packages/mcp/src/index.ts:3-16]()
- Uses `StdioServerTransport` for communication with AI clients [packages/mcp/src/index.ts:19]()
- Implements graceful shutdown handling for `SIGINT` and `SIGTERM` [packages/mcp/src/index.ts:248-263]()

Sources: [packages/mcp/src/index.ts:3-16](), [packages/mcp/src/index.ts:34-53](), [packages/mcp/src/index.ts:248-263]()

### ToolHandlers

The `ToolHandlers` class implements the core MCP tool functionality, providing four primary tools for codebase management. For deep technical details on implementation, parameter validation, and lifecycle, see [Tool Handlers and Commands](#2.2.1).

#### Tool Implementation Architecture

```mermaid
graph LR
    subgraph "ToolHandlers_Class"["ToolHandlers Class"]
        HandleIndex["handleIndexCodebase()"]
        HandleSearch["handleSearchCode()"]
        HandleClear["handleClearIndex()"]
        HandleStatus["handleGetIndexingStatus()"]
        
        subgraph "Background_Operations"["Background Operations"]
            BgIndex["startBackgroundIndexing()"]
            CloudSync["syncIndexedCodebasesFromCloud()"]
        end
        
        subgraph "Validation_Layer"["Validation Layer"]
            PathValidation["ensureAbsolutePath()"]
            CollectionLimit["checkCollectionLimit()"]
            StatusCheck["Status validation"]
        end
    end
    
    subgraph "Dependencies"
        ContextCore["Context (core library)"]
        SnapshotMgr["SnapshotManager"]
        FileSynch["FileSynchronizer"]
    end
    
    HandleIndex --> PathValidation
    HandleIndex --> CollectionLimit
    HandleIndex --> BgIndex
    HandleSearch --> PathValidation
    HandleSearch --> StatusCheck
    HandleClear --> PathValidation
    HandleStatus --> StatusCheck
    
    BgIndex --> ContextCore
    BgIndex --> FileSynch
    CloudSync --> ContextCore
    
    HandleIndex --> SnapshotMgr
    HandleSearch --> SnapshotMgr
    HandleClear --> SnapshotMgr
    HandleStatus --> SnapshotMgr
```

Sources: [packages/mcp/src/index.ts:32](), [packages/mcp/src/index.ts:78]()

#### Tool Operations

| Tool | Purpose | Key Validation | Background Operation |
|------|---------|---------------|---------------------|
| `index_codebase` | Start codebase indexing | Path existence, collection limits, duplicate detection | Yes |
| `search_code` | Semantic code search | Path existence, index status | No |
| `clear_index` | Remove codebase index | Path existence, index status | No |
| `get_indexing_status` | Check indexing progress | Path existence | No |

Sources: [packages/mcp/src/index.ts:121-246]()

### Snapshot Manager

The `SnapshotManager` handles persistent state tracking for codebase indexing status across server restarts. For details on file formats, locking mechanisms, and versioning, see [Snapshot Management](#2.2.2).

#### Snapshot Format Evolution

The system supports both V1 (legacy) and V2 (current) snapshot formats with automatic migration:

**V2 Format Structure:** [packages/mcp/src/config.ts:74-78]()
```typescript
export interface CodebaseSnapshotV2 {
    formatVersion: 'v2';
    codebases: Record<string, CodebaseInfo>;  // codebasePath -> CodebaseInfo
    lastUpdated: string;
}

export type CodebaseInfo = 
    | CodebaseInfoIndexing    // status: 'indexing'
    | CodebaseInfoIndexed     // status: 'indexed' 
    | CodebaseInfoIndexFailed // status: 'indexfailed'
```

Sources: [packages/mcp/src/config.ts:28-81](), [packages/mcp/src/index.ts:76-81]()

### Configuration System

The configuration system supports multiple embedding providers and vector database options through environment variables.

#### Provider Configuration Matrix

| Provider | Required Variables | Optional Variables | Default Model |
|----------|-------------------|-------------------|---------------|
| OpenAI | `OPENAI_API_KEY` | `OPENAI_BASE_URL`, `EMBEDDING_MODEL` | `text-embedding-3-small` |
| VoyageAI | `VOYAGEAI_API_KEY` | `EMBEDDING_MODEL` | `voyage-code-3` |
| Gemini | `GEMINI_API_KEY` | `GEMINI_BASE_URL`, `EMBEDDING_MODEL` | `gemini-embedding-001` |
| Ollama | - | `OLLAMA_HOST`, `OLLAMA_MODEL`, `EMBEDDING_MODEL` | `nomic-embed-text` |
| OpenRouter | `OPENROUTER_API_KEY` | `EMBEDDING_MODEL` | `openai/text-embedding-3-small` |

**Configuration Priority:** For Ollama, `OLLAMA_MODEL` takes precedence over `EMBEDDING_MODEL` for backward compatibility [packages/mcp/src/config.ts:104-108]().

Sources: [packages/mcp/src/config.ts:3-25](), [packages/mcp/src/config.ts:84-119](), [packages/mcp/src/config.ts:136-180]()

### Sync Manager

The `SyncManager` handles background synchronization of the indexed codebases, ensuring the vector database stays in sync with local file changes.

**Key responsibilities:**
- Periodic background sync controlled by `CLAUDE_CONTEXT_SYNC_INTERVAL_MS` (default 5 minutes).
- Initial sync on server startup after a short delay.
- Incremental re-indexing of modified codebases using `context.reindexByChange()` via the core `FileSynchronizer`.
- Cleanup of snapshots if Milvus collections are missing or if the background sync is disabled via `CLAUDE_CONTEXT_BACKGROUND_SYNC`.
- Global locking mechanism to prevent concurrent sync operations from multiple MCP processes using a lock file.

Sources: [packages/mcp/src/index.ts:31](), [packages/mcp/src/index.ts:77]()

## Tool Implementation

### Background Indexing Process

The indexing operation runs asynchronously to prevent blocking the MCP server during large codebase processing. The system tracks progress percentages and file counts.

Sources: [packages/mcp/src/index.ts:125-163](), [packages/mcp/src/config.ts:51-72]()

### Cloud Synchronization

The server maintains consistency between local snapshot state and Zilliz Cloud collections. If a collection is detected as missing during a sync operation, the local snapshot for that codebase is removed to ensure the AI assistant has an accurate view of what is searchable.

Sources: [packages/mcp/src/index.ts:77-81]()

## State Management

### Codebase Lifecycle States

The system tracks codebases through distinct states defined in the `CodebaseInfo` union type:
- `indexing`: Stores `indexingPercentage` [packages/mcp/src/config.ts:51-54]().
- `indexed`: Stores `indexedFiles`, `totalChunks`, and `indexStatus` [packages/mcp/src/config.ts:57-62]().
- `indexfailed`: Stores `errorMessage` and `lastAttemptedPercentage` [packages/mcp/src/config.ts:65-69]().

### Progress Tracking

The system provides real-time progress updates during indexing operations with persistent state across restarts.
- Progress percentage stored in snapshot file via `CodebaseInfoIndexing` [packages/mcp/src/config.ts:53]().
- Status queries available via the `get_indexing_status` tool [packages/mcp/src/index.ts:221-246]().

## Error Handling and Validation

### Path Validation

All tools perform strict path validation to handle both relative and absolute path inputs consistently. The `index_codebase` and `search_code` tools explicitly require absolute paths to the target codebase.

Sources: [packages/mcp/src/index.ts:91](), [packages/mcp/src/index.ts:103](), [packages/mcp/src/index.ts:132](), [packages/mcp/src/utils.ts:16-25]()

---

# Page: Tool Handlers and Commands

# Tool Handlers and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp/scripts/path-resolution-e2e.mjs](packages/mcp/scripts/path-resolution-e2e.mjs)
- [packages/mcp/src/handlers.get-indexing-status.test.ts](packages/mcp/src/handlers.get-indexing-status.test.ts)
- [packages/mcp/src/handlers.ts](packages/mcp/src/handlers.ts)
- [packages/mcp/src/snapshot.request-options.test.ts](packages/mcp/src/snapshot.request-options.test.ts)
- [packages/mcp/src/snapshot.ts](packages/mcp/src/snapshot.ts)
- [packages/mcp/src/splitter.ts](packages/mcp/src/splitter.ts)

</details>



This document provides detailed technical documentation of the four MCP tools exposed by the Claude Context MCP server and their implementation in the `ToolHandlers` class. These tools enable AI assistants to index codebases, search code semantically, manage indexes, and monitor indexing progress.

For information about the broader MCP server architecture and initialization, see [MCP Server](). For snapshot state management details, see [Snapshot Management]().

---

## Overview

The `ToolHandlers` class [packages/mcp/src/handlers.ts:10-800]() implements the business logic for all four MCP tools. It orchestrates interactions between the `Context` class from the core library, the `SnapshotManager` for state persistence, and cloud vector database collections.

**Core Responsibilities:**
- Execute tool commands received from MCP clients via stdio transport [packages/mcp/src/index.ts:121-174]().
- Validate user inputs such as absolute paths and parameter types [packages/mcp/src/handlers.ts:198-218]().
- Coordinate background indexing operations to avoid blocking the MCP protocol [packages/mcp/src/handlers.ts:370-458]().
- Manage the lifecycle of background tasks, including cancellation and cleanup via `indexingTasks` [packages/mcp/src/handlers.ts:22]().
- Synchronize local snapshot state with cloud collections [packages/mcp/src/handlers.ts:31-174]().
- Heal legacy snapshot entries (e.g., 0/0 file counts) by querying real database row counts [packages/mcp/src/handlers.ts:63-140]().
- Format search results for AI assistant consumption with metadata and code snippets [packages/mcp/src/handlers.ts:589-610]().

**Class Structure:**

```typescript
export class ToolHandlers {
    private context: Context;
    private snapshotManager: SnapshotManager;
    private indexingStats: { indexedFiles: number; totalChunks: number } | null = null;
    private currentWorkspace: string;
    /**
     * Tracks active background indexing tasks per absolute codebase path
     */
    private indexingTasks: Map<string, { controller: AbortController; promise: Promise<void> }> = new Map();

    constructor(context: Context, snapshotManager: SnapshotManager) {
        this.context = context;
        this.snapshotManager = snapshotManager;
        this.currentWorkspace = process.cwd();
    }
}
```

Sources: [packages/mcp/src/handlers.ts:10-29]()

---

## Architecture

The following diagram illustrates how the `ToolHandlers` class bridges the "Natural Language Space" (MCP Tool calls) to the "Code Entity Space" (internal classes and methods).

```mermaid
graph TB
    subgraph "Natural Language Space (MCP Protocol)"
        Client["AI Assistant<br/>(Claude Code, Cursor, etc.)"]
        ToolCall["CallToolRequestSchema"]
    end
    
    subgraph "Code Entity Space (Implementation)"
        subgraph "ToolHandlers Class"
            IndexTool["handleIndexCodebase()<br/>[handlers.ts:176]"]
            SearchTool["handleSearchCode()<br/>[handlers.ts:460]"]
            ClearTool["handleClearIndex()<br/>[handlers.ts:638]"]
            StatusTool["handleGetIndexingStatus()<br/>[handlers.ts:718]"]
            LegacyHeal["validateLegacyZeroEntries()<br/>[handlers.ts:63]"]
        end
        
        subgraph "Orchestration & State"
            Context["Context Class<br/>@zilliz/claude-context-core"]
            SnapshotMgr["SnapshotManager Class<br/>[snapshot.ts:15]"]
        end
        
        subgraph "External Systems"
            Milvus["MilvusVectorDatabase<br/>(Vector Storage)"]
            Disk["mcp-codebase-snapshot.json<br/>(Local State)"]
        end
    end
    
    Client --> ToolCall
    ToolCall -->|"index_codebase"| IndexTool
    ToolCall -->|"search_code"| SearchTool
    ToolCall -->|"clear_index"| ClearTool
    ToolCall -->|"get_indexing_status"| StatusTool
    
    IndexTool --> Context
    SearchTool --> Context
    ClearTool --> Context
    LegacyHeal --> Milvus
    
    IndexTool --> SnapshotMgr
    StatusTool --> SnapshotMgr
    LegacyHeal --> SnapshotMgr
    
    Context --> Milvus
    SnapshotMgr --> Disk
```

**Diagram: Tool Handlers Architecture and Dependencies**

Sources: [packages/mcp/src/handlers.ts:10-800](), [packages/mcp/src/index.ts:121-174](), [packages/mcp/src/snapshot.ts:15-26]()

---

## Tool Handler Methods

### 1. index_codebase Tool

**Purpose:** Index a codebase directory for hybrid search (BM25 + dense vector embeddings).

**Method:** `handleIndexCodebase(args)` [packages/mcp/src/handlers.ts:176-368]()

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `path` | string | Yes | - | Absolute path to codebase directory |
| `force` | boolean | No | `false` | Force re-indexing even if already indexed |
| `splitter` | string | No | `"ast"` | Code splitter type: `"ast"` or `"langchain"` [packages/mcp/src/splitter.ts:13-20]() |
| `customExtensions` | string[] | No | `[]` | Additional file extensions beyond defaults |
| `ignorePatterns` | string[] | No | `[]` | Additional ignore patterns |

Sources: [packages/mcp/src/index.ts:125-163](), [packages/mcp/src/handlers.ts:177-181](), [packages/mcp/src/splitter.ts:13-20]()

**Workflow Diagram:**

```mermaid
flowchart TD
    Start["handleIndexCodebase() called"] --> SyncCloud["syncIndexedCodebasesFromCloud()<br/>[handlers.ts:31]"]
    
    SyncCloud --> ResolvePath["ensureAbsolutePath()<br/>[utils.ts:16]"]
    ResolvePath --> ValidatePath["fs.existsSync() & stat.isDirectory()"]
    
    ValidatePath --> CheckIndexing["SnapshotManager.getIndexingCodebases()"]
    CheckIndexing -->|"Is Indexing"| CheckForce1{"force == true?"}
    CheckForce1 -->|"No"| ReturnError1["Error: Already indexing"]
    
    CheckIndexing -->|"Not Indexing"| CheckIndexed["SnapshotManager.getIndexedCodebases()"]
    CheckIndexed -->|"Is Indexed"| CheckForce2{"force == true?"}
    CheckForce2 -->|"No"| ReturnError2["Error: Already indexed"]
    
    CheckForce2 -->|"Yes"| ClearIndex["handleClearIndex()<br/>[handlers.ts:638]"]
    ClearIndex --> LimitCheck["Context.checkCollectionLimit()"]
    
    LimitCheck -->|"Limit Reached"| ReturnLimitError["Return COLLECTION_LIMIT_MESSAGE"]
    LimitCheck -->|"Success"| SetIndexing["SnapshotManager.setCodebaseIndexing()"]
    
    SetIndexing --> StartBg["startBackgroundIndexing()<br/>[handlers.ts:370]"]
    StartBg --> ReturnSuccess["Return: 'Started background indexing...'"]
```

**Diagram: index_codebase Workflow**

Sources: [packages/mcp/src/handlers.ts:176-368]()

---

### 2. search_code Tool

**Purpose:** Search indexed codebase using natural language queries with hybrid search (BM25 + dense vector similarity).

**Method:** `handleSearchCode(args)` [packages/mcp/src/handlers.ts:460-636]()

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `path` | string | Yes | - | Absolute path to indexed codebase directory |
| `query` | string | Yes | - | Natural language search query |
| `limit` | number | No | `10` | Maximum number of results to return (max: 50) |
| `extensionFilter` | string[] | No | `[]` | Filter results by file extensions |

Sources: [packages/mcp/src/index.ts:166-196](), [packages/mcp/src/handlers.ts:461]()

**Key Implementation Details:**

1. **Path Resolution** [packages/mcp/src/handlers.ts:474-477](): Uses `snapshotManager.findIndexedCodebasePath` to resolve the closest indexed parent directory if the provided path is a subdirectory.
2. **Snapshot Recovery** [packages/mcp/src/handlers.ts:502-507](): If the local snapshot shows a codebase is not indexed but the vector database contains the corresponding collection, the handler automatically updates the snapshot to reflect the indexed state.
3. **Filter Expression** [packages/mcp/src/handlers.ts:536-550](): Validates `extensionFilter` and constructs a Milvus-compatible filter expression (e.g., `fileExtension in [".ts", ".js"]`).
4. **Semantic Search Execution** [packages/mcp/src/handlers.ts:553-559](): Calls `context.semanticSearch` with a default similarity threshold of `0.3`.
5. **Result Formatting** [packages/mcp/src/handlers.ts:589-610](): Formats results as Markdown-style code blocks including file paths, line ranges, and language identifiers.

Sources: [packages/mcp/src/handlers.ts:460-636](), [packages/mcp/scripts/path-resolution-e2e.mjs:34-35]()

---

### 3. clear_index Tool

**Purpose:** Clear the search index for a specific codebase, removing data from both the snapshot and vector database. This tool specifically cancels any active background indexing tasks to prevent "zombie" writes to a dropped collection [packages/mcp/src/handlers.ts:16-22]().

**Method:** `handleClearIndex(args)` [packages/mcp/src/handlers.ts:638-716]()

**Workflow:**
1. **Validation**: Checks if any codebases are tracked [packages/mcp/src/handlers.ts:641-647]().
2. **Task Cancellation**: Checks `this.indexingTasks` for an active `AbortController` for the path. If found, it calls `controller.abort()` and awaits the task promise [packages/mcp/src/handlers.ts:671-683]().
3. **Cloud Deletion**: Calls `context.clearIndex(path)` to drop the Milvus collection [packages/mcp/src/handlers.ts:695]().
4. **Local Cleanup**: Calls `snapshotManager.removeCodebaseCompletely(path)` to purge all local references [packages/mcp/src/handlers.ts:697]().
5. **Persistence**: Saves the updated snapshot to disk [packages/mcp/src/handlers.ts:700]().

Sources: [packages/mcp/src/handlers.ts:16-22, 638-716]()

---

### 4. get_indexing_status Tool

**Purpose:** Get the current indexing status of a codebase, including progress percentage or completion statistics. It triggers a cloud state sync before reading the local snapshot [packages/mcp/src/handlers.get-indexing-status.test.ts:39-66]().

**Method:** `handleGetIndexingStatus(args)` [packages/mcp/src/handlers.ts:718-800]()

**Status Responses:**
- **Indexing**: Returns current percentage progress [packages/mcp/src/handlers.ts:743-753]().
- **Indexed**: Returns total files, total chunks, and whether the index hit the system limit [packages/mcp/src/handlers.ts:755-769]().
- **Failed**: Returns the error message and the progress percentage at the time of failure [packages/mcp/src/handlers.ts:771-786]().

Sources: [packages/mcp/src/handlers.ts:718-800](), [packages/mcp/src/handlers.get-indexing-status.test.ts:39-66]()

---

## Supporting Methods

### Legacy Entry Validation
To prevent "poisoning" the client with 0/0 file counts (which triggers infinite re-indexing loops), the `validateLegacyZeroEntries` method runs on startup [packages/mcp/src/handlers.ts:63-140]().

1. **Detection**: Scans for snapshot entries marked as `indexed` but with 0 files and 0 chunks [packages/mcp/src/handlers.ts:76-80]().
2. **Verification**: Probes the vector database using `vdb.hasCollection` [packages/mcp/src/handlers.ts:92]().
3. **Healing**: If the collection exists, it queries `vdb.getCollectionRowCount` and updates the snapshot with real numbers [packages/mcp/src/handlers.ts:111-127]().
4. **Pruning**: If the collection is missing or truly empty, it removes the phantom snapshot entry [packages/mcp/src/handlers.ts:102, 133]().

Sources: [packages/mcp/src/handlers.ts:63-140]()

### Background Indexing Lifecycle
**Method:** `startBackgroundIndexing()` [packages/mcp/src/handlers.ts:370-458]() handles the asynchronous indexing process using an `AbortController` to allow for clean cancellation [packages/mcp/src/handlers.ts:371](). It preserves request-level options (splitter, custom extensions) across state transitions (e.g., from indexing to indexed or failed) [packages/mcp/src/snapshot.request-options.test.ts:35-76]().

```mermaid
sequenceDiagram
    participant TH as ToolHandlers
    participant C as Context
    participant SM as SnapshotManager
    participant VDB as MilvusVectorDatabase

    TH->>C: getPreparedCollection(path)
    C->>VDB: Create Collection if missing
    TH->>C: indexCodebase(path, progressCallback, signal)
    loop Every 2 seconds
        C->>TH: progressCallback(percentage)
        TH->>SM: setCodebaseIndexing(path, percentage)
        TH->>SM: saveCodebaseSnapshot()
    end
    C-->>TH: Indexing Complete (Stats)
    TH->>SM: setCodebaseIndexed(path, stats)
    TH->>SM: saveCodebaseSnapshot()
    TH->>TH: indexingTasks.delete(path)
```

**Diagram: Background Indexing Sequence**

Sources: [packages/mcp/src/handlers.ts:370-458](), [packages/mcp/src/snapshot.request-options.test.ts:35-76]()

---

## Error Handling

### Console Redirection
To prevent `console.log` from corrupting the MCP JSON-RPC stream on `stdout`, the server redirects all standard output to `stderr` immediately upon startup [packages/mcp/src/index.ts:3-16]().

### Exception Safety
All tool handlers wrap their core logic in `try...catch` blocks to return a structured MCP error response instead of allowing the process to terminate [packages/mcp/src/handlers.ts:355-367, 612-635]().

### Collection Limits
The system checks if the vector database has reached its collection limit before starting a new index [packages/mcp/src/handlers.ts:277-292](). If the limit is reached, it returns a specific `COLLECTION_LIMIT_MESSAGE` to the user [packages/mcp/src/handlers.ts:288]().

Sources: [packages/mcp/src/index.ts:3-16](), [packages/mcp/src/handlers.ts:277-292, 355-367]()

---

# Page: Snapshot Management

# Snapshot Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp/scripts/path-resolution-e2e.mjs](packages/mcp/scripts/path-resolution-e2e.mjs)
- [packages/mcp/scripts/sync-lock-e2e.mjs](packages/mcp/scripts/sync-lock-e2e.mjs)
- [packages/mcp/src/config.ts](packages/mcp/src/config.ts)
- [packages/mcp/src/embedding.ts](packages/mcp/src/embedding.ts)
- [packages/mcp/src/handlers.ts](packages/mcp/src/handlers.ts)
- [packages/mcp/src/snapshot.ts](packages/mcp/src/snapshot.ts)
- [packages/mcp/src/sync.ts](packages/mcp/src/sync.ts)
- [packages/mcp/src/utils.ts](packages/mcp/src/utils.ts)

</details>



## Purpose and Scope

The Snapshot Management system provides local state persistence for the MCP server, tracking which codebases are indexed, currently indexing, or have failed indexing attempts. It uses a JSON file stored at `~/.context/mcp-codebase-snapshot.json` to maintain state across MCP server restarts and synchronize with cloud vector database collections.

This page covers the snapshot file formats, the `SnapshotManager` class, state transitions, cloud synchronization logic, and request-level option persistence. It also details the recovery mechanisms for legacy or corrupted state.

**Sources:** [packages/mcp/src/snapshot.ts:23-26](), [packages/mcp/src/config.ts:28-78]()

## Snapshot File Formats

### Format Evolution: V1 to V2

The snapshot system supports two formats with automatic migration from V1 to V2 on load. V2 introduces `CodebaseInfo` objects that store granular metadata including request-level configuration options like custom splitters and ignore patterns.

**V1 Format (Legacy)**

```mermaid
graph TB
    subgraph "V1 [CodebaseSnapshotV1 Structure]"
        V1Root["CodebaseSnapshotV1"]
        V1Indexed["indexedCodebases: string[]"]
        V1Indexing["indexingCodebases: string[] | Record<string, number>"]
        V1Updated["lastUpdated: string"]
        
        V1Root --> V1Indexed
        V1Root --> V1Indexing
        V1Root --> V1Updated
    end
    
    subgraph "V1Example [Example V1 Snapshot]"
        V1JSON["{
  'indexedCodebases': [
    '/home/dev/project-a'
  ],
  'indexingCodebases': {
    '/home/dev/project-c': 45
  },
  'lastUpdated': '2024-01-15T10:30:00Z'
}"]
    end
    
    V1Root -.->|"Example"| V1JSON
```

**Sources:** [packages/mcp/src/config.ts:28-32](), [packages/mcp/src/snapshot.ts:38-93]()

**V2 Format (Current)**

```mermaid
graph TB
    subgraph "V2 [CodebaseSnapshotV2 Structure]"
        V2Root["CodebaseSnapshotV2"]
        V2Format["formatVersion: 'v2'"]
        V2Codebases["codebases: Record<string, CodebaseInfo>"]
        V2Updated["lastUpdated: string"]
        
        V2Root --> V2Format
        V2Root --> V2Codebases
        V2Root --> V2Updated
        
        V2Codebases --> InfoTypes["CodebaseInfo Union Type"]
        
        InfoTypes --> Indexed["CodebaseInfoIndexed<br/>━━━━━━━━<br/>status: 'indexed'<br/>indexedFiles: number<br/>totalChunks: number<br/>requestSplitter?: 'ast' | 'langchain'<br/>lastUpdated: string"]
        
        InfoTypes --> Indexing["CodebaseInfoIndexing<br/>━━━━━━━━<br/>status: 'indexing'<br/>indexingPercentage: number<br/>requestIgnorePatterns?: string[]<br/>lastUpdated: string"]
        
        InfoTypes --> Failed["CodebaseInfoIndexFailed<br/>━━━━━━━━<br/>status: 'indexfailed'<br/>errorMessage: string<br/>lastAttemptedPercentage?: number<br/>lastUpdated: string"]
    end
```

**Sources:** [packages/mcp/src/config.ts:34-78](), [packages/mcp/src/snapshot.ts:98-144]()

## Codebase State Machine

### State Definitions

The snapshot system tracks codebases in three distinct states defined in `packages/mcp/src/config.ts`. State transitions preserve `CodebaseIndexOptions` (splitter type, custom extensions, and ignore patterns) to ensure consistency during retries or re-indexing.

```mermaid
stateDiagram-v2
    [*] --> not_found: Codebase not in snapshot
    not_found --> indexing: setCodebaseIndexing()
    indexing --> indexed: setCodebaseIndexed()
    indexing --> indexfailed: setCodebaseIndexFailed()
    indexed --> indexing: setCodebaseIndexing()<br/>(force reindex)
    indexfailed --> indexing: setCodebaseIndexing()<br/>(retry)
    indexed --> [*]: removeCodebaseCompletely()
    
    indexing: status: 'indexing'<br/>indexingPercentage: number<br/>requestSplitter: string
    indexed: status: 'indexed'<br/>indexedFiles: number<br/>totalChunks: number
    indexfailed: status: 'indexfailed'<br/>errorMessage: string<br/>lastAttemptedPercentage: number
```

**Sources:** [packages/mcp/src/snapshot.ts:339-404](), [packages/mcp/src/config.ts:50-72]()

## SnapshotManager Class Architecture

### Class Overview

The `SnapshotManager` class in `packages/mcp/src/snapshot.ts` acts as the central orchestrator for state persistence. It manages an internal `codebaseInfoMap` and handles atomic file operations.

```mermaid
graph TB
    subgraph "SnapshotManager [SnapshotManager Class]"
        Constructor["constructor()<br/>━━━━━━━━<br/>Path: ~/.context/mcp-codebase-snapshot.json"]
        
        StateTracking["Internal State<br/>━━━━━━━━<br/>indexedCodebases: string[]<br/>indexingCodebases: Map<string, number><br/>codebaseInfoMap: Map<string, CodebaseInfo>"]
        
        LoadSave["Load/Save Operations<br/>━━━━━━━━<br/>loadCodebaseSnapshot()<br/>saveCodebaseSnapshot()"]
        
        StateOps["State Management<br/>━━━━━━━━<br/>setCodebaseIndexing()<br/>setCodebaseIndexed()<br/>setCodebaseIndexFailed()"]
        
        Locking["Concurrency Control<br/>━━━━━━━━<br/>acquireLock()<br/>releaseLock()<br/>mergeExternalEntry()"]
    end
    
    Constructor --> StateTracking
    StateTracking --> LoadSave
    StateTracking --> StateOps
    LoadSave --> Locking
```

**Sources:** [packages/mcp/src/snapshot.ts:15-26](), [packages/mcp/src/snapshot.ts:339-588]()

## File Loading and Validation

### Loading Process

When the MCP server starts, it initializes the `SnapshotManager` which loads existing state from disk.

```mermaid
sequenceDiagram
    participant MCP as "ContextMcpServer"
    participant SM as "SnapshotManager"
    participant FS as "File System"
    
    MCP->>SM: loadCodebaseSnapshot()
    SM->>FS: Check if snapshot file exists
    
    alt File Exists
        FS-->>SM: JSON data
        SM->>SM: Parse JSON
        
        alt V2 Format
            SM->>SM: loadV2Format()
            Note over SM: Reset 'indexing' to 'indexfailed'<br/>(interrupted by restart)
        else V1 Format
            SM->>SM: loadV1Format()
            Note over SM: Convert string[] to CodebaseInfoIndexed
        end
        
        SM->>SM: saveCodebaseSnapshot()
        Note over SM: Persist migrated V2 format
    end
```

**Sources:** [packages/mcp/src/snapshot.ts:447-474](), [packages/mcp/src/snapshot.ts:122-131]()

### Stale State Detection
During initialization, the `ToolHandlers` class executes `validateLegacyZeroEntries()` to clean up suspicious or orphaned state. This prevents "infinite reindex loops" caused by 0/0 entries.

1.  **Identify Suspicious Entries**: Finds codebases with `status: 'indexed'` but `indexedFiles: 0` and `totalChunks: 0` [packages/mcp/src/handlers.ts:76-80]().
2.  **Verify Collection**: Checks if a corresponding collection exists in the `VectorDatabase` [packages/mcp/src/handlers.ts:91-92]().
3.  **Heal or Remove**:
    *   If the collection exists with data, it rewrites the snapshot with the real row count [packages/mcp/src/handlers.ts:118-128]().
    *   If the collection is missing or empty, it removes the entry entirely [packages/mcp/src/handlers.ts:102-133]().

**Sources:** [packages/mcp/src/handlers.ts:71-140]()

## Cloud Synchronization and Locking

### Global Sync Lock
The `SyncManager` implements a global file-based locking mechanism to prevent multiple MCP processes from re-indexing the same codebase simultaneously.

| Property | Value | Source |
|----------|-------|--------|
| Lock Path | `~/.context/mcp-sync.lock` | [packages/mcp/src/sync.ts:72-74]() |
| Default Stale Timeout | 10 Minutes | [packages/mcp/src/sync.ts:12]() |
| Owner Tracking | `owner.json` (pid, token, acquiredAt) | [packages/mcp/src/sync.ts:99-103]() |

The system detects stale locks by checking the modification time (`mtimeMs`) of the lock directory. If it exceeds `CLAUDE_CONTEXT_SYNC_LOCK_STALE_MS`, the lock is reclaimed [packages/mcp/src/sync.ts:115-129]().

### Synchronization Logic
The `SyncManager` iterates through all codebases marked as `indexed` in the snapshot and calls `context.reindexByChange()`.

```mermaid
graph TB
    subgraph "SyncProcess [SyncManager.handleSyncIndex]"
        Lock["acquireGlobalSyncLock()"]
        GetIndexed["snapshotManager.getIndexedCodebases()"]
        Loop["For each codebase"]
        GetInfo["snapshotManager.getCodebaseInfo(path)"]
        Reindex["context.reindexByChange(path, options)"]
        
        Lock --> GetIndexed
        GetIndexed --> Loop
        Loop --> GetInfo
        GetInfo --> Reindex
    end
```

**Sources:** [packages/mcp/src/sync.ts:159-185](), [packages/mcp/src/sync.ts:163]()

## Concurrency and Read-Merge Strategy

To handle concurrent modifications to the snapshot file, the `saveCodebaseSnapshot` operation merges memory state with external disk state before writing.

1.  **Acquire Lock**: Uses directory-based locking (`mkdirSync`) with retries [packages/mcp/src/snapshot.ts:476-503]().
2.  **Read External**: Loads the current file from disk to capture changes made by other processes [packages/mcp/src/snapshot.ts:505-513]().
3.  **Merge**: Calls `mergeExternalEntry()` to resolve differences. It prioritizes the `recentlyRemoved` set to ensure deletions are respected even if another process added the entry back [packages/mcp/src/snapshot.ts:540-588]().
4.  **Write & Release**: Writes the merged V2 JSON and removes the lock directory [packages/mcp/src/snapshot.ts:520-538]().

**Sources:** [packages/mcp/src/snapshot.ts:476-588]()

## Integration with Tool Handlers

The `ToolHandlers` updates the `SnapshotManager` at significant milestones during the indexing lifecycle.

| Event | Snapshot Action | Source |
|-------|-----------------|--------|
| Index Start | `setCodebaseIndexing(path, 0, options)` | [packages/mcp/src/snapshot.ts:339-354]() |
| Progress Update | `setCodebaseIndexing(path, progress)` | [packages/mcp/src/snapshot.ts:339-354]() |
| Completion | `setCodebaseIndexed(path, result)` | [packages/mcp/src/snapshot.ts:356-382]() |
| Failure | `setCodebaseIndexFailed(path, error, progress)` | [packages/mcp/src/snapshot.ts:384-404]() |

**Sources:** [packages/mcp/src/snapshot.ts:339-404]()

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/core/CONTRIBUTING.md](packages/core/CONTRIBUTING.md)
- [packages/vscode-extension/CONTRIBUTING.md](packages/vscode-extension/CONTRIBUTING.md)
- [packages/vscode-extension/README.md](packages/vscode-extension/README.md)
- [packages/vscode-extension/package.json](packages/vscode-extension/package.json)
- [packages/vscode-extension/src/commands/searchCommand.ts](packages/vscode-extension/src/commands/searchCommand.ts)
- [packages/vscode-extension/src/extension.ts](packages/vscode-extension/src/extension.ts)
- [packages/vscode-extension/src/webview/semanticSearchProvider.ts](packages/vscode-extension/src/webview/semanticSearchProvider.ts)

</details>



The VS Code Extension (`semanticcodesearch`) integrates Claude Context's semantic code search capabilities directly into Visual Studio Code. Published as `zilliz.semanticcodesearch`, the extension provides commands for indexing and searching, a sidebar webview interface, and configuration management through VS Code's settings system. [packages/vscode-extension/package.json:2-6]()

The extension serves as a consumer of the `@zilliz/claude-context-core` library and operates independently of the MCP server. It manages the lifecycle of a `Context` instance, handles workspace events, and provides a UI for interacting with the vector database. [packages/vscode-extension/package.json:178](), [packages/vscode-extension/README.md:1-5]()

Sources: [packages/vscode-extension/package.json:2-6](), [packages/vscode-extension/package.json:33-48](), [packages/vscode-extension/package.json:178](), [packages/vscode-extension/README.md:1-5]()

## Extension Architecture

The extension is initialized via the `activate` function in `src/extension.ts`. It orchestrates several internal classes to bridge VS Code APIs with the core library. [packages/vscode-extension/src/extension.ts:19-32]()

### Extension Activation and Components

**Extension Activation Flow**
```mermaid
graph TB
    subgraph "VSCode_Runtime"
        "VSCode[VS Code Engine]" -- "onStartupFinished" --> "activate()[packages/vscode-extension/src/extension.ts:19]"
    end

    subgraph "Extension_Core"
        "activate()" --> "ConfigManager[packages/vscode-extension/src/config/configManager.ts]"
        "activate()" --> "createContextWithConfig()[packages/vscode-extension/src/extension.ts:121]"
        "createContextWithConfig()" --> "Context[packages/core/src/context.ts]"
    end
    
    subgraph "Command_Handlers"
        "SearchCommand[packages/vscode-extension/src/commands/searchCommand.ts]"
        "IndexCommand[packages/vscode-extension/src/commands/indexCommand.ts]"
        "SyncCommand[packages/vscode-extension/src/commands/syncCommand.ts]"
    end

    "activate()" --> "SemanticSearchViewProvider[packages/vscode-extension/src/webview/semanticSearchProvider.ts]"
    "SemanticSearchViewProvider" -- "registers" --> "semanticSearchView[webview]"
```

Sources: [packages/vscode-extension/package.json:28-31](), [packages/vscode-extension/src/extension.ts:19-32](), [packages/vscode-extension/src/extension.ts:121-136]()

### Configuration System Overview

The extension exposes configuration through VS Code's `contributes.configuration` system under the `semanticCodeSearch` namespace. The `ConfigManager` class handles reading these settings and converting them into objects compatible with the core library's `Context` constructor. [packages/vscode-extension/package.json:77-162]()

| Category | Configuration Keys | Purpose |
|----------|-------------------|---------|
| Embedding Provider | `semanticCodeSearch.embeddingProvider.*` | Provider selection (OpenAI, VoyageAI, Ollama, Gemini), API keys, and model parameters. |
| Vector Database | `semanticCodeSearch.milvus.*` | Connection details for Milvus/Zilliz Cloud (address and token). |
| Auto-Sync | `semanticCodeSearch.autoSync.*` | Periodic background indexing configuration (default 5 minutes). |
| Code Splitter | `semanticCodeSearch.splitter.*` | Strategy for chunking: `ast` (syntax-aware) or `langchain`. |

For detailed documentation on configuration management implementation, see [Configuration and Settings Management](#2.3.1).

Sources: [packages/vscode-extension/package.json:77-162](), [packages/vscode-extension/README.md:37-63](), [packages/vscode-extension/src/extension.ts:44-52]()

## Commands and Integration

The extension registers several commands that map user actions to core library operations. [packages/vscode-extension/package.json:33-49]()

| Command ID | Implementation | Description |
|------------|----------------|-------------|
| `semanticCodeSearch.semanticSearch` | `SearchCommand.execute()` | Performs a vector search. Can be triggered from the context menu using selected text. [packages/vscode-extension/src/extension.ts:55-60]() |
| `semanticCodeSearch.indexCodebase` | `IndexCommand.execute()` | Triggers a full re-indexing of the current workspace with progress notification. [packages/vscode-extension/src/commands/indexCommand.ts:19-103]() |
| `semanticCodeSearch.clearIndex` | `IndexCommand.clearIndex()` | Deletes the current collection/index from the vector database. [packages/vscode-extension/src/commands/indexCommand.ts:138-173]() |

Sources: [packages/vscode-extension/package.json:33-48](), [packages/vscode-extension/src/extension.ts:55-62](), [packages/vscode-extension/README.md:101-106](), [packages/vscode-extension/src/commands/indexCommand.ts:19-173]()

## Webview Sidebar

The `SemanticSearchViewProvider` implements the `vscode.WebviewViewProvider` interface to render the search UI in the activity bar. It acts as a controller, receiving messages from the webview and invoking the appropriate command handlers. [packages/vscode-extension/src/extension.ts:32-41]()

**Webview Communication Architecture**
```mermaid
graph TB
    subgraph "Webview_UI_Space"
        "SearchInput[UI Input Field]"
        "ResultsList[UI Results Display]"
    end

    subgraph "Extension_Code_Space"
        "onDidReceiveMessage[packages/vscode-extension/src/webview/semanticSearchProvider.ts]"
        "SearchCommand[packages/vscode-extension/src/commands/searchCommand.ts]"
        "Context[packages/core/src/context.ts]"
    end

    "SearchInput" -- "postMessage()" --> "onDidReceiveMessage"
    "onDidReceiveMessage" -- "invokes" --> "SearchCommand"
    "SearchCommand" -- "calls" --> "Context.semanticSearch()"
    "Context.semanticSearch()" -- "returns" --> "SearchCommand"
    "SearchCommand" -- "webview.postMessage()" --> "ResultsList"
```

Sources: [packages/vscode-extension/package.json:68-75](), [packages/vscode-extension/src/extension.ts:32-41](), [packages/vscode-extension/src/webview/semanticSearchProvider.ts:57-107]()

## Core Library Integration

The extension uses the `Context` class from `@zilliz/claude-context-core` to perform heavy lifting. It instantiates the vector database (using `MilvusRestfulVectorDatabase`) and the embedding provider based on user settings. [packages/vscode-extension/src/extension.ts:121-168]()

The extension supports two types of code splitters as defined in the configuration:
1. `ast`: `AstCodeSplitter` that splits code by logical units (functions, classes, etc.). [packages/vscode-extension/src/extension.ts:164-168]()
2. `langchain`: `LangChainCodeSplitter` language-aware text splitter. [packages/vscode-extension/src/extension.ts:158-162]()

Sources: [packages/vscode-extension/src/extension.ts:121-168](), [packages/vscode-extension/package.json:134-146](), [packages/vscode-extension/README.md:54-62]()

## Auto-Sync and Background Tasks

The extension includes a `SyncCommand` that manages background updates using change detection via the core library.
- **Initial Sync**: Runs `runInitialSync()` on activation to ensure the index is up-to-date. [packages/vscode-extension/src/extension.ts:71-72](), [packages/vscode-extension/src/extension.ts:84-93]()
- **Periodic Sync**: Controlled by `setupAutoSync()`, which schedules background updates based on the `autoSync.intervalMinutes` setting (default 5 minutes). [packages/vscode-extension/src/extension.ts:95-119]()

Sources: [packages/vscode-extension/src/extension.ts:68-72](), [packages/vscode-extension/src/extension.ts:95-119](), [packages/vscode-extension/package.json:122-133]()

## Build and Distribution

The extension uses a webpack-based build system. The production bundle is generated by `webpack --mode production`, which bundles the TypeScript source and dependencies into `dist/extension.js`. A custom `copy-assets.js` script ensures that non-code resources like icons and `web-tree-sitter` WASM files are included in the final package. [packages/vscode-extension/package.json:164-175]()

Sources: [packages/vscode-extension/package.json:164-175](), [packages/vscode-extension/package.json:31](), [packages/vscode-extension/package.json:179]()

---

# Page: Configuration and Settings Management

# Configuration and Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/tsconfig.json](packages/core/tsconfig.json)
- [packages/vscode-extension/copy-assets.js](packages/vscode-extension/copy-assets.js)
- [packages/vscode-extension/src/config/configManager.ts](packages/vscode-extension/src/config/configManager.ts)
- [packages/vscode-extension/src/webview/scripts/semanticSearch.js](packages/vscode-extension/src/webview/scripts/semanticSearch.js)
- [packages/vscode-extension/src/webview/styles/semanticSearch.css](packages/vscode-extension/src/webview/styles/semanticSearch.css)
- [packages/vscode-extension/src/webview/templates/semanticSearch.html](packages/vscode-extension/src/webview/templates/semanticSearch.html)
- [packages/vscode-extension/webpack.config.js](packages/vscode-extension/webpack.config.js)
- [tsconfig.json](tsconfig.json)

</details>



This document describes the configuration and settings management system for the VS Code extension. It covers the architecture of the `ConfigManager` class, the dynamic form generation system for embedding providers, the webview-based settings UI, and the persistence mechanism that stores configuration in VS Code's workspace settings.

For general environment variables and configuration options across all packages, see [Environment Variables and Configuration](6.1). For the core library's configuration interfaces, see [Core Indexing Engine](2.1).

## Configuration Architecture Overview

The VS Code extension implements a three-layer configuration architecture: a backend `ConfigManager` class that handles VS Code workspace configuration, a webview-based settings UI that dynamically generates forms based on provider schemas, and a communication layer that synchronizes state between the two.

### Configuration Components and Data Flow

The following diagram illustrates the interaction between the VS Code extension host and the sandboxed Webview process.

Title: Configuration Data Flow and Entity Mapping
```mermaid
graph TB
    subgraph "VS_Code_Extension_Host"
        ExtensionJS["extension.ts<br/>Extension activation<br/>Command handlers"]
        
        ConfigManager["ConfigManager<br/>packages/vscode-extension/src/config/configManager.ts<br/>━━━━━━━━━━<br/>• getEmbeddingProviderConfig()<br/>• saveEmbeddingProviderConfig()<br/>• getMilvusFullConfig()<br/>• getSplitterConfig()"]
        
        ProviderRegistry["EMBEDDING_PROVIDERS<br/>Static provider definitions<br/>━━━━━━━━━━<br/>• OpenAI<br/>• VoyageAI<br/>• Ollama<br/>• Gemini"]
        
        WorkspaceConfig["VS Code WorkspaceConfiguration<br/>━━━━━━━━━━<br/>semanticCodeSearch.*<br/>Global settings storage"]
    end
    
    subgraph "Webview_Process_Sandboxed"
        WebviewController["SemanticSearchController<br/>packages/vscode-extension/src/webview/scripts/semanticSearch.js<br/>━━━━━━━━━━<br/>• handleProviderChange()<br/>• generateDynamicFields()<br/>• validateForm()"]
        
        DynamicForm["Dynamic Form Generator<br/>━━━━━━━━━━<br/>• createFormField()<br/>• loadCurrentValues()<br/>• collectDynamicFieldValues()"]
        
        SettingsUI["Settings View HTML<br/>semanticSearch.html<br/>━━━━━━━━━━<br/>Provider select<br/>#dynamicFields container<br/>Milvus config<br/>Splitter config"]
    end
    
    ExtensionJS --> ConfigManager
    ConfigManager --> ProviderRegistry
    ConfigManager --> WorkspaceConfig
    
    ExtensionJS <-->|"postMessage()<br/>'getConfig' / 'saveConfig'"| WebviewController
    
    WebviewController --> DynamicForm
    DynamicForm --> SettingsUI
    
    ConfigManager -.->|"Load: workspace.getConfiguration()"| WorkspaceConfig
    ConfigManager -.->|"Save: config.update()"| WorkspaceConfig
```

**Sources:** [packages/vscode-extension/src/config/configManager.ts:139-145](), [packages/vscode-extension/src/webview/scripts/semanticSearch.js:5-55]()

### ConfigManager Class Architecture

The `ConfigManager` class acts as the primary interface for accessing and persisting configuration within the VS Code environment. It utilizes a static `EMBEDDING_PROVIDERS` registry to define the metadata required for each supported provider [packages/vscode-extension/src/config/configManager.ts:49-107]().

Title: ConfigManager Class Structure and Registries
```mermaid
graph TB
    subgraph "ConfigManager_Internal_Structure"
        ConfigManagerClass["ConfigManager<br/>packages/vscode-extension/src/config/configManager.ts<br/>━━━━━━━━━━<br/>CONFIG_KEY: 'semanticCodeSearch'<br/>context: ExtensionContext"]
        
        EmbeddingMethods["Embedding Provider Methods<br/>━━━━━━━━━━<br/>• getEmbeddingProviderConfig()<br/>• saveEmbeddingProviderConfig()<br/>• createEmbeddingInstance()"]
        
        MilvusMethods["Milvus Methods<br/>━━━━━━━━━━<br/>• getMilvusConfig()<br/>• saveMilvusConfig()<br/>• getMilvusFullConfig()"]
        
        SplitterMethods["Splitter Methods<br/>━━━━━━━━━━<br/>• getSplitterConfig()<br/>• saveSplitterConfig()"]
        
        StaticMethods["Static Methods<br/>━━━━━━━━━━<br/>• getProviderInfo()<br/>• getSplitterProviderInfo()"]
        
        BuildConfig["Private Helpers<br/>━━━━━━━━━━<br/>• buildConfigObject()<br/>Field validation<br/>Default value merging"]
    end
    
    subgraph "Provider_Registry"
        EmbedProviders["EMBEDDING_PROVIDERS<br/>━━━━━━━━━━<br/>const object with:<br/>• OpenAIEmbedding<br/>• VoyageAIEmbedding<br/>• OllamaEmbedding<br/>• GeminiEmbedding"]
        
        SplitProviders["SPLITTER_PROVIDERS<br/>━━━━━━━━━━<br/>const object with:<br/>• AstCodeSplitter<br/>• LangChainCodeSplitter"]
    end
    
    ConfigManagerClass --> EmbeddingMethods
    ConfigManagerClass --> MilvusMethods
    ConfigManagerClass --> SplitterMethods
    ConfigManagerClass --> StaticMethods
    
    EmbeddingMethods --> BuildConfig
    StaticMethods --> EmbedProviders
    StaticMethods --> SplitProviders
```

**Sources:** [packages/vscode-extension/src/config/configManager.ts:139-165](), [packages/vscode-extension/src/config/configManager.ts:49-137]()

## Configuration Schema

The extension defines its configuration schema under the `semanticCodeSearch.*` namespace. Persistence is managed via the `ConfigManager` class using `vscode.workspace.getConfiguration(CONFIG_KEY)` [packages/vscode-extension/src/config/configManager.ts:140-140]().

### Embedding Provider Configuration

The `EmbeddingProviderConfig` union type defines the structure for different providers [packages/vscode-extension/src/config/configManager.ts:10-22]().

| Setting Path | Type | Enum Values | Description |
|-------------|------|-------------|-------------|
| `embeddingProvider.provider` | string | `OpenAI`, `VoyageAI`, `Ollama`, `Gemini` | Embedding service provider |
| `embeddingProvider.model` | string | - | Embedding model to use |
| `embeddingProvider.apiKey` | string | - | API key for the embedding provider |
| `embeddingProvider.baseURL` | string | - | Custom API endpoint URL (optional) |
| `embeddingProvider.host` | string | - | Ollama server host URL (optional) |
| `embeddingProvider.keepAlive` | string | - | Keep model alive duration for Ollama (optional) |
| `embeddingProvider.outputDimensionality` | number | - | Output dimension for Gemini |

**Sources:** [packages/vscode-extension/src/config/configManager.ts:49-107]()

### Milvus Configuration

The `MilvusWebConfig` interface provides a simplified view for the webview UI [packages/vscode-extension/src/config/configManager.ts:5-8]().

| Setting Path | Type | Description |
|-------------|------|-------------|
| `milvusConfig.address` | string | Milvus server address (e.g., http://localhost:19530) |
| `milvusConfig.token` | string | Milvus authentication token (optional) |

**Sources:** [packages/vscode-extension/src/config/configManager.ts:5-8](), [packages/vscode-extension/src/webview/templates/semanticSearch.html:110-118]()

### Splitter Configuration

Configured via the `SplitterProviderConfig` type and the `SPLITTER_PROVIDERS` registry [packages/vscode-extension/src/config/configManager.ts:24-30](), [packages/vscode-extension/src/config/configManager.ts:110-137]().

| Setting Path | Type | Enum Values | Default (AST) | Default (LC) |
|-------------|------|-----------|---------|-------------|
| `splitterProvider.provider` | string | `AST`, `LangChain` | `AST` | `LangChain` |
| `splitterProvider.config.chunkSize` | number | - | `2500` | `1000` |
| `splitterProvider.config.chunkOverlap` | number | - | `300` | `200` |

**Sources:** [packages/vscode-extension/src/config/configManager.ts:110-137](), [packages/vscode-extension/src/webview/templates/semanticSearch.html:88-104]()

## Dynamic Form Generation System

The extension uses a dynamic form generation system to automatically create configuration forms based on provider schemas defined in `ConfigManager`.

### Provider Registry Structure

The `EMBEDDING_PROVIDERS` constant defines the schema for each provider using the `FieldDefinition` type [packages/vscode-extension/src/config/configManager.ts:39-46]().

Title: FieldDefinition Schema
```mermaid
graph TB
    subgraph "FieldDefinition_Structure"
        FieldDef["FieldDefinition<br/>packages/vscode-extension/src/config/configManager.ts:39-46"]
        
        FName["name: string<br/>Field identifier"]
        FType["type: string<br/>'string' | 'number'"]
        FDesc["description: string<br/>Label text"]
        FInput["inputType: string<br/>'text' | 'password' | 'url' | 'select' | 'select-with-custom'"]
        FPlaceholder["placeholder?: string<br/>Placeholder text"]
        FRequired["required?: boolean<br/>Validation flag"]
    end
```

**Sources:** [packages/vscode-extension/src/config/configManager.ts:39-46]()

### Dynamic Field Generation Flow

The `SemanticSearchController` in the webview manages the lifecycle of dynamic fields. When a provider is selected in the UI, `handleProviderChange()` clears the existing fields and rebuilds the form into the `#dynamicFields` container [packages/vscode-extension/src/webview/scripts/semanticSearch.js:91](), [packages/vscode-extension/src/webview/templates/semanticSearch.html:78]().

Title: Webview Dynamic Form Generation Sequence
```mermaid
sequenceDiagram
    participant User
    participant WebviewController as "SemanticSearchController"
    participant DOM as "DOM (#dynamicFields)"
    
    User->>WebviewController: Select provider from dropdown
    WebviewController->>WebviewController: handleProviderChange()
    
    loop For each field in providerInfo
        WebviewController->>WebviewController: createFormField(field, providerInfo)
        WebviewController->>DOM: Append field container
    end
```

**Sources:** [packages/vscode-extension/src/webview/scripts/semanticSearch.js:91](), [packages/vscode-extension/src/webview/scripts/semanticSearch.js:540-620]()

## Settings Persistence and Communication

Persistence is handled by the `ConfigManager` using `vscode.workspace.getConfiguration`. Communication between the webview and extension host uses `postMessage` [packages/vscode-extension/src/webview/scripts/semanticSearch.js:7](), [packages/vscode-extension/src/webview/scripts/semanticSearch.js:114-119]().

### Message Protocol

The `SemanticSearchController` handles messages from the extension host via a message event listener [packages/vscode-extension/src/webview/scripts/semanticSearch.js:101](). Key commands include:

- **`getConfig`**: Webview requests settings; extension host reads via `ConfigManager` and sends configuration back [packages/vscode-extension/src/webview/scripts/semanticSearch.js:168-171]().
- **`saveConfig`**: Webview sends form data via `handleFormSubmit`; extension host persists settings [packages/vscode-extension/src/webview/scripts/semanticSearch.js:98]().
- **`checkIndex`**: Webview requests the current indexing status to update UI buttons [packages/vscode-extension/src/webview/scripts/semanticSearch.js:136-140]().

**Sources:** [packages/vscode-extension/src/webview/scripts/semanticSearch.js:101-171](), [packages/vscode-extension/src/webview/scripts/semanticSearch.js:46-49]()

## Webpack Build Pipeline

The VS Code extension uses Webpack to bundle dependencies. Because the extension runs in a Node.js context but needs to handle WebAssembly and avoid native binary issues, the build pipeline includes specific stubs and exclusions.

### Build Configuration Key Points

- **Target**: `node` [packages/vscode-extension/webpack.config.js:6]().
- **Externals**: `vscode` is excluded as it is provided by the extension host [packages/vscode-extension/webpack.config.js:24]().
- **Stubs**: Native modules like `@zilliz/milvus2-sdk-node` and native `tree-sitter` are replaced with stubs to prevent runtime errors in the VS Code context [packages/vscode-extension/webpack.config.js:72-94]().
- **WASM Support**: `web-tree-sitter.wasm` and language parsers are copied to the `dist` directory for runtime loading [packages/vscode-extension/webpack.config.js:97-112](), [packages/vscode-extension/copy-assets.js:49-66]().
- **Path Aliasing**: Core packages are resolved directly to their source or distribution files [packages/vscode-extension/webpack.config.js:33-38]().

**Sources:** [packages/vscode-extension/webpack.config.js:1-114](), [packages/vscode-extension/copy-assets.js:1-68]()

---

# Page: Chrome Extension

# Chrome Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [packages/chrome-extension/package.json](packages/chrome-extension/package.json)
- [packages/chrome-extension/src/background.ts](packages/chrome-extension/src/background.ts)
- [packages/chrome-extension/src/config/milvusConfig.ts](packages/chrome-extension/src/config/milvusConfig.ts)
- [packages/chrome-extension/src/content.ts](packages/chrome-extension/src/content.ts)
- [packages/chrome-extension/src/manifest.json](packages/chrome-extension/src/manifest.json)
- [packages/chrome-extension/src/milvus/chromeMilvusAdapter.ts](packages/chrome-extension/src/milvus/chromeMilvusAdapter.ts)
- [packages/chrome-extension/src/options.html](packages/chrome-extension/src/options.html)
- [packages/chrome-extension/src/options.ts](packages/chrome-extension/src/options.ts)
- [packages/chrome-extension/src/storage/indexedRepoManager.ts](packages/chrome-extension/src/storage/indexedRepoManager.ts)
- [packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts](packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts)
- [packages/chrome-extension/src/styles.css](packages/chrome-extension/src/styles.css)
- [packages/chrome-extension/tsconfig.json](packages/chrome-extension/tsconfig.json)
- [packages/chrome-extension/webpack.config.js](packages/chrome-extension/webpack.config.js)

</details>



The Chrome Extension package provides web-based code indexing capabilities within the Chrome browser environment. It enables users to index and search GitHub repositories directly from the browser, using semantic search technology powered by Milvus and embedding providers like OpenAI.

**Scope**: This document covers the Chrome extension implementation, browser compatibility layer, build system, and architectural constraints. It specifically details the transition from Node.js-specific dependencies to a browser-compatible REST-based architecture.

## Architecture Overview

The Chrome extension acts as a specialized frontend that interacts with the core indexing logic while navigating browser sandbox constraints. Unlike the MCP server, it utilizes a dedicated RESTful adapter to communicate with Milvus.

### Component Integration

Title: Chrome Extension Architecture and Service Integration
```mermaid
graph TB
    subgraph "Browser_Extension_Context"
        UI["content.ts<br/>(Content Script)"]
        BG["background.ts<br/>(Service Worker)"]
        Options["options.ts<br/>(Options Page)"]
        
        subgraph "Logic_Layer"
            RepoMgr["IndexedRepoManager"]
            MilvusAdapt["ChromeMilvusAdapter"]
            EmbedModel["EmbeddingModel<br/>(REST)"]
            ConfigMgr["MilvusConfigManager"]
        end
        
        subgraph "Polyfill_Layer"
            NodePolyfills["Node.js Shims<br/>crypto-browserify<br/>buffer<br/>stream-browserify<br/>path-browserify"]
        end
    end
    
    subgraph "External_Services"
        GitHub["GitHub API<br/>(REST)"]
        OpenAI["OpenAI Embeddings<br/>(REST)"]
        Milvus["Milvus/Zilliz Cloud<br/>(RESTful V2 API)"]
    end
    
    UI <--> BG
    Options --> BG
    BG --> RepoMgr
    BG --> MilvusAdapt
    BG --> EmbedModel
    BG --> ConfigMgr
    
    MilvusAdapt --> NodePolyfills
    MilvusAdapt --> Milvus
    EmbedModel --> OpenAI
    RepoMgr --> GitHub
```

Sources: [packages/chrome-extension/package.json:1-57](), [packages/chrome-extension/src/content.ts:30-32](), [packages/chrome-extension/src/config/milvusConfig.ts:19-23](), [packages/chrome-extension/src/background.ts:4-6]()

The extension architecture is fundamentally restricted: it **cannot use the gRPC-based Milvus client** because browsers do not support the underlying HTTP/2 framing required by gRPC. Instead, it implements a `MilvusRestfulVectorDatabase` [packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts:39-44]() that communicates over standard HTTPS using `fetch` [packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts:85-91]().

### Key Architectural Constraints

| Constraint | Implication | Solution |
|------------|-------------|----------|
| **No gRPC Support** | Cannot use standard `@zilliz/milvus2-sdk-node` | Custom `MilvusRestfulVectorDatabase` using `fetch` [packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts:85-93]() |
| **No Native Node.js** | Chrome extensions run in V8 without `fs`, `net`, or `tls` | Extensive Webpack fallbacks and stubs in `resolve.fallback` [packages/chrome-extension/webpack.config.js:38-60]() |
| **Service Worker** | Background scripts are ephemeral in Manifest V3 | State persistence via `chrome.storage.sync` [packages/chrome-extension/src/options.ts:41-47]() and `chrome.storage.local` [packages/chrome-extension/src/storage/indexedRepoManager.ts:28-32]() |
| **CORS/CSP** | Strict network and execution policies | Manifest defines `host_permissions` for GitHub and embedding provider APIs [packages/chrome-extension/src/manifest.json:22-27]() |

Sources: [packages/chrome-extension/package.json:18-20](), [packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts:1-12](), [packages/chrome-extension/webpack.config.js:38-60]()

## Browser Compatibility Layer

### Dependency Overrides and Stubs

The extension explicitly disables the gRPC SDK to prevent bundling incompatible native modules that would crash the browser environment:

```json
"overrides": {
    "@zilliz/milvus2-sdk-node": false
}
```

Sources: [packages/chrome-extension/package.json:18-20]()

To maintain type safety and core logic compatibility, the extension uses a `milvus-vectordb-stub.ts` which provides the `MilvusRestfulVectorDatabase` class. This class replicates the core database interface using the Milvus V2 REST API [packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts:52-54]().

### Polyfill Strategy

The extension relies on a suite of browser-compatible versions of Node.js modules provided via Webpack:
- `crypto-browserify` for cryptographic operations [packages/chrome-extension/webpack.config.js:39]().
- `stream-browserify` and `buffer` for handling binary data [packages/chrome-extension/webpack.config.js:40-41]().
- `path-browserify` for file path manipulation [packages/chrome-extension/webpack.config.js:42]().
- `vm-browserify` stubbed out or replaced via `NormalModuleReplacementPlugin` [packages/chrome-extension/webpack.config.js:82-85]().

Sources: [packages/chrome-extension/webpack.config.js:38-64](), [packages/chrome-extension/package.json:21-43]()

## Extension Components

### Content Script (`content.ts`)
The content script is responsible for UI injection into GitHub repository pages. It detects if the user is on a repository home page using regex against `window.location.pathname` [packages/chrome-extension/src/content.ts:3-11](). It injects a "Code Search" box into the GitHub sidebar (`.Layout-sidebar`) or navigation bar (`nav.UnderlineNav`) [packages/chrome-extension/src/content.ts:23-25]().

### Storage and Configuration
- **`IndexedRepoManager`**: Manages the list of indexed repositories in `chrome.storage.local`. It handles adding, removing, and retrieving repository metadata.
- **`MilvusConfigManager`**: Retrieves and saves Milvus and OpenAI configuration from `chrome.storage.sync` [packages/chrome-extension/src/config/milvusConfig.ts:23-31]().

### Options Page (`options.ts`)
Provides the configuration interface for:
- GitHub Personal Access Tokens [packages/chrome-extension/src/options.ts:16]().
- OpenAI API Keys [packages/chrome-extension/src/options.ts:17]().
- Milvus Server Address and Credentials [packages/chrome-extension/src/options.ts:20-22]().
- Connection testing functionality [packages/chrome-extension/src/options.ts:124-148]().

Sources: [packages/chrome-extension/src/content.ts:1-94](), [packages/chrome-extension/src/options.ts:15-81](), [packages/chrome-extension/src/config/milvusConfig.ts:19-54]()

## Data Flow: Indexing and Search

The following diagram illustrates the flow from a user action on a GitHub page to the storage of vectors in Milvus.

Title: Code Indexing Data Flow
```mermaid
sequenceDiagram
    participant UI as "content.ts (GitHub UI)"
    participant BG as "background.ts (Worker)"
    participant GH as "GitHub API"
    participant OA as "OpenAI API"
    participant MV as "Milvus REST API"

    UI->>BG: "Action: index_repo"
    BG->>GH: "Fetch Repository Tree"
    GH-->>BG: "File List"
    BG->>BG: "splitCode (Chunking Content)"
    BG->>OA: "POST /v1/embeddings"
    OA-->>BG: "Vector Arrays"
    BG->>MV: "POST /v2/vectordb/collections/create"
    BG->>MV: "POST /v2/vectordb/entities/insert"
    MV-->>BG: "Success"
    BG-->>UI: "Status: Indexing Complete"
```

Sources: [packages/chrome-extension/src/background.ts:46-68](), [packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts:114-190](), [packages/chrome-extension/src/background.ts:164-184]()

### Vector Search Execution
When a user submits a query via the injected search input [packages/chrome-extension/src/content.ts:60-63](), the background script generates an embedding using `EmbeddingModel.embedSingle` [packages/chrome-extension/src/background.ts:70-73]() and performs a search via `MilvusVectorDB.searchSimilar` [packages/chrome-extension/src/background.ts:120-139]().

## REST API Implementation

The `MilvusRestfulVectorDatabase` class in `milvus-vectordb-stub.ts` is the heart of the extension's data persistence.

### Key Functions

| Function | Implementation Detail |
|----------|-----------------------|
| `makeRequest` | Uses `fetch` with `Authorization` headers (Bearer token or User:Pass) [packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts:59-82](). |
| `createCollection` | Defines a schema with fields: `id`, `vector`, `content`, `relativePath`, `startLine`, `endLine`, `fileExtension`, and `metadata` [packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts:114-173](). |
| `insert` | Maps documents to the Milvus JSON payload format for the `/entities/insert` endpoint [packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts:205-225](). |
| `search` | Performs vector search using the `COSINE` metric type via the `/entities/search` endpoint [packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts:241-260](). |

Sources: [packages/chrome-extension/src/stubs/milvus-vectordb-stub.ts:39-280]()

## Development and Build

The extension uses Webpack for bundling and TypeScript for type safety [packages/chrome-extension/package.json:7-12]().

### Build Scripts
- `pnpm build`: Production build using Webpack [packages/chrome-extension/package.json:7]().
- `pnpm dev`: Development mode with watch functionality [packages/chrome-extension/package.json:8]().
- `pnpm typecheck`: Runs `tsc` without emitting files [packages/chrome-extension/package.json:12]().

### Key Entry Points
- `src/content.ts`: Injected script for GitHub UI interaction [packages/chrome-extension/webpack.config.js:9]().
- `src/background.ts`: Service worker managing indexing logic and REST communication [packages/chrome-extension/webpack.config.js:8]().
- `src/options.ts`: Configuration page script [packages/chrome-extension/webpack.config.js:10]().

Sources: [packages/chrome-extension/package.json:6-14](), [packages/chrome-extension/webpack.config.js:5-16]()

---

# Page: Architecture Deep Dive

# Architecture Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/core/jest.config.cjs](packages/core/jest.config.cjs)
- [packages/core/src/context.ignore-patterns.test.ts](packages/core/src/context.ignore-patterns.test.ts)
- [packages/core/src/context.ts](packages/core/src/context.ts)

</details>



This document provides an in-depth examination of the internal architecture, design patterns, and data flows within the `@zilliz/claude-context-core` package. It focuses on how the core components interact to enable semantic code search, covering the orchestration layer, abstraction interfaces, and processing pipelines.

For specific component implementations, see:
- [Vector Database Layer](#3.1) — Document the VectorDatabase abstraction, Milvus gRPC and REST implementations, hybrid search, and collection management.
- [Embedding Providers](#3.2) — Explain the Embedding abstraction, supported providers (OpenAI, VoyageAI, Gemini, Ollama), dimension detection, and batch processing.
- [Code Splitting and Multi-Language Support](#3.3) — Document the code splitting strategies: AST-based parsing with tree-sitter, LangChain fallback, and supported languages.
- [File Synchronization and Change Detection](#3.4) — Explain the FileSynchronizer, Merkle tree-based change detection, incremental re-indexing, and snapshot files.
- [File Filtering System](#3.5) — Document the ignore pattern system: .gitignore, .contextignore, supported extensions, and pattern matching logic.

---

## Core Design Patterns

The architecture employs several key design patterns to achieve flexibility and maintainability:

**Strategy Pattern**: Swappable implementations for embedding providers, vector databases, and code splitters allow runtime configuration without code changes. The `Context` class accepts these as constructor parameters [packages/core/src/context.ts:126-166]().

**Dependency Injection**: The `Context` class receives pre-configured instances of `Embedding`, `VectorDatabase`, and `Splitter` rather than creating them internally, enabling testing and customization [packages/core/src/context.ts:126-140]().

**Facade Pattern**: The `Context` class presents a simplified API (`indexCodebase()`, `semanticSearch()`, `clearIndex()`) while orchestrating complex multi-step operations internally [packages/core/src/context.ts:249-516]().

**Template Method**: Both indexing and search operations follow well-defined pipelines with distinct phases, visible in methods like `indexCodebase()` and `semanticSearch()` [packages/core/src/context.ts:249-516]().

**Sources**: [packages/core/src/context.ts:126-166]()

---

## The Context Class: Central Orchestrator

### Class Structure and Responsibilities

The `Context` class in [packages/core/src/context.ts:113-175]() serves as the main entry point and orchestrator for all indexing and search operations. It manages four primary responsibilities:

| Responsibility | Implementation | Configuration |
|---------------|----------------|---------------|
| **Code Splitting** | `Splitter` interface | `codeSplitter` property, defaults to `AstCodeSplitter(2500, 300)` [packages/core/src/context.ts:139]() |
| **Embedding Generation** | `Embedding` interface | `embedding` property, defaults to `OpenAIEmbedding` [packages/core/src/context.ts:128-132]() |
| **Vector Storage** | `VectorDatabase` interface | `vectorDatabase` property (required, no default) [packages/core/src/context.ts:134-137]() |
| **Change Tracking** | `FileSynchronizer` instances | `synchronizers` Map, created per collection [packages/core/src/context.ts:124]() |

```mermaid
graph TB
    subgraph "ContextClass[Context Class (context.ts)]"
        Context["Context<br/>━━━━━━━━━━<br/>Main orchestrator"]
        
        subgraph "CoreDependencies[Core Dependencies]"
            Embedding["embedding: Embedding<br/>━━━━━━━━━━<br/>Text → Vector"]
            VectorDB["vectorDatabase: VectorDatabase<br/>━━━━━━━━━━<br/>Storage & Search"]
            Splitter["codeSplitter: Splitter<br/>━━━━━━━━━━<br/>File → Chunks"]
        end
        
        subgraph "ConfigurationState[Configuration State]"
            SupportedExt["supportedExtensions: string[]<br/>━━━━━━━━━━<br/>DEFAULT_SUPPORTED_EXTENSIONS<br/>+ customExtensions"]
            IgnorePatterns["ignorePatterns: string[]<br/>━━━━━━━━━━<br/>DEFAULT_IGNORE_PATTERNS<br/>+ loaded from .gitignore, etc."]
            Synchronizers["synchronizers: Map<string, FileSynchronizer><br/>━━━━━━━━━━<br/>Per-collection change tracking"]
        end
    end
    
    Context --> Embedding
    Context --> VectorDB
    Context --> Splitter
    Context --> SupportedExt
    Context --> IgnorePatterns
    Context --> Synchronizers
    
    subgraph "KeyPublicMethods[Key Public Methods]"
        IndexCodebase["indexCodebase(codebasePath, progressCallback, forceReindex)<br/>━━━━━━━━━━<br/>Main indexing workflow"]
        SemanticSearch["semanticSearch(codebasePath, query, topK, threshold)<br/>━━━━━━━━━━<br/>Search with hybrid/dense mode"]
        ReindexByChange["reindexByChange(codebasePath, progressCallback)<br/>━━━━━━━━━━<br/>Incremental update workflow"]
        ClearIndex["clearIndex(codebasePath, progressCallback)<br/>━━━━━━━━━━<br/>Drop collection + snapshot"]
    end
    
    Context --> IndexCodebase
    Context --> SemanticSearch
    Context --> ReindexByChange
    Context --> ClearIndex
```

**Diagram: Context Class Component Structure**

**Sources**: [packages/core/src/context.ts:113-175](), [packages/core/src/context.ts:38-100]()

### Collection Naming Strategy

The `getCollectionName()` method [packages/core/src/context.ts:234-240]() generates unique collection identifiers based on the codebase path and the search mode.

```
Collection Name Format:
  {prefix}_MD5(codebasePath)[0:8]

Where prefix = 
  - "hybrid_code_chunks" if HYBRID_MODE=true (default)
  - "code_chunks" if HYBRID_MODE=false
```

This ensures isolation between codebases and determinism in mapping paths to storage locations [packages/core/src/context.ts:223-229]().

**Sources**: [packages/core/src/context.ts:234-240](), [packages/core/src/context.ts:223-229]()

---

## Component Abstraction Interfaces

The core defines three key abstraction interfaces that enable pluggable implementations:

```mermaid
graph LR
    subgraph "SplitterInterface[Splitter Interface (splitter/index.ts)]"
        SplitterIface["«interface» Splitter<br/>━━━━━━━━━━<br/>split(content, language, filePath): CodeChunk[]"]
        
        AstImpl["AstCodeSplitter<br/>━━━━━━━━━━<br/>tree-sitter AST parsing<br/>9 languages"]
        LangChainImpl["LangChainCodeSplitter<br/>━━━━━━━━━━<br/>RecursiveCharacterTextSplitter<br/>Language-agnostic fallback"]
    end
    
    subgraph "EmbeddingInterface[Embedding Interface (embedding/index.ts)]"
        EmbedIface["«interface» Embedding<br/>━━━━━━━━━━<br/>embed(text): EmbeddingVector<br/>embedBatch(texts[]): EmbeddingVector[]<br/>detectDimension(): number"]
        
        OpenAIImpl["OpenAIEmbedding<br/>━━━━━━━━━━<br/>text-embedding-3-*"]
        VoyageImpl["VoyageAIEmbedding<br/>━━━━━━━━━━<br/>voyage-*"]
        GeminiImpl["GeminiEmbedding<br/>━━━━━━━━━━<br/>Matryoshka support"]
        OllamaImpl["OllamaEmbedding<br/>━━━━━━━━━━<br/>Local inference"]
    end
    
    subgraph "VectorDatabaseInterface[VectorDatabase Interface (vectordb/index.ts)]"
        VectorDBIface["«interface» VectorDatabase<br/>━━━━━━━━━━<br/>createCollection(name, dimension)<br/>createHybridCollection(name, dimension)<br/>insert(collection, documents[])<br/>insertHybrid(collection, documents[])<br/>search(collection, vector, options)<br/>hybridSearch(collection, requests[], options)"]
        
        MilvusGRPCImpl["MilvusVectorDatabase<br/>━━━━━━━━━━<br/>@zilliz/milvus2-sdk-node<br/>gRPC protocol"]
        MilvusRESTImpl["MilvusRESTVectorDatabase<br/>━━━━━━━━━━<br/>HTTP REST API<br/>Browser-compatible"]
    end
    
    SplitterIface -.implements.-> AstImpl
    SplitterIface -.implements.-> LangChainImpl
    
    EmbedIface -.implements.-> OpenAIImpl
    EmbedIface -.implements.-> VoyageImpl
    EmbedIface -.implements.-> GeminiImpl
    EmbedIface -.implements.-> OllamaImpl
    
    VectorDBIface -.implements.-> MilvusGRPCImpl
    VectorDBIface -.implements.-> MilvusRESTImpl
```

**Diagram: Strategy Pattern Implementation for Core Components**

Each interface defines a contract that implementations must satisfy to allow the `Context` orchestrator to remain agnostic of specific providers [packages/core/src/context.ts:1-24]().

**Sources**: [packages/core/src/context.ts:1-24]()

---

## Indexing Pipeline: End-to-End Data Flow

The `indexCodebase()` method orchestrates a multi-phase pipeline that transforms source code into searchable vectors:

```mermaid
flowchart TD
    Start["indexCodebase(codebasePath, progressCallback, forceReindex)"] --> LoadIgnore["loadIgnorePatterns(codebasePath)<br/>━━━━━━━━━━<br/>Read .gitignore, .contextignore, etc.<br/>Merge with DEFAULT_IGNORE_PATTERNS"]
    
    LoadIgnore --> PrepareCollection["prepareCollection(codebasePath, forceReindex)<br/>━━━━━━━━━━<br/>1. getCollectionName() → collection name<br/>2. Check hasCollection()<br/>3. If forceReindex: dropCollection()<br/>4. detectDimension() from embedding provider<br/>5. createCollection() or createHybridCollection()"]
    
    PrepareCollection --> ScanFiles["getCodeFiles(codebasePath)<br/>━━━━━━━━━━<br/>Recursive directory traversal<br/>Filter by supportedExtensions<br/>Skip matchesIgnorePattern() paths"]
    
    ScanFiles --> ProcessFiles["processFileList(codeFiles, codebasePath, onFileProcessed)<br/>━━━━━━━━━━<br/>For each file:"]
    
    ProcessFiles --> ReadFile["fs.promises.readFile(filePath, 'utf-8')"]
    
    ReadFile --> Split["codeSplitter.split(content, language, filePath)<br/>━━━━━━━━━━<br/>Returns CodeChunk[] with metadata:<br/>- content: string<br/>- metadata: {filePath, startLine, endLine, language}"]
    
    Split --> Buffer["Accumulate to chunkBuffer<br/>━━━━━━━━━━<br/>Batch size: EMBEDDING_BATCH_SIZE (default 100)<br/>Limit: 450,000 chunks per codebase"]
    
    Buffer --> BatchCheck{chunkBuffer.length >= EMBEDDING_BATCH_SIZE?}
    
    BatchCheck -->|Yes| ProcessBatch["processChunkBuffer(chunkBuffer)<br/>━━━━━━━━━━<br/>1. Extract chunk contents<br/>2. embedding.embedBatch(contents)<br/>3. Create VectorDocument[] with:<br/>   - id: generateId(path, lines, content)<br/>   - vector: embedding<br/>   - content, relativePath, startLine, endLine<br/>   - metadata: {language, codebasePath}<br/>4. vectorDatabase.insert() or insertHybrid()"]
    
    ProcessBatch --> Buffer
    
    BatchCheck -->|No| NextFile{More files?}
    
    NextFile -->|Yes| ProcessFiles
    
    NextFile -->|No| FinalBatch["Process remaining chunks in buffer<br/>━━━━━━━━━━<br/>Same processChunkBuffer() logic"]
    
    FinalBatch --> Complete["Return:<br/>{indexedFiles, totalChunks, status}"]
```

**Diagram: Indexing Pipeline Data Flow**

### Key Implementation Details

**Batch Processing Strategy**: Chunks accumulate in `chunkBuffer` until reaching `EMBEDDING_BATCH_SIZE` (default: 100) to optimize API calls [packages/core/src/context.ts:698-806]().

**ID Generation**: IDs are generated deterministically based on file path, lines, and content hash to prevent duplicate entries [packages/core/src/context.ts:919-923]().

**Hybrid Mode Detection**: Reads `HYBRID_MODE` environment variable (defaults to `true`) to decide between dense-only or hybrid (dense + sparse) storage [packages/core/src/context.ts:223-229]().

**Sources**: [packages/core/src/context.ts:249-313](), [packages/core/src/context.ts:698-806](), [packages/core/src/context.ts:811-879]()

---

## Search Pipeline: Query Processing

The `semanticSearch()` method implements different strategies based on whether hybrid mode is enabled [packages/core/src/context.ts:409-516]():

1. **Hybrid Search Path**: Executes dual searches (dense semantic + sparse BM25) and merges results using Reciprocal Rank Fusion (RRF) [packages/core/src/context.ts:424-490]().
2. **Dense Search Path**: Executes a standard cosine similarity search against the dense vector index [packages/core/src/context.ts:492-514]().

For details, see [Vector Database Layer](#3.1).

**Sources**: [packages/core/src/context.ts:409-516]()

---

## Incremental Re-indexing Workflow

The `reindexByChange()` method enables efficient updates without full re-indexing by leveraging the `FileSynchronizer` [packages/core/src/context.ts:315-382]().

```mermaid
flowchart TD
    Start["reindexByChange(codebasePath, progressCallback)"] --> GetSync{synchronizers.has(collectionName)?}
    
    GetSync -->|No| CreateSync["1. loadIgnorePatterns(codebasePath)<br/>2. Create new FileSynchronizer(codebasePath, ignorePatterns)<br/>3. synchronizer.initialize()<br/>4. synchronizers.set(collectionName, synchronizer)"]
    
    GetSync -->|Yes| UseSync["Use existing synchronizer"]
    
    CreateSync --> CheckChanges
    UseSync --> CheckChanges["synchronizer.checkForChanges()<br/>━━━━━━━━━━<br/>Returns {added: string[], removed: string[], modified: string[]}"]
    
    CheckChanges --> HasChanges{totalChunks > 0?}
    
    HasChanges -->|No| NoChange["Return {added: 0, removed: 0, modified: 0}"]
    
    HasChanges -->|Yes| DeleteRemoved["For each removed file:<br/>━━━━━━━━━━<br/>deleteFileChunks(collectionName, relativePath)<br/>  1. vectorDatabase.query(<br/>       collectionName,<br/>       'relativePath == &quot;escapedPath&quot;',<br/>       ['id']<br/>     )<br/>  2. vectorDatabase.delete(collectionName, ids)"]
    
    DeleteRemoved --> DeleteModified["For each modified file:<br/>━━━━━━━━━━<br/>deleteFileChunks(collectionName, relativePath)<br/>(Same deletion logic)"]
    
    DeleteModified --> ReindexNew["processFileList([...added, ...modified], codebasePath)<br/>━━━━━━━━━━<br/>Same indexing pipeline as full index"]
    
    ReindexNew --> UpdateSync["FileSynchronizer automatically updates snapshot"]
    
    UpdateSync --> ReturnStats["Return {added: added.length, removed: removed.length, modified: modified.length}"]
```

**Diagram: Incremental Re-indexing Using FileSynchronizer**

For details, see [File Synchronization and Change Detection](#3.4).

**Sources**: [packages/core/src/context.ts:315-382](), [packages/core/src/context.ts:384-400]()

---

## Configuration and Environment Management

The `Context` class supports multi-level configuration with a specific precedence hierarchy, merging default patterns with user-defined rules from environment variables and local ignore files [packages/core/src/context.ts:127-151]().

The `getEffectiveSupportedExtensions` and `getEffectiveIgnorePatterns` methods ensure that request-specific overrides do not leak into the persistent `Context` state [packages/core/src/context.ignore-patterns.test.ts:98-134]().

For details, see [File Filtering System](#3.5).

**Sources**: [packages/core/src/context.ts:38-100](), [packages/core/src/context.ts:113-175](), [packages/core/src/context.ignore-patterns.test.ts:98-134]()

---

## Performance Optimizations

The architecture incorporates several performance optimizations:

- **Batch Embedding Processing**: Reduces network overhead by grouping chunks (default 100) into single API requests [packages/core/src/context.ts:704-746]().
- **Lazy Synchronizer Initialization**: Merkle trees are only computed for active codebases on-demand [packages/core/src/context.ts:322-330]().
- **Progressive File Scanning**: Processes files one-at-a-time to maintain a low memory profile even for large repositories [packages/core/src/context.ts:713-787]().
- **Chunk Limit Protection**: Hard cap of 450,000 chunks per codebase to prevent resource exhaustion [packages/core/src/context.ts:748-786]().

**Sources**: [packages/core/src/context.ts:698-806]()

---

# Page: Vector Database Layer

# Vector Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic-usage/index.ts](examples/basic-usage/index.ts)
- [packages/core/src/splitter/langchain-splitter.ts](packages/core/src/splitter/langchain-splitter.ts)
- [packages/core/src/utils/env-manager.ts](packages/core/src/utils/env-manager.ts)
- [packages/core/src/vectordb/index.ts](packages/core/src/vectordb/index.ts)
- [packages/core/src/vectordb/milvus-restful-vectordb.ts](packages/core/src/vectordb/milvus-restful-vectordb.ts)
- [packages/core/src/vectordb/milvus-vectordb.ts](packages/core/src/vectordb/milvus-vectordb.ts)
- [packages/core/src/vectordb/types.ts](packages/core/src/vectordb/types.ts)
- [packages/core/src/vectordb/zilliz-utils.ts](packages/core/src/vectordb/zilliz-utils.ts)

</details>



The Vector Database Layer provides a unified abstraction for storing, indexing, and searching code embeddings in the Claude Context system. This layer handles vector operations, collection management, and both traditional vector search and hybrid search capabilities that combine semantic similarity with BM25 text matching.

This document covers the database abstraction interface, concrete implementations for Milvus, and configuration management. For information about embedding generation, see [Embedding Providers](3.2). For details about the indexing pipeline that uses this layer, see [Core Indexing Engine](2.1).

## Architecture Overview

The vector database layer follows a plugin architecture with a common interface and multiple implementations optimized for different deployment environments.

**Vector Database Layer Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        Context["Context Class<br/>Core Orchestrator"]
        Indexer["Indexer<br/>Batch Processing"]
        SyncManager["SyncManager<br/>Change Detection"]
    end
    
    subgraph "Vector Database Abstraction"
        VectorDatabase["VectorDatabase Interface<br/>packages/core/src/vectordb/types.ts"]
    end
    
    subgraph "Milvus Implementations"
        MilvusVectorDatabase["MilvusVectorDatabase<br/>gRPC Client<br/>packages/core/src/vectordb/milvus-vectordb.ts"]
        MilvusRestfulVectorDatabase["MilvusRestfulVectorDatabase<br/>REST API Client<br/>packages/core/src/vectordb/milvus-restful-vectordb.ts"]
    end
    
    subgraph "Supporting Components"
        ClusterManager["ClusterManager<br/>Zilliz Cloud Utils<br/>packages/core/src/vectordb/zilliz-utils.ts"]
        Types["Types & Interfaces<br/>packages/core/src/vectordb/types.ts"]
    end
    
    subgraph "External Services"
        MilvusGRPC["Milvus gRPC<br/>Self-hosted/Docker"]
        ZillizCloud["Zilliz Cloud<br/>Managed Service"]
        MilvusREST["Milvus REST API<br/>HTTP/HTTPS"]
    end
    
    Context --> VectorDatabase
    Indexer --> VectorDatabase
    SyncManager --> VectorDatabase
    
    VectorDatabase --> MilvusVectorDatabase
    VectorDatabase --> MilvusRestfulVectorDatabase
    
    MilvusVectorDatabase --> MilvusGRPC
    MilvusVectorDatabase --> ZillizCloud
    MilvusRestfulVectorDatabase --> MilvusREST
    MilvusRestfulVectorDatabase --> ZillizCloud
    
    MilvusVectorDatabase --> ClusterManager
    MilvusRestfulVectorDatabase --> ClusterManager
```

Sources: [packages/core/src/vectordb/types.ts:49-148](), [packages/core/src/vectordb/milvus-vectordb.ts:23-33](), [packages/core/src/vectordb/milvus-restful-vectordb.ts:60-70]()

## VectorDatabase Interface

The `VectorDatabase` interface defines the contract for all vector database implementations, providing both traditional vector search and hybrid search capabilities.

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `createCollection` | Create standard vector collection | `Promise<void>` |
| `createHybridCollection` | Create collection with BM25 support | `Promise<void>` |
| `hasCollection` | Check collection existence | `Promise<boolean>` |
| `listCollections` | List all collections | `Promise<string[]>` |
| `insert` | Insert vector documents | `Promise<void>` |
| `insertHybrid` | Insert documents for hybrid search | `Promise<void>` |
| `search` | Standard vector similarity search | `Promise<VectorSearchResult[]>` |
| `hybridSearch` | Combined vector + BM25 search | `Promise<HybridSearchResult[]>` |
| `delete` | Delete documents by IDs | `Promise<void>` |
| `query` | Query with filter expressions | `Promise<Record<string, any>[]>` |
| `checkCollectionLimit` | Validate collection limits | `Promise<boolean>` |
| `getCollectionRowCount` | Get number of entities in collection | `Promise<number>` |

**Core Data Structures**

```mermaid
classDiagram
    class VectorDocument {
        +string id
        +number[] vector
        +string content
        +string relativePath
        +number startLine
        +number endLine
        +string fileExtension
        +Record metadata
    }
    
    class SearchOptions {
        +number topK
        +Record filter
        +number threshold
        +string filterExpr
    }
    
    class HybridSearchRequest {
        +number[]|string data
        +string anns_field
        +Record param
        +number limit
    }
    
    class VectorSearchResult {
        +VectorDocument document
        +number score
    }
    
    VectorSearchResult --> VectorDocument
    HybridSearchRequest --> VectorDocument
```

Sources: [packages/core/src/vectordb/types.ts:2-47](), [packages/core/src/vectordb/types.ts:49-148]()

## Milvus gRPC Implementation

The `MilvusVectorDatabase` class provides the primary implementation using the Milvus gRPC client, offering high performance and full feature support for hybrid search and BM25 indexing.

### Connection Management

The gRPC implementation includes asynchronous initialization and address resolution logic:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MilvusVDB as "MilvusVectorDatabase"
    participant ClusterMgr as "ClusterManager"
    participant MilvusClient as "MilvusClient"
    
    App->>MilvusVDB: new MilvusVectorDatabase(config)
    MilvusVDB->>MilvusVDB: initializationPromise = initialize()
    Note over MilvusVDB: Async initialization starts
    
    MilvusVDB->>MilvusVDB: resolveAddress()
    alt config.address exists
        MilvusVDB->>MilvusVDB: Use provided address
    else config.token exists
        MilvusVDB->>ClusterMgr: getAddressFromToken(token)
        ClusterMgr-->>MilvusVDB: Resolved address
    end
    
    MilvusVDB->>MilvusClient: new MilvusClient(config)
    MilvusClient-->>MilvusVDB: Client instance
    
    App->>MilvusVDB: createCollection()
    MilvusVDB->>MilvusVDB: ensureInitialized()
    Note over MilvusVDB: Waits for initialization promise
```

Sources: [packages/core/src/vectordb/milvus-vectordb.ts:28-38](), [packages/core/src/vectordb/milvus-vectordb.ts:56-69](), [packages/core/src/vectordb/milvus-vectordb.ts:74-79]()

### Collection Schema and Index Management

The gRPC implementation supports both standard and hybrid collections with automatic index creation and loading.

**Standard Collection Schema** (created by `createCollection`):

| Field | Type | Purpose |
|-------|------|---------|
| `id` | VarChar(512) | Primary key for document chunks |
| `vector` | FloatVector | Dense embedding vector |
| `content` | VarChar(65535) | Code content text |
| `relativePath` | VarChar(1024) | File path relative to codebase root |
| `startLine` | Int64 | Start line number in source file |
| `endLine` | Int64 | End line number in source file |
| `fileExtension` | VarChar(32) | File extension for filtering |
| `metadata` | VarChar(65535) | JSON metadata string |

**Hybrid Collection Schema** (created by `createHybridCollection`):

The hybrid schema adds BM25 support for text-based search alongside vector similarity:

| Field | Type | Purpose |
|-------|------|---------|
| All standard fields | (same as above) | Standard document metadata |
| `sparse_vector` | SparseFloatVector | BM25-generated sparse embeddings |

**BM25 Function Configuration**:
- Function name: `content_bm25_emb`
- Input field: `content` (analyzes code text)
- Output field: `sparse_vector` (automatically populated)
- Dual indexing: COSINE metric for `vector`, BM25 metric for `sparse_vector`

Sources: [packages/core/src/vectordb/milvus-vectordb.ts:215-304](), [packages/core/src/vectordb/milvus-vectordb.ts:462-586]()

### Index Readiness and Loading

The gRPC implementation includes robust initialization patterns with specialized methods for managing Milvus collection states:

**Key Methods**:
- `ensureInitialized()` - Waits for async client initialization [packages/core/src/vectordb/milvus-vectordb.ts:74-79]().
- `ensureLoaded()` - Ensures collection is loaded in memory for operations [packages/core/src/vectordb/milvus-vectordb.ts:84-105]().
- `waitForIndexReady()` - Polls index build progress with exponential backoff up to 60 seconds [packages/core/src/vectordb/milvus-vectordb.ts:111-169]().
- `loadCollectionWithRetry()` - Retries collection loading with backoff [packages/core/src/vectordb/milvus-vectordb.ts:175-213]().

```mermaid
stateDiagram-v2
    [*] --> CreateIndex
    CreateIndex --> WaitForIndexReady
    WaitForIndexReady --> CheckProgress
    CheckProgress --> IndexReady : "indexed_rows == total_rows"
    CheckProgress --> WaitForIndexReady : "Still building"
    CheckProgress --> KnownIssueWorkaround : "index duplicates error"
    CheckProgress --> ErrorState : "Other build error"
    IndexReady --> LoadCollectionWithRetry
    KnownIssueWorkaround --> LoadCollectionWithRetry
    LoadCollectionWithRetry --> CollectionReady : "Load successful"
    LoadCollectionWithRetry --> RetryLoad : "Load failed, retry"
    RetryLoad --> LoadCollectionWithRetry
    RetryLoad --> LoadTimeout : "Max retries exceeded"
    ErrorState --> [*]
    WaitForIndexReady --> IndexTimeout : "60s timeout"
    IndexTimeout --> [*]
    LoadTimeout --> [*]
    CollectionReady --> [*]
```

The `waitForIndexReady()` method includes handling for known Milvus versioning issues where sparse vector index progress reports false errors containing `index duplicates[indexName=]` [packages/core/src/vectordb/milvus-vectordb.ts:148-152]().

Sources: [packages/core/src/vectordb/milvus-vectordb.ts:111-169](), [packages/core/src/vectordb/milvus-vectordb.ts:175-213]()

## Milvus RESTful Implementation

The `MilvusRestfulVectorDatabase` class provides a REST API-based implementation designed for constrained environments like browser extensions and VSCode extensions where gRPC dependencies are restricted.

### Environment-Specific Design

The RESTful implementation addresses specific deployment constraints:

- **VSCode Extensions**: Limited Node.js module access.
- **Chrome Extensions**: Browser security restrictions on native modules.
- **Lightweight Deployments**: Reduced dependency footprint.

```mermaid
graph LR
    subgraph "Constrained Environments"
        VSCode["VSCode Extension<br/>semanticcodesearch"]
        Chrome["Chrome Extension<br/>@zilliz/claude-context-chrome-extension"]
        Browser["Browser Applications"]
    end
    
    subgraph "RESTful Implementation"
        RestfulVDB["MilvusRestfulVectorDatabase<br/>HTTP/HTTPS Only"]
        makeRequest["makeRequest()<br/>Fetch API"]
    end
    
    subgraph "Milvus Services"
        MilvusREST["Milvus REST API<br/>v2/vectordb/*"]
        ZillizCloud["Zilliz Cloud<br/>Managed REST API"]
    end
    
    VSCode --> RestfulVDB
    Chrome --> RestfulVDB
    Browser --> RestfulVDB
    
    RestfulVDB --> makeRequest
    makeRequest --> MilvusREST
    makeRequest --> ZillizCloud
```

Sources: [packages/core/src/vectordb/milvus-restful-vectordb.ts:1-10](), [packages/core/src/vectordb/milvus-restful-vectordb.ts:60-70]()

### REST API Request Management

The implementation uses a centralized `makeRequest` handler with authentication and error management:

```mermaid
flowchart TD
    A["makeRequest(endpoint, method, data)"] --> B["Build URL<br/>${baseUrl}${endpoint}"]
    B --> C["Set Headers<br/>Content-Type, Accept"]
    C --> D{"Authentication?"}
    D -->|Token| E["Authorization: Bearer token"]
    D -->|Username/Password| F["Authorization: Bearer user:pass"]
    D -->|None| G["No Auth"]
    E --> H["fetch(url, options)"]
    F --> H
    G --> H
    H --> I{"HTTP Status OK?"}
    I -->|No| J["Throw HTTP Error"]
    I -->|Yes| K["Parse JSON Response"]
    K --> L{"Milvus Code 0/200?"}
    L -->|No| M["Throw Milvus API Error"]
    L -->|Yes| N["Return Result"]
```

Sources: [packages/core/src/vectordb/milvus-restful-vectordb.ts:144-186]()

## Hybrid Search Implementation

Both implementations support hybrid search that combines dense vector similarity with BM25 text matching for improved code search accuracy.

### Hybrid Search Flow

**Hybrid Search Request Processing**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant VDB as "VectorDatabase"
    participant Milvus as "Milvus Service"
    
    App->>VDB: hybridSearch(collection, searchRequests, options)
    Note over VDB: searchRequests[0] = dense vector query
    Note over VDB: searchRequests[1] = sparse/BM25 text query
    
    VDB->>VDB: ensureLoaded(collectionName)
    
    VDB->>VDB: Prepare dense search params
    Note over VDB: anns_field: "vector"<br/>data: [embedding_vector]<br/>param: {nprobe: 10}
    
    VDB->>VDB: Prepare sparse search params  
    Note over VDB: anns_field: "sparse_vector"<br/>data: "query text"<br/>param: {drop_ratio_search: 0.2}
    
    VDB->>VDB: Setup RRF reranking
    Note over VDB: strategy: "rrf"<br/>params: {k: 100}
    
    VDB->>Milvus: Execute hybrid search
    Milvus-->>VDB: Ranked results
    VDB-->>App: HybridSearchResult[]
```

Sources: [packages/core/src/vectordb/milvus-vectordb.ts:613-715](), [packages/core/src/vectordb/milvus-restful-vectordb.ts:689-788]()

### Search Request Configuration

The hybrid search combines two `HybridSearchRequest` objects with different field targets:

| Parameter | Dense Vector Search | Sparse Vector (BM25) Search |
|-----------|---------------------|---------------------------|
| `anns_field` | `"vector"` | `"sparse_vector"` |
| `data` | `[embedding_vector]` | `"query text"` |
| `metric_type` | `COSINE` | `BM25` |
| `param` | `{"nprobe": 10}` | `{"drop_ratio_search": 0.2}` |

**Reranking Configuration**:
- Strategy: Reciprocal Rank Fusion (RRF) [packages/core/src/vectordb/types.ts:35]().
- Parameter: `k=100` for result fusion weighting [packages/core/src/vectordb/milvus-vectordb.ts:654]().
- Implementation: Both gRPC and REST use identical rerank strategy [packages/core/src/vectordb/milvus-restful-vectordb.ts:742]().

Sources: [packages/core/src/vectordb/milvus-vectordb.ts:626-647](), [packages/core/src/vectordb/milvus-restful-vectordb.ts:729-734](), [packages/core/src/vectordb/types.ts:21-37]()

## Collection Limit Management

Both implementations include collection limit detection for Zilliz Cloud accounts, which have usage-based collection limits. The limit checking prevents failed indexing operations by validating quota availability upfront.

### Limit Detection Strategy

```mermaid
graph TD
    A["checkCollectionLimit()"] --> B["Create dummy test collection<br/>dummy_collection_${Date.now()}"]
    B --> C{"Creation successful?"}
    C -->|Yes| D["hasCollection() check"]
    D --> E["dropCollection() cleanup"]
    E --> F["Return true"]
    C -->|No| G["Parse error.message"]
    G --> H{"Contains 'exceeded the limit'?"}
    H -->|Yes| I["Return false"]
    H -->|No| J["Throw original error"]
```

The system uses `COLLECTION_LIMIT_MESSAGE` from `types.ts` for consistent user messaging when limits are exceeded [packages/core/src/vectordb/types.ts:154](). The `createCollectionWithLimitCheck()` wrapper in the REST implementation catches limit errors during actual collection creation [packages/core/src/vectordb/milvus-restful-vectordb.ts:37-53]().

Sources: [packages/core/src/vectordb/milvus-vectordb.ts:721-764](), [packages/core/src/vectordb/types.ts:154](), [packages/core/src/vectordb/milvus-restful-vectordb.ts:37-53]()

## Configuration and Connection Resolution

The vector database layer supports multiple configuration methods for connecting to Milvus services.

### Configuration Options

**MilvusConfig (gRPC)**:
- `address`: Direct Milvus server address (e.g., "localhost:19530").
- `token`: Zilliz Cloud API token (enables automatic address resolution).
- `username`/`password`: Basic authentication for self-hosted instances.
- `ssl`: TLS encryption flag (default: false).

**MilvusRestfulConfig (REST API)**:
- `address`: REST API endpoint (auto-prefixed with http/https).
- `token`: Bearer token for API authentication.
- `username`/`password`: Basic authentication alternative.
- `database`: Target database name (optional, for multi-tenant setups).

### Address Resolution Logic

```mermaid
flowchart TD
    A["resolveAddress()"] --> B{"config.address exists?"}
    B -->|Yes| C["Use provided address"]
    B -->|No| D{"config.token exists?"}
    D -->|Yes| E["ClusterManager.getAddressFromToken()"]
    D -->|No| F["Throw: Address required"]
    E --> G["Return resolved address"]
    C --> G
```

The `ClusterManager` utility handles Zilliz Cloud address resolution from API tokens, enabling seamless cloud service integration [packages/core/src/vectordb/zilliz-utils.ts:100-112]().

Sources: [packages/core/src/vectordb/milvus-vectordb.ts:56-69](), [packages/core/src/vectordb/milvus-restful-vectordb.ts:93-106](), [packages/core/src/vectordb/zilliz-utils.ts:100-112]()

---

# Page: Embedding Providers

# Embedding Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started/prerequisites.md](docs/getting-started/prerequisites.md)
- [docs/troubleshooting/troubleshooting-guide.md](docs/troubleshooting/troubleshooting-guide.md)
- [packages/core/src/embedding/base-embedding.ts](packages/core/src/embedding/base-embedding.ts)
- [packages/core/src/embedding/gemini-embedding.test.ts](packages/core/src/embedding/gemini-embedding.test.ts)
- [packages/core/src/embedding/gemini-embedding.ts](packages/core/src/embedding/gemini-embedding.ts)
- [packages/core/src/embedding/index.ts](packages/core/src/embedding/index.ts)
- [packages/core/src/embedding/ollama-embedding.ts](packages/core/src/embedding/ollama-embedding.ts)
- [packages/core/src/embedding/openai-embedding.ts](packages/core/src/embedding/openai-embedding.ts)
- [packages/core/src/embedding/voyageai-embedding.test.ts](packages/core/src/embedding/voyageai-embedding.test.ts)
- [packages/core/src/embedding/voyageai-embedding.ts](packages/core/src/embedding/voyageai-embedding.ts)
- [packages/mcp/src/config.ts](packages/mcp/src/config.ts)
- [packages/mcp/src/embedding.ts](packages/mcp/src/embedding.ts)
- [packages/mcp/src/utils.ts](packages/mcp/src/utils.ts)

</details>



This document covers the embedding provider implementations in the Claude Context system, including their architecture, configuration, and usage patterns. Embedding providers are responsible for converting code text into vector representations that enable semantic search capabilities.

For information about vector database storage and retrieval, see [Vector Database Layer](3.1). For details about code splitting and preprocessing, see [Code Splitting and Multi-Language Support](3.3).

## Provider Architecture Overview

The embedding provider system follows a pluggable architecture where different providers implement a common `Embedding` abstract base class [packages/core/src/embedding/base-embedding.ts:10](). This allows the system to support multiple embedding services while maintaining consistent behavior across the codebase.

### Embedding Provider Class Hierarchy

```mermaid
classDiagram
    class Embedding {
        <<abstract>>
        #maxTokens: number
        +embed(text: string) Promise~EmbeddingVector~
        +embedBatch(texts: string[]) Promise~EmbeddingVector[]~
        +getDimension() number
        +getProvider() string
        +detectDimension(testText?: string) Promise~number~
        #preprocessText(text: string) string
        #preprocessTexts(texts: string[]) string[]
    }
    
    class OpenAIEmbedding {
        -client: OpenAI
        -config: OpenAIEmbeddingConfig
        -dimension: number
        +detectDimension(testText?: string) Promise~number~
        +setModel(model: string) Promise~void~
    }
    
    class VoyageAIEmbedding {
        -client: VoyageAIClient
        -config: VoyageAIEmbeddingConfig
        -dimension: number
        -inputType: string
        +detectDimension() Promise~number~
        +setModel(model: string) void
    }

    class GeminiEmbedding {
        -client: GoogleGenAI
        -config: GeminiEmbeddingConfig
        -dimension: number
        +detectDimension() Promise~number~
        +setModel(model: string) void
    }
    
    class OllamaEmbedding {
        -client: Ollama
        -config: OllamaEmbeddingConfig
        -dimension: number
        -dimensionDetected: boolean
        +detectDimension(testText?: string) Promise~number~
        +setModel(model: string) Promise~void~
    }
    
    Embedding <|-- OpenAIEmbedding
    Embedding <|-- VoyageAIEmbedding
    Embedding <|-- GeminiEmbedding
    Embedding <|-- OllamaEmbedding
```

**Sources:** [packages/core/src/embedding/base-embedding.ts:10-76](), [packages/core/src/embedding/openai-embedding.ts:10-155](), [packages/core/src/embedding/voyageai-embedding.ts:9-133](), [packages/core/src/embedding/gemini-embedding.ts:18-201](), [packages/core/src/embedding/ollama-embedding.ts:14-228]()

### Provider-to-Code Mapping

The following diagram bridges the natural language provider selection to the specific code entities used in the system initialization.

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        OpenAI["OpenAI Service"]
        Voyage["VoyageAI Service"]
        Google["Google Gemini"]
        Local["Local Ollama"]
        OpenRouter["OpenRouter (OpenAI Compatible)"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        Factory["createEmbeddingInstance()"]
        
        OAI_Class["OpenAIEmbedding"]
        VAI_Class["VoyageAIEmbedding"]
        GEM_Class["GeminiEmbedding"]
        OLL_Class["OllamaEmbedding"]
    end

    OpenAI -->|config.embeddingProvider='OpenAI'| Factory
    Voyage -->|config.embeddingProvider='VoyageAI'| Factory
    Google -->|config.embeddingProvider='Gemini'| Factory
    Local -->|config.embeddingProvider='Ollama'| Factory
    OpenRouter -->|config.embeddingProvider='OpenRouter'| Factory

    Factory --> OAI_Class
    Factory --> VAI_Class
    Factory --> GEM_Class
    Factory --> OLL_Class
    Factory -.->|Reuses| OAI_Class
```

**Sources:** [packages/mcp/src/embedding.ts:5-80](), [packages/core/src/embedding/index.ts:1-8](), [packages/core/src/embedding/openai-embedding.ts:10-155](), [packages/core/src/embedding/voyageai-embedding.ts:9-133](), [packages/core/src/embedding/gemini-embedding.ts:18-201](), [packages/core/src/embedding/ollama-embedding.ts:14-228]()

## Supported Providers

### OpenAI Embedding Provider
The `OpenAIEmbedding` class integrates with OpenAI's `embeddings.create` endpoint [packages/core/src/embedding/openai-embedding.ts:68-72]().

*   **Default Model**: `text-embedding-3-small` (1536 dimensions) [packages/core/src/embedding/openai-embedding.ts:13-14]().
*   **Dimension Handling**: Uses known dimensions for standard models (`text-embedding-3-large`, `text-embedding-ada-002`) or performs a test API call via `detectDimension()` for custom models [packages/core/src/embedding/openai-embedding.ts:25-54]().
*   **Batching**: Sends an array of strings directly to the OpenAI client via `embedBatch` [packages/core/src/embedding/openai-embedding.ts:99-103]().
*   **OpenRouter Support**: The system supports OpenRouter by instantiating `OpenAIEmbedding` with a custom `baseURL` of `https://openrouter.ai/api/v1` [packages/mcp/src/embedding.ts:57-61]().

### VoyageAI Embedding Provider
The `VoyageAIEmbedding` class is optimized for code retrieval using VoyageAI models.

*   **Recommended Model**: `voyage-code-3` [packages/core/src/embedding/voyageai-embedding.ts:172-176]().
*   **Context Length**: Supports large context windows up to 32,000 tokens [packages/core/src/embedding/voyageai-embedding.ts:174]().
*   **Input Types**: Supports Voyage-specific `inputType` (either `document` or `query`) to optimize retrieval performance [packages/core/src/embedding/voyageai-embedding.ts:119-121]().

### Gemini Embedding Provider
The `GeminiEmbedding` class utilizes Google's Generative AI platform via the `@google/genai` SDK [packages/core/src/embedding/gemini-embedding.ts:1]().

*   **Default Model**: `gemini-embedding-001` [packages/core/src/embedding/gemini-embedding.ts:37]().
*   **Matryoshka Support**: Supports `outputDimensionality` to request truncated embeddings (e.g., 3072, 1536, 768, 256) [packages/core/src/embedding/gemini-embedding.ts:175]().
*   **Implementation**: Uses `client.models.embedContent` for both single and batch requests [packages/core/src/embedding/gemini-embedding.ts:84-90]().

### Ollama Embedding Provider
The `OllamaEmbedding` class enables fully local embedding generation.

*   **Default Dimension**: 768 (often used by local models) [packages/core/src/embedding/ollama-embedding.ts:17]().
*   **Dimension Detection**: Since local models vary, it performs a runtime check on the first `embed()` call via `detectDimension()` to determine the vector size [packages/core/src/embedding/ollama-embedding.ts:62-66]().
*   **Context Window**: Automatically adjusts `maxTokens` based on the model name (e.g., 8192 for `nomic-embed-text` or `snowflake-arctic-embed`) [packages/core/src/embedding/ollama-embedding.ts:48-51]().
*   **Configuration**: Allows setting `keepAlive` and custom `options` (like temperature or num_ctx) passed to the Ollama service [packages/core/src/embedding/ollama-embedding.ts:4-12]().

## Core Functionality

### Dimension Detection and Batching
The system handles vector dimensions and batching to ensure compatibility with the vector database.

| Feature | Implementation Logic |
| :--- | :--- |
| **Dimension Detection** | Handled via `detectDimension()`. Providers like OpenAI use lookups [packages/core/src/embedding/openai-embedding.ts:30](), while Ollama performs a runtime test [packages/core/src/embedding/ollama-embedding.ts:198](). |
| **Batch Processing** | `embedBatch(texts: string[])` is implemented by all providers to reduce API round-trips [packages/core/src/embedding/base-embedding.ts:63](). |
| **Preprocessing** | The base class `preprocessText` ensures strings are not empty and truncates content based on `maxTokens` (approx. 4 characters per token) [packages/core/src/embedding/base-embedding.ts:18-32](). |

### Data Flow: Text to Vector

The following diagram illustrates the internal processing flow when a text chunk is converted into an embedding vector.

```mermaid
sequenceDiagram
    participant Core as "Indexing Engine"
    participant Provider as "Embedding Provider"
    participant API as "Remote/Local API"

    Core->>Provider: embed(text)
    Provider->>Provider: preprocessText(text)
    Note over Provider: Truncates to maxTokens * 4 chars
    
    alt Dimension not known or dynamic
        Provider->>API: detectDimension()
        API-->>Provider: dimension size
    end

    Provider->>API: call embedding endpoint
    API-->>Provider: raw vector data
    
    Provider->>Provider: wrap in EmbeddingVector
    Provider-->>Core: { vector: number[], dimension: number }
```

**Sources:** [packages/core/src/embedding/base-embedding.ts:18-32](), [packages/core/src/embedding/openai-embedding.ts:56-85](), [packages/core/src/embedding/ollama-embedding.ts:57-89]()

## Supported Models Reference

### OpenAI Models
| Model Name | Dimension | Description |
| :--- | :--- | :--- |
| `text-embedding-3-small` | 1536 | Recommended for performance/cost |
| `text-embedding-3-large` | 3072 | Highest performance |
| `text-embedding-ada-002` | 1536 | Legacy model |

**Sources:** [packages/core/src/embedding/openai-embedding.ts:161-176]()

### VoyageAI Models
| Model Name | Dimension | Context Length |
| :--- | :--- | :--- |
| `voyage-code-3` | 1024 | 32,000 |
| `voyage-3-large` | 1024 | 32,000 |
| `voyage-4-large` | 1024 | 32,000 |
| `voyage-4-nano` | 1024 | 32,000 |

**Sources:** [packages/core/src/embedding/voyageai-embedding.ts:133-176]()

### Gemini Models
| Model Name | Dimension | Context Length |
| :--- | :--- | :--- |
| `gemini-embedding-001` | 3072 | 2048 |
| `gemini-embedding-2` | 3072 | 8192 |

**Sources:** [packages/core/src/embedding/gemini-embedding.ts:169-184]()

## Configuration and Initialization

The `createEmbeddingInstance` factory function in the MCP package handles the instantiation of providers based on the `ContextMcpConfig` [packages/mcp/src/embedding.ts:5](). It validates required API keys and logs configuration details including the model and detected dimension [packages/mcp/src/embedding.ts:82-104]().

Model selection prioritizes specific environment variables for certain providers, such as `OLLAMA_MODEL` over `EMBEDDING_MODEL` for Ollama [packages/mcp/src/config.ts:104-108]().

**Sources:** [packages/mcp/src/embedding.ts:5-104](), [packages/mcp/src/config.ts:102-119]()

---

# Page: Code Splitting and Multi-Language Support

# Code Splitting and Multi-Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dive-deep/file-inclusion-rules.md](docs/dive-deep/file-inclusion-rules.md)
- [packages/core/src/context.splitter.test.ts](packages/core/src/context.splitter.test.ts)
- [packages/core/src/splitter/ast-splitter.ts](packages/core/src/splitter/ast-splitter.ts)
- [packages/core/src/splitter/index.ts](packages/core/src/splitter/index.ts)
- [packages/core/src/splitter/langchain-splitter.ts](packages/core/src/splitter/langchain-splitter.ts)
- [packages/core/src/utils/env-manager.ts](packages/core/src/utils/env-manager.ts)
- [packages/core/src/vectordb/zilliz-utils.ts](packages/core/src/vectordb/zilliz-utils.ts)
- [packages/mcp/src/snapshot.request-options.test.ts](packages/mcp/src/snapshot.request-options.test.ts)
- [packages/mcp/src/splitter.ts](packages/mcp/src/splitter.ts)
- [packages/vscode-extension/src/stubs/ast-splitter-stub.js](packages/vscode-extension/src/stubs/ast-splitter-stub.js)
- [packages/vscode-extension/wasm/tree-sitter-scala.wasm](packages/vscode-extension/wasm/tree-sitter-scala.wasm)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document covers the code splitting and multi-language support system in Claude Context, which intelligently segments source code into semantically meaningful chunks for embedding and retrieval. The system uses Abstract Syntax Tree (AST) parsing to understand code structure across multiple programming languages, with automatic fallback mechanisms for unsupported languages.

For information about vector database storage and retrieval of these code chunks, see [Vector Database Layer](3.1). For details about embedding generation from the processed chunks, see [Embedding Providers](3.2).

## System Architecture

The code splitting system operates as a key component of the Core indexing pipeline, processing source files before they are embedded and stored in the vector database.

### Code Splitting Flow Diagram

```mermaid
flowchart TD
    Input["Source Code File"] --> LangDetect["Language Detection"]
    LangDetect --> ASTSupport{"AST Support Available?"}
    
    ASTSupport -->|Yes| ASTSplitter["AstCodeSplitter"]
    ASTSupport -->|No| Fallback["LangChainCodeSplitter"]
    
    ASTSplitter --> Parse["tree-sitter Parse"]
    Parse --> ParseSuccess{"Parse Success?"}
    ParseSuccess -->|Yes| Extract["Extract Semantic Chunks"]
    ParseSuccess -->|No| Fallback
    
    Extract --> Ref["refineChunks()"]
    Ref --> Overlap["Add Chunk Overlap"]
    
    Fallback --> LangChainSplit["Language-Aware Splitting"]
    LangChainSplit --> Overlap
    
    Overlap --> Output["CodeChunk[] with Metadata"]
```

Sources: [packages/core/src/splitter/ast-splitter.ts:44-74](), [packages/core/src/splitter/ast-splitter.ts:164-178]()

### Primary Implementation Classes

The splitting system centers around the `AstCodeSplitter` class which implements the `Splitter` interface:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `AstCodeSplitter` | Primary AST-based splitter using `tree-sitter` | `split()`, `setChunkSize()`, `setChunkOverlap()` |
| `LangChainCodeSplitter` | Fallback splitter using `RecursiveCharacterTextSplitter` | `split()`, `mapLanguage()`, `fallbackSplit()` |
| `CodeChunk` | Interface representing processed code segments | `content`, `metadata` (lines, path, lang) |

Sources: [packages/core/src/splitter/ast-splitter.ts:28-42](), [packages/core/src/splitter/langchain-splitter.ts:7-132](), [packages/core/src/splitter/index.ts:2-10](), [packages/core/src/splitter/index.ts:25-46]()

## AST-Based Language Processing

The system uses Tree-sitter parsers to understand code structure and extract meaningful semantic units rather than arbitrary text chunks. In the VS Code extension environment, the system utilizes `web-tree-sitter` and WASM-based grammars.

### Supported Languages and Node Types

```mermaid
graph LR
    subgraph "Tree-sitter Parsers"
        JS["JavaScript Parser"]
        TS["TypeScript Parser"] 
        PY["Python Parser"]
        JAVA["Java Parser"]
        CPP["C++ Parser"]
        GO["Go Parser"]
        RUST["Rust Parser"]
        CS["C# Parser"]
        SCALA["Scala Parser"]
    end
    
    subgraph "SPLITTABLE_NODE_TYPES"
        JSNodes["function_declaration<br/>arrow_function<br/>class_declaration<br/>method_definition"]
        TSNodes["interface_declaration<br/>type_alias_declaration<br/>+ JS nodes"]
        PYNodes["function_definition<br/>class_definition<br/>async_function_definition"]
        JAVANodes["method_declaration<br/>class_declaration<br/>interface_declaration"]
        CPPNodes["function_definition<br/>class_specifier<br/>namespace_definition"]
        GONodes["function_declaration<br/>method_declaration<br/>type_declaration"]
        RUSTNodes["function_item<br/>impl_item<br/>struct_item"]
        CSNodes["method_declaration<br/>class_declaration<br/>interface_declaration"]
        SCALANodes["method_declaration<br/>class_declaration<br/>constructor_declaration"]
    end
    
    JS --> JSNodes
    TS --> TSNodes
    PY --> PYNodes
    JAVA --> JAVANodes
    CPP --> CPPNodes
    GO --> GONodes
    RUST --> RUSTNodes
    CS --> CSNodes
    SCALA --> SCALANodes
```

Sources: [packages/core/src/splitter/ast-splitter.ts:16-26](), [packages/core/src/splitter/ast-splitter.ts:86-107](), [packages/vscode-extension/src/stubs/ast-splitter-stub.js:34-43]()

### Language Support Matrix

The AST splitter provides comprehensive support across major programming languages using specific Tree-sitter grammar packages or WASM files:

| Language | Extensions | Parser Package / WASM | Key Semantic Units |
|----------|------------|--------|-------------------|
| JavaScript | `.js` | `tree-sitter-javascript` | Functions, classes, arrow functions, exports |
| TypeScript | `.ts` | `tree-sitter-typescript` | Interfaces, type aliases + JavaScript units |
| Python | `.py` | `tree-sitter-python` | Functions, classes, async functions, decorators |
| Java | `.java` | `tree-sitter-java` | Methods, classes, interfaces, constructors |
| C/C++ | `.c`, `.cpp`, `.h`, `.hpp` | `tree-sitter-cpp` | Functions, classes, namespaces, declarations |
| Go | `.go` | `tree-sitter-go` | Functions, methods, types, constants, variables |
| Rust | `.rs` | `tree-sitter-rust` | Functions, implementations, structs, enums, traits |
| C# | `.cs` | `tree-sitter-c-sharp` | Methods, classes, interfaces, structs, enums |
| Scala | `.scala` | `tree-sitter-scala` | Methods, classes, interfaces, constructors |
| Solidity | `.sol` | Supported via fallback mapping | Indexed as `solidity` language |

Sources: [packages/core/src/splitter/ast-splitter.ts:86-107](), [pnpm-lock.yaml:172-198](), [packages/vscode-extension/src/stubs/ast-splitter-stub.js:22-31](), [packages/core/src/context.splitter.test.ts:169-188](), [packages/vscode-extension/wasm/tree-sitter-scala.wasm:1-3](), [docs/dive-deep/file-inclusion-rules.md:30-31]()

## Chunk Processing Pipeline

### AST Chunk Extraction Process

```mermaid
sequenceDiagram
    participant Code as "Source Code"
    participant Parser as "tree-sitter Parser"
    participant Extractor as "extractChunks()"
    participant Refiner as "refineChunks()"
    
    Code->>Parser: Parse source code
    Parser->>Extractor: AST rootNode
    
    loop For each AST node
        Extractor->>Extractor: Check if node.type in SPLITTABLE_NODE_TYPES
        Extractor->>Extractor: Extract node text and metadata
    end
    
    Extractor->>Refiner: Raw CodeChunk[]
    
    loop For each chunk
        Refiner->>Refiner: Check chunk.content.length > chunkSize
        alt Chunk too large
            Refiner->>Refiner: further splitting logic
        end
    end
    
    Refiner->>Code: Final CodeChunk[] with metadata
```

Sources: [packages/core/src/splitter/ast-splitter.ts:109-146](), [packages/core/src/splitter/ast-splitter.ts:164-178](), [packages/core/src/splitter/ast-splitter.ts:228-254]()

### Chunk Configuration Parameters

The system provides configurable parameters for optimal chunk sizing:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `chunkSize` | 2500 characters | Maximum size of individual chunks |
| `chunkOverlap` | 300 characters | Overlap between consecutive chunks for context |

These parameters are configurable via the `AstCodeSplitter` constructor and can be updated using `setChunkSize()` and `setChunkOverlap()` methods. The `LangChainCodeSplitter` uses smaller defaults (1000/200) when instantiated through the MCP `createRequestSplitter` factory.

Sources: [packages/core/src/splitter/ast-splitter.ts:29-30](), [packages/core/src/splitter/ast-splitter.ts:76-84](), [packages/core/src/splitter/langchain-splitter.ts:8-9](), [packages/mcp/src/splitter.ts:13-20]()

## Fallback Mechanism

### Multi-Tier Splitting Strategy

```mermaid
flowchart TD
    FileInput["Code File Input"] --> LangCheck{"Language Supported by AST?"}
    
    LangCheck -->|Yes| ASTPath["AST Splitting Path"]
    LangCheck -->|No| FallbackPath["LangChain Fallback Path"]
    
    ASTPath --> ParseAttempt["tree-sitter.parse()"]
    ParseAttempt --> ParseResult{"Parse Successful?"}
    
    ParseResult -->|Yes| SemanticChunks["Extract Semantic Units"]
    ParseResult -->|No| ParseFallback["Fall back to LangChain"]
    
    SemanticChunks --> ChunkValidation{"Chunks Generated?"}
    ChunkValidation -->|Yes| Success["Return AST-based chunks"]
    ChunkValidation -->|No| EmptyFallback["Create single full-file chunk"]
    
    FallbackPath --> LangChainSplit["LangChain Language-Aware Split"]
    ParseFallback --> LangChainSplit
    LangChainSplit --> FallbackSuccess["Return LangChain chunks"]
    
    Success --> Output["CodeChunk[] with metadata"]
    FallbackSuccess --> Output
    EmptyFallback --> Output
```

Sources: [packages/core/src/splitter/ast-splitter.ts:44-74](), [packages/core/src/splitter/ast-splitter.ts:148-161]()

### Error Handling and Graceful Degradation

The system implements multiple fallback layers to ensure robust processing:

1. **Language Support Check**: Uses `getLanguageConfig()` to determine AST parser availability.
2. **Parse Error Recovery**: Catches tree-sitter parsing exceptions and falls back to `LangChainCodeSplitter`.
3. **Empty Chunk Protection**: Creates full-file chunks when semantic extraction fails to find splittable nodes.
4. **Fallback Parameter Sync**: Maintains consistent chunk configuration across both splitting methods via `setChunkSize()` and `setChunkOverlap()`.

In the VS Code extension, the `AstCodeSplitterStub` specifically attempts to load WASM parsers from the local extension directory (e.g., `tree-sitter-scala.wasm`) before falling back to a CDN or the LangChain splitter.

Sources: [packages/core/src/splitter/ast-splitter.ts:40-41](), [packages/core/src/splitter/ast-splitter.ts:48-49](), [packages/core/src/splitter/ast-splitter.ts:71-72](), [packages/vscode-extension/src/stubs/ast-splitter-stub.js:119-134](), [packages/vscode-extension/wasm/tree-sitter-scala.wasm:1-3]()

## Integration with Core System

The code splitting system integrates with the broader Claude Context architecture through the Core package's indexing pipeline. Processed chunks are passed to the `EmbeddingProvider` and subsequently stored in the `VectorDatabase`. 

### Request-Scoped Splitters
In the MCP server and Core library, splitters can be provided on a per-request basis. This allows for specialized indexing logic (e.g., choosing `langchain` over `ast`) without modifying the global `Context` state. In the MCP server, the `SnapshotManager` tracks these options to ensure consistent re-indexing.

```mermaid
graph TD
    subgraph "packages/core/src/context.ts"
        Context["Context.indexCodebase"]
        Reindex["Context.reindexByChange"]
    end
    
    subgraph "Request Scoping"
        RequestSplitter["RecordingSplitter / RequestSplitter"]
    end

    subgraph "MCP Snapshot State"
        Snapshot["SnapshotManager.setCodebaseIndexing"]
    end
    
    Context -->|Uses| RequestSplitter
    Reindex -->|Uses| RequestSplitter
    Snapshot -->|Persists| RequestSplitter
    
    RequestSplitter -->|Generates| CodeChunk["CodeChunk { content, metadata }"]
```

Sources: [packages/core/src/context.splitter.test.ts:103-127](), [packages/core/src/context.splitter.test.ts:129-167](), [packages/mcp/src/snapshot.request-options.test.ts:35-76](), [packages/core/src/splitter/index.ts:2-10]()

---

# Page: File Synchronization and Change Detection

# File Synchronization and Change Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [assets/docs/file-inclusion-flow.png](assets/docs/file-inclusion-flow.png)
- [assets/docs/indexing-flow-diagram.png](assets/docs/indexing-flow-diagram.png)
- [assets/docs/indexing-sequence-diagram.png](assets/docs/indexing-sequence-diagram.png)
- [docs/dive-deep/asynchronous-indexing-workflow.md](docs/dive-deep/asynchronous-indexing-workflow.md)
- [packages/core/src/sync/merkle.ts](packages/core/src/sync/merkle.ts)
- [packages/core/src/sync/synchronizer.ts](packages/core/src/sync/synchronizer.ts)
- [packages/mcp/scripts/sync-lock-e2e.mjs](packages/mcp/scripts/sync-lock-e2e.mjs)
- [packages/mcp/src/sync.ts](packages/mcp/src/sync.ts)

</details>



This document covers the file synchronization and change detection subsystem in Claude Context, which enables incremental indexing and maintains consistency between the local filesystem and vector database. The system uses Merkle tree-based change detection to efficiently identify modified, added, and deleted files, allowing for background synchronization without full re-indexing.

For information about the core indexing engine architecture, see [Core Indexing Engine](2.1). For details about code splitting and parsing, see [Code Splitting and Multi-Language Support](3.3).

## System Architecture Overview

The file synchronization system consists of three main components that work together to maintain index consistency: the `FileSynchronizer` for change detection, the `MerkleDAG` for state representation, and the `SyncManager` for background orchestration.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Core Package (@zilliz/claude-context-core)"
        FS["FileSynchronizer"]
        MDAG["MerkleDAG"]
        CTX["Context"]
    end
    
    subgraph "MCP Package (@zilliz/claude-context-mcp)"
        SM["SyncManager"]
        SNM["SnapshotManager"]
    end
    
    subgraph "State Persistence"
        SNAP["mcp-codebase-snapshot.json"]
        MSNAP["~/.context/merkle/{hash}.json"]
        LOCK["~/.context/mcp-sync.lock"]
    end
    
    subgraph "External Systems"
        FS_SYS["Local File System"]
        VDB["Vector Database (Milvus)"]
    end
    
    SM --> |"handleSyncIndex()"| CTX
    SM --> |"acquires"| LOCK
    CTX --> |"reindexByChange()"| FS
    FS --> |"uses"| MDAG
    FS --> |"persists to"| MSNAP
    FS --> |"scans"| FS_SYS
    
    SNM --> |"tracks state"| SNAP
    SM --> |"gets codebases"| SNM
    
    CTX --> |"updates"| VDB
```

**File Synchronization System Architecture**

Sources: [packages/core/src/sync/synchronizer.ts:7-22](), [packages/mcp/src/sync.ts:59-70](), [packages/core/src/sync/merkle.ts:11-18]()

## Change Detection Mechanism

The system implements change detection using a Merkle Directed Acyclic Graph (`MerkleDAG`). This allows the system to compare the current state of the filesystem against a persisted snapshot without re-processing every file.

### Merkle Tree Implementation
The `MerkleDAG` class manages a collection of `MerkleDAGNode` objects. Each node contains a SHA-256 hash of its data (file content or directory structure) [packages/core/src/sync/merkle.ts:3-9](), [packages/core/src/sync/merkle.ts:20-22]().

Key functions in the detection logic:
*   **`hashFile`**: Generates a SHA-256 hash of a file's UTF-8 content after verifying it is not a directory [packages/core/src/sync/synchronizer.ts:34-42]().
*   **`generateFileHashes`**: Recursively traverses the directory, respecting ignore patterns and supported extensions, to build a map of relative paths to content hashes [packages/core/src/sync/synchronizer.ts:44-102]().
*   **`MerkleDAG.compare`**: A static method that compares two DAGs by their node IDs to return lists of `added` and `removed` nodes [packages/core/src/sync/merkle.ts:81-89]().

### File Inclusion and Filtering
The `FileSynchronizer` integrates with the file filtering system to ensure ignored files do not trigger sync events. 
*   **Hidden Files**: It always ignores hidden files and directories (starting with `.`) [packages/core/src/sync/synchronizer.ts:105-109]().
*   **Ignore Patterns**: It processes custom ignore patterns defined in `ignorePatterns`, performing both direct pattern matching and parent directory checks [packages/core/src/sync/synchronizer.ts:111-141]().
*   **Extension Filtering**: If `supportedExtensions` are provided, only files with matching extensions are hashed [packages/core/src/sync/synchronizer.ts:86-89]().

Sources: [packages/core/src/sync/synchronizer.ts:34-141](), [packages/core/src/sync/merkle.ts:3-22](), [packages/core/src/sync/merkle.ts:81-89]()

## Snapshot Management

Snapshots are stored as JSON files to persist the state of the codebase index between sessions.

### Merkle Snapshot Persistence
The `FileSynchronizer` calculates a unique snapshot path by MD5 hashing the normalized absolute path of the codebase [packages/core/src/sync/synchronizer.ts:24-32](). These files are stored in `~/.context/merkle/`.

### MCP Snapshot Management
The `SnapshotManager` handles the high-level state of all codebases indexed via the MCP server. It tracks status (`indexing`, `indexed`, `indexfailed`), file counts, and options like custom splitters or ignore patterns.

| Component | Location | Purpose |
|-----------|----------|---------|
| **Merkle Snapshot** | `~/.context/merkle/{md5_hash}.json` | Stores the `MerkleDAG` structure for a specific codebase to detect changes [packages/core/src/sync/synchronizer.ts:24-32](). |
| **Global Sync Lock** | `~/.context/mcp-sync.lock` | Prevents multiple MCP processes from running synchronization concurrently [packages/mcp/src/sync.ts:72-74](). |
| **MCP Snapshot** | `~/.context/mcp-codebase-snapshot.json` | Tracks high-level indexing status and metadata across all managed codebases [docs/dive-deep/asynchronous-indexing-workflow.md:49-51](). |

Sources: [packages/core/src/sync/synchronizer.ts:24-32](), [packages/mcp/src/sync.ts:72-74](), [docs/dive-deep/asynchronous-indexing-workflow.md:49-51]()

## Background Synchronization Process

The `SyncManager` in the MCP package orchestrates background updates to keep the vector database in sync with local file changes.

### Global Concurrency Control
To prevent conflicts between multiple MCP server instances (e.g., when multiple IDEs are open), the `SyncManager` uses a file-based locking mechanism:
*   **`acquireGlobalSyncLock`**: Creates a lock directory at `~/.context/mcp-sync.lock` containing an `owner.json` with the PID and a unique token [packages/mcp/src/sync.ts:91-106]().
*   **Stale Lock Recovery**: Locks older than 10 minutes (configurable via `CLAUDE_CONTEXT_SYNC_LOCK_STALE_MS` or `DEFAULT_SYNC_LOCK_STALE_MS`) are automatically reclaimed [packages/mcp/src/sync.ts:12-13](), [packages/mcp/src/sync.ts:113-130]().
*   **`releaseGlobalSyncLock`**: Removes the lock directory only if the current process owns the token [packages/mcp/src/sync.ts:140-157]().

### Sync Execution Flow

```mermaid
sequenceDiagram
    participant SM as "SyncManager"
    participant CTX as "Context"
    participant FS as "FileSynchronizer"
    participant VDB as "VectorDatabase"
    
    SM->>SM: acquireGlobalSyncLock()
    SM->>SM: handleSyncIndex()
    
    loop for each indexedCodebase
        SM->>SM: check if path exists
        SM->>CTX: reindexByChange(codebasePath, options)
        CTX->>FS: compare current FS to snapshot
        FS-->>CTX: {added, removed, modified}
        
        loop for each change
            CTX->>VDB: delete removed/modified chunks
            CTX->>VDB: insert added/modified chunks
        end
        
        CTX->>FS: save updated snapshot
    end
    
    SM->>SM: releaseGlobalSyncLock()
```

**Background Sync Sequence**

Sources: [packages/mcp/src/sync.ts:91-157](), [packages/mcp/src/sync.ts:159-182](), [docs/dive-deep/asynchronous-indexing-workflow.md:10-22]()

## Incremental Re-indexing

When a change is detected, the `Context` class performs incremental updates.

*   **Splitter Selection**: Re-indexing can use a request-scoped splitter (e.g., `ast` or `langchain`) without affecting the global context configuration [packages/mcp/src/sync.ts:6-7]().
*   **File Handling**: 
    *   **Modified Files**: The system deletes existing chunks for the file in the vector database before re-splitting and inserting the new content.
    *   **Removed Files**: Chunks associated with the file path are deleted from the collection.
    *   **Added Files**: New files are processed through the indexing pipeline (scanning, splitting, embedding, insertion) [docs/dive-deep/asynchronous-indexing-workflow.md:40-47]().
*   **Status Reporting**: Progress is reported via phase-based percentages (e.g., 5% for scanning, 10-100% for processing) and persisted to the local snapshot [docs/dive-deep/asynchronous-indexing-workflow.md:38-51]().

Sources: [packages/mcp/src/sync.ts:6-7](), [docs/dive-deep/asynchronous-indexing-workflow.md:38-51]()

---

# Page: File Filtering System

# File Filtering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dive-deep/file-inclusion-rules.md](docs/dive-deep/file-inclusion-rules.md)
- [docs/getting-started/environment-variables.md](docs/getting-started/environment-variables.md)
- [packages/core/jest.config.cjs](packages/core/jest.config.cjs)
- [packages/core/src/context.ignore-patterns.test.ts](packages/core/src/context.ignore-patterns.test.ts)
- [packages/core/src/context.splitter.test.ts](packages/core/src/context.splitter.test.ts)
- [packages/core/src/context.ts](packages/core/src/context.ts)

</details>



The File Filtering System determines which files in a codebase are indexed and which are excluded. It combines supported file extensions (inclusion rules) with ignore patterns (exclusion rules) from multiple sources to create a comprehensive filtering mechanism. This system is fundamental to the indexing process, ensuring that only relevant code files are processed while excluding build artifacts, dependencies, and other non-source files.

## System Overview

The filtering system operates on a two-stage approach:

1.  **Inclusion Stage**: Files must have a supported extension to be considered.
2.  **Exclusion Stage**: Files matching any ignore pattern are removed from the set.

The final logic follows this additive rule system:
*   **Final Extensions** = `DEFAULT_SUPPORTED_EXTENSIONS` + `ContextConfig.customExtensions` + `CUSTOM_EXTENSIONS` env var.
*   **Final Ignore Patterns** = `DEFAULT_IGNORE_PATTERNS` + `ContextConfig.customIgnorePatterns` + `CUSTOM_IGNORE_PATTERNS` env var + `.gitignore` + `.xxxignore` + Global `~/.context/.contextignore`.

### Filter Pipeline Diagram

The following diagram illustrates the logical flow within the `Context` class during file discovery.

```mermaid
flowchart TB
    Start["Codebase Directory"] --> Traverse["Recursive Directory Traversal<br/>(getCodeFiles)"]
    
    Traverse --> ExtCheck{"File extension in<br/>supportedExtensions?"}
    
    ExtCheck -->|No| Skip1["Skip file"]
    ExtCheck -->|Yes| IgnoreCheck{"matchesIgnorePattern()<br/>returns true?"}
    
    IgnoreCheck -->|Yes| Skip2["Skip file"]
    IgnoreCheck -->|No| Include["Include in<br/>filePaths array"]
    
    Skip1 --> Continue1{More files?}
    Skip2 --> Continue2{More files?}
    Include --> Continue3{More files?}
    
    Continue1 -->|Yes| Traverse
    Continue2 -->|Yes| Traverse
    Continue3 -->|Yes| Traverse
    
    Continue1 -->|No| Done["Return filtered<br/>file list"]
    Continue2 -->|No| Done
    Continue3 -->|No| Done
```

Sources: [packages/core/src/context.ts:662-689](), [docs/dive-deep/file-inclusion-rules.md:9-18]()

---

## Supported File Extensions

The system maintains a list of file extensions eligible for indexing, merged from multiple sources.

### Default Extensions
The core library defines a default set of extensions covering programming languages and documentation formats in the `DEFAULT_SUPPORTED_EXTENSIONS` constant [packages/core/src/context.ts:38-47]().

| Category | Extensions |
| :--- | :--- |
| **TypeScript/JavaScript** | `.ts`, `.tsx`, `.js`, `.jsx` |
| **Python** | `.py` |
| **JVM Languages** | `.java`, `.kt`, `.scala` |
| **C/C++** | `.c`, `.cpp`, `.h`, `.hpp` |
| **Systems Languages** | `.cs`, `.go`, `.rs` |
| **Web/Scripting** | `.php`, `.rb`, `.swift`, `.dart` |
| **Apple Development** | `.m`, `.mm` |
| **Blockchain** | `.sol` (Solidity) |
| **Documentation** | `.md`, `.markdown`, `.ipynb` |

Sources: [packages/core/src/context.ts:38-47](), [packages/core/src/context.splitter.test.ts:169-172]()

### Extension Configuration Sources

Extensions are loaded during `Context` initialization and merged without duplicates. The system differentiates between persistent extensions and "effective" extensions used for a specific operation (e.g., passed via MCP parameters) [packages/core/src/context.ts:209-212]().

```mermaid
flowchart LR
    subgraph Sources["Configuration Sources (Additive)"]
        Default["DEFAULT_SUPPORTED_EXTENSIONS"]
        ConfigExt["ContextConfig.supportedExtensions"]
        ConfigCustom["ContextConfig.customExtensions"]
        EnvVar["CUSTOM_EXTENSIONS (Env Var)"]
    end
    
    subgraph Processing["Context Constructor"]
        Merge["Merge all sources"]
        Dedupe["Remove duplicates via Set"]
    end
    
    subgraph Result["Instance State"]
        Final["this.supportedExtensions"]
    end
    
    Default --> Merge
    ConfigExt --> Merge
    ConfigCustom --> Merge
    EnvVar --> Merge
    
    Merge --> Dedupe
    Dedupe --> Final
```

Sources: [packages/core/src/context.ts:144-152](), [docs/dive-deep/file-inclusion-rules.md:27-54](), [packages/core/src/context.ignore-patterns.test.ts:126-134]()

---

## Ignore Patterns System

Ignore patterns define which files and directories should be excluded from indexing. The system uses glob-like patterns similar to `.gitignore` syntax.

### Default Ignore Patterns
The `DEFAULT_IGNORE_PATTERNS` constant [packages/core/src/context.ts:49-100]() includes comprehensive exclusions for build artifacts, IDE files, and version control metadata.

| Category | Patterns |
| :--- | :--- |
| **Build Output** | `node_modules/**`, `dist/**`, `build/**`, `out/**`, `target/**` |
| **Test Coverage** | `coverage/**`, `.nyc_output/**`, `.pytest_cache/**` |
| **IDE/Editor** | `.vscode/**`, `.idea/**`, `*.swp`, `*.swo` |
| **Version Control** | `.git/**`, `.svn/**`, `.hg/**` |
| **Cache** | `.cache/**`, `__pycache__/**` |
| **Temporary Files** | `logs/**`, `tmp/**`, `temp/**`, `*.log` |
| **Environment** | `.env`, `.env.*`, `*.local` |
| **Minified/Bundled** | `*.min.js`, `*.min.css`, `*.bundle.js`, `*.chunk.js`, `*.map` |

### Ignore Pattern Sources

Ignore patterns are loaded from multiple sources and merged hierarchically. The system ensures that file-based ignore patterns (like `.contextignore`) are isolated between different codebases and do not leak between requests [packages/core/src/context.ignore-patterns.test.ts:98-124]().

```mermaid
flowchart TB
    subgraph Static["Initialization (Constructor)"]
        Default["DEFAULT_IGNORE_PATTERNS"]
        ConfigIgnore["ContextConfig.ignorePatterns"]
        EnvIgnore["CUSTOM_IGNORE_PATTERNS env var"]
    end
    
    subgraph Dynamic["Runtime (loadIgnorePatterns)"]
        GitIgnore[".gitignore"]
        ContextIgnore[".contextignore"]
        OtherIgnore[".xxxignore (cursor, codeium, etc)"]
        GlobalIgnore["~/.context/.contextignore"]
    end
    
    subgraph Merge["Merge Process"]
        AddCustom["addCustomIgnorePatterns()"]
    end
    
    Static --> Merge
    Dynamic --> Merge
    Merge --> FinalPatterns["this.ignorePatterns"]
```

Sources: [packages/core/src/context.ts:158-164](), [docs/dive-deep/file-inclusion-rules.md:56-103](), [packages/core/src/context.ignore-patterns.test.ts:98-112]()

---

## Pattern Matching Implementation

The filtering system uses a custom glob-like pattern matching algorithm in `matchesIgnorePattern` [packages/core/src/context.ts:1054-1110]().

### Algorithm Logic
1.  **Normalization**: Converts path to relative and normalizes separators to forward slashes [packages/core/src/context.ts:1062-1065]().
2.  **Directory Check**: If a pattern ends with `/`, it checks if any segment of the path matches [packages/core/src/context.ts:1077-1085]().
3.  **Path vs. Filename**:
    *   If the pattern contains a `/`, it matches against the full relative path [packages/core/src/context.ts:1088-1089]().
    *   Otherwise, it matches only against the file's `basename` [packages/core/src/context.ts:1091-1092]().

### Glob Matching
The `simpleGlobMatch` function [packages/core/src/context.ts:1102-1110]() converts patterns to Regular Expressions by escaping regex special characters and replacing `*` with `.*` (match any), anchored with `^` and `$`.

---

## File Discovery and Loading

### Loading Ignore Files
The `loadIgnorePatterns` method [packages/core/src/context.ts:948-974]() orchestrates the discovery of ignore files:
*   `findIgnoreFiles`: Scans for files matching `.*ignore` [packages/core/src/context.ts:981-1003]().
*   `loadGlobalIgnoreFile`: Loads `~/.context/.contextignore` [packages/core/src/context.ts:1009-1018]().
*   `getIgnorePatternsFromFile`: Static helper to parse lines, trim whitespace, and skip comments [packages/core/src/context.ts:930-941]().

### Discovery Loop
The `getCodeFiles` method [packages/core/src/context.ts:662-689]() recursively traverses the directory. It checks `matchesIgnorePattern` for every entry **before** recursing into subdirectories, ensuring efficient skipping of ignored folders like `node_modules`.

```mermaid
flowchart TD
    Dir["traverseDirectory(currentPath)"] --> List["fs.readdir"]
    List --> Loop["For each Entry"]
    Loop --> IsIgnored{"matchesIgnorePattern?"}
    IsIgnored -->|Yes| Skip["Skip Entry"]
    IsIgnored -->|No| IsDir{"Is Directory?"}
    IsDir -->|Yes| Recurse["Recursive Call"]
    IsDir -->|No| IsSupported{"Ext in supportedExtensions?"}
    IsSupported -->|Yes| Add["Add to file list"]
    IsSupported -->|No| Skip
```

Sources: [packages/core/src/context.ts:662-689]()

---

## Configuration and Environment Variables

The system prioritizes configuration sources to allow for global, project-specific, and request-specific overrides.

### Environment Variable Priority
1.  **Process Environment Variables** (highest)
2.  **Global Configuration File** (`~/.context/.env`)
3.  **Default Values** (lowest)

Sources: [docs/getting-started/environment-variables.md:14-16]()

### Key Configuration Variables

| Variable | Description |
| :--- | :--- |
| `CUSTOM_EXTENSIONS` | Additional file extensions to include (comma-separated, e.g., `.vue,.svelte`) [docs/getting-started/environment-variables.md:65]() |
| `CUSTOM_IGNORE_PATTERNS` | Additional ignore patterns to exclude (comma-separated) [docs/getting-started/environment-variables.md:66]() |

Sources: [docs/getting-started/environment-variables.md:60-70](), [docs/dive-deep/file-inclusion-rules.md:50-88]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp/CONTRIBUTING.md](packages/mcp/CONTRIBUTING.md)
- [packages/mcp/README.md](packages/mcp/README.md)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/vscode-extension/src/commands/indexCommand.ts](packages/vscode-extension/src/commands/indexCommand.ts)

</details>



This document provides comprehensive documentation of Claude Context's integration with AI coding assistants through the Model Context Protocol (MCP). It covers the MCP server architecture, stdio transport mechanism, tool registration, and configuration patterns for various AI assistant clients.

The `@zilliz/claude-context-mcp` package implements a complete MCP server that exposes semantic code search capabilities as standardized tools that AI assistants can invoke. This enables any MCP-compatible client to access Claude Context's indexing and search functionality.

For detailed technical implementation of the MCP protocol and request handlers, see [MCP Protocol Implementation](#4.1). For client-specific configuration examples, see [Supported AI Assistants](#4.2). For multi-project management capabilities, see [Multi-Project Context Management](#4.3).

## MCP Server Architecture Overview

The MCP integration is implemented in the `@zilliz/claude-context-mcp` package, which creates a `ContextMcpServer` instance that wraps the `Server` class from the `@modelcontextprotocol/sdk` package.

### Component Architecture

#### MCP Server Initialization Flow

The initialization process sets up the core engine and its dependencies before establishing the transport layer.

```mermaid
graph TB
    EntryPoint["index.ts main()<br/>Entry point"]
    
    ConfigCreate["createMcpConfig()<br/>Parse environment variables"]
    
    ServerInit["new ContextMcpServer(config)<br/>Server initialization"]
    
    subgraph "ContextMcpServer Class"
        MCPServer["new Server()<br/>@modelcontextprotocol/sdk"]
        EmbeddingInit["createEmbeddingInstance(config)<br/>OpenAI/VoyageAI/Gemini/Ollama"]
        VectorDBInit["new MilvusVectorDatabase()<br/>gRPC client"]
        ContextInit["new Context()<br/>Core indexing engine"]
        ManagerInit["Initialize managers:<br/>• SnapshotManager<br/>• SyncManager<br/>• ToolHandlers"]
        SetupTools["setupTools()<br/>Register 4 MCP tools"]
    end
    
    Transport["new StdioServerTransport()<br/>stdio communication"]
    Connect["server.connect(transport)<br/>Start listening"]
    
    EntryPoint --> ConfigCreate
    ConfigCreate --> ServerInit
    ServerInit --> MCPServer
    ServerInit --> EmbeddingInit
    ServerInit --> VectorDBInit
    ServerInit --> ContextInit
    ServerInit --> ManagerInit
    ServerInit --> SetupTools
    ServerInit --> Transport
    Transport --> Connect
```

Sources: [packages/mcp/src/index.ts:34-83](), [packages/mcp/src/index.ts:28-32]()

#### Stdio Transport and Message Handling

The MCP server uses stdio transport for all communication with AI assistant clients. This design ensures compatibility across different platforms and AI assistant implementations without requiring network ports.

**Critical Implementation Detail**: The server redirects all `console.log` and `console.warn` output to `stderr` immediately to prevent interference with the MCP JSON protocol on `stdout`.

```mermaid
sequenceDiagram
    participant Client as "AI Assistant<br/>(Claude Code, Cursor, etc.)"
    participant Stdio as "StdioServerTransport<br/>stdin/stdout"
    participant Server as "Server instance<br/>@modelcontextprotocol/sdk"
    participant Handler as "ContextMcpServer<br/>Request handlers"
    participant Core as "Context class<br/>Core engine"
    
    Note over Client,Core: Server Initialization
    Client->>Stdio: spawn npx @zilliz/claude-context-mcp@latest
    Stdio->>Server: server.connect(transport)
    Server->>Handler: Initialize request handlers
    Handler->>Handler: setupTools()
    Handler-->>Client: Server ready
    
    Note over Client,Core: Tool Discovery
    Client->>Stdio: JSON-RPC: ListToolsRequest
    Stdio->>Server: Parse request
    Server->>Handler: ListToolsRequestSchema handler
    Handler-->>Server: Tool definitions array
    Server-->>Stdio: JSON-RPC response
    Stdio-->>Client: 4 tools returned
    
    Note over Client,Core: Tool Execution
    Client->>Stdio: JSON-RPC: CallToolRequest<br/>{name: "search_code", args: {...}}
    Stdio->>Server: Parse request
    Server->>Handler: CallToolRequestSchema handler
    Handler->>Handler: Route to toolHandlers.handleSearchCode(args)
    Handler->>Core: context.semanticSearch(...)
    Core-->>Handler: SearchResult[]
    Handler-->>Server: Formatted response
    Server-->>Stdio: JSON-RPC response
    Stdio-->>Client: Code snippets with metadata
```

Sources: [packages/mcp/src/index.ts:3-17](), [packages/mcp/src/index.ts:121-163](), [packages/mcp/src/index.ts:228-246]()

### MCP Tool Definitions and Schemas

The `ContextMcpServer.setupTools()` method registers four tools with the MCP server using `server.setRequestHandler()`:

#### Tool Registration Implementation

| Tool Name | Input Schema | Handler Method | Core Engine Method |
|-----------|-------------|----------------|-------------------|
| `index_codebase` | `{path, force?, splitter?, customExtensions?, ignorePatterns?}` | `toolHandlers.handleIndexCodebase()` | `context.indexCodebase()` |
| `search_code` | `{path, query, limit?, extensionFilter?}` | `toolHandlers.handleSearchCode()` | `context.semanticSearch()` |
| `clear_index` | `{path}` | `toolHandlers.handleClearIndex()` | `context.clearIndex()` |
| `get_indexing_status` | `{path}` | `toolHandlers.handleGetIndexingStatus()` | `context.getIndexingStatus()` |

#### Tool Schema Registration

The server defines detailed schemas for each tool to guide the LLM on proper parameter usage, particularly regarding absolute paths.

```mermaid
graph TB
    SetupTools["setupTools() method<br/>packages/mcp/src/index.ts:86"]
    
    subgraph "ListToolsRequestSchema Handler"
        ToolDefs["Return tool definitions array<br/>4 tools with inputSchema"]
        
        IndexSchema["index_codebase schema<br/>• path: string (required)<br/>• force: boolean<br/>• splitter: enum[ast, langchain]<br/>• customExtensions: string[]<br/>• ignorePatterns: string[]"]
        
        SearchSchema["search_code schema<br/>• path: string (required)<br/>• query: string (required)<br/>• limit: number (max 50)<br/>• extensionFilter: string[]"]
        
        ClearSchema["clear_index schema<br/>• path: string (required)"]
        
        StatusSchema["get_indexing_status schema<br/>• path: string (required)"]
    end
    
    subgraph "CallToolRequestSchema Handler"
        Router["Switch on tool name<br/>Route to appropriate handler"]
        
        IndexHandler["toolHandlers.handleIndexCodebase(args)"]
        SearchHandler["toolHandlers.handleSearchCode(args)"]
        ClearHandler["toolHandlers.handleClearIndex(args)"]
        StatusHandler["toolHandlers.handleGetIndexingStatus(args)"]
    end
    
    SetupTools --> ToolDefs
    ToolDefs --> IndexSchema
    ToolDefs --> SearchSchema
    ToolDefs --> ClearSchema
    ToolDefs --> StatusSchema
    
    SetupTools --> Router
    Router --> IndexHandler
    Router --> SearchHandler
    Router --> ClearHandler
    Router --> StatusHandler
```

Sources: [packages/mcp/src/index.ts:86-226](), [packages/mcp/src/index.ts:228-246]()

#### Input Schema Validation

All tools require an absolute `path` parameter. The MCP protocol enforces schema validation before tool execution:

- **Path validation**: Tools require absolute paths to ensure the correct codebase context is retrieved [packages/mcp/src/index.ts:132-133]().
- **Type checking**: Input parameters are validated against JSON Schema types [packages/mcp/src/index.ts:127-163]().
- **Enum constraints**: `splitter` parameter only accepts `"ast"` or `"langchain"` [packages/mcp/src/index.ts:142]().
- **Range constraints**: `limit` parameter for searches defaults to 10 with a maximum of 50 [packages/mcp/CONTRIBUTING.md:71]().

Sources: [packages/mcp/src/index.ts:121-224]()

## Standard Configuration Pattern

All MCP clients configure the Claude Context server using a common pattern: specify the command to launch the server and provide environment variables for authentication and configuration.

### Basic Configuration Structure

Users typically configure the server via an `mcpServers` JSON object in their assistant's configuration file.

```json
{
  "mcpServers": {
    "claude-context": {
      "command": "node",
      "args": ["/absolute/path/to/claude-context/packages/mcp/dist/index.js"],
      "env": {
        "OPENAI_API_KEY": "sk-your-openai-api-key",
        "MILVUS_TOKEN": "your-zilliz-cloud-api-key"
      }
    }
  }
}
```

### Configuration Elements

| Element | Description | Implementation |
|---------|-------------|----------------|
| `command: "node"` | Node.js runtime | Executes the compiled JavaScript entry point |
| `args: ["path/to/index.js"]` | Script identifier | Points to the built MCP server package [packages/mcp/CONTRIBUTING.md:92]() |
| `env.OPENAI_API_KEY` | Embedding provider authentication | Required for OpenAI provider [packages/mcp/README.md:48]() |
| `env.MILVUS_TOKEN` | Vector database authentication | Used by `MilvusVectorDatabase` constructor [packages/mcp/src/index.ts:65]() |
| `env.EMBEDDING_PROVIDER` | Optional provider override | Defaults to `"OpenAI"` if not specified [packages/mcp/README.md:38]() |
| `env.EMBEDDING_MODEL` | Optional model override | Provider-specific default if not set [packages/mcp/README.md:51]() |

Sources: [packages/mcp/CONTRIBUTING.md:87-101](), [packages/mcp/src/index.ts:55-72]()

## Environment Variable Configuration

The MCP server configuration is managed by `createMcpConfig()` which reads environment variables and applies defaults. This configuration is passed to `ContextMcpServer` on initialization.

### Configuration Resolution Chain

The server resolves configuration from environment variables before initializing the embedding and database layers.

```mermaid
graph TB
    EnvVars["Environment Variables<br/>Set by MCP client"]
    
    ConfigCreate["createMcpConfig()<br/>packages/mcp/src/config.ts"]
    
    subgraph "Configuration Object (ContextMcpConfig)"
        Name["name: 'context-mcp'"]
        Version["version: from package.json"]
        EmbedProvider["embeddingProvider:<br/>env.EMBEDDING_PROVIDER || 'OpenAI'"]
        EmbedModel["embeddingModel:<br/>Provider-specific default or env.EMBEDDING_MODEL"]
        MilvusAddr["milvusAddress:<br/>env.MILVUS_ADDRESS || 'https://api.cloud.zilliz.com'"]
        MilvusToken["milvusToken:<br/>env.MILVUS_TOKEN"]
        BatchSize["batchSize:<br/>env.EMBEDDING_BATCH_SIZE || 100"]
    end
    
    subgraph "Embedding Provider Initialization"
        CreateEmbed["createEmbeddingInstance(config)<br/>packages/mcp/src/embedding.ts"]
        
        OpenAI["new OpenAIEmbedding()<br/>if provider === 'OpenAI'"]
        VoyageAI["new VoyageAIEmbedding()<br/>if provider === 'VoyageAI'"]
        Gemini["new GeminiEmbedding()<br/>if provider === 'Gemini'"]
        Ollama["new OllamaEmbedding()<br/>if provider === 'Ollama'"]
    end
    
    EnvVars --> ConfigCreate
    ConfigCreate --> Name
    ConfigCreate --> Version
    ConfigCreate --> EmbedProvider
    ConfigCreate --> EmbedModel
    ConfigCreate --> MilvusAddr
    ConfigCreate --> MilvusToken
    ConfigCreate --> BatchSize
    
    EmbedProvider --> CreateEmbed
    EmbedModel --> CreateEmbed
    CreateEmbed --> OpenAI
    CreateEmbed --> VoyageAI
    CreateEmbed --> Gemini
    CreateEmbed --> Ollama
```

Sources: [packages/mcp/src/index.ts:28-29](), [packages/mcp/src/index.ts:41-66](), [packages/mcp/README.md:30-185]()

### Required Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `OPENAI_API_KEY` | OpenAI embedding authentication | `sk-proj-...` [packages/mcp/README.md:48]() |
| `VOYAGEAI_API_KEY` | VoyageAI authentication | `pa-...` [packages/mcp/README.md:76]() |
| `GEMINI_API_KEY` | Gemini authentication | Your Gemini API key [packages/mcp/README.md:101]() |
| `MILVUS_TOKEN` | Zilliz Cloud or Milvus authentication | API key for vector database [packages/mcp/README.md:164]() |

### Optional Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `EMBEDDING_PROVIDER` | `"OpenAI"` | Choose from: `OpenAI`, `VoyageAI`, `Gemini`, `Ollama` [packages/mcp/README.md:38]() |
| `EMBEDDING_MODEL` | Provider-specific | Override default model for selected provider [packages/mcp/README.md:51]() |
| `MILVUS_ADDRESS` | `https://api.cloud.zilliz.com` | Zilliz Cloud endpoint or self-hosted Milvus address |
| `EMBEDDING_BATCH_SIZE` | `100` | Number of chunks to batch per embedding API call [packages/mcp/README.md:175]() |
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Ollama server endpoint [packages/mcp/README.md:132]() |
| `CUSTOM_EXTENSIONS` | `[]` | Additional file extensions to index [packages/mcp/README.md:184]() |
| `CUSTOM_IGNORE_PATTERNS` | `[]` | Additional ignore patterns [packages/mcp/README.md:187]() |
| `CODE_CHUNKS_COLLECTION_NAME_OVERRIDE` | `undefined` | Custom prefix for Milvus collections [packages/mcp/README.md:198]() |

Sources: [packages/mcp/README.md:30-199](), [packages/mcp/src/index.ts:55-72]()

## Supported AI Assistant Categories

The Claude Context MCP server supports multiple categories of AI assistant clients:

### Standalone CLI Clients  
- **Claude Code**: Integrated using `claude mcp add` with environment variable flags [packages/mcp/CONTRIBUTING.md:104]().
- **Cursor**: Configured via the MCP server settings or `mcpServers` JSON in configuration [packages/mcp/CONTRIBUTING.md:87-99]().

### IDE-Integrated Clients
- **Cursor**: Compatible with the protocol via local server configuration.
- **Windsurf**: Compatible with MCP server configuration.
- **VS Code Extensions**: Compatible with extensions like Cline, Roo Code, and Zencoder that support the Model Context Protocol.

For comprehensive configuration examples for each assistant, see [Supported AI Assistants](#4.2).

Sources: [packages/mcp/CONTRIBUTING.md:83-106](), [packages/mcp/README.md:15-16]()

---

# Page: MCP Protocol Implementation

# MCP Protocol Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp/src/config.ts](packages/mcp/src/config.ts)
- [packages/mcp/src/embedding.ts](packages/mcp/src/embedding.ts)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/mcp/src/utils.ts](packages/mcp/src/utils.ts)
- [packages/mcp/tsconfig.json](packages/mcp/tsconfig.json)
- [packages/vscode-extension/src/commands/indexCommand.ts](packages/vscode-extension/src/commands/indexCommand.ts)

</details>



This document covers the technical implementation of the Model Context Protocol (MCP) server in the Claude Context system. It details how the system exposes semantic code search capabilities to AI assistants through standardized MCP tools and handles bidirectional communication using the stdio transport.

For information about the core indexing and search engine that powers these MCP tools, see [Core Indexing Engine](2.1). For details about configuring AI assistant clients to connect to this MCP server, see [Supported AI Assistants](4.2).

## MCP Server Architecture

The MCP implementation is built around the `ContextMcpServer` class which orchestrates all protocol interactions and delegates operations to specialized managers. The server provides a clean abstraction layer between AI assistants and the core indexing engine.

**MCP Server Architecture Overview**
```mermaid
graph TB
    subgraph "MCP Protocol Layer"
        ContextMcpServer["ContextMcpServer<br/>(index.ts:34)"]
        StdioServerTransport["StdioServerTransport<br/>(@modelcontextprotocol/sdk)"]
    end
    
    subgraph "Manager Components"
        ToolHandlers["ToolHandlers<br/>(handlers.ts)"]
        SnapshotManager["SnapshotManager<br/>(snapshot.ts)"] 
        SyncManager["SyncManager<br/>(sync.ts)"]
        createMcpConfig["createMcpConfig()<br/>(config.ts)"]
    end
    
    subgraph "Core Integration"
        Context["Context<br/>(@zilliz/claude-context-core)"]
        createEmbeddingInstance["createEmbeddingInstance()<br/>(embedding.ts)"]
        MilvusVectorDatabase["MilvusVectorDatabase<br/>(@zilliz/claude-context-core)"]
    end
    
    subgraph "Protocol Handlers"
        ListToolsRequestSchema["ListToolsRequestSchema"]
        CallToolRequestSchema["CallToolRequestSchema"]
        setupTools["setupTools()<br/>(index.ts:86)"]
    end
    
    ContextMcpServer --> ToolHandlers
    ContextMcpServer --> SnapshotManager
    ContextMcpServer --> SyncManager
    ContextMcpServer --> Context
    ContextMcpServer --> setupTools
    
    ToolHandlers --> Context
    ToolHandlers --> SnapshotManager
    SyncManager --> Context
    SyncManager --> SnapshotManager
    
    Context --> createEmbeddingInstance
    Context --> MilvusVectorDatabase
    
    setupTools --> ListToolsRequestSchema
    setupTools --> CallToolRequestSchema
    StdioServerTransport --> ContextMcpServer
```

**Sources:** [packages/mcp/src/index.ts:34-84](), [packages/mcp/src/index.ts:86-226]()

## Protocol Transport and Communication

The MCP server uses `StdioServerTransport` for communication with AI clients. Critical to the implementation is proper console output redirection to prevent interference with the JSON protocol messages.

**Protocol Communication Flow**
```mermaid
sequenceDiagram
    participant AIClient as "AI Assistant Client"
    participant StdioTransport as "StdioServerTransport"
    participant ContextMcpServer as "ContextMcpServer"
    participant ToolHandlers as "ToolHandlers"
    participant Context as "Context Engine"
    
    Note over AIClient,Context: Server Startup (main function)
    AIClient->>StdioTransport: npx @zilliz/claude-context-mcp@latest
    StdioTransport->>ContextMcpServer: server.connect(transport)
    ContextMcpServer->>ToolHandlers: Initialize handlers
    ContextMcpServer->>Context: Initialize with embedding & vectordb
    ContextMcpServer->>AIClient: Connection established
    
    Note over AIClient,Context: Tool Discovery
    AIClient->>ContextMcpServer: ListToolsRequestSchema
    ContextMcpServer->>ContextMcpServer: setupTools() returns tool definitions
    ContextMcpServer->>AIClient: Available tools (index_codebase, search_code, etc.)
    
    Note over AIClient,Context: Tool Execution
    AIClient->>ContextMcpServer: CallToolRequestSchema(name, arguments)
    ContextMcpServer->>ToolHandlers: handleIndexCodebase() or handleSearchCode()
    ToolHandlers->>Context: indexCodebase() or semanticSearch()
    Context->>ToolHandlers: Results with progress/data
    ToolHandlers->>ContextMcpServer: Formatted MCP response
    ContextMcpServer->>AIClient: Tool execution response
```

The stdio transport implementation includes critical console redirection to `stderr` to avoid protocol interference. This is implemented immediately at the top of `index.ts`:

| Console Method | Redirection | Purpose |
|----------------|-------------|---------|
| `console.log` | `stderr` with `[LOG]` prefix | Avoid stdout interference [packages/mcp/src/index.ts:8-10]() |
| `console.warn` | `stderr` with `[WARN]` prefix | Avoid stdout interference [packages/mcp/src/index.ts:12-14]() |
| `console.error` | `stderr` (default) | Already goes to stderr [packages/mcp/src/index.ts:16]() |

**Sources:** [packages/mcp/src/index.ts:3-16](), [packages/mcp/src/index.ts:18-23](), [packages/mcp/src/index.ts:121-226]()

## Tool Definitions and Schema

The MCP server exposes primary tools with comprehensive JSON schema definitions for parameter validation and AI assistant guidance.

| Tool Name | Handler Method | Core Operation | Required Parameters |
|-----------|----------------|----------------|-------------------|
| `index_codebase` | `handleIndexCodebase()` | `context.indexCodebase()` | `path` (absolute) [packages/mcp/src/index.ts:125-162]() |
| `search_code` | `handleSearchCode()` | `context.semanticSearch()` | `path`, `query` [packages/mcp/src/index.ts:167-211]() |
| `clear_index` | `handleClearIndex()` | `context.clearIndex()` | `path` (absolute) [packages/mcp/src/index.ts:214-225]() |
| `get_indexing_status`| `handleGetIndexingStatus()` | `snapshotManager.getCodebaseInfo()` | `path` (absolute) [packages/mcp/src/index.ts:228-247]() |

**Tool Registration and Execution Flow**
```mermaid
graph TB
    subgraph "MCP Protocol Setup"
        server_setRequestHandler["server.setRequestHandler()"]
        ListToolsRequestSchema["ListToolsRequestSchema"]
        CallToolRequestSchema["CallToolRequestSchema"]
    end
    
    subgraph "Tool Schema Definitions (setupTools)"
        index_codebase_schema["index_codebase schema<br/>path, force, splitter, customExtensions"]
        search_code_schema["search_code schema<br/>path, query, limit, extensionFilter"] 
        clear_index_schema["clear_index schema<br/>path"]
        get_status_schema["get_indexing_status schema<br/>path"]
    end
    
    subgraph "ToolHandlers Methods"
        handleIndexCodebase["handleIndexCodebase()"]
        handleSearchCode["handleSearchCode()"]
        handleClearIndex["handleClearIndex()"]
        handleGetIndexingStatus["handleGetIndexingStatus()"]
    end
    
    subgraph "Core Context Operations"
        indexCodebase["context.indexCodebase()"]
        semanticSearch["context.semanticSearch()"]
        clearIndex["context.clearIndex()"]
        snapshotInfo["snapshotManager.getCodebaseInfo()"]
    end
    
    ListToolsRequestSchema --> server_setRequestHandler
    server_setRequestHandler --> index_codebase_schema
    server_setRequestHandler --> search_code_schema
    server_setRequestHandler --> clear_index_schema
    server_setRequestHandler --> get_status_schema
    
    CallToolRequestSchema --> handleIndexCodebase
    CallToolRequestSchema --> handleSearchCode  
    CallToolRequestSchema --> handleClearIndex
    CallToolRequestSchema --> handleGetIndexingStatus
    
    handleIndexCodebase --> indexCodebase
    handleSearchCode --> semanticSearch
    handleClearIndex --> clearIndex
    handleGetIndexingStatus --> snapshotInfo
```

**Sources:** [packages/mcp/src/index.ts:86-247]()

## Request Processing and Error Handling

Each tool handler implements comprehensive validation, error handling, and response formatting to ensure robust MCP protocol compliance.

**Request Processing Pipeline**
```mermaid
flowchart TD
    CallToolRequest["CallToolRequest from AI client"] --> extractArgs["Extract name & arguments"]
    extractArgs --> routeHandler["Route to specific handler"]
    
    routeHandler --> handleIndexCodebase["handleIndexCodebase()"]
    routeHandler --> handleSearchCode["handleSearchCode()"]
    routeHandler --> handleClearIndex["handleClearIndex()"]
    
    handleIndexCodebase --> ensureAbsolutePath["ensureAbsolutePath()"]
    handleSearchCode --> ensureAbsolutePath
    handleClearIndex --> ensureAbsolutePath
    
    ensureAbsolutePath --> fs_existsSync["fs.existsSync()"]
    
    fs_existsSync --> coreOperation["Core Context Operation"]
    
    coreOperation --> formatSuccess["Format success response"]
    coreOperation --> formatError["Format error response"]
    
    formatSuccess --> mcpToolResult["MCP ToolResult response"]
    formatError --> mcpToolResult
    
    subgraph "Error Handling Types"
        ValidationError["Path validation errors"]
        CollectionLimitError["Collection limit exceeded"]
        IndexingError["Core indexing failures"]
        SearchError["Search operation failures"]
    end
    
    coreOperation --> ValidationError
    coreOperation --> CollectionLimitError
    coreOperation --> IndexingError
    coreOperation --> SearchError
```

The validation pipeline uses utility functions like `ensureAbsolutePath` to normalize input paths [packages/mcp/src/utils.ts:16-25](). Error handling includes comprehensive categorization; for instance, the VS Code extension's `IndexCommand` class handles errors by checking for specific strings like "collection limit" to provide actionable UI feedback [packages/vscode-extension/src/commands/indexCommand.ts:122-131]().

**Sources:** [packages/mcp/src/index.ts:228-247](), [packages/vscode-extension/src/commands/indexCommand.ts:118-135](), [packages/mcp/src/utils.ts:16-25]()

## Configuration and Environment Setup

The MCP server configuration system supports multiple embedding providers and vector database configurations through environment variables and structured configuration objects.

**Configuration System Architecture**
```mermaid
graph TB
    subgraph "Environment Variables"
        EMBEDDING_PROVIDER["EMBEDDING_PROVIDER<br/>(OpenAI, VoyageAI, Gemini, Ollama)"]
        OPENAI_API_KEY["OPENAI_API_KEY"]
        VOYAGEAI_API_KEY["VOYAGEAI_API_KEY"]
        GEMINI_API_KEY["GEMINI_API_KEY"]
        MILVUS_TOKEN["MILVUS_TOKEN"]
        MILVUS_ADDRESS["MILVUS_ADDRESS"]
        EMBEDDING_MODEL["EMBEDDING_MODEL"]
    end
    
    subgraph "Configuration Factory Functions"
        createMcpConfig["createMcpConfig()"]
        getEmbeddingModelForProvider["getEmbeddingModelForProvider()"]
    end
    
    subgraph "Embedding Factory"
        createEmbeddingInstance["createEmbeddingInstance()"]
        OpenAIEmbedding["OpenAIEmbedding"]
        VoyageAIEmbedding["VoyageAIEmbedding"]
        GeminiEmbedding["GeminiEmbedding"]
        OllamaEmbedding["OllamaEmbedding"]
    end
    
    subgraph "Config Interface"
        ContextMcpConfig["ContextMcpConfig<br/>(config.ts:3)"]
        name["name: string"]
        version["version: string"]
        embeddingProvider["embeddingProvider"]
        embeddingModel["embeddingModel"]
        milvusAddress["milvusAddress"]
        milvusToken["milvusToken"]
    end
    
    EMBEDDING_PROVIDER --> createMcpConfig
    OPENAI_API_KEY --> createMcpConfig
    VOYAGEAI_API_KEY --> createMcpConfig
    GEMINI_API_KEY --> createMcpConfig
    MILVUS_TOKEN --> createMcpConfig
    MILVUS_ADDRESS --> createMcpConfig
    EMBEDDING_MODEL --> getEmbeddingModelForProvider
    
    createMcpConfig --> ContextMcpConfig
    getEmbeddingModelForProvider --> ContextMcpConfig
    
    ContextMcpConfig --> createEmbeddingInstance
    createEmbeddingInstance --> OpenAIEmbedding
    createEmbeddingInstance --> VoyageAIEmbedding
    createEmbeddingInstance --> GeminiEmbedding
    createEmbeddingInstance --> OllamaEmbedding
```

The `ContextMcpServer` constructor initializes the embedding provider and vector database using the provided configuration [packages/mcp/src/index.ts:55-73](). The configuration itself is generated via `createMcpConfig`, which performs environment variable resolution [packages/mcp/src/config.ts:136-163](). Specific model selection logic is handled by `getEmbeddingModelForProvider`, which prioritizes provider-specific environment variables like `OLLAMA_MODEL` where applicable [packages/mcp/src/config.ts:102-119]().

**Sources:** [packages/mcp/src/index.ts:41-84](), [packages/mcp/src/config.ts:3-25](), [packages/mcp/src/config.ts:102-119](), [packages/mcp/src/config.ts:136-163](), [packages/mcp/src/embedding.ts:5-80]()

## State Management and Persistence

The snapshot management system tracks indexing state across server restarts. The `SnapshotManager` is responsible for loading and maintaining the state of indexed codebases using structured formats (V1 and V2).

**Snapshot Data Structure**
| Version | Interface | Features |
|---------|-----------|----------|
| V1 | `CodebaseSnapshotV1` | Simple array of indexed/indexing paths [packages/mcp/src/config.ts:28-32]() |
| V2 | `CodebaseSnapshotV2` | Detailed `CodebaseInfo` including file counts, chunk totals, and error messages [packages/mcp/src/config.ts:51-78]() |

The `ContextMcpServer` calls `snapshotManager.loadCodebaseSnapshot()` during its initialization sequence to restore previous session states [packages/mcp/src/index.ts:81](). The V2 format allows for granular state tracking including `indexing`, `indexed`, and `indexfailed` statuses [packages/mcp/src/config.ts:51-72]().

**Sources:** [packages/mcp/src/index.ts:76-81](), [packages/mcp/src/config.ts:27-81]()

## Background Processing and Synchronization

The MCP server implements background synchronization to maintain consistency between local files and the vector database. The `SyncManager` class orchestrates the synchronization of the context with the snapshots.

**Synchronization Lifecycle**
1. **Startup**: The server loads the codebase snapshot [packages/mcp/src/index.ts:81]().
2. **Initialization**: The `SyncManager` is initialized with the `Context` and `SnapshotManager` instances [packages/mcp/src/index.ts:77]().
3. **VS Code Integration**: In the VS Code extension, the `IndexCommand` manually initializes a `FileSynchronizer` for the workspace folder and attaches it to the `Context` instance before starting the indexing process [packages/vscode-extension/src/commands/indexCommand.ts:77-87]().

**Sources:** [packages/mcp/src/index.ts:77-81](), [packages/vscode-extension/src/commands/indexCommand.ts:75-102]()

---

# Page: Supported AI Assistants

# Supported AI Assistants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/mcp/CONTRIBUTING.md](packages/mcp/CONTRIBUTING.md)
- [packages/mcp/README.md](packages/mcp/README.md)

</details>



This page provides a comprehensive overview of AI assistants and MCP clients that can integrate with Claude Context through the Model Context Protocol (MCP). It covers configuration examples, file formats, and setup procedures for each supported platform.

For technical details about the MCP protocol implementation itself, see [4.1 MCP Protocol Implementation](). For general configuration and environment variable setup, see [6.1 Environment Variables and Configuration]().

## Overview

Claude Context supports integration with AI assistants through the MCP server package `@zilliz/claude-context-mcp` [packages/mcp/README.md:1-4](). The MCP server runs as a separate process that AI assistants communicate with via standard I/O (stdio) transport to access semantic code search capabilities [packages/mcp/README.md:4-15](). The server acts as a bridge, translating MCP tool calls into operations handled by the core indexing and search engine [packages/mcp/CONTRIBUTING.md:47-56]().

## Supported Platforms

The following AI assistants and development environments support Claude Context integration:

| Platform | Configuration Method | Config File | Notes |
|----------|---------------------|-------------|--------|
| Claude Code | CLI command | N/A | Native MCP support via `claude mcp add` [README.md:68-75]() |
| Cursor | JSON file | `~/.cursor/mcp.json` | Global or project-specific [README.md:153-173]() |
| OpenAI Codex CLI | TOML file | `~/.codex/config.toml` | Uses `mcp_servers` key [README.md:80-98]() |
| Gemini CLI | JSON file | `~/.gemini/settings.json` | Manual configuration [README.md:103-125]() |
| Qwen Code | JSON file | `~/.qwen/settings.json` | Manual configuration [README.md:130-148]() |
| Void | JSON file | IDE settings | MCP settings panel [README.md:178-190]() |
| Windsurf | JSON file | IDE settings | Standard MCP format [README.md:250-269]() |
| Roo Code / Cline | JSON file | App Data | Extension settings [README.md:217-234]() |

Sources: [README.md:68-234](), [packages/mcp/README.md:11-15]()

## Configuration Architecture

The following diagram illustrates how various AI assistant clients interface with the `@zilliz/claude-context-mcp` server and the underlying core engine.

### Client-to-Core Data Flow
```mermaid
graph TB
    subgraph "AI_Assistant_Clients"
        [ClaudeCode]
        [Cursor]
        [Windsurf]
        [RooCode_Cline]
        [Others]
    end
    
    subgraph "Configuration_Methods"
        [CLI_Commands]
        [JSON_Files]
        [TOML_Files]
    end
    
    subgraph "MCP_Server_Process"
        ["npx_@zilliz/claude-context-mcp"]
        ["StdioServerTransport"]
        ["McpServer_Instance"]
    end
    
    subgraph "Core_Engine_Space"
        ["Context_Class_Orchestrator"]
        ["Milvus_VectorDatabase"]
        ["BaseEmbedding_Provider"]
    end
    
    [ClaudeCode] --> [CLI_Commands]
    [Cursor] --> [JSON_Files]
    [Windsurf] --> [JSON_Files]
    [RooCode_Cline] --> [JSON_Files]
    [Others] --> [JSON_Files]
    
    [CLI_Commands] --> ["npx_@zilliz/claude-context-mcp"]
    [JSON_Files] --> ["npx_@zilliz/claude-context-mcp"]
    [TOML_Files] --> ["npx_@zilliz/claude-context-mcp"]
    
    ["npx_@zilliz/claude-context-mcp"] --> ["StdioServerTransport"]
    ["StdioServerTransport"] --> ["McpServer_Instance"]
    ["McpServer_Instance"] --> ["Context_Class_Orchestrator"]
    
    ["Context_Class_Orchestrator"] --> ["Milvus_VectorDatabase"]
    ["Context_Class_Orchestrator"] --> ["BaseEmbedding_Provider"]
```
Sources: [packages/mcp/README.md:4-15](), [README.md:68-75](), [packages/mcp/CONTRIBUTING.md:47-56]()

## Configuration File Types

Different AI assistants use various configuration file formats and locations. The following diagram maps these assistants to their specific configuration schemas.

### Configuration Schema Mapping
```mermaid
graph LR
    subgraph "JSON_Configuration"
        ["Standard_mcpServers_Schema"]
        ["Custom_JSON_Structure"]
    end
    
    subgraph "Other_Formats"
        ["TOML_Config_Format"]
    end
    
    subgraph "File_Locations"
        ["Home_Directory_Settings"]
        ["Project_Local_Settings"]
        ["App_Data_Paths"]
    end
    
    [Cursor] --> ["Standard_mcpServers_Schema"]
    [GeminiCLI] --> ["Standard_mcpServers_Schema"]
    [Windsurf] --> ["Standard_mcpServers_Schema"]
    [RooCode] --> ["Standard_mcpServers_Schema"]
    
    [Void] --> ["Custom_JSON_Structure"]
    
    [CodexCLI] --> ["TOML_Config_Format"]
    
    ["Standard_mcpServers_Schema"] --> ["Home_Directory_Settings"]
    ["Standard_mcpServers_Schema"] --> ["Project_Local_Settings"]
    ["TOML_Config_Format"] --> ["App_Data_Paths"]
```
Sources: [README.md:80-234](), [packages/mcp/CONTRIBUTING.md:85-106]()

## Command Line Integration

### Claude Code

Claude Code provides streamlined integration through its native MCP support [README.md:68-75]():

```bash
claude mcp add claude-context \
  -e OPENAI_API_KEY=sk-your-openai-api-key \
  -e MILVUS_ADDRESS=your-zilliz-cloud-public-endpoint \
  -e MILVUS_TOKEN=your-zilliz-cloud-api-key \
  -- npx @zilliz/claude-context-mcp@latest
```

The `claude mcp add` command handles server registration and environment variable configuration [README.md:68-73](). For development, you can point to a local build using `node PATH_TO_CLAUDECONTEXT/packages/mcp/dist/index.js` [packages/mcp/CONTRIBUTING.md:104]().

Sources: [README.md:68-75](), [packages/mcp/CONTRIBUTING.md:104]()

## JSON Configuration Patterns

### Standard MCP JSON Format

Most AI assistants use the standard MCP JSON configuration format with an `mcpServers` object [README.md:111-123]():

```json
{
  "mcpServers": {
    "claude-context": {
      "command": "npx",
      "args": ["-y", "@zilliz/claude-context-mcp@latest"],
      "env": {
        "OPENAI_API_KEY": "your-openai-api-key",
        "MILVUS_ADDRESS": "your-zilliz-cloud-public-endpoint",
        "MILVUS_TOKEN": "your-zilliz-cloud-api-key"
      }
    }
  }
}
```

This format is used by:
- **Cursor**: `~/.cursor/mcp.json` [README.md:157-173]()
- **Windsurf**: Windsurf MCP settings [README.md:250-269]()
- **Gemini CLI**: `~/.gemini/settings.json` [README.md:108-123]()
- **Qwen Code**: `~/.qwen/settings.json` [README.md:135-148]()
- **Void**: IDE Settings [README.md:185-190]()

Sources: [README.md:103-269]()

## TOML Configuration

### OpenAI Codex CLI

Codex CLI uses TOML format with a specific key structure [README.md:82-96]():

```toml
# IMPORTANT: the top-level key is `mcp_servers` rather than `mcpServers`.
[mcp_servers.claude-context]
command = "npx"
args = ["@zilliz/claude-context-mcp@latest"]
env = { "OPENAI_API_KEY" = "your-openai-api-key", "MILVUS_TOKEN" = "your-zilliz-cloud-api-key" }
# Optional: override the default 10s startup timeout
startup_timeout_ms = 20000
```

Key differences:
- Uses `mcp_servers` (snake_case) instead of `mcpServers` (camelCase) [README.md:89-90]().
- Includes an optional `startup_timeout_ms` parameter [README.md:95]().

Sources: [README.md:80-98]()

## Environment Variable Configuration

All configurations require environment variables for API keys and database connections. The core variables are [packages/mcp/README.md:30-198]():

- `EMBEDDING_PROVIDER`: Selection of provider (`OpenAI`, `VoyageAI`, `Gemini`, `Ollama`) [packages/mcp/README.md:38]().
- `OPENAI_API_KEY`: Required if using OpenAI [packages/mcp/README.md:48]().
- `MILVUS_TOKEN`: Zilliz Cloud API key for vector database [packages/mcp/README.md:164]().
- `MILVUS_ADDRESS`: Database endpoint for Zilliz Cloud [README.md:70]().
- `EMBEDDING_MODEL`: Specific model selection (e.g., `text-embedding-3-small`, `voyage-code-3`, `gemini-embedding-001`) [packages/mcp/README.md:51, 79, 103]().
- `CUSTOM_EXTENSIONS`: Additional file extensions to include beyond defaults [packages/mcp/README.md:183-184]().
- `CUSTOM_IGNORE_PATTERNS`: Additional ignore patterns to exclude files [packages/mcp/README.md:186-187]().

Sources: [packages/mcp/README.md:30-198](), [README.md:68-73]()

## Integration Verification and Troubleshooting

After configuration, AI assistants can access the main tools provided by the MCP server [packages/mcp/CONTRIBUTING.md:60-74]():

1. `index_codebase`: Index a codebase directory with optional `ignorePatterns` and `splitter` selection [packages/mcp/CONTRIBUTING.md:60-67]().
2. `search_code`: Search indexed code using a natural language `query` [packages/mcp/CONTRIBUTING.md:68-71]().
3. `clear_index`: Clear search index for a specific codebase `path` [packages/mcp/CONTRIBUTING.md:73-74]().

### Verification Commands
Users can verify functionality by asking the assistant to perform actions such as:
- "Index this codebase"
- "Search for code snippets related to user authentication"

### Debugging
If issues occur, debug logs can be accessed depending on the client:
- **Claude Code**: Start with `claude --debug` to see the MCP server logs [packages/mcp/CONTRIBUTING.md:106]().
- **Cursor / Claude Desktop**: Development mode can be configured by pointing directly to the compiled server file [packages/mcp/CONTRIBUTING.md:85-99]().
- **Stdio Transport**: Ensure logs are redirected to `stderr` rather than `stdout` to avoid breaking the MCP communication protocol [packages/mcp/CONTRIBUTING.md:56]().

Sources: [packages/mcp/CONTRIBUTING.md:47-113]()

---

# Page: Multi-Project Context Management

# Multi-Project Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mcp/scripts/path-resolution-e2e.mjs](packages/mcp/scripts/path-resolution-e2e.mjs)
- [packages/mcp/scripts/sync-lock-e2e.mjs](packages/mcp/scripts/sync-lock-e2e.mjs)
- [packages/mcp/src/config.ts](packages/mcp/src/config.ts)
- [packages/mcp/src/embedding.ts](packages/mcp/src/embedding.ts)
- [packages/mcp/src/handlers.ts](packages/mcp/src/handlers.ts)
- [packages/mcp/src/snapshot.ts](packages/mcp/src/snapshot.ts)
- [packages/mcp/src/sync.ts](packages/mcp/src/sync.ts)
- [packages/mcp/src/utils.ts](packages/mcp/src/utils.ts)

</details>



This document explains how Claude Context manages multiple codebases simultaneously. It covers automatic workspace detection, isolated vector storage, background synchronization, and the lifecycle management of codebase indexes across distributed environments.

For information about the MCP protocol implementation that enables workspace detection, see [4.1. MCP Protocol Implementation](). For configuration of AI assistants that provide workspace context, see [4.2. Supported AI Assistants]().

## Overview

Claude Context supports indexing and searching across multiple projects without requiring manual configuration or explicit path specification. The system automatically detects the current workspace from the MCP client, maintains isolated vector collections for each codebase, and synchronizes state between local snapshot files and cloud vector databases.

**Key Capabilities:**
- **Automatic Path Detection**: MCP client provides workspace context; no manual path input required.
- **Isolated Storage**: Each codebase maps to its own vector collection with unique naming based on the path hash.
- **Background Synchronization**: A dedicated `SyncManager` monitors file changes and reconciles local state with the vector database.
- **Global Locking**: Prevents race conditions during background sync when multiple MCP server instances (e.g., Claude Desktop and Claude Code) are running.
- **Legacy State Healing**: Automatic detection and repair of "0/0" (empty) indexed states caused by interrupted migrations or network issues.
- **Collection Limit Enforcement**: The system detects when vector database limits are reached and updates codebase status accordingly.

Sources: [packages/mcp/src/handlers.ts:10-29](), [packages/mcp/src/snapshot.ts:15-26](), [packages/mcp/src/sync.ts:59-70]()

## Automatic Workspace Path Detection

### MCP Client Workspace Context

The MCP server relies on the AI assistant (MCP client) to provide the current working directory. When a user issues a command like "index this codebase", the MCP client automatically injects the workspace path. The `ToolHandlers` class tracks the `currentWorkspace` using `process.cwd()` [packages/mcp/src/handlers.ts:27-28]().

**Workspace to Codebase Mapping**
The following diagram illustrates how natural language requests from a user are mapped to specific filesystem entities and eventually to code-level abstractions like `ToolHandlers`.

Title: Workspace Context Mapping
```mermaid
graph TB
    User["User Request: 'Search my code'"]
    MCPClient["MCP Client (e.g. Claude Desktop)"]
    MCPServer["ContextMcpServer (index.ts)"]
    Handlers["ToolHandlers (handlers.ts)"]
    ContextCore["Context (core)"]
    
    User -->|Action| MCPClient
    MCPClient -->|"call_tool: search_code(path: '.') "| MCPServer
    MCPServer -->|"delegate to"| Handlers
    Handlers -->|"currentWorkspace = process.cwd()"| Handlers
    Handlers -->|"context.getCollectionName(path)"| ContextCore
    
    subgraph "Code Entity Space"
        Handlers["class ToolHandlers"]
        ContextCore["class Context"]
    end
```

**Path Resolution Process:**
The system normalizes input paths to ensure consistent mapping to vector collections. The `SnapshotManager` includes logic to find the root of an indexed codebase even if a subdirectory path is provided, as demonstrated in path resolution tests [packages/mcp/scripts/path-resolution-e2e.mjs:34-34]().

Sources: [packages/mcp/src/handlers.ts:27-28](), [packages/mcp/src/snapshot.ts:146-157](), [packages/mcp/scripts/path-resolution-e2e.mjs:34-34]()

## Background Synchronization

The `SyncManager` handles periodic reconciliation between the local filesystem and the vector database for all indexed codebases.

### Global Sync Locking
To prevent multiple MCP server instances from indexing the same files simultaneously, the system implements a global file-based lock located at `~/.context/mcp-sync.lock` [packages/mcp/src/sync.ts:72-74]().

- **Acquisition**: Before starting a sync cycle, the process attempts to create the lock directory and write an `owner.json` containing its PID and a unique token [packages/mcp/src/sync.ts:91-106]().
- **Stale Lock Recovery**: If a lock exists but is older than the `CLAUDE_CONTEXT_SYNC_LOCK_STALE_MS` (default 10 minutes), the system reclaims it [packages/mcp/src/sync.ts:115-130]().
- **Safety**: The `releaseGlobalSyncLock` method ensures that only the process that acquired the lock can delete it [packages/mcp/src/sync.ts:140-153]().

### Sync Lifecycle
1. **Trigger**: Background sync runs every 5 minutes by default, configurable via `CLAUDE_CONTEXT_SYNC_INTERVAL_MS` [packages/mcp/src/sync.ts:10-10]().
2. **Detection**: For each codebase in the snapshot, it calls `context.reindexByChange()` [packages/mcp/src/sync.ts:200-205]().
3. **Reconciliation**: The `FileSynchronizer` uses Merkle trees to identify added, modified, or removed files [packages/mcp/src/sync.ts:206-210]().

Sources: [packages/mcp/src/sync.ts:9-13](), [packages/mcp/src/sync.ts:91-157](), [packages/mcp/scripts/sync-lock-e2e.mjs:157-193]()

## State Synchronization and Recovery

### Legacy State Healing (Issue #295)

The system includes a robust validation mechanism to handle "poisoned" states where a codebase is marked as `indexed` but shows `0` files and `0` chunks. This typically happens during interrupted migrations or transient network failures.

The `validateLegacyZeroEntries()` method:
1. Identifies codebases with `0/0` stats in the snapshot [packages/mcp/src/handlers.ts:76-80]().
2. Probes the vector database using `vdb.hasCollection()` [packages/mcp/src/handlers.ts:92]().
3. If the collection exists, it fetches the real row count using `vdb.getCollectionRowCount()` and updates the local snapshot [packages/mcp/src/handlers.ts:111-127]().
4. If the collection is truly missing or empty, it removes the phantom entry from the snapshot [packages/mcp/src/handlers.ts:133-135]().

Sources: [packages/mcp/src/handlers.ts:71-143]()

## Snapshot Format and Versioning

### V2 Format (Current)

The system uses a structured V2 format to track the state of each codebase. The `SnapshotManager` handles the conversion from legacy V1 formats to V2 [packages/mcp/src/snapshot.ts:98-100]().

Title: Snapshot State Transitions
```mermaid
stateDiagram-v2
    [*] --> indexing: "ToolHandlers.handleIndexCodebase()"
    indexing --> indexed: "Indexing Success"
    indexing --> indexfailed: "IndexAbortError / Exception"
    indexing --> indexfailed: "MCP Server Restart (Recovery)"
    indexed --> [*]: "ToolHandlers.handleClearIndex()"
    indexfailed --> indexing: "User Retry"
    
    subgraph "SnapshotManager Logic"
        indexed
        indexing
        indexfailed
    end
```

**Codebase States:**

| State | Description | Implementation |
|-------|-------------|-----------|
| `indexing` | Indexing is currently in progress. | `CodebaseInfoIndexing` [packages/mcp/src/config.ts:51-54]() |
| `indexed` | Successfully indexed. Tracks file and chunk counts. | `CodebaseInfoIndexed` [packages/mcp/src/config.ts:57-62]() |
| `indexfailed` | Indexing failed. Stores error message. | `CodebaseInfoIndexFailed` [packages/mcp/src/config.ts:65-69]() |

### Interrupted Indexing Recovery

The `SnapshotManager` handles server crashes or restarts during indexing. When loading a V2 snapshot, any codebase found in the `indexing` state is automatically reset to `indexfailed` with the message "Indexing was interrupted (MCP server restarted)" [packages/mcp/src/snapshot.ts:123-131]().

Sources: [packages/mcp/src/snapshot.ts:31-33](), [packages/mcp/src/snapshot.ts:98-144]()

## Collection Limit Enforcement

The system monitors vector database limits (e.g., maximum collections in Zilliz Cloud). If an indexing operation fails due to these limits, the system identifies the error and updates the codebase status.

When a limit is reached, the codebase status is updated in the `CodebaseInfoIndexed` structure with `indexStatus: 'limit_reached'` [packages/mcp/src/config.ts:61-61](). The `ToolHandlers` also track active background indexing tasks per absolute codebase path to ensure that a `clear_index` call can cancel and await active tasks before dropping a collection, preventing "zombie" writes to a cleared collection [packages/mcp/src/handlers.ts:15-22]().

Sources: [packages/mcp/src/handlers.ts:15-22](), [packages/mcp/src/config.ts:57-62]()

## Persistence and Workspace Validation

The `SnapshotManager` persists the state of all projects to `~/.context/mcp-codebase-snapshot.json` [packages/mcp/src/snapshot.ts:25-26](). 

During every load operation, the system performs "Project Presence Validation":
1. It iterates through all codebases in the snapshot [packages/mcp/src/snapshot.ts:106-106]().
2. It checks if the codebase path still exists on the local filesystem using `fs.existsSync()` [packages/mcp/src/snapshot.ts:107-107]().
3. If a project has been deleted or moved, it is removed from the snapshot to prevent "phantom" context [packages/mcp/src/snapshot.ts:108-110]().

Sources: [packages/mcp/src/snapshot.ts:25-26](), [packages/mcp/src/snapshot.ts:106-111]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/core/CONTRIBUTING.md](packages/core/CONTRIBUTING.md)
- [packages/mcp/CONTRIBUTING.md](packages/mcp/CONTRIBUTING.md)
- [packages/mcp/README.md](packages/mcp/README.md)
- [packages/vscode-extension/CONTRIBUTING.md](packages/vscode-extension/CONTRIBUTING.md)
- [packages/vscode-extension/README.md](packages/vscode-extension/README.md)

</details>



This page provides an overview of the development environment and contribution process for Claude Context. The codebase is organized as a pnpm workspace monorepo with multiple packages that share dependencies and build infrastructure.

**Child Pages:**
- **[Development Setup](#5.1)** — Detailed instructions for setting up the development environment, package-specific build processes, and local testing.
- **[Examples and Usage Patterns](#5.2)** — Code examples demonstrating direct API usage and integration patterns.
- **[Testing and Evaluation](#5.3)** — Evaluation framework, benchmarking tools, and testing strategies.

## Monorepo Structure and Package Organization

Claude Context is organized as a pnpm workspace monorepo [CONTRIBUTING.md:58-68](). The root directory contains common configuration and scripts to manage the primary packages.

### Monorepo Package Layout

The system bridges the Natural Language Space (User Queries/MCP Tools) to the Code Entity Space (Context Engine/Vector DB) through a structured package hierarchy.

**System Mapping: Natural Language to Code Entities**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space (Interfaces)"]
        MCP_S["MCP Server (@zilliz/claude-context-mcp)"]
        VS_EXT["VS Code Extension (vscode-extension)"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (Core Logic)"]
        Core_Pkg["@zilliz/claude-context-core"]
        
        subgraph "InternalComponents" ["Internal Components"]
            Context_Class["class Context [packages/core/src/context.ts]"]
            Splitter_Logic["Splitter Factories [packages/core/src/splitter/]"]
            Vector_DB["Vector DB Implementations [packages/core/src/vectordb/]"]
            Embed_Prov["Embedding Providers [packages/core/src/embedding/]"]
        end
    end

    MCP_S -- "instantiates" --> Context_Class
    VS_EXT -- "instantiates" --> Context_Class
    
    Context_Class -- "coordinates" --> Splitter_Logic
    Context_Class -- "coordinates" --> Vector_DB
    Context_Class -- "coordinates" --> Embed_Prov
```

**Package Responsibilities:**

| Package | Role | Key Entry Point |
|---------|------|-----------------|
| `@zilliz/claude-context-core` | Core indexing & search engine | [packages/core/CONTRIBUTING.md:30-30]() |
| `@zilliz/claude-context-mcp` | Model Context Protocol implementation | [packages/mcp/CONTRIBUTING.md:47-47]() |
| `vscode-extension` | VS Code Extension logic | [packages/vscode-extension/CONTRIBUTING.md:39-39]() |
| `examples/basic-usage` | Programmatic API example | [CONTRIBUTING.md:66-67]() |

Sources: [CONTRIBUTING.md:58-68](), [packages/core/CONTRIBUTING.md:28-34](), [packages/vscode-extension/CONTRIBUTING.md:37-43](), [packages/mcp/CONTRIBUTING.md:47-47]()

### Root-Level Build Scripts

Unified commands are provided at the root to manage the monorepo:

*   **`pnpm build`**: Builds all packages in the correct dependency order [CONTRIBUTING.md:49-49]().
*   **`pnpm dev`**: Starts watch mode across the entire monorepo [CONTRIBUTING.md:55-55]().
*   **`pnpm clean`**: Removes build artifacts and `dist` folders [CONTRIBUTING.md:87-87]().

Sources: [CONTRIBUTING.md:41-56](), [CONTRIBUTING.md:82-91]()

## Development Entry Points

### Core Package API Surface

The `Context` class in the `@zilliz/claude-context-core` package is the primary interface for developers extending the system [packages/core/CONTRIBUTING.md:30-30](). It orchestrates the flow from raw files to searchable vectors.

**Logic Flow: Indexing and Search**

```mermaid
graph LR
    subgraph "IndexingPipeline" ["Indexing Pipeline"]
        Path["FileSystem Path"] --> Sync["FileSynchronizer"]
        Sync --> Split["ASTSplitter / LangChainSplitter"]
        Split --> Embed["Embedding.embedBatch()"]
        Embed --> VDB["VectorDatabase.upsert()"]
    end

    subgraph "SearchPipeline" ["Search Pipeline"]
        Query["'Natural Language Query'"] --> EmbedQ["Embedding.embedQuery()"]
        EmbedQ --> SearchV["VectorDatabase.search()"]
        SearchV --> Results["SearchResult[]"]
    end
```

Sources: [packages/core/CONTRIBUTING.md:28-34](), [packages/vscode-extension/README.md:107-115]()

### MCP Server Development
The MCP server implementation resides in `packages/mcp/src/index.ts` [packages/mcp/CONTRIBUTING.md:47-47](). It exposes tools like `index_codebase`, `search_code`, and `clear_index` to MCP-compatible clients [packages/mcp/CONTRIBUTING.md:39-43](). Developers can test changes using Claude Desktop or Cursor by pointing to the built `dist/index.js` [packages/mcp/CONTRIBUTING.md:87-100](). For Claude Code, developers can use `claude mcp add` to link the local development build [packages/mcp/CONTRIBUTING.md:102-105]().

### VS Code Extension Development

Developers contributing to the extension work primarily in `packages/vscode-extension/src/`. Key features include progress indicators for indexing and search results in the sidebar [packages/vscode-extension/CONTRIBUTING.md:60-66]().
*   **Debug Mode**: Use the `Run Extension` launch configuration to open an Extension Development Host [ .vscode/launch.json:8-19]().
*   **Packaging**: Run `pnpm package` to generate a `.vsix` for local installation testing [packages/vscode-extension/CONTRIBUTING.md:85-91]().

## Contribution Guidelines

### Commit Message Format
Contributions must follow the Conventional Commits format [CONTRIBUTING.md:103-116]():
*   **Types**: `feat`, `fix`, `docs`, `refactor`, `perf`, `chore`.
*   **Scopes**: `core`, `vscode`, `mcp`, `examples`, `docs`.

### Development Workflow
1.  **Setup**: Requires Node.js >= 20.0.0 and pnpm >= 10.0.0 [CONTRIBUTING.md:7-10]().
2.  **Installation**: Run `pnpm install` at the root [CONTRIBUTING.md:43-43]().
3.  **VS Code Integration**: The repository includes recommended extensions like ESLint and TypeScript Next to maintain code quality [ .vscode/extensions.json:4-9]().
4.  **Formatting**: The project uses `editor.formatOnSave` and ESLint auto-fix on save [ .vscode/settings.json:22-25]().

### Priority Contribution Areas
The project actively seeks contributions in the following areas [CONTRIBUTING.md:151-168]():
*   **Core Engine**: Performance optimizations and accuracy improvements.
*   **Embedding Providers**: Support for additional AI services (e.g., OpenAI, VoyageAI, Gemini, Ollama) [packages/mcp/README.md:37-39]().
*   **Vector Databases**: Extending integration options beyond Milvus.
*   **Language Support**: Improving code chunking strategies (AST-based vs LangChain) [packages/mcp/CONTRIBUTING.md:63-63]().

Sources: [CONTRIBUTING.md:103-168](), [packages/vscode-extension/CONTRIBUTING.md:28-28](), [ .vscode/settings.json:1-26](), [packages/mcp/README.md:37-39](), [packages/mcp/CONTRIBUTING.md:63-63]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/basic-usage/package.json](examples/basic-usage/package.json)
- [package.json](package.json)
- [packages/core/CONTRIBUTING.md](packages/core/CONTRIBUTING.md)
- [packages/core/tsconfig.json](packages/core/tsconfig.json)
- [packages/vscode-extension/CONTRIBUTING.md](packages/vscode-extension/CONTRIBUTING.md)
- [packages/vscode-extension/README.md](packages/vscode-extension/README.md)
- [packages/vscode-extension/webpack.config.js](packages/vscode-extension/webpack.config.js)
- [tsconfig.json](tsconfig.json)

</details>



This document provides instructions for setting up a local development environment to contribute to the Claude Context codebase. It covers prerequisites, repository structure, build processes, and development workflows for the monorepo.

## Purpose and Scope

This guide is targeted at developers who want to:
- Contribute code to the Claude Context project.
- Extend the core library with new features.
- Debug or fix issues in any of the packages.
- Build custom integrations using the codebase.

It focuses on the technical implementation of the development environment, including `pnpm` workspace management and VS Code configurations.

## Prerequisites

The Claude Context project requires the following tools installed on your development machine:

| Tool | Version Requirement | Purpose |
|------|----------------|---------|
| Node.js | `>= 20.0.0` | JavaScript runtime for all packages [package.json:42-42]() |
| pnpm | `>= 10.0.0` | Package manager for monorepo workspace management [package.json:43-43]() |
| Git | Any recent version | Version control and repository management [package.json:45-48]() |

**Sources:** [package.json:41-48](), [CONTRIBUTING.md:7-11]()

### Platform-Specific Configuration

**Windows Users:**
It is recommended to configure git line endings to prevent issues with cross-platform scripts [CONTRIBUTING.md:24-32]().
```powershell
# Configure git line endings (recommended)
git config core.autocrlf false

# Ensure pnpm is installed
npm install -g pnpm
```

**Linux/macOS Users:**
Standard setup is sufficient [CONTRIBUTING.md:34-38]().

**Sources:** [CONTRIBUTING.md:22-38]()

## Repository Structure

The Claude Context repository is organized as a `pnpm` workspace monorepo. The structure isolates the core logic from specific delivery platforms (MCP, VS Code).

### Monorepo Dependency Graph

```mermaid
graph TB
    subgraph "RootDirectory[claude-context/]"
        RootPkg["package.json"]
        
        subgraph "packages/"
            Core["core/ [@zilliz/claude-context-core]"]
            MCP["mcp/ [@zilliz/claude-context-mcp]"]
            VSCode["vscode-extension/ [semanticcodesearch]"]
            Chrome["chrome-extension/"]
        end
        
        subgraph "examples/"
            BasicExample["basic-usage/ [claude-context-basic-example]"]
        end
    end
    
    RootPkg --> Core
    RootPkg --> MCP
    RootPkg --> VSCode
    RootPkg --> Chrome
    RootPkg --> BasicExample
    
    MCP -.->|"workspace:*"| Core
    VSCode -.->|"workspace:*"| Core
    Chrome -.->|"workspace:*"| Core
    BasicExample -.->|"workspace:*"| Core
```

**Sources:** [package.json:1-51](), [tsconfig.json:32-45](), [CONTRIBUTING.md:58-68]()

### Package Responsibilities

| Package | Directory | Role |
|---------|-----------|------|
| `@zilliz/claude-context-core` | `packages/core/` | Core indexing engine, splitters, and vector DB abstractions. [packages/core/CONTRIBUTING.md:30-34]() |
| `@zilliz/claude-context-mcp` | `packages/mcp/` | Model Context Protocol server implementation. [package.json:10-10]() |
| `semanticcodesearch` | `packages/vscode-extension/` | VS Code extension providing UI and IDE integration. [packages/vscode-extension/README.md:1-5]() |

**Sources:** [CONTRIBUTING.md:58-68](), [packages/core/CONTRIBUTING.md:28-34]()

## Building and Development

The build process uses `pnpm` filters to manage the dependency graph. The core library must typically be built before dependent packages [package.json:7-7]().

### Core Build Scripts

| Command | Action |
|---------|--------|
| `pnpm build` | Builds all packages (non-examples first, then examples). [package.json:7-7]() |
| `pnpm build:core` | Builds only the `@zilliz/claude-context-core` package. [package.json:8-8]() |
| `pnpm build:mcp` | Builds only the `@zilliz/claude-context-mcp` package. [package.json:10-10]() |
| `pnpm build:vscode` | Compiles the VS Code extension. [package.json:9-9]() |
| `pnpm dev` | Starts watch mode for all packages concurrently. [package.json:11-11]() |
| `pnpm clean` | Removes build artifacts across the monorepo using `rimraf`. [package.json:15-15]() |

**Sources:** [package.json:6-24]()

### Build Data Flow: Source to Artifacts

This diagram maps source code entry points to their compiled counterparts and illustrates the build tools involved.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace[Source Space]"
        CoreSrc["packages/core/src/context.ts"]
        MCPSrc["packages/mcp/src/index.ts"]
        VSSrc["packages/vscode-extension/src/extension.ts"]
    end

    subgraph "CodeEntitySpace[Artifact Space]"
        CoreDist["packages/core/dist/index.js"]
        MCPDist["packages/mcp/dist/index.js"]
        VSDist["packages/vscode-extension/dist/extension.js"]
    end

    CoreSrc -->|"pnpm build:core"| CoreDist
    MCPSrc -->|"pnpm build:mcp"| MCPDist
    VSSrc -->|"pnpm build:vscode (webpack)"| VSDist

    CoreDist -.->|"alias mapping"| VSDist
    CoreDist -.->|"workspace dependency"| MCPDist
```

**Sources:** [package.json:7-10](), [packages/core/CONTRIBUTING.md:30-30](), [packages/vscode-extension/webpack.config.js:9-15](), [packages/vscode-extension/webpack.config.js:33-38]()

## VS Code Configuration

The repository includes a `.vscode` directory with configurations to streamline development.

### Extension Development

The VS Code extension development workflow is facilitated by specific configuration files:
- **Launch Host**: Pressing `F5` launches the "Run Extension" configuration, which opens a new VS Code window with the local version of the extension loaded via `--extensionDevelopmentPath` [.vscode/launch.json:9-13]().
- **Pre-launch Tasks**: The debugger automatically triggers the `npm: webpack:dev - packages/vscode-extension` task to ensure the extension is compiled before the host starts [.vscode/launch.json:18-18]().
- **Webpack Bundling**: The extension uses Webpack to bundle dependencies, including specific aliases for core modules like `@zilliz/claude-context-core/dist/splitter` [packages/vscode-extension/webpack.config.js:33-38]().

**Sources:** [.vscode/launch.json:1-34](), [packages/vscode-extension/webpack.config.js:1-114]()

### Recommended Extensions

The `.vscode/extensions.json` file suggests installing the following for a consistent experience:
- `dbaeumer.vscode-eslint`: For linting and code quality [.vscode/extensions.json:5-5]().
- `ms-vscode.extension-test-runner`: For running extension tests [.vscode/extensions.json:6-6]().
- `ms-vscode.vscode-typescript-next`: For advanced TypeScript support [.vscode/extensions.json:7-7]().

**Sources:** [.vscode/extensions.json:1-10]()

## Local Testing Workflows

### Testing the VS Code Extension
The extension can be tested in a dedicated host environment using the "Extension Tests" launch configuration [.vscode/launch.json:21-33](). This points to the compiled test suite at `packages/vscode-extension/dist/test/suite/index` [.vscode/launch.json:26-26]().

For pre-production verification, developers can package the extension into a `.vsix` file:
```bash
cd packages/vscode-extension
pnpm run package
code --install-extension semanticcodesearch-xxx.vsix
```
**Sources:** [packages/vscode-extension/CONTRIBUTING.md:83-103]()

### Basic API Usage
The `examples/basic-usage` package provides a direct way to verify the core indexing logic. It uses `tsx` to run TypeScript directly and depends on the core package via the workspace [examples/basic-usage/package.json:7-12]().
```bash
pnpm example:basic
```
**Sources:** [package.json:22-22](), [examples/basic-usage/package.json:1-21]()

## Contributing Guidelines

### Commit Format
The project follows the conventional commit format: `type(scope): description` [CONTRIBUTING.md:105-118]().
- **Types**: `feat`, `fix`, `docs`, `refactor`, `perf`, `chore`.
- **Scopes**: `core`, `vscode`, `mcp`, `examples`, `docs`.

### Pull Request Process
1. Create a feature branch: `git checkout -b feature/name` [CONTRIBUTING.md:124-126]().
2. Make changes and verify with `pnpm build` [CONTRIBUTING.md:132-136]().
3. Commit using conventional format [CONTRIBUTING.md:138-142]().
4. Push and create a PR [CONTRIBUTING.md:144-149]().

**Sources:** [CONTRIBUTING.md:101-150]()

---

# Page: Examples and Usage Patterns

# Examples and Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [examples/README.md](examples/README.md)
- [examples/basic-usage/README.md](examples/basic-usage/README.md)
- [examples/basic-usage/index.ts](examples/basic-usage/index.ts)
- [examples/basic-usage/package.json](examples/basic-usage/package.json)
- [packages/core/src/vectordb/index.ts](packages/core/src/vectordb/index.ts)
- [packages/vscode-extension/src/stubs/milvus-vectordb-stub.js](packages/vscode-extension/src/stubs/milvus-vectordb-stub.js)
- [python/README.md](python/README.md)
- [python/test_endtoend.py](python/test_endtoend.py)
- [python/ts_executor.py](python/ts_executor.py)

</details>



This page provides practical code examples demonstrating direct usage of the `@zilliz/claude-context-core` package API and integration utilities. These examples are intended for developers building custom integrations, programmatic indexing pipelines, or cross-language bridges.

---

## 1. Core Package Programmatic Usage

The `@zilliz/claude-context-core` package provides the fundamental indexing and search functionality. The `examples/basic-usage` directory contains a standalone demonstration of the API.

### 1.1. Basic Initialization and Search
This pattern demonstrates the minimal code required to initialize a `Context` instance and perform semantic search. It highlights the choice between gRPC and RESTful database connections based on the environment and performance requirements.

```typescript
import { 
    Context, 
    MilvusVectorDatabase, 
    MilvusRestfulVectorDatabase,
    AstCodeSplitter 
} from '@zilliz/claude-context-core';
import * as path from 'path';

async function main() {
    // 1. Initialize Vector Database (gRPC is default, REST for restricted environments)
    const useRestfulApi = false;
    const vectorDatabase = useRestfulApi 
        ? new MilvusRestfulVectorDatabase({ address: 'http://localhost:19530' })
        : new MilvusVectorDatabase({ address: 'localhost:19530' });

    // 2. Configure Code Splitter (AST-based for precision)
    const codeSplitter = new AstCodeSplitter(2500, 300);

    // 3. Create Context Orchestrator
    const context = new Context({
        vectorDatabase,
        codeSplitter,
        supportedExtensions: ['.ts', '.js', '.py', '.go', '.rs']
    });

    const codebasePath = path.join(__dirname, '../../');

    // 4. Index the codebase with progress tracking
    const stats = await context.indexCodebase(codebasePath);
    console.log(`Indexed ${stats.indexedFiles} files, ${stats.totalChunks} chunks`);

    // 5. Perform Semantic Search
    const query = 'vector database operations';
    const results = await context.semanticSearch(codebasePath, query, 3, 0.3);
    results.forEach(res => {
        console.log(`File: ${res.relativePath} (Score: ${res.score})`);
    });
}
```

**Sources:** [examples/basic-usage/index.ts:1-54](), [examples/basic-usage/index.ts:68-85](), [examples/basic-usage/package.json:1-21]()

### 1.2. Initialization Flow Diagram
The following diagram maps the Natural Language concepts to the specific Code Entities used during setup.

**Context Initialization Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'I want to index my TypeScript project using Milvus'"]
    end

    subgraph "Code Entity Space"
        Env["envManager.get('MILVUS_ADDRESS')"] --> DBConfig["MilvusConfig / MilvusRestfulConfig"]
        DBConfig --> VDB["MilvusVectorDatabase / MilvusRestfulVectorDatabase"]
        
        SplitterType["'ast' vs 'langchain'"] --> Splitter["AstCodeSplitter / LangChainCodeSplitter"]
        
        VDB --> ContextInit["new Context({...})"]
        Splitter --> ContextInit
        Exts["['.ts', '.js', ...]"] --> ContextInit
    end

    UserReq -.-> ContextInit
```
**Sources:** [examples/basic-usage/index.ts:21-54](), [packages/core/src/vectordb/index.ts:15-16](), [examples/basic-usage/index.ts:1-2]()

---

## 2. Python Bridge Utility

For environments where the primary logic is in Python (e.g., AI evaluation frameworks or data science pipelines), Claude Context provides a `TypeScriptExecutor` bridge. This is primarily used for testing and cross-language integration without rewriting the core logic.

### 2.1. How the Bridge Works
The bridge allows Python to call async TypeScript methods by generating a temporary wrapper script and executing it via `npx ts-node`.

1.  **`TypeScriptExecutor`**: A Python class that manages the lifecycle of the TS execution. [python/ts_executor.py:15-126]()
2.  **Wrapper Generation**: It creates a `.ts` file that imports the target module and calls the requested method using `JSON.stringify` to capture results. [python/ts_executor.py:159-197]()
3.  **Execution**: Uses `subprocess.Popen` to run the code and streams output back to the Python console in real-time, filtering out JSON results from standard logs. [python/ts_executor.py:65-94]()

### 2.2. End-to-End Python Example
The following script demonstrates calling a complete indexing and search workflow from Python using the `testContextEndToEnd` function defined in the TypeScript test suite.

```python
from ts_executor import TypeScriptExecutor
from pathlib import Path

executor = TypeScriptExecutor()

# Configuration for the TS method
config = {
    "openaiApiKey": "sk-...",
    "milvusAddress": "localhost:19530",
    "codebasePath": str(Path("./packages/core/src").absolute()),
    "searchQuery": "embedding creation and vector database configuration"
}

# Call the 'testContextEndToEnd' method inside 'test_context.ts'
result = executor.call_method("./test_context.ts", "testContextEndToEnd", config)

if result.get("success"):
    print(f"Indexed {result['indexStats']['totalChunks']} chunks")
    for item in result['searchResults']:
        print(f"Found: {item['relativePath']} (Score: {item['score']})")
```

**Sources:** [python/test_endtoend.py:17-90](), [python/ts_executor.py:26-37](), [python/README.md:1-68]()

---

## 3. Environment-Specific Patterns

### 3.1. Programmatic Workflow Diagram
This diagram bridges the Natural Language search intent to the internal method calls and data structures across the bridge.

**Semantic Search Execution Flow**
```mermaid
sequenceDiagram
    participant U as "User / Python Script"
    participant E as "TypeScriptExecutor"
    participant C as "Context Class"
    participant V as "VectorDatabase (Milvus)"

    U->>E: "call_method('testContextEndToEnd', config)"
    Note over E: "Generates wrapper.ts"
    E->>C: "context.semanticSearch(path, query)"
    C->>C: "embedding.embed(query)"
    C->>V: "vectorDatabase.search(collection, vector)"
    V-->>C: "returns VectorSearchResult[]"
    C-->>E: "returns SearchResult[] (JSON)"
    E-->>U: "returns Python Dict"
```
**Sources:** [python/ts_executor.py:159-197](), [examples/basic-usage/index.ts:85-98](), [packages/core/src/vectordb/index.ts:1-12]()

### 3.2. RESTful vs. gRPC Patterns
In restricted environments (like the VS Code extension or Chrome extension), gRPC may be unavailable due to dependency constraints or browser limitations.

*   **RESTful Database**: `MilvusRestfulVectorDatabase` is used to communicate over HTTP/REST when gRPC is blocked or unsupported. [examples/basic-usage/index.ts:31-34](), [packages/core/src/vectordb/index.ts:15]()
*   **gRPC Stubs**: To prevent bundling issues in environments like VS Code, the `MilvusVectorDatabase` (gRPC) is replaced with a stub that throws an explicit error, forcing the use of the RESTful implementation. [packages/vscode-extension/src/stubs/milvus-vectordb-stub.js:1-12]()

---

## 4. Usage Summary Table

| Use Case | Recommended Component | Implementation Detail |
| :--- | :--- | :--- |
| **Node.js Backend** | `@zilliz/claude-context-core` | Direct import of `Context` and `MilvusVectorDatabase`. [examples/basic-usage/index.ts:1-3]() |
| **Python / AI Eval** | `TypeScriptExecutor` | Uses `ts-node` bridge to run TS logic from Python. [python/ts_executor.py:15-16]() |
| **Browser / Extension** | `MilvusRestfulVectorDatabase` | Uses HTTP/REST to communicate with Milvus. [examples/basic-usage/index.ts:31-34]() |
| **CLI / Scripting** | `tsx` / `ts-node` | Run examples directly via `pnpm start` or `tsx`. [examples/basic-usage/package.json:6-10]() |

**Sources:** [examples/basic-usage/package.json:1-21](), [python/README.md:1-14](), [examples/basic-usage/index.ts:1-41](), [packages/core/src/vectordb/index.ts:15-16]()

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/mcp_efficiency_analysis_chart.png](assets/mcp_efficiency_analysis_chart.png)
- [evaluation/.python-version](evaluation/.python-version)
- [evaluation/README.md](evaluation/README.md)
- [evaluation/analyze_and_plot_mcp_efficiency.py](evaluation/analyze_and_plot_mcp_efficiency.py)
- [evaluation/case_study/README.md](evaluation/case_study/README.md)
- [evaluation/client.py](evaluation/client.py)
- [evaluation/generate_subset_json.py](evaluation/generate_subset_json.py)
- [evaluation/pyproject.toml](evaluation/pyproject.toml)
- [evaluation/retrieval/__init__.py](evaluation/retrieval/__init__.py)
- [evaluation/retrieval/base.py](evaluation/retrieval/base.py)
- [evaluation/run_evaluation.py](evaluation/run_evaluation.py)
- [packages/core/src/context.abort.test.ts](packages/core/src/context.abort.test.ts)
- [scripts/build-benchmark.js](scripts/build-benchmark.js)

</details>



## Overview

Claude Context provides a comprehensive testing and evaluation infrastructure to ensure indexing accuracy, search relevance, and operational efficiency. The framework includes package-level validation, performance benchmarking, and a specialized Python-based evaluation harness for measuring retrieval quality using the SWE-bench dataset.

For information about the core indexing implementation being tested, see [Core Indexing Engine](). For details about the MCP server functionality being evaluated, see [MCP Server](). For development setup instructions, see [Development Setup]().

## Testing Strategies

### Package-Level Testing

The monorepo structure enables testing at different levels of granularity. The `packages/core` directory utilizes `jest` for unit and integration testing.

| Test Type | Scope | Command | Purpose |
|-----------|-------|---------|---------|
| **Unit Testing** | Core Engine | `pnpm test` | Validates logic for file indexing, ignore patterns, and search isolation. |
| **Type Checking** | All packages | `pnpm typecheck` | Validate TypeScript type correctness across the monorepo. |
| **Linting** | All packages | `pnpm lint` | Enforce code style and catch common errors using ESLint. |
| **Build Validation** | All packages | `pnpm build` | Verify compilation succeeds for Core, MCP, and Extensions. |

### Core Logic Validation
The testing suite includes sophisticated mocks for validating the `Context` class. For instance, tests verify that ignore patterns do not leak between different codebases. 

The suite also includes robust tests for `AbortSignal` support in `packages/core/src/context.abort.test.ts`, ensuring that the `indexCodebase` function correctly throws an `IndexAbortError` and stops processing if a signal is fired mid-indexing [packages/core/src/context.abort.test.ts:4-182]().

**Entity Isolation and Lifecycle Diagram**

```mermaid
graph TD
    subgraph "Testing_Entities"
        TestContext["class Context (under test)"]
        MockDB["createVectorDatabase (Mock)"]
        MockEmbed["class TestEmbedding"]
        MockSplit["class CountingSplitter"]
    end

    subgraph "Logic_Verification"
        AbortCheck["IndexAbortError"]
        BatchFlush["Skip final-batch flush"]
        SignalCheck["controller.signal"]
    end

    TestContext --> MockDB
    TestContext --> MockEmbed
    TestContext --> MockSplit
    
    TestContext -- "rejects with" --> AbortCheck
    SignalCheck -- "monitors" --> TestContext
    AbortCheck -- "triggers" --> BatchFlush
    
    MockDB -- "verify insert() not called after abort" --> TestContext
```

Sources: [packages/core/src/context.abort.test.ts:4-182](), [packages/core/src/context.abort.test.ts:33-54]()

## Benchmarking Tools

### Build Performance Benchmark

The repository includes a dedicated benchmarking utility, `scripts/build-benchmark.js`, for measuring build times across all packages. It tracks performance history in `build-benchmark.json` [scripts/build-benchmark.js:12]().

Key functions in the benchmark script:
- `measureBuildTime(command, description)`: Executes a build command via `execSync` and records duration in milliseconds [scripts/build-benchmark.js:14-32]().
- `saveBenchmark(results)`: Persists the last 10 benchmark runs to a JSON file for regression tracking [scripts/build-benchmark.js:34-60]().

Sources: [scripts/build-benchmark.js:1-95]()

## Performance Evaluation Framework

The evaluation framework measures the efficiency and effectiveness of Claude Context MCP compared to traditional grep-only approaches. It utilizes a Python-based harness to quantify improvements in token efficiency and retrieval quality [evaluation/README.md:3-7]().

### Python Evaluation Harness Architecture

The framework uses `langgraph` and `langchain` to implement a ReAct agent that can utilize MCP tools [evaluation/README.md:11](). The `Evaluator` class orchestrates the agent's execution and metrics collection [evaluation/client.py:10-23]().

**Evaluation System Diagram**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserQuery["SWE-bench Problem Statement"]
        ConvSummary["extract_conversation_summary"]
    end

    subgraph "Code_Entity_Space"
        EvaluatorClass["class Evaluator"]
        AsyncRun["Evaluator.async_run"]
        ReactAgent["create_react_agent"]
        ToolHandlers["MCP Tools (search_code, index_codebase)"]
    end

    UserQuery --> EvaluatorClass
    EvaluatorClass --> AsyncRun
    AsyncRun --> ReactAgent
    ReactAgent --> ToolHandlers
    AsyncRun --> ConvSummary
    AsyncRun -- "calculate_total_tokens" --> TokenStats["Token Usage Metrics"]
```

Sources: [evaluation/client.py:10-48](), [evaluation/README.md:11-17](), [evaluation/pyproject.toml:7-15]()

### SWE-bench Evaluation Strategy

The evaluation uses a curated subset of the `SWE-bench_Verified` dataset, specifically targeting instances that represent typical coding tasks [evaluation/README.md:13](). The subset generation is handled by `generate_subset_json.py`, which filters for "15 min - 1 hour" difficulty and exactly 2 patch files [evaluation/generate_subset_json.py:26-48]().

| Component | Detail |
|-----------|--------|
| **Dataset Selection** | 30 instances filtered for 15-60 minute difficulty and exactly 2 file modifications [evaluation/README.md:13](). |
| **Model** | GPT-4o-mini (default for cost-efficiency) [evaluation/README.md:15](). |
| **Statistical Method** | 3 independent runs per method (6 total) for statistical reliability [evaluation/README.md:17](). |
| **Metrics** | Token usage, tool calls, Precision, Recall, and F1-score [evaluation/README.md:17](). |

### Key Evaluation Results

The evaluation demonstrates that adding Claude Context MCP to a baseline agent significantly improves efficiency while maintaining comparable retrieval quality [evaluation/README.md:21-28]().

| Metric | Baseline (Grep Only) | With Claude Context MCP | Improvement |
|--------|---------------------|--------------------------|-------------|
| **Average F1-Score** | 0.40 | 0.40 | Comparable |
| **Average Token Usage** | 73,373 | 44,449 | **-39.4%** |
| **Average Tool Calls** | 8.3 | 5.3 | **-36.3%** |

Sources: [evaluation/README.md:21-35](), [evaluation/analyze_and_plot_mcp_efficiency.py:136-216]()

## Case Studies

The framework includes detailed case studies comparing the "Grep-only" method vs the "Grep + Semantic Search" method [evaluation/case_study/README.md:1-5]().

### Common Findings
- **Why Grep Fails**: Information overload, lack of semantic understanding, and inefficient navigation through literal matches [evaluation/case_study/README.md:20-25]().
- **How Semantic Search Wins**: Intelligent filtering, conceptual understanding of code relationships, and direct targeting of relevant sections [evaluation/case_study/README.md:27-32]().

### Selected Cases
- **Django 14170**: Query optimization in `YearLookup` breaks filtering [evaluation/case_study/README.md:7]().
- **Pydata Xarray 6938**: `.swap_dims()` can modify original object [evaluation/case_study/README.md:8]().

**Case Study Comparison Diagram**

```mermaid
graph TD
    subgraph "Grep_Only_Path"
        GrepSearch["search_text('literal_string')"]
        Overload["Information Overload"]
        ContextLoss["Context Loss"]
    end

    subgraph "Semantic_Search_Path"
        SemanSearch["search_code('conceptual_query')"]
        Targeted["Intelligent Filtering"]
        Conceptual["Conceptual Understanding"]
    end

    Issue["GitHub Issue Statement"] --> GrepSearch
    Issue --> SemanSearch
    GrepSearch --> Overload
    Overload --> ContextLoss
    SemanSearch --> Targeted
    Targeted --> Conceptual
```

Sources: [evaluation/case_study/README.md:1-32]()

## Implementation Details

### Evaluator Class
The `Evaluator` class in `evaluation/client.py` orchestrates the interaction between the LLM and the tools [evaluation/client.py:10]().
- `__init__`: Initializes the `langgraph` ReAct agent with provided tools [evaluation/client.py:13-23]().
- `async_run`: Executes the query via `agent.ainvoke` and extracts conversation summaries, token usage, and tool statistics [evaluation/client.py:32-48]().
- `run`: Synchronous wrapper for `async_run` using `asyncio.run` [evaluation/client.py:50-62]().

### Analysis and Plotting
The `analyze_and_plot_mcp_efficiency.py` script aggregates results across multiple runs [evaluation/analyze_and_plot_mcp_efficiency.py:54-133](). It calculates:
- **F1-Score**: Harmonic mean of precision and recall for retrieved files, calculated after normalizing paths [evaluation/analyze_and_plot_mcp_efficiency.py:23-51]().
- **Token Usage**: Normalized averages (in thousands of tokens) [evaluation/analyze_and_plot_mcp_efficiency.py:151-154]().
- **Tool Call Counts**: Average number of tool invocations per instance [evaluation/analyze_and_plot_mcp_efficiency.py:155-156]().

## Running the Evaluation

To reproduce the results or evaluate new changes:

1. **Environment Setup**:
   The Python environment requires Python >= 3.10 [evaluation/pyproject.toml:6](). Dependencies are managed via `uv` [evaluation/README.md:59-63]().
   ```bash
   cd evaluation
   uv sync
   source .venv/bin/activate
   ```
2. **Configuration**:
   Set `OPENAI_API_KEY`, `MILVUS_ADDRESS`, and `GITHUB_TOKEN` [evaluation/README.md:68-78]().
3. **Execution**:
   - Generate dataset: `python generate_subset_json.py` [evaluation/README.md:82]().
   - Run baseline: `python run_evaluation.py --retrieval_types grep --output_dir retrieval_results_grep` [evaluation/README.md:87]().
   - Run enhanced: `python run_evaluation.py --retrieval_types cc,grep --output_dir retrieval_results_both` [evaluation/README.md:92]().
4. **Analysis**:
   Run `python analyze_and_plot_mcp_efficiency.py` to generate charts and summaries [evaluation/README.md:97]().

Sources: [evaluation/README.md:53-99](), [evaluation/client.py:1-63](), [evaluation/pyproject.toml:1-24]()

---

# Page: Configuration and Troubleshooting

# Configuration and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/README.md](docs/README.md)
- [docs/getting-started/environment-variables.md](docs/getting-started/environment-variables.md)
- [docs/getting-started/quick-start.md](docs/getting-started/quick-start.md)
- [docs/troubleshooting/faq.md](docs/troubleshooting/faq.md)

</details>



This page provides an overview of configuration options and troubleshooting procedures for Claude Context across all deployment scenarios. It covers the configuration lifecycle from environment variables to runtime initialization, common troubleshooting workflows, and debugging techniques.

For detailed reference information on specific topics, see:
- **Environment Variables and Configuration** — Complete reference of all configuration variables: [Environment Variables and Configuration](#6.1)
- **Deployment Topologies** — Different deployment patterns and their trade-offs: [Deployment Topologies](#6.2)
- **FAQ and Common Issues** — Frequently asked questions and solutions: [FAQ and Common Issues](#6.3)

## Configuration Overview

Claude Context uses environment variables as the primary configuration mechanism across all packages. Configuration flows from environment variables through package-specific configuration managers to the core library components. To simplify setup across multiple MCP clients, a global configuration file is supported at `~/.context/.env` [[docs/getting-started/environment-variables.md:3-11]]().

### Configuration Architecture

The following diagram maps the flow from user-defined configuration sources to the internal code entities that consume them.

"Natural Language to Code Entity Space: Configuration Flow"
```mermaid
graph TB
    subgraph "Configuration_Sources"
        EnvVars["Environment Variables<br/>(process.env)"]
        GlobalEnv["~/.context/.env<br/>(Global Config File)"]
        MCPConfig["MCP Client Config Files<br/>(e.g., cursor.json, claude_desktop_config.json)"]
    end
    
    subgraph "MCP_Server_Package"
        MCPConfigMgr["packages/mcp/src/config.ts<br/>loadConfig()"]
    end
    
    subgraph "VS_Code_Extension_Package"
        VSCodeConfigMgr["packages/vscode-extension/src/config/ConfigManager.ts<br/>getConfig()"]
    end
    
    subgraph "Core_Library"
        Context["packages/core/src/context.ts<br/>class Context"]
        
        EmbeddingFactory["Embedding Providers<br/>(packages/core/src/embedding/)"]
        OpenAI["openai-embedding.ts"]
        Voyage["voyageai-embedding.ts"]
        Gemini["gemini-embedding.ts"]
        Ollama["ollama-embedding.ts"]
        
        VectorDBFactory["Vector Database<br/>(packages/core/src/vector-index/)"]
        Milvus["milvus-vector-db.ts"]
    end
    
    EnvVars --> MCPConfigMgr
    GlobalEnv --> MCPConfigMgr
    MCPConfig --> MCPConfigMgr
    
    EnvVars --> VSCodeConfigMgr
    
    MCPConfigMgr --> Context
    VSCodeConfigMgr --> Context
    
    Context --> EmbeddingFactory
    EmbeddingFactory --> OpenAI
    EmbeddingFactory --> Voyage
    EmbeddingFactory --> Gemini
    EmbeddingFactory --> Ollama
    
    Context --> VectorDBFactory
    VectorDBFactory --> Milvus
```
**Sources:** [[docs/getting-started/environment-variables.md:3-17]](), [[.env.example:1-8]](), [[docs/getting-started/environment-variables.md:33-41]](), [[docs/README.md:14-17]]()

### Configuration Priority
When multiple configuration sources are present, the system resolves them in the following order:
1. **Process Environment Variables** (highest priority) [[docs/getting-started/environment-variables.md:14]]()
2. **Global Configuration File** (`~/.context/.env`) [[docs/getting-started/environment-variables.md:15]]()
3. **Default Values** (lowest priority) [[docs/getting-started/environment-variables.md:16]]()

## Required vs Optional Configuration

### Minimal Configuration
The absolute minimum configuration required depends on your chosen `EMBEDDING_PROVIDER`.

| Variable | Required For | Default |
|----------|--------------|---------|
| `EMBEDDING_PROVIDER` | All | `OpenAI` [[docs/getting-started/environment-variables.md:23]]() |
| `OPENAI_API_KEY` | OpenAI | Required [[docs/getting-started/environment-variables.md:25]]() |
| `MILVUS_TOKEN` | Zilliz Cloud | Recommended [[docs/getting-started/environment-variables.md:48]]() |
| `MILVUS_ADDRESS` | Local Milvus | Required if no token [[docs/getting-started/environment-variables.md:49]]() |

**Sources:** [[docs/getting-started/environment-variables.md:18-50]](), [[.env.example:13-70]]()

### Advanced Tuning
For high-performance or specialized environments, the following variables can be adjusted:

| Variable | Description | Default |
|----------|-------------|---------|
| `EMBEDDING_BATCH_SIZE` | Chunks processed per API call | `100` [[docs/getting-started/environment-variables.md:63]]() |
| `HYBRID_MODE` | Enable BM25 + Dense vector search | `true` [[docs/getting-started/environment-variables.md:62]]() |
| `SPLITTER_TYPE` | `ast` or `langchain` | `ast` [[docs/getting-started/environment-variables.md:64]]() |
| `CUSTOM_EXTENSIONS` | Comma-separated list (e.g., `.vue,.svelte`) | None [[docs/getting-started/environment-variables.md:83-85]]() |
| `CUSTOM_IGNORE_PATTERNS`| Additional ignore patterns | None [[docs/getting-started/environment-variables.md:87-89]]() |
| `CODE_CHUNKS_COLLECTION_NAME_OVERRIDE` | Custom prefix for collections | None [[docs/getting-started/environment-variables.md:67]]() |

**Sources:** [[docs/getting-started/environment-variables.md:59-67]](), [[.env.example:19-21]](), [[.env.example:73-92]]()

## Common Deployment Patterns

### Pattern 1: Cloud-Managed (Standard)
Uses managed services for both embeddings and vector storage.
```bash
EMBEDDING_PROVIDER=OpenAI
OPENAI_API_KEY=sk-...
MILVUS_TOKEN=your-zilliz-api-key
```
**Sources:** [[docs/getting-started/environment-variables.md:73-83]](), [[docs/getting-started/quick-start.md:17-25]]()

### Pattern 2: Fully Local
Uses Ollama for local embeddings and a local Milvus instance.
```bash
EMBEDDING_PROVIDER=Ollama
EMBEDDING_MODEL=nomic-embed-text
OLLAMA_HOST=http://localhost:11434
MILVUS_ADDRESS=localhost:19530
```
**Sources:** [[docs/troubleshooting/faq.md:17-32]](), [[docs/getting-started/environment-variables.md:51-56]]()

## Troubleshooting Workflow

### Diagnostic Decision Tree
The following diagram outlines the logical flow for diagnosing common system failures.

"Code Entity Space: Troubleshooting and Diagnostics"
```mermaid
flowchart TD
    Start([Issue Detected]) --> Category{Issue Category}
    
    Category -->|Indexing Fails| CheckFiles[Check File Rules<br/>docs/dive-deep/file-inclusion-rules.md]
    Category -->|No Search Results| CheckSearch[Check Search Logic<br/>packages/core/src/context.ts]
    Category -->|Status Stale| CheckSnapshot[Check Snapshot Metadata<br/>get_indexing_status]

    CheckFiles --> CheckIgnore{Is file ignored?}
    CheckIgnore -->|Yes| ModifyIgnore[Adjust CUSTOM_IGNORE_PATTERNS]
    CheckIgnore -->|No| CheckEmbed[Check Embedding Provider API]

    CheckSearch --> CheckHybrid{HYBRID_MODE enabled?}
    CheckHybrid -->|Yes| CheckMilvus[Verify Milvus Collection State]
    CheckHybrid -->|No| EnableHybrid[Set HYBRID_MODE=true]

    CheckSnapshot -->|0 Files| ClearIdx[Run clear_index & re-index]
    CheckSnapshot -->|Low Progress| Wait[Wait for Phase Transition]
```
**Sources:** [[docs/troubleshooting/faq.md:50-76]](), [[docs/getting-started/environment-variables.md:62-67]](), [[.env.example:91-92]]()

### Quick Fixes
*   **Progress Indicators:** `get_indexing_status` is phase-based. It may jump to 10% quickly once setup is complete [[docs/troubleshooting/faq.md:50-62]]().
*   **Stale Metadata:** If `get_indexing_status` shows 0 files for a completed codebase, run `clear_index` and re-index to refresh snapshot metadata [[docs/troubleshooting/faq.md:64-76]]().
*   **API Key Validation:** Ensure keys are correctly set in `~/.context/.env` to avoid per-client configuration errors [[docs/getting-started/environment-variables.md:3-11]]().
*   **Batch Size Issues:** If hitting rate limits, decrease `EMBEDDING_BATCH_SIZE` (e.g., to `50`) [[.env.example:19-21]]().
*   **File Inclusion:** Final indexed files are determined by `(Supported Extensions) - (Ignore Patterns)`. Use `CUSTOM_EXTENSIONS` to add niche file types [[docs/troubleshooting/faq.md:3-15]]().
*   **Collection Limits:** Adjust `MILVUS_COLLECTION_LIMIT_CHECK_TIMEOUT_MS` if gRPC pre-checks time out on slow connections [[docs/getting-started/environment-variables.md:50]]().

**Sources:** [[docs/troubleshooting/faq.md:1-76]](), [[docs/getting-started/environment-variables.md:50-67]](), [[.env.example:19-21]]()

## Next Steps

For detailed deep-dives into configuration and specific error resolutions, refer to the child pages:

- **[Environment Variables and Configuration](#6.1)** — Detailed list of every supported variable and its effect.
- **[Deployment Topologies](#6.2)** — Architecture diagrams and setup guides for Cloud, Local, and Hybrid modes.
- **[FAQ and Common Issues](#6.3)** — Solutions for specific error messages like "Collection limit reached" or "Authentication failed".

---

# Page: Environment Variables and Configuration

# Environment Variables and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/README.md](docs/README.md)
- [docs/getting-started/environment-variables.md](docs/getting-started/environment-variables.md)
- [packages/core/src/splitter/langchain-splitter.ts](packages/core/src/splitter/langchain-splitter.ts)
- [packages/core/src/utils/env-manager.ts](packages/core/src/utils/env-manager.ts)
- [packages/core/src/vectordb/zilliz-utils.ts](packages/core/src/vectordb/zilliz-utils.ts)
- [packages/mcp/src/config.ts](packages/mcp/src/config.ts)
- [packages/mcp/src/embedding.ts](packages/mcp/src/embedding.ts)
- [packages/mcp/src/utils.ts](packages/mcp/src/utils.ts)

</details>



This page provides a comprehensive reference for all environment variables and configuration options used throughout Claude Context. It covers configuration for the MCP server, VS Code extension, and direct core library usage.

For information about different deployment topologies and their trade-offs, see [6.2 Deployment Topologies](). For troubleshooting configuration issues, see [6.3 FAQ and Common Issues]().

## Configuration Overview

Claude Context supports configuration through environment variables, which are consumed by different components in the system. The configuration system is designed to be flexible, supporting both cloud-managed and fully local deployments. A global configuration file at `~/.context/.env` is supported to simplify setup across different MCP clients [docs/getting-started/environment-variables.md:3-10]().

### Configuration Priority
1. **Process Environment Variables** (highest) [docs/getting-started/environment-variables.md:14]()
2. **Global Configuration File** (`~/.context/.env`) [docs/getting-started/environment-variables.md:15]()
3. **Default Values** (lowest) [docs/getting-started/environment-variables.md:16]()

### Data Flow and Code Entities

The following diagram bridges the natural language configuration concepts to the specific code entities that process them.

"Natural Language Configuration to Code Entity Space"
```mermaid
graph TB
    subgraph "Configuration_Sources"
        EnvVars["Environment_Variables<br/>(process.env)"]
        GlobalEnv["~/.context/.env<br/>(Global_Config_File)"]
    end
    
    subgraph "Core_Orchestration"
        EnvMgr["EnvManager.get()<br/>[packages/core/src/utils/env-manager.ts]"]
        McpConfig["createMcpConfig()<br/>[packages/mcp/src/config.ts]"]
    end
    
    subgraph "Provider_Factories"
        EmbedFactory["createEmbeddingInstance()<br/>[packages/mcp/src/embedding.ts]"]
        ClusterMgr["ClusterManager<br/>[packages/core/src/vectordb/zilliz-utils.ts]"]
    end

    EnvVars --> EnvMgr
    GlobalEnv --> EnvMgr
    EnvMgr --> McpConfig
    
    McpConfig --> EmbedFactory
    McpConfig --> ClusterMgr
    
    EmbedFactory --> Context["Context_class<br/>[packages/core/src/context.ts]"]
```
**Sources:** [packages/core/src/utils/env-manager.ts:17-41](), [packages/mcp/src/config.ts:136-170](), [packages/core/src/vectordb/zilliz-utils.ts:100-112]()

## Environment Variable Reference

### Embedding Provider Configuration
These variables control which embedding service is used and how it's accessed.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `EMBEDDING_PROVIDER` | No | `OpenAI` | Provider: `OpenAI`, `VoyageAI`, `Gemini`, `Ollama`, `OpenRouter` [packages/mcp/src/config.ts:153]() |
| `EMBEDDING_MODEL` | No | Provider-specific | Universal model name variable [docs/getting-started/environment-variables.md:24]() |
| `OPENAI_API_KEY` | For OpenAI | - | Required for OpenAI provider [packages/mcp/src/config.ts:156]() |
| `OPENAI_BASE_URL` | No | `https://api.openai.com/v1` | Custom endpoint for OpenAI-compatible services [packages/mcp/src/config.ts:157]() |
| `VOYAGEAI_API_KEY` | For VoyageAI | - | Required for VoyageAI provider [packages/mcp/src/config.ts:158]() |
| `GEMINI_API_KEY` | For Gemini | - | Required for Gemini provider [packages/mcp/src/config.ts:159]() |
| `GEMINI_BASE_URL` | No | Google Default | Custom Gemini API endpoint [packages/mcp/src/config.ts:160]() |
| `OPENROUTER_API_KEY` | For OpenRouter | - | Required for OpenRouter provider [packages/mcp/src/config.ts:162]() |
| `OLLAMA_HOST` | For Ollama | `http://127.0.0.1:11434` | Ollama server URL [docs/getting-started/environment-variables.md:55]() |
| `OLLAMA_MODEL` | No | - | Alternative to `EMBEDDING_MODEL` for Ollama; takes priority over `EMBEDDING_MODEL` for Ollama provider [packages/mcp/src/config.ts:104-108]() |
| `OLLAMA_DIMENSION` | No | - | Optional dimension override for Ollama embeddings [packages/mcp/src/config.ts:20]() |
| `EMBEDDING_DIMENSION` | No | - | General optional dimension override [packages/mcp/src/config.ts:141]() |

**Sources:** [packages/mcp/src/config.ts:84-119](), [docs/getting-started/environment-variables.md:20-30](), [packages/mcp/src/config.ts:136-165](), [packages/mcp/src/embedding.ts:5-79]()

### Vector Database Configuration
These variables configure the connection to Milvus or Zilliz Cloud.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MILVUS_TOKEN` | Yes | - | Zilliz Personal API Key or Milvus token [docs/getting-started/environment-variables.md:48]() |
| `MILVUS_ADDRESS` | No | Auto-resolved | Milvus server address. Optional when using Zilliz Personal API Key [docs/getting-started/environment-variables.md:49]() |
| `MILVUS_COLLECTION_LIMIT_CHECK_TIMEOUT_MS` | No | `15000` | Timeout for gRPC pre-check in `checkCollectionLimit()` [docs/getting-started/environment-variables.md:50]() |
| `CODE_CHUNKS_COLLECTION_NAME_OVERRIDE` | No | - | Custom prefix for collection names [docs/getting-started/environment-variables.md:67]() |
| `ZILLIZ_BASE_URL` | No | `https://api.cloud.zilliz.com` | Base URL for Zilliz Cloud API [packages/core/src/vectordb/zilliz-utils.ts:106]() |

**Sources:** [packages/mcp/src/config.ts:145-146](), [docs/getting-started/environment-variables.md:45-50](), [packages/core/src/vectordb/zilliz-utils.ts:100-112]()

### Advanced Configuration
These variables control indexing behavior and search capabilities.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `HYBRID_MODE` | No | `true` | Enable BM25 + dense vector search [docs/getting-started/environment-variables.md:62]() |
| `EMBEDDING_BATCH_SIZE` | No | `100` | Number of chunks processed per batch [docs/getting-started/environment-variables.md:63]() |
| `SPLITTER_TYPE` | No | `ast` | Code splitter: `ast` (tree-sitter) or `langchain` [docs/getting-started/environment-variables.md:64]() |
| `CUSTOM_EXTENSIONS` | No | - | Comma-separated list (e.g., `.vue,.svelte`) [docs/getting-started/environment-variables.md:65]() |
| `CUSTOM_IGNORE_PATTERNS` | No | - | Comma-separated ignore rules [docs/getting-started/environment-variables.md:66]() |

**Sources:** [docs/getting-started/environment-variables.md:59-70](), [.env.example:73-93]()

## Provider-Specific Implementation Details

### Embedding Provider Logic
The `getEmbeddingModelForProvider` function handles the selection logic, prioritizing provider-specific variables where necessary (e.g., `OLLAMA_MODEL` for Ollama).

"Embedding Provider and Model Selection Flow"
```mermaid
graph LR
    subgraph "Selection_Logic_[packages/mcp/src/config.ts]"
        GetModel["getEmbeddingModelForProvider(provider)"]
        DefaultModel["getDefaultModelForProvider(provider)"]
    end

    subgraph "Core_Implementations"
        OAI["OpenAIEmbedding<br/>[packages/core/src/embedding/openai-embedding.ts]"]
        VAI["VoyageAIEmbedding<br/>[packages/core/src/embedding/voyageai-embedding.ts]"]
        GEM["GeminiEmbedding<br/>[packages/core/src/embedding/gemini-embedding.ts]"]
        OLL["OllamaEmbedding<br/>[packages/core/src/embedding/ollama-embedding.ts]"]
    end

    GetModel -- "Provider: OpenAI" --> OAI
    GetModel -- "Provider: VoyageAI" --> VAI
    GetModel -- "Provider: Gemini" --> GEM
    GetModel -- "Provider: Ollama" --> OLL
    
    DefaultModel -.-> GetModel
```
**Sources:** [packages/mcp/src/config.ts:84-119](), [packages/mcp/src/embedding.ts:5-80]()

### Model Defaults
If `EMBEDDING_MODEL` is not provided, the system uses the following defaults via `getDefaultModelForProvider`:
- **OpenAI**: `text-embedding-3-small` [packages/mcp/src/config.ts:86-87]()
- **VoyageAI**: `voyage-code-3` [packages/mcp/src/config.ts:88-89]()
- **Gemini**: `gemini-embedding-001` [packages/mcp/src/config.ts:90-91]()
- **OpenRouter**: `openai/text-embedding-3-small` [packages/mcp/src/config.ts:92-93]()
- **Ollama**: `nomic-embed-text` [packages/mcp/src/config.ts:94-95]()

## State and Snapshot Configuration

The MCP server maintains persistent state in `~/.context/mcp-codebase-snapshot.json`. This file tracks the status of indexed codebases using two formats:

### Snapshot Format Versions
- **V1 (Legacy)**: Simple lists of `indexedCodebases` and `indexingCodebases` [packages/mcp/src/config.ts:28-32]().
- **V2 (Structured)**: Detailed mapping of paths to `CodebaseInfo` objects, including status (`indexing`, `indexed`, `indexfailed`), file counts, and error messages [packages/mcp/src/config.ts:51-72]().

### Configuration Management
The `EnvManager` class in the core package handles the logic for resolving configuration values. It prioritizes `process.env` before falling back to the global `.env` file located at `os.homedir() + '/.context/.env'` [packages/core/src/utils/env-manager.ts:9-21]().

**Sources:** [packages/mcp/src/config.ts:27-81](), [packages/core/src/utils/env-manager.ts:5-41]()

## Configuration Examples

### Global .env File (`~/.context/.env`)
```bash
# Core Provider
EMBEDDING_PROVIDER=OpenAI
OPENAI_API_KEY=sk-your-key
EMBEDDING_MODEL=text-embedding-3-small

# Vector DB
MILVUS_TOKEN=your-zilliz-api-key
MILVUS_ADDRESS=your-zilliz-cloud-public-endpoint

# Processing
HYBRID_MODE=true
EMBEDDING_BATCH_SIZE=100
SPLITTER_TYPE=ast
```
**Sources:** [docs/getting-started/environment-variables.md:72-83](), [.env.example:1-93]()

### Ollama Local Setup
```bash
EMBEDDING_PROVIDER=Ollama
OLLAMA_MODEL=nomic-embed-text
OLLAMA_HOST=http://localhost:11434
MILVUS_ADDRESS=127.0.0.1:19530
MILVUS_TOKEN=default # Local Milvus usually doesn't require token
```
**Sources:** [packages/mcp/src/config.ts:104-108](), [docs/getting-started/environment-variables.md:52-57]()

---

# Page: Deployment Topologies

# Deployment Topologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/signup_and_get_apikey.png](assets/signup_and_get_apikey.png)
- [assets/zilliz_cloud_dashboard.jpeg](assets/zilliz_cloud_dashboard.jpeg)
- [packages/core/src/vectordb/milvus-restful-vectordb.ts](packages/core/src/vectordb/milvus-restful-vectordb.ts)
- [packages/core/src/vectordb/milvus-vectordb.ts](packages/core/src/vectordb/milvus-vectordb.ts)
- [packages/core/src/vectordb/types.ts](packages/core/src/vectordb/types.ts)
- [packages/mcp/src/config.ts](packages/mcp/src/config.ts)
- [packages/mcp/src/embedding.ts](packages/mcp/src/embedding.ts)
- [packages/mcp/src/utils.ts](packages/mcp/src/utils.ts)

</details>



This document describes the different deployment architectures available for Claude Context and how to configure each one. It covers the network topology, infrastructure requirements, address resolution logic, and configuration patterns for running Claude Context in various environments.

## Overview

Claude Context supports four primary deployment topologies, each offering different trade-offs between ease of setup, cost, privacy, and infrastructure control. All topologies use the same core indexing engine from `@zilliz/claude-context-core` but differ in where embedding generation and vector storage occur.

| Topology | Embedding Location | Vector Storage | Complexity | Privacy | Cost |
|----------|-------------------|----------------|------------|---------|------|
| **Cloud-Managed** | Cloud API (OpenAI/VoyageAI/Gemini) | Zilliz Cloud | Low | Medium | Pay-per-use |
| **Hybrid Local Embeddings** | Local (Ollama) | Zilliz Cloud | Medium | High | Infrastructure + Zilliz |
| **Fully Local** | Local (Ollama) | Local Milvus | High | Highest | Infrastructure only |
| **Browser Extension** | Cloud API | Milvus REST API | Medium | Medium | Pay-per-use |

Sources: [packages/mcp/src/config.ts:7-25](), [packages/core/src/vectordb/milvus-vectordb.ts:23-50]()

---

## Topology 1: Cloud-Managed (Recommended)

### Architecture

```mermaid
graph TB
    subgraph "Developer_Machine"
        Assistant["AI_Coding_Assistant<br/>(Claude Code, Cursor, etc.)"]
        MCP["MCP_Server_Process<br/>@zilliz/claude-context-mcp<br/>packages/mcp/src/index.ts"]
        Core["@zilliz/claude-context-core<br/>Context_Class"]
    end
    
    subgraph "Cloud_Services"
        subgraph "Embedding_Providers"
            OpenAI["OpenAIEmbedding<br/>packages/core/src/embeddings/openai-embedding.ts"]
            VoyageAI["VoyageAIEmbedding<br/>packages/core/src/embeddings/voyageai-embedding.ts"]
            Gemini["GeminiEmbedding<br/>packages/core/src/embeddings/gemini-embedding.ts"]
        end
        
        Zilliz["Zilliz_Cloud<br/>MilvusVectorDatabase<br/>packages/core/src/vectordb/milvus-vectordb.ts"]
    end
    
    Assistant -->|"stdio_transport"| MCP
    MCP --> Core
    Core -->|"embedBatch()"| OpenAI
    Core -->|"embedBatch()"| VoyageAI
    Core -->|"embedBatch()"| Gemini
    Core -->|"MilvusClient"| Zilliz
```

**Cloud-Managed Deployment Architecture**

This topology routes all external operations through cloud APIs with no local infrastructure requirements beyond Node.js. It uses the `MilvusClient` from `@zilliz/milvus2-sdk-node` to communicate with Zilliz Cloud [packages/core/src/vectordb/milvus-vectordb.ts:43-50]().

### Configuration

**Environment Variables:**
```bash
# Required
OPENAI_API_KEY=sk-...                    # For OpenAI embedding provider
MILVUS_TOKEN=your-zilliz-cloud-api-key   # Zilliz Cloud API key

# Optional - customize embedding provider
EMBEDDING_PROVIDER=OpenAI                # Default provider (OpenAI, VoyageAI, Gemini, OpenRouter)
```

Sources: [packages/mcp/src/config.ts:136-165](), [packages/core/src/vectordb/milvus-vectordb.ts:40-50]()

### Address Resolution Logic

In this topology, users often only provide a `MILVUS_TOKEN`. The system automatically resolves the cluster endpoint using the `ClusterManager.getAddressFromToken` utility within the `MilvusVectorDatabase` class [packages/core/src/vectordb/milvus-vectordb.ts:60-62]().

```mermaid
sequenceDiagram
    participant Config as MilvusConfig
    participant DB as MilvusVectorDatabase
    participant Utils as ClusterManager
    
    DB->>DB: resolveAddress()
    Note over DB: Check if address is missing but token exists
    DB->>Utils: getAddressFromToken(token)
    Utils-->>DB: "https://in03-xxx.aws-us-west-2.zillizcloud.com"
    DB->>DB: initializeClient(resolvedAddress)
```

Sources: [packages/core/src/vectordb/milvus-vectordb.ts:56-69](), [packages/core/src/vectordb/milvus-restful-vectordb.ts:93-106]()

---

## Topology 2: Hybrid (Local Embeddings)

### Architecture

```mermaid
graph TB
    subgraph "Developer_Machine"
        Assistant["AI_Coding_Assistant"]
        MCP["MCP_Server_Process"]
        Core["Context_Class"]
        Ollama["OllamaEmbedding<br/>packages/core/src/embeddings/ollama-embedding.ts<br/>localhost:11434"]
    end
    
    subgraph "Cloud_Services"
        Zilliz["Zilliz_Cloud<br/>MilvusVectorDatabase"]
    end
    
    Assistant --> MCP
    MCP --> Core
    Core -->|"HTTP_POST_/api/embeddings"| Ollama
    Core -->|"gRPC_MilvusClient"| Zilliz
```

**Hybrid Topology: Local Embeddings with Cloud Storage**

This topology keeps embedding generation local for privacy while leveraging managed cloud storage for vectors. This is ideal for users who want to avoid sending code to embedding provider APIs [packages/mcp/src/embedding.ts:65-75]().

### Configuration

**Environment Variables:**
```bash
# Embedding provider
EMBEDDING_PROVIDER=Ollama
OLLAMA_HOST=http://127.0.0.1:11434
EMBEDDING_MODEL=nomic-embed-text

# Vector database
MILVUS_TOKEN=your-zilliz-cloud-api-key
```

**Ollama Setup:**
The `OllamaEmbedding` class expects the Ollama server to be reachable at the configured `ollamaHost` [packages/mcp/src/embedding.ts:66-71]().

Sources: [packages/mcp/src/config.ts:102-108](), [packages/core/src/vectordb/milvus-vectordb.ts:13-19]()

---

## Topology 3: Fully Local

### Architecture

```mermaid
graph TB
    subgraph "Developer_Machine"
        Assistant["AI_Coding_Assistant"]
        MCP["MCP_Server"]
        Core["Context_Class"]
        
        subgraph "Local_Infrastructure"
            Ollama["OllamaEmbedding<br/>packages/core/src/embeddings/ollama-embedding.ts"]
            Milvus["Milvus_Standalone<br/>MilvusVectorDatabase<br/>Port_19530_(gRPC)"]
        end
    end
    
    Assistant --> MCP
    MCP --> Core
    Core -->|"embedBatch()"| Ollama
    Core -->|"MilvusClient"| Milvus
```

**Fully Local Topology: Complete On-Premises Deployment**

This topology runs all components locally with no external dependencies, providing maximum data control and privacy.

### Configuration

**Environment Variables:**
```bash
# Embedding provider
EMBEDDING_PROVIDER=Ollama
EMBEDDING_MODEL=nomic-embed-text

# Vector database
MILVUS_ADDRESS=127.0.0.1:19530
MILVUS_TOKEN=root:Milvus                # Default Milvus credentials
```

Sources: [packages/mcp/src/config.ts:142-145](), [packages/core/src/vectordb/milvus-vectordb.ts:40-50]()

---

## Topology 4: Browser Extension Deployment

### Architecture

```mermaid
graph TB
    subgraph "Browser_Runtime"
        Extension["ChromeExtension<br/>packages/chrome-extension"]
        Core["@zilliz/claude-context-core"]
        REST_DB["MilvusRestfulVectorDatabase<br/>packages/core/src/vectordb/milvus-restful-vectordb.ts"]
    end
    
    subgraph "Cloud_Services"
        EmbedAPI["Embedding_Provider_API"]
        MilvusREST["Milvus_REST_Proxy_/_Zilliz_Cloud<br/>HTTPS_Port_443"]
    end
    
    Extension --> Core
    Core --> REST_DB
    REST_DB -->|"HTTPS_fetch()"| MilvusREST
```

**Browser Extension Architecture**

Browser environments (like the Chrome extension) cannot use gRPC due to platform constraints. These deployments must use the `MilvusRestfulVectorDatabase` which communicates via standard HTTPS `fetch` calls [packages/core/src/vectordb/milvus-restful-vectordb.ts:1-10]().

### Configuration

- **Address Resolution**: Like the gRPC version, the REST implementation can resolve addresses from tokens [packages/core/src/vectordb/milvus-restful-vectordb.ts:93-106]().
- **Address Formatting**: The address must include a protocol prefix (http/https). If missing, it defaults to `http://` [packages/core/src/vectordb/milvus-restful-vectordb.ts:79-84]().
- **REST Implementation**: Uses `makeRequest` for all operations including collection management and search, wrapping standard `fetch` [packages/core/src/vectordb/milvus-restful-vectordb.ts:144-186]().

Sources: [packages/core/src/vectordb/milvus-restful-vectordb.ts:56-88](), [packages/core/src/vectordb/milvus-restful-vectordb.ts:144-186]()

---

## Trade-offs and Limits

### Authentication Options

The system supports two primary authentication patterns for Milvus/Zilliz:
1. **Token-based**: Using `MILVUS_TOKEN` (Zilliz Cloud Personal Key or Milvus API Key) [packages/core/src/vectordb/milvus-vectordb.ts:47]().
2. **Username/Password**: Used for local Milvus standalone instances [packages/core/src/vectordb/milvus-vectordb.ts:45-46]().

### Collection Limit Handling

All topologies are subject to the collection limits of the target Milvus/Zilliz instance. The `MilvusVectorDatabase` uses `getLoadState` and `loadCollection` to manage memory residency [packages/core/src/vectordb/milvus-vectordb.ts:91-100](). 

If a Zilliz Cloud account hits its collection limit, the system detects the specific error message during creation in `createCollectionWithLimitCheck` and throws a standardized `COLLECTION_LIMIT_MESSAGE` [packages/core/src/vectordb/milvus-restful-vectordb.ts:37-53]().

| Topology | Transport | Auth Method | Address Resolution |
|----------|-----------|-------------|--------------------|
| **Cloud-Managed** | gRPC | Token | Auto (via Token) |
| **Hybrid** | gRPC | Token | Auto (via Token) |
| **Fully Local** | gRPC | User/Pass | Manual (IP:Port) |
| **Browser Ext** | REST | Token | Manual/Auto |

Sources: [packages/core/src/vectordb/milvus-vectordb.ts:23-105](), [packages/core/src/vectordb/milvus-restful-vectordb.ts:37-53](), [packages/core/src/vectordb/types.ts:151-154]()

---

# Page: FAQ and Common Issues

# FAQ and Common Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started/prerequisites.md](docs/getting-started/prerequisites.md)
- [docs/getting-started/quick-start.md](docs/getting-started/quick-start.md)
- [docs/troubleshooting/faq.md](docs/troubleshooting/faq.md)
- [docs/troubleshooting/troubleshooting-guide.md](docs/troubleshooting/troubleshooting-guide.md)
- [packages/core/src/embedding/gemini-embedding.test.ts](packages/core/src/embedding/gemini-embedding.test.ts)
- [packages/core/src/embedding/gemini-embedding.ts](packages/core/src/embedding/gemini-embedding.ts)
- [packages/mcp/scripts/path-resolution-e2e.mjs](packages/mcp/scripts/path-resolution-e2e.mjs)
- [packages/mcp/src/handlers.ts](packages/mcp/src/handlers.ts)
- [packages/mcp/src/snapshot.ts](packages/mcp/src/snapshot.ts)

</details>



This page provides answers to frequently asked questions and solutions to common problems encountered when using Claude Context. It covers configuration errors, indexing failures, search issues, connection problems, and general troubleshooting procedures.

## Common Issue Categories and Resolution Paths

The following diagram outlines the systematic approach to identifying and resolving issues based on their symptoms.

Title: Troubleshooting Decision Tree
```mermaid
graph TB
    Issue["User Encounters Issue"]
    
    Issue --> ConfigIssue["Configuration Related?"]
    Issue --> IndexIssue["Indexing Related?"]
    Issue --> SearchIssue["Search Related?"]
    Issue --> ConnIssue["Connection Related?"]
    Issue --> StateIssue["State/Sync Related?"]
    
    ConfigIssue -->|Yes| CheckEnv["Check Environment Variables<br/>━━━━━━━━━━<br/>OPENAI_API_KEY<br/>MILVUS_TOKEN<br/>EMBEDDING_PROVIDER"]
    CheckEnv --> ConfigFile["Check MCP Config Files<br/>━━━━━━━━━━<br/>~/.cursor/mcp.json<br/>~/.codex/config.toml<br/>settings.json"]
    
    IndexIssue -->|Yes| CheckStatus["Check Indexing Status<br/>━━━━━━━━━━<br/>get_indexing_status tool<br/>Check for 'indexfailed' state"]
    CheckStatus --> CheckIgnore["Check Ignore Patterns<br/>━━━━━━━━━━<br/>.gitignore<br/>.contextignore<br/>DEFAULT_IGNORE_PATTERNS"]
    
    SearchIssue -->|Yes| CheckCollection["Check Collection Exists<br/>━━━━━━━━━━<br/>vectorDB.hasCollection()<br/>Collection naming: code_chunks_*"]
    CheckCollection --> CheckVectors["Check Vector Count<br/>━━━━━━━━━━<br/>vectorDB.query()<br/>Verify chunks exist"]
    
    ConnIssue -->|Yes| TestEmbed["Test Embedding Provider<br/>━━━━━━━━━━<br/>embedding.embed('test')<br/>Check API connectivity"]
    TestEmbed --> TestVectorDB["Test Vector DB<br/>━━━━━━━━━━<br/>vectorDB.connect()<br/>Check Milvus/Zilliz status"]
    
    StateIssue -->|Yes| CheckMerkle["Check Merkle Tree<br/>━━━━━━━━━━<br/>FileSynchronizer.buildMerkleTree()<br/>Verify file hashes"]
    CheckMerkle --> ResyncState["Resync State<br/>━━━━━━━━━━<br/>syncIndexedCodebasesWithCollections()"]
```
Sources: [docs/troubleshooting/troubleshooting-guide.md:10-21](), [docs/troubleshooting/faq.md:1-16](), [docs/getting-started/quick-start.md:75-118]()

---

## Indexing Failures and Behavior

### What files get embedded?
Claude Context uses a cumulative rule system to determine file inclusion [docs/troubleshooting/faq.md:5-10]().

**The Core Formula:**
`Final Files = (Default + Custom Extensions) - (Default + Git + Custom Ignore Patterns)` [docs/troubleshooting/faq.md:9-10]()

| Category | Source | Logic |
| :--- | :--- | :--- |
| **Extensions** | Default + MCP custom + Environment variables | Additive [docs/troubleshooting/faq.md:12-12]() |
| **Ignores** | Default + MCP custom + Env + .gitignore + .contextignore | Additive [docs/troubleshooting/faq.md:13-13]() |

### Indexing Status States
You can monitor progress by asking the agent to "Check the indexing status", which invokes the `get_indexing_status` tool [docs/troubleshooting/troubleshooting-guide.md:16-20]().

*   `indexed`: ✅ Ready for search.
*   `indexing`: 🔄 Background process running.
*   `indexfailed`: ❌ Error occurred (check `get_indexing_status` for error messages) [docs/troubleshooting/troubleshooting-guide.md:20-20]().

### Progress Jumps and Statistics
*   **Percentage Jumps**: The progress indicator is phase-based (collection prep, scanning, processing). It may jump to 10% immediately after setup is complete, which is expected behavior [docs/troubleshooting/faq.md:52-60]().
*   **Zero File/Chunk Count**: If a completed codebase shows `0 files, 0 chunks`, the snapshot metadata may be stale or was created before final statistics were refreshed [docs/troubleshooting/faq.md:64-68](). Run `clear_index` and then `index_codebase` again for the absolute path to refresh statistics [docs/troubleshooting/faq.md:70-76]().

### Snapshot Recovery and Legacy Issues
The system includes a self-healing mechanism for "poisoned" snapshots (entries showing 0/0 stats while data exists in Milvus). On startup, `ToolHandlers` performs `validateLegacyZeroEntries()` to reconcile the local `mcp-codebase-snapshot.json` with the actual row counts in the vector database [packages/mcp/src/handlers.ts:39-71]().

Title: Snapshot Validation Logic
```mermaid
graph TD
    Start["validateLegacyZeroEntries()"] --> Loop["Iterate Indexed Codebases"]
    Loop --> CheckZero["Stats == 0/0?"]
    CheckZero -- No --> Loop
    CheckZero -- Yes --> CheckMilvus["vdb.hasCollection()"]
    CheckMilvus -- Exists --> GetRows["vdb.getCollectionRowCount()"]
    CheckMilvus -- Missing --> Remove["removeCodebaseCompletely()"]
    GetRows -- "Rows > 0" --> Heal["Heal: Update stats with RowCount"]
    GetRows -- "Rows == 0" --> Remove
    Heal --> Loop
    Remove --> Loop
```
Sources: [packages/mcp/src/handlers.ts:71-135](), [packages/mcp/src/snapshot.ts:15-25]()

---

## Connection and Provider Issues

### Embedding Provider Errors
Claude Context supports multiple providers. If search or indexing fails, verify your provider-specific configuration in your MCP settings [docs/getting-started/quick-start.md:127-195]().

Title: Provider to Code Entity Mapping
```mermaid
graph LR
    User["Configuration"] --> Provider["Embedding Provider Factory"]
    
    Provider --> OpenAI["OpenAIEmbedding<br/>packages/core/src/embedding/openai-embedding.ts"]
    Provider --> Voyage["VoyageAIEmbedding<br/>packages/core/src/embedding/voyageai-embedding.ts"]
    Provider --> Gemini["GeminiEmbedding<br/>packages/core/src/embedding/gemini-embedding.ts"]
    Provider --> Ollama["OllamaEmbedding<br/>packages/core/src/embedding/ollama-embedding.ts"]

    OpenAI --- Key1["OPENAI_API_KEY"]
    Voyage --- Key2["VOYAGEAI_API_KEY"]
    Gemini --- Key3["GEMINI_API_KEY"]
    Ollama --- Host["OLLAMA_HOST"]
```
Sources: [docs/getting-started/quick-start.md:127-195](), [packages/core/src/embedding/gemini-embedding.ts:18-34]()

### Vector Database Issues
If you encounter connection errors, verify the following:
*   **Zilliz Cloud:** Ensure `MILVUS_TOKEN` is correct and `MILVUS_ADDRESS` points to your public endpoint [docs/getting-started/quick-start.md:214-218]().
*   **Local Milvus:** Ensure the Docker container is running and accessible at `127.0.0.1:19530` [docs/troubleshooting/faq.md:23-25]().

---

## Multi-Project Management

### Automatic Path Detection
Claude Context automatically detects the current working directory via the MCP client [docs/troubleshooting/faq.md:36-38]().
*   **Workspace Awareness**: Leverages MCP client's workspace awareness to identify the current working directory [docs/troubleshooting/faq.md:41-41]().
*   **Project Isolation**: Each codebase is keyed by its absolute path. Symlinks or different mount points are treated as separate indexes [docs/troubleshooting/faq.md:46-46]().
*   **Path Resolution**: The `SnapshotManager` uses `findIndexedCodebasePath` to map child directories back to the indexed root codebase [packages/mcp/scripts/path-resolution-e2e.mjs:34-35]().

---

## Debugging and Logs

### How to get logs
Logs are essential for reporting bugs or identifying configuration typos.

| Client | Method |
| :--- | :--- |
| **Claude Code / Gemini CLI** | Run with `--debug` flag (e.g., `claude --debug`) [docs/troubleshooting/troubleshooting-guide.md:27-32]() |
| **Cursor / GUI IDEs** | Open Output panel (⌘+⇧+U) and select "MCP Logs" [docs/troubleshooting/troubleshooting-guide.md:33-36]() |
| **VS Code Extension** | `> Toggle Developer Tools` -> Console tab [docs/troubleshooting/troubleshooting-guide.md:98-101]() |

### Resetting State
If you have made changes to environment variables or API keys, try reconnecting:
1.  **Claude Code:** `/mcp reconnect claude-context` [docs/troubleshooting/troubleshooting-guide.md:49-53]().
2.  **Gemini CLI:** `/mcp refresh` [docs/troubleshooting/troubleshooting-guide.md:55-59]().
3.  **Cursor/GUI:** Use the toggle icon or restart button in the MCP settings panel [docs/troubleshooting/troubleshooting-guide.md:60-60]().

---

## Frequently Asked Questions

**Q: Can I use a fully local setup?**
**A:** Yes. Use **Ollama** for embeddings (`EMBEDDING_PROVIDER=Ollama`) and a **local Milvus** instance via Docker [docs/troubleshooting/faq.md:17-32]().

**Q: Does it support multiple projects?**
**A:** Yes. It uses MCP workspace awareness to automatically adapt to the current project directory and supports background re-indexing of modified parts [docs/troubleshooting/faq.md:34-44]().

**Q: How does it compare to other tools?**
**A:** Unlike Serena (coding agent toolkit) or DeepWiki (interactive documentation generator), Claude Context focuses specifically on **codebase indexing and semantic search** via vector-based hybrid search [docs/troubleshooting/faq.md:78-89]().

**Q: Why was my indexing interrupted?**
**A:** If the MCP server restarts during indexing, the snapshot manager detects the interrupted state and marks the codebase as `indexfailed` with the message "Indexing was interrupted (MCP server restarted)" [packages/mcp/src/snapshot.ts:123-131]().

Sources: [docs/troubleshooting/faq.md:1-90](), [docs/troubleshooting/troubleshooting-guide.md:1-128](), [packages/mcp/src/handlers.ts:39-135](), [packages/mcp/src/snapshot.ts:98-144]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/core/jest.config.cjs](packages/core/jest.config.cjs)
- [packages/core/src/context.ignore-patterns.test.ts](packages/core/src/context.ignore-patterns.test.ts)
- [packages/core/src/context.ts](packages/core/src/context.ts)
- [packages/core/src/sync/merkle.ts](packages/core/src/sync/merkle.ts)
- [packages/core/src/sync/synchronizer.ts](packages/core/src/sync/synchronizer.ts)
- [packages/core/src/vectordb/milvus-restful-vectordb.ts](packages/core/src/vectordb/milvus-restful-vectordb.ts)
- [packages/core/src/vectordb/milvus-vectordb.ts](packages/core/src/vectordb/milvus-vectordb.ts)
- [packages/core/src/vectordb/types.ts](packages/core/src/vectordb/types.ts)
- [packages/mcp/CONTRIBUTING.md](packages/mcp/CONTRIBUTING.md)
- [packages/mcp/README.md](packages/mcp/README.md)
- [packages/mcp/scripts/path-resolution-e2e.mjs](packages/mcp/scripts/path-resolution-e2e.mjs)
- [packages/mcp/src/handlers.ts](packages/mcp/src/handlers.ts)
- [packages/mcp/src/snapshot.ts](packages/mcp/src/snapshot.ts)

</details>



This glossary defines technical terms, jargon, and abbreviations specific to the **Claude Context** codebase. It is designed to help onboarding engineers navigate the relationships between high-level concepts and their implementations in the code.

## Core Concepts

### Semantic Search
A search technique that finds relevant code based on meaning rather than keyword matching. It uses vector embeddings to represent code snippets in a high-dimensional space.
*   **Implementation**: Orchestrated by the `Context` class which combines an `Embedding` provider and a `VectorDatabase` [packages/core/src/context.ts:126-140]().
*   **Data Flow**: AI Assistant calls `search_code` -> `Context.search()` -> `Embedding.embed()` -> `VectorDatabase.search()`.
*   **Code Pointers**:
    *   [packages/core/src/context.ts:102-111]() (ContextConfig definition)
    *   [packages/core/src/vectordb/milvus-vectordb.ts:23-23]() (Milvus implementation of search)

### Hybrid Search
A search strategy that combines dense vector search (semantic) with sparse vector search (keyword/BM25-like) to improve retrieval accuracy.
*   **Implementation**: Utilizes `createHybridCollection` and `hybridSearch` methods within the `VectorDatabase` interface [packages/core/src/vectordb/types.ts:64-111]().
*   **Code Pointers**:
    *   [packages/core/src/vectordb/types.ts:21-26]() (HybridSearchRequest definition)
    *   [packages/core/src/vectordb/milvus-vectordb.ts:1-1]() (Imports `FunctionType` for sparse vector generation)

### Code Chunking
The process of breaking down large source files into smaller, semantically meaningful pieces (chunks) for indexing.
*   **Implementation**: Handled by the `Splitter` interface, primarily the `AstCodeSplitter` which uses Tree-sitter for syntax-aware splitting [packages/core/src/context.ts:139-139]().
*   **Code Pointers**:
    *   [packages/core/src/context.ts:127-140]() (Default initialization of `AstCodeSplitter` with 2500 chunk size and 300 overlap)
    *   [packages/core/src/splitter/index.ts:1-5]() (Splitter interface and CodeChunk definition)

### Merkle Tree (Merkle DAG)
A data structure used for efficient change detection in the codebase. It allows the system to identify which files have changed without re-scanning every byte of the codebase on every pass.
*   **Implementation**: The `MerkleDAG` class handles node creation and comparison between different states of the file system [packages/core/src/sync/merkle.ts:11-18]().
*   **Code Pointers**:
    *   [packages/core/src/sync/synchronizer.ts:7-22]() (Integration of `MerkleDAG` in `FileSynchronizer`)
    *   [packages/core/src/sync/merkle.ts:81-89]() (Comparison logic for added/removed nodes)

---

## Technical Terms

### MCP (Model Context Protocol)
A protocol that allows AI assistants (like Claude) to connect to external tools and data sources.
*   **Implementation**: The `@zilliz/claude-context-mcp` package implements an MCP server using `stdio` transport [packages/mcp/CONTRIBUTING.md:51-57]().
*   **Code Pointers**:
    *   [packages/mcp/README.md:4-4]() (Overview of MCP integration)
    *   [packages/mcp/CONTRIBUTING.md:60-75]() (Definition of MCP tools: `index_codebase`, `search_code`, `clear_index`)

### Snapshot
A persistent state management system for tracking indexed codebases, including their status (indexed/indexing/failed) and file counts.
*   **Implementation**: Managed by the `SnapshotManager` which persists state to `~/.context/mcp-codebase-snapshot.json` [packages/mcp/src/snapshot.ts:15-26](). It supports V1 and V2 formats for backward compatibility [packages/mcp/src/snapshot.ts:31-98]().
*   **Code Pointers**:
    *   [packages/mcp/src/snapshot.ts:106-137]() (V2 format processing and interrupted indexing recovery)
    *   [packages/mcp/src/handlers.ts:71-135]() (`validateLegacyZeroEntries` logic for snapshot healing)

### Embedding Provider
An external service or local model used to convert text into numerical vectors.
*   **Implementation**: Abstracted by the `Embedding` base class. Supported providers include OpenAI, VoyageAI, Gemini, and Ollama [packages/mcp/README.md:31-39]().
*   **Code Pointers**:
    *   [packages/core/src/context.ts:128-132]() (Default OpenAI provider initialization)
    *   [packages/mcp/README.md:123-153]() (Ollama local embedding configuration)

### File Synchronization
The process that monitors the local file system and updates the vector database incrementally using Merkle trees.
*   **Implementation**: Handled by the `FileSynchronizer` which calculates file hashes and maintains the Merkle DAG [packages/core/src/sync/synchronizer.ts:7-22]().
*   **Code Pointers**:
    *   [packages/core/src/sync/synchronizer.ts:44-102]() (Recursive file hash generation with exclusion logic)
    *   [packages/core/src/context.ts:124-124]() (Context maintains a map of synchronizers per codebase)

---

## Code-to-Natural-Language Mapping

### Indexing Pipeline Diagram
The following diagram bridges the natural language concept of "Indexing a codebase" to the specific classes and functions in the code.

**Title: Indexing Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests Indexing"]
        B["Scan Filesystem"]
        C["Check for Changes"]
        D["Chunk Code"]
        E["Store Vectors"]
    end

    subgraph "Code Entity Space"
        A --> F["Context.indexCodebase()"]
        F --> G["FileSynchronizer.generateFileHashes()"]
        G --> H["MerkleDAG.compare()"]
        H --> I["AstCodeSplitter.split()"]
        I --> J["MilvusVectorDatabase.insert()"]
    end

    F -- "Uses" --> K["FileSynchronizer.getSnapshotPath()"]
    J -- "Wait for Index" --> L["MilvusVectorDatabase.waitForIndexReady()"]
    F -- "Tracks Progress" --> M["SnapshotManager.setCodebaseIndexing()"]
```
**Sources**: [packages/core/src/context.ts:113-125](), [packages/core/src/sync/synchronizer.ts:44-102](), [packages/core/src/vectordb/milvus-vectordb.ts:111-126](), [packages/mcp/src/snapshot.ts:146-160]()

### Search Execution Diagram
This diagram maps the "Search" command from an AI Assistant to the internal logic of the system.

**Title: Search Execution Logic**
```mermaid
graph LR
    subgraph "AI Assistant (Claude)"
        M["search_code tool call"]
    end

    subgraph "MCP Server Layer"
        M --> N["ToolHandlers.search_code()"]
    end

    subgraph "Core Engine"
        N --> O["Context.search()"]
        O --> P["OpenAIEmbedding.embed()"]
        P --> Q["MilvusVectorDatabase.ensureLoaded()"]
        Q --> R["MilvusVectorDatabase.search()"]
    end

    R -- "Result" --> S["VectorSearchResult"]
    S -- "Format" --> M
```
**Sources**: [packages/core/src/context.ts:113-125](), [packages/core/src/vectordb/milvus-vectordb.ts:84-90](), [packages/core/src/vectordb/types.ts:103-103](), [packages/mcp/src/handlers.ts:10-29]()

---

## Abbreviations Reference

| Abbreviation | Full Term | Context / Code Pointer |
| :--- | :--- | :--- |
| **VDB** | Vector Database | Refers to the `VectorDatabase` interface in [packages/core/src/vectordb/types.ts:49-49]() |
| **DAG** | Directed Acyclic Graph | Used in the `MerkleDAG` implementation for change tracking [packages/core/src/sync/merkle.ts:11-11]() |
| **gRPC** | Google Remote Procedure Call | Protocol used by `MilvusClient` in the standard implementation [packages/core/src/vectordb/milvus-vectordb.ts:43-50]() |
| **REST** | REpresentational State Transfer | HTTP-based implementation for restricted environments like VS Code [packages/core/src/vectordb/milvus-restful-vectordb.ts:60-60]() |
| **AST** | Abstract Syntax Tree | Used by `AstCodeSplitter` for syntax-aware code parsing [packages/core/src/context.ts:139-139]() |
| **MCP** | Model Context Protocol | The communication standard used by the server in [packages/mcp/README.md:4-4]() |
| **RRF** | Reciprocal Rank Fusion | A reranking strategy used in hybrid search [packages/core/src/vectordb/types.ts:35-35]() |

---
**Sources**:
*   `packages/core/src/context.ts` [102-111, 126-140, 113-125]()
*   `packages/core/src/vectordb/milvus-vectordb.ts` [23-23, 43-50, 84-90, 111-126]()
*   `packages/core/src/vectordb/milvus-restful-vectordb.ts` [60-60]()
*   `packages/core/src/vectordb/types.ts` [21-26, 35-35, 49-49, 64-111, 154-154]()
*   `packages/core/src/sync/synchronizer.ts` [7-32, 44-102]()
*   `packages/core/src/sync/merkle.ts` [11-18, 67-89]()
*   `packages/mcp/README.md` [4-4, 31-39, 123-153]()
*   `packages/mcp/CONTRIBUTING.md` [51-57, 60-75]()
*   `packages/mcp/src/snapshot.ts` [15-33, 98-144, 146-160]()
*   `packages/mcp/src/handlers.ts` [10-29, 71-135]()
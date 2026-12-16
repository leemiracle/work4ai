<!-- source: DeepWiki mcp.deepwiki.com · repo zilliztech/claude-context · page 1 Overview · fetched 2026-11-19 -->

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


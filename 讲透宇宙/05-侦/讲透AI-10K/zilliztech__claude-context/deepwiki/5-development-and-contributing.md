<!-- source: DeepWiki mcp.deepwiki.com · repo zilliztech/claude-context · page 5 Development and Contributing · fetched 2026-11-19 -->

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


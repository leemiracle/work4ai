<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/llmwiki · page 1 LLM Wiki — Project Overview · fetched 2026-11-22 -->

# LLM Wiki — Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



LLM Wiki is a technical solution for building personal knowledge bases where the burden of maintenance—summarization, cross-referencing, and indexing—is shifted from the human to a Large Language Model (LLM). Unlike traditional RAG (Retrieval-Augmented Generation) systems that synthesize information from raw documents at query time, LLM Wiki maintains a persistent, structured markdown-based wiki that evolves as new sources are added [README.md:8-12]().

## System Architecture

The system is built on a **Three-Layer Architecture** designed to separate human-curated data from LLM-generated synthesis, governed by a shared schema [ARCHITECTURE.md:21-33]().

| Layer | Owner | Purpose |
| :--- | :--- | :--- |
| **Raw Sources** | Human | Immutable source documents (PDFs, notes, articles) [ARCHITECTURE.md:38-46](). |
| **Wiki** | LLM | Generated markdown files (Entities, Concepts) and internal tracking (`index.md`, `log.md`) [ARCHITECTURE.md:47-57](). |
| **Schema** | Human + LLM | The `AGENTS.md` file defining structure, naming conventions, and workflows [ARCHITECTURE.md:58-66](). |

For deep technical details on the layered model, git-as-database storage, and the `.wiki/` directory structure, see [Three-Layer Architecture](#1.2).

### Logical Data Flow

The following diagram illustrates how raw information is transformed into structured knowledge through the system's core entities, bridging natural language sources to code execution paths in `@llmwiki/core`.

**Diagram: Data Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Human)"
        RawSource[RawSource] --> IngestPipeline[IngestPipeline]
    end

    subgraph "Code Entity Space (@llmwiki/core)"
        IngestPipeline -- "ingestSource()" --> WikiPage[WikiPage]
        WikiPage -- "updateIndexEntry()" --> IndexEntry[IndexEntry]
        IndexEntry -- "appendEntry()" --> WikiLog[WikiLog]
    end

    subgraph "Storage Layer (.wiki/)"
        WikiPage --> wiki_dir["*.md"]
        IndexEntry --> wiki_index["index.md"]
        WikiLog --> wiki_log["log.md"]
    end

    AGENTS[AGENTS.md] -. "Governs" .-> IngestPipeline
```
Sources: [ARCHITECTURE.md:7-34](), [packages/core/src/ingest.ts:1-10](), [packages/core/src/index-ops.ts:1-10]()

## Monorepo Layout and Packages

The project is managed as an npm workspaces monorepo containing two primary packages that divide responsibilities between core wiki logic and the VS Code extension interface [package.json:16-19]().

*   **`packages/core` (`@llmwiki/core`)**: The engine of the system. It contains the logic for file I/O, search, linting, and the Model Context Protocol (MCP) server [README.md:38]().
*   **`packages/vscode` (`llmwiki`)**: The VS Code extension providing the user interface, tree views, and integration with GitHub Copilot [README.md:39]().

**Diagram: Package Dependency and Component Mapping**
```mermaid
graph LR
    subgraph "packages/vscode"
        extension[extension.ts] -- "uses" --> llmIngest[llmIngest.ts]
        extension -- "renders" --> WikiPagesTree[WikiPagesTreeDataProvider]
        extension -- "registers" --> chatParticipant[chatParticipant.ts]
    end

    subgraph "packages/core"
        wiki[wiki.ts] -- "IO" --> indexOps[index-ops.ts]
        lint[lint.ts] -- "validates" --> wiki
        mcpServer[mcp/server.ts] -- "exposes" --> wiki
    end

    subgraph "Workspace Root"
        vscodePkg[packages/vscode] -- "depends on" --> corePkg[packages/core]
    end
```
Sources: [README.md:41-43](), [ARCHITECTURE.md:84-125]()

## Getting Started Overview

To begin contributing or using LLM Wiki, you need Node.js v20+, VS Code 1.101+, and a GitHub Copilot subscription [README.md:45-49](). Workspace dependencies can be installed and built via npm workspaces [README.md:58-62]().

For a step-by-step guide on prerequisites, cloning, installing dependencies, initializing a wiki workspace, and running the extension in development mode (`.vscode/launch.json`), see [Getting Started](#1.1).

Sources: [README.md:1-125](), [ARCHITECTURE.md:1-130](), [package.json:1-48]()

---


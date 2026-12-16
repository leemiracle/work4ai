# Page: LLM Wiki — Project Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [packages/vscode/README.md](packages/vscode/README.md)

</details>



## Purpose and Scope

This guide provides step-by-step instructions for setting up the **LLM Wiki** development environment, cloning the repository, installing workspace dependencies, initializing a wiki workspace, and running the VS Code extension in development mode using `.vscode/launch.json` and `.vscode/tasks.json`.

Sources: [README.md:1-123](), [packages/vscode/README.md:1-121]()

## Prerequisites

Before contributing or running the system from source, ensure your environment meets the following requirements:

| Requirement | Version / Detail |
| :--- | :--- |
| **Node.js** | `v20.x` or later [README.md:47-47]() |
| **VS Code** | `v1.93` or later [packages/vscode/README.md:91-92]() |
| **GitHub Copilot** | Required for LLM-powered ingestion enrichment and chat features [README.md:49-49](), [packages/vscode/README.md:93-95]() |

Sources: [README.md:45-50](), [packages/vscode/README.md:90-95]()

## Repository Setup and Installation

LLM Wiki is managed as an npm workspaces monorepo containing `@llmwiki/core` and the `llmwiki` VS Code extension [README.md:34-40]().

### 1. Clone the Repository
```bash
git clone https://github.com/microsoft/llmwiki.git
cd llmwiki
```
[packages/vscode/README.md:27-28]()

### 2. Install Dependencies
Install all workspace dependencies from the root directory to link `@llmwiki/core` for the extension [README.md:58-60]().
```bash
npm ci
```
[packages/vscode/README.md:29-29]()

### 3. Build the Monorepo
Build all packages in order (`core` before `vscode`) [README.md:61-62]().
```bash
npm run build
```
[README.md:61-62]()

Sources: [README.md:51-66](), [packages/vscode/README.md:24-33]()

## Development Workflow and Debugging

### Running the Extension in Development Mode
To debug the VS Code extension, use the provided launch configurations and tasks:

1. Open the `llmwiki` root folder in VS Code [.vscode/launch.json:1-18]().
2. Press `F5` or select **Run Extension** in the **Run and Debug** view [.vscode/launch.json:4-10]().
3. The launch configuration executes the `preLaunchTask: build-extension` [.vscode/launch.json:14-14](), which triggers the build script via [.vscode/tasks.json:5-11]().
4. A new **Extension Development Host** window opens running `--extensionDevelopmentPath=${workspaceFolder}/packages/vscode` [.vscode/launch.json:8-10]().

### Development & Task Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space (User Action)"
        A["Press F5 in VS Code"]
    end

    subgraph "Code Entity Space (Launch & Tasks)"
        B[".vscode/launch.json"]
        C[".vscode/tasks.json"]
        D["packages/vscode (Extension Host)"]
    end

    subgraph "Filesystem Output"
        E["packages/vscode/out/**/*.js"]
    end

    A --> B
    B -->|PreLaunchTask| C
    C -->|npm run build| E
    B -->|Launch Extension| D
```
Sources: [.vscode/launch.json:1-18](), [.vscode/tasks.json:1-21]()

## Initializing a Wiki Workspace

The extension activates automatically when a workspace contains a wiki at `.wiki/wiki/`, or when the initialization command is executed [packages/vscode/README.md:87-89]().

1. In the Extension Development Host, open a target folder.
2. Open the Command Palette (`Ctrl+Shift+P`).
3. Run `LLM Wiki: Initialize Wiki` (`llmwiki.init`) [README.md:83-83](), [packages/vscode/README.md:39-39]().
4. This scaffolds the `.wiki/` directory structure containing raw sources, wiki pages, index, log, and `AGENTS.md` [ARCHITECTURE.md:60-65]().

Sources: [README.md:83-83](), [ARCHITECTURE.md:60-65](), [packages/vscode/README.md:39-39]()

## Data Flow: From Source to Wiki Entity

The following diagram illustrates how raw files transition from filesystem storage into processed entities within the core logic and wiki workspace.

**System Entity Mapping: Ingestion Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Filesystem)"
        A["Raw Source File (.pdf, .docx, .txt)"]
    end

    subgraph "Code Entity Space (@llmwiki/core & extension)"
        B["extractText.ts"]
        C["llmIngest.ts (LM Enrichment)"]
        D["ingestSource (core/src/ingest.ts)"]
        E["writePage (core/src/wiki.ts)"]
        F["updateIndexEntry (core/src/index-ops.ts)"]
    end

    subgraph "Wiki Storage (.wiki/)"
        G[".wiki/raw/ (Source Copy)"]
        H[".wiki/wiki/ (Markdown Pages)"]
        I[".wiki/wiki/index.md (Registry)"]
    end

    A -->|Copy| G
    G --> B
    B --> C
    C --> D
    D --> E
    E --> H
    D --> F
    F --> I
```
Sources: [ARCHITECTURE.md:78-115](), [packages/vscode/README.md:59-65]()

## Troubleshooting Initialization

* **Extension not activating**: Ensure the workspace is trusted and GitHub Copilot is installed and active [README.md:48-49](), [packages/vscode/README.md:90-95]().
* **Build failures**: Verify that `npm ci` was executed at the repository root to correctly link the workspace packages [README.md:58-62]().
* **Missing `.wiki` folder**: Run `llmwiki.init` via the Command Palette to scaffold the necessary directories [README.md:83-83]().

Sources: [README.md:45-66](), [packages/vscode/README.md:87-95]()

---

# Page: Three-Layer Architecture

# Three-Layer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [packages/core/src/constants.ts](packages/core/src/constants.ts)
- [packages/core/src/init.ts](packages/core/src/init.ts)

</details>



This page provides a deep technical dive into the **Three-Layer Architecture** of the LLM Wiki system (`Raw Sources` / `Wiki` / `Schema`), the git-as-database persistence model, the `.wiki/` directory layout, and the data flow orchestrating state transitions across packages [README.md:8-12](), [ARCHITECTURE.md:22-34]().

---

## Architectural Overview

The system is designed around a "git-as-database" model where all persistent knowledge is stored as human-readable Markdown files within a `.wiki/` workspace directory [packages/core/src/constants.ts:8-11](). This decoupled model establishes a clear boundary between human-curated inputs, LLM-generated compilation, and rule-based schemas [ARCHITECTURE.md:24-34]().

### Data Flow and Layer Interactions

The data flow connects human input via `raw/` sources through core functions like `ingestSource()` and `initWiki()` into the compiled `wiki/` directory [ARCHITECTURE.md:36-65](), [packages/core/src/init.ts:147-199]().

**Diagram: Data Flow from Natural Language Sources to Code Functions**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Human Layer]"
        A["RawSourceDocuments (.pdf, .md)"]
        B["WikiConventions (AGENTS.md)"]
    end

    subgraph "CodeEntitySpace [Core Library @llmwiki/core]"
        J["ingestSource() (ingest.ts)"]
        K["updateIndexEntry() (index-ops.ts)"]
        L["appendEntry() (log.ts)"]
        I_INIT["initWiki() (init.ts)"]
    end

    subgraph "StorageSpace [Git Database (.wiki/)]"
        R["raw/ directory (Immutable)"]
        W["wiki/ directory (LLM Owned)"]
        IDX["wiki/index.md"]
        LOG["wiki/log.md"]
    end

    A -->|"Stored in"| R
    B -->|"Governs via"| I_INIT
    R -->|"Read by"| J
    I_INIT -->|"Scaffolds"| W
    J -->|"Generates Summaries"| W
    J -->|"Calls"| K
    K -->|"Updates"| IDX
    J -->|"Calls"| L
    L -->|"Appends to"| LOG
```
**Sources:** [ARCHITECTURE.md:36-65](), [packages/core/src/init.ts:147-199](), [packages/core/src/constants.ts:8-11]()

---

## Layer 1: Raw Sources (`raw/`)

The **Raw Sources** layer represents the human-curated collection of source documents (articles, papers, notes, and records) [ARCHITECTURE.md:38-40]().

*   **Immutability:** The LLM and internal extension logic read from this layer but never modify or write back to files in `raw/` [ARCHITECTURE.md:42]().
*   **Source of Truth:** Every generated summary and downstream entity/concept page traces back to a raw source via metadata references [ARCHITECTURE.md:43](), [packages/core/src/init.ts:72-73]().
*   **Format Agnostic:** Supports markdown, plain text, PDFs, and other document formats [ARCHITECTURE.md:44]().

**Sources:** [ARCHITECTURE.md:38-46](), [packages/core/src/init.ts:21]()

---

## Layer 2: Wiki (`wiki/`)

The **Wiki** layer contains LLM-generated Markdown files representing the compiled knowledge base [ARCHITECTURE.md:48-53]().

### Directory Structure and Partitioning
The `.wiki/wiki/` directory partitions files by type [packages/core/src/init.ts:19-26]():
*   `wiki/entities/`: Structured pages for people, organizations, and places [packages/core/src/init.ts:45]().
*   `wiki/concepts/`: Structured pages for ideas, theories, and abstract concepts [packages/core/src/init.ts:46]().
*   `wiki/sources/`: Reference summary pages linking raw documents to the wiki [packages/core/src/init.ts:47-48]().

### Control Files (`index.md` and `log.md`)
*   **`wiki/index.md`**: Master content catalog listing all active pages under H2 category headers (`## Entities`, `## Concepts`, `## Sources`) [ARCHITECTURE.md:55](), [packages/core/src/init.ts:28-36]().
*   **`wiki/log.md`**: Append-only chronological operation log recording events via `appendEntry()` [ARCHITECTURE.md:56](), [packages/core/src/init.ts:180-184]().

**Diagram: Wiki Entity Mapping to Code Structures**
```mermaid
classDiagram
    class WikiFileIO {
        +readPage(wikiRoot, path)
        +writePage(wikiRoot, path, content)
        +listPages(wikiRoot)
    }
    class IndexOps {
        +readIndex(wikiRoot)
        +writeIndex(wikiRoot, entries)
        +updateIndexEntry(wikiRoot, entry)
    }
    class FrontmatterData {
        +String type
        +String title
        +String[] tags
        +String[] sources
    }
    class IndexEntrySchema {
        +String slug
        +String title
        +String summary
        +String type
    }

    WikiFileIO ..> FrontmatterData : "parses via gray-matter"
    IndexOps ..> IndexEntrySchema : "manages entries in"
```
**Sources:** [packages/core/src/init.ts:61-86](), [ARCHITECTURE.md:53-56]()

---

## Layer 3: Schema (`AGENTS.md`)

The **Schema** layer defines the configuration and behavioural rules for the wiki inside `AGENTS.md` located at the root of `.wiki/` [packages/core/src/init.ts:187-188]().

*   **Prescriptive Directives:** Specifies page frontmatter schemas, validation rules, naming patterns, and cross-referencing guidelines [packages/core/src/init.ts:61-137]().
*   **Co-Evolution:** Evolves as users and agents update conventions over time [ARCHITECTURE.md:62-65]().

**Sources:** [ARCHITECTURE.md:58-65](), [packages/core/src/init.ts:39-137]()

---

## Technical Implementation and Git-as-Database

The core library (`@llmwiki/core`) manages the file system interface using `WIKI_DIR_NAME` (`.wiki`) [packages/core/src/constants.ts:8-11]() and initializes structures via `initWiki()` [packages/core/src/init.ts:147-199]().

Utilizing Markdown files within a Git repository provides several architectural advantages:
1.  **Version History:** Every modification made by an LLM agent or user is tracked as a file diff in Git [ARCHITECTURE.md:24-34]().
2.  **Concurrency Support:** Standard Git merging handles parallel agent operations [ARCHITECTURE.md:24-34]().
3.  **Auditability:** Combined with `wiki/log.md`, full traceability is maintained across all knowledge transformations [ARCHITECTURE.md:56]().

**Sources:** [packages/core/src/constants.ts:1-11](), [packages/core/src/init.ts:147-199](), [ARCHITECTURE.md:24-34]()

---

# Page: Core Library (@llmwiki/core)

# Core Library (@llmwiki/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/mcp.json](.vscode/mcp.json)
- [packages/core/README.md](packages/core/README.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/backlinks.ts](packages/core/src/backlinks.ts)
- [packages/core/src/errors.ts](packages/core/src/errors.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/utils.ts](packages/core/src/utils.ts)

</details>



The `@llmwiki/core` package serves as the engine for the LLM Wiki ecosystem. It provides a headless implementation of all wiki operations, including file I/O, search, ingestion, and linting. It is consumed by the [VS Code Extension](#4) and also provides a standalone [MCP Server](#3) to allow LLM agents to interact with the wiki directly via standard tools.

Sources: [packages/core/package.json:2-4](), [packages/core/README.md:3-5]()

## Module Organization

The library is organized into functional modules that handle specific aspects of the wiki lifecycle. The public API is consolidated in `src/index.ts`.

| Module | Primary Responsibility |
| :--- | :--- |
| `wiki.ts`, `index-ops.ts` | Low-level filesystem operations and index management. |
| `ingest.ts`, `bulk-ingest.ts` | Transformation of raw source files into wiki pages. |
| `search.ts`, `query.ts` | Full-text search and weighted query algorithms. |
| `lint.ts` | Validation of wiki health and integrity. |
| `mcp/` | Implementation of the Model Context Protocol server. |
| `backlinks.ts` | Discovery of relationships between pages. |

Sources: [packages/core/src/index.ts:1-17]()

## Core Data Flow

The following diagram illustrates how the core library bridges the gap between the filesystem (Code Entity Space) and the logical wiki structure (Natural Language Space) used by LLMs.

### Entity Relationship Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["WikiPageMarkdown"]
        B["BacklinkContext"]
        C["NaturalLanguageQuery"]
    end

    subgraph "Code Entity Space"
        D["readPage/writePage"]
        E["getBacklinks"]
        F["queryWiki"]
        G["IndexEntryJson"]
    end

    A <--> D
    B <--> E
    C <--> F
    D -.-> G
    E -.-> D
    F -.-> G
```
Sources: [packages/core/src/wiki.ts:2-3](), [packages/core/src/backlinks.ts:23-26](), [packages/core/src/query.ts:14-14](), [packages/core/src/index-ops.ts:4-4]()

## Sub-Systems

### Wiki File I/O and Index Operations
This sub-system manages the physical storage of the wiki. It handles reading and writing markdown files with frontmatter, maintaining the `index.json` for fast lookups, and managing the append-only `log.json` for change tracking.
*   **Key Entities**: `readPage`, `writePage`, `IndexEntry`, `updateIndexEntry`.
*   **Details**: See [Wiki File I/O and Index Operations](#2.1).

Sources: [packages/core/src/wiki.ts:2-3](), [packages/core/src/index-ops.ts:4-4]()

### Ingestion Pipeline
The ingestion pipeline converts raw data (e.g., source code, documents) into structured wiki entities and concepts. It handles slug generation to ensure unique identifiers and manages the `raw/` directory synchronization.
*   **Key Entities**: `ingestSource`, `bulkIngest`, `IngestResult`.
*   **Details**: See [Ingestion Pipeline](#2.2).

Sources: [packages/core/src/ingest.ts:11-11](), [packages/core/src/bulk-ingest.ts:13-13]()

### Search, Query, and Status
Provides the intelligence for retrieving information. The system uses a weighted scoring algorithm where matches in the title are prioritized over the summary and body.
*   **Key Entities**: `queryWiki`, `getWikiStatus`, `search.ts`.
*   **Details**: See [Search, Query, and Status](#2.3).

Sources: [packages/core/src/query.ts:14-14](), [packages/core/src/status.ts:15-15]()

### Linting and Health Checks
Ensures the wiki remains consistent as it grows. The linter identifies broken links, orphaned pages, and stale index entries, providing an automated `lintFix` mechanism for common issues.
*   **Key Entities**: `lintWiki`, `lintFix`, `LintFinding`.
*   **Details**: See [Linting and Health Checks](#2.4).

Sources: [packages/core/src/lint.ts:8-8]()

## Model Context Protocol (MCP) Integration

The core library exports a binary, `llmwiki-mcp`, which wraps the core functions into executable tools for LLMs. This allows any MCP-compatible client to perform wiki operations using the same logic as the VS Code extension.

### MCP Tool Mapping
```mermaid
graph LR
    subgraph "Natural Language Client Space"
        T1["wiki_read_page"]
        T2["wiki_query"]
        T3["wiki_lint"]
    end

    subgraph "Code Entity Space"
        F1["readPage"]
        F2["queryWiki"]
        F3["lintWiki"]
    end

    T1 --> F1
    T2 --> F2
    T3 --> F3
```
Sources: [packages/core/package.json:28-30](), [packages/core/README.md:27-30](), [packages/core/src/mcp/index.js:16-16]()

For a complete reference of available MCP tools, see [MCP Server](#3).

---

# Page: Wiki File I/O and Index Operations

# Wiki File I/O and Index Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/index-ops.ts](packages/core/src/index-ops.ts)
- [packages/core/src/log.ts](packages/core/src/log.ts)
- [packages/core/src/sources.ts](packages/core/src/sources.ts)
- [packages/core/src/wiki.ts](packages/core/src/wiki.ts)

</details>



This page details the core library functions within `@llmwiki/core` responsible for managing the physical storage and indexing of the wiki. The system treats a directory of Markdown files as a structured database, utilizing YAML frontmatter for metadata and a centralized `index.md` for fast lookups.

## Wiki Page Operations

The primary interface for interacting with individual wiki pages is located in `wiki.ts`. These functions handle the serialization and deserialization of Markdown files containing YAML frontmatter.

### Implementation Details
*   **Data Structure**: The `WikiPage` interface [packages/core/src/wiki.ts:21-24]() encapsulates both the metadata (`frontmatter`) and the markdown content (`body`).
*   **Serialization**: The system uses the `gray-matter` library [packages/core/src/wiki.ts:1-1]() to parse and stringify pages.
*   **I/O Operations**: 
    *   `readPage`: Reads a file and parses it into a `WikiPage` object [packages/core/src/wiki.ts:26-33]().
    *   `writePage`: Ensures the target directory exists via `mkdir` before writing the stringified content [packages/core/src/wiki.ts:35-39]().
    *   `listPages`: Recursively scans a directory for all `.md` files [packages/core/src/wiki.ts:41-51]().

### Natural Language to Code Entity Mapping: Pages
The following diagram maps the logical concept of a "Wiki Page" to the specific code entities that handle its lifecycle.

"Wiki Page Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["WikiPageFile"]
        B["Metadata"]
        C["PageContent"]
    end

    subgraph "Code Entity Space (@llmwiki/core)"
        D["WikiPage"]
        E["readPage"]
        F["writePage"]
        G["WikiPageFrontmatter"]
    end

    A -- "parsed by" --> E
    E -- "returns" --> D
    D -- "contains" --> G
    D -- "contains" --> C
    F -- "serializes" --> D
    F -- "writes to" --> A
```
Sources: [packages/core/src/wiki.ts:11-39]()

## Index Operations

The `index.md` file serves as a registry for all pages in the wiki. It is organized by categories (e.g., "Entities", "Concepts") using H2 headers.

### Index Entry Format
Each entry in the index follows a specific Markdown list format:
`- [Title](path) — Summary text #tag1 #tag2`

The `IndexEntry` interface [packages/core/src/index-ops.ts:5-11]() tracks the relative `path`, `title`, `summary`, `category`, and `tags`.

### Key Functions in `index-ops.ts`
| Function | Description |
| :--- | :--- |
| `readIndex` | Parses `index.md` into `IndexEntry[]`, detecting categories via `##` headers [packages/core/src/index-ops.ts:89-121](). |
| `writeIndex` | Groups entries by category and writes them back to `index.md` [packages/core/src/index-ops.ts:127-151](). |
| `updateIndexEntry` | Modifies specific fields of an existing entry based on its `pagePath` [packages/core/src/index-ops.ts:183-200](). |
| `addEntry` | Appends a new entry and persists the change [packages/core/src/index-ops.ts:157-164](). |

### Natural Language to Code Entity Mapping: Indexing
This diagram illustrates how the logical "Wiki Index" is managed by the `index-ops.ts` module.

"Index Management Logic"
```mermaid
graph LR
    subgraph "Natural Language Space"
        Index["IndexMarkdownFile"]
        Cat["CategoryHeading"]
        Entry["IndexEntryLine"]
    end

    subgraph "Code Entity Space (index-ops.ts)"
        IE["IndexEntry"]
        RI["readIndex"]
        WI["writeIndex"]
        PEL["parseEntryLine"]
    end

    Index -- "processed by" --> RI
    RI -- "calls per line" --> PEL
    PEL -- "creates" --> IE
    IE -- "stored in" --> WI
    WI -- "updates" --> Index
    Cat -- "maps to" --> IE
```
Sources: [packages/core/src/index-ops.ts:5-151]()

## Append-Only Log

The system maintains a chronological record of changes in `log.md`. This is handled by `log.ts`.

*   **Format**: Entries are stored under H2 headers containing the date, verb, and subject: `## [YYYY-MM-DD] verb | subject` [packages/core/src/log.ts:22-22]().
*   **Operations**:
    *   `appendEntry`: Adds a new log entry to the end of the file, auto-generating the date if omitted [packages/core/src/log.ts:17-26]().
    *   `readLog`: Parses the entire log into `LogEntry` objects [packages/core/src/log.ts:32-83]().
    *   `getRecentEntries`: Retrieves the last $N$ entries for display in UIs or status reports [packages/core/src/log.ts:89-98]().

Sources: [packages/core/src/log.ts:5-98]()

## Source File Helpers

The `sources.ts` module provides utilities for managing the "Raw Sources" layer (files that have not yet been ingested into the wiki).

### `listSources`
The `listSources` function [packages/core/src/sources.ts:22-53]() scans the `raw/` directory and returns a `SourceFile` object for every file found. Metadata collected includes:
*   `size`: File size in bytes [packages/core/src/sources.ts:11-11]().
*   `modified`: ISO string of the last modification time [packages/core/src/sources.ts:12-12]().
*   `extension`: File extension including the dot [packages/core/src/sources.ts:15-15]().

Sources: [packages/core/src/sources.ts:5-53]()

## Summary of Data Flow

"Wiki Data Interaction Flow"
```mermaid
sequenceDiagram
    participant U as UserOrAgent
    participant W as wiki.ts
    participant I as index-ops.ts
    participant L as log.ts
    participant FS as FileSystem

    U->>W: createEntityPage(name, content)
    W->>FS: writePage(entities/name.md)
    W->>I: addEntry(indexPath, indexEntry)
    I->>FS: writeIndex(index.md)
    U->>L: appendEntry(logPath, {verb: 'created', ...})
    L->>FS: appendFile(log.md)
```
Sources: [packages/core/src/wiki.ts:104-137](), [packages/core/src/index-ops.ts:157-164](), [packages/core/src/log.ts:17-26]()

---

# Page: Ingestion Pipeline

# Ingestion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/bulk-ingest.ts](packages/core/src/bulk-ingest.ts)
- [packages/core/src/ingest-context.ts](packages/core/src/ingest-context.ts)
- [packages/core/src/ingest.ts](packages/core/src/ingest.ts)

</details>



The ingestion pipeline is responsible for transforming raw source files into structured wiki pages. This lifecycle involves path validation, content extraction, slug generation, and indexing. The pipeline supports both individual file ingestion and high-throughput batch processing.

Sources: [packages/core/src/ingest.ts:30-180](), [packages/core/src/bulk-ingest.ts:33-107](), [packages/core/src/ingest-context.ts:146-222]()

## Core Ingestion Lifecycle

The primary entry point for ingestion is `ingestSource`. It performs a mechanical transformation of a raw file into a `source` type wiki page.

### Ingestion Data Flow
The following diagram illustrates the transition from a raw file on disk to a structured entity in the Wiki Layer.

**Diagram: Raw Source to Wiki Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space: @llmwiki/core"
        A["ingestSource()"]
        B["slugify()"]
        C["writePage()"]
        D["addEntry()"]
        E["appendEntry()"]
    end

    subgraph "Natural Language / File Space"
        F["Raw File: 'Project Alpha.pdf'"]
        G["Wiki Page: 'sources/project-alpha-summary.md'"]
        H["index.md (Entry List)"]
        I["log.md (Activity History)"]
    end

    F -- "sourcePath" --> A
    A -- "filename" --> B
    B -- "slug" --> G
    A -- "metadata + excerpt" --> C
    C --> G
    A -- "path + category" --> D
    D --> H
    A -- "verb: 'ingested'" --> E
    E --> I
```
Sources: [packages/core/src/ingest.ts:30-35](), [packages/core/src/utils.ts:5-11](), [packages/core/src/ingest.ts:134-166]()

### Key Implementation Steps
1.  **Path Validation**: The system ensures the `wiki/` directory is initialized [packages/core/src/ingest.ts:42-52]() and validates that the source path does not escape the project root to prevent path traversal [packages/core/src/ingest.ts:55-68]().
2.  **Slug Generation**: The `slugify` function converts filenames (e.g., `Technical Doc v1.pdf`) into clean identifiers (e.g., `technical-doc-v1`) by stripping extensions and replacing non-alphanumeric characters with hyphens [packages/core/src/utils.ts:5-11]().
3.  **Duplicate Detection**: By default, if a summary page for the slug already exists in `wiki/sources/`, the process returns a `skipped` status [packages/core/src/ingest.ts:98-117]().
4.  **Content Preview**: An excerpt of the first 500 characters is generated for the summary page body [packages/core/src/ingest.ts:120-122]().
5.  **Side Effects**:
    *   **Page Creation**: Writes a Markdown file with `type: source` frontmatter [packages/core/src/ingest.ts:134-144]().
    *   **Index Update**: Calls `addEntry` to register the new page in `index.md` [packages/core/src/ingest.ts:151-157]().
    *   **Logging**: Calls `appendEntry` to record the "ingested" event in `log.md` [packages/core/src/ingest.ts:161-165]().

Sources: [packages/core/src/ingest.ts:42-68](), [packages/core/src/utils.ts:5-11](), [packages/core/src/ingest.ts:98-122](), [packages/core/src/ingest.ts:134-165]()

## Bulk Ingestion

The `bulkIngest` function allows for batch processing of entire directories. It iterates through files discovered via `listSources` and invokes `ingestSource` for each.

**Diagram: Bulk Ingest Control Flow**
```mermaid
flowchart TD
    subgraph "Code Entity Space: @llmwiki/core"
        A["bulkIngest()"]
        B["directoryExists()"]
        C["listSources()"]
        D["slugify()"]
        E["ingestSource()"]
    end

    subgraph "Natural Language / File Space"
        F["rawDir"]
        G["wikiDir/wiki"]
        H["sources/slug-summary.md"]
    end

    F -- "rawDir" --> A
    G -- "wikiDir" --> B
    B -- "exists" --> A
    F -- "rawDir" --> C
    C -- "source.name" --> D
    D -- "slug" --> H
    H -- "access()" --> A
    A -- "sourcePath" --> E
    E -- "IngestResult" --> A
```
Sources: [packages/core/src/bulk-ingest.ts:33-107](), [packages/core/src/bulk-ingest.ts:73-89]()

### BulkIngestResult Schema
The function returns a comprehensive report of the batch operation:
| Property | Type | Description |
| :--- | :--- | :--- |
| `total` | `number` | Total files discovered in the raw directory. |
| `ingested` | `number` | Number of files successfully written to the wiki. |
| `skipped` | `number` | Number of files skipped (already existed and `force: false`). |
| `failed` | `number` | Number of files that encountered errors during ingestion. |
| `files` | `Array` | List of objects containing individual `file` path and `status`. |

Sources: [packages/core/src/bulk-ingest.ts:22-31]()

## Contextual Enrichment (`ingestWithContext`)

While `ingestSource` handles the mechanical file operations, `ingestWithContext` provides the "Smart Ingest" capabilities used by LLM agents. It enriches the standard `IngestResult` with semantic metadata.

Sources: [packages/core/src/ingest-context.ts:146-222]()

### Enrichment Steps
1.  **Content Type Detection**: Maps file extensions to internal types like `markdown`, `pdf`, `word`, or `latex` [packages/core/src/ingest-context.ts:44-64]().
2.  **Keyword Extraction**: Extracts up to 200 unique, non-stop-word keywords from the first 2000 characters of the text [packages/core/src/ingest-context.ts:74-91]().
3.  **Related Page Discovery**: Uses the extracted keywords to perform a `queryWiki` call, identifying existing pages that might be relevant to the new source [packages/core/src/ingest-context.ts:187-197]().
4.  **Action Suggestions**: Generates a list of `suggested_actions` (e.g., "Create entity pages", "Add crosslinks") based on whether related pages were found [packages/core/src/ingest-context.ts:95-132]().

Sources: [packages/core/src/ingest-context.ts:44-64](), [packages/core/src/ingest-context.ts:74-91](), [packages/core/src/ingest-context.ts:95-132](), [packages/core/src/ingest-context.ts:187-197]()

### IngestWithContextResult Schema
```typescript
export interface IngestWithContextResult {
  ingest: IngestResult;           // The mechanical result from ingestSource
  source_word_count: number;      // Total words in the source
  source_content_type: string;    // Detected type (e.g., 'pdf')
  related_pages: PageInfo[];      // Search results for keyword overlap
  suggested_actions: string[];    // Recommended next steps for the agent
}
```
Sources: [packages/core/src/ingest-context.ts:16-27](), [packages/core/src/ingest-context.ts:146-151]()

## Summary of Key Entities

| Function | File | Role |
| :--- | :--- | :--- |
| `ingestSource` | `ingest.ts` | Core logic for single-file ingestion and indexing. |
| `bulkIngest` | `bulk-ingest.ts` | Orchestrator for batch processing multiple sources. |
| `ingestWithContext` | `ingest-context.ts` | High-level wrapper providing semantic enrichment for LLMs. |
| `slugify` | `utils.ts` | Standardizes filenames into URL/file-friendly slugs. |
| `detectContentType` | `ingest-context.ts` | Heuristic mapping of extensions to content categories. |

Sources: [packages/core/src/ingest.ts:30](), [packages/core/src/bulk-ingest.ts:33](), [packages/core/src/ingest-context.ts:146](), [packages/core/src/utils.ts:5](), [packages/core/src/ingest-context.ts:44]()

---

# Page: Search, Query, and Status

# Search, Query, and Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/query.ts](packages/core/src/query.ts)
- [packages/core/src/search.ts](packages/core/src/search.ts)
- [packages/core/src/status.ts](packages/core/src/status.ts)

</details>



This section documents the discovery and introspection capabilities of `@llmwiki/core`. It covers the weighted full-text search algorithm, the structured query engine that generates persistence-ready results, and the status aggregation logic used to monitor the health of the wiki workspace.

## Weighted Search Algorithm

The fundamental unit of discovery in LLM Wiki is a case-insensitive occurrence counter located in `search.ts`. This utility provides the basis for the weighted scoring system used during queries.

### Occurrence Counting
The `countOccurrences` function [packages/core/src/search.ts:4-15]() performs a non-overlapping search for a specific term within a block of text. It normalizes both the haystack and the needle to lowercase before iterating with `indexOf`.

### Scoring Heuristics
When a query is executed via `queryWiki` [packages/core/src/query.ts:41-161](), the system applies a 3-2-1 weighting strategy to determine the relevance of a page based on where the search terms appear:

| Field | Weight | Source |
| :--- | :--- | :--- |
| **Title** | 3× | `IndexEntry.title` from `index.md` |
| **Summary** | 2× | `IndexEntry.summary` from `index.md` |
| **Body** | 1× | Full text of the `.md` file |

Sources: [packages/core/src/search.ts:1-15](), [packages/core/src/query.ts:73-109]()

## Query Engine (`query.ts`)

The `queryWiki` function provides a high-level interface for searching the wiki. It integrates the `index.md` file for fast metadata lookup and falls back to reading individual page bodies for deep content analysis.

### Data Flow: Query Execution
The following diagram illustrates how a natural language query string is transformed into a scored `QueryOutput` object.

**Query Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["queryStr (string)"]
    end

    subgraph "Code Entity Space: packages/core/src/query.ts"
        QW["queryWiki()"]
        SQ["slugifyQuery()"]
        CO["countOccurrences()"]
    end

    subgraph "FileSystem Space: .wiki/"
        Index["index.md"]
        Pages["entities/*.md, concepts/*.md"]
        Log["log.md"]
    end

    Input --> QW
    QW --> Index
    Index -- "IndexEntry[]" --> QW
    QW -- "Score Title (3x) & Summary (2x)" --> CO
    QW --> Pages
    Pages -- "Page Body" --> QW
    QW -- "Score Body (1x)" --> CO
    
    QW -- "If save=true" --> SQ
    SQ -- "Slug" --> Write["writePage()"]
    Write --> Log["appendEntry()"]
```
Sources: [packages/core/src/query.ts:41-161](), [packages/core/src/search.ts:4-15](), [packages/core/src/index-ops.ts:20-82]()

### Result Persistence
If the `save` parameter is set to `true`, the engine:
1.  **Slugifies** the query string into a filename (e.g., "Neural Networks" → `queries/neural-networks.md`) [packages/core/src/query.ts:30-36]().
2.  **Generates** a new wiki page with `type: query` in the frontmatter [packages/core/src/query.ts:140-148]().
3.  **Logs** the action in `log.md` with the verb `queried` [packages/core/src/query.ts:151-155]().

Sources: [packages/core/src/query.ts:30-36](), [packages/core/src/query.ts:140-148](), [packages/core/src/query.ts:151-155]()

## Wiki Status Aggregation (`status.ts`)

The `getWikiStatus` function [packages/core/src/status.ts:27-97]() provides a snapshot of the workspace's health and scale. It aggregates data from the `raw/` directory, the `wiki/` directory, the index, and the append-only log.

### Status Metrics
The `StatusResult` interface [packages/core/src/status.ts:12-21]() includes the following calculated fields:

*   **Source Count**: Total files in the `raw/` directory [packages/core/src/status.ts:35-42]().
*   **Wiki Page Count**: Total `.md` files in `wiki/`, excluding `index.md` and `log.md` [packages/core/src/status.ts:45-50]().
*   **Last Ingest/Lint Dates**: Extracted by filtering `log.md` entries for specific verbs [packages/core/src/status.ts:53-69]().
*   **Orphan Page Count**: Number of wiki pages that exist on disk but are not listed in `index.md` [packages/core/src/status.ts:72-78]().
*   **Index Coverage**: Percentage of wiki pages that are correctly indexed [packages/core/src/status.ts:81-85]().

Sources: [packages/core/src/status.ts:12-21](), [packages/core/src/status.ts:35-42](), [packages/core/src/status.ts:45-50](), [packages/core/src/status.ts:53-69](), [packages/core/src/status.ts:72-78](), [packages/core/src/status.ts:81-85]()

### Status Data Flow
The status module bridges high-level workspace concepts to low-level file system operations.

**Status Aggregation Logic**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Status["Wiki Status Report"]
    end

    subgraph "Code Entity Space: packages/core/src/status.ts"
        GS["getWikiStatus()"]
        LP["listPages()"]
        RI["readIndex()"]
        RL["readLog()"]
    end

    subgraph "FileSystem Space"
        RawDir["/raw/"]
        WikiDir["/wiki/"]
        IndexFile["index.md"]
        LogFile["log.md"]
    end

    GS --> RawDir
    GS --> LP
    LP --> WikiDir
    GS --> RI
    RI --> IndexFile
    GS --> RL
    RL --> LogFile
    
    GS -- "StatusResult" --> Status
```
Sources: [packages/core/src/status.ts:27-97](), [packages/core/src/wiki.ts:89-105](), [packages/core/src/log.ts:14-68]()

## Implementation Details

### Query Output Structure
The `QueryOutput` [packages/core/src/query.ts:18-25]() ensures that agents and UI components receive standardized data, including excerpts generated by the `excerpt` utility [packages/core/src/query.ts:107]().

```typescript
export interface QueryOutput {
  command: string;      // Always 'query'
  api_version: string;  // Current API version
  query: string;        // The original query string
  matches: number;      // Count of results
  results: QueryResult[];
  saved?: string;       // Path to saved query page, if applicable
}
```
Sources: [packages/core/src/query.ts:11-25]()

### Error Handling
The query and status functions are designed to be resilient to uninitialized workspaces. If `wiki/` or `raw/` directories are missing, the functions return empty results or zeroed metrics rather than throwing, using the `isNotFoundError` helper [packages/core/src/query.ts:50-58](), [packages/core/src/status.ts:39-42]().

Sources: [packages/core/src/query.ts:50-58](), [packages/core/src/query.ts:98-101](), [packages/core/src/status.ts:39-42]()

---

# Page: Linting and Health Checks

# Linting and Health Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/lint.ts](packages/core/src/lint.ts)
- [tests/shared/lint-fix.test.ts](tests/shared/lint-fix.test.ts)
- [tests/shared/lint.test.ts](tests/shared/lint.test.ts)

</details>



The LLM Wiki system includes a robust linting and health check engine designed to maintain the integrity of the knowledge base. This system identifies structural issues, missing metadata, and broken relationships between pages, providing both diagnostic reports and automated repair capabilities.

## Overview

The linting system is implemented in `packages/core/src/lint.ts` [packages/core/src/lint.ts:1-472](). It operates by scanning the `.wiki/` directory, analyzing the `index.md` file, and parsing the frontmatter and body of all Markdown pages to build a comprehensive graph of the wiki's health.

### Key Data Structures

#### LintFinding
The `LintFinding` interface represents a single issue discovered during a scan.
[packages/core/src/lint.ts:8-13]()

| Property | Type | Description |
| :--- | :--- | :--- |
| `severity` | `'error' \| 'warning' \| 'info'` | The impact level of the finding. |
| `category` | `string` | The type of check (e.g., `broken-links`). |
| `message` | `string` | Human-readable description of the issue. |
| `file` | `string` (optional) | Relative path to the file where the issue was found. |

#### LintResult
The `LintResult` interface provides a comprehensive summary of a linting run, including aggregate counts and versioning information.
[packages/core/src/lint.ts:15-23]()

Sources: [packages/core/src/lint.ts:8-23]()

---

## Lint Categories

The system implements six distinct linting categories. Each category targets a specific aspect of wiki health.

### 1. Broken Links (`broken-links`)
Identifies Markdown links that point to files that do not exist within the wiki directory. It resolves relative paths based on the source page's location and ignores external URLs (`http`/`https`).
[packages/core/src/lint.ts:102-116](), [tests/shared/lint.test.ts:77-90]()

### 2. Orphan Pages (`orphan-pages`)
Detects unreferenced content. A page is considered an orphan if it has no inbound links from other pages AND is not listed in `index.md`.
[packages/core/src/lint.ts:119-130]()

### 3. Index Completeness (`index-completeness`)
Ensures that every physical `.md` file in the wiki (excluding `index.md` and `log.md`) has a corresponding entry in `index.md`.
[packages/core/src/lint.ts:133-144]()

### 4. Stale Entries (`stale-entries`)
The inverse of index completeness. It identifies entries in `index.md` that point to file paths that no longer exist on disk.
[packages/core/src/lint.ts:147-160]()

### 5. Missing Pages (`missing-pages`)
A specialized `info` category that dedupes unique missing link targets across the entire wiki, highlighting content gaps that may need to be created.
[packages/core/src/lint.ts:163-178]()

### 6. Frontmatter Validation (`frontmatter-validation`)
Validates the YAML frontmatter of pages, checking for required fields like `type` and `title`, and verifying that `type` is one of the permitted values (`entity`, `concept`, `source`, `summary`, `query`).
[packages/core/src/lint.ts:181-199]()

Sources: [packages/core/src/lint.ts:102-199](), [tests/shared/lint.test.ts:9-155]()

---

## Data Flow and Implementation

The `lintWiki` function follows a multi-step pipeline to gather the necessary context before executing individual checks.

Title: Linting Logic Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["IsThisLinkValid"]
        B["IsThisPageReachable"]
        C["IsTheIndexUpToDate"]
    end

    subgraph "Code Entity Space: packages/core/src/lint.ts"
        A -->|"Check existingPagePaths"| D["lintWiki()"]
        B -->|"Check inboundLinks and indexedPaths"| D
        C -->|"Compare indexEntries vs wikiPages"| D
        
        D --> E["listPages()"]
        D --> F["readPage()"]
        D --> G["getPageLinks()"]
        D --> H["readIndex()"]
    end

    E -.->|"Scans"| I[".wiki/ directory"]
    H -.->|"Parses"| J[".wiki/index.md"]
```
Sources: [packages/core/src/lint.ts:46-100]()

### Implementation Detail: `lintWiki`
The function first filters out non-content files (like the index and log) using `listPages` [packages/core/src/lint.ts:60-64](). It then populates several internal collections:
- `pageContents`: Maps full paths to body text. [packages/core/src/lint.ts:72-80]()
- `pageFrontmatter`: Maps paths to parsed frontmatter objects. [packages/core/src/lint.ts:73-81]()
- `pageLinks`: Maps pages to their resolved relative link targets. [packages/core/src/lint.ts:74-90]()
- `inboundLinks`: A set of all paths referenced by at least one other page. [packages/core/src/lint.ts:75-88]()

Sources: [packages/core/src/lint.ts:46-100]()

---

## Automated Repair: `lintFix`

The `lintFix` function provides an auto-repair capability that resolves findings discovered by `lintWiki`.

### Fix Strategies
| Category | Repair Action |
| :--- | :--- |
| `stale-entries` | Removes the entry from `index.md` using `removeEntry`. |
| `index-completeness` | Adds a new entry to `index.md` using `addEntry`, deriving the title from frontmatter or the filename. |
| `frontmatter-validation` | Injects missing fields (default `type: 'entity'`, empty `tags: []`, or derived `title`) into the file using `writePage`. |

Title: Auto-Repair Sequence
```mermaid
sequenceDiagram
    autonumber
    participant User as "Developer / LLM"
    participant LF as "lintFix()"
    participant LW as "lintWiki()"
    participant IO as "index-ops.ts"
    participant W as "wiki.ts"

    User->>LF: "Fix my wiki"
    LF->>LW: "Get all findings"
    LW-->>LF: "List of LintFinding[]"
    
    loop "For each fixable finding"
        alt "Stale Entry"
            LF->>IO: "removeEntry()"
        else "Missing Index Entry"
            LF->>IO: "addEntry()"
        else "Invalid Frontmatter"
            LF->>W: "writePage()"
        end
    end
    LF-->>User: "FixResult"
```
Sources: [packages/core/src/lint.ts:255-356](), [tests/shared/lint-fix.test.ts:21-182]()

---

## Integration and Usage

### MCP Integration
The linting engine is exposed to LLMs via Model Context Protocol tools:
- `wiki_lint`: Calls `lintWiki` and returns a structured JSON summary.
- `wiki_fix`: Calls `lintFix` to perform automated maintenance.

### VS Code Integration
The VS Code extension uses `lintWiki` to populate the **Lint Findings** tree view (`LintFindingsTreeDataProvider`). The `llmwiki.fix` command triggers the `lintFix` function and provides direct progress reporting in the editor.

Sources: [packages/core/src/lint.ts:46-49](), [packages/core/src/lint.ts:255-258]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mcp-tools.md](docs/mcp-tools.md)
- [packages/core/src/mcp/bin.ts](packages/core/src/mcp/bin.ts)
- [packages/core/src/mcp/index.ts](packages/core/src/mcp/index.ts)
- [packages/core/src/mcp/server.ts](packages/core/src/mcp/server.ts)

</details>



This page provides an overview of the Model Context Protocol (MCP) server implemented in `@llmwiki/core` [packages/core/src/mcp/bin.ts:1-3](). It acts as a bridge between LLM agents and the wiki filesystem, exposing read and write tools, prompt templates, and resources over a stdio transport layer.

For detailed references, see the child pages:
- [MCP Read Tools Reference](#3.1) — Reference for the 7 read tools (`wiki_status`, `wiki_query`, `wiki_lint`, `wiki_list_pages`, `wiki_list_sources`, `wiki_read_page`, `wiki_read_index`).
- [MCP Write Tools Reference](#3.2) — Reference for the 7 write tools (`wiki_write_page`, `wiki_create_entity/concept`, `wiki_update_page`, `wiki_add_crosslinks`, `wiki_update_index`, `wiki_ingest_with_context`).
- [Smart Ingest Workflow](#3.3) — Guide to the smart ingest pattern, MCP prompts, and resources.

---

## Architecture Overview

The server is built using the `@modelcontextprotocol/sdk` and connects the **Natural Language Space** (LLM agent requests) to the **Code Entity Space** (under `packages/core/src/mcp/`) [packages/core/src/mcp/server.ts:1-10](). 

### Process Lifecycle
1. **Launcher**: The `llmwiki-mcp` binary [packages/core/src/mcp/bin.ts:1-23]() resolves the wiki root directory and starts the server.
2. **Creation**: `createMcpServer()` [packages/core/src/mcp/server.ts:25-65]() initializes the MCP `Server` instance with tool, resource, and prompt capabilities.
3. **Transport**: Connection is established via `StdioServerTransport` [packages/core/src/mcp/bin.ts:44-45]() for standard input/output communication.
4. **Dispatch**: Requests are parsed through `CallToolRequestSchema` and routed via `handleReadToolCall` or `handleWriteToolCall` [packages/core/src/mcp/server.ts:37-56]().

### Natural Language to Code Entity Mapping

This diagram maps protocol-level JSON requests from LLM agents to specific handler functions and core logic modules within `@llmwiki/core`.

**MCP Tool Dispatch Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ToolCallRequest (JSON)"]
    end

    subgraph "MCP Server Layer (packages/core/src/mcp/)"
        B["CallToolRequestSchema Handler in server.ts"]
        C["handleReadToolCall() in read-tools.ts"]
        D["handleWriteToolCall() in write-tools.ts"]
    end

    subgraph "Code Entity Space (packages/core/src/)"
        E["queryWiki() in query.ts"]
        F["lintWiki() in lint.ts"]
        G["writePage() in wiki.ts"]
        H["ingestSource() in ingest.ts"]
    end

    A --> B
    B -- "name in READ_TOOL_NAMES" --> C
    B -- "name in WRITE_TOOL_NAMES" --> D
    C --> E
    C --> F
    D --> G
    D --> H
```
Sources: [packages/core/src/mcp/server.ts:37-56](), [packages/core/src/mcp/read-tools.ts:1-20](), [packages/core/src/mcp/write-tools.ts:1-20]()

---

## Tool Categories and Summary

The MCP server exposes **14 tools** divided evenly between read-only inspection and state-modifying maintenance.

| Category | Tool Count | Description & Child Reference |
| :--- | :--- | :--- |
| **Read Tools** | 7 | Inspection, search, listing, and health checks. For schemas and outputs, see [MCP Read Tools Reference](#3.1). |
| **Write Tools** | 7 | Creation, cross-linking, and context ingestion. For schemas and outputs, see [MCP Write Tools Reference](#3.2). |

---

## Data Flow: Smart Ingest Workflow

Rather than simple file duplication, the MCP server supports a structured **Smart Ingest** pattern where agents evaluate raw sources, create correctly typed entities or concepts, cross-link them, and verify index integrity.

**Smart Ingest Sequence**
```mermaid
sequenceDiagram
    participant Agent as "LLM Agent"
    participant MCP as "createMcpServer in server.ts"
    participant Core as "@llmwiki/core"

    Agent->>MCP: "wiki_ingest_with_context(source, context)"
    MCP->>Core: "ingestSource() in ingest.ts"
    Core-->>MCP: "IngestResult"
    MCP-->>Agent: "JSON Result (Slug, Path)"
    
    Note over Agent, Core: "Agent analyzes and builds relations"
    
    Agent->>MCP: "wiki_create_entity(metadata)"
    Agent->>MCP: "wiki_add_crosslinks(targets)"
    Agent->>MCP: "wiki_lint(category='broken-links')"
    
    MCP-->>Agent: "LintFindings (Status OK)"
```
Sources: [docs/mcp-tools.md:253-280](), [packages/core/src/ingest.ts:1-50]()

For a comprehensive walkthrough of this pattern, see [Smart Ingest Workflow](#3.3).

---

## Security and Constraints

The server enforces strict boundaries to protect host filesystems:
- **Path Confinement**: Tool handlers use validation checks such as `assertWithinDir` to ensure file operations remain inside the designated `wikiRoot` [packages/core/src/mcp/read-tools.ts:1-10]().
- **Stdio Isolation**: Operating over stdio ensures the process inherits permissions safely from the host extension or editor instance [packages/core/src/mcp/bin.ts:12-45]().
- **Structured JSON Responses**: All responses adhere to standard JSON content shapes, returning `{ isError: true }` blocks upon exception handling [packages/core/src/mcp/server.ts:49-56]().

Sources: [docs/mcp-tools.md:30-43](), [packages/core/src/mcp/server.ts:49-56]()

---

# Page: MCP Read Tools Reference

# MCP Read Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mcp-tools.md](docs/mcp-tools.md)
- [packages/core/src/mcp/read-tools.ts](packages/core/src/mcp/read-tools.ts)
- [tests/shared/mcp/server-integration.test.ts](tests/shared/mcp/server-integration.test.ts)

</details>



The `llmwiki` Model Context Protocol (MCP) server provides 7 read-only tools designed to allow MCP clients—such as LLM agents or VS Code extensions—to inspect, query, and audit the wiki workspace. These tools bridge the gap between the natural language intent of an agent and the underlying file-based storage of the wiki.

## Architecture and Data Flow

Read tools are implemented in `@llmwiki/core` (`[packages/core/src/mcp/read-tools.ts:18-108]()`) and follow a request-response pattern over the MCP stdio transport. When a tool is called, the `handleReadToolCall` function (`[packages/core/src/mcp/read-tools.ts:149-205]`) dispatches the request to the appropriate core logic function.

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language tool requests are mapped to specific code entities and data structures within the `@llmwiki/core` package.

**Read Tool Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (MCP Client)"
        A["'How healthy is my wiki?'"] -- "tool: wiki_status" --> B["MCP Server"]
        C["'Search for Transformers'"] -- "tool: wiki_query" --> B
        D["'Read the page about AI'"] -- "tool: wiki_read_page" --> B
    end

    subgraph "Code Entity Space (@llmwiki/core)"
        B -- "calls" --> E["handleReadToolCall()"]
        E -- "dispatch" --> F["getWikiStatus()"]
        E -- "dispatch" --> G["queryWiki()"]
        E -- "dispatch" --> H["readPage()"]
        
        F -- "reads" --> I["status.ts"]
        G -- "reads" --> J["query.ts"]
        H -- "reads" --> K["wiki.ts"]
    end
```
**Sources:** [packages/core/src/mcp/read-tools.ts:149-205](), [docs/mcp-tools.md:30-43]()

### Tool Execution Flow

Every read tool request passes through a validation layer to ensure path safety and argument integrity before interacting with the file system.

**Read Tool Data Flow**
```mermaid
sequenceDiagram
    participant Agent as MCP Client
    participant Server as handleReadToolCall
    participant Guard as assertWithinDir
    participant Core as Core Logic (@llmwiki/core)
    participant FS as .wiki/ Directory

    Agent->>Server: Tool Call (e.g., wiki_read_page)
    Server->>Guard: Validate path (prevent traversal)
    Guard-->>Server: Path Validated
    Server->>Core: Call core function (e.g., readPage)
    Core->>FS: Read Markdown/JSON
    FS-->>Core: Raw Content
    Core-->>Server: Parsed Object
    Server-->>Agent: JSON Response
```
**Sources:** [packages/core/src/mcp/read-tools.ts:139-146](), [packages/core/src/mcp/read-tools.ts:149-205]()

---

## Tool Reference

### 1. `wiki_status`
Returns high-level health and size metrics for the wiki workspace.

*   **Input**: `{}` (No parameters)
*   **Implementation**: Calls `getWikiStatus(wikiRoot)` (`[packages/core/src/mcp/read-tools.ts:160-160]()`).
*   **Output Shape**:
    | Field | Type | Description |
    | :--- | :--- | :--- |
    | `sourceCount` | `number` | Total raw source files in `raw/` |
    | `wikiPageCount` | `number` | Total generated pages in `wiki/` |
    | `lastIngestDate` | `string` | ISO timestamp of last ingest |
    | `lastLintDate` | `string` | ISO timestamp of last lint |
    | `orphanPageCount` | `number` | Pages not in `index.md` |
    | `indexCoveragePct`| `number` | Percentage of pages indexed |

**Sources:** [docs/mcp-tools.md:69-105](), [packages/core/src/mcp/read-tools.ts:19-29]()

### 2. `wiki_query`
Performs a weighted full-text search across all wiki pages.

*   **Input**: `{ "query": string }`
*   **Implementation**: Calls `queryWiki(query, wikiRoot)` (`[packages/core/src/mcp/read-tools.ts:162-165]()`).
*   **Relevance Scoring**:
    *   Title Match: 3x weight
    *   Summary Match: 2x weight
    *   Body Match: 1x weight
*   **Output**: Array of `{ title, path, score, excerpt }`.

**Sources:** [docs/mcp-tools.md:109-151](), [packages/core/src/mcp/read-tools.ts:31-42]()

### 3. `wiki_lint`
Audits the wiki for structural integrity issues.

*   **Input**: `{ "category"?: string }`
*   **Categories**: `broken-links`, `orphan-pages`, `index-completeness`, `stale-entries`, `missing-pages`, `frontmatter-validation`.
*   **Implementation**: Calls `lintWiki(wikiRoot, categories)` (`[packages/core/src/mcp/read-tools.ts:167-172]()`).
*   **Output**: Object containing `findings` array and `errorCount`, `warningCount`, `infoCount`.

**Sources:** [docs/mcp-tools.md:155-194](), [packages/core/src/mcp/read-tools.ts:44-58]()

### 4. `wiki_list_pages`
Lists all generated wiki pages and their metadata.

*   **Input**: `{}`
*   **Implementation**: Iterates over `listPages()` and calls `readPage()` for each to extract frontmatter (`[packages/core/src/mcp/read-tools.ts:174-188]()`).
*   **Output**: Array of `{ path, frontmatter }`.

**Sources:** [docs/mcp-tools.md:198-234](), [packages/core/src/mcp/read-tools.ts:60-69]()

### 5. `wiki_list_sources`
Lists all files in the `raw/` directory that are available for ingestion.

*   **Input**: `{}`
*   **Implementation**: Calls `listSources(rawDir)` (`[packages/core/src/mcp/read-tools.ts:190-191]()`).
*   **Output**: Array of `{ name, path, size, mtime, extension }`.

**Sources:** [docs/mcp-tools.md:238-242](), [packages/core/src/mcp/read-tools.ts:71-80]()

### 6. `wiki_read_page`
Retrieves the full content and metadata of a specific wiki page.

*   **Input**: `{ "path": string }` (e.g., `"entities/openai.md"`)
*   **Security**: Uses `assertWithinDir` to prevent path traversal attacks (`[packages/core/src/mcp/read-tools.ts:195-195]()`).
*   **Implementation**: Calls `readPage(fullPath)` (`[packages/core/src/mcp/read-tools.ts:196-196]()`).
*   **Output**: `{ frontmatter: object, body: string }`.

**Sources:** [packages/core/src/mcp/read-tools.ts:82-96](), [packages/core/src/mcp/read-tools.ts:139-146]()

### 7. `wiki_read_index`
Reads the central `index.md` file which serves as the wiki's registry.

*   **Input**: `{}`
*   **Implementation**: Calls `readIndex(indexPath)` (`[packages/core/src/mcp/read-tools.ts:200-200]()`).
*   **Output**: Array of `IndexEntry` objects (path, title, summary, category, tags).

**Sources:** [packages/core/src/mcp/read-tools.ts:98-107](), [packages/core/src/index-ops.ts:21-21]()

---

## Resource-Based Alternatives

In addition to tools, the MCP server exposes **Resources**, which allow agents to browse the wiki without explicit tool execution (`[packages/core/src/mcp/resources.ts:39-85]()`, `[tests/shared/mcp/resources.test.ts:127-155]()`).

| Resource URI | Description | MIME Type |
| :--- | :--- | :--- |
| `resource://wiki/index` | Full wiki index | `application/json` |
| `resource://wiki/pages` | List of all pages | `application/json` |
| `resource://wiki/sources` | List of all raw sources | `application/json` |
| `resource://wiki/pages/{path}` | Single page content | `application/json` |
| `resource://wiki/sources/{path}` | Raw source content | `text/plain` |

**Sources:** [packages/core/src/mcp/resources.ts:39-85](), [tests/shared/mcp/resources.test.ts:127-155]()

---

# Page: MCP Write Tools Reference

# MCP Write Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/mcp/write-tools.ts](packages/core/src/mcp/write-tools.ts)
- [tests/shared/crosslinks.test.ts](tests/shared/crosslinks.test.ts)
- [tests/shared/mcp/crosslinks-index.test.ts](tests/shared/mcp/crosslinks-index.test.ts)
- [tests/shared/mcp/write-tools.test.ts](tests/shared/mcp/write-tools.test.ts)
- [tests/shared/update-index-entry.test.ts](tests/shared/update-index-entry.test.ts)
- [tests/shared/wiki-create-pages.test.ts](tests/shared/wiki-create-pages.test.ts)

</details>



The purpose and scope of this page is to provide a comprehensive technical reference for the 7 write tools exposed by the `llmwiki` Model Context Protocol (MCP) server: `wiki_write_page`, `wiki_create_entity`, `wiki_create_concept`, `wiki_update_page`, `wiki_add_crosslinks`, `wiki_update_index`, and `wiki_ingest_with_context`. These tools allow programmatic modification of the wiki while maintaining internal schema rules, index synchronization, and file system boundaries.

## Architecture and Data Flow

Write tools are implemented in the `@llmwiki/core` package. When an MCP client invokes a write tool, the request is dispatched through `handleWriteToolCall`, which validates inputs, checks path constraints, and interacts directly with core file input/output and indexing functions.

### Write Operation Lifecycle

The following diagram illustrates the data flow from an MCP tool call through the core logic to the underlying storage layer.

**Figure: MCP Write Tool Data Flow**
```mermaid
graph TD
    subgraph "MCP Server Layer"
        A["handleWriteToolCall"] -- "Validates Schema" --> B["WRITE_TOOLS Definitions"]
        B -- "Path Security Check" --> C["assertWithinDir"]
    end

    subgraph "Core Logic (@llmwiki/core)"
        C -- "wiki_write_page" --> D["writePage()"]
        C -- "wiki_create_entity" --> E["createEntityPage()"]
        C -- "wiki_update_index" --> F["updateIndexEntry()"]
        C -- "wiki_ingest_with_context" --> G["ingestWithContext()"]
    end

    subgraph "Storage Layer (Code Entity Space)"
        D -- "File I/O" --> H[".wiki/pages/*.md"]
        E -- "File I/O" --> H
        D -- "Index Sync" --> I[".wiki/index.md"]
        F -- "Index Update" --> I
        G -- "Raw Management" --> J[".wiki/raw/"]
    end

    style A stroke-width:2px
    style D stroke-width:2px
    style H stroke-width:2px
```
Sources: [packages/core/src/mcp/write-tools.ts:15-213](), [packages/core/src/wiki.ts:60-120](), [packages/core/src/index-ops.ts:90-115]()

## Security Model

The write tools enforce several security constraints to prevent workspace corruption:
1. **Path Traversal Protection**: The `assertWithinDir` utility ensures all file operations remain within the `.wiki/` or project root directories [packages/core/src/mcp/read-tools.ts:205]().
2. **Input Size Limits**: Maximum body content is capped at 1,000,000 characters (`MAX_BODY_SIZE`) to prevent DoS attacks via unbounded input [packages/core/src/mcp/write-tools.ts:219-221]().
3. **Schema Validation**: Every tool call is strictly validated against `inputSchema` before execution [packages/core/src/mcp/write-tools.ts:16-213]().

Sources: [packages/core/src/mcp/write-tools.ts:219-225](), [packages/core/src/mcp/read-tools.ts:205]()

---

## Tool Reference

### `wiki_write_page`
Creates or overwrites a wiki page. This is the primary tool for general content creation. It automatically generates the required frontmatter and updates the `index.md` entry.

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `pagePath` | string | Yes | Path relative to `wiki/` (e.g., `concepts/ai.md`) |
| `title` | string | Yes | The display title of the page |
| `type` | string | Yes | Metadata type (e.g., `entity`, `concept`, `source`) |
| `tags` | string[] | No | Optional array of tags |
| `body` | string | Yes | Markdown content |

**Implementation Detail**: This tool calls `writePage` [packages/core/src/wiki.ts:60-75]() and then derives a category from the `pagePath` to call `addEntry` in `index-ops.ts` [packages/core/src/index-ops.ts:117-145]().

Sources: [packages/core/src/mcp/write-tools.ts:18-49](), [tests/shared/mcp/write-tools.test.ts:29-56]()

### `wiki_create_entity` & `wiki_create_concept`
Specialized wrappers for creating standard wiki types. They handle slugification of the name automatically (e.g., "Artificial Intelligence" becomes `concepts/artificial-intelligence.md`).

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `name` | string | Yes | Name used for title and slugified filename |
| `content` | string | Yes | Markdown body content |
| `tags` | string[] | No | Optional tags |

**Logic Flow**:
1. Slugify the `name` using `slugify()` [packages/core/src/utils.ts:1-10]().
2. Call `createEntityPage` or `createConceptPage` [packages/core/src/wiki.ts:230-280]().
3. Update the index with a new `IndexEntry`.

Sources: [packages/core/src/mcp/write-tools.ts:50-99](), [tests/shared/wiki-create-pages.test.ts:21-50]()

### `wiki_update_page`
Performs partial updates to an existing page. It can merge frontmatter (title, type, tags) and either append to or replace the body.

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `pagePath` | string | Yes | Target page path |
| `title` | string | No | New title (merges if provided) |
| `bodyAppend` | string | No | Appends to existing body |
| `bodyReplace` | string | No | Replaces entire body |

Sources: [packages/core/src/mcp/write-tools.ts:100-136](), [tests/shared/mcp/write-tools.test.ts:168-200]()

### `wiki_add_crosslinks`
Appends a "See also" section to the bottom of a page with links to other wiki pages. It validates that all target pages exist before writing.

**Code Entity Mapping**:
- **Source**: `handleWriteToolCall` for `wiki_add_crosslinks` [packages/core/src/mcp/write-tools.ts:370-400]()
- **Internal Function**: `addCrosslinks` in `wiki.ts` [packages/core/src/wiki.ts:300-330]()

Sources: [packages/core/src/mcp/write-tools.ts:138-157](), [packages/core/src/wiki.ts:300-330]()

### `wiki_update_index`
Directly modifies the metadata for a page entry in `index.md` without necessarily changing the page file itself. Useful for batch tagging or summary generation.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `summary` | string | Updates the `summary` field in `IndexEntry` |
| `category` | string | Moves the entry to a different index category |

Sources: [packages/core/src/mcp/write-tools.ts:159-186](), [packages/core/src/index-ops.ts:90-115]()

### `wiki_ingest_with_context`
An advanced ingestion tool that not only imports a raw source but also returns an `IngestContext` object. This context includes:
- `relatedPages`: Existing wiki pages that share tags or keywords.
- `suggestedActions`: Recommended next steps (e.g., "Create entity X").
- `contentAnalysis`: Word count and detected content type.

**Figure: Smart Ingest Pipeline**
```mermaid
sequenceDiagram
    participant Agent as "LLM Agent"
    participant Tool as "wiki_ingest_with_context"
    participant Pipe as "IngestionPipeline"
    participant Search as "SearchIndex"

    Agent->>Tool: sourcePath: "paper.pdf"
    Tool->>Pipe: ingestSource()
    Pipe-->>Tool: IngestResult (Slug, Path)
    Tool->>Search: queryWiki(sourceContent)
    Search-->>Tool: Related Pages
    Tool-->>Agent: IngestContext + Suggestions
```
Sources: [packages/core/src/mcp/write-tools.ts:188-212](), [packages/core/src/ingest-context.ts:10-50]()

## Integration Example

When an agent needs to add new information about a person discovered in a source file, it follows this sequence:

1. **Ingest**: `wiki_ingest_with_context(sourcePath: "interview.txt")`
2. **Create**: `wiki_create_entity(name: "John Doe", content: "...")`
3. **Link**: `wiki_add_crosslinks(pagePath: "entities/john-doe.md", targetPages: ["concepts/engineering.md"])`
4. **Index**: `wiki_update_index(pagePath: "entities/john-doe.md", summary: "Lead engineer at X")`

Sources: [tests/shared/mcp/server-integration.test.ts:155-165](), [docs/mcp-tools.md:25-27]()

---

# Page: Smart Ingest Workflow

# Smart Ingest Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/workflows/smart-ingest.md](docs/workflows/smart-ingest.md)
- [packages/core/src/mcp/prompts.ts](packages/core/src/mcp/prompts.ts)
- [packages/core/src/mcp/resources.ts](packages/core/src/mcp/resources.ts)
- [tests/shared/mcp/resources.test.ts](tests/shared/mcp/resources.test.ts)
- [tests/shared/mcp/smart-ingest-workflow.test.ts](tests/shared/mcp/smart-ingest-workflow.test.ts)

</details>



The **Smart Ingest Workflow** is the primary pattern for expanding a wiki using LLM assistance. While standard ingestion is a mechanical process of copying files and generating summaries, "Smart Ingest" uses contextual signals to connect new information to existing knowledge [docs/workflows/smart-ingest.md:5-17](). This workflow is facilitated by the Model Context Protocol (MCP) server provided by `@llmwiki/core` [docs/workflows/smart-ingest.md:19-23](), supported by specialized MCP prompts (`packages/core/src/mcp/prompts.ts:11-41]()) and browsable resources (`packages/core/src/mcp/resources.ts:21-30]()).

---

## Workflow Overview

The workflow consists of a 7-step structured pipeline where an LLM agent moves from raw data ingestion to knowledge graph enrichment and health verification [docs/workflows/smart-ingest.md:40-79]().

### Diagram 1: Natural Language Space to Code Entity Space — Smart Ingest Execution
This diagram bridges the natural language agent instructions with the concrete TypeScript functions and MCP tool names that execute them in `@llmwiki/core`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["1. IngestSource"] --> NL2["2. AnalyzeContext"]
        NL2 --> NL3["3. CreateEntities"]
        NL3 --> NL4["4. CreateConcepts"]
        NL4 --> NL5["5. AddCrosslinks"]
        NL5 --> NL6["6. EnrichExisting"]
        NL6 --> NL7["7. VerifyHealth"]
    end

    subgraph "MCPToolLayer"
        NL1 -.-> T1["wiki_ingest_with_context"]
        NL2 -.-> T2["wiki_read_page"]
        NL3 -.-> T3["wiki_create_entity"]
        NL4 -.-> T4["wiki_create_concept"]
        NL5 -.-> T5["wiki_add_crosslinks"]
        NL6 -.-> T6["wiki_update_page"]
        NL7 -.-> T7["wiki_lint"]
    end

    subgraph "CodeEntitySpace"
        T1 ==> F1["ingestWithContext"]
        T2 ==> F2["readPage"]
        T3 ==> F3["createEntityPage"]
        T4 ==> F4["createConceptPage"]
        T5 ==> F5["addCrosslinks"]
        T6 ==> F6["writePage"]
        T7 ==> F7["lintWiki"]
    end
```

| Step | MCP Tool Name | Core Function / Implementation |
| :--- | :--- | :--- |
| **1. Ingest** | `wiki_ingest_with_context` | `ingestWithContext` in [packages/core/src/ingest-context.ts:18-115]() |
| **2. Read** | `wiki_read_page` | `readPage` in [packages/core/src/wiki.ts:46-64]() |
| **3. Create Entity** | `wiki_create_entity` | `createEntityPage` in [packages/core/src/wiki.ts:133-149]() |
| **4. Create Concept** | `wiki_create_concept` | `createConceptPage` in [packages/core/src/wiki.ts:151-167]() |
| **5. Crosslink** | `wiki_add_crosslinks` | `addCrosslinks` in [packages/core/src/wiki.ts:183-213]() |
| **6. Update** | `wiki_update_page` | `writePage` in [packages/core/src/wiki.ts:66-93]() |
| **7. Health Check** | `wiki_lint` | `lintWiki` in [packages/core/src/lint.ts:68-112]() |

Sources: [docs/workflows/smart-ingest.md:40-79](), [packages/core/src/mcp/write-tools.ts:16-213](), [packages/core/src/mcp/read-tools.ts:18-108](), [tests/shared/mcp/smart-ingest-workflow.test.ts:1-15]()

---

## Step-by-Step Technical Detail

### 1. Contextual Ingestion
The agent invokes `wiki_ingest_with_context` [packages/core/src/mcp/write-tools.ts:188-212](). Unlike a standard ingest, this tool returns `related_pages` (discovered via `queryWiki`) and `suggested_actions` alongside the basic ingest result [packages/core/src/ingest-context.ts:18-115]().

### 2. Analysis & Inspection
The agent reviews `related_pages` and `source_word_count`. It may invoke `wiki_read_page` or read the `resource://wiki/pages/{path}` resource to inspect existing page structures before merging new facts [docs/workflows/smart-ingest.md:165-185](), [packages/core/src/mcp/resources.ts:71-85]().

### 3. Entity & Concept Creation
The agent extracts named entities (people, organizations) and technical concepts from the source material:
- `wiki_create_entity`: Generates a structured page under `wiki/entities/{slug}.md` [packages/core/src/wiki.ts:133-149]().
- `wiki_create_concept`: Generates a structured page under `wiki/concepts/{slug}.md` [packages/core/src/wiki.ts:151-167]().

Both methods automatically register or update entries in `index.md` via `updateIndexEntry` [packages/core/src/index-ops.ts:80-111]().

### 4. Knowledge Graph Connection
To prevent orphan pages and maintain referential cohesion, the agent calls `wiki_add_crosslinks` [packages/core/src/mcp/write-tools.ts:138-157](). This appends bidirectional links or section cross-references to the target pages [packages/core/src/wiki.ts:183-213]().

### 5. Verification
The agent finalizes the workflow by calling `wiki_lint` (`lintWiki`) to verify that no broken links, malformed frontmatter, or index discrepancies were introduced [packages/core/src/lint.ts:68-112](), [packages/core/src/mcp/read-tools.ts:44-58]().

Sources: [docs/workflows/smart-ingest.md:107-185](), [packages/core/src/ingest-context.ts:18-115](), [packages/core/src/wiki.ts:133-213](), [packages/core/src/index-ops.ts:80-111]().

---

## Supporting MCP Prompts and Resources

The smart ingest pattern is supported by built-in MCP prompts and resources registered in the MCP server package [packages/core/src/mcp/prompts.ts:11-41](), [packages/core/src/mcp/resources.ts:31-85]().

### MCP Prompts (`packages/core/src/mcp/prompts.ts`)
- **`ingest-and-integrate`**: Guides an agent step-by-step through ingestion, entity/concept extraction, crosslinking, and lint verification [packages/core/src/mcp/prompts.ts:12-23]().
- **`lint-and-fix`**: Automates auditing findings by severity, repairing deterministic issues, and reporting items requiring human judgment [packages/core/src/mcp/prompts.ts:24-28]().
- **`research-topic`**: Directs query execution, bulk page reading, synthesis, and knowledge gap identification across the wiki [packages/core/src/mcp/prompts.ts:29-40]().

### MCP Resources (`packages/core/src/mcp/resources.ts`)
Agents can browse wiki state directly without executing tools via static resources and templates:
- **`resource://wiki/index`**: Complete wiki index JSON (`readIndex`) [packages/core/src/mcp/resources.ts:23](), [packages/core/src/index-ops.ts:28-45]().
- **`resource://wiki/pages`**: List of all pages with frontmatter metadata (`listPages`, `readPage`) [packages/core/src/mcp/resources.ts:24](), [packages/core/src/wiki.ts:25-64]().
- **`resource://wiki/sources`**: List of raw source files with size and modified date (`listSources`) [packages/core/src/mcp/resources.ts:25](), [packages/core/src/sources.ts:15-35]().
- **`resource://wiki/pages/{path}`**: Parameterized template for reading individual page content [packages/core/src/mcp/resources.ts:28]().
- **`resource://wiki/sources/{path}`**: Parameterized template for reading raw source files [packages/core/src/mcp/resources.ts:29]().

Sources: [packages/core/src/mcp/prompts.ts:11-41](), [packages/core/src/mcp/resources.ts:21-85]().

---

## Data Flow Diagram: MCP to Core

### Diagram 2: Execution Flow from MCP Server to Core Library & Filesystem
This diagram illustrates how client requests traverse the MCP transport layer, execute business logic in `@llmwiki/core`, and persist changes to the underlying file system.

```mermaid
graph TD
    subgraph "MCPTransportLayer"
        ClientReq["Client Request"] --> Server["ServerDispatcher"]
    end

    subgraph "CoreLibrarySpace"
        Server -->|wiki_ingest_with_context| IC["ingestWithContext"]
        Server -->|wiki_create_entity| EP["createEntityPage"]
        Server -->|resource://wiki/index| RI["readIndex"]

        IC --> IS["ingestSource"]
        IC --> QW["queryWiki"]
        EP --> WP["writePage"]
        EP --> UIO["updateIndexEntry"]
    end

    subgraph "FileSystemSpace"
        IS --> RawDir[".wiki/raw/"]
        WP --> WikiDir[".wiki/wiki/"]
        UIO --> IndexFile[".wiki/wiki/index.md"]
        RI --> IndexFile
    end
```

Sources: [packages/core/src/mcp/server.ts:1-65](), [packages/core/src/mcp/write-tools.ts:188-212](), [packages/core/src/mcp/resources.ts:90-105](), [packages/core/src/ingest-context.ts:18-115]().

---

## Security, Validation, and Implementation Safeguards

- **Path Traversal Protection:** All read and write tools, resource handlers, and ingest functions invoke `assertWithinDir` to ensure absolute resolved paths remain strictly within the `.wiki` root [packages/core/src/mcp/read-tools.ts:139-146](), [packages/core/src/mcp/resources.ts:13]().
- **Input Size Restrictions:** `wiki_write_page` and `wiki_update_page` enforce strict limits (`MAX_BODY_LENGTH` of 100,000 characters) to prevent memory exhaustion and denial-of-service vulnerabilities [packages/core/src/mcp/write-tools.ts:219-223]().
- **End-to-End Test Coverage:** The 7-step workflow is verified programmatically via `InMemoryTransport` client-server integration tests in `tests/shared/mcp/smart-ingest-workflow.test.ts:1-174`().

Sources: [packages/core/src/mcp/read-tools.ts:139-146](), [packages/core/src/mcp/write-tools.ts:219-223](), [tests/shared/mcp/smart-ingest-workflow.test.ts:1-174]().

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vscode/CHANGELOG.md](packages/vscode/CHANGELOG.md)
- [packages/vscode/README.md](packages/vscode/README.md)
- [packages/vscode/package.json](packages/vscode/package.json)

</details>



The `llmwiki` VS Code extension provides the primary user interface for interacting with an LLM Wiki. It serves as a thin UI layer that orchestrates the capabilities of `@llmwiki/core` within the VS Code environment, offering tree views, commands, status bar integration, and a GitHub Copilot Chat participant.

## Overview and Activation

The extension's lifecycle is managed in `extension.ts`. It activates based on several triggers defined in `package.json`, including the presence of a wiki index file or the execution of the `llmwiki.init` command [packages/vscode/package.json:20-27](). 

Upon activation, the extension performs a bootstrap check to determine if the current workspace is a valid LLM Wiki workspace by looking for the `.wiki/wiki` directory [packages/vscode/src/extension.ts:38-46](). 

- **If no wiki exists**: The extension displays a Welcome View in the Activity Bar with an "Initialize LLM Wiki" button [packages/vscode/package.json:199-204]().
- **If a wiki exists**: It sets the `llmwiki.isWikiWorkspace` context key and initializes the full suite of UI providers and file watchers [packages/vscode/src/extension.ts:44-46]().

### Extension Component Relationship

The following diagram illustrates how the VS Code extension components bridge the user's workspace (Code Entity Space) with the structured wiki (Natural Language Space).

**VS Code Extension Architecture**
```mermaid
graph TD
    subgraph "VS Code UI (Code Entity Space)"
        A["WikiPagesTreeDataProvider"]
        B["RawSourcesTreeDataProvider"]
        C["BacklinksTreeDataProvider"]
        D["ChatParticipant"]
    end

    subgraph "Extension Logic"
        E["activate()"]
        F["registerCommands()"]
        G["FileSystemWatcher"]
    end

    subgraph "Core Library (@llmwiki/core)"
        H["ingestSource()"]
        I["queryWiki()"]
        J["lintWiki()"]
        K["WIKI_DIR_NAME (.wiki)"]
    end

    E --> F
    E --> G
    F --> H
    F --> I
    D --> J
    A & B & C --> K
    G -- "triggers" --> F
```
Sources: [packages/vscode/src/extension.ts:16-36](), [packages/vscode/src/extension.ts:74-133](), [packages/vscode/src/extension.ts:130-131]()

For details on the activation sequence, workspace detection, and file watcher mechanisms, see [Extension Activation and File Watchers](#4.1).

---

## Core Dependencies

The extension is designed to be a thin consumer of the core library. It does not implement wiki business logic itself but delegates to `@llmwiki/core` for all core data operations [packages/vscode/README.md:97-100]().

| Feature | Extension Implementation | Core Delegate |
|---------|--------------------------|---------------|
| Ingestion | `llmIngest.ts` | `ingestSource` |
| Search | `llmwiki.query` command | `queryWiki` |
| Health | `@wiki /lint` chat cmd | `lintWiki` |
| Filesystem | `vscode.workspace.fs` | `WIKI_DIR_NAME` |

Sources: [packages/vscode/src/extension.ts:12-13](), [packages/vscode/src/extension.ts:131]()

---

## Key Subsystems

### Commands and Progress
The extension registers a variety of commands for initializing, querying, and maintaining the wiki. These commands often wrap long-running operations in `vscode.window.withProgress` to provide visual feedback during LLM ingestion or bulk scans [packages/vscode/src/extension.ts:49-53]().

For details on registered commands, file expansion, and cascading deletes, see [Commands](#4.2).

### LLM-Powered Ingestion
Ingestion is handled by a specialized pipeline that uses the VS Code Language Model API (GitHub Copilot) to enrich raw text with summaries, tags, and entity extraction before passing it to the core library [packages/vscode/src/llmIngest.ts:9-11](). It also supports text extraction from binary formats like PDFs and DOCX files [packages/vscode/package.json:226-227]().

**Data Flow: Workspace to Wiki**
```mermaid
graph LR
    subgraph "Workspace (Code Entity Space)"
        File["Source File (.ts, .pdf, .docx)"]
    end

    subgraph "Ingestion Pipeline"
        EP["extractText()"]
        LM["VS Code LM API"]
        IS["ingestSource()"]
    end

    subgraph "Wiki (Natural Language Space)"
        WP["Wiki Page (.md)"]
        IDX["index.md"]
    end

    File --> EP
    EP --> LM
    LM --> IS
    IS --> WP
    IS --> IDX
```
Sources: [packages/vscode/src/llmIngest.ts:9-11](), [packages/vscode/package.json:68-71](), [packages/vscode/src/extension.ts:120-122]()

For details on the ingestion lifecycle, extractors, and model selection, see [LLM Ingestion and Text Extraction](#4.3).

### Tree Views and Navigation
The extension contributes an `llmwiki-explorer` Activity Bar container containing four specialized tree data providers [packages/vscode/package.json:120-149]():
- **Entities**: Key people, projects, or objects.
- **Concepts**: Abstract ideas and themes.
- **Raw Sources**: The underlying files in the `.wiki/raw/` directory.
- **Backlinks**: Contextual links to the current page.

For details on tree data providers, item context evaluation, and status bar integration, see [Tree Views and UI Providers](#4.4).

### Chat and MCP Integration
The `@wiki` chat participant allows users to query and modify the wiki using natural language via GitHub Copilot Chat [packages/vscode/package.json:35-41](). Additionally, the extension automatically registers an MCP (Model Context Protocol) server via `mcpProvider.ts`, making wiki tools available to Copilot and other MCP-compatible agents [packages/vscode/src/mcpProvider.ts:10-10]().

For details on chat commands, turn history normalization, and MCP server auto-registration, see [@wiki Chat Participant and MCP Provider](#4.5).

---

# Page: Extension Activation and File Watchers

# Extension Activation and File Watchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vscode/icon.png](packages/vscode/icon.png)
- [packages/vscode/src/extension.ts](packages/vscode/src/extension.ts)
- [packages/vscode/src/statusBar.ts](packages/vscode/src/statusBar.ts)
- [tests/vscode/statusBar.test.ts](tests/vscode/statusBar.test.ts)

</details>



This page details the extension activation lifecycle, workspace context key management, file system watchers, automated ingestion and cleanup handlers, status bar coordination, and view bootstrapping for the `llmwiki` VS Code extension.

## Extension Entrypoint and Bootstrapping

The extension loading lifecycle begins at the `activate()` entrypoint function defined in `packages/vscode/src/extension.ts`. It initializes a dedicated VS Code output channel (`'LLM Wiki'`) and validates the workspace folder state.

### Workspace Context Management
To control UI visibility (such as welcome views and command activation states), the extension sets VS Code context keys via `vscode.commands.executeCommand('setContext', ...)`.

| Context Key | Logic / Condition | Code Reference |
| :--- | :--- | :--- |
| `llmwiki.noFolder` | Set to `true` when no workspace folder is open, prompting the user to open a folder. | [packages/vscode/src/extension.ts:25-29]() |
| `llmwiki.isWikiWorkspace` | Set to `true` if the `.wiki/wiki` subdirectory exists within the workspace project root. | [packages/vscode/src/extension.ts:45-45]() |

### Bootstrapping Sequence
Depending on whether the wiki structure is already present, `bootstrapViews` handles the initialization branch:
1. **Uninitialized Workspace**: If `directoryExists(wikiDir)` returns `false`, a temporary command `llmwiki.init` is registered [packages/vscode/src/extension.ts:47-49](). When triggered, it invokes `initWiki(workspaceFolder)` from `@llmwiki/core` inside a progress notification, disposes of the temporary command, updates `llmwiki.isWikiWorkspace` to `true`, and calls `registerFullViews()` [packages/vscode/src/extension.ts:50-64]().
2. **Existing Workspace**: If the wiki directory exists, `registerFullViews()` is invoked immediately [packages/vscode/src/extension.ts:71-71]().

Title: Extension Activation and Bootstrapping Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & User Interaction"]
        UserOpensVSCode["User Opens Workspace"] --> CheckFolder["Check Workspace Folders"]
        CheckFolder -->|No Folder| ShowNoFolder["Show No-Folder Welcome View"]
        CheckFolder -->|Has Folder| CheckWiki["Check .wiki/wiki Directory Existence"]
        CheckWiki -->|Missing| ShowInit["Show Initialization Prompt"]
        ShowInit -->|Click Init| RunInit["Initialize Wiki Workspace"]
        CheckWiki -->|Exists| LoadFull["Load Full Extension Workspace"]
    end

    subgraph CodeEntitySpace["Code Entity Space (packages/vscode/src/extension.ts)"]
        EntryPoint["activate(context: vscode.ExtensionContext)"] --> WorkspaceCheck["vscode.workspace.workspaceFolders"]
        WorkspaceCheck -->|Undefined| NoFolderCtx["setContext('llmwiki.noFolder', true)"]
        WorkspaceCheck -->|Defined| FolderCtx["setContext('llmwiki.noFolder', false)"]
        FolderCtx --> BootstrapCall["bootstrapViews(context, workspaceFolder, wikiProjectRoot, wikiDir)"]
        
        BootstrapCall --> DirCheck["directoryExists(wikiDir)"]
        DirCheck -->|False| TempInitCmd["vscode.commands.registerCommand('llmwiki.init')"]
        TempInitCmd --> CoreInit["initWiki(workspaceFolder) from @llmwiki/core"]
        CoreInit --> RegisterViews["registerFullViews(context, workspaceFolder, wikiProjectRoot)"]
        DirCheck -->|True| RegisterViews
    end

    UserOpensVSCode -.-> EntryPoint
    ShowNoFolder -.-> NoFolderCtx
    RunInit -.-> CoreInit
    LoadFull -.-> RegisterViews
```

**Sources:** [packages/vscode/src/extension.ts:16-72]()

---

## File System Watchers

The extension establishes file system watchers to keep tree views, backlinks, raw sources, and the status bar synchronized with disk modifications.

### Wiki Content Watcher
* **Pattern**: `${WIKI_DIR_NAME}/wiki/**/*.md` [packages/vscode/src/extension.ts:90-92]()
* **Behavior**: Monitors generated markdown pages. On `onDidChange`, `onDidCreate`, or `onDidDelete`, it calls `.refresh()` on `WikiPagesTreeDataProvider` ('Entities' and 'Concepts') and `BacklinksTreeDataProvider` [packages/vscode/src/extension.ts:93-95]().

### Raw Sources Watcher
* **Pattern**: `${WIKI_DIR_NAME}/raw/**` [packages/vscode/src/extension.ts:107-109]()
* **Implementation Note**: Uses `vscode.RelativePattern` against the absolute workspace root. This bypasses default `files.watcherExclude` settings that frequently skip hidden directories like `.wiki/` on Windows platforms [packages/vscode/src/extension.ts:103-106]().
* **Handlers**:
  - `onDidChange`: Logs event and refreshes `RawSourcesTreeDataProvider` [packages/vscode/src/extension.ts:113-116]().
  - `onDidCreate`: Refreshes the raw sources tree and triggers `autoIngest(uri, wikiProjectRoot, outputChannel, wikiProviders)` [packages/vscode/src/extension.ts:117-122]().
  - `onDidDelete`: Refreshes the raw sources tree and triggers `autoCleanup(uri, wikiProjectRoot, outputChannel, wikiProviders)` [packages/vscode/src/extension.ts:123-128]().

Title: File System Watcher Event Routing
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & File System Events"]
        UserEditsWiki["User edits or creates Markdown file in .wiki/wiki/"] --> WikiWatcherEvent["Wiki File Change Event Fired"]
        UserDropsRaw["User drops source document into .wiki/raw/"] --> RawWatcherEvent["Raw Source File Event Fired"]
    end

    subgraph CodeEntitySpace["Code Entity Space (packages/vscode/src/extension.ts)"]
        WikiWatcher["watcher (vscode.FileSystemWatcher)"] -->|onDidChange / onDidCreate / onDidDelete| RefreshWikiProviders["entitiesProvider.refresh(), conceptsProvider.refresh(), backlinksProvider.refresh()"]
        
        RawWatcher["rawWatcher (vscode.FileSystemWatcher)"] -->|onDidChange| RefreshRaw["rawSourcesProvider.refresh()"]
        RawWatcher -->|onDidCreate| TriggerAutoIngest["autoIngest(uri, wikiProjectRoot, outputChannel, wikiProviders)"]
        RawWatcher -->|onDidDelete| TriggerAutoCleanup["autoCleanup(uri, wikiProjectRoot, outputChannel, wikiProviders)"]
    end

    WikiWatcherEvent -.-> WikiWatcher
    RawWatcherEvent -.-> RawWatcher
```

**Sources:** [packages/vscode/src/extension.ts:90-128]()

---

## Automated Ingestion, Cleanup, and Scanning

The extension bridges raw source changes to knowledge base updates automatically via `autoIngest`, `autoCleanup`, and startup scans.

### Auto-Ingest Handler
When a new file appears in `.wiki/raw/`, `autoIngest` parses the file using the underlying LLM ingestion pipeline (`llmIngest`), extracting text, summarizing content, and creating linked markdown entities or concepts in the wiki [packages/vscode/src/extension.ts:120-122]().

### Auto-Cleanup Handler
When a raw source file is removed from `.wiki/raw/`, `autoCleanup` locates wiki pages referencing that source in their frontmatter and cascades their deletion to prevent orphaned or stale information [packages/vscode/src/extension.ts:126-128]().

### Manual Raw Scan (`scanRawForUningested`)
As a resilient fallback mechanism in case file watcher events are missed during editor downtime, a manual scan command (`llmwiki.scanRaw`) scans the raw directory for uningested sources [packages/vscode/src/extension.ts:146-148]().

**Sources:** [packages/vscode/src/extension.ts:117-128](), [packages/vscode/src/extension.ts:146-148]()

---

## Status Bar Management

The `StatusBarManager` class provides a dynamic status indicator on the VS Code status bar, reflecting wiki health and page statistics [packages/vscode/src/statusBar.ts:7-14]().

### Debounced Refresh Logic
To avoid excessive I/O and CPU spikes during bulk file operations, file watcher events trigger a debounced refresh with a 300ms window (`DEBOUNCE_MS`) [packages/vscode/src/statusBar.ts:5-13]().

### Implementation Details
* **Initialization**: Creates a status bar item aligned to the left with priority `100`, binding its command action to `'llmwiki.status'` [packages/vscode/src/statusBar.ts:18-20]().
* **Data Source**: Invokes `getWikiStatus(this._workspaceFolder)` from `@llmwiki/core` to aggregate source counts, page counts, last ingestion date, and index coverage [packages/vscode/src/statusBar.ts:69-74]().

**Sources:** [packages/vscode/src/statusBar.ts:7-88](), [tests/vscode/statusBar.test.ts:157-199]()

---

## Registering Full Views

The `registerFullViews` function wire-frames all Activity Bar tree data providers, command registrations, chat integrations, and background watchers [packages/vscode/src/extension.ts:74-133]().

1. **Tree Data Providers**: Instantiates and registers `WikiPagesTreeDataProvider` ('Entities' and 'Concepts'), `BacklinksTreeDataProvider`, and `RawSourcesTreeDataProvider` (with drag-and-drop controller support) [packages/vscode/src/extension.ts:81-101]().
2. **Command Registration**: Calls `registerCommands()` to bind all `llmwiki.*` command implementations [packages/vscode/src/extension.ts:131-131]().
3. **Chat & MCP Provider**: Registers the `@wiki` chat participant (`registerChatParticipant`) and MCP server provider (`registerMcpServerProvider`) [packages/vscode/src/extension.ts:132-133]().
4. **Fix Command**: Binds `llmwiki.fix` to open the GitHub Copilot chat panel with the `@wiki /fix` query [packages/vscode/src/extension.ts:135-140]().
5. **Status Bar & Disposables**: Initializes `StatusBarManager` and pushes all disposables into `context.subscriptions` [packages/vscode/src/extension.ts:142-144]().

**Sources:** [packages/vscode/src/extension.ts:74-145]()

---

# Page: Commands

# Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vscode/src/commands.ts](packages/vscode/src/commands.ts)
- [tests/vscode/commands.test.ts](tests/vscode/commands.test.ts)

</details>



## Purpose and Scope

This page documents all registered VS Code commands in the `@llmwiki/vscode` extension package (`[packages/vscode/src/commands.ts:121-140]()`). It covers their logic, file expansion rules, workspace boundaries, cascading deletes, and integration with `@llmwiki/core` and the LLM-powered ingestion pipeline.

Sources: [packages/vscode/src/commands.ts:121-140]()

---

## Command Registration

Commands are registered within the `registerCommands` function, which binds specific command identifiers to asynchronous handlers. Each handler is wrapped in a standardized try-catch block that routes errors to both the `LLM Wiki` Output Channel and a user-facing error message notification (`[packages/vscode/src/commands.ts:121-140]()`).

### Command Architecture and Data Flow

The following diagram illustrates how VS Code commands bridge the Natural Language Space (UI actions) to the Code Entity Space and the core library.

**Natural Language to Code Entity Space: Command Execution**
```mermaid
graph TD
    subgraph "VS Code UI (Natural Language Space)"
        A["Command Palette / Context Menu"]
        B["Tree View Actions"]
    end

    subgraph "Extension Logic (Code Entity Space)"
        C["registerCommands()"]
        D["expandSelectionToFiles()"]
        E["llmIngest()"]
        F["ensureInRaw()"]
    end

    subgraph "Core Library (@llmwiki/core)"
        G["initWiki()"]
        H["queryWiki()"]
        I["lintWiki()"]
        J["deletePage()"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    C --> G
    C --> H
    C --> I
    C --> J
    E --> F
```
Sources: [packages/vscode/src/commands.ts:121-140](), [packages/vscode/src/commands.ts:90-113]()

---

## Core Commands

### llmwiki.init
Initializes a new wiki workspace. It checks for the existence of the `wiki/` directory to prevent accidental overwrites (`[packages/vscode/src/commands.ts:148-153]()`).
- **Logic:** Calls `initWiki(projectFolder)` from `@llmwiki/core` (`[packages/vscode/src/commands.ts:155-155]()`).
- **Side Effects:** Creates the `.wiki/` structure, `wiki/index.md`, and `wiki/log.md`.
- **UI:** Refreshes the Entity and Concept tree providers upon completion (`[packages/vscode/src/commands.ts:160-160]()`).

Sources: [packages/vscode/src/commands.ts:148-161]()

### llmwiki.ingest
The primary entry point for adding content to the wiki. It supports three invocation modes: Command Palette, Explorer context menu, and Programmatic URI passing (`[packages/vscode/src/commands.ts:163-191]()`).
- **File Expansion:** Uses `expandSelectionToFiles` to recursively walk folders while skipping hidden directories and common build artifacts like `node_modules`, `out`, `dist`, `build`, and `.wiki` (`[packages/vscode/src/commands.ts:44-84]`, `[packages/vscode/src/commands.ts:90-113]()`).
- **External Files:** If a file is selected outside the workspace, `ensureInRaw` copies it into the `raw/` directory before processing (`[packages/vscode/src/commands.ts:27-42]()`).
- **Progress Reporting:** Uses `vscode.window.withProgress` to provide a non-blocking notification during the multi-step LLM enrichment process.

Sources: [packages/vscode/src/commands.ts:27-113](), [packages/vscode/src/commands.ts:163-191]()

### llmwiki.removeSource
Handles the deletion of a source file and its associated wiki pages.
- **Cascading Delete:** Reads `wiki/index.md` to identify all pages tied to the source file's slug (`[packages/vscode/src/commands.ts:297-308]()`).
- **Logic:** Calls `deletePage()` for each matching wiki page, then unlinks the physical source file from the `raw/` directory (`[packages/vscode/src/commands.ts:311-320]()`).

Sources: [packages/vscode/src/commands.ts:290-325]()

### llmwiki.query
Provides a search interface for the wiki.
- **UI:** Opens a `showInputBox` to capture search terms from the user (`[packages/vscode/src/commands.ts:335-337]()`).
- **Logic:** Invokes `queryWiki()` for weighted full-text scoring (`[packages/vscode/src/commands.ts:340-340]()`).
- **Output:** Displays results in a QuickPick; selecting an entry opens the target Markdown page (`[packages/vscode/src/commands.ts:352-362]()`).

Sources: [packages/vscode/src/commands.ts:330-365]()

### llmwiki.fix
Executes automated repair logic for linting findings.
- **Logic:** Invokes `lintWiki()` to discover violations and `lintFix()` to apply automatic fixes (such as resolving broken crosslinks or pruning orphaned index entries) (`[packages/vscode/src/commands.ts:420-424]()`).

Sources: [packages/vscode/src/commands.ts:415-430]()

---

## Command Interaction Mapping

The following diagram details the internal flow between command handlers, file expansion utilities, ingestion, and core deletion mechanisms.

**Natural Language to Code Entity Space: Ingestion and Deletion Flow**
```mermaid
sequenceDiagram
    participant U as User (UI)
    participant C as commands.ts
    participant E as expandSelectionToFiles
    participant L as llmIngest.ts
    participant Core as @llmwiki/core

    Note over U, Core: Ingestion Flow
    U->>C: llmwiki.ingest(uri)
    C->>E: walkFolder(uri)
    E-->>C: File List
    C->>L: llmIngest(file, model)
    L->>Core: ingestSource(rawPath)
    Core-->>L: IngestResult
    L-->>C: Done

    Note over U, Core: Deletion Flow
    U->>C: llmwiki.removeSource(item)
    C->>Core: readIndex()
    Core-->>C: IndexEntry[]
    loop for each matching page
        C->>Core: deletePage(pagePath)
    end
    C->>C: fs.unlink(sourcePath)
```
Sources: [packages/vscode/src/commands.ts:90-113](), [packages/vscode/src/commands.ts:290-325]()

---

## Utility Functions

| Function | Purpose | Source |
| :--- | :--- | :--- |
| `ensureInRaw` | Ensures files are inside the workspace `raw/` folder before ingestion, copying external files. | [packages/vscode/src/commands.ts:27-42]() |
| `walkFolder` | Recursively traverses directory trees while filtering out `SKIP_DIRS` and hidden entries. | [packages/vscode/src/commands.ts:62-84]() |
| `expandSelectionToFiles` | Flattens mixed file and folder URIs into a deduplicated list of file URIs. | [packages/vscode/src/commands.ts:90-113]() |
| `isUri` | Type guard verifying whether an unknown argument is a valid `vscode.Uri`. | [packages/vscode/src/commands.ts:48-56]() |

Sources: [packages/vscode/src/commands.ts:27-113]()

---

## Summary Table of Commands

| Command ID | Entry Point | Primary Core Dependency | Source |
| :--- | :--- | :--- | :--- |
| `llmwiki.init` | Command Palette | `initWiki` | [packages/vscode/src/commands.ts:148-161]() |
| `llmwiki.ingest` | Explorer / Palette | `ingestSource` (via `llmIngest`) | [packages/vscode/src/commands.ts:163-191]() |
| `llmwiki.removeSource` | Raw Sources Tree | `deletePage`, `readIndex` | [packages/vscode/src/commands.ts:290-325]() |
| `llmwiki.query` | Command Palette | `queryWiki` | [packages/vscode/src/commands.ts:330-365]() |
| `llmwiki.refresh` | Tree View Toolbar | N/A (UI Refresh) | [packages/vscode/src/commands.ts:121-140]() |
| `llmwiki.scanRaw` | Raw Sources Tree | `readdir` | [packages/vscode/src/commands.ts:121-140]() |
| `llmwiki.fix` | Lint Tree / Palette | `lintWiki`, `lintFix` | [packages/vscode/src/commands.ts:415-430]() |

Sources: [packages/vscode/src/commands.ts:121-430]()

---

# Page: LLM Ingestion and Text Extraction

# LLM Ingestion and Text Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vscode/src/extractText.ts](packages/vscode/src/extractText.ts)
- [packages/vscode/src/llmIngest.ts](packages/vscode/src/llmIngest.ts)
- [packages/vscode/src/modelSelection.ts](packages/vscode/src/modelSelection.ts)

</details>



The LLM Ingestion and Text Extraction module is responsible for converting raw source files into structured wiki pages. It bridges the gap between unstructured data (PDFs, DOCX, text) and the semantic knowledge graph of the wiki by utilizing VS Code's GitHub Copilot Language Models.

## LLM-Powered Ingestion Pipeline

The `llmIngest` function implements an 8-step pipeline that combines mechanical file processing with generative AI enrichment [packages/vscode/src/llmIngest.ts:33-40]().

### Ingestion Data Flow

The following diagram illustrates the flow from a raw source file to a set of enriched wiki pages, showing the interaction between the VS Code extension and the core library.

**Diagram: Ingestion Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Sources)"
        SourceFile["Raw Source File (.pdf, .docx, .txt)"]
    end

    subgraph "VS Code Extension Space (llmIngest.ts)"
        Extract["extractText()"]
        Model["selectPreferredModel()"]
        LLM["callLlm() (GitHub Copilot)"]
    end

    subgraph "Code Entity Space (@llmwiki/core)"
        MechIngest["ingestSource()"]
        CreateEnt["createEntityPage()"]
        CreateCon["createConceptPage()"]
        AddLinks["addCrosslinks()"]
        WritePage["writePage()"]
        AppendLog["appendEntry()"]
    end

    SourceFile --> MechIngest
    SourceFile --> Extract
    Extract --> LLM
    Model --> LLM
    LLM -- "LlmAnalysis Result" --> WritePage
    LLM -- "LlmAnalysis Result" --> CreateEnt
    LLM -- "LlmAnalysis Result" --> CreateCon
    LLM -- "LlmAnalysis Result" --> AddLinks
    AddLinks --> AppendLog
```
**Sources:** [packages/vscode/src/llmIngest.ts:33-155](), [packages/vscode/src/extractText.ts:10-22]()

### Pipeline Steps

1. **Mechanical Ingest**: Calls `ingestSource` from `@llmwiki/core` to create initial stubs and update the index [packages/vscode/src/llmIngest.ts:48-58]().
2. **Text Extraction**: Extracts raw text from the source file using `extractText` [packages/vscode/src/llmIngest.ts:61-62]().
3. **Context Preparation**: Reads the existing wiki `index.md` to provide the LLM with context about currently known entities and concepts [packages/vscode/src/llmIngest.ts:64-73]().
4. **LLM Analysis**: Sends the source text and wiki context to the selected Copilot model via `callLlm` [packages/vscode/src/llmIngest.ts:78-171]().
5. **Summary Enrichment**: Overwrites the initial mechanical stub body with the LLM-generated summary [packages/vscode/src/llmIngest.ts:85-98]().
6. **Entity Creation**: Iterates through `analysis.entities` to create new entity pages, tagging them with the source file path for future cleanup [packages/vscode/src/llmIngest.ts:102-116]().
7. **Concept Creation**: Iterates through `analysis.concepts` to create new concept pages [packages/vscode/src/llmIngest.ts:119-133]().
8. **Crosslinking**: Applies suggested crosslinks using `addCrosslinks` to link the new pages to existing wiki content [packages/vscode/src/llmIngest.ts:136-145]().

**Sources:** [packages/vscode/src/llmIngest.ts:33-155]()

## Text Extraction

The `extractText` utility provides a unified interface for reading various file formats. It dispatches to specific extractors based on file extensions [packages/vscode/src/extractText.ts:10-22]().

| Extension | Implementation Method | Library Used |
| :--- | :--- | :--- |
| `.pdf` | `extractPdf` | `pdfjs-dist` [packages/vscode/src/extractText.ts:24-47]() |
| `.docx` | `extractDocx` | `mammoth` [packages/vscode/src/extractText.ts:49-53]() |
| `.txt`, `.md`, etc. | `readFile` (UTF-8) | Node.js `fs/promises` [packages/vscode/src/extractText.ts:20]() |

### PDF Extraction Details
The PDF extractor utilizes `pdfjs-dist/legacy/build/pdf.mjs` and requires a worker configuration using `pathToFileURL` to resolve the worker script in the VS Code environment [packages/vscode/src/extractText.ts:25-28](). It iterates through all pages and extracts text content items, joining them with spaces [packages/vscode/src/extractText.ts:35-46]().

**Sources:** [packages/vscode/src/extractText.ts:1-53]()

## Model Selection

The `modelSelection.ts` module manages the resolution of GitHub Copilot chat models. It allows users to pin specific model families (e.g., `claude-opus-4.6`) or fallback to any available model.

### Model Selection Logic

**Diagram: Model Resolution Logic**
```mermaid
graph TD
    Start["selectPreferredModel()"] --> GetConfig["getConfiguredModelFamily()"]
    GetConfig -- "Family Configured" --> TryConfig["vscode.lm.selectChatModels({vendor: 'copilot', family})"]
    GetConfig -- "No Config" --> TryAny["vscode.lm.selectChatModels({vendor: 'copilot'})"]
    
    TryConfig -- "Success" --> ReturnConfig["Return specific model"]
    TryConfig -- "Fail/Empty" --> TryAny
    
    TryAny -- "Success" --> ReturnAny["Return first available model"]
    TryAny -- "Fail/Empty" --> ReturnNull["Return undefined"]
```
**Sources:** [packages/vscode/src/modelSelection.ts:26-58]()

### Key Functions
- `getConfiguredModelFamily()`: Reads the `llmwiki.modelFamily` setting from VS Code configuration [packages/vscode/src/modelSelection.ts:11-15]().
- `selectPreferredModel()`: The primary entry point for acquiring a `LanguageModelChat` instance. It attempts to find the user's preferred family before falling back to any Copilot-vendor model [packages/vscode/src/modelSelection.ts:26-58]().
- `selectModelInteractively()`: Invokes a `QuickPick` UI to let users choose from installed Copilot models, displaying metadata such as `maxInputTokens` and persisting the choice [packages/vscode/src/modelSelection.ts:67-151]().

**Sources:** [packages/vscode/src/modelSelection.ts:1-151]()

---

# Page: Tree Views and UI Providers

# Tree Views and UI Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vscode/src/backlinksTree.ts](packages/vscode/src/backlinksTree.ts)
- [packages/vscode/src/lintFindingsTree.ts](packages/vscode/src/lintFindingsTree.ts)
- [packages/vscode/src/rawSourcesTree.ts](packages/vscode/src/rawSourcesTree.ts)
- [packages/vscode/src/statusBar.ts](packages/vscode/src/statusBar.ts)
- [packages/vscode/src/wikiPagesTree.ts](packages/vscode/src/wikiPagesTree.ts)
- [tests/vscode/backlinksTree.test.ts](tests/vscode/backlinksTree.test.ts)
- [tests/vscode/lintFindingsTree.test.ts](tests/vscode/lintFindingsTree.test.ts)
- [tests/vscode/statusBar.test.ts](tests/vscode/statusBar.test.ts)
- [tests/vscode/wikiPagesTree.test.ts](tests/vscode/wikiPagesTree.test.ts)

</details>



The LLM Wiki VS Code extension provides four primary tree views in the Activity Bar to facilitate wiki navigation, source management, and health monitoring, complemented by a real-time status bar item. These components are powered by `vscode.TreeDataProvider` implementations and event managers that bridge the `@llmwiki/core` logic with the VS Code user interface.

## Overview of UI Providers

| Component | Purpose | Data Source / Mechanism |
| :--- | :--- | :--- |
| `WikiPagesTreeDataProvider` | Displays filtered lists of Entities or Concepts. | `index.md` via `readIndex` [packages/vscode/src/wikiPagesTree.ts:64-67]() |
| `RawSourcesTreeDataProvider` | Manages files in the `raw/` directory with drag-and-drop support. | File system via `listSources` [packages/vscode/src/rawSourcesTree.ts:172]() |
| `BacklinksTreeDataProvider` | Shows pages linking to the currently active editor. | Wiki files via `getBacklinks` [packages/vscode/src/backlinksTree.ts:88]() |
| `LintFindingsTreeDataProvider` | Categorizes and displays wiki health issues. | In-memory `LintFinding[]` array via `setFindings` [packages/vscode/src/lintFindingsTree.ts:128-131]() |
| `StatusBarManager` | Displays active wiki statistics and page counts in the status bar. | `getWikiStatus` and file watchers [packages/vscode/src/statusBar.ts:69]() |

---

## Wiki Pages Navigation

The `WikiPagesTreeDataProvider` is used to instantiate two separate views: **Entities** and **Concepts**. It filters the global wiki index by category and provides direct access to markdown files [packages/vscode/src/wikiPagesTree.ts:33-55]().

### Implementation Details
The provider reads the central `index.md` file using the core library's `readIndex` function [packages/vscode/src/wikiPagesTree.ts:64-67](). It then filters the resulting `IndexEntry` array based on the `category` string passed during construction [packages/vscode/src/wikiPagesTree.ts:69-70]().

Each item in the tree is a `WikiTreeItem`, which stores the `pagePath` and configures a `vscode.open` command to open the corresponding file in the editor [packages/vscode/src/wikiPagesTree.ts:6-31]().

### Wiki Page Data Flow
The following diagram illustrates how the `WikiPagesTreeDataProvider` transforms the core `IndexEntry` into a UI element, bridging natural language categorization to code entities.

Title: Wiki Index to UI Mapping
```mermaid
graph TD
    subgraph "Code Entity Space (@llmwiki/core)"
        A["readIndex(indexPath)"] --> B["IndexEntry[]"]
        B -- "filter(entry.category)" --> C["IndexEntry"]
    end

    subgraph "VS Code UI Space"
        C --> D["WikiTreeItem"]
        D --> E["label: entry.title"]
        D --> F["description: entry.summary"]
        D --> G["command: vscode.open"]
    end

    style A stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
Sources: [packages/vscode/src/wikiPagesTree.ts:61-79](), [tests/vscode/wikiPagesTree.test.ts:147-160]()

---

## Raw Sources and Drag-and-Drop

The `RawSourcesTreeDataProvider` manages the `raw/` directory. It is unique among the providers because it implements `vscode.TreeDragAndDropController` to allow users to ingest files by dragging them directly from the OS or the VS Code Explorer into the tree view [packages/vscode/src/rawSourcesTree.ts:67-69]().

### Drag-and-Drop Logic
1.  **MIME Support**: The provider accepts `text/uri-list` and `application/vnd.code.uri-list` [packages/vscode/src/rawSourcesTree.ts:83]().
2.  **File Processing**: In `handleDrop`, URIs are parsed and copied into the workspace's `raw/` directory [packages/vscode/src/rawSourcesTree.ts:109-118]().
3.  **Recursive Copy**: If a folder is dropped, the provider recursively copies its contents while preserving the top-level folder name [packages/vscode/src/rawSourcesTree.ts:129-138]().
4.  **Auto-Ingest**: Once files are successfully copied, a notification is shown, and the extension's file watchers typically trigger automatic ingestion [packages/vscode/src/rawSourcesTree.ts:150-155]().

### Empty State Placeholder
To ensure the drop target remains active even when no files exist, the provider returns a "placeholder" item instead of an empty list [packages/vscode/src/rawSourcesTree.ts:178-186](). This prevents VS Code from replacing the view with a standard "Welcome" panel that lacks drop support [packages/vscode/src/rawSourcesTree.ts:36-39]().

Sources: [packages/vscode/src/rawSourcesTree.ts:98-165](), [packages/vscode/src/rawSourcesTree.ts:171-195]()

---

## Backlinks Provider

The `BacklinksTreeDataProvider` provides context-aware navigation by showing which wiki pages link to the file currently being edited [packages/vscode/src/backlinksTree.ts:33-54]().

### Context Sensitivity
The provider listens for `onDidChangeActiveTextEditor` events [packages/vscode/src/backlinksTree.ts:48-53](). When the active editor changes, it triggers a `refresh()` (debounced by 200ms) to update the list [packages/vscode/src/backlinksTree.ts:49-52]().

### Data Retrieval
If the active file is within the `wiki/` directory, the provider calculates the relative path and calls `getBacklinks(wikiDir, targetPage)` from the core library [packages/vscode/src/backlinksTree.ts:87-88](). If no backlinks are found or the active file is not a wiki page, it displays a guidance message [packages/vscode/src/backlinksTree.ts:63-84]().

Title: Backlinks Context Resolution
```mermaid
graph LR
    subgraph "VS Code State"
        A["window.activeTextEditor"] -- "fsPath" --> B["relative(wikiDir, path)"]
    end

    subgraph "Code Entity Space (@llmwiki/core)"
        B -- "targetPage" --> C["getBacklinks(wikiDir, targetPage)"]
        C --> D["BacklinkResult[]"]
    end

    subgraph "UI View"
        D --> E["BacklinkTreeItem"]
        E --> F["label: sourceTitle"]
        E --> G["description: linkText"]
    end
```
Sources: [packages/vscode/src/backlinksTree.ts:60-108](), [tests/vscode/backlinksTree.test.ts:106-120]()

---

## Lint Findings Provider

The `LintFindingsTreeDataProvider` displays the results of the `llmwiki.lint` command [packages/vscode/src/lintFindingsTree.ts:61-140](). Unlike other providers, it does not fetch its own data; it provides a `setFindings(findings: LintFinding[])` method that is called by the lint command handler [packages/vscode/src/lintFindingsTree.ts:128-131]().

### Grouping and Severity
Findings are grouped into three top-level categories: **Errors**, **Warnings**, and **Info** [packages/vscode/src/lintFindingsTree.ts:90-91]().
*   **Severity Groups**: Show the count of findings as a description [packages/vscode/src/lintFindingsTree.ts:37]().
*   **Finding Items**: Display the specific lint message and the relative path of the file containing the issue [packages/vscode/src/lintFindingsTree.ts:43-44]().
*   **Navigation**: Clicking a finding item executes `vscode.open` on the target file [packages/vscode/src/lintFindingsTree.ts:47-52]().

Sources: [packages/vscode/src/lintFindingsTree.ts:78-107](), [packages/vscode/src/lintFindingsTree.ts:109-123](), [tests/vscode/lintFindingsTree.test.ts:98-110]()

---

## Status Bar Item

The `StatusBarManager` class manages a persistent status bar item aligned to the left of the editor window, providing continuous visibility into the wiki's health and page statistics [packages/vscode/src/statusBar.ts:7-19]().

### Initialization and Watchers
- **Creation**: Instantiated via `vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, 100)` and linked to the `llmwiki.status` command [packages/vscode/src/statusBar.ts:18-19]().
- **File Watchers**: Scopes file system watchers using `vscode.RelativePattern` for both `.wiki/wiki/**/*.md` and `.wiki/raw/**` to detect changes without polling [packages/vscode/src/statusBar.ts:24-30]().
- **Debounced Refresh**: File change events trigger a debounced refresh (`DEBOUNCE_MS = 300`) to aggregate rapid file modifications [packages/vscode/src/statusBar.ts:5-13]().

### Status Resolution Data Flow
When refreshed, the manager queries core status logic and updates the UI item text and tooltips.

Title: Status Bar Refresh Lifecycle
```mermaid
graph TD
    subgraph "VS Code Workspace Events"
        A["_wikiWatcher.onDidChange"] --> B["_debouncedRefresh()"]
        C["_rawWatcher.onDidChange"] --> B
    end

    subgraph "Code Entity Space (@llmwiki/core)"
        B --> D["directoryExists(wikiDir)"]
        D -- "true" --> E["getWikiStatus(workspaceFolder)"]
        E --> F["WikiStatusResult"]
    end

    subgraph "VS Code UI Space"
        F --> G["_item.text"]
        F --> H["_item.tooltip"]
    end
```
Sources: [packages/vscode/src/statusBar.ts:7-74](), [tests/vscode/statusBar.test.ts:157-198]()

---

# Page: @wiki Chat Participant and MCP Provider

# @wiki Chat Participant and MCP Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/vscode/src/chatHistory.ts](packages/vscode/src/chatHistory.ts)
- [packages/vscode/src/chatParticipant.ts](packages/vscode/src/chatParticipant.ts)
- [packages/vscode/src/mcpProvider.ts](packages/vscode/src/mcpProvider.ts)
- [tests/vscode/chatHistory.test.ts](tests/vscode/chatHistory.test.ts)

</details>



This page details the integration of LLM Wiki with GitHub Copilot and the Model Context Protocol (MCP). The extension provides two primary interfaces for LLM interaction: the `@wiki` chat participant for direct user interaction (supporting conversation history normalization via `chatHistory.ts`) and an MCP server provider that allows Copilot Chat to autonomously access wiki tools.

Sources: [packages/vscode/src/chatParticipant.ts:1-212](), [packages/vscode/src/chatHistory.ts:1-22](), [packages/vscode/src/mcpProvider.ts:1-82]()

## @wiki Chat Participant

The `@wiki` chat participant is defined in `chatParticipant.ts` and registered via `registerChatParticipant` [packages/vscode/src/chatParticipant.ts:43-47](). It acts as a specialized assistant that leverages the wiki's indexed knowledge to answer queries and perform maintenance tasks.

### Slash Commands

The participant supports several slash commands to manage the wiki lifecycle directly from the chat interface.

| Command | Function | Description |
| :--- | :--- | :--- |
| `/status` | `handleStatus` | Provides a summary of the wiki, including page counts and raw source status [packages/vscode/src/chatParticipant.ts:66-68](). |
| `/lint` | `handleLint` | Runs the `lintWiki` core function and reports findings (broken links, orphans, etc.) [packages/vscode/src/chatParticipant.ts:70-72](). |
| `/fix` | `handleFix` | Executes `lintFix` to automatically repair common wiki issues [packages/vscode/src/chatParticipant.ts:74-76](). |
| `/save` | `handleSave` | Saves the previous chat response as a new wiki page [packages/vscode/src/chatParticipant.ts:78-80](). |
| (default) | `handleQuery` | The primary RAG (Retrieval-Augmented Generation) flow for answering questions [packages/vscode/src/chatParticipant.ts:83-92](). |

Sources: [packages/vscode/src/chatParticipant.ts:67-93]()

### Chat History Normalization

When handling queries, the chat participant extracts prior turns from `chatContext.history` and processes them using `historyToMessages` from `chatHistory.ts` [packages/vscode/src/chatParticipant.ts:161-176](), [packages/vscode/src/chatHistory.ts:13-22](). This helper maps ordered chat turns into model messages, ensuring that interleaved user and assistant turns retain their original sequence while dropping assistant turns with empty text [packages/vscode/src/chatHistory.ts:13-22]().

Sources: [packages/vscode/src/chatParticipant.ts:161-176](), [packages/vscode/src/chatHistory.ts:1-22]()

### The Query Workflow (RAG)

The `handleQuery` function implements a multi-step retrieval process to provide grounded answers:

1. **Index Lookup**: It reads the global wiki index using `readIndex` to get a high-level overview of available knowledge [packages/vscode/src/chatParticipant.ts:120-126]().
2. **Keyword Search**: It calls `queryWiki` with the user's prompt to find the top relevant pages [packages/vscode/src/chatParticipant.ts:129-130]().
3. **Content Extraction**: It reads the actual body content of these pages using `readPage`, capping each at 3,000 characters to manage token limits [packages/vscode/src/chatParticipant.ts:133-146]().
4. **Chat History Integration**: It normalizes historical turns via `historyToMessages` to provide multi-turn conversation context [packages/vscode/src/chatParticipant.ts:161-176](), [packages/vscode/src/chatHistory.ts:13-22]().
5. **LLM Prompt Construction**: It assembles a system prompt containing the Wiki Index, Relevant Pages, and conversational messages, instructing the LLM to cite its sources [packages/vscode/src/chatParticipant.ts:149-207]().
6. **Response Streaming**: The response is streamed back to the user using the preferred model obtained via `getModel` [packages/vscode/src/chatParticipant.ts:25-35]().

Sources: [packages/vscode/src/chatParticipant.ts:25-35](), [packages/vscode/src/chatParticipant.ts:103-212](), [packages/vscode/src/chatHistory.ts:13-22]()

### Chat Logic and Data Flow

The following diagram illustrates how `chatParticipant.ts` and `chatHistory.ts` coordinate between the VS Code Chat API and the `@llmwiki/core` library.

```mermaid
graph TD
    User["UserPrompt"] --> Copilot["GitHubCopilotUI"]
    Copilot --> CP["chatParticipant.ts:handler"]
    CP --> Model["modelSelection.ts:selectPreferredModel"]
    CP -- "/query" --> RI["index-ops.ts:readIndex"]
    CP -- "/query" --> QW["query.ts:queryWiki"]
    CP -- "normalize history" --> HM["chatHistory.ts:historyToMessages"]
    QW --> RP["wiki.ts:readPage"]
    CP -- "/lint" --> LW["lint.ts:lintWiki"]
    RP --> CP
    HM --> CP
    CP --> Copilot
```
Sources: [packages/vscode/src/chatParticipant.ts:52-93](), [packages/vscode/src/chatParticipant.ts:120-176](), [packages/vscode/src/chatHistory.ts:13-22]()

## MCP Provider

The `mcpProvider.ts` file implements the `registerMcpServerProvider` function, which exposes the `llmwiki-mcp` server to VS Code's internal Model Context Protocol host [packages/vscode/src/mcpProvider.ts:19-23]().

### Registration and Discovery

The provider uses the `vscode.lm.registerMcpServerDefinitionProvider` API (available in VS Code 1.101+) to register the server [packages/vscode/src/mcpProvider.ts:28-33](), [packages/vscode/src/mcpProvider.ts:79]().

1. **Launcher Resolution**: The extension first checks for a bundled `out/mcp-server.cjs`. If absent (e.g., in a development checkout), it falls back to resolving `@llmwiki/core/mcp-bin` [packages/vscode/src/mcpProvider.ts:41-55]().
2. **Stdio Transport**: The server is instantiated as a `vscode.McpStdioServerDefinition`, running on the editor's own Node.js executable (`process.execPath`) with the launcher script and `wikiRoot` arguments [packages/vscode/src/mcpProvider.ts:62-69]().
3. **Workspace Context**: The `wikiRoot` (`.wiki` directory) is passed to ensure the MCP server operates on the correct workspace knowledge base [packages/vscode/src/mcpProvider.ts:35](), [packages/vscode/src/mcpProvider.ts:66]().

Sources: [packages/vscode/src/mcpProvider.ts:19-82]()

### Bridging Agentic Tools to Code

This registration allows LLMs (like Copilot) to call core wiki functions as MCP tools.

```mermaid
graph LR
    Agent["CopilotAgent"] --> ToolCall["ToolCall('wiki_read_page')"]
    ToolCall --> MCPHost["VSCodeMCPHost"]
    Provider["mcpProvider.ts:registerMcpServerDefinitionProvider"] -.-> MCPHost
    MCPHost --> Launcher["mcp-bin (Launcher)"]
    Launcher --> MCPServer["MCPServerClass"]
    MCPServer --> CoreTools["CoreLibraryFunctions"]
```
Sources: [packages/vscode/src/mcpProvider.ts:19-82]()

## Model Selection

Both the chat participant and the MCP server rely on model selection utilities to identify the best available LLM. The `selectPreferredModel` function checks the `llmwiki.modelFamily` configuration setting to locate a matching model via `vscode.lm.selectChatModels`, falling back to request-level or default models when necessary [packages/vscode/src/chatParticipant.ts:25-35]().

Sources: [packages/vscode/src/chatParticipant.ts:25-35](), [packages/vscode/src/modelSelection.ts:1-15]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/shared/index.test.ts](tests/shared/index.test.ts)
- [tests/shared/log.test.ts](tests/shared/log.test.ts)
- [tests/shared/wiki.test.ts](tests/shared/wiki.test.ts)
- [tsconfig.json](tsconfig.json)
- [vitest.config.ts](vitest.config.ts)

</details>



The LLM Wiki project utilizes a multi-layered testing strategy to ensure the reliability of both the core library (`@llmwiki/core`) and the VS Code extension (`packages/vscode`). The testing infrastructure relies on **Vitest** for unit and integration execution, **v8** for code coverage analysis, and GitHub Actions for continuous integration.

## Testing Strategy Overview

The codebase separates tests into shared core logic and platform-specific VS Code functionality [package.json:22-25](), [vitest.config.ts:5-6](). 

### Test-to-Entity Mapping

The following diagram bridges high-level verification requirements (Natural Language Space) to specific code functions and test suites (Code Entity Space).

**Diagram: Test-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        R1["Verify Wiki Parsing and Indexing"]
        R2["Ensure Linting and Fix Rules"]
        R3["Validate UI Tree Providers"]
    end

    subgraph "Code Entity Space (@llmwiki/core)"
        E1["readIndex() / writeIndex()"]
        E2["lintWiki() / lintFix()"]
        E3["readPage() / writePage()"]
    end

    subgraph "Code Entity Space (packages/vscode)"
        V1["WikiPagesTreeDataProvider"]
        V2["RawSourcesTreeDataProvider"]
    end

    subgraph "Test Suites"
        T1["tests/shared/index.test.ts"]
        T2["tests/shared/wiki.test.ts"]
        T3["tests/vscode/unit/"]
    end

    R1 --> T1
    T1 --> E1
    T1 --> E3
    R2 --> T2
    T2 --> E2
    R3 --> T3
    T3 --> V1
    T3 --> V2
```

Sources: [tests/shared/index.test.ts:1-8](), [tests/shared/wiki.test.ts:1-2](), [vitest.config.ts:4-6]()

## Unit Testing with Vitest and Coverage

Vitest acts as the primary test runner [package.json:22-25](). The global configuration file `vitest.config.ts` targets all files matching `tests/**/*.test.ts`, explicitly excluding the live VS Code integration tests which require a running editor host [vitest.config.ts:5-6]().

### Coverage Thresholds

Code coverage is evaluated using the `v8` provider [vitest.config.ts:8](). Strict thresholds are enforced to maintain quality across core modules:
*   **Lines**: `60%` [vitest.config.ts:33]()
*   **Functions**: `60%` [vitest.config.ts:34]()
*   **Statements**: `60%` [vitest.config.ts:36]()
*   **Branches**: `50%` [vitest.config.ts:35]()

Re-export barrels, CLI bin entry points, and VS Code extension glue files (`packages/vscode/src/extension.ts`) are excluded from unit coverage calculations because they are validated via integration flows [vitest.config.ts:17-31]().

### Coverage and Execution Mapping

The following diagram links validation objectives to test configuration parameters and execution targets.

**Diagram: Test Execution Pipeline and Code Coverage Scope**
Code Entity Space: `vitest.config.ts`, `packages/core/src/`, `tests/shared/`

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Enforce Core Test Quality"]
        N2["Isolate Integration Suites"]
    end

    subgraph "Code Entity Space"
        C1["vitest.config.ts (thresholds)"]
        C2["tests/shared/*.test.ts"]
        C3["packages/core/src/*.ts"]
    end

    N1 --> C1
    C1 --> C2
    C2 --> C3
```

Sources: [vitest.config.ts:1-40]()

## Continuous Integration (CI) Pipeline

Automated workflows defined in `.github/workflows/ci.yml` execute validation checks on every pull request and push to the main branch [.github/workflows/ci.yml:3-7]().

**Diagram: CI Workflow Execution**
```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant B as Build Job
    participant V as Vitest Unit Suite
    participant C as Coverage Reporter

    GH->>B: npm ci
    B->>B: npm run build --workspace=packages/core
    B->>B: npm run lint
    B->>V: npm run coverage
    V->>C: Generate coverage-summary.json
    C->>GH: Post $GITHUB_STEP_SUMMARY
```

Sources: [.github/workflows/ci.yml:9-58]()

## Sub-Package Testing

The testing suite is separated into shared core unit tests and workspace-specific VS Code integration tests.

### Core Unit Tests

The shared test suite resides under `tests/shared/` and verifies `@llmwiki/core` primitives including page I/O (`tests/shared/wiki.test.ts`), index management (`tests/shared/index.test.ts`), and append-only logging (`tests/shared/log.test.ts`). 

For details, see [Core Unit Tests](#5.1).

### VS Code Extension Tests and Fixtures

The `packages/vscode` package relies on unit tests with mocked hosts as well as an integration test runner (`runTest.ts`) executing inside a real VS Code instance, supported by markdown fixtures under `tests/fixtures/`.

For details, see [VS Code Extension Tests and Fixtures](#5.2).

Sources: [vitest.config.ts:5-6](), [tests/shared/wiki.test.ts:1-15](), [tests/shared/index.test.ts:1-18]()

---

# Page: Core Unit Tests

# Core Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/shared/backlinks.test.ts](tests/shared/backlinks.test.ts)
- [tests/shared/bulk-ingest.test.ts](tests/shared/bulk-ingest.test.ts)
- [tests/shared/delete.test.ts](tests/shared/delete.test.ts)
- [tests/shared/index.test.ts](tests/shared/index.test.ts)
- [tests/shared/ingest-context.test.ts](tests/shared/ingest-context.test.ts)
- [tests/shared/log.test.ts](tests/shared/log.test.ts)
- [tests/shared/mcp/prompts.test.ts](tests/shared/mcp/prompts.test.ts)
- [tests/shared/sources.test.ts](tests/shared/sources.test.ts)
- [tests/shared/wiki-rename.test.ts](tests/shared/wiki-rename.test.ts)
- [tests/shared/wiki.test.ts](tests/shared/wiki.test.ts)

</details>



## Purpose and Scope

The shared test suite located under `tests/shared/` forms the core verification layer for `@llmwiki/core`. It provides comprehensive unit, integration, and end-to-end testing across all fundamental wiki operations, including file I/O (`wiki.ts`), index management (`index-ops.ts`), audit logging (`log.ts`), backlink resolution (`backlinks.ts`), source scanning (`sources.ts`), context-enriched ingestion (`ingest-context.ts`, `bulk-ingest.js`), linting and auto-repair (`lint.ts`, `lint-fix.ts`), and the Model Context Protocol (MCP) server implementation.

Sources: [tests/shared/wiki.test.ts:1-5](), [tests/shared/index.test.ts:1-12](), [tests/shared/bulk-ingest.test.ts:1-11]()

---

## Overview of Test Suite

The tests are executed using **Vitest** and enforce strict isolation by instantiating temporary directories for individual test cases.

| Test File | Primary Focus | Code References |
| :--- | :--- | :--- |
| `wiki.test.ts` | Fundamental CRUD operations for wiki pages and link extraction. | [tests/shared/wiki.test.ts:1-141]() |
| `index.test.ts` | Serialization, deserialization, and grouping of `index.md` entries. | [tests/shared/index.test.ts:1-196]() |
| `log.test.ts` | Append-only audit log verification and recent entry retrieval. | [tests/shared/log.test.ts:1-198]() |
| `sources.test.ts` | Source file discovery and metadata extraction across nested dirs. | [tests/shared/sources.test.ts:1-93]() |
| `backlinks.test.ts` | Incoming link detection, frontmatter fallback, and path scoping. | [tests/shared/backlinks.test.ts:1-156]() |
| `ingest-context.test.ts` | Content-type detection, keyword extraction, and word counting. | [tests/shared/ingest-context.test.ts:1-216]() |
| `bulk-ingest.test.ts` | Batch processing, dry-runs, skip logic, and progress callbacks. | [tests/shared/bulk-ingest.test.ts:1-200]() |
| `delete.test.ts` | Safe file deletion, index removal, and backlink warning checks. | [tests/shared/delete.test.ts:8-113]() |
| `wiki-rename.test.ts` | Page renaming, path traversal guards, and backlink rewrites. | [tests/shared/wiki-rename.test.ts:8-189]() |
| `mcp/prompts.test.ts` | MCP prompt template registration, validation, and argument rules. | [tests/shared/mcp/prompts.test.ts:1-190]() |

Sources: [tests/shared/wiki.test.ts:1-141](), [tests/shared/bulk-ingest.test.ts:1-200](), [tests/shared/mcp/prompts.test.ts:1-190]()

---

## Page, Index, and Rename Operations

Tests for page management verify that the filesystem state remains synchronized with manifests and that administrative actions (such as renaming or deleting pages) preserve graph integrity.

### Renaming and Deletion Logic
The `renamePage` function ensures that moving a file updates every markdown link pointing to it [tests/shared/wiki-rename.test.ts:41-63](). Similarly, `deletePage` detects remaining incoming links and returns `backlinkWarnings` [tests/shared/delete.test.ts:58-79]().

Title: "Natural Language Rename Request to Code Entity Execution"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Rename concepts/old-page.md to concepts/new-page.md'"]
    end

    subgraph "Code Entity Space"
        RenameFn["renamePage()"]
        GetLinks["getPageLinks()"]
        WritePage["writePage()"]
        UpdateIdx["updateIndexEntry()"]
        
        RenameFn -->|"1. Find References"| GetLinks
        RenameFn -->|"2. Move File"| WritePage
        RenameFn -->|"3. Update Manifest"| UpdateIdx
    end
    
    UserReq -.-> RenameFn
```
Sources: [tests/shared/wiki-rename.test.ts:21-39](), [tests/shared/wiki-rename.test.ts:41-63](), [tests/shared/delete.test.ts:58-79]()

---

## Sources, Ingestion, and Backlinks

The shared test suite validates source file discovery via `listSources` [tests/shared/sources.test.ts:7-46]() and backlink resolution via `getBacklinks` [tests/shared/backlinks.test.ts:8-56](). Context enrichment utilities (`ingest-context.test.ts`) verify content-type detection across more than 15 extensions and stop-word filtering during keyword extraction [tests/shared/ingest-context.test.ts:17-180]().

Title: "Ingest Context Pipeline bridging text extraction to metadata generation"
```mermaid
graph TD
    subgraph "Natural Language Space"
        RawDoc["Raw Source File (.pdf / .md / .txt)"]
    end

    subgraph "Code Entity Space"
        DetectType["detectContentType()"]
        CountWords["countWords()"]
        ExtractKw["extractKeywords()"]
        IngestCtx["ingestWithContext()"]

        RawDoc --> DetectType
        RawDoc --> CountWords
        RawDoc --> ExtractKw
        DetectType --> IngestCtx
        CountWords --> IngestCtx
        ExtractKw --> IngestCtx
    end
```
Sources: [tests/shared/sources.test.ts:30-46](), [tests/shared/backlinks.test.ts:32-56](), [tests/shared/ingest-context.test.ts:17-180]()

---

## Linting and Automated Fixes

The linting suite validates health checks. `lint.test.ts` checks error and warning detection, while `lint-fix.test.ts` confirms autonomous recovery behavior.

| Category | Test Scenario | Expected Outcome | Code Reference |
| :--- | :--- | :--- | :--- |
| **broken-links** | Link to `ghost.md` in `alpha.md` | `severity: error` | [tests/shared/lint.test.ts:41-58]() |
| **orphan-pages** | Page exists but not in index or links | `severity: warning` | [tests/shared/lint.test.ts:119-133]() |
| **stale-entries** | Index points to deleted file | `lintFix` removes entry | [tests/shared/lint-fix.test.ts:21-45]() |
| **frontmatter-validation** | Missing `type` field | `lintFix` adds default `entity` | [tests/shared/lint-fix.test.ts:140-160]() |

Sources: [tests/shared/lint.test.ts:9-91](), [tests/shared/lint-fix.test.ts:10-63]()

---

## MCP Server Integration and Prompts

The MCP integration tests simulate client-server workflows using `InMemoryTransport` [tests/shared/mcp/prompts.test.ts:33-46]().

### Tool Execution Flow
All core tools (7 read, 7 write) are validated for end-to-end execution.

Title: "MCP Tool Execution Sequence"
```mermaid
sequenceDiagram
    participant C as Client (Vitest)
    participant S as MCP Server
    participant W as WriteTools Handler
    participant IO as File System

    C->>S: callTool("wiki_write_page", {args})
    S->>W: handleWriteToolCall()
    W->>IO: writePage(path, content)
    W->>IO: updateIndexEntry(indexPath, entry)
    IO-->>W: Success
    W-->>S: JSON Result
    S-->>C: {status: "created"}
```
Sources: [tests/shared/mcp/prompts.test.ts:16-46](), [tests/shared/delete.test.ts:21-50]()

### Prompt Templates
* **Prompts**: `prompts.test.ts` verifies workflow templates such as `ingest-and-integrate`, `lint-and-fix`, and `research-topic`, checking that they reference correct multi-step tool calls and enforce required arguments [tests/shared/mcp/prompts.test.ts:62-93](), [tests/shared/mcp/prompts.test.ts:110-132]().

Sources: [tests/shared/mcp/prompts.test.ts:62-132]()

---

# Page: VS Code Extension Tests and Fixtures

# VS Code Extension Tests and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/index/valid-index.md](tests/fixtures/index/valid-index.md)
- [tests/fixtures/log/empty-log.md](tests/fixtures/log/empty-log.md)
- [tests/fixtures/log/single-entry.md](tests/fixtures/log/single-entry.md)
- [tests/fixtures/log/valid-log.md](tests/fixtures/log/valid-log.md)
- [tests/fixtures/wiki/empty.md](tests/fixtures/wiki/empty.md)
- [tests/fixtures/wiki/minimal-page.md](tests/fixtures/wiki/minimal-page.md)
- [tests/fixtures/wiki/no-frontmatter.md](tests/fixtures/wiki/no-frontmatter.md)
- [tests/fixtures/wiki/subdir/nested-page.md](tests/fixtures/wiki/subdir/nested-page.md)
- [tests/fixtures/wiki/valid-page.md](tests/fixtures/wiki/valid-page.md)
- [tests/vscode/integration/runTest.ts](tests/vscode/integration/runTest.ts)
- [tests/vscode/integration/suite/extension.test.ts](tests/vscode/integration/suite/extension.test.ts)
- [tests/vscode/integration/suite/index.ts](tests/vscode/integration/suite/index.ts)
- [tests/vscode/rawSourcesTree.test.ts](tests/vscode/rawSourcesTree.test.ts)

</details>



This section covers the testing infrastructure for the `llmwiki` VS Code extension. The test suite is divided into unit tests (using Vitest and extensive mocking of the VS Code API), integration tests (using a real VS Code host via `@vscode/test-electron`), and standardized test fixtures.

## Unit Testing Strategy

The unit tests in `tests/vscode/` validate the logic of command handlers, tree providers, and the status bar without requiring a running VS Code instance. This is achieved by mocking the `vscode` namespace and `@llmwiki/core` functions [tests/vscode/rawSourcesTree.test.ts:4-46]().

### Command Handler Testing
The command tests verify that UI interactions (like showing warnings or quick picks) correctly trigger underlying core library functions.

| Command | Test Scenario | Mocked Interaction |
| :--- | :--- | :--- |
| `llmwiki.init` | Already initialized | `vscode.window.showWarningMessage` called |
| `llmwiki.ingest` | Not initialized | Prompts user to "Initialize Now" |
| `llmwiki.ingest` | Manual selection | Triggers `vscode.window.showOpenDialog` |
| `llmwiki.ingest` | Explorer Context | Accepts `Uri` or `Uri[]` directly |

**Sources:** [tests/vscode/rawSourcesTree.test.ts:4-46]()

### Tree Provider Testing
Tree providers are tested by verifying that `getChildren` returns the expected `TreeItem` objects based on the state of the wiki index or filesystem.

*   **WikiPagesTreeDataProvider**: Validates that it filters `IndexEntry` items by category (e.g., "Entities" vs "Concepts") and assigns the correct `vscode.open` command.
*   **BacklinksTreeDataProvider**: Tests the debounce logic for editor changes and the generation of guidance messages when no wiki page is active.
*   **RawSourcesTreeDataProvider**: Ensures that the "No sources yet" placeholder appears when `listSources` returns empty, correctly groups directory items, and formats file sizes/dates [tests/vscode/rawSourcesTree.test.ts:91-140]().
*   **LintFindingsTreeDataProvider**: Verifies grouping of findings by severity (`error`, `warning`, `info`).

**Sources:** [tests/vscode/rawSourcesTree.test.ts:91-214]()

## Integration Tests

Integration tests located in `tests/vscode/integration/` use `@vscode/test-electron` to launch a real VS Code instance with the extension loaded [tests/vscode/integration/runTest.ts:8-19]().

*   **Runner**: `runTest.ts` resolves paths for the extension development host (`packages/vscode`) and the test suite entry point [tests/vscode/integration/runTest.ts:11-19]().
*   **Suite Entry**: `suite/index.ts` uses Mocha with TDD UI and glob discovery to find and execute all `*.test.js` files [tests/vscode/integration/suite/index.ts:9-32]().
*   **Smoke Tests**: `extension.test.ts` verifies that the extension is present in the host extension registry (`llmwiki.llmwiki-vscode`) and can be activated successfully [tests/vscode/integration/suite/extension.test.ts:8-21]().

**Sources:** [tests/vscode/integration/runTest.ts:1-26](), [tests/vscode/integration/suite/index.ts:1-32](), [tests/vscode/integration/suite/extension.test.ts:1-21]()

## Data Flow: UI to Code Entity Mapping

The following diagrams illustrate how VS Code UI events map to specific class implementations and core library calls during testing.

### Tree View Interaction Flow
Natural Language Space (User interacting with raw source tree items) to Code Entity Space.

```mermaid
graph TD
    User["User clicks Raw Source Item in Sidebar"] -- "Triggers" --> Provider["RawSourcesTreeDataProvider.getChildren()"]
    Provider -- "Calls" --> Core["listSources(RAW_DIR)"]
    Core -- "Returns" --> Sources["RawSourceItem[]"]
    Sources -- "Mapped to" --> Item["RawSourceTreeItem"]
    Item -- "Command" --> Open["vscode.open"]
    
    subgraph "packages/vscode/src/rawSourcesTree.ts"
        Provider
        Item
    end
    subgraph "@llmwiki/core"
        Core
        Sources
    end
```
**Sources:** [tests/vscode/rawSourcesTree.test.ts:99-111]()

### Status Bar Update Flow
Mapping of background file changes to Status Bar display updates.

```mermaid
graph TD
    FS["File System Watcher"] -- "onDidCreate / onDidChange" --> SBM["StatusBarManager.refresh()"]
    SBM -- "Calls" --> Status["getWikiStatus(workspace)"]
    Status -- "Returns" --> Data["WikiStatus result"]
    Data -- "Updates" --> SBI["vscode.StatusBarItem.text"]
    
    subgraph "packages/vscode/src/statusBar.ts"
        SBM
    end
    subgraph "@llmwiki/core"
        Status
    end
    subgraph "vscode API"
        FS
        SBI
    end
```
**Sources:** [tests/vscode/integration/suite/extension.test.ts:1-21]()

## Test Fixtures

The `tests/fixtures/` directory contains standardized Markdown files and directory structures used across both core and VS Code tests to ensure consistency.

| Fixture Path | Purpose |
| :--- | :--- |
| `tests/fixtures/log/` | Contains `valid-log.md` [tests/fixtures/log/valid-log.md:1-16](), `empty-log.md` [tests/fixtures/log/empty-log.md:1-2](), and `single-entry.md` [tests/fixtures/log/single-entry.md:1-4]() for testing ingestion history. |
| `tests/fixtures/index/` | Standard `valid-index.md` files used to test tree provider filtering, parsing, and search [tests/fixtures/index/valid-index.md:1-15](). |
| `tests/fixtures/wiki/` | Various wiki pages: `valid-page.md` [tests/fixtures/wiki/valid-page.md:1-18](), `empty.md` [tests/fixtures/wiki/empty.md:1-2](), `no-frontmatter.md` [tests/fixtures/wiki/no-frontmatter.md:1-3](), and `subdir/nested-page.md` [tests/fixtures/wiki/subdir/nested-page.md:1-6]() for linting and I/O tests. |

**Sources:** [tests/fixtures/log/valid-log.md:1-16](), [tests/fixtures/index/valid-index.md:1-15](), [tests/fixtures/wiki/valid-page.md:1-18](), [tests/fixtures/wiki/subdir/nested-page.md:1-6]()

---

# Page: Build, CI/CD, and Release

# Build, CI/CD, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [package.json](package.json)

</details>



This section provides a high-level overview of the build orchestration, TypeScript compilation toolchain, bundling mechanics, continuous integration pipelines, release automation, and project governance for the LLM Wiki monorepo. 

The project utilizes an npm workspace monorepo layout containing `@llmwiki/core` and the `llmwiki` VS Code extension [package.json:16-19](). Because the extension depends directly on the compiled outputs of the core library, builds follow a strict sequential order governed by root scripts and workspace configurations [package.json:21]().

**Diagram: Monorepo Build and Release Flow**
```mermaid
graph TD
  subgraph "Workspaces" ["Workspaces"]
    Core["packages/core"] -- "tsc" --> CoreDist["dist/"]
    VSCode["packages/vscode"] -- "esbuild" --> VSIX["packages/vscode/*.vsix"]
  end

  subgraph "Pipelines" ["Pipelines"]
    CI["ci.yml"] -- "Validates" --> Test["Vitest Coverage"]
    Release["release.yml"] -- "Publishes" --> GitHub["GitHub Releases"]
  end

    CoreDist --> VSCode
    VSIX --> Release
```
Sources: [package.json:16-21](), [.github/workflows/ci.yml:1-58](), [.github/workflows/release.yml:1-57]()

---

## 6.1. Build Toolchain and TypeScript Configuration

The LLM Wiki monorepo shares a base TypeScript configuration (`tsconfig.base.json`) extended by per-package configurations in `@llmwiki/core` and `packages/vscode`. The build process compiles core TypeScript sources into ES modules, which are subsequently bundled along with extension code and the Model Context Protocol (MCP) server using `esbuild`. 

Strict workspace build ordering ensures that core artifacts are fully compiled before the extension invokes its bundler. Additionally, `.gitignore` and `.vscodeignore` files ensure that build artifacts, source maps, and dependency folders are correctly managed during packaging and version control.

For details, see [Build Toolchain and TypeScript Configuration](#6.1).

Sources: [package.json:16-21]()

---

## 6.2. CI Workflows and VSIX Release

Continuous integration and release automation are managed via GitHub Actions workflows located in `.github/workflows/`. The CI pipeline (`ci.yml`) executes on every push and pull request to `main`, performing clean dependency installation via `npm ci`, sequential workspace builds, linting, and test execution with coverage summaries [.github/workflows/ci.yml:1-58]().

The release workflow (`release.yml`) triggers on version tags (`v*`) or manual dispatch to compile production assets, package the extension into a versioned `.vsix`, copy artifacts to `llmwiki-latest.vsix`, and publish GitHub Releases [.github/workflows/release.yml:1-57](). Routine dependency maintenance is handled via Dependabot configuration [.github/dependabot.yml:1-11]().

For details, see [CI Workflows and VSIX Release](#6.2).

Sources: [.github/workflows/ci.yml:1-58](), [.github/workflows/release.yml:1-57](), [.github/dependabot.yml:1-11]()

---

## 6.3. Licensing, Security, and Support

Project governance, third-party attribution, and community guidelines are established through root repository documentation. The project is licensed under the permissive MIT License [package.json:7](), accompanied by third-party dependency inventories, vulnerability reporting policies in `SECURITY.md`, and community support channels in `SUPPORT.md`.

For details, see [Licensing, Security, and Support](#6.3).

Sources: [package.json:7]()

---

# Page: Build Toolchain and TypeScript Configuration

# Build Toolchain and TypeScript Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [packages/core/tsconfig.json](packages/core/tsconfig.json)
- [packages/vscode/.gitignore](packages/vscode/.gitignore)
- [packages/vscode/.vscodeignore](packages/vscode/.vscodeignore)
- [packages/vscode/LICENSE](packages/vscode/LICENSE)
- [packages/vscode/esbuild.config.mjs](packages/vscode/esbuild.config.mjs)
- [packages/vscode/tsconfig.json](packages/vscode/tsconfig.json)
- [tsconfig.base.json](tsconfig.base.json)

</details>



The purpose and scope of this page is to detail the build toolchain, TypeScript configuration hierarchy, packaging scripts, and exclusion rules governing the LLM Wiki monorepo. It covers how the core library (@llmwiki/core) compiles before the VS Code extension (`packages/vscode`) bundles its sources and the independent MCP server executable using `esbuild`, as well as how workspace artifacts are managed via `.gitignore` and `.vscodeignore`.

---

## 1. Monorepo Build Order and Workspace Flow

The LLM Wiki monorepo relies on a strict build dependency order. Because `packages/vscode` depends on compiled artifacts from `@llmwiki/core` (specifically for bundling the Model Context Protocol binary), the core package must be built prior to extension packaging. 

The build pipeline bridges high-level workspace concepts to concrete file outputs and compilation scripts.

```mermaid
graph TD
  CoreSource["CoreLibrarySource (@llmwiki/core src/)"] -->|tsc compile| CoreDist["CoreLibraryDist (packages/core/dist/)"]
  CoreDist -->|esbuild mcpBuildOptions| McpServer["McpServerScript (packages/vscode/out/mcp-server.cjs)"]
  ExtensionSource["ExtensionSource (packages/vscode/src/extension.ts)"] -->|esbuild buildOptions| ExtBundle["ExtensionBundle (packages/vscode/out/extension.js)"]
  McpServer --> VsixPackage["VsixOutput (*.vsix)"]
  ExtBundle --> VsixPackage
```

Sources: [packages/core/tsconfig.json:1-10](), [packages/vscode/esbuild.config.mjs:1-46]()

---

## 2. TypeScript Configuration Architecture

TypeScript compilation across the monorepo is governed by a shared base configuration file (`tsconfig.base.json`) that establishes strict type-checking parameters, ES2022 targets, and NodeNext module resolution. Individual packages extend this base configuration to define their respective input directories and output bundles.

```mermaid
graph TD
  BaseConfig["BaseConfiguration (tsconfig.base.json)"] -->|extends| CoreConfig["CoreConfiguration (packages/core/tsconfig.json)"]
  BaseConfig -->|standalone target| VscodeConfig["VscodeConfiguration (packages/vscode/tsconfig.json)"]
  CoreConfig -->|outputs to| CoreDistDir["CoreDistDirectory (packages/core/dist)"]
  VscodeConfig -->|outputs to| VscodeOutDir["VscodeOutDirectory (packages/vscode/out)"]
```

### Base Configuration
The root `tsconfig.base.json` provides standard compiler options shared across workspace packages [tsconfig.base.json:1-15]():
* `target`: `"ES2022"` [tsconfig.base.json:3]()
* `module` and `moduleResolution`: `"NodeNext"` [tsconfig.base.json:4-5]()
* `strict`: `true` [tsconfig.base.json:6]()
* `declaration` and `declarationMap`: `true` [tsconfig.base.json:10-11]()

### Core Package Configuration
`packages/core/tsconfig.json` extends the base configuration, configuring composite project settings and mapping `rootDir` to `src` and `outDir` to `dist` [packages/core/tsconfig.json:1-10]().

### VS Code Extension Configuration
`packages/vscode/tsconfig.json` operates as an independent CommonJS configuration targeted at the VS Code extension host environment [packages/vscode/tsconfig.json:1-18]():
* `target`: `"ES2022"` [packages/vscode/tsconfig.json:3]()
* `module`: `"commonjs"` [packages/vscode/tsconfig.json:4]()
* `types`: `["node", "vscode"]` [packages/vscode/tsconfig.json:6]()
* `rootDir`: `"src"`, `outDir`: `"out"` [packages/vscode/tsconfig.json:13-14]()

Sources: [tsconfig.base.json:1-15](), [packages/core/tsconfig.json:1-10](), [packages/vscode/tsconfig.json:1-18]()

---

## 3. Esbuild Bundling and MCP Server Packaging

The extension package uses `esbuild` (`packages/vscode/esbuild.config.mjs`) to generate two distinct bundles: the main extension entry point (`out/extension.js`) and a standalone Model Context Protocol server script (`out/mcp-server.cjs`).

The standalone MCP server bundle is required because the packaged VSIX ships with `--no-dependencies`, meaning it cannot resolve `node_modules/@llmwiki/core` dynamically at runtime [packages/vscode/esbuild.config.mjs:19-22]().

```mermaid
graph TD
  CliArgs["BuildArguments (process.argv)"] -->|--watch or --production| EsbuildContext["EsbuildContext (esbuild.context)"]
  EsbuildContext -->|buildOptions| ExtensionOutput["ExtensionScript (out/extension.js)"]
  EsbuildContext -->|mcpBuildOptions| McpOutput["McpServerScript (out/mcp-server.cjs)"]
  ExtensionOutput --> VsixBuild["VSIX Package"]
  McpOutput --> VsixBuild
```

Key build configuration attributes in `packages/vscode/esbuild.config.mjs`:
* **Extension Build Options**: Entry point `src/extension.ts`, bundled for platform `node` (target `node20`, format `cjs`), externalizing `vscode` and `pdfjs-dist` [packages/vscode/esbuild.config.mjs:6-17]().
* **MCP Server Build Options**: Entry point `../core/dist/mcp/bin.js`, bundled as a self-contained CommonJS script at `out/mcp-server.cjs`, externalizing only `vscode` [packages/vscode/esbuild.config.mjs:23-34]().
* **Watch Mode**: Supports live-rebuilding via `esbuild.context` when invoked with `--watch` [packages/vscode/esbuild.config.mjs:36-41]().

Sources: [packages/vscode/esbuild.config.mjs:1-46]()

---

## 4. Exclusion Management (.vscodeignore and .gitignore)

To maintain clean Git repositories and lightweight VSIX release packages, exclusion rules are enforced at both the repository root and the extension package level.

### Package-Level Exclusions (`.vscodeignore`)
The `.vscodeignore` file inside `packages/vscode/` restricts what gets bundled into the `.vsix` artifact [packages/vscode/.vscodeignore:1-13]():
* Excludes raw source directories (`src/**`, `tests/**`, `node_modules/**`) [packages/vscode/.vscodeignore:1-3]().
* Explicitly re-includes required runtime dependencies like `pdfjs-dist` (`!node_modules/pdfjs-dist/**`) [packages/vscode/.vscodeignore:4]().
* Excludes configuration files (`tsconfig.json`, `esbuild.config.mjs`, `.gitignore`) [packages/vscode/.vscodeignore:8-10]().
* Whitelists compiled JavaScript outputs and source maps (`!out/**/*.js`, `!out/**/*.js.map`) [packages/vscode/.vscodeignore:6-7]().

### Repository-Level Exclusions (`.gitignore`)
The root `.gitignore` file prevents local build artifacts, test run outputs, local development wikis (`.wiki/`), and harness states from being committed [.gitignore:1-26]():
* Build output directories (`node_modules/`, `dist/`, `out/`, `coverage/`) [.gitignore:1-4]().
* TypeScript build information and packaged extensions (`*.tsbuildinfo`, `*.vsix`) [.gitignore:5-6]().
* Local workspace working directories (`.wiki/`) [.gitignore:10]().

Sources: [.gitignore:1-26](), [packages/vscode/.vscodeignore:1-13]()

---

# Page: CI Workflows and VSIX Release

# CI Workflows and VSIX Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [packages/vscode/CHANGELOG.md](packages/vscode/CHANGELOG.md)

</details>



## Purpose and Scope
This page documents the automated Continuous Integration (CI) pipeline, the automated VSIX release workflow, and Dependabot configuration for the `llmwiki` monorepo. These configurations ensure build verification, automated testing with coverage reporting, secure artifact packaging, and continuous dependency maintenance.

---

## 1. Continuous Integration (CI) Workflow

The CI workflow is defined in `.github/workflows/ci.yml` and executes on every push and pull request targeting the `main` branch [.github/workflows/ci.yml:3-7](). It validates code quality, builds both monorepo packages, runs test suites, and generates markdown coverage summaries for GitHub job summaries.

### Execution Pipeline
The `build` job runs on an `ubuntu-latest` runner using Node.js version `20` [.github/workflows/ci.yml:10-14](). 

1. **Checkout & Environment Setup**: Checks out the repository using pinned commit SHAs [packages/vscode/CHANGELOG.md:15] via `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` [.github/workflows/ci.yml:17]() and sets up Node.js with built-in npm caching via `actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1` [.github/workflows/ci.yml:20-23]().
2. **Dependency Installation**: Executes `npm ci` to cleanly install locked dependencies [.github/workflows/ci.yml:25-26]().
3. **Workspace Builds**: Sequentially builds `@llmwiki/core` and the VS Code extension workspace [.github/workflows/ci.yml:28-32]().
4. **Linting**: Runs lint checks across both the core package and extension workspace [.github/workflows/ci.yml:34-38]().
5. **Testing & Coverage**: Executes `npm run coverage` to run unit and integration tests [.github/workflows/ci.yml:40-41]().
6. **Coverage Summary Generation**: If `coverage/coverage-summary.json` is present, a Node.js inline script parses the total coverage metrics (lines, functions, branches, statements) and appends a Markdown table to `$GITHUB_STEP_SUMMARY` [.github/workflows/ci.yml:43-58]().

```mermaid
graph TD
    Trigger["Push / PR to main"] --> Checkout["actions/checkout"]
    Checkout --> SetupNode["actions/setup-node (Node 20)"]
    SetupNode --> Install["npm ci"]
    Install --> BuildCore["npm run build --workspace=packages/core"]
    BuildCore --> BuildVSCode["npm run build --workspace=packages/vscode"]
    BuildVSCode --> LintCore["npm run lint --workspace=packages/core"]
    LintCore --> LintVSCode["npm run lint --workspace=packages/vscode"]
    LintVSCode --> TestCoverage["npm run coverage"]
    TestCoverage --> Summary["Parse coverage-summary.json -> GITHUB_STEP_SUMMARY"]

    subgraph Code_Entities
        Trigger
        Checkout
        SetupNode
        Install
        BuildCore
        BuildVSCode
        LintCore
        LintVSCode
        TestCoverage
        Summary
    end
```
*Sources: [.github/workflows/ci.yml:1-58]()*

---

## 2. Release Workflow and VSIX Packaging

The release workflow is defined in `.github/workflows/release.yml` and is triggered either by pushing a version tag matching `v*` or manually via `workflow_dispatch` [.github/workflows/release.yml:3-6](). It requires `contents: write` permissions to publish release assets [._github/workflows/release.yml:8-9]().

### Packaging and Publishing Steps
1. **Environment Setup**: Checks out code and configures Node.js 20 with npm caching [.github/workflows/release.yml:15-22]().
2. **Core Build**: Installs dependencies via `npm ci` and builds the `@llmwiki/core` workspace [.github/workflows/release.yml:23-28]().
3. **VSIX Packaging**: Packages the VS Code extension using `npm run package --workspace=packages/vscode` [.github/workflows/release.yml:29-30]().
4. **Asset Preparation**: Locates the generated `.vsix` file, copies it to `packages/vscode/llmwiki-latest.vsix`, and registers the versioned path into GitHub Actions output variables [.github/workflows/release.yml:32-38]().
5. **Artifact Upload**: Uploads the packaged VSIX files as a GitHub workflow artifact named `llmwiki-vsix` using `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9` [.github/workflows/release.yml:39-44]().
6. **GitHub Release Publication**: When triggered by a `v*` tag, creates a GitHub Release using the GitHub CLI (`gh release create`), attaching both the version-specific VSIX and `llmwiki-latest.vsix`, or uploads/overwrites them via `gh release upload --clobber` if the release already exists [.github/workflows/release.yml:46-57]().

```mermaid
graph TD
    TagTrigger["Tag v* or workflow_dispatch"] --> CheckoutRelease["actions/checkout"]
    CheckoutRelease --> SetupNodeRelease["actions/setup-node (Node 20)"]
    SetupNodeRelease --> InstallRelease["npm ci"]
    InstallRelease --> BuildCoreRelease["npm run build --workspace=packages/core"]
    BuildCoreRelease --> PackageVSIX["npm run package --workspace=packages/vscode"]
    PackageVSIX --> PrepareAssets["Copy VSIX to llmwiki-latest.vsix"]
    PrepareAssets --> UploadArtifact["actions/upload-artifact (llmwiki-vsix)"]
    UploadArtifact --> CheckTag{Is tag v*}
    CheckTag -->|Yes| GHRelease["gh release create / upload with CLI"]
    CheckTag -->|No| EndWorkflow["End workflow"]

    subgraph Code_Entities
        TagTrigger
        CheckoutRelease
        SetupNodeRelease
        InstallRelease
        BuildCoreRelease
        PackageVSIX
        PrepareAssets
        UploadArtifact
        GHRelease
    end
```
*Sources: [.github/workflows/release.yml:1-57]()*

---

## 3. Dependabot Configuration

Automated dependency updates are managed via `.github/dependabot.yml` [.github/dependabot.yml:1-11](). 

### Configuration Parameters
* **Version**: `2` [.github/dependabot.yml:1]()
* **Package Ecosystem**: `github-actions` targeting root directory (`"/"`) [.github/dependabot.yml:3-4]()
* **Grouping**: All updates under the `github-actions` ecosystem are grouped together via pattern matching (`"*"`) [.github/dependabot.yml:5-7]()
* **Schedule**: Runs on a `weekly` frequency with a default cooldown period of `7` days [.github/dependabot.yml:8-11]()

```mermaid
graph TD
    DependabotConfig[".github/dependabot.yml"] --> Ecosystem["package-ecosystem: github-actions"]
    Ecosystem --> Schedule["schedule: weekly interval"]
    Schedule --> Grouping["groups: github-actions (*)"]
    Grouping --> Cooldown["cooldown: default-days: 7"]

    subgraph Code_Entities
        DependabotConfig
        Ecosystem
        Schedule
        Grouping
        Cooldown
    end
```
*Sources: [.github/dependabot.yml:1-11]()*

---

# Page: Licensing, Security, and Support

# Licensing, Security, and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)

</details>



This section covers the project governance, licensing terms, third-party dependency inventories, vulnerability reporting workflows, and community support channels for the `llmwiki` repository (`https://github.com/microsoft/llmwiki`). These components ensure compliance, secure handling of vulnerabilities, and structured guidance for users and contributors.

---

## 1. Project Licensing (`LICENSE`)

The `llmwiki` codebase is distributed under the **MIT License**, Copyright (c) Microsoft Corporation [LICENSE:1-3](). 

### License Terms Summary
The MIT License grants permission, free of charge, to any person obtaining a copy of the software and associated documentation files [LICENSE:5-10](), to deal in the Software without restriction, including:
* Using, copying, modifying, merging, publishing, distributing, sublicensing, and/or selling copies of the Software [LICENSE:7-9]().
* Permitting persons to whom the Software is furnished to do so [LICENSE:9-10]().

The primary condition is that the above copyright notice and permission notice must be included in all copies or substantial portions of the Software [LICENSE:12-13](). The software is provided "AS IS", without warranty of any kind [LICENSE:15-17]().

```mermaid
graph TD
    A["MITLicense"] --> B["CopyrightMicrosoftCorporation"]
    A --> C["FreeUseAndDistribution"]
    A --> D["NoWarrantyAS-IS"]
    
    subgraph "Allowed Actions"
    E["Modify"]
    F["Distribute"]
    G["Sublicense"]
    H["CommercialUse"]
    end
    
    C --> E
    C --> F
    C --> G
    C --> H

    classDef default stroke:#000,fill:none;
```
*Sources: [LICENSE:1-21]()ingested for license boundaries.*

---

## 2. Third-Party License Inventory (`NOTICE`)

Third-party dependencies bundled or redistributed with the software are cataloged in the `NOTICE` file, which is auto-generated using tools like `generate-license-file` [NOTICE:1-2](). 

### Included Dependencies & Licenses
* **`pdfjs-dist@4.10.38`** [NOTICE:6](): Included for PDF text extraction capabilities within the extension (`extractText.ts`). Licensed under the **Apache License, Version 2.0** [NOTICE:10-11]().

The Apache 2.0 license terms govern the redistribution and usage rights of `pdfjs-dist`, requiring retention of copyright, patent, trademark, and attribution notices as outlined in sections 1 through 9 of the Apache 2.0 text [NOTICE:14-131]().

```mermaid
graph TD
    N["NOTICEFile"] --> P["pdfjs-dist@4.10.38"]
    P --> AL["ApacheLicense2.0"]
    AL --> C1["GrantOfCopyrightLicense"]
    AL --> C2["GrantOfPatentLicense"]
    AL --> C3["RedistributionConditions"]

    classDef default stroke:#000,fill:none;
```
*Sources: [NOTICE:1-131]()*

---

## 3. Security Vulnerability Reporting (`SECURITY.md`)

Security policies are standardized across Microsoft open-source repositories and detailed in `SECURITY.md` [SECURITY.md:1-14]().

### Reporting Guidelines
* **Do not report security vulnerabilities through public GitHub issues** [SECURITY.md:8](). Public disclosures expose users before a patch can be developed and deployed.
* Security vulnerabilities must be reported directly through Microsoft's security response channels. 
* Detailed contact information, reporting locations, and policies are maintained centrally at [https://aka.ms/SECURITY.md](https://aka.ms/SECURITY.md) [SECURITY.md:10-12]().

```mermaid
graph TD
    V["VulnerabilityDiscovered"] --> W["DoNotOpenPublicGitHubIssue"]
    W --> M["ReportViaMicrosoftSecurityPortal"]
    M --> A["https://aka.ms/SECURITY.md"]
    A --> R["SecurityTeamTriageAndPatch"]

    classDef default stroke:#000,fill:none;
```
*Sources: [SECURITY.md:1-14]()*

---

## 4. Support Channels and Policies (`SUPPORT.md`)

User assistance, bug tracking, and feature requests are managed via GitHub tools [SUPPORT.md:1-15]().

### Communication Channels
* **Bugs and Feature Requests:** Tracked via **GitHub Issues** on the repository (`https://github.com/microsoft/llmwiki/issues`) [SUPPORT.md:5-7](). Contributors and users are requested to search existing issues prior to opening duplicates [SUPPORT.md:5-6]().
* **General Questions and Discussions:** Handled via the **GitHub Discussions** section (`https://github.com/microsoft/llmwiki/discussions`) [SUPPORT.md:9-11]().

### Microsoft Support Policy
Support for this project is strictly limited to the resources listed above (GitHub Issues and Discussions) [SUPPORT.md:13-15](). There is no enterprise-grade or phone-based SLA support provided for this open-source release.

```mermaid
graph TD
    S["UserNeedsHelpOrFeature"] --> Q1{"Isit a bug or feature request?"}
    Q1 -->|Yes| I["GitHubIssues"]
    Q1 -->|No/General Question| D["GitHubDiscussions"]
    I --> L["SearchExistingIssuesFirst"]
    D --> E["CommunityEngagement"]

    classDef default stroke:#000,fill:none;
```
*Sources: [SUPPORT.md:1-15]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [docs/mcp-tools.md](docs/mcp-tools.md)
- [packages/core/src/constants.ts](packages/core/src/constants.ts)

</details>



This glossary defines the technical terms, abbreviations, and domain concepts used throughout the LLM Wiki codebase. It serves as a reference for onboarding engineers to understand how natural language concepts map to specific implementation details in `@llmwiki/core` and `llmwiki`.

## Core Layers & Concepts

### Raw Sources
An immutable human-curated collection of source documents (articles, papers, notes, or data files) stored in `.wiki/raw/` [README.md:26-26](), [ARCHITECTURE.md:38-46](). The LLM reads from this layer during ingestion but never modifies these files [README.md:26-26]().
*   **Implementation**: Managed by `sources.ts`, which extracts metadata like file size and modification timestamps [packages/core/src/sources.ts:1-1]().
*   **Sources**: [README.md:26-26](), [ARCHITECTURE.md:38-46](), [packages/core/src/sources.ts:1-1]()

### Wiki Layer
The generated markdown files representing the compiled knowledge base, owned entirely by the LLM under `.wiki/wiki/` [README.md:27-27](), [ARCHITECTURE.md:47-57](). Humans read but do not manually edit files in this layer [README.md:27-27]().
*   **Implementation**: Managed via page read/write operations in `wiki.ts` [packages/core/src/wiki.ts:26-39]().
*   **Sources**: [README.md:27-27](), [ARCHITECTURE.md:47-57](), [packages/core/src/wiki.ts:26-39]()

### AGENTS.md Schema
The prescriptive conventions document located at the root of the wiki that instructs the LLM on wiki structure, naming conventions, workflows, frontmatter schemas, and lint rules [ARCHITECTURE.md:58-66](). It co-evolves over time between human and LLM [README.md:28-28](), [ARCHITECTURE.md:58-66]().
*   **Implementation**: Initialized via `initWiki` in `init.ts` [packages/core/src/init.ts:101-101]().
*   **Sources**: [README.md:28-28](), [ARCHITECTURE.md:58-66](), [packages/core/src/init.ts:101-101]()

### Entities and Concepts
Typed wiki pages categorizing distinct elements of the knowledge base. **Entities** represent concrete subjects (people, products, organizations, places), while **Concepts** represent abstract ideas, patterns, or techniques [README.md:74-75](). Both are distinguished via YAML frontmatter `type` fields [ARCHITECTURE.md:53-53]().
*   **Implementation**: Created via helper functions such as `createEntityPage` and `createConceptPage` in `wiki.ts` [packages/core/src/wiki.ts:91-92]().
*   **Sources**: [README.md:74-75](), [ARCHITECTURE.md:53-53](), [packages/core/src/wiki.ts:91-92]()

### Backlinks
Reverse references identifying all wiki pages that contain a markdown link pointing to the currently active page [README.md:77-77](), [ARCHITECTURE.md:97-97]().
*   **Implementation**: Resolved dynamically by `backlinks.ts` [packages/core/src/backlinks.ts:1-1]() and surfaced in the VS Code Backlinks tree view.
*   **Sources**: [README.md:77-77](), [ARCHITECTURE.md:97-97](), [packages/core/src/backlinks.ts:1-1]()

### Frontmatter
YAML metadata blocks situated at the top of markdown files, delimited by `---` [ARCHITECTURE.md:53-53](), [packages/core/src/wiki.ts:11-19](). It contains properties such as `type`, `title`, and `tags`.
*   **Implementation**: Parsed using `gray-matter` in `@llmwiki/core` [ARCHITECTURE.md:73-73]().
*   **Sources**: [ARCHITECTURE.md:53-53](), [ARCHITECTURE.md:73-73](), [packages/core/src/wiki.ts:11-19]()

### Orphan Pages
Generated wiki pages that possess no inbound links from other pages and are missing from the content index (`index.md`) [docs/mcp-tools.md:87-87](), [packages/core/src/lint.ts:8-13](). These are flagged during lint checks.
*   **Sources**: [docs/mcp-tools.md:87-87](), [packages/core/src/lint.ts:8-13]()

### Lint Findings
Health issues classified by severity (`error`, `warning`, `info`) and category (`broken-links`, `orphan-pages`, `index-completeness`, `stale-entries`, `missing-pages`, `frontmatter-validation`) detected across the wiki structure [docs/mcp-tools.md:167-173](), [packages/core/src/lint.ts:8-13]().
*   **Implementation**: Evaluated by `lintWiki` in `lint.ts` [packages/core/src/lint.ts:98-98]() and auto-repaired via `lintFix`.
*   **Sources**: [docs/mcp-tools.md:167-173](), [packages/core/src/lint.ts:8-13](), [packages/core/src/lint.ts:98-98]()

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol. The standard protocol used to expose wiki read and write tools to LLMs. | `[packages/core/src/mcp/server.ts:1-1]()` |
| **VSIX** | Visual Studio Code extension package format used for offline or direct distribution. | `[README.md:64-68]`, `[ARCHITECTURE.md:76-76]()` |
| **Smart Ingest** | An intelligent ingestion workflow combining file ingestion, LLM-powered text extraction/enrichment, context injection, and index updates. | `[README.md:96-105]`, `[packages/core/src/ingest-context.ts:1-1]()` |
| **Slug** | A URL-friendly, lowercase, hyphenated alphanumeric version of a title used for filenames. | `[packages/core/src/utils.ts:5-11]()` |

Sources: [README.md:64-68](), [README.md:96-105](), [ARCHITECTURE.md:76-76](), [packages/core/src/utils.ts:5-11](), [packages/core/src/ingest-context.ts:1-1](), [packages/core/src/mcp/server.ts:1-1]()

## Data Flow Diagrams

### Natural Language Space to Code Entity Space: Smart Ingestion
This diagram maps a user's request to ingest sources into the concrete functions and files responsible for executing the smart ingestion pipeline.

"Ingestion Flow: User Request to Code Execution"
```mermaid
graph TD
    User["User: 'Ingest paper.pdf'"] -- "llmwiki.ingest" --> CMD["commands.ts: llmwiki.ingest"]
    CMD -- "calls" --> LLI["llmIngest.ts: llmIngestPipeline"]
    LLI -- "extracts text" --> EXT["extractText.ts: extractText"]
    LLI -- "LLM Enrichment" --> LM["VS Code Language Model API"]
    LM -- "returns metadata" --> LLI
    LLI -- "calls" --> CORE["ingest.ts: ingestSource"]
    CORE -- "writes" --> RAW[".wiki/raw/paper.pdf"]
    CORE -- "calls" --> WIKI["wiki.ts: writePage"]
    WIKI -- "writes" --> PAGE[".wiki/wiki/sources/paper-pdf.md"]
    CORE -- "updates" --> IDX["index-ops.ts: addEntry"]
    IDX -- "modifies" --> IDXF[".wiki/wiki/index.md"]
```
Sources: [packages/vscode/src/commands.ts:68-71](), [packages/core/src/ingest.ts:1-1](), [packages/core/src/wiki.ts:35-39](), [packages/core/src/index-ops.ts:157-164]()

### Natural Language Space to Code Entity Space: Maintenance & Lint Repair
This diagram bridges a user prompt to fix the wiki with the underlying lint analysis and auto-repair codebase components.

"Maintenance Flow: Health Checks and Repair"
```mermaid
graph TD
    User["User: 'Fix my wiki'"] -- "@wiki /fix" --> CP["chatParticipant.ts: handleFix"]
    CP -- "triggers" --> LINT["lint.ts: lintWiki"]
    LINT -- "checks" --> IDX["index-ops.ts: readIndex"]
    LINT -- "scans" --> WIKI["wiki.ts: listPages"]
    LINT -- "returns" --> FIND["LintFinding[]"]
    FIND -- "processed by" --> FIX["lint-fix.ts: lintFix"]
    FIX -- "repairs" --> WWRITE["wiki.ts: writePage"]
    FIX -- "cleans" --> IREM["index-ops.ts: removeEntry"]
```
Sources: [packages/core/src/lint.ts:46-49](), [packages/core/src/wiki.ts:41-41](), [packages/core/src/index-ops.ts:170-177](), [packages/vscode/package.json:56-58]()

## Domain Concepts

### Ingestion Pipeline
The multi-step process of transitioning raw files into structured wiki content:
1.  **Text Extraction**: Converting binary documents (PDFs, DOCX, images) into plain text using `extractText.ts`.
2.  **LM Enrichment**: Querying the VS Code Language Model API to derive structured titles, summaries, and tags [packages/vscode/src/llmIngest.ts:1-1]().
3.  **Wiki Creation**: Emitting the source wiki page and updating `index.md` and `log.md`.
*   **Sources**: [packages/vscode/src/llmIngest.ts:1-1]()

### Lint Categories
Categories of structural checks performed during `lintWiki` execution [packages/core/src/lint.ts:46-49]():
*   `broken-links`: References pointing to non-existent markdown files.
*   `orphan-pages`: Pages lacking inbound links or index entries.
*   `index-completeness`: Ensuring all files in `wiki/` are cataloged in `index.md`.
*   `stale-entries`: Index entries referring to deleted files.
*   `missing-pages`: Pages referenced in links that have not yet been authored.
*   `frontmatter-validation`: Enforcing required frontmatter fields (e.g., `type`, `title`) [packages/core/src/lint.ts:8-13]().
*   **Sources**: [packages/core/src/lint.ts:8-13](), [packages/core/src/lint.ts:46-49]()

### Search Scoring
The ranking heuristic implemented in `queryWiki` [packages/core/src/query.ts:1-1]() for full-text search across the wiki index:
*   **Title Match**: Weighted 3x.
*   **Summary Match**: Weighted 2x.
*   **Body Match**: Weighted 1x.
*   **Sources**: [packages/core/src/query.ts:1-1]()